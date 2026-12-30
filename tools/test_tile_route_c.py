#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Each line below is one edit of a COPY of server.c (PMS_TILE_ROUTE_SERVER_C), watched red - 38 runs, then 72 (the
# 38 again, one re-cut for the new signature, and 34 new), 2026-12-28:
# PERTURBED: handle() hands its GET to tile_route with marked_post 1 -> "GET ?force=1 is refused (405 post_only)..." and the source check "handle() hands every GET to tile_route as unmarked"
# PERTURBED: handle() calls tile_install itself before tile_route -> the source check "handle() hands every GET to tile_route as unmarked and calls no tile_install itself"
# PERTURBED: tile_route's `if (force && !marked_post)` made `if (0)` -> "GET ?force=1 is refused (405 post_only): the installer was not called and the tile was not touched" (and ?force=2, and the missing tile)
# PERTURBED: handle_post's mark gate before tile_route made `if (0)` -> "POST ?force=1 ... is refused (403 missing_request_header)" for no header, no mark and a mark of 0, and "an unmarked POST without force is refused too"
# PERTURBED: tile_force_blocker returns 0 at its top -> "POST ?force=1 while a download runs is refused (409 busy)" (and every other busy check)
# PERTURBED: tile_force_blocker loses its download test / its install-slot test / its hand-over test / its move test / its upload test -> the one matching "POST ?force=1 while ... is refused (409 busy) and says so" (download and the download's install; an install; handed to the console; moved between drives; sent to the console); its upload test made `> 1` -> "...while a file is being sent to the console..." (one upload is an upload)
# PERTURBED: tile_force_blocker never asks the download list (`int b = 0;`) -> "POST ?force=1 while the console's own download list holds an unfinished task is refused (409 busy), naming it" and "...cannot be read is refused (503 cannot_tell)"; reads an unreadable list as idle (`if (b < 0)` made `if (0)`) -> "...cannot be read is refused (503 cannot_tell) - never read as idle"; the route answers it 409 busy (`if (b == 2)` made `if (0)`) -> the same check and cant-tell; the busy sentence without the title -> busy-bgft ("naming it")
# PERTURBED: bgft_cb keeps each title's FIRST row (`if (0)`) -> "download list 'newer-unfinished'" and 'idle'; its LAST row whatever its time (`if (1)`) -> 'older-later-row'; the first of two rows with one time (`> 0`) -> 'tie'; drops `if (c->n >= BGFT_TITLES_MAX)`'s cant -> 'too-many'; drops its length test -> 'long-tid' and 'long-lu'
# PERTURBED: bgft_lu_order compares numbers as text (the length line dropped) -> 'int-order'; an empty value as text (`an = la && ...`) -> 'null-first'; numbers after text -> 'num-before-text'
# PERTURBED: bgft_unfinished's finished rule loses 1021 / 1023 / 1036 / 1026 -> 'idle'; takes a missing status (0) as finished -> 'status-null'; names no title -> 'running' and busy-bgft; starts from rc 0 (unreadable is idle) -> 'no-table', 'no-status'; answers 0 for no file -> 'none' and cant-tell; for a file that is not a database -> 'garbage'; skips its status / last_updated / title_id column test -> the program (it reads v[-1]) / 'no-status', 'no-lu', 'no-tid'; looks for tbl_other -> 'running'
# PERTURBED: tile_install_locked's forced look before the installer made `if (0)` -> "a forced install the route let through looks again before the installer: a hand-over begun since stops it (rc -7)" and status-after-recheck
# PERTURBED: tile_meta_read drops its contentVersion / inode / nanosecond / seconds / size read -> "a forced install that changed only its contentVersion / its inode / its time in nanoseconds / its time in seconds / its size ... is a change"; tile_content_version lets a control byte through / a byte past 0x7E through -> status-cver-ctrl / status-cver-utf8
# PERTURBED: tile_job_claim claims whatever runs (`int mine = 1;`) -> "a second forced POST while the first is installing is refused (409 busy)", "a forced POST while the boot is putting the tile back ..." and "a second GET while the tile is being put back starts nothing"; claims past the boot's install (`!g_tile.worker` alone) -> "a forced POST while the boot is putting the tile back is refused (409 busy)"
# PERTURBED: the forced poll judged by presence (`changed = tile_is_registered();`) -> "a forced install the installer accepted but that changed nothing says so: ok false, rc -5, changed=no"
# PERTURBED: tile_meta_changed drops its size / time / nanosecond / inode / contentVersion comparison -> "change rule: another size ..." / "another time (seconds) ..." / "another time (nanoseconds) ..." / "another inode ..." / "another contentVersion is a change"
# PERTURBED: tile_meta_changed loses `if (!now->have) return 0;` -> "change rule: a param.json that went away is never a new tile"; answers 0 for one that was not there -> "change rule: there now and not before is a change"
# PERTURBED: tile_status_reply prints "boot_attempt" as "" (boot_e -> "") -> "status (registered): boot_attempt is the boot's own words, whole"
# PERTURBED: tile_status_reply leaves content_version out of its format -> "status (registered): every key it had, and the new ones"
# PERTURBED: tile_status_reply's ok always true -> "status (missing): ok false, not registered, ..."; its installing always 0 -> "status: installing while the worker runs" (and while the boot's runs)
# PERTURBED: tile_files_json lists no entry (its readdir loop `continue`s at once) -> "status (registered): files lists the appmeta folder ..." and "status (20 names of 250 characters) ..."
# PERTURBED: tile_files_json appends an entry with no room check (`k + (size_t)w + 2 > osz` dropped) -> the program (it writes past its buffer) / "the files array stays inside its room"
# PERTURBED: the route runs the install inline (pthread_create made to fail: `int trc = -1;`) -> "GET install of a missing tile is started on a worker and answered at once" and "a marked POST ?force=1 on an idle console is started on a worker ..."
# PERTURBED: tile_install takes no lock (the lock/trylock of g_tile_inst_lock and its unlock removed) -> "the boot's install of a missing tile and the route's are one install ..." and "a forced install never waits behind another one: -6, nothing done"; the re-check inside the lock removed -> "...are one install - the second finds the tile there"
# PERTURBED: tile_route answers a registered tile with its own words ("already there") -> "GET install of a tile that is there: the answer it has always had, byte for byte" (and get-force0)
# PERTURBED: tile_job_end records nothing (`g_tile.have = 0;`) -> "status after a forced install that changed the tile ..." and "status after the missing tile was put back ..."
# PERTURBED: tile_started_reply says started:true always -> "a second GET while the tile is being put back starts nothing" (get-missing-again)
# PERTURBED: tile_install_worker never forces (`int force = 0;`) -> "the installer ran once for one forced press" and "status after a forced install that changed the tile ..."
# PERTURBED: the restore of our authid after the installer removed -> "the installer was called with ShellCore's credentials, and ours were put back"; the installer handed TILE_PKG_DISK -> "... the installer handed the path ShellCore sees (/user/data/...)"
# PERTURBED: payload_bootstrap calls tile_install(1, ...) -> the source check "payload_bootstrap puts back a MISSING tile only"
# PERTURBED: "/api/tile/install" taken out of route_changes_state -> "route table: GET /api/tile/install changes state ..."; "/api/tile/status" put in -> "route table: /api/tile/status changes nothing (the positive control)"
"""Gate (4.0.3, CONTRACT section 6): the PS5's dashboard-tile routes.

THE RULE. `/api/tile/install?force=1` runs the console's installer over a tile that is already there - the class of
operation that wedged the console's installer queue when another tool repeated it on every start (CHANGELOG, the
third-party install host: every install after it sat at transferred = 0). As a GET any page on the network could fire
it with an <img>: browsers send no Sec-Fetch header to a plain-http private address (measured, 3.99.4), and the
console's gate lets a request with no headers through, because that is what curl and the companion send. So:
  * a GET never forces (405 post_only, nothing installed, the tile untouched); install-if-missing on a GET stays;
  * a forced reinstall is a POST carrying `X-PMS-Request: 1` only (403 missing_request_header without it, as every
    other marked route answers), refused (409 busy) while a download, an install, a hand-over to the installer, an
    upload, a move or another install of the tile runs;
  * ...AND WHILE THE CONSOLE ITSELF IS STILL INSTALLING: once its installer has accepted a package,
    every one of those facts is idle again while the console downloads and installs it for minutes - so its own
    download list (bgft.db, tbl_downloads) is read with the companion's rule (the newest row per title by
    last_updated then rowid; finished 1026/1036, failed 1021-1023, anything else still running): an unfinished task
    is 409 busy, naming the title, and a list that cannot be read is 503 cannot_tell, never "idle". The worker looks
    once more just before the installer (rc -7, the installer not called) - the accept loop may take a hand-over
    before the worker runs;
  * a forced install is judged by what CHANGED in param.json (size, time, inode, contentVersion - the PS4's rule),
    never by presence, which was true before it started;
  * the install no longer waits on the single accept loop: the route answers at once ("started") and
    `/api/tile/status` says it runs and then what it said;
  * `/api/tile/status` keeps every key it had and adds, read only, `content_version`, `files` (names and sizes in the
    tile's appmeta folder, each entry whole or counted in `files_more`), `boot_attempt` (g_tile_log - the boot's own
    attempt, written and never read before), `installing` and `last_attempt`;
  * one tile install at a time: the boot's install of a missing tile and the route's are serialised, so the package
    file is never rewritten under the installer that is reading it.

WHAT IT RUNS - the real code, lifted out of ps5-app/onconsole/server.c by text and compiled in WSL (gcc, -pthread):
the whole tile block (tile_content_version .. tile_route), tile_is_registered, handle()'s tile dispatch and
handle_post()'s marked tile block (each lifted whole into a function of its own), route_changes_state, the query
and JSON readers it calls, pms_request_marked - and the download-list reader (the bgft.db block, sqmini as
tools/ps4_sync_sqmini.py copies it, slurp), run on real SQLite files this test writes with Python's sqlite3 (columns
in an order of their own, behind another table and an index, a row on overflow pages, a thousand titles over many
pages, numbers, text and no value in last_updated). The installer, the credential calls and the shop's own busy
facts are this test's own (an installer that can be held at a gate, so "answered before the install finished" is a
fact of the order of events, never a timing; one that changes exactly one fact of param.json on disk at a time). The
console paths live in a folder of WSL's own /tmp, so a 250-character file name is a name and not a Windows path
limit. The JSON replies are parsed here, whole.

    python tools/test_tile_route_c.py

PMS_TILE_ROUTE_SERVER_C points it at an edited copy of server.c - for perturbation runs only. Skips (exit 0, and
says so) where WSL or its compiler is not there.
"""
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

SRC = os.environ.get("PMS_TILE_ROUTE_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")

from ps4_sync_cheat_core import defn                            # noqa: E402

# the readers the tile code calls, lifted as they stand - in this order, each before its first caller
HELPERS = ("json_escape", "hexval", "qparam_raw", "qparam", "json_str_after_lim", "json_str_after",
           "req_header_value", "pms_request_marked", "route_changes_state", "tile_is_registered", "slurp")
# the console's read-only SQLite scan (what tools/ps4_sync_sqmini.py copies: its banner to the end of sq_col_index),
# and the download-list reader that uses it (its banner to the end of bgft_unfinished)
SQMINI_MARK = "sqmini"
BGFT_FIRST = "/* ---------------- console truth: bgft.db (4.0.3)"
BLOCK_FIRST = "/* ---- THE TILE'S OWN FACTS, READ ONLY (4.0.3"
BLOCK_END = "/* Register /user/app/<tid> as an installed title."
GET_HEAD = 'if (!strcmp(path, "/api/tile/status") || !strcmp(path, "/api/tile/install")) {'
POST_HEAD = 'if (!strcmp(path, "/api/tile/install")) {'
HANDLE_SIG = "static void handle(int fd, const char *rawpath, const char *req) {"

# the boot's own words, as payload_bootstrap copies tile_install's detail into g_tile_log - with a quote and a
# backslash, so the reply is shown to escape them
BOOT_LOG = 'pkg=1324322B rc=0x00000000 cred_pid=77 cid="IV0000-PKGM00001_00-PKGMUTANTSHOP001" registered=yes \\ done'
# the answer GET /api/tile/install has always given for a tile that is there
OLD_REGISTERED = ('{"ok":true,"title_id":"PKGM00001","registered":true,"rc":0,"url":"http://127.0.0.1:8710/",'
                  '"detail":"already registered"}')
OLD_KEYS = ("ok", "title_id", "registered", "rc", "url", "detail")
NEW_KEYS = ("content_version", "boot_attempt", "files", "files_more", "installing", "last_attempt")
LONG_NAMES = ["L%03d-%s" % (i, "0" * 245) for i in range(60)]
ODD_NAME = 'odd"name\\x.png'


def c_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


PRELUDE = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <stdint.h>
#include <unistd.h>
#include <fcntl.h>
#include <dirent.h>
#include <errno.h>
#include <pthread.h>
#include <time.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/time.h>

/* the console's paths, inside this test's own folder (WSL's /tmp) */
#define PORT 8710
#define TILE_TID         "PKGM00001"
#define TILE_META_DIR    ROOTDIR "/user/appmeta/" TILE_TID
#define SHOP_DATA_DIR    ROOTDIR "/data/pkg-mutant-shop"
#define TILE_PKG_DISK    SHOP_DATA_DIR "/pms-tile.pkg"
#define TILE_PKG_INSTALL "/user/data/pkg-mutant-shop/pms-tile.pkg"
#define AUTHID_SHELLCORE 0x4800000000000010ULL
#define AUTHID_OURS      0x4801000000000013ULL
#define CRED_PID         77

static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); fflush(stdout); } }
static int has(const char *s, const char *n) { return s && n && strstr(s, n) != NULL; }

/* the boot's attempt, and the package the ELF carries */
static char g_tile_log[320];
static unsigned char tb_tile_pkg[8192];
#define tb_tile_pkg_end (tb_tile_pkg + sizeof(tb_tile_pkg))

/* the replies, captured */
static char g_status[64], *g_reply;
static void send_status(int fd, const char *status, const char *ctype, const char *body) {
    (void)fd; (void)ctype;
    snprintf(g_status, sizeof(g_status), "%s", status);
    free(g_reply); g_reply = strdup(body);
}
static void send_json(int fd, const char *body) { send_status(fd, "200 OK", "application/json", body); }
static pthread_mutex_t g_log_lock = PTHREAD_MUTEX_INITIALIZER;
static char g_log[16384];
static void ilog(const char *fmt, ...) {
    char b[900]; va_list ap; va_start(ap, fmt); vsnprintf(b, sizeof(b), fmt, ap); va_end(ap);
    pthread_mutex_lock(&g_log_lock);
    if (strlen(g_log) + strlen(b) + 2 < sizeof(g_log)) { strcat(g_log, b); strcat(g_log, "\n"); }
    pthread_mutex_unlock(&g_log_lock);
}

/* what the forced-install gate reads: the download job, the install slot, the hand-over, a move, an upload - and the
   console's own download list, which is the REAL reader (bgft_unfinished) on a real database this test wrote */
enum { JOB_IDLE = 0, JOB_DOWNLOAD, JOB_INSTALL, JOB_DONE, JOB_ERROR };
static struct { int state; } g_job;
static pthread_mutex_t g_job_mtx = PTHREAD_MUTEX_INITIALIZER;
static struct { int active; } g_linst;
static pthread_mutex_t g_linst_lock = PTHREAD_MUTEX_INITIALIZER;
/* g_spawn_live_from: a hand-over that starts at that call of spawn_lane_live - the route's look sees nothing, the
   worker's look a moment later sees it, as an order of events and never a timing */
static volatile int g_spawn_live, g_moving, g_uploads, g_spawn_calls, g_spawn_live_from;
static int spawn_lane_live(void) {
    int n = __sync_add_and_fetch(&g_spawn_calls, 1);
    return g_spawn_live || (g_spawn_live_from && n >= g_spawn_live_from);
}
static int move_active(void) { return g_moving; }
static int uploads_in_flight(void) { return g_uploads; }
#define BGFT_DB_PATH ROOTDIR "/system_data/priv/mms/bgft.db"

/* the credentials: ours, and ShellCore's (CRED_PID) while the installer is called */
static volatile uint64_t g_authid = AUTHID_OURS;
static uint8_t g_caps[16], g_attrs[32];
uint64_t kernel_get_ucred_authid(pid_t pid) { return pid == CRED_PID ? AUTHID_SHELLCORE : g_authid; }
int32_t kernel_set_ucred_authid(pid_t pid, uint64_t authid) { if (pid == getpid()) g_authid = authid; return 0; }
int32_t kernel_get_ucred_caps(pid_t pid, uint8_t caps[16]) {
    if (pid == CRED_PID) memset(caps, 0xEE, 16); else memcpy(caps, g_caps, 16); return 0;
}
int32_t kernel_set_ucred_caps(pid_t pid, const uint8_t caps[16]) { if (pid == getpid()) memcpy(g_caps, caps, 16); return 0; }
int32_t kernel_get_ucred_attrs(pid_t pid, uint8_t attrs[32]) {
    if (pid == CRED_PID) memset(attrs, 0xDD, 32); else memcpy(attrs, g_attrs, 32); return 0;
}
int32_t kernel_set_ucred_attrs(pid_t pid, const uint8_t attrs[32]) { if (pid == getpid()) memcpy(g_attrs, attrs, 32); return 0; }
static int find_pid_by_authid(uint64_t want, int maxpid) { (void)maxpid; return want == AUTHID_SHELLCORE ? CRED_PID : 0; }

/* the appmeta folder as the installer leaves it */
static void mkdirs(const char *p) {
    char b[1200]; snprintf(b, sizeof(b), "%s", p);
    for (char *c = b + 1; *c; c++) if (*c == '/') { *c = 0; mkdir(b, 0777); *c = '/'; }
    mkdir(b, 0777);
}
static void put_n(const char *path, const char *data, size_t n) {
    FILE *f = fopen(path, "wb");
    if (!f) { printf("FAIL: the harness could not write %s\n", path); fails++; return; }
    if (n) fwrite(data, 1, n, f);
    fclose(f);
}
static void put_size(const char *path, size_t n) { char *b = calloc(1, n ? n : 1); put_n(path, b, n); free(b); }
#define PARAM_FMT "{\n  \"applicationCategoryType\": 65536,\n  \"contentId\": \"IV0000-PKGM00001_00-PKGMUTANTSHOP001\",\n" \
                  "  \"contentVersion\": \"%s\",\n  \"deeplinkUri\": \"http://127.0.0.1:8710/\",\n" \
                  "  \"masterVersion\": \"01.00\",\n  \"titleId\": \"PKGM00001\"\n}\n"
static void param_write(const char *cver) {
    char b[700]; int n = snprintf(b, sizeof(b), PARAM_FMT, cver);
    put_n(TILE_META_DIR "/param.json", b, (size_t)n);
}
static void tile_make(const char *cver) {
    mkdirs(TILE_META_DIR);
    param_write(cver);
    put_size(TILE_META_DIR "/icon0.png", 1000);
    put_size(TILE_META_DIR "/icon0.dds", 500);
}
static void tile_wipe(void) {
    char c[1400]; snprintf(c, sizeof(c), "rm -rf '%s'", TILE_META_DIR);
    if (system(c) != 0) { printf("FAIL: the harness could not remove the tile folder\n"); fails++; }
}
static int exists(const char *p) { struct stat st; return stat(p, &st) == 0; }
static long long fsize(const char *p) { struct stat st; return stat(p, &st) == 0 ? (long long)st.st_size : -1; }
/* param.json's facts, to say "the tile was not touched" */
static void pfacts(long long f[4]) {
    struct stat st; memset(f, 0, 4 * sizeof(long long));
    if (stat(TILE_META_DIR "/param.json", &st) != 0) { f[0] = -1; return; }
    f[0] = (long long)st.st_size; f[1] = (long long)st.st_mtim.tv_sec; f[2] = (long long)st.st_mtim.tv_nsec;
    f[3] = (long long)st.st_ino;
}
static int pfacts_same(const long long a[4]) { long long b[4]; pfacts(b); return !memcmp(a, b, 4 * sizeof(long long)); }

/* THE CONSOLE'S DOWNLOAD LIST: one of the databases this test made (FIXDIR/<name>.db) put where the console keeps its
   own, or none at all for "none" */
static void bgft_use(const char *name) {
    char src[700];
    mkdirs(ROOTDIR "/system_data/priv/mms");
    unlink(BGFT_DB_PATH);
    if (!strcmp(name, "none")) return;
    snprintf(src, sizeof(src), "%s/%s.db", FIXDIR, name);
    FILE *i = fopen(src, "rb"), *o = fopen(BGFT_DB_PATH, "wb");
    if (!i || !o) {
        printf("FAIL: the harness could not put the download list %s in place\n", name); fails++;
        if (i) fclose(i);
        if (o) fclose(o);
        return;
    }
    char b[16384]; size_t n;
    while ((n = fread(b, 1, sizeof(b), i)) > 0) fwrite(b, 1, n, o);
    fclose(i); fclose(o);
}

/* param.json's times set to `m` (both), so a mode can change one fact and leave the time as it was */
static void param_times(const char *path, struct timespec m) {
    struct timespec ts[2]; ts[0] = m; ts[1] = m;
    if (utimensat(AT_FDCWD, path, ts, 0) != 0) { printf("FAIL: the harness could not set the times of %s\n", path); fails++; }
}

/* THE INSTALLER: what sceAppInstUtilAppInstallPkg leaves, by mode - held at a gate when a check needs to act while it
   runs (the driver releases it; three seconds at most). The last five each change ONE fact of param.json and keep
   every other: its inode (the same bytes and times in a new file), its contentVersion (the same size and times), its
   time in nanoseconds, its time in seconds, its size (the same version and times). */
enum { INST_CREATE, INST_REWRITE, INST_NOCHANGE, INST_FAIL, INST_INODE, INST_CVER, INST_MNS, INST_SECS, INST_SIZE };
static volatile int g_inst_mode = INST_CREATE, g_inst_calls, g_inst_entered, g_inst_done, g_inst_gate, g_inst_release;
static volatile uint64_t g_inst_saw_authid;
static char g_inst_path[700];
static int install_pkg_local(const char *path, char *cid_out, size_t cid_sz) {
    __sync_fetch_and_add(&g_inst_calls, 1);
    snprintf(g_inst_path, sizeof(g_inst_path), "%s", path);
    g_inst_saw_authid = g_authid;
    g_inst_entered = 1;
    if (g_inst_gate) for (int i = 0; i < 300 && !g_inst_release; i++) usleep(10000);
    int rc = 0;
    if (g_inst_mode == INST_CREATE) tile_make("01.000.000");
    else if (g_inst_mode == INST_REWRITE) param_write("01.000.001");
    else if (g_inst_mode == INST_FAIL) rc = (int)0x80A40029u;
    else if (g_inst_mode >= INST_INODE) {
        static const char P[] = TILE_META_DIR "/param.json", PN[] = TILE_META_DIR "/param.json.new";
        struct stat st;
        char b[2048];
        size_t n = 0;
        FILE *f = fopen(P, "rb");
        if (f) { n = fread(b, 1, sizeof(b) - 1, f); fclose(f); }
        if (!f || stat(P, &st) != 0) { printf("FAIL: the harness found no param.json to change\n"); fails++; }
        else {
            struct timespec m = st.st_mtim;
            if (g_inst_mode == INST_INODE) { put_n(PN, b, n); param_times(PN, m); rename(PN, P); }
            else if (g_inst_mode == INST_CVER) { param_write("01.000.009"); param_times(P, m); }
            else if (g_inst_mode == INST_MNS) {
                put_n(P, b, n); m.tv_nsec = m.tv_nsec >= 500000000 ? m.tv_nsec - 1000 : m.tv_nsec + 1000; param_times(P, m);
            }
            else if (g_inst_mode == INST_SECS) { put_n(P, b, n); m.tv_sec += 7; param_times(P, m); }
            else { b[n] = ' '; put_n(P, b, n + 1); param_times(P, m); }
        }
    }
    if (cid_out && cid_sz) snprintf(cid_out, cid_sz, "%s", rc ? "" : "IV0000-PKGM00001_00-PKGMUTANTSHOP001");
    g_inst_done = 1;
    return rc;
}
static void gate_on(void) { g_inst_entered = 0; g_inst_done = 0; g_inst_release = 0; g_inst_gate = 1; }
static void gate_off(void) { g_inst_gate = 0; g_inst_release = 1; g_inst_entered = 0; g_inst_done = 0; }
static int wait_flag(volatile int *f, int ms) { for (int i = 0; i < ms / 5; i++) { if (*f) return 1; usleep(5000); } return *f; }

/* the request header the accept loop hands handle_post (g_post_req): a GET never has one */
static const char *g_post_req;
#define REQ_MARKED   "POST /api/tile/install HTTP/1.1\r\nHost: 127.0.0.1:8710\r\nX-PMS-Request: 1\r\n\r\n"
#define REQ_UNMARKED "POST /api/tile/install HTTP/1.1\r\nHost: 127.0.0.1:8710\r\n\r\n"
#define REQ_MARK0    "POST /api/tile/install HTTP/1.1\r\nHost: 127.0.0.1:8710\r\nX-PMS-Request: 0\r\n\r\n"

/* the console's waits, a two-hundredth as long */
static unsigned test_sleep(unsigned s) { usleep(s * 5000); return 0; }
#define sleep(s) test_sleep(s)
'''

DRIVER = r'''
#undef sleep
/* handle()'s tile dispatch, lifted whole */
static void get_tile(int fd, const char *rawpath) {
    char path[1024];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *qs = strchr(path, '?');
    if (qs) *qs = 0;
@@GET@@
    send_status(fd, "404 Not Found", "application/json", "{\"ok\":false,\"error\":\"not the tile route\"}");
}
/* handle_post()'s tile block, lifted whole */
static void post_tile(int fd, const char *rawpath) {
    char path[1024];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *qs = strchr(path, '?');
    if (qs) *qs = 0;
@@POST@@
    send_json(fd, "{\"ok\":false,\"error\":\"not supported on console\"}");
}
static void get(const char *raw) { g_post_req = NULL; get_tile(1, raw); }
static void post(const char *req, const char *raw) { g_post_req = req; post_tile(1, raw); g_post_req = NULL; }
static void reply_out(const char *tag) { printf("REPLY\t%s\t%s\t%s\n", tag, g_status, g_reply ? g_reply : ""); fflush(stdout); }
/* the worker the route started has ended, and no install of the tile holds the lock */
static int tile_idle_wait(int ms) {
    for (int i = 0; i < ms / 5; i++) {
        pthread_mutex_lock(&g_tile_state_lock);
        int w = g_tile.worker || g_tile.busy;
        pthread_mutex_unlock(&g_tile_state_lock);
        if (!w) return 1;
        usleep(5000);
    }
    return 0;
}
/* the boot's own call, on a thread of its own as payload_bootstrap makes it */
static char g_boot_detail[300];
static int g_boot_rc = 12345;
static void *boot_like(void *a) { (void)a; g_boot_rc = tile_install(0, g_boot_detail, sizeof(g_boot_detail)); return NULL; }
static int creds_back(void) {
    uint8_t c[16], a[32]; memset(c, 0x11, 16); memset(a, 0x22, 32);
    return g_authid == AUTHID_OURS && !memcmp(g_caps, c, 16) && !memcmp(g_attrs, a, 32);
}
/* the real reader on one of this test's download lists: what it answers, and the title it names */
static void bgft_case(const char *name, int want_rc, const char *want_tid, const char *why) {
    char tid[48] = "untouched", what[400];
    bgft_use(name);
    int rc = bgft_unfinished(tid, sizeof(tid));
    snprintf(what, sizeof(what), "download list '%s' (%s): bgft_unfinished answers %d%s%s - it answered %d '%s'",
             name, why, want_rc, want_tid[0] ? " naming " : "", want_tid, rc, tid);
    ok(rc == want_rc && !strcmp(tid, want_tid), what);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    mkdirs(ROOTDIR "/data");
    mkdirs(ROOTDIR "/user/appmeta");
    bgft_use("idle");                  /* a console whose own download list holds nothing unfinished */
    memset(g_caps, 0x11, 16); memset(g_attrs, 0x22, 32);
    tb_tile_pkg[0] = 0x7F; tb_tile_pkg[1] = 'F'; tb_tile_pkg[2] = 'I'; tb_tile_pkg[3] = 'H';
    long long f0[4];
    char what[400];

    /* ---- the change rule, field by field ---- */
    {
        tile_meta_t a, b, none;
        memset(&a, 0, sizeof(a)); memset(&none, 0, sizeof(none));
        a.have = 1; a.size = 1267; a.mtime = 100; a.mns = 5; a.ino = 42; snprintf(a.cver, sizeof(a.cver), "01.000.000");
        b = a; ok(!tile_meta_changed(&a, &b), "change rule: the same param.json is no change");
        b = a; b.size++; ok(tile_meta_changed(&a, &b), "change rule: another size is a change");
        b = a; b.mtime++; ok(tile_meta_changed(&a, &b), "change rule: another time (seconds) is a change");
        b = a; b.mns++; ok(tile_meta_changed(&a, &b), "change rule: another time (nanoseconds) is a change");
        b = a; b.ino++; ok(tile_meta_changed(&a, &b), "change rule: another inode (the file was replaced) is a change");
        b = a; snprintf(b.cver, sizeof(b.cver), "01.000.001"); ok(tile_meta_changed(&a, &b), "change rule: another contentVersion is a change");
        /* gone reads as tile_meta_read leaves it: every field zero, so every field differs from before */
        ok(!tile_meta_changed(&a, &none), "change rule: a param.json that went away is never a new tile");
        ok(tile_meta_changed(&none, &a), "change rule: there now and not before is a change (a forced install of a missing tile)");
        ok(!tile_meta_changed(&none, &none), "change rule: not there before and not there now is none");
    }

    /* ---- the route table: the install route is one that changes state, the status route is not ---- */
    ok(route_changes_state("/api/tile/install?force=1", 0) == 1,
       "route table: GET /api/tile/install changes state (the Sec-Fetch and opaque-origin gate holds it)");
    ok(route_changes_state("/api/tile/install?force=1", 1) == 1, "route table: ...and so does its POST");
    ok(route_changes_state("/api/tile/status", 0) == 0, "route table: /api/tile/status changes nothing (the positive control)");

    /* ---- the console's own download list, read by the real reader (the companion's rule: the newest row per
       title by last_updated then rowid; finished 1026/1036, failed 1021-1023, anything else still running) ---- */
    bgft_case("idle", 0, "", "finished, failed, a finished task after a running one, a task no title owns, a row on overflow pages");
    bgft_case("running", 1, "PPSA01009", "a title still downloading or installing (1009)");
    bgft_case("taken", 1, "PPSA01007", "a task the console has just taken (1007)");
    bgft_case("queued", 1, "PPSA01000", "a queued task with nothing moved yet (1000) - one that may never start still holds the queue");
    bgft_case("newer-unfinished", 1, "CUSA02000", "a title finished once and installing again");
    bgft_case("older-later-row", 1, "CUSA03000", "a later row with an OLDER last_updated is not the newest");
    bgft_case("tie", 1, "CUSA04000", "two rows with one last_updated: the later row is the newest");
    bgft_case("int-order", 1, "CUSA05000", "last_updated as numbers: 10 is newer than 9");
    bgft_case("null-first", 1, "CUSA06000", "a row with no last_updated is older than any");
    bgft_case("num-before-text", 1, "CUSA07000", "a number is older than any text, as SQLite orders them");
    bgft_case("status-text", 0, "", "a status kept as text reads as its number");
    bgft_case("status-null", 1, "CUSA08000", "a task with no status is not a finished one - the companion's rule");
    bgft_case("many", 1, "T01000", "1001 titles over several pages: the last one is read");
    bgft_case("none", -1, "", "no download list at all");
    bgft_case("garbage", -1, "", "a file that is not a database");
    bgft_case("no-table", -1, "", "a database with no tbl_downloads");
    bgft_case("no-status", -1, "", "tbl_downloads with no status column");
    bgft_case("no-lu", -1, "", "tbl_downloads with no last_updated column");
    bgft_case("no-tid", -1, "", "tbl_downloads with no title_id column");
    bgft_case("too-many", -1, "", "more titles than the reader holds - never a shortened list");
    bgft_case("long-tid", -1, "", "a title longer than the reader holds - never a shortened one");
    bgft_case("long-lu", -1, "", "a last_updated longer than the reader holds");
    bgft_use("idle");

    /* ---- status: a tile that is there ---- */
    tile_make("01.000.000");
    snprintf(g_tile_log, sizeof(g_tile_log), "%s", BOOT_LOG);
    get("/api/tile/status");
    ok(!strcmp(g_status, "200 OK"), "status (registered): answered 200");
    reply_out("status-registered");
    printf("FACT\tparam_size\t%lld\n", fsize(TILE_META_DIR "/param.json"));
    /* ...20 file names of 250 characters, then 60, then a name with a quote and a backslash */
    {
        char nm[300], p[1400];
        for (int i = 0; i < 60; i++) {
            snprintf(nm, sizeof(nm), "L%03d-%0245d", i, 0);
            snprintf(p, sizeof(p), "%s/%s", TILE_META_DIR, nm);
            put_size(p, (size_t)(7 + i));
            if (i == 19) { get("/api/tile/status"); reply_out("status-20-long"); }
        }
        get("/api/tile/status");
        reply_out("status-60-long");
        for (int i = 0; i < 60; i++) {
            snprintf(nm, sizeof(nm), "L%03d-%0245d", i, 0);
            snprintf(p, sizeof(p), "%s/%s", TILE_META_DIR, nm);
            unlink(p);
        }
        snprintf(p, sizeof(p), "%s/%s", TILE_META_DIR, ODD_NAME);
        put_size(p, 3);
        get("/api/tile/status");
        reply_out("status-odd-name");
        unlink(p);
    }
    /* ---- contentVersion is printable ASCII, read up to the first byte that is not ---- */
    param_write("01.0\001X");
    get("/api/tile/status");
    reply_out("status-cver-ctrl");
    param_write("01.0\303\251X");
    get("/api/tile/status");
    reply_out("status-cver-utf8");
    /* ---- status: no tile ---- */
    tile_wipe();
    get("/api/tile/status");
    ok(!strcmp(g_status, "200 OK"), "status (missing): answered 200");
    reply_out("status-missing");

    /* ---- a GET never forces ---- */
    tile_make("01.000.000");
    pfacts(f0);
    int c0 = g_inst_calls;
    get("/api/tile/install?force=1");
    reply_out("get-force");
    ok(!strcmp(g_status, "405 Method Not Allowed") && has(g_reply, "\"post_only\"") && g_inst_calls == c0 && pfacts_same(f0),
       "GET ?force=1 is refused (405 post_only): the installer was not called and the tile was not touched");
    get("/api/tile/install?force=2");
    ok(!strcmp(g_status, "405 Method Not Allowed") && g_inst_calls == c0 && pfacts_same(f0),
       "GET ?force=2 is refused (405) as well - any force a number gives");
    tile_wipe();
    get("/api/tile/install?force=1");
    reply_out("get-force-missing");
    ok(!strcmp(g_status, "405 Method Not Allowed") && g_inst_calls == c0 && !exists(TILE_META_DIR "/param.json"),
       "GET ?force=1 on a missing tile is refused (405) too - force is never a GET's, nothing installed");
    tile_make("01.000.000");
    pfacts(f0);
    get("/api/tile/install?force=0");
    reply_out("get-force0");
    ok(g_reply && !strcmp(g_reply, OLD_REGISTERED) && g_inst_calls == c0,
       "GET ?force=0 is the plain install: a tile that is there gets the answer it always had");
    get("/api/tile/install");
    ok(!strcmp(g_status, "200 OK") && g_reply && !strcmp(g_reply, OLD_REGISTERED) && g_inst_calls == c0 && pfacts_same(f0),
       "GET install of a tile that is there: the answer it has always had, byte for byte, and no install");

    /* ---- a POST without the page's mark changes nothing ---- */
    {
        static const char *const REQS[3] = { NULL, REQ_UNMARKED, REQ_MARK0 };
        static const char *const REQN[3] = { "with no request header (what a GET-served route sees)",
                                             "without X-PMS-Request", "with X-PMS-Request: 0" };
        static const char *const TAGS[3] = { "post-noreq", "post-unmarked", "post-mark0" };
        for (int k = 0; k < 3; k++) {
            post(REQS[k], "/api/tile/install?force=1");
            reply_out(TAGS[k]);
            snprintf(what, sizeof(what), "POST ?force=1 %s is refused (403 missing_request_header), the installer not called", REQN[k]);
            ok(!strcmp(g_status, "403 Forbidden") && has(g_reply, "missing_request_header") && g_inst_calls == c0 &&
               pfacts_same(f0), what);
        }
        post(REQ_UNMARKED, "/api/tile/install");
        ok(!strcmp(g_status, "403 Forbidden") && has(g_reply, "missing_request_header") && g_inst_calls == c0,
           "an unmarked POST without force is refused too - the POST is the page's own");
    }

    /* ---- a marked forced POST while the console is busy ---- */
    {
        static const char *const TAG[6] = { "busy-download", "busy-dl-install", "busy-install", "busy-handover",
                                            "busy-move", "busy-upload" };
        static const char *const WORD[6] = { "A download is running", "A download is running", "An install is running",
                                             "handed to the console", "moved between drives", "being sent to the console" };
        static const char *const WHAT[6] = { "a download runs", "the download job is installing", "an install runs",
                                             "an install is being handed to the console",
                                             "a game is being moved between drives", "a file is being sent to the console" };
        for (int k = 0; k < 6; k++) {
            if (k == 0) g_job.state = JOB_DOWNLOAD;
            if (k == 1) g_job.state = JOB_INSTALL;
            if (k == 2) g_linst.active = 1;
            if (k == 3) g_spawn_live = 1;
            if (k == 4) g_moving = 1;
            if (k == 5) g_uploads = 1;              /* ONE upload is an upload */
            post(REQ_MARKED, "/api/tile/install?force=1");
            reply_out(TAG[k]);
            snprintf(what, sizeof(what), "POST ?force=1 while %s is refused (409 busy) and says so - the installer not called", WHAT[k]);
            ok(!strcmp(g_status, "409 Conflict") && has(g_reply, "\"busy\"") && has(g_reply, WORD[k]) &&
               g_inst_calls == c0 && pfacts_same(f0), what);
            g_job.state = JOB_IDLE; g_linst.active = 0; g_spawn_live = 0; g_moving = 0; g_uploads = 0;
        }
    }

    /* ---- ...and while the CONSOLE is still installing: once its installer has accepted a package every fact above is
       idle again, and only its own download list knows ---- */
    bgft_use("running");
    post(REQ_MARKED, "/api/tile/install?force=1");
    reply_out("busy-bgft");
    ok(!strcmp(g_status, "409 Conflict") && has(g_reply, "\"busy\"") && has(g_reply, "PPSA01009") && g_inst_calls == c0 &&
       pfacts_same(f0),
       "POST ?force=1 while the console's own download list holds an unfinished task is refused (409 busy), naming it - the installer not called");
    bgft_use("none");
    post(REQ_MARKED, "/api/tile/install?force=1");
    reply_out("cant-tell");
    ok(!strcmp(g_status, "503 Service Unavailable") && has(g_reply, "\"cannot_tell\"") && g_inst_calls == c0 && pfacts_same(f0),
       "POST ?force=1 when the console's download list cannot be read is refused (503 cannot_tell) - never read as idle");
    bgft_use("garbage");
    post(REQ_MARKED, "/api/tile/install?force=1");
    ok(!strcmp(g_status, "503 Service Unavailable") && has(g_reply, "\"cannot_tell\"") && g_inst_calls == c0 && pfacts_same(f0),
       "POST ?force=1 when the download list is not a database is refused (503 cannot_tell) as well");
    bgft_use("idle");

    /* ---- a marked forced POST on an idle console: started on a worker, judged by what changed ---- */
    g_inst_mode = INST_REWRITE;
    gate_on();
    c0 = g_inst_calls;
    post(REQ_MARKED, "/api/tile/install?force=1");
    {
        int done_at_reply = g_inst_done;
        reply_out("post-force-started");
        ok(!strcmp(g_status, "200 OK") && has(g_reply, "\"started\":true") && has(g_reply, "\"forced\":true") && !done_at_reply,
           "a marked POST ?force=1 on an idle console is started on a worker and answered at once - the installer had not finished");
    }
    ok(wait_flag(&g_inst_entered, 3000), "the forced install reached the installer");
    get("/api/tile/status");
    reply_out("status-installing");
    ok(has(g_reply, "\"installing\":true"), "status: installing while the worker runs");
    post(REQ_MARKED, "/api/tile/install?force=1");
    reply_out("post-force-again");
    ok(!strcmp(g_status, "409 Conflict") && has(g_reply, "\"busy\"") && g_inst_calls == c0 + 1,
       "a second forced POST while the first is installing is refused (409 busy)");
    g_inst_release = 1;
    ok(tile_idle_wait(5000), "the forced install's worker ended");
    get("/api/tile/status");
    reply_out("status-after-force");
    ok(g_inst_calls == c0 + 1, "the installer ran once for one forced press");
    ok(g_inst_saw_authid == AUTHID_SHELLCORE && creds_back(),
       "the installer was called with ShellCore's credentials, and ours were put back");
    ok(!strcmp(g_inst_path, TILE_PKG_INSTALL) && fsize(TILE_PKG_DISK) == (long long)sizeof(tb_tile_pkg),
       "the package was staged whole and the installer handed the path ShellCore sees (/user/data/...)");

    /* ...accepted by the installer, and nothing changed */
    gate_off();
    g_inst_mode = INST_NOCHANGE;
    c0 = g_inst_calls;
    post(REQ_MARKED, "/api/tile/install?force=1");
    ok(!strcmp(g_status, "200 OK") && has(g_reply, "\"started\":true"), "a forced POST is started again once the first has ended");
    ok(tile_idle_wait(5000), "...and its worker ended");
    get("/api/tile/status");
    reply_out("status-after-nochange");
    ok(g_inst_calls == c0 + 1 && has(g_reply, "changed=no") && has(g_reply, "\"rc\":-5"),
       "a forced install the installer accepted but that changed nothing says so: ok false, rc -5, changed=no");
    /* ...refused by the installer */
    g_inst_mode = INST_FAIL;
    post(REQ_MARKED, "/api/tile/install?force=1");
    ok(tile_idle_wait(5000), "a refused forced install's worker ended");
    get("/api/tile/status");
    reply_out("status-after-fail");

    /* ---- ONE fact of param.json changed on disk, each read by tile_meta_read itself ---- */
    {
        static const int MODE[5] = { INST_INODE, INST_CVER, INST_MNS, INST_SECS, INST_SIZE };
        static const char *const FACT[5] = { "its inode (the same bytes and times in a new file)",
                                             "its contentVersion (the same size and times)", "its time in nanoseconds",
                                             "its time in seconds", "its size (the same version and times)" };
        for (int k = 0; k < 5; k++) {
            tile_make("01.000.000");
            g_inst_mode = MODE[k];
            c0 = g_inst_calls;
            post(REQ_MARKED, "/api/tile/install?force=1");
            int started = !strcmp(g_status, "200 OK") && has(g_reply, "\"started\":true");
            int ended = tile_idle_wait(5000);
            get("/api/tile/status");
            snprintf(what, sizeof(what), "a forced install that changed only %s is a change: ok, changed=yes", FACT[k]);
            ok(started && ended && g_inst_calls == c0 + 1 && has(g_reply, "\"ok\":true,\"rc\":0") && has(g_reply, "changed=yes"),
               what);
        }
    }

    /* ---- the worker looks again just before the installer: a hand-over the accept loop took after the route's own
       look (the route sees nothing, the worker's look sees it) ---- */
    tile_make("01.000.000");
    pfacts(f0);
    g_inst_mode = INST_REWRITE;
    c0 = g_inst_calls;
    g_spawn_live_from = g_spawn_calls + 2;
    post(REQ_MARKED, "/api/tile/install?force=1");
    {
        int started = !strcmp(g_status, "200 OK") && has(g_reply, "\"started\":true");
        int ended = tile_idle_wait(5000);
        g_spawn_live_from = 0;
        get("/api/tile/status");
        reply_out("status-after-recheck");
        ok(started && ended && g_inst_calls == c0 && pfacts_same(f0) && has(g_reply, "\"rc\":-7") &&
           has(g_reply, "handed to the console"),
           "a forced install the route let through looks again before the installer: a hand-over begun since stops it (rc -7), the installer not called");
    }

    /* ---- GET install of a missing tile: on a worker, answered at once, one install ---- */
    tile_wipe();
    g_inst_mode = INST_CREATE;
    gate_on();
    c0 = g_inst_calls;
    get("/api/tile/install");
    {
        int done_at_reply = g_inst_done;
        reply_out("get-missing-started");
        ok(!strcmp(g_status, "200 OK") && has(g_reply, "\"started\":true") && !done_at_reply,
           "GET install of a missing tile is started on a worker and answered at once - the installer had not finished");
    }
    ok(wait_flag(&g_inst_entered, 3000), "the missing tile's install reached the installer");
    get("/api/tile/install");
    reply_out("get-missing-again");
    ok(!strcmp(g_status, "200 OK") && has(g_reply, "\"started\":false") && g_inst_calls == c0 + 1,
       "a second GET while the tile is being put back starts nothing");
    g_inst_release = 1;
    ok(tile_idle_wait(5000), "the missing tile's worker ended");
    get("/api/tile/status");
    reply_out("status-after-missing");
    ok(exists(TILE_META_DIR "/param.json") && g_inst_calls == c0 + 1 && creds_back(), "the missing tile was put back, by one install");

    /* ---- the boot's install of a missing tile and the route's are one install ---- */
    tile_wipe();
    gate_on();
    c0 = g_inst_calls;
    get("/api/tile/install");
    ok(wait_flag(&g_inst_entered, 3000), "the route's install reached the installer (the boot comes next)");
    {
        pthread_t bt;
        g_boot_rc = 12345; g_boot_detail[0] = 0;
        pthread_create(&bt, NULL, boot_like, NULL);
        /* a boot that does not wait its turn reaches the installer now - give it the chance */
        for (int i = 0; i < 30 && g_inst_calls < c0 + 2; i++) usleep(10000);
        g_inst_release = 1;
        pthread_join(bt, NULL);
    }
    ok(tile_idle_wait(5000), "both ended");
    ok(g_inst_calls == c0 + 1 && g_boot_rc == 0 && !strcmp(g_boot_detail, "already registered"),
       "the boot's install of a missing tile and the route's are one install - the second finds the tile there");

    /* ---- a forced install never waits behind another one ---- */
    tile_wipe();
    gate_on();
    c0 = g_inst_calls;
    get("/api/tile/install");
    ok(wait_flag(&g_inst_entered, 3000), "an install holds the installer (the forced call comes next)");
    {
        char d[300] = {0};
        int rc = tile_install(1, d, sizeof(d));
        ok(rc == -6 && has(d, "another install of the tile is running") && g_inst_calls == c0 + 1,
           "a forced install never waits behind another one: -6, nothing done");
    }
    g_inst_release = 1;
    ok(tile_idle_wait(5000), "the install it did not wait for ended");

    /* ---- a forced POST while the BOOT is putting the tile back ---- */
    tile_wipe();
    gate_on();
    c0 = g_inst_calls;
    {
        pthread_t bt;
        g_boot_rc = 12345;
        pthread_create(&bt, NULL, boot_like, NULL);
        ok(wait_flag(&g_inst_entered, 3000), "the boot's install reached the installer");
        post(REQ_MARKED, "/api/tile/install?force=1");
        reply_out("post-force-while-boot");
        ok(!strcmp(g_status, "409 Conflict") && has(g_reply, "\"busy\"") && g_inst_calls == c0 + 1,
           "a forced POST while the boot is putting the tile back is refused (409 busy)");
        get("/api/tile/status");
        ok(has(g_reply, "\"installing\":true"), "status: installing while the boot's install runs");
        g_inst_release = 1;
        pthread_join(bt, NULL);
        ok(g_boot_rc == 0 && exists(TILE_META_DIR "/param.json"), "the boot's install went on and put the tile back");
    }
    gate_off();
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def _block(text, head, owner_text, what):
    """`head` and the lines up to the brace that closes it at the same indent, from `owner_text`."""
    hl = owner_text.split("\n")
    first = [i for i, ln in enumerate(hl) if ln.strip() == head]
    if len(first) != 1:
        return None, "%s was not found (or found twice) - %d" % (what, len(first))
    ind = hl[first[0]][:len(hl[first[0]]) - len(hl[first[0]].lstrip())]
    end = next((j for j in range(first[0] + 1, len(hl)) if hl[j].rstrip() == ind + "}"), None)
    if end is None:
        return None, "%s does not end the way this test reads it" % what
    return "\n".join(hl[first[0]:end + 1]), ""


def files_room(text):
    """TILE_FILES_JSON as server.c defines it (None when it does not)."""
    m = re.search(r"^#define\s+TILE_FILES_JSON\s+(\d+)\b", text, flags=re.M)
    return int(m.group(1)) if m else None


def _offset(lines, i):
    """Where line i starts in the text the lines were split from."""
    return sum(len(ln) + 1 for ln in lines[:i])


def sqmini_and_bgft(text, lines):
    """(the sqmini block, the download-list block, why they could not be found)."""
    start = next((i for i, ln in enumerate(lines) if SQMINI_MARK in ln and "read-only" in ln), None)
    if start is None:
        return None, None, "the sqmini block was not found in server.c"
    while start > 0 and not lines[start].startswith("/* ---"):
        start -= 1
    col = defn(lines, "sq_col_index")
    a = _offset(lines, start)
    b = text.find(col, a) if col else -1
    if b < 0:
        return None, None, "sqmini does not end with sq_col_index the way this test reads it"
    sq = text[a:b + len(col)]
    g = text.find(BGFT_FIRST)
    un = defn(lines, "bgft_unfinished")
    e = text.find(un, g) if (un and g >= 0) else -1
    if e < 0:
        return None, None, "the download-list block (from %r to the end of bgft_unfinished) was not found" % BGFT_FIRST
    return sq, text[g:e + len(un)], ""


def lift(text, lines):
    """(program text, source faults, why it could not be built)."""
    parts = []
    for fn in HELPERS:
        t = defn(lines, fn)
        if t is None:
            return None, [], "%s was not found in server.c" % fn
        parts.append(t)
    sq, bgft, why = sqmini_and_bgft(text, lines)
    if sq is None:
        return None, [], why
    parts += [sq, bgft]
    a = text.find(BLOCK_FIRST)
    b = text.find(BLOCK_END, a) if a >= 0 else -1
    if a < 0 or b < 0:
        return None, [], "the tile block (from %r to %r) was not found in server.c" % (BLOCK_FIRST, BLOCK_END)
    block = text[a:b]
    for need in ("static int tile_install(", "static void tile_route(", "static void tile_status_reply(",
                 "static int tile_force_blocker(char *out, size_t osz) {", "static int tile_meta_changed("):
        if need not in block:
            return None, [], "the tile block has no %s - it is not the block this test reads" % need
    hg = text.split(HANDLE_SIG, 1)
    if len(hg) != 2:
        return None, [], "handle() was not found in server.c"
    handle_body = hg[1].split("\n}\n", 1)[0]
    get_blk, why = _block(text, GET_HEAD, handle_body, "handle()'s tile dispatch")
    if get_blk is None:
        return None, [], why
    hp = defn(lines, "handle_post")
    if hp is None:
        return None, [], "handle_post was not found in server.c"
    post_blk, why = _block(text, POST_HEAD, hp, "handle_post()'s tile block")
    if post_blk is None:
        return None, [], why
    # SOURCE FACTS: every GET reaches the tile code unmarked, only handle_post's gated block passes 1, and the boot
    # puts back a missing tile only (never forced)
    faults = []
    code_handle = re.sub(r"/\*.*?\*/", "", handle_body, flags=re.S)
    calls_h = re.findall(r"\btile_route\s*\(([^)]*)\)", code_handle)
    if calls_h != ["fd, rawpath, 0"] or re.search(r"\btile_install\s*\(", code_handle):
        faults.append("handle() hands every GET to tile_route as unmarked and calls no tile_install itself - it has "
                      "tile_route(%s)%s" % ("; ".join(calls_h) or "none",
                                            " and a tile_install(" if re.search(r"\btile_install\s*\(", code_handle)
                                            else ""))
    code_hp = re.sub(r"/\*.*?\*/", "", hp, flags=re.S)
    code_pb = re.sub(r"/\*.*?\*/", "", post_blk, flags=re.S)
    calls_p = re.findall(r"\btile_route\s*\(([^)]*)\)", code_hp)
    if calls_p != ["fd, rawpath, 1"] or re.findall(r"\btile_route\s*\(([^)]*)\)", code_pb) != ["fd, rawpath, 1"] or \
            "pms_request_marked(g_post_req)" not in code_pb:
        faults.append("handle_post() reaches tile_route only from its marked tile block (pms_request_marked) - it has "
                      "tile_route(%s)" % ("; ".join(calls_p) or "none"))
    boot = defn(lines, "payload_bootstrap") or ""
    if re.findall(r"\btile_install\s*\(([^,]*),", re.sub(r"/\*.*?\*/", "", boot, flags=re.S)) != ["0"]:
        faults.append("payload_bootstrap puts back a MISSING tile only: one tile_install(0, ...) and no other")
    prog = (PRELUDE.replace("#define PORT 8710", "#define PORT 8710\n#define BOOT_LOG %s\n#define OLD_REGISTERED %s\n"
                            "#define ODD_NAME %s" % (c_str(BOOT_LOG), c_str(OLD_REGISTERED), c_str(ODD_NAME)))
            + "\n\n".join(parts) + "\n\n" + block + "\n"
            + DRIVER.replace("@@GET@@", get_blk).replace("@@POST@@", post_blk))
    return prog, faults, ""


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


# THE CONSOLE'S DOWNLOAD LISTS, as real SQLite files. tbl_downloads keeps its columns in an order of its own (title_id
# last, status between) behind another table and an index, so the reader finds both by name; last_updated and status
# carry no type, so a number, a text and no value are each kept as they were written. Rows: (title_id, status,
# last_updated[, url]).
DL_COLS = ("id INTEGER PRIMARY KEY, content_id TEXT, last_updated, url TEXT, transferred_total INTEGER, "
           "length_total INTEGER, status, error_code INTEGER, title_id TEXT")
IDLE_ROWS = [("CUSA00001", 1036, "2026-12-01 10:00:00"), ("CUSA00002", 1026, "2026-12-01 10:00:01"),
             ("CUSA00003", 1021, "2026-12-01 10:00:02"), ("CUSA00004", 1022, "2026-12-01 10:00:03"),
             ("CUSA00005", 1023, "2026-12-01 10:00:04"),
             ("PPSA00006", 1009, "2026-12-02 10:00:00"), ("PPSA00006", 1036, "2026-12-02 11:00:00"),
             (None, 1009, "2026-12-03 10:00:00"),
             ("CUSA00011", 1036, "2026-12-04 10:00:00", "http://10.0.0.2:8711/library/" + "p" * 6000)]
LISTS = {
    "idle": IDLE_ROWS,
    "running": IDLE_ROWS + [("PPSA01009", 1009, "2026-12-05 10:00:00")],
    "taken": IDLE_ROWS + [("PPSA01007", 1007, "2026-12-05 10:00:00")],
    "queued": IDLE_ROWS + [("PPSA01000", 1000, "2026-12-05 10:00:00")],
    "newer-unfinished": [("CUSA02000", 1036, "2026-12-01 10:00:00"), ("CUSA02000", 1009, "2026-12-01 11:00:00")],
    "older-later-row": [("CUSA03000", 1009, "2026-12-01 12:00:00"), ("CUSA03000", 1036, "2026-12-01 09:00:00")],
    "tie": [("CUSA04000", 1036, "2026-12-01 10:00:00"), ("CUSA04000", 1009, "2026-12-01 10:00:00")],
    "int-order": [("CUSA05000", 1009, 10), ("CUSA05000", 1036, 9)],
    "null-first": [("CUSA06000", 1009, 5), ("CUSA06000", 1036, None)],
    "num-before-text": [("CUSA07000", 1009, "2026-12-01 10:00:00"), ("CUSA07000", 1036, 3)],
    "status-text": [("CUSA09000", "1036", "2026-12-01 10:00:00"), ("CUSA09001", "1021", "2026-12-01 10:00:00")],
    "status-null": [("CUSA08000", None, "2026-12-01 10:00:00")],
    "many": [("T%05d" % i, 1036, "2026-12-01 10:00:00") for i in range(1000)] + [("T01000", 1009, "2026-12-02")],
    "too-many": [("T%05d" % i, 1036, "2026-12-01 10:00:00") for i in range(1024)] + [("T01024", 1009, "2026-12-02")],
    "long-tid": IDLE_ROWS + [("X" * 60, 1036, "2026-12-05 10:00:00")],
    "long-lu": IDLE_ROWS + [("CUSA09500", 1036, "2026-12-05 10:00:00." + "9" * 40)],
}


def make_lists(d):
    """Every download list the C program reads, into folder d (and a file that is not a database)."""
    import sqlite3
    os.makedirs(d)

    def make(name, cols, rows, table=True):
        con = sqlite3.connect(os.path.join(d, name + ".db"))
        con.execute("CREATE TABLE tbl_other (k TEXT, v TEXT)")
        con.execute("INSERT INTO tbl_other VALUES ('a', 'b')")
        if table:
            con.execute("CREATE TABLE tbl_downloads (%s)" % cols)
            names = [c.strip().split(" ")[0] for c in cols.split(",")]
            if "title_id" in names:
                con.execute("CREATE INDEX idx_dl_tid ON tbl_downloads(title_id)")
            for r in rows:
                vals = {"title_id": r[0], "status": r[1], "last_updated": r[2], "url": r[3] if len(r) > 3 else ""}
                use = [k for k in ("title_id", "status", "last_updated", "url") if k in names]
                con.execute("INSERT INTO tbl_downloads (%s) VALUES (%s)" % (",".join(use), ",".join("?" * len(use))),
                            [vals[k] for k in use])
        con.commit()
        con.close()

    for name, rows in LISTS.items():
        make(name, DL_COLS, rows)
    make("no-table", DL_COLS, [], table=False)
    make("no-status", DL_COLS.replace("status, ", ""), IDLE_ROWS)
    make("no-lu", DL_COLS.replace("last_updated, ", ""), IDLE_ROWS)
    make("no-tid", DL_COLS.replace(", title_id TEXT", ""), IDLE_ROWS)
    io.open(os.path.join(d, "garbage.db"), "wb").write(b"not a database, whatever its name says. " * 20)


def run_c(work, text):
    """Compile and run the program in WSL, its console folders and download lists in WSL's own /tmp. (rc, output)"""
    src = os.path.join(work, "tile_route.c")
    io.open(src, "w", encoding="utf-8", newline="\n").write(text)
    tag = "%d" % os.getpid()
    root, exe, fix = "/tmp/pms-tile-root-" + tag, "/tmp/pms-tile-route-" + tag, "/tmp/pms-tile-fix-" + tag
    cmd = ('rm -rf %s %s && mkdir -p %s && cp -r "%s" %s && '
           'cc -O1 -w -pthread -DROOTDIR=\'"%s"\' -DFIXDIR=\'"%s"\' -o %s "%s" && %s; rc=$?; '
           'rm -rf %s %s %s; exit $rc' % (root, fix, root, wsl_path(os.path.join(work, "fix")), fix, root, fix, exe,
                                          wsl_path(src), exe, root, exe, fix))
    r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, timeout=600)
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


def _keys(d, keys):
    return [k for k in keys if k not in d]


def reply_checks(replies, facts):
    """What each captured reply must say, read as JSON. [failures]"""
    bad = []

    def need(cond, what):
        if not cond:
            bad.append(what)

    def doc(tag):
        if tag not in replies:
            bad.append("the reply %r was never captured" % tag)
            return None, None
        st, body = replies[tag]
        try:
            return st, json.loads(body)
        except ValueError as e:
            bad.append("%s: the reply is not whole JSON (%s): %s" % (tag, e, body[:300]))
            return st, None

    for tag in sorted(replies):            # every reply is whole JSON
        try:
            json.loads(replies[tag][1])
        except ValueError:
            bad.append("%s: the reply is whole JSON - it is not: %s" % (tag, replies[tag][1][:300]))
    st, d = doc("status-registered")
    if d is not None:
        need(not _keys(d, OLD_KEYS + NEW_KEYS), "status (registered): every key it had, and the new ones - missing %s"
             % _keys(d, OLD_KEYS + NEW_KEYS))
        need(d.get("ok") is True and d.get("title_id") == "PKGM00001" and d.get("registered") is True and
             d.get("rc") == 0 and d.get("url") == "http://127.0.0.1:8710/" and d.get("detail") == "registered",
             "status (registered): the keys it always had say what they always said - %r" % {k: d.get(k) for k in OLD_KEYS})
        need(d.get("content_version") == "01.000.000", "status (registered): content_version is read from param.json - %r"
             % d.get("content_version"))
        need(d.get("boot_attempt") == BOOT_LOG, "status (registered): boot_attempt is the boot's own words, whole - %r"
             % d.get("boot_attempt"))
        want = [{"name": "icon0.dds", "size": 500}, {"name": "icon0.png", "size": 1000},
                {"name": "param.json", "size": facts.get("param_size")}]
        need(d.get("files") == want and d.get("files_more") == 0,
             "status (registered): files lists the appmeta folder by name, with sizes, sorted - %r (more %r)"
             % (d.get("files"), d.get("files_more")))
        need(d.get("installing") is False and d.get("last_attempt") is None,
             "status (registered): nothing installing, no attempt from the route yet - %r %r"
             % (d.get("installing"), d.get("last_attempt")))
    st, d = doc("status-20-long")
    if d is not None:
        names = [f.get("name") for f in d.get("files") or []]
        need(len(names) == 23 and d.get("files_more") == 0 and names == sorted(names) and
             all(n in names for n in LONG_NAMES[:20]),
             "status (20 names of 250 characters): every one listed whole - %d listed, %r more" % (len(names), d.get("files_more")))
    st, d = doc("status-60-long")
    if d is not None:
        files = d.get("files") or []
        names = [f.get("name") for f in files]
        real = set(LONG_NAMES) | {"icon0.dds", "icon0.png", "param.json"}
        need(isinstance(d.get("files_more"), int) and len(files) + d.get("files_more") == 63 and len(files) <= 32 and
             all(n in real for n in names) and len(files) >= 20,
             "status (63 entries): each listed name is a real one, whole, and the rest are counted - %d listed, %r more"
             % (len(files), d.get("files_more")))
        # ...inside the room the console gives them (TILE_FILES_JSON, read from the source): the array as the console
        # writes it, compact, with its closing bracket and the string's end
        room = facts.get("files_room")
        size = len(json.dumps(files, separators=(",", ":"), ensure_ascii=False).encode("utf-8")) + 1
        need(isinstance(room, int) and room > 0 and size <= room,
             "status (63 entries): the files array stays inside its room (%r bytes) - it takes %d" % (room, size))
    st, d = doc("status-odd-name")
    if d is not None:
        need(any(f.get("name") == ODD_NAME and f.get("size") == 3 for f in d.get("files") or []),
             "status: a name with a quote and a backslash comes back exactly - %r" % d.get("files"))
    st, d = doc("status-missing")
    if d is not None:
        need(not _keys(d, OLD_KEYS + NEW_KEYS) and d.get("ok") is False and d.get("registered") is False and
             d.get("detail") == "not registered" and d.get("content_version") == "" and d.get("files") == [] and
             d.get("installing") is False,
             "status (missing): ok false, not registered, no contentVersion, no files - %r" % d)
    for tag in ("get-force", "get-force-missing"):
        st, d = doc(tag)
        if d is not None:
            need(st == "405 Method Not Allowed" and d.get("ok") is False and d.get("error") == "post_only" and
                 d.get("title_id") == "PKGM00001" and isinstance(d.get("registered"), bool) and d.get("detail"),
                 "%s: refused 405 post_only, with a sentence - %s %r" % (tag, st, d))
    if "get-force0" in replies:
        need(replies["get-force0"][1] == OLD_REGISTERED, "get-force0: the answer a tile that is there always had - %s"
             % replies["get-force0"][1])
    for tag in ("post-noreq", "post-unmarked", "post-mark0"):
        st, d = doc(tag)
        if d is not None:
            need(st == "403 Forbidden" and d.get("error") == "missing_request_header",
                 "%s: refused 403 missing_request_header - %s %r" % (tag, st, d))
    for tag, word in (("busy-download", "download"), ("busy-dl-install", "download"), ("busy-install", "install"),
                      ("busy-handover", "handed to the console"), ("busy-move", "moved"),
                      ("busy-upload", "sent to the console"), ("post-force-again", "already being installed"),
                      ("post-force-while-boot", "already being installed")):
        st, d = doc(tag)
        if d is not None:
            need(st == "409 Conflict" and d.get("ok") is False and d.get("error") == "busy" and
                 word in (d.get("detail") or ""), "%s: refused 409 busy, saying why (%r) - %s %r" % (tag, word, st, d))
    st, d = doc("busy-bgft")
    if d is not None:
        need(st == "409 Conflict" and d.get("ok") is False and d.get("error") == "busy" and
             "PPSA01009" in (d.get("detail") or "") and "download list" in (d.get("detail") or ""),
             "busy-bgft: refused 409 busy, naming the unfinished title in the console's download list - %s %r" % (st, d))
    st, d = doc("cant-tell")
    if d is not None:
        need(st == "503 Service Unavailable" and d.get("ok") is False and d.get("error") == "cannot_tell" and
             "could not be read" in (d.get("detail") or "") and d.get("title_id") == "PKGM00001",
             "cant-tell: refused 503 cannot_tell, saying the download list could not be read - %s %r" % (st, d))
    for tag in ("status-cver-ctrl", "status-cver-utf8"):
        st, d = doc(tag)
        if d is not None:
            need(d.get("content_version") == "01.0",
                 "%s: contentVersion is printable ASCII, read up to the first byte that is not - %r"
                 % (tag, d.get("content_version")))
    st, d = doc("status-after-recheck")
    if d is not None:
        la = d.get("last_attempt") or {}
        need(d.get("installing") is False and la.get("forced") is True and la.get("ok") is False and la.get("rc") == -7 and
             "handed to the console" in (la.get("detail") or "") and "registered=" not in (la.get("detail") or ""),
             "status after the worker's own look found a hand-over: forced, ok false, rc -7, the reason in words - %r" % la)
    st, d = doc("post-force-started")
    if d is not None:
        need(st == "200 OK" and not _keys(d, OLD_KEYS) and d.get("ok") is True and d.get("started") is True and
             d.get("forced") is True and d.get("installing") is True and d.get("registered") is True,
             "post-force-started: 200, started on a worker, forced, every key the install reply had - %r" % d)
    st, d = doc("status-installing")
    if d is not None:
        need(d.get("installing") is True and d.get("last_attempt") is None,
             "status while the forced install runs: installing, no attempt ended yet - %r" % d)
    st, d = doc("status-after-force")
    if d is not None:
        la = d.get("last_attempt") or {}
        need(d.get("installing") is False and la.get("forced") is True and la.get("ok") is True and la.get("rc") == 0 and
             "changed=yes" in (la.get("detail") or "") and d.get("content_version") == "01.000.001",
             "status after a forced install that changed the tile: ok, changed=yes, the new contentVersion - %r" % d)
    st, d = doc("status-after-nochange")
    if d is not None:
        la = d.get("last_attempt") or {}
        need(la.get("forced") is True and la.get("ok") is False and la.get("rc") == -5 and
             "registered=yes changed=no" in (la.get("detail") or "") and d.get("registered") is True,
             "status after a forced install that changed nothing: ok false, rc -5, registered=yes changed=no - %r" % la)
    st, d = doc("status-after-fail")
    if d is not None:
        la = d.get("last_attempt") or {}
        need(la.get("ok") is False and la.get("rc") == -2136735703 and "rc=0x80A40029" in (la.get("detail") or ""),
             "status after a forced install the installer refused: its code, ok false - %r" % la)
    st, d = doc("get-missing-started")
    if d is not None:
        need(st == "200 OK" and not _keys(d, OLD_KEYS) and d.get("ok") is True and d.get("started") is True and
             d.get("forced") is False and d.get("registered") is False and d.get("installing") is True,
             "get-missing-started: started on a worker, not forced, not registered yet - %r" % d)
    st, d = doc("get-missing-again")
    if d is not None:
        need(d.get("started") is False and d.get("installing") is True, "get-missing-again: nothing started, installing - %r" % d)
    st, d = doc("status-after-missing")
    if d is not None:
        la = d.get("last_attempt") or {}
        need(d.get("registered") is True and la.get("forced") is False and la.get("ok") is True and
             "registered=yes" in (la.get("detail") or "") and "changed=" not in (la.get("detail") or ""),
             "status after the missing tile was put back: registered, and the attempt in the words it always had - %r" % d)
    return bad


def main():
    print("test_tile_route_c")
    if not shutil.which("wsl"):
        print("SKIP: no WSL here - this gate compiles the payload's POSIX code there")
        return 0
    if not os.path.exists(SRC):
        print("  FAIL: %s is missing" % SRC)
        return 1
    text = io.open(SRC, encoding="utf-8", errors="replace").read()
    lines = text.split("\n")
    prog, bad, why = lift(text, lines)
    if prog is None:
        print("  FAIL: " + why)
        print("test_tile_route_c: FAIL (1)")
        return 1
    work = tempfile.mkdtemp(prefix="pms-tile-")
    try:
        make_lists(os.path.join(work, "fix"))
        rc, out = run_c(work, prog)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    if "command not found" in out and "cc" in out:
        print("SKIP: WSL has no C compiler")
        return 0
    lines_out = out.splitlines()
    last = lines_out[-1] if lines_out else ""
    replies, facts = {}, {}
    for ln in lines_out:
        if ln.startswith("REPLY\t"):
            f = ln.split("\t", 3)
            if len(f) == 4:
                replies[f[1]] = (f[2], f[3])
        elif ln.startswith("FACT\t"):
            f = ln.split("\t", 2)
            if len(f) == 3:
                try:
                    facts[f[1]] = int(f[2])
                except ValueError:
                    facts[f[1]] = f[2]
    if rc != 0 or not re.match(r"\d+ check\(s\), 0 failure\(s\)$", last):
        fl = [ln for ln in lines_out if ln.startswith("FAIL")]
        bad.append("the program:\n    " + ("\n    ".join(fl) if fl else out[-3000:].replace("\n", "\n    ")))
    facts["files_room"] = files_room(text)
    bad += reply_checks(replies, facts)
    for b in bad:
        print("  FAIL " + b)
    if bad:
        print("test_tile_route_c: FAIL (%d)" % len(bad))
        return 1
    print("  %s - and %d replies read as JSON: GET never forces, the POST is the page's own, a forced one waits for "
          "nothing else - nor for the console's own download list - and is judged by what changed, the install runs "
          "on a worker, status adds content_version, files, boot_attempt, installing and last_attempt"
          % (last, len(replies)))
    print("test_tile_route_c: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
