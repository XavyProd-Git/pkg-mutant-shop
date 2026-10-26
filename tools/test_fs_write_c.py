#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: /api/fs/write and /api/fs/check on the PS5 refuse before they create, resume where they
stopped, never let two tries at one file write into each other (the newest one wins, by ticket),
and keep or drop a broken part exactly as asked - plus the pieces around them: a path or a number
that does not fit, or holds a NUL, is refused rather than cut, and so is a dest and a name that fit
alone but not together in the job; only a newer WRITE takes a file over (a check never displaces a
waiting write, and cuts off only the try it found) and a write or a check that was taken over is
told so; only a request carrying the page's X-PMS-Request mark cuts an upload off (a write without
it waits its turn, a check without it just answers), and a page at an opaque origin - Origin: null,
exactly as Chrome sends it to a private http address - changes nothing at all; the bounded drain;
the leftover sweep (its ledger's times, its 30-day rule for an absent drive and a full list that
makes room, its locks, the space freed with no lock held, a tombstone that would not go found
again, the ledger replaced and never cleared first, its boot and hourly runs); the payload placing
rules; the archive digest and fetch?local='s whole paths; the request-header and POST-body
deadlines, a header that never ended (431) and a body that did not arrive in full never reaching a
handler; the generic POST path's Content-Length (a number, never a wrapped one) and its room, and
its refusals drained so a client still sending reads them; a query key read whole (?xpath= is not
?path=); one host validator for every Host line and every echoed origin; the package stream held to
the Host; the request target for every method; a header holding a NUL; the fs routes (Range on a
read, delete only inside the shop's folder, one answer for an unknown op); the PS4's write
allow-list; parents made for a long path; a part kept when its rename fails on a resumable send; the
web extractor's gzip copies and the library's PC signature.

WHY THIS EXISTS. Every file a PC or a phone sends to the PS5 goes through fs_recv_write in
ps5-app/onconsole/server.c: cheats, payloads, packages, 90 GB backups. 3.99.4 gave it a path
allow-list, a mounted-drive test, a free-space test, offset/resume, a fill-then-write buffer, a
dry-run twin (/api/fs/check) and a table of in-flight uploads. Each of those is invisible when it is
wrong in the "too permissive" direction, and a lost or corrupted file when it is wrong the other
way - so they are run here, not assumed. The resume race in particular was reproduced before it was
fixed: a stale connection's late flush appended its bytes to a file a newer try had already
finished and renamed.

HOW. The functions are LIFTED OUT OF server.c BY TEXT and compiled in WSL (the receiver is POSIX
socket and file code). A forked writer plays the uploading browser over a socketpair, including
one that hangs up half way and one that goes silent without hanging up (a phone whose Wi-Fi
dropped). The allow-list is tested on its own as a pure function; for the transfers it is swapped
for one that admits this test's temporary folder, because the real one (rightly) admits only the
console's own roots. Three waits are shortened (the in-flight wait and the header and body
deadlines) after checking that server.c still says 10 s for each. Skips (exit 0, and says so)
without WSL or a compiler.

    python tools/test_fs_write_c.py
"""
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# PMS_SERVER_C points the gate at another copy - how each fix here was perturbed and watched fail
# without touching the real file.
SRC = os.environ.get("PMS_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")

from ps4_sync_cheat_core import defn, region                   # noqa: E402

PRELUDE = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <signal.h>
#include <dirent.h>
#include <pthread.h>
#include <time.h>
#include <sys/stat.h>
#include <sys/statvfs.h>
#include <sys/time.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <netinet/in.h>
#include <arpa/inet.h>

/* the shared rules - pc_register keeps a PC only by pms_pc_addr_ok (3.99.5) */
#include "pms_keep.h"

#define SHOP_DATA_DIR ROOTDIR "/shop"
#define WEB_ROOT      ROOTDIR "/web"
/* this console's own address, as pc_addr_ok asks for it */
static const char *lan_ip_str(void) { return "10.0.0.123"; }
static int g_forgot;
static void tree_bytes_forget(void) { g_forgot++; }
static void ilog(const char *fmt, ...) { (void)fmt; }
static int job_uses_file(const char *p) { (void)p; return 0; }
/* The sweep's tombstone unlink, defined by the driver: it records whether either lock was held, and
   can be told to fail. */
static int test_unlink_tomb(const char *p);
/* The ledger's first rename, defined by the driver: it records whether the old list was still there,
   and can be told to fail the way these consoles' rename onto an existing file does. */
static int test_rename_first(const char *from, const char *to);
/* The unpack that follows a verified archive: counted, not run. */
static int g_archive_steps;
static int job_archive_step(void) { g_archive_steps++; return 0; }
/* 3.99.5: a route that starts a job keeps the previous payloads job for its queue row - not this
   test's concern, so a no-op. */
static void pl_phb_job_keep_locked(void) {}
/* This test's own folder, and a USB drive number no machine has - so the drive-mounted test
   behind the allow-list is the thing that answers for it. */
static int test_path_allowed(const char *p) {
    if (p && !strncmp(p, "/mnt/usb97/", 11)) return 1;
    return p && !strncmp(p, ROOTDIR "/", strlen(ROOTDIR) + 1) && !strstr(p, "..");
}
/* The sweep's ledger test (part_path_allowed) against this test's folder. */
static int test_part_allowed(const char *lp) {
    size_t l = lp ? strlen(lp) : 0;
    return l > 5 && !strcmp(lp + l - 5, ".part") && test_path_allowed(lp);
}
/* The embedded web files, as gen_web_bundle.py lays them out - here a table the test can change
   between two extractions. */
typedef struct { const char *path; const unsigned char *data; unsigned int len; } web_file_t;
static web_file_t WEB_FILES[3];
static int WEB_FILES_COUNT = 3;
'''

DRIVER = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

static long long fsz(const char *p) { struct stat st; return stat(p, &st) ? -1 : (long long)st.st_size; }
static int exists(const char *p) { struct stat st; return stat(p, &st) == 0; }
static int same_file(const char *p, const char *body, size_t n) {
    FILE *f = fopen(p, "rb"); if (!f) return 0;
    char *b = malloc(n + 1); size_t r = fread(b, 1, n + 1, f); fclose(f);
    int s = (r == n && !memcmp(b, body, n)); free(b); return s;
}
static void put_file(const char *p, const char *data, size_t n) {
    FILE *f = fopen(p, "wb"); if (f) { fwrite(data, 1, n, f); fclose(f); }
}
static void age(const char *p, long long secs_ago) {
    struct timeval tv[2];
    tv[0].tv_sec = tv[1].tv_sec = (time_t)((long long)time(NULL) - secs_ago);
    tv[0].tv_usec = tv[1].tv_usec = 0;
    utimes(p, tv);
}
static long long mtime_of(const char *p) { struct stat st; return stat(p, &st) ? -1 : (long long)st.st_mtime; }
static long long ms_now(void) { return now_ms_local(); }
static int busy_now(const char *f) {
    pthread_mutex_lock(&g_fsw_lock); int b = fsw_busy_locked(f); pthread_mutex_unlock(&g_fsw_lock); return b;
}
/* Has anyone shut this socket's other end down? 1 = it reads EOF, 0 = it would block (untouched). */
static int was_shut(int peer) {
    int fl = fcntl(peer, F_GETFL, 0);
    fcntl(peer, F_SETFL, fl | O_NONBLOCK);
    char c; ssize_t r = read(peer, &c, 1);
    fcntl(peer, F_SETFL, fl);
    return r == 0;
}
/* A check and a write carry the page's mark (they may shut a stale try down) unless a test says
   otherwise. */
static int g_check_kick = 1, g_write_kick = 1;

/* A slot put in the table by hand, under the lock, exactly as fsw_enter puts one - so a test can
   make two things happen in ONE step, which no pair of threads can be relied on to do. */
static int fake_slot_locked(const char *path, int fd, int state) {
    for (int i = 0; i < FSW_SLOTS; i++)
        if (!g_fsw[i].state) {
            snprintf(g_fsw[i].path, sizeof(g_fsw[i].path), "%s", path);
            g_fsw[i].fd = fd; g_fsw[i].gen = ++g_fsw_gen; g_fsw[i].state = state;
            return i;
        }
    return -1;
}
static void drop_slot_locked(int i) { g_fsw[i].state = 0; g_fsw[i].path[0] = 0; g_fsw[i].fd = -1; }
static int slots_in(const char *path, int state) {
    int n = 0;
    pthread_mutex_lock(&g_fsw_lock);
    for (int i = 0; i < FSW_SLOTS; i++) if (g_fsw[i].state == state && !strcmp(g_fsw[i].path, path)) n++;
    pthread_mutex_unlock(&g_fsw_lock);
    return n;
}
/* The sweep's tombstone unlink: counted, and whether it ran with the table's lock or the ledger's
   still held - and, with g_tomb_fail, one that will not go. */
static int g_tomb_unlinks, g_tomb_unlinks_locked, g_tomb_fail;
static int test_unlink_tomb(const char *p) {
    g_tomb_unlinks++;
    if (pthread_mutex_trylock(&g_fsw_lock) == 0) pthread_mutex_unlock(&g_fsw_lock);
    else g_tomb_unlinks_locked++;
    if (pthread_mutex_trylock(&g_parts_lock) == 0) pthread_mutex_unlock(&g_parts_lock);
    else g_tomb_unlinks_locked++;
    if (g_tomb_fail) { errno = EACCES; return -1; }
    return unlink(p);
}
/* The ledger's first rename: counted, whether the old list was still there when it ran, and - with
   g_rename_fail_first - refused, as a rename onto an existing file can be on these consoles. */
static int g_rename_calls, g_ledger_there_at_first, g_rename_fail_first;
static int test_rename_first(const char *from, const char *to) {
    struct stat st;
    g_rename_calls++;
    g_ledger_there_at_first = (stat(to, &st) == 0);
    if (g_rename_fail_first) { errno = EEXIST; return -1; }
    return rename(from, to);
}
/* The first tombstone in `dir`, as a full path ("" when there is none). */
static void find_tomb(const char *dir, char *out, size_t osz) {
    out[0] = 0;
    DIR *d = opendir(dir); struct dirent *de;
    while (d && (de = readdir(d)))
        if (!strncmp(de->d_name, ".pms-gone-", 10)) { snprintf(out, osz, "%s/%s", dir, de->d_name); break; }
    if (d) closedir(d);
}
static int tombs_in(const char *dir) {
    int n = 0; DIR *d = opendir(dir); struct dirent *de;
    while (d && (de = readdir(d))) if (!strncmp(de->d_name, ".pms-gone-", 10)) n++;
    if (d) closedir(d);
    return n;
}
/* What a function wrote to `mine`: closed, then the other end read to the end. */
static void read_all_after_close(int mine, int peer, char *out, size_t osz) {
    close(mine);
    size_t got = 0; ssize_t n;
    while (got < osz - 1 && (n = read(peer, out + got, osz - 1 - got)) > 0) got += (size_t)n;
    out[got] = 0;
    close(peer);
}
/* A route's whole answer, served on one end of a socketpair. */
static void call_route(void (*fn)(int, const char *), const char *raw, char *out, size_t osz) {
    int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    fn(sv[0], raw);
    read_all_after_close(sv[0], sv[1], out, osz);
}
/* The accept loop's gate for one whole request, read as main() reads it: 1 = refused, with its
   answer in `out`. (main's own lines - the target, is_write, is_check, is_options and the call - are
   pinned by the source checks.) */
static int gate(const char *req, char *out, size_t osz) {
    char path[1024] = "/";
    int is_post = !strncmp(req, "POST ", 5);
    if (request_target(req, path, sizeof(path)) < 0) return -1;    /* any method, as main reads it */
    int is_options = !strncmp(req, "OPTIONS ", 8);
    int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    cors_note(sv[0], req);                        /* as the accept loop does, before anything is answered */
    int r = request_refused(sv[0], req, path, is_post, is_options);
    read_all_after_close(sv[0], sv[1], out, osz);
    cors_note(sv[0], NULL);
    return r;
}
/* One /api/fs/<op> route's whole answer, as handle() hands it to fs_route; `req` is the request's
   header (NULL for none). */
static void call_fs(const char *raw, const char *req, char *out, size_t osz) {
    char route[1200];
    snprintf(route, sizeof(route), "%s", raw);
    char *q = strchr(route, '?');
    if (q) *q = 0;
    int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    cors_note(sv[0], NULL);
    fs_route(sv[0], route, raw, req);
    read_all_after_close(sv[0], sv[1], out, osz);
}
/* A client that sends `n` more bytes and then hangs its writing side up - counted, so a test can
   tell whether the server READ them (a drained refusal) or left them in the socket (a reset). */
typedef struct { int fd; const char *b; size_t n; volatile size_t sent; } wr_t;
static void *writer_then_shut(void *a) {
    wr_t *w = a;
    while (w->sent < w->n) {
        size_t k = w->n - w->sent > 65536 ? 65536 : w->n - w->sent;
        ssize_t r = write(w->fd, w->b + w->sent, k);
        if (r <= 0) break;
        w->sent += (size_t)r;
    }
    shutdown(w->fd, SHUT_WR);
    return NULL;
}
/* The generic POST read of one request: `rq` is what the accept loop read, `more` what the client
   still sends after it. Returns the length of the body handed on, or -1 when it refused; `out` is
   the answer the client read, *drained whether every byte the client sent was read before the
   socket closed. */
static int post_try(const char *rq, const char *more, size_t mn, char *got, size_t gsz, char *out, size_t osz,
                    int *drained) {
    static char pb[8192];
    int hn = snprintf(pb, sizeof(pb), "%s", rq);
    int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    struct timeval tv = { REQ_READ_TIMEOUT_S, 0 };
    setsockopt(sv[0], SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    wr_t w = { sv[1], more, mn, 0 };
    pthread_t t; pthread_create(&t, NULL, writer_then_shut, &w);
    char *heap = NULL;
    const char *b = post_body_read(sv[0], pb, hn, (int)sizeof(pb), &heap);
    int r = b ? (int)strlen(b) : -1;
    if (got && gsz) snprintf(got, gsz, "%s", b ? b : "");
    free(heap);
    usleep(100 * 1000);                       /* a writer the server is not reading has filled the socket */
    if (drained) *drained = (w.sent == mn);
    close(sv[0]);                             /* a writer still blocked gets EPIPE and stops */
    pthread_join(t, NULL);
    size_t g = 0; ssize_t k;
    while (g < osz - 1 && (k = read(sv[1], out + g, osz - 1 - g)) > 0) g += (size_t)k;
    out[g] = 0;
    close(sv[1]);
    return r;
}
/* A sender that goes silent for three seconds and then hangs up. */
static void *hang_up_after(void *a) {
    int fd = *(int *)a;
    usleep(3000 * 1000);
    shutdown(fd, SHUT_WR);
    return NULL;
}
/* One byte, then silence for longer than the body deadline, then the sender hangs up. */
static void *one_then_silent(void *a) {
    int fd = *(int *)a;
    if (write(fd, "b", 1) <= 0) return NULL;
    usleep(3000 * 1000);
    shutdown(fd, SHUT_WR);
    return NULL;
}
static void read_text(const char *p, char *out, size_t osz) {
    FILE *f = fopen(p, "rb"); size_t r = f ? fread(out, 1, osz - 1, f) : 0; out[r] = 0; if (f) fclose(f);
}
static int count_lines(const char *p) {
    static char b[400000]; read_text(p, b, sizeof(b));
    int n = 0; for (char *c = b; *c; c++) if (*c == '\n') n++;
    return n;
}

/* One request. `hdrs` is the header block after the request line (each line ending \r\n);
   `send_n` of `body` is sent after the header (the rest is withheld, as a browser that lost Wi-Fi
   would); the reply is returned in `reply`. The server side runs right here, in this process -
   which is what lets an upload in another thread of this process be "an earlier try". The child
   uses only write/read/open: it is forked from a process that may have other threads. */
static void request(const char *method, const char *rawpath, const char *hdrs, const char *body,
                    size_t send_n, int check, char *reply, size_t rsz) {
    int sv[2];
    socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    char hdr[4096];
    int hl = snprintf(hdr, sizeof(hdr), "%s %s HTTP/1.1\r\nHost: x\r\n%s\r\n", method, rawpath, hdrs);
    if (hl >= (int)sizeof(hdr)) hl = (int)sizeof(hdr) - 1;
    size_t first = send_n < 1000 ? send_n : 1000;
    char *req = (char *)malloc((size_t)hl + first + 1);
    memcpy(req, hdr, (size_t)hl);
    memcpy(req + hl, body, first);
    req[hl + first] = 0;
    pid_t pid = fork();
    if (pid == 0) {
        close(sv[0]);
        size_t off = first;
        while (off < send_n) {
            size_t k = send_n - off > 70000 ? 70000 : send_n - off;   /* odd-sized pieces */
            ssize_t w = write(sv[1], body + off, k);
            if (w <= 0) break;
            off += (size_t)w;
        }
        char r[4096]; size_t got = 0; ssize_t n;
        shutdown(sv[1], SHUT_WR);
        while (got < sizeof(r) - 1 && (n = read(sv[1], r + got, sizeof(r) - 1 - got)) > 0) got += (size_t)n;
        int f = open(ROOTDIR "/.reply", O_WRONLY | O_CREAT | O_TRUNC, 0666);
        if (f >= 0) { if (write(f, r, got) < 0) {} close(f); }
        _exit(0);
    }
    close(sv[1]);
    fs_recv_write(sv[0], rawpath, req, hl, (int)first, check, check ? g_check_kick : g_write_kick);
    close(sv[0]);
    waitpid(pid, NULL, 0);
    FILE *f = fopen(ROOTDIR "/.reply", "rb");
    size_t r = f ? fread(reply, 1, rsz - 1, f) : 0; reply[r] = 0; if (f) fclose(f);
    free(req);
}
static void upload(const char *rawpath, long long content_length, const char *body, size_t send_n,
                   char *reply, size_t rsz) {
    char h[80];
    snprintf(h, sizeof(h), "Content-Length: %lld\r\n", content_length);
    request("POST", rawpath, h, body, send_n, 0, reply, rsz);
}
static void check(const char *rawpath, char *reply, size_t rsz) {
    request("GET", rawpath, "", "", 0, 1, reply, rsz);
}

/* An upload served on a thread of its own, whose browser is the test itself: bytes go in through
   `peer`, and nothing ends the connection until the test says so. */
typedef struct { int fd; char url[900]; char *req; int hl; } bg_t;
static void *bg_run(void *a) {
    bg_t *j = a;
    fs_recv_write(j->fd, j->url, j->req, j->hl, 0, 0, 1);
    close(j->fd);
    return NULL;
}

/* One request queueing for a file on a thread of its own, as an upload worker does. */
typedef struct { const char *path; int fd; int claim; int kick; volatile int rc; } ent_t;
static void *enter_bg(void *a) {
    ent_t *e = a;
    e->rc = fsw_enter(e->path, e->fd, e->claim, e->kick);
    return NULL;
}
/* The leftover sweep's move aside, waiting for the table's lock on a thread of its own. */
typedef struct { const char *path; volatile int rc; char tomb[1200]; } ret_t;
static void *retire_bg(void *a) {
    ret_t *u = a;
    u->rc = fsw_retire_if_idle(u->path, u->tomb, sizeof(u->tomb));
    return NULL;
}
/* An earlier try that lets go of its file on its own, after `ms`. */
typedef struct { int slot; int ms; } lv_t;
static void *leave_after(void *a) {
    lv_t *l = a;
    usleep(l->ms * 1000);
    fsw_leave(l->slot);
    return NULL;
}
/* A newer write of `path` arriving after `ms` - put in the table by hand, as fake_slot_locked does. */
typedef struct { const char *path; int ms; volatile int slot; } nw_t;
static void *newer_write_after(void *a) {
    nw_t *w = a;
    usleep(w->ms * 1000);
    pthread_mutex_lock(&g_fsw_lock);
    w->slot = fake_slot_locked(w->path, -1, FSW_WAITS);
    pthread_mutex_unlock(&g_fsw_lock);
    return NULL;
}
/* A POST body trickled a byte at a time, then the sender stops. */
static void *trickle_body(void *a) {
    int fd = *(int *)a;
    for (int i = 0; i < 10; i++) {
        usleep(400 * 1000);
        if (write(fd, "b", 1) <= 0) break;
    }
    shutdown(fd, SHUT_WR);
    return NULL;
}
static int bg_start(bg_t *j, pthread_t *t, const char *url, long long cl) {
    int sv[2];
    socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    snprintf(j->url, sizeof(j->url), "%s", url);
    j->req = malloc(1200);
    j->hl = snprintf(j->req, 1200, "POST %s HTTP/1.1\r\nHost: x\r\nContent-Length: %lld\r\n\r\n", url, cl);
    j->fd = sv[0];
    pthread_create(t, NULL, bg_run, j);
    return sv[1];
}
/* The background upload's answer. The browser side is hung up FIRST: if the code under test failed
   to shut that connection down, it would otherwise wait for bytes for ever - and a gate has to
   fail, not hang. */
static void drain_reply(int peer, char *out, size_t osz) {
    shutdown(peer, SHUT_WR);
    size_t got = 0; ssize_t n;
    while (got < osz - 1 && (n = read(peer, out + got, osz - 1 - got)) > 0) got += (size_t)n;
    out[got] = 0;
}

/* The reply's JSON body, for comparing a check with a write. */
static const char *json_of(const char *reply) { const char *j = strstr(reply, "\r\n\r\n"); return j ? j + 4 : reply; }
static int same_status(const char *a, const char *b) {
    const char *ea = strstr(a, "\r\n"), *eb = strstr(b, "\r\n");
    return ea && eb && ea - a == eb - b && !memcmp(a, b, (size_t)(ea - a));
}

/* A browser that trickles its header: the first piece at once, then one byte every `gap_ms`. */
static void *trickle(void *a) {
    int fd = *(int *)a;
    const char *h = "GET /api/health HTTP/1.1\r\nHo";
    if (write(fd, h, strlen(h)) < 0) return NULL;
    for (int i = 0; i < 6; i++) {
        usleep(1200 * 1000);
        if (write(fd, "s", 1) <= 0) break;
    }
    return NULL;
}

static unsigned char WA[] = "<html>page one</html>", WGZ[] = "GZ-OF-PAGE-ONE", WCFG[] = "cfg";
static unsigned char WB[] = "<html>page two!</html>";

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    setvbuf(stdout, NULL, _IONBF, 0);
    alarm(240);              /* anything that hangs is a failure, not a gate that never answers */
    char reply[4096], reply2[4096], url[900], dst[700], part[720], p[900];

    /* ---- the allow-list on its own ---- */
    ok(fs_write_path_allowed("/data/pkg-mutant-shop/uploads/a.elf"), "/data/... is allowed");
    ok(fs_write_path_allowed("/user/download/PPSA01650/download0.dat"), "/user/download/... is allowed");
    ok(fs_write_path_allowed("/mnt/usb0/homebrew/x.ffpfsc") && fs_write_path_allowed("/mnt/ext1/a"),
       "a numbered USB or extended drive is allowed");
    ok(!fs_write_path_allowed("/system_data/priv/mms/app.db"), "/system_data is refused");
    ok(!fs_write_path_allowed("/data/../system/x") && !fs_write_path_allowed("/data/"),
       "'..' and a bare root are refused");
    ok(!fs_write_path_allowed("/mnt/usb/x") && !fs_write_path_allowed("/mnt/usb0") &&
       !fs_write_path_allowed("/mnt/sandbox/x") && !fs_write_path_allowed("/user/app/CUSA1/x"),
       "anything else under /mnt or /user is refused");
    ok(mnt_drive_state("/data/x") == -1 && mnt_drive_state("/mnt/usb97/x") == 0,
       "a drive that is not there reads as not mounted");
    /* THE PS4'S RULE (round 6): what it refuses with 403 is refused here too. */
    ok(!fs_write_path_allowed("/data/p/a\x01" "b") && !fs_write_path_allowed("/data/p/a\tb") &&
       !fs_write_path_allowed("/data/p/a\x7f" "b") && !fs_write_path_allowed("/data/p/a\nb"),
       "a control character is refused - %01 wrote a\\x01b and answered the path as ab");
    ok(!fs_write_path_allowed("/data//x.bin") && !fs_write_path_allowed("/mnt/usb0//x") &&
       !fs_write_path_allowed("/user/download//x"), "an empty segment right after the root is refused");
    ok(!fs_write_path_allowed("/data/p/") && !fs_write_path_allowed("/mnt/ext1/homebrew/"),
       "a path ending in '/' names a folder - refused (it made the folder and then failed the rename)");
    {
        char lp[1100];
        memcpy(lp, "/data/", 6); memset(lp + 6, 'a', 994); lp[1000] = 0;
        int at = fs_write_path_allowed(lp);
        lp[1000] = 'a'; lp[1001] = 0;
        ok(at && !fs_write_path_allowed(lp), "a path of 1000 bytes is allowed, 1001 is not");
        lp[1000] = 0; strcat(lp, ".part");
        ok(part_path_allowed(lp) && !part_path_allowed("/data/p/x.bin") && !part_path_allowed("/data//x.part") &&
           !part_path_allowed(".part"),
           "the sweep judges a ledger line by the file its .part becomes - a 1000-byte target's 1005-byte part is swept");
    }
    ok(fs_write_path_allowed("/mnt/usb123/x") && fs_write_path_allowed("/mnt/ext12/x") &&
       !fs_write_path_allowed("/mnt/usb1234/x") && !fs_write_path_allowed("/mnt/ext0001/x"),
       "a drive is numbered with one to three digits (four: 403, where it was 409 drive_not_mounted)");

    /* ---- gzip only for a browser that asked ---- */
    ok(accepts_gzip("GET / HTTP/1.1\r\nAccept-Encoding: gzip, deflate, br\r\n\r\n"), "gzip in a list");
    ok(accepts_gzip("GET / HTTP/1.1\r\naccept-encoding:gzip\r\n\r\n"), "gzip alone, lowercase header");
    ok(accepts_gzip("GET / HTTP/1.1\r\nAccept-Encoding: br;q=1.0, gzip;q=0.8\r\n\r\n"), "gzip;q=0.8");
    ok(!accepts_gzip("GET / HTTP/1.1\r\nAccept-Encoding: gzip;q=0, identity\r\n\r\n"), "gzip;q=0 is a no");
    ok(!accepts_gzip("GET / HTTP/1.1\r\nAccept-Encoding: x-gzipped\r\n\r\n"), "not a substring match");
    ok(!accepts_gzip("GET / HTTP/1.1\r\nHost: x\r\n\r\n") && !accepts_gzip(NULL), "no header, no gzip");
    ok(!accepts_gzip("GET / HTTP/1.1\r\nAccept-Encoding: identity\r\nX-Note: gzip\r\n\r\n"),
       "gzip in another header does not count");

    /* ---- AN OPAQUE ORIGIN CHANGES NOTHING, AND ONLY THE PAGE'S MARK CUTS AN UPLOAD OFF ---- */
    {
        char out[2048];
        /* The header blocks real Chrome 155 sent to a private http address (verify round 3): not one
           Sec-Fetch header - a browser sends those only to https, localhost or 127.0.0.1. */
#define UA "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 HeadlessChrome/155\r\n"
#define CH "Host: 172.20.81.162:18902\r\n"
        const char *a1 = "POST /api/fs/write?path=/data/x.bin HTTP/1.1\r\n" CH "Content-Length: 3\r\n" UA
                         "Content-Type: text/plain;charset=UTF-8\r\nAccept: */*\r\nOrigin: null\r\n"
                         "Accept-Encoding: gzip, deflate\r\n\r\nabc";
        const char *a2 = "GET /api/fs/check?path=/data/x.bin&size=1 HTTP/1.1\r\n" CH UA "Accept: */*\r\nOrigin: null\r\n\r\n";
        const char *a3 = "GET /api/fs/check?path=/data/img.bin&size=1 HTTP/1.1\r\n" CH UA
                         "Accept: image/jxl,image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8\r\n\r\n";
        const char *a4 = "POST /api/fs/write?path=/data/form.bin HTTP/1.1\r\n" CH "Content-Length: 5\r\n"
                         "Cache-Control: max-age=0\r\nUpgrade-Insecure-Requests: 1\r\nContent-Type: text/plain\r\n"
                         "Origin: null\r\n" UA "Accept: text/html,application/xhtml+xml\r\n\r\na=b\r\n";
        ok(gate(a1, out, sizeof(out)) == 1 && strstr(out, "403 ") && strstr(out, "\"error\":\"opaque_origin\"") &&
           strstr(out, "That request came from a page with no address of its own, so nothing was changed. "
                       "Open the shop from the console's or the PC's address and try again."),
           "a sandboxed frame's fetch() to fs/write, exactly as Chrome sent it (Origin: null, no Sec-Fetch at all): "
           "403 opaque_origin, with its sentence");
        ok(request_origin_ok(a1) && sec_fetch_ok(a1),
           "...a request both older tests let through: nothing but the null itself tells it from an older browser");
        ok(gate(a4, out, sizeof(out)) == 1 && strstr(out, "opaque_origin"), "...and a no-referrer page's <form> POST to fs/write");
        ok(gate(a2, out, sizeof(out)) == 1 && strstr(out, "opaque_origin"), "...and its GET of fs/check, which may cut an upload off");
        ok(gate("OPTIONS /api/fs/check?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: null\r\n"
                "Access-Control-Request-Method: GET\r\nAccess-Control-Request-Headers: x-pms-request\r\n\r\n",
                out, sizeof(out)) == 1 && strstr(out, "opaque_origin"),
           "...and its pre-check (OPTIONS): the console never approves X-PMS-Request for an opaque origin");
        {
            struct { const char *rq; const char *what; } SC[] = {
                { "GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50\r\nOrigin: null\r\n\r\n", "fs/delete" },
                { "GET /api/engine/fetch?url=http://x/y&dest=/data/z HTTP/1.1\r\nHost: 192.168.1.50\r\nOrigin: null\r\n\r\n",
                  "engine/fetch" },
                { "GET /api/payloads/load?name=x HTTP/1.1\r\nHost: 192.168.1.50\r\nReferer: null\r\n\r\n",
                  "payloads/load, said with Referer: null" },
                { "POST /api/mods/CUSA00001/toggle HTTP/1.1\r\nHost: 192.168.1.50\r\norigin: null\r\nContent-Length: 2\r\n\r\n{}",
                  "a cheat toggle, the header named in lowercase" },
                { "POST /api/payloads/place?src=/data/a.elf&name=a.elf HTTP/1.1\r\nHost: 192.168.1.50\r\nOrigin: null\r\n"
                  "Sec-Fetch-Site: same-origin\r\n\r\n", "payloads/place, even one claiming same-origin" },
                { NULL, NULL } };
            int all = 1;
            for (int i = 0; SC[i].rq; i++)
                if (gate(SC[i].rq, out, sizeof(out)) != 1 || !strstr(out, "opaque_origin")) {
                    all = 0;
                    printf("  not refused: %s\n", SC[i].what);
                }
            ok(all, "Origin: null is refused on every state-changing route - fs/delete, engine/fetch, payloads/load, "
                    "a cheat toggle, payloads/place");
            const char *cap = "GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50\r\nOrigin: NULL\r\n\r\n";
            ok(origin_is_opaque(cap) && gate(cap, out, sizeof(out)) == 1 && strstr(out, "403 "),
               "...and 'NULL' in capitals is an opaque origin too, and refused");
        }
        const char *ne = "GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50\r\nOrigin: null\r\n"
                         "Referer: https://evil.example/\r\n\r\n";
        ok(gate(ne, out, sizeof(out)) == 1 && strstr(out, "opaque_origin"),
           "Origin: null on a read-only /api/ route is refused outright now (N2), the Referer never reached");
        const char *np = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50\r\nOrigin: null\r\n"
                         "Referer: http://192.168.1.20:8710/\r\nContent-Length: 1\r\n\r\nx";
        ok(gate(np, out, sizeof(out)) == 1 && strstr(out, "opaque_origin"),
           "Origin: null with a PRIVATE Referer is still refused on fs/write");
        const char *npr = "GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50\r\nOrigin: null\r\n"
                          "Referer: http://192.168.1.20:8710/\r\n\r\n";
        ok(gate(npr, out, sizeof(out)) == 1 && strstr(out, "opaque_origin"),
           "...and an opaque origin is refused on EVERY /api/ route, read-only ones included (N2), "
           "whatever the Referer");
        const char *phone = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50:8710\r\n"
                            "Origin: http://192.168.1.20:8710\r\nX-PMS-Request: 1\r\nContent-Length: 1\r\n\r\nx";
        ok(gate(phone, out, sizeof(out)) == 0 && request_may_kick(phone),
           "a phone's page on a private address passes, and with its mark may cut a stale try off");
        ok(gate("OPTIONS /api/fs/check?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: http://192.168.1.20:8710\r\n"
                "Access-Control-Request-Headers: x-pms-request\r\n\r\n", out, sizeof(out)) == 0,
           "...and so does its pre-check");
        const char *tool = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nContent-Length: 1\r\n\r\nx";
        ok(gate(tool, out, sizeof(out)) == 0 && !request_may_kick(tool),
           "no Origin at all (the companion, curl, older WebKit) keeps today's rules - and without the mark cuts nothing off");
        ok(gate(a3, out, sizeof(out)) == 0 && !request_may_kick(a3),
           "Chrome's no-referrer <img> of fs/check (no Origin, no Sec-Fetch) is answered, but may cut no upload off");
        ok(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 127.0.0.1:18903\r\n" UA "Sec-Fetch-Site: same-site\r\n"
                "Sec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: image\r\n\r\n", out, sizeof(out)) == 1 &&
           strstr(out, "403 ") && strstr(out, "not a page or an image"),
           "a state-changing route a browser SAYS it loaded as an image (as Chrome does on loopback) is still refused");
        const char *bn = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50\r\nOrigin: http://192.168.1.20:8710\r\n"
                         "Content-Length: 30\r\n\r\nOrigin: null\r\nReferer: null\r\n";
        ok(gate(bn, out, sizeof(out)) == 0 && !origin_is_opaque(bn),
           "only the header block is read: a file being sent that holds 'Origin: null' is not a null origin");
        ok(request_origin_ok("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50\r\nContent-Length: 40\r\n\r\n"
                             "x\nOrigin: http://evil.example\r\n"),
           "...nor is one holding 'Origin: http://evil.example' a public origin (that upload used to be refused)");

        /* What a READ-ONLY route does with Origin: null (opaque_origin_ok) - the one place it still decides. */
#define RQ(h) "GET /api/fs/stat?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50:8710\r\n" h "\r\n"
        ok(!request_origin_ok(RQ("Origin: null\r\nSec-Fetch-Site: cross-site\r\nSec-Fetch-Mode: cors\r\nSec-Fetch-Dest: empty\r\n")),
           "read-only: Origin: null that says cross-site (as Chrome does on loopback) is another site");
        ok(!request_origin_ok(RQ("origin: null\r\nsec-fetch-site: CROSS-SITE\r\n")), "...whatever the case of the headers");
        ok(!request_origin_ok(RQ("Origin: null\r\nSec-Fetch-Site: something-new\r\n")),
           "...and a Sec-Fetch-Site this does not know is not trusted either");
        ok(request_origin_ok(RQ("Origin: null\r\n")) &&
           request_origin_ok(RQ("Origin: null\r\nSec-Fetch-Site: same-origin\r\nSec-Fetch-Mode: cors\r\n")) &&
           request_origin_ok(RQ("Origin: null\r\nSec-Fetch-Site: none\r\n")) &&
           request_origin_ok(RQ("Origin: null\r\nSec-Fetch-Site: same-site\r\n")),
           "read-only: with no Sec-Fetch-Site, same-origin, none, or same-site to a private Host it is answered");
        ok(!request_origin_ok("GET /x HTTP/1.1\r\nHost: shop.example.com\r\nOrigin: null\r\nSec-Fetch-Site: same-site\r\n\r\n") &&
           !request_origin_ok("GET /x HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: same-site\r\n\r\n"),
           "...but same-site to a public name (or to no Host at all) is another site");
        ok(request_origin_ok(RQ("Origin: http://192.168.1.20:8710\r\nSec-Fetch-Site: cross-site\r\nSec-Fetch-Mode: cors\r\n")),
           "a phone's page on a private address (cross-site, a real origin) still passes");
        ok(!request_origin_ok(RQ("Origin: http://evil.example\r\nSec-Fetch-Site: cross-site\r\n")), "a named origin is still refused");
        ok(request_origin_ok("POST /x HTTP/1.1\r\nHost: 10.0.0.2\r\nOrigin: null\r\n\r\nSec-Fetch-Site: cross-site\r\n") &&
           !request_origin_ok("POST /x HTTP/1.1\r\nHost: 10.0.0.2\r\nOrigin: null\r\nSec-Fetch-Site: cross-site\r\n\r\n"
                              "Sec-Fetch-Site: same-origin\r\n"),
           "only the header block is read: a Sec-Fetch-Site in the body is not one, and does not override the real one");
        ok(sec_fetch_ok("POST /x HTTP/1.1\r\nHost: 10.0.0.2\r\nContent-Length: 30\r\n\r\nSec-Fetch-Dest: image\r\n") &&
           !sec_fetch_ok(RQ("Sec-Fetch-Dest: image\r\n")) && !sec_fetch_ok(RQ("sec-fetch-mode: NAVIGATE\r\n")),
           "sec_fetch_ok reads the header block too: a file holding 'Sec-Fetch-Dest: image' is not an image load");

        /* ---- the page's mark ---- */
#define MK(h) "GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 192.168.1.50\r\n" h "\r\n"
        ok(pms_request_marked(MK("X-PMS-Request: 1\r\n")) && pms_request_marked(MK("x-pms-request:1\r\n")) &&
           pms_request_marked(MK("Accept: */*\r\nX-Pms-Request: 1  \r\n")),
           "X-PMS-Request: 1 is the page's mark, the name in any case");
        ok(!pms_request_marked(MK("X-PMS-Request: 0\r\n")) && !pms_request_marked(MK("X-PMS-Request: yes\r\n")) &&
           !pms_request_marked(MK("X-PMS-Request: 11\r\n")) && !pms_request_marked(MK("X-PMS-Request:\r\n")) &&
           !pms_request_marked(MK("X-PMS-Request-Old: 1\r\n")) && !pms_request_marked(MK("Y-X-PMS-Request: 1\r\n")) &&
           !pms_request_marked(MK("")),
           "...its value is exactly 1, and a header that merely contains its name is not it");
        ok(!pms_request_marked("GET /api/fs/check?X-PMS-Request:%201 HTTP/1.1\r\nHost: x\r\n\r\n") &&
           !pms_request_marked("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: x\r\nContent-Length: 18\r\n\r\nX-PMS-Request: 1\r\n"),
           "...and it counts only in the header block: not in the request target, not in a file being sent");
        ok(request_may_kick(MK("X-PMS-Request: 1\r\n")) && !request_may_kick(MK("")) &&
           !request_may_kick(MK("X-PMS-Request: 1\r\nSec-Fetch-Dest: image\r\n")) &&
           !request_may_kick(MK("X-PMS-Request: 1\r\nSec-Fetch-Mode: no-cors\r\n")) &&
           !request_may_kick(MK("X-PMS-Request: 1\r\nOrigin: null\r\n")),
           "may cut an upload off: the mark - from a browser that does not say it is an image or a no-cors load, "
           "at a real origin; sec_fetch_ok alone decides nothing");
#undef MK
#undef RQ
#undef CH
#undef UA
    }

    /* ---- N1 HOST, and N3 CORS: a rebinding page, and who may read an answer ---- */
    {
        char out[2048];
        /* The whole header this socket is answered with: who asked, after cors_note, then an answer. */
#define CORS(req, out) do { int sv_[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv_); \
            cors_note(sv_[0], (req)); preflight_answer(sv_[0]); \
            read_all_after_close(sv_[0], sv_[1], (out), sizeof(out)); cors_note(sv_[0], NULL); } while (0)

        /* N1: DNS REBINDING. A page at http://evil.example:8710 whose name now points at the console
           is same-origin to itself, so its fetch() may add X-PMS-Request with no pre-check, a GET
           carries no Origin, and a no-referrer policy drops the Referer - only Host names the site. */
        const char *r1 = "GET /api/fs/check?path=/data/homebrew/big.ffpfsc&size=1 HTTP/1.1\r\n"
                         "Host: evil.example:8710\r\nX-PMS-Request: 1\r\nAccept: */*\r\n\r\n";
        ok(gate(r1, out, sizeof(out)) == 1 && strstr(out, "403 ") && strstr(out, "\"error\":\"host_not_allowed\"") &&
           strstr(out, "Open the shop by the console's address") && !request_may_kick(r1),
           "N1: a rebinding GET of fs/check with the mark (Host a public name, no Origin, no Referer) is "
           "403 host_not_allowed and may cut no upload off");
        const char *r2 = "GET /api/fs/delete?path=/data/homebrew/big.ffpfsc HTTP/1.1\r\n"
                         "Host: evil.example:8710\r\nX-PMS-Request: 1\r\n\r\n";
        ok(gate(r2, out, sizeof(out)) == 1 && strstr(out, "host_not_allowed"),
           "N1: the same shape on a state-changing GET (fs/delete) is refused too");
        const char *r4 = "GET /api/fs/read?path=/system_data/priv/mms/app.db HTTP/1.1\r\n"
                         "Host: rebind.attacker.example\r\nAccept: */*\r\n\r\n";
        ok(gate(r4, out, sizeof(out)) == 1 && strstr(out, "host_not_allowed"),
           "N1: a rebinding read of any file is refused - the Host is read on read-only routes too");
        const char *rp = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: evil.example:8710\r\n"
                         "X-PMS-Request: 1\r\nContent-Length: 1\r\n\r\nx";
        ok(gate(rp, out, sizeof(out)) == 1 && strstr(out, "host_not_allowed"),
           "N1: a rebinding upload is refused on the Host alone, Origin or not");
        ok(gate("OPTIONS /api/fs/write HTTP/1.1\r\nHost: evil.example\r\nOrigin: http://192.168.1.20:8710\r\n"
                "Access-Control-Request-Method: POST\r\n\r\n", out, sizeof(out)) == 1 && strstr(out, "host_not_allowed"),
           "N1: and so is its pre-check (a public Host on an OPTIONS)");
        /* N1: the addresses that ARE this console. */
        ok(request_host_ok("GET /api/x HTTP/1.1\r\nHost: 192.168.1.50:8710\r\n\r\n") &&
           request_host_ok("GET /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\n\r\n") &&
           request_host_ok("GET /api/x HTTP/1.1\r\nHost: 172.16.0.9\r\n\r\n") &&
           request_host_ok("GET /api/x HTTP/1.1\r\nHost: 169.254.3.4\r\n\r\n") &&
           request_host_ok("GET /api/x HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n") &&
           request_host_ok("GET /api/x HTTP/1.1\r\nHost: localhost:8710\r\n\r\n") &&
           request_host_ok("GET /api/x HTTP/1.1\r\nHost: ps5.local\r\n\r\n") &&
           request_host_ok("GET /api/x HTTP/1.1\r\nHost: PS5.LOCAL:8710\r\n\r\n"),
           "N1: a private or link-local IPv4 literal, loopback, localhost or a .local name is this console");
        ok(!request_host_ok("GET /api/x HTTP/1.1\r\nHost: shop.example.com\r\n\r\n") &&
           !request_host_ok("GET /api/x HTTP/1.1\r\nHost: 8.8.8.8\r\n\r\n") &&
           !request_host_ok("GET /api/x HTTP/1.1\r\nHost: 10.0.0.1.attacker.example\r\n\r\n") &&
           !request_host_ok("GET /api/x HTTP/1.1\r\nHost: 192.168.1.9x\r\n\r\n") &&
           !request_host_ok("GET /api/x HTTP/1.1\r\nHost: 999.1.1.1\r\n\r\n") &&
           !request_host_ok("GET /api/x HTTP/1.1\r\nHost: 1.2.3.4.5\r\n\r\n") &&
           !request_host_ok("GET /api/x HTTP/1.1\r\nHost: not-local.evil\r\n\r\n"),
           "N1: a public name, a public IP, or a name that merely begins with a private address is not");
        {   /* A Host longer than the buffer is refused, never cut down to a .local that fits. */
            char big[400]; int k = snprintf(big, sizeof(big), "GET /api/x HTTP/1.1\r\nHost: ");
            for (int i = 0; i < 300; i++) big[k++] = 'a';
            memcpy(big + k, ".local\r\n\r\n", 11); k += 10;
            ok(!request_host_ok(big), "N1: a Host too long to read whole is refused, not cut to a .local");
        }
        ok(request_host_ok("POST /api/x HTTP/1.1\r\nContent-Length: 1\r\n\r\ny"),
           "N1: a request with NO Host at all keeps today's rules (an HTTP/1.0 tool)");

        /* N3: who may READ the answer. The echo is the request's OWN Origin, and only a private one. */
        CORS("OPTIONS /api/fs/write HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: http://192.168.1.20:8710\r\n"
             "Access-Control-Request-Method: POST\r\n\r\n", out);
        ok(strstr(out, "Access-Control-Allow-Origin: http://192.168.1.20:8710\r\n") && strstr(out, "Vary: Origin\r\n") &&
           !strstr(out, "Allow-Origin: *"),
           "N3: a phone's pre-check is answered Access-Control-Allow-Origin: <its origin>, with Vary: Origin, never *");
        CORS("OPTIONS /api/fs/write HTTP/1.1\r\nHost: 192.168.1.50:8710\r\n\r\n", out);
        ok(!strstr(out, "Access-Control-Allow-Origin:") && strstr(out, "Vary: Origin\r\n"),
           "N3: a same-origin request (no Origin) gets no Allow-Origin at all - it does not need one");
        CORS("OPTIONS /api/fs/write HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: http://evil.example\r\n\r\n", out);
        ok(!strstr(out, "Access-Control-Allow-Origin:"),
           "N3: a public origin is never echoed (a name, not a private host - the deciding test)");
        CORS("OPTIONS /api/fs/write HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: https://192.168.1.20:8710\r\n\r\n", out);
        ok(!strstr(out, "Access-Control-Allow-Origin:"),
           "N3: and an https origin is not echoed over this plain-http console");
        CORS("OPTIONS /api/fs/write HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: null\r\n\r\n", out);
        ok(!strstr(out, "Access-Control-Allow-Origin:"), "N3: an opaque origin is never echoed");
        CORS("OPTIONS /api/x HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: http://10.0.0.9\r\n\r\n", out);
        ok(strstr(out, "Access-Control-Allow-Origin: http://10.0.0.9\r\n"),
           "N3: a private origin with no port is echoed as it was sent");
        /* A refused /api/ answer to a phone still names the phone, so its page can read the reason. */
        const char *img = "GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 192.168.1.50\r\n"
                          "Origin: http://192.168.1.20:8710\r\nSec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: image\r\n\r\n";
        ok(gate(img, out, sizeof(out)) == 1 && strstr(out, "Access-Control-Allow-Origin: http://192.168.1.20:8710\r\n"),
           "N3: a refused answer to a private origin still echoes it, so that page can read the 403");
#undef CORS
    }

    /* ---- N5 PARSING: one header-end rule, the target whole, a name from the URL ---- */
    {
        int g = 0;
#define HE(s) header_end((s), (int)strlen(s), &g)
        char *he = HE("POST /x HTTP/1.1\r\nA: b\r\n\r\nBODY");
        ok(he && g == 4 && !strncmp(he, "\r\n\r\nBODY", 8), "header_end: a \\r\\n\\r\\n ends the header, gap 4");
        he = HE("POST /x HTTP/1.1\nA: b\n\nBODY");
        ok(he && g == 2 && !strncmp(he, "\n\nBODY", 6), "header_end: a bare \\n\\n ends it too, gap 2");
        he = HE("POST /x HTTP/1.1\nA: b\n\nX\r\n\r\nY");
        ok(he && g == 2 && he[2] == 'X', "header_end: the FIRST blank line of either kind wins");
        ok(HE("POST /x HTTP/1.1\r\nA: b\r\nhalf") == NULL, "header_end: no blank line at all is NULL");
#undef HE
        ok(header_end("GET / HTTP/1.1\r\n\r\n", 16, &g) == NULL,
           "header_end: only the first n bytes are read - a blank line past them is not there yet");

        char pth[40];
        ok(request_target("GET /api/health HTTP/1.1\r\nHost: x\r\n\r\n", pth, sizeof(pth)) == 1 &&
           !strcmp(pth, "/api/health"), "request_target: the whole target, between the spaces");
        ok(request_target("POST /api/fs/write?path=%2Fx HTTP/1.1\r\n", pth, sizeof(pth)) == 1 &&
           !strcmp(pth, "/api/fs/write?path=%2Fx"), "...with its query");
        {
            char smallp[12];
            ok(request_target("GET /api/fs/write?path=verylong HTTP/1.1\r\n", smallp, sizeof(smallp)) == -1,
               "request_target: a target longer than the buffer is -1, never left as \"/\" (N5)");
        }

        char nm[400];
        ok(fetch_name_from_url("http://h/path/Game (EUR).ffpfsc", nm, sizeof(nm)) == 0 &&
           !strcmp(nm, "Game (EUR).ffpfsc"), "fetch_name_from_url: the URL's last segment, kept whole");
        ok(fetch_name_from_url("http://host/dir/", nm, sizeof(nm)) == 0 && !strcmp(nm, "download.bin"),
           "...a trailing slash gives download.bin");
        {
            char small[10];
            ok(fetch_name_from_url("http://h/abcdefghij.ffpfsc", small, sizeof(small)) == -1,
               "...a tail longer than the buffer is refused (-1), never cut to lose its extension");
        }
    }

    /* ---- one decoding rule for a console path ---- */
    {
        char d[300] = {0}, s[300] = {0};
        ok(fs_param_path("/api/fs/write?path=%2Fdata%2Fa%2541.zip&resume=1", d, sizeof(d)) &&
           !strcmp(d, "/data/a%41.zip"), "?path= is percent-decoded ONCE: a%2541 is the name a%41");
        qparam("/api/payloads/place?src=%2Fdata%2Fa%2541.zip&name=x.elf", "src", s, sizeof(s));
        ok(!strcmp(d, s), "...exactly as place's ?src= (and engine/fetch's ?local=) are read");
    }

    /* ---- A VALUE CUT SHORT IS ANOTHER VALUE: refused, never used ---- */
    {
        char b8[8];
        ok(qparam_fit("/x?k=1234567&z=1", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "1234567"),
           "qparam_fit: a value that fits exactly is all there (1)");
        ok(qparam_fit("/x?k=12345678", "k", b8, sizeof(b8)) == -1, "...one byte more did not fit (-1)");
        ok(qparam_fit("/x?k=%41%42%43%44%45%46%47", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "ABCDEFG"),
           "...measured DECODED: seven %XX are seven bytes");
        ok(qparam_fit("/x?j=1", "k", b8, sizeof(b8)) == 0 && qparam_fit("/x?k=", "k", b8, sizeof(b8)) == 1 && !b8[0],
           "...absent is 0, empty is an empty value");
        ok(qparam_fit("/x?k=ab%00cd", "k", b8, sizeof(b8)) == -2 && qparam_fit("/x?k=%000", "k", b8, sizeof(b8)) == -2 &&
           qparam_fit("/x?k=%00123456789", "k", b8, sizeof(b8)) == -2,
           "qparam_fit: a value holding a decoded NUL cannot be used (-2) - every C string stops there");
        ok(qparam_fit("/x?k=%0g", "k", b8, sizeof(b8)) == 1 && qparam_fit("/x?k=%10%01", "k", b8, sizeof(b8)) == 1,
           "...an escape that is not %00 is not a NUL");
        {
            char dn[1024], cutn[800], nurl[900];
            ok(fs_param_path("/api/fs/write?path=%2Fdata%2Fx.elf%00.bin", dn, sizeof(dn)) == -2,
               "path=/data/x.elf%00.bin is refused (-2), never used as /data/x.elf");
            snprintf(cutn, sizeof(cutn), "%s/nul.elf", ROOTDIR);
            snprintf(nurl, sizeof(nurl), "/api/fs/write?path=%s%%00.bin", cutn);
            upload(nurl, 5, "HELLO", 5, reply, sizeof(reply));
            ok(strstr(reply, "400 ") && strstr(reply, "\"error\":\"bad_path\"") &&
               strstr(reply, "That file name has a character the console cannot use. Rename it and send it again.") &&
               !exists(cutn), "fs/write: a NUL in the path is 400 bad_path, and nothing is written under the cut name");
            snprintf(nurl, sizeof(nurl), "/api/fs/check?path=%s%%00.bin&size=5", cutn);
            check(nurl, reply2, sizeof(reply2));
            ok(same_status(reply, reply2) && !strcmp(json_of(reply), json_of(reply2)), "...and fs/check says the same");
        }
        /* Folders of ordinary length, so the cut name is one the old code could really create. */
        char longp[1400], lurl[1600], cut[1100], d[1024];
        int k = snprintf(longp, sizeof(longp), "%s", ROOTDIR);
        while (k < 1100) k += snprintf(longp + k, sizeof(longp) - (size_t)k, "/long-folder-name-%04d", k);
        snprintf(longp + k, sizeof(longp) - (size_t)k, "/f.bin");
        snprintf(cut, sizeof(cut), "%.1023s", longp);              /* what qparam alone would keep */
        snprintf(lurl, sizeof(lurl), "/api/fs/write?path=%s", longp);
        ok(fs_param_path(lurl, d, sizeof(d)) == -1, "a ?path= longer than the console reads is -1, not a shorter path");
        upload(lurl, 5, "HELLO", 5, reply, sizeof(reply));
        ok(strstr(reply, "400 ") && strstr(reply, "\"error\":\"path_too_long\"") &&
           strstr(reply, "That file name is too long for the console. Shorten it and send it again.") &&
           !exists(cut) && !exists(longp), "fs/write: 400 path_too_long, and nothing written under the cut name");
        snprintf(lurl, sizeof(lurl), "/api/fs/check?path=%s&size=5", longp);
        check(lurl, reply2, sizeof(reply2));
        ok(same_status(reply, reply2) && !strcmp(json_of(reply), json_of(reply2)), "...and fs/check says the same");
    }

    /* ---- NEVER A CUT NUMBER: leading zeros are a number, a value too long is refused ---- */
    {
        long long v = -7;
        char z40[200], z70[200], zu[300];
        snprintf(z40, sizeof(z40), "%040d7", 0);
        snprintf(z70, sizeof(z70), "%070d7", 0);
        snprintf(zu, sizeof(zu), "/x?offset=%s", z40);
        ok(q_number(zu, "offset", &v) == 1 && v == 7, "offset=<forty zeros>7 is 7 (it read as 0 and truncated the part)");
        snprintf(zu, sizeof(zu), "/x?offset=%s", z70);
        ok(q_number(zu, "offset", &v) == -1, "a value longer than the console reads is not a byte count (-1)");
        ok(q_number("/x?offset=12345678901234567", "offset", &v) == -1, "more than 16 significant digits is not a byte count");
        ok(q_number("/x?offset=00001125899906842624", "offset", &v) == 1 && v == (1LL << 50),
           "16 significant digits after zeros: 2^50, still a number");
        ok(q_number("/x?offset=1125899906842625", "offset", &v) == -2, "...and one more is past the ceiling (-2)");
        ok(q_number("/x?offset=000", "offset", &v) == 1 && v == 0 && q_number("/x?offset=", "offset", &v) == 0 &&
           q_number("/x?size=5", "offset", &v) == 0, "000 is 0; empty and absent are absent");
        snprintf(dst, sizeof(dst), "%s/zeros.bin", ROOTDIR);
        snprintf(part, sizeof(part), "%s.part", dst);
        put_file(part, "1234567", 7);
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=%s&resume=1", dst, z40);
        upload(url, 3, "abc", 3, reply, sizeof(reply));
        ok(strstr(reply, "\"ok\":true") && same_file(dst, "1234567abc", 10),
           "a resume at <forty zeros>7 continues the part - not a new 3-byte file");
        unlink(dst);
        put_file(part, "1234567", 7);
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=%s&resume=1", dst, z70);
        upload(url, 3, "abc", 3, reply, sizeof(reply));
        ok(strstr(reply, "400 ") && strstr(reply, "bad_offset") && fsz(part) == 7 && !exists(dst),
           "...and one too long to read is 400 bad_offset, the part untouched");
        snprintf(url, sizeof(url), "/api/fs/check?path=%s&size=%s", dst, z70);
        check(url, reply, sizeof(reply));
        ok(strstr(reply, "400 ") && strstr(reply, "bad_size"), "a size too long to read is 400 bad_size");
        ok(q_number("/x?offset=7%00junk", "offset", &v) == -1, "offset=7%00junk is not a byte count (it read as 7)");
        ok(q_number("/x?offset=%00", "offset", &v) == -1,
           "offset=%00 is not a byte count - not 'no offset', which starts a new part");
        put_file(part, "1234567", 7);
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=%%00&resume=1", dst);
        upload(url, 3, "abc", 3, reply, sizeof(reply));
        ok(strstr(reply, "400 ") && strstr(reply, "bad_offset") && fsz(part) == 7 && !exists(dst),
           "...so a resume at offset=%00 is 400 bad_offset and the part is untouched (it was truncated)");
        snprintf(url, sizeof(url), "/api/fs/check?path=%s&size=5%%00", dst);
        check(url, reply, sizeof(reply));
        ok(strstr(reply, "400 ") && strstr(reply, "bad_size"), "a size holding a NUL is 400 bad_size");
        unlink(part);
    }

    /* ---- the length, bounded ---- */
    ok(fs_write_need(10) == 10 + (16LL << 20) && fs_write_need((64LL << 20)) == (64LL << 20) + (256LL << 20),
       "need = the body plus 16 MB (small) or 256 MB (from 64 MB up)");
    ok(fs_write_need(-5) == (16LL << 20), "a negative body needs only the margin");
    ok(fs_write_need((long long)(~0ULL >> 1)) == (long long)(~0ULL >> 1) &&
       fs_write_need((long long)(~0ULL >> 1) - 5) == (long long)(~0ULL >> 1),
       "need saturates at the top of a long long instead of wrapping negative");
    {
        long long v = -1;
        const char *r1 = "POST /x HTTP/1.1\r\nX-Content-Length: 3\r\nContent-Length: 5\r\n\r\n";
        ok(req_content_length(r1, (int)strlen(r1), &v) == 1 && v == 5,
           "Content-Length is matched at the start of a line only (X-Content-Length is not it)");
        const char *r2 = "POST /x?content-length:7 HTTP/1.1\r\nHost: y\r\n\r\ncontent-length: 9";
        ok(req_content_length(r2, (int)(strstr(r2, "\r\n\r\n") - r2) + 4, &v) == 0,
           "...not in the request target, and not in the body");
        const char *r3 = "POST /x HTTP/1.1\r\ncontent-length:  1125899906842624 \r\n\r\n";
        ok(req_content_length(r3, (int)strlen(r3), &v) == 1 && v == (1LL << 50), "2^50 itself is a length");
        const char *bad[] = { "POST /x HTTP/1.1\r\nContent-Length: 1125899906842625\r\n\r\n",
                              "POST /x HTTP/1.1\r\nContent-Length: -5\r\n\r\n",
                              "POST /x HTTP/1.1\r\nContent-Length: 12abc\r\n\r\n",
                              "POST /x HTTP/1.1\r\nContent-Length: 99999999999999999999999\r\n\r\n",
                              "POST /x HTTP/1.1\r\nContent-Length: \r\n\r\n", NULL };
        int allbad = 1;
        for (int i = 0; bad[i]; i++) if (req_content_length(bad[i], (int)strlen(bad[i]), &v) != -1) allbad = 0;
        ok(allbad, "over 2^50, negative, not a number, empty: not a length (-1)");
    }

    /* ---- a fresh write, big enough to go through the fill loop several times ---- */
    size_t big = 900 * 1024 + 123;
    char *body = malloc(big);
    for (size_t i = 0; i < big; i++) body[i] = (char)(i * 31 + 7);
    char *body2 = malloc(big);
    for (size_t i = 0; i < big; i++) body2[i] = (char)(i * 17 + 3);
    snprintf(dst, sizeof(dst), "%s/sub/dir/file.bin", ROOTDIR);
    snprintf(part, sizeof(part), "%s.part", dst);
    snprintf(url, sizeof(url), "/api/fs/write?path=%s", dst);
    upload(url, (long long)big, body, big, reply, sizeof(reply));
    ok(strstr(reply, "\"ok\":true") && same_file(dst, body, big) && fsz(part) < 0,
       "a whole file lands under its name, folders made, no .part left");

    /* ---- a name with %41 in it round-trips ---- */
    snprintf(url, sizeof(url), "/api/fs/write?path=%s%%2Fpct%%2541.bin", ROOTDIR);
    upload(url, 4, "ABCD", 4, reply, sizeof(reply));
    snprintf(p, sizeof(p), "%s/pct%%41.bin", ROOTDIR);
    ok(strstr(reply, "\"ok\":true") && same_file(p, "ABCD", 4), "a file named pct%41.bin is written under that name");

    /* ---- refusals before anything is created ---- */
    snprintf(url, sizeof(url), "/api/fs/write?path=%s/nope.bin&offset=100", ROOTDIR);
    upload(url, 10, body, 10, reply, sizeof(reply));
    ok(strstr(reply, "409") && strstr(reply, "offset_mismatch") && strstr(reply, "\"have\":-1"),
       "an offset with no part is a 409 offset_mismatch, have -1");
    snprintf(url, sizeof(url), "/api/fs/write?path=%s/huge.bin", ROOTDIR);
    upload(url, 1LL << 49, body, 0, reply, sizeof(reply));
    snprintf(p, sizeof(p), "%s/huge.bin.part", ROOTDIR);
    ok(strstr(reply, "507") && strstr(reply, "no_space") && strstr(reply, "\"need\":") && fsz(p) < 0,
       "no room is a 507 no_space with need/free, and nothing is created");
    upload("/api/fs/write?path=/mnt/usb97/homebrew/x.ffpfsc", 10, body, 10, reply, sizeof(reply));
    ok(strstr(reply, "409") && strstr(reply, "drive_not_mounted"),
       "a drive that is not plugged in is a 409 drive_not_mounted");
    snprintf(url, sizeof(url), "/api/fs/write?path=%s/clamp/a.bin", ROOTDIR);
    upload(url, 1LL << 51, body, 0, reply, sizeof(reply));
    snprintf(p, sizeof(p), "%s/clamp", ROOTDIR);
    ok(strstr(reply, "413") && strstr(reply, "\"error\":\"too_large\"") && strstr(reply, "detail") && !exists(p),
       "a Content-Length over 2^50 is a 413 too_large, and nothing is created");
    request("POST", url, "Content-Length: -1\r\n", "", 0, 0, reply, sizeof(reply));
    request("POST", url, "Content-Length: lots\r\n", "", 0, 0, reply2, sizeof(reply2));
    ok(strstr(reply, "413 ") && strstr(reply, "too_large") && strstr(reply2, "413 ") && !exists(p),
       "...and so is a negative one, or one that is not a number");
    request("POST", url, "X-Content-Length: 5\r\n", "HELLO", 5, 0, reply, sizeof(reply));
    ok(strstr(reply, "411 ") && !exists(p), "an X-Content-Length alone is no Content-Length (411)");
    snprintf(url, sizeof(url), "/api/fs/write?path=%s/xcl.bin", ROOTDIR);
    request("POST", url, "X-Content-Length: 3\r\nContent-Length: 5\r\n", "HELLO", 5, 0, reply, sizeof(reply));
    snprintf(p, sizeof(p), "%s/xcl.bin", ROOTDIR);
    ok(strstr(reply, "\"ok\":true") && same_file(p, "HELLO", 5), "...and the real one after it is the length used");
    snprintf(url, sizeof(url), "/api/fs/write?path=%s/bo.bin&offset=12x", ROOTDIR);
    upload(url, 5, "HELLO", 5, reply, sizeof(reply));
    ok(strstr(reply, "400 ") && strstr(reply, "bad_offset"), "an offset that is not digits is a 400 bad_offset");

    /* ---- a transfer that breaks off: kept with resume=1, then finished from the offset ---- */
    snprintf(dst, sizeof(dst), "%s/resume.bin", ROOTDIR);
    snprintf(part, sizeof(part), "%s.part", dst);
    snprintf(url, sizeof(url), "/api/fs/write?path=%s&resume=1", dst);
    /* Under FS_WRITE_FILL, so the fill loop never writes on its own: only the flush that runs
       after a broken transfer can put these bytes on disk, whatever the socket timing. */
    size_t cut = 100 * 1024 + 7;
    upload(url, (long long)big, body, cut, reply, sizeof(reply));
    long long kept = fsz(part);
    ok(strstr(reply, "\"ok\":false") && strstr(reply, "\"kept\":true") && kept == (long long)cut &&
       fsz(dst) < 0, "resume=1: a broken transfer keeps every byte that arrived in the .part");
    ok(strstr(reply, "\"detail\":\"The connection stopped before the whole file arrived. What arrived is kept, so "
                     "the send can carry on.\"") != NULL,
       "...and says so in words - the PS4's detail on the short write");
    {
        char led[800]; snprintf(led, sizeof(led), "%s/shop/uploads/.parts", ROOTDIR);
        char want_line[800]; snprintf(want_line, sizeof(want_line), "%s\n", part);
        FILE *f = fopen(led, "rb"); char lb[4096] = {0}; if (f) { if (fread(lb, 1, sizeof(lb) - 1, f)) {} fclose(f); }
        ok(strstr(lb, want_line) != NULL, "...and a resumable upload notes its .part for the leftover sweep");
    }
    snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=%lld&resume=1", dst, kept);
    upload(url, (long long)big - kept, body + kept, big - (size_t)kept, reply, sizeof(reply));
    ok(strstr(reply, "\"ok\":true") && same_file(dst, body, big) && fsz(part) < 0,
       "...and offset=<that size> continues it and makes it the file");
    char sz[64]; snprintf(sz, sizeof(sz), "\"size\":%zu", big);
    ok(strstr(reply, sz) != NULL, "...and the answer gives the FINAL size, not this piece's");

    /* ---- resume is any value but "" or "0"; without it a broken part is gone ---- */
    snprintf(dst, sizeof(dst), "%s/noresume.bin", ROOTDIR);
    snprintf(part, sizeof(part), "%s.part", dst);
    snprintf(url, sizeof(url), "/api/fs/write?path=%s", dst);
    upload(url, (long long)big, body, cut, reply, sizeof(reply));
    ok(strstr(reply, "\"ok\":false") && fsz(part) < 0 && fsz(dst) < 0,
       "without resume a broken transfer leaves nothing behind");
    ok(strstr(reply, "\"detail\":\"The connection stopped before the whole file arrived.\"") != NULL,
       "...and its detail does not promise a part it did not keep");
    snprintf(url, sizeof(url), "/api/fs/write?path=%s&resume=0", dst);
    upload(url, (long long)big, body, cut, reply, sizeof(reply));
    ok(fsz(part) < 0, "resume=0 is no resume");
    snprintf(url, sizeof(url), "/api/fs/write?path=%s&resume=yes", dst);
    upload(url, (long long)big, body, cut, reply, sizeof(reply));
    ok(fsz(part) == (long long)cut, "resume=yes is a resume");
    unlink(part);

    /* ---- offset absent, empty or 0 starts a NEW part, whatever is there ---- */
    snprintf(dst, sizeof(dst), "%s/fresh.bin", ROOTDIR);
    snprintf(part, sizeof(part), "%s.part", dst);
    const char *offs[] = { "", "&offset=", "&offset=0", "&offset=000", NULL };
    for (int i = 0; offs[i]; i++) {
        put_file(part, "JUNKJUNKJUNKJUNK-STALE-PART", 27);
        snprintf(url, sizeof(url), "/api/fs/write?path=%s%s&resume=1", dst, offs[i]);
        upload(url, 5, "HELLO", 5, reply, sizeof(reply));
        char what[120]; snprintf(what, sizeof(what), "offset '%s': a new .part, the old one truncated", offs[i]);
        ok(strstr(reply, "\"ok\":true") && same_file(dst, "HELLO", 5) && fsz(part) < 0, what);
    }

    /* ---- a replaced file; an empty file ---- */
    snprintf(dst, sizeof(dst), "%s/sub/dir/file.bin", ROOTDIR);
    snprintf(url, sizeof(url), "/api/fs/write?path=%s", dst);
    upload(url, 5, "HELLO", 5, reply, sizeof(reply));
    ok(strstr(reply, "\"ok\":true") && same_file(dst, "HELLO", 5),
       "a file that is already there is replaced by the new bytes, and only them");
    upload(url, 0, "", 0, reply, sizeof(reply));
    ok(strstr(reply, "\"ok\":true") && fsz(dst) == 0, "a stated length of 0 is an empty file");

    /* ---- POSITIONED, NOT APPENDED: a late flush lands where its bytes belong ---- */
    {
        snprintf(dst, sizeof(dst), "%s/pos.bin", ROOTDIR);
        snprintf(part, sizeof(part), "%s.part", dst);
        size_t n0 = 50000;
        put_file(part, body, n0);
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=%zu&resume=1", dst, n0);
        bg_t j; pthread_t t;
        int peer = bg_start(&j, &t, url, (long long)(big - n0));
        if (write(peer, body + n0, 100 * 1024) < 0) {}
        usleep(400 * 1000);                    /* it has opened the part and holds 100 KB unwritten */
        int af = open(part, O_WRONLY | O_APPEND);   /* the part grows behind its back */
        if (af >= 0) { if (write(af, "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX", 50) < 0) {} close(af); }
        shutdown(peer, SHUT_WR);
        drain_reply(peer, reply, sizeof(reply));
        pthread_join(t, NULL); close(peer); free(j.req);
        ok(same_file(part, body, n0 + 100 * 1024),
           "a writer's held bytes go to ITS offsets: the part is the file's first bytes, not junk + them");
        unlink(part);
    }

    /* ---- THE RESUME RACE: a stale connection still holding bytes, and a newer try ---- */
    {
        snprintf(dst, sizeof(dst), "%s/race.bin", ROOTDIR);
        snprintf(part, sizeof(part), "%s.part", dst);
        /* R1 breaks after 300 KB: kept */
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&resume=1", dst);
        upload(url, (long long)big, body, 300 * 1024, reply, sizeof(reply));
        long long n1 = fsz(part);
        /* R2 continues from n1; 100 KB arrive (under the fill, so not on disk yet) and the phone's
           Wi-Fi drops: no FIN, the worker sits in read() */
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=%lld&resume=1", dst, n1);
        bg_t j; pthread_t t;
        int peer = bg_start(&j, &t, url, (long long)big - n1);
        if (write(peer, body + n1, 100 * 1024) < 0) {}
        usleep(400 * 1000);
        long long n2 = fsz(part);
        ok(n1 == 300 * 1024 && n2 == n1, "(setup) the stale try holds its 100 KB and the page sees only n1");
        /* R3: the page continues from what stat said. The stale try is shut down first, writes what
           it held, and the newer try is told the TRUE size. */
        long long t0 = ms_now();
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=%lld&resume=1", dst, n2);
        upload(url, (long long)big - n2, body + n2, big - (size_t)n2, reply, sizeof(reply));
        long long waited = ms_now() - t0;
        char hv[64]; snprintf(hv, sizeof(hv), "\"have\":%lld", n1 + 100 * 1024);
        ok(strstr(reply, "409") && strstr(reply, "offset_mismatch") && strstr(reply, hv),
           "the newer try waits for the stale one and gets 409 offset_mismatch with the true size");
        ok(waited < 3000, "...at once: the stale socket was shut down, not waited out");
        drain_reply(peer, reply2, sizeof(reply2));
        pthread_join(t, NULL); close(peer); free(j.req);
        /* R4: the page retries from that size and finishes */
        long long n3 = fsz(part);
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=%lld&resume=1", dst, n3);
        upload(url, (long long)big - n3, body + n3, big - (size_t)n3, reply, sizeof(reply));
        ok(strstr(reply, "\"ok\":true") && same_file(dst, body, big) && fsz(part) < 0,
           "...and the retry from there finishes a file identical to the original");
        usleep(300 * 1000);
        ok(same_file(dst, body, big), "...which nothing grows afterwards");
    }

    /* ---- SUPERSEDED: a newer write of the same file wins, the older one's part is not its ---- */
    {
        snprintf(dst, sizeof(dst), "%s/super.bin", ROOTDIR);
        snprintf(part, sizeof(part), "%s.part", dst);
        snprintf(url, sizeof(url), "/api/fs/write?path=%s", dst);
        bg_t j; pthread_t t;
        int peer = bg_start(&j, &t, url, (long long)big);
        if (write(peer, body, 100 * 1024) < 0) {}
        usleep(300 * 1000);
        long long t0 = ms_now();
        upload(url, (long long)big, body2, big, reply, sizeof(reply));
        long long waited = ms_now() - t0;
        /* The first one's socket was shut down, so its answer goes nowhere; what matters is that it
           had already finished and let go of the file before the second one went ahead. */
        int let_go = (busy_now(dst) == 0);
        drain_reply(peer, reply2, sizeof(reply2));
        pthread_join(t, NULL);
        close(peer); free(j.req);
        ok(strstr(reply, "\"ok\":true") && same_file(dst, body2, big) && fsz(part) < 0 && waited < 3000,
           "a second write of one file shuts the first down and lands whole");
        ok(let_go, "...and the first one had already ended and let go");
    }

    /* ---- BUSY: an earlier writer that does not let go within the wait ---- */
    {
        snprintf(dst, sizeof(dst), "%s/busy.bin", ROOTDIR);
        snprintf(part, sizeof(part), "%s.part", dst);
        put_file(part, "1234567", 7);
        int dsv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, dsv);
        int held = fsw_enter(dst, dsv[0], 1, 1);
        long long t0 = ms_now();
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=7&resume=1", dst);
        upload(url, 3, "abc", 3, reply, sizeof(reply));
        long long waited = ms_now() - t0;
        char b1; ssize_t eof = read(dsv[1], &b1, 1);
        ok(held >= 0 && strstr(reply, "409") && strstr(reply, "\"error\":\"busy\"") &&
           strstr(reply, "\"have\":7") && strstr(reply, "detail"),
           "a file still arriving from an earlier try: 409 busy with the part's size");
        ok(waited >= FSW_WAIT_MS - 200 && waited < FSW_WAIT_MS + 2500, "...after waiting FSW_WAIT_MS for it");
        ok(eof == 0, "...having shut that earlier socket down first");
        ok(fsz(part) == 7 && !exists(dst), "...and nothing was written");
        snprintf(url, sizeof(url), "/api/fs/check?path=%s&size=10&offset=7", dst);
        check(url, reply2, sizeof(reply2));
        ok(same_status(reply, reply2) && !strcmp(json_of(reply), json_of(reply2)),
           "fs/check answers that same busy");
        fsw_leave(held);
        close(dsv[0]); close(dsv[1]);
        ok(busy_now(part) == 0, "a slot that left is free again");
        unlink(part);
    }

    /* ---- THE NEWEST REQUEST WINS, BY TICKET: an older waiter never takes the file from a newer one ---- */
    {
        snprintf(dst, sizeof(dst), "%s/order.bin", ROOTDIR);
        int rounds_ok = 0;
        for (int round = 0; round < 4; round++) {
            int hs[2], bs[2], cs[2];
            socketpair(AF_UNIX, SOCK_STREAM, 0, hs);
            socketpair(AF_UNIX, SOCK_STREAM, 0, bs);
            socketpair(AF_UNIX, SOCK_STREAM, 0, cs);
            int h = fsw_enter(dst, hs[0], 1, 1);               /* the stale try, still holding it */
            ent_t B = { dst, bs[0], 1, 1, 99 }, C = { dst, cs[0], 1, 1, 99 };
            pthread_t tb, tc;
            pthread_create(&tb, NULL, enter_bg, &B);           /* older */
            usleep((50 + 40 * round) * 1000);
            pthread_create(&tc, NULL, enter_bg, &C);           /* newer */
            usleep(250 * 1000);
            long long t0 = ms_now();
            pthread_join(tb, NULL);
            long long bwait = ms_now() - t0;
            int b_super = (B.rc == FSW_SUPERSEDED && bwait < 200);   /* answered while h still held it */
            fsw_leave(h);                                      /* the stale try writes what it held and goes */
            pthread_join(tc, NULL);
            int c_took = C.rc >= 0, c_whole = !was_shut(cs[1]), b_whole = !was_shut(bs[1]), h_shut = was_shut(hs[1]);
            if (b_super && c_took && c_whole && b_whole && h_shut) rounds_ok++;
            else printf("  round %d: older rc=%d after %lld ms, newer rc=%d, newer cut off=%d, stale shut=%d\n",
                        round, B.rc, bwait, C.rc, !c_whole, h_shut);
            fsw_leave(C.rc);
            close(hs[0]); close(hs[1]); close(bs[0]); close(bs[1]); close(cs[0]); close(cs[1]);
        }
        ok(rounds_ok == 4, "an older waiter that sees a newer ticket answers busy at once, shutting nothing down; "
                           "the newest takes the file once the stale try lets go (every round)");
        ok(busy_now(dst) == 0, "...and the table is empty after");
    }

    /* ---- ONLY A REQUEST THAT MAY CUT AN UPLOAD OFF TAKES PART ---- */
    {
        snprintf(dst, sizeof(dst), "%s/nokick.bin", ROOTDIR);
        int hs[2], bs[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, hs);
        socketpair(AF_UNIX, SOCK_STREAM, 0, bs);
        int h = fsw_enter(dst, hs[0], 1, 1);
        ent_t B = { dst, bs[0], 1, 1, 99 };
        pthread_t tb;
        pthread_create(&tb, NULL, enter_bg, &B);
        usleep(150 * 1000);
        long long t0 = ms_now();
        int r = fsw_enter(dst, -1, 0, 0);                      /* a check loaded as an <img> */
        long long took = ms_now() - t0;
        ok(r == -2 && took < 200, "a check that may not cut an upload off answers busy at once, without waiting");
        fsw_leave(h);
        pthread_join(tb, NULL);
        ok(B.rc >= 0, "...and takes no place in the order: the waiting writer still gets the file");
        fsw_leave(B.rc);
        int ks[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, ks);
        h = fsw_enter(dst, ks[0], 1, 1);
        r = fsw_enter(dst, -1, 0, 0);
        ok(h >= 0 && r == -2 && !was_shut(ks[1]), "...and it shuts nobody down");
        fsw_leave(h);
        close(hs[0]); close(hs[1]); close(bs[0]); close(bs[1]); close(ks[0]); close(ks[1]);
    }

    /* ---- OF THREE WAITERS ONLY THE NEWEST: the stale try leaves and a newer write arrives in ONE step ---- */
    {
        snprintf(dst, sizeof(dst), "%s/step.bin", ROOTDIR);
        int hs[2], bs[2], cs[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, hs); socketpair(AF_UNIX, SOCK_STREAM, 0, bs); socketpair(AF_UNIX, SOCK_STREAM, 0, cs);
        int h = fsw_enter(dst, hs[0], 1, 1);
        ent_t B = { dst, bs[0], 1, 1, 99 }, C = { dst, cs[0], 1, 1, 99 };
        pthread_t tb, tc;
        pthread_create(&tb, NULL, enter_bg, &B);
        usleep(80 * 1000);
        pthread_create(&tc, NULL, enter_bg, &C);
        pthread_join(tb, NULL);                            /* B: a newer write is waiting - it goes */
        usleep(150 * 1000);
        pthread_mutex_lock(&g_fsw_lock);
        drop_slot_locked(h);                               /* the stale try lets go ... */
        int n = fake_slot_locked(dst, -1, FSW_WAITS);      /* ... and a newer write arrives, at once */
        pthread_mutex_unlock(&g_fsw_lock);
        pthread_join(tc, NULL);
        ok(B.rc == FSW_SUPERSEDED && C.rc == FSW_SUPERSEDED,
           "of three waiters only the newest takes the file: one that finds it free AND a newer write waiting is "
           "superseded - not only while somebody holds it");
        ok(!was_shut(bs[1]) && !was_shut(cs[1]), "...and nobody shut the superseded ones down");
        fsw_leave(n);
        ok(busy_now(dst) == 0, "...and the table is empty after");
        close(hs[0]); close(hs[1]); close(bs[0]); close(bs[1]); close(cs[0]); close(cs[1]);
    }

    /* ---- A CHECK NEVER DISPLACES A WAITING WRITE: writers skip checks in the newer test ---- */
    {
        snprintf(dst, sizeof(dst), "%s/chkskip.bin", ROOTDIR);
        int hs[2], ws[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, hs); socketpair(AF_UNIX, SOCK_STREAM, 0, ws);
        int h = fsw_enter(dst, hs[0], 1, 1);               /* the stale try */
        ent_t W = { dst, ws[0], 1, 1, 99 }, K = { dst, -1, 0, 1, 99 };
        pthread_t tw, tk;
        pthread_create(&tw, NULL, enter_bg, &W);           /* a write waiting for it */
        usleep(100 * 1000);
        pthread_create(&tk, NULL, enter_bg, &K);           /* a script's check, after it */
        usleep(250 * 1000);
        int w_waiting = (W.rc == 99), k_listed = slots_in(dst, FSW_CHECKS);
        fsw_leave(h);
        pthread_join(tw, NULL); pthread_join(tk, NULL);
        ok(w_waiting && k_listed == 1,
           "a check that comes after a waiting write waits in the table as a CHECK, and the write does not count it "
           "as newer (it used to answer busy and nobody wrote the file)");
        ok(W.rc >= 0 && !was_shut(ws[1]) && (K.rc == FSW_BUSY || K.rc == -1),
           "...the write takes the file once the stale try lets go, uncut, and the check just answers");
        fsw_leave(W.rc);
        close(hs[0]); close(hs[1]); close(ws[0]); close(ws[1]);
    }

    /* ---- A CHECK CUTS OFF ONLY THE TRY IT FOUND: a write that took the file later is busy to it ---- */
    {
        snprintf(dst, sizeof(dst), "%s/chkholder.bin", ROOTDIR);
        int hs[2], ws[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, hs); socketpair(AF_UNIX, SOCK_STREAM, 0, ws);
        int h = fsw_enter(dst, hs[0], 1, 1);               /* the stale try */
        pthread_mutex_lock(&g_fsw_lock);
        int w = fake_slot_locked(dst, ws[0], FSW_WAITS);   /* an older write, waiting for it */
        pthread_mutex_unlock(&g_fsw_lock);
        ent_t K = { dst, -1, 0, 1, 99 };
        pthread_t tk;
        pthread_create(&tk, NULL, enter_bg, &K);
        usleep(200 * 1000);
        int h_shut = was_shut(hs[1]);
        pthread_mutex_lock(&g_fsw_lock);                   /* in one step: it goes, the waiting write takes the file */
        drop_slot_locked(h);
        g_fsw[w].state = FSW_HOLDS;
        pthread_mutex_unlock(&g_fsw_lock);
        long long t0 = ms_now();
        pthread_join(tk, NULL);
        long long took = ms_now() - t0;
        ok(h_shut && K.rc == FSW_BUSY && took < 400 && !was_shut(ws[1]),
           "a script's check shuts down the stale try it found - and a write that took the file after the check "
           "arrived is busy to it, never cut off");
        fsw_leave(w);
        close(hs[0]); close(hs[1]); close(ws[0]); close(ws[1]);
    }

    /* ---- A CHECK YIELDS TO A NEWER WRITE ---- */
    {
        snprintf(dst, sizeof(dst), "%s/chkyield.bin", ROOTDIR);
        int hs[2], ws[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, hs); socketpair(AF_UNIX, SOCK_STREAM, 0, ws);
        int h = fsw_enter(dst, hs[0], 1, 1);
        ent_t K = { dst, -1, 0, 1, 99 }, W = { dst, ws[0], 1, 1, 99 };
        pthread_t tk, tw;
        pthread_create(&tk, NULL, enter_bg, &K);
        usleep(100 * 1000);
        long long t0 = ms_now();
        pthread_create(&tw, NULL, enter_bg, &W);
        pthread_join(tk, NULL);
        long long took = ms_now() - t0;
        ok(K.rc == FSW_SUPERSEDED && took < 300,
           "an older check yields to a newer write at once (superseded), while the stale try still holds the file");
        fsw_leave(h);
        pthread_join(tw, NULL);
        ok(W.rc >= 0 && !was_shut(ws[1]), "...and the write then takes the file, uncut");
        fsw_leave(W.rc);
        close(hs[0]); close(hs[1]); close(ws[0]); close(ws[1]);
    }

    /* ---- A WRITE A NEWER SEND TOOK OVER IS TOLD SO ---- */
    {
        snprintf(dst, sizeof(dst), "%s/supans.bin", ROOTDIR);
        int hs[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, hs);
        int h = fsw_enter(dst, hs[0], 1, 1);               /* a try that never lets go */
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&resume=1", dst);
        bg_t j; pthread_t t;
        int peer = bg_start(&j, &t, url, 5);
        usleep(200 * 1000);                                /* it waits behind that try */
        pthread_mutex_lock(&g_fsw_lock);
        int n = fake_slot_locked(dst, -1, FSW_WAITS);      /* a newer send of the same file */
        pthread_mutex_unlock(&g_fsw_lock);
        drain_reply(peer, reply, sizeof(reply));
        pthread_join(t, NULL); close(peer); free(j.req);
        ok(strstr(reply, "409 ") && strstr(reply, "\"error\":\"busy\"") && strstr(reply, "\"superseded\":true") &&
           strstr(reply, "A newer send of this same file has taken over. Let that one finish, or send it again.") &&
           !strstr(reply, "still arriving"),
           "a write a newer send took over answers 409 busy, superseded, with that sentence - not 'still arriving'");
        fsw_leave(n); fsw_leave(h);
        close(hs[0]); close(hs[1]);
    }

    /* ---- A WRITE WITHOUT THE MARK SHUTS NOTHING DOWN: it waits for the earlier try, then writes ---- */
    {
        snprintf(dst, sizeof(dst), "%s/nomark.bin", ROOTDIR);
        snprintf(part, sizeof(part), "%s.part", dst);
        int hs[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, hs);
        int h = fsw_enter(dst, hs[0], 1, 1);               /* an earlier try, still writing it */
        lv_t L = { h, 400 };
        pthread_t tl; pthread_create(&tl, NULL, leave_after, &L);
        snprintf(url, sizeof(url), "/api/fs/write?path=%s", dst);
        long long t0 = ms_now();
        g_write_kick = 0;
        upload(url, 5, "HELLO", 5, reply, sizeof(reply));
        g_write_kick = 1;
        long long waited = ms_now() - t0;
        pthread_join(tl, NULL);
        ok(strstr(reply, "\"ok\":true") && same_file(dst, "HELLO", 5) && waited >= 350 && waited < FSW_WAIT_MS,
           "a write without the page's mark waits for the earlier try to finish on its own, then writes the file");
        ok(!was_shut(hs[1]), "...and never shut that earlier try down");
        close(hs[0]); close(hs[1]);
        socketpair(AF_UNIX, SOCK_STREAM, 0, hs);
        put_file(part, "1234567", 7);
        h = fsw_enter(dst, hs[0], 1, 1);                   /* one that never lets go */
        snprintf(url, sizeof(url), "/api/fs/write?path=%s&offset=7&resume=1", dst);
        t0 = ms_now();
        g_write_kick = 0;
        upload(url, 3, "abc", 3, reply, sizeof(reply));
        g_write_kick = 1;
        waited = ms_now() - t0;
        ok(strstr(reply, "409 ") && strstr(reply, "\"error\":\"busy\"") && strstr(reply, "\"have\":7") &&
           waited >= FSW_WAIT_MS - 200 && waited < FSW_WAIT_MS + 2500,
           "...and is busy, with the part's size, after FSW_WAIT_MS when that try is still there");
        ok(!was_shut(hs[1]) && fsz(part) == 7, "...still shutting nothing down, and writing nothing");
        fsw_leave(h);
        close(hs[0]); close(hs[1]);
        unlink(part); unlink(dst);
    }

    /* ---- W1: AN UNMARKED WRITE IS STILL SUPERSEDED by a newer one (the order is `ordered`, not `may_kick`) ---- */
    {
        snprintf(dst, sizeof(dst), "%s/w1.bin", ROOTDIR);
        int hs[2], us[2], ms[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, hs); socketpair(AF_UNIX, SOCK_STREAM, 0, us);
        socketpair(AF_UNIX, SOCK_STREAM, 0, ms);
        int h = fsw_enter(dst, hs[0], 1, 1);               /* a stale try, still holding it */
        ent_t U = { dst, us[0], 1, 0, 99 };                /* an UNMARKED write waiting (claim=1, kick=0) */
        ent_t M = { dst, ms[0], 1, 1, 99 };                /* a newer MARKED write */
        pthread_t tu, tm;
        pthread_create(&tu, NULL, enter_bg, &U);
        usleep(90 * 1000);
        pthread_create(&tm, NULL, enter_bg, &M);           /* its ticket is newer than U's */
        usleep(300 * 1000);
        pthread_join(tu, NULL);
        int u_super = (U.rc == FSW_SUPERSEDED), u_whole = !was_shut(us[1]);
        fsw_leave(h);                                      /* the stale try lets go */
        pthread_join(tm, NULL);
        int m_took = M.rc >= 0;
        ok(u_super && u_whole && m_took,
           "W1: an unmarked write behind a stale try is superseded by a newer marked write - it is in the "
           "order (claim), not only when it carries the mark - and the marked one takes the file");
        fsw_leave(M.rc);
        close(hs[0]); close(hs[1]); close(us[0]); close(us[1]); close(ms[0]); close(ms[1]);
        ok(busy_now(dst) == 0, "...and the table is empty after");
    }

    /* ---- W2: AN UNMARKED WRITE STILL SUPERSEDES an older marked waiter (`ordered` covers it) ---- */
    {
        snprintf(dst, sizeof(dst), "%s/w2.bin", ROOTDIR);
        int hs[2], ks[2], us[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, hs); socketpair(AF_UNIX, SOCK_STREAM, 0, ks);
        socketpair(AF_UNIX, SOCK_STREAM, 0, us);
        int h = fsw_enter(dst, hs[0], 1, 1);               /* a stale try, still holding it */
        ent_t K = { dst, ks[0], 1, 1, 99 };                /* a MARKED write waiting (older) */
        ent_t U = { dst, us[0], 1, 0, 99 };                /* a newer UNMARKED write */
        pthread_t tk, tu;
        pthread_create(&tk, NULL, enter_bg, &K);
        usleep(90 * 1000);
        pthread_create(&tu, NULL, enter_bg, &U);           /* newer ticket, no mark */
        usleep(300 * 1000);
        pthread_join(tk, NULL);
        int k_super = (K.rc == FSW_SUPERSEDED);
        fsw_leave(h);
        pthread_join(tu, NULL);
        int u_took = U.rc >= 0;
        ok(k_super && u_took,
           "W2: a newer UNMARKED write still takes the file over from an older marked waiter - the older one "
           "is superseded, the unmarked one takes it once the stale try lets go");
        fsw_leave(U.rc);
        close(hs[0]); close(hs[1]); close(ks[0]); close(ks[1]); close(us[0]); close(us[1]);
        ok(busy_now(dst) == 0, "...and the table is empty after");
    }

    /* ---- A CHECK A NEWER WRITE TOOK OVER IS TOLD SO, END TO END ---- */
    {
        snprintf(dst, sizeof(dst), "%s/supchk.bin", ROOTDIR);
        int hs[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, hs);
        int h = fsw_enter(dst, hs[0], 1, 1);               /* a try that never lets go */
        nw_t N = { dst, 250, -1 };
        pthread_t tn; pthread_create(&tn, NULL, newer_write_after, &N);
        snprintf(url, sizeof(url), "/api/fs/check?path=%s&size=5", dst);
        check(url, reply, sizeof(reply));                  /* the page's check: it waits behind that try */
        pthread_join(tn, NULL);
        ok(N.slot >= 0 && strstr(reply, "409 ") && strstr(reply, "\"error\":\"busy\"") &&
           strstr(reply, "\"superseded\":true") &&
           strstr(reply, "A newer send of this same file has taken over. Let that one finish, or send it again.") &&
           !strstr(reply, "\"have\"") && !strstr(reply, "\"ok\":true"),
           "a check a newer write took over while it waited answers 409 busy, superseded, with that sentence - "
           "and no have, through fs_recv_write itself");
        fsw_leave(N.slot); fsw_leave(h);
        close(hs[0]); close(hs[1]);
    }

    /* ---- /api/fs/check cuts a stale try off only when the page's script asked (X-PMS-Request) ---- */
    {
        char wurl[900];
        snprintf(dst, sizeof(dst), "%s/kick.bin", ROOTDIR);
        snprintf(part, sizeof(part), "%s.part", dst);
        snprintf(wurl, sizeof(wurl), "/api/fs/write?path=%s&resume=1", dst);
        snprintf(url, sizeof(url), "/api/fs/check?path=%s&size=%zu", dst, big);
        bg_t j; pthread_t t;
        int peer = bg_start(&j, &t, wurl, (long long)big);
        if (write(peer, body, 100 * 1024) < 0) {}
        usleep(400 * 1000);
        long long t0 = ms_now();
        g_check_kick = 0;
        check(url, reply, sizeof(reply));
        g_check_kick = 1;
        long long waited = ms_now() - t0;
        ok(strstr(reply, "409") && strstr(reply, "\"error\":\"busy\"") && waited < 600,
           "a check a page loaded as an image answers busy at once while the file is arriving");
        { size_t off = 100 * 1024; while (off < big) { ssize_t w = write(peer, body + off, big - off); if (w <= 0) break; off += (size_t)w; } }
        drain_reply(peer, reply2, sizeof(reply2));
        pthread_join(t, NULL); close(peer); free(j.req);
        ok(strstr(reply2, "\"ok\":true") && same_file(dst, body, big),
           "...and the upload it must not touch finishes whole");
        unlink(dst);
        peer = bg_start(&j, &t, wurl, (long long)big);
        if (write(peer, body, 100 * 1024) < 0) {}
        usleep(400 * 1000);
        check(url, reply, sizeof(reply));
        drain_reply(peer, reply2, sizeof(reply2));
        pthread_join(t, NULL); close(peer); free(j.req);
        char hv[64]; snprintf(hv, sizeof(hv), "\"have\":%d", 100 * 1024);
        ok(strstr(reply, "200 OK") && strstr(reply, "\"ok\":true") && strstr(reply, hv),
           "a check from the page shuts the stale try down and reports the part's TRUE size");
        unlink(part);
    }

    /* ---- /api/fs/check: exactly what fs/write refuses, and nothing created ---- */
    {
        /* exact = 0: the free space of a live disk can move between the two calls, so for no_space
           the status, the error and the need are compared, not the "free" figure. */
        struct { const char *path; long long size; const char *off; const char *what; int exact; } C[] = {
            { "/system_data/priv/x.db", 10, "", "403 path_not_allowed", 1 },
            { "/mnt/usb97/homebrew/x.ffpfsc", 10, "", "409 drive_not_mounted", 1 },
            { ROOTDIR "/ck/a.bin", 1000, "&offset=100", "409 offset_mismatch", 1 },
            { ROOTDIR "/ck/b.bin", 1LL << 49, "", "507 no_space", 0 },
            { ROOTDIR "/ck/c.bin", 10, "&offset=x1", "400 bad_offset", 1 },
            { ROOTDIR "/ck/d.bin", 1LL << 51, "", "413 too_large", 1 },
            { NULL, 0, NULL, NULL, 0 } };
        for (int i = 0; C[i].path; i++) {
            long long off = 0;
            if (!strncmp(C[i].off, "&offset=", 8)) off = atoll(C[i].off + 8);
            long long body_len = C[i].size - off;
            snprintf(url, sizeof(url), "/api/fs/write?path=%s%s", C[i].path, C[i].off);
            upload(url, body_len, body, 0, reply, sizeof(reply));
            snprintf(url, sizeof(url), "/api/fs/check?path=%s&size=%lld%s", C[i].path, C[i].size, C[i].off);
            check(url, reply2, sizeof(reply2));
            char what[160], needs[80];
            snprintf(what, sizeof(what), "fs/check refuses with fs/write's own status and JSON: %s", C[i].what);
            snprintf(needs, sizeof(needs), "\"need\":%lld,", fs_write_need(body_len));
            int same = C[i].exact ? !strcmp(json_of(reply), json_of(reply2))
                                  : (strstr(reply, needs) && strstr(reply2, needs));
            ok(!strstr(reply, "\"ok\":true") && same_status(reply, reply2) && same &&
               strstr(reply2, C[i].what + 4), what);
        }
        snprintf(p, sizeof(p), "%s/ck", ROOTDIR);
        ok(!exists(p), "...and neither one created anything");
        check("/api/fs/check?path=" ROOTDIR "/ck/e.bin", reply, sizeof(reply));
        check("/api/fs/check?path=" ROOTDIR "/ck/e.bin&size=ten", reply2, sizeof(reply2));
        ok(strstr(reply, "400 ") && strstr(reply, "bad_size") && strstr(reply2, "bad_size"),
           "a check without a usable size is a 400 bad_size");
        snprintf(url, sizeof(url), "/api/fs/check?path=%s/ck/new/dir/f.bin&size=10", ROOTDIR);
        check(url, reply, sizeof(reply));
        char need[80]; snprintf(need, sizeof(need), "\"need\":%lld", 10 + (16LL << 20));
        ok(strstr(reply, "200 OK") && strstr(reply, "\"ok\":true") && strstr(reply, need) &&
           strstr(reply, "\"have\":-1") && strstr(reply, "\"free\":") && !exists(p),
           "a check that passes: 200 with free/need/have, and no folder made");
        mkdir(p, 0777);
        snprintf(part, sizeof(part), "%s/ck/g.bin.part", ROOTDIR);
        put_file(part, "1234567", 7);
        snprintf(url, sizeof(url), "/api/fs/check?path=%s/ck/g.bin&size=1007&offset=7", ROOTDIR);
        check(url, reply, sizeof(reply));
        snprintf(need, sizeof(need), "\"need\":%lld,", 1000 + (16LL << 20));
        ok(strstr(reply, "\"ok\":true") && strstr(reply, "\"have\":7") && strstr(reply, need) && fsz(part) == 7,
           "...with an offset: have = the part, need = room for what is left of the file");
        snprintf(url, sizeof(url), "/api/fs/check?path=%s/ck/g.bin&size=5&offset=7", ROOTDIR);
        check(url, reply, sizeof(reply));
        ok(strstr(reply, "bad_offset") != NULL, "an offset past the end of the file is a bad_offset");
    }

    /* ---- A REFUSAL THE BROWSER CAN READ: the body is drained, not reset ---- */
    {
        size_t blen = 4u << 20;
        char *blob = calloc(1, blen);
        int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        const char *u = "/api/fs/write?path=/mnt/usb97/homebrew/x.ffpfsc";
        char h[300];
        int hl = snprintf(h, sizeof(h), "POST %s HTTP/1.1\r\nHost: x\r\nContent-Length: %zu\r\n\r\n", u, blen);
        pid_t pid = fork();
        if (pid == 0) {
            close(sv[0]);
            size_t off = 0;
            while (off < blen) { ssize_t w = write(sv[1], blob + off, blen - off > 65536 ? 65536 : blen - off); if (w <= 0) break; off += (size_t)w; }
            char r[2048]; size_t got = 0; ssize_t n;
            while (got < sizeof(r) - 1 && (n = read(sv[1], r + got, sizeof(r) - 1 - got)) > 0) got += (size_t)n;
            char line[64]; int ln = snprintf(line, sizeof(line), "%zu\n", off);
            int f = open(ROOTDIR "/.reply", O_WRONLY | O_CREAT | O_TRUNC, 0666);
            if (f >= 0) { if (write(f, line, (size_t)ln) < 0 || write(f, r, got) < 0) {} close(f); }
            _exit(0);
        }
        close(sv[1]);
        int took = fs_write_serve(sv[0], u, h, hl, hl, 0, 1);   /* the real worker, as the loop does */
        waitpid(pid, NULL, 0);
        FILE *f = fopen(ROOTDIR "/.reply", "rb");
        size_t r = f ? fread(reply, 1, sizeof(reply) - 1, f) : 0; reply[r] = 0; if (f) fclose(f);
        ok(took == 0 && (size_t)atoll(reply) == blen && strstr(reply, "drive_not_mounted"),
           "an early refusal: the browser finishes sending its body and then reads the JSON");
        free(blob);
        for (int k = 0; k < 50 && uploads_in_flight(); k++) usleep(20000);
        ok(uploads_in_flight() == 0, "...and the worker counted itself out");
    }

    /* ---- the drain is bounded: FS_DRAIN_MS for a client gone silent, FS_DRAIN_BYTES for a long body ---- */
    {
        int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        const char *h = "POST /api/fs/write?path=/x HTTP/1.1\r\nContent-Length: 104857600\r\n\r\n";
        pid_t pid = fork();
        if (pid == 0) { close(sv[0]); sleep(5); _exit(0); }   /* says nothing, hangs up after 5 s */
        close(sv[1]);
        long long t0 = ms_now();
        fs_drain_body(sv[0], h, (int)strlen(h), 0);
        long long took = ms_now() - t0;
        close(sv[0]);
        kill(pid, SIGKILL); waitpid(pid, NULL, 0);
        ok(took >= FS_DRAIN_MS - 150 && took < FS_DRAIN_MS + 1200,
           "a client that goes silent is drained for FS_DRAIN_MS, not until it gives up");

        size_t total = 20u << 20;
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        char hh[200];
        int hl = snprintf(hh, sizeof(hh), "POST /x HTTP/1.1\r\nContent-Length: %zu\r\n\r\n", total);
        pid = fork();
        if (pid == 0) {
            close(sv[0]);
            static char zero[65536];
            size_t off = 0;
            while (off < total) {
                ssize_t w = write(sv[1], zero, total - off > sizeof(zero) ? sizeof(zero) : total - off);
                if (w <= 0) break;
                off += (size_t)w;
            }
            char line[64]; int ln = snprintf(line, sizeof(line), "%zu\n", off);
            int f = open(ROOTDIR "/.drained", O_WRONLY | O_CREAT | O_TRUNC, 0666);
            if (f >= 0) { if (write(f, line, (size_t)ln) < 0) {} close(f); }
            _exit(0);
        }
        close(sv[1]);
        fs_drain_body(sv[0], hh, hl, 0);
        close(sv[0]);                   /* the sender's next write fails: it got as far as the drain read */
        waitpid(pid, NULL, 0);
        FILE *f = fopen(ROOTDIR "/.drained", "rb");
        char lb[64] = {0}; if (f) { if (fread(lb, 1, sizeof(lb) - 1, f)) {} fclose(f); }
        long long sent = atoll(lb);
        ok(sent >= FS_DRAIN_BYTES && sent < (long long)total,
           "a long body is drained to FS_DRAIN_BYTES and no further");
    }

    /* ---- the leftover sweep ---- */
    {
        char up[700], inc[720], led[720], el[720];
        snprintf(up, sizeof(up), "%s/shop/uploads", ROOTDIR);
        snprintf(inc, sizeof(inc), "%s/.incoming", up);
        snprintf(led, sizeof(led), "%s/.parts", up);
        snprintf(el, sizeof(el), "%s/else", ROOTDIR);
        mkdir(up, 0777); mkdir(inc, 0777); mkdir(el, 0777);
        snprintf(p, sizeof(p), "%s/sub", inc); mkdir(p, 0777);
        struct { const char *rel; int old; int gone; } F[] = {
            { "/shop/uploads/old.bin.part", 1, 1 },
            { "/shop/uploads/new.bin.part", 0, 0 },
            { "/shop/uploads/old.txt", 1, 0 },
            { "/shop/uploads/.incoming/old.zip", 1, 1 },
            { "/shop/uploads/.incoming/new.zip", 0, 0 },
            { "/shop/uploads/.incoming/sub/old.elf", 1, 1 },
            { "/shop/uploads/busy.bin.part", 1, 0 },
            { "/else/old.pkg.part", 1, 1 },
            { "/else/keep.pkg.part", 0, 0 },
            { "/else/old.bin", 1, 0 },
            { NULL, 0, 0 } };
        for (int i = 0; F[i].rel; i++) {
            snprintf(p, sizeof(p), "%s%s", ROOTDIR, F[i].rel);
            put_file(p, "x", 1);
            if (F[i].old) age(p, 25 * 3600);
        }
        unlink(led);
        snprintf(p, sizeof(p), "%s/else/old.pkg.part", ROOTDIR); parts_note(led, p); parts_note(led, p);
        snprintf(p, sizeof(p), "%s/else/keep.pkg.part", ROOTDIR); parts_note(led, p);
        snprintf(p, sizeof(p), "%s/else/old.bin", ROOTDIR); parts_note(led, p);
        snprintf(p, sizeof(p), "%s/else/gone.pkg.part", ROOTDIR); parts_note(led, p);
        {
            FILE *f = fopen(led, "rb"); char lb[4096] = {0}; if (f) { if (fread(lb, 1, sizeof(lb) - 1, f)) {} fclose(f); }
            int lines = 0; for (char *c = lb; *c; c++) if (*c == '\n') lines++;
            ok(lines == 4, "the ledger notes a path once, however often it is told");
        }
        /* A .part on a drive that is not plugged in while the sweep runs (the boot sweep can run
           before a USB stick or the extended drive is mounted). */
        parts_note(led, "/mnt/usb97/homebrew/big.pkg.part");
        snprintf(p, sizeof(p), "%s/shop/uploads/busy.bin", ROOTDIR);
        int held = fsw_enter(p, -1, 1, 1);
        int gone = uploads_sweep_in(up, led, (long long)time(NULL));
        fsw_leave(held);
        int right = 1;
        for (int i = 0; F[i].rel; i++) {
            snprintf(p, sizeof(p), "%s%s", ROOTDIR, F[i].rel);
            if (exists(p) == F[i].gone) { right = 0; printf("  sweep got %s wrong\n", F[i].rel); }
        }
        ok(right && gone == 4,
           "the sweep removes day-old .part files and .incoming uploads - not fresh ones, not other files, not one in flight");
        FILE *f = fopen(led, "rb"); char lb[4096] = {0}; if (f) { if (fread(lb, 1, sizeof(lb) - 1, f)) {} fclose(f); }
        ok(strstr(lb, "keep.pkg.part") && !strstr(lb, "old.pkg.part") && !strstr(lb, "gone.pkg.part") &&
           !strstr(lb, "old.bin\n"), "...and the ledger keeps only the .part files still there");
        ok(strstr(lb, "/mnt/usb97/homebrew/big.pkg.part\n") != NULL,
           "...and every line whose drive is not mounted, until that drive is back and can be looked at");
    }

    /* ---- THE LEDGER: a time on every line, an absent drive's line ages out, a full list makes room ---- */
    {
        static char lb[400000];
        char up[700], led[720], want[1200], present[800];
        snprintf(up, sizeof(up), "%s/shop/uploads", ROOTDIR);
        snprintf(led, sizeof(led), "%s/.parts", up);
        unlink(led);
        long long now = (long long)time(NULL);
        parts_note(led, "/mnt/usb97/a/noted.pkg.part");
        read_text(led, lb, sizeof(lb));
        long long st = atoll(lb);
        const char *tab = strchr(lb, '\t');
        ok(st >= now - 5 && st <= now + 5 && tab && !strcmp(tab, "\t/mnt/usb97/a/noted.pkg.part\n"),
           "a noted line carries the time it was noted: <seconds>\\t<path>");
        parts_note(led, "/mnt/usb97/a/noted.pkg.part");
        ok(count_lines(led) == 1, "...and a path already listed is not noted twice");
        snprintf(present, sizeof(present), "%s/else/seen.pkg.part", ROOTDIR);
        put_file(present, "x", 1);
        FILE *f = fopen(led, "wb");
        fprintf(f, "%lld\t/mnt/usb97/a/old.pkg.part\n", now - 31LL * 86400);
        fprintf(f, "%lld\t/mnt/usb97/a/young.pkg.part\n", now - 29LL * 86400);
        fprintf(f, "/mnt/usb97/a/unstamped.pkg.part\n");
        fprintf(f, "%lld\t%s\n", now - 40LL * 86400, present);
        fclose(f);
        uploads_sweep_in(up, led, now);
        read_text(led, lb, sizeof(lb));
        ok(!strstr(lb, "old.pkg.part"), "a line whose drive has been away for 30 days goes");
        snprintf(want, sizeof(want), "%lld\t/mnt/usb97/a/young.pkg.part\n", now - 29LL * 86400);
        ok(strstr(lb, want) != NULL, "...one away for 29 stays, its time unchanged");
        snprintf(want, sizeof(want), "%lld\t/mnt/usb97/a/unstamped.pkg.part\n", now);
        ok(strstr(lb, want) != NULL, "...a line written without a time is kept and given one: its 30 days start now");
        snprintf(want, sizeof(want), "%lld\t%s\n", now, present);
        ok(strstr(lb, want) != NULL,
           "...and a line whose part the sweep can see has its time moved on - the 30 days count from the last "
           "time its drive was there");
        unlink(present);
        uploads_sweep_in(up, led, now + 31LL * 86400);
        ok(!exists(led) || count_lines(led) == 0, "...a month later, with that drive still away, its lines are gone too");

        /* A FULL LIST MAKES ROOM: its oldest line whose part is not there to see. */
        f = fopen(led, "wb");
        for (int i = 0; i < UPLOAD_LEDGER_MAX; i++)
            fprintf(f, "%lld\t/mnt/usb97/full/p%03d.part\n", i == 100 ? now - 99999 : now - 1000 + i, i);
        fclose(f);
        parts_note(led, "/mnt/usb97/full/new.part");
        read_text(led, lb, sizeof(lb));
        ok(count_lines(led) == UPLOAD_LEDGER_MAX && strstr(lb, "\t/mnt/usb97/full/new.part\n") &&
           !strstr(lb, "/p100.part") && strstr(lb, "/p000.part\n") && strstr(lb, "/p099.part\n") &&
           strstr(lb, "/p101.part\n") && strstr(lb, "/p255.part\n"),
           "a full list drops its OLDEST line for a drive that is not there and notes the new one, instead of refusing it");
        snprintf(p, sizeof(p), "%s/full", ROOTDIR); mkdir(p, 0777);
        f = fopen(led, "wb");
        for (int i = 0; i < UPLOAD_LEDGER_MAX - 1; i++) {
            snprintf(p, sizeof(p), "%s/full/q%03d.part", ROOTDIR, i);
            put_file(p, "x", 1);
            fprintf(f, "%lld\t%s\n", now - 50000 + i, p);
        }
        fprintf(f, "%lld\t/mnt/usb97/full/away.part\n", now - 10);   /* the newest line, but its part is not there */
        fclose(f);
        snprintf(p, sizeof(p), "%s/full/qnew.part", ROOTDIR);
        put_file(p, "x", 1);
        parts_note(led, p);
        read_text(led, lb, sizeof(lb));
        ok(count_lines(led) == UPLOAD_LEDGER_MAX && !strstr(lb, "away.part") && strstr(lb, "/full/qnew.part\n") &&
           strstr(lb, "/full/q000.part\n"),
           "...a line whose part IS there is never the one dropped, however old");
        snprintf(p, sizeof(p), "%s/full/qlast.part", ROOTDIR);
        put_file(p, "x", 1);
        parts_note(led, p);
        read_text(led, lb, sizeof(lb));
        ok(count_lines(led) == UPLOAD_LEDGER_MAX && !strstr(lb, "qlast.part"),
           "...and a list whose parts are all there is left as it is (a part not noted is a part kept)");
        unlink(led);
    }

    /* ---- the sweep's busy test and its rename are ONE step under the table's lock; the space is freed after ---- */
    {
        char tp[800], td[800], tomb[1200];
        snprintf(td, sizeof(td), "%s/toctou.bin", ROOTDIR);
        snprintf(tp, sizeof(tp), "%s.part", td);
        put_file(tp, "x", 1);
        int h = fsw_enter(td, -1, 1, 1);
        ok(fsw_retire_if_idle(tp, tomb, sizeof(tomb)) == 0 && exists(tp), "a .part whose file is being written is not moved aside");
        fsw_leave(h);
        pthread_mutex_lock(&g_fsw_lock);
        ret_t u = { tp, 99, {0} };
        pthread_t t;
        pthread_create(&t, NULL, retire_bg, &u);
        usleep(200 * 1000);
        int waited = exists(tp);                   /* the sweep waits for the lock */
        int s = -1;                                /* a resume claims the file meanwhile, as fsw_enter does */
        for (int i = 0; i < FSW_SLOTS && s < 0; i++)
            if (!g_fsw[i].state) {
                s = i;
                snprintf(g_fsw[i].path, sizeof(g_fsw[i].path), "%s", td);
                g_fsw[i].fd = -1; g_fsw[i].gen = ++g_fsw_gen; g_fsw[i].state = FSW_HOLDS;
            }
        pthread_mutex_unlock(&g_fsw_lock);
        pthread_join(t, NULL);
        ok(waited && u.rc == 0 && exists(tp), "a claim made while the sweep waited keeps its .part");
        fsw_leave(s);
        g_tomb_unlinks = g_tomb_unlinks_locked = 0;
        int moved = fsw_retire_if_idle(tp, tomb, sizeof(tomb));
        ok(moved == 1 && !exists(tp) && exists(tomb) && strstr(tomb, "/.pms-gone-") && g_tomb_unlinks == 0,
           "an idle .part is moved aside under the table's lock - only renamed there, never unlinked");
        ok(tomb_free(NULL, tomb, tp, 1) == 1 && !exists(tomb) && g_tomb_unlinks == 1 && g_tomb_unlinks_locked == 0,
           "...and its space freed by tomb_free with no lock held, leaving no tombstone");
        ok(tombs_in(ROOTDIR) == 0, "...none at all in its folder");
        pthread_mutex_lock(&g_fsw_lock);
        int wt = fake_slot_locked(td, -1, FSW_WAITS);
        pthread_mutex_unlock(&g_fsw_lock);
        put_file(tp, "x", 1);
        ok(fsw_retire_if_idle(tp, tomb, sizeof(tomb)) == 0 && exists(tp), "a .part a write is WAITING for is not moved aside either");
        pthread_mutex_lock(&g_fsw_lock);
        drop_slot_locked(wt);
        wt = fake_slot_locked(td, -1, FSW_CHECKS);
        pthread_mutex_unlock(&g_fsw_lock);
        ok(fsw_retire_if_idle(tp, tomb, sizeof(tomb)) == 0 && exists(tp), "...nor one a check is measuring");
        fsw_leave(wt);
        unlink(tp);
    }

    /* ---- THE LEDGER PASS FREES SPACE WITH NO LOCK HELD; A TOMBSTONE THAT WOULD NOT GO IS FOUND AGAIN ---- */
    {
        static char lb[8192];
        char up[700], led[720], od[720], op[800], tomb[1200], want[1300], opl[900];
        snprintf(up, sizeof(up), "%s/shop/uploads", ROOTDIR);
        snprintf(led, sizeof(led), "%s/.parts", up);
        snprintf(od, sizeof(od), "%s/away", ROOTDIR);
        mkdir(od, 0777);
        snprintf(op, sizeof(op), "%s/big.pkg.part", od);
        unlink(led);
        uploads_sweep_in(up, led, (long long)time(NULL));          /* what the tests above left behind */
        put_file(op, "x", 1); age(op, 25 * 3600);
        parts_note(led, op);
        g_tomb_unlinks = g_tomb_unlinks_locked = 0;
        int gone = uploads_sweep_in(up, led, (long long)time(NULL));
        ok(gone == 1 && !exists(op) && tombs_in(od) == 0 && g_tomb_unlinks == 1 && g_tomb_unlinks_locked == 0,
           "a listed .part outside Send's folder is freed only AFTER the sweep lets go of the ledger's lock (and the table's)");
        put_file(op, "x", 1); age(op, 25 * 3600);
        parts_note(led, op);
        g_tomb_fail = 1;
        gone = uploads_sweep_in(up, led, (long long)time(NULL));
        g_tomb_fail = 0;
        find_tomb(od, tomb, sizeof(tomb));
        read_text(led, lb, sizeof(lb));
        snprintf(want, sizeof(want), "\t%s\n", tomb);
        snprintf(opl, sizeof(opl), "\t%s\n", op);
        ok(gone == 0 && !exists(op) && tomb[0] && exists(tomb) && strstr(lb, want) && !strstr(lb, opl),
           "a tombstone that could not be removed is noted in the ledger, in place of the part's own line");
        gone = uploads_sweep_in(up, led, (long long)time(NULL));
        read_text(led, lb, sizeof(lb));
        ok(gone == 1 && tombs_in(od) == 0 && !strstr(lb, ".pms-gone-"),
           "...so the next sweep finds it (it keeps the part's age), frees it, and drops its line");
        unlink(led);
    }

    /* ---- THE DEFERRED LIST GROWS PAST 16: a sweep of far more stale parts than its first block holds ---- */
    {
        char up[700], led[720], md[720];
        snprintf(up, sizeof(up), "%s/shop/uploads", ROOTDIR);
        snprintf(led, sizeof(led), "%s/.parts", up);
        snprintf(md, sizeof(md), "%s/manytomb", ROOTDIR);
        mkdir(md, 0777);
        unlink(led);
        uploads_sweep_in(up, led, (long long)time(NULL));          /* clear Send's own folder first */
        const int N = 40;                                          /* > the list's first 16-entry block */
        for (int i = 0; i < N; i++) {
            snprintf(p, sizeof(p), "%s/p%03d.pkg.part", md, i);
            put_file(p, "x", 1);
            age(p, 25 * 3600);
            parts_note(led, p);
        }
        g_tomb_unlinks = g_tomb_unlinks_locked = 0;
        int gone = uploads_sweep_in(up, led, (long long)time(NULL));
        ok(gone == N && g_tomb_unlinks == N && g_tomb_unlinks_locked == 0 && tombs_in(md) == 0,
           "the deferred list grows past its first 16-entry block: every one of 40 stale ledger-listed parts "
           "outside Send's folder is freed, with neither lock held");
        ok(!exists(led) || count_lines(led) == 0, "...and the ledger is emptied");
        rmdir(md);
        unlink(led);
    }

    /* ---- THE LEDGER IS REPLACED, NEVER CLEARED FIRST ---- */
    {
        static char lb[400000];
        char up[700], led[720], ltmp[740], kp[800], want[900];
        snprintf(up, sizeof(up), "%s/shop/uploads", ROOTDIR);
        snprintf(led, sizeof(led), "%s/.parts", up);
        snprintf(ltmp, sizeof(ltmp), "%s.new", led);
        snprintf(kp, sizeof(kp), "%s/else/kept.pkg.part", ROOTDIR);
        put_file(kp, "x", 1);
        long long now = (long long)time(NULL);
        for (int round = 0; round < 2; round++) {
            FILE *f = fopen(led, "wb");
            fprintf(f, "%lld\t%s\n", now - 100, kp);
            fprintf(f, "%lld\t%s/else/went.pkg.part\n", now - 100, ROOTDIR);
            fclose(f);
            g_rename_calls = 0; g_ledger_there_at_first = 0; g_rename_fail_first = round;
            uploads_sweep_in(up, led, now);
            g_rename_fail_first = 0;
            read_text(led, lb, sizeof(lb));
            snprintf(want, sizeof(want), "%lld\t%s\n", now, kp);
            ok(!strcmp(lb, want) && !exists(ltmp) && g_rename_calls == 1 && g_ledger_there_at_first,
               round ? "...and where the platform will not replace a file, the old list is cleared and the rename tried again"
                     : "a rewritten ledger replaces the old one while the old one is still there - never unlinked first");
        }
        FILE *f = fopen(led, "wb");
        for (int i = 0; i < UPLOAD_LEDGER_MAX; i++) fprintf(f, "%lld\t/mnt/usb97/order/p%03d.part\n", now - 1000 + i, i);
        fclose(f);
        g_rename_calls = 0; g_ledger_there_at_first = 0;
        parts_note(led, "/mnt/usb97/order/new.part");
        read_text(led, lb, sizeof(lb));
        ok(g_rename_calls == 1 && g_ledger_there_at_first && count_lines(led) == UPLOAD_LEDGER_MAX &&
           strstr(lb, "/order/new.part\n") && !exists(ltmp), "...and so does a full list making room");
        unlink(led); unlink(kp);
    }

    /* ---- the header deadline holds for EVERY read ---- */
    {
        int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        struct timeval tv = { REQ_READ_TIMEOUT_S, 0 };
        setsockopt(sv[0], SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
        pthread_t t; pthread_create(&t, NULL, trickle, &sv[1]);
        char hb[8192];
        long long t0 = ms_now();
        int n = read_request_head(sv[0], hb, (int)sizeof(hb));
        long long took = ms_now() - t0;
        struct timeval back = {0, 0}; socklen_t bl = sizeof(back);
        getsockopt(sv[0], SOL_SOCKET, SO_RCVTIMEO, &back, &bl);
        ok(n > 0 && took >= REQ_HEAD_DEADLINE_MS - 100 && took < REQ_HEAD_DEADLINE_MS + 600,
           "a header trickled a byte at a time is cut off AT the deadline, not one read timeout later");
        ok(back.tv_sec == REQ_READ_TIMEOUT_S, "...and the loop's own read timeout is put back afterwards");
        close(sv[0]); pthread_join(t, NULL); close(sv[1]);
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        if (write(sv[1], "GET /a HTTP/1.1\r\nHost:", 22) < 0) {}
        pid_t pid = fork();
        if (pid == 0) { usleep(200 * 1000); if (write(sv[1], " x\r\n\r\n", 6) < 0) {} _exit(0); }
        n = read_request_head(sv[0], hb, (int)sizeof(hb));
        waitpid(pid, NULL, 0);
        ok(n == 28 && strstr(hb, "\r\n\r\n") != NULL, "a header split in two arrives whole");
        close(sv[0]); close(sv[1]);
    }

    /* ---- /api/payloads/place: the bytes decide, the name is only refused when it is a path ---- */
    {
        const char *st, *js;
        char nm[256];
        char elf[64] = "\177ELF-a-payload", notelf[64] = "PK\003\004-an-archive";
        snprintf(p, sizeof(p), "%s/pl", ROOTDIR); mkdir(p, 0777);
        char e1[800], e2[800], e3[800];
        snprintf(e1, sizeof(e1), "%s/pl/ftp.bin", ROOTDIR); put_file(e1, elf, 16);
        snprintf(e2, sizeof(e2), "%s/pl/fake.elf", ROOTDIR); put_file(e2, notelf, 16);
        snprintf(e3, sizeof(e3), "%s/pl/huge.elf", ROOTDIR); put_file(e3, elf, 16);
        if (truncate(e3, (64LL << 20) + 1) != 0) {}
        nm[0] = 0;
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "ftp.elf"),
           "a real ELF that arrived as ftp.bin is placed, as ftp.elf");
        strcpy(nm, "../x.elf");
        ok(payload_place_vet(e2, nm, sizeof(nm), &st, &js) != 0 && strstr(js, "not_an_elf") && strstr(st, "400"),
           "a file that is not an ELF is not_an_elf - the bytes are looked at before the name");
        strcpy(nm, "../x.elf");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) != 0 && strstr(js, "bad_name"),
           "a name that could be a path is refused (bad_name)");
        strcpy(nm, ".elf");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) != 0 && strstr(js, "bad_name"), "...and so is no name at all");
        strcpy(nm, "My Payload");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "My-Payload.elf"),
           "any other name is given the .elf Payload Manager runs - with a space made '-', so the "
           "/loadpayload request line stays one line");
        strcpy(nm, "My Payload.elf");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "My-Payload.elf"),
           "...a name already ending .elf too");
        strcpy(nm, "a&b c%d+e\x01" "f.bin");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "a-b-c-d-e-f.elf"),
           "every character outside A-Z a-z 0-9 . _ - becomes '-'");
        strcpy(nm, "x.elf.bin");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "x.elf"),
           "x.elf.bin is x.elf, never x.elf.elf");
        strcpy(nm, "Ftp_Srv-1.2.ELF");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "Ftp_Srv-1.2.ELF"),
           "a plain name is left exactly as it was");
        /* A PHONE'S SECOND DOWNLOAD (the G4 trace, phone-dup-name-new-slot): a browser names it
           "name (1).elf", and "name--1-.elf" was a stem of its own - a second Payload Manager slot */
        strcpy(nm, "ftpsrv-ps5 (1).elf");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "ftpsrv-ps5.elf"),
           "a browser's \"name (1).elf\" is that payload's name - the marker goes before the stem is taken");
        strcpy(nm, "ftpsrv-ps5(12).elf");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "ftpsrv-ps5.elf"),
           "...with no space before it too, and two digits");
        strcpy(nm, "ftpsrv  (3).bin");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "ftpsrv.elf"),
           "...before any extension, every space with it");
        strcpy(nm, "kstuff (2)");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "kstuff.elf"),
           "...and at the end of a name with none");
        strcpy(nm, "Tool (2024).elf");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "Tool--2024-.elf"),
           "...but four digits are a name's own, not a browser's count");
        strcpy(nm, "My Payload (v2).elf");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "My-Payload--v2-.elf"),
           "...and so is anything but digits in the brackets");
        strcpy(nm, "(1).elf");
        ok(payload_place_vet(e1, nm, sizeof(nm), &st, &js) == 0 && !strcmp(nm, "-1-.elf"),
           "...and a name that is nothing but the marker keeps it");
        nm[0] = 0;
        ok(payload_place_vet(e3, nm, sizeof(nm), &st, &js) != 0 && strstr(js, "too_big") && strstr(st, "413") &&
           strstr(js, "detail"), "over 64 MB is too_big, with a sentence, before anything is copied");
        nm[0] = 0;
        ok(payload_place_vet("/system_data/x.elf", nm, sizeof(nm), &st, &js) != 0 && strstr(js, "bad_src"),
           "a source outside the send roots is bad_src");
        snprintf(p, sizeof(p), "%s/pl/none.elf", ROOTDIR);
        ok(payload_place_vet(p, nm, sizeof(nm), &st, &js) != 0 && strstr(js, "no_such_file") && strstr(st, "404"),
           "a source that is not there is no_such_file");
    }

    /* ---- an archive that is not what the release said: our own upload is removed, the owner's kept ---- */
    {
        static const char ABC_SHA[] = "BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD";
        char inc[800], own[800];
        snprintf(inc, sizeof(inc), "%semu.zip", UPLOAD_INCOMING_DIR);
        snprintf(own, sizeof(own), "%s/mine.zip", ROOTDIR);
        mkparents(inc);
        put_file(inc, "abc", 3);
        put_file(own, "abc", 3);
        const char *zeros = "0000000000000000000000000000000000000000000000000000000000000000";
        g_archive_steps = 0;
        snprintf(g_job.final, sizeof(g_job.final), "%s", inc);
        snprintf(g_job.digest, sizeof(g_job.digest), "%s", zeros);
        g_job.state = JOB_INSTALL;
        ar_local_worker(NULL);
        ok(!exists(inc) && g_job.state == JOB_ERROR && g_archive_steps == 0,
           "a mismatched digest: Send's temporary upload is removed and nothing is unpacked");
        snprintf(g_job.final, sizeof(g_job.final), "%s", own);
        g_job.state = JOB_INSTALL;
        ar_local_worker(NULL);
        ok(exists(own) && g_job.state == JOB_ERROR && g_archive_steps == 0,
           "...one the owner put anywhere else stays his");
        put_file(inc, "abc", 3);
        snprintf(g_job.final, sizeof(g_job.final), "%s", inc);
        snprintf(g_job.digest, sizeof(g_job.digest), "%s", ABC_SHA);
        g_job.state = JOB_INSTALL;
        ar_local_worker(NULL);
        ok(exists(inc) && g_archive_steps == 1, "a matching digest (any case) goes on to the unpack");
        unlink(inc); unlink(own);
        memset(&g_job, 0, sizeof(g_job));
    }

    /* ---- /api/engine/fetch?local=: the archive, its root and its data whole, or refused ---- */
    {
        char lr[1600], longv[700];
        memset(longv, 'a', 450); longv[450] = 0;
        snprintf(lr, sizeof(lr), "/api/engine/fetch?archive=1&local=/data/x.zip&root=/mnt/usb0/%s", longv);
        call_route(engine_fetch_local, lr, reply, sizeof(reply));
        ok(strstr(reply, "400 ") && strstr(reply, "\"error\":\"path_too_long\""),
           "fetch?local=: a root that does not fit is 400 path_too_long - never cut to another folder");
        snprintf(lr, sizeof(lr), "/api/engine/fetch?archive=1&local=/data/x.zip&root=/mnt/ext1/homebrew&data=SAVES:/data/%s", longv);
        call_route(engine_fetch_local, lr, reply2, sizeof(reply2));
        ok(strstr(reply2, "400 ") && strstr(reply2, "\"error\":\"path_too_long\""), "...and so is a data= that does not fit");
        call_route(engine_fetch_local, "/api/engine/fetch?archive=1&local=/data/x.zip%00.txt&root=/mnt/ext1/homebrew", reply, sizeof(reply));
        call_route(engine_fetch_local, "/api/engine/fetch?archive=1&local=/data/x.zip&root=/mnt/ext1/homebrew%00x", reply2, sizeof(reply2));
        ok(strstr(reply, "400 ") && strstr(reply, "\"error\":\"bad_path\"") && strstr(reply2, "400 ") &&
           strstr(reply2, "\"error\":\"bad_path\""), "...and a NUL in the archive or in its root is 400 bad_path");
        ok(g_job.state == 0, "...and no job was started for any of them");
        /* THE JOB'S OWN FIELD IS THE LIMIT: 700 bytes used to pass here and the job kept 639. */
        char lv[800];
        size_t k = (size_t)snprintf(lv, sizeof(lv), "%s", UPLOAD_INCOMING_DIR);
        memset(lv + k, 'a', 690 - k - 4); strcpy(lv + 690 - 4, ".zip");
        snprintf(lr, sizeof(lr), "/api/engine/fetch?archive=1&local=%s&root=/data/homebrew", lv);
        call_route(engine_fetch_local, lr, reply, sizeof(reply));
        ok(strlen(lv) == 690 && strstr(reply, "400 ") && strstr(reply, "\"error\":\"path_too_long\"") && g_job.state == 0,
           "fetch?local=: an archive path longer than the job's own field (690 bytes) is 400 path_too_long, no job");
        lv[639 - 4] = 0; strcat(lv, ".zip");
        snprintf(lr, sizeof(lr), "/api/engine/fetch?archive=1&local=%s&root=/data/homebrew", lv);
        call_route(engine_fetch_local, lr, reply, sizeof(reply));
        ok(strlen(lv) == 639 && !strstr(reply, "path_too_long"), "...one of 639 bytes fits it, and is looked at further");
    }

    /* ---- the URL lane: a dest and a name must fit the job's fields TOGETHER ---- */
    {
        char d[700], nm[700];
        memset(d, 'd', sizeof(d)); memset(nm, 'n', sizeof(nm));
        d[0] = '/'; d[383] = 0; nm[255] = 0;
        ok(!fetch_target_fits(d, nm),
           "a 383-byte dest and a 255-byte name do not fit together: the .part lost its '.part' and the finished "
           "file was removed before its rename");
        memset(d, 'd', sizeof(d)); d[0] = '/'; d[390] = 0;
        memset(nm, 'n', 248); strcpy(nm + 248, ".ffpfsc");
        ok(!fetch_target_fits(d, nm), "...nor a 390-byte dest with a 255-byte .ffpfsc name, which lost its '.ffpfsc'");
        memset(d, 'd', sizeof(d)); d[0] = '/'; d[333] = 0;
        memset(nm, 'n', sizeof(nm)); nm[300] = 0;
        int edge = fetch_target_fits(d, nm);               /* 333 + 1 + 300 + 5 = 639 bytes */
        d[333] = 'd'; d[334] = 0;
        ok(edge && !fetch_target_fits(d, nm), "...exactly at the edge: 639 bytes fit the 640-byte field, 640 do not");
        ok(fetch_target_fits("/mnt/usb0/homebrew", "Game (EUR).ffpfsc"), "an ordinary dest and name fit");
    }

    /* ---- the generic POST path takes Content-Length from the start of a header line only, as a number ---- */
    {
        char got[64], out[2048];
        int dr = 0;
        ok(post_try("POST /x HTTP/1.1\r\nX-Content-Length: 3\r\nContent-Length: 5\r\n\r\nHELLO", "", 0,
                    got, sizeof(got), out, sizeof(out), &dr) == 5 && !strcmp(got, "HELLO") && !out[0],
           "generic POST: X-Content-Length is not the length; the real one after it is");
        ok(post_try("POST /x?content-length:7 HTTP/1.1\r\nHost: y\r\n\r\n", "", 0, got, sizeof(got), out,
                    sizeof(out), &dr) == 0 && !out[0],
           "...the words in the request target are not a header (no length: an empty body)");
        ok(post_try("POST /x HTTP/1.1\r\nHost: y\r\ncontent-length:12\r\n\r\n", "0123456789ab", 12, got,
                    sizeof(got), out, sizeof(out), &dr) == 12 && !strcmp(got, "0123456789ab"),
           "...a plain lowercase header is read, and the body that follows it");
        /* atoi WRAPPED: 4294967296 read as 0 and 4294967297 as 1 - an empty or one-byte body handed on
           as if it were the whole of one the client never sent. */
        ok(post_try("POST /x HTTP/1.1\r\nContent-Length: 4294967296\r\n\r\n", "", 0, got, sizeof(got), out,
                    sizeof(out), &dr) == -1 && strstr(out, "413 "),
           "Content-Length: 4294967296 is 413 - never the empty body atoi made of it");
        ok(post_try("POST /x HTTP/1.1\r\nContent-Length: 4294967297\r\n\r\n", "a", 1, got, sizeof(got), out,
                    sizeof(out), &dr) == -1 && strstr(out, "413 "),
           "...and 4294967297 is 413, never a one-byte body");
        ok(post_try("POST /x HTTP/1.1\r\nContent-Length: abc\r\n\r\n", "", 0, got, sizeof(got), out,
                    sizeof(out), &dr) == -1 && strstr(out, "413 ") &&
           post_try("POST /x HTTP/1.1\r\nContent-Length: -1\r\n\r\n", "", 0, got, sizeof(got), out,
                    sizeof(out), &dr) == -1 && strstr(out, "413 "),
           "...and a length that is not a number, or a negative one, is 413 too");
    }

    /* ---- every refusal of a POST is drained, so a client still sending reads it ---- */
    {
        static char big_more[1 << 20];
        char out[2048];
        int dr = 0;
        memset(big_more, 'z', sizeof(big_more));
        ok(post_try("POST /x HTTP/1.1\r\nContent-Length: 4294967296\r\n\r\n", big_more, sizeof(big_more), NULL, 0,
                    out, sizeof(out), &dr) == -1 && strstr(out, "413 ") && strstr(out, "too large") && dr,
           "a 413 whose body is still arriving is drained: the client's 1 MiB was read, and the answer is whole "
           "(closing on unread bytes is a reset, and the browser never sees the sentence)");
        ok(post_try("POST /x HTTP/1.1\r\nContent-Length: 5\r\nX-Half: a", big_more, sizeof(big_more), NULL, 0,
                    out, sizeof(out), &dr) == -1 && strstr(out, "431 ") && dr,
           "...and so is a 431 for a header that never ended");
    }

    /* ---- the generic POST body has ONE deadline, like the header ---- */
    {
        int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        struct timeval tv = { REQ_READ_TIMEOUT_S, 0 };
        setsockopt(sv[0], SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
        pthread_t t; pthread_create(&t, NULL, trickle_body, &sv[1]);
        char bb[200];
        long long t0 = ms_now();
        int got = read_body_within(sv[0], bb, 0, 100);
        long long took = ms_now() - t0;
        struct timeval back = {0, 0}; socklen_t bl = sizeof(back);
        getsockopt(sv[0], SOL_SOCKET, SO_RCVTIMEO, &back, &bl);
        ok(got >= 1 && got < 10 && took >= REQ_BODY_DEADLINE_MS - 100 && took < REQ_BODY_DEADLINE_MS + 600,
           "a POST body trickled a byte at a time is cut off at the deadline, not when the sender stops");
        ok(back.tv_sec == REQ_READ_TIMEOUT_S, "...and the loop's own read timeout is put back afterwards");
        pthread_join(t, NULL); close(sv[0]); close(sv[1]);
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        memcpy(bb, "abc", 3);
        if (write(sv[1], "0123456789", 10) < 0) {}
        got = read_body_within(sv[0], bb, 3, 13);
        ok(got == 13 && !memcmp(bb, "abc0123456789", 13), "a body that arrives is read whole, after what came with the header");
        close(sv[0]); close(sv[1]);
        /* One byte and then a silence longer than the whole deadline: only the per-read bound ends it. */
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        setsockopt(sv[0], SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
        pthread_create(&t, NULL, one_then_silent, &sv[1]);
        t0 = ms_now();
        got = read_body_within(sv[0], bb, 0, 100);
        took = ms_now() - t0;
        pthread_join(t, NULL); close(sv[0]); close(sv[1]);
        ok(got == 1 && took >= REQ_BODY_DEADLINE_MS - 100 && took < REQ_BODY_DEADLINE_MS + 400,
           "one byte, then silence longer than the deadline: the read ends AT the deadline, not when the sender gives up");
    }

    /* ---- A BODY THAT DID NOT ARRIVE IS NOT A SHORTER BODY: 408, and no handler sees it ---- */
    {
        static char rq[8192], rest[8900];
        char out[2048];
        int sv[2];
        char *heap;
        const char *b;
        struct timeval tv = { REQ_READ_TIMEOUT_S, 0 };
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        setsockopt(sv[0], SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
        int hn = snprintf(rq, sizeof(rq), "POST /api/mods/CUSA00001/toggle HTTP/1.1\r\nHost: x\r\n"
                          "Content-Length: 20\r\n\r\n{\"index\":3");
        pthread_t t; pthread_create(&t, NULL, hang_up_after, &sv[1]);
        long long t0 = ms_now();
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        long long took = ms_now() - t0;
        pthread_join(t, NULL);
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(b == NULL && strstr(out, "408 ") && strstr(out, "\"error\":\"body_incomplete\"") &&
           strstr(out, "The request did not arrive in full, so nothing was changed. Try again."),
           "a POST body the deadline cut off is answered 408 body_incomplete and never handed to a handler "
           "(a cheat toggle cut after its index read on=1)");
        ok(took >= REQ_BODY_DEADLINE_MS - 100 && took < REQ_BODY_DEADLINE_MS + 600, "...at the deadline");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\r\nContent-Length: 100\r\n\r\nabcde");
        shutdown(sv[1], SHUT_WR);
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(b == NULL && strstr(out, "408 ") && strstr(out, "body_incomplete"), "...and so is one whose sender hung up part-way");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\r\nContent-Length: 11\r\n\r\n{\"ind");
        if (write(sv[1], "ex\":3}", 6) < 0) {}
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        int whole = b && !strcmp(b, "{\"index\":3}");
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(whole && !out[0], "a body that arrives whole is handed on, and nothing is answered for it");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\r\nContent-Length: 9000\r\n\r\n");
        memset(rq + hn, 'a', 100); hn += 100; rq[hn] = 0;
        memset(rest, 'b', sizeof(rest));
        if (write(sv[1], rest, sizeof(rest)) < 0) {}
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        whole = b && heap && b == heap && strlen(b) == 9000 && b[99] == 'a' && b[100] == 'b' && b[8999] == 'b';
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(whole && !out[0], "a body longer than the request buffer is read whole onto the heap");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\nContent-Length: 5\n\nhello");
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        whole = b && !strcmp(b, "hello");
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(whole && !out[0],
           "a header that ends in a bare \\n\\n (as read_request_head allows) has its body after it - not 408 for ever");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\nContent-Length: 8\n\nab\r\n\r\ncd");
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        whole = b && !strcmp(b, "ab\r\n\r\ncd");
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(whole && !out[0], "...the FIRST blank line ends it: a \\r\\n\\r\\n inside that body is the body's");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\r\nContent-Length: 5\r\nX-Half: a");
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(b == NULL && strstr(out, "431 ") && strstr(out, "\"error\":\"header_incomplete\"") &&
           strstr(out, "The request's header was too long or did not arrive in full, so nothing was changed. "
                       "Reload the page and try again."),
           "no end of header at all: 431 header_incomplete, as fs/write answers it - not 408");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\r\nHost: y\r\nX-Half: a");
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(b == NULL && strstr(out, "431 "), "...with no length in it either: the length may be in the part that never came");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\r\nContent-Length: 2\r\n");
        while (hn + 42 < (int)sizeof(rq)) hn += snprintf(rq + hn, sizeof(rq) - (size_t)hn, "X-Pad: %032d\r\n", hn);
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(hn > 8100 && b == NULL && strstr(out, "431 ") && !strstr(out, "408 "),
           "...and so does a header longer than the 8 KB buffer, which no second try could ever make fit");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\nHost: y\n\n");
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        whole = b && !b[0];
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(whole && !out[0], "...and with no length, an empty body as before");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        hn = snprintf(rq, sizeof(rq), "POST /x HTTP/1.1\r\nContent-Length: %d\r\n\r\n", POST_BODY_MAX + 1);
        b = post_body_read(sv[0], rq, hn, (int)sizeof(rq), &heap);
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(b == NULL && strstr(out, "413 "), "a body over POST_BODY_MAX is 413, as before");
    }

    /* ---- THE ROOM IS WHAT IS LEFT AFTER THE HEADER LESS ONE, FOR THE NUL: nothing is written past the buffer ---- */
    {
        static char gb[1024 + 1];
        char out[2048], fill[1100];
        char *heap;
        const char *b;
        int sv[2], bufsz = 1024, H = 0, blen = 0;
        memset(fill, 'q', sizeof(fill));
        /* A Content-Length one byte more than the room: bufsz - H, H being the header's own length. */
        for (int k = 0; k < 3; k++) {
            H = snprintf(gb, sizeof(gb), "POST /x HTTP/1.1\r\nContent-Length: %d\r\n\r\n", blen);
            blen = bufsz - H;
        }
        H = snprintf(gb, sizeof(gb), "POST /x HTTP/1.1\r\nContent-Length: %d\r\n\r\n", blen);
        gb[bufsz] = 0x5A;                                  /* the byte just past the buffer */
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        if (write(sv[1], fill, (size_t)blen) < 0) {}
        b = post_body_read(sv[0], gb, H, bufsz, &heap);
        int on_heap = b && heap && b == heap && (int)strlen(b) == blen;
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(blen == bufsz - H && on_heap && gb[bufsz] == 0x5A,
           "a body one byte longer than the room after the header goes to the heap - its NUL is never written one "
           "byte past the accept loop's buffer");
        blen = bufsz - 1 - H;                              /* exactly the room (same number of digits) */
        H = snprintf(gb, sizeof(gb), "POST /x HTTP/1.1\r\nContent-Length: %d\r\n\r\n", blen);
        gb[bufsz] = 0x5A;
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        if (write(sv[1], fill, (size_t)blen) < 0) {}
        b = post_body_read(sv[0], gb, H, bufsz, &heap);
        int in_buf = b && !heap && b == gb + H && (int)strlen(b) == blen;
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        free(heap);
        ok(blen == bufsz - 1 - H && in_buf && gb[bufsz] == 0x5A,
           "...and one that exactly fills the room stays in the buffer, its NUL in the buffer's last byte");
    }

    /* ---- extract_web: a rewritten page takes its .gz with it ---- */
    {
        WEB_FILES[0].path = "index.html";    WEB_FILES[0].data = WA;   WEB_FILES[0].len = sizeof(WA) - 1;
        WEB_FILES[1].path = "index.html.gz"; WEB_FILES[1].data = WGZ;  WEB_FILES[1].len = sizeof(WGZ) - 1;
        WEB_FILES[2].path = "config.js";     WEB_FILES[2].data = WCFG; WEB_FILES[2].len = sizeof(WCFG) - 1;
        char ih[800], ig[800], ic[800];
        snprintf(ih, sizeof(ih), "%s/index.html", WEB_ROOT);
        snprintf(ig, sizeof(ig), "%s/index.html.gz", WEB_ROOT);
        snprintf(ic, sizeof(ic), "%s/config.js", WEB_ROOT);
        extract_web();
        ok(same_file(ih, (char *)WA, sizeof(WA) - 1) && same_file(ig, (char *)WGZ, sizeof(WGZ) - 1) &&
           same_file(ic, (char *)WCFG, sizeof(WCFG) - 1), "extract_web writes every embedded file");
        age(ih, 5000); age(ig, 5000);
        long long m0 = mtime_of(ih);
        extract_web();
        ok(mtime_of(ih) == m0 && mtime_of(ig) == m0, "files that already match keep their mtime (and their ETag)");
        put_file(ih, "<html>pushed by hand</html>", 27); age(ih, 5000);
        put_file(ic, "my own config", 13);
        extract_web();
        ok(same_file(ih, (char *)WA, sizeof(WA) - 1) && mtime_of(ih) > m0 && mtime_of(ig) >= mtime_of(ih),
           "a page put back by the extractor rewrites its identical .gz too, so the .gz is never the older one");
        ok(same_file(ic, "my own config", 13), "config.js that exists is never overwritten");
        WEB_FILES[0].data = WB; WEB_FILES[0].len = sizeof(WB) - 1;
        age(ih, 5000); age(ig, 5000);
        extract_web();
        ok(same_file(ih, (char *)WB, sizeof(WB) - 1) && mtime_of(ig) >= mtime_of(ih) && mtime_of(ig) > m0,
           "a new build's page lands, and its .gz follows it");
    }

    /* ---- the library's signature sees a PC arrive and leave ---- */
    {
        unsigned long long s0 = pcs_dial_sig();
        pc_register("10.9.9.9", 8710);
        unsigned long long s1 = pcs_dial_sig();
        pc_register("10.9.9.9", 8710);
        unsigned long long s2 = pcs_dial_sig();
        g_pcs[0].last_ms -= PC_DIAL_STALE_MS + 1000;
        unsigned long long s3 = pcs_dial_sig();
        ok(s1 != s0 && s2 == s1, "a PC that registers changes the PC signature; registering again does not");
        ok(s3 == s0, "...and one that has gone quiet leaves it");
        /* an announcement this console does not keep (pc_addr_ok) is never dialled, so it moves nothing */
        int took = pc_register("127.0.0.1", 8710) + pc_register("10.0.0.123", 8710) + pc_register("10.9.9.8", 9021);
        ok(took == 0 && pcs_dial_sig() == s3, "...and an announcement it does not keep (loopback, itself, a loader port) leaves it too");
    }

    /* ==== ROUND 6: the parity and security verifiers' list ==== */

    /* ---- a query key is a WHOLE key, after '?' or '&' (the PS4's qparam_raw) ---- */
    {
        char v[128];
        long long o = -5;
        ok(qparam("/api/fs/write?xpath=/data/p/kx.bin&path=/data/p/ky.bin", "path", v, sizeof(v)) &&
           !strcmp(v, "/data/p/ky.bin"), "qparam: ?xpath= is not ?path= - a whole key, after '?' or '&'");
        ok(fs_param_path("/api/fs/stat?xpath=/data/p/dir&path=/data/p/a.txt", v, sizeof(v)) == 1 &&
           !strcmp(v, "/data/p/a.txt"), "...so a stat answers for the path asked, not a key that ends in 'path'");
        ok(q_number("/api/fs/write?path=/data/p/zoffset=3.bin", "offset", &o) == 0,
           "...a raw '=' inside a value is not a key: path=/data/p/zoffset=3.bin carries no offset (was 400 bad_offset)");
        o = -5;
        ok(q_number("/api/fs/check?path=/data/p/zsize=9.bin&size=3", "size", &o) == 1 && o == 3,
           "...and size= is the real one, not the 9 inside a file name (was 400 bad_size)");
        ok(qparam_fit("/api/fs/write?path=/data/p/zresume=1.bin", "resume", v, sizeof(v)) == 0,
           "...and a file named zresume=1.bin does not turn resume on");
        ok(!qparam("/api/x", "path", v, sizeof(v)) && !qparam("path=/x", "path", v, sizeof(v)) &&
           !qparam("/x?pat=1", "path", v, sizeof(v)) && !qparam("/x?pathx=1", "path", v, sizeof(v)),
           "...no '?' is no query, and a shorter or a longer key is not the key");
        ok(qparam("/x?path=a&path=b", "path", v, sizeof(v)) && !strcmp(v, "a") &&
           qparam("/x?a=1&b=%41+c&c", "b", v, sizeof(v)) && !strcmp(v, "A c") &&
           qparam("/x?k=%4", "k", v, sizeof(v)) && !strcmp(v, "%4") && qparam_fit("/x?k=%4", "k", v, 3) == 1 &&
           qparam_fit("/x?k=%4&j=%00", "k", v, 3) == 1,
           "...the first whole key wins, decoded as before; a cut escape at a value's end is literal");
        snprintf(url, sizeof(url), "/api/fs/write?xpath=%s/kx.bin&path=%s/ky.bin", ROOTDIR, ROOTDIR);
        upload(url, 3, "KEY", 3, reply, sizeof(reply));
        snprintf(p, sizeof(p), "%s/ky.bin", ROOTDIR);
        snprintf(dst, sizeof(dst), "%s/kx.bin", ROOTDIR);
        ok(strstr(reply, "\"ok\":true") && same_file(p, "KEY", 3) && !exists(dst),
           "fs/write?xpath=..&path=.. writes the path= file, as the PS4 does - not the xpath= one");
        snprintf(url, sizeof(url), "/api/fs/write?path=%s/zoffset=3.bin", ROOTDIR);
        upload(url, 3, "EQS", 3, reply, sizeof(reply));
        snprintf(p, sizeof(p), "%s/zoffset=3.bin", ROOTDIR);
        ok(strstr(reply, "\"ok\":true") && same_file(p, "EQS", 3),
           "...and a file named zoffset=3.bin is written, not refused as a bad offset");
    }

    /* ---- one host validator (the PS4's), and every Host line ---- */
    {
        char out[2048];
#define HR(h) "GET /api/x HTTP/1.1\r\nHost: " h "\r\n\r\n"
        ok(!request_host_ok(HR("192.168.1.20:")) && !request_host_ok(HR("192.168.1.20:abc")) &&
           !request_host_ok(HR("192.168.1.20:123456")) && !request_host_ok(HR("192.168.1.20:80:90")) &&
           !request_host_ok(HR("192.168.1.20/x")) && !request_host_ok(HR(":8710")),
           "N1: a Host whose port is empty, not digits, over five digits or doubled, or that has a path, is refused - "
           "as the PS4 refuses it");
        ok(!request_host_ok(HR("-x.local")) && !request_host_ok(HR(".x.local")) && !request_host_ok(HR("a..b.local")) &&
           !request_host_ok(HR("a_b.local")),
           "N1: a .local name starting with '-' or '.', with an empty label, or with a character no name holds, is refused");
        ok(request_host_ok(HR("192.168.1.20:8710")) && request_host_ok(HR("192.168.1.20:1")) &&
           request_host_ok(HR("my-ps5.local")) && request_host_ok(HR("a.b.local:65535")) &&
           request_host_ok(HR("LocalHost")),
           "N1: ...while a real address, a .local name and localhost, with or without a port, are this console");
        const char *dup = "GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 192.168.1.50:8710\r\n"
                          "Host: evil.example\r\nX-PMS-Request: 1\r\n\r\n";
        ok(!request_host_ok(dup) && !request_may_kick(dup) && gate(dup, out, sizeof(out)) == 1 &&
           strstr(out, "host_not_allowed"),
           "N1: a good Host followed by a second 'Host: evil.example' is refused, and its mark cuts no upload off");
        ok(request_host_ok("GET /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nHost: 10.0.0.3:8710\r\n\r\n") &&
           !request_host_ok("GET /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nhost: 8.8.8.8\r\n\r\n"),
           "...every Host line is read, in any case: two of this console's pass, a public one after a good one does not");
        ok(gate("GET /pkgfile/1.pkg HTTP/1.1\r\nHost: evil.example:8710\r\n\r\n", out, sizeof(out)) == 1 &&
           strstr(out, "403 ") && strstr(out, "host_not_allowed") &&
           gate("HEAD /pkgfile/data/x.pkg HTTP/1.1\r\nHost: rebind.attacker.example\r\n\r\n", out, sizeof(out)) == 1,
           "N1: the package stream refuses a rebinding Host - it serves any package or backup under the drives");
        ok(gate("GET /pkgfile/1.pkg HTTP/1.1\r\nHost: 127.0.0.1:8710\r\nRange: bytes=0-\r\n\r\n", out, sizeof(out)) == 0 &&
           gate("GET /pkgfile/1.pkg HTTP/1.0\r\n\r\n", out, sizeof(out)) == 0,
           "...while the install daemon's own fetch at 127.0.0.1, or one with no Host at all, still passes");
        ok(gate("GET /thumb/CUSA00001.png HTTP/1.1\r\nHost: evil.example\r\n\r\n", out, sizeof(out)) == 0,
           "...and a static file keeps today's rules");
        ok(gate("PUT /api/fs/stat?path=/data/x HTTP/1.1\r\nHost: evil.example\r\n\r\n", out, sizeof(out)) == 1 &&
           strstr(out, "host_not_allowed"),
           "N1 for every method: a PUT to /api/ with a rebinding Host is 403 host_not_allowed, not 405 as a static file");
#undef HR
    }

    /* ---- N3: one origin cap and one validator ---- */
    {
        char out[2048], org[400], rq[800], want[600];
#define CORS6(req, out) do { int sv_[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv_); \
            cors_note(sv_[0], (req)); preflight_answer(sv_[0]); \
            read_all_after_close(sv_[0], sv_[1], (out), sizeof(out)); cors_note(sv_[0], NULL); } while (0)
        int k = snprintf(org, sizeof(org), "http://");
        memset(org + k, 'a', 66); k += 66;
        snprintf(org + k, sizeof(org) - (size_t)k, ".local");
        snprintf(rq, sizeof(rq), "OPTIONS /api/fs/write HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: %s\r\n\r\n", org);
        CORS6(rq, out);
        snprintf(want, sizeof(want), "Access-Control-Allow-Origin: %s\r\nVary: Origin\r\n", org);
        ok(strlen(org) == 79 && strstr(out, want) && strstr(out, "204 "),
           "N3: a private .local origin of 79 bytes is echoed whole - under the one cap both consoles keep (80)");
        k = snprintf(org, sizeof(org), "http://");
        memset(org + k, 'a', 67); k += 67;
        snprintf(org + k, sizeof(org) - (size_t)k, ".local");
        snprintf(rq, sizeof(rq), "OPTIONS /api/fs/write HTTP/1.1\r\nHost: 192.168.1.50:8710\r\nOrigin: %s\r\n\r\n", org);
        CORS6(rq, out);
        ok(strlen(org) == 80 && !strstr(out, "Access-Control-Allow-Origin:") && strstr(out, "Vary: Origin\r\n"),
           "...one of 80 bytes is not echoed, on either console (Vary: Origin still goes out)");
        CORS6("OPTIONS /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nOrigin: http://-x.local\r\n\r\n", out);
        int a1 = !strstr(out, "Access-Control-Allow-Origin:");
        CORS6("OPTIONS /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nOrigin: http://a..b.local\r\n\r\n", out);
        int a2 = !strstr(out, "Access-Control-Allow-Origin:");
        CORS6("OPTIONS /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nOrigin: http://192.168.1.20:8710/\r\n\r\n", out);
        int a3 = !strstr(out, "Access-Control-Allow-Origin:");
        CORS6("OPTIONS /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nOrigin: http://192.168.1.20:\r\n\r\n", out);
        int a4 = !strstr(out, "Access-Control-Allow-Origin:");
        ok(a1 && a2 && a3 && a4,
           "N3: '-x.local', 'a..b.local', an origin with a path and one with an empty port are never echoed - "
           "the one validator refuses them");
        CORS6("OPTIONS /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nOrigin: http://my-ps5.local:8710\r\n\r\n", out);
        ok(strstr(out, "Access-Control-Allow-Origin: http://my-ps5.local:8710\r\n") != NULL,
           "...while a real .local origin with a port is");
        ok(request_origin_ok("GET /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nReferer: http://10.0.0.5:8710/index.html?x=1\r\n\r\n") &&
           !request_origin_ok("GET /api/x HTTP/1.1\r\nHost: 10.0.0.2\r\nReferer: http://evil.example/10.0.0.5\r\n\r\n"),
           "a Referer's host ends at its first '/': the page's own path still passes, a public name does not");
#undef CORS6
    }

    /* ---- the request target for every method; header_end reads every byte ---- */
    {
        char pth[1024];
        ok(request_target("PUT /api/fs/stat?path=/x HTTP/1.1\r\nHost: y\r\n\r\n", pth, sizeof(pth)) == 1 &&
           !strcmp(pth, "/api/fs/stat?path=/x"), "request_target: a PUT's target is read like any other");
        {
            static char longput[1300];
            int k = snprintf(longput, sizeof(longput), "PUT /api/fs/stat?path=/");
            memset(longput + k, 'a', 1100); k += 1100;
            snprintf(longput + k, sizeof(longput) - (size_t)k, " HTTP/1.1\r\n\r\n");
            ok(request_target(longput, pth, sizeof(pth)) == -1,
               "...and a PUT with an 1100-byte target does not fit (414), where it used to be judged as \"/\" (405)");
        }
        ok(request_target("GARBAGE\r\nHost: a b\r\n\r\n", pth, sizeof(pth)) == 1 && !strcmp(pth, "/") &&
           request_target("GET  HTTP/1.1\r\n\r\n", pth, sizeof(pth)) == 1 && !strcmp(pth, "/"),
           "...a request line with no target leaves \"/\" - a blank inside a later header is not a target");
        static const char nulh[] = "GET /api/health HTTP/1.1\r\nA: x\0y\r\n\r\nBODY";
        int g = 0;
        char *he = header_end(nulh, (int)sizeof(nulh) - 1, &g);
        ok(he && g == 4 && !memcmp(he + 4, "BODY", 4),
           "header_end reads every byte: a NUL in the header does not hide the blank line after it");
        int sv[2]; socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        if (write(sv[1], nulh, sizeof(nulh) - 1) < 0) {}
        char hb[8192];
        long long t0 = ms_now();
        int n = read_request_head(sv[0], hb, (int)sizeof(hb));
        long long took = ms_now() - t0;
        close(sv[0]); close(sv[1]);
        ok(n == (int)sizeof(nulh) - 1 && took < 500,
           "...so read_request_head takes such a header at once, where strstr waited out the whole deadline");
    }

    /* ---- the fs routes: one answer per op on both consoles, delete only inside the shop's folder ---- */
    {
        char out[4096], rp[1200], f1[900], f2[900];
        snprintf(f1, sizeof(f1), "%s/del.txt", SHOP_DATA_DIR);
        mkparents(f1); put_file(f1, "x", 1);
        snprintf(rp, sizeof(rp), "/api/fs/delete?path=%s", f1);
        call_fs(rp, NULL, out, sizeof(out));
        ok(strstr(out, "\"ok\":true") && !exists(f1), "fs/delete removes a file inside the shop's own folder");
        snprintf(f2, sizeof(f2), "%s/else/del.txt", ROOTDIR);
        mkparents(f2); put_file(f2, "x", 1);
        snprintf(rp, sizeof(rp), "/api/fs/delete?path=%s", f2);
        call_fs(rp, NULL, out, sizeof(out));
        ok(strstr(out, "403 ") &&
           strstr(out, "{\"ok\":false,\"error\":\"that path is outside the folders the shop may change\"}") && exists(f2),
           "...and refuses one anywhere else, leaving it there - the PS4's boundary, one scope and one sentence on both");
        ok(!fs_deletable_path("/data/p/del.txt") && !fs_deletable_path("/mnt/usb0/f.bin") &&
           !fs_deletable_path("/mnt/ext1/homebrew/x.ffpfsc") && !fs_deletable_path("/user/data/x") &&
           !fs_deletable_path(SHOP_DATA_DIR) && !fs_deletable_path(SHOP_DATA_DIR "/") &&
           !fs_deletable_path(SHOP_DATA_DIR "/../x") && fs_deletable_path(SHOP_DATA_DIR "/uploads/x.pkg"),
           "fs_deletable_path: only a path INSIDE the shop's folder - not /data, a drive, /user/data, nor the folder itself");
        snprintf(rp, sizeof(rp), "/api/fs/delete?path=%s/no-such-file", SHOP_DATA_DIR);
        call_fs(rp, NULL, out, sizeof(out));
        ok(strstr(out, "\"error\":\"delete failed\"") != NULL,
           "...a delete that fails says so in the words both consoles use");
        {
            char seg[202];
            memset(seg, 'm', 200); seg[200] = 0;
            int k = snprintf(rp, sizeof(rp), "/api/fs/mkdir?path=%s", SHOP_DATA_DIR);
            for (int i = 0; i < 4; i++) k += snprintf(rp + k, sizeof(rp) - (size_t)k, "/%s", seg);
            call_fs(rp, NULL, out, sizeof(out));
            struct stat ds;
            ok(strlen(rp + 19) > 800 && strstr(out, "\"ok\":true") && stat(rp + 19, &ds) == 0 && S_ISDIR(ds.st_mode),
               "fs/mkdir makes a 4-level path of 200-character names - mkparents no longer cuts at 512 bytes");
        }
        snprintf(f1, sizeof(f1), "%s/afile", SHOP_DATA_DIR);
        put_file(f1, "x", 1);
        snprintf(rp, sizeof(rp), "/api/fs/mkdir?path=%s/sub", f1);
        call_fs(rp, NULL, out, sizeof(out));
        ok(strstr(out, "\"error\":\"mkdir failed\"") != NULL,
           "...and one that cannot be made says so in the words both consoles use");
        call_fs("/api/fs/mkdir?path=/system_data/x", NULL, out, sizeof(out));
        ok(strstr(out, "403 ") && strstr(out, "outside the folders the shop may change"), "mkdir stays inside its roots");
        ok(fs_mutable_path_allowed("/data/x") && fs_mutable_path_allowed("/user/data/x") &&
           fs_mutable_path_allowed("/mnt/usb0/homebrew") && fs_mutable_path_allowed("/mnt/ext1") &&
           fs_mutable_path_allowed("/mnt/usb123/x") && !fs_mutable_path_allowed("/mnt/usbfoo/x") &&
           !fs_mutable_path_allowed("/mnt/usb9999/x") && !fs_mutable_path_allowed("/mnt/usb/x") &&
           !fs_mutable_path_allowed("/system_data/x") && !fs_mutable_path_allowed("/data/../x"),
           "mkdir's roots: /data, /user/data and a drive numbered with one to three digits - as the PS4's");
        int unk = 0;
        const char *ops[] = { "/api/fs/foo?path=/x", "/api/fs/statx?path=/x", "/api/fs/readme?path=/x",
                              "/api/fs/write?path=/x", "/api/fs/checkx?path=/x", "/api/fs/?path=/x", NULL };
        for (int i = 0; ops[i]; i++) {
            call_fs(ops[i], NULL, out, sizeof(out));
            if (strstr(out, "404 ") && strstr(out, "{\"ok\":false,\"error\":\"unknown fs op\"}")) unk++;
        }
        ok(unk == 6, "an op is its whole name: statx, readme, a GET of write, checkx, foo and none are each "
                     "404 unknown fs op - the one answer both consoles give");

        /* fs/read honours Range, as the PS4 does */
        snprintf(f1, sizeof(f1), "%s/r.bin", ROOTDIR);
        put_file(f1, "0123456789", 10);
        snprintf(rp, sizeof(rp), "/api/fs/read?path=%s", f1);
#define RG(r) "GET /api/fs/read HTTP/1.1\r\nHost: 10.0.0.2\r\nRange: " r "\r\n\r\n"
        call_fs(rp, RG("bytes=0-3"), out, sizeof(out));
        ok(strstr(out, "206 ") && strstr(out, "Content-Range: bytes 0-3/10\r\n") && strstr(out, "Content-Length: 4\r\n") &&
           !strcmp(json_of(out), "0123"), "fs/read: Range bytes=0-3 is 206 with Content-Range and those four bytes");
        call_fs(rp, RG("bytes=-4"), out, sizeof(out));
        ok(strstr(out, "206 ") && strstr(out, "Content-Range: bytes 6-9/10\r\n") && !strcmp(json_of(out), "6789"),
           "...bytes=-4 is the last four");
        call_fs(rp, RG("bytes=8-"), out, sizeof(out));
        int r1 = strstr(out, "206 ") && !strcmp(json_of(out), "89");
        call_fs(rp, RG("bytes=3-100"), out, sizeof(out));
        int r2 = strstr(out, "Content-Range: bytes 3-9/10\r\n") && !strcmp(json_of(out), "3456789");
        call_fs(rp, RG("Bytes=0-0, 5-6"), out, sizeof(out));
        int r3 = strstr(out, "Content-Range: bytes 0-0/10\r\n") && !strcmp(json_of(out), "0");
        ok(r1 && r2 && r3, "...an open end, an end past the file (cut to it), and the first range of a list");
        call_fs(rp, RG("bytes=10-"), out, sizeof(out));
        int u1 = strstr(out, "416 ") && strstr(out, "Content-Range: bytes */10\r\n") && !json_of(out)[0];
        call_fs(rp, RG("bytes=5-3"), out, sizeof(out));
        int u2 = strstr(out, "416 ") != NULL;
        ok(u1 && u2, "...a start past the end, or after the end, is 416 Range Not Satisfiable");
        call_fs(rp, NULL, out, sizeof(out));
        ok(strstr(out, "200 OK") && strstr(out, "Accept-Ranges: bytes\r\n") && !strcmp(json_of(out), "0123456789"),
           "...no Range is 200 with the whole file and Accept-Ranges: bytes");
        int w = 0;
        const char *junk[] = { RG("bytes=x-y"), RG("bytes=-0"), RG("items=0-3"), RG("bytes=0-3x"), RG("bytes=-"), NULL };
        for (int i = 0; junk[i]; i++) {
            call_fs(rp, junk[i], out, sizeof(out));
            if (strstr(out, "200 OK") && !strcmp(json_of(out), "0123456789")) w++;
        }
        ok(w == 5, "...and a Range this does not read is the whole file, as the standard says - never a guess");
        snprintf(f1, sizeof(f1), "%s/empty.bin", ROOTDIR);
        put_file(f1, "", 0);
        snprintf(rp, sizeof(rp), "/api/fs/read?path=%s", f1);
        call_fs(rp, RG("bytes=0-"), out, sizeof(out));
        ok(strstr(out, "416 ") != NULL, "...an empty file cannot satisfy any range (416), as on the PS4");
#undef RG
    }

    /* ---- a write into new folders past 511 bytes, and a part kept when its rename fails ---- */
    {
        char seg[202], deep[900], durl[1000];
        memset(seg, 'w', 200); seg[200] = 0;
        int k = snprintf(deep, sizeof(deep), "%s", ROOTDIR);
        for (int i = 0; i < 3; i++) k += snprintf(deep + k, sizeof(deep) - (size_t)k, "/%s", seg);
        snprintf(deep + k, sizeof(deep) - (size_t)k, "/f.bin");
        snprintf(durl, sizeof(durl), "/api/fs/write?path=%s", deep);
        upload(durl, 5, "DEEP!", 5, reply, sizeof(reply));
        ok(strlen(deep) > 600 && strstr(reply, "\"ok\":true") && same_file(deep, "DEEP!", 5),
           "a write into three new folders of 200-character names lands - mkparents made every one of them");
        char rdst[800], rpart[820], rurl[900], inner[850];
        snprintf(rdst, sizeof(rdst), "%s/rnf.bin", ROOTDIR);
        snprintf(rpart, sizeof(rpart), "%s.part", rdst);
        snprintf(inner, sizeof(inner), "%s/keep", rdst);
        mkdir(rdst, 0777);
        put_file(inner, "k", 1);                 /* a folder that is not empty: no rename lands on it */
        snprintf(rurl, sizeof(rurl), "/api/fs/write?path=%s&resume=1", rdst);
        upload(rurl, 4, "ABCD", 4, reply, sizeof(reply));
        ok(strstr(reply, "500 ") && strstr(reply, "\"error\":\"rename failed\"") && fsz(rpart) == 4,
           "a part that cannot become the file is KEPT when the send asked to resume - every byte of it arrived");
        unlink(rpart);
        snprintf(rurl, sizeof(rurl), "/api/fs/write?path=%s", rdst);
        upload(rurl, 4, "ABCD", 4, reply, sizeof(reply));
        ok(strstr(reply, "rename failed") && fsz(rpart) < 0, "...and removed when it did not");
        unlink(inner); rmdir(rdst);
        snprintf(rdst, sizeof(rdst), "%s/replace-me.bin", ROOTDIR);
        put_file(rdst, "old", 3);
        snprintf(rurl, sizeof(rurl), "/api/fs/write?path=%s", rdst);
        upload(rurl, 4, "NEW!", 4, reply, sizeof(reply));
        ok(strstr(reply, "\"ok\":true") && same_file(rdst, "NEW!", 4), "...and an existing file is still replaced");
    }

    /* ---- 3.99.5 (CONTRACT C4, E6, F2) ---- */
    {
#define UA "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 HeadlessChrome/155\r\n"
        char out[4096];
        /* the new state-changing routes are in route_changes_state; the restart poll is not */
        static const char *const CH[] = { "/api/download/cancel?job=3", "/api/payloads/apply?name=x.elf",
                                          "/api/payloads/record?sha=x", "/api/payloads/taken?tid=x",
                                          "/api/payloads/step?job=1", NULL };
        int all = 1;
        for (int i = 0; CH[i]; i++) if (!route_changes_state(CH[i], 1)) all = 0;
        ok(all, "download/cancel and the four new payload routes change state (route_changes_state)");
        ok(!route_changes_state("/api/payloads/restarted?id=1", 0),
           "...and the restart poll does not: it only reads");
        ok(gate("GET /api/download/cancel?job=4 HTTP/1.1\r\nHost: 127.0.0.1:18903\r\n" UA
                "Sec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: image\r\n\r\n", out, sizeof(out)) == 1 &&
           strstr(out, "not a page or an image"),
           "a download cancel a browser loaded as an image is refused - an <img> cannot stop a download");
        ok(gate("POST /api/payloads/apply?name=x.elf HTTP/1.1\r\nHost: 127.0.0.1:18903\r\n" UA
                "Sec-Fetch-Mode: navigate\r\nSec-Fetch-Dest: iframe\r\nContent-Length: 0\r\n\r\n",
                out, sizeof(out)) == 1, "...and so is an apply posted by a navigation");
        /* E6: a JSON answer is never cached; a static one keeps its own rules */
        int sv[2];
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        send_json(sv[0], "{\"ok\":true}");
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        ok(strstr(out, "Cache-Control: no-store\r\n") != NULL, "a JSON answer says Cache-Control: no-store");
        socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
        send_status(sv[0], "404 Not Found", "text/plain", "not found");
        read_all_after_close(sv[0], sv[1], out, sizeof(out));
        ok(strstr(out, "no-store") == NULL, "...and a text answer does not");
        /* F2: /data/homebrew for an app_root item, one copy per title */
        char hb[900], buf[400];
        snprintf(hb, sizeof(hb), "%s/hb", ROOTDIR); mkdir(hb, 0777);
        snprintf(hb, sizeof(hb), "%s/hb/FAKE77031", ROOTDIR); mkdir(hb, 0777);
        const char *r1 = archive_root_refusal("/data/homebrew", "FAKE77031", buf, sizeof(buf));
        ok(r1 && strstr(r1, "FAKE77031 is already in") && strstr(r1, "so a second copy is not made"),
           "/data/homebrew is refused for a title already in the console's own root - never two copies");
        ok(archive_root_refusal("/data/homebrew", "FAKE77032", buf, sizeof(buf)) == NULL,
           "...and allowed for a title that is not");
        const char *r3 = archive_root_refusal("/data/homebrew", "", buf, sizeof(buf));
        ok(r3 && strstr(r3, "needs its title id"), "...and refused when the page names no title");
        ok(archive_root_refusal(HOMEBREW_DIR, "FAKE77031", buf, sizeof(buf)) == NULL &&
           archive_root_refusal("/mnt/usb0/homebrew", "X", buf, sizeof(buf)) == NULL,
           "the console's own root and a USB drive are allowed, as before");
        const char *r5 = archive_root_refusal("/mnt/ext0/homebrew", "X", buf, sizeof(buf));
        ok(r5 && strstr(r5, "apps are installed to the drive this console mounts them from"),
           "any other root is refused with the sentence it always had");
        rmdir(hb);
        /* E6: two PCs of one version, in one order for every window - by address, as numbers */
        ok(pc_ip_order("10.0.0.9", "10.0.0.70") < 0 && pc_ip_order("10.0.0.70", "10.0.0.9") > 0 &&
           pc_ip_order("10.0.0.70", "10.0.0.70") == 0 && pc_ip_order("192.168.1.2", "10.0.0.1") > 0,
           "companions of one version are ordered by address, numerically (10.0.0.9 before 10.0.0.70)");
#undef UA
    }

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

FUNCS = ("hexval", "qparam_raw", "qparam", "qparam_fit", "url_decode", "fs_param_path", "strcasestr_local",
         "req_header_value", "host_is_private", "request_host_ok", "header_end", "request_target",
         "cors_lines", "cors_origin_ok", "cors_note",
         "opaque_origin_ok", "origin_is_opaque",
         "request_origin_ok", "sec_fetch_ok", "pms_request_marked", "request_may_kick",
         "route_changes_state", "write_all", "write_all_checked", "send_status", "request_refused",
         "preflight_answer",
         "send_json", "json_escape", "mkparents", "under_homebrew_root", "fs_write_path_allowed",
         "part_path_allowed",
         "mnt_drive_state", "fs_free_bytes_for", "is_incoming_upload", "accepts_gzip",
         "now_ms_local", "fsw_enter", "fsw_leave", "fsw_busy_locked", "fsw_retire_if_idle",
         "parts_ledger_read", "parts_line_path", "ledger_replace", "parts_evict_and_add", "parts_note",
         "tombs_reserve", "tomb_free", "upload_stale_unlink", "uploads_sweep_walk", "uploads_sweep_in",
         "fs_write_need",
         "req_content_length", "q_number", "fs_recv_write", "fs_drain_body", "refuse_drain", "uploads_in_flight",
         "fswrite_thread", "fs_write_serve", "read_request_head", "read_body_within",
         "post_body_read", "path_ext_is", "payload_place_vet", "file_equals_mem", "extract_web",
         "pc_addr_ok", "pc_register", "pc_ip_order", "pcs_dial_sig", "pms_sha256_init", "pms_sha256_block",
         "pms_sha256_update", "pms_sha256_final", "sha256_file", "job_set", "fetch_target_fits",
         "fetch_name_from_url", "ar_local_worker",
         "fs_mutable_path_allowed", "archive_root_refusal", "engine_fetch_local",
         "fs_deletable_path", "fs_read_range", "fs_send_read", "fs_send_stat", "fs_send_list", "fs_route")

REGIONS = (
    ("#define CORS_FD_MAX", "static char g_cors_origin[CORS_FD_MAX][CORS_ORIGIN_MAX];"),
    ("#define HOST_NOT_ALLOWED_JSON", "\"shop by the console's address"),
    ("#define FS_BAD_SIZE_JSON", "\"the file's size in bytes, so it could not check"),
    ("#define FS_BAD_RESUME_JSON", "\"again.\\\"}\""),
    ("#define TOMB_NAME_MAX", "#define TOMB_NAME_MAX"),
    ("#define HOMEBREW_DIR", "#define HOMEBREW_DIR"),
    ("#define POST_BODY_MAX", "#define POST_BODY_MAX"),
    ("static const char *HOMEBREW_ROOTS[] = {", "};"),
    ("#define COPY_BUF_BYTES", "#define COPY_BUF_BYTES"),
    ("#define PC_MAX 8", "static pthread_mutex_t g_pcs_lock"),
    ("#define PC_DIAL_STALE_MS", "#define PC_DIAL_STALE_MS"),
    # The download job record (two regions: the extractor reads sixty lines at most).
    ("enum { JOB_IDLE = 0", "int       ar_keep;"),
    # 3.99.5: the payloads half of the job record, between the two (CONTRACT A1 `job`, D2).
    ("/* ---- 3.99.5: A PAYLOADS & HOMEBREWS JOB", "struct { char k[12];"),
    ("} dl_job_t;", "static pthread_mutex_t g_job_mtx"),
    ("/* ---------------- SHA-256 ---", "#define PMS_ROR"),
    ("#define PATH_TOO_LONG_JSON", "#define QFIT_REFUSAL"),
    ("#define UPLOAD_INCOMING_DIR", "#define UPLOAD_INCOMING_DIR"),
    ("#define FSW_SLOTS", "static pthread_mutex_t g_fsw_lock"),
    ("#define UPLOAD_DIR ", "static pthread_mutex_t g_parts_lock"),
    ("#define FS_WRITE_FILL", "#define FS_WRITE_MAX_LEN"),
    ("#define Q_NUMBER_DIGITS", "#define Q_NUMBER_DIGITS"),
    ("#define FS_DRAIN_BYTES", "#define FS_DRAIN_MS"),
    ("typedef struct { int fd, n, hl, check, kick;", "static pthread_mutex_t g_uploads_lock"),
    ("#define REQ_HEAD_DEADLINE_MS", "#define REQ_READ_TIMEOUT_S"),
    ("#define REQ_BODY_DEADLINE_MS", "#define REQ_BODY_DEADLINE_MS"),
    ("#define BODY_INCOMPLETE_JSON", '"did not arrive in full'),
    ("#define HEADER_INCOMPLETE_JSON", '"page and try again.'),
    ("#define OPAQUE_ORIGIN_JSON", '"console\'s or the PC\'s address'),
    ("typedef struct { char *tomb, *orig; long long size; } tomb_t;", "typedef struct { tomb_t *v; int n, cap; } tombs_t;"),
    ("#define PLACE_MAX_BYTES", "#define PLACE_MAX_BYTES"),
    ("#define FS_LIST_MAX_BYTES", "#define FS_LIST_MAX_BYTES"),
    ("#define FS_OUTSIDE_JSON", '"change\\"}"'),
)

# Text swaps made in the LIFTED copy only, each of which must find its text (or the gate fails):
# the test's own allow-list, three waits shortened, the extractor kept out of the real /data, the
# sweep's tombstone unlink and the ledger's first rename watched.
SWAPS = {
    "fs_recv_write": [("if (!fs_write_path_allowed(path)) {", "if (!test_path_allowed(path)) {")],
    "uploads_sweep_in": [("if (part_path_allowed(lp)) {", "if (test_part_allowed(lp)) {")],
    # The tombstone's unlink, through a hook that sees whether either lock is still held.
    "tomb_free": [("if (unlink(tomb) == 0) {", "if (test_unlink_tomb(tomb) == 0) {")],
    # The ledger's first rename, through a hook that sees whether the old list is still there.
    "ledger_replace": [("if (rename(tmp, ledger) == 0) return 0;", "if (test_rename_first(tmp, ledger) == 0) return 0;")],
    "payload_place_vet": [("if (!fs_write_path_allowed(src)) {", "if (!test_path_allowed(src)) {")],
    # the console's own root, inside this test's folder
    "archive_root_refusal": [('snprintf(other, sizeof(other), "%s/%s", HOMEBREW_DIR, atid);',
                              'snprintf(other, sizeof(other), "%s/hb/%s", ROOTDIR, atid);')],
    "extract_web": [('mkdir("/data", 0777);', ""), ('mkdir("/data/pkg-mutant-shop", 0777);', "")],
    "#define FSW_SLOTS": [("#define FSW_WAIT_MS 10000", "#define FSW_WAIT_MS 1500")],
    "#define REQ_HEAD_DEADLINE_MS": [("#define REQ_HEAD_DEADLINE_MS 10000", "#define REQ_HEAD_DEADLINE_MS 1500")],
    "#define REQ_BODY_DEADLINE_MS": [("#define REQ_BODY_DEADLINE_MS 10000", "#define REQ_BODY_DEADLINE_MS 1500")],
}


def body_of(src, name):
    """The text of one function in server.c, for the source checks below."""
    lines = src.split("\n")
    t = defn(lines, name)
    return t or ""


def source_checks(src):
    """What a compiled harness cannot see: which clock and which signature the memos use."""
    bad = []
    for fn in ("tree_bytes_cached", "lib_build_and_store", "build_library_json", "build_installed_json"):
        b = body_of(src, fn)
        code = re.sub(r"/\*.*?\*/", "", b, flags=re.S)
        if not b or "time(NULL)" in code or "now_ms_local()" not in code:
            bad.append("%s must time its ceiling with now_ms_local(), not the wall clock" % fn)
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "lib_sig"), flags=re.S)
    if "pcs_dial_sig()" not in b:
        bad.append("lib_sig must cover the companions the merge would dial (pcs_dial_sig)")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "build_library_json_raw"), flags=re.S)
    if "g_peer_cache_pcs == pcs_now" not in b or "g_peer_cache_pcs = pcs_merged" not in b:
        bad.append("the peer snapshot must be served only for the PCs it was merged from")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "fs_recv_write"), flags=re.S)
    if "O_APPEND" in b:
        bad.append("fs_recv_write must position its writes (lseek), never open the .part O_APPEND")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "fswrite_thread"), flags=re.S)
    if "fs_drain_body(" not in b:
        bad.append("the upload worker must drain the body after an early refusal")
    if "#define FSW_WAIT_MS 10000" not in src or "#define REQ_HEAD_DEADLINE_MS 10000" not in src:
        bad.append("the in-flight wait and the header deadline are 10 s each (the contract)")
    if "#define FS_DRAIN_BYTES (16LL << 20)" not in src or "#define FS_DRAIN_MS    2000" not in src:
        bad.append("the drain after an early refusal is bounded at 16 MiB and 2 s")
    # The accept loop hands /api/fs/check to the worker, and the route stays read-only.
    m = re.search(r"static int route_changes_state\(.*?\n}\n", src, re.S)
    if not m or "/api/fs/check" in m.group(0):
        bad.append("/api/fs/check is read-only: it must not be in route_changes_state")
    code = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    # The upload and the check may shut a stale try down only with the page's mark (request_may_kick),
    # handed through to the worker - never on sec_fetch_ok alone, which no browser feeds at this address.
    if (code.count("int may_kick = request_may_kick(buf);") != 2 or "may_kick = sec_fetch_ok(" in code or
            "fs_write_serve(cl, path, buf, n, hl, 1, may_kick)" not in code or
            "fs_recv_write(cl, path, buf, hl, 0, 1, may_kick)" not in code or
            "fs_write_serve(cl, path, buf, n, hl, 0, may_kick)" not in code or
            "fs_recv_write(cl, path, buf, hl, n - hl, 0, may_kick)" not in code):
        bad.append("the accept loop must hand POST /api/fs/write and GET /api/fs/check to the worker with "
                   "may_kick = request_may_kick(buf) - the page's X-PMS-Request mark - and nothing else")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "request_may_kick"), flags=re.S)
    if ("pms_request_marked(req)" not in b or "sec_fetch_ok(req)" not in b or
            "!origin_is_opaque(req)" not in b or "request_host_ok(req)" not in b):
        bad.append("request_may_kick must ask for the mark, a private Host, sec_fetch_ok and a real "
                   "origin, all four (N4)")
    # An upload whose header never ended is refused before anything is handed on.
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "fswrite_thread"), flags=re.S)
    b2 = re.sub(r"/\*.*?\*/", "", body_of(src, "fs_write_serve"), flags=re.S)
    if "j->check, j->kick)" not in b or "j->kick = may_kick;" not in b2:
        bad.append("the upload worker must carry may_kick from the accept loop to fs_recv_write")
    m = re.search(r'if \(is_write\) \{.*?fs_write_serve\(', code, re.S)
    if (not m or not re.search(r'if \(!hend\) \{\s*send_status\(cl, "431 Request Header Fields Too Large", '
                               r'"application/json",\s*UPLOAD_HEADER_INCOMPLETE_JSON\);\s*refuse_drain\(cl, buf, n\);',
                               m.group(0))):
        bad.append("POST /api/fs/write with no end of header must be refused (431 header_incomplete, drained) "
                   "before the worker is given it")
    m = re.search(r'if \(is_check\) \{.*?fs_write_serve\(', code, re.S)
    if (not m or not re.search(r'if \(!hend\) \{\s*send_status\(cl, "431 Request Header Fields Too Large", '
                               r'"application/json",\s*HEADER_INCOMPLETE_JSON\);\s*if \(unread\) refuse_drain\(cl, buf, n\);',
                               m.group(0))):
        bad.append("GET /api/fs/check with no end of header must be refused (431, drained when still arriving)")
    # EVERY REFUSAL OF A REQUEST STILL ARRIVING IS DRAINED (round 6): the 414, the gate's 403 and the
    # NUL's 431, for a POST or a header too long for the buffer - closing on unread bytes is a reset.
    if ("int unread = is_post || (!hend && n >= (int)sizeof(buf) - 1);" not in code or
            not re.search(r'"414 URI Too Long", "application/json", PATH_TOO_LONG_JSON\);\s*'
                          r'if \(unread\) refuse_drain\(cl, buf, n\);\s*close\(cl\);', code) or
            not re.search(r'if \(request_refused\(cl, buf, path, is_post, is_options\)\) \{\s*'
                          r'if \(unread\) refuse_drain\(cl, buf, n\);\s*close\(cl\);', code) or
            "if (fs_recv_write(cl, path, buf, hl, n - hl, 0, may_kick) == 1)\n                    fs_drain_body(" not in code):
        bad.append("the accept loop must drain every refusal of a POST or an unfinished header (414, the gate, "
                   "the inline upload) through refuse_drain, so the client reads it rather than a reset")
    # A NUL IN THE HEADER: refused (431) before anything reads the header, and before the target.
    nul = re.search(r'if \(memchr\(buf, 0, hend \? \(size_t\)\(hend - buf\) : \(size_t\)n\)\) \{\s*'
                    r'send_status\(cl, "431 Request Header Fields Too Large", "application/json",\s*'
                    r'HEADER_INCOMPLETE_JSON\);\s*if \(unread\) refuse_drain\(cl, buf, n\);', code)
    if not nul or nul.start() > code.find("if (request_target(buf, path, sizeof(path)) < 0) {"):
        bad.append("a header holding a NUL must be refused 431 header_incomplete before the target or the gate read it")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "post_body_read"), flags=re.S)
    if (b.count("refuse_drain(cl, buf, n);") != 3 or "atoi(" in b or
            "int lr = req_content_length(buf, (int)(body - buf), &want);" not in b or
            "if (lr < 0 || want > POST_BODY_MAX) {" not in b):
        bad.append("post_body_read must read Content-Length as a number (req_content_length), answer 413 for one "
                   "that is not a length or is over POST_BODY_MAX, and drain its 431, 413 and 503")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "fs_recv_write"), flags=re.S)
    rn, ul = b.find("if (rename(part, path) != 0) {"), b.find("unlink(path);")
    if (rn < 0 or ul < 0 or ul < rn or "if (!resume) unlink(part);" not in b or
            "return failed == 2 ? 1 : 0;" not in b or
            "The console could not write the file - the drive may be full or " not in b):
        bad.append("fs_recv_write must rename before it clears the way (the PS4's order), keep a resumable part "
                   "when the rename fails, say which break a short write was, and have a write failure drained")
    # The fs routes in one function, reached by GET and by POST.
    if "if (!strncmp(path, \"/api/fs/\", 8)) { fs_route(fd, path, rawpath, req); return; }" not in code:
        bad.append("handle() must hand every /api/fs/ route to fs_route")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "handle_post"), flags=re.S)
    if not re.search(r'if \(!strncmp\(path, "/api/fs/", 8\) && strcmp\(path, "/api/fs/write"\)\) \{\s*'
                     r'handle\(fd, rawpath, NULL\);\s*return;', b):
        bad.append("handle_post must answer every /api/fs/ op but the upload as the GET does (the page deletes by POST)")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "handle"), flags=re.S)
    if 'strstr(rawpath, "' in b:
        bad.append("handle() must read query keys whole (qparam_raw), never with strstr on the target")
    # The leftover sweep runs at boot and every hour.
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "sweep_leftovers"), flags=re.S)
    if "uploads_sweep();" not in b:
        bad.append("sweep_leftovers (the boot sweep) must run uploads_sweep()")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "rest_watchdog"), flags=re.S)
    if "uploads_sweep_kick();" not in b or "3600" not in b:
        bad.append("rest_watchdog must start uploads_sweep_kick() once an hour")
    # The sweep never removes a leftover but through the table's lock - and never frees one under it,
    # nor under the ledger's.
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "upload_stale_unlink"), flags=re.S)
    if "fsw_retire_if_idle(" not in b or "tomb_free(" not in b or re.search(r"(?<![\w])unlink\(", b):
        bad.append("upload_stale_unlink must move a leftover aside only through fsw_retire_if_idle and free "
                   "it only through tomb_free")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "fsw_retire_if_idle"), flags=re.S)
    lk, ul = b.find("pthread_mutex_lock(&g_fsw_lock)"), b.find("pthread_mutex_unlock(&g_fsw_lock)")
    if (lk < 0 or ul < 0 or re.search(r"(?<![\w])unlink\(", b) or
            not (lk < b.find("fsw_busy_locked(") < b.find("rename(file, tomb)") < ul)):
        bad.append("fsw_retire_if_idle must test and RENAME under one hold of g_fsw_lock, and unlink nothing")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "uploads_sweep_in"), flags=re.S)
    un, fr = b.find("pthread_mutex_unlock(&g_parts_lock)"), b.find("tomb_free(ledger, later.v[i].tomb")
    if ("upload_stale_unlink(lp, now, &later)" not in b or un < 0 or fr < un or
            re.search(r"(?<![\w])unlink\((?!ledger\)|tmp\))", b)):
        bad.append("the ledger pass must put each listed leftover's freeing off until it has let go of "
                   "g_parts_lock, and free it through tomb_free")
    if re.search(r"unlink\(ledger\);\s*rename\(tmp, ledger\);", code) or code.count("ledger_replace(tmp, ledger)") != 2:
        bad.append("both ledger rewrites must replace it by rename first (ledger_replace), never unlink it first")
    # The generic POST body has a deadline, and the routes that take a path refuse a cut one.
    if "#define REQ_BODY_DEADLINE_MS 10000" not in src:
        bad.append("the generic POST body deadline is 10 s, like the header's")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "post_body_read"), flags=re.S)
    if "read_body_within(cl, body, have, blen)" not in b:
        bad.append("the accept loop must read a generic POST body through read_body_within (one deadline)")
    # place's own body, since 3.99.5 a function of its own (tools/test_pldmgr_c.py runs it)
    m = re.search(r'\{.*?payload_place_vet\(', re.sub(r"/\*.*?\*/", "", body_of(src, "pl_route_place"), flags=re.S), re.S)
    if (not m or 'int src_fit = qparam_fit(rawpath, "src", src, sizeof(src));' not in m.group(0) or
            'int name_fit = qparam_fit(rawpath, "name", name, sizeof(name));' not in m.group(0) or
            "if (src_fit < 0 || name_fit < 0) {" not in m.group(0) or
            "QFIT_REFUSAL(src_fit < 0 ? src_fit : name_fit)" not in m.group(0)):
        bad.append("/api/payloads/place must refuse a src or name that did not fit or holds a NUL")
    m = re.search(r'int pr = fs_param_path\(rawpath, fp, sizeof\(fp\)\);\s*if \(pr < 0\) \{[^}]*QFIT_REFUSAL\(pr\)', code)
    if not m:
        bad.append("the fs read/list/stat/mkdir/delete routes must refuse a cut path (QFIT_REFUSAL)")
    # The other values a route acts on: read whole or refused, never cut (the remaining silent cuts).
    # Each read, and the refusal right after it: the condition that tests it, then a 400 answered with
    # QFIT_REFUSAL - so a refusal made unreachable, or one that tests the wrong value, is caught too.
    fit_reads = (
        ('int dest_fit = qparam_fit(rawpath, "dest", dest, sizeof(dest));', 1, "dest_fit", "engine/fetch's dest="),
        ('int name_fit = qparam_fit(rawpath, "name", enc, sizeof(enc));', 1, "name_fit", "engine/fetch's name="),
        ('int root_fit = qparam_fit(rawpath, "root", aroot, sizeof(aroot));', 2, "root_fit", "root= (both lanes)"),
        ('int data_fit = qparam_fit(rawpath, "data", adata, sizeof(adata));', 2, "data_fit", "data= (both lanes)"),
        ('int local_fit = qparam_fit(rawpath, "local", local, sizeof(local));', 1, "local_fit", "fetch's local="),
        ('int p_fit = qparam_fit(rawpath, "path", p, sizeof(p));', 1, "p_fit", "install-local's path="),
    )
    for stmt, count, var, what in fit_reads:
        hits = [mm.start() for mm in re.finditer(re.escape(stmt), code)]
        refuse = re.compile(r'if \((?:\w+ < 0 \|\| )*%s < 0(?: \|\| \w+ < 0)*\) \{\s*send_status\(fd, "400 Bad Request", '
                            r'"application/json",\s*QFIT_REFUSAL\(' % var)
        good = 0
        for h in hits:
            if refuse.search(code, h, h + 700):
                good += 1
        if len(hits) != count or good != count:
            bad.append("%s must be read with qparam_fit and refused with QFIT_REFUSAL (%d read, %d refused, of %d)"
                       % (what, len(hits), good, count))
    # WHAT ONLY NAMES A JOB NEVER STOPS IT (3.99.5): engine/fetch's item= that does not fit is left out
    # and said, its title= is clipped - neither refuses the download the page asked for.
    fi = code.find('int item_fit = qparam_fit(rawpath, "item", item, sizeof(item));')
    if (fi < 0 or "if (item_fit < 0) {" not in code[fi:fi + 400] or "item[0] = 0;" not in code[fi:fi + 400] or
            "QFIT_REFUSAL(item_fit" in code or "title_fit" in code or
            'qparam(rawpath, "title", ititle, sizeof(ititle));' not in code):
        bad.append("engine/fetch's item= and title= only name the job: an item that does not fit is dropped "
                   "and logged, a title is clipped, and neither refuses the download")
    # FETCH'S pm= IS THAT PAYLOAD'S OWN COPY (the G4 trace, c5-helper-pm-contradicts-f2-stem): decided
    # by pl_fetch_pm_pick - the rule apply holds its pm to, which tools/test_pldmgr_c.py runs - before
    # the job lock (it may log), and only its answer reaches the job.
    fe = code.find('if (!strcmp(path, "/api/engine/fetch")) {')
    fl = code.find("pthread_mutex_lock(&g_job_mtx);\n        pl_phb_job_keep_locked();", fe)
    fp = code.find("pl_fetch_pm_pick(pmf, name, pm_take, sizeof(pm_take));", fe)
    fs = code.find('snprintf(g_job.pm_file, sizeof(g_job.pm_file), "%s", pm_take);', fe)
    fu = code.find("pthread_mutex_unlock(&g_job_mtx);", fl)
    if (fe < 0 or not (fe < fp < fl < fs < fu) or
            code[fe:fu].count('snprintf(g_job.pm_file, sizeof(g_job.pm_file), "%s", pm_take);') != 1 or
            code[fe:fu].replace('snprintf(g_job.pm_file, sizeof(g_job.pm_file), "%s", pm_take);', "").count("g_job.pm_file") != 0 or
            "if (!strcmp(ps, ns) || !strcmp(ps, run)) {" not in body_of(src, "pl_fetch_pm_pick")):
        bad.append("engine/fetch must take pm= only through pl_fetch_pm_pick (that payload's own copy, the "
                   "rule apply uses), decided before the job lock, and store nothing else as the job's pm")
    for old in ('qparam(rawpath, "root", aroot, sizeof(aroot));', 'qparam(rawpath, "data", adata, sizeof(adata));',
                'if (!qparam(rawpath, "dest", dest, sizeof(dest)) || dest[0] != \'/\')',
                'if (qparam(rawpath, "name", enc, sizeof(enc)))', 'if (!qparam(rawpath, "path", p, sizeof(p))'):
        if old in code:
            bad.append("a value is still read with plain qparam, which cuts it silently: %s" % old)
    # A body that did not arrive in full never reaches a handler.
    if ("const char *body = post_body_read(cl, buf, n, (int)sizeof(buf), &heap);" not in code or
            "if (body) handle_post(cl, path, body);" not in code or
            "handle_post(cl, path, body ? body : \"\")" in code):
        bad.append("the accept loop must take a POST body through post_body_read and call handle_post only "
                   "with a whole one")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "post_body_read"), flags=re.S)
    m = re.search(r"if \(have < blen\) \{\s*send_status\(cl, \"408 Request Timeout\", \"application/json\", "
                  r"BODY_INCOMPLETE_JSON\);\s*return NULL;", b)
    if not m or b.find("read_body_within(") > m.start():
        bad.append("post_body_read must answer 408 body_incomplete when the body is short, after reading it")
    # ONE GATE in front of every route; the target read whole before it (N5), then is_write/is_check.
    gc = code.find("if (request_refused(cl, buf, path, is_post, is_options)) {")
    tgt = code.find("            if (request_target(buf, path, sizeof(path)) < 0) {")
    if (gc < 0 or 'int is_options = !strncmp(buf, "OPTIONS ", 8);' not in code or
            tgt < 0 or not (tgt < gc) or '"414 URI Too Long"' not in code or
            "(is_get || is_post || is_head || is_options) &&" in code or
            not re.search(r'int is_write = is_post && !strncmp\(path, "/api/fs/write", 13\) &&\s*'
                          r"\(path\[13\] == 0 \|\| path\[13\] == '\?'\);", code) or
            not re.search(r'int is_check = is_get && !strncmp\(path, "/api/fs/check", 13\) &&\s*'
                          r"\(path\[13\] == 0 \|\| path\[13\] == '\?'\);", code) or
            not (0 <= gc < code.find("if (is_write) {") and gc < code.find("if (is_check) {")) or
            "} else if (is_options) {" not in code or "if (!request_origin_ok(buf))" in code):
        bad.append("the request target must be read whole (414 if not), then one gate (request_refused) "
                   "in front of the upload, the check and the pre-check")
    rr = re.sub(r"/\*.*?\*/", "", body_of(src, "request_refused"), flags=re.S)
    # N1 then N2, both on an /api/ route or a pre-check; then a public name; then sec_fetch.
    h_, o_, p_, s_ = (rr.find("(api || is_options || pkg) && !request_host_ok(req)"),
                      rr.find("(api || is_options) && origin_is_opaque(req)"),
                      rr.find("!request_origin_ok(req)"), rr.find("changes && !sec_fetch_ok(req)"))
    if (min(h_, o_, p_, s_) < 0 or not (h_ < o_ < p_ < s_) or "HOST_NOT_ALLOWED_JSON" not in rr or
            "OPAQUE_ORIGIN_JSON" not in rr or 'int api = !strncmp(path, "/api/", 5);' not in rr or
            'int pkg = !strncmp(path, "/pkgfile/", 9);' not in rr or
            "int changes = route_changes_state(path, is_post);" not in rr):
        bad.append("request_refused must refuse, in order: a non-private Host on an /api/ route or pre-check "
                   "(N1), an opaque origin on the same (N2), a public name anywhere, a state-changing route "
                   "loaded as a page")
    if '"Access-Control-Allow-Headers: Content-Type, X-PMS-Request\\r\\n"' not in code:
        bad.append("the OPTIONS answer must approve X-PMS-Request (and keep Content-Type)")
    # N3: no answer ever says Access-Control-Allow-Origin: *, and the echo is the request's own Origin.
    if "Access-Control-Allow-Origin: *" in code:
        bad.append("no answer may carry Access-Control-Allow-Origin: * (N3) - echo the private origin or none")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "cors_lines"), flags=re.S)
    if ("Access-Control-Allow-Origin: %s" not in b or "Vary: Origin" not in b):
        bad.append("cors_lines must echo the noted origin with Vary: Origin, or send Vary: Origin alone (N3)")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "cors_note"), flags=re.S)
    if "cors_origin_ok(" not in b or 'req_header_value(req, "origin:"' not in b:
        bad.append("cors_note must take the echo from the request's own Origin, and only a cors_origin_ok one")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "request_host_ok"), flags=re.S)
    if ("host_is_private(v, (size_t)(e - v))" not in b or 'strncasecmp(p, "host:", 5)' not in b or
            "return 1;" not in b or "req_header_value(" in b):
        bad.append("request_host_ok must read EVERY Host line (host_is_private on each), and pass a request "
                   "with none (N1)")
    # A dest and a name that fit alone but not together in the job are refused, never cut.
    m = re.search(r'if \(!fetch_target_fits\(dest, name\)\) \{\s*send_status\(fd, "400 Bad Request", '
                  r'"application/json", PATH_TOO_LONG_JSON\);\s*return;', code)
    fill = code.find('snprintf(g_job.final, sizeof(g_job.final), "%s/%s", dest, name);')
    if not m or fill < 0 or m.start() > fill or "char local[sizeof(g_job.final)]" not in code:
        bad.append("the URL lane must refuse a dest and a name that do not fit the job's fields together "
                   "(fetch_target_fits) before it fills them, and fetch?local= must read the archive into a "
                   "buffer the size of the job's own field")
    b = re.sub(r"/\*.*?\*/", "", body_of(src, "post_body_read"), flags=re.S)
    if not re.search(r'if \(!body\) \{\s*send_status\(cl, "431 Request Header Fields Too Large", '
                     r'"application/json",\s*HEADER_INCOMPLETE_JSON\);\s*refuse_drain\(cl, buf, n\);\s*'
                     r'return NULL;\s*\}', b):
        bad.append("post_body_read must answer 431 header_incomplete when the header never ended")
    return bad


# THE DEFERRED LIST GROWS, UNDER AddressSanitizer. A sweep of >16 stale ledger-listed parts grows the
# tombs_t list past its first block, and a cap that does not grow (the verifier's W7) writes one
# tomb_t past a heap allocation - which does not reliably crash a plain build, so this lifts
# tombs_reserve and the tomb typedefs on their own, reserves 40 as upload_stale_unlink does, and runs
# it under -fsanitize=address, where the overflow is a hard error. Skips (and says so) with no ASan.
ASAN_TOMBS = r'''
#include <stdlib.h>
#include <string.h>
#define TOMB_NAME_MAX 1200
typedef struct { char *tomb, *orig; long long size; } tomb_t;
typedef struct { tomb_t *v; int n, cap; } tombs_t;
%s
int main(void) {
    tombs_t l = { NULL, 0, 0 };
    for (int i = 0; i < 40; i++) {
        if (!tombs_reserve(&l, "orig")) return 2;      /* out of memory - not what we test */
        l.v[l.n].tomb[0] = 0;                          /* as upload_stale_unlink writes it */
        l.v[l.n].size = i;
        l.n++;
    }
    long long s = 0;
    for (int i = 0; i < l.n; i++) { s += l.v[i].size; free(l.v[i].tomb); free(l.v[i].orig); }
    free(l.v);
    return s == 40 * 39 / 2 ? 0 : 3;
}
'''


def asan_tombs_check(src):
    """tombs_reserve must grow past its first block - run under ASan so a stuck cap is a hard error."""
    lines = src.split("\n")
    fn = defn(lines, "tombs_reserve")
    if fn is None:
        return ["tombs_reserve not found in server.c"]
    work = tempfile.mkdtemp(prefix="pms-asan-")
    try:
        c = os.path.join(work, "a.c")
        io.open(c, "w", encoding="utf-8", newline="\n").write(ASAN_TOMBS % fn)
        p = os.path.abspath(c).replace("\\", "/")
        wc = "/mnt/%s%s" % (p[0].lower(), p[2:])
        exe = "/tmp/pms-asan-%d" % os.getpid()
        cmd = ('cc -O1 -g -fsanitize=address -o %s "%s" 2>/tmp/pms-asan-cc-%d.log && '
               'ASAN_OPTIONS=detect_leaks=0 %s; rc=$?; rm -f %s; exit $rc'
               % (exe, wc, os.getpid(), exe, exe))
        r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, timeout=300)
        out = (r.stdout or "") + (r.stderr or "")
        if "fsanitize" in out and ("not found" in out or "unrecognized" in out or "unsupported" in out):
            print("  (ASan unavailable - the deferred-list growth was not run under it)")
            return []
        if r.returncode != 0:
            return ["tombs_reserve failed the AddressSanitizer growth run (a cap that does not grow past "
                    "16 writes past the heap block): " + out.strip()[-300:]]
        return []
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    if not shutil.which("wsl"):
        print("SKIP: no WSL here - this gate compiles the payload's POSIX code there")
        return 0
    text = io.open(SRC, encoding="utf-8", errors="replace").read()
    bad = source_checks(text)
    bad += asan_tombs_check(text)
    lines = text.split("\n")
    parts = []
    for first, last in REGIONS:
        t = region(lines, first, last)
        if t is None:
            print("FAIL: %s not found in server.c" % first)
            return 1
        for key, swaps in SWAPS.items():
            if first.startswith(key):
                for a, b in swaps:
                    if a not in t:
                        print("FAIL: %r not found in the %s region" % (a, first))
                        return 1
                    t = t.replace(a, b)
        parts.append(t)
    for fn in FUNCS:
        t = defn(lines, fn)
        if t is None:
            print("FAIL: %s not found in server.c" % fn)
            return 1
        for a, b in SWAPS.get(fn, ()):
            if a not in t:
                print("FAIL: %s no longer contains %r" % (fn, a))
                return 1
            t = t.replace(a, b)
        parts.append(t)
    work = tempfile.mkdtemp(prefix="pms-fsw-")
    try:
        root = os.path.join(work, "root")
        os.makedirs(root)
        io.open(os.path.join(work, "t.c"), "w", encoding="utf-8", newline="\n").write(
            PRELUDE + "\n" + "\n\n".join(parts) + "\n" + DRIVER)

        def wsl_path(p):
            p = os.path.abspath(p).replace("\\", "/")
            return "/mnt/%s%s" % (p[0].lower(), p[2:])

        wroot, wc = wsl_path(root), wsl_path(os.path.join(work, "t.c"))
        # One binary per run: two runs at once (a gate and a perturbation) must not share it.
        exe = "/tmp/pms-fsw-test-%d-%s" % (os.getpid(), os.path.basename(work))
        cmd = ('cc -O1 -w -pthread -I "%s" -DROOTDIR=\'"%s"\' -o %s "%s" && %s; '
               'rc=$?; rm -f %s; exit $rc' % (wsl_path(os.path.join(ROOT, "shared")), wroot, exe, wc, exe, exe))
        r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True,
                           timeout=600)
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        if "command not found" in out and "cc" in out:
            print("SKIP: WSL has no C compiler")
            return 0
        last = out.splitlines()[-1] if out else ""
        if bad or r.returncode != 0 or "0 failure(s)" not in last:
            print("test_fs_write_c: FAIL")
            for b in bad:
                print("  FAIL: " + b)
            print("  " + out[-4000:].replace("\n", "\n  "))
            return 1
        print("test_fs_write_c: OK (%s; source checks clean)" % last)
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
