/* pms_ftype.h - what a file IS, read the way the consoles read it.
 *
 * The C third of ONE classifier. companion/filetypes.py (the PC), the page's ft* functions (Send
 * from this device) and this header (both consoles) answer from one spec:
 * tools/fixtures/filetype_cases.json. tools/test_ftype_c.py builds tools/ftype_harness.c, which
 * includes this file exactly as the consoles do, and runs every case tagged "c" through it - and
 * every other case too, to prove this header never answers a file it does not understand.
 *
 * WHAT A CONSOLE CLASSIFIES, AND NOTHING ELSE:
 *   pms_pkg_facts       a package's facts from its header: a PS4 package (\x7FCNT at 0), a PS5
 *                       package (\x7FFIH: its CNT at LE u64 @0x58 when LE u16 @6 is 3) and a PS5
 *                       update (\x7FLIH: its CNT at LE u64 @0x30 when LE u16 @6 is 1)
 *   pms_image_magic_ok  a mount image's own magic (.ffpfsc a PFS superblock or PFSC - pms_ft_pfsc_ok,
 *                       .ffpfs PFS, .ffpkg UFS2, .exfat)
 *   pms_elf_kind        the ELF gate: a payload, a plugin, or a program for another machine
 *   pms_is_cheat_json   a cheat file - never a param.json, a meta.json or a GAMES.json
 *   pms_ftype_verdict   the spec's verdict for those families: packages and split sets, mount
 *                       images (the check before a watch folder), ELF files, cheat JSON and
 *                       firmware (refused). Any other file answers 0 and keeps its own lane.
 *
 * BYTES BEAT NAMES, exactly as on the PC: a package renamed .exfat is a package and is refused
 * as an image; an image file whose bytes are a program, an archive or a web page is refused.
 *
 * THE STACK. The PS4 runs every connection on a 256 KiB thread built at -O0, so nothing in this file puts
 * a buffer over 4 KiB on the stack: the entry table is read one 32-byte row at a time (at most
 * 4096 rows), a param file is malloc'ed (at most 64 KiB) and freed on every path, and the
 * 0x10560 bytes a verdict reads are malloc'ed too. tools/test_ftype_c.py builds with
 * -Wframe-larger-than=4096 as an error, with gcc and with both console toolchains.
 *
 * EVERY VALUE IS READ WHOLE before anything is decided on it: a param.json string is decoded,
 * stripped or cleaned and only then kept (so white space before a value, a long defaultLanguage
 * or a long firmware number reads as the PC reads it), the title id inside a content id is
 * looked for in the whole content id, and a file name is never cut. A firmware number is read
 * to its last digit; a decimal one of more than 4300 digits is no number, and a JSON integer of
 * more than 4300 digits makes the document no JSON (CPython's int_max_str_digits, both).
 *
 * WHERE THE PC READS MORE OR DIFFERENTLY - every one pinned in tools/test_ftype_c.py's bounds:
 *   reads    a param file past 64 KiB (the PC reads 1 MiB); an entry table row past 4096; JSON
 *            nested deeper than 512 levels (read field by field)
 *   lengths  a fact is kept to its field, cut at a character boundary AFTER it was read whole:
 *            title_id 63 bytes, content_id 111, title 383, version and origin_version 159,
 *            category 47, a split set's or an archive's group 255 (and the needs sentence that
 *            names a cut origin - a title id long enough to be cut is no title id, and names none)
 *   escapes  json_str_after's decoding of a JSON string: \n \r \t become a space, \b \f the
 *            letters b f, \u0000 ends the string, a surrogate pair becomes two 3-byte halves
 *            that read as undecodable (dropped from a title, U+FFFD in an id). The needs
 *            sentence is still the PC's: a titleId or a version that \u0000 ended (pms_ft_jnul)
 *            names no base game and no version - the PC's value holds the NUL and names none -
 *            and \n \r \t in a version leave it out on both; only \b \f (letters here) can differ
 *   NULs     an ISO volume id holding a NUL byte: the volume fact ends there (a C string)
 *   numbers  a JSON float (a fraction, an exponent, NaN, Infinity) where an id or a version
 *            belongs ("": the PC prints Python's float)
 *   Unicode  non-ASCII digits or case in names, ids and categories (the console's rules are
 *            ASCII); JSON keys compared as written, not decoded
 * No real package is any of these; tools/test_ftype_c.py holds everything else equal to the PC.
 *
 * Needs from the host: json_str_after() (both consoles define it; the prototype below must match
 * theirs) and pread().
 */
#ifndef PMS_FTYPE_H
#define PMS_FTYPE_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>

static const char *json_str_after(const char *p, const char *key, char *out, size_t outsz);

#define PMS_FT_HEAD          0x1000        /* every stage reads this much from the start */
#define PMS_FT_PREFIX        0x10560       /* ... and the probes up to this offset */
#define PMS_FT_CNT_LEN       0x430         /* everything read of the CNT header itself */
#define PMS_FT_MAX_ENTRIES   100000u       /* more than this: not a package header */
#define PMS_FT_TABLE_ROWS    4096u         /* rows of the entry table a console reads */
#define PMS_FT_PARAM_CAP     (64 * 1024)   /* bytes of param.sfo / param.json a console reads */
#define PMS_FT_JSON_DEPTH    512
#define PMS_FT_INT_DIGITS    4300          /* CPython's int_max_str_digits: decimal digits int() takes */
/* The fact fields, each with its NUL: a value is read whole and only then kept to these. */
#define PMS_FT_TID_MAX       64            /* a title id: 63 bytes */
#define PMS_FT_CID_MAX       112           /* a content id: 111 */
#define PMS_FT_TITLE_MAX     384           /* a title: 383 */
#define PMS_FT_VER_MAX       160           /* a version or the version an update applies to: 159 */
#define PMS_FT_CAT_MAX       48            /* a param.sfo CATEGORY: 47 */
#define PMS_FT_GROUP_MAX     256           /* the group of a split set or an archive: 255 */
#define PMS_FT_NEED_MAX      (16 + PMS_FT_TID_MAX + PMS_FT_VER_MAX)   /* "base game <tid> <origin>" */
#define PMS_FT_IMAGE_MIN     (64LL * 1024)
#define PMS_FT_FAT32_MAX     ((4LL << 30) - 1)
#define PMS_FT_CHEAT_WINDOW  4096
#define PMS_FT_TEXT_MAX      (1LL << 20)
#define PMS_FT_ISO_DIR_MAX   (64 * 1024)

#define PMS_FT_MAGIC_CNT 0x7F434E54u       /* \x7FCNT */
#define PMS_FT_MAGIC_FIH 0x7F464948u       /* \x7FFIH */
#define PMS_FT_MAGIC_LIH 0x7F4C4948u       /* \x7FLIH */
#define PMS_FT_MAGIC_PS3 0x7F504B47u       /* \x7FPKG */
#define PMS_FT_PATCH_FLAGS      0x40100000u   /* SUBSEQUENT_PATCH | FIRST_PATCH */
#define PMS_FT_APP_NOT_PATCH    0x40400000u   /* an application (0x26) carrying these is no patch */
#define PMS_FT_CT_PS5_APP       0x26u
#define PMS_FT_PFS_MAGIC        20130315ULL   /* LE u64 @8 of a PFS image */
#define PMS_FT_UFS2_MAGIC       0x19540119u   /* LE u32 @0x1055C */
#define PMS_FT_UFS2_AT          0x1055C

/* Mount-image formats, as bits: MAGIC_PROVEN on the PC (a missing magic refuses, not warns). */
#define PMS_FT_FMT_FFPFSC 1u
#define PMS_FT_FMT_FFPFS  2u
#define PMS_FT_FMT_FFPKG  4u
#define PMS_FT_FMT_EXFAT  8u
/* companion/filetypes.py MAGIC_PROVEN, which the consoles follow (tools/test_ftype_c.py and
   tools/test_filetypes.py hold the three homes equal) - per format (filetypes.py's docstring has
   the whole record):
     .ffpfsc  a PFS superblock, LE u64 @8 == 20130315 ("PFSC" @0 accepted too; pms_ft_pfsc_ok):
              PROVEN - measured 2026-12-02 on a real PS5, 43 of 43 .ffpfsc images in its watch
              folders start with a PFS superblock (LE u64 @0 == 2, @8 == 20130315), none with PFSC;
              the version @0 is not part of the rule
     .ffpfs   LE u64 @8 == 20130315    not proven: no real image measured
     .ffpkg   LE u32 @0x1055C == UFS2  not proven: no real image measured
     .exfat   "EXFAT   " @3            not proven: no real image measured
   ShadowMountPlus's own detect_image_fs_type decides by the name alone, so it proves no offset.
   A .ffpfsc whose head is neither is refused before a watch folder; any other format's missing
   magic is a warning. */
#define PMS_FT_MAGIC_PROVEN PMS_FT_FMT_FFPFSC
/* The largest number every reader holds exactly (the page's numbers are doubles): a pfs_version of
   2^53 or more is left out of the verdict, as on the PC and the page. */
#define PMS_FT_EXACT_MAX ((1ULL << 53) - 1)

/* A param.json string json_str_after ended at \u0000 (pms_ft_jnul): the PC's value goes on, a NUL
   inside it, so it is no whole title id and no version for the needs sentence. */
#define PMS_FT_CUT_TID     1u   /* titleId */
#define PMS_FT_CUT_ORIGIN  2u   /* originContentVersion, or the origin-param.json's contentVersion */
#define PMS_FT_CUT_CV      4u   /* contentVersion (an origin-param.json's is an update's origin) */

/* pms_elf_kind */
#define PMS_ELF_NONE       0    /* not an ELF at all */
#define PMS_ELF_PAYLOAD    1    /* 64-bit x86-64, ET_EXEC or ET_DYN */
#define PMS_ELF_PRX        2    /* SCE module e_type 0xFE18 / 0xFE10: a plugin, never a payload */
#define PMS_ELF_WRONG_ARCH 3    /* any other ELF */

/* warns, in the order of companion/filetypes.py WARNS */
#define PMS_FT_W_IMAGE_MAGIC_UNVERIFIED 0x001u
#define PMS_FT_W_EXT_MISMATCH           0x002u
#define PMS_FT_W_HEADER_UNREADABLE      0x004u
#define PMS_FT_W_PARAM_UNREADABLE       0x008u
#define PMS_FT_W_TRUNCATED              0x010u
#define PMS_FT_W_RETAIL_PKG             0x020u
#define PMS_FT_W_FAKE_PKG_NEEDS_KSTUFF  0x040u
#define PMS_FT_W_FAT32_4GB              0x080u
#define PMS_FT_W_MISSING_TRACKS         0x100u
#define PMS_FT_W_COUNT 9
static const char *const pms_ft_warn_names[PMS_FT_W_COUNT] = {
    "image_magic_unverified", "ext_mismatch", "header_unreadable", "param_unreadable",
    "truncated", "retail_pkg", "fake_pkg_needs_kstuff_ng", "fat32_4gb", "missing_tracks",
};

/* ---------------------------------------------------------------------------------------------
 * A package's facts (pms_pkg_facts)
 * ------------------------------------------------------------------------------------------- */
typedef struct {
    char      wrapper[4];        /* "cnt" | "fih" | "lih" by the first four bytes; "" none */
    int       header_ok;         /* the CNT was found and read (companion read_header) */
    int       wrapper_ok;        /* the wrapper's own fields were read (the format word holds) */
    unsigned long long cnt_base; /* where the CNT is (0 for a PS4 package) */
    int       fake;              /* fih: 1 fake (byte 5 = 0x00), 0 retail; -1 otherwise */
    int       layout_ok;         /* fih: the CNT follows the image; -1 otherwise */
    unsigned long long lih_len;  /* lih: the length its header states; 0 otherwise */
    unsigned  entry_count, table_off;
    unsigned  content_type, content_flags;
    unsigned long long body_end; /* CNT u64 @0x428, an absolute offset */
    long long install_size;      /* fih: body_end when it fits the file, else 0 */
    char      cnt_content_id[PMS_FT_CID_MAX];   /* the CNT's own, @0x40 (36 characters) */
    int       param_found;       /* the param file's entry was in the table */
    int       param_ok;          /* ... and gave facts (a param.sfo key, a param.json member) */
    char      title_id[PMS_FT_TID_MAX];    /* upper case; the param file's, else the content id's */
    char      content_id[PMS_FT_CID_MAX];  /* the param file's, else the CNT's */
    char      title[PMS_FT_TITLE_MAX];
    char      version[PMS_FT_VER_MAX];     /* APP_VER (else VERSION); PS5: contentVersion (else masterVersion) */
    char      category[PMS_FT_CAT_MAX];    /* param.sfo CATEGORY; PS5: gd / gp / ac by kind */
    char      kind[8];           /* "base" | "update" | "dlc"; "" when nothing says */
    char      platform[4];       /* "PS4" | "PS5"; "" when nothing says */
    char      required_fw[8];    /* PS5 "12.40"; "" when not stated */
    char      origin_version[PMS_FT_VER_MAX]; /* lih: the version it updates; "" otherwise */
    int       truncated;         /* the package says it runs past the end of the file */
    unsigned  cut;               /* PMS_FT_CUT_TID / PMS_FT_CUT_ORIGIN: \u0000 ended that value */
} pms_pkg_facts_t;

/* ---------------------------------------------------------------------------------------------
 * A verdict (pms_ftype_verdict) - the keys of companion/filetypes.py's verdict
 * ------------------------------------------------------------------------------------------- */
typedef struct {
    unsigned proven;                 /* PMS_FT_FMT_* bits; PMS_FT_MAGIC_PROVEN on a console */
    int      lih_installable;        /* the companion's PS5_LIH_INSTALLABLE (0 on a console) */
    const char *const *siblings;     /* the names beside the file (split sets, disc tracks) */
    int      nsib;
} pms_ft_opts_t;

#define PMS_FT_F_FORMAT        (1u << 0)
#define PMS_FT_F_WRAPPER       (1u << 1)
#define PMS_FT_F_TITLE_ID      (1u << 2)
#define PMS_FT_F_CONTENT_ID    (1u << 3)
#define PMS_FT_F_TITLE         (1u << 4)
#define PMS_FT_F_VERSION       (1u << 5)
#define PMS_FT_F_CATEGORY      (1u << 6)
#define PMS_FT_F_PKG_KIND      (1u << 7)
#define PMS_FT_F_CONTENT_TYPE  (1u << 8)
#define PMS_FT_F_CONTENT_FLAGS (1u << 9)
#define PMS_FT_F_INSTALL_SIZE  (1u << 10)
#define PMS_FT_F_REQUIRED_FW   (1u << 11)
#define PMS_FT_F_ORIGIN        (1u << 12)
#define PMS_FT_F_FAKE          (1u << 13)
#define PMS_FT_F_GROUP         (1u << 14)
#define PMS_FT_F_PART          (1u << 15)
#define PMS_FT_F_PARTS         (1u << 16)
#define PMS_FT_F_VOLUME_NO     (1u << 17)
#define PMS_FT_F_VOLUME_NAME   (1u << 18)
#define PMS_FT_F_SYSTEM        (1u << 19)
#define PMS_FT_F_DISC_ID       (1u << 20)
#define PMS_FT_F_BOOT          (1u << 21)
#define PMS_FT_F_PFS_VERSION   (1u << 22)
#define PMS_FT_F_ELF_TYPE      (1u << 23)
#define PMS_FT_F_MACHINE       (1u << 24)
#define PMS_FT_F_ELF_CLASS     (1u << 25)

typedef struct {
    char      kind[20];
    char      platform[8];
    char      action[16];
    char      dest[24];
    char      why[28];
    char      confidence[12];
    unsigned  warns;                 /* PMS_FT_W_* */
    int       nneeds;
    char      needs[2][PMS_FT_NEED_MAX];
    unsigned  has;                   /* PMS_FT_F_*: the facts present */
    char      format[16], wrapper[4], title_id[PMS_FT_TID_MAX], content_id[PMS_FT_CID_MAX];
    char      title[PMS_FT_TITLE_MAX], version[PMS_FT_VER_MAX], category[PMS_FT_CAT_MAX], pkg_kind[8];
    char      required_fw[8], origin_version[PMS_FT_VER_MAX];
    char      group[PMS_FT_GROUP_MAX], system[12], volume_name[112], disc_id[16], boot[12];
    unsigned  content_type, content_flags;
    long long install_size, part, parts, volume_no;
    unsigned long long pfs_version;   /* LE u64 @0 of a PFS image; pfs_short: fewer than 8 bytes */
    int       pfs_short;
    int       part_sc, fake, elf_type, machine, elf_class;
} pms_ft_verdict_t;

/* ---------------------------------------------------------------------------------------------
 * Bytes
 * ------------------------------------------------------------------------------------------- */
static inline unsigned pms_ft_be32(const unsigned char *p) {
    return ((unsigned)p[0] << 24) | ((unsigned)p[1] << 16) | ((unsigned)p[2] << 8) | p[3];
}
static inline unsigned long long pms_ft_be64(const unsigned char *p) {
    return ((unsigned long long)pms_ft_be32(p) << 32) | pms_ft_be32(p + 4);
}
static inline unsigned pms_ft_le16(const unsigned char *p) {
    return (unsigned)p[0] | ((unsigned)p[1] << 8);
}
static inline unsigned pms_ft_le32(const unsigned char *p) {
    return (unsigned)p[0] | ((unsigned)p[1] << 8) | ((unsigned)p[2] << 16) | ((unsigned)p[3] << 24);
}
static inline unsigned long long pms_ft_le64(const unsigned char *p) {
    return (unsigned long long)pms_ft_le32(p) | ((unsigned long long)pms_ft_le32(p + 4) << 32);
}

/* n bytes at off, never past `size` (the length the caller states): the count read, 0 past the
   end or on an error - an unreadable range is simply not there. */
static inline size_t pms_ft_read(int fd, long long size, unsigned long long off, void *buf, size_t n) {
    if (n == 0 || size <= 0 || off >= (unsigned long long)size) return 0;
    if ((unsigned long long)n > (unsigned long long)size - off)
        n = (size_t)((unsigned long long)size - off);
    size_t got = 0;
    while (got < n) {
        ssize_t r = pread(fd, (char *)buf + got, n - got, (off_t)(off + got));
        if (r <= 0) break;
        got += (size_t)r;
    }
    return got;
}

/* The first n bytes of src into dst (dsz bytes with its NUL), cut at a character boundary when
   they do not fit. */
static inline void pms_ft_cpyn(char *dst, size_t dsz, const char *src, size_t n) {
    if (!dsz) return;
    if (n >= dsz) {
        n = dsz - 1;
        while (n && ((unsigned char)src[n] & 0xC0) == 0x80) n--;
    }
    memmove(dst, src, n);
    dst[n] = 0;
}

static inline void pms_ft_cpy(char *dst, size_t dsz, const char *src) {
    pms_ft_cpyn(dst, dsz, src, strlen(src));
}

/* Does `needle` (len nl) occur in [p, e)? The position or NULL. */
static inline const char *pms_ft_find(const char *p, const char *e, const char *needle, size_t nl) {
    if (!nl) return p;
    for (; p + nl <= e; p++)
        if (*p == needle[0] && !memcmp(p, needle, nl)) return p;
    return NULL;
}

/* ---------------------------------------------------------------------------------------------
 * Text, as Python reads it: UTF-8 decoded the way CPython does (an error is one U+FFFD; a
 * character cut by the end of the bytes is "unexpected end of data"), its white space, its
 * strip() and pkg_meta.clean_text.
 * ------------------------------------------------------------------------------------------- */

/* One character at s: the bytes it spans (>= 1); *cp is 0xFFFD for an error, *err 0 for a
   character, 1 for an invalid byte or continuation, 2 for a character the end of the bytes cut
   ("unexpected end of data", which spans everything left). */
static inline size_t pms_ft_u8(const unsigned char *s, const unsigned char *end, unsigned *cp, int *err) {
    unsigned c = s[0];
    size_t left = (size_t)(end - s);
    *err = 0;
    if (c < 0x80) { *cp = c; return 1; }
    *cp = 0xFFFD;
    if (c < 0xC2) { *err = 1; return 1; }
    if (c < 0xE0) {
        if (left < 2) { *err = 2; return left; }
        if ((s[1] & 0xC0) != 0x80) { *err = 1; return 1; }
        *cp = ((c & 0x1F) << 6) | (s[1] & 0x3F);
        return 2;
    }
    if (c < 0xF0) {
        if (left < 3) {
            if (left >= 2 && ((s[1] & 0xC0) != 0x80 || (s[1] < 0xA0 ? c == 0xE0 : c == 0xED))) {
                *err = 1;
                return 1;
            }
            *err = 2;
            return left;
        }
        if ((s[1] & 0xC0) != 0x80 || (c == 0xE0 && s[1] < 0xA0) || (c == 0xED && s[1] >= 0xA0)) {
            *err = 1;
            return 1;
        }
        if ((s[2] & 0xC0) != 0x80) { *err = 1; return 2; }
        *cp = ((c & 0x0F) << 12) | ((unsigned)(s[1] & 0x3F) << 6) | (s[2] & 0x3F);
        return 3;
    }
    if (c < 0xF5) {
        if (left < 4) {
            if (left >= 2) {
                if ((s[1] & 0xC0) != 0x80 || (s[1] < 0x90 ? c == 0xF0 : c == 0xF4)) {
                    *err = 1;
                    return 1;
                }
                if (left >= 3 && (s[2] & 0xC0) != 0x80) { *err = 1; return 2; }
            }
            *err = 2;
            return left;
        }
        if ((s[1] & 0xC0) != 0x80 || (c == 0xF0 && s[1] < 0x90) || (c == 0xF4 && s[1] >= 0x90)) {
            *err = 1;
            return 1;
        }
        if ((s[2] & 0xC0) != 0x80) { *err = 1; return 2; }
        if ((s[3] & 0xC0) != 0x80) { *err = 1; return 3; }
        *cp = ((c & 0x07) << 18) | ((unsigned)(s[1] & 0x3F) << 12) |
              ((unsigned)(s[2] & 0x3F) << 6) | (s[3] & 0x3F);
        return 4;
    }
    *err = 1;
    return 1;
}

/* Python's str.isspace(): what split(), strip() and \s treat as white space. */
static inline int pms_ft_isspace(unsigned cp) {
    return (cp >= 0x09 && cp <= 0x0D) || (cp >= 0x1C && cp <= 0x20) || cp == 0x85 || cp == 0xA0 ||
           cp == 0x1680 || (cp >= 0x2000 && cp <= 0x200A) || cp == 0x2028 || cp == 0x2029 ||
           cp == 0x202F || cp == 0x205F || cp == 0x3000;
}

/* cp as UTF-8 at out[*o], when it fits with the NUL after it. 0 when it does not fit. */
static inline int pms_ft_put(char *out, size_t *o, size_t outsz, unsigned cp) {
    unsigned char b[4];
    size_t n;
    if (cp < 0x80) { b[0] = (unsigned char)cp; n = 1; }
    else if (cp < 0x800) { b[0] = (unsigned char)(0xC0 | (cp >> 6)); b[1] = (unsigned char)(0x80 | (cp & 0x3F)); n = 2; }
    else if (cp < 0x10000) {
        b[0] = (unsigned char)(0xE0 | (cp >> 12)); b[1] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F));
        b[2] = (unsigned char)(0x80 | (cp & 0x3F)); n = 3;
    } else {
        b[0] = (unsigned char)(0xF0 | (cp >> 18)); b[1] = (unsigned char)(0x80 | ((cp >> 12) & 0x3F));
        b[2] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F)); b[3] = (unsigned char)(0x80 | (cp & 0x3F)); n = 4;
    }
    if (*o + n + 1 > outsz) return 0;
    memcpy(out + *o, b, n);
    *o += n;
    out[*o] = 0;
    return 1;
}

/* pkg_meta.clean_text: undecodable bytes and control characters (a line end aside) dropped,
   white space collapsed to one space, both ends trimmed. */
static inline void pms_ft_clean(const char *in, size_t n, char *out, size_t outsz) {
    const unsigned char *s = (const unsigned char *)in, *e = s + n;
    size_t o = 0;
    int gap = 0;
    out[0] = 0;
    while (s < e) {
        unsigned cp;
        int err;
        s += pms_ft_u8(s, e, &cp, &err);
        if (!(cp == 0x0A || cp >= 0x20) || cp == 0xFFFD) continue;
        if (pms_ft_isspace(cp)) { if (o) gap = 1; continue; }
        if (gap && !pms_ft_put(out, &o, outsz, 0x20)) break;
        gap = 0;
        if (!pms_ft_put(out, &o, outsz, cp)) break;
    }
}

/* Python's str(v).strip() over UTF-8 bytes (an undecodable byte becomes U+FFFD, as it does in
   the text the PC reads). */
static inline void pms_ft_strip(const char *in, size_t n, char *out, size_t outsz) {
    const unsigned char *s = (const unsigned char *)in, *e = s + n, *p = s, *a = NULL, *z = NULL;
    size_t o = 0;
    out[0] = 0;
    while (p < e) {
        unsigned cp;
        int err;
        size_t k = pms_ft_u8(p, e, &cp, &err);
        if (!pms_ft_isspace(cp)) { if (!a) a = p; z = p + k; }
        p += k;
    }
    if (!a) return;
    while (a < z) {
        unsigned cp;
        int err;
        a += pms_ft_u8(a, z, &cp, &err);
        if (!pms_ft_put(out, &o, outsz, cp)) break;
    }
}

/* filetypes._looks_text: no NUL, valid UTF-8 (a character cut at the end of the window is fine)
   and no control character but tab, line ends and form feeds. */
static inline int pms_ft_looks_text(const unsigned char *b, size_t n) {
    const unsigned char *p = b, *e = b + n;
    if (!n || memchr(b, 0, n)) return 0;
    while (p < e) {
        unsigned cp;
        int err;
        size_t k = pms_ft_u8(p, e, &cp, &err);
        if (err == 1) return 0;
        if (err == 2) break;
        if ((cp < 0x20 && !(cp == 0x09 || cp == 0x0A || cp == 0x0D || cp == 0x0B || cp == 0x0C)) ||
            cp == 0x7F) return 0;
        p += k;
    }
    return 1;
}

/* Is the whole buffer valid UTF-8 (CPython's strict decoder)? */
static inline int pms_ft_utf8_ok(const char *b, size_t n) {
    const unsigned char *p = (const unsigned char *)b, *e = p + n;
    while (p < e) {
        unsigned cp;
        int err;
        p += pms_ft_u8(p, e, &cp, &err);
        if (err) return 0;
    }
    return 1;
}

/* ---------------------------------------------------------------------------------------------
 * Names (ASCII rules - a console's file names are what a PC or a phone gave them)
 * ------------------------------------------------------------------------------------------- */
static inline int pms_ft_digit(int c) { return c >= '0' && c <= '9'; }
static inline int pms_ft_upper(int c) { return c >= 'A' && c <= 'Z'; }
static inline int pms_ft_lower(int c) { return c >= 'a' && c <= 'z'; }
static inline int pms_ft_alnum(int c) { return pms_ft_digit(c) || pms_ft_upper(c) || pms_ft_lower(c); }
static inline char pms_ft_lc(char c) { return pms_ft_upper((unsigned char)c) ? (char)(c + 32) : c; }

static inline const char *pms_ft_base(const char *name) {
    const char *b = name ? name : "";
    for (const char *p = b; *p; p++) if (*p == '/' || *p == 0x5C) b = p + 1;
    return b;
}

static inline int pms_ft_eq_ci(const char *a, const char *b) {
    for (; *a && *b; a++, b++) if (pms_ft_lc(*a) != pms_ft_lc(*b)) return 0;
    return *a == *b;
}

static inline int pms_ft_ends_ci(const char *s, const char *suf) {
    size_t n = strlen(s), m = strlen(suf);
    return n >= m && pms_ft_eq_ci(s + n - m, suf);
}

/* A title id at s[i]: four capitals and five digits. */
static inline int pms_ft_tid_at(const char *s, size_t n, size_t i) {
    if (i + 9 > n) return 0;
    for (int k = 0; k < 4; k++) if (!pms_ft_upper((unsigned char)s[i + k])) return 0;
    for (int k = 4; k < 9; k++) if (!pms_ft_digit((unsigned char)s[i + k])) return 0;
    return 1;
}

/* filetypes._tid_in: the first title id not glued to a letter or digit before it, nor a digit
   after it. */
static inline int pms_ft_tid_in(const char *s, char *out, size_t osz) {
    size_t n = strlen(s);
    out[0] = 0;
    for (size_t i = 0; i + 9 <= n; i++) {
        if (i && pms_ft_alnum((unsigned char)s[i - 1])) continue;
        if (!pms_ft_tid_at(s, n, i)) continue;
        if (i + 9 < n && pms_ft_digit((unsigned char)s[i + 9])) continue;
        snprintf(out, osz, "%.9s", s + i);
        return 1;
    }
    return 0;
}

/* -([A-Z]{4}\d{5})_ - the title id inside a content id. */
static inline int pms_ft_tid_in_cid(const char *s, char *out, size_t osz) {
    size_t n = strlen(s);
    out[0] = 0;
    for (size_t i = 0; i + 11 <= n; i++)
        if (s[i] == '-' && pms_ft_tid_at(s, n, i + 1) && s[i + 10] == '_') {
            snprintf(out, osz, "%.9s", s + i + 1);
            return 1;
        }
    return 0;
}

static inline const char *pms_ft_plat_of_tid(const char *tid) {
    if (!strncmp(tid, "PPSA", 4)) return "ps5";
    if (!strncmp(tid, "CUSA", 4)) return "ps4";
    return "";
}

/* filetypes._plat_from_name: ps4 / ps5 from a title id or a tag in a name; both when it names
   both; else "". */
static inline const char *pms_ft_plat_from_name(const char *name) {
    char tid[16];
    int four = 0, five = 0;
    if (pms_ft_tid_in(name, tid, sizeof(tid)) && pms_ft_plat_of_tid(tid)[0])
        return pms_ft_plat_of_tid(tid);
    for (const char *p = name; *p;) {
        if (!pms_ft_alnum((unsigned char)pms_ft_lc(*p))) { p++; continue; }
        const char *q = p;
        while (*q && pms_ft_alnum((unsigned char)pms_ft_lc(*q))) q++;
        size_t n = (size_t)(q - p);
        char tok[12];
        if (n < sizeof(tok)) {
            for (size_t k = 0; k < n; k++) tok[k] = pms_ft_lc(p[k]);
            tok[n] = 0;
            if (!strcmp(tok, "ps4") || !strcmp(tok, "orbis")) four = 1;
            if (!strcmp(tok, "ps5") || !strcmp(tok, "prospero")) five = 1;
        }
        p = q;
    }
    if (four && five) return "both";
    return four ? "ps4" : five ? "ps5" : "";
}

/* `word` in low with no letter a-z touching it on either side. */
static inline int pms_ft_word(const char *low, const char *word) {
    size_t n = strlen(low), w = strlen(word);
    for (size_t i = 0; i + w <= n; i++) {
        if (memcmp(low + i, word, w)) continue;
        if (i && pms_ft_lower((unsigned char)low[i - 1])) continue;
        if (i + w < n && pms_ft_lower((unsigned char)low[i + w])) continue;
        return 1;
    }
    return 0;
}

/* [-_]v(\d{1,2})[-.](\d{2,3})[-.](\d{2,3}) - a version triple in a name. */
static inline int pms_ft_ver_triple(const char *low) {
    size_t n = strlen(low);
    for (size_t i = 0; i + 1 < n; i++) {
        if ((low[i] != '-' && low[i] != '_') || low[i + 1] != 'v') continue;
        size_t j = i + 2, d = 0;
        while (j < n && pms_ft_digit((unsigned char)low[j])) { j++; d++; }
        if (d < 1 || d > 2 || j >= n || (low[j] != '-' && low[j] != '.')) continue;
        j++;
        d = 0;
        while (j < n && pms_ft_digit((unsigned char)low[j])) { j++; d++; }
        if (d < 2 || d > 3 || j >= n || (low[j] != '-' && low[j] != '.')) continue;
        j++;
        d = 0;
        while (j < n && pms_ft_digit((unsigned char)low[j])) { j++; d++; }
        if (d >= 2) return 1;
    }
    return 0;
}

/* filetypes._kind_from_name: an explicit word or a version triple, else a base game. A PS5 title
   id in a name says nothing about the kind. */
static inline const char *pms_ft_kind_from_name(const char *low) {
    if (pms_ft_word(low, "update") || pms_ft_word(low, "patch") || pms_ft_ver_triple(low)) return "update";
    if (pms_ft_word(low, "dlc")) return "dlc";
    return "base";
}

/* ---------------------------------------------------------------------------------------------
 * JSON, as Python's json module reads it (strict), for param.json
 * ------------------------------------------------------------------------------------------- */
static inline const char *pms_ft_jws(const char *p, const char *e) {
    while (p < e && (*p == ' ' || *p == '\t' || *p == '\n' || *p == '\r')) p++;
    return p;
}

static inline int pms_ft_hexv(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

/* Past a string that starts at p ('"'), or NULL. */
static inline const char *pms_ft_jstr(const char *p, const char *e) {
    for (p++; p < e; p++) {
        unsigned char c = (unsigned char)*p;
        if (c == '"') return p + 1;
        if (c < 0x20) return NULL;
        if (c != 0x5C) continue;
        if (p + 1 >= e) return NULL;
        if (p[1] == 'u') {
            if (p + 6 > e) return NULL;
            for (int k = 2; k < 6; k++) if (pms_ft_hexv((unsigned char)p[k]) < 0) return NULL;
            p += 5;
        } else if (p[1] && strchr("\"\\/bfnrt", p[1])) {
            p++;
        } else {
            return NULL;
        }
    }
    return NULL;
}

/* Past a number (Python's scanner: -?(0|[1-9]\d*)(\.\d+)?([eE][-+]?\d+)?), or NULL. *is_int is
   1 when it has neither a fraction nor an exponent. */
static inline const char *pms_ft_jnum(const char *p, const char *e, int *is_int) {
    const char *q = p;
    *is_int = 1;
    if (q < e && *q == '-') { q++; if (q >= e) return NULL; }
    if (q < e && *q >= '1' && *q <= '9') { q++; while (q < e && pms_ft_digit((unsigned char)*q)) q++; }
    else if (q < e && *q == '0') q++;
    else return NULL;
    if (q + 1 < e && *q == '.' && pms_ft_digit((unsigned char)q[1])) {
        *is_int = 0;
        q += 2;
        while (q < e && pms_ft_digit((unsigned char)*q)) q++;
    }
    if (q + 1 < e && (*q == 'e' || *q == 'E')) {
        const char *r = q + 1;
        if (r < e && (*r == '-' || *r == '+')) r++;
        if (r < e && pms_ft_digit((unsigned char)*r)) {
            while (r < e && pms_ft_digit((unsigned char)*r)) r++;
            *is_int = 0;
            q = r;
        }
    }
    return q;
}

/* Past a literal (true false null NaN Infinity -Infinity), or NULL. */
static inline const char *pms_ft_jlit(const char *p, const char *e) {
    static const char *const lits[] = { "true", "false", "null", "NaN", "Infinity", "-Infinity" };
    for (int i = 0; i < 6; i++) {
        size_t n = strlen(lits[i]);
        if ((size_t)(e - p) >= n && !memcmp(p, lits[i], n)) return p + n;
    }
    return NULL;
}

/* Past any one value at p (a scalar: string, number or literal), or NULL. */
static inline const char *pms_ft_jscalar(const char *p, const char *e) {
    int is_int;
    if (p >= e) return NULL;
    if (*p == '"') return pms_ft_jstr(p, e);
    if (*p == '-' && p + 1 < e && p[1] == 'I') return pms_ft_jlit(p, e);
    if (*p == '-' || pms_ft_digit((unsigned char)*p)) return pms_ft_jnum(p, e, &is_int);
    return pms_ft_jlit(p, e);
}

/* pms_ft_jscalar, as Python's json.loads takes it: an integer of more than PMS_FT_INT_DIGITS
   digits (the sign aside) is refused there (CPython's int_max_str_digits), so it is no JSON. */
static inline const char *pms_ft_jscalar_py(const char *p, const char *e) {
    const char *q = pms_ft_jscalar(p, e);
    int is_int = 0;
    if (q && (*p == '-' || pms_ft_digit((unsigned char)*p)) && pms_ft_jnum(p, e, &is_int) == q && is_int &&
        (size_t)(q - p) - (*p == '-') > PMS_FT_INT_DIGITS)
        return NULL;
    return q;
}

/* Is [b, b+n) exactly one JSON value, surrounded by white space only? Iterative, so a deeply
   nested file costs no stack; deeper than PMS_FT_JSON_DEPTH is not JSON to a console. */
static inline int pms_ft_json_ok(const char *b, size_t n) {
    unsigned char stack[PMS_FT_JSON_DEPTH / 8 + 1];
    int depth = 0;
    const char *p = b, *e = b + n;
    memset(stack, 0, sizeof(stack));
    p = pms_ft_jws(p, e);
value:
    if (p >= e) return 0;
    if (*p == '{' || *p == '[') {
        int obj = (*p == '{');
        if (depth >= PMS_FT_JSON_DEPTH) return 0;
        if (obj) stack[depth / 8] |= (unsigned char)(1u << (depth % 8));
        else stack[depth / 8] &= (unsigned char)~(1u << (depth % 8));
        depth++;
        p = pms_ft_jws(p + 1, e);
        if (p < e && *p == (obj ? '}' : ']')) { p++; depth--; goto after; }
        if (obj) goto key;
        goto value;
    }
    p = pms_ft_jscalar_py(p, e);
    if (!p) return 0;
    goto after;
key:
    if (p >= e || *p != '"') return 0;
    p = pms_ft_jstr(p, e);
    if (!p) return 0;
    p = pms_ft_jws(p, e);
    if (p >= e || *p != ':') return 0;
    p = pms_ft_jws(p + 1, e);
    goto value;
after:
    p = pms_ft_jws(p, e);
    if (!depth) return p == e;
    if (p >= e) return 0;
    {
        int obj = (stack[(depth - 1) / 8] >> ((depth - 1) % 8)) & 1;
        if (*p == ',') {
            p = pms_ft_jws(p + 1, e);
            if (obj) goto key;
            goto value;
        }
        if (*p == (obj ? '}' : ']')) { p++; depth--; goto after; }
    }
    return 0;
}

/* Past any one value of a VALID document (objects and arrays included). */
static inline const char *pms_ft_jskip(const char *p, const char *e) {
    int depth = 0;
    do {
        p = pms_ft_jws(p, e);
        if (p >= e) return e;
        if (*p == '{' || *p == '[') { depth++; p++; continue; }
        if (*p == '}' || *p == ']') { depth--; p++; continue; }
        if (*p == ',' || *p == ':') { p++; continue; }
        p = pms_ft_jscalar(p, e);
        if (!p) return e;
    } while (depth > 0);
    return p;
}

/* Is the key string [ks, ke) (its quotes included) `key` (len kl)? Compared as written: an
   escape in a key is not decoded (the PC decodes it - pinned in tools/test_ftype_c.py bounds). */
static inline int pms_ft_jkey_is(const char *ks, const char *ke, const char *key, size_t kl) {
    return (size_t)(ke - ks) == kl + 2 && !memcmp(ks + 1, key, kl);
}

/* The LAST member of the object at obj ('{') whose key is exactly `key` (len kl): Python's dict
   keeps the last of two equal keys. *kpos is its key's opening quote, *vpos its value. */
static inline int pms_ft_jmember(const char *obj, const char *e, const char *key, size_t kl,
                                 const char **kpos, const char **vpos) {
    const char *p = pms_ft_jws(obj + 1, e);
    int found = 0;
    while (p < e && *p == '"') {
        const char *ke = pms_ft_jstr(p, e);
        if (!ke) break;
        const char *v = pms_ft_jws(ke, e);
        if (v >= e || *v != ':') break;
        v = pms_ft_jws(v + 1, e);
        if (pms_ft_jkey_is(p, ke, key, kl)) { *kpos = p; *vpos = v; found = 1; }
        p = pms_ft_jws(pms_ft_jskip(v, e), e);
        if (p < e && *p == ',') p = pms_ft_jws(p + 1, e);
        else break;
    }
    return found;
}

/* A JSON string's body [vs, ve): decoded by the host's json_str_after when it is valid JSON (what
   Python's json.loads takes), else as it stands - the PC keeps such a string raw. */
static inline void pms_ft_jdecode(const char *vs, const char *ve, char *out, size_t osz) {
    size_t n = (size_t)(ve - vs);
    char *t = (char *)malloc(n + 8);
    out[0] = 0;
    if (!t) return;
    memcpy(t, "\"v\":\"", 5);
    memcpy(t + 5, vs, n);
    t[n + 5] = '"';
    t[n + 6] = 0;
    if (pms_ft_jstr(t + 4, t + n + 6) == t + n + 6) {
        json_str_after(t, "v", out, osz);
    } else {
        size_t k = n < osz ? n : osz - 1;
        while (k && k < n && ((unsigned char)vs[k] & 0xC0) == 0x80) k--;
        memcpy(out, vs, k);
        out[k] = 0;
    }
    free(t);
}

/* How a JSON string is held once decoded (pms_ft_jdup). */
#define PMS_FT_TXT_RAW   0                 /* as decoded (a language name) */
#define PMS_FT_TXT_STRIP 1                 /* Python's strip(): an id, a version, a firmware */
#define PMS_FT_TXT_CLEAN 2                 /* pkg_meta.clean_text: a title */

/* A JSON string's body [vs, ve), WHOLE - never cut before it is stripped or cleaned, so white
   space before a value or a long value reads as the PC reads it: decoded (pms_ft_jdecode; that
   never lengthens a JSON string), then held as `how` says. A malloc'ed string the caller frees;
   NULL only when memory runs out (read as ""). */
static inline char *pms_ft_jdup(const char *vs, const char *ve, int how) {
    size_t n = (size_t)(ve - vs), dn, on;
    char *d = (char *)malloc(n + 8), *o;
    if (!d) return NULL;
    pms_ft_jdecode(vs, ve, d, n + 8);
    if (how == PMS_FT_TXT_RAW) return d;
    dn = strlen(d);
    on = 3 * dn + 8;                       /* strip() turns an undecodable byte into U+FFFD */
    o = (char *)malloc(on);
    if (o) {
        if (how == PMS_FT_TXT_CLEAN) pms_ft_clean(d, dn, o, on);
        else pms_ft_strip(d, dn, o, on);
    }
    free(d);
    return o;
}

/* 1 when the JSON string body [vs, ve) - its closing quote at ve - is one the host decodes (valid
   JSON, as pms_ft_jdecode decides) and holds the escape \u0000: json_str_after's C string ends
   there, while the PC's string goes on with a NUL in it. An escaped backslash is skipped as a pair,
   so the text \\u0000 is no NUL. */
static inline int pms_ft_jnul(const char *vs, const char *ve) {
    if (pms_ft_jstr(vs - 1, ve + 1) != ve + 1) return 0;
    for (const char *p = vs; p < ve; p++) {
        if (*p != 0x5C) continue;
        if (p[1] == 'u' && !memcmp(p + 2, "0000", 4)) return 1;
        p += p[1] == 'u' ? 5 : 1;
    }
    return 0;
}

/* pms_ft_jnul for a member's value (vpos at its opening quote); 0 when it is no string. */
static inline int pms_ft_jnul_at(const char *vpos, const char *e) {
    const char *z;
    if (*vpos != '"' || (z = pms_ft_jstr(vpos, e)) == NULL) return 0;
    return pms_ft_jnul(vpos + 1, z - 1);
}

/* A string member's value (vpos at its opening quote), whole, as `how` says; NULL when it is no
   string (or memory runs out). */
static inline char *pms_ft_jget(const char *vpos, const char *e, int how) {
    const char *z;
    if (*vpos != '"' || (z = pms_ft_jstr(vpos, e)) == NULL) return NULL;
    return pms_ft_jdup(vpos + 1, z - 1, how);
}

/* Python's str() of a JSON number that is an integer: the literal ("-0" is "0"). */
static inline void pms_ft_jint_text(const char *v, const char *e, char *out, size_t osz) {
    int is_int;
    const char *q = pms_ft_jnum(v, e, &is_int);
    out[0] = 0;
    if (!q || !is_int) return;                     /* a float: the PC prints Python's float */
    if (q - v == 2 && v[0] == '-' && v[1] == '0') { snprintf(out, osz, "0"); return; }
    snprintf(out, osz, "%.*s", (int)(q - v), v);
}

/* A whole text kept in a fact field; with cid_tid (16 bytes) also the title id inside the WHOLE
   text, as filetypes looks for it in a content id (-([A-Z]{4}\d{5})_) - before any cut. */
static inline void pms_ft_keep(const char *t, char *out, size_t osz, char *cid_tid) {
    pms_ft_cpy(out, osz, t);
    if (cid_tid) pms_ft_tid_in_cid(t, cid_tid, 16);
}

/* pkg_meta._pj_str for a member: a string stripped (whole), an integer as its digits, anything
   else "" - kept to osz; cid_tid as pms_ft_keep. */
static inline void pms_ft_jtext(const char *vpos, const char *e, char *out, size_t osz, char *cid_tid) {
    out[0] = 0;
    if (cid_tid) cid_tid[0] = 0;
    if (*vpos == '"') {
        char *t = pms_ft_jget(vpos, e, PMS_FT_TXT_STRIP);
        if (t) pms_ft_keep(t, out, osz, cid_tid);
        free(t);
    } else if (*vpos == '-' || pms_ft_digit((unsigned char)*vpos)) {
        pms_ft_jint_text(vpos, e, out, osz);       /* digits only: no title id in them */
    }
}

/* Past Python's white space (\s: str.isspace) in UTF-8. */
static inline const char *pms_ft_uws(const char *p, const char *e) {
    while (p < e) {
        unsigned cp;
        int err;
        size_t k = pms_ft_u8((const unsigned char *)p, (const unsigned char *)e, &cp, &err);
        if (err || !pms_ft_isspace(cp)) break;
        p += k;
    }
    return p;
}

/* The PC's field-by-field reading of a param.json that is not a JSON object (pkg_meta._pj_string,
   the regex "key"\s*:\s*"((?:[^"\\]|\\.)*)" ): the first `"key"` followed by white space, a colon,
   white space and a whole string. 1 when found, with *text its value, whole, as `how` says
   (pms_ft_jdup: the caller frees it; NULL only when memory runs out), and *nul (when asked)
   pms_ft_jnul's answer for it. */
static inline int pms_ft_jfirst(const char *b, const char *e, const char *key, int how, char **text,
                                int *nul) {
    char pat[64];
    int n = snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *p = b;
    *text = NULL;
    if (nul) *nul = 0;
    if (n <= 0 || n >= (int)sizeof(pat)) return 0;
    while ((p = pms_ft_find(p, e, pat, (size_t)n)) != NULL) {
        const char *q = pms_ft_uws(p + n, e), *r;
        p++;
        if (q >= e || *q != ':') continue;
        q = pms_ft_uws(q + 1, e);
        if (q >= e || *q != '"') continue;
        for (r = q + 1; r < e && *r != '"';) {
            if (*r != 0x5C) { r++; continue; }
            if (r + 1 >= e || r[1] == 0x0A) break;           /* "\\." never takes a line end */
            r += 2;
        }
        if (r >= e || *r != '"') continue;
        *text = pms_ft_jdup(q + 1, r, how);
        if (nul) *nul = pms_ft_jnul(q + 1, r);
        return 1;
    }
    return 0;
}

/* pkg_meta.firmware_from_param_json over the WHOLE text of a value, s[0..len): "0x1240000000000000"
   or a decimal -> "12.40" (the top byte, then the next, in hex - of the number modulo 2^64, which
   are the same two bytes as Python's); "" when it is not a number, is negative, or is a decimal
   of more than PMS_FT_INT_DIGITS digits (Python's int() refuses it). Python's int() rules: an
   optional sign before a decimal, one underscore between digits (and one after "0x"). */
static inline void pms_ft_fw(const char *s, size_t len, char *out, size_t osz) {
    const char *p = s, *e = s + len;
    unsigned long long n = 0;
    size_t digits = 0;
    int neg = 0, nonzero = 0, hex = (len >= 2 && s[0] == '0' && (s[1] == 'x' || s[1] == 'X'));
    out[0] = 0;
    if (hex) {
        p += 2;
        if (p < e && *p == '_') p++;
    } else if (p < e && (*p == '+' || *p == '-')) {
        neg = (*p == '-');
        p++;
    }
    for (; p < e; p++) {
        int d = hex ? pms_ft_hexv((unsigned char)*p) : (pms_ft_digit((unsigned char)*p) ? *p - '0' : -1);
        if (d >= 0) {
            n = n * (hex ? 16u : 10u) + (unsigned)d;
            if (d) nonzero = 1;
            digits++;
            continue;
        }
        if (*p == '_' && digits && p + 1 < e && (hex ? pms_ft_hexv((unsigned char)p[1]) >= 0
                                                     : pms_ft_digit((unsigned char)p[1]))) continue;
        break;
    }
    if (p < e || !digits || (neg && nonzero) || (!hex && digits > PMS_FT_INT_DIGITS)) return;
    snprintf(out, osz, "%x.%02x", (unsigned)((n >> 56) & 0xFF), (unsigned)((n >> 48) & 0xFF));
}

/* pms_ft_fw over a whole text, freed after (NULL: memory ran out, read as no number). */
static inline void pms_ft_fw_text(char *t, char *out, size_t osz) {
    out[0] = 0;
    if (t) pms_ft_fw(t, strlen(t), out, osz);
    free(t);
}

typedef struct {
    int  nonempty;                 /* pkg_meta: `if not pj` is false */
    char title_id[PMS_FT_TID_MAX], content_id[PMS_FT_CID_MAX];
    char content_version[PMS_FT_VER_MAX], master_version[PMS_FT_VER_MAX];
    char origin_version[PMS_FT_VER_MAX], fw[8], title[PMS_FT_TITLE_MAX];
    char cid_tid[16];              /* the title id inside the WHOLE contentId */
    unsigned cut;                  /* PMS_FT_CUT_*: the values \u0000 ended */
} pms_ft_pj_t;

/* The title as pkg_meta.title_from_param_json picks it, from the object at lp. */
static inline int pms_ft_pj_lang_title(const char *lp, const char *e, const char *lang, size_t ll,
                                       pms_ft_pj_t *pj) {
    const char *kp, *vp, *tk, *tv;
    char *t;
    if (!pms_ft_jmember(lp, e, lang, ll, &kp, &vp) || *vp != '{') return 0;
    if (!pms_ft_jmember(vp, e, "titleName", 9, &tk, &tv)) return 0;
    if ((t = pms_ft_jget(tv, e, PMS_FT_TXT_CLEAN)) == NULL) return 0;
    pms_ft_cpy(pj->title, sizeof(pj->title), t);
    free(t);
    return pj->title[0] != 0;
}

/* pkg_meta.param_json_from_bytes + the facts parse_pkg takes from it. b holds n bytes and room
   for a NUL after them; it is changed in place (its NUL bytes removed, as the PC removes them).
   Every value is read whole (pms_ft_jdup) before it is decided on or kept. */
static inline void pms_ft_param_json(char *b, size_t n, pms_ft_pj_t *pj) {
    char *t;
    int nul;
    size_t w = 0;
    memset(pj, 0, sizeof(*pj));
    for (size_t r = 0; r < n; r++) if (b[r]) b[w++] = b[r];
    b[w] = 0;
    n = w;
    if (n >= 3 && (unsigned char)b[0] == 0xEF && (unsigned char)b[1] == 0xBB && (unsigned char)b[2] == 0xBF) {
        b += 3;
        n -= 3;
    }
    const char *e = b + n, *top = pms_ft_jws(b, e);
    if (pms_ft_utf8_ok(b, n) && pms_ft_json_ok(b, n) && top < e && *top == '{') {
        const char *kp, *vp;
        pj->nonempty = (*pms_ft_jws(top + 1, e) == '"');
        if (pms_ft_jmember(top, e, "titleId", 7, &kp, &vp)) {
            pms_ft_jtext(vp, e, pj->title_id, sizeof(pj->title_id), NULL);
            if (pms_ft_jnul_at(vp, e)) pj->cut |= PMS_FT_CUT_TID;
        }
        if (pms_ft_jmember(top, e, "contentId", 9, &kp, &vp))
            pms_ft_jtext(vp, e, pj->content_id, sizeof(pj->content_id), pj->cid_tid);
        if (pms_ft_jmember(top, e, "contentVersion", 14, &kp, &vp)) {
            pms_ft_jtext(vp, e, pj->content_version, sizeof(pj->content_version), NULL);
            if (pms_ft_jnul_at(vp, e)) pj->cut |= PMS_FT_CUT_CV;
        }
        if (pms_ft_jmember(top, e, "masterVersion", 13, &kp, &vp))
            pms_ft_jtext(vp, e, pj->master_version, sizeof(pj->master_version), NULL);
        if (pms_ft_jmember(top, e, "originContentVersion", 20, &kp, &vp)) {
            pms_ft_jtext(vp, e, pj->origin_version, sizeof(pj->origin_version), NULL);
            if (pms_ft_jnul_at(vp, e)) pj->cut |= PMS_FT_CUT_ORIGIN;
        }
        if (pms_ft_jmember(top, e, "requiredSystemSoftwareVersion", 29, &kp, &vp)) {
            int is_int = 0;
            const char *q;
            if (*vp == '"')
                pms_ft_fw_text(pms_ft_jget(vp, e, PMS_FT_TXT_STRIP), pj->fw, sizeof(pj->fw));
            else if ((*vp == '-' || pms_ft_digit((unsigned char)*vp)) &&
                     (q = pms_ft_jnum(vp, e, &is_int)) != NULL && is_int)
                pms_ft_fw(vp, (size_t)(q - vp), pj->fw, sizeof(pj->fw));   /* the literal, whole */
        }
        /* localizedParameters[defaultLanguage], then en-US, then the first language that has
           a titleName (in the order the keys first appear), then a top-level titleName */
        if (pms_ft_jmember(top, e, "localizedParameters", 19, &kp, &vp) && *vp == '{') {
            const char *lp = vp, *dk, *dv;
            char *dl = NULL;                       /* the language, whole, as decoded */
            if (pms_ft_jmember(lp, e, "defaultLanguage", 15, &dk, &dv))
                dl = pms_ft_jget(dv, e, PMS_FT_TXT_RAW);
            if (dl && dl[0]) pms_ft_pj_lang_title(lp, e, dl, strlen(dl), pj);
            free(dl);
            if (!pj->title[0]) pms_ft_pj_lang_title(lp, e, "en-US", 5, pj);
            const char *p = pms_ft_jws(lp + 1, e);
            while (!pj->title[0] && p < e && *p == '"') {
                const char *ke = pms_ft_jstr(p, e);
                if (!ke) break;
                const char *v = pms_ft_jws(pms_ft_jws(ke, e) + 1, e);
                /* a key seen before was already tried, with the value of its last copy */
                int seen = 0;
                for (const char *q = pms_ft_jws(lp + 1, e); q < p && *q == '"';) {
                    const char *qe = pms_ft_jstr(q, e);
                    if (!qe) break;
                    if (qe - q == ke - p && !memcmp(q, p, (size_t)(ke - p))) { seen = 1; break; }
                    q = pms_ft_jws(pms_ft_jskip(pms_ft_jws(pms_ft_jws(qe, e) + 1, e), e), e);
                    if (q < e && *q == ',') q = pms_ft_jws(q + 1, e);
                    else break;
                }
                if (!seen && (size_t)(ke - p) >= 2)
                    pms_ft_pj_lang_title(lp, e, p + 1, (size_t)(ke - p) - 2, pj);
                p = pms_ft_jws(pms_ft_jskip(v, e), e);
                if (p < e && *p == ',') p = pms_ft_jws(p + 1, e);
                else break;
            }
        }
        if (!pj->title[0] && pms_ft_jmember(top, e, "titleName", 9, &kp, &vp) &&
            (t = pms_ft_jget(vp, e, PMS_FT_TXT_CLEAN)) != NULL) {
            pms_ft_cpy(pj->title, sizeof(pj->title), t);
            free(t);
        }
        return;
    }
    /* Not a JSON object: the string fields it holds, read one by one (first of each). */
    if (pms_ft_jfirst(b, e, "titleId", PMS_FT_TXT_STRIP, &t, &nul)) {
        pj->nonempty = 1;
        if (t) pms_ft_keep(t, pj->title_id, sizeof(pj->title_id), NULL);
        if (nul) pj->cut |= PMS_FT_CUT_TID;
        free(t);
    }
    if (pms_ft_jfirst(b, e, "contentId", PMS_FT_TXT_STRIP, &t, NULL)) {
        pj->nonempty = 1;
        if (t) pms_ft_keep(t, pj->content_id, sizeof(pj->content_id), pj->cid_tid);
        free(t);
    }
    if (pms_ft_jfirst(b, e, "contentVersion", PMS_FT_TXT_STRIP, &t, &nul)) {
        pj->nonempty = 1;
        if (t) pms_ft_keep(t, pj->content_version, sizeof(pj->content_version), NULL);
        if (nul) pj->cut |= PMS_FT_CUT_CV;
        free(t);
    }
    if (pms_ft_jfirst(b, e, "masterVersion", PMS_FT_TXT_STRIP, &t, NULL)) {
        pj->nonempty = 1;
        if (t) pms_ft_keep(t, pj->master_version, sizeof(pj->master_version), NULL);
        free(t);
    }
    if (pms_ft_jfirst(b, e, "titleName", PMS_FT_TXT_CLEAN, &t, NULL)) {
        pj->nonempty = 1;
        if (t) pms_ft_keep(t, pj->title, sizeof(pj->title), NULL);
        free(t);
    }
    if (pms_ft_jfirst(b, e, "originContentVersion", PMS_FT_TXT_STRIP, &t, &nul)) {
        pj->nonempty = 1;
        if (t) pms_ft_keep(t, pj->origin_version, sizeof(pj->origin_version), NULL);
        if (nul) pj->cut |= PMS_FT_CUT_ORIGIN;
        free(t);
    }
    if (pms_ft_jfirst(b, e, "requiredSystemSoftwareVersion", PMS_FT_TXT_STRIP, &t, NULL)) {
        pj->nonempty = 1;
        pms_ft_fw_text(t, pj->fw, sizeof(pj->fw));
    }
}

/* ---------------------------------------------------------------------------------------------
 * param.sfo (PS4), as pkg_meta.parse_sfo reads it
 * ------------------------------------------------------------------------------------------- */
typedef struct {
    int      have, is_int;
    unsigned ival;
    char     s[PMS_FT_TITLE_MAX];
} pms_ft_sfo_val_t;

typedef struct {
    int nkeys;                      /* keys read; 0 = the PC's empty dict */
    pms_ft_sfo_val_t title_id, content_id, title, title00, app_ver, version, category;
    char cid_tid[16];               /* the title id inside the WHOLE CONTENT_ID (s keeps 383 bytes) */
} pms_ft_sfo_t;

static inline int pms_ft_sfo_true(const pms_ft_sfo_val_t *v) {
    return v->have && (v->is_int ? v->ival != 0 : v->s[0] != 0);
}

/* filetypes._s of a value: the cleaned text, or an integer's digits. */
static inline void pms_ft_sfo_text(const pms_ft_sfo_val_t *v, char *out, size_t osz) {
    out[0] = 0;
    if (!v->have) return;
    if (v->is_int) snprintf(out, osz, "%u", v->ival);
    else pms_ft_strip(v->s, strlen(v->s), out, osz);
}

static inline void pms_ft_param_sfo(const unsigned char *b, size_t n, pms_ft_sfo_t *sf) {
    memset(sf, 0, sizeof(*sf));
    if (n < 4 || memcmp(b, "\0PSF", 4) || n < 20) return;
    unsigned long long key_tbl = pms_ft_le32(b + 8), data_tbl = pms_ft_le32(b + 12);
    unsigned long long cnt = pms_ft_le32(b + 16);
    for (unsigned long long i = 0; i < cnt; i++) {
        unsigned long long base = 0x14 + i * 16;
        if (base + 16 > n) break;
        const unsigned char *rec = b + base;
        unsigned long long ko = pms_ft_le16(rec), fmt = pms_ft_le16(rec + 2);
        unsigned long long ln = pms_ft_le32(rec + 4), dofs = pms_ft_le32(rec + 12);
        unsigned long long ks = key_tbl + ko;
        if (ks >= n) continue;
        const unsigned char *kz = (const unsigned char *)memchr(b + ks, 0, (size_t)(n - ks));
        if (!kz) continue;
        size_t kl = (size_t)(kz - (b + ks));
        const char *k = (const char *)(b + ks);
        pms_ft_sfo_val_t *v = NULL;
#define PMS_FT_SFO_KEY(name, field) \
        if (kl == sizeof(name) - 1 && !memcmp(k, name, kl)) v = &sf->field;
        PMS_FT_SFO_KEY("TITLE_ID", title_id)
        PMS_FT_SFO_KEY("CONTENT_ID", content_id)
        PMS_FT_SFO_KEY("TITLE", title)
        PMS_FT_SFO_KEY("TITLE_00", title00)
        PMS_FT_SFO_KEY("APP_VER", app_ver)
        PMS_FT_SFO_KEY("VERSION", version)
        PMS_FT_SFO_KEY("CATEGORY", category)
#undef PMS_FT_SFO_KEY
        sf->nkeys++;
        if (!v) continue;
        unsigned long long ds = data_tbl + dofs, de = ds + ln;
        if (ds > n) ds = n;
        if (de > n) de = n;
        if (de < ds) de = ds;
        v->have = 1;
        if (v == &sf->content_id) sf->cid_tid[0] = 0;   /* the last CONTENT_ID decides */
        if (fmt == 0x0404) {
            v->is_int = 1;
            v->ival = (de - ds >= 4) ? pms_ft_le32(b + ds) : 0;
            v->s[0] = 0;
        } else {
            const unsigned char *z = (const unsigned char *)memchr(b + ds, 0, (size_t)(de - ds));
            size_t sl = z ? (size_t)(z - (b + ds)) : (size_t)(de - ds);
            v->is_int = 0;
            pms_ft_clean((const char *)(b + ds), sl, v->s, sizeof(v->s));
            if (v == &sf->content_id) {
                /* the title id inside it is looked for in the whole cleaned text (clean never
                   lengthens it), not in the 383 bytes s keeps */
                char *w = (char *)malloc(sl + 8);
                if (w) {
                    pms_ft_clean((const char *)(b + ds), sl, w, sl + 8);
                    pms_ft_tid_in_cid(w, sf->cid_tid, sizeof(sf->cid_tid));
                    free(w);
                }
            }
        }
    }
}

/* ---------------------------------------------------------------------------------------------
 * pms_pkg_facts - the A1 header reader
 * ------------------------------------------------------------------------------------------- */
typedef struct {
    unsigned char buf[PMS_FT_PARAM_CAP + 1];
    union { pms_ft_pj_t pj; pms_ft_sfo_t sfo; } u;
    pms_ft_pj_t origin;
} pms_ft_param_t;

/* One entry's bytes (at most PMS_FT_PARAM_CAP) into p->buf; the count read. */
static inline size_t pms_ft_entry(int fd, long long size, unsigned long long off, unsigned esz,
                                  pms_ft_param_t *p) {
    size_t want = esz < (unsigned)PMS_FT_PARAM_CAP ? (size_t)esz : (size_t)PMS_FT_PARAM_CAP;
    size_t got = pms_ft_read(fd, size, off, p->buf, want);
    p->buf[got] = 0;
    return got;
}

/* The package's facts from its header. 1 when the CNT was read (the PC's read_header gave a
   header); 0 otherwise, with whatever the wrapper said (wrapper, truncated). Never reads more than
   0x60 + 0x430 + 4096 x 32 bytes and two param files of 64 KiB, and allocates only the param
   buffer, freed before it returns. */
static inline int pms_pkg_facts(int fd, long long size, pms_pkg_facts_t *out) {
    unsigned char head[0x60], cnt[PMS_FT_CNT_LEN];
    unsigned long long ent[3][2] = {{0, 0}, {0, 0}, {0, 0}};   /* 0x1000, 0x2000, 0x2100 */
    int have[3] = {0, 0, 0};
    memset(out, 0, sizeof(*out));
    out->fake = -1;
    out->layout_ok = -1;
    if (size < 0) size = 0;
    size_t nh = pms_ft_read(fd, size, 0, head, sizeof(head));
    if (nh < 4) return 0;
    unsigned magic = pms_ft_be32(head);
    if (magic == PMS_FT_MAGIC_CNT) snprintf(out->wrapper, sizeof(out->wrapper), "cnt");
    else if (magic == PMS_FT_MAGIC_FIH) snprintf(out->wrapper, sizeof(out->wrapper), "fih");
    else if (magic == PMS_FT_MAGIC_LIH) snprintf(out->wrapper, sizeof(out->wrapper), "lih");
    else return 0;
    int is_cnt = (magic == PMS_FT_MAGIC_CNT), is_fih = (magic == PMS_FT_MAGIC_FIH);
    unsigned long long base = 0;
    if (is_cnt) {
        out->wrapper_ok = 1;
    } else if (nh >= 8) {
        unsigned fmt = pms_ft_le16(head + 6);
        if (is_fih && fmt == 3 && nh >= 0x60) {
            unsigned long long a = pms_ft_le64(head + 0x10), b = pms_ft_le64(head + 0x18);
            base = pms_ft_le64(head + 0x58);
            out->wrapper_ok = 1;
            out->fake = head[5] == 0x00;
            out->layout_ok = (a + b >= a) && base == a + b;
        } else if (!is_fih && fmt == 1 && nh >= 0x38) {
            base = pms_ft_le64(head + 0x30);
            out->lih_len = pms_ft_le64(head + 0x18);
            out->wrapper_ok = 1;
        }
    }
    out->cnt_base = base;
    if (!is_cnt) snprintf(out->platform, sizeof(out->platform), "PS5");
    if (!is_cnt && !is_fih) snprintf(out->kind, sizeof(out->kind), "update");

    /* ---- the CNT: where the wrapper says, inside the file, and really a CNT ---- */
    if (out->wrapper_ok && (unsigned long long)size >= PMS_FT_CNT_LEN &&
        base <= (unsigned long long)size - PMS_FT_CNT_LEN &&
        pms_ft_read(fd, size, base, cnt, sizeof(cnt)) == sizeof(cnt) &&
        pms_ft_be32(cnt) == PMS_FT_MAGIC_CNT && pms_ft_be32(cnt + 0x10) <= PMS_FT_MAX_ENTRIES) {
        out->header_ok = 1;
        out->entry_count = pms_ft_be32(cnt + 0x10);
        out->table_off = pms_ft_be32(cnt + 0x18);
        out->content_type = pms_ft_be32(cnt + 0x74);
        out->content_flags = pms_ft_be32(cnt + 0x78);
        out->body_end = pms_ft_be64(cnt + 0x428);
        if (is_fih && base < out->body_end && out->body_end <= (unsigned long long)size)
            out->install_size = (long long)out->body_end;
        /* the content id: 36 bytes, NUL-trimmed, read as ASCII (anything else is U+FFFD) */
        size_t o = 0;
        out->cnt_content_id[0] = 0;
        for (int i = 0; i < 36 && cnt[0x40 + i]; i++)
            if (!pms_ft_put(out->cnt_content_id, &o, sizeof(out->cnt_content_id),
                            cnt[0x40 + i] < 0x80 ? cnt[0x40 + i] : 0xFFFD)) break;
        /* the entry table, one 32-byte row at a time; the first row of an id that fits the file */
        unsigned rows = out->entry_count < PMS_FT_TABLE_ROWS ? out->entry_count : PMS_FT_TABLE_ROWS;
        int want = is_cnt ? 1 : (is_fih ? 1 : 2);
        int found = 0;
        for (unsigned i = 0; i < rows && found < want; i++) {
            unsigned char row[32];
            if (pms_ft_read(fd, size, base + out->table_off + 32ULL * i, row, 32) < 32) break;
            unsigned id = pms_ft_be32(row), eoff = pms_ft_be32(row + 16), esz = pms_ft_be32(row + 20);
            int slot = id == 0x1000 ? 0 : id == 0x2000 ? 1 : id == 0x2100 ? 2 : -1;
            if (slot < 0 || have[slot] || (is_cnt ? slot != 0 : slot == 0) || (is_fih && slot == 2)) continue;
            if (base + eoff + esz > (unsigned long long)size) continue;
            ent[slot][0] = base + eoff;
            ent[slot][1] = esz;
            have[slot] = 1;
            found++;
        }
        out->truncated = is_cnt ? 0 : is_fih ? out->body_end > (unsigned long long)size
                                             : out->lih_len > (unsigned long long)size;
        if (is_cnt) {
            unsigned long long po = pms_ft_be64(cnt + 0x410), ps = pms_ft_be64(cnt + 0x418);
            out->truncated = po > 0 && ps > 0 &&
                             (ps > (unsigned long long)size || po > (unsigned long long)size - ps);
        }
    } else {
        /* filetypes._cut_short: the header cannot be read, but the file's own first bytes say it
           runs past the end - the usual partial download */
        if (is_cnt) {
            unsigned char t[16];
            if (pms_ft_read(fd, size, 0x410, t, 16) == 16) {
                unsigned long long po = pms_ft_be64(t), ps = pms_ft_be64(t + 8);
                out->truncated = po > 0 && ps > 0 &&
                                 (ps > (unsigned long long)size || po > (unsigned long long)size - ps);
            }
        } else if (is_fih) {
            out->truncated = out->wrapper_ok && out->layout_ok == 1 && base > 0 &&
                             ((unsigned long long)size < PMS_FT_CNT_LEN ||
                              base > (unsigned long long)size - PMS_FT_CNT_LEN);
        } else {
            out->truncated = out->wrapper_ok && out->lih_len > (unsigned long long)size;
        }
        return 0;
    }

    /* ---- the param file ---- */
    /* cid_tid: the title id inside the content id the facts take, looked for in the WHOLE id
       (the CNT's own is 36 characters; a param file's is read whole) - before cid is cut */
    char cid[PMS_FT_CID_MAX], tid[PMS_FT_TID_MAX], cid_tid[16], tmp[PMS_FT_TITLE_MAX];
    pms_ft_strip(out->cnt_content_id, strlen(out->cnt_content_id), cid, sizeof(cid));
    pms_ft_tid_in_cid(cid, cid_tid, sizeof(cid_tid));
    pms_ft_param_t *p = (have[0] || have[1] || have[2]) ? (pms_ft_param_t *)malloc(sizeof(*p)) : NULL;
    tid[0] = 0;
    if (is_cnt) {
        if (p) {
            size_t got = pms_ft_entry(fd, size, ent[0][0], (unsigned)ent[0][1], p);
            out->param_found = 1;
            pms_ft_param_sfo(p->buf, got, &p->u.sfo);
            pms_ft_sfo_t *sf = &p->u.sfo;
            out->param_ok = sf->nkeys > 0;
            pms_ft_sfo_text(&sf->content_id, tmp, sizeof(tmp));
            if (tmp[0]) {
                pms_ft_cpy(cid, sizeof(cid), tmp);
                pms_ft_cpy(cid_tid, sizeof(cid_tid), sf->cid_tid);
            }
            pms_ft_sfo_text(&sf->title_id, tid, sizeof(tid));
            pms_ft_sfo_text(pms_ft_sfo_true(&sf->title) ? &sf->title : &sf->title00, out->title,
                            sizeof(out->title));
            pms_ft_sfo_text(pms_ft_sfo_true(&sf->app_ver) ? &sf->app_ver : &sf->version, out->version,
                            sizeof(out->version));
            if (out->param_ok) {
                pms_ft_sfo_text(&sf->category, out->category, sizeof(out->category));
                char c0 = pms_ft_lc(out->category[0]), c1 = c0 ? pms_ft_lc(out->category[1]) : 0;
                pms_ft_cpy(out->kind, sizeof(out->kind),
                         (c0 == 'g' && c1 == 'p') ? "update" : (c0 == 'a' && c1 == 'c') ? "dlc" : "base");
            }
        }
    } else {
        if (p && have[1]) {
            size_t got = pms_ft_entry(fd, size, ent[1][0], (unsigned)ent[1][1], p);
            out->param_found = 1;
            pms_ft_param_json((char *)p->buf, got, &p->u.pj);
            pms_ft_pj_t *pj = &p->u.pj;
            out->param_ok = pj->nonempty;
            if (pj->content_id[0]) {
                pms_ft_cpy(cid, sizeof(cid), pj->content_id);
                pms_ft_cpy(cid_tid, sizeof(cid_tid), pj->cid_tid);
            }
            pms_ft_cpy(tid, sizeof(tid), pj->title_id);
            out->cut |= pj->cut & PMS_FT_CUT_TID;
            pms_ft_cpy(out->title, sizeof(out->title), pj->title);
            pms_ft_cpy(out->version, sizeof(out->version),
                     pj->content_version[0] ? pj->content_version : pj->master_version);
            pms_ft_cpy(out->required_fw, sizeof(out->required_fw), pj->fw);
            if (!is_fih) {
                pms_ft_cpy(out->origin_version, sizeof(out->origin_version), pj->origin_version);
                out->cut |= pj->cut & PMS_FT_CUT_ORIGIN;
            }
        }
        /* an update's origin: its param.json's originContentVersion, else the contentVersion of its
           origin-param.json (0x2100) - read even when param.json itself is missing, as the PC does */
        if (!is_fih && p && !out->origin_version[0] && have[2]) {
            size_t got = pms_ft_entry(fd, size, ent[2][0], (unsigned)ent[2][1], p);
            pms_ft_param_json((char *)p->buf, got, &p->origin);
            pms_ft_cpy(out->origin_version, sizeof(out->origin_version), p->origin.content_version);
            if (p->origin.cut & PMS_FT_CUT_CV) out->cut |= PMS_FT_CUT_ORIGIN;
        }
        const char *k = "base";
        if (!is_fih) k = "update";
        else if ((out->content_flags & PMS_FT_PATCH_FLAGS) &&
                 !(out->content_type == PMS_FT_CT_PS5_APP && (out->content_flags & PMS_FT_APP_NOT_PATCH)))
            k = "update";
        else if (out->content_type == 0x1B || out->content_type == 0x1C || out->content_type == 0x21)
            k = "dlc";
        pms_ft_cpy(out->kind, sizeof(out->kind), k);
        pms_ft_cpy(out->category, sizeof(out->category),
                 !strcmp(k, "update") ? "gp" : !strcmp(k, "dlc") ? "ac" : "gd");
    }
    free(p);
    pms_ft_cpy(out->content_id, sizeof(out->content_id), cid);
    if (!tid[0]) pms_ft_cpy(tid, sizeof(tid), cid_tid);
    for (char *q = tid; *q; q++) if (pms_ft_lower((unsigned char)*q)) *q = (char)(*q - 32);
    pms_ft_cpy(out->title_id, sizeof(out->title_id), tid);
    if (is_cnt) pms_ft_cpy(out->platform, sizeof(out->platform),
                         !strncmp(out->title_id, "PPSA", 4) ? "PS5" : "PS4");
    return 1;
}

/* ---------------------------------------------------------------------------------------------
 * The other three probes
 * ------------------------------------------------------------------------------------------- */

/* B3: .ffpfsc's magic over the first n bytes of a file - a PFS superblock (LE u64 @8 ==
   PMS_FT_PFS_MAGIC; the version u64 @0 is not looked at) or "PFSC" @0. Measured on a real PS5:
   every .ffpfsc there is a PFS superblock. filetypes.pfsc_head_ok, the page's ftPfscOk. */
static inline int pms_ft_pfsc_ok(const unsigned char *b, size_t n) {
    return (n >= 4 && !memcmp(b, "PFSC", 4)) || (n >= 16 && pms_ft_le64(b + 8) == PMS_FT_PFS_MAGIC);
}

/* B3: does a mount image carry its format's magic? 1 / 0; -1 when ext is not a mount image. */
static inline int pms_image_magic_ok(const char *ext, int fd) {
    unsigned char b[16];
    const char *x = ext ? ext : "";
    if (*x == '.') x++;
    if (pms_ft_eq_ci(x, "ffpfsc")) {
        ssize_t n = pread(fd, b, sizeof(b), 0);
        return n > 0 && pms_ft_pfsc_ok(b, (size_t)n);
    }
    if (pms_ft_eq_ci(x, "ffpfs"))
        return pread(fd, b, 8, 8) == 8 && pms_ft_le64(b) == PMS_FT_PFS_MAGIC;
    if (pms_ft_eq_ci(x, "ffpkg"))
        return pread(fd, b, 4, PMS_FT_UFS2_AT) == 4 && pms_ft_le32(b) == PMS_FT_UFS2_MAGIC;
    if (pms_ft_eq_ci(x, "exfat"))
        return pread(fd, b, 8, 3) == 8 && !memcmp(b, "EXFAT   ", 8);
    return -1;
}

/* B4: the ELF gate over the first n bytes of a file. */
static inline int pms_elf_kind(const unsigned char *head, size_t n) {
    if (n < 4 || memcmp(head, "\x7f" "ELF", 4)) return PMS_ELF_NONE;
    if (n < 0x14) return PMS_ELF_WRONG_ARCH;
    unsigned t = pms_ft_le16(head + 0x10);
    if (t == 0xFE18 || t == 0xFE10) return PMS_ELF_PRX;
    if (head[4] == 2 && head[5] == 1 && pms_ft_le16(head + 0x12) == 0x3E && (t == 2 || t == 3))
        return PMS_ELF_PAYLOAD;
    return PMS_ELF_WRONG_ARCH;
}

/* `"key"` followed by optional white space ([ \t\n\r\f\v]) and a colon, in [p, e). */
static inline int pms_ft_key_colon(const char *p, const char *e, const char *key) {
    size_t kl = strlen(key);
    while ((p = pms_ft_find(p, e, key, kl)) != NULL) {
        const char *q = p + kl;
        while (q < e && (*q == ' ' || *q == '\t' || *q == '\n' || *q == '\r' || *q == '\f' || *q == '\v')) q++;
        if (q < e && *q == ':') return 1;
        p++;
    }
    return 0;
}

/* B4: a cheat file. Within its first 4096 BYTES (a byte order mark and the white space before
   the "{" count toward them) it starts with "{" and has a "mods" key, or both a "name" and a
   "process" key. */
static inline int pms_is_cheat_json(const char *buf, size_t n) {
    const char *p = buf, *e;
    if (n > PMS_FT_CHEAT_WINDOW) n = PMS_FT_CHEAT_WINDOW;
    e = buf + n;
    if (n >= 3 && (unsigned char)p[0] == 0xEF && (unsigned char)p[1] == 0xBB && (unsigned char)p[2] == 0xBF) p += 3;
    while (p < e && (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n')) p++;
    if (p >= e || *p != '{') return 0;
    if (pms_ft_key_colon(p, e, "\"mods\"")) return 1;
    return pms_ft_key_colon(p, e, "\"name\"") && pms_ft_key_colon(p, e, "\"process\"");
}

/* ---------------------------------------------------------------------------------------------
 * pms_ftype_verdict - companion/filetypes.py classify(), for the families a console reads
 * ------------------------------------------------------------------------------------------- */
typedef struct {
    int       fd;
    long long size;
    const char *name;                 /* the last part of the name */
    char     *low;                    /* the name, lower case - whole (malloc'ed, never cut) */
    const char *ext;                  /* after the last dot (not a leading one), in low; or "" */
    char     *stem;                   /* low without ".ext" (in low's allocation) */
    unsigned char *pre;               /* the first npre bytes of the file (malloc'ed) */
    size_t    npre, nhead;
    const pms_ft_opts_t *o;
} pms_ft_ctx_t;

static inline void pms_ft_v(pms_ft_verdict_t *v, const char *kind, const char *plat, const char *action,
                            const char *conf, const char *why) {
    memset(v, 0, sizeof(*v));
    pms_ft_cpy(v->kind, sizeof(v->kind), kind);
    pms_ft_cpy(v->platform, sizeof(v->platform), plat);
    pms_ft_cpy(v->action, sizeof(v->action), action);
    pms_ft_cpy(v->confidence, sizeof(v->confidence), conf);
    if (!strcmp(action, "keep_on_pc") || !strcmp(action, "flash_on_pc") || !strcmp(action, "refuse"))
        pms_ft_cpy(v->why, sizeof(v->why), why);
}

static inline void pms_ft_need(pms_ft_verdict_t *v, const char *s) {
    if (v->nneeds < 2) pms_ft_cpy(v->needs[v->nneeds++], sizeof(v->needs[0]), s);
}

static inline void pms_ft_fmt(pms_ft_verdict_t *v, const char *f) {
    pms_ft_cpy(v->format, sizeof(v->format), f);
    v->has |= PMS_FT_F_FORMAT;
}

/* c.src.at(): bytes [off, off + n) of the file - from the prefix when they lie in it. */
static inline size_t pms_ft_at(const pms_ft_ctx_t *c, unsigned long long off, void *buf, size_t n) {
    if (off + n <= PMS_FT_PREFIX) {
        if (off >= c->npre) return 0;
        if (off + n > c->npre) n = c->npre - (size_t)off;
        memcpy(buf, c->pre + off, n);
        return n;
    }
    return pms_ft_read(c->fd, c->size, off, buf, n);
}

static inline int pms_ft_is_mount_ext(const char *ext) {
    return !strcmp(ext, "ffpfsc") || !strcmp(ext, "ffpfs") || !strcmp(ext, "ffpkg") || !strcmp(ext, "exfat");
}

static inline unsigned pms_ft_fmt_bit(const char *ext) {
    return !strcmp(ext, "ffpfsc") ? PMS_FT_FMT_FFPFSC : !strcmp(ext, "ffpfs") ? PMS_FT_FMT_FFPFS
         : !strcmp(ext, "ffpkg") ? PMS_FT_FMT_FFPKG : !strcmp(ext, "exfat") ? PMS_FT_FMT_EXFAT : 0;
}

static inline const char *pms_ft_image_kind(const char *ext) {
    return !strcmp(ext, "ffpfsc") ? "image_pfsc" : !strcmp(ext, "ffpfs") ? "image_pfs"
         : !strcmp(ext, "ffpkg") ? "image_ufs2" : "image_exfat";
}

static inline const char *pms_ft_image_ext(const char *kind) {
    return !strcmp(kind, "image_pfsc") ? "ffpfsc" : !strcmp(kind, "image_pfs") ? "ffpfs"
         : !strcmp(kind, "image_ufs2") ? "ffpkg" : "exfat";
}

/* filetypes._image_magic: the image kind the bytes carry, whatever the name says, or NULL. */
static inline const char *pms_ft_image_magic(const pms_ft_ctx_t *c) {
    unsigned char b[4];
    if (c->nhead >= 4 && !memcmp(c->pre, "PFSC", 4)) return "image_pfsc";
    if (c->nhead >= 16 && pms_ft_le64(c->pre + 8) == PMS_FT_PFS_MAGIC) return "image_pfs";
    if (c->nhead >= 11 && !memcmp(c->pre + 3, "EXFAT   ", 8)) return "image_exfat";
    if (pms_ft_at(c, PMS_FT_UFS2_AT, b, 4) == 4 && pms_ft_le32(b) == PMS_FT_UFS2_MAGIC) return "image_ufs2";
    return NULL;
}

/* filetypes._image_verdict */
static inline void pms_ft_image_verdict(const pms_ft_ctx_t *c, const char *kind, const char *conf,
                                        unsigned warns, pms_ft_verdict_t *v) {
    const char *p = pms_ft_plat_from_name(c->name), *iext = pms_ft_image_ext(kind);
    char tid[16];
    if (strcmp(p, "ps4") && strcmp(p, "ps5"))
        p = (!strcmp(kind, "image_pfs") && c->nhead >= 8 && pms_ft_le64(c->pre) == 1) ? "ps4" : "ps5";
    if (pms_ft_is_mount_ext(c->ext)) {
        pms_ft_v(v, kind, p, "mount_image", conf, "");
        snprintf(v->dest, sizeof(v->dest), "watch_folder");
        pms_ft_need(v, "mounter");
    } else {
        pms_ft_v(v, kind, p, "ask", conf, "");
    }
    v->warns = warns | (strcmp(c->ext, iext) ? PMS_FT_W_EXT_MISMATCH : 0);
    pms_ft_fmt(v, iext);
    if (pms_ft_tid_in(c->name, tid, sizeof(tid))) {
        pms_ft_cpy(v->title_id, sizeof(v->title_id), tid);
        v->has |= PMS_FT_F_TITLE_ID;
    }
    if (!strcmp(kind, "image_pfs")) {
        v->pfs_short = c->nhead < 8;
        v->pfs_version = v->pfs_short ? 0 : pms_ft_le64(c->pre);
        /* only a number every reader holds exactly: absent from 2^53 on (filetypes.EXACT_MAX) */
        if (!v->pfs_short && v->pfs_version <= PMS_FT_EXACT_MAX) v->has |= PMS_FT_F_PFS_VERSION;
    }
}

/* filetypes._TID_EXACT: a whole title id - four capital letters, then five digits, ASCII only. */
static inline int pms_ft_tid_exact(const char *t) {
    for (int i = 0; i < 9; i++)
        if (i < 4 ? !(t[i] >= 'A' && t[i] <= 'Z') : !(t[i] >= '0' && t[i] <= '9')) return 0;
    return t[9] == 0;
}

/* filetypes._NEED_VER_BAD: a version names itself in the needs sentence only when it holds no byte
   up to 0x20 - no space, tab, line end or other control character (a UTF-8 character past ASCII is
   bytes from 0x80 up, as on the PC and the page). */
static inline int pms_ft_ver_plain(const char *s) {
    for (; *s; s++)
        if ((unsigned char)*s <= 0x20) return 0;
    return 1;
}

/* filetypes._pkg_needs: "base game <TID>[ <version>]" - only a well-formed title id is named (a
   broken one names nothing, and so does one json_str_after ended at \u0000: cut & PMS_FT_CUT_TID)
   and the version only when it is plain (pms_ft_ver_plain) and was not ended at \u0000. */
static inline void pms_ft_pkg_needs(pms_ft_verdict_t *v, const char *pkg_kind, const char *tid,
                                    const char *origin, unsigned cut) {
    char s[PMS_FT_NEED_MAX];                   /* holds a kept title id and origin whole */
    if ((strcmp(pkg_kind, "update") && strcmp(pkg_kind, "dlc")) || (cut & PMS_FT_CUT_TID) ||
        !pms_ft_tid_exact(tid)) return;
    int ov = origin[0] && !(cut & PMS_FT_CUT_ORIGIN) && pms_ft_ver_plain(origin);
    snprintf(s, sizeof(s), "base game %s%s%s", tid, ov ? " " : "", ov ? origin : "");
    pms_ft_need(v, s);
}

/* filetypes._package (and _package_by_name when the header cannot be read) */
static inline void pms_ft_package(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    pms_pkg_facts_t *f = (pms_pkg_facts_t *)malloc(sizeof(*f));
    unsigned warns = strcmp(c->ext, "pkg") ? PMS_FT_W_EXT_MISMATCH : 0;
    if (!f) {
        pms_ft_v(v, "unknown", "", "ask", "name", "");
        return;
    }
    int ok = pms_pkg_facts(c->fd, c->size, f);
    int lih = !strcmp(f->wrapper, "lih"), cntw = !strcmp(f->wrapper, "cnt");
    const char *kind = cntw ? "pkg_ps4" : lih ? "pkg_ps5_patch" : "pkg_ps5";
    if (!ok) {
        char tid[16];
        const char *pk = lih ? "update" : pms_ft_kind_from_name(c->low);
        pms_ft_tid_in(c->name, tid, sizeof(tid));
        const char *plat = cntw ? (!strncmp(tid, "PPSA", 4) ? "ps5" : "ps4") : "ps5";
        if (lih && !c->o->lih_installable)
            pms_ft_v(v, kind, plat, "keep_on_pc", "name", "lib_lih_not_installable");
        else
            pms_ft_v(v, kind, plat, "install_pkg", "name", "");
        v->warns = warns | PMS_FT_W_HEADER_UNREADABLE | (f->truncated ? PMS_FT_W_TRUNCATED : 0);
        pms_ft_fmt(v, "pkg");
        pms_ft_cpy(v->wrapper, sizeof(v->wrapper), f->wrapper);
        pms_ft_cpy(v->pkg_kind, sizeof(v->pkg_kind), pk);
        v->has |= PMS_FT_F_WRAPPER | PMS_FT_F_PKG_KIND;
        if (tid[0]) {
            pms_ft_cpy(v->title_id, sizeof(v->title_id), tid);
            v->has |= PMS_FT_F_TITLE_ID;
        }
        pms_ft_pkg_needs(v, pk, tid, "", 0);
        free(f);
        return;
    }
    const char *pk = f->kind;
    if (cntw && !f->param_ok) pk = pms_ft_kind_from_name(c->low);
    const char *plat = cntw ? (!strncmp(f->title_id, "PPSA", 4) ? "ps5" : "ps4") : "ps5";
    if (lih && !c->o->lih_installable)
        pms_ft_v(v, kind, plat, "keep_on_pc", "structure", "lib_lih_not_installable");
    else
        pms_ft_v(v, kind, plat, "install_pkg", "structure", "");
    v->warns = warns | (f->param_ok ? 0 : PMS_FT_W_PARAM_UNREADABLE) | (f->truncated ? PMS_FT_W_TRUNCATED : 0);
    if (!strcmp(f->wrapper, "fih"))
        v->warns |= f->fake == 1 ? PMS_FT_W_FAKE_PKG_NEEDS_KSTUFF : f->fake == 0 ? PMS_FT_W_RETAIL_PKG : 0;
    pms_ft_fmt(v, "pkg");
    pms_ft_cpy(v->wrapper, sizeof(v->wrapper), f->wrapper);
    pms_ft_cpy(v->title_id, sizeof(v->title_id), f->title_id);
    pms_ft_cpy(v->content_id, sizeof(v->content_id), f->content_id);
    pms_ft_cpy(v->title, sizeof(v->title), f->title);
    pms_ft_cpy(v->version, sizeof(v->version), f->version);
    pms_ft_cpy(v->category, sizeof(v->category), f->category);
    pms_ft_cpy(v->pkg_kind, sizeof(v->pkg_kind), pk);
    pms_ft_cpy(v->required_fw, sizeof(v->required_fw), f->required_fw);
    pms_ft_cpy(v->origin_version, sizeof(v->origin_version), f->origin_version);
    v->content_type = f->content_type;
    v->content_flags = f->content_flags;
    v->install_size = f->install_size;
    v->has |= PMS_FT_F_WRAPPER | PMS_FT_F_TITLE_ID | PMS_FT_F_CONTENT_ID | PMS_FT_F_TITLE |
              PMS_FT_F_VERSION | PMS_FT_F_CATEGORY | PMS_FT_F_PKG_KIND | PMS_FT_F_CONTENT_TYPE |
              PMS_FT_F_CONTENT_FLAGS | PMS_FT_F_INSTALL_SIZE | PMS_FT_F_REQUIRED_FW | PMS_FT_F_ORIGIN;
    if (!strcmp(f->wrapper, "fih")) {
        v->fake = f->fake;
        v->has |= PMS_FT_F_FAKE;
    }
    pms_ft_pkg_needs(v, pk, f->title_id, f->origin_version, f->cut);
    free(f);
}

/* filetypes._elf */
static inline void pms_ft_elf(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    int k = pms_elf_kind(c->pre, c->nhead);
    const char *plat = pms_ft_plat_from_name(c->name);
    int so = 0;
    {   /* \.so(\.\d+)*$ */
        size_t n = strlen(c->low);
        const char *p = c->low + n;
        while (p > c->low && pms_ft_digit((unsigned char)p[-1])) {
            const char *q = p;
            while (q > c->low && pms_ft_digit((unsigned char)q[-1])) q--;
            if (q > c->low && q[-1] == '.') p = q - 1;
            else break;
        }
        so = (p - c->low >= 3 && !memcmp(p - 3, ".so", 3));
    }
    if (k == PMS_ELF_PAYLOAD && so) {
        pms_ft_v(v, "elf_prx", plat, "keep_on_pc", "bytes", "send_elf_not_payload");
    } else if (k == PMS_ELF_PAYLOAD) {
        pms_ft_v(v, "elf_payload", plat, "run_payload", "bytes", "");
        pms_ft_cpy(v->dest, sizeof(v->dest),
                 !strcmp(plat, "ps5") ? "pldmgr_slot" : !strcmp(plat, "ps4") ? "goldhen_payloads" : "");
        if (!strcmp(c->ext, "prx") || !strcmp(c->ext, "sprx")) v->warns |= PMS_FT_W_EXT_MISMATCH;
    } else if (k == PMS_ELF_PRX) {
        pms_ft_v(v, "elf_prx", plat, "keep_on_pc", "bytes",
                 (!strcmp(c->ext, "prx") || !strcmp(c->ext, "sprx")) ? "send_plugin_prx" : "send_elf_not_payload");
    } else {
        pms_ft_v(v, "unknown", "", "refuse", "bytes", "send_elf_wrong_arch");
    }
    pms_ft_fmt(v, "elf");
    if (c->nhead >= 0x14) {
        v->elf_type = (int)pms_ft_le16(c->pre + 0x10);
        v->machine = (int)pms_ft_le16(c->pre + 0x12);
        v->elf_class = c->pre[4] == 2 ? 64 : c->pre[4] == 1 ? 32 : 0;
        v->has |= PMS_FT_F_ELF_TYPE | PMS_FT_F_MACHINE | PMS_FT_F_ELF_CLASS;
    }
}

/* filetypes._mbr_ok */
static inline int pms_ft_mbr_ok(const unsigned char *h, size_t n) {
    int used = 0;
    if (n < 0x200 || h[0x1FE] != 0x55 || h[0x1FF] != 0xAA) return 0;
    for (int i = 0; i < 4; i++) {
        const unsigned char *e = h + 0x1BE + i * 16;
        if (e[0] != 0x00 && e[0] != 0x80) return 0;
        if (e[4] != 0 && pms_ft_le32(e + 12) > 0) used++;
    }
    return used > 0;
}

/* One ISO 9660 directory (at most 64 KiB of it): the extent, length and directory bit of the
   LAST record named `want` (upper case, version and trailing dots dropped). 1 when found. */
static inline int pms_ft_iso_find(const pms_ft_ctx_t *c, unsigned long long extent, unsigned long long length,
                                  unsigned bs, const char *const *want, int nwant, int *which,
                                  unsigned *x_ext, unsigned *x_len, int *x_dir) {
    size_t want_n = length < PMS_FT_ISO_DIR_MAX ? (size_t)length : (size_t)PMS_FT_ISO_DIR_MAX;
    unsigned char *d = (unsigned char *)malloc(want_n ? want_n : 1);
    int found = 0;
    if (!d) return 0;
    size_t n = pms_ft_at(c, extent * bs, d, want_n);
    size_t i = 0;
    while (i < n) {
        unsigned ln = d[i];
        if (ln == 0) { i = (i / bs + 1) * bs; continue; }
        size_t rl = (i + ln > n) ? n - i : ln;           /* data[i:i + ln], cut by the end */
        if (rl < 34) break;
        const unsigned char *rec = d + i;
        unsigned nl = rec[32];
        size_t avail = rl - 33;
        if (nl > avail) nl = (unsigned)avail;
        if (!(nl == 1 && (rec[33] == 0 || rec[33] == 1))) {
            char nm[256];
            size_t k = 0;
            for (unsigned j = 0; j < nl && k + 1 < sizeof(nm); j++) {
                unsigned char ch = rec[33 + j];
                if (ch == ';') break;
                nm[k++] = (ch >= 0x80) ? (char)0xFF : (char)(pms_ft_lower(ch) ? ch - 32 : ch);
            }
            while (k && nm[k - 1] == '.') k--;
            nm[k] = 0;
            for (int w = 0; w < nwant; w++)
                if (!strcmp(nm, want[w])) {
                    which[w] = 1;
                    x_ext[w] = pms_ft_le32(rec + 2);
                    x_len[w] = pms_ft_le32(rec + 10);
                    x_dir[w] = (rec[25] & 2) != 0;
                    found = 1;
                }
        }
        i += ln;
    }
    free(d);
    return found;
}

/* filetypes._iso: a console game for an emulator, or PC install media. */
static inline void pms_ft_iso(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    static const char *const rootw[] = { "SYSTEM.CNF", "PSP_GAME", "UMD_DATA.BIN", "SOURCES" };
    static const char *const srcw[] = { "INSTALL.WIM", "INSTALL.ESD", "BOOT.WIM" };
    unsigned char pvd[2048];
    size_t np = pms_ft_at(c, 0x8000, pvd, sizeof(pvd));
    int cd = np >= 6 && !memcmp(pvd + 1, "CD001", 5);
    int which[4] = {0, 0, 0, 0}, dir[4] = {0, 0, 0, 0};
    unsigned ext[4] = {0, 0, 0, 0}, len[4] = {0, 0, 0, 0};
    char vol[112], system[12], disc_id[16], boot[12];
    unsigned bs = 0;
    vol[0] = system[0] = disc_id[0] = boot[0] = 0;
    if (cd && np > 40) {
        char raw[112];
        size_t o = 0, end = np < 72 ? np : 72;
        raw[0] = 0;
        for (size_t i = 40; i < end; i++) pms_ft_put(raw, &o, sizeof(raw), pvd[i] < 0x80 ? pvd[i] : 0xFFFD);
        pms_ft_strip(raw, o, vol, sizeof(vol));
    }
    if (cd && np >= 130) bs = pms_ft_le16(pvd + 128);
    if ((bs == 512 || bs == 1024 || bs == 2048 || bs == 4096) && np >= 156 + 34)
        pms_ft_iso_find(c, pms_ft_le32(pvd + 156 + 2), pms_ft_le32(pvd + 156 + 10), bs, rootw, 4,
                        which, ext, len, dir);
    if (which[0]) {
        unsigned long long ln = len[0] < 4096 ? len[0] : 4096;
        unsigned char *cnf = (unsigned char *)malloc((size_t)ln + 1);
        if (cnf) {
            size_t n = pms_ft_at(c, (unsigned long long)ext[0] * bs, cnf, (size_t)ln);
            for (size_t i = 0; i < n; i++) if (pms_ft_lower(cnf[i])) cnf[i] = (unsigned char)(cnf[i] - 32);
            if (pms_ft_find((char *)cnf, (char *)cnf + n, "BOOT2", 5)) snprintf(system, sizeof(system), "ps2");
            else if (pms_ft_find((char *)cnf, (char *)cnf + n, "BOOT", 4)) snprintf(system, sizeof(system), "ps1");
            for (size_t i = 0; i + 11 <= n; i++) {     /* ([A-Z]{4})[_-](\d{3})\.(\d{2}) */
                int okk = 1;
                for (int k = 0; k < 4; k++) if (!pms_ft_upper(cnf[i + k])) okk = 0;
                if (!okk || (cnf[i + 4] != '_' && cnf[i + 4] != '-')) continue;
                for (int k = 5; k < 8; k++) if (!pms_ft_digit(cnf[i + k])) okk = 0;
                if (!okk || cnf[i + 8] != '.' || !pms_ft_digit(cnf[i + 9]) || !pms_ft_digit(cnf[i + 10])) continue;
                snprintf(disc_id, sizeof(disc_id), "%.4s-%.3s%.2s", (char *)cnf + i, (char *)cnf + i + 5,
                         (char *)cnf + i + 9);
                break;
            }
            free(cnf);
        }
    } else if (which[1] || which[2]) {
        snprintf(system, sizeof(system), "psp");
    }
    if (system[0]) {
        char d[24], nd[40];
        pms_ft_v(v, "disc_iso", "both", "rom_home", "structure", "");
        pms_ft_fmt(v, cd ? "iso9660" : "udf");
        snprintf(d, sizeof(d), "rom_home:%s", system);
        pms_ft_cpy(v->dest, sizeof(v->dest), d);
        snprintf(nd, sizeof(nd), "emulator %s", system);
        pms_ft_need(v, nd);
        pms_ft_cpy(v->system, sizeof(v->system), system);
        v->has |= PMS_FT_F_SYSTEM;
    } else {
        int install = 0;
        char sys2[12];
        sys2[0] = 0;
        if (which[3] && dir[3]) {
            int w2[3] = {0, 0, 0}, d2[3] = {0, 0, 0};
            unsigned e2[3] = {0, 0, 0}, l2[3] = {0, 0, 0};
            pms_ft_iso_find(c, ext[3], len[3], bs, srcw, 3, w2, e2, l2, d2);
            install = w2[0] || w2[1] || w2[2];
            if (install) snprintf(sys2, sizeof(sys2), "windows");
        }
        unsigned char bt[32];
        size_t nb = pms_ft_at(c, 0x8800, bt, sizeof(bt));
        if (!install && nb >= 30 && bt[0] == 0 && !memcmp(bt + 1, "CD001", 5) &&
            !memcmp(bt + 7, "EL TORITO SPECIFICATION", 23)) {
            install = 1;
            snprintf(boot, sizeof(boot), "el_torito");
        }
        if (!install && pms_ft_mbr_ok(c->pre, c->nhead)) {
            install = 1;
            snprintf(boot, sizeof(boot), "hybrid");
        }
        if (install) pms_ft_v(v, "raw_disk", "", "flash_on_pc", "structure", "send_flash_on_pc");
        else {
            pms_ft_v(v, "disc_iso", "both", "rom_home", "bytes", "");
            snprintf(v->dest, sizeof(v->dest), "rom_home:disc");
            pms_ft_need(v, "emulator");
        }
        pms_ft_fmt(v, cd ? "iso9660" : "udf");
        if (sys2[0]) { pms_ft_cpy(v->system, sizeof(v->system), sys2); v->has |= PMS_FT_F_SYSTEM; }
        if (boot[0]) { pms_ft_cpy(v->boot, sizeof(v->boot), boot); v->has |= PMS_FT_F_BOOT; }
    }
    if (vol[0]) { pms_ft_cpy(v->volume_name, sizeof(v->volume_name), vol); v->has |= PMS_FT_F_VOLUME_NAME; }
    if (disc_id[0]) { pms_ft_cpy(v->disc_id, sizeof(v->disc_id), disc_id); v->has |= PMS_FT_F_DISC_ID; }
}

/* filetypes._retro */
static inline void pms_ft_retro(pms_ft_verdict_t *v, const char *system, const char *fmt) {
    char d[24], nd[40];
    pms_ft_v(v, "retro_disc", "both", "rom_home", "bytes", "");
    pms_ft_fmt(v, fmt);
    if (system[0]) { pms_ft_cpy(v->system, sizeof(v->system), system); v->has |= PMS_FT_F_SYSTEM; }
    snprintf(d, sizeof(d), "rom_home:%s", system[0] ? system : "disc");
    pms_ft_cpy(v->dest, sizeof(v->dest), d);
    snprintf(nd, sizeof(nd), "emulator%s%s", system[0] ? " " : "", system);
    pms_ft_need(v, nd);
}

static inline int pms_ft_eq_ci_n(const char *a, const char *b, size_t n) {
    for (size_t i = 0; i < n; i++) if (pms_ft_lc(a[i]) != pms_ft_lc(b[i])) return 0;
    return 1;
}

static inline long long pms_ft_atoll_n(const char *s, size_t n) {
    long long v = 0;
    for (size_t i = 0; i < n; i++) v = v * 10 + (s[i] - '0');
    return v;
}

/* filetypes._volume_of on the name: the group and the volume number (1 opens the set), or -1
   when the name is no volume of a set. */
static inline long long pms_ft_volume_of(const char *name, char *group, size_t gsz) {
    size_t n = strlen(name);
    group[0] = 0;
    if (pms_ft_ends_ci(name, ".rar")) {                 /* (.+)\.part(\d{1,4})\.rar */
        size_t j = n - 4, d = 0;
        while (j > 0 && pms_ft_digit((unsigned char)name[j - 1])) { j--; d++; }
        if (d >= 1 && d <= 4 && j > 5 && pms_ft_eq_ci_n(name + j - 5, ".part", 5)) {
            snprintf(group, gsz, "%.*s", (int)(j - 5), name);
            return pms_ft_atoll_n(name + j, d);
        }
    }
    const char *dot = strrchr(name, '.');
    if (!dot || dot == name) return -1;
    const char *x = dot + 1;
    size_t xl = strlen(x), d = 0;
    for (size_t k = 1; k < xl; k++) if (pms_ft_digit((unsigned char)x[k])) d++;
    if ((x[0] == 'r' || x[0] == 'R' || x[0] == 's' || x[0] == 'S') && (xl == 3 || xl == 4) && d == xl - 1) {
        snprintf(group, gsz, "%.*s", (int)(dot - name), name);
        return 2 + pms_ft_atoll_n(x + 1, xl - 1) + ((x[0] == 's' || x[0] == 'S') ? 100 : 0);
    }
    if ((x[0] == 'z' || x[0] == 'Z') && xl == 3 && d == 2) {
        snprintf(group, gsz, "%.*s", (int)(dot - name), name);
        return 1 + pms_ft_atoll_n(x + 1, 2);
    }
    if (xl == 3 && pms_ft_digit((unsigned char)x[0]) && d == 2) {
        snprintf(group, gsz, "%.*s", (int)(dot - name), name);
        return pms_ft_atoll_n(x, 3);
    }
    return -1;
}

/* Does the name s, lower case, equal prefix + suffix? (no copy) */
static inline int pms_ft_low_is(const char *s, const char *prefix, const char *suffix) {
    size_t pl = strlen(prefix);
    for (size_t i = 0; i < pl; i++, s++) if (!*s || pms_ft_lc(*s) != prefix[i]) return 0;
    for (; *suffix; s++, suffix++) if (!*s || pms_ft_lc(*s) != *suffix) return 0;
    return *s == 0;
}

/* filetypes._parts_beside: this volume and the others of its set beside it. */
static inline long long pms_ft_parts_beside(const pms_ft_ctx_t *c, const char *group) {
    long long n = 1;
    size_t gl = strlen(group);                 /* the group whole, compared without case */
    for (int i = 0; i < c->o->nsib; i++) {
        const char *s = pms_ft_base(c->o->siblings[i]);
        size_t sl = strlen(s);
        if (sl == strlen(c->low) && pms_ft_low_is(s, c->low, "")) continue;
        int pre = sl > gl && pms_ft_eq_ci_n(s, group, gl);
        if (!pre) continue;
        const char *r = s + gl;
        size_t rl = sl - gl;
        if (rl >= 5 && pms_ft_eq_ci_n(r, ".part", 5) && pms_ft_ends_ci(r, ".rar")) { n++; continue; }
        if (rl < 1 || r[0] != '.') continue;
        r++;
        rl--;
        size_t d = 0;
        for (size_t k = 1; k < rl; k++) if (pms_ft_digit((unsigned char)r[k])) d++;
        char x = pms_ft_lc(r[0]);
        if (((x == 'r' || x == 's') && (rl == 3 || rl == 4) && d == rl - 1) ||
            (x == 'z' && rl == 3 && d == 2) || (rl == 3 && pms_ft_digit((unsigned char)r[0]) && d == 2))
            n++;
    }
    return n;
}

/* filetypes._archive_verdict */
static inline void pms_ft_archive(const pms_ft_ctx_t *c, const char *kind, const char *fmt,
                                  const char *conf, pms_ft_verdict_t *v) {
    size_t nl = strlen(c->name);
    char *group = (char *)malloc(nl + 1), tid[16];     /* the group whole: a name is never cut */
    long long vol = group ? pms_ft_volume_of(c->name, group, nl + 1) : -1;
    pms_ft_tid_in(c->name, tid, sizeof(tid));
    if (vol > 1) {
        pms_ft_v(v, "archive_volume", "", "keep_on_pc", conf, "send_archive_unpack");
        pms_ft_need(v, "all parts");
        pms_ft_cpy(v->group, sizeof(v->group), group);  /* the fact: 255 bytes */
        v->volume_no = vol;
        v->has |= PMS_FT_F_GROUP | PMS_FT_F_VOLUME_NO;
    } else {
        if (vol < 0 && group) {
            const char *dot = strrchr(c->name, '.');
            size_t gl = (dot && dot > c->name) ? (size_t)(dot - c->name) : nl;
            memcpy(group, c->name, gl);
            group[gl] = 0;
        }
        long long parts = group ? pms_ft_parts_beside(c, group) : 1;
        if (!strcmp(kind, "archive_zip") && parts == 1) {
            pms_ft_v(v, kind, "both", "unpack_archive", conf, "");
        } else {
            pms_ft_v(v, kind, "", "keep_on_pc", conf, "send_archive_unpack");
            if (parts > 1) pms_ft_need(v, "all parts");
        }
        if (parts > 1) {
            pms_ft_cpy(v->group, sizeof(v->group), group);
            v->parts = parts;
            v->has |= PMS_FT_F_GROUP | PMS_FT_F_PARTS;
        }
    }
    pms_ft_fmt(v, fmt);
    if (tid[0]) { pms_ft_cpy(v->title_id, sizeof(v->title_id), tid); v->has |= PMS_FT_F_TITLE_ID; }
    free(group);
}

static inline int pms_ft_ext_in(const char *ext, const char *const *set, int n) {
    for (int i = 0; i < n; i++) if (!strcmp(ext, set[i])) return 1;
    return 0;
}

/* filetypes._archive_magic */
static inline int pms_ft_archive_magic(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    static const char *const doc[] = { "docx", "xlsx", "pptx", "docm", "xlsm", "pptm", "odt", "ods", "odp", "epub" };
    const unsigned char *h = c->pre;
    size_t n = c->nhead;
    const char *fmt = NULL;
    if (n >= 4 && h[0] == 'P' && h[1] == 'K' && ((h[2] == 3 && h[3] == 4) || (h[2] == 5 && h[3] == 6) ||
                                                 (h[2] == 7 && h[3] == 8))) {
        if (pms_ft_ext_in(c->ext, doc, 10)) {
            pms_ft_v(v, "unknown", "", "ask", "name", "");
            pms_ft_fmt(v, c->ext);
        } else if (!strcmp(c->ext, "jar")) {
            pms_ft_v(v, "jar_loader", "both", "keep_on_pc", "bytes", "send_loader_script");
            pms_ft_fmt(v, "jar");
        } else if (!strcmp(c->ext, "vpk")) {
            pms_ft_retro(v, "vita", "vpk");
        } else {
            pms_ft_archive(c, "archive_zip", "zip", "bytes", v);
        }
        return 1;
    }
    if (n >= 6 && !memcmp(h, "7z\xbc\xaf\x27\x1c", 6)) { pms_ft_archive(c, "archive_7z", "7z", "bytes", v); return 1; }
    if ((n >= 7 && !memcmp(h, "Rar!\x1a\x07\x00", 7)) || (n >= 8 && !memcmp(h, "Rar!\x1a\x07\x01\x00", 8))) {
        pms_ft_archive(c, "archive_rar", h[6] == 1 ? "rar5" : "rar4", "bytes", v);
        return 1;
    }
    if (n >= 2 && h[0] == 0x1F && h[1] == 0x8B) fmt = "gz";
    else if (n >= 6 && !memcmp(h, "\xfd" "7zXZ\x00", 6)) fmt = "xz";
    else if (n >= 4 && !memcmp(h, "\x28\xb5\x2f\xfd", 4)) fmt = "zst";
    else if (n >= 4 && !memcmp(h, "\x04\x22\x4d\x18", 4)) fmt = "lz4";
    else if (n >= 10 && !memcmp(h, "BZh", 3) && !memcmp(h + 4, "1AY&SY", 6)) fmt = "bz2";
    else if (n >= 262 && !memcmp(h + 257, "ustar", 5)) fmt = "tar";
    if (!fmt) return 0;
    pms_ft_archive(c, "archive_stream", fmt, "bytes", v);
    return 1;
}

/* filetypes._retro_magic */
static inline int pms_ft_retro_magic(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    const unsigned char *h = c->pre;
    size_t n = c->nhead;
    unsigned char x[20];
    if (n >= 8 && !memcmp(h, "MComprHD", 8)) { pms_ft_retro(v, "", "chd"); return 1; }
    if (n >= 4 && !memcmp(h, "CISO", 4)) { pms_ft_retro(v, "", !strcmp(c->ext, "ciso") ? "ciso" : "cso"); return 1; }
    if (n >= 4 && !memcmp(h, "ZISO", 4)) { pms_ft_retro(v, "", "zso"); return 1; }
    if (n >= 4 && !memcmp(h, "\x00PBP", 4)) { pms_ft_retro(v, "psp", "pbp"); return 1; }
    if (n >= 4 && !memcmp(h, "RVZ\x01", 4)) { pms_ft_retro(v, "", "rvz"); return 1; }
    if (n >= 4 && !memcmp(h, "WIA\x01", 4)) { pms_ft_retro(v, "", "wia"); return 1; }
    if (n >= 4 && !memcmp(h, "WBFS", 4)) { pms_ft_retro(v, "wii", "wbfs"); return 1; }
    if (n >= 4 && !memcmp(h, "\x01\xc0\x0b\xb1", 4)) { pms_ft_retro(v, "", "gcz"); return 1; }
    if (n >= 0x20 && !memcmp(h + 0x1C, "\xc2\x33\x9f\x3d", 4)) { pms_ft_retro(v, "gc", "gcm"); return 1; }
    if (n >= 0x1C && !memcmp(h + 0x18, "\x5d\x1c\x9e\xa3", 4)) { pms_ft_retro(v, "wii", "iso"); return 1; }
    if (n >= 4 && !memcmp(h, "PFS0", 4)) { pms_ft_retro(v, "switch", "nsp"); return 1; }
    /* two magics at 0x100: a text file that happens to hold the word there is no cartridge */
    int binary = memchr(h, 0, n < 0x100 ? n : 0x100) != NULL;
    if (binary && n >= 0x104 && !memcmp(h + 0x100, "HEAD", 4)) { pms_ft_retro(v, "switch", "xci"); return 1; }
    if (binary && n >= 0x104 && !memcmp(h + 0x100, "NCSD", 4)) { pms_ft_retro(v, "3ds", "3ds"); return 1; }
    if (pms_ft_at(c, 0x10000, x, 20) == 20 && !memcmp(x, "MICROSOFT*XBOX*MEDIA", 20)) {
        pms_ft_retro(v, "xbox", "xiso");
        return 1;
    }
    return 0;
}

/* filetypes._raw_disk */
static inline int pms_ft_raw_disk(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    const unsigned char *h = c->pre;
    size_t n = c->nhead;
    unsigned char g[8];
    const char *fmt = NULL;
    if (pms_ft_at(c, 0x200, g, 8) == 8 && !memcmp(g, "EFI PART", 8)) fmt = "gpt";
    else if (n >= 11 && !memcmp(h + 3, "NTFS    ", 8)) fmt = "ntfs";
    else if (n >= 0x200 && h[0x1FE] == 0x55 && h[0x1FF] == 0xAA &&
             (!memcmp(h + 0x52, "FAT32   ", 8) || !memcmp(h + 0x36, "FAT16   ", 8) || !memcmp(h + 0x36, "FAT12   ", 8)))
        fmt = !memcmp(h + 0x52, "FAT32   ", 8) ? "fat32" : "fat";
    else if (pms_ft_mbr_ok(h, n)) fmt = "mbr";
    if (!fmt) return 0;
    pms_ft_v(v, "raw_disk", "", "flash_on_pc", "bytes", "send_flash_on_pc");
    pms_ft_fmt(v, fmt);
    return 1;
}

/* What filetypes._by_bytes made of the file, by family. */
#define PMS_FT_BY_NONE    0
#define PMS_FT_BY_PACKAGE 1     /* CNT / FIH / LIH, and a PS3 package */
#define PMS_FT_BY_ELF     2
#define PMS_FT_BY_IMAGE   3
#define PMS_FT_BY_OTHER   4     /* a SELF, a disc, an archive, a program, art, a raw disk ... */

/* filetypes._by_bytes: the bytes' own answer, whatever the name says. */
static inline int pms_ft_by_bytes(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    const unsigned char *h = c->pre;
    size_t n = c->nhead;
    unsigned m4 = n >= 4 ? pms_ft_be32(h) : 0;
    unsigned char x[8];
    const char *img;
    memset(v, 0, sizeof(*v));
    if (n >= 4 && (m4 == PMS_FT_MAGIC_CNT || m4 == PMS_FT_MAGIC_FIH || m4 == PMS_FT_MAGIC_LIH)) {
        pms_ft_package(c, v);
        return PMS_FT_BY_PACKAGE;
    }
    if (n >= 4 && m4 == PMS_FT_MAGIC_PS3) {
        pms_ft_v(v, "pkg_ps3", "ps4", "rom_home", "bytes", "");
        snprintf(v->dest, sizeof(v->dest), "rom_home:ps3");
        pms_ft_need(v, "emulator ps3");
        pms_ft_fmt(v, "pkg");
        snprintf(v->system, sizeof(v->system), "ps3");
        v->has |= PMS_FT_F_SYSTEM;
        return PMS_FT_BY_PACKAGE;
    }
    if (n >= 4 && !memcmp(h, "\x7f" "ELF", 4)) {
        pms_ft_elf(c, v);
        return PMS_FT_BY_ELF;
    }
    if (n >= 4 && (!memcmp(h, "\x4f\x15\x3d\x1d", 4) || !memcmp(h, "\x54\x14\xf5\xee", 4))) {
        if (h[0] == 0x4F) {
            const char *p = pms_ft_plat_from_name(c->name);
            if (strcmp(p, "ps4") && strcmp(p, "ps5")) p = !strcmp(c->ext, "prx") ? "ps4" : "";
            pms_ft_v(v, "self_ps4", p, "keep_on_pc", "bytes",
                     (!strcmp(c->ext, "prx") || !strcmp(c->ext, "sprx")) ? "send_plugin_prx" : "send_self_part");
        } else {
            pms_ft_v(v, "self_ps5", "ps5", "keep_on_pc", "bytes", "send_self_part");
        }
        pms_ft_fmt(v, "self");
        return PMS_FT_BY_OTHER;
    }
    if ((img = pms_ft_image_magic(c)) != NULL) {
        pms_ft_image_verdict(c, img, "bytes", 0, v);
        return PMS_FT_BY_IMAGE;
    }
    if (pms_ft_at(c, 0x8001, x, 5) == 5 && (!memcmp(x, "CD001", 5) || !memcmp(x, "BEA01", 5))) {
        pms_ft_iso(c, v);
        return PMS_FT_BY_OTHER;
    }
    if (pms_ft_retro_magic(c, v) || pms_ft_archive_magic(c, v)) return PMS_FT_BY_OTHER;
    if (n >= 2 && h[0] == 'M' && h[1] == 'Z') {
        long long pe = n >= 0x40 ? (long long)pms_ft_le32(h + 0x3C) : -1;
        static const char *const exe[] = { "exe", "dll", "msi" };
        if ((pe > 0 && pe <= (long long)n - 4 && !memcmp(h + pe, "PE\0\0", 4)) || pms_ft_ext_in(c->ext, exe, 3)) {
            pms_ft_v(v, "windows_exe", "", "keep_on_pc", "bytes", "send_exe_refused");
            pms_ft_fmt(v, "exe");
            return PMS_FT_BY_OTHER;
        }
    }
    {
        const char *art = NULL;
        if (n >= 8 && !memcmp(h, "\x89PNG\r\n\x1a\n", 8)) art = "png";
        else if (n >= 3 && !memcmp(h, "\xff\xd8\xff", 3)) art = "jpeg";
        else if (n >= 6 && (!memcmp(h, "GIF87a", 6) || !memcmp(h, "GIF89a", 6))) art = "gif";
        else if (n >= 12 && !memcmp(h, "RIFF", 4) && !memcmp(h + 8, "WEBP", 4)) art = "webp";
        else if (n >= 4 && !memcmp(h, "DDS ", 4)) art = "dds";
        else if (n >= 2 && h[0] == 'B' && h[1] == 'M' && !strcmp(c->ext, "bmp")) art = "bmp";
        if (art) {
            pms_ft_v(v, "art", "", "ask", "bytes", "");
            pms_ft_fmt(v, art);
            return PMS_FT_BY_OTHER;
        }
    }
    if (n >= 12 && !memcmp(h, "\x00\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\x00", 12)) {
        pms_ft_v(v, "retro_track", "both", "rom_home", "bytes", "");
        snprintf(v->dest, sizeof(v->dest), "rom_home:disc");
        pms_ft_need(v, "emulator");
        pms_ft_need(v, "cue sheet");
        pms_ft_fmt(v, "raw2352");
        return PMS_FT_BY_OTHER;
    }
    if (pms_ft_raw_disk(c, v)) return PMS_FT_BY_OTHER;
    if (n >= 4 && !memcmp(h, "\x1bLua", 4)) {
        pms_ft_v(v, "lua_script", "both", "keep_on_pc", "bytes", "send_loader_script");
        pms_ft_fmt(v, "luac");
        return PMS_FT_BY_OTHER;
    }
    memset(v, 0, sizeof(*v));
    return PMS_FT_BY_NONE;
}

/* filetypes._mount_image: the check before anything is written into a watch folder. */
static inline void pms_ft_mount_image(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    int proven = (c->o->proven & pms_ft_fmt_bit(c->ext)) != 0, zero = 1, ok = 0;
    unsigned char b[8];
    for (size_t i = 0; i < c->npre; i++) if (c->pre[i]) { zero = 0; break; }
    if (c->size < PMS_FT_IMAGE_MIN || zero) {
        /* the format-free check: no image is this small, none starts with 0x10560 zero bytes */
        pms_ft_v(v, "unknown", "", "refuse", "bytes", "send_image_bad_magic");
        pms_ft_fmt(v, c->ext);
        return;
    }
    if (!strcmp(c->ext, "ffpfsc")) ok = pms_ft_pfsc_ok(c->pre, c->nhead);
    else if (!strcmp(c->ext, "ffpfs")) ok = c->nhead >= 16 && pms_ft_le64(c->pre + 8) == PMS_FT_PFS_MAGIC;
    else if (!strcmp(c->ext, "ffpkg")) ok = pms_ft_at(c, PMS_FT_UFS2_AT, b, 4) == 4 && pms_ft_le32(b) == PMS_FT_UFS2_MAGIC;
    else ok = c->nhead >= 11 && !memcmp(c->pre + 3, "EXFAT   ", 8);
    if (ok) {
        pms_ft_image_verdict(c, pms_ft_image_kind(c->ext), "bytes", 0, v);
        return;
    }
    int by = pms_ft_by_bytes(c, v);
    if (by == PMS_FT_BY_IMAGE) {
        if (proven) {                 /* another image format's magic, and this one is proven */
            snprintf(v->action, sizeof(v->action), "refuse");
            v->dest[0] = 0;
            v->nneeds = 0;
            snprintf(v->why, sizeof(v->why), "send_image_bad_magic");
            pms_ft_fmt(v, c->ext);
            return;
        }
        char other[20];
        pms_ft_cpy(other, sizeof(other), v->kind);
        pms_ft_image_verdict(c, other, "bytes", PMS_FT_W_IMAGE_MAGIC_UNVERIFIED, v);
        return;
    }
    if (by != PMS_FT_BY_NONE) {
        /* plainly something else (a package, a program, an archive, a disc): never an image */
        snprintf(v->action, sizeof(v->action), "refuse");
        v->dest[0] = 0;
        v->nneeds = 0;
        snprintf(v->why, sizeof(v->why), "send_image_bad_magic");
        pms_ft_fmt(v, c->ext);
        v->warns |= PMS_FT_W_EXT_MISMATCH;
        return;
    }
    if (pms_ft_looks_text(c->pre, c->nhead)) {
        /* text - an error page or a document saved under an image's name */
        pms_ft_v(v, "unknown", "", "refuse", "bytes", "send_image_bad_magic");
        pms_ft_fmt(v, c->ext);
        v->warns = PMS_FT_W_EXT_MISMATCH;
        return;
    }
    if (proven) {
        pms_ft_v(v, "unknown", "", "refuse", "bytes", "send_image_bad_magic");
        pms_ft_fmt(v, c->ext);
        return;
    }
    pms_ft_image_verdict(c, pms_ft_image_kind(c->ext), "name", PMS_FT_W_IMAGE_MAGIC_UNVERIFIED, v);
}

/* filetypes._split_part: <base>_<n>.pkg with <base>_sc.pkg beside it (and that _sc itself). */
static inline int pms_ft_split_n(const char *name, size_t *glen, long long *part) {
    size_t n = strlen(name), d = 0;
    if (n < 4 || !pms_ft_ends_ci(name, ".pkg")) return 0;
    size_t j = n - 4;
    while (j > 0 && pms_ft_digit((unsigned char)name[j - 1])) { j--; d++; }
    if (d < 1 || d > 2 || j < 2 || name[j - 1] != '_') return 0;
    *glen = j - 1;
    *part = pms_ft_atoll_n(name + j, d);
    return 1;
}

static inline int pms_ft_split(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    size_t gl = 0, n = strlen(c->name);
    long long part = 0;
    int sc = 0;
    if (pms_ft_split_n(c->name, &gl, &part)) {
        int ok = 0;
        for (int i = 0; i < c->o->nsib && !ok; i++) {     /* <group>_sc.pkg, the group whole */
            const char *s = pms_ft_base(c->o->siblings[i]);
            ok = strlen(s) == gl + 7 && pms_ft_eq_ci_n(s, c->name, gl) && pms_ft_eq_ci_n(s + gl, "_sc.pkg", 7);
        }
        if (!ok) return 0;
    } else if (n > 7 && pms_ft_ends_ci(c->name, "_sc.pkg")) {
        int ok = 0;
        gl = n - 7;
        for (int i = 0; i < c->o->nsib && !ok; i++) {
            const char *s = pms_ft_base(c->o->siblings[i]);
            size_t sgl = 0;
            long long sp = 0;
            ok = pms_ft_split_n(s, &sgl, &sp) && sgl == gl && pms_ft_eq_ci_n(s, c->name, gl);
        }
        if (!ok) return 0;
        sc = 1;
    } else {
        return 0;
    }
    pms_ft_v(v, "pkg_split_part", "ps5", "keep_on_pc", "name", "lib_split_pkg");
    pms_ft_need(v, "all parts");
    pms_ft_fmt(v, "pkg");
    pms_ft_cpyn(v->group, sizeof(v->group), c->name, gl);       /* the fact: 255 bytes */
    v->part = part;
    v->part_sc = sc;
    v->has |= PMS_FT_F_GROUP | PMS_FT_F_PART;
    return 1;
}

/* filetypes._set_member, as a question: do the names beside it make it a disc track or a save? */
static inline int pms_ft_set_member(const pms_ft_ctx_t *c) {
    if (!strncmp(c->low, "sdimg_", 6)) return 1;
    int bin = !strcmp(c->ext, "bin"), track = bin || !strcmp(c->ext, "img") || !strcmp(c->ext, "sub") ||
              !strcmp(c->ext, "raw");
    for (int i = 0; i < c->o->nsib; i++) {
        const char *s = pms_ft_base(c->o->siblings[i]);
        if (bin && pms_ft_low_is(s, "sdimg_", c->stem)) return 1;
        if (!track) continue;
        const char *dot = strrchr(s, '.');
        if (!dot || dot == s) continue;
        const char *se = dot + 1;
        int gdi = pms_ft_eq_ci(se, "gdi");
        if (!gdi && !pms_ft_eq_ci(se, "cue") && !pms_ft_eq_ci(se, "ccd")) continue;
        size_t ssl = (size_t)(dot - s), stl = strlen(c->stem);
        if (ssl && stl >= ssl && pms_ft_eq_ci_n(c->stem, s, ssl)) {
            unsigned char nx = (unsigned char)c->stem[ssl];
            if (stl == ssl || !(pms_ft_alnum(nx) || nx >= 0x80)) return 1;
        }
        if (gdi && !strncmp(c->stem, "track", 5) && c->stem[5]) {
            const char *q = c->stem + 5;
            while (pms_ft_digit((unsigned char)*q)) q++;
            if (!*q) return 1;
        }
    }
    return 0;
}

/* filetypes._json for a cheat file: the title id and version it names (in its first 4096
   characters, as the PC reads them), the platform from that id. */
static inline void pms_ft_cheat(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    static const char *const keys[] = { "id", "titleId", "title_id", "TitleID" };
    size_t p0 = 0;
    char tid[16], ver[160];
    tid[0] = ver[0] = 0;
    if (c->npre >= 3 && c->pre[0] == 0xEF && c->pre[1] == 0xBB && c->pre[2] == 0xBF) p0 = 3;
    while (p0 < c->npre && (c->pre[p0] == ' ' || c->pre[p0] == '\t' || c->pre[p0] == '\r' || c->pre[p0] == '\n')) p0++;
    long long raw_end = c->size <= PMS_FT_TEXT_MAX ? c->size : (c->size < PMS_FT_HEAD ? c->size : PMS_FT_HEAD);
    size_t want = raw_end > (long long)p0 ? (size_t)(raw_end - (long long)p0) : 0;
    if (want > 4 * PMS_FT_CHEAT_WINDOW) want = 4 * PMS_FT_CHEAT_WINDOW;
    unsigned char *b = (unsigned char *)malloc(want + 1);
    unsigned *cp = (unsigned *)malloc(PMS_FT_CHEAT_WINDOW * sizeof(unsigned));
    if (b && cp) {
        size_t n = pms_ft_at(c, p0, b, want), i = 0;
        int ncp = 0;
        while (i < n && ncp < PMS_FT_CHEAT_WINDOW) {
            int err;
            i += pms_ft_u8(b + i, b + n, &cp[ncp], &err);
            ncp++;
        }
        /* "(?:id|titleId|title_id|TitleID)"\s*:\s*"([A-Z]{4}\d{5}) */
        for (int a = 0; a < ncp && !tid[0]; a++) {
            if (cp[a] != '"') continue;
            for (int k = 0; k < 4 && !tid[0]; k++) {
                int j = a + 1;
                const char *w = keys[k];
                while (*w && j < ncp && cp[j] == (unsigned char)*w) { j++; w++; }
                if (*w || j >= ncp || cp[j] != '"') continue;
                j++;
                while (j < ncp && pms_ft_isspace(cp[j])) j++;
                if (j >= ncp || cp[j] != ':') continue;
                j++;
                while (j < ncp && pms_ft_isspace(cp[j])) j++;
                if (j >= ncp || cp[j] != '"' || j + 10 > ncp) continue;
                j++;
                int okk = 1;
                for (int q = 0; q < 9; q++) {
                    unsigned ch = cp[j + q];
                    if (q < 4 ? !(ch >= 'A' && ch <= 'Z') : !(ch >= '0' && ch <= '9')) okk = 0;
                }
                if (!okk) continue;
                for (int q = 0; q < 9; q++) tid[q] = (char)cp[j + q];
                tid[9] = 0;
            }
        }
        /* "version"\s*:\s*"([^"]{1,32})" */
        for (int a = 0; a < ncp && !ver[0]; a++) {
            const char *w = "\"version\"";
            int j = a;
            while (*w && j < ncp && cp[j] == (unsigned char)*w) { j++; w++; }
            if (*w) continue;
            while (j < ncp && pms_ft_isspace(cp[j])) j++;
            if (j >= ncp || cp[j] != ':') continue;
            j++;
            while (j < ncp && pms_ft_isspace(cp[j])) j++;
            if (j >= ncp || cp[j] != '"') continue;
            j++;
            int r = 0;
            while (j + r < ncp && cp[j + r] != '"' && r <= 32) r++;
            if (r < 1 || r > 32 || j + r >= ncp) continue;
            size_t o = 0;
            for (int q = 0; q < r; q++) pms_ft_put(ver, &o, sizeof(ver), cp[j + q]);
        }
    }
    free(b);
    free(cp);
    if (!tid[0]) pms_ft_tid_in(c->name, tid, sizeof(tid));
    pms_ft_v(v, "cheat_json", pms_ft_plat_of_tid(tid)[0] ? pms_ft_plat_of_tid(tid) : "both", "cheat_inbox",
             "structure", "");
    pms_ft_fmt(v, "json");
    if (tid[0]) { pms_ft_cpy(v->title_id, sizeof(v->title_id), tid); v->has |= PMS_FT_F_TITLE_ID; }
    if (ver[0]) { pms_ft_cpy(v->version, sizeof(v->version), ver); v->has |= PMS_FT_F_VERSION; }
}

/* classify()'s order, stopping at the first stage that is not a console's business. */
static inline int pms_ft_classify(const pms_ft_ctx_t *c, pms_ft_verdict_t *v) {
    static const char *const side[] = { "sha256", "sha1", "sha512", "md5", "sfv", "nfo", "crc", "crc32" };
    static const char *const side_names[] = { "sha256sums", "sha1sums", "sha512sums", "md5sums",
                                              "sha256sums.txt", "md5sums.txt" };
    memset(v, 0, sizeof(*v));
    /* firmware: refused everywhere, never sent, never listed */
    if (pms_ft_ends_ci(c->low, ".pup") || (c->nhead >= 5 && !memcmp(c->pre, "SCEUF", 5))) {
        pms_ft_v(v, "firmware", !strncmp(c->low, "ps5update", 9) ? "ps5" : !strncmp(c->low, "ps4update", 9) ? "ps4" : "",
                 "refuse", (c->nhead >= 5 && !memcmp(c->pre, "SCEUF", 5)) ? "bytes" : "name", "send_firmware_refused");
        pms_ft_fmt(v, "pup");
        return 1;
    }
    if (pms_ft_split(c, v)) return 1;
    if (pms_ft_is_mount_ext(c->ext)) {
        pms_ft_mount_image(c, v);
        return 1;
    }
    int by = pms_ft_by_bytes(c, v);
    if (by == PMS_FT_BY_PACKAGE || by == PMS_FT_BY_ELF || by == PMS_FT_BY_IMAGE) return 1;
    memset(v, 0, sizeof(*v));
    if (by != PMS_FT_BY_NONE || pms_ft_set_member(c)) return 0;
    /* a cheat file: what the text sniff reaches when nothing above said anything */
    if (!strcmp(c->ext, "bin")) {
        if (!pms_ft_looks_text(c->pre, c->nhead)) return 0;
    } else {
        if (pms_ft_ext_in(c->ext, side, 8) || pms_ft_ext_in(c->low, side_names, 6)) return 0;
        if (!strcmp(c->ext, "mc4") && c->size) return 0;
    }
    if (memchr(c->pre, 0, c->nhead)) return 0;
    if (!pms_is_cheat_json((const char *)c->pre, c->npre)) return 0;
    pms_ft_cheat(c, v);
    return 1;
}

/* The spec's verdict for a file a console handles - a package, a split set, a mount image, an
   ELF, a cheat file, or firmware: 1 with *v filled. 0 for any other file (its lane decides; *v is
   cleared). -1 = NO VERDICT (*v is cleared): the 0x10560-byte buffer (or the name's) could not be
   allocated, or a mount-image name's first min(size, 0x10560) bytes could not all be read. Bytes that
   were never read prove nothing - read as zeros they would refuse a good image for a drive's one read
   error - so the caller's own rule decides then, as on the PC, where an unreadable file goes on
   unchecked. opts may be NULL: the console's own settings (PMS_FT_MAGIC_PROVEN, no PS5 update
   installs, no siblings). */
static inline int pms_ftype_verdict(const char *name, int fd, long long size, const pms_ft_opts_t *opts,
                             pms_ft_verdict_t *v) {
    pms_ft_opts_t none;
    pms_ft_ctx_t c;
    memset(&none, 0, sizeof(none));
    none.proven = PMS_FT_MAGIC_PROVEN;
    memset(&c, 0, sizeof(c));
    memset(v, 0, sizeof(*v));
    c.o = opts ? opts : &none;
    c.fd = fd;
    c.size = size < 0 ? 0 : size;
    c.name = pms_ft_base(name);
    /* the name whole: its extension decides the mount-image check and firmware, so no length
       may cut it (low and stem in one allocation) */
    size_t n = strlen(c.name);
    c.low = (char *)malloc(2 * n + 2);
    c.pre = (unsigned char *)malloc(PMS_FT_PREFIX);
    if (!c.low || !c.pre) {
        free(c.low);
        free(c.pre);
        return -1;
    }
    c.stem = c.low + n + 1;
    for (size_t i = 0; i <= n; i++) c.low[i] = pms_ft_lc(c.name[i]);
    const char *dot = strrchr(c.low, '.');
    c.ext = "";
    if (dot && dot > c.low) {
        c.ext = dot + 1;
        memcpy(c.stem, c.low, (size_t)(dot - c.low));
        c.stem[dot - c.low] = 0;
    } else {
        memcpy(c.stem, c.low, n + 1);
    }
    c.npre = pms_ft_read(fd, c.size, 0, c.pre, PMS_FT_PREFIX);
    c.nhead = c.npre < PMS_FT_HEAD ? c.npre : PMS_FT_HEAD;
    int unread = (long long)c.npre < (c.size < PMS_FT_PREFIX ? c.size : PMS_FT_PREFIX);
    int r = unread && pms_ft_is_mount_ext(c.ext) ? -1 : pms_ft_classify(&c, v);
    if (r == 1 && c.size > PMS_FT_FAT32_MAX) v->warns |= PMS_FT_W_FAT32_4GB;
    free(c.pre);
    free(c.low);
    return r;
}

#endif /* PMS_FTYPE_H */
