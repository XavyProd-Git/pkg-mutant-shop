/* Drives shared/pms_ftype.h on a PC so its answers can be held to companion/filetypes.py and
 * companion/pkg_meta.py - the spec in tools/fixtures/filetype_cases.json and every other file
 * tools/test_ftype_c.py builds.
 *
 *   ftype_harness cases <cases.txt> <work-dir> [stack-bytes]
 *                                                one JSON line per case (below); with stack-bytes
 *                                                every case is read on a thread with that stack,
 *                                                the way a PS4 connection thread reads it
 *   ftype_harness cheats <blob>                  pms_is_cheat_json over records: u32 LE length,
 *                                                then the bytes; one 0/1 line per record
 *   ftype_harness consts                         the header's constants the PC must share
 *   ftype_harness needs <probes.txt>             pms_ft_pkg_needs over lines "kind<TAB>tid-hex<TAB>
 *                                                origin-hex"; one JSON array per line. A NUL byte in
 *                                                the title id or the origin ends it there and marks
 *                                                it cut - what json_str_after does with \u0000
 *                                                (pms_ft_jnul)
 *
 * A case line is tab-separated:
 *   R  id  name-hex  size  proven  lih  siblings  runs     a file of `size` zero bytes with each
 *                                                          run (offset:hex, comma-separated) laid
 *                                                          over it, made SPARSE in <work-dir>; a ninth
 *                                                          field N: only its first N bytes can be read
 *                                                          while it is judged, a read past them fails
 *                                                          (EIO) as it does on a drive with a bad sector
 *   P  id  name-hex  path  proven  lih  siblings           a file that is already there
 * name and siblings are hex (siblings comma-separated), proven the PMS_FT_FMT_* bits - or "-" for
 * the console's own set, PMS_FT_MAGIC_PROVEN (a case naming no magic_proven: the PC then uses its
 * MAGIC_PROVEN, a console its g_image_proven) - lih 0/1.
 *
 * The functions are the shipped ones, included exactly as the consoles include them - only their
 * pread goes through ft_pread, which can fail past an offset; nothing in this file classifies
 * anything. json_str_after is not copied either: tools/test_ftype_c.py lifts the consoles' own out
 * of ps5-app/onconsole/server.c (and ps4-app/onconsole/cheat_core.h) and names the file with
 * -DFTYPE_HOST. Built only by tools/test_ftype_c.py, with -Wframe-larger-than=4096
 * as an error - this file is under the same stack rule as the header.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <pthread.h>

#ifndef FTYPE_HOST
#error "build this with tools/test_ftype_c.py: it names the consoles' json_str_after with -DFTYPE_HOST"
#endif

/* A drive that stops reading at g_read_end (-1: never). */
static long long g_read_end = -1;
static ssize_t ft_pread(int fd, void *buf, size_t n, off_t off) {
    if (g_read_end >= 0) {
        if ((long long)off >= g_read_end) { errno = EIO; return -1; }
        if ((long long)n > g_read_end - (long long)off) n = (size_t)(g_read_end - (long long)off);
    }
    return pread(fd, buf, n, off);
}
#define pread ft_pread
#include FTYPE_HOST
#include "pms_ftype.h"

/* ---- JSON out ---- */
static void jstr(const char *s) {
    putchar('"');
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) {
        if (*p == '"' || *p == 0x5C) { putchar(0x5C); putchar(*p); }
        else if (*p < 0x20 || *p == 0x7F) printf("\\u%04x", *p);
        else putchar(*p);
    }
    putchar('"');
}

static void kstr(const char *k, const char *v, int *first) {
    printf("%s\"%s\":", *first ? "" : ",", k);
    jstr(v);
    *first = 0;
}

static void kint(const char *k, long long v, int *first) {
    printf("%s\"%s\":%lld", *first ? "" : ",", k, v);
    *first = 0;
}

static void kull(const char *k, unsigned long long v, int *first) {
    printf("%s\"%s\":%llu", *first ? "" : ",", k, v);
    *first = 0;
}

static void kbool(const char *k, int v, int *first) {
    printf("%s\"%s\":%s", *first ? "" : ",", k, v ? "true" : "false");
    *first = 0;
}

static void print_verdict(const pms_ft_verdict_t *v) {
    int f = 1;
    printf("{");
    kstr("kind", v->kind, &f);
    kstr("platform", v->platform, &f);
    kstr("action", v->action, &f);
    kstr("dest", v->dest, &f);
    kstr("why", v->why, &f);
    kstr("confidence", v->confidence, &f);
    /* warns sorted by name, as the PC's verdict carries them */
    int order[PMS_FT_W_COUNT];
    for (int i = 0; i < PMS_FT_W_COUNT; i++) {
        int j = i;
        while (j > 0 && strcmp(pms_ft_warn_names[order[j - 1]], pms_ft_warn_names[i]) > 0) {
            order[j] = order[j - 1];
            j--;
        }
        order[j] = i;
    }
    printf(",\"warns\":[");
    for (int k = 0, n = 0; k < PMS_FT_W_COUNT; k++)
        if (v->warns & (1u << order[k])) { if (n++) putchar(','); jstr(pms_ft_warn_names[order[k]]); }
    printf("],\"needs\":[");
    for (int i = 0; i < v->nneeds; i++) { if (i) putchar(','); jstr(v->needs[i]); }
    printf("],\"facts\":{");
    int g = 1;
    if (v->has & PMS_FT_F_FORMAT) kstr("format", v->format, &g);
    if (v->has & PMS_FT_F_WRAPPER) kstr("wrapper", v->wrapper, &g);
    if (v->has & PMS_FT_F_TITLE_ID) kstr("title_id", v->title_id, &g);
    if (v->has & PMS_FT_F_CONTENT_ID) kstr("content_id", v->content_id, &g);
    if (v->has & PMS_FT_F_TITLE) kstr("title", v->title, &g);
    if (v->has & PMS_FT_F_VERSION) kstr("version", v->version, &g);
    if (v->has & PMS_FT_F_CATEGORY) kstr("category", v->category, &g);
    if (v->has & PMS_FT_F_PKG_KIND) kstr("pkg_kind", v->pkg_kind, &g);
    if (v->has & PMS_FT_F_CONTENT_TYPE) kull("content_type", v->content_type, &g);
    if (v->has & PMS_FT_F_CONTENT_FLAGS) kull("content_flags", v->content_flags, &g);
    if (v->has & PMS_FT_F_INSTALL_SIZE) kint("install_size", v->install_size, &g);
    if (v->has & PMS_FT_F_REQUIRED_FW) kstr("required_fw", v->required_fw, &g);
    if (v->has & PMS_FT_F_ORIGIN) kstr("origin_version", v->origin_version, &g);
    if (v->has & PMS_FT_F_FAKE) kbool("fake", v->fake == 1, &g);
    if (v->has & PMS_FT_F_GROUP) kstr("group", v->group, &g);
    if (v->has & PMS_FT_F_PART) {
        if (v->part_sc) kstr("part", "sc", &g);
        else kint("part", v->part, &g);
    }
    if (v->has & PMS_FT_F_PARTS) kint("parts", v->parts, &g);
    if (v->has & PMS_FT_F_VOLUME_NO) kint("volume", v->volume_no, &g);
    if (v->has & PMS_FT_F_VOLUME_NAME) kstr("volume", v->volume_name, &g);
    if (v->has & PMS_FT_F_SYSTEM) kstr("system", v->system, &g);
    if (v->has & PMS_FT_F_DISC_ID) kstr("disc_id", v->disc_id, &g);
    if (v->has & PMS_FT_F_BOOT) kstr("boot", v->boot, &g);
    if (v->has & PMS_FT_F_PFS_VERSION) {
        if (v->pfs_short) kint("pfs_version", -1, &g);
        else kull("pfs_version", v->pfs_version, &g);
    }
    if (v->has & PMS_FT_F_ELF_TYPE) kint("elf_type", v->elf_type, &g);
    if (v->has & PMS_FT_F_MACHINE) kint("machine", v->machine, &g);
    if (v->has & PMS_FT_F_ELF_CLASS) kint("elf_class", v->elf_class, &g);
    printf("}}");
}

static void print_pkg(const pms_pkg_facts_t *p, int ok) {
    int f = 1;
    printf("{");
    kint("ok", ok, &f);
    kstr("wrapper", p->wrapper, &f);
    kint("header_ok", p->header_ok, &f);
    kint("wrapper_ok", p->wrapper_ok, &f);
    kull("cnt_base", p->cnt_base, &f);
    kint("fake", p->fake, &f);
    kint("layout_ok", p->layout_ok, &f);
    kull("lih_len", p->lih_len, &f);
    kull("entry_count", p->entry_count, &f);
    kull("table_off", p->table_off, &f);
    kull("content_type", p->content_type, &f);
    kull("content_flags", p->content_flags, &f);
    kull("body_end", p->body_end, &f);
    kint("install_size", p->install_size, &f);
    kstr("cnt_content_id", p->cnt_content_id, &f);
    kint("param_found", p->param_found, &f);
    kint("param_ok", p->param_ok, &f);
    kstr("title_id", p->title_id, &f);
    kstr("content_id", p->content_id, &f);
    kstr("title", p->title, &f);
    kstr("version", p->version, &f);
    kstr("category", p->category, &f);
    kstr("kind", p->kind, &f);
    kstr("platform", p->platform, &f);
    kstr("required_fw", p->required_fw, &f);
    kstr("origin_version", p->origin_version, &f);
    kint("truncated", p->truncated, &f);
    printf("}");
}

/* ---- the case file ---- */
static int unhex(const char *s, size_t n, unsigned char *out) {
    for (size_t i = 0; i < n; i += 2) {
        int a = pms_ft_hexv((unsigned char)s[i]), b = (i + 1 < n) ? pms_ft_hexv((unsigned char)s[i + 1]) : -1;
        if (a < 0 || b < 0) return -1;
        out[i / 2] = (unsigned char)(a * 16 + b);
    }
    return (int)(n / 2);
}

/* The tab-separated fields of a line, in place. */
static int split_tabs(char *line, char **f, int max) {
    int n = 0;
    f[n++] = line;
    for (char *p = line; *p && n < max; p++)
        if (*p == '\t') { *p = 0; f[n++] = p + 1; }
    return n;
}

/* Lays each run over a sparse file of `size` bytes. */
static int make_sparse(const char *path, long long size, const char *runs) {
    int fd = open(path, O_RDWR | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return -1;
    if (ftruncate(fd, (off_t)size) != 0) { close(fd); return -1; }
    const char *p = runs;
    unsigned char *buf = NULL;
    size_t cap = 0;
    while (*p) {
        char *end = NULL;
        long long off = strtoll(p, &end, 10);
        if (!end || *end != ':') break;
        const char *h = end + 1, *he = h;
        while (*he && *he != ',') he++;
        size_t hl = (size_t)(he - h);
        if (hl / 2 + 1 > cap) {
            cap = hl / 2 + 1;
            unsigned char *nb = (unsigned char *)realloc(buf, cap);
            if (!nb) { free(buf); close(fd); return -1; }
            buf = nb;
        }
        int n = unhex(h, hl, buf);
        if (n < 0 || pwrite(fd, buf, (size_t)n, (off_t)off) != n) { free(buf); close(fd); return -1; }
        p = *he ? he + 1 : he;
    }
    free(buf);
    close(fd);
    return 0;
}

/* name or sibling hex -> a malloc'ed string */
static char *unhex_str(const char *h) {
    size_t n = strlen(h);
    char *s = (char *)malloc(n / 2 + 1);
    if (!s) return NULL;
    int k = unhex(h, n, (unsigned char *)s);
    s[k < 0 ? 0 : k] = 0;
    return s;
}

static int run_case(char *line, const char *work) {
    char *f[9];
    int nf = split_tabs(line, f, 9);
    if (nf < 7) return -1;
    int sparse = !strcmp(f[0], "R");
    if (sparse && nf < 8) return -1;
    char path[1200];
    char *name = unhex_str(f[2]);
    if (!name) return -1;
    if (sparse) {
        snprintf(path, sizeof(path), "%s/case.bin", work);
        if (make_sparse(path, atoll(f[3]), f[7]) != 0) { free(name); return -1; }
    } else {
        snprintf(path, sizeof(path), "%s", f[3]);
    }
    /* siblings */
    char *sib[64];
    int nsib = 0;
    for (char *s = f[6]; *s && nsib < 64;) {
        char *e = strchr(s, ',');
        if (e) *e = 0;
        sib[nsib] = unhex_str(s);
        if (sib[nsib]) nsib++;
        if (!e) break;
        s = e + 1;
    }
    int fd = open(path, O_RDONLY);
    struct stat st;
    if (fd < 0 || fstat(fd, &st) != 0) { free(name); return -1; }
    pms_ft_opts_t o;
    memset(&o, 0, sizeof(o));
    o.proven = strcmp(f[4], "-") ? (unsigned)atoi(f[4]) : PMS_FT_MAGIC_PROVEN;
    o.lih_installable = atoi(f[5]);
    o.siblings = (const char *const *)sib;
    o.nsib = nsib;
    pms_ft_verdict_t *v = (pms_ft_verdict_t *)malloc(sizeof(*v));
    pms_pkg_facts_t *pk = (pms_pkg_facts_t *)malloc(sizeof(*pk));
    unsigned char *pre = (unsigned char *)malloc(PMS_FT_PREFIX);
    if (!v || !pk || !pre) { free(v); free(pk); free(pre); free(name); close(fd); return -1; }
    g_read_end = sparse && nf > 8 ? atoll(f[8]) : -1;
    int claimed = pms_ftype_verdict(name, fd, (long long)st.st_size, &o, v);
    g_read_end = -1;
    size_t npre = pms_ft_read(fd, (long long)st.st_size, 0, pre, PMS_FT_PREFIX);
    size_t nhead = npre < PMS_FT_HEAD ? npre : PMS_FT_HEAD;
    int ok = pms_pkg_facts(fd, (long long)st.st_size, pk);
    static const char *const elfk[] = { "", "payload", "prx", "wrong_arch" };
    int f1 = 1;
    printf("{");
    kstr("id", f[1], &f1);
    kint("claimed", claimed, &f1);
    printf(",\"verdict\":");
    print_verdict(v);
    printf(",\"probe\":{");
    int g = 1;
    kstr("elf", elfk[pms_elf_kind(pre, nhead)], &g);
    kint("cheat", pms_is_cheat_json((const char *)pre, npre), &g);
    kint("text", pms_ft_looks_text(pre, nhead), &g);
    kint("magic_ffpfsc", pms_image_magic_ok(".ffpfsc", fd), &g);
    kint("magic_ffpfs", pms_image_magic_ok("ffpfs", fd), &g);
    kint("magic_ffpkg", pms_image_magic_ok(".FFPKG", fd), &g);
    kint("magic_exfat", pms_image_magic_ok(".exfat", fd), &g);
    kint("magic_other", pms_image_magic_ok(".iso", fd), &g);
    printf(",\"pkg\":");
    print_pkg(pk, ok);
    printf("}}\n");
    close(fd);
    if (sparse) unlink(path);
    for (int i = 0; i < nsib; i++) free(sib[i]);
    free(v);
    free(pk);
    free(pre);
    free(name);
    return 0;
}

static int mode_cases(const char *file, const char *work) {
    FILE *in = fopen(file, "rb");
    if (!in) { fprintf(stderr, "cannot open %s\n", file); return 2; }
    size_t cap = 1 << 16, len = 0;
    char *line = (char *)malloc(cap);
    int c, bad = 0;
    if (!line) { fclose(in); return 2; }
    while ((c = fgetc(in)) != EOF || len) {
        if (c != EOF && c != '\n') {
            if (len + 2 > cap) {
                char *nl = (char *)realloc(line, cap * 2);
                if (!nl) { free(line); fclose(in); return 2; }
                line = nl;
                cap *= 2;
            }
            if (c != '\r') line[len++] = (char)c;
            continue;
        }
        line[len] = 0;
        if (len && run_case(line, work) != 0) {
            printf("{\"error\":\"case could not be run\"}\n");
            bad++;
        }
        fflush(stdout);
        len = 0;
        if (c == EOF) break;
    }
    free(line);
    fclose(in);
    return bad ? 1 : 0;
}

static int mode_cheats(const char *file) {
    FILE *in = fopen(file, "rb");
    unsigned char lb[4];
    char *buf = NULL;
    size_t cap = 0;
    if (!in) return 2;
    while (fread(lb, 1, 4, in) == 4) {
        size_t n = (size_t)pms_ft_le32(lb);
        if (n + 1 > cap) {
            char *nb = (char *)realloc(buf, n + 1);
            if (!nb) { free(buf); fclose(in); return 2; }
            buf = nb;
            cap = n + 1;
        }
        if (fread(buf, 1, n, in) != n) break;
        printf("%d\n", pms_is_cheat_json(buf, n));
    }
    free(buf);
    fclose(in);
    return 0;
}

static int mode_consts(void) {
    int f = 1;
    printf("{");
    kint("magic_proven", PMS_FT_MAGIC_PROVEN, &f);
    kint("fmt_ffpfsc", PMS_FT_FMT_FFPFSC, &f);
    kint("fmt_ffpfs", PMS_FT_FMT_FFPFS, &f);
    kint("fmt_ffpkg", PMS_FT_FMT_FFPKG, &f);
    kint("fmt_exfat", PMS_FT_FMT_EXFAT, &f);
    kint("table_rows", PMS_FT_TABLE_ROWS, &f);
    kint("param_cap", PMS_FT_PARAM_CAP, &f);
    kint("cheat_window", PMS_FT_CHEAT_WINDOW, &f);
    kint("int_digits", PMS_FT_INT_DIGITS, &f);
    printf(",\"warns\":[");
    for (int i = 0; i < PMS_FT_W_COUNT; i++) { if (i) putchar(','); jstr(pms_ft_warn_names[i]); }
    printf("]}\n");
    return 0;
}

/* hex -> a malloc'ed C string; a NUL byte inside ends the string there and sets `bit` in *cut */
static char *unhex_cut(const char *h, unsigned *cut, unsigned bit) {
    size_t n = strlen(h);
    char *s = (char *)malloc(n / 2 + 1);
    if (!s) return NULL;
    int k = unhex(h, n, (unsigned char *)s);
    if (k < 0) { free(s); return NULL; }
    s[k] = 0;
    if (strlen(s) < (size_t)k) *cut |= bit;
    return s;
}

static int mode_needs(const char *file) {
    FILE *in = fopen(file, "rb");
    char *line = (char *)malloc(8192);
    pms_ft_verdict_t *v = (pms_ft_verdict_t *)malloc(sizeof(*v));
    int bad = 0;
    if (!in || !line || !v) { if (in) fclose(in); free(line); free(v); return 2; }
    while (fgets(line, 8192, in)) {
        char *f[3], *tid = NULL, *org = NULL;
        unsigned cut = 0;
        line[strcspn(line, "\r\n")] = 0;
        if (!line[0]) continue;
        if (split_tabs(line, f, 3) < 3 || (tid = unhex_cut(f[1], &cut, PMS_FT_CUT_TID)) == NULL ||
            (org = unhex_cut(f[2], &cut, PMS_FT_CUT_ORIGIN)) == NULL) {
            printf("{\"error\":\"probe could not be read\"}\n");
            free(tid);
            bad++;
            continue;
        }
        memset(v, 0, sizeof(*v));
        pms_ft_pkg_needs(v, f[0], tid, org, cut);
        printf("[");
        for (int i = 0; i < v->nneeds; i++) { if (i) putchar(','); jstr(v->needs[i]); }
        printf("]\n");
        free(tid);
        free(org);
    }
    fclose(in);
    free(line);
    free(v);
    return bad ? 1 : 0;
}

typedef struct { const char *file, *work; int rc; } job_t;

static void *job_run(void *a) {
    job_t *j = (job_t *)a;
    j->rc = mode_cases(j->file, j->work);
    return NULL;
}

/* The cases on a thread whose stack is `bytes` long: a read that needs more crashes here. */
static int cases_on_stack(const char *file, const char *work, size_t bytes) {
    pthread_attr_t at;
    pthread_t th;
    job_t j;
    j.file = file;
    j.work = work;
    j.rc = 2;
    if (pthread_attr_init(&at) != 0 || pthread_attr_setstacksize(&at, bytes) != 0) {
        fprintf(stderr, "a %zu-byte stack cannot be set\n", bytes);
        return 2;
    }
    if (pthread_create(&th, &at, job_run, &j) != 0) return 2;
    pthread_join(th, NULL);
    pthread_attr_destroy(&at);
    return j.rc;
}

int main(int argc, char **argv) {
    if (argc >= 5 && !strcmp(argv[1], "cases")) return cases_on_stack(argv[2], argv[3], (size_t)atol(argv[4]));
    if (argc >= 4 && !strcmp(argv[1], "cases")) return mode_cases(argv[2], argv[3]);
    if (argc >= 3 && !strcmp(argv[1], "cheats")) return mode_cheats(argv[2]);
    if (argc >= 2 && !strcmp(argv[1], "consts")) return mode_consts();
    if (argc >= 3 && !strcmp(argv[1], "needs")) return mode_needs(argv[2]);
    fprintf(stderr, "usage: ftype_harness cases <cases.txt> <work-dir> [stack] | cheats <blob> | consts | "
            "needs <probes.txt>\n");
    return 2;
}
