/* pms_note.h - THE VERSION NOTE BESIDE A FILE, WRITTEN AND READ ONE WAY ON BOTH CONSOLES.
 *
 * A note says which release a file is. Until 3.99.4 it was the tag alone, then "tag\nsha", and
 * every lane that wrote one did it by hand - so nothing could tell a note a press wrote from one
 * the boot wrote, and the boot kept putting its own copy back over updates the owner had taken.
 * The third line says WHO wrote it, which is what the boot keep rule (pms_keep.h) trusts.
 *
 *   line 1: tag      may be empty; at most 119 bytes; no control characters
 *   line 2: sha256   64 lowercase hex of the bytes the note describes, or empty
 *   line 3: k=v;k=v  optional; keys by, host, at, eboot; unknown keys are ignored
 *
 * LF only, no trailing LF. `by` is one of pc, console, phone, boot, slot, bundle, self - and
 * nothing else is written or read back.
 *
 * OLD READERS KEEP WORKING. A 3.99.4 console (dl_taken_version) and a 3.99.4 companion
 * (payloads.note_tag) both take the first line and nothing else, so a three-line note reads to
 * them exactly as a one-line note did. That is why the tag is cut at the first control character
 * and trimmed here as well: the line this writes is the line they read.
 *
 * WHAT A NOTE IS NOT. A note with no sha line (every note before 3.99.4, and one a 3.99.4
 * companion still writes) names no bytes; pms_note.sha is "" for it and the keep rule calls it
 * legacy. The parser never invents a sha from anything else in the text.
 *
 * Pure byte logic: no file I/O, no allocation, no locks - the caller reads and writes the file.
 * Needs from the host: nothing beyond <string.h> and <stdio.h>.
 */
#ifndef PMS_NOTE_H
#define PMS_NOTE_H

#include <stddef.h>
#include <string.h>
#include <stdio.h>

#define PMS_NOTE_TAG_MAX  119   /* bytes of a tag, as B1 allows */
#define PMS_NOTE_BY_MAX   15
#define PMS_NOTE_HOST_MAX 32
/* A whole note fits in this: 119 + 64 + "by=…;host=…;at=…;eboot=<64>" and the line breaks. */
#define PMS_NOTE_MAX      400
/* EVERY NUMBER IN THESE RECORDS IS 0 TO 10^18-1. 18 digits is what every reader here accepts, so
   a writer never writes a number its own reader would turn into 0 (epoch seconds are 10). */
#define PMS_NUM_MAX       999999999999999999LL

typedef struct {
    char      tag[PMS_NOTE_TAG_MAX + 1];  /* line 1, cut at a control character, trimmed */
    char      sha[65];                    /* line 2 when it is 64 hex (lowercased), else "" */
    char      by[PMS_NOTE_BY_MAX + 1];    /* one of B1's seven writers, else "" */
    long long at;                         /* 0 when absent */
    char      host[PMS_NOTE_HOST_MAX + 1];
    char      eboot[65];                  /* a folder app's eboot.bin sha, or "" */
    int       lines;                      /* lines in the text: 0 for an empty one */
} pms_note;

/* 1 when the n bytes at s are exactly 64 hex digits. */
static inline int pms_hex64_span(const char *s, size_t n) {
    if (!s || n != 64) return 0;
    for (size_t i = 0; i < 64; i++) {
        char c = s[i];
        if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F'))) return 0;
    }
    return 1;
}

static inline int pms_hex64_ok(const char *s) {
    return s && strlen(s) == 64 && pms_hex64_span(s, 64);
}

/* Copies 64 hex digits lowercased; out gets "" when the span is not one. */
static inline void pms_hex64_copy(const char *s, size_t n, char out[65]) {
    out[0] = 0;
    if (!pms_hex64_span(s, n)) return;
    for (size_t i = 0; i < 64; i++) {
        char c = s[i];
        out[i] = (c >= 'A' && c <= 'F') ? (char)(c - 'A' + 'a') : c;
    }
    out[64] = 0;
}

/* TWO SHAS ARE THE SAME FILE ONLY WHEN BOTH ARE REAL. Two blanks are "nobody knows", never a
   match - that is how a missing file used to equal a missing note. Case does not matter. */
static inline int pms_sha_eq(const char *a, const char *b) {
    if (!pms_hex64_ok(a) || !pms_hex64_ok(b)) return 0;
    for (size_t i = 0; i < 64; i++) {
        char x = a[i], y = b[i];
        if (x >= 'A' && x <= 'F') x = (char)(x - 'A' + 'a');
        if (y >= 'A' && y <= 'F') y = (char)(y - 'A' + 'a');
        if (x != y) return 0;
    }
    return 1;
}

/* A CONTROL BYTE, COMPARED UNSIGNED. A plain `char < 0x20` is also true for every byte of a
   UTF-8 character on these compilers (char is signed), which cut "v1.0-ñ" to "v1.0-". */
static inline int pms_note_ctl(unsigned char c) {
    return c < 0x20 || c == 0x7F;
}

/* Copies at most `max` bytes of `in` (n bytes, stopping at a control byte) into out, trimmed of
   ASCII spaces at both ends and never cut inside a UTF-8 character. Returns the length written.
   Only the space 0x20 is trimmed: a non-breaking space is part of the tag, as it is to every
   other reader of the same line. */
static inline size_t pms_note_clean(const char *in, size_t n, char *out, size_t max) {
    size_t len = 0;
    out[0] = 0;
    if (!in) return 0;
    size_t s = 0;
    while (s < n && in[s] == ' ') s++;                 /* leading spaces */
    size_t e = s;
    while (e < n && in[e] && !pms_note_ctl((unsigned char)in[e])) e++;
    while (e > s && in[e - 1] == ' ') e--;              /* trailing spaces */
    len = e - s;
    if (len > max) {
        len = max;
        /* Back off to the start of a character: a continuation byte is 10xxxxxx. */
        while (len > 0 && (((unsigned char)in[s + len]) & 0xC0) == 0x80) len--;
        while (len > 0 && in[s + len - 1] == ' ') len--;
    }
    memcpy(out, in + s, len);
    out[len] = 0;
    return len;
}

/* A short lowercase word, nothing else: the journal's and the ran record's `by` shape. */
static inline int pms_note_word_ok(const char *s, size_t n) {
    if (!s || n == 0 || n > PMS_NOTE_BY_MAX) return 0;
    for (size_t i = 0; i < n; i++) {
        char c = s[i];
        if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-' || c == '_')) return 0;
    }
    return 1;
}

/* 1 when the n bytes at s are exactly one of the words in `set` (NULL-terminated). */
static inline int pms_word_in(const char *const *set, const char *s, size_t n) {
    if (!s) return 0;
    for (size_t i = 0; set[i]; i++)
        if (strlen(set[i]) == n && !memcmp(set[i], s, n)) return 1;
    return 0;
}

/* B1'S WRITERS AND NO OTHER. The keep rule trusts a note by who wrote it, so a `by` this list does
   not hold is neither written nor read back: it would only be a word that looks like trust. */
static inline int pms_note_by_ok(const char *s, size_t n) {
    static const char *const W[] = { "pc", "console", "phone", "boot", "slot", "bundle", "self", NULL };
    return pms_word_in(W, s, n);
}

/* Reads 1 to 18 digits and nothing else into *out. 0 (and *out 0) for anything else - a sign, a
   space, a 19th digit - so no reader here ever overflows or reads half a number. */
static inline int pms_num_parse(const char *v, size_t vl, long long *out) {
    long long a = 0;
    *out = 0;
    if (!v || vl == 0 || vl > 18) return 0;
    for (size_t i = 0; i < vl; i++) {
        if (v[i] < '0' || v[i] > '9') return 0;
        a = a * 10 + (v[i] - '0');
    }
    *out = a;
    return 1;
}

/* WRITES A NOTE. Returns its length, or -1 when `out` is too small (out is then ""). Every field
   but the tag is optional: NULL, "" or 0 leave it out, and a field that is not what B1 allows (a
   sha that is not 64 hex, a `by` that is not one of B1's seven, a time outside 1..10^18-1) is left
   out rather than written wrong. The host loses ';', '=' and control bytes and is cut to 32
   bytes. Keys are written in the order by, host, at, eboot. A note with no sha and no third line
   is the one-line note old readers always wrote. */
static inline int pms_note_format(char *out, size_t osz, const char *tag, const char *sha,
                                  const char *by, long long at, const char *host,
                                  const char *eboot) {
    /* Small on purpose: the PS4 builds at -O0, where every local of a function sits in its frame. */
    char t[PMS_NOTE_TAG_MAX + 1], h[PMS_NOTE_HOST_MAX + 1], hs[65] = {0}, he[65] = {0};
    char meta[192];
    size_t mn = 0;
    if (!out || !osz) return -1;
    out[0] = 0;
    pms_note_clean(tag, tag ? strlen(tag) : 0, t, PMS_NOTE_TAG_MAX);
    if (sha) pms_hex64_copy(sha, strlen(sha), hs);
    if (eboot) pms_hex64_copy(eboot, strlen(eboot), he);
    h[0] = 0;
    if (host) {
        /* drop the separators first, then clean it as any other line */
        char raw[PMS_NOTE_HOST_MAX * 4 + 8];
        size_t rn = 0;
        for (size_t i = 0; host[i] && rn + 1 < sizeof(raw); i++)
            if (host[i] != ';' && host[i] != '=') raw[rn++] = host[i];
        raw[rn] = 0;
        pms_note_clean(raw, rn, h, PMS_NOTE_HOST_MAX);
    }
    meta[0] = 0;
    if (by && pms_note_by_ok(by, strlen(by)))
        mn += (size_t)snprintf(meta + mn, sizeof(meta) - mn, "by=%s", by);
    if (h[0])
        mn += (size_t)snprintf(meta + mn, sizeof(meta) - mn, "%shost=%s", mn ? ";" : "", h);
    if (at > 0 && at <= PMS_NUM_MAX)
        mn += (size_t)snprintf(meta + mn, sizeof(meta) - mn, "%sat=%lld", mn ? ";" : "", at);
    if (he[0])
        mn += (size_t)snprintf(meta + mn, sizeof(meta) - mn, "%seboot=%s", mn ? ";" : "", he);
    int n;
    if (meta[0])     n = snprintf(out, osz, "%s\n%s\n%s", t, hs, meta);
    else if (hs[0])  n = snprintf(out, osz, "%s\n%s", t, hs);
    else             n = snprintf(out, osz, "%s", t);
    if (n < 0 || (size_t)n >= osz) { out[0] = 0; return -1; }
    return n;
}

/* READS A NOTE. Never fails: a NULL or empty text gives an empty note (lines 0). Line 1 is read
   as old readers read it - up to the first control byte - but compared unsigned, so a UTF-8 tag
   survives, and trimmed of ASCII spaces. Line 2 counts only when it is a sha. On line 3 the LAST
   value of a key wins, even when it is not a valid one (by=pc;by=bad! reads as no by), and
   anything that is not one of the four keys is ignored. A trailing CR on a line (a note somebody
   saved on Windows) is ignored. Returns n->lines. */
static inline int pms_note_parse(const char *text, pms_note *n) {
    if (!n) return 0;
    memset(n, 0, sizeof(*n));
    if (!text || !text[0]) return 0;
    const char *line[3] = { text, NULL, NULL };
    size_t len[3] = { 0, 0, 0 };
    int k = 0;
    const char *p = text;
    for (;;) {
        const char *nl = strchr(p, '\n');
        size_t l = nl ? (size_t)(nl - p) : strlen(p);
        if (k < 3) { line[k] = p; len[k] = l; }
        k++;
        if (!nl) break;
        p = nl + 1;
        if (!*p) break;                                /* "tag\n" is one line */
    }
    n->lines = k;
    for (int i = 0; i < 3 && i < k; i++)
        while (len[i] > 0 && (line[i][len[i] - 1] == '\r' || line[i][len[i] - 1] == ' ')) len[i]--;
    pms_note_clean(line[0], len[0], n->tag, PMS_NOTE_TAG_MAX);
    if (k >= 2) pms_hex64_copy(line[1], len[1], n->sha);
    if (k >= 3) {
        const char *q = line[2], *end = line[2] + len[2];
        while (q < end) {
            const char *semi = q;
            while (semi < end && *semi != ';') semi++;
            const char *eq = q;
            while (eq < semi && *eq != '=') eq++;
            if (eq < semi) {
                size_t kl = (size_t)(eq - q), vl = (size_t)(semi - eq - 1);
                const char *v = eq + 1;
                if (kl == 2 && !memcmp(q, "by", 2)) {
                    n->by[0] = 0;
                    if (pms_note_by_ok(v, vl)) { memcpy(n->by, v, vl); n->by[vl] = 0; }
                } else if (kl == 4 && !memcmp(q, "host", 4)) {
                    pms_note_clean(v, vl, n->host, PMS_NOTE_HOST_MAX);
                } else if (kl == 2 && !memcmp(q, "at", 2)) {
                    (void)pms_num_parse(v, vl, &n->at);
                } else if (kl == 5 && !memcmp(q, "eboot", 5)) {
                    pms_hex64_copy(v, vl, n->eboot);
                }
            }
            q = semi < end ? semi + 1 : end;
        }
    }
    return n->lines;
}

/* A note that names bytes (it has a sha line). Every note before 3.99.4 does not. */
static inline int pms_note_is_v2(const pms_note *n) {
    return n && n->sha[0] != 0;
}

static inline int pms_note_by_is(const pms_note *n, const char *word) {
    return n && word && !strcmp(n->by, word);
}

/* ---- the journal line (CONTRACT_3995 B3) -------------------------------------------------- */

/* ONE LINE OF /data/pkg-mutant-shop/payloads/.known: "<sha64> <stem> <by> <at> <tag>\n".
   Which release a sha is, written by the console's own lanes and by POST /api/payloads/record, so
   the console can name its bytes with no PC answering. The tag is last because it is the only
   field that may be empty; it is read to the end of the line. The newest line for a sha wins -
   that is the reader's rule (the console keeps the whole file parsed in memory).

   A WRITER THAT APPENDS looks at the file's last byte first and writes an LF when it is not one.
   A power cut in the middle of an append leaves a line with no LF, which pms_journal_parse
   refuses; the next append would otherwise run on from it and make one long line of two. */
#define PMS_JOURNAL_STEM_MAX 63
#define PMS_JOURNAL_MAX      (64 + 1 + PMS_JOURNAL_STEM_MAX + 1 + PMS_NOTE_BY_MAX + 1 + 20 + 1 \
                              + PMS_NOTE_TAG_MAX + 2)

typedef struct {
    char      sha[65];
    char      stem[PMS_JOURNAL_STEM_MAX + 1];  /* a payload stem, or a lowercase title id */
    char      by[PMS_NOTE_BY_MAX + 1];
    long long at;
    char      tag[PMS_NOTE_TAG_MAX + 1];
} pms_journal_line;

/* A stem is one printable word: no space, no control byte, nothing outside ASCII. */
static inline int pms_journal_stem_ok(const char *s, size_t n) {
    if (!s || n == 0 || n > PMS_JOURNAL_STEM_MAX) return 0;
    for (size_t i = 0; i < n; i++) {
        unsigned char c = (unsigned char)s[i];
        if (c <= 0x20 || c >= 0x7F) return 0;
    }
    return 1;
}

/* Writes one journal line WITH its LF. Returns its length, or -1 when a field is not what B3
   allows (a sha that is not 64 hex, an empty or spaced stem, a `by` that is not a word, a time
   outside 0..10^18-1) or `out` is too small; out is then "". The tag is cleaned as a note's is. */
static inline int pms_journal_format(char *out, size_t osz, const char *sha, const char *stem,
                                     const char *by, long long at, const char *tag) {
    char hs[65], t[PMS_NOTE_TAG_MAX + 1];
    if (!out || !osz) return -1;
    out[0] = 0;
    if (!sha) return -1;
    pms_hex64_copy(sha, strlen(sha), hs);
    if (!hs[0] || !stem || !pms_journal_stem_ok(stem, strlen(stem))
        || !by || !pms_note_word_ok(by, strlen(by)) || at < 0 || at > PMS_NUM_MAX)
        return -1;
    pms_note_clean(tag, tag ? strlen(tag) : 0, t, PMS_NOTE_TAG_MAX);
    int n = snprintf(out, osz, "%s %s %s %lld %s\n", hs, stem, by, at, t);
    if (n < 0 || (size_t)n >= osz) { out[0] = 0; return -1; }
    return n;
}

/* Reads one journal line: the n bytes at `line` INCLUDING the LF that ends it (a CR before the LF
   is allowed). 1 when it is a whole record, 0 when it is not.
   THE LF IS THE PROOF THAT THE LINE IS WHOLE. pms_journal_format always writes one, and a power
   cut in the middle of an append leaves the last line without it. Cut inside its time or its tag,
   such a line would otherwise read as a record - "1.7be" for "1.7beta7" - and, being the newest
   line for its sha, it would name those bytes ahead of the note and PAYLOAD_KNOWN (A3 step 1). */
static inline int pms_journal_parse(const char *line, size_t n, pms_journal_line *j) {
    if (!j) return 0;
    memset(j, 0, sizeof(*j));
    if (!line || n == 0 || line[n - 1] != '\n') return 0;
    n--;
    if (n > 0 && line[n - 1] == '\r') n--;
    const char *p = line, *end = line + n;
    const char *f[4];
    size_t fl[4];
    for (int k = 0; k < 4; k++) {                      /* sha, stem, by, at: one space after each */
        const char *s = p;
        while (p < end && *p != ' ') p++;
        f[k] = s;
        fl[k] = (size_t)(p - s);
        if (p < end) p++;
    }
    /* A field may not be empty or malformed: that is what refuses a line cut before its time. */
    long long at = 0;
    if (!pms_hex64_span(f[0], fl[0]) || !pms_journal_stem_ok(f[1], fl[1])
        || !pms_note_word_ok(f[2], fl[2]) || !pms_num_parse(f[3], fl[3], &at))
        return 0;
    pms_hex64_copy(f[0], fl[0], j->sha);
    memcpy(j->stem, f[1], fl[1]);
    j->stem[fl[1]] = 0;
    memcpy(j->by, f[2], fl[2]);
    j->by[fl[2]] = 0;
    j->at = at;
    pms_note_clean(p, (size_t)(end - p), j->tag, PMS_NOTE_TAG_MAX);
    return 1;
}

/* ---- the ran record (CONTRACT_3995 A5) ---------------------------------------------------- */

/* /data/pkg-mutant-shop/ran/<stem>: which bytes THIS app last started for a stem, and in which
   boot. "sha=<64>\npath=<abs>\nboot=<boot mark>\nup=<uptime s>\nat=<epoch>\nby=<word>\n", every
   key always written and the text always ending in LF, so a record that lacks either was cut
   short (a power cut, or a .part that never finished) and is not a record at all (G5.5). */
#define PMS_RAN_PATH_MAX 511
#define PMS_RAN_MAX      (PMS_RAN_PATH_MAX + 200)

typedef struct {
    char      sha[65];
    char      path[PMS_RAN_PATH_MAX + 1];
    long long boot;          /* tls_boot_mark() when it was started: wall clock minus uptime */
    long long up;            /* the console's uptime then, in seconds */
    long long at;            /* the wall clock then */
    char      by[PMS_NOTE_BY_MAX + 1];  /* run, apply, boot, place, self, pc, autoload */
    long long pid;           /* the process that start made, 0 unknown (4.0.0, optional: see pms_ran_format) */
} pms_ran;

/* A5'S STARTERS AND NO OTHER: who started it, as the record's `by` may say. */
static inline int pms_ran_by_ok(const char *s, size_t n) {
    static const char *const W[] = { "run", "apply", "boot", "place", "self", "pc", "autoload", NULL };
    return pms_word_in(W, s, n);
}

/* An absolute path with no control byte that fits the record. Taken exactly - not trimmed. */
static inline int pms_ran_path_ok(const char *s, size_t n) {
    if (!s || n == 0 || n > PMS_RAN_PATH_MAX || s[0] != '/') return 0;
    for (size_t i = 0; i < n; i++)
        if (pms_note_ctl((unsigned char)s[i])) return 0;
    return 1;
}

/* A number this record can carry; anything else is written as 0, which every reader takes as
   "unknown" - a wall clock not yet set can make a boot mark negative. */
static inline long long pms_ran_clamp(long long v) {
    return (v < 0 || v > PMS_NUM_MAX) ? 0 : v;
}

/* Returns the text's length, or -1 when the sha is not 64 hex, the path is not absolute or holds a
   control byte, `by` is not one of A5's starters, or out is too small (out is then ""). A number
   outside 0..10^18-1 is written as 0.
   A LAST LINE pid=<n> ONLY WHEN THE PROCESS IS KNOWN (4.0.0): a payload that gives its process no name of
   its own can be found by nothing else. A reader older than that skips the key, and a record without it
   is whole. */
static inline int pms_ran_format(char *out, size_t osz, const pms_ran *r) {
    char hs[65];
    if (!out || !osz) return -1;
    out[0] = 0;
    if (!r) return -1;
    pms_hex64_copy(r->sha, strlen(r->sha), hs);
    if (!hs[0] || !pms_ran_path_ok(r->path, strlen(r->path)) || !pms_ran_by_ok(r->by, strlen(r->by)))
        return -1;
    int n = snprintf(out, osz, "sha=%s\npath=%s\nboot=%lld\nup=%lld\nat=%lld\nby=%s\n",
                     hs, r->path, pms_ran_clamp(r->boot), pms_ran_clamp(r->up),
                     pms_ran_clamp(r->at), r->by);
    if (n >= 0 && (size_t)n < osz && pms_ran_clamp(r->pid) > 0) {
        int m = snprintf(out + n, osz - (size_t)n, "pid=%lld\n", r->pid);
        n = m < 0 ? m : n + m;
    }
    if (n < 0 || (size_t)n >= osz) { out[0] = 0; return -1; }
    return n;
}

/* READS A RAN RECORD. 1 only for a WHOLE one: the text ends in LF, and sha, path, boot, up, at and
   by are all there and valid, in any order (the last of a repeated key wins). `pid` is optional, and
   one that is no number is 0. Keys it does not
   know are ignored and a CR before an LF is allowed. For anything else it returns 0 and *r is
   cleared - "sha=<64>\npath=/data/pl" is the start of a record, not a record whose path is
   "/data/pl". */
static inline int pms_ran_parse(const char *text, pms_ran *r) {
    enum { RS = 1, RP = 2, RB = 4, RU = 8, RA = 16, RY = 32, RALL = 63 };
    unsigned seen = 0;
    if (!r) return 0;
    memset(r, 0, sizeof(*r));
    if (!text) return 0;
    size_t tl = strlen(text);
    if (tl == 0 || text[tl - 1] != '\n') return 0;
    const char *p = text;
    while (*p) {
        const char *nl = strchr(p, '\n');             /* found for every line: the text ends in one */
        size_t l = nl ? (size_t)(nl - p) : strlen(p);
        while (l > 0 && p[l - 1] == '\r') l--;
        const char *eq = memchr(p, '=', l);
        if (eq) {
            size_t kl = (size_t)(eq - p), vl = l - kl - 1;
            const char *v = eq + 1;
            unsigned bit = 0;
            int good = 0;
            if (kl == 3 && !memcmp(p, "sha", 3)) {
                bit = RS;
                pms_hex64_copy(v, vl, r->sha);
                good = r->sha[0] != 0;
            } else if (kl == 4 && !memcmp(p, "path", 4)) {
                bit = RP;
                r->path[0] = 0;
                if (pms_ran_path_ok(v, vl)) { memcpy(r->path, v, vl); r->path[vl] = 0; good = 1; }
            } else if (kl == 4 && !memcmp(p, "boot", 4)) {
                bit = RB; good = pms_num_parse(v, vl, &r->boot);
            } else if (kl == 2 && !memcmp(p, "up", 2)) {
                bit = RU; good = pms_num_parse(v, vl, &r->up);
            } else if (kl == 2 && !memcmp(p, "at", 2)) {
                bit = RA; good = pms_num_parse(v, vl, &r->at);
            } else if (kl == 2 && !memcmp(p, "by", 2)) {
                bit = RY;
                r->by[0] = 0;
                if (pms_ran_by_ok(v, vl)) { memcpy(r->by, v, vl); r->by[vl] = 0; good = 1; }
            } else if (kl == 3 && !memcmp(p, "pid", 3)) {
                if (!pms_num_parse(v, vl, &r->pid)) r->pid = 0;
            }
            if (bit) seen = good ? (seen | bit) : (seen & ~bit);
        }
        if (!nl) break;
        p = nl + 1;
    }
    if (seen != RALL) { memset(r, 0, sizeof(*r)); return 0; }
    return 1;
}

/* WAS IT STARTED IN THIS BOOT? Two tests, because each alone is fooled by something:
   - the boot mark is the wall clock minus the uptime, so NTP or the RTC moving the clock after
     boot shifts it - hence the 120 s tolerance the TLS note already uses, not equality;
   - uptime does not move with the clock, and a record made in this boot was made at an uptime
     no later than now - so a record whose start time merely falls near this boot's is refused
     when it claims an uptime this boot has not reached.
   0 when either boot mark is unknown. */
static inline int pms_ran_now(const pms_ran *r, long long cur_boot, long long cur_up) {
    if (!r || !r->sha[0] || r->boot <= 0 || cur_boot <= 0) return 0;
    long long d = r->boot - cur_boot;
    if (d < 0) d = -d;
    return d <= 120 && r->up <= cur_up;
}

#endif /* PMS_NOTE_H */
