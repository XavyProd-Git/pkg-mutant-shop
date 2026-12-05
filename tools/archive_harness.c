/* Drives shared/pms_inflate.h, pms_zip.h and pms_zplan.h on the PC so they can be compared
 * against Python's own zlib and zipfile, and against companion/payloads.py's zip_plan().
 *
 *   inflate <in.deflate> <comp-len> <out.bin>   one raw deflate stream, streamed both ends
 *   list    <in.zip>                            one line per entry: method size name
 *   extract <in.zip> <dir>                      every entry, exactly as the console extracts it
 *   plan    <in.zip>                            what installing it would mean, as JSON
 *   install <in.zip> <root> [tid] [data-spec]   place it, exactly as the console places it
 *
 * And, when the header carries the 4.0.0 pack lane (PMS_ZPLAN_PACK) - a 3.99.5 header still builds
 * the modes above, which is how tools/test_archive.py holds their answers to 3.99.5's:
 *   planpack <in.zip> <pack-spec> [protect]     zip_plan_pack(), as JSON (the plan, then "pack")
 *   rule     <key> <dest> [protect]             zp_pack_dest_rule()
 *   place    <in.zip> <fs-root> <pack-spec> [protect] [how]
 *                                               zp_pack_place() with "/" moved to <fs-root>, so
 *                                               "/data/..." lands in a test folder; `how` is a comma
 *                                               list: "reenter" makes the progress callback try a
 *                                               second placement, the others make the file system
 *                                               fail the way a console's can (see "THE FAULTS")
 *   version  <fs-root> <dest>                   zp_pack_version()
 *
 * The functions are the shipped ones; nothing here is a second implementation.
 * See tools/test_archive.py, which is the only reason to trust any of it.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#include <strings.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <dirent.h>
#include <sys/stat.h>

/* The shop's own folder: the planner's scratch file goes there. tools/test_archive.py builds with a folder
   of its own for each run, so two runs never read each other's. */
#ifndef SHOP_DATA_DIR
#define SHOP_DATA_DIR "/tmp/pms-archive-harness"
#endif

/* Where "/" is for the pack lane: "" on a console, a test folder here (place / version). */
static char g_fs_root[700];
#define ZP_FS_ROOT g_fs_root

static int h_mkdir(const char *path, mode_t mode);      /* see "THE FAULTS" */

static void mkparents(const char *path) {
    char tmp[1600];
    snprintf(tmp, sizeof(tmp), "%s", path);
    for (char *p = tmp + 1; *p; p++) {
        if (*p != '/') continue;
        *p = 0;
        h_mkdir(tmp, 0777);
        *p = '/';
    }
}

/* The log both console builds write to. Here it goes to stderr, so a test run shows the same
   sentences the console would have recorded. */
static void ilog(const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    fputs("  [log] ", stderr);
    vfprintf(stderr, fmt, ap);
    fputc('\n', stderr);
    va_end(ap);
}

/* The page's own JSON reader, which the planner uses for param.json's titleId. The console builds
   both have one; this is the PS5's, copied so the harness stands alone. */
static const char *json_str_after(const char *p, const char *key, char *out, size_t outsz) {
    char pat[48];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *k = strstr(p, pat);
    out[0] = 0;
    if (!k) return NULL;
    k += strlen(pat);
    while (*k == ' ' || *k == '\t' || *k == '\n' || *k == '\r') k++;
    if (*k != ':') return NULL;
    k++;
    while (*k == ' ' || *k == '\t' || *k == '\n' || *k == '\r') k++;
    if (*k != '"') return NULL;
    k++;
    size_t j = 0;
    while (*k && *k != '"' && j < outsz - 1) out[j++] = *k++;
    out[j] = 0;
    return out;
}

/* THE FAULTS. What a placement does when the file system refuses half-way can only be seen when it does,
   so the shipped headers below reach rename, unlink, mkdir, rmdir, read and write through these six. Each
   is the real call unless `place` was given a fault, and `faults` in its answer counts the ones that fired.
     ren-exist          a rename onto an existing file is refused (what these consoles do)
     ren-lie            ...answers 0 and does nothing
     ren-fail=<s>[:n]   a rename of a staged file whose path holds <s> is refused (the first n times)
     kill=<n>           the process ends just before the n-th rename of a staged file
     enospc=<bytes>     nothing more can be written after that many bytes
     unread=<s>         nothing can be read any more once a staged file whose path holds <s> has moved
     unlink-fail=<s>    a path holding <s> cannot be unlinked
     rmdir-fail=<s>     ...cannot be removed as a folder
     mkdir-fail=<s>     ...cannot be made as a folder
   A staged file's own arrival in the staging folder ("<name>.part" renamed) is not one of those renames. */
static const char *g_how = "";
static long long g_faults;
static int g_unread;

/* The value of `name` in g_how ("" when it is there without one), or NULL. */
static const char *how_val(const char *name, char *out, size_t outsz) {
    size_t nl = strlen(name);
    for (const char *p = g_how; *p; ) {
        const char *e = strchr(p, ',');
        size_t l = e ? (size_t)(e - p) : strlen(p);
        if (l >= nl && !strncmp(p, name, nl) && (l == nl || p[nl] == '=')) {
            snprintf(out, outsz, "%.*s", l == nl ? 0 : (int)(l - nl - 1), p + nl + 1);
            return out;
        }
        if (!e) break;
        p = e + 1;
    }
    return NULL;
}

static int h_rename(const char *from, const char *to) {
    static int moves, refused;
    char v[300];
    struct stat st;
    size_t n = strlen(from);
    if (g_how[0] && strstr(from, "/.pms-pack-new/") && !(n > 5 && !strcmp(from + n - 5, ".part"))) {
        moves++;
        if (how_val("kill", v, sizeof(v)) && moves == atoi(v)) _exit(77);
        if (how_val("ren-fail", v, sizeof(v))) {
            char *c = strchr(v, ':');
            int most = c ? atoi(c + 1) : 0;
            if (c) *c = 0;
            if (strstr(from, v) && (!most || refused < most)) { refused++; g_faults++; errno = EIO; return -1; }
        }
        if (how_val("ren-exist", v, sizeof(v)) && lstat(to, &st) == 0) { g_faults++; errno = EEXIST; return -1; }
        if (how_val("ren-lie", v, sizeof(v)) && lstat(to, &st) == 0) { g_faults++; return 0; }
        int rc = rename(from, to);
        if (rc == 0 && how_val("unread", v, sizeof(v)) && strstr(from, v)) g_unread = 1;
        return rc;
    }
    return rename(from, to);
}

static int h_unlink(const char *path) {
    char v[300];
    if (how_val("unlink-fail", v, sizeof(v)) && strstr(path, v)) { g_faults++; errno = EPERM; return -1; }
    return unlink(path);
}

static int h_rmdir(const char *path) {
    char v[300];
    if (how_val("rmdir-fail", v, sizeof(v)) && strstr(path, v)) { g_faults++; errno = EPERM; return -1; }
    return rmdir(path);
}

static int h_mkdir(const char *path, mode_t mode) {
    char v[300];
    if (how_val("mkdir-fail", v, sizeof(v)) && strstr(path, v)) { g_faults++; errno = ENOSPC; return -1; }
    return mkdir(path, mode);
}

static ssize_t h_read(int fd, void *buf, size_t n) {
    if (g_unread) { g_faults++; errno = EIO; return -1; }
    return read(fd, buf, n);
}

static ssize_t h_write(int fd, const void *buf, size_t n) {
    static long long done;
    char v[300];
    if (how_val("enospc", v, sizeof(v))) {
        if (done + (long long)n > atoll(v)) { g_faults++; errno = ENOSPC; return -1; }
        done += (long long)n;
    }
    return write(fd, buf, n);
}

#define rename(a, b)   h_rename(a, b)
#define unlink(p)      h_unlink(p)
#define mkdir(p, m)    h_mkdir(p, m)
#define rmdir(p)       h_rmdir(p)
#define read(f, b, n)  h_read(f, b, n)
#define write(f, b, n) h_write(f, b, n)

#include "../shared/pms_inflate.h"
#include "../shared/pms_zip.h"
#include "../shared/pms_zplan.h"
#include "../shared/pms_install.h"

static void jstr(const char *s) {
    putchar('"');
    for (; *s; s++) {
        if (*s == '"' || *s == '\\') { putchar('\\'); putchar(*s); }
        else if ((unsigned char)*s < 0x20) printf("\\u%04x", *s);
        else putchar(*s);
    }
    putchar('"');
}

static int g_ok, g_bad;
static char g_dir[900];

/* zip_extract_one takes the FULL PATH of the file to write, not the folder to write into - the
   caller owns the name, which is what lets the console place an app folder somewhere of its own
   choosing. Handing it the directory instead made every entry write to "<dir>.part" and then try
   to rename that over the directory, which is 2751 identical ZIP_ERR_WRITEs and no clue why. */
static int walk_extract(const zip_ent_t *e, void *ctx) {
    int fd = *(int *)ctx;
    char nm[600];
    snprintf(nm, sizeof(nm), "%s", e->name);
    if (!zip_name_ok(nm)) {
        printf("REFUSED %s\n", e->name);
        g_bad++;
        return 0;
    }
    char out[1500];
    snprintf(out, sizeof(out), "%s/%s", g_dir, nm);
    if (e->is_dir) { mkparents(out); mkdir(out, 0777); return 0; }
    int rc = zip_extract_one(fd, e, out);
    if (rc == ZIP_OK) g_ok++;
    else { g_bad++; fprintf(stderr, "  %s -> rc=%d\n", e->name, rc); }
    return 0;
}

static int walk_list(const zip_ent_t *e, void *ctx) {
    (void)ctx;
    printf("%d %lld %s\n", e->method, e->uncomp, e->name);
    return 0;
}

#ifdef PMS_ZPLAN_PACK
static const char *g_zip, *g_spec, *g_protect;
static int g_reenter, g_reentered = 1;           /* 1: nothing was tried */
static long long g_prog_calls, g_prog_done, g_prog_total;

/* The progress callback. With "reenter" it also asks for a second placement while the first is
   still running - which must answer busy and touch nothing. */
static void pack_prog(long long done, long long total) {
    g_prog_calls++;
    g_prog_done = done;
    g_prog_total = total;
    if (g_reenter && g_reentered == 1) {
        zpack_t k2;
        g_reentered = zp_pack_place(g_zip, g_spec, g_protect, &k2, NULL);
    }
}

static void print_pack(const zpack_t *k) {
    printf("{\"is_pack\":%d,\"err\":%d,\"code\":", k->is_pack, k->err);
    jstr(zp_pack_code_name(k->err));
    printf(",\"ok\":%d,\"zrc\":%d,\"top\":", k->ok, k->zrc);
    jstr(k->top);
    printf(",\"dest\":"); jstr(k->dest);
    printf(",\"why\":"); jstr(k->why);
    printf(",\"files\":%lld,\"bytes\":%lld,\"removed\":%lld}", k->files, k->bytes, k->removed);
}

static int pack_modes(int argc, char **argv) {
    if (!strcmp(argv[1], "rule")) {
        if (argc < 4) return 2;
        int c = zp_pack_dest_rule(argv[2], argv[3], argc > 4 ? argv[4] : "");
        printf("{\"rc\":%d,\"code\":", c);
        jstr(zp_pack_code_name(c));
        printf(",\"why\":"); jstr(zp_pack_why(c));
        printf("}\n");
        return 0;
    }
    if (!strcmp(argv[1], "version")) {
        if (argc < 4) return 2;
        snprintf(g_fs_root, sizeof(g_fs_root), "%s", argv[2]);
        char v[64];
        int ok = zp_pack_version(argv[3], v, sizeof(v));
        printf("{\"ok\":%d,\"version\":", ok);
        jstr(v);
        printf("}\n");
        return 0;
    }
    if (!strcmp(argv[1], "place")) {
        if (argc < 5) return 2;
        snprintf(g_fs_root, sizeof(g_fs_root), "%s", argv[3]);
        g_zip = argv[2];
        g_spec = argv[4];
        g_protect = argc > 5 ? argv[5] : "";
        g_how = argc > 6 ? argv[6] : "";
        char v[300];
        g_reenter = how_val("reenter", v, sizeof(v)) != NULL;
        zpack_t k;
        int rc = zp_pack_place(g_zip, g_spec, g_protect, &k, pack_prog);
        printf("{\"rc\":%d,\"pack\":", rc);
        print_pack(&k);
        printf(",\"faults\":%lld,\"prog\":[%lld,%lld,%lld],\"reentered\":", g_faults, g_prog_calls,
               g_prog_done, g_prog_total);
        jstr(g_reentered == 1 ? "" : zp_pack_code_name(g_reentered));
        printf("}\n");
        return 0;
    }
    if (!strcmp(argv[1], "planpack")) {
        if (argc < 4) return 2;
        int fd = open(argv[2], O_RDONLY);
        if (fd < 0) { fprintf(stderr, "open\n"); return 2; }
        struct stat st;
        fstat(fd, &st);
        static zplan_t p;
        zpack_t k;
        int rc = zip_plan_pack(fd, (long long)st.st_size, argv[3], argc > 4 ? argv[4] : "", &p, &k);
        close(fd);
        printf("{\"rc\":%d,\"ok\":%s,\"kind\":", rc, p.ok ? "true" : "false");
        jstr(p.kind);
        printf(",\"why\":"); jstr(p.why);
        printf(",\"app_root\":"); jstr(p.app_root);
        printf(",\"tid\":"); jstr(p.tid);
        printf(",\"entries\":%lld", p.entries);
        printf(",\"unsafe\":"); jstr(p.unsafe);
        printf(",\"pkgs\":[");
        for (int i = 0; i < p.n_pkgs; i++) { if (i) putchar(','); jstr(p.pkgs[i]); }
        printf("],\"data_roots\":[");
        for (int i = 0; i < p.n_data; i++) { if (i) putchar(','); jstr(p.data_roots[i]); }
        printf("],\"pack\":");
        print_pack(&k);
        printf("}\n");
        return 0;
    }
    return -1;
}
#endif

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: archive_harness inflate|list|extract|plan ...\n");
        return 2;
    }
#ifdef PMS_ZPLAN_PACK
    {
        int r = pack_modes(argc, argv);
        if (r >= 0) return r;
    }
#endif
    if (!strcmp(argv[1], "inflate")) {
        if (argc < 5) return 2;
        int fi = open(argv[2], O_RDONLY);
        if (fi < 0) return 2;
        int fo = open(argv[4], O_WRONLY | O_CREAT | O_TRUNC, 0666);
        if (fo < 0) { close(fi); return 2; }
        long long out = 0;
        int rc = inf_run(fi, atoll(argv[3]), fo, &out);
        close(fi);
        close(fo);
        printf("rc=%d out=%lld\n", rc, out);
        return rc == INF_OK ? 0 : 1;
    }

    int fd = open(argv[2], O_RDONLY);
    if (fd < 0) { fprintf(stderr, "open\n"); return 2; }
    struct stat st;
    fstat(fd, &st);

    if (!strcmp(argv[1], "list")) {
        int rc = zip_walk(fd, (long long)st.st_size, walk_list, NULL);
        close(fd);
        printf("walk_rc=%d\n", rc);
        return rc == ZIP_OK ? 0 : 1;
    }
    if (!strcmp(argv[1], "extract")) {
        if (argc < 4) return 2;
        snprintf(g_dir, sizeof(g_dir), "%s", argv[3]);
        int rc = zip_walk(fd, (long long)st.st_size, walk_extract, &fd);
        close(fd);
        printf("extracted=%d failed=%d walk_rc=%d\n", g_ok, g_bad, rc);
        return (rc == ZIP_OK && !g_bad) ? 0 : 1;
    }
    if (!strcmp(argv[1], "install")) {
        close(fd);
        if (argc < 4) return 2;
        arinst_t r;
        int rc = archive_install(argv[2], argv[3], argc > 4 ? argv[4] : "",
                                 argc > 5 ? argv[5] : "", &r, NULL);
        printf("{\"rc\":%d,\"ok\":%s,\"kind\":", rc, r.ok ? "true" : "false");
        jstr(r.kind);
        printf(",\"tid\":"); jstr(r.tid);
        printf(",\"placed\":"); jstr(r.placed);
        printf(",\"pkg\":"); jstr(r.pkg);
        printf(",\"why\":"); jstr(r.why);
        printf(",\"files\":%lld,\"bytes\":%lld,\"skipped\":[", r.files, r.bytes);
        for (int i = 0; i < r.n_skipped; i++) { if (i) putchar(','); jstr(r.skipped[i]); }
        printf("]}\n");
        return rc == 0 ? 0 : 1;
    }
    if (!strcmp(argv[1], "plan")) {
        zplan_t p;
        int rc = zip_plan(fd, (long long)st.st_size, &p);
        close(fd);
        printf("{\"rc\":%d,\"ok\":%s,\"kind\":", rc, p.ok ? "true" : "false");
        jstr(p.kind);
        printf(",\"why\":"); jstr(p.why);
        printf(",\"app_root\":"); jstr(p.app_root);
        printf(",\"tid\":"); jstr(p.tid);
        printf(",\"entries\":%lld", p.entries);
        printf(",\"unsafe\":"); jstr(p.unsafe);
        printf(",\"pkgs\":[");
        for (int i = 0; i < p.n_pkgs; i++) { if (i) putchar(','); jstr(p.pkgs[i]); }
        printf("],\"data_roots\":[");
        for (int i = 0; i < p.n_data; i++) { if (i) putchar(','); jstr(p.data_roots[i]); }
        printf("]}\n");
        return 0;
    }
    close(fd);
    fprintf(stderr, "unknown mode\n");
    return 2;
}
