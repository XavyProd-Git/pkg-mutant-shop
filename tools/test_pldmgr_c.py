#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the PS5 payload talks to Payload Manager 0.5.x AND 0.6.0, writes where each one looks, and
reports what the console holds and runs by its BYTES.

WHAT CHANGED UNDER US. Payload Manager 0.6.0 (measured on the owner's PS5 the day it came out):
  * a GET of /loadpayload or /process_kill answers 405 - its own page sends both as a POST with
    "X-PLDMGR-Request: 1". Every load the payload made was that GET, which is how a console on
    0.6.0 could not start our installer (no installs at all) and FTP did not come back at boot;
  * every payload lives in /data/pldmgr/payloads/local/<slot>/ with a meta.json, .layout says "2",
    and the autoload list names slots - so a copy written to the old folder is read by nothing.

HOW THIS TESTS IT. The functions are LIFTED OUT OF ps5-app/onconsole/server.c BY TEXT and compiled in
WSL (the payload's socket and file code is POSIX, which a Windows compiler would only imitate).

Program 1 - the stager and its neighbours:
  * pm_send / pm_get against a Payload Manager forked off inside the test binary, answering as
    0.5.x (GET only) and as 0.6.0 (POST + header only);
  * pb_stage_named against a temporary /data, laid out as 0.5.x and as 0.6.0 - with every fixture
    a real ELF header, because since 3.99.5 a source that is not an ELF is refused (CONTRACT B4.7),
    a want_sha that does not match leaves the slot as it was, and every copy goes through a .part
    of its own (G5.4);
  * pm_slot_find's PRIMARY slot (A1.1): the one autoload.txt names, else the one named after the
    stem, else the first by name - never whichever readdir lists first;
  * pm_stem, the one stem rule, as a fixpoint (E8);
  * json_escape, which every reply goes through: well-formed UTF-8 passes whole, anything else is
    dropped;
  * pb_log_add, the boot log's only appender: bounded, and payload_bootstrap uses nothing else.

Program 2 - THE PAYLOAD FACTS (3.99.5, CONTRACT A1-A5, B2-B4, C3.3, C4, D2): the whole block from
"WHAT THIS CONSOLE HOLDS AND RUNS" to pl_startup, with a Payload Manager in a thread of the test that
lists, kills and starts fake processes:
  * the sha cache: a reader never hashes, the worker names the file, the cache is persisted and a
    stale entry is never used; our own ELF is named by the APP_VERSION inside it (A3 step 0);
  * the journal: the newest line wins, a line a power cut left unfinished is dropped, past 400
    lines the newest 300 are kept; ran records; a half-renamed file is recovered from its .part;
  * pb_version_of's order: journal, note, PAYLOAD_KNOWN, bundle, legacy note;
  * the /api/payloads document (parsed as JSON by this script): every old key, the api:2 facts,
    primary slots, live / live_x / live_asked, apps deduped, apps_st, apps_fp, ?sig= unchanged;
  * the boot keep rule (pb_keep_row) on the cases B4 names;
  * apply, record, taken, step and restarted; the A5 inference before a running copy is replaced;
    a restart done on a worker and polled; the console's own refusals (game, jailbreak, no row);
  * the download job's queue row and its buttons; the /api/payloads/load guard;
  * the phone place (pl_route_place), the console's own download (dl_worker) and its archive step
    (job_archive_step), run for real with the network and the unpacker stubbed: what each one
    records, and that a copy that changed under it is never staged;
  * the A2 signature, the 15-minute job window, a second restart while one runs, restarts newest
    first, and that a reply the heap could not build whole is refused rather than sent with a hole;
  * the G4 trace's PS5 fixes (CONTRACT 0.6): a payload that names no process (OmniPad, listed as
    payload.elf) running by its own PAYLOAD_PORTS port - live with pid 0, refused a second start,
    and no other port ever tried, 9045 above all; A1's `job` reads "canceled" for a cancel, carries
    tag/outcome/staged_how/next, and goes when its row is dismissed on the console - once the job
    has stopped, and never because an older row was dismissed after it; a phone's "name (1).elf"
    lands in the payload's own slot; fetch's pm= is that payload's own copy only;
  * the last round's console fixes: a restart the console's own download was asked for and did not
    do says why IN WORDS on its step - the PC's sentence for a reason ("A game is running", "Another
    restart was running") or C3.3's for a failure - with the code kept in the job's `why`; a
    canceled job's outcome is "" (the PS4's word), never "failed"; and a step marked done in place,
    or given new words in place, moves A1's sig (never usig), so a ?sig= reader repaints its steps;
    a download that did not finish says so in the PS4's sentence ("The download did not finish
    (...)", "Canceled" on the step of a cancel), with the transport's raw codes and paths made plain
    words first (pms_plain_words), run for real through dl_worker.
Program 3 - THE PC FIRST (3.99.5, CONTRACT E7): the shared upstream worker and up_ask_pc, with a PC
and GitHub played by the test: a PC's whole, young, fetchable answer is taken (via the PC, its age
kept); an answer GitHub's browser links only, an old one, ok:false, an old PC's 404, no PC, a PC
that does not answer (then not asked for a minute) and a forced check all go to GitHub as before.
That is a console without the hook (no pms_companion_failed: one shared minute) - both consoles
define it today, so this shape is what the shared worker does for any console that does not.
Program 3b is the PS5's: the real pms_companion_first, pms_companion_failed and pc_register with two PCs - the one that does not
answer sits out its minute alone, the next project asks the next PC, an announcement does not end
the minute early, the library's own back-off is not touched, a PC back on another port is a new
program, and a full table's slot handed to another machine keeps nothing of the old PC's (its version
would rank the newcomer). And WHAT IS KEPT AS A PC (3.99.5): the PS4's 24 refused announcements and
both consoles' own ports never enter the table - through pc_register and through /api/register-pc's
own parse (pc_announce), whose whole decoded address and whole port must pass - so none is asked a
release question or offered to a window; an entry this console's own address moved onto is neither,
whether lan_ip_str names that address or an announcement arrived on it (g_self_heard, fd_local_ip -
lan_ip_str answers 127.0.0.1 for good on a network with no gateway); and /api/network, /api/pcs,
/api/companion and /api/sources (pc_network_json, pc_pcs_json, pc_companion_json, pc_sources_json,
parsed as JSON here) list every fresh PC whole: eight of them at the longest a row can be - 15-character
addresses, 63-byte names of quotes and backslashes, 15-quote versions, the widest count - and eight
with long quoted names, where a fixed buffer left out all past the fifth (the source bar: the third).
Program 4 - FETCH'S pm= UNDER THE REAL TABLES: pl_fetch_pm_pick compiled against the generated
ps5-app/onconsole/payload_versions.h (program 2's PAYLOAD_POLICY is a fixture), with the catalogue's
own helpers and payload files: XPSemu's helper.elf lands in its xpsemu-helper slot, and every PS5
payload's catalogue file stays its pm= when the page names it by its stem.
Program 5 - THE HTTPS LANE'S WORDS (3.99.5): https_get_text_to and https_download, lifted with the
TLS stack code and compiled against an SDK of stubs that fails whichever step it is told to - from
server.c, and from the PS4's synced github_lane.h with PMS_TLS_KEEP, as each console builds it. Every
step that can fail says its own sentence (https_fail_words), with no code in it; the step, its code
and the address go to the log; the resolver and certificate codes keep their own sentences, without
the code; a connection that dropped says how far it got; a file that could not be created says so in
PMS_PLAIN_NO_FILE's words; the far end's status (404 and 410 apart from the rest), a file that cannot
be written and a body that ended early each say what to do, with the number in the log. Every
sentence is held to tools/message_report.py's lint, and the two consoles must say the same ones.
The PS5's plain-http lane (http_download), which no program runs, is read: every error it writes is a
word of that table or a sentence that says what to do, and none of its old raw shapes is left.
Skips (exit 0, and says so) where WSL or its compiler is not there.

    python tools/test_pldmgr_c.py
"""
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# PMS_PLDMGR_SERVER_C points the test at an edited copy - for perturbation runs only.
SRC = os.environ.get("PMS_PLDMGR_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
SHARED = os.path.join(ROOT, "shared")

from ps4_sync_cheat_core import defn, region                   # noqa: E402

PRELUDE = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <dirent.h>
#include <errno.h>
#include <pthread.h>
#include <sched.h>
#include <utime.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <sys/time.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <signal.h>
#include "pms_keep.h"

static int g_pm_port;
#define PLDMGR_PORT g_pm_port
static long long g_inst_ms = 1234567;
/* the boot log with guard bytes behind it: a write past its end lands in `guard` */
static struct { char log[320]; char guard[64]; } g_pbl;
#define g_pb_log g_pbl.log
static char g_log[65536];
static pthread_mutex_t g_log_lock = PTHREAD_MUTEX_INITIALIZER;
/* a test may act on a log line - the download worker's "delivered" is the moment between naming
   a file and staging it */
static void (*g_ilog_hook)(const char *line);
static void ilog(const char *fmt, ...) {
    char b[900]; va_list ap; va_start(ap, fmt); vsnprintf(b, sizeof(b), fmt, ap); va_end(ap);
    pthread_mutex_lock(&g_log_lock);
    if (strlen(g_log) + strlen(b) + 2 < sizeof(g_log)) { strcat(g_log, b); strcat(g_log, "\n"); }
    pthread_mutex_unlock(&g_log_lock);
    if (g_ilog_hook) g_ilog_hook(b);
}
static void write_all(int fd, const char *buf, size_t len) {
    while (len) { ssize_t w = write(fd, buf, len); if (w <= 0) return; buf += w; len -= (size_t)w; }
}
static int connect_local(int port, int rcv_ms, int snd_ms) {
    (void)rcv_ms; (void)snd_ms;
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (s < 0) return -1;
    struct sockaddr_in a; memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET; a.sin_port = htons((unsigned short)port);
    a.sin_addr.s_addr = htonl(0x7f000001);
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) != 0) { close(s); return -1; }
    return s;
}
'''

DRIVER = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

/* A Payload Manager in a child process: answers `n` requests as `mode` ("0.5" or "0.6") and
   writes one line per request - "<METHOD> <has header>" - to the pipe. */
static int fake_pm(const char *mode, int n, int *pipe_rd) {
    int ls = socket(AF_INET, SOCK_STREAM, 0);
    int one = 1; setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    struct sockaddr_in a; memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001); a.sin_port = 0;
    bind(ls, (struct sockaddr *)&a, sizeof(a)); listen(ls, 8);
    socklen_t al = sizeof(a); getsockname(ls, (struct sockaddr *)&a, &al);
    int p[2]; if (pipe(p) != 0) return -1;
    pid_t pid = fork();
    if (pid == 0) {
        close(p[0]);
        for (int i = 0; i < n; i++) {
            int c = accept(ls, NULL, NULL);
            if (c < 0) break;
            char req[2048]; size_t got = 0;
            for (;;) {
                ssize_t r = read(c, req + got, sizeof(req) - 1 - got);
                if (r <= 0) break;
                got += (size_t)r; req[got] = 0;
                if (strstr(req, "\r\n\r\n")) break;
            }
            req[got] = 0;
            int post = !strncmp(req, "POST ", 5);
            int hdr = strstr(req, "\r\nX-PLDMGR-Request: 1\r\n") != NULL;
            char line[32]; snprintf(line, sizeof(line), "%s %d\n", post ? "POST" : "GET", hdr);
            write_all(p[1], line, strlen(line));
            const char *resp;
            if (!strcmp(mode, "0.6"))
                resp = !post ? "HTTP/1.0 405 Method Not Allowed\r\nContent-Length: 18\r\n\r\nMethod Not Allowed"
                     : !hdr ? "HTTP/1.0 403 Forbidden\r\nContent-Length: 9\r\n\r\nForbidden"
                     : "HTTP/1.0 200 OK\r\nContent-Length: 2\r\n\r\nOK";
            else
                resp = post ? "HTTP/1.0 405 Method Not Allowed\r\nContent-Length: 18\r\n\r\nMethod Not Allowed"
                     : "HTTP/1.0 200 OK\r\nContent-Length: 2\r\n\r\nOK";
            write_all(c, resp, strlen(resp));
            close(c);
        }
        close(p[1]);
        _exit(0);
    }
    close(ls); close(p[1]);
    *pipe_rd = p[0];
    return ntohs(a.sin_port);
}

static void slurp_fd(int fd, char *out, size_t sz) {
    size_t got = 0; ssize_t r;
    while (got + 1 < sz && (r = read(fd, out + got, sz - 1 - got)) > 0) got += (size_t)r;
    out[got] = 0;
}

static void put(const char *path, const char *body) {
    FILE *f = fopen(path, "wb"); fputs(body, f); fclose(f);
}
static long fsize(const char *path) { struct stat st; return stat(path, &st) ? -1 : (long)st.st_size; }
static int exists(const char *p) { struct stat st; return stat(p, &st) == 0; }
static void readf(const char *p, char *out, size_t sz) {
    out[0] = 0; FILE *f = fopen(p, "rb"); if (!f) return;
    size_t r = fread(out, 1, sz - 1, f); out[r] = 0; fclose(f);
}
/* "\x7f" "ELF" and then the body: every payload fixture is a real ELF header since 3.99.5 */
static void put_elf(const char *path, const char *body) {
    FILE *f = fopen(path, "wb"); fputs("\x7f" "ELF", f); fputs(body, f); fclose(f);
}
static int stray_part(const char *dir) {
    DIR *d = opendir(dir); if (!d) return 0;
    struct dirent *e; int n = 0;
    while ((e = readdir(d))) if (strstr(e->d_name, ".part")) n++;
    closedir(d);
    return n;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    char seen[256];
    int rd;

    /* ---- 0.6.0: one POST with the header ---- */
    g_pm_port = fake_pm("0.6", 1, &rd);
    int rc = pm_get("/loadpayload:/data/pldmgr/payloads/pms-installer/pms-installer.elf");
    wait(NULL); slurp_fd(rd, seen, sizeof(seen)); close(rd);
    ok(rc == 0 && !strcmp(seen, "POST 1\n"), "0.6.0: a load is one POST carrying X-PLDMGR-Request");

    /* ---- 0.5.x: the POST is refused for its method, and the GET it always was follows ---- */
    g_pm_port = fake_pm("0.5", 2, &rd);
    rc = pm_get("/process_kill?pid=77");
    wait(NULL); slurp_fd(rd, seen, sizeof(seen)); close(rd);
    ok(rc == 0 && !strcmp(seen, "POST 1\nGET 0\n"), "0.5.x: the POST is refused, the old GET works");
    ok(strstr(g_log, "405") == NULL, "...and the refusal of the POST is not logged as a failure");

    /* ---- nobody there ---- */
    g_pm_port = 1;
    ok(pm_get("/loadpayload:/x.elf") != 0, "no Payload Manager is a failure, not a success");

    /* ---- the 0.5.x layout ---- */
    char src[512], out[700];
    snprintf(src, sizeof(src), "%s/src-ftpsrv.elf", ROOTDIR);
    put_elf(src, "ftpsrv-bytes-0123456789");
    rc = pb_stage_named(src, "ftpsrv-ps5.elf", NULL, out, sizeof(out));
    char want[700];
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/ftpsrv-ps5/ftpsrv-ps5.elf", ROOTDIR);
    ok(rc == 0 && !strcmp(out, want) && fsize(want) == 27, "0.5.x: a payload goes where it always went");

    /* ---- the 0.6.0 layout: .layout says 2 and the owner's slots exist ---- */
    char d[700];
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(d, "2\n");
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdir(d, 0777);
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/ftpsrv", ROOTDIR); mkdir(d, 0777);
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/ftpsrv/meta.json", ROOTDIR);
    put(d, "{\n  \"schema\": 2,\n  \"kind\": \"local\",\n  \"filename\": \"ftpsrv-ps5.elf\",\n  \"origin\": \"web_upload\"\n}\n");
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/ftpsrv/ftpsrv-ps5.elf", ROOTDIR); put_elf(d, "old");
    rc = pb_stage_named(src, "ftpsrv.elf", NULL, out, sizeof(out));
    ok(rc == 0 && !strcmp(out, d) && fsize(d) == 27,
       "0.6.0: a payload with a slot is written INTO it, under the slot's own filename");
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ftpsrv/ftpsrv.elf", ROOTDIR);
    ok(!exists(want), "...and no second file appears beside it");
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ftpsrv/meta.json", ROOTDIR);
    ok(fsize(want) > 60, "...and the owner's meta.json is left as it was");
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ftpsrv", ROOTDIR);
    ok(stray_part(want) == 0, "...and the copy's own .part is gone once it has its name");

    /* a payload with no slot: a new one, with Payload Manager's meta.json */
    char src2[512];
    snprintf(src2, sizeof(src2), "%s/src-PS4Mount.elf", ROOTDIR);
    put_elf(src2, "ps4mount");
    rc = pb_stage_named(src2, "PS4Mount.elf", NULL, out, sizeof(out));
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ps4mount/PS4Mount.elf", ROOTDIR);
    ok(rc == 0 && !strcmp(out, want) && fsize(want) == 12, "0.6.0: a payload with no slot gets one");
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ps4mount/meta.json", ROOTDIR);
    char meta[600] = {0};
    FILE *mf = fopen(want, "rb"); if (mf) { size_t r = fread(meta, 1, sizeof(meta) - 1, mf); meta[r] = 0; fclose(mf); }
    ok(strstr(meta, "\"schema\": 2") && strstr(meta, "\"filename\": \"PS4Mount.elf\"")
       && strstr(meta, "\"kind\": \"local\""), "...with a meta.json in Payload Manager's own shape");

    /* the same bytes twice: nothing rewritten */
    struct stat a1, a2; stat(out, &a1);
    sleep(1);
    rc = pb_stage_named(src2, "PS4Mount.elf", NULL, out, sizeof(out));
    stat(out, &a2);
    ok(rc == 0 && a1.st_mtime == a2.st_mtime, "the same payload twice is not written twice");

    /* the same LENGTH but different bytes: a newer build is placed, not skipped (Payload Manager
       0.6.2 and 0.6.3 are exactly the same size, and "same size" used to mean "same file") */
    char src3[512], got3[32] = {0};
    snprintf(src3, sizeof(src3), "%s/src-PS4Mount-2.elf", ROOTDIR);
    put_elf(src3, "PS4MOUNT");
    rc = pb_stage_named(src3, "PS4Mount.elf", NULL, out, sizeof(out));
    FILE *gf = fopen(out, "rb");
    if (gf) { size_t r = fread(got3, 1, sizeof(got3) - 1, gf); got3[r] = 0; fclose(gf); }
    ok(rc == 0 && !strcmp(got3 + 4, "PS4MOUNT"),
       "a different build of the same length replaces the old one");

    /* names that are paths are refused, whichever layout */
    ok(pb_stage_named(src2, "../x.elf", NULL, out, sizeof(out)) != 0
       && pb_stage_named(src2, "a/b.elf", NULL, out, sizeof(out)) != 0
       && pb_stage_named(src2, "x.bin", NULL, out, sizeof(out)) != 0,
       "a name that is a path, or not an ELF, is never written");

    /* ---- 3.99.5: an ELF or nothing, the asked-for bytes or nothing (B4.7, G5.4) ---- */
    {
        char zip[512], slotf[700], before[64], after[64];
        snprintf(zip, sizeof(zip), "%s/y2jb_update.zip.elf", ROOTDIR);
        put(zip, "PK\x03\x04 this is an archive, not a payload");
        snprintf(slotf, sizeof(slotf), "%s/data/pldmgr/payloads/local/ps4mount/PS4Mount.elf", ROOTDIR);
        readf(slotf, before, sizeof(before));
        ok(pb_stage_named(zip, "PS4Mount.elf", NULL, out, sizeof(out)) != 0,
           "a source that does not start like an ELF is refused - an archive renamed .elf is not a payload");
        readf(slotf, after, sizeof(after));
        ok(!strcmp(before, after), "...and the slot is left exactly as it was");

        char src4[512];
        snprintf(src4, sizeof(src4), "%s/src-PS4Mount-3.elf", ROOTDIR);
        put_elf(src4, "ps4mount-three");
        char goodsha[72], badsha[72];
        sha256_file(src4, goodsha, sizeof(goodsha));
        snprintf(badsha, sizeof(badsha), "%064d", 7);
        ok(pb_stage_named(src4, "PS4Mount.elf", badsha, out, sizeof(out)) != 0,
           "a want_sha the copy does not match fails the stage");
        readf(slotf, after, sizeof(after));
        snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ps4mount", ROOTDIR);
        ok(!strcmp(before, after) && stray_part(want) == 0,
           "...leaving the old copy in place and no .part behind");
        ok(pb_stage_named(src4, "PS4Mount.elf", goodsha, out, sizeof(out)) == 0,
           "the right want_sha is staged");
        readf(slotf, after, sizeof(after));
        ok(!strcmp(after + 4, "ps4mount-three"), "...and the slot holds those bytes");
        ok(pb_stage_named(src4, "PS4Mount.elf", badsha, out, sizeof(out)) != 0,
           "the same bytes already there still fail a want_sha they are not - nothing vouches for them");
    }

    /* ---- every .part is this instance's and this write's own (G5.4) ---- */
    {
        char a[800], b2[800], w1[800];
        int ra = pms_part_name("/data/x/ftpsrv.elf", a, sizeof(a));
        int rb = pms_part_name("/data/x/ftpsrv.elf", b2, sizeof(b2));
        snprintf(w1, sizeof(w1), "/data/x/ftpsrv.elf.part-%lld-", g_inst_ms);
        ok(ra == 0 && rb == 0 && strcmp(a, b2) && !strncmp(a, w1, strlen(w1)) && !strncmp(b2, w1, strlen(w1)),
           "two writes of one file get two .part names, each <dest>.part-<instance ms>-<seq>");
    }

    /* ---- the PRIMARY slot of a stem (A1.1) ---- */
    {
        char sd[700], al[700], dir[700], fn[300];
        static const char *SL[3] = { "smp-b", "smp-a", "shadowmountplus" };
        for (int i = 0; i < 3; i++) {
            snprintf(sd, sizeof(sd), "%s/data/pldmgr/payloads/local/%s", ROOTDIR, SL[i]); mkdir(sd, 0777);
            char mp[760], body[200], ef[760];
            snprintf(body, sizeof(body), "{\"schema\": 2, \"kind\": \"local\", \"filename\": \"ShadowMountPlus-%d.elf\"}", i);
            snprintf(mp, sizeof(mp), "%s/meta.json", sd); put(mp, body);
            snprintf(ef, sizeof(ef), "%s/ShadowMountPlus-%d.elf", sd, i); put_elf(ef, "smp");
        }
        snprintf(al, sizeof(al), "%s/data/pldmgr/autoload.txt", ROOTDIR);
        unlink(al);
        ok(pm_slot_find("shadowmountplus.elf", dir, sizeof(dir), fn, sizeof(fn)) &&
           strstr(dir, "/local/shadowmountplus") && !strcmp(fn, "ShadowMountPlus-2.elf"),
           "with no autoload list, the slot named after the stem is the primary");
        put(al, "!5000\n\nlocal/nanodns\r\nlocal/smp-b\nlocal/pkg-mutant-shop\n");
        ok(pm_slot_find("shadowmountplus.elf", dir, sizeof(dir), fn, sizeof(fn)) &&
           strstr(dir, "/local/smp-b") && !strcmp(fn, "ShadowMountPlus-0.elf"),
           "the slot autoload.txt starts is the primary - delay lines, blank lines and CRs aside");
        put(al, "local/nanodns\n");
        snprintf(sd, sizeof(sd), "%s/data/pldmgr/payloads/local/shadowmountplus/meta.json", ROOTDIR);
        unlink(sd);
        ok(pm_slot_find("shadowmountplus.elf", dir, sizeof(dir), fn, sizeof(fn)) &&
           strstr(dir, "/local/smp-a"),
           "...and with neither, the first by name - never whichever readdir lists first");
        char names[8][64];
        put(al, "!3000\nlocal/a\nlocal/b/b.elf\nnot-a-slot\nlocal/\n");
        int na = pm_autoload_read(names, 8);
        ok(na == 2 && !strcmp(names[0], "a") && !strcmp(names[1], "b"),
           "autoload.txt is read as its local/<slot> lines only");
        unlink(al);
    }

    /* ---- the one stem rule, a fixpoint (E8) ---- */
    {
        static const struct { const char *in, *out; } S[] = {
            { "ftpsrv-ps5.elf", "ftpsrv" }, { "pldmgr_v0.5.2.elf", "pldmgr" },
            { "x-1.7beta7.elf", "x" }, { "x_v0.6.1b.elf", "x" },
            { "OmniPad-PS5-1.0.4.elf", "omnipad" }, { "omnipad-ps5.elf", "omnipad" },
            { "OmniPad-PS5.elf", "omnipad" }, { "x-PS4-0.7.0.elf", "x" },
            { "ftpsrv-1.16-ng-stable.elf", "ftpsrv-1.16-ng-stable" },
            { "webkit-autoloader-installer_v0.6.1.elf", "webkit-autoloader-installer" },
            { "PKG-MUTANT-SHOP-PS4.elf", "pkg-mutant-shop" }, { "a-1b-2.elf", "a" },
            { "payload2.elf", "payload2" }, { "kstuff-lite_v1.10.elf", "kstuff-lite" },
        };
        int bad = 0;
        for (size_t i = 0; i < sizeof(S) / sizeof(S[0]); i++) {
            char o1[128], o2[128], again[160];
            pm_stem(S[i].in, o1, sizeof(o1));
            snprintf(again, sizeof(again), "%s.elf", o1);
            pm_stem(again, o2, sizeof(o2));
            if (strcmp(o1, S[i].out) || strcmp(o1, o2)) { printf("  stem %s -> %s (%s)\n", S[i].in, o1, o2); bad++; }
        }
        ok(!bad, "pm_stem is one fixpoint rule: OmniPad's three names are one stem, and stem(stem(x)+\".elf\") == stem(x)");
    }

    /* ---- json_escape: a tag reaches the replies whole, so only well-formed UTF-8 may ---- */
    {
        char o[64];
        static const struct { const char *in, *out, *what; } J[] = {
            { "v1.0-\xC3\xB1", "v1.0-\xC3\xB1", "a 2-byte character passes" },
            { "Bloodborne\xE2\x84\xA2", "Bloodborne\xE2\x84\xA2", "a 3-byte one (the TM sign) passes" },
            { "\xF0\x9F\x8E\xAE", "\xF0\x9F\x8E\xAE", "a 4-byte one passes" },
            { "\xF4\x8F\xBF\xBF", "\xF4\x8F\xBF\xBF", "U+10FFFF, the last code point, passes" },
            { "a\xF5\x80\x80\x80" "b", "ab", "a lead byte past F4 is dropped" },
            { "a\xE0\x80\xAF" "b", "ab", "an overlong 3-byte form is dropped" },
            { "a\xF0\x80\x80\xAF" "b", "ab", "an overlong 4-byte form is dropped" },
            { "a\xC0\xAF" "b", "ab", "C0, an overlong lead, is dropped" },
            { "a\xED\xA0\x80" "b", "ab", "a UTF-16 surrogate is dropped" },
            { "a\xF4\x90\x80\x80" "b", "ab", "a code point past U+10FFFF is dropped" },
            { "a\xC3", "a", "a character cut at the end is dropped" },
            { "a\xE2\x84", "a", "...a 3-byte one too" },
            { "say \"hi\"\\", "say \\\"hi\\\"\\\\", "quotes and backslashes are escaped" },
        };
        for (size_t i = 0; i < sizeof(J) / sizeof(J[0]); i++) {
            char what[120];
            json_escape(J[i].in, o, sizeof(o));
            snprintf(what, sizeof(what), "json_escape: %s", J[i].what);
            ok(!strcmp(o, J[i].out), what);
        }
    }

    /* ---- the boot log: bounded, and never the reason the loop stops ---- */
    {
        char longtag[200];
        memset(&g_pbl, 'Z', sizeof(g_pbl));
        g_pb_log[0] = 0;
        memset(longtag, 'v', 159); longtag[159] = 0;
        size_t n = 0;
        for (int i = 0; i < 6; i++) pb_log_add(&n, "ps4mount", "kept", longtag);
        pb_log_add(&n, "ftpsrv", "started", NULL);
        int guard_ok = 1;
        for (size_t i = 0; i < sizeof(g_pbl.guard); i++) if (g_pbl.guard[i] != 'Z') guard_ok = 0;
        ok(guard_ok && n < sizeof(g_pb_log) && strlen(g_pb_log) == n,
           "the boot log never writes past its end, however long the kept tags are");
        g_pb_log[0] = 0; n = 0;
        pb_log_add(&n, "pldmgr", "shipped", NULL);
        pb_log_add(&n, "ps4mount", "kept", "v0.7.0");
        pb_log_add(&n, "ftpsrv", "already-running", NULL);
        ok(!strcmp(g_pb_log, "pldmgr=shipped,ps4mount=kept(v0.7.0),ftpsrv=already-running"),
           "...and reads as it always did");
    }

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

FUNCS = ("json_escape", "path_ext_is", "pm_stem", "pm_layout2", "pm_slot_filename", "pm_autoload_read",
         "pm_slot_pick", "pm_slot_find", "pm_slot_meta", "pms_part_name", "pms_sha256_init",
         "pms_sha256_block", "pms_sha256_update", "pms_sha256_final", "sha256_file",
         "pb_stage_named", "pm_send", "pm_get", "pb_log_add")

# ================================ program 2: the payload facts ===================================

# The bundle this test's "build" carries, and the other builds it knows. Bytes as hex, so nothing
# needs escaping in C; their shas are computed here.
BLOBS = {
    "B_SMP": b"\x7fELF" + b"smp-bundle-1.0" * 4,
    "B_FTP": b"\x7fELF" + b"ftp-bundle-2.0" * 4,
    "B_INST": b"\x7fELF" + b"installer-of-this-build",
    "B_KST": b"\x7fELF" + b"kstuff-v1.11",
    "B_P4M": b"\x7fELF" + b"ps4mount-v0.6.1",
    "OLD_SMP": b"\x7fELF" + b"smp-old-0.9",
    "NEW_SMP": b"\x7fELF" + b"smp-new-1.1",
    "NEW_FTP": b"\x7fELF" + b"ftp-new-2.1",
    "OLD_P4M": b"\x7fELF" + b"ps4mount-v0.5.1",
    "OLD_INST": b"\x7fELF" + b"installer-of-the-last-build",
    "X_UNK": b"\x7fELF" + b"a-build-nobody-named",
    "X_UNK2": b"\x7fELF" + b"another-build-nobody-named",
}
SHA = {k: hashlib.sha256(v).hexdigest() for k, v in BLOBS.items()}


def prelude2():
    lines = []
    for k, v in BLOBS.items():
        lines.append('static const char *HEX_%s = "%s";' % (k, v.hex()))
        lines.append('#define SHA_%s "%s"' % (k, SHA[k]))
    return "\n".join(lines) + r'''
/* the console's paths, inside this test's own folder */
#define SHOP_DATA_DIR ROOTDIR "/data/pkg-mutant-shop"
#define PB_DIR        ROOTDIR "/data/pkg-mutant-shop/payloads"
#define HB_DIR        ROOTDIR "/data/pkg-mutant-shop/homebrews"
#define TAKEN_DIR     ROOTDIR "/data/pkg-mutant-shop/taken"
#define HOMEBREW_DIR  ROOTDIR "/mnt/ext1/homebrew"
#define SHOP_VERSION  "3.99.5"
#define PLACE_MAX_BYTES (64LL << 20)
static volatile int g_tls_state;
static int g_ks_made;
static const char *console_id(void) { return "test-console"; }
static int g_ports_open[8];
/* every port a check tried, so a test can say which ports were never touched */
static int g_probed[256], g_nprobed;
static int port_busy(int port) {
    if (g_nprobed < 256) g_probed[g_nprobed++] = port;
    for (int i = 0; i < 8; i++) if (g_ports_open[i] == port) return 1;
    return 0;
}
static int udp_port_taken(int port) { (void)port; return 0; }
static char g_fake_tid[16];
int sceSystemServiceGetAppIdOfRunningBigApp(void) { return g_fake_tid[0] ? 7 : -1; }
int sceSystemServiceGetAppTitleId(int app_id, char *title_id_out) {
    (void)app_id; strcpy(title_id_out, g_fake_tid); return 0;
}
/* the replies, captured */
static char g_status[64], *g_reply;
static void send_status(int fd, const char *status, const char *ctype, const char *body) {
    (void)fd; (void)ctype;
    snprintf(g_status, sizeof(g_status), "%s", status);
    free(g_reply); g_reply = strdup(body);
}
static void send_json(int fd, const char *body) { send_status(fd, "200 OK", "application/json", body); }
/* never a real signal from a test - and a restart can be held at its kill, so a second press is
   made while the first is certainly still running */
static int g_kills;
static volatile int g_kill_stall, g_kill_entered;
static int test_kill(pid_t p, int s) {
    (void)p; (void)s;
    g_kill_entered = 1;
    while (g_kill_stall) usleep(1000);
    g_kills++;
    return 0;
}
/* the heap, made to refuse exactly one growth of a reply buffer */
static int g_realloc_n, g_realloc_fail_at;
static void *test_realloc(void *p, size_t n) {
    if (g_realloc_fail_at && ++g_realloc_n == g_realloc_fail_at) return NULL;
    return realloc(p, n);
}
/* a journal whose torn tail cannot be cut off */
static int g_ftruncate_fail;
static int test_ftruncate(int fd, off_t len) { if (g_ftruncate_fail) { errno = EIO; return -1; } return ftruncate(fd, len); }

/* ---- what the phone place, the download worker and the archive step call that is not theirs ---- */
#define UPLOAD_INCOMING_DIR SHOP_DATA_DIR "/uploads/.incoming/"
static int fs_write_path_allowed(const char *p) { return p && !strncmp(p, ROOTDIR, strlen(ROOTDIR)); }
/* "the network": url "file:<path>" is copied to dest; "err:<words>" fails with those words, as a
   transport writes them; g_dl_cancel plays a cancel arriving */
static int g_dl_cancel;
static int http_download(const char *url, const char *dest, char *err, size_t errsz) {
    if (g_dl_cancel) { snprintf(err, errsz, "canceled"); return -2; }
    if (!strncmp(url, "err:", 4)) { snprintf(err, errsz, "%s", url + 4); return -1; }
    if (strncmp(url, "file:", 5)) { snprintf(err, errsz, "no network in a test"); return -1; }
    FILE *in = fopen(url + 5, "rb"), *out = fopen(dest, "wb");
    if (!in || !out) { if (in) fclose(in); if (out) fclose(out); snprintf(err, errsz, "cannot copy"); return -1; }
    char b[4096]; size_t n;
    while ((n = fread(b, 1, sizeof(b), in)) > 0) fwrite(b, 1, n, out);
    fclose(in); fclose(out);
    return 0;
}
static void dl_drop_same_stem(const char *final_path) { (void)final_path; }
static void pb_sidecar_if_absent(const char *elf_path, const char *tag) { (void)elf_path; (void)tag; }
static void rewrite_for_install(const char *in, char *out, size_t outsz) { snprintf(out, outsz, "%s", in); }
static int install_full(const char *uri, int cred_pid, char *cid_out, size_t cid_sz, int *used_pid) {
    (void)uri; (void)cred_pid; (void)cid_out; (void)cid_sz; (void)used_pid; return -1;
}
#define MAX_TITLES 4
typedef struct { char tid[16]; } title_t;
static int read_console_titles(title_t *rows, int max) { (void)rows; (void)max; return 0; }
static void tree_bytes_forget(void) {}
static void mkparents(const char *path) {
    char b[900]; snprintf(b, sizeof(b), "%s", path);
    for (char *c = b + 1; *c; c++) if (*c == '/') { *c = 0; mkdir(b, 0777); *c = '/'; }
}
/* the unpacker: an app folder <root>/<tid> with an eboot.bin, as pms_install.h leaves one */
typedef struct { int ok; char kind[8]; char tid[20]; char placed[1200]; char pkg[1200]; char why[260];
                 long long files, bytes; } arinst_t;
static const char *g_ar_eboot = "eboot-of-v1.5.4";
static int archive_install(const char *zip, const char *root, const char *want_tid, const char *data,
                           arinst_t *out, void (*prog)(long long, long long)) {
    (void)zip; (void)data;
    memset(out, 0, sizeof(*out));
    snprintf(out->placed, sizeof(out->placed), "%s/%s", root, want_tid);
    mkdir(root, 0777); mkdir(out->placed, 0777);
    char e[1300]; snprintf(e, sizeof(e), "%s/eboot.bin", out->placed);
    FILE *f = fopen(e, "wb"); if (!f) return -1; fputs(g_ar_eboot, f); fclose(f);
    snprintf(out->tid, sizeof(out->tid), "%s", want_tid);
    out->ok = 1; out->files = 1; out->bytes = (long long)strlen(g_ar_eboot);
    if (prog) prog(1, 1);
    return 0;
}
/* the waits of a restart, a tenth as long */
static unsigned test_sleep(unsigned s) { usleep(s * 100000); return 0; }

/* what the boot and the sweep call that this test is not about */
static int g_autostart_off;
static int autostart_disabled(void) { return g_autostart_off; }
static void autostart_wait_until_ready(void) {}
static int tile_is_registered(void) { return 1; }
static int tile_install(int f, char *d, size_t n) { (void)f; (void)d; (void)n; return 0; }
static char g_tile_log[320];
static void notifyf(const char *fmt, ...) { (void)fmt; }
static int port_open(int p) { (void)p; return 0; }
static void payload_sweep_stale(void) {}
static void uploads_sweep(void) {}
#define SMP_API_PORT 10101
typedef struct { const char *name; const char *filename; int port; int autostart; int udp;
                 const unsigned char *data; const unsigned char *end; } pb_entry_t;
static unsigned char g_blob[5][128];
static pb_entry_t PAYLOAD_BUNDLE[5];
#define PAYLOAD_BUNDLE_COUNT 5
static const struct { const char *file; const char *version; const char *sha256; } PAYLOAD_VERSIONS[] = {
  { "shadowmountplus.elf", "1.0", SHA_B_SMP }, { "ftpsrv.elf", "2.0", SHA_B_FTP },
  { "kstuff.elf", "v1.11", SHA_B_KST }, { "ps4mount.elf", "v0.6.1", SHA_B_P4M },
};
#define PAYLOAD_VERSIONS_COUNT ((int)(sizeof(PAYLOAD_VERSIONS)/sizeof(PAYLOAD_VERSIONS[0])))
static const struct { const char *stem; const char *sha256; const char *version; } PAYLOAD_KNOWN[] = {
  { "shadowmountplus", SHA_OLD_SMP, "0.9" }, { "shadowmountplus", SHA_NEW_SMP, "1.1" },
  { "ps4mount", SHA_OLD_P4M, "v0.5.1" },
};
#define PAYLOAD_KNOWN_COUNT ((int)(sizeof(PAYLOAD_KNOWN)/sizeof(PAYLOAD_KNOWN[0])))
static const struct { const char *stem; const char *proc; unsigned char jailbreak, helper, game_guard; char on_update; } PAYLOAD_POLICY[] = {
  { "ftpsrv", "", 0, 0, 0, 'r' }, { "kstuff", "", 1, 0, 0, 's' }, { "ps4mount", "", 0, 0, 1, 'r' },
  { "shadowmountplus", "", 0, 0, 1, 'r' }, { "xpsemu-helper", "helper", 0, 1, 0, 's' },
  { "jbtest", "", 1, 0, 0, 'r' },
};
#define PAYLOAD_POLICY_COUNT ((int)(sizeof(PAYLOAD_POLICY)/sizeof(PAYLOAD_POLICY[0])))
/* the PS5's PAYLOAD_PORTS: OmniPad's dashboard, and a row naming 9045, which the console refuses */
static const struct { const char *stem; int port; } PAYLOAD_PORTS[] = {
  { "omnipad", 8095 }, { "injtest", 9045 },
};
#define PAYLOAD_PORTS_COUNT ((int)(sizeof(PAYLOAD_PORTS)/sizeof(PAYLOAD_PORTS[0])))
'''


DRIVER2 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

static size_t unhex(const char *h, unsigned char *out) {
    size_t n = 0;
    for (; h[0] && h[1]; h += 2) { unsigned v; sscanf(h, "%2x", &v); out[n++] = (unsigned char)v; }
    return n;
}
static void put_hex(const char *path, const char *hex) {
    unsigned char b[256]; size_t n = unhex(hex, b);
    FILE *f = fopen(path, "wb"); fwrite(b, 1, n, f); fclose(f);
}
static void put(const char *path, const char *body) {
    FILE *f = fopen(path, "wb"); if (!f) { printf("cannot write %s\n", path); return; }
    fputs(body, f); fclose(f);
}
static void readf(const char *p, char *out, size_t sz) {
    out[0] = 0; FILE *f = fopen(p, "rb"); if (!f) return;
    size_t r = fread(out, 1, sz - 1, f); out[r] = 0; fclose(f);
}
static int exists(const char *p) { struct stat st; return stat(p, &st) == 0; }
static void mkdirs(const char *p) {
    char b[900]; snprintf(b, sizeof(b), "%s", p);
    for (char *c = b + 1; *c; c++) if (*c == '/') { *c = 0; mkdir(b, 0777); *c = '/'; }
    mkdir(b, 0777);
}
static void rmtree(const char *p) {
    char cmd[1000]; snprintf(cmd, sizeof(cmd), "rm -rf '%s'", p); if (system(cmd)) {}
}
static void age(const char *p, long long when) { struct utimbuf u; u.actime = u.modtime = (time_t)when; utime(p, &u); }
static void dump(const char *name, const char *doc) {
    char p[900]; snprintf(p, sizeof(p), "%s/doc-%s.json", ROOTDIR, name);
    FILE *f = fopen(p, "wb"); if (f) { fputs(doc ? doc : "", f); fclose(f); }
}
static int wait_idle(int ms) {
    for (int i = 0; i < ms / 20; i++) { if (fp_pending() == 0) return 1; usleep(20000); }
    return fp_pending() == 0;
}
static void slot(const char *name, const char *file, const char *hex) {
    char d[900], m[900], f[900], body[300];
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/%s", ROOTDIR, name); mkdirs(d);
    snprintf(body, sizeof(body), "{\"schema\": 2, \"kind\": \"local\", \"filename\": \"%s\"}", file);
    snprintf(m, sizeof(m), "%s/meta.json", d); put(m, body);
    snprintf(f, sizeof(f), "%s/%s", d, file); put_hex(f, hex);
}
static void slot_path(const char *name, const char *file, char *out, size_t osz) {
    snprintf(out, osz, "%s/data/pldmgr/payloads/local/%s/%s", ROOTDIR, name, file);
}

/* ---- a Payload Manager in a thread: lists, kills and starts fake processes ---- */
static pthread_mutex_t g_fk = PTHREAD_MUTEX_INITIALIZER;
static struct { char name[64]; int pid; } g_proc[32];
static int g_nproc, g_nextpid = 500, g_loads;
static char g_lastload[700];
static void proc_add(const char *n, int pid) {
    pthread_mutex_lock(&g_fk);
    snprintf(g_proc[g_nproc].name, 64, "%s", n); g_proc[g_nproc++].pid = pid;
    pthread_mutex_unlock(&g_fk);
}
static void proc_clear(void) { pthread_mutex_lock(&g_fk); g_nproc = 0; pthread_mutex_unlock(&g_fk); }
static void *pm_thread(void *arg) {
    int ls = *(int *)arg;
    for (;;) {
        int c = accept(ls, NULL, NULL);
        if (c < 0) continue;
        char req[4096]; size_t got = 0;
        for (;;) {
            ssize_t r = read(c, req + got, sizeof(req) - 1 - got);
            if (r <= 0) break;
            got += (size_t)r; req[got] = 0;
            if (strstr(req, "\r\n\r\n")) break;
        }
        req[got] = 0;
        char body[4096]; body[0] = 0;
        char *sp = strchr(req, ' ');
        char path[1200] = {0};
        if (sp) { char *e = strchr(sp + 1, ' '); if (e) snprintf(path, sizeof(path), "%.*s", (int)(e - sp - 1), sp + 1); }
        pthread_mutex_lock(&g_fk);
        if (!strncmp(path, "/processes_list", 15)) {
            size_t n = (size_t)snprintf(body, sizeof(body), "{\"processes\":[");
            for (int i = 0; i < g_nproc; i++)
                n += (size_t)snprintf(body + n, sizeof(body) - n, "%s{\"pid\":%d,\"name\":\"%s\"}",
                                      i ? "," : "", g_proc[i].pid, g_proc[i].name);
            snprintf(body + n, sizeof(body) - n, "]}");
        } else if (!strncmp(path, "/process_kill?pid=", 18)) {
            int pid = atoi(path + 18);
            for (int i = 0; i < g_nproc; i++)
                if (g_proc[i].pid == pid) { g_proc[i] = g_proc[--g_nproc]; break; }
            snprintf(body, sizeof(body), "{\"ok\":true,\"message\":\"Killed\"}");
        } else if (!strncmp(path, "/loadpayload:", 13)) {
            snprintf(g_lastload, sizeof(g_lastload), "%s", path + 13);
            g_loads++;
            const char *b = strrchr(path, '/');
            if (g_nproc < 32) { snprintf(g_proc[g_nproc].name, 64, "%s", b ? b + 1 : path); g_proc[g_nproc++].pid = g_nextpid++; }
            snprintf(body, sizeof(body), "OK");
        } else {
            snprintf(body, sizeof(body), "OK");
        }
        pthread_mutex_unlock(&g_fk);
        char hdr[200];
        int hn = snprintf(hdr, sizeof(hdr), "HTTP/1.0 200 OK\r\nContent-Length: %zu\r\n\r\n", strlen(body));
        write_all(c, hdr, (size_t)hn);
        write_all(c, body, strlen(body));
        close(c);
    }
    return NULL;
}
static void pm_flush(void) { char *b = malloc(PM_LIST_MAX); pm_list_get_ex(b, PM_LIST_MAX, 1); free(b); }

static const char *route(void (*fn)(int, const char *), const char *raw) {
    g_status[0] = 0; free(g_reply); g_reply = NULL;
    fn(1, raw);
    return g_reply ? g_reply : "";
}
static int has(const char *hay, const char *needle) { return hay && needle && strstr(hay, needle) != NULL; }
/* one entry of a reply: from `key` to the end of its object, does it hold `needle`? */
static int entry_has(const char *doc, const char *key, const char *needle) {
    const char *a = doc ? strstr(doc, key) : NULL;
    if (!a) return 0;
    const char *e = strchr(a, '}');
    const char *n = strstr(a, needle);
    return n && e && n < e;
}
/* the download worker's moment between naming the file and staging it: the file is changed there */
static void corrupt_on_delivered(const char *line) {
    if (strncmp(line, "fetch: delivered ", 17)) return;
    FILE *f = fopen(line + 17, "wb");
    if (f) { fputs("\x7f" "ELF something else entirely", f); fclose(f); }
}
static int job_step_is(const char *k, const char *state) {
    int hit = 0;
    pthread_mutex_lock(&g_job_mtx);
    for (int i = 0; i < g_job.nsteps; i++)
        if (!strcmp(g_job.steps[i].k, k) && !strcmp(g_job.steps[i].state, state)) hit = 1;
    pthread_mutex_unlock(&g_job_mtx);
    return hit;
}
/* A REASON CODE IS NOT A SENTENCE: "game-running", "busy", "no-process" - lower case and dashes,
   one word. The page hides such a msg, so a step that carries one says nothing at all. */
static int bare_code(const char *s) {
    if (!s || !s[0]) return 0;
    for (const char *c = s; *c; c++)
        if (!((*c >= 'a' && *c <= 'z') || (*c >= '0' && *c <= '9') || *c == '-')) return 0;
    return 1;
}
/* A1's two signatures out of one reply ("" when the reply has none) */
static void sig_pair(const char *doc, char sig[20], char usig[20]) {
    const char *a = doc ? strstr(doc, "\"sig\":\"") : NULL, *b = doc ? strstr(doc, "\"usig\":\"") : NULL;
    sig[0] = usig[0] = 0;
    if (a) snprintf(sig, 20, "%.16s", a + 7);
    if (b && b[8] != '"') snprintf(usig, 20, "%.16s", b + 8);
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    /* the bundle */
    static const char *const *HX[5];
    const char *hx[5] = { HEX_B_SMP, HEX_B_FTP, HEX_B_INST, HEX_B_KST, HEX_B_P4M };
    (void)HX;
    static const char *NM[5] = { "shadowmount", "ftpsrv", "pms-installer", "kstuff", "ps4mount" };
    static const char *FN[5] = { "shadowmountplus.elf", "ftpsrv.elf", "pms-installer.elf", "kstuff.elf", "ps4mount.elf" };
    static const int PORT[5] = { 10101, 2121, 0, 0, 8770 }, AUTO[5] = { 1, 1, 0, 0, 0 };
    for (int i = 0; i < 5; i++) {
        size_t n = unhex(hx[i], g_blob[i]);
        PAYLOAD_BUNDLE[i].name = NM[i]; PAYLOAD_BUNDLE[i].filename = FN[i];
        PAYLOAD_BUNDLE[i].port = PORT[i]; PAYLOAD_BUNDLE[i].autostart = AUTO[i]; PAYLOAD_BUNDLE[i].udp = 0;
        PAYLOAD_BUNDLE[i].data = g_blob[i]; PAYLOAD_BUNDLE[i].end = g_blob[i] + n;
    }
    /* the folders */
    mkdirs(PB_DIR); mkdirs(HB_DIR); mkdirs(TAKEN_DIR); mkdirs(HOMEBREW_DIR);
    char p[900], q[900], buf[8192];
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(p, "2\n");
    /* Payload Manager */
    {
        int ls = socket(AF_INET, SOCK_STREAM, 0), one = 1;
        setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
        struct sockaddr_in a; memset(&a, 0, sizeof(a));
        a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
        bind(ls, (struct sockaddr *)&a, sizeof(a)); listen(ls, 16);
        socklen_t al = sizeof(a); getsockname(ls, (struct sockaddr *)&a, &al);
        g_pm_port = ntohs(a.sin_port);
        static int lsv; lsv = ls;
        pthread_t t; pthread_create(&t, NULL, pm_thread, &lsv); pthread_detach(t);
    }

    /* ================= the sha cache (A4) ================= */
    fp_start();
    for (int i = 0; i < 100 && !fp_idle_once(); i++) usleep(10000);
    ok(fp_idle_once(), "the hashing worker starts and goes idle once");
    snprintf(p, sizeof(p), "%s/a.elf", PB_DIR); put_hex(p, HEX_NEW_FTP);
    char sha[72];
    ok(fp_sha_now(p, sha) && !strcmp(sha, SHA_NEW_FTP), "fp_sha_now hashes a miss at once - a decider never waits");
    snprintf(q, sizeof(q), "%s/b.elf", PB_DIR); put_hex(q, HEX_OLD_SMP);
    ok(!fp_sha(q, sha) && !sha[0], "fp_sha never hashes: a reader gets \"\" and the file is queued");
    ok(wait_idle(3000) && fp_sha(q, sha) && !strcmp(sha, SHA_OLD_SMP), "...and the worker names it soon after");
    snprintf(p, sizeof(p), "%s/.shacache", SHOP_DATA_DIR);
    for (int i = 0; i < 100 && !has((readf(p, buf, sizeof(buf)), buf), "/b.elf"); i++) usleep(20000);
    ok(has(buf, SHA_OLD_SMP " ") && has(buf, "/b.elf\n"), ".shacache keeps \"<sha> <size> <mtime> <path>\" lines");
    put_hex(q, HEX_X_UNK);
    ok(!fp_sha(q, sha), "a file that changed is never named by its old sha");
    wait_idle(3000);
    snprintf(q, sizeof(q), "%s/c.elf", PB_DIR); put_hex(q, HEX_B_KST);
    fp_put(q, SHA_NEW_SMP);   /* a lie, to prove the writer's word is what the cache keeps */
    ok(fp_sha(q, sha) && !strcmp(sha, SHA_NEW_SMP), "fp_put records a writer's sha, so the next read does not hash");
    unlink(q);
    /* two writes in one second, same size: the inode and nanoseconds tell them apart */
    /* replaced the way every writer here replaces a file - a .part renamed into place, a new inode -
       with the same size, in the same second (a Windows folder's timestamps cannot be trusted to
       the nanosecond, so the inode is what this proves) */
    snprintf(q, sizeof(q), "%s/d.elf", PB_DIR); put_hex(q, HEX_OLD_SMP);
    fp_sha_now(q, sha);
    {
        char tmpf[900]; snprintf(tmpf, sizeof(tmpf), "%s/d.elf.part-1-1", PB_DIR);
        put_hex(tmpf, HEX_NEW_SMP);           /* 15 bytes either way */
        struct stat o; stat(q, &o);
        unlink(q); rename(tmpf, q);
        age(q, (long long)o.st_mtime);        /* and the same second */
    }
    ok(fp_sha_now(q, sha) && !strcmp(sha, SHA_NEW_SMP), "a same-size replacement in the same second is never named by the old sha");
    unlink(q);
    /* a file that cannot be read is said once, not on every poll */
    if (geteuid() != 0) {
        /* on WSL's own filesystem: a Windows folder ignores the mode */
        snprintf(q, sizeof(q), "/tmp/pms-pm-%d-noread.elf", (int)getpid()); put_hex(q, HEX_X_UNK); chmod(q, 0);
        for (int i = 0; i < 3; i++) { fp_sha(q, sha); wait_idle(2000); }
        int said = 0;
        for (const char *z = g_log; (z = strstr(z, "noread.elf could not be hashed")); z++) said++;
        ok(said == 1, "a file that cannot be hashed is logged once");
        /* ...and a poll does not queue it again: the worker is kept busy on a 16 MB file first, so
           what the poll put in the queue is still there to be seen - deterministically, not by luck */
        {
            char big[900]; snprintf(big, sizeof(big), "/tmp/pms-pm-%d-big2.bin", (int)getpid());
            FILE *bf = fopen(big, "wb"); char *z = calloc(1, 1 << 20);
            for (int i = 0; i < 16; i++) fwrite(z, 1, 1 << 20, bf);
            fclose(bf); free(z);
            char bs[72]; fp_sha(big, bs);
            int busy = 0;
            for (int i = 0; i < 400 && !(busy = g_fp_working); i++) usleep(1000);
            fp_sha(q, sha);
            int queued = 0;
            pthread_mutex_lock(&g_fp_lock);
            for (int i = 0; i < g_fpq_n; i++) if (!strcmp(g_fpq[i], q)) queued = 1;
            pthread_mutex_unlock(&g_fp_lock);
            ok(busy && !queued, "...and a poll does not queue it again until it changes");
            wait_idle(15000);
            unlink(big);
        }
        chmod(q, 0644); unlink(q);
    }

    /* our own ELF, named by the version inside it (A3 step 0), across a 64 KB boundary */
    {
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/pkg-mutant-shop", ROOTDIR); mkdirs(p);
        snprintf(q, sizeof(q), "%s/PKG-MUTANT-SHOP.elf", p);
        FILE *f = fopen(q, "wb");
        char *junk = calloc(1, 140000);
        memcpy(junk, "\x7f" "ELF", 4);
        memcpy(junk + 1000, "var APP_VERSION=\"x\"", 19);              /* not a version */
        memcpy(junk + 65530, "var APP_VERSION=\"3.99.7\";", 25);        /* straddles 64 KB */
        memcpy(junk + 90000, "var APP_VERSION=\"9.9.9\";", 24);         /* a later one does not win */
        fwrite(junk, 1, 140000, f); fclose(f); free(junk);
        fp_sha(q, sha);
        wait_idle(5000);
        char v[64]; const char *vf = "";
        ok(fp_sha(q, sha), "our own ELF is hashed by the worker");
        pb_version_of("pkg-mutant-shop", sha, v, sizeof(v), &vf);
        ok(!strcmp(v, "3.99.7") && !strcmp(vf, "embedded"),
           "...and named by the first APP_VERSION it carries, found across a chunk boundary");
        snprintf(q, sizeof(q), "%s/data/pldmgr/payloads/local/pms2", ROOTDIR); mkdirs(q);
        snprintf(q, sizeof(q), "%s/data/pldmgr/payloads/local/pms2/PKG-MUTANT-SHOP.elf", ROOTDIR);
        put(q, "\x7f" "ELF a build with no version in it");
        fp_sha(q, sha); wait_idle(5000); fp_sha(q, sha);
        pb_version_of("pkg-mutant-shop", sha, v, sizeof(v), &vf);
        ok(!v[0] && !strcmp(vf, "embedded"), "a copy of ours with no version string reads embedded and unnamed");
        unlink(q);
    }

    /* ================= the journal (B3) ================= */
    {
        char v[160];
        ok(pl_journal_add(SHA_OLD_P4M, "ps4mount", "pc", "v0.5.1") == 0 &&
           pl_journal_name(SHA_OLD_P4M, v, sizeof(v)) && !strcmp(v, "v0.5.1"), "a journal line names a sha");
        pl_journal_add(SHA_OLD_P4M, "ps4mount", "pc", "v0.5.1-renamed");
        ok(pl_journal_name(SHA_OLD_P4M, v, sizeof(v)) && !strcmp(v, "v0.5.1-renamed"), "...and the newest line wins");
        ok(pl_journal_add(SHA_X_UNK, "x", "pc", "") != 0, "a line that names nothing is not written");
        /* a power cut in the middle of an append */
        snprintf(p, sizeof(p), "%s/.known", PB_DIR);
        FILE *f = fopen(p, "ab"); fprintf(f, "%s x pc 17 1.7be", SHA_X_UNK); fclose(f);
        ok(pl_journal_add(SHA_NEW_SMP, "shadowmountplus", "console", "1.1") == 0, "the next append works");
        ok(!pl_journal_name(SHA_X_UNK, v, sizeof(v)), "...and the line the power cut left unfinished names nothing");
        readf(p, buf, sizeof(buf));
        ok(!has(buf, "1.7be") && has(buf, SHA_NEW_SMP " shadowmountplus console "), "...it is gone from the file, and the new line is whole");
        /* ...and when it cannot be cut off, nothing is added: an LF after it would make it a record */
        f = fopen(p, "ab"); fprintf(f, "%s x pc 18 1.7be", SHA_X_UNK); fclose(f);
        g_ftruncate_fail = 1;
        ok(pl_journal_add(SHA_NEW_FTP, "ftpsrv", "pc", "2.2") != 0, "a torn line that cannot be cut off refuses the append");
        g_ftruncate_fail = 0;
        readf(p, buf, sizeof(buf));
        { size_t bl = strlen(buf);
          ok(bl > 5 && !strcmp(buf + bl - 5, "1.7be") && !has(buf, " ftpsrv pc ") && !pl_journal_name(SHA_X_UNK, v, sizeof(v)),
             "...the tail is left unfinished, never completed into a line that names those bytes"); }
        ok(pl_journal_add(SHA_NEW_FTP, "ftpsrv", "pc", "2.2") == 0 && pl_journal_name(SHA_NEW_FTP, v, sizeof(v)) &&
           !strcmp(v, "2.2") && !pl_journal_name(SHA_X_UNK, v, sizeof(v)), "...and once it can be cut, it is, and the append goes in");
        /* past 400 lines, the newest 300 */
        for (int i = 0; i < 405; i++) {
            char s2[72], tg[32];
            snprintf(s2, sizeof(s2), "%064x", i + 1);
            snprintf(tg, sizeof(tg), "t%d", i);
            pl_journal_add(s2, "bulk", "pc", tg);
        }
        int lines = 0;
        long len = 0;
        char *doc = slurp(p, &len);
        for (long i = 0; doc && i < len; i++) if (doc[i] == '\n') lines++;
        char s404[72]; snprintf(s404, sizeof(s404), "%064x", 405);
        char s1[72]; snprintf(s1, sizeof(s1), "%064x", 1);
        ok(lines <= 400 && lines >= 300 && pl_journal_name(s404, v, sizeof(v)) && !strcmp(v, "t404") &&
           !pl_journal_name(s1, v, sizeof(v)), "past 400 lines the newest 300 are kept");
        free(doc);
        unlink(p);
        pl_journal_add(SHA_OLD_P4M, "ps4mount", "pc", "v0.5.1");
    }

    /* ================= ran records (A5) and recovery (G5.5) ================= */
    {
        pms_ran r;
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/shadowmountplus/shadowmountplus.elf", ROOTDIR);
        ok(pl_ran_write("shadowmountplus", SHA_B_SMP, p, "boot") == 0 && pl_ran_read("shadowmountplus", &r) &&
           !strcmp(r.sha, SHA_B_SMP) && !strcmp(r.by, "boot") && pms_ran_now(&r, tls_boot_mark(), pl_uptime_s()),
           "a ran record is written whole and reads as this boot's");
        ok(pl_ran_write("../x", SHA_B_SMP, p, "boot") != 0 && pl_ran_write("y", SHA_B_SMP, p, "bad!") != 0,
           "...and a stem that is a path, or a starter A5 does not name, is not written");
        /* a power cut between the unlink and the rename */
        snprintf(p, sizeof(p), "%s/.known", PB_DIR);
        readf(p, buf, sizeof(buf));
        unlink(p);
        snprintf(q, sizeof(q), "%s/.known.part-5-1", PB_DIR); put(q, buf);
        snprintf(q, sizeof(q), "%s/.known.part-6-1", PB_DIR); put(q, "a line with no LF");
        pl_recover_dir(PB_DIR, ".known", 0);
        char v[160];
        ok(exists(p) && pl_journal_name(SHA_OLD_P4M, v, sizeof(v)), "a journal left as its .part is put back");
        snprintf(q, sizeof(q), "%s/.known.part-6-1", PB_DIR);
        ok(!exists(q), "...and a .part that is not whole is removed");
        snprintf(p, sizeof(p), "%s/ran/ftpsrv", SHOP_DATA_DIR);
        snprintf(q, sizeof(q), "%s/ran/ftpsrv.part-9-9", SHOP_DATA_DIR);
        put(q, "sha=" SHA_B_FTP "\npath=/data/x.elf\nboot=1\nup=1\nat=1\nby=boot\n");
        pl_recover_dir(SHOP_DATA_DIR "/ran", NULL, 2);
        ok(exists(p) && !exists(q), "a ran record left as its .part is put back too");
        unlink(p);
        snprintf(q, sizeof(q), "%s/x.elf.part-123-4", PB_DIR); put(q, "x");
        snprintf(p, sizeof(p), "%s/keep.part-abc", PB_DIR); put(p, "x");
        pl_sweep_parts(PB_DIR);
        ok(!exists(q) && exists(p), "a copy this app never finished is swept, and nothing else");
        unlink(p);
    }

    /* ================= naming by bytes (A3) ================= */
    {
        char v[160]; const char *vf = "";
        pb_version_of("ps4mount", SHA_OLD_P4M, v, sizeof(v), &vf);
        ok(!strcmp(v, "v0.5.1") && !strcmp(vf, "journal"), "the journal names first");
        snprintf(p, sizeof(p), "%s/.ftpsrv.ver", PB_DIR);
        put(p, "2.1\n" SHA_NEW_FTP "\nby=pc;host=PC1");
        pb_version_of("ftpsrv", SHA_NEW_FTP, v, sizeof(v), &vf);
        ok(!strcmp(v, "2.1") && !strcmp(vf, "note"), "...then a note whose sha line names those bytes");
        pb_version_of("shadowmountplus", SHA_OLD_SMP, v, sizeof(v), &vf);
        ok(!strcmp(v, "0.9") && !strcmp(vf, "known"), "...then PAYLOAD_KNOWN");
        pb_version_of("kstuff", SHA_B_KST, v, sizeof(v), &vf);
        ok(!strcmp(v, "v1.11") && !strcmp(vf, "bundle"), "...then the bundle's own sha");
        snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); put(p, "v1.12");
        pb_version_of_ex("kstuff", SHA_X_UNK, 1, v, sizeof(v), &vf);
        ok(!strcmp(v, "v1.12") && !strcmp(vf, "note1"), "...then a legacy note beside PB_DIR's own file");
        pb_version_of("kstuff", SHA_X_UNK, v, sizeof(v), &vf);
        ok(!v[0] && !vf[0], "...which speaks for no other copy");
        unlink(p);
        snprintf(p, sizeof(p), "%s/.ftpsrv.ver", PB_DIR); unlink(p);
    }

    /* ================= the boot keep rule (B4) ================= */
    {
        char ps[72], word[24], tag[160], note[600];
        const pb_entry_t *smp = &PAYLOAD_BUNDLE[0], *ins = &PAYLOAD_BUNDLE[2];
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); unlink(p);
        snprintf(q, sizeof(q), "%s/.shadowmountplus.ver", PB_DIR); unlink(q);
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(q, note, sizeof(note));
        ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_B_SMP) && has(note, "1.0\n" SHA_B_SMP "\nby=bundle"),
           "no file: the bundle is written, noted by=bundle");
        put_hex(p, HEX_NEW_SMP);
        put(q, "1.1\n" SHA_NEW_SMP "\nby=pc;host=PC1");
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(q, note, sizeof(note));
        ok(!strcmp(word, "kept") && !strcmp(tag, "1.1") && !strcmp(ps, SHA_NEW_SMP) && has(note, "by=pc;host=PC1"),
           "a newer delivered file is KEPT, and the press's note survives the boot");
        put_hex(p, HEX_OLD_SMP);
        put(q, "0.9\n" SHA_OLD_SMP "\nby=pc");
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_B_SMP), "an older one gets the bundle");
        put_hex(p, HEX_X_UNK);
        put(q, "\n" SHA_X_UNK "\nby=phone");
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "kept") && !strcmp(ps, SHA_X_UNK), "a phone place with no tag is kept - an unknown version is never replaced by a guess");
        unlink(q);
        put_hex(p, HEX_X_UNK);
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_B_SMP), "an unknown file nobody delivered gets the bundle");
        /* the slot is newer: adopted */
        unlink(p); unlink(q);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP);
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(q, note, sizeof(note));
        char got[64]; readf(p, got, sizeof(got));
        ok(!strcmp(word, "adopted") && !strcmp(ps, SHA_NEW_SMP) && has(note, "\nby=slot") && !memcmp(got + 4, "smp-new-1.1", 11),
           "a newer slot is ADOPTED into PB_DIR, noted by=slot");
        /* a delivered PB_DIR copy newer than the slot is staged into it - with the permission */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        put_hex(p, HEX_NEW_SMP); put(q, "1.1\n" SHA_NEW_SMP "\nby=pc");
        char sp[900]; slot_path("shadowmountplus", "shadowmountplus.elf", sp, sizeof(sp));
        pb_keep_row(smp, 0, ps, word, sizeof(word), tag, sizeof(tag));
        readf(sp, got, sizeof(got));
        ok(!memcmp(got + 4, "smp-old-0.9", 11), "without the autostart permission no slot changes");
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(sp, got, sizeof(got));
        ok(!memcmp(got + 4, "smp-new-1.1", 11), "with it, bytes a press delivered are staged into the older slot");
        /* a copy the boot wrote never changes a slot */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        unlink(p); unlink(q);
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(sp, got, sizeof(got));
        ok(!strcmp(word, "shipped") && !memcmp(got + 4, "smp-old-0.9", 11),
           "the bundle the boot wrote never upgrades the owner's slot (H31)");
        /* our own build's parts are always this build's */
        snprintf(p, sizeof(p), "%s/pms-installer.elf", PB_DIR); put_hex(p, HEX_OLD_INST);
        snprintf(q, sizeof(q), "%s/.pms-installer.ver", PB_DIR); put(q, "9.9\n" SHA_OLD_INST "\nby=pc");
        pb_keep_row(ins, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_B_INST), "an old pms-installer gets this build's, whatever its note says");
    }

    /* ================= the /api/payloads document (A1) ================= */
    {
        /* PB_DIR: the bundle's ftpsrv replaced by a delivered 2.1, a downloaded y.elf */
        snprintf(p, sizeof(p), "%s/ftpsrv.elf", PB_DIR); put_hex(p, HEX_NEW_FTP);
        snprintf(p, sizeof(p), "%s/.ftpsrv.ver", PB_DIR); put(p, "2.1\n" SHA_NEW_FTP "\nby=pc;host=PC1");
        snprintf(p, sizeof(p), "%s/y.elf", PB_DIR); put_hex(p, HEX_X_UNK);
        /* two slots of ShadowMountPlus, the autoloaded one the primary; a layout-1 pldmgr */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        slot("smp-copy", "ShadowMountPlus-1.1.elf", HEX_NEW_SMP);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/pldmgr", ROOTDIR); mkdirs(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/pldmgr/pldmgr_v0.6.3.elf", ROOTDIR); put_hex(p, HEX_X_UNK);
        snprintf(p, sizeof(p), "%s/data/pldmgr/autoload.txt", ROOTDIR);
        put(p, "!5000\nlocal/nanodns\nlocal/smp-copy\nlocal/pkg-mutant-shop\n");
        /* a ran record, a TAKEN note, a kept package, installed titles (one twice), an app folder */
        slot_path("smp-copy", "ShadowMountPlus-1.1.elf", q, sizeof(q));
        pl_ran_write("shadowmountplus", SHA_NEW_SMP, q, "autoload");
        snprintf(p, sizeof(p), "%s/.ppsa99810.ver", TAKEN_DIR);
        put(p, "v0.9.8\n" SHA_OLD_P4M "\nby=console;eboot=" SHA_NEW_FTP);
        {
            /* a PS4-format package: \x7FCNT, one entry (param.sfo at 0xC0) whose APP_VER is 01.05 */
            unsigned char hdr[0x100]; memset(hdr, 0, sizeof(hdr));
            memcpy(hdr, "\x7F" "CNT", 4);
            hdr[0x13] = 1;                              /* one entry */
            hdr[0x1B] = 0x80;                           /* the entry table at 0x80 */
            memcpy(hdr + 0x40, "IV0000-BGEN00071_00-RARCHCOREINST000", 36);
            hdr[0x82] = 0x10;                           /* entry id 0x1000: param.sfo */
            hdr[0x80 + 19] = 0xC0;                      /* at 0xC0 */
            hdr[0x80 + 23] = 0x34;                      /* 0x34 bytes */
            unsigned char *sf = hdr + 0xC0;
            memcpy(sf, "\0PSF", 4); sf[4] = 1; sf[5] = 1;
            sf[8] = 0x24; sf[12] = 0x2C; sf[16] = 1;    /* key table, data table, one key */
            sf[0x14 + 2] = 0x04; sf[0x14 + 3] = 0x02;   /* utf-8 string */
            sf[0x14 + 4] = 6; sf[0x14 + 8] = 8;         /* length 6, room 8, data at 0 */
            memcpy(sf + 0x24, "APP_VER", 8);
            memcpy(sf + 0x2C, "01.05", 6);
            snprintf(p, sizeof(p), "%s/RArch.pkg", HB_DIR);
            FILE *f = fopen(p, "wb"); fwrite(hdr, 1, sizeof(hdr), f); fclose(f);
            snprintf(p, sizeof(p), "%s/.rarch.pkg.ver", HB_DIR); put(p, "rarch-v1.22.2-15\n" SHA_B_FTP);
        }
        static const char *AR[3] = { "/user/app/PPSA99810", "/mnt/ext1/user/app/PPSA99810", "/user/app/CUSA00001" };
        for (int i = 0; i < 3; i++) { snprintf(p, sizeof(p), "%s%s", ROOTDIR, AR[i]); mkdirs(p); }
        snprintf(p, sizeof(p), "%s/user/app/PPSA99810/app.pkg", ROOTDIR); put(p, "data");
        snprintf(p, sizeof(p), "%s/mnt/ext1/user/app/PPSA99810/app.pkg", ROOTDIR); put(p, "data");
        snprintf(p, sizeof(p), "%s/user/app/CUSA00001/mount.lnk", ROOTDIR); put(p, "");
        snprintf(p, sizeof(p), "%s/PPSA99810", HOMEBREW_DIR); mkdirs(p);
        snprintf(p, sizeof(p), "%s/PPSA99810/eboot.bin", HOMEBREW_DIR); put(p, "eboot-bytes");
        /* what runs */
        proc_clear();
        proc_add("shadowmountplus.elf", 104); proc_add("OmniPad-PS5.elf", 300); proc_add("payload.elf", (int)getpid());
        g_ports_open[0] = 2121;
        pm_flush();
        const char *ask = "/api/payloads?stems=omnipad,hyperhen,OmniPad-PS5-1.0.4&tids=PPSA99810,CUSA99999";
        /* THE WORKER IS KEPT BUSY first (a 24 MB file at its pace of a chunk a millisecond), so the
           answer below is built while names are still pending - deterministically, not by luck. */
        {
            char big[900]; snprintf(big, sizeof(big), "/tmp/pms-pm-%d-big.bin", (int)getpid());
            FILE *bf = fopen(big, "wb"); char *z = calloc(1, 1 << 20);
            for (int i = 0; i < 24; i++) fwrite(z, 1, 1 << 20, bf);
            fclose(bf); free(z);
            char bs[72]; fp_sha(big, bs);
            for (int i = 0; i < 50 && !g_fp_working; i++) usleep(2000);
        }
        char *d1 = pl_payloads_reply(ask);
        dump("first", d1);
        ok(d1 && has(d1, "\"api\":2") && has(d1, "\"usig\":\"\""),
           "the first answer is api:2, and its usig is \"\" while files are still being named");
        ok(fp_pending() > 0, "...because the reply queued them rather than hashing on the accept loop");
        wait_idle(15000);
        { char big[900]; snprintf(big, sizeof(big), "/tmp/pms-pm-%d-big.bin", (int)getpid()); unlink(big); }
        char *d2 = pl_payloads_reply(ask);
        dump("second", d2);
        ok(d2 && !has(d2, "\"usig\":\"\"") && has(d2, "\"fp_pending\":0"), "once named, usig is set");
        /* ?sig= */
        char sg[40] = {0};
        const char *sgp = d2 ? strstr(d2, "\"sig\":\"") : NULL;
        if (sgp) snprintf(sg, sizeof(sg), "%.16s", sgp + 7);
        char ask2[400]; snprintf(ask2, sizeof(ask2), "%s&sig=%s", ask, sg);
        char *d3 = pl_payloads_reply(ask2);
        dump("unchanged", d3);
        ok(d3 && has(d3, "\"unchanged\":true") && strlen(d3) < 160, "?sig= with the same signature answers unchanged:true, nothing else");
        free(d1); free(d2); free(d3);
        /* a change moves sig and usig */
        snprintf(p, sizeof(p), "%s/.ppsa99810.ver", TAKEN_DIR); put(p, "v1.5.4\n" SHA_OLD_P4M "\nby=pc");
        pl_gen_bump();
        char *d4 = pl_payloads_reply(ask2);
        dump("changed", d4);
        ok(d4 && !has(d4, "\"unchanged\":true") && has(d4, "\"v\":\"v1.5.4\""), "a new TAKEN note moves the signature and is in the next answer");
        free(d4);
        /* a game on screen */
        snprintf(g_fake_tid, sizeof(g_fake_tid), "FAKE77031");
        char *d5 = pl_payloads_reply(ask);
        dump("game", d5);
        ok(d5 && has(d5, "\"game\":\"FAKE77031\""), "a folder app on screen is the console's game (any non-system big app)");
        free(d5);
        snprintf(g_fake_tid, sizeof(g_fake_tid), "NPXS40000");
        char *d6 = pl_payloads_reply(ask);
        ok(d6 && has(d6, "\"game\":\"\""), "...and a system app is not");
        free(d6);
        g_fake_tid[0] = 0;
    }

    /* ================= the A2 signature, and a file replaced in the same second ================= */
    {
        char s1[24], s2[24];
        pl_payloads_sig(s1, sizeof(s1));
        pl_payloads_sig(s2, sizeof(s2));
        ok(strlen(s1) == 16 && !strcmp(s1, s2), "payloads_sig: 16 hex, the same while nothing changed");
        pl_gen_bump();
        pl_payloads_sig(s2, sizeof(s2));
        ok(strcmp(s1, s2) != 0, "...and a writer's generation moves it at once");
        /* THE SAME SIZE, THE SAME SECOND, OTHER BYTES, put in place the way every writer replaces a
           file (a .part renamed over it). The memo must not keep the old sha for ever. */
        snprintf(p, sizeof(p), "%s/ps4mount.elf", PB_DIR); put_hex(p, HEX_OLD_P4M);
        fp_sha_now(p, sha); pl_gen_bump();
        char *a0 = pl_payloads_reply("/api/payloads");
        ok(entry_has(a0, "\"n\":\"ps4mount.elf\"", SHA_OLD_P4M), "ps4mount.elf is reported by its bytes");
        free(a0);
        {
            char tmpf[900]; snprintf(tmpf, sizeof(tmpf), "%s/ps4mount.elf.part-1-9", PB_DIR);
            put_hex(tmpf, HEX_B_P4M);                    /* 19 bytes either way */
            struct stat o; stat(p, &o);
            unlink(p); rename(tmpf, p);
            age(p, (long long)o.st_mtime);
        }
        usleep(3200000);                                /* the signature's own 3 s memo */
        char *a1 = pl_payloads_reply("/api/payloads");
        free(a1);
        wait_idle(5000);
        char *a2 = pl_payloads_reply("/api/payloads");
        ok(entry_has(a2, "\"n\":\"ps4mount.elf\"", SHA_B_P4M),
           "...and after a same-size rewrite in the same second, by its new bytes (A2 folds inode and nanoseconds)");
        free(a2);
        unlink(p);
        pl_gen_bump();
    }

    /* ================= busy, and how long a finished job is shown ================= */
    {
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 3; g_job.state = JOB_DOWNLOAD;
        pthread_mutex_unlock(&g_job_mtx);
        ok(pl_console_busy(0) == 1 && pl_console_busy(1) == 0,
           "busy counts a running download - and leaves it out when that job itself asks for a restart (C3.3)");
        dl_job_t jj; memset(&jj, 0, sizeof(jj));
        jj.state = JOB_DONE; jj.ended = (long long)time(NULL) - 60;
        int live1 = pl_phb_job_live(&jj);
        jj.ended = (long long)time(NULL) - 16 * 60;
        ok(live1 && !pl_phb_job_live(&jj), "a finished job is shown for 15 minutes, and not after");
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 4; g_job.state = JOB_DONE; g_job.ended = (long long)time(NULL) - 16 * 60;
        snprintf(g_job.item, sizeof(g_job.item), "old-item");
        pthread_mutex_unlock(&g_job_mtx);
        char *dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":null"), "...so /api/payloads stops reporting it as `job`");
        free(dj);
        pl_route_queue(1);
        ok(!has(g_reply, "console-dl-4"), "...and its queue row is gone");
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= Payload Manager unreadable: only what a port can check is asked ================= */
    {
        int keep = g_pm_port;
        g_pm_port = 1;
        pm_flush(); usleep(1700000);
        char *a = pl_payloads_reply("/api/payloads?stems=omnipad");
        dump("pmdown", a);
        free(a);
        g_pm_port = keep;
        pm_flush();
    }

    /* ================= a payload that names no process: running by its own port (0.5.3) ================= */
    {
        proc_clear(); proc_add("payload.elf", 777); pm_flush();      /* OmniPad, as Payload Manager lists it */
        int keep0 = g_ports_open[0];
        g_ports_open[0] = 8095; g_ports_open[1] = 9045;
        g_nprobed = 0;
        char *d = pl_payloads_reply("/api/payloads?stems=omnipad,injtest,hyperhen");
        dump("portonly", d);
        ok(d && has(d, "\"omnipad.elf\"") && has(d, "{\"n\":\"omnipad\",\"pid\":0}"),
           "OmniPad, which Payload Manager lists as payload.elf, runs by its own port: in live and live_x with pid 0");
        int stray = 0;
        for (int i = 0; i < g_nprobed; i++)
            if (g_probed[i] != 8095 && g_probed[i] != 10101 && g_probed[i] != 2121 && g_probed[i] != 8770) stray = 1;
        ok(g_nprobed > 0 && !stray && d && !has(d, "\"injtest.elf\"") && !has(d, "\"hyperhen.elf\""),
           "...and no port is tried but the bundle's and the table's own - never 9045, even where the table names it");
        free(d);
        int seen = 1;
        ok(pl_running_evidence("omnipad", "omnipad", &seen) == 1 && seen == 0,
           "the load and place guards read the same port: running, with no process to restart");
        g_nprobed = 0;
        ok(pl_running_evidence("injtest", "injtest", NULL) == 0 && g_nprobed == 0,
           "...and a 9045 in the table is never connected to, by the guards either");
        g_ports_open[0] = 0;
        char *d2 = pl_payloads_reply("/api/payloads?stems=omnipad");
        dump("portoff", d2);
        ok(d2 && !has(d2, "\"omnipad.elf\"") && pl_running_evidence("omnipad", "omnipad", NULL) == 0,
           "...with 8095 closed it is asked and stopped, for the tile and the guards alike");
        free(d2);
        g_ports_open[0] = keep0; g_ports_open[1] = 0;
        proc_clear(); pm_flush();
    }

    /* ================= fetch's pm= is that payload's own copy (C4, as apply checks it) ================= */
    {
        char pk[200];
        pl_fetch_pm_pick("OmniPad-PS5-1.0.4.elf", "omnipad.elf", pk, sizeof(pk));
        ok(!strcmp(pk, "OmniPad-PS5-1.0.4.elf"), "fetch's pm= is taken when it is that payload's own copy (one stem)");
        pl_fetch_pm_pick("shadowmountplus.elf", "omnipad.elf", pk, sizeof(pk));
        ok(!strcmp(pk, "omnipad.elf"), "...another payload's copy is not: the file lands in its own slot, by its own name");
        pl_fetch_pm_pick("helper.elf", "ps5sxhelper.elf", pk, sizeof(pk));
        ok(!strcmp(pk, "ps5sxhelper.elf"), "...a generic helper.elf is no other helper's slot (c5-helper-pm-contradicts-f2-stem)");
        pl_fetch_pm_pick("helper.elf", "xpsemu-helper.elf", pk, sizeof(pk));
        ok(!strcmp(pk, "helper.elf"), "...while a slot named by the stem's PAYLOAD_POLICY process name is its own, as apply allows");
        pl_fetch_pm_pick("ftpsrv.elf", "x.bin", pk, sizeof(pk));
        ok(!pk[0], "...and nothing is staged when the file itself is no .elf");
    }

    /* ================= a reply the heap cannot build whole is refused (G5.1) ================= */
    {
        int nulls = 0, holes = 0, last = 0;
        for (int k = 1; k <= 900; k++) {
            pl_gen_bump();
            g_realloc_n = 0; g_realloc_fail_at = k;
            char *d = pl_payloads_reply("/api/payloads?stems=omnipad&tids=PPSA99810");
            int hit = g_realloc_n >= k;
            g_realloc_fail_at = 0;
            if (!hit) { free(d); last = k; break; }
            if (!d) nulls++;
            else { holes++; char nm[32]; snprintf(nm, sizeof(nm), "oom-%d", k); dump(nm, d); free(d); }
        }
        ok(last > 1 && nulls == last - 1 && holes == 0,
           "every buffer that cannot grow makes the reply a 503 - never a document with a list missing");
        pl_gen_bump();
        char *d = pl_payloads_reply("/api/payloads?stems=omnipad&tids=PPSA99810");
        ok(d != NULL, "...and the next reply, with the heap back, is whole again");
        free(d);
    }

    /* ================= apply, record, taken (C4) ================= */
    {
        char sp[900], got[64], note[600];
        /* ShadowMountPlus runs from its primary slot, autoloaded this boot (no ran record) */
        snprintf(p, sizeof(p), "%s/ran/shadowmountplus", SHOP_DATA_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/smp-copy", ROOTDIR); rmtree(p);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        slot_path("shadowmountplus", "shadowmountplus.elf", sp, sizeof(sp));
        age(sp, tls_boot_mark() - 100);
        snprintf(p, sizeof(p), "%s/data/pldmgr/autoload.txt", ROOTDIR); put(p, "local/shadowmountplus\n");
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); put_hex(p, HEX_NEW_SMP);
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        const char *r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&host=PC1&sha=" SHA_NEW_SMP);
        readf(sp, got, sizeof(got));
        ok(!strcmp(g_status, "200 OK") && has(r, "\"ok\":true") && has(r, "\"same\":false") &&
           has(r, "local/shadowmountplus/shadowmountplus.elf") && !memcmp(got + 4, "smp-new-1.1", 11),
           "apply checks, records and stages into the primary slot");
        pms_ran rr;
        ok(pl_ran_read("shadowmountplus", &rr) && !strcmp(rr.sha, SHA_OLD_SMP) && !strcmp(rr.by, "autoload"),
           "...and FIRST records what was running - the slot copy autoloaded this boot (A5 inference)");
        snprintf(p, sizeof(p), "%s/.shadowmountplus.ver", PB_DIR); readf(p, note, sizeof(note));
        ok(has(note, "1.1\n" SHA_NEW_SMP "\nby=pc;host=PC1;at="), "...writes the note: tag, sha, by=pc, the PC, the time");
        char v[160];
        ok(pl_journal_name(SHA_NEW_SMP, v, sizeof(v)) && !strcmp(v, "1.1"), "...and the journal line");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&sha=" SHA_NEW_SMP);
        ok(has(r, "\"same\":true") && has(r, "\"k\":\"stage\",\"state\":\"skipped\""), "applying the same bytes again changes no slot");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&sha=" SHA_OLD_SMP);
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"sha_mismatch\""), "a sha that is not the file's: 409 sha_mismatch");
        r = route(pl_route_apply, "/api/payloads/apply?name=nothere.elf");
        ok(!strcmp(g_status, "404 Not Found") && has(r, "no_such_file"), "a file that is not there: 404 no_such_file");
        snprintf(p, sizeof(p), "%s/zip.elf", PB_DIR); put(p, "PK\x03\x04 archive");
        r = route(pl_route_apply, "/api/payloads/apply?name=zip.elf");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "not_elf"), "a file that is not an ELF: 409 not_elf");
        unlink(p);
        r = route(pl_route_apply, "/api/payloads/apply?name=../x.elf");
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_name"), "a name that is a path: 400 bad_name");

        /* restarts: decided again on the console */
        r = route(pl_route_apply, "/api/payloads/apply?name=ps4mount&stage=0&restart=1&explicit=1");
        ok(has(r, "\"restart\":\"skipped\"") && has(r, "\"why\":\"not-running\""), "a stem that is not running is not restarted");
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1");
        ok(has(r, "\"restart\":\"skipped\"") && has(r, "\"why\":\"game-running\""), "ShadowMountPlus is not restarted under a running game");
        g_fake_tid[0] = 0;
        proc_add("kstuff.elf", 120); proc_add("unknownpl.elf", 121); proc_add("jbtest.elf", 122); pm_flush();
        r = route(pl_route_apply, "/api/payloads/apply?name=kstuff&stage=0&restart=1&explicit=1");
        ok(has(r, "\"why\":\"never\""), "kstuff is in the NEVER set and is never restarted, whatever restart= says");
        r = route(pl_route_apply, "/api/payloads/apply?name=jbtest&stage=0&restart=1&explicit=1");
        ok(has(r, "\"why\":\"jailbreak-layer\""), "...and a jailbreak-layer row is refused by the console's own policy");
        r = route(pl_route_apply, "/api/payloads/apply?name=unknownpl&stage=0&restart=1&explicit=1");
        ok(has(r, "\"why\":\"not-in-catalogue\""), "a stem with no PAYLOAD_POLICY row is never restarted");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1&pc_busy=1");
        ok(has(r, "\"restart\":\"started\"") && has(r, "\"rid\":1"), "a restart that is allowed starts on a worker and answers at once");
        char ask[64]; int done = 0;
        for (int i = 0; i < 200 && !done; i++) {
            r = route(pl_route_restarted, "/api/payloads/restarted?id=1");
            done = has(r, "\"state\":\"done\"") || has(r, "\"state\":\"failed\"");
            if (!done) usleep(50000);
        }
        (void)ask;
        ok(has(r, "\"state\":\"done\"") && g_kills > 0 && strstr(g_lastload, "local/shadowmountplus/shadowmountplus.elf"),
           "...it stops the old pid and starts the primary slot's copy, and says done");
        ok(pl_ran_read("shadowmountplus", &rr) && !strcmp(rr.by, "apply") && !strcmp(rr.sha, SHA_NEW_SMP),
           "...and records what it started (by=apply)");
        r = route(pl_route_restarted, "/api/payloads/restarted?id=99");
        ok(!strcmp(g_status, "404 Not Found") && has(r, "no_such_restart"), "an id it never had: 404 no_such_restart");
        /* RUNNING BY ITS PORT ONLY (live_x pid 0): it runs, as /api/payloads says - and with no
           process to stop it is not restarted, and nothing is loaded beside it (C3.3 step 1) */
        proc_clear(); pm_flush();
        g_ports_open[0] = 2121;
        int loads0 = g_loads;
        r = route(pl_route_apply, "/api/payloads/apply?name=ftpsrv&stage=0&restart=1&explicit=1");
        ok(has(r, "\"restart\":\"failed\"") && has(r, "\"why\":\"no-process\"") && has(r, "\"running\":true") &&
           has(r, "not in Payload Manager's list") && has(r, "\"rid\":0") && g_loads == loads0,
           "ftpsrv seen only on its port: running, refused as no-process with its sentence, nothing started");
        g_ports_open[0] = 0;
        r = route(pl_route_apply, "/api/payloads/apply?name=ftpsrv&stage=0&restart=1");
        ok(has(r, "\"why\":\"not-running\"") && has(r, "\"running\":false"), "with no process and no port the restart is not even tried");
        /* A SECOND RESTART WHILE ONE RUNS answers busy: the first is held at its kill */
        proc_add("shadowmountplus.elf", 104); pm_flush();
        g_kill_stall = 1; g_kill_entered = 0;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1");
        ok(has(r, "\"restart\":\"started\"") && has(r, "\"rid\":2"), "a second restart starts as id 2");
        for (int i = 0; i < 300 && !g_kill_entered; i++) usleep(10000);
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1");
        ok(g_kill_entered && has(r, "\"restart\":\"busy\""), "...and a press while it runs answers busy");
        g_kill_stall = 0;
        for (int i = 0; i < 200; i++) {
            r = route(pl_route_restarted, "/api/payloads/restarted?id=2");
            if (!has(r, "\"state\":\"doing\"")) break;
            usleep(50000);
        }
        ok(has(r, "\"state\":\"done\""), "...and the first one finishes");
        char *dr = pl_payloads_reply("/api/payloads");
        dump("restarts", dr);
        free(dr);
        proc_clear(); pm_flush();

        /* record */
        r = route(pl_route_record, "/api/payloads/record?sha=" SHA_X_UNK "&tag=Alpha-2&name=PPSA97358/eboot.bin&by=pc");
        ok(has(r, "\"ok\":true") && pl_journal_name(SHA_X_UNK, v, sizeof(v)) && !strcmp(v, "Alpha-2"), "record writes one journal line");
        snprintf(p, sizeof(p), "%s/.known", PB_DIR); readf(p, buf, sizeof(buf));
        ok(has(buf, SHA_X_UNK " ppsa97358 pc "), "...an eboot's stem is its lowercase title id");
        r = route(pl_route_record, "/api/payloads/record?sha=xyz&tag=a&name=a.elf");
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_sha"), "a sha that is not one: 400 bad_sha");
        char rq[900];
        snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&by=pc", sp);
        r = route(pl_route_record, rq);
        ok(has(r, "\"ok\":true") && pl_ran_read("shadowmountplus", &rr) && !strcmp(rr.by, "pc"), "record ran=1 writes the PC's own load");
        /* taken */
        r = route(pl_route_taken, "/api/payloads/taken?tid=PPSA99810&tag=v1.5.4&sha=" SHA_B_FTP "&eboot=" SHA_B_KST "&by=console");
        snprintf(p, sizeof(p), "%s/.ppsa99810.ver", TAKEN_DIR); readf(p, note, sizeof(note));
        ok(has(r, "\"ok\":true") && has(note, "v1.5.4\n" SHA_B_FTP "\nby=console;at=") && has(note, ";eboot=" SHA_B_KST),
           "taken writes the TAKEN note with its sha and the eboot");
        ok(pl_journal_name(SHA_B_KST, v, sizeof(v)) && !strcmp(v, "v1.5.4"), "...and journals the eboot by its title");
        r = route(pl_route_taken, "/api/payloads/taken?tid=../x&tag=a");
        ok(!strcmp(g_status, "400 Bad Request"), "a title id that is not one is refused");
        /* a taken with nothing to record never empties the note a title has */
        snprintf(p, sizeof(p), "%s/.ppsa00002.ver", TAKEN_DIR); put(p, "v2.0\n" SHA_B_FTP "\nby=pc");
        r = route(pl_route_taken, "/api/payloads/taken?tid=PPSA00002");
        readf(p, note, sizeof(note));
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_tag") && !strcmp(note, "v2.0\n" SHA_B_FTP "\nby=pc"),
           "taken with neither tag nor sha: 400 bad_tag, and the title's note is left as it was");
        r = route(pl_route_taken, "/api/payloads/taken?tid=PPSA00002&tag=v2.1&by=slot");
        readf(p, note, sizeof(note));
        ok(has(note, "v2.1\n\nby=console;"), "...and a by that is not a press reads console");
        /* apply: only a press signs a delivery, and pm is this payload's own slot */
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=bundle&sha=" SHA_NEW_SMP);
        snprintf(p, sizeof(p), "%s/.shadowmountplus.ver", PB_DIR); readf(p, note, sizeof(note));
        ok(has(r, "\"ok\":true") && has(note, "1.1\n" SHA_NEW_SMP "\nby=console;"),
           "apply by=bundle writes a press's note (by=console) - the boot would overwrite a by=bundle one");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=slot&sha=" SHA_NEW_SMP);
        readf(p, note, sizeof(note));
        ok(has(note, "\nby=console;"), "...and by=slot does not pass the file off as adopted");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&pm=ftpsrv-ps5.elf");
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_name"),
           "apply with pm naming another payload's slot: 400 bad_name, nothing staged");
        snprintf(p, sizeof(p), "%s/xpsemu-helper.elf", PB_DIR); put_hex(p, HEX_X_UNK2);
        r = route(pl_route_apply, "/api/payloads/apply?name=xpsemu-helper.elf&pm=helper.elf");
        ok(!strcmp(g_status, "200 OK") && has(r, "local/helper/helper.elf"),
           "...while a slot named by the payload's process name (its PAYLOAD_POLICY proc) is its own");
        unlink(p);
        snprintf(p, sizeof(p), "%s/.xpsemu-helper.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/helper", ROOTDIR); rmtree(p);
    }

    /* ================= the phone place (pl_route_place, B2) ================= */
    {
        char inc[900], src[900], rq[1600], note[600], got[64];
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        proc_clear(); pm_flush(); g_ports_open[0] = 0;
        slot("ftpsrv", "ftpsrv-ps5.elf", HEX_B_FTP);
        snprintf(src, sizeof(src), "%s/up1.elf", inc); put_hex(src, HEX_NEW_FTP);
        int loads0 = g_loads;
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv.elf&tag=2.1-phone&by=slot", src);
        const char *r = route(pl_route_place, rq);
        snprintf(p, sizeof(p), "%s/.ftpsrv.ver", PB_DIR); readf(p, note, sizeof(note));
        char v[160];
        ok(has(r, "\"ok\":true") && has(note, "2.1-phone\n" SHA_NEW_FTP "\nby=phone;"),
           "a phone place writes its record - tag, sha, by=phone - and a by that is not a press reads phone");
        ok(pl_journal_name(SHA_NEW_FTP, v, sizeof(v)) && !strcmp(v, "2.1-phone"), "...and the journal line for a named one");
        slot_path("ftpsrv", "ftpsrv-ps5.elf", q, sizeof(q)); readf(q, got, sizeof(got));
        ok(!memcmp(got + 4, "ftp-new-2.1", 11) && !exists(src), "...into the primary slot, and the upload is gone");
        /* never a second instance: running by its process, or by its port alone */
        snprintf(src, sizeof(src), "%s/up2.elf", inc); put_hex(src, HEX_NEW_FTP);
        proc_add("ftpsrv-ps5.elf", 140); pm_flush();
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv.elf&run=1", src);
        r = route(pl_route_place, rq);
        ok(has(r, "\"already_running\":true") && has(r, "\"ran\":false") && g_loads == loads0,
           "place?run=1 never starts a second copy of a payload Payload Manager lists as running");
        proc_clear(); pm_flush(); g_ports_open[0] = 2121;
        snprintf(src, sizeof(src), "%s/up3.elf", inc); put_hex(src, HEX_NEW_FTP);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv.elf&run=1", src);
        r = route(pl_route_place, rq);
        ok(has(r, "\"already_running\":true") && g_loads == loads0, "...nor of one that holds its port");
        g_ports_open[0] = 0;
        snprintf(src, sizeof(src), "%s/up4.elf", inc); put_hex(src, HEX_NEW_FTP);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv.elf&run=1", src);
        r = route(pl_route_place, rq);
        pms_ran rr;
        ok(has(r, "\"ran\":true") && g_loads == loads0 + 1 && pl_ran_read("ftpsrv", &rr) && !strcmp(rr.by, "place"),
           "...and a payload that is not running is started once, and recorded (by=place)");
        /* a phone's second download of the file: "ftpsrv-ps5 (1).elf" is still ftpsrv */
        snprintf(src, sizeof(src), "%s/up5.elf", inc); put_hex(src, HEX_NEW_FTP);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv-ps5%%20(1).elf", src);
        r = route(pl_route_place, rq);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/ftpsrv-ps5--1-", ROOTDIR);
        snprintf(q, sizeof(q), "%s/ftpsrv-ps5--1-.elf", PB_DIR);
        ok(has(r, "\"ok\":true") && has(r, "local/ftpsrv/ftpsrv-ps5.elf\"") && has(r, "/ftpsrv.elf\"") &&
           !exists(p) && !exists(q),
           "a phone's \"name (1).elf\" lands in that payload's own slot - no second Payload Manager entry, no second copy");
        /* a payload that names no process, running by its own port: place?run=1 starts no second one */
        g_ports_open[0] = 8095;
        snprintf(src, sizeof(src), "%s/up6.elf", inc); put_hex(src, HEX_X_UNK);
        int loads1 = g_loads;
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=OmniPad-PS5.elf&run=1", src);
        r = route(pl_route_place, rq);
        ok(has(r, "\"already_running\":true") && has(r, "\"ran\":false") && g_loads == loads1,
           "...and place?run=1 starts no second OmniPad while its own port says it runs");
        g_ports_open[0] = 0;
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/omnipad", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/omnipad.elf", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.omnipad.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.omnipad.elf.ver", PB_DIR); unlink(p);
        proc_clear(); pm_flush();
    }

    /* ================= the job's row and its buttons (D2) ================= */
    {
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 7; g_job.state = JOB_DOWNLOAD; g_job.total = 100; g_job.done = 42;
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        snprintf(g_job.platform, sizeof(g_job.platform), "PS5");
        snprintf(g_job.title, sizeof(g_job.title), "PSBox Cloud Gaming");
        snprintf(g_job.tag, sizeof(g_job.tag), "v1.5.4");
        snprintf(g_job.name, sizeof(g_job.name), "PPSA99810.zip");
        snprintf(g_job.msg, sizeof(g_job.msg), "Downloading");
        pthread_mutex_unlock(&g_job_mtx);
        pl_job_step("download", "", "doing", "");
        const char *r = route(pl_route_step, "/api/payloads/step?job=7&k=install&state=done&msg=Installed%20on%20the%20PS5");
        ok(has(r, "\"ok\":true"), "a step the page ran is added to the job");
        r = route(pl_route_step, "/api/payloads/step?job=8&k=install&state=done");
        ok(!strcmp(g_status, "404 Not Found") && has(r, "no_such_job"), "...and refused for a job that is not this one");
        r = route(pl_route_step, "/api/payloads/step?job=7&k=bogus&state=done");
        ok(!strcmp(g_status, "400 Bad Request"), "...and refused for a step this console does not record");
        pl_route_queue(1);
        dump("queue", g_reply);
        ok(has(g_reply, "\"id\":\"console-dl-7\",\"lane\":\"console-fetch\"") && !has(g_reply, "title_id") &&
           has(g_reply, "\"state\":\"transferring\",\"pct\":42") && has(g_reply, "\"k\":\"install\",\"state\":\"done\""),
           "/api/queue carries the download as a console-fetch row with its steps and no title_id");
        pl_route_job(1);
        dump("jobroute", g_reply);
        ok(has(g_reply, "\"job_id\":7") && has(g_reply, "\"steps\":[") && has(g_reply, "\"item\":\"psbox-cloud-gaming\""),
           "/api/engine/job carries the job's steps and its item");
        char *dj = pl_payloads_reply("/api/payloads");
        dump("job", dj);
        ok(dj && has(dj, "\"job\":{\"id\":7,\"state\":\"downloading\",\"item\":\"psbox-cloud-gaming\""), "...and /api/payloads reports it as `job`");
        free(dj);
        pl_queue_dl_verb(1, "cancel", 6);
        ok(!strcmp(g_status, "409 Conflict") && has(g_reply, "not_current_job"), "a cancel for another job is refused");
        pl_queue_dl_verb(1, "retry", 7);
        ok(has(g_reply, "started again from its tile"), "a retry is refused with its sentence");
        pl_queue_dl_verb(1, "cancel", 7);
        ok(has(g_reply, "\"ok\":true") && g_job.cancel, "the cancel for this job reaches this job");
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_ERROR; pthread_mutex_unlock(&g_job_mtx);
        pl_route_queue(1);
        ok(has(g_reply, "\"state\":\"canceled\""), "...and the row then reads canceled, not error");
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":{\"id\":7,\"state\":\"canceled\""),
           "...and A1's `job` reads canceled too, never error - the word every PC's mirror of the row takes (D1.1)");
        ok(dj && has(dj, "\"n\":\"PPSA99810.zip\",\"err\":\"\"}"),
           "...a canceled job carries the file it lands under (`n`) and no error sentence (`err` \"\")");
        {
            /* A CANCEL COMES TO NOTHING, said as the PS4 says it: "" - the state says canceled */
            int a1 = has(dj ? strstr(dj, "\"job\":{") : NULL, "\"outcome\":\"\",\"staged_how\"");
            pl_route_queue(1);
            int d2 = has(g_reply ? strstr(g_reply, "\"id\":\"console-dl-7\"") : NULL, "\"outcome\":\"\",\"staged_how\"");
            pl_route_job(1);
            int ej = has(g_reply, "\"outcome\":\"\",\"restart\"");
            ok(a1 && d2 && ej,
               "...and its outcome is \"\" - the PS4's word - in A1, in its queue row and in /api/engine/job, never \"failed\"");
        }
        free(dj);
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":{\"id\":7,\"state\":\"done\""),
           "...while a job that had finished before a late cancel reached it stays done");
        free(dj);
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_ERROR; g_job.cancel = g_job.canceled = 0;
        snprintf(g_job.msg, sizeof(g_job.msg), "The download stopped before it finished - press Update to try again");
        pthread_mutex_unlock(&g_job_mtx);
        dj = pl_payloads_reply("/api/payloads");
        pl_route_queue(1);
        ok(dj && has(dj, "\"job\":{\"id\":7,\"state\":\"error\"") && has(g_reply, "\"state\":\"error\""),
           "...and a download that failed by itself reads error, in A1 and in the row");
        ok(dj && has(dj, "\"n\":\"PPSA99810.zip\",\"err\":\"The download stopped before it finished - press Update to try again\"}") &&
           has(g_reply, "\"msg\":\"The download stopped before it finished - press Update to try again\""),
           "...and A1's failed job carries the console's own sentence as `err` - the words its queue row shows (CONTRACT 0.7.1)");
        ok(has(dj ? strstr(dj, "\"job\":{") : NULL, "\"outcome\":\"failed\","),
           "...and its outcome stays \"failed\": only a cancel comes to nothing");
        free(dj);
        pthread_mutex_lock(&g_job_mtx); snprintf(g_job.msg, sizeof(g_job.msg), "Downloading"); pthread_mutex_unlock(&g_job_mtx);
        /* the dock posts its dismiss 1.4 s after its cancel, which can find the job in a step that
           never looks at a cancel (stage, restart) */
        pthread_mutex_lock(&g_job_mtx); g_job.cancel = g_job.canceled = 1; g_job.state = JOB_INSTALL; pthread_mutex_unlock(&g_job_mtx);
        pl_queue_dl_verb(1, "dismiss", 7);
        ok(has(g_reply, "{\"ok\":true,\"dismissed\":true}"), "a dismiss is answered as C4 says");
        pl_route_queue(1);
        dj = pl_payloads_reply("/api/payloads");
        ok(has(g_reply, "\"id\":\"console-dl-7\"") && dj && has(dj, "\"job\":{\"id\":7,\"state\":\"installing\""),
           "a dismiss that reaches a job still running hides nothing until it stops - in D2 and A1 alike, so no window loses work the console is still doing");
        free(dj);
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_ERROR; pthread_mutex_unlock(&g_job_mtx);
        pl_route_queue(1);
        ok(!has(g_reply, "console-dl-7"), "...and once it has stopped, the dismissed row is not shown again");
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":null"),
           "...and A1 stops reporting it as `job`, so a dismiss on the console reaches every PC's mirror (D1.1)");
        free(dj);
        /* a row a page had not repolled yet: an older job's dismiss, after the newer one's */
        pl_queue_dl_verb(1, "dismiss", 6);
        ok(has(g_reply, "{\"ok\":true,\"dismissed\":true}"), "an older row's dismiss is answered as done - that row is gone already");
        pl_route_queue(1);
        dj = pl_payloads_reply("/api/payloads");
        ok(!has(g_reply, "console-dl-7") && dj && has(dj, "\"job\":null"),
           "...and never brings back the newer row that was dismissed, in D2 or A1");
        free(dj);
        /* a finished payloads job keeps its row - until the next job takes the slot, a game pull included */
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 10; g_job.state = JOB_DONE; g_job.total = g_job.done = 100;
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        snprintf(g_job.platform, sizeof(g_job.platform), "PS5");
        pthread_mutex_unlock(&g_job_mtx);
        pl_route_queue(1);
        ok(has(g_reply, "\"id\":\"console-dl-10\""), "a finished download keeps its row");
        pthread_mutex_lock(&g_job_mtx);
        pl_phb_job_keep_locked();
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 11; g_job.state = JOB_DOWNLOAD;          /* a game pull: no item */
        pthread_mutex_unlock(&g_job_mtx);
        pl_route_queue(1);
        ok(!has(g_reply, "console-dl-10") && !has(g_reply, "console-dl-11"),
           "...until the next job starts: a game pull ends the row and is not a download row itself");
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":{\"id\":10,"), "A1 still reports the last payloads job across a game pull");
        free(dj);
        pl_queue_dl_verb(1, "dismiss", 10);
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":null"), "...until it is dismissed on the console");
        free(dj);
        pl_queue_dl_verb(1, "dismiss", 11);
        pl_queue_dl_verb(1, "dismiss", 7);
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":null"),
           "...and stays dismissed when a dismiss for another row follows - the game pull's own id, or an older row's");
        free(dj);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
        /* the console a step ran on, as the page names it, and the twelve-step limit said */
        pthread_mutex_lock(&g_job_mtx);
        g_job.id = 12; g_job.state = JOB_DOWNLOAD;
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        pthread_mutex_unlock(&g_job_mtx);
        r = route(pl_route_step, "/api/payloads/step?job=12&k=install&state=done&console=25301f11020487ef");
        ok(has(r, "\"ok\":true"), "a step names its console by a console_id (16 hex)");
        r = route(pl_route_step, "/api/payloads/step?job=12&k=install&state=done&console=PS5");
        ok(has(r, "\"ok\":true") && !strcmp(g_job.steps[1].console, "ps5"), "...or as PS5, read in lower case");
        static const char *K12[] = { "download", "unpack", "extras", "deliver", "install", "restart",
                                     "note", "helpers", "lines", "data", "partners", "stage", NULL };
        for (int i = 0; K12[i]; i++) {
            char u[200]; snprintf(u, sizeof(u), "/api/payloads/step?job=12&k=%s&state=done&console=ps4", K12[i]);
            r = route(pl_route_step, u);
        }
        ok(!strcmp(g_status, "409 Conflict") && has(r, "too_many_steps") && g_job.nsteps == 12,
           "a step past the twelfth is not kept, and the answer says so - never a plain ok");
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= the load guard (B4) ================= */
    {
        char sp[900], ran[900]; int staged = 0; const char *why = "";
        slot("ps4mount", "ps4mount.elf", HEX_B_P4M);                     /* v0.6.1 in the slot */
        snprintf(p, sizeof(p), "%s/ps4mount.elf", PB_DIR); put_hex(p, HEX_OLD_P4M);   /* v0.5.1 here */
        int rc = pl_load_guarded(p, "ps4mount.elf", ran, sizeof(ran), &staged, &why);
        slot_path("ps4mount", "ps4mount.elf", sp, sizeof(sp));
        char got[64]; readf(sp, got, sizeof(got));
        ok(rc == 0 && !staged && !strcmp(why, "slot-newer") && !memcmp(got + 4, "ps4mount-v0.6.1", 15) &&
           strstr(g_lastload, "local/ps4mount/ps4mount.elf"),
           "Run never puts an older PB_DIR copy over a newer slot - the slot's own is started");
        slot("ps4mount", "ps4mount.elf", HEX_X_UNK2);
        rc = pl_load_guarded(p, "ps4mount.elf", ran, sizeof(ran), &staged, &why);
        ok(rc == 0 && !staged && !strcmp(why, "slot-unknown"), "...nor over a slot nobody can name");
        slot("ps4mount", "ps4mount.elf", HEX_OLD_P4M);
        put_hex(p, HEX_B_P4M);
        rc = pl_load_guarded(p, "ps4mount.elf", ran, sizeof(ran), &staged, &why);
        readf(sp, got, sizeof(got));
        ok(rc == 0 && staged && !memcmp(got + 4, "ps4mount-v0.6.1", 15), "a newer named PB_DIR copy is staged and started");
        pms_ran rr;
        ok(pl_ran_read("ps4mount", &rr) && !strcmp(rr.by, "run"), "...and recorded (by=run)");
    }

    /* ================= the console's own download (dl_worker, B2) ================= */
    {
        char rel[900], note[600], got[64], v[160], sp[900], upper[72];
        snprintf(rel, sizeof(rel), "%s/rel-omnipad.elf", ROOTDIR); put_hex(rel, HEX_X_UNK2);
        slot("omnipad", "OmniPad-PS5.elf", HEX_X_UNK);
        slot_path("omnipad", "OmniPad-PS5.elf", sp, sizeof(sp));
        snprintf(upper, sizeof(upper), "%s", SHA_X_UNK2);
        for (char *c = upper; *c; c++) if (*c >= 'a' && *c <= 'f') *c = (char)(*c - 32);
        proc_clear(); pm_flush();
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 30; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
        snprintf(g_job.url, sizeof(g_job.url), "file:%s", rel);
        snprintf(g_job.path, sizeof(g_job.path), "%s/omnipad.elf.part", PB_DIR);
        snprintf(g_job.final, sizeof(g_job.final), "%s/omnipad.elf", PB_DIR);
        snprintf(g_job.digest, sizeof(g_job.digest), "%s", upper);
        snprintf(g_job.tag, sizeof(g_job.tag), "v1.0.4-hotfix1");
        snprintf(g_job.pm_file, sizeof(g_job.pm_file), "OmniPad-PS5.elf");
        snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
        snprintf(g_job.item, sizeof(g_job.item), "omnipad");
        snprintf(g_job.name, sizeof(g_job.name), "omnipad.elf");       /* what the fetch route sets */
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        snprintf(p, sizeof(p), "%s/.omnipad.elf.ver", PB_DIR);
        if (!exists(p)) snprintf(p, sizeof(p), "%s/.omnipad.ver", PB_DIR);
        readf(p, note, sizeof(note));
        readf(sp, got, sizeof(got));
        ok(g_job.state == JOB_DONE && !strcmp(g_job.outcome, "staged") && !strcmp(g_job.sha, SHA_X_UNK2) &&
           !strcmp(g_job.staged, sp), "a console download of a payload ends staged, with its sha and its slot");
        ok(has(note, "v1.0.4-hotfix1\n" SHA_X_UNK2 "\nby=console;at="),
           "...its note names the release's digest in lower case, by=console (dl_note_text)");
        ok(pl_journal_name(SHA_X_UNK2, v, sizeof(v)) && !strcmp(v, "v1.0.4-hotfix1"), "...the journal names those bytes");
        ok(!memcmp(got + 4, "another-build-nobody-named", 26) && job_step_is("download", "done") &&
           job_step_is("note", "done") && job_step_is("stage", "done"), "...and Payload Manager's slot holds them, each step said");
        {
            char *dw = pl_payloads_reply("/api/payloads");
            dump("jobdone", dw);
            ok(dw && has(dw, "\"tag\":\"v1.0.4-hotfix1\",\"outcome\":\"staged\",\"staged_how\":\"idle\",\"next\":\"\","),
               "A1's `job` says what the job came to - tag, outcome, staged_how, next - so a PC's mirror says it too (D1.1)");
            ok(dw && has(dw, "\"next\":\"\",\"n\":\"omnipad.elf\",\"err\":\"\"}"),
               "...then the file it landed under (n) and, for a job that did not fail, no error sentence (err) - CONTRACT 0.7.1");
            free(dw);
            pl_route_queue(1);
            ok(has(g_reply, "\"tag\":\"v1.0.4-hotfix1\"") &&
               has(g_reply, "\"outcome\":\"staged\",\"staged_how\":\"idle\",\"next\":\"\"}"),
               "...in the same words as the console's own queue row");
        }
        /* the file changes between being named and being staged: the slot is left as it was */
        slot("omnipad", "OmniPad-PS5.elf", HEX_X_UNK);
        pthread_mutex_lock(&g_job_mtx);
        g_job.id = 31; g_job.state = JOB_DOWNLOAD; g_job.nsteps = 0; g_job.staged[0] = 0; g_job.outcome[0] = 0;
        snprintf(g_job.path, sizeof(g_job.path), "%s/omnipad.elf.part", PB_DIR);   /* a finished job's path is its file */
        pthread_mutex_unlock(&g_job_mtx);
        g_ilog_hook = corrupt_on_delivered;
        dl_worker(NULL);
        g_ilog_hook = NULL;
        readf(sp, got, sizeof(got));
        ok(!memcmp(got + 4, "a-build-nobody-named", 20) && job_step_is("stage", "error") && !g_job.staged[0],
           "a copy that changed after it was named is never staged under the name - the stage is checked against the sha");
        snprintf(p, sizeof(p), "%s/omnipad.elf", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.omnipad.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/omnipad", ROOTDIR); rmtree(p);
        unlink(rel);
    }

    /* ================= the archive step: a folder app, named by its eboot (B2) ================= */
    {
        char zip[900], note[600], v[160], ez[72], ee[72];
        snprintf(zip, sizeof(zip), "%s/rel-psbox.zip", ROOTDIR); put(zip, "PK\x03\x04 a release archive");
        sha256_file(zip, ez, sizeof(ez));
        {
            char ep[900]; snprintf(ep, sizeof(ep), "%s/eb.bin", ROOTDIR); put(ep, g_ar_eboot);
            sha256_file(ep, ee, sizeof(ee)); unlink(ep);
        }
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 32; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.archive = 1;
        snprintf(g_job.url, sizeof(g_job.url), "file:%s", zip);
        snprintf(g_job.path, sizeof(g_job.path), "%s/psbox.zip.part", HB_DIR);
        snprintf(g_job.final, sizeof(g_job.final), "%s/psbox.zip", HB_DIR);
        snprintf(g_job.tag, sizeof(g_job.tag), "v1.5.4");
        snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
        snprintf(g_job.ar_root, sizeof(g_job.ar_root), "%s", HOMEBREW_DIR);
        snprintf(g_job.ar_tid, sizeof(g_job.ar_tid), "PPSA97777");
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        snprintf(p, sizeof(p), "%s/.ppsa97777.ver", TAKEN_DIR); readf(p, note, sizeof(note));
        char want[300]; snprintf(want, sizeof(want), "v1.5.4\n%s\nby=console;at=", ez);
        char wante[120]; snprintf(wante, sizeof(wante), ";eboot=%s", ee);
        ok(g_job.state == JOB_DONE && !strcmp(g_job.outcome, "installed") && job_step_is("unpack", "done") &&
           job_step_is("note", "done"), "a console download of a folder app ends installed, its unpack and note said");
        ok(has(note, want) && has(note, wante), "...the TAKEN note: the tag, the archive's sha, by=console and the eboot's sha");
        snprintf(p, sizeof(p), "%s/.known", PB_DIR); readf(p, buf, sizeof(buf));
        char jl[120]; snprintf(jl, sizeof(jl), "%s ppsa97777 console ", ee);
        ok(has(buf, jl) && pl_journal_name(ee, v, sizeof(v)) && !strcmp(v, "v1.5.4"),
           "...the journal names the eboot by its lowercase title id");
        snprintf(p, sizeof(p), "%s/psbox.zip", HB_DIR);
        ok(!exists(p), "...and the archive is gone once it is unpacked");
        snprintf(p, sizeof(p), "%s/PPSA97777", HOMEBREW_DIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/.ppsa97777.ver", TAKEN_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.psbox.zip.ver", HB_DIR); unlink(p);
        unlink(zip);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= dl_note_text on its own (B1) ================= */
    {
        char o[400], upper[72];
        snprintf(upper, sizeof(upper), "%s", SHA_NEW_SMP);
        for (char *c = upper; *c; c++) if (*c >= 'a' && *c <= 'f') *c = (char)(*c - 32);
        dl_note_text(o, sizeof(o), "1.1", upper, NULL, "console", NULL);
        ok(!strncmp(o, "1.1\n" SHA_NEW_SMP "\nby=console;at=", strlen("1.1\n" SHA_NEW_SMP "\nby=console;at=")),
           "dl_note_text: tag, the digest in lower case, by and the time");
        snprintf(p, sizeof(p), "%s/n.elf", ROOTDIR); put_hex(p, HEX_OLD_SMP);
        dl_note_text(o, sizeof(o), "0.9", "not-a-digest", p, "console", SHA_B_KST);
        ok(has(o, "0.9\n" SHA_OLD_SMP "\nby=console;") && has(o, ";eboot=" SHA_B_KST),
           "...with no digest the file is hashed, and an eboot sha is kept");
        unlink(p);
        dl_note_text(o, sizeof(o), "", SHA_NEW_SMP, NULL, "console", NULL);
        ok(!o[0], "...and a note with no tag is not written at all");
    }

    /* ================= what is still on its way in is not a payload ================= */
    {
        char nm[300]; long long sz = 0;
        snprintf(p, sizeof(p), "%s/x.party.elf", PB_DIR); put_hex(p, HEX_X_UNK);
        snprintf(q, sizeof(q), "%s/y.elf.part", PB_DIR); put_hex(q, HEX_X_UNK);
        char r3[900]; snprintf(r3, sizeof(r3), "%s/z.elf.part-12-3", PB_DIR); put_hex(r3, HEX_X_UNK);
        int party = 0, part = 0;
        for (int k = 0; k < 64 && pb_downloaded_find(NULL, nm, sizeof(nm), &sz, k); k++) {
            if (!strcmp(nm, "x.party.elf")) party = 1;
            if (strstr(nm, "y.elf.part") || strstr(nm, "z.elf.part")) part = 1;
        }
        ok(party && !part, "an upload's .part and our own .part-<n>-<n> are skipped; x.party.elf is a payload");
        unlink(p); unlink(q); unlink(r3);
    }

    /* ================= the queue verb's row (C4) ================= */
    {
        long long n = 0;
        ok(queue_row_of("/api/queue/console-local/cancel", &n) == 0, "console-local is the install slot");
        ok(queue_row_of("/api/queue/console-dl-7/dismiss", &n) == 1 && n == 7, "console-dl-7 is download job 7");
        ok(queue_row_of("/api/queue/job-12/cancel", &n) == -1 && queue_row_of("/api/queue/console-dl-/cancel", &n) == -1 &&
           queue_row_of("/api/queue/console-localx/retry", &n) == -1 && queue_row_of("/api/queue/console-dl-0/cancel", &n) == -1,
           "any other id is no row of this console's - never the install slot");
    }

    /* ================= the sweep: a .elf that is not an ELF (B4.7) ================= */
    {
        snprintf(p, sizeof(p), "%s/y2jb_update.zip.elf", PB_DIR); put(p, "PK\x03\x04 an archive");
        snprintf(q, sizeof(q), "%s/.y2jb_update.zip.ver", PB_DIR); put(q, "v1.0.2-254c85f");
        char r2[900]; snprintf(r2, sizeof(r2), "%s/real.elf", PB_DIR); put_hex(r2, HEX_X_UNK);
        sweep_leftovers();
        ok(!exists(p) && !exists(q), "a PB_DIR .elf that does not start like an ELF goes, and its note with it");
        ok(exists(r2), "...and a real one stays");
        unlink(r2);
    }

    /* ================= the boot: keep, then launch what is not up (B4.4, B4.5) ================= */
    {
        char sp[900];
        snprintf(p, sizeof(p), "%s/ftpsrv.elf", PB_DIR); put_hex(p, HEX_B_FTP);
        snprintf(q, sizeof(q), "%s/.ftpsrv.ver", PB_DIR); put(q, "2.0\n" SHA_B_FTP "\nby=bundle");
        slot("ftpsrv", "ftpsrv-ps5.elf", HEX_B_FTP);
        slot_path("ftpsrv", "ftpsrv-ps5.elf", sp, sizeof(sp));
        snprintf(p, sizeof(p), "%s/ran/ftpsrv", SHOP_DATA_DIR); unlink(p);
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        g_ports_open[0] = 0;
        g_autostart_off = 0;
        g_lastload[0] = 0;
        g_pb_log[0] = 0;
        payload_bootstrap(NULL);
        pms_ran rr;
        ok(strstr(g_lastload, "local/ftpsrv/ftpsrv-ps5.elf") != NULL,
           "a row that is not up is launched from Payload Manager's slot when the slot holds PB_DIR's bytes");
        ok(pl_ran_read("ftpsrv", &rr) && !strcmp(rr.by, "boot") && !strcmp(rr.sha, SHA_B_FTP),
           "...and the boot records what it started (by=boot)");
        ok(strstr(g_pb_log, "shadowmount=already-running") != NULL,
           "a payload Payload Manager lists as running is not started again, port or no port");
        int rows = 0;
        for (const char *z = g_pb_log; *z; z++) if (*z == '=') rows++;
        ok(rows == 5 && strstr(g_pb_log, "pms-installer=shipped") && strstr(g_pb_log, "kstuff=") &&
           strstr(g_pb_log, "ps4mount=kept(v0.6.1)"),
           "every row is in the boot log, each once, a kept one with its version");
        /* autostart off: our folder is still settled, nothing is started */
        snprintf(p, sizeof(p), "%s/kstuff.elf", PB_DIR); unlink(p);
        g_autostart_off = 1;
        g_loads = 0;
        payload_bootstrap(NULL);
        ok(exists(p) && g_loads == 0, "with autostart off the keep rule still runs (our folder only) and nothing starts");
        ok(has(g_pb_log, "autostart=off") && has(g_pb_log, "shadowmount=") && has(g_pb_log, "ftpsrv=") &&
           has(g_pb_log, "kstuff=shipped") && !has(g_pb_log, "disabled by the user"),
           "...and the boot log still says what the keep rule did to every row, then that autostart is off");
        g_autostart_off = 0;
    }

    /* ================= a download that did not finish, and one that was canceled (D2) ================= */
    {
        for (int k = 0; k < 2; k++) {
            pthread_mutex_lock(&g_job_mtx);
            memset(&g_job, 0, sizeof(g_job));
            g_job.id = 38 + k; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
            g_job.cancel = k;                         /* the dock's cancel, as pl_queue_dl_verb sets it */
            snprintf(g_job.url, sizeof(g_job.url), "%s", "https://example.invalid/x.elf");
            snprintf(g_job.path, sizeof(g_job.path), "%s/x.elf.part", PB_DIR);
            snprintf(g_job.final, sizeof(g_job.final), "%s/x.elf", PB_DIR);
            snprintf(g_job.item, sizeof(g_job.item), "omnipad");
            snprintf(g_job.name, sizeof(g_job.name), "x.elf");
            pthread_mutex_unlock(&g_job_mtx);
            g_dl_cancel = k;
            dl_worker(NULL);
            g_dl_cancel = 0;
            char smsg[200] = {0}, jmsg[300];
            pthread_mutex_lock(&g_job_mtx);
            for (int i = 0; i < g_job.nsteps; i++)
                if (!strcmp(g_job.steps[i].k, "download")) snprintf(smsg, sizeof(smsg), "%s", g_job.steps[i].msg);
            snprintf(jmsg, sizeof(jmsg), "%s", g_job.msg);
            int err_state = g_job.state == JOB_ERROR;
            pthread_mutex_unlock(&g_job_mtx);
            err_state = err_state && job_step_is("download", "error");     /* it takes g_job_mtx itself */
            char *dj = pl_payloads_reply("/api/payloads");
            const char *jb = dj ? strstr(dj, "\"job\":{") : NULL;
            if (k == 0) {
                ok(err_state && !strcmp(smsg, "The download did not finish (no network in a test).") &&
                   !strcmp(jmsg, smsg),
                   "a download that did not finish says so in a sentence, the transport's words in brackets - on its step and as the job's msg (the PS4's words)");
                ok(has(jb, "\"state\":\"error\"") && has(jb, "\"outcome\":\"failed\",") &&
                   has(jb, "\"err\":\"The download did not finish (no network in a test).\"}"),
                   "...and A1's job: error, failed, and that sentence as `err`, which a PC's mirror shows");
            } else {
                ok(err_state && !strcmp(smsg, "Canceled") && !bare_code(smsg) &&
                   !strcmp(jmsg, "The download did not finish (canceled)."),
                   "a canceled download's step says Canceled, as the PS4's does, and never the bare word the transport gave");
                ok(has(jb, "\"state\":\"canceled\"") && has(jb, "\"outcome\":\"\",") && has(jb, "\"err\":\"\"}"),
                   "...and A1's job, run for real through dl_worker: canceled, outcome \"\", no error sentence");
            }
            free(dj);
        }
        /* THE TRANSPORT'S RAW WORDS ARE MADE PLAIN before they go in the brackets: the https lane
           writes "<step>=0x<code>" and "(0x<code>)", the plain one "cannot write <path>", and the
           sentence is what every PC's mirror row and the mount lane's error row show */
        static const char *const RAW[4][2] = {
            { "the connection dropped at 12 bytes (0x80431234)", "The download did not finish (the connection dropped at 12 bytes)." },
            { "connect=0x80431234", "The download did not finish (this console's connection to that site failed)." },
            { "cannot write /mnt/usb0/homebrew/x.elf.part", "The download did not finish (the file could not be created on that drive)." },
            { "this console refused the site's security certificate (0x8095f006)",
              "The download did not finish (this console refused the site's security certificate)." } };
        int plain_ok = 1, plain_a1 = 1;
        char plain_bad[400] = "";
        for (int k = 0; k < 4; k++) {
            pthread_mutex_lock(&g_job_mtx);
            memset(&g_job, 0, sizeof(g_job));
            g_job.id = 50 + k; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
            snprintf(g_job.url, sizeof(g_job.url), "err:%s", RAW[k][0]);
            snprintf(g_job.path, sizeof(g_job.path), "%s/x.elf.part", PB_DIR);
            snprintf(g_job.final, sizeof(g_job.final), "%s/x.elf", PB_DIR);
            snprintf(g_job.item, sizeof(g_job.item), "omnipad");
            snprintf(g_job.name, sizeof(g_job.name), "x.elf");
            pthread_mutex_unlock(&g_job_mtx);
            dl_worker(NULL);
            char smsg[200] = {0}, jmsg[300];
            pthread_mutex_lock(&g_job_mtx);
            for (int i = 0; i < g_job.nsteps; i++)
                if (!strcmp(g_job.steps[i].k, "download")) snprintf(smsg, sizeof(smsg), "%s", g_job.steps[i].msg);
            snprintf(jmsg, sizeof(jmsg), "%s", g_job.msg);
            pthread_mutex_unlock(&g_job_mtx);
            if (strcmp(smsg, RAW[k][1]) || strcmp(jmsg, RAW[k][1])) {
                plain_ok = 0;
                snprintf(plain_bad, sizeof(plain_bad), "%s -> step '%s', msg '%s'", RAW[k][0], smsg, jmsg);
            }
            char *dj = pl_payloads_reply("/api/payloads");
            const char *jb = dj ? strstr(dj, "\"job\":{") : NULL;
            char want[260];
            snprintf(want, sizeof(want), "\"err\":\"%s\"}", RAW[k][1]);
            /* within the job object only: it ends at that `err` */
            const char *we = jb ? strstr(jb, want) : NULL;
            if (!we) plain_a1 = 0;
            for (const char *p = jb; we && p < we + strlen(want); p++)
                if (!strncmp(p, "0x8", 3) || !strncmp(p, "/mnt/", 5)) plain_a1 = 0;
            free(dj);
        }
        if (!plain_ok) printf("  the first one that was not: %s\n", plain_bad);
        ok(plain_ok, "a download's sentence carries the transport's words made plain - no raw code, no path - on its step and as the job's msg");
        ok(plain_a1, "...and A1's job `err`, which every PC's mirror row shows, holds that same plain sentence and no code or path");
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= a step done in place moves sig, never usig (A1) ================= */
    {
        wait_idle(5000);
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 40; g_job.state = JOB_DOWNLOAD; g_job.total = 100; g_job.done = 50;
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        snprintf(g_job.platform, sizeof(g_job.platform), "PS5");
        pl_job_step_locked("download", "", "doing", "");
        pl_job_step_locked("unpack", "", "todo", "");
        pthread_mutex_unlock(&g_job_mtx);
        char s1[20], u1[20], s2[20], u2[20], s3[20], u3[20];
        char *a = pl_payloads_reply("/api/payloads");
        sig_pair(a, s1, u1);
        /* the download finishes IN PLACE: the same two steps, the same pct and state, and no writer
           moves g_pl_gen - only the step's own state changed */
        pthread_mutex_lock(&g_job_mtx);
        pl_job_step_locked("download", "", "done", "");
        int two = g_job.nsteps == 2;
        pthread_mutex_unlock(&g_job_mtx);
        char *b = pl_payloads_reply("/api/payloads");
        sig_pair(b, s2, u2);
        char *c = pl_payloads_reply("/api/payloads");
        sig_pair(c, s3, u3);
        ok(two && s1[0] && s2[0] && strcmp(s1, s2) != 0,
           "a step marked done in place (no new step, the same pct and state) moves A1's sig, so a ?sig= reader repaints the steps");
        ok(u1[0] && !strcmp(u1, u2),
           "...and leaves usig alone: a step's progress is no reason for an update check");
        ok(!strcmp(s2, s3) && !strcmp(u2, u3), "...and a reply with nothing changed moves neither");
        /* NEW WORDS IN PLACE: the same k and state, another sentence - the page posts a second
           partners step, or a step's words move on */
        char s4[20], u4[20];
        pthread_mutex_lock(&g_job_mtx);
        pl_job_step_locked("unpack", "", "todo", "Waiting for the download");
        int still_two = g_job.nsteps == 2;
        pthread_mutex_unlock(&g_job_mtx);
        char *d = pl_payloads_reply("/api/payloads");
        sig_pair(d, s4, u4);
        ok(still_two && s4[0] && strcmp(s3, s4) != 0 && !strcmp(u3, u4),
           "a step given new words in place (the same k and state) moves sig too, never usig - a PC's mirror shows the new words");
        free(d);
        free(a); free(b); free(c);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= the console's own download asked to restart: what its step says (C3.3, D2) ================= */
    {
        /* 0: a game is running - decided against; 1: running by its port only, with no process to
           stop - tried and failed; 2: another restart is running - busy */
        static const char *const SAY[3] = {
            "A game is running",
            "It is not in Payload Manager's list, so it was not restarted - start it from its tile",
            "Another restart was running" };
        static const char *const STATE[3] = { "skipped", "error", "skipped" };
        static const char *const WHY[3] = { "game-running", "no-process", "busy" };
        static const char *const RWORD[3] = { "skipped", "failed", "busy" };
        char rel[900], sp[900];
        snprintf(rel, sizeof(rel), "%s/rel-smp.elf", ROOTDIR);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        slot_path("shadowmountplus", "shadowmountplus.elf", sp, sizeof(sp));
        for (int k = 0; k < 3; k++) {
            put_hex(rel, k == 1 ? HEX_OLD_SMP : HEX_NEW_SMP);    /* other bytes than the slot's, each time */
            proc_clear();
            if (k != 1) proc_add("shadowmountplus.elf", 104);
            pm_flush();
            g_ports_open[0] = k == 1 ? 10101 : 0;
            snprintf(g_fake_tid, sizeof(g_fake_tid), "%s", k == 0 ? "PPSA01234" : "");
            if (k == 2) { pthread_mutex_lock(&g_rs_lock); g_rs_busy = 1; pthread_mutex_unlock(&g_rs_lock); }
            pthread_mutex_lock(&g_job_mtx);
            memset(&g_job, 0, sizeof(g_job));
            g_job.id = 41 + k; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
            g_job.want_restart = 1;
            snprintf(g_job.url, sizeof(g_job.url), "file:%s", rel);
            snprintf(g_job.path, sizeof(g_job.path), "%s/shadowmountplus.elf.part", PB_DIR);
            snprintf(g_job.final, sizeof(g_job.final), "%s/shadowmountplus.elf", PB_DIR);
            snprintf(g_job.tag, sizeof(g_job.tag), "%s", k == 1 ? "0.9" : "1.1");
            snprintf(g_job.pm_file, sizeof(g_job.pm_file), "shadowmountplus.elf");
            snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
            snprintf(g_job.item, sizeof(g_job.item), "shadowmountplus");
            snprintf(g_job.name, sizeof(g_job.name), "shadowmountplus.elf");
            pthread_mutex_unlock(&g_job_mtx);
            dl_worker(NULL);
            if (k == 2) { pthread_mutex_lock(&g_rs_lock); g_rs_busy = 0; pthread_mutex_unlock(&g_rs_lock); }
            char rmsg[200] = {0}, rstate[16] = {0}, jwhy[48], jrw[16], step[400];
            pthread_mutex_lock(&g_job_mtx);
            for (int i = 0; i < g_job.nsteps; i++)
                if (!strcmp(g_job.steps[i].k, "restart")) {
                    snprintf(rmsg, sizeof(rmsg), "%s", g_job.steps[i].msg);
                    snprintf(rstate, sizeof(rstate), "%s", g_job.steps[i].state);
                }
            snprintf(jwhy, sizeof(jwhy), "%s", g_job.why);
            snprintf(jrw, sizeof(jrw), "%s", g_job.restart);
            int staged = g_job.state == JOB_DONE && !strcmp(g_job.outcome, "staged");
            pthread_mutex_unlock(&g_job_mtx);
            char what[300];
            snprintf(what, sizeof(what), "case %d: the restart step is %s and says \"%s\" (got %s \"%s\"), the job staged", k,
                     STATE[k], SAY[k], rstate, rmsg);
            ok(staged && !strcmp(rstate, STATE[k]) && !strcmp(rmsg, SAY[k]) && !bare_code(rmsg), what);
            snprintf(what, sizeof(what), "case %d: ...and the reason code stays in the job's why (%s, got %s/%s)", k,
                     WHY[k], jwhy, jrw);
            ok(!strcmp(jwhy, WHY[k]) && !strcmp(jrw, RWORD[k]), what);
            pl_route_job(1);
            char ewhy[80]; snprintf(ewhy, sizeof(ewhy), "\"why\":\"%s\"}", WHY[k]);
            int ej = has(g_reply, ewhy);
            pl_route_queue(1);
            snprintf(step, sizeof(step), "\"k\":\"restart\",\"state\":\"%s\",\"msg\":\"%s\"}", STATE[k], SAY[k]);
            snprintf(what, sizeof(what), "case %d: ...the same words on the console's own queue row, the code in /api/engine/job's why", k);
            ok(ej && has(g_reply, step), what);
            char *dj = pl_payloads_reply("/api/payloads");
            snprintf(what, sizeof(what), "case %d: ...and in A1's job, which every PC mirrors (D1.1)", k);
            ok(has(dj ? strstr(dj, "\"job\":{") : NULL, step), what);
            free(dj);
        }
        unlink(rel);
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.shadowmountplus.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.shadowmountplus.elf.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/shadowmountplus", ROOTDIR); rmtree(p);
        proc_clear(); pm_flush();
        g_ports_open[0] = 0; g_fake_tid[0] = 0;
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

FUNCS2 = ("hexval", "qparam_raw", "qparam", "qparam_fit", "json_escape", "ver_trim", "path_ext_is",
          "pm_stem", "ver_cmp", "tls_boot_mark", "now_ms_local", "write_all_checked", "slurp",
          "json_str_after_lim", "pkg_content_id", "pms_file_stem", "pms_name_is_bundled",
          "pb_name_is_bundled", "dl_note_path", "dl_take_note", "dl_taken_version", "dl_taken_note",
          "pms_sha256_init", "pms_sha256_block", "pms_sha256_update", "pms_sha256_final",
          "sha256_file", "pm_layout2", "pm_slot_filename", "pm_autoload_read", "pm_slot_pick",
          "pm_slot_find", "pm_slot_meta", "pms_part_name", "pb_stage_named", "pm_send", "pm_get",
          "pm_list_get_ex", "pm_list_get", "pm_running", "title_has_data", "app_ids_json",
          "pb_downloaded_find", "bundle_version_of", "queue_row_of", "sweep_unlink", "sweep_leftovers",
          "pb_log_add", "is_incoming_upload", "payload_place_vet", "job_set")

# Lifted after the payload facts block, because they call into it: the console's own download, how
# it ends, its note, and the archive step that follows it.
FUNCS2_AFTER = ("dl_note_text", "dl_job_end", "ar_progress", "job_archive_step", "dl_worker")

REGIONS2 = (
    ("static const char PM_HDR_TAIL[]", "'C','o','n'"),
    ("/* ---------------- SHA-256 ---", "#define PMS_ROR"),
    ("#define PATH_TOO_LONG_JSON", "#define QFIT_REFUSAL"),
    ("#define PM_LIST_MAX", "#define PM_LIST_MAX"),
    ("#define PM_LIST_TTL_MS", "#define PM_LIST_TTL_MS"),
    ("enum { JOB_IDLE = 0", "int       ar_keep;"),
    ("/* ---- 3.99.5: A PAYLOADS & HOMEBREWS JOB", "struct { char k[12];"),
    ("} dl_job_t;", "static pthread_mutex_t g_job_mtx"),
    ("/* A local (USB / already-on-console) install in flight.", "static pthread_mutex_t g_linst_lock"),
    ("static const char *APP_DATA_ROOTS[] = {", "\"/mnt/ext1/user/app\", \"/mnt/ext2/user/app\", NULL };"),
    ("static const char *HB_ROOTS[] = {", "};"),
    ("/* ---- PAYLOAD FACTS: the locks", "const char *by, const char *host, const char *eboot);"),
    ("#define NOTE_HASH_MAX", "#define NOTE_HASH_MAX"),
)


# ================================ program 3: the PC first (E7) ===================================

# A console without the hook: pms_companion_first and no pms_companion_failed (one shared minute).
# Both consoles define the hook now; this is what the shared worker does for one that does not.
PRELUDE3_PC = r'''
#define PMS_HAVE_COMPANION_FIRST 1
#define PMS_COMPANION_PLATFORM "PS5"
static char g_pc_base[96];
static int pms_companion_first(char *url, size_t usz) {
    snprintf(url, usz, "%s", g_pc_base);
    return g_pc_base[0] != 0;
}
'''

# The PC and GitHub, played here, for both shapes.
PRELUDE3_NET = r'''
/* the PC and GitHub, played here: what each answers, and how often each was asked */
static const char *g_pc_doc = "";
static int g_pc_status = 200, g_pc_asks, g_gh_asks, g_pc_timeout;
static char g_pc_last[900];
static char g_gh_doc[4096];
/* a PC that is switched off, by the address it was asked at: "http://<ip>:<port>/" */
static char g_pc_dead[2][96];
static int https_get_text_to(const char *url, char *out, size_t outsz, long long *got,
                             char *err, size_t errsz, int timeout_s) {
    const char *doc = "";
    int st = -1;
    if (err && errsz) err[0] = 0;
    if (!strncmp(url, "http://", 7)) {
        g_pc_asks++;
        g_pc_timeout = timeout_s;
        snprintf(g_pc_last, sizeof(g_pc_last), "%s", url);
        st = g_pc_status;
        for (int d = 0; d < 2; d++)
            if (g_pc_dead[d][0] && !strncmp(url, g_pc_dead[d], strlen(g_pc_dead[d]))) st = -1;
        doc = st < 0 ? "" : g_pc_doc;
    } else if (!strncmp(url, "https://api.github.com/repos/", 29)) {
        g_gh_asks++;
        char repo[200]; const char *a = url + 29, *b = strstr(a, "/releases");
        snprintf(repo, sizeof(repo), "%.*s", b ? (int)(b - a) : 0, a);
        snprintf(g_gh_doc, sizeof(g_gh_doc),
                 "[{\"tag_name\": \"gh-1.0\", \"html_url\": \"https://github.com/%s/releases/tag/gh-1.0\", "
                 "\"published_at\": \"2026-10-01T00:00:00Z\", \"draft\": false, \"prerelease\": false, "
                 "\"assets\": [{\"url\": \"https://api.github.com/repos/%s/releases/assets/9\", \"name\": \"x.zip\", "
                 "\"size\": 55, \"digest\": \"\", \"browser_download_url\": \"https://github.com/%s/releases/download/gh-1.0/x.zip\"}], "
                 "\"body\": null}]", repo, repo, repo);
        doc = g_gh_doc;
        st = 200;
    }
    size_t n = strlen(doc);
    if (out && outsz) { size_t c = n < outsz ? n : outsz - 1; memcpy(out, doc, c); out[c] = 0; }
    if (got) *got = (long long)n;
    return st;
}
'''

PRELUDE3 = PRELUDE3_PC + PRELUDE3_NET

DRIVER3 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

/* one repo through the worker, as up_enqueue would hand it over */
static upstream_t ask(const char *repo) {
    pthread_mutex_lock(&g_up_lock);
    snprintf(g_up_q[0], sizeof(g_up_q[0]), "%s", repo);
    g_up_qn = 1;
    g_up_busy = 1;
    pthread_mutex_unlock(&g_up_lock);
    upstream_worker(NULL);
    upstream_t r;
    memset(&r, 0, sizeof(r));
    pthread_mutex_lock(&g_up_lock);
    upstream_t *e = up_find(repo);
    if (e) r = *e;
    pthread_mutex_unlock(&g_up_lock);
    return r;
}

int main(void) {
    long long now;
    upstream_t r;
    snprintf(g_pc_base, sizeof(g_pc_base), "http://10.0.0.5:8710");

    /* a PC's whole answer: one file by its api_url, its digest in lower case, its age kept */
    g_pc_doc = "{\"ok\": true, \"tag\": \"1.7beta7\", \"assets\": ["
               "{\"name\": \"shadowmountplus.elf\", \"size\": 2517224, \"digest\": \"sha256:"
               "EC87AD20EC87AD20EC87AD20EC87AD20EC87AD20EC87AD20EC87AD20EC87AD20\", "
               "\"url\": \"https://github.com/drakmor/ShadowMountPlus/releases/download/1.7beta7/shadowmountplus.elf\", "
               "\"api_url\": \"https://api.github.com/repos/drakmor/ShadowMountPlus/releases/assets/123\"}, "
               "{\"name\": \"SHA256SUMS.txt\", \"size\": 100, \"digest\": \"\", \"url\": \"https://github.com/x/y/z.txt\"}], "
               "\"published\": \"2026-10-20T10:00:00Z\", \"prerelease\": true, \"stable_tag\": \"1.7beta6-fix2\", "
               "\"tags_only\": false, \"lane\": \"release\", \"age_s\": 600, \"via\": \"pc\", "
               "\"older\": [{\"tag\": \"1.7beta6\", \"assets\": [{\"name\": \"old.elf\", \"size\": 1, \"digest\": \"\", \"url\": \"https://github.com/o\"}]}]}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("drakmor/ShadowMountPlus");
    now = (long long)time(NULL);
    ok(g_pc_asks == 1 && g_gh_asks == 0 && r.via_pc && !strcmp(r.tag, "1.7beta7"),
       "a PC's whole, young answer is taken - GitHub is not asked");
    ok(g_pc_timeout == 3 && strstr(g_pc_last, "/api/payloads/release?key=drakmor%2FShadowMountPlus&platform=PS5"),
       "...asked with a 3 s limit, the key percent-encoded");
    ok(r.na == 1 && !strcmp(r.a[0].name, "shadowmountplus.elf") &&
       !strcmp(r.a[0].url, "https://api.github.com/repos/drakmor/ShadowMountPlus/releases/assets/123") &&
       !strcmp(r.a[0].digest, "ec87ad20ec87ad20ec87ad20ec87ad20ec87ad20ec87ad20ec87ad20ec87ad20") &&
       r.a[0].size == 2517224, "...its file by the api_url this console can fetch, the digest in lower case, a checksum file left out");
    ok(r.prerelease && !strcmp(r.stable_tag, "1.7beta6-fix2") && !strcmp(r.published, "2026-10-20") &&
       !strcmp(r.page, "https://github.com/drakmor/ShadowMountPlus/releases/tag/1.7beta7") && !r.error[0],
       "...with its pre-release flag, stable tag, date and the project's page");
    ok(now - r.at >= 599 && now - r.at <= 603, "...and as old as the PC's own read, not new");

    /* GitHub's browser links only: nothing this console can fetch - GitHub as before */
    g_pc_doc = "{\"ok\": true, \"tag\": \"v1.5.4\", \"assets\": [{\"name\": \"psbox.zip\", \"size\": 5, \"digest\": \"\", "
               "\"url\": \"https://github.com/o/psbox/releases/download/v1.5.4/psbox.zip\"}], \"published\": \"\", "
               "\"prerelease\": false, \"stable_tag\": \"\", \"tags_only\": false, \"lane\": \"release\", \"age_s\": 10, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/psbox");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc && !strcmp(r.tag, "gh-1.0") &&
       !strcmp(r.a[0].url, "https://api.github.com/repos/o/psbox/releases/assets/9"),
       "an answer whose file is only on github.com (unreachable here) is left - GitHub is asked, as before");

    /* too old to keep: six hours less five minutes, and an hour for a tags-only one */
    g_pc_doc = "{\"ok\": true, \"tag\": \"v2\", \"assets\": [], \"tags_only\": false, \"age_s\": 21400, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/old");
    ok(g_gh_asks == 1 && !r.via_pc, "an answer that would expire on arrival is not taken");
    g_pc_doc = "{\"ok\": true, \"tag\": \"v01.19\", \"assets\": [], \"tags_only\": true, \"age_s\": 3400, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/tags-old");
    ok(g_gh_asks == 1 && !r.via_pc, "...nor a tags-only one past its hour");
    g_pc_doc = "{\"ok\": true, \"tag\": \"stable-v02.07\", \"assets\": [], \"published\": \"\", \"prerelease\": false, "
               "\"stable_tag\": \"\", \"tags_only\": true, \"lane\": \"tags\", \"age_s\": 120, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/crema");
    now = (long long)time(NULL);
    ok(g_gh_asks == 0 && r.via_pc && r.tags_only && !strcmp(r.tag, "stable-v02.07") && r.na == 0 &&
       now - r.at >= (UP_TTL_S - 3600) + 119 && now - r.at <= (UP_TTL_S - 3600) + 123,
       "a young tags-only answer is taken, kept for the rest of its hour");

    /* ok:false, an old PC's 404: GitHub */
    g_pc_doc = "{\"ok\": false, \"cached\": false}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/notcached");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc, "a PC that has not read it (ok:false): GitHub");
    g_pc_status = 404; g_pc_doc = "<html>not found</html>";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/oldpc");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc, "a 3.99.4 PC's 404: GitHub");

    /* a direct source: the page is its index, its file on a host this console reaches */
    g_pc_status = 200;
    g_pc_doc = "{\"ok\": true, \"tag\": \"2.1.6\", \"assets\": [{\"name\": \"PS5_ITEM00001_v2.1.6.pkg\", \"size\": 0, "
               "\"digest\": \"\", \"url\": \"https://pkg-zone.com/download/ps5/ITEM00001/2.1.6\"}], \"tags_only\": false, "
               "\"lane\": \"direct\", \"age_s\": 30, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("direct:https://pkg-zone.com/details/ITEM00001|/download/ps5/ITEM00001/");
    ok(r.via_pc && !strcmp(r.page, "https://pkg-zone.com/details/ITEM00001") && r.na == 1 &&
       strstr(g_pc_last, "key=direct%3Ahttps%3A%2F%2Fpkg-zone.com%2Fdetails%2FITEM00001%7C%2Fdownload%2Fps5%2FITEM00001%2F&"),
       "a direct source's answer is taken whole, its page the index - the key sent percent-encoded whole");

    /* a forced check: GitHub, not a cache */
    pthread_mutex_lock(&g_up_lock);
    { upstream_t *e = up_find("drakmor/ShadowMountPlus"); if (e) e->at = 0; }
    pthread_mutex_unlock(&g_up_lock);
    g_pc_doc = "{\"ok\": true, \"tag\": \"1.7beta7\", \"assets\": [], \"tags_only\": false, \"age_s\": 5, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("drakmor/ShadowMountPlus");
    ok(g_pc_asks == 0 && g_gh_asks == 1 && !r.via_pc, "a forced check asks GitHub, not the PC's cache");

    /* no PC at all */
    g_pc_base[0] = 0;
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/nopc");
    ok(g_pc_asks == 0 && g_gh_asks == 1, "with no PC registered: GitHub, as before");

    /* a PC that does not answer: GitHub, and that PC is not asked again for a minute */
    snprintf(g_pc_base, sizeof(g_pc_base), "http://10.0.0.6:8710");
    g_pc_status = -1;
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/off1");
    upstream_t r2 = ask("o/off2");
    ok(g_pc_asks == 1 && g_gh_asks == 2 && !r.via_pc && !r2.via_pc,
       "a PC that does not answer costs one ask, then is left alone for a minute - GitHub meanwhile");

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

FUNCS3 = ("ver_trim", "ver_cmp", "json_str_after_lim", "json_num_after", "json_obj_end",
          "host_unreachable_here", "https_get_text", "direct_version_newer", "direct_latest",
          "direct_key_split", "release_choose", "github_releases", "release_assets", "release_linked",
          "tag_number_part", "github_tags", "tags_newest", "up_find", "up_slot", "up_asset_pickable",
          "up_ask_pc", "upstream_worker")
REGIONS3 = (
    ("#define GH_BUF_BYTES", "#define GH_BUF_BYTES"),
    ("/* One file attached to a release", "#define UP_ASSETS"),
    ("/* ---------------- what projects have released", "static pthread_mutex_t g_up_lock"),
)


def program3(lines):
    parts = []
    for first, last in REGIONS3:
        t3 = region(lines, first, last)
        if t3 is None:
            return None, "region %r not found in server.c" % first
        parts.append(t3)
    for fn in FUNCS3:
        t3 = defn(lines, fn)
        if t3 is None:
            return None, "%s not found in server.c" % fn
        parts.append(t3)
    return "\n\n".join(parts), ""


# ===================== program 3b: the PC first on the PS5's own PC table (E7) =====================

# The PS5 defines both switches (check_console_net pins them in server.c); here they are stated for
# the lifted functions, which the extractor takes without the #define lines between them.
PRELUDE3B = r'''
#define PMS_HAVE_COMPANION_FIRST 1
#define PMS_COMPANION_PLATFORM "PS5"
#define PMS_HAVE_COMPANION_FAILED 1
/* this console's own address, as pc_addr_ok asks for it - a test can move it */
static const char *g_self = "10.0.0.123";
static const char *lan_ip_str(void) { return g_self; }
/* what /api/register-pc and the Devices reply read beside the table */
static char g_pc_url[128];
static volatile int g_local_title_count = 7;
#define PORT 8710
#define SHOP_VERSION "3.99.5-test"
/* what /api/sources prints beside the PCs */
#define SMP_API_PORT 10101
#define HOMEBREW_DIR "/mnt/ext1/homebrew"
'''

REGIONS3B = (
    ("#define PC_MAX 8", "static pthread_mutex_t g_pcs_lock"),
    ("#define PC_STALE_MS", "#define PEER_MERGE_BUDGET_MS"),
)
FUNCS3B = ("now_ms_local", "pc_ver_cmp", "pc_ip_order", "pc_addr_ok", "pc_self_heard", "pc_table_fresh",
           "pms_companion_first", "pms_companion_failed", "pc_register", "pc_set_version",
           "hexval", "qparam_raw", "qparam", "qparam_fit", "json_escape", "fd_local_ip",
           "pc_announce", "pc_network_json", "pc_pcs_json", "pc_companion_json", "pc_sources_json",
           "pc_fresh_count")

DRIVER3B = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

static upstream_t ask(const char *repo) {
    pthread_mutex_lock(&g_up_lock);
    snprintf(g_up_q[0], sizeof(g_up_q[0]), "%s", repo);
    g_up_qn = 1;
    g_up_busy = 1;
    pthread_mutex_unlock(&g_up_lock);
    upstream_worker(NULL);
    upstream_t r;
    memset(&r, 0, sizeof(r));
    pthread_mutex_lock(&g_up_lock);
    upstream_t *e = up_find(repo);
    if (e) r = *e;
    pthread_mutex_unlock(&g_up_lock);
    return r;
}
static int peer(const char *ip, int port) {
    for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].port == port && !strcmp(g_pcs[i].ip, ip)) return i;
    return -1;
}
static int asked_at(const char *base) { return !strncmp(g_pc_last, base, strlen(base)); }
static int kept_n(void) { int n = 0; for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) n++; return n; }
static int log_count(const char *needle) {
    int n = 0;
    pthread_mutex_lock(&g_log_lock);
    for (const char *p = g_log; (p = strstr(p, needle)) != NULL; p += strlen(needle)) n++;
    pthread_mutex_unlock(&g_log_lock);
    return n;
}
/* one reply, written for the script to parse as JSON */
static void put_doc(const char *name, char *body) {
    char p[700];
    snprintf(p, sizeof(p), "%s/doc-pcs-%s.json", ROOTDIR, name);
    FILE *f = fopen(p, "wb");
    if (f) { fputs(body ? body : "the builder answered NULL", f); fclose(f); }
    free(body);
}
static void put_docs(const char *when) {
    char n[64];
    snprintf(n, sizeof(n), "%s-network", when);   put_doc(n, pc_network_json(PC_STALE_MS));
    snprintf(n, sizeof(n), "%s-pcs", when);       put_doc(n, pc_pcs_json(PC_STALE_MS));
    snprintf(n, sizeof(n), "%s-companion", when); put_doc(n, pc_companion_json(PC_STALE_MS));
    snprintf(n, sizeof(n), "%s-sources", when);   put_doc(n, pc_sources_json(PC_STALE_MS, 1, 0, 2121));
}

int main(void) {
    upstream_t r;
    pc_register("10.0.0.70", 8710); pc_set_version("10.0.0.70", 8710, "3.99.5");
    pc_register("10.0.0.5", 8710);  pc_set_version("10.0.0.5", 8710, "3.99.5");
    g_pc_status = 200;
    g_pc_doc = "{\"ok\": true, \"tag\": \"v9\", \"assets\": [], \"tags_only\": false, \"age_s\": 10, \"older\": []}";

    g_pc_asks = g_gh_asks = 0;
    r = ask("o/both");
    ok(g_pc_asks == 1 && g_gh_asks == 0 && r.via_pc && asked_at("http://10.0.0.5:8710/"),
       "two PCs of one version: the lower address is asked first, as /api/companion orders them");

    /* the best-ranked PC stops answering */
    snprintf(g_pc_dead[0], sizeof(g_pc_dead[0]), "http://10.0.0.5:8710/");
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/a1");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc && asked_at("http://10.0.0.5:8710/"),
       "the best-ranked PC does not answer: this project is asked of GitHub");
    int a = peer("10.0.0.5", 8710), b = peer("10.0.0.70", 8710);
    ok(a >= 0 && b >= 0 && g_pcs[a].up_fail_ms > 0 && g_pcs[b].up_fail_ms == 0 && g_pcs[a].fail_ms == 0,
       "...only that PC is marked, and not in the library's own back-off - its games stay listed");
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/a2");
    ok(g_pc_asks == 1 && g_gh_asks == 0 && r.via_pc && asked_at("http://10.0.0.70:8710/"),
       "...and the next project asks the next PC in line, not GitHub");

    /* it keeps announcing itself every 8 s: that does not end its minute */
    pc_register("10.0.0.5", 8710);
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/a3");
    ok(g_pc_asks == 1 && r.via_pc && asked_at("http://10.0.0.70:8710/"),
       "a PC that announces itself again still sits out its minute");

    /* its minute is over and it answers again: asked first again */
    g_pc_dead[0][0] = 0;
    g_pcs[a].up_fail_ms -= PC_FAIL_BACKOFF_MS + 1000;
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/a4");
    ok(g_pc_asks == 1 && r.via_pc && asked_at("http://10.0.0.5:8710/"),
       "after its minute the best-ranked PC is asked first again");

    /* every PC silent: one ask each, then GitHub alone */
    snprintf(g_pc_dead[0], sizeof(g_pc_dead[0]), "http://10.0.0.5:8710/");
    snprintf(g_pc_dead[1], sizeof(g_pc_dead[1]), "http://10.0.0.70:8710/");
    g_pc_asks = g_gh_asks = 0;
    ask("o/d1"); ask("o/d2");
    r = ask("o/d3");
    ok(g_pc_asks == 2 && g_gh_asks == 3 && !r.via_pc,
       "with every PC silent: one ask each, then GitHub alone until a minute is over");

    /* back on another port: another program, asked at once */
    pc_register("10.0.0.5", 8799);
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/moved");
    ok(g_pc_asks == 1 && r.via_pc && asked_at("http://10.0.0.5:8799/"),
       "a PC that comes back on another port is a new program, and is asked at once");

    /* a url it did not hand out marks nothing */
    long long before[PC_MAX];
    for (int i = 0; i < PC_MAX; i++) before[i] = g_pcs[i].up_fail_ms;
    pms_companion_failed(NULL); pms_companion_failed(""); pms_companion_failed("http://");
    pms_companion_failed("http://10.0.0.5"); pms_companion_failed("http://:8799");
    pms_companion_failed("http://10.0.0.9:8799"); pms_companion_failed("https://10.0.0.5:8799");
    pms_companion_failed("http://10.0.0.5:0");
    pms_companion_failed("http://10.0.0.5:8710");   /* its address, but the port it has left */
    int same = 1;
    for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].up_fail_ms != before[i]) same = 0;
    ok(same, "a url that names no registered PC marks nothing");

    /* a full table: the least recently seen slot goes to a PC learned without a version */
    g_pc_dead[0][0] = g_pc_dead[1][0] = 0;
    char ipb[24];
    for (int i = 1; i <= 6; i++) {
        snprintf(ipb, sizeof(ipb), "10.0.1.%d", i);
        pc_register(ipb, 8710); pc_set_version(ipb, 8710, "3.99.5");
    }
    b = peer("10.0.0.70", 8710);
    pc_set_version("10.0.0.70", 8710, "9.9.9");
    snprintf(g_pcs[b].name, sizeof(g_pcs[b].name), "OLD-PC");
    g_pcs[b].last_ms -= 100000;                     /* the least recently seen */
    pc_register("10.0.2.1", 8710);                  /* from a federation document: no version */
    int nw = peer("10.0.2.1", 8710);
    ok(nw == b && !g_pcs[nw].ver[0] && !g_pcs[nw].name[0] && !g_pcs[nw].up_fail_ms && !g_pcs[nw].fail_ms,
       "a slot handed to another machine keeps nothing of the old PC's - no version, no name, no back-off");
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/full");
    ok(g_pc_asks == 1 && r.via_pc && asked_at("http://10.0.0.5:8799/"),
       "...so a newcomer with no version is not ranked by the old PC's - the newest build at the lowest address is asked");

    /* WHAT IS KEPT AS A PC (3.99.5): another machine only, at four dotted numbers, on a port that is
       not one of either console's own stack. /api/register-pc is a GET anything on the network can
       send, and what it leaves here is dialled - by the release question (E7), the library merge and
       every window's adoption. The PS4's 24 refused announcements (test_ps4_send_guards), then the
       PS5's own stack and this console on another port of its own. */
    {
        static const struct { const char *ip; int port; } REFUSED[] = {
            { "127.0.0.1", 8710 }, { "127.9.9.9", 8710 }, { "10.0.0.123", 8710 },
            { "10.0.0.50", 9090 }, { "10.0.0.50", 2121 }, { "10.0.0.50", 1337 },
            { "10.0.0.50", 0 }, { "10.0.0.50", -1 }, { "10.0.0.50", 65536 },
            { "", 8710 }, { "0.0.0.0", 8710 }, { "255.255.255.255", 8710 }, { "10.0.0", 8710 },
            { "10.0.0.256", 8710 }, { "10.0.0.5.6", 8710 }, { "010.0.0.5", 8710 },
            { "10.0.0.5 ", 8710 }, { " 10.0.0.5", 8710 }, { "10.0.0.5\"", 8710 },
            { "pc.local", 8710 }, { "::1", 8710 }, { "1e1.0.0.5", 8710 }, { "10..0.5", 8710 },
            { "1000.0.0.5", 8710 },
            { "10.0.0.50", 9020 }, { "10.0.0.50", 9021 }, { "10.0.0.50", 3232 }, { "10.0.0.50", 8084 },
            { "10.0.0.50", 9028 }, { "10.0.0.50", 9045 }, { "10.0.0.50", 9081 }, { "10.0.0.50", 10101 },
            { "10.0.0.50", 12800 }, { "10.0.0.123", 8799 },
            { "10.0.0.50", 8095 }, { "10.0.0.50", 8770 }, { "10.0.0.50", 53 },
        };
        char url[96];
        int n_ref = (int)(sizeof(REFUSED) / sizeof(REFUSED[0])), took = 0;
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 0; i < n_ref; i++) took += pc_register(REFUSED[i].ip, REFUSED[i].port);
        took += pc_register(NULL, 8710);
        ok(n_ref == 37 && took == 0 && kept_n() == 0,
           "an announcement that names this console, a loopback address, a port of either console's own stack "
           "(9021 and 9090 above all) or anything but four dotted numbers is not kept");
        ok(!pms_companion_first(url, sizeof(url)) && !url[0], "...so none of them is ever asked a release question");

        /* THROUGH THE ROUTE, as anything on the network can send it: its whole decoded address */
        static const char *const ANN[] = {
            "/api/register-pc?ip=127.0.0.1&port=8710&ver=9.9.9",
            "/api/register-pc?ip=10.0.0.123&port=8710&ver=9.9.9",
            "/api/register-pc?ip=10.0.0.50&port=9021&ver=9.9.9",
            "/api/register-pc?ip=10.0.0.50&port=9045",
            "/api/register-pc?ip=10.0.0.5%22&port=8710",
            "/api/register-pc?ip=10.0.0.5abc&port=8710",
            "/api/register-pc?ip=10.0.0.5%00&port=8710",
            "/api/register-pc?ip=10.0.0.5+&port=8710",
            "/api/register-pc?ip=10.0.0.5&port=",
            "/api/register-pc?ip=10.0.0.5",
            "/api/register-pc?port=8710",
            "/api/register-pc?xip=10.0.0.5&port=8710",
            "/api/register-pc?ip=10.0.0.5555555555555555555555&port=8710",
            /* THE PORT IS ONE TO FIVE DIGITS, the whole value: atoi read the first three as 8710 and
               the next as 7710 (2^32 + 7710) */
            "/api/register-pc?ip=10.0.0.5&port=8710abc",
            "/api/register-pc?ip=10.0.0.5&port=+8710",
            "/api/register-pc?ip=10.0.0.5&port=8710%00",
            "/api/register-pc?ip=10.0.0.5&port=4294975006",
            "/api/register-pc?ip=10.0.0.5&port=%2B8710",
            "/api/register-pc?ip=10.0.0.5&port=-8710",
            "/api/register-pc?ip=10.0.0.5&port=%208710",
            "/api/register-pc?ip=10.0.0.5&port=087100",
            "/api/register-pc?ip=10.0.0.50&port=8095",
            "/api/register-pc?ip=10.0.0.50&port=8770",
        };
        int n_ann = (int)(sizeof(ANN) / sizeof(ANN[0])), ann = 0;
        pthread_mutex_lock(&g_log_lock); g_log[0] = 0; pthread_mutex_unlock(&g_log_lock);
        for (int i = 0; i < n_ann; i++) ann += pc_announce(ANN[i], "10.0.0.123");
        ok(ann == 0 && kept_n() == 0 && !g_pc_url[0] && n_ann == 23,
           "...nor through /api/register-pc, whose whole decoded address and whole port must pass - "
           "\"10.0.0.5abc\" and \"10.0.0.5%22\" were kept as 10.0.0.5, port=8710abc as 8710");
        ok(log_count("pcs: an announcement of 127.0.0.1:8710 was not kept") == 1 && log_count("was not kept") == 1,
           "...and the log says so, at most once a minute");
        put_docs("refused");

        /* kept: another machine on a port of its own, with the version it states */
        int a1 = pc_announce("/api/register-pc?ip=10.0.0.50&port=8710&ver=3.99.5", "10.0.0.123");
        int k1 = peer("10.0.0.50", 8710);
        ok(a1 == 1 && k1 >= 0 && !strcmp(g_pcs[k1].ver, "3.99.5") && !strcmp(g_pc_url, "http://10.0.0.50:8710"),
           "a PC at four dotted numbers on a port of its own is kept through the route, with its version");
        ok(pc_register("192.168.1.200", 65535) == 1 && kept_n() == 2, "...and through pc_register, on its highest port");
        ok(pc_announce("/api/register-pc?ip=10.0.0.51&port=08710", "10.0.0.123") == 1 && peer("10.0.0.51", 8710) >= 0,
           "...and a port of five digits with a leading zero is still that port");
        { int z = peer("10.0.0.51", 8710); if (z >= 0) memset(&g_pcs[z], 0, sizeof(g_pcs[z])); }
        ok(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.50:8710"), "...and asked");

        /* THIS CONSOLE'S ADDRESS MOVES ONTO AN ENTRY that was another machine's when it was made */
        g_self = "10.0.0.50";
        ok(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://192.168.1.200:65535"),
           "an entry that now names this console is never asked - the next PC is");
        put_docs("moved");
        g_self = "10.0.0.123";

        /* THIS CONSOLE'S ADDRESS AS A PC REACHES IT, with lan_ip_str on its 127.0.0.1 fallback (a
           network with no gateway): the address an announcement arrived on is this console's own */
        memset(g_pcs, 0, sizeof(g_pcs));
        pthread_mutex_lock(&g_self_lock); g_self_heard[0] = 0; pthread_mutex_unlock(&g_self_lock);
        g_self = "127.0.0.1";
        ok(pc_register("10.0.0.7", 8710) == 1,
           "with lan_ip_str on its fallback and nothing heard yet, 10.0.0.7 is another machine's");
        int h1 = pc_announce("/api/register-pc?ip=10.0.0.123&port=8710&ver=9.9.9", "10.0.0.123");
        int h2 = pc_register("10.0.0.123", 8799);            /* as a federation document would name it */
        ok(!h1 && !h2 && peer("10.0.0.123", 8710) < 0 && peer("10.0.0.123", 8799) < 0,
           "an announcement of the address it arrived on is not kept, through the route or from a federation "
           "document, while lan_ip_str says 127.0.0.1");
        ok(pc_announce("/api/register-pc?ip=10.0.0.50&port=8710", "10.0.0.123") == 1,
           "...while another machine arriving on that address is");
        ok(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.7:8710"),
           "...and 10.0.0.7, the lower address, is asked first");
        /* a new lease: this console is 10.0.0.7 now, and the next announcement arrives there */
        ok(pc_announce("/api/register-pc?ip=10.0.0.50&port=8710", "10.0.0.7") == 1 &&
           pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.50:8710"),
           "an entry the address this console is now reached on moved onto is never asked - the next PC is");
        put_docs("heard");
        pc_self_heard("");
        ok(pc_register("10.0.0.7", 8711) == 0, "...and an arrival that names no address leaves the heard one as it was");
        /* THE LOCAL END OF A REAL CONNECTION: loopback names no address, nor a socket that is not one */
        {
            char here[24] = "x";
            int ls = socket(AF_INET, SOCK_STREAM, 0), cs = socket(AF_INET, SOCK_STREAM, 0), as = -1;
            struct sockaddr_in sa;
            socklen_t sl = sizeof(sa);
            memset(&sa, 0, sizeof(sa));
            sa.sin_family = AF_INET;
            sa.sin_addr.s_addr = htonl(0x7F000001);
            if (ls >= 0 && cs >= 0 && bind(ls, (struct sockaddr *)&sa, sizeof(sa)) == 0 && listen(ls, 1) == 0 &&
                getsockname(ls, (struct sockaddr *)&sa, &sl) == 0 &&
                connect(cs, (struct sockaddr *)&sa, sizeof(sa)) == 0)
                as = accept(ls, NULL, NULL);
            fd_local_ip(as, here, sizeof(here));
            int loop_empty = (as >= 0 && here[0] == 0);
            snprintf(here, sizeof(here), "x");
            fd_local_ip(-1, here, sizeof(here));
            ok(loop_empty && here[0] == 0,
               "fd_local_ip: a connection on loopback, and a socket that is not one, name no address");
            if (as >= 0) close(as);
            if (cs >= 0) close(cs);
            if (ls >= 0) close(ls);
        }
        pthread_mutex_lock(&g_self_lock); g_self_heard[0] = 0; pthread_mutex_unlock(&g_self_lock);
        g_self = "10.0.0.123";

        /* EVERY FRESH PC, WHOLE, AT THE LONGEST A ROW CAN BE: eight PCs at 15-character addresses on
           five-digit ports, 63-byte names of quotes and backslashes (126 bytes escaped), a version of
           15 quotes (30 escaped) and the widest count there is; one gone quiet. A reply sized for
           less than its PC_MAX rows leaves some of them out here. */
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 1; i <= PC_MAX; i++) {
            char ipb[24];
            snprintf(ipb, sizeof(ipb), "192.168.100.%d", 100 + i);
            pc_register(ipb, 65535);
            int k = peer(ipb, 65535);
            if (k < 0) continue;
            for (int c = 0; c < 63; c++) g_pcs[k].name[c] = (c & 1) ? '\\' : '"';
            g_pcs[k].name[63] = 0;
            memset(g_pcs[k].ver, '"', 15);
            g_pcs[k].ver[15] = 0;
            g_pcs[k].count = -2147483647 - 1;
        }
        { int q = peer("192.168.100.108", 65535); if (q >= 0) g_pcs[q].last_ms -= 11 * 60 * 1000LL; }
        ok(kept_n() == PC_MAX, "eight PCs at the longest a row can be fill the table");
        put_docs("full");

        /* EVERY FRESH PC, WHOLE: eight of them with long quoted names, one gone quiet */
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 1; i <= PC_MAX; i++) {
            char ipb[24];
            snprintf(ipb, sizeof(ipb), "10.0.3.%d", i);
            pc_register(ipb, 8710);
            pc_set_version(ipb, 8710, "3.99.5");
            int k = peer(ipb, 8710);
            if (k < 0) continue;
            snprintf(g_pcs[k].name, sizeof(g_pcs[k].name), "PC-%d \"q\" \\ %s", i,
                     "a name long enough to fill a whole row of the old reply");
            g_pcs[k].count = 100 + i;
        }
        { int q = peer("10.0.3.8", 8710); if (q >= 0) g_pcs[q].last_ms -= 11 * 60 * 1000LL; }
        ok(kept_n() == PC_MAX, "eight PCs fill the table");
        put_docs("named");
    }

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def check_docs3b(root):
    """The PC replies program 3b wrote, parsed as JSON: nothing refused is offered to a window, nor an
    entry this console's address moved onto - the one lan_ip_str names or the one an announcement
    arrived on - and every fresh PC of a full table is listed whole, at the longest a row can be."""
    bad = []
    docs = {}
    for when in ("refused", "moved", "heard", "full", "named"):
        for what in ("network", "pcs", "companion", "sources"):
            p = os.path.join(root, "doc-pcs-%s-%s.json" % (when, what))
            if not os.path.exists(p):
                bad.append("program 3b did not write %s-%s" % (when, what))
                continue
            try:
                docs[when, what] = json.loads(io.open(p, encoding="utf-8").read())
            except Exception as e:                                  # noqa: BLE001 - said, not swallowed
                bad.append("the %s-%s reply is not valid JSON: %s" % (when, what, e))

    def want(cond, what):
        if not cond:
            bad.append(what)
    net_keys = ["this_pc", "peers", "console", "scanning"]
    peer_keys = ["id", "name", "lan_ip", "url", "online", "count", "counts"]
    src_keys = ["sources", "best", "local_paths", "helpers", "on_console"]
    src_row_keys = ["name", "ok", "kind", "titles"]
    src_local = {"name": "this PS5", "ok": True, "latency_ms": 0, "kind": "local"}
    src_helpers = {"shadowmount": True, "shadowmount_port": 10101, "install_host": False,
                   "install_host_port": 12800, "ftp": True, "ftp_port": 2121}

    def src_peers(d):
        """The PC rows of an /api/sources reply - None when the reply's shape is not the old one."""
        s = d.get("sources") or []
        if (list(d) != src_keys or not s or s[0] != src_local or d.get("best") != "on-console" or
                d.get("local_paths") != ["/mnt/ext1/homebrew", "/mnt/usb0..usb7"] or
                d.get("helpers") != src_helpers or list(d.get("helpers") or {}) != list(src_helpers) or
                d.get("on_console") is not True):
            return None
        rows = s[1:]
        if not all(list(x) == src_row_keys and x.get("ok") is True and x.get("kind") == "peer" for x in rows):
            return None
        return rows

    def names_of(d, when):
        """Which PCs one reply set lists: (network ids, pcs ips, companion urls, sources names)."""
        n = docs.get((when, "network")) or {}
        p = docs.get((when, "pcs")) or {}
        c = docs.get((when, "companion")) or {}
        s = docs.get((when, "sources"))
        sp = src_peers(s) if s is not None else None
        return ([x.get("id") for x in n.get("peers", [])], [x.get("ip") for x in p.get("pcs", [])],
                c.get("urls"), None if sp is None else [x.get("name") for x in sp])

    d = docs.get(("refused", "network"))
    if d is not None:
        want(list(d) == net_keys and d["peers"] == [] and d["this_pc"].get("lan_ip") == "10.0.0.123" and
             d["console"] is None and d["scanning"] is False,
             "/api/network after only refused announcements: no peer, the same keys in the same order (%r)" % (d,))
    d = docs.get(("refused", "pcs"))
    if d is not None:
        want(d == {"pcs": []}, "/api/pcs after only refused announcements lists none (%r)" % (d,))
    d = docs.get(("refused", "companion"))
    if d is not None:
        want(d == {"urls": [], "url": None, "pcs": []},
             "/api/companion after only refused announcements offers none (%r)" % (d,))
    d = docs.get(("refused", "sources"))
    if d is not None:
        want(src_peers(d) == [],
             "/api/sources after only refused announcements: this console alone, the same keys in the same "
             "order (%r)" % (d,))
    d = docs.get(("moved", "network"))
    if d is not None:
        want([x.get("id") for x in d.get("peers", [])] == ["192.168.1.200"],
             "/api/network leaves out an entry that now names this console (%r)" % (d.get("peers"),))
    d = docs.get(("moved", "pcs"))
    if d is not None:
        want([x.get("ip") for x in d.get("pcs", [])] == ["192.168.1.200"],
             "/api/pcs leaves it out too (%r)" % (d,))
    d = docs.get(("moved", "companion"))
    if d is not None:
        want(d.get("urls") == ["http://192.168.1.200:65535"] and d.get("url") == "http://192.168.1.200:65535",
             "/api/companion never offers it (%r)" % (d,))
    d = docs.get(("moved", "sources"))
    if d is not None:
        sp = src_peers(d)
        want(sp is not None and [x.get("name") for x in sp] == ["192.168.1.200"],
             "/api/sources does not list it as a source with a green light (%r)" % (d,))
    got = names_of(docs, "heard") if all(("heard", w) in docs for w in ("network", "pcs", "companion", "sources")) else None
    if got is not None:
        want(got == (["10.0.0.50"], ["10.0.0.50"], ["http://10.0.0.50:8710"], ["10.0.0.50"]),
             "with lan_ip_str on 127.0.0.1, no reply lists the entry this console is now reached on - "
             "/api/network, /api/pcs, /api/companion, /api/sources (%r)" % (got,))

    # the longest rows there are
    fresh = ["192.168.100.%d" % (100 + i) for i in range(1, 8)]
    wname = "".join("\\" if c & 1 else '"' for c in range(63))
    wver = '"' * 15
    wcount = -2147483648
    d = docs.get(("full", "network"))
    if d is not None:
        peers = d.get("peers", [])
        want([x.get("id") for x in peers] == fresh and [x.get("name") for x in peers] == [wname] * 7 and
             all(list(x) == peer_keys and x.get("online") is True and x.get("url") == "http://%s:65535" % x.get("id")
                 and x.get("count") == wcount and x.get("counts") == {"total": wcount} for x in peers),
             "/api/network lists every fresh PC whole at the longest a row can be, the one gone quiet left "
             "out (%r)" % ([x.get("id") for x in peers],))
    d = docs.get(("full", "pcs"))
    if d is not None:
        pcs = d.get("pcs", [])
        want([x.get("ip") for x in pcs] == fresh and [x.get("name") for x in pcs] == [wname] * 7 and
             all(x.get("version") == wver and x.get("port") == 65535 for x in pcs),
             "/api/pcs lists every fresh PC whole at the longest a row can be (%r)" % ([x.get("ip") for x in pcs],))
    d = docs.get(("full", "companion"))
    if d is not None:
        want(d.get("urls") == ["http://%s:65535" % ip for ip in fresh] and d.get("url") == "http://192.168.100.101:65535"
             and [x.get("name") for x in d.get("pcs", [])] == [wname] * 7 and
             [x.get("ver") for x in d.get("pcs", [])] == [wver] * 7 and
             [x.get("url") for x in d.get("pcs", [])] == ["http://%s:65535" % ip for ip in fresh],
             "/api/companion offers every fresh PC whole at the longest a row can be, the lowest address "
             "first (%r)" % (d.get("urls"),))
    d = docs.get(("full", "sources"))
    if d is not None:
        sp = src_peers(d)
        want(sp is not None and [x.get("name") for x in sp] == [wname] * 7 and
             all(x.get("titles") == wcount for x in sp),
             "/api/sources lists every fresh PC whole at the longest a row can be - 420 bytes of rows "
             "listed three (%r)" % (None if sp is None else len(sp),))

    # the named table
    fresh = ["10.0.3.%d" % i for i in range(1, 8)]
    names = [("PC-%d \"q\" \\ %s" % (i, "a name long enough to fill a whole row of the old reply"))[:63]
             for i in range(1, 8)]
    d = docs.get(("named", "network"))
    if d is not None:
        peers = d.get("peers", [])
        want([x.get("id") for x in peers] == fresh and [x.get("name") for x in peers] == names and
             all(list(x) == peer_keys and x.get("online") is True and x.get("url") == "http://%s:8710" % x.get("id")
                 for x in peers) and [x.get("count") for x in peers] == [100 + i for i in range(1, 8)],
             "/api/network lists every fresh PC of a full table whole, names escaped, the one gone quiet "
             "left out - a fixed 1200 bytes left out all past the fifth (%r)" % ([x.get("id") for x in peers],))
    d = docs.get(("named", "pcs"))
    if d is not None:
        want([x.get("ip") for x in d.get("pcs", [])] == fresh and [x.get("name") for x in d.get("pcs", [])] == names
             and all(x.get("version") == "3.99.5" and x.get("port") == 8710 for x in d.get("pcs", [])),
             "/api/pcs lists every fresh PC whole (%r)" % ([x.get("ip") for x in d.get("pcs", [])],))
    d = docs.get(("named", "companion"))
    if d is not None:
        want(d.get("urls") == ["http://%s:8710" % ip for ip in fresh] and d.get("url") == "http://10.0.3.1:8710" and
             [x.get("name") for x in d.get("pcs", [])] == names,
             "/api/companion offers every fresh PC, the lowest address first (%r)" % (d.get("urls"),))
    d = docs.get(("named", "sources"))
    if d is not None:
        sp = src_peers(d)
        want(sp is not None and [x.get("name") for x in sp] == names and
             [x.get("titles") for x in sp] == [100 + i for i in range(1, 8)],
             "/api/sources lists every fresh PC of a full table as a source (%r)" % (None if sp is None else len(sp),))
    return bad


def program3b(lines):
    """FUNCS3's first two (ver_trim, ver_cmp) first, because pc_ver_cmp calls ver_cmp; then the PS5's
    PC table and its helpers; then the rest of FUNCS3, whose up_ask_pc calls them."""
    parts = []
    for first, last in REGIONS3 + REGIONS3B:
        t3 = region(lines, first, last)
        if t3 is None:
            return None, "region %r not found in server.c" % first
        parts.append(t3)
    for fn in FUNCS3[:2] + FUNCS3B + FUNCS3[2:]:
        t3 = defn(lines, fn)
        if t3 is None:
            return None, "%s not found in server.c" % fn
        parts.append(t3)
    return "\n\n".join(parts), ""


# ============================ program 4: fetch's pm= under the real tables ============================

# PMS_PLDMGR_VERSIONS_H points program 4 at an edited copy of the generated header - for perturbation
# runs only.
VERSIONS_H = (os.environ.get("PMS_PLDMGR_VERSIONS_H") or
              os.path.join(ROOT, "ps5-app", "onconsole", "payload_versions.h"))
CATALOG = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
FUNCS4 = ("path_ext_is", "pm_stem", "pl_run_stem", "pl_fetch_pm_pick")

DRIVER4 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

int main(void) {
    char pk[300], nm[300], ps[160], st[160];
    int bad = 0;
    /* a helper row (C5): name=<the extra's slot stem>.elf and pm=<its asset> - the copy has to land
       in that slot whatever the asset is called (F2 `stem`) */
    for (int i = 0; i < NHELP; i++) {
        if (HELP[i].stem[0]) snprintf(st, sizeof(st), "%s", HELP[i].stem);
        else pm_stem(HELP[i].asset, st, sizeof(st));
        snprintf(nm, sizeof(nm), "%s.elf", st);
        pl_fetch_pm_pick(HELP[i].asset, nm, pk, sizeof(pk));
        pm_stem(pk, ps, sizeof(ps));
        if (strcmp(ps, st)) { bad++; printf("  %s (pm=%s) would land in slot \"%s\"\n", nm, HELP[i].asset, ps); }
    }
    ok(NHELP >= 2 && !bad,
       "under the generated PAYLOAD_POLICY a catalogue helper lands in its own slot - XPSemu's helper.elf in xpsemu-helper, never a \"helper\" one");
    /* a payload: name=<its stem>.elf (the page's landas) and pm=<the catalogue's file> */
    bad = 0;
    for (int i = 0; i < NFILE; i++) {
        pm_stem(FILES[i], st, sizeof(st));
        snprintf(nm, sizeof(nm), "%s.elf", st);
        pl_fetch_pm_pick(FILES[i], nm, pk, sizeof(pk));
        if (strcmp(pk, FILES[i])) { bad++; printf("  %s, named %s, became %s\n", FILES[i], nm, pk); }
    }
    ok(NFILE >= 8 && !bad,
       "...and every PS5 payload's catalogue file stays its pm= when the page names it by its stem - its entry is replaced, never joined");
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def program4(lines):
    try:
        cat = json.loads(io.open(CATALOG, encoding="utf-8").read())
    except Exception as e:
        return None, "the catalogue could not be read: %s" % e
    helpers, files = [], []
    for it in cat.get("items") or []:
        if str(it.get("platform") or "") != "PS5":
            continue
        f = str(it.get("file") or "")
        if it.get("kind") == "payload" and f.lower().endswith(".elf"):
            files.append(f)
        for e in it.get("extras") or []:
            if not isinstance(e, dict) or str(e.get("ext") or "").lower() != ".elf":
                continue
            a = str(e.get("asset") or "")
            if not a:
                continue
            helpers.append((a if a.lower().endswith(".elf") else a + ".elf", str(e.get("stem") or "")))
    if not os.path.exists(VERSIONS_H):
        return None, "the generated header is not there: %s" % VERSIONS_H
    parts = ['#include "%s"' % wsl_path(VERSIONS_H)]
    for fn in FUNCS4:
        t4 = defn(lines, fn)
        if t4 is None:
            return None, "%s not found in server.c" % fn
        parts.append(t4)
    parts.append("static const struct { const char *asset, *stem; } HELP[] = {\n%s\n};\n"
                 "#define NHELP ((int)(sizeof(HELP)/sizeof(HELP[0])))"
                 % ",\n".join("  { %s, %s }" % (json.dumps(a), json.dumps(s)) for a, s in helpers))
    parts.append("static const char *FILES[] = {\n%s\n};\n#define NFILE ((int)(sizeof(FILES)/sizeof(FILES[0])))"
                 % ",\n".join("  %s" % json.dumps(f) for f in files))
    return "\n\n".join(parts), ""


# ======================== program 5: the HTTPS lane's words (3.99.5, item 2) ========================

# PMS_PLDMGR_GITHUB_LANE points program 5's PS4 half at an edited copy - for perturbation runs only.
GITHUB_LANE = (os.environ.get("PMS_PLDMGR_GITHUB_LANE") or
               os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h"))

# An SDK of stubs, defined after the lane's own declarations of it: every call answers, except the
# step a case tells to fail, which answers F_code.
STUBS5 = r'''
enum { S_NONE = 0, S_NETPOOL, S_SSLINIT, S_HTTPINIT, S_TEMPLATE, S_CONNECT, S_REQUEST, S_SEND, S_STATUS, S_READ };
static int F_fail_step;
static unsigned F_code;
static long F_read_ok = -1;              /* bytes a read gives before it fails; -1: it fails at once */
static int F_status;                     /* the status the far end answers; 0 is 200 */
static unsigned long long F_clen_extra;  /* bytes the far end promises past the body it sends */
static size_t F_off;
#define F_BODY "{\"tag_name\": \"v1\", \"note\": \"a body from the stubbed SDK\"}"
#define F_RET(step, good) (F_fail_step == (step) ? (int)F_code : (good))
int sceNetPoolCreate(const char *name, int size, int flags) { (void)name; (void)size; (void)flags; return F_RET(S_NETPOOL, 3000); }
int sceNetPoolDestroy(int memid) { (void)memid; return 0; }
int sceSslInit(unsigned long poolSize) { (void)poolSize; return F_RET(S_SSLINIT, 1); }
int sceSslTerm(int sslCtxId) { (void)sslCtxId; return 0; }
int sceHttpInit(int netMemId, int sslCtxId, unsigned long poolSize) { (void)netMemId; (void)sslCtxId; (void)poolSize; return F_RET(S_HTTPINIT, 257); }
int sceHttpTerm(int httpCtxId) { (void)httpCtxId; return 0; }
int sceHttpCreateTemplate(int httpCtxId, const char *userAgent, int httpVer, int autoProxyConf) {
    (void)httpCtxId; (void)userAgent; (void)httpVer; (void)autoProxyConf; return F_RET(S_TEMPLATE, 9000); }
int sceHttpDeleteTemplate(int tmplId) { (void)tmplId; return 0; }
int sceHttpCreateConnectionWithURL(int tmplId, const char *url, int enableKeepalive) {
    (void)tmplId; (void)url; (void)enableKeepalive; return F_RET(S_CONNECT, 11); }
int sceHttpDeleteConnection(int connId) { (void)connId; return 0; }
int sceHttpCreateRequestWithURL(int connId, int method, const char *url, unsigned long long len) {
    (void)connId; (void)method; (void)url; (void)len; return F_RET(S_REQUEST, 12); }
int sceHttpDeleteRequest(int reqId) { (void)reqId; return 0; }
int sceHttpSendRequest(int reqId, const void *postData, unsigned long size) {
    (void)reqId; (void)postData; (void)size; F_off = 0; return F_RET(S_SEND, 0); }
int sceHttpGetStatusCode(int reqId, int *statusCode) {
    (void)reqId; if (F_fail_step == S_STATUS) return (int)F_code; *statusCode = F_status ? F_status : 200; return 0; }
int sceHttpReadData(int reqId, void *data, unsigned long size) {
    (void)reqId;
    size_t n = strlen(F_BODY), left;
    if (F_fail_step == S_READ && (F_read_ok < 0 || F_off >= (size_t)F_read_ok)) return (int)F_code;
    left = n - F_off;
    if (F_fail_step == S_READ && F_off + left > (size_t)F_read_ok) left = (size_t)F_read_ok - F_off;
    if (left > size) left = size;
    memcpy(data, F_BODY + F_off, left);
    F_off += left;
    return (int)left;
}
int sceHttpSetAutoRedirect(int id, int enable) { (void)id; (void)enable; return 0; }
int sceHttpSetConnectTimeOut(int id, unsigned int usec) { (void)id; (void)usec; return 0; }
int sceHttpSetRecvTimeOut(int id, unsigned int usec) { (void)id; (void)usec; return 0; }
int sceHttpsDisableOption(int tmplId, unsigned int flags) { (void)tmplId; (void)flags; return (int)0x8043506b; }
int sceHttpsLoadCert(int httpCtxId, int caCertNum, const void *caList, const void *cert, const void *privKey) {
    (void)httpCtxId; (void)caCertNum; (void)caList; (void)cert; (void)privKey; return 0; }
int sceHttpsSetMinSslVersion(int id, int version) { (void)id; (void)version; return 0; }
int sceHttpsSetSslVersion(int id, int version) { (void)id; (void)version; return 0; }
int sceHttpsSetSslCallback(int id, void *cbfunc, void *userArg) { (void)id; (void)cbfunc; (void)userArg; return 0; }
int sceHttpAddRequestHeader(int reqId, const char *name, const char *value, unsigned int mode) {
    (void)reqId; (void)name; (void)value; (void)mode; return 0; }
int sceHttpGetResponseContentLength(int reqId, int *result, unsigned long long *contentLength) {
    (void)reqId; *result = 0; *contentLength = strlen(F_BODY) + F_clen_extra; return 0; }
int sceHttpSetSendTimeOut(int id, unsigned int usec) { (void)id; (void)usec; return 0; }
int sceHttpSetResponseHeaderMaxSize(int id, unsigned int size) { (void)id; (void)size; return 0; }
/* what the host does with a download's progress: kept here */
static long long F_done, F_total;
static void pms_dl_progress(long long done, long long total) { F_done = done; if (total >= 0) F_total = total; }
static int pms_dl_cancelled(void) { return 0; }
static long long pms_dl_expected(void) { return F_total; }
static void mkparents(const char *path) { (void)path; }
'''

DRIVER5 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }
static const struct { const char *what; int step; } STEPS[] = {
    { "netpool", S_NETPOOL }, { "sslinit", S_SSLINIT }, { "httpinit", S_HTTPINIT },
    { "template", S_TEMPLATE }, { "connect", S_CONNECT }, { "request", S_REQUEST },
    { "send", S_SEND }, { "status", S_STATUS }, { "read", S_READ },
};
#define NSTEPS ((int)(sizeof(STEPS) / sizeof(STEPS[0])))
/* a new load of the app: no stack kept, an empty log, nothing told to fail */
static void fresh(void) {
    g_ks_net = g_ks_ssl = g_ks_http = g_ks_loaded = -1;
    g_ks_made = 0; g_ks_adopted = 0;
    remove(PMS_TLS_NOTE);
    pthread_mutex_lock(&g_log_lock); g_log[0] = 0; pthread_mutex_unlock(&g_log_lock);
    F_fail_step = 0; F_code = 0; F_read_ok = -1; F_total = 0; F_done = 0; F_status = 0; F_clen_extra = 0;
}
static int logged(const char *a, const char *b) {
    pthread_mutex_lock(&g_log_lock);
    int r = strstr(g_log, a) != NULL && (!b || strstr(g_log, b) != NULL);
    pthread_mutex_unlock(&g_log_lock);
    return r;
}
static int has_code(const char *s) {
    for (; *s; s++)
        if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X') &&
            ((s[2] >= '0' && s[2] <= '9') || (s[2] >= 'a' && s[2] <= 'f') || (s[2] >= 'A' && s[2] <= 'F'))) return 1;
    return 0;
}
static int plain_already(const char *s) {   /* pms_plain_words has nothing left to take out */
    char p[260];
    pms_plain_words(s, p, sizeof(p));
    return !strcmp(p, s);
}
static void said(const char *lane, const char *what, const char *err) { printf("SAID\t%s\t%s\t%s\n", lane, what, err); }
static long fsize5(const char *p) { struct stat st; return stat(p, &st) ? -1 : (long)st.st_size; }

int main(void) {
    char out[256], err[200], line[300], dest[700];
    long long got = 0;
    int st, rc;
    const char *URL = "https://api.example.test/repos/o/r/releases";

    /* THE STUBS ANSWER: a GET reads its body and a download writes its file, so a failure below is
       the step that was told to fail and nothing else */
    fresh();
    st = https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
    ok(st == 200 && !strcmp(out, F_BODY) && !err[0], "the stubbed SDK answers: a GET reads its body");
    snprintf(dest, sizeof(dest), "%s/dl.part", ROOTDIR);
    remove(dest);
    fresh();
    rc = https_download(URL, dest, err, sizeof(err));
    ok(rc == 0 && fsize5(dest) == (long)strlen(F_BODY) && !err[0], "...and a download writes its file");

    /* EACH STEP SAYS ITS OWN SENTENCE, with no code in it; the step, the code and the address are in
       the log - the check's lane, then the download's */
    for (int lane = 0; lane < 2; lane++) {
        for (int i = 0; i < NSTEPS; i++) {
            fresh();
            F_fail_step = STEPS[i].step;
            F_code = 0x80431234u;
            if (lane && STEPS[i].step == S_READ) F_read_ok = 12;
            remove(dest);
            if (!lane) st = https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
            else       rc = https_download(URL, dest, err, sizeof(err));
            const char *want = (lane && STEPS[i].step == S_READ) ? "the connection dropped at 12 bytes - try again"
                                                                 : https_fail_words(STEPS[i].what);
            char lg[160];
            if (lane && STEPS[i].step == S_READ)
                snprintf(lg, sizeof(lg), "https(download): read answered 0x80431234 at 12 bytes");
            else
                snprintf(lg, sizeof(lg), "https(%s): %s answered 0x80431234", lane ? "download" : "get", STEPS[i].what);
            snprintf(line, sizeof(line), "%s, a failed %s: says %s, the code and the address in the log",
                     lane ? "download" : "check", STEPS[i].what, want);
            ok(!strcmp(err, want) && !has_code(err) && logged(lg, "api.example.test") &&
               (lane ? rc == -1 : (STEPS[i].step == S_READ ? 1 : st < 0)), line);
            said(lane ? "download" : "get", STEPS[i].what, err);
        }
    }
    {
        int distinct = 1;
        for (int i = 0; i < NSTEPS; i++)
            for (int j = i + 1; j < NSTEPS; j++)
                if (!strcmp(https_fail_words(STEPS[i].what), https_fail_words(STEPS[j].what))) distinct = 0;
        ok(distinct, "every step has a sentence of its own");
    }

    /* THE FILE A DOWNLOAD IS WRITTEN TO: PMS_PLAIN_NO_FILE's words, the errno in the log */
    fresh();
    snprintf(line, sizeof(line), "%s/no-such-folder/x.part", ROOTDIR);
    rc = https_download(URL, line, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, PMS_PLAIN_NO_FILE) && !strcmp(https_fail_words("open"), PMS_PLAIN_NO_FILE) &&
       logged("https(download): open answered 0x2", NULL),
       "a download whose file cannot be created says so in PMS_PLAIN_NO_FILE's words, its errno in the log");
    said("download", "open", err);

    /* WHAT THE FAR END OR THIS CONSOLE DID AFTER THE REQUEST WENT OUT: words that say what to do, the
       number in the log. A 404 or 410 is an asset that moved; a rate limit or a bad minute is not. */
    {
        static const struct { int status; const char *word; } ANSWERED[] = {
            { 404, "gone" }, { 410, "gone" }, { 403, "answer" }, { 429, "answer" }, { 500, "answer" },
        };
        for (size_t i = 0; i < sizeof(ANSWERED) / sizeof(ANSWERED[0]); i++) {
            char lg[96];
            fresh();
            F_status = ANSWERED[i].status;
            remove(dest);
            rc = https_download(URL, dest, err, sizeof(err));
            snprintf(lg, sizeof(lg), "https(download): the server answered HTTP %d", ANSWERED[i].status);
            snprintf(line, sizeof(line), "a download answered HTTP %d: says %s, the status in the log",
                     ANSWERED[i].status, https_fail_words(ANSWERED[i].word));
            ok(rc == -1 && !strcmp(err, https_fail_words(ANSWERED[i].word)) && !strstr(err, "HTTP") &&
               logged(lg, "api.example.test"), line);
            said("download", ANSWERED[i].word, err);
        }
    }
    /* a file that takes no bytes: /dev/full answers every write with ENOSPC */
    fresh();
    rc = https_download(URL, "/dev/full", err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("write")) &&
       logged("https(download): could not write /dev/full at 0 bytes (errno 28)", NULL),
       "a download that cannot be written says to free some space, the bytes and the errno in the log");
    said("download", "write", err);
    /* a body that ends before the length the far end promised */
    {
        char lg[120];
        fresh();
        F_clen_extra = 100;
        remove(dest);
        rc = https_download(URL, dest, err, sizeof(err));
        snprintf(lg, sizeof(lg), "https(download): the download ended at %ld of %ld bytes",
                 (long)strlen(F_BODY), (long)strlen(F_BODY) + 100);
        ok(rc == -1 && !strcmp(err, https_fail_words("short")) && logged(lg, "api.example.test"),
           "a download that ended early says to try again, its counts in the log");
        said("download", "short", err);
    }

    /* THE TWO CODES THAT MEAN MORE THAN THEIR STEP keep their sentences - without the code */
    for (int lane = 0; lane < 2; lane++) {
        fresh();
        F_fail_step = S_SEND; F_code = 0x804101e2u;
        if (!lane) https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
        else       https_download(URL, dest, err, sizeof(err));
        ok(!strcmp(err, "this console could not look up the address - load the shop again") &&
           logged("answered 0x804101e2", NULL), lane ? "download: the resolver's own sentence, its code in the log"
                                                     : "check: the resolver's own sentence, its code in the log");
        said(lane ? "download" : "get", "resolver", err);
        fresh();
        F_fail_step = S_SEND; F_code = 0x8095f006u;
        if (!lane) https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
        else       https_download(URL, dest, err, sizeof(err));
        ok(strstr(err, "security certificate") && strstr(err, "restart the console") && !has_code(err) &&
           logged("answered 0x8095f006", NULL), lane ? "download: a refused certificate in words, its code in the log"
                                                     : "check: a refused certificate in words, its code in the log");
        said(lane ? "download" : "get", "certificate", err);
    }

    /* A STEP NOBODY WROTE WORDS FOR reads as PMS_PLAIN_NO_LINK's, never as itself */
    ok(!strcmp(https_fail_words("bogus"), PMS_PLAIN_NO_LINK) && !strcmp(https_fail_words(NULL), PMS_PLAIN_NO_LINK) &&
       !strcmp(https_fail_words(""), PMS_PLAIN_NO_LINK), "a step this table does not know reads as PMS_PLAIN_NO_LINK");

    /* AND EVERY SENTENCE IS ALREADY PLAIN: the consoles' Queues pass it through pms_plain_words
       whole, it fits the smallest buffer a caller hands over, and it carries no code */
    {
        int fine = 1;
        for (int i = 0; i < NSTEPS; i++) {
            const char *w = https_fail_words(STEPS[i].what);
            if (!plain_already(w) || has_code(w) || strlen(w) >= 200) fine = 0;
        }
        ok(fine && plain_already(https_fail_words("open")), "every sentence passes pms_plain_words unchanged and fits");
    }
    /* EVERY WORD OF THE TABLE, the steps and what came after them: its own sentence, already plain,
       no code, and never the unknown word's */
    {
        static const char *const WORDS[] = { "netpool", "sslinit", "httpinit", "template", "connect", "request",
                                             "send", "status", "read", "open", "gone", "answer", "write",
                                             "short", "memory" };
        int nw = (int)(sizeof(WORDS) / sizeof(WORDS[0])), fine = 1, distinct = 1;
        for (int i = 0; i < nw; i++) {
            const char *w = https_fail_words(WORDS[i]);
            if (!plain_already(w) || has_code(w) || strlen(w) >= 200 || !strcmp(w, PMS_PLAIN_NO_LINK)) fine = 0;
            for (int j = i + 1; j < nw; j++) if (!strcmp(w, https_fail_words(WORDS[j]))) distinct = 0;
        }
        ok(fine && distinct, "every word of the table has a sentence of its own, already plain, with no code, that fits");
        said("table", "memory", https_fail_words("memory"));
    }

    /* a host this console's TLS cannot reach keeps its sentence */
    fresh();
    https_get_text_to("https://github.com/o/r", out, sizeof(out), &got, err, sizeof(err), 0);
    ok(!strcmp(err, "this console cannot reach that host"), "a host this console cannot reach keeps its sentence");

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

REGIONS5 = (
    ("int sceNetPoolCreate(", "int sceHttpSetResponseHeaderMaxSize("),
    ("#define DL_BUF", "#define DL_BUF"),
    ("/* ONE TLS STACK IN THIS PROCESS AT A TIME.", "static int g_ks_adopted"),
    ("/* DOES TLS WORK IN THIS PROCESS?", "static volatile int g_tls_state"),
)
FUNCS5 = ("pms_ssl_accept_cb", "tls_boot_mark", "tls_note_write", "tls_note_adopt", "tls_relax", "tls_verdict",
          "tls_stack_open", "tls_stack_close", "write_all_checked", "host_unreachable_here", "https_fail_words",
          "https_get_text_to", "https_get_text", "https_download")


def program5(lines, label):
    # The SDK's declarations, then the stubs, then the TLS statics and the lane, from one source.
    parts = []
    for n, (first, last) in enumerate(REGIONS5):
        t5 = region(lines, first, last)
        if t5 is None:
            return None, "region %r not found in %s" % (first, label)
        parts.append(t5)
        if n == 0:
            parts.append(STUBS5)
    for fn in FUNCS5:
        t5 = defn(lines, fn)
        if t5 is None:
            return None, "%s not found in %s" % (fn, label)
        parts.append(t5)
    body = "\n\n".join(parts)
    note = '#define PMS_TLS_NOTE "/data/pkg-mutant-shop/tls-stack"'
    if body.count(note) != 1:
        return None, "the kept stack's note is not where this test expects it in %s" % label
    return body.replace(note, '#define PMS_TLS_NOTE ROOTDIR "/tls-stack"'), ""


def words5(out):
    # The SAID lines program 5 printed: [(lane, step, sentence)].
    got = []
    for ln in out.splitlines():
        if ln.startswith("SAID\t"):
            f = ln.split("\t", 3)
            if len(f) == 4:
                got.append((f[1], f[2], f[3]))
    return got


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def run_c(work, name, text, root, extra=""):
    io.open(os.path.join(work, name), "w", encoding="utf-8", newline="\n").write(text)
    wroot, wc = wsl_path(root), wsl_path(os.path.join(work, name))
    exe = "/tmp/pms-pm-%s-%d" % (name.replace(".", "-"), os.getpid())
    cmd = ('cc -O1 -w -pthread -I "%s" -DROOTDIR=\'"%s"\' %s -o %s "%s" && %s; rc=$?; rm -f %s; exit $rc'
           % (wsl_path(SHARED), wroot, extra, exe, wc, exe, exe))
    r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, timeout=600)
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


def program1(lines):
    parts = []
    t = region(lines, "static const char PM_HDR_TAIL[]", "'C','o','n'")
    if t is None:
        return None, "PM_HDR_TAIL not found in server.c"
    parts.append(t)
    t = region(lines, "/* ---------------- SHA-256 ---", "#define PMS_ROR")
    if t is None:
        return None, "the sha256 region was not found in server.c"
    parts.append(t)
    for fn in FUNCS:
        t = defn(lines, fn)
        if t is None:
            return None, "%s not found in server.c" % fn
        parts.append(t)
        if fn == "pms_sha256_final":
            parts.append("#undef PMS_ROR")
    body = "\n\n".join(parts)
    n = body.count('"/data/pldmgr')
    if n < 6:
        return None, "the payload's Payload Manager paths are not where this test expects them (%d)" % n
    return body.replace('"/data/pldmgr', 'ROOTDIR "/data/pldmgr'), ""


def program2(text, lines):
    parts = []
    for first, last in REGIONS2:
        t = region(lines, first, last)
        if t is None:
            return None, "region %r not found in server.c" % first
        parts.append(t)
    for fn in FUNCS2:
        t = defn(lines, fn)
        if t is None:
            return None, "%s not found in server.c" % fn
        parts.append(t)
        if fn == "pms_sha256_final":
            parts.append("#undef PMS_ROR")
    a = text.find(" * WHAT THIS CONSOLE HOLDS AND RUNS, NAMED BY ITS BYTES")
    a = text.rfind("/* ====", 0, a)
    b = text.find("static void pl_startup(void) {", a)
    b = text.find("\n}\n", b) if b > 0 else -1
    if a < 0 or b < 0:
        return None, "the payload facts block was not found in server.c"
    core = text[a:b + 3]
    # the game memo off
    if "if (!at || now - at > 3000) {" not in core:
        return None, "running_bigapp_cached's memo is not where this test expects it"
    core = core.replace("if (!at || now - at > 3000) {", "if (1) {")
    # the heap and the journal's truncate, each made able to fail on purpose
    for old, new in (("realloc(j->b, cap)", "test_realloc(j->b, cap)"),
                     ("ftruncate(f, keep)", "test_ftruncate(f, keep)")):
        if core.count(old) != 1:
            return None, "%s is not where this test expects it" % old
        core = core.replace(old, new)
    parts.append(core)
    for fn in FUNCS2_AFTER:
        t2 = defn(lines, fn)
        if t2 is None:
            return None, "%s not found in server.c" % fn
        parts.append(t2)
    boot = defn(lines, "payload_bootstrap")
    if boot is None:
        return None, "payload_bootstrap not found in server.c"
    parts.append(boot)
    body = "\n\n".join(parts)
    # a restart's and the boot's waits a tenth as long, their signals never real
    body = body.replace("kill((pid_t)", "test_kill((pid_t)").replace("sleep(1);", "test_sleep(1);")
    for prefix in ('"/data/', '"/mnt/', '"/user/'):
        body = body.replace(prefix, 'ROOTDIR ' + prefix)
    return body, ""


def _doc(root, name, bad):
    p = os.path.join(root, "doc-%s.json" % name)
    if not os.path.exists(p):
        bad.append("program 2 did not write %s" % name)
        return None
    try:
        return json.loads(io.open(p, encoding="utf-8").read())
    except Exception as e:
        bad.append("the %s document is not valid JSON: %s" % (name, e))
        return None


def check_docs(root):
    """The documents program 2 wrote, parsed as JSON - a reply that is not valid JSON blanks the
    panel on every page and every companion, old ones included."""
    bad = []
    docs = {}
    for name in ("first", "second", "unchanged", "changed", "game", "queue", "job", "jobroute"):
        p = os.path.join(root, "doc-%s.json" % name)
        if not os.path.exists(p):
            bad.append("program 2 did not write %s" % name)
            continue
        try:
            docs[name] = json.loads(io.open(p, encoding="utf-8").read())
        except Exception as e:
            bad.append("the %s document is not valid JSON: %s" % (name, e))
    d = docs.get("second")
    if not d:
        return bad
    def want(cond, what):
        if not cond:
            bad.append(what)
    for k in ("ok", "on_console", "platform", "console", "shop_version", "source_here", "items",
              "hb_dir", "hb_root", "tls", "tls_stacks", "bundled", "status", "state"):
        want(k in d, "every 3.99.4 key is still there: %s" % k)
    for k in ("api", "sig", "usig", "boot", "up", "fp_pending", "game", "busy", "job", "restarts"):
        want(k in d, "the api:2 top-level key %s is there" % k)
    want(d.get("api") == 2 and re.match(r"^[0-9a-f]{16}$", d.get("sig", "")) and
         re.match(r"^[0-9a-f]{16}$", d.get("usig", "")), "api 2 with a 16-hex sig and usig")
    want(list(d)[-1] == "state", "`state` is still the reply's last field")
    s = d["state"]
    for k in ("live", "kept", "apps", "have", "taken", "pm", "autoload", "ran", "live_x", "live_asked",
              "apps_st", "apps_fp"):
        want(isinstance(s.get(k), list), "state.%s is a list" % k)
    want("shadowmountplus.elf" in s.get("live", []) and "ftpsrv.elf" in s.get("live", []) and
         "omnipad.elf" in s.get("live", []), "live: the bundle's running files and a ?stems= hit")
    lx = {e["n"]: e["pid"] for e in s.get("live_x", [])}
    want(lx.get("shadowmountplus") == 104 and lx.get("ftpsrv") == 0 and lx.get("omnipad") == 300 and
         "hyperhen" not in lx, "live_x: pids from the process list, 0 for a port-only stem")
    la = s.get("live_asked", [])
    want(la[:5] == ["shadowmountplus", "ftpsrv", "pms-installer", "kstuff", "ps4mount"] and
         "hyperhen" in la and la.count("omnipad") == 1, "live_asked: the bundle stems, then ?stems=, once each")
    pm = {(e["slot"], e["f"]): e for e in s.get("pm", [])}
    smp_a = pm.get(("smp-copy", "ShadowMountPlus-1.1.elf"), {})
    smp_b = pm.get(("shadowmountplus", "shadowmountplus.elf"), {})
    l1 = pm.get(("pldmgr", "pldmgr_v0.6.3.elf"), {})
    want(smp_a.get("primary") is True and smp_b.get("primary") is False and smp_a.get("layout") == 2,
         "pm: the autoloaded slot of ShadowMountPlus is its primary, the other is not")
    want(smp_a.get("rv") == "1.1" and smp_a.get("vf") == "known" and smp_b.get("rv") == "0.9" and
         smp_b.get("vf") == "known", "pm: each copy named by its bytes")
    want(l1.get("layout") == 1 and l1.get("primary") is False, "pm: a layout-1 copy is listed and never primary")
    hv = {e["n"]: e for e in s.get("have", [])}
    f = hv.get("ftpsrv.elf", {})
    want(f.get("v") == "2.1" and f.get("rv") == "2.1" and f.get("vf") == "note" and f.get("by") == "pc" and
         f.get("ns") == SHA["NEW_FTP"] and f.get("sha") == SHA["NEW_FTP"], "have: v, sha, rv/vf, ns and by")
    want("y.elf" in hv, "have: a file the console downloaded itself is listed")
    want(s.get("autoload") == ["nanodns", "smp-copy", "pkg-mutant-shop"], "autoload: the slots it starts, in order")
    rn = {e["n"]: e for e in s.get("ran", [])}
    want(rn.get("shadowmountplus", {}).get("now") is True and rn["shadowmountplus"].get("rv") == "1.1",
         "ran: this boot's record, named")
    kp = s.get("kept", [])
    want(kp and kp[0].get("t") == "BGEN00071" and kp[0].get("ns") == SHA["B_FTP"] and
         kp[0].get("v") == "rarch-v1.22.2-15", "kept: the title id from the package header, and the note's sha")
    want(kp and kp[0].get("pv") == "01.05", "kept: pv is the package's own APP_VER, out of its param.sfo")
    tk = {e["t"]: e for e in s.get("taken", [])}
    t0 = tk.get("ppsa99810", {})
    want(t0.get("v") == "v0.9.8" and t0.get("ns") == SHA["OLD_P4M"] and t0.get("by") == "console" and
         t0.get("eboot") == SHA["NEW_FTP"] and t0.get("m", 0) > 0, "taken: v, ns, by, eboot and m")
    want(s.get("apps", []).count("PPSA99810") == 1 and "CUSA00001" in s.get("apps", []),
         "apps: each title once (it was listed twice)")
    st = s.get("apps_st", [])
    want(len(st) == 1 and st[0].get("t") == "PPSA99810" and st[0].get("k") == "pkg",
         "apps_st: the asked title the console has, by the stat that proves it")
    af = s.get("apps_fp", [])
    want(len(af) == 1 and af[0].get("t") == "PPSA99810" and af[0].get("sha") == hashlib.sha256(b"eboot-bytes").hexdigest() and
         af[0].get("root", "").endswith("/mnt/ext1/homebrew"),
         "apps_fp: the app folder's eboot, by its bytes")
    first = docs.get("first", {})
    want(first.get("usig") == "", "the first answer's usig is \"\" while the worker is still naming files")
    want(docs.get("unchanged", {}) .get("unchanged") is True and set(docs["unchanged"]) == {"ok", "api", "sig", "usig", "unchanged"},
         "?sig= unchanged: the short answer and nothing else")
    pmd = _doc(root, "pmdown", bad)
    if pmd is not None:
        la = pmd.get("state", {}).get("live_asked")
        want(la == ["shadowmountplus", "ftpsrv", "ps4mount", "omnipad"],
             "Payload Manager unreadable: live_asked holds only what a port can check - the bundle's, and a "
             "stem's own PAYLOAD_PORTS port (%r)" % (la,))
    po = _doc(root, "portonly", bad)
    if po is not None:
        ps = po.get("state", {})
        lx = {e.get("n"): e.get("pid") for e in ps.get("live_x", [])}
        want(lx.get("omnipad") == 0 and "omnipad.elf" in ps.get("live", []) and "injtest" not in lx and
             all(s in ps.get("live_asked", []) for s in ("omnipad", "injtest", "hyperhen")),
             "a payload that names no process: running by its port with pid 0, asked like any stem (%r)" % (lx,))
    pf = _doc(root, "portoff", bad)
    if pf is not None:
        ps = pf.get("state", {})
        want("omnipad" in ps.get("live_asked", []) and "omnipad.elf" not in ps.get("live", []),
             "...and with its port closed: asked, not running")
    jd = _doc(root, "jobdone", bad)
    if jd is not None:
        jb = jd.get("job") or {}
        want(jb.get("tag") == "v1.0.4-hotfix1" and jb.get("outcome") == "staged" and
             jb.get("staged_how") == "idle" and jb.get("next") == "",
             "A1's finished job carries tag, outcome, staged_how and next (%r)" % (jb,))
    rsd = _doc(root, "restarts", bad)
    if rsd is not None:
        ids = [x.get("id") for x in rsd.get("restarts", [])]
        want(len(ids) >= 2 and ids == sorted(ids, reverse=True), "restarts[] newest first (%r)" % (ids,))
    for fn in sorted(os.listdir(root)):
        if fn.startswith("doc-oom-"):
            bad.append("a reply built with a buffer that could not grow was sent anyway: %s" % fn)
    jr = (docs.get("job") or {}).get("job") or {}
    want(jr.get("state") == "downloading" and jr.get("tag") == "v1.5.4" and jr.get("outcome") == "" and
         "staged_how" in jr and "next" in jr,
         "A1's running job: its tag, and no outcome yet (%r)" % (jr,))
    # CONTRACT 0.7.1's whole shape: `n` and `err` come after every key a 3.99.5 reader already knows
    want(jr.get("n") == "PPSA99810.zip" and jr.get("err") == "" and list(jr)[-2:] == ["n", "err"] and
         list(jr)[:3] == ["id", "state", "item"],
         "A1's running job: the file it lands under (n), no error sentence while it runs (err), both last (%r)" % (jr,))
    q = docs.get("queue", {})
    rows = {t["id"]: t for t in q.get("tasks", [])}
    r7 = rows.get("console-dl-7", {})
    want(r7.get("lane") == "console-fetch" and "title_id" not in r7 and r7.get("name") == "PSBox Cloud Gaming" and
         r7.get("phb", {}).get("tag") == "v1.5.4", "the queue row: console-fetch, its name, its tag, no title_id")
    return bad


def main():
    if not shutil.which("wsl"):
        print("SKIP: no WSL here - this gate compiles the payload's POSIX code there")
        return 0
    text = io.open(SRC, encoding="utf-8", errors="replace").read()
    lines = text.split("\n")
    # THE BOOT WRITES ITS LOG THROUGH pb_log_add ONLY: a raw append is how one long tag ran past
    # g_pb_log, and a "log nearly full, break" is how payloads after it were never deployed.
    boot = defn(lines, "payload_bootstrap")
    if boot is None:
        print("FAIL: payload_bootstrap not found in server.c")
        return 1
    if ("g_pb_log + n" in boot or "sizeof(g_pb_log) - " in boot or
            re.search(r"\b(snprintf|sprintf|strcpy|strcat|strncpy|memcpy|memset)\s*\(\s*g_pb_log\b", boot) or
            re.search(r"\bg_pb_log\s*\[[^\]]*\]\s*=", boot)):
        print("FAIL: payload_bootstrap writes g_pb_log by hand - use pb_log_add, which is bounded, "
              "never ends the loop and never overwrites what the keep rule logged")
        return 1
    body1, err = program1(lines)
    if body1 is None:
        print("FAIL: " + err)
        return 1
    body2, err = program2(text, lines)
    if body2 is None:
        print("FAIL: " + err)
        return 1
    work = tempfile.mkdtemp(prefix="pms-pm-")
    try:
        root1 = os.path.join(work, "root1")
        os.makedirs(os.path.join(root1, "data"))
        rc1, out1 = run_c(work, "t1.c", PRELUDE + "\n" + body1 + "\n" + DRIVER, root1)
        if "command not found" in out1 and "cc" in out1:
            print("SKIP: WSL has no C compiler")
            return 0
        last1 = out1.splitlines()[-1] if out1 else ""
        root2 = os.path.join(work, "root2")
        os.makedirs(os.path.join(root2, "data"))
        rc2, out2 = run_c(work, "t2.c", PRELUDE + prelude2() + "\n" + body2 + "\n" + DRIVER2, root2)
        last2 = out2.splitlines()[-1] if out2 else ""
        bad = []
        if rc1 != 0 or "0 failure(s)" not in last1:
            bad.append("the stager:\n  " + out1[-3000:].replace("\n", "\n  "))
        if rc2 != 0 or "0 failure(s)" not in last2:
            bad.append("the payload facts:\n  " + out2[-4000:].replace("\n", "\n  "))
        docs_bad = check_docs(root2) if rc2 == 0 or os.path.exists(os.path.join(root2, "doc-second.json")) else []
        if docs_bad:
            bad.append("the /api/payloads documents:\n  " + "\n  ".join(docs_bad))
        body3, err3 = program3(lines)
        if body3 is None:
            bad.append("the PC first: " + err3)
            last3 = ""
        else:
            root3 = os.path.join(work, "root3")
            os.makedirs(os.path.join(root3, "data"))
            rc3, out3 = run_c(work, "t3.c", PRELUDE + PRELUDE3 + "\n" + body3 + "\n" + DRIVER3, root3)
            last3 = out3.splitlines()[-1] if out3 else ""
            if rc3 != 0 or "0 failure(s)" not in last3:
                bad.append("the PC first (E7):\n  " + out3[-3000:].replace("\n", "\n  "))
        body3b, err3b = program3b(lines)
        if body3b is None:
            bad.append("the PC first, on the PS5's own PC table: " + err3b)
            last3b = ""
        else:
            root3b = os.path.join(work, "root3b")
            os.makedirs(os.path.join(root3b, "data"))
            rc3b, out3b = run_c(work, "t3b.c", PRELUDE + PRELUDE3B + PRELUDE3_NET + "\n" + body3b + "\n" + DRIVER3B,
                                root3b)
            last3b = out3b.splitlines()[-1] if out3b else ""
            if rc3b != 0 or "0 failure(s)" not in last3b:
                bad.append("the PC first, on the PS5's own PC table (E7):\n  " + out3b[-3000:].replace("\n", "\n  "))
            docs3b_bad = check_docs3b(root3b)
            if docs3b_bad:
                bad.append("the PC replies (/api/network, /api/pcs, /api/companion, /api/sources):\n  " +
                           "\n  ".join(docs3b_bad))
        body4, err4 = program4(lines)
        if body4 is None:
            bad.append("fetch's pm= under the real tables: " + err4)
            last4 = ""
        else:
            root4 = os.path.join(work, "root4")
            os.makedirs(os.path.join(root4, "data"))
            rc4, out4 = run_c(work, "t4.c", PRELUDE + "\n" + body4 + "\n" + DRIVER4, root4)
            last4 = out4.splitlines()[-1] if out4 else ""
            if rc4 != 0 or "0 failure(s)" not in last4:
                bad.append("fetch's pm= under the real tables:\n  " + out4[-3000:].replace("\n", "\n  "))
        # PROGRAM 5: the HTTPS lane's words, as each console builds its copy
        last5, said5 = {}, {}
        try:
            gl_lines = io.open(GITHUB_LANE, encoding="utf-8", errors="replace").read().split("\n")
        except OSError as e:
            gl_lines = None
            bad.append("the HTTPS lane's words: github_lane.h could not be read: %s" % e)
        for label, src_lines, extra, cname in (("server.c (PS5)", lines, "", "t5.c"),
                                               ("github_lane.h (PS4)", gl_lines, "-DPMS_TLS_KEEP=1", "t5g.c")):
            if src_lines is None:
                continue
            body5, err5 = program5(src_lines, label)
            if body5 is None:
                bad.append("the HTTPS lane's words: " + err5)
                continue
            root5 = os.path.join(work, "root5-" + cname[:-2])
            os.makedirs(os.path.join(root5, "data"))
            rc5, out5 = run_c(work, cname, PRELUDE + "\n" + body5 + "\n" + DRIVER5, root5, extra)
            tail = [x for x in out5.splitlines() if not x.startswith("SAID\t")]
            last5[label] = tail[-1] if tail else ""
            said5[label] = words5(out5)
            if rc5 != 0 or "0 failure(s)" not in last5[label]:
                bad.append("the HTTPS lane's words, %s:\n  " % label + "\n  ".join(tail)[-3000:])
        # every sentence on the house style, by tools/message_report.py's own rules, and the two
        # consoles saying the same ones
        try:
            import message_report as MR                              # noqa: E402
            rows = [{"text": s, "who": "shop ELF", "file": lb, "line": 0, "where": "%s %s" % (ln_, st_)}
                    for lb, ws in said5.items() for ln_, st_, s in ws]
            for r_, why in MR.lint(rows):
                bad.append("the HTTPS lane's words: %s, %s says %r - %s" % (r_["file"], r_["where"], r_["text"], why))
            for lb, ws in said5.items():
                for ln_, st_, s in ws:
                    if re.search(r"0x[0-9A-Fa-f]", s) or not s:
                        bad.append("the HTTPS lane's words: %s, %s %s says %r" % (lb, ln_, st_, s))
        except Exception as e:                                          # noqa: BLE001 - said, not swallowed
            bad.append("the HTTPS lane's words could not be linted: %r" % e)
        if len(said5) == 2:
            a5, b5 = list(said5.values())
            if a5 != b5 or not a5:
                bad.append("the HTTPS lane's words: the two consoles say different things:\n  %r\n  %r" % (a5, b5))
        n5 = len(next(iter(said5.values()))) if said5 else 0
        # THE PLAIN-HTTP LANE'S WORDS (the PS5's http_download, which no program here runs): every error
        # it writes is a word of the TLS lane's table or a sentence that says what to do, on the house
        # style, and none of the raw shapes it wrote before 3.99.5 is left
        hd = defn(lines, "http_download") or ""
        hd = re.sub(r"/\*.*?\*/", "", hd, flags=re.S)
        writes = re.findall(r"snprintf\(err, errsz,(.*?)\);", hd, flags=re.S)
        # what reaches `err`, not what the log says beside it
        old_shapes = [s for s in ("server returned HTTP", "short transfer", "disk full", "out of memory",
                                  "no HTTP response headers", "cannot reach %s:%d", "cannot write %s")
                      if any(s in w for w in writes)]
        own = []
        for w in writes:
            w = w.strip()
            if re.match(r'^"%s",\s*https_fail_words\(', w):
                continue
            lits = re.findall(r'"((?:[^"\\]|\\.)*)"', w)
            s = "".join(lits).replace("%.64s", "10.0.0.5").replace("%lld", "1234")
            own.append(s)
        if not hd or old_shapes or len(writes) < 8:
            bad.append("the plain-http lane's words: http_download %s" %
                       ("was not found" if not hd else "still writes %r" % old_shapes if old_shapes
                        else "writes only %d error(s) - the reader lost its place" % len(writes)))
        try:
            import message_report as MR2                             # noqa: E402
            rows2 = [{"text": s, "who": "shop ELF", "file": "server.c", "line": 0, "where": "http_download"}
                     for s in own]
            for r_, why in MR2.lint(rows2):
                bad.append("the plain-http lane's words: %r - %s" % (r_["text"], why))
        except Exception as e:                                          # noqa: BLE001 - said, not swallowed
            bad.append("the plain-http lane's words could not be linted: %r" % e)
        for s in own:
            if s in ("only http:// and https:// URLs are supported", "canceled"):
                continue
            if " - " not in s or re.search(r"0x[0-9A-Fa-f]|%[a-z]", s):
                bad.append("the plain-http lane's words: %r does not say what to do in plain words" % s)
        if bad:
            print("test_pldmgr_c: FAIL")
            for b in bad:
                print("  " + b)
            return 1
        print("test_pldmgr_c: OK (stager: %s; payload facts: %s; documents: parsed and checked; the PC first: %s; "
              "the PC first on the PS5's table: %s, its replies parsed and checked; fetch's pm= under the real "
              "tables: %s; the HTTPS lane's words: PS5 %s, PS4 %s, %d sentence(s) each, linted and the same)"
              % (last1, last2, last3, last3b, last4, last5.get("server.c (PS5)", ""),
                 last5.get("github_lane.h (PS4)", ""), n5))
        return 0
    finally:
        # PMS_PLDMGR_KEEP=1 leaves the folder and the documents for a person to read
        if os.environ.get("PMS_PLDMGR_KEEP"):
            print("kept: " + work)
        else:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
