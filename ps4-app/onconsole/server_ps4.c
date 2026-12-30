/* PKG MUTANT SHOP - the PS4 on-console payload.
 *
 * WHAT THIS IS. The PS5 half of this app is ps5-app/onconsole/server.c: a payload that serves the
 * shop's web UI and a JSON API on :8710 and installs packages. This is the same idea for a
 * jailbroken PS4 (FW 13.52, GoldHEN). It is a SEPARATE BINARY - a PS5 prospero ELF simply does not
 * run on a PS4 (measured: GoldHEN accepts it, reports "launched successfully", and nothing
 * happens) - but it deliberately speaks THE SAME HTTP API, so the one web UI and the one PC
 * companion drive either console without caring which is on the other end.
 *
 * WHY IT IS A SEPARATE FILE RATHER THAN #ifdefs IN server.c. The PS5 file is shipping, dense, and
 * full of hard-won facts whose comments record what each arrangement cost to learn. Interleaving a
 * second console's kernel work into it is how you break a working app. Nothing here touches it.
 * The one piece borrowed is the SQLite reader, copied verbatim into sqmini.h (see that file).
 *
 * WHAT IS DIFFERENT FROM THE PS5, AND WHY:
 *
 *   Install. The PS5 lane spawns a helper process that calls sceAppInstUtilInstallByPackage,
 *   because on PS5 that call fails from an injected payload. That function DOES NOT EXIST on PS4.
 *   The PS4 route is BGFT: register a download task pointing at the companion's HTTP URL and start
 *   it; the console downloads and installs it itself, with its own progress and its own toasts.
 *   That is the same shape as the PS5 lane from the companion's side - we serve the bytes, the
 *   console pulls them - which is why the API can stay the same. See bgft.h for where every
 *   signature came from; none of it is guessed.
 *
 *   No kernel read/write. GoldHEN injects us into a process it has already jailbroken, so we start
 *   as root - but it provides no kexec syscall, so the SDK's kernel helpers are unavailable (see
 *   sdk-goldhen.patch.py). Everything here is ordinary userland: sockets, libc, and sce* calls.
 *   The consequence is that the cheat/patch engine, which writes another process's memory through
 *   a page-table walk, has NO PS4 equivalent yet and is not pretended at: the routes answer a
 *   plain "not available on this console" rather than silently doing nothing.
 *
 *   No backups/mount lane. A PS4 game is a PKG. There is no ShadowMount, no .ffpfsc, and no
 *   "runs in place from a drive" concept, so none of that exists here.
 *
 * WHAT IT SHARES WITH THE PS5 BUILD: the web UI (same web/ bundle, same generator), the API route
 * names, the file API so the companion can move files over HTTP instead of FTP, the app.db-derived
 * library, the icon server, and the notification style.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <stdint.h>
#include <limits.h>
#include <unistd.h>
#include <fcntl.h>
#include <dirent.h>
#include <errno.h>
#include <pthread.h>
#include <dlfcn.h>
#include <time.h>
#include <sys/stat.h>
#include <sys/statvfs.h>
/* statfs() for a drive's file system by name (4.0.0, CONTRACT B6): /api/devices says "exfatfs" or
   "msdosfs" beside each drive, so a page can refuse a 4 GB file before a FAT32 stick refuses it. */
#include <sys/param.h>
#include <sys/mount.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <netinet/in.h>
#include <netinet/tcp.h>     /* TCP_NODELAY on the bulk streams */
#include <arpa/inet.h>
#include <signal.h>
#include <ps4/klog.h>

#include <sys/ptrace.h>
#include <sys/sysctl.h>
#include <sys/user.h>
#include "sqmini.h"
#include "bgft.h"
#include "web_bundle.h"
/* THE PACKAGE THIS ELF INSTALLS. This ELF carries the PS4 home-screen app's package and installs
   it on boot, the way the PS5 ELF installs its tile. The package itself carries NO shop - pressing
   the icon starts the shop by fetching THIS ELF back from /data/payloads (directly, or over
   GoldHEN's FTP) and handing it to the loader, so nothing contains a copy of itself and nothing
   grows. See ps4-app/tile-pkg/pms/main.c and ps4-app/build-all-wsl.sh. */
#include "tile_bundle.h"
/* The in-game agent travels inside this ELF and is written to the console on boot (unlisted -
   see agent_deploy). It is load-safe now: plugin_load returns instantly with no blocking work, so
   it cannot freeze a game. tools/test_agent_protocol.py compiles it and proves that on a PC. */
#include "agent_bundle.h"
/* The owner's PS4 payloads, so the panel can send ftpsrv and the rest from the console itself -
   a panel that could not would only work when a PC is already on, which is the whole thing this is
   here to avoid. 266 KB. */
#include "payload_bundle_ps4.h"
/* WHICH RELEASE EACH BUNDLED PAYLOAD IS (3.99.4). Generated from the catalogue by
   tools/sync_payload_bins.py, whose --check fails when it drifts, so this ELF knows the version of
   every blob it carries without a PC. pb_deploy_all needs it to decide whether an update the owner
   took is still newer than what this build ships - a taken file used to win on its note alone,
   which is how an OLDER download kept shadowing a newer bundled payload for ever. */
/* THE NOTE, THE JOURNAL, THE RAN RECORD AND THE BOOT KEEP RULE, ONE COPY FOR BOTH CONSOLES (3.99.5).
   pms_keep.h brings pms_note.h. Included before payload_versions.h and long before github_lane.h, so
   the generated lane may call the note parser too. Pure byte logic: no I/O, no locks. */
#include "../../shared/pms_keep.h"
#include "payload_versions.h"
/* WHICH FIRMWARE THIS PS4 IS ON (4.0.2): the rule the PS5, the PC and the page share (pms_fw.h). The PS4 SAYS it - in
   /api/health as the PS5 does, and in /api/payloads with caps.fw - and decides nothing by it: its bundle is the same
   build for every firmware it runs on. P4_FW_SAID marks the answers that carry it, so a test that lifts one with a
   prelude of its own compiles it as it was. */
#include "../../shared/pms_fw.h"
#define P4_FW_SAID 1
/* The payload SDK's own: one sysctl (kern 38), no kernel offset - the same BCD word as the PS5's (0x13520001 on 13.52).
   It works under GoldHEN, where this program's start-up treats the kernel setup as optional. */
uint32_t kernel_get_fw_version(void);
/* major*100+minor, 1352 on 13.52; -1 when the kernel will not say. Read once. */
static int p4_fw(void) {
    static int fw = -2;
    if (fw == -2) fw = pms_fw_from_bcd(kernel_get_fw_version());
    return fw;
}

/* GOLDHEN'S OWN PORTS (3.99.5). 9090 is its loader and is never probed; 2121 is its FTP (measured
   banner "220 GoldHEN FTP server v2.2") and 1337 its other listener. A port answering there says
   nothing about OUR payloads, so a bundled payload on one of them is live only with a ran record of
   this boot, and ?ports= never probes them. The same literal list is payloads.P4_GOLDHEN_PORTS and
   the page's PHB_GOLDHEN_PORTS; tools/test_payloads.py compares the three. */
static const int P4_GOLDHEN_PORTS[] = {2121, 1337};

static int p4_goldhen_port(int port) {
    for (size_t i = 0; i < sizeof(P4_GOLDHEN_PORTS) / sizeof(P4_GOLDHEN_PORTS[0]); i++)
        if (P4_GOLDHEN_PORTS[i] == port) return 1;
    return 0;
}

#ifndef PORT
#define PORT 8710
#endif
#define SHOP_VERSION "4.0.4"

/* The largest POST body this console will take. Bodies here are JSON of a few hundred bytes; the
   cap exists only so a hostile Content-Length cannot ask for a gigabyte of heap. */
#define POST_BODY_MAX (256 * 1024)

/* HOW MUCH THIS CONSOLE MOVES PER SYSCALL ON A BULK PATH.
 *
 * Every bulk loop here used a 64 KB buffer ON THE STACK. Measured on the PS5, which had exactly the
 * same number, raising it to 1 MB took a 128 MB write from 42.7 MB/s to 78.6 - the cost was purely
 * the sixteen-fold difference in read()/write() calls for the same bytes. The PS4 shows the same
 * shape: its throughput rose with the SENDER's chunk size (46.9 MB/s at 64 KB, 59.2 at 4 MB), which
 * is what a syscall-bound path looks like from outside.
 *
 * BUT THIS CONSOLE CANNOT SIMPLY BE GIVEN A MEGABYTE. Its threads run on 256 KB stacks, so a 1 MB
 * stack array is not an option at all, and its heap is genuinely tight - a 256 KB allocation for the
 * library JSON has failed outright on this hardware before. So: ask for the big buffer, and fall
 * back to the 64 KB stack buffer that has always worked when the allocation is refused. Nothing gets
 * slower than it was, and nothing can fail that did not fail before. */
/* ilog() is defined further down with the rest of the logging; bulk_buf_get() below wants it, and
   calling it without a declaration makes the compiler invent a non-static one that then clashes. */
static void ilog(const char *fmt, ...) __attribute__((format(printf, 1, 2)));

#define BULK_BUF_BYTES (1 << 20)
#define BULK_BUF_SMALL 65536

/* Takes the address of a 64 KB stack array to fall back to, and reports the size actually obtained.
   Pair every call with bulk_buf_free().

   A LADDER, BECAUSE THE FIRST RUNG IS NOT ALWAYS THERE. Measured on the owner's PS4 2026-10-02: a
   128 MB upload ran at a median 76.0 MB/s immediately after the payload was loaded and at 53.5 an
   hour later, with the same build - and 53.5 is the 51.6 this console did before any of this, which
   is what falling back to 64 KB looks like from outside. This console's heap is genuinely tight and
   fragments as it runs; a 256 KB allocation for the library JSON has failed outright here before.
   So ask for a megabyte, then for the 256 KB that /pkgfile/ has always allocated successfully on
   this hardware, and only then give up and use the stack. The size actually obtained is logged once
   per change, because a silent fallback is exactly what made this look like a regression. */
static char *bulk_buf_get(char *fallback, size_t *out_sz) {
    static size_t last_logged = 0;
    static const size_t LADDER[] = { BULK_BUF_BYTES, 256 * 1024, 0 };
    for (int i = 0; LADDER[i]; i++) {
        char *b = (char *)malloc(LADDER[i]);
        if (b) {
            *out_sz = LADDER[i];
            if (last_logged != LADDER[i]) {
                last_logged = LADDER[i];
                ilog("bulk transfers are using a %zu KB buffer", LADDER[i] / 1024);
            }
            return b;
        }
    }
    *out_sz = BULK_BUF_SMALL;
    if (last_logged != BULK_BUF_SMALL) {
        last_logged = BULK_BUF_SMALL;
        ilog("bulk transfers fell back to the %d KB stack buffer - the heap is tight",
             BULK_BUF_SMALL / 1024);
    }
    return fallback;                       /* tight on memory: exactly the old behaviour */
}

static void bulk_buf_free(char *b, char *fallback) {
    if (b && b != fallback) free(b);
}

/* A COPY BUFFER FROM THE HEAP AND NOWHERE ELSE (3.99.5, CONTRACT G5.2). bulk_buf_get falls back to a
   64 KB array in its CALLER's frame, and at -O0 that array sits in the frame whether or not it is
   used: a publish or a stream reached from handle_get or handle_post then costs every request 64 KB
   of a 256 KB stack. This ladder only ever asks the heap, down to 16 KB, and a heap that refuses
   even that is an answer ("the console is short of memory"), never a stack array.
   64 KB AT MOST (C6, G5.2). Every publish, Run and C6 hand-over runs inside GoldHEN's own host
   process, whose heap this file calls tight. A payload is 0.1-6 MB, so a megabyte would save a few
   syscalls and could take the room another reload needs. Free with free(). */
static char *p4_heap_buf(size_t *sz) {
    static const size_t L[] = { 64 * 1024, 32 * 1024, 16 * 1024, 0 };
    for (int i = 0; L[i]; i++) {
        char *b = (char *)malloc(L[i]);
        if (b) { *sz = L[i]; return b; }
    }
    *sz = 0;
    return NULL;
}

/* How long a remembered answer about what the console has installed stays good for. Defined here
   rather than beside the cache itself because the install paths - which are earlier in the file -
   have to drop that cache the moment they change anything. */
#define TITLES_TTL_MS 5000
static void titles_cache_drop(void);

/* WHEN THIS PROCESS STARTED SERVING, so "did the shop restart?" is a question with an answer.
 * The PS4 shop lives inside a shared system daemon rather than a process of its own, and the
 * reasonable worry is that something - closing the browser, launching a game, resting the console -
 * quietly takes it down and the port with it. Reported by /api/health as `uptime_s`, so anyone can
 * tell a shop that has been up for an hour from one that restarted thirty seconds ago without
 * reading a log over FTP. It is also the honest way to answer that worry: measured, not assumed. */
static long long g_boot_ms = 0;
/* Requests answered since this process started serving. Reported beside uptime_s: a shop that has
   served thousands of requests and been up for an hour is provably the same one that was up
   before, which is what makes "it closed with the browser" answerable. */
static volatile long long g_conns_served = 0;

#define SHOP_DATA_DIR  "/data/pkg-mutant-shop"
/* WHICH RELEASE EACH APP FOLDER CAME FROM. Our own bookkeeping, so it lives in our own
   directory rather than beside the app in ShadowMountPlus's watch folder. One file per
   title id, holding the release tag, written by the archive lane and read by
   /api/payloads so the panel stops offering an update that has been taken. */
#define TAKEN_DIR   "/data/pkg-mutant-shop/taken"
#define PB_DIR         "/data/pkg-mutant-shop/payloads"
/* SEEDED ONCE, KEPT FOR EVER. The PS4's homebrew packages are 87 MB - Itemzflow and PS4-Xplorer -
   and this payload is injected into a shared system daemon, so they follow the cheat library's rule
   rather than the agent's: they live on disk and are installed from there. The PC copies them in
   the first time the two meet, and after that this console needs nobody. */
#define HB_DIR         "/data/pkg-mutant-shop/homebrews"
/* THE FOLDER EVERY OTHER GUIDE TELLS PEOPLE TO USE. GoldHEN's BinLoader takes an ELF over :9090,
   and by convention people keep the ones they load in /data/payloads - so that is where somebody
   installing this app from a USB stick or over FTP will put our ELF, with no PC involved at all.
   We create it and mirror our bundled payloads into it; we never load from it. */
#define GH_PAYLOAD_DIR "/data/payloads"

/* THE CHEAT LIBRARY, in the same places the PS5 keeps it. Same names, same layout, deliberately:
   cheat_core.h is the PS5's own code and reads these, and a PS4 that filed its cheats somewhere
   else would need a second copy of every path-building line in it for no gain at all. */
#define CHEAT_ROOT        SHOP_DATA_DIR "/cheats"
#define CHEAT_JSON_DIR    CHEAT_ROOT "/json"
#define CHEAT_SHN_DIR     CHEAT_ROOT "/shn"
#define CHEAT_MC4_DIR     CHEAT_ROOT "/mc4"
#define CHEAT_PATCH_DIR   CHEAT_ROOT "/patches"
#define CHEAT_INBOX_DIR   CHEAT_ROOT "/incoming"
#define WEB_ROOT       SHOP_DATA_DIR "/web"
#define INSTALL_LOG    SHOP_DATA_DIR "/install.log"
#define APP_DB_PATH    "/system_data/priv/mms/app.db"
/* WHAT THE CONSOLE'S CONTENT LOOKS LIKE RIGHT NOW, in one short string.
 *
 * app.db holds the installed titles and their APP_VER; addcont.db holds the add-ons. Between them
 * they decide every "installed", "Update" and "DLC" the page draws. Two stats, so this is safe to
 * answer on the health poll, and the companion only has to notice the string changing to know it
 * should re-read the library - which is what makes the Updates section react to an install, an
 * update, a delete or an add-on WITHOUT the page being reloaded by hand.
 *
 * Deliberately not a hash of the file: a hash means reading it, and the point of this is that it
 * costs nothing. Size plus mtime moves for every write sqlite makes to either database. */
#define ADDCONT_DB_PATH "/system_data/priv/mms/addcont.db"
static void content_sig(char *out, size_t osz) {
    struct stat a, b;
    long long as = 0, am = 0, bs = 0, bm = 0;
    if (stat(APP_DB_PATH, &a) == 0) { as = (long long)a.st_size; am = (long long)a.st_mtime; }
    if (stat(ADDCONT_DB_PATH, &b) == 0) { bs = (long long)b.st_size; bm = (long long)b.st_mtime; }
    snprintf(out, osz, "%lld-%lld-%lld-%lld", as, am, bs, bm);
}

#define APPMETA_ROOT   "/user/appmeta"
/* The shop's own dashboard app. Same title id as the PS5 tile on purpose - one app, one identity,
   whichever console it is on - and it cannot collide with a game, which is CUSA or NPXS. */
#define PS4_TILE_TID   "PKGM00001"

/* Where an installed PS4 game's data actually lands. app.pkg WITH BYTES here is the only honest
   proof a title is installed - /user/appmeta survives an uninstall and would lie (the PS5 side
   learned that the hard way: 53 phantom installs). */
static const char *APP_ROOTS[] = { "/user/app", "/mnt/usb0/user/app", "/mnt/usb1/user/app", NULL };

/* ------------------------------------------------------------------ logging */

static pthread_mutex_t g_log_lock = PTHREAD_MUTEX_INITIALIZER;

static void ilog(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
static void ilog(const char *fmt, ...) {
    char line[900];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(line, sizeof(line), fmt, ap);
    va_end(ap);
    klog_printf("[PMS] %s\n", line);
    pthread_mutex_lock(&g_log_lock);
    int fd = open(INSTALL_LOG, O_WRONLY | O_CREAT | O_APPEND, 0777);
    if (fd >= 0) {
        struct timespec ts;
        clock_gettime(CLOCK_REALTIME, &ts);
        char out[1000];
        int n = snprintf(out, sizeof(out), "%lld %s\n", (long long)ts.tv_sec, line);
        if (n > 0) { ssize_t w = write(fd, out, (size_t)n); (void)w; }
        close(fd);
    }
    pthread_mutex_unlock(&g_log_lock);
}

/* ------------------------------------------------------------- notifications
   Same struct and same call as the PS5 build, and the same rule: the PLAIN form only. The icon
   form returns success and draws nothing, which is how a release once shipped completely silent. */

typedef struct notify_request {
    char useless1[45];
    char message[3075];
} notify_request_t;
_Static_assert(sizeof(notify_request_t) == 0xC30, "notification struct must stay 0xC30");

int sceKernelSendNotificationRequest(int, notify_request_t *, size_t, int);
int sceKernelLoadStartModule(const char *, size_t, const void *, unsigned, void *, int *);
int sceUserServiceInitialize(void *);
int sceUserServiceGetForegroundUser(int *);
int sceUserServiceGetInitialUser(int *);
int sceAppInstUtilInitialize(void);

/* THE CONSOLE'S OWN LOCAL INSTALLER, and every signature here is COPIED FROM THE TOOLCHAIN'S OWN
 * HEADER (include/orbis/AppInstUtil.h), not inferred. That distinction is not pedantry: inferring
 * sceAppInstUtilCancelInstall's shape once crashed a console in this project, and this code runs
 * inside a SHARED system daemon where a crash takes the shop and the daemon with it.
 *
 * WHY THIS LANE EXISTS. Every install this shop has ever started on a PS4 went through BGFT, and
 * BGFT asks PlayStation Network whether the title has a newer version BEFORE it downloads anything.
 * When it finds one it builds a task with a SECOND piece in it - the update - fetches our package,
 * cannot fetch the update, and throws the whole thing away. Measured on this console:
 *
 *   Bluey's Quest for the Gold Pen  package 737,869,824 B, BGFT asked for 1,348,665,344, died at 89%
 *   Castle Crashers Remastered      the same, at 2%, rc 0x80990004, klog "[PATCH MERGE] error"
 *   Riptide GP2                     installed first time - the Store has no newer version of it
 *
 * That is the whole difference between the games that work and the games that do not, and nothing we
 * pass to BGFT changes it. All 14 of these symbols are present on 13.52 (probed, /api/engine/symprobe),
 * and none of them involves BGFT - so none of them can patch-check.
 *
 * HOLD THE OUTCOME TO THE SAME PROOF AS EVERYTHING ELSE. The PS5 half of this project has a hard-won
 * warning about the same-named call: there, AppInstallPkg registers metadata and installs no game
 * data, answering ok while nothing arrives. Whether that is also true on a PS4 is NOT known, so this
 * lane believes app.pkg CHANGING on disk and nothing else - exactly as the BGFT lane does. */
typedef int  (*pfn_ai_tid_from_pkg_t)(const char *pkg, char *tid_out, int *is_app);
typedef int  (*pfn_ai_exists_t)(const char *tid, int *exists);
typedef int  (*pfn_ai_prep_overwrite_t)(const char *pkg);
typedef int  (*pfn_ai_install_pkg_t)(const char *pkg, void *reserved);
typedef int  (*pfn_ai_progress_info_t)(const char *cid, unsigned *state, unsigned *progress,
                                       unsigned *done_sz, unsigned *total_sz, unsigned *rest_sec);
typedef int  (*pfn_ai_is_installing_t)(const char *cid);

static void notify(const char *msg) {
    notify_request_t req;
    memset(&req, 0, sizeof(req));
    snprintf(req.message, sizeof(req.message), "%s", msg);
    sceKernelSendNotificationRequest(0, &req, sizeof(req), 0);
}

static void notifyf(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
static void notifyf(const char *fmt, ...) {
    char m[1200];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(m, sizeof(m), fmt, ap);
    va_end(ap);
    notify(m);
}

/* --------------------------------------------------------------- http output */

/* Returns 0 when every byte went out, -1 when the far end stopped reading. Most callers are
   writing a short JSON answer and have nothing to do about a failure, so they ignore it; the
   package stream does care, because carrying on would mean pushing gigabytes into a socket nobody
   is holding. With SIGPIPE ignored (see main) that failure arrives as EPIPE instead of killing the
   process we are injected into. */
static int write_all(int fd, const char *buf, size_t len) {
    size_t off = 0;
    while (off < len) {
        ssize_t w = write(fd, buf + off, len - off);
        if (w <= 0) return -1;
        off += (size_t)w;
    }
    return 0;
}

/* ---- WHO A REQUEST NAMED, AND WHO MAY READ ITS ANSWER (3.99.4) -------------------------------
 *
 * THE NAMES THIS CONSOLE ANSWERS ITS API TO (host_is_local): an IPv4 literal in a private,
 * link-local or loopback range - 10/8, 172.16/12, 192.168/16, 169.254/16, 127/8 - "localhost", or
 * an mDNS name ending in ".local". It exists for DNS REBINDING. A page on any website can point its
 * own name at this console, and its fetch() is then same-origin: no Origin, no Referer, any header
 * it likes - X-PMS-Request included - and nothing in the request names the other site except Host.
 * A rebinding needs a name its owner controls in public DNS, and none of these is one. Every caller
 * this project has addresses the console by its IP (the companion, the page's Send, the console's
 * own page on its IP or 127.0.0.1). `h` is a Host value or an origin's host, with or without :port;
 * a port is digits only, and nothing may follow it. */
static int host_is_local(const char *h, size_t len) {
    char b[256];
    size_t j = 0, i = 0;
    for (; i < len && h[i] != ':'; i++) {
        if (j >= sizeof(b) - 1) return 0;
        b[j++] = h[i];
    }
    b[j] = 0;
    if (i < len) {
        size_t d = 0;
        for (i++; i < len; i++, d++)
            if (h[i] < '0' || h[i] > '9') return 0;
        if (d < 1 || d > 5) return 0;
    }
    if (!j) return 0;
    if (j == 9 && !strncasecmp(b, "localhost", 9)) return 1;
    if (j > 6 && !strncasecmp(b + j - 6, ".local", 6)) {
        if (b[0] == '.' || b[0] == '-' || strstr(b, "..")) return 0;
        for (size_t k = 0; k < j; k++) {
            char c = b[k];
            if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') ||
                  c == '-' || c == '.'))
                return 0;
        }
        return 1;
    }
    /* FOUR PLAIN NUMBERS AND NOTHING ELSE. A name that merely starts with one -
       "10.0.0.1.evil.example" - is a name, and exactly what this test exists to tell apart. */
    unsigned o[4] = { 0, 0, 0, 0 };
    const char *p = b;
    for (int k = 0; k < 4; k++) {
        int digits = 0;
        unsigned v = 0;
        while (*p >= '0' && *p <= '9') {
            v = v * 10 + (unsigned)(*p - '0');
            p++;
            if (++digits > 3) return 0;
        }
        if (!digits || v > 255) return 0;
        o[k] = v;
        if (k < 3) {
            if (*p != '.') return 0;
            p++;
        }
    }
    if (*p) return 0;
    if (o[0] == 10 || o[0] == 127) return 1;
    if (o[0] == 172 && o[1] >= 16 && o[1] <= 31) return 1;
    if (o[0] == 192 && o[1] == 168) return 1;
    if (o[0] == 169 && o[1] == 254) return 1;
    return 0;
}

/* THE ANSWER'S CORS LINES, ONE SLOT PER SOCKET (3.99.4). Every answer here used to carry
 * "Access-Control-Allow-Origin: *", so ANY page could read it: a sandboxed frame on any website
 * read /api/fs/read of any file the console holds. Now an answer names the one origin that asked,
 * and only when that origin is a page on a private address (cors_origin_ok); any other request gets
 * no Access-Control-Allow-Origin at all, which a same-origin page - the console's own - never needs.
 *
 * "Vary: Origin" GOES ON EVERY ANSWER, the PS5's rule: the line differs by who asked, so a cache
 * must never hand one page's copy to another - and an answer that names nobody is one of those
 * copies too. It used to ride only beside an echo.
 *
 * A SLOT PER DESCRIPTOR, the PS5's shape. The answer helpers are handed a socket and nothing else,
 * so conn_serve notes the request's origin under its socket before anything is answered, and
 * conn_thread forgets it BEFORE the close - so the number the next connection is given never
 * carries this one's origin, and noting one always clears what that number held first. Only the
 * thread serving a socket touches its slot while the socket is open, so no two threads share one.
 * This was a 64-entry table, and the 65th cross-origin request in flight was answered without the
 * line; now only a descriptor past CORS_FD_MAX is, which still serves a same-origin page.
 *
 * ONE CAP AND ONE TEST ON BOTH CONSOLES: an origin of CORS_ORIGIN_MAX bytes or more is not echoed
 * (the PS5's 80 - "http://", a 66-byte name and a port; it was 200 here), and its host must pass
 * host_is_local, the test the Host line meets. */
#define CORS_FD_MAX     2048
#define CORS_ORIGIN_MAX 80
#define CORS_LINE_MAX   (CORS_ORIGIN_MAX + 64)
static char g_cors_origin[CORS_FD_MAX][CORS_ORIGIN_MAX];

/* AN ORIGIN WHOSE PAGE MAY READ THE ANSWER: "http://", a host_is_local host, an optional :port,
   and nothing else - a phone's page on a private address, or the PC's - shorter than the cap. */
static int cors_origin_ok(const char *v, size_t vl) {
    if (!v || vl <= 7 || vl >= CORS_ORIGIN_MAX || strncasecmp(v, "http://", 7)) return 0;
    return host_is_local(v + 7, vl - 7);
}

static void cors_remember(int fd, const char *origin, size_t olen) {
    if (fd < 0 || fd >= CORS_FD_MAX) return;
    g_cors_origin[fd][0] = 0;
    if (origin && cors_origin_ok(origin, olen)) {
        memcpy(g_cors_origin[fd], origin, olen);
        g_cors_origin[fd][olen] = 0;
    }
}

static void cors_forget(int fd) {
    if (fd >= 0 && fd < CORS_FD_MAX) g_cors_origin[fd][0] = 0;
}

/* The header lines naming who may read an answer on `fd`, each ending in \r\n: always Vary, and
   the echo only when a private origin asked. */
static void cors_line(int fd, char *out, size_t osz) {
    const char *o = (fd >= 0 && fd < CORS_FD_MAX) ? g_cors_origin[fd] : "";
    if (o[0]) snprintf(out, osz, "Access-Control-Allow-Origin: %s\r\nVary: Origin\r\n", o);
    else      snprintf(out, osz, "Vary: Origin\r\n");
}

static void send_status(int fd, const char *status, const char *ctype, const char *body) {
    char cors[CORS_LINE_MAX];
    cors_line(fd, cors, sizeof(cors));
    char hdr[512 + CORS_LINE_MAX];
    /* A JSON ANSWER IS NEVER REUSED (3.99.5). It sent no Cache-Control at all, so this console's old
       WebKit or a phone could hand the panel an /api/payloads answer from a minute ago - a version
       the console no longer has. Static files keep their own ETag rules (send_file_ex). */
    const char *nostore = (ctype && !strncmp(ctype, "application/json", 16))
                          ? "Cache-Control: no-store\r\n" : "";
    int n = snprintf(hdr, sizeof(hdr),
                     "HTTP/1.1 %s\r\nContent-Type: %s\r\nContent-Length: %zu\r\n"
                     "%s%sConnection: close\r\n\r\n",
                     status, ctype, strlen(body), nostore, cors);
    write_all(fd, hdr, (size_t)n);
    write_all(fd, body, strlen(body));
}

static void send_json(int fd, const char *body) {
    send_status(fd, "200 OK", "application/json", body);
}

static const char *ctype_for(const char *path) {
    const char *d = strrchr(path, '.');
    if (!d) return "application/octet-stream";
    if (!strcmp(d, ".html")) return "text/html; charset=utf-8";
    /* THE CHARSET IS STATED. The language packs (web/lang/<code>.js) are UTF-8 - Russian alone is
       tens of thousands of non-ASCII characters - and without it a browser decodes a script by
       inheriting whatever it guesses, which on this console's old WebKit is not a thing to bet a
       whole language on. */
    if (!strcmp(d, ".js"))   return "application/javascript; charset=utf-8";
    if (!strcmp(d, ".css"))  return "text/css";
    if (!strcmp(d, ".png"))  return "image/png";
    if (!strcmp(d, ".webp")) return "image/webp";
    if (!strcmp(d, ".jpg") || !strcmp(d, ".jpeg")) return "image/jpeg";
    if (!strcmp(d, ".svg"))  return "image/svg+xml";
    if (!strcmp(d, ".ico"))  return "image/x-icon";
    if (!strcmp(d, ".json")) return "application/json";
    return "application/octet-stream";
}

/* Artwork is immutable for a title and is the expensive thing to re-fetch; the app shell must
   always revalidate or loading a new build leaves the old UI cached. Same policy as the PS5. */

/* CONDITIONAL GET - the other half of the ETag this server has always sent.
 *
 * send_file() has emitted `ETag: "<size>-<mtime>"` on every static file since caching was added,
 * and the comment above it says an unchanged shell then "costs only a 304". It could not: nothing
 * read If-None-Match back, so a browser that asked "still the same?" was answered with the whole
 * file every time. On the app shell that is ~810 KB per reload, down one console's accept loop,
 * queued behind the install engine.
 *
 * Matching is a SUBSTRING SEARCH over the header line, not an equality test, because the value may
 * be a list and because a cache is allowed to hand back a weakened tag (`W/"..."`) for one it
 * revalidates - an equality test would miss both and silently never hit. `*` matches whatever the
 * server holds, which is what the spec says it means. */
/* Defined further down, next to the other request helpers; declared here because this is
   the first thing in the file that needs it. */
static const char *strcasestr_local(const char *hay, const char *needle);
static int etag_matches(const char *req, const char *etag) {
    if (!req || !etag || !etag[0]) return 0;
    const char *h = strcasestr_local(req, "if-none-match:");
    if (!h) return 0;
    h += 14;
    const char *end = strstr(h, "\r\n");
    if (!end) end = h + strlen(h);
    size_t span = (size_t)(end - h);
    if (memchr(h, '*', span)) return 1;
    size_t n = strlen(etag);
    if (n == 0 || n > span) return 0;
    for (size_t i = 0; i + n <= span; i++)
        if (!memcmp(h + i, etag, n)) return 1;
    return 0;
}

/* `req` is the raw request text, or NULL from a caller with no request in hand. NULL means "never
   a 304", which is what every caller did before this parameter existed.

   THE GZIP VARIANT GOES THROUGH HERE TOO (3.99.4), so it cannot grow a second, subtly different
   copy of the 304 lane. `type_of` names the file whose extension decides Content-Type - the plain
   file's, because "index.html.gz" is still a page - and `tag_st` is the PLAIN file's stat, so the
   gzip copy's tag is the plain tag plus "-gz": the same rule the companion uses, which keeps a
   reload a 304 on whichever server the page came from. `vary` says the answer depends on
   Accept-Encoding, so a cache never hands the compressed bytes to a client that did not ask. */
static int send_file_ex(int fd, const char *path, const char *req, const char *type_of,
                        const struct stat *tag_st, int gz, int vary) {
    int f = open(path, O_RDONLY);
    if (f < 0) return -1;
    struct stat st;
    if (fstat(f, &st) != 0 || !S_ISREG(st.st_mode)) { close(f); return -1; }
    const char *ct = ctype_for(type_of ? type_of : path);
    int is_img = ct && (strstr(ct, "image/") || strstr(ct, "font"));
    const char *cache = is_img ? "public, max-age=604800, immutable"
                               : "no-cache, must-revalidate";
    const struct stat *ts = tag_st ? tag_st : &st;
    char etag[64];
    snprintf(etag, sizeof(etag), "\"%llx-%llx%s\"",
             (unsigned long long)ts->st_size, (unsigned long long)ts->st_mtime, gz ? "-gz" : "");
    const char *enc_h  = gz   ? "Content-Encoding: gzip\r\n" : "";
    const char *vary_h = vary ? "Vary: Accept-Encoding\r\n"  : "";
    char cors[CORS_LINE_MAX];                     /* who may read it - see cors_line */
    cors_line(fd, cors, sizeof(cors));
    if (etag_matches(req, etag)) {
        close(f);
        char h3[360 + CORS_LINE_MAX];
        int n3 = snprintf(h3, sizeof(h3),
            "HTTP/1.1 304 Not Modified\r\nETag: %s\r\nCache-Control: %s\r\n%s"
            "%sConnection: close\r\n\r\n", etag, cache, vary_h, cors);
        write_all(fd, h3, (size_t)n3);
        return 0;
    }
    char hdr[700 + CORS_LINE_MAX];
    int n = snprintf(hdr, sizeof(hdr),
                     "HTTP/1.1 200 OK\r\nContent-Type: %s\r\nContent-Length: %lld\r\n"
                     "%s%sCache-Control: %s\r\nETag: %s\r\n"
                     "%sConnection: close\r\n\r\n",
                     ct, (long long)st.st_size, enc_h, vary_h, cache, etag, cors);
    write_all(fd, hdr, (size_t)n);
    char small[BULK_BUF_SMALL];
    size_t bufsz = 0;
    char *buf = bulk_buf_get(small, &bufsz);
    for (;;) {
        ssize_t r = read(f, buf, bufsz);
        if (r <= 0) break;
        write_all(fd, buf, (size_t)r);
    }
    bulk_buf_free(buf, small);
    close(f);
    return 0;
}
/* There is no request-less send_file() any more: its last caller, /icon/, threw the request away and
   so could never answer 304. A caller with no request in hand passes NULL here, which means the same. */
static int send_file_req(int fd, const char *path, const char *req) {
    return send_file_ex(fd, path, req, path, NULL, 0, 0);
}

/* --------------------------------------------------------------- json/string */

/* Keeps valid UTF-8 (so "Bloodborne™" survives) and drops only genuinely broken bytes. */
/* ONE WHOLE JSON ENTRY, OR NONE OF IT: the /api/payloads lists used to be appended with snprintf
   under a fixed margin, which cut an entry in half whenever one was longer than the margin and blanked
   the panel with invalid JSON. Since 3.99.5 every such list is a p4l_t (below json_escape): it grows
   on the heap and stops at an entry boundary, with "truncated" saying so. */

/* A RELEASE TAG, NOT AN ESSAY. dl_taken_version hands back whatever the project put in its tag,
   up to 159 bytes, and every one of these lists carries one per entry. 40 covers "v1.000.095",
   "1.16-ng-stable" and every other tag these projects have ever published. */
static void ver_trim(char *v) {
    if (v && strlen(v) > 40) v[40] = 0;
}

/* HOW MANY CONTINUATION BYTES A UTF-8 LEAD AT p NEEDS, OR -1 FOR A SEQUENCE RFC 3629 DOES NOT ALLOW
   (3.99.5, the PS5's rule). The old test took any F0-FF lead and any E0 lead, so an overlong form
   or a surrogate went out as "valid" UTF-8 that a strict JSON parser - the companion's - refuses,
   and with it the whole reply. Release tags now reach these lists whole, so the rule matters. */
static int p4_utf8_need(const unsigned char *p) {
    unsigned char c = p[0];
    int need;
    unsigned char lo = 0x80, hi = 0xBF;
    if (c >= 0xC2 && c <= 0xDF) need = 1;
    else if (c >= 0xE0 && c <= 0xEF) {
        need = 2;
        if (c == 0xE0) lo = 0xA0;
        if (c == 0xED) hi = 0x9F;
    } else if (c >= 0xF0 && c <= 0xF4) {
        need = 3;
        if (c == 0xF0) lo = 0x90;
        if (c == 0xF4) hi = 0x8F;
    } else return -1;
    if (p[1] < lo || p[1] > hi) return -1;
    for (int k = 2; k <= need; k++)
        if ((p[k] & 0xC0) != 0x80) return -1;
    return need;
}

static void json_escape(const char *in, char *out, size_t outsz) {
    size_t j = 0;
    for (size_t i = 0; in[i] && j < outsz - 2; i++) {
        unsigned char c = (unsigned char)in[i];
        if (c == '"' || c == '\\') { out[j++] = '\\'; out[j++] = (char)c; }
        else if (c == '\n' || c == '\r' || c == '\t') out[j++] = ' ';
        else if (c < 0x20) continue;
        else if (c >= 0x80) {
            int need = p4_utf8_need((const unsigned char *)in + i);
            if (need < 0) continue;
            if (j + (size_t)need + 1 >= outsz - 2) break;
            out[j++] = (char)c;
            for (int k = 1; k <= need; k++) out[j++] = in[i + k];
            i += (size_t)need;
        } else out[j++] = (char)c;
    }
    out[j] = 0;
}

/* ---- A REPLY THAT GROWS WITH WHAT THE CONSOLE HOLDS (3.99.5, CONTRACT G5.1) -------------------
   The /api/payloads lists, /api/queue and the job answers were fixed arrays on the connection stack,
   and snprintf cut them without a word - a cut document blanks the panel for 3.99.4 pages and
   companions as well. These grow on the heap. A list that would pass its ceiling stops at its last
   WHOLE entry and is named in "truncated" (one log line), and a heap that says no marks the buffer
   `bad`, which the route answers as 503 - never as a document with a hole in it. The PS5's pl_buf_t,
   the same rules. */
typedef struct { char *b; size_t n, cap; int bad; } p4b_t;

static int p4b_need(p4b_t *j, size_t extra) {
    if (j->bad) return -1;
    if (j->n + extra + 1 <= j->cap) return 0;
    size_t cap = j->cap ? j->cap : 512;
    while (cap < j->n + extra + 1) cap *= 2;
    char *p = (char *)realloc(j->b, cap);
    if (!p) { j->bad = 1; return -1; }
    j->b = p;
    j->cap = cap;
    return 0;
}
static void p4b_putn(p4b_t *j, const char *s, size_t l) {
    if (p4b_need(j, l)) return;
    memcpy(j->b + j->n, s, l);
    j->n += l;
    j->b[j->n] = 0;
}
static void p4b_put(p4b_t *j, const char *s) {
    if (!s) s = "";
    p4b_putn(j, s, strlen(s));
}
static void p4b_putf(p4b_t *j, const char *fmt, ...) __attribute__((format(printf, 2, 3)));
static void p4b_putf(p4b_t *j, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int k = vsnprintf(NULL, 0, fmt, ap);
    va_end(ap);
    if (k < 0) { j->bad = 1; return; }
    if (p4b_need(j, (size_t)k)) return;
    va_start(ap, fmt);
    vsnprintf(j->b + j->n, (size_t)k + 1, fmt, ap);
    va_end(ap);
    j->n += (size_t)k;
}
/* A JSON string, escaped by the one escaper every reply here uses (well-formed UTF-8 only). */
static void p4b_str(p4b_t *j, const char *s) {
    if (!s) s = "";
    size_t need = strlen(s) * 2 + 4;
    char sb[512];
    char *e = need <= sizeof(sb) ? sb : (char *)malloc(need);
    if (!e) { j->bad = 1; return; }
    json_escape(s, e, need);
    p4b_putn(j, "\"", 1);
    p4b_put(j, e);
    p4b_putn(j, "\"", 1);
    if (e != sb) free(e);
}
static void p4b_kv(p4b_t *j, const char *k, const char *v) {
    p4b_putf(j, "\"%s\":", k);
    p4b_str(j, v);
}
static const char *p4b_text(const p4b_t *j) { return j->b ? j->b : ""; }
static void p4b_free(p4b_t *j) { free(j->b); memset(j, 0, sizeof(*j)); }

typedef struct {
    p4b_t body;
    int count, max, truncated;
    size_t max_bytes;
    const char *name;
} p4l_t;

static void p4l_init(p4l_t *l, const char *name, int max, size_t max_bytes) {
    memset(l, 0, sizeof(*l));
    l->name = name;
    l->max = max;
    l->max_bytes = max_bytes;
}
/* One whole entry, or none of it; 0 when the list is full - the caller stops there. AN ENTRY THE
   HEAP COULD NOT BUILD LOSES THE LIST, NOT JUST ITSELF: dropped quietly, the list would go on one
   entry short with nothing in "truncated" to say so - a payload missing from every window. */
static int p4l_add(p4l_t *l, p4b_t *ent) {
    if (ent->bad) { p4b_free(ent); l->body.bad = 1; return 0; }
    if (l->truncated || l->count >= l->max || l->body.n + ent->n + 2 > l->max_bytes) {
        if (!l->truncated) {
            static char said[16][16];
            static pthread_mutex_t said_lock = PTHREAD_MUTEX_INITIALIZER;
            int k, known = 0;
            l->truncated = 1;
            pthread_mutex_lock(&said_lock);
            for (k = 0; k < 16 && said[k][0]; k++) if (!strcmp(said[k], l->name)) known = 1;
            if (!known && k < 16) snprintf(said[k], sizeof(said[k]), "%.15s", l->name);
            pthread_mutex_unlock(&said_lock);
            if (!known) ilog("[payloads] reply list %s truncated at %d entries", l->name, l->count);
        }
        p4b_free(ent);
        return 0;
    }
    if (l->count) p4b_putn(&l->body, ",", 1);
    p4b_putn(&l->body, ent->b ? ent->b : "", ent->n);
    l->count++;
    p4b_free(ent);
    return 1;
}


static int hexval(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static void url_decode(const char *in, char *out, size_t outsz) {
    size_t j = 0;
    for (size_t i = 0; in[i] && j < outsz - 1; i++) {
        if (in[i] == '%' && hexval(in[i + 1]) >= 0 && hexval(in[i + 2]) >= 0) {
            out[j++] = (char)((hexval(in[i + 1]) << 4) | hexval(in[i + 2]));
            i += 2;
        } else if (in[i] == '+') out[j++] = ' ';
        else out[j++] = in[i];
    }
    out[j] = 0;
}

/* Where ?key='s value starts in a raw request path, still encoded, and how long it is; NULL when
   the query has no such key. One search, so qparam and qparam_fit can never find two different
   values. */
static const char *qparam_raw(const char *raw, const char *key, size_t *vlen) {
    const char *q = strchr(raw, '?');
    if (!q) return NULL;
    size_t klen = strlen(key);
    for (const char *p = q + 1; p && *p;) {
        const char *amp = strchr(p, '&');
        if (!strncmp(p, key, klen) && p[klen] == '=') {
            const char *v = p + klen + 1;
            *vlen = amp ? (size_t)(amp - v) : strlen(v);
            return v;
        }
        if (!amp) break;
        p = amp + 1;
    }
    return NULL;
}

#define QPARAM_RAW_MAX 1200             /* the most of a still-encoded value qparam copies */

/* ?key=value out of a raw request path, URL-decoded. */
static int qparam(const char *raw, const char *key, char *out, size_t outsz) {
    size_t vlen = 0;
    const char *v = qparam_raw(raw, key, &vlen);
    if (!v) return 0;
    char enc[QPARAM_RAW_MAX];
    if (vlen >= sizeof(enc)) vlen = sizeof(enc) - 1;
    memcpy(enc, v, vlen);
    enc[vlen] = 0;
    url_decode(enc, out, outsz);
    return 1;
}

/* qparam, and whether the value can be used: 1 = all of it is in `out`; 0 = absent; -1 = it went on
 * past what `out` holds (`out` then has only the start of it); -2 = it holds a NUL (%00).
 *
 * A VALUE CUT SHORT IS ANOTHER VALUE - the PS5's rule, ported. qparam stops at its buffer without a
 * word: harmless for a flag, wrong for anything acted on. A path cut short is ANOTHER file (its
 * first 1023 bytes, without the extension), and offset=<forty zeros>7 read into 32 bytes was
 * thirty-one zeros - 0, a NEW part: the part being resumed was truncated and the 3 bytes that
 * followed were answered as the whole file. Callers that act on a path, a name or a number refuse a
 * value that did not fit instead of using what was left of it.
 *
 * A NUL CUTS ONE SHORT JUST AS SURELY (as on the PS5). %00 decodes to the byte every C string
 * stops at, so the value fit by count and was still cut: path=/data/x.elf%00.bin named /data/x.elf,
 * offset=7%00junk read as 7, and offset=%00 as no offset at all - a NEW part over the one being
 * resumed. No file name and no number holds one, so such a value is refused like one too long. */
static int qparam_fit(const char *raw, const char *key, char *out, size_t outsz) {
    if (!qparam(raw, key, out, outsz)) return 0;
    size_t vlen = 0, n = 0;
    int nul = 0;
    const char *v = qparam_raw(raw, key, &vlen);
    if (vlen >= QPARAM_RAW_MAX) return -1;
    /* the decoded length of the WHOLE value, counted exactly as url_decode decodes it */
    for (size_t i = 0; i < vlen; n++) {
        int esc = v[i] == '%' && i + 2 < vlen && hexval(v[i + 1]) >= 0 && hexval(v[i + 2]) >= 0;
        if (esc && hexval(v[i + 1]) == 0 && hexval(v[i + 2]) == 0) nul = 1;
        i += esc ? 3 : 1;
    }
    if (nul) return -2;
    return n < outsz ? 1 : -1;
}

static const char *strcasestr_local(const char *hay, const char *needle) {
    size_t n = strlen(needle);
    for (; *hay; hay++) {
        size_t i = 0;
        while (i < n) {
            char a = hay[i], b = needle[i];
            if (a >= 'A' && a <= 'Z') a = (char)(a - 'A' + 'a');
            if (b >= 'A' && b <= 'Z') b = (char)(b - 'A' + 'a');
            if (a != b) break;
            i++;
        }
        if (i == n) return hay;
    }
    return NULL;
}

static long long now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}

static char *slurp(const char *path, long *out_len) {
    int fd = open(path, O_RDONLY);
    if (fd < 0) return NULL;
    struct stat st;
    if (fstat(fd, &st) != 0 || st.st_size <= 0) { close(fd); return NULL; }
    char *buf = (char *)malloc((size_t)st.st_size + 1);
    if (!buf) { close(fd); return NULL; }
    long got = 0;
    while (got < st.st_size) {
        ssize_t r = read(fd, buf + got, (size_t)(st.st_size - got));
        if (r <= 0) break;
        got += r;
    }
    close(fd);
    buf[got] = 0;
    if (out_len) *out_len = got;
    return buf;
}

static void mkparents(const char *path) {
    /* 1024, matching every path buffer that reaches here. It was 512 against callers holding
       char[1024] and char[1100], so a long path did not fail - snprintf truncated it and this
       silently created a DIFFERENT, shorter directory tree than the one asked for. */
    char tmp[1100];
    snprintf(tmp, sizeof(tmp), "%s", path);
    for (char *p = tmp + 1; *p; p++)
        if (*p == '/') { *p = 0; mkdir(tmp, 0777); *p = '/'; }
}

static const char *lan_ip_str(void) {
    static char ip[24] = "127.0.0.1";
    int s = socket(AF_INET, SOCK_DGRAM, 0);
    if (s < 0) return ip;
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET;
    a.sin_addr.s_addr = inet_addr("8.8.8.8");
    a.sin_port = htons(53);
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) == 0) {
        struct sockaddr_in me;
        socklen_t l = sizeof(me);
        if (getsockname(s, (struct sockaddr *)&me, &l) == 0)
            snprintf(ip, sizeof(ip), "%s", inet_ntoa(me.sin_addr));
    }
    close(s);
    return ip;
}

/* The local end of an accepted connection, as four dotted numbers; "" for loopback, 0.x or a
   socket that will not say. */
static void fd_local_ip(int fd, char *out, size_t osz) {
    struct sockaddr_in me;
    socklen_t ml = sizeof(me);
    if (!out || !osz) return;
    out[0] = 0;
    memset(&me, 0, sizeof(me));
    if (getsockname(fd, (struct sockaddr *)&me, &ml) != 0 || me.sin_family != AF_INET) return;
    uint32_t v = ntohl(me.sin_addr.s_addr);
    if ((v >> 24) == 0 || (v >> 24) == 127) return;
    snprintf(out, osz, "%u.%u.%u.%u", (v >> 24) & 0xFF, (v >> 16) & 0xFF, (v >> 8) & 0xFF, v & 0xFF);
}

/* IS ANYTHING LISTENING ON ONE OF THIS CONSOLE'S OWN PORTS? Asked over loopback, because that is
   the only address this process can ask about without going out onto the network at all, and
   because a closed port there refuses at once rather than making the caller sit out a timeout.
   The two timeouts are set anyway: this runs on a connection thread, and a probe that hung would
   hold that thread for as long as it hung. Nothing is sent and nothing is read - the handshake IS
   the whole question, and it is the only thing we can honestly say about software that is not
   ours. */
static int port_listening(int port) {
    /* NEVER :9090, whoever asks. GoldHEN's loader stops listening after a bare connect-and-close,
       so a probe there is the one question that breaks the thing it asks about. */
    if (port == 9090) return 0;
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (s < 0) return 0;
    struct timeval tv;
    tv.tv_sec = 1; tv.tv_usec = 0;
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    setsockopt(s, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET;
    a.sin_port = htons((uint16_t)port);
    a.sin_addr.s_addr = inet_addr("127.0.0.1");
    int up = (connect(s, (struct sockaddr *)&a, sizeof(a)) == 0);
    close(s);
    return up;
}

/* WHICH FTP THIS CONSOLE IS RUNNING, or 0 when it is running none.
 *
 * /api/health, /api/engine/state and /api/sources each stated "ftp_online":true and port 2121
 * whatever was there, so the Files row in Settings sat green and printed an address to type on a
 * PS4 where no FTP had ever been loaded. FTP is not ours: it is GoldHEN's, and it is up only if the
 * owner loaded it. /api/helpers was the one route that asked; now they all ask the same function,
 * which is also the only way anyone reading this can tell an answer from an assertion.
 *
 * 2121 first - GoldHEN's own, which onconsole/README.md documents as what this console runs - then
 * 1337, where the other PS4 FTP payloads listen. The PC companion already tries that pair in that
 * order (FTP_FALLBACKS in companion/server.py), so this asks rather than deciding for the user.
 *
 * MEMOISED FOR A MOMENT, because the page asks three of these routes the one question inside a
 * single refresh. The window is far shorter than the 6 s poll, so an FTP the owner has just loaded
 * still lights up on the next tick. The probe runs OUTSIDE the lock: a connect is bounded by the
 * kernel's retries rather than by the timeouts set above, and holding the lock across it would
 * queue every other request thread behind whoever happened to be probing. A thread arriving while a
 * probe is in flight takes the previous answer, which is no worse than probing alone. */
#define FTP_PROBE_TTL_MS 2000
static pthread_mutex_t g_ftp_lock = PTHREAD_MUTEX_INITIALIZER;
static long long       g_ftp_at;
static int             g_ftp_port;
static int             g_ftp_busy;

static int ftp_live_port(void) {
    pthread_mutex_lock(&g_ftp_lock);
    int fresh = g_ftp_at && (now_ms() - g_ftp_at) <= FTP_PROBE_TTL_MS;
    if (fresh || g_ftp_busy) {
        int have = g_ftp_port;
        pthread_mutex_unlock(&g_ftp_lock);
        return have;
    }
    g_ftp_busy = 1;
    pthread_mutex_unlock(&g_ftp_lock);

    int p = port_listening(2121) ? 2121 : (port_listening(1337) ? 1337 : 0);

    pthread_mutex_lock(&g_ftp_lock);
    g_ftp_port = p;
    g_ftp_at   = now_ms();
    g_ftp_busy = 0;
    pthread_mutex_unlock(&g_ftp_lock);
    return p;
}

/* ------------------------------------------------------- the PS4's app.db
 *
 * DIFFERENT SCHEMA FROM THE PS5, same path. The PS5 keeps one tbl_contentinfo; the PS4 keeps a
 * per-user tbl_appbrowse_<userid> (titleId, contentId, titleName, contentSize, category, ...)
 * plus a key/value tbl_appinfo (titleId, key, val) where the installed version lives under
 * APP_VER - which is exactly the field the companion already prefers for CUSA titles.
 *
 * category 'gd' is a real installed game; 'gdi' is a system stub with size 0 (Destiny, Spotify,
 * PS Now and friends ship as those and must never be listed as installed games).
 */

#define MAX_TITLES 512

typedef struct {
    char tid[16];
    char cid[64];
    char name[160];
    char ver[16];
    long long size;
    char category[8];
} ps4_title_t;

typedef struct {
    ps4_title_t *rows;
    int n, max;
    int i_tid, i_cid, i_name, i_size, i_cat;
} browse_ctx_t;

static void browse_cb(void *ctx, int ncol, char **v) {
    browse_ctx_t *c = (browse_ctx_t *)ctx;
    if (c->n >= c->max) return;
    if (c->i_tid < 0 || c->i_tid >= ncol) return;
    const char *tid = v[c->i_tid];
    if (!tid || strlen(tid) < 9) return;
    /* games only: CUSA/NPXS-style ids that are real content */
    const char *cat = (c->i_cat >= 0 && c->i_cat < ncol) ? v[c->i_cat] : "";
    if (!cat || strncmp(cat, "gd", 2)) return;      /* gd = installed game, gdi = system stub */
    if (!strcmp(cat, "gdi")) return;
    ps4_title_t *t = &c->rows[c->n];
    memset(t, 0, sizeof(*t));
    snprintf(t->tid, sizeof(t->tid), "%.15s", tid);
    snprintf(t->category, sizeof(t->category), "%.7s", cat);
    if (c->i_cid >= 0 && c->i_cid < ncol && v[c->i_cid]) snprintf(t->cid, sizeof(t->cid), "%.63s", v[c->i_cid]);
    if (c->i_name >= 0 && c->i_name < ncol && v[c->i_name]) snprintf(t->name, sizeof(t->name), "%.159s", v[c->i_name]);
    if (c->i_size >= 0 && c->i_size < ncol && v[c->i_size]) t->size = atoll(v[c->i_size]);
    c->n++;
}

typedef struct {
    ps4_title_t *rows;
    int n;
    int i_tid, i_key, i_val;
} appinfo_ctx_t;

static void appinfo_cb(void *ctx, int ncol, char **v) {
    appinfo_ctx_t *c = (appinfo_ctx_t *)ctx;
    if (c->i_tid < 0 || c->i_key < 0 || c->i_val < 0) return;
    if (c->i_tid >= ncol || c->i_key >= ncol || c->i_val >= ncol) return;
    const char *tid = v[c->i_tid], *key = v[c->i_key], *val = v[c->i_val];
    if (!tid || !key || !val) return;
    if (strcmp(key, "APP_VER")) return;             /* the installed version, PS4 spelling */
    for (int i = 0; i < c->n; i++)
        if (!strcmp(c->rows[i].tid, tid)) { snprintf(c->rows[i].ver, sizeof(c->rows[i].ver), "%.15s", val); return; }
}

/* Walk sqlite_master for a table whose name starts with `prefix`, then scan it. */
typedef struct { const char *prefix; char name[96]; char sql[4096]; uint32_t root; } find_ctx_t;

static void find_table_cb(void *ctx, int ncol, char **v) {
    find_ctx_t *f = (find_ctx_t *)ctx;
    if (ncol < 5 || f->root) return;
    if (!v[0] || strcmp(v[0], "table")) return;
    if (!v[1] || strncmp(v[1], f->prefix, strlen(f->prefix))) return;
    snprintf(f->name, sizeof(f->name), "%.95s", v[1]);
    snprintf(f->sql, sizeof(f->sql), "%.4095s", v[4] ? v[4] : "");
    f->root = (uint32_t)atoi(v[3] ? v[3] : "0");
}

/* Read the console's own list of installed titles. Returns how many were filled in. */
static int read_console_titles(ps4_title_t *out, int max) {
    long len = 0;
    char *data = slurp(APP_DB_PATH, &len);
    if (!data) return 0;
    sqdb_t db;
    if (sq_open(&db, (const uint8_t *)data, (size_t)len) != 0) { free(data); return 0; }

    find_ctx_t fb = { "tbl_appbrowse_", {0}, {0}, 0 };
    sq_walk(&db, 1, 5, find_table_cb, &fb, 0);
    if (!fb.root) { free(data); return 0; }

    browse_ctx_t bc;
    memset(&bc, 0, sizeof(bc));
    bc.rows = out; bc.max = max;
    bc.i_tid  = sq_col_index(fb.sql, "titleId");
    bc.i_cid  = sq_col_index(fb.sql, "contentId");
    bc.i_name = sq_col_index(fb.sql, "titleName");
    bc.i_size = sq_col_index(fb.sql, "contentSize");
    bc.i_cat  = sq_col_index(fb.sql, "category");
    int ncol = bc.i_cat + 1;
    for (int i = 0; i < 6; i++) { /* widen to the largest index we asked for */ }
    if (bc.i_tid + 1 > ncol) ncol = bc.i_tid + 1;
    if (bc.i_cid + 1 > ncol) ncol = bc.i_cid + 1;
    if (bc.i_name + 1 > ncol) ncol = bc.i_name + 1;
    if (bc.i_size + 1 > ncol) ncol = bc.i_size + 1;
    if (ncol < 1) { free(data); return 0; }
    sq_walk(&db, fb.root, ncol, browse_cb, &bc, 0);

    /* second pass: the installed version out of the key/value table */
    find_ctx_t fa = { "tbl_appinfo", {0}, {0}, 0 };
    sq_walk(&db, 1, 5, find_table_cb, &fa, 0);
    if (fa.root) {
        appinfo_ctx_t ac;
        memset(&ac, 0, sizeof(ac));
        ac.rows = out; ac.n = bc.n;
        ac.i_tid = sq_col_index(fa.sql, "titleId");
        ac.i_key = sq_col_index(fa.sql, "key");
        ac.i_val = sq_col_index(fa.sql, "val");
        int an = ac.i_tid;
        if (ac.i_key > an) an = ac.i_key;
        if (ac.i_val > an) an = ac.i_val;
        if (an >= 0) sq_walk(&db, fa.root, an + 1, appinfo_cb, &ac, 0);
    }
    free(data);
    return bc.n;
}


/* app.pkg WITH BYTES is the only honest proof. Returns its size, or 0. */
static long long installed_app_pkg(const char *tid) {
    for (int i = 0; APP_ROOTS[i]; i++) {
        char p[600];
        struct stat st;
        snprintf(p, sizeof(p), "%s/%s/app.pkg", APP_ROOTS[i], tid);
        if (stat(p, &st) == 0 && S_ISREG(st.st_mode) && st.st_size > 0) return (long long)st.st_size;
    }
    return 0;
}

/* SIZE AND MTIME, because "app.pkg is there" is NOT proof that an install finished.
   It is proof for a FIRST install - there was no file and now there is one. For an UPDATE or a
   reinstall the file is already on disk, at very nearly the same size, from the version being
   replaced. Read as proof it says "finished" one second in, while the transfer is at 8%, and this
   shop then cancelled its own live install and deleted the package it was serving. Measured on
   13.52: `tx stopped (524288/6619136)`, error 0x0, the task gone from the table, app.db carrying
   the new version number and app.pkg still holding the old bytes.
   The console writes /user/app/<tid>/app.pkg at the END, in AppInstallApp, so a CHANGE to that
   file is honest proof for both cases. Returns 1 if the file exists at all. */
static int app_pkg_facts(const char *tid, long long *size, long long *mtime) {
    if (size)  *size = 0;
    if (mtime) *mtime = 0;
    for (int i = 0; APP_ROOTS[i]; i++) {
        char p[600];
        struct stat st;
        snprintf(p, sizeof(p), "%s/%s/app.pkg", APP_ROOTS[i], tid);
        if (stat(p, &st) == 0 && S_ISREG(st.st_mode) && st.st_size > 0) {
            if (size)  *size  = (long long)st.st_size;
            if (mtime) *mtime = (long long)st.st_mtime;
            return 1;
        }
    }
    return 0;
}

/* WHERE A TITLE PROVES ITSELF DEPENDS ON WHAT WAS INSTALLED, and getting this wrong hangs a job
 * for ever rather than failing it.
 *
 * Measured: an UPDATE for Subnautica was installed and the job sat at "installing" indefinitely,
 * which the PC reported as 99% with no end. The install had in fact been handed over correctly - but
 * the finished check only ever looked at /user/app/<TID>/app.pkg, and the console writes an update to
 * /user/patch/<TID>/patch.pkg. A base game's file was never going to appear, so the job could never
 * reach a verdict either way.
 *
 * Categories are the package's own word for what it is, out of its param.sfo: gd a game, gp a patch,
 * ac additional content. With no category known - a caller that did not say - a change in ANY of the
 * three is accepted, because the alternative is the hang this replaces. */
static int title_proof_facts(const char *tid, const char *cat,
                             long long *size, long long *mtime) {
    if (size)  *size = 0;
    if (mtime) *mtime = 0;
    if (!tid || !tid[0]) return 0;
    int want_app   = !cat || !cat[0] || !strcmp(cat, "gd");
    int want_patch = !cat || !cat[0] || !strcmp(cat, "gp");
    int want_ac    = !cat || !cat[0] || !strcmp(cat, "ac");

    struct stat st;
    char p[700];
    if (want_app && app_pkg_facts(tid, size, mtime)) return 1;
    if (want_patch) {
        for (int i = 0; APP_ROOTS[i]; i++) {
            /* /user/app -> /user/patch, the same drive, the console's own layout */
            const char *root = APP_ROOTS[i];
            const char *tail = strstr(root, "/app");
            if (!tail) continue;
            snprintf(p, sizeof(p), "%.*s/patch/%s/patch.pkg",
                     (int)(tail - root), root, tid);
            if (stat(p, &st) == 0 && S_ISREG(st.st_mode) && st.st_size > 0) {
                if (size)  *size  = (long long)st.st_size;
                if (mtime) *mtime = (long long)st.st_mtime;
                return 1;
            }
        }
    }
    if (want_ac) {
        for (int i = 0; APP_ROOTS[i]; i++) {
            const char *root = APP_ROOTS[i];
            const char *tail = strstr(root, "/app");
            if (!tail) continue;
            snprintf(p, sizeof(p), "%.*s/addcont/%s", (int)(tail - root), root, tid);
            DIR *d = opendir(p);
            if (!d) continue;
            struct dirent *e;
            long long newest = 0, bytes = 0;
            while ((e = readdir(d))) {
                if (e->d_name[0] == '.') continue;
                char q[900];
                snprintf(q, sizeof(q), "%s/%s/ac.pkg", p, e->d_name);
                if (stat(q, &st) == 0 && S_ISREG(st.st_mode) && st.st_size > 0) {
                    if ((long long)st.st_mtime > newest) {
                        newest = (long long)st.st_mtime;
                        bytes  = (long long)st.st_size;
                    }
                }
            }
            closedir(d);
            if (newest) {
                if (size)  *size  = bytes;
                if (mtime) *mtime = newest;
                return 1;
            }
        }
    }
    return 0;
}

static int icon_path_for(const char *tid, char *out, size_t outsz) {
    struct stat st;
    snprintf(out, outsz, "%s/%s/icon0.png", APPMETA_ROOT, tid);
    if (stat(out, &st) == 0 && S_ISREG(st.st_mode)) return 1;
    for (int i = 0; APP_ROOTS[i]; i++) {
        snprintf(out, outsz, "%s/%s/sce_sys/icon0.png", APP_ROOTS[i], tid);
        if (stat(out, &st) == 0 && S_ISREG(st.st_mode)) return 1;
    }
    out[0] = 0;
    return 0;
}

/* ------------------------------------------------------------ the PC peers
   Each companion announces itself; we keep them all and hand the list to the page so it can pick
   one. Same contract as the PS5 build's /api/companion and /api/register-pc. */

#define PC_MAX 8
/* up_fail_ms: WHEN THIS PC LAST LEFT A RELEASE QUESTION UNANSWERED (E7). A field of its own, so
   only that PC sits out PC_FAIL_BACKOFF_MS while the next one in line is asked, and its own
   announcement every 8 s does not end the minute. */
/* id: WHICH MACHINE THIS IS (4.0.4), the device id its announcement names - see pc_set_identity.
   Last, so nothing that lists the fields before it in order moves. */
typedef struct { char ip[24]; int port; char name[64]; long long last_ms; char ver[16];
                 long long up_fail_ms; char id[24]; } pcpeer_t;
/* AN ENTRY RETIRED BY pc_set_identity: older than any reader's window on a clock that may start at
   boot, and the first slot pc_register hands to a new PC. */
#define PC_RETIRED_MS (-(1LL << 60))
static pcpeer_t g_pcs[PC_MAX];
static pthread_mutex_t g_pcs_lock = PTHREAD_MUTEX_INITIALIZER;
/* THIS CONSOLE'S OWN ADDRESS AS A PC REACHED IT (the PS5's g_self_heard): the local end of the
   connection the last announcement came on. lan_ip_str stays at 127.0.0.1 on a network with no
   default route, so without this the rule could not tell this console's own address from another
   machine's there. */
static char g_self_heard[24];
static pthread_mutex_t g_self_lock = PTHREAD_MUTEX_INITIALIZER;

/* WHAT MAY BE KEPT AS A PC (3.99.5). /api/register-pc is a GET that any device on the network - or
   a page open in this console's own browser - can send, and what it leaves here is dialled: by
   the release question this console asks a PC (E7, pms_companion_first) and by every window that
   adopts a PC from /api/companion. So an announcement is kept only when it names ANOTHER MACHINE:
   four dotted numbers, never this console's loopback or its own address, and never one of
   GoldHEN's ports - a bare connection to its loader on 9090 stops it listening for the rest of the
   boot. Four dotted numbers also keep a quote out of every reply that prints the address.
   THE PS5'S RULE, WORD FOR WORD (pms_pc_addr_ok, shared/pms_keep.h), so both consoles keep the same
   PCs: it also refuses the ports of the PS5's own stack on any address - its ELF loaders read an
   HTTP request as a payload, and the other console on the network is an address too. One copy,
   so the two consoles cannot drift apart again. pc_register keeps nothing else, and every reader
   that dials or offers an entry asks again (pc_table_fresh, below): this console's own address can
   move onto an entry that was another machine's when it was kept. 1 when it may be kept. */
static int pc_addr_ok(const char *ip, int port) {
    char heard[24];
    pthread_mutex_lock(&g_self_lock);
    snprintf(heard, sizeof(heard), "%s", g_self_heard);
    pthread_mutex_unlock(&g_self_lock);
    if (heard[0] && ip && !strcmp(ip, heard)) return 0;     /* this console, as a PC reached it */
    return pms_pc_addr_ok(ip, port, lan_ip_str());
}

/* REMEMBERED FROM AN ARRIVAL: `ip` is the local end of a connection this console accepted
   (fd_local_ip). "" - loopback, or a socket that would not say - leaves the last one in place; a
   new one replaces it, so an address this console has left (a new lease) is another machine's
   again. */
static void pc_self_heard(const char *ip) {
    if (!ip || !ip[0]) return;
    pthread_mutex_lock(&g_self_lock);
    snprintf(g_self_heard, sizeof(g_self_heard), "%s", ip);
    pthread_mutex_unlock(&g_self_lock);
}

static void pc_register(const char *ip, int port, const char *name, const char *ver) {
    if (!pc_addr_ok(ip, port)) return;
    pthread_mutex_lock(&g_pcs_lock);
    int slot = -1, oldest = 0;
    for (int i = 0; i < PC_MAX; i++) {
        if (!g_pcs[i].ip[0]) { if (slot < 0) slot = i; continue; }
        if (!strcmp(g_pcs[i].ip, ip)) { slot = i; break; }
        if (g_pcs[i].last_ms < g_pcs[oldest].last_ms) oldest = i;
    }
    if (slot < 0) slot = oldest;
    /* A SLOT HANDED TO ANOTHER MACHINE STARTS EMPTY. With the table full the least recently seen
       entry is reused, and name and version are written only when an announcement carries them,
       so a PC that sent neither showed the old PC's name in the Devices panel and ranked by the
       old PC's version in /api/companion's order and in the release ask (E6, E7). THE SAME PC ON
       ANOTHER PORT is another program: it keeps its name, not the release back-off of the one
       before it. An announcement on the same address and port leaves that back-off alone. */
    if (strcmp(g_pcs[slot].ip, ip)) memset(&g_pcs[slot], 0, sizeof(g_pcs[slot]));
    else if (g_pcs[slot].port != port) g_pcs[slot].up_fail_ms = 0;
    snprintf(g_pcs[slot].ip, sizeof(g_pcs[slot].ip), "%.23s", ip);
    g_pcs[slot].port = port;
    if (name && *name) snprintf(g_pcs[slot].name, sizeof(g_pcs[slot].name), "%.63s", name);
    if (ver && *ver)   snprintf(g_pcs[slot].ver, sizeof(g_pcs[slot].ver), "%.15s", ver);
    g_pcs[slot].last_ms = now_ms();
    pthread_mutex_unlock(&g_pcs_lock);
}

/* ONE MACHINE, ONE ENTRY, WHEREVER IT MOVES (4.0.4, the PS5's pc_set_identity). pc_register keys on
   the address, so a PC that changed address - a laptop moved from its cable to Wi-Fi - took a second
   slot and was listed twice for the ten minutes PC_STALE_MS keeps a quiet entry, once at an address
   nothing answered any more. Called after pc_register with the id the same announcement named: the
   entry at that address takes it, and any other entry holding it - the same machine at its old
   address - is retired at once (PC_RETIRED_MS), its id gone. An address another machine announced
   before starts with no version or back-off of that machine; the name was just written by
   pc_register when the announcement carried one. A PC that names no id changes nothing here. */
static void pc_set_identity(const char *ip, int port, const char *id) {
    if (!ip || !ip[0] || !id || !id[0]) return;
    pthread_mutex_lock(&g_pcs_lock);
    int at = -1;
    for (int i = 0; i < PC_MAX; i++)
        if (g_pcs[i].port == port && !strcmp(g_pcs[i].ip, ip)) { at = i; break; }
    if (at >= 0) {
        pcpeer_t *e = &g_pcs[at];
        if (e->id[0] && strcmp(e->id, id)) e->up_fail_ms = 0;
        snprintf(e->id, sizeof(e->id), "%s", id);
        for (int i = 0; i < PC_MAX; i++) {
            if (i == at || !g_pcs[i].ip[0] || strcmp(g_pcs[i].id, id)) continue;
            if (!e->name[0] && g_pcs[i].name[0]) snprintf(e->name, sizeof(e->name), "%s", g_pcs[i].name);
            g_pcs[i].last_ms = PC_RETIRED_MS;
            g_pcs[i].id[0] = 0;
        }
    }
    pthread_mutex_unlock(&g_pcs_lock);
}

/* THE TABLE AS A DIAL OR A WINDOW MAY SEE IT (3.99.5, the PS5's pc_table_fresh): copied under the
   lock, then every slot that has been quiet for longer than `stale_ms`, or is no longer another
   machine's (pc_addr_ok), blanked - outside the lock, because pc_addr_ok asks lan_ip_str, which opens
   a socket. An entry kept while it was another machine's stayed dialled by the release question and
   offered to every window after this console took that address (a new lease), until it went quiet.
   The release question (pms_companion_first) and the /api/companion, /api/pcs, /api/network and
   /api/sources replies read only this. */
static void pc_table_fresh(pcpeer_t pcs[PC_MAX], long long stale_ms) {
    pthread_mutex_lock(&g_pcs_lock);
    memcpy(pcs, g_pcs, sizeof(pcpeer_t) * PC_MAX);
    pthread_mutex_unlock(&g_pcs_lock);
    long long now = now_ms();
    for (int i = 0; i < PC_MAX; i++)
        if (pcs[i].ip[0] && (now - pcs[i].last_ms > stale_ms || !pc_addr_ok(pcs[i].ip, pcs[i].port)))
            pcs[i].ip[0] = 0;
}

/* HOW LONG A PC STAYS ON THE LIST AFTER IT STOPS ANNOUNCING ITSELF.
 *
 * A companion re-announces every 8 seconds while this console is up, so silence is real evidence
 * that it has gone. Nothing aged these entries out, on either console, and it cost the owner a
 * real symptom: a companion started on a spare port (a test run) announced itself, exited, and the
 * console went on offering http://<pc>:8791 to the page for hours. The page only walks down to a
 * dead entry when the live PC is briefly away - during a rebuild, say - and then the console's
 * browser is seen trying to reach a port nothing is listening on.
 *
 * Ten minutes, not ten seconds. A PC that is restarting - which is exactly what happens when the
 * owner installs a new build of it - must not be forgotten while it comes back, and the sort below
 * already puts the live one first, so a stale entry costs nothing until it is the only one left.
 * The window is long enough to survive a restart and short enough that a companion which is really
 * gone stops being offered. */
#define PC_STALE_MS (10 * 60 * 1000LL)

/* Which PC should the page try first: THE NEWEST BUILD, THEN THE LOWEST ADDRESS (3.99.5).
 *
 * "Heard from most recently" changed every eight seconds, as each PC announced itself in turn, so two
 * windows on one console - the PS4's own page and a phone - adopted different PCs and showed two
 * different answers about the same console. A deterministic order keeps every window on one PC:
 * the newest companion build first (rule V, ver_cmp - an old companion brings back behaviour that
 * was removed, which is why the PS5 already ranks this way), then the address. last_ms only decides
 * who is dropped as stale (PC_STALE_MS), never the order.
 *
 * Returns 1 when b should come before a. */
static int ver_cmp(const char *, const char *);
static unsigned long pc_ip_num(const char *ip) {
    unsigned long v = 0;
    unsigned o[4] = { 0, 0, 0, 0 };
    if (sscanf(ip, "%u.%u.%u.%u", &o[0], &o[1], &o[2], &o[3]) != 4) return 0xFFFFFFFFUL;
    for (int i = 0; i < 4; i++) v = (v << 8) | (o[i] & 0xFF);
    return v;
}
static int pc_better(const pcpeer_t *a, const pcpeer_t *b) {
    if (!b->ip[0]) return 0;
    if (!a->ip[0]) return 1;
    int c = ver_cmp(b->ver, a->ver);
    if (c == 1) return 1;
    if (c == -1) return 0;
    /* the same build, or one that cannot be compared: a PC that says its build beats one that does
       not, and then the lower address wins - the same answer whichever slot either one sits in */
    if (b->ver[0] && !a->ver[0]) return 1;
    if (a->ver[0] && !b->ver[0]) return 0;
    unsigned long ia = pc_ip_num(a->ip), ib = pc_ip_num(b->ip);
    if (ib != ia) return ib < ia;
    return b->port < a->port;
}

/* ---------------------------------------------------------- the install lane
 *
 * BGFT. We hand the console a URL on the companion and it downloads and installs by itself.
 * Every symbol is resolved by name at startup; a missing one means this route refuses in words
 * rather than crashing. See bgft.h for where the signatures come from.
 */

static pfn_bgft_init_t       bgft_init_fn;
static pfn_bgft_register_t   bgft_register_fn;
static pfn_bgft_start_t      bgft_start_fn;
static pfn_bgft_stop_t       bgft_stop_fn;
static pfn_bgft_unregister_t bgft_unreg_fn;
static pfn_bgft_progress_t   bgft_progress_fn;
static pfn_ai_tid_from_pkg_t   ai_tid_from_pkg_fn;
static pfn_ai_exists_t         ai_exists_fn;
static pfn_ai_prep_overwrite_t ai_prep_overwrite_fn;
static pfn_ai_install_pkg_t    ai_install_pkg_fn;
static pfn_ai_progress_info_t  ai_progress_info_fn;
static pfn_ai_is_installing_t  ai_is_installing_fn;
static int  g_bgft_ready = 0;
static void *g_bgft_heap = NULL;
#define BGFT_HEAP_SIZE (1 * 1024 * 1024)

/* the one job we are following, so /api/engine/job can answer the companion */
static pthread_mutex_t g_job_lock = PTHREAD_MUTEX_INITIALIZER;
static struct job_slot {
    int  active;
    OrbisBgftTaskId task;
    char tid[16];
    char cid[64];
    char name[160];
    char uri[1024];
    long long job_id;
    long long started_ms;
    long long done, total;
    /* LAST SEEN, as distinct from the start-of-job snapshot in base_size/base_mtime. The movement
       test needs "has it changed since the previous poll"; `replaced` further down needs "has it
       changed since the job began". One pair cannot answer both, and using base_* for movement made
       that test fire either never or always. */
    long long last_size, last_mtime;
    int last_seen;
    long long expect;      /* the package size the companion told us, for the finished check */
    long long seen_total;  /* the widest total BGFT ever claimed for this job - see job_refresh */
    long long base_size;   /* app.pkg for this title BEFORE this install started, and whether     */
    long long base_mtime;  /* there was one at all - the finished check compares against these,   */
    int  base_had;         /* because an update starts with the file already present.             */
    int  released;         /* its BGFT task has been handed back - do it once, not per poll */
    char cat[8];           /* the package's own category: gd a game, gp a patch, ac add-on. It
                              decides WHERE the finished install proves itself - see
                              title_proof_facts - and an update that is looked for in the base
                              game's place is a job that can never finish. */
    long long last_move_ms;/* when this job last did something: more bytes, or its file changed.
                              A job that stops moving has to end in a sentence, not in silence. */
    int  direct;           /* installed with the console's own installer, so it has no BGFT task
                              and its progress comes from AppInstUtil - see job_refresh */
    char state[24];        /* idle | downloading | installed | error */
    char msg[256];
    unsigned rc;
    int  held;             /* "+ Queue" put it here and it has not been started yet. The PS5 build
                              has had this since the day the queue existed; this one ignored
                              mode:"queued" entirely and installed on the spot, so the button that
                              exists to POSTPONE an install started one. */
    long long want_size;   /* WHAT BGFT WILL ASK FOR WHEN THIS IS RELEASED, kept beside the url.
                              A task needs the CONTENT id and the REAL size: a title id alone is
                              refused with 0x80990008 and a size of 0 is refused outright. The
                              on-console install route passed neither - it derived an id from the
                              package's FILE NAME, which yields a title id for any file named
                              "<Game>-CUSA#####.pkg", so every start answered "the console refused
                              this package". Measured: rc=0x80990008 id=CUSA02365 size=0. */
    char want_cid[64];
    char want_type[8];
    char taken[136];       /* the release of the package being installed, from the note this
                              console wrote beside it when it fetched it - written to TAKEN_DIR
                              once the install has really finished. See install_local_pkg.
                              "<tag>" or "<tag>\n<sha256>": the second line is carried over when
                              the package's own note has one (see p4_note_text), which is why
                              this is wider than a 40-character tag needs. */
} g_job;

/* ---------------------------------------------------------------- claiming the slot
 *
 * THE BUSY CHECK WAS CHECK-THEN-ACT, AND THE GAP WAS A WHOLE BGFT REGISTRATION WIDE.
 *
 * Every route that starts a transfer read `active` under the lock, RELEASED the lock, called
 * bgft_install_url() - which registers a task with the console and starts it - and only then took
 * the lock again to fill the slot in. Two requests arriving inside that gap both read "not busy",
 * both registered a task, and the second overwrote the slot: the first task went on downloading
 * with nothing following it, while progress, the finished check and the cancel button all described
 * the second package. That is the exact failure the busy check was added to prevent - it narrowed
 * the window instead of closing it. Five routes had the shape: install_local_pkg,
 * /api/engine/install-spawn, /api/queue/start, a row's /retry, and POST /api/install. (The
 * mode:"queued" branch never did: it tests and fills under one lock hold, which is the pattern
 * this brings to the rest.)
 *
 * The test and the claim happen under ONE lock hold now, and the registration runs against a slot
 * that is already marked taken. Between the claim and the commit the slot is active while
 * task is still BGFT_INVALID_TASK_ID, and g_job_claim holds that claim's token.
 *
 * WHY NOTHING ASKS BGFT ABOUT THAT SLOT. What the service does when handed a task id it never
 * issued is not written down in bgft.h, in any header this builds against, or anywhere in this
 * repo - and this payload runs as root inside a shared system daemon, where finding out by trying
 * is how you take the console down with you. The file already encodes the answer as a convention:
 * bgft_release() returns early on BGFT_INVALID_TASK_ID rather than passing it on. Everything that
 * could otherwise reach the service during a claim now follows that same convention - job_refresh()
 * skips its poll, the stranded-task sweeper does not run, and the two cancel routes guard the stop
 * call they were making unguarded. No invalid id is handed to BGFT, so what it would do with one
 * stays unknown and stays irrelevant.
 */
static struct job_slot g_job_before;      /* the row as it was, for an abort to put back */
static long long       g_job_claim;       /* which claim is outstanding, or 0 for none */
static long long       g_job_claim_seq;   /* hands out claim tokens; never reused */
static long long       g_job_claim_ms;    /* when, so a leaked claim cannot wedge the slot */
/* WHY A TOKEN AND NOT A FLAG. The first version of this committed against a boolean - "is a claim
   outstanding" - and that is not the question. A cancel arriving mid-registration clears the claim,
   which is correct and is what lets the committer know to hand its task back; but it also leaves
   the slot free, so a SECOND install can claim it before the first returns from bgft_install_url.
   The first would then find the boolean set again, believe the claim was still its own, and write
   its task id over the second one's row: two live tasks, one slot, and the loser downloading with
   nothing following it. That is the bug this change removes, reintroduced by the fix for it.
   A token makes the test identity instead of existence - you can only commit the claim you
   opened. */

/* Long enough that no honest registration reaches it - bgft_install_url is a handful of service
   calls and has never been seen to take seconds - and short enough that if a claim ever did leak,
   the console frees itself instead of needing the payload reloaded. That lock-out, arrived at by a
   different route, is a bug this shop has already shipped once. */
#define JOB_CLAIM_TIMEOUT_MS (3 * 60 * 1000LL)

typedef enum {
    JOB_CLAIM_FRESH,   /* a new install: the slot must be free, or holding a finished job */
    JOB_CLAIM_DIRECT,  /* the same, for the console's own installer - no task, ever */
    JOB_CLAIM_HELD,    /* /api/queue/start: a queued row waiting to be released */
    JOB_CLAIM_RETRY    /* a row that failed and still knows the url it failed on */
} job_claim_kind;

/* What a caller needs out of the row it just claimed. A FRESH caller brings its own and passes
   NULL; HELD and RETRY have nothing else to install from, which is the whole point of a queue on a
   console with no PC in the room. */
typedef struct {
    char uri[1024];
    char cid[64];
    char type[8];
    char name[160];
    long long size;
} job_claim_out;

/* The claim's TOKEN when the slot is taken, or 0 - in which case nothing was touched and the
   caller must refuse. The caller MUST reach job_claim_abort(tok), or a commit that tests the token,
   on every path out. */
static long long job_claim(job_claim_kind kind, job_claim_out *out) {
    pthread_mutex_lock(&g_job_lock);
    int ok = 0;
    switch (kind) {
    case JOB_CLAIM_FRESH:
    case JOB_CLAIM_DIRECT:
        /* The same test the routes each used to spell out for themselves, in one place. */
        ok = !(g_job.active && strcmp(g_job.state, "installed") && strcmp(g_job.state, "error"));
        break;
    case JOB_CLAIM_HELD:
        ok = g_job.held && !g_job.active && g_job.uri[0];
        break;
    case JOB_CLAIM_RETRY:
        ok = g_job.uri[0] && (!g_job.active || !strcmp(g_job.state, "error"));
        break;
    }
    if (!ok || g_job_claim) { pthread_mutex_unlock(&g_job_lock); return 0; }

    g_job_before = g_job;
    if (out) {
        snprintf(out->uri,  sizeof(out->uri),  "%s", g_job.uri);
        snprintf(out->cid,  sizeof(out->cid),  "%s", g_job.want_cid);
        snprintf(out->type, sizeof(out->type), "%s", g_job.want_type);
        snprintf(out->name, sizeof(out->name), "%s", g_job.name);
        out->size = g_job.want_size;
    }
    /* FRESH and DIRECT start from nothing; HELD and RETRY keep the url they are about to reuse. */
    if (kind == JOB_CLAIM_FRESH || kind == JOB_CLAIM_DIRECT) memset(&g_job, 0, sizeof(g_job));
    /* A RETRY IS A NEW ATTEMPT, NOT A CONTINUATION. done, total, rc and seen_total survived the claim
       because only FRESH and DIRECT memset the slot - so a retry published the FAILED attempt's error
       code and percentage until the first poll overwrote them, and if it failed again before that the
       owner read the previous failure's code as if it were this one's. The url, name and want_* stay:
       that is what a retry retries. */
    if (kind == JOB_CLAIM_RETRY) {
        g_job.done = g_job.total = g_job.seen_total = 0;
        g_job.rc = 0;
        g_job.base_had = 0; g_job.base_size = 0; g_job.base_mtime = 0;
        g_job.last_seen = 0; g_job.last_size = 0; g_job.last_mtime = 0;
    }
    g_job.active   = 1;
    g_job.held     = 0;
    g_job.released = 0;
    g_job.direct   = (kind == JOB_CLAIM_DIRECT);
    g_job.task     = BGFT_INVALID_TASK_ID;
    snprintf(g_job.state, sizeof(g_job.state), "downloading");
    snprintf(g_job.msg, sizeof(g_job.msg), "Handing it to the console");
    g_job_claim    = ++g_job_claim_seq;
    g_job_claim_ms = now_ms();
    long long mine = g_job_claim;
    pthread_mutex_unlock(&g_job_lock);
    return mine;
}

/* Put the row back exactly as it was. A held row is held again and a failed row can still be
   retried - which is why this restores a copy rather than clearing the slot. */
static void job_claim_abort(long long tok) {
    pthread_mutex_lock(&g_job_lock);
    /* Only OUR claim. If a cancel already took it, the row belongs to whatever came after and
       restoring the copy we saved would undo their work as well as ours. */
    if (tok && g_job_claim == tok) {
        g_job = g_job_before;
        g_job_claim = 0;
    }
    pthread_mutex_unlock(&g_job_lock);
}

/* Call with the lock HELD, from inside a commit: is the slot still the one we claimed? */
static int job_claim_is_mine_locked(long long tok) {
    return tok && g_job_claim == tok;
}

/* ============================ MEMORY: CAN WE REACH A PROCESS? ============================
 *
 * Read the file header first - this is the one thing that stands between this console and the
 * cheat engine, and everything below is measurement, not capability.
 *
 * THE STUB IS COPIED, NOT WRITTEN. This is ps4-payload-sdk's crt/syscall.h __syscall, verbatim
 * (GPLv3, the same SDK whose crt this payload already links). It is here rather than included
 * because crt/ is internal to the SDK build and is not on our include path. Do not "tidy" it: the
 * clobber list and the carry-flag output are the error convention this kernel uses, and a syscall
 * stub written from memory is exactly the class of guess this project has a scar from.
 */
static inline long pms_syscall(long n, ...) {
    long a1 = 0, a2 = 0, a3 = 0, a4 = 0, a5 = 0, a6 = 0;
    __builtin_va_list ap;
    unsigned long ret;
    char err;

    __builtin_va_start(ap, n);
    a1 = __builtin_va_arg(ap, long);
    a2 = __builtin_va_arg(ap, long);
    a3 = __builtin_va_arg(ap, long);
    a4 = __builtin_va_arg(ap, long);
    a5 = __builtin_va_arg(ap, long);
    a6 = __builtin_va_arg(ap, long);
    __builtin_va_end(ap);

    register long r10 asm("r10") = a4;
    register long r8  asm("r8")  = a5;
    register long r9  asm("r9")  = a6;

    asm("syscall"
        : "=a"(ret), "=@ccc"(err), "+r"(r10), "+r"(r8), "+r"(r9)
        : "a"(n), "D"(a1), "S"(a2), "d"(a3)
        : "rcx", "r11", "memory");

    return err ? -ret : ret;
}

/* All four numbers below are read from the SDK, not chosen. crt/syscall.h for 573; crt/mdbg.c for
   the two memory operations and for the fact that cmd.type is 1. */
#define PMS_SYS_MDBG_CALL 573
#define PMS_MDBG_READ     0x12
#define PMS_MDBG_WRITE    0x13

typedef struct { unsigned long type, cmd; } pms_mdbg_cmd_t;
typedef struct { int pid; unsigned long src, dst, len; } pms_mdbg_args_t;
typedef struct { int status; unsigned long len; } pms_mdbg_res_t;

/* ONE memory operation, with NO credential juggling.
 * The SDK's mdbg_memop() elevates to SCE_AUTHID_COREDUMP through kexec before calling, and that is
 * the only reason it cannot work here. This issues the same syscall with the same three structures
 * and nothing else, so what comes back is the kernel's own answer about the credentials GoldHEN
 * left us with. `res` is filled for the caller: a probe wants the status and length, not a verdict.
 */
static long pms_mdbg_op(int op, pms_mdbg_args_t *a, pms_mdbg_res_t *res) {
    pms_mdbg_cmd_t cmd;
    cmd.type = 1;
    cmd.cmd  = (unsigned long)op;
    res->status = 0;
    res->len    = 0;
    return pms_syscall(PMS_SYS_MDBG_CALL, (long)&cmd, (long)a, (long)res);
}

/* ============================================================================================
 * THE JAILBREAK'S OWN KERNEL GATEWAY - read/write another process, the PS4 way.
 *
 * The PS5 reaches a running game's memory through kernel access its jailbreak hands our payload.
 * On the PS4 the two direct doors to that (mdbg 573, ptrace 26) are shut for us - measured. The
 * jailbreak on this console installs a gateway of its own instead: one indirect syscall, number
 * 500, dispatched by a command word, and its own memory tooling goes through it. We use it the way
 * we use the PS5's kernel access - it is what the jailbreak provides, not a second app running
 * inside the game (that approach hung games and is gone).
 *
 * gh_orbis_syscall IS COPIED VERBATIM from the SDK's own source/Syscall.c - the INDIRECT form:
 * rax = 0, the real number (500) travels in the first argument. Our existing pms_syscall uses the
 * DIRECT form (number in rax) and that is a different calling convention which the binaries on
 * this console are NOT observed to use for this gateway (they issue mov edi,500 - number in edi),
 * so it must not be reused here. The structs and command numbers are the SDK header's, verbatim.
 * ============================================================================================ */
__asm__(
    ".att_syntax prefix\n"
    ".globl gh_orbis_syscall\n"
    "gh_orbis_syscall:\n"
    "  movq $0, %rax\n"
    "  movq %rcx, %r10\n"
    "  syscall\n"
    "  jb 1f\n"
    "  retq\n"
    "1:\n"
    "  pushq %rax\n"
    "  callq __error\n"
    "  popq %rcx\n"
    "  movl %ecx, 0(%rax)\n"
    "  movq $0xFFFFFFFFFFFFFFFF, %rax\n"
    "  movq $0xFFFFFFFFFFFFFFFF, %rdx\n"
    "  retq\n"
);
extern long gh_orbis_syscall(long num, ...);

/* SDK header include/GoldHEN.h, verbatim. The command numbers and the two structs. */
#define GH_SDK_CMD_VERSION       0
#define GH_SDK_CMD_PROCESS_INFO  4
#define GH_SDK_CMD_PROCESS_RW    5
#define GH_SDK_VERSION_EXPECTED  0x00000100
#define GH_SDK_SYSCALL           500

typedef struct {
    int pid;
    char name[40];
    char path[64];
    char titleid[16];
    char contentid[64];
    char version[6];
    unsigned long base_address;
} __attribute__((packed)) gh_proc_info_t;

typedef struct {
    unsigned long address;
    void *data;
    unsigned long length;
    unsigned long write_flags;
} __attribute__((packed)) gh_proc_rw_t;

/* jailbreak_backup, verbatim from the SDK header include/GoldHEN.h. Opaque to us: cmd 2 fills it,
   cmd 3 restores from it, and we never modify a field between the two. */
#define GH_SDK_CMD_JAILBREAK    2
#define GH_SDK_CMD_UNJAILBREAK  3
typedef struct {
    unsigned int  cr_uid;
    unsigned int  cr_ruid;
    unsigned int  cr_rgid;
    unsigned int  cr_groups;
    unsigned long cr_paid;
    unsigned long cr_caps[2];
    void *cr_prison;
    void *fd_cdir;
    void *fd_jdir;
    void *fd_rdir;
} gh_jailbreak_backup_t;

/* Handles from dlopen, kept so we can search them by name.
   RTLD_DEFAULT ALONE IS NOT ENOUGH: measured on 13.52, every BGFT symbol came back NULL from the
   default scope and resolved fine from the handle of the library we opened. The first build of
   this file searched only RTLD_DEFAULT and refused every install with "BGFT is incomplete on this
   firmware", which was our own lookup being wrong, not the console lacking the calls. */
#define DL_MAX 8
static void *g_dl[DL_MAX];
static int   g_dl_n;

static void *dlsym_any(const char *sym) {
    void *p = dlsym(RTLD_DEFAULT, sym);
    for (int i = 0; !p && i < g_dl_n; i++) p = dlsym(g_dl[i], sym);
    return p;
}

/* ---- WHICH GAME IS RUNNING -------------------------------------------------------------------
 * Every number and every name here was read off this machine, and the one thing the two PS4
 * toolchains disagreed about was settled by asking the console (see the file-level note on
 * /api/engine/proclist).
 *
 *   sceSystemServiceGetAppIdOfBigApp()  - the PS4 name. The PS5 half of this repo calls
 *     sceSystemServiceGetAppIdOfRunningBigApp, which does not exist on a PS4; copying the PS5's
 *     name over is precisely the mistake this file's old comment warned about.
 *   sceKernelGetAppInfo(pid, info)      - libkernel, and it needs libkernel to have been dlopen'd
 *     (it is, now - it resolved from nowhere until it was added to bgft_bootstrap's list).
 *   title id at info+16, 10 bytes       - MEASURED on 13.52. Offset 12 was empty on all 63.
 */
#define PMS_APPINFO_TID_OFF 16
#define PMS_APPINFO_TID_LEN 10

static pthread_mutex_t g_rt_lock = PTHREAD_MUTEX_INITIALIZER;
static char      g_rt_id[16];
static long long g_rt_at;
#define RT_TTL_MS 2000

/* The title id of the foreground game, or "" when no game is running.
   Never fails loudly: an empty string is the honest answer to "I could not tell", and that is what
   the page already treats as "no game to highlight". */
/* THE ONLY THING /api/health CALLS. A copy out of the cache under the mutex - no syscalls, no
   process walk, no way to block. Everything expensive happens in rt_thread() below.

   This used to do the work inline, and when a game crashed mid-load the call never returned:
   /api/health connected and hung for ever while GET / served the whole 1.2 MB page in 34 ms, so
   the UI sat on "please wait" with nothing to fail on. Every poll from every device then started
   another copy of the same walk. A stale title id is a harmless answer; a health route that does
   not answer takes the entire app down on every device at once. */
static void running_title_id(char *out, size_t n) {
    if (!n) return;
    pthread_mutex_lock(&g_rt_lock);
    snprintf(out, n, "%s", g_rt_id);
    pthread_mutex_unlock(&g_rt_lock);
}

/* The expensive half, on its own thread and nowhere near a request.
   If THIS blocks on a dying process the only consequence is that the cached answer stops being
   refreshed - the shop keeps serving, which is the entire reason for the split. */
static void rt_refresh_once(void) {
    char found[16];
    found[0] = 0;

    int (*bigapp)(void) = (int (*)(void))dlsym_any("sceSystemServiceGetAppIdOfBigApp");
    int (*getappinfo)(pid_t, void *) = (int (*)(pid_t, void *))dlsym_any("sceKernelGetAppInfo");
    int app_id = (bigapp && getappinfo) ? bigapp() : -1;

    /* A game, and only a game. With nothing running this call answers with a non-positive id and
       there is nothing to look up - the system processes all carry NPXS ids and must never be
       reported as "the running game". */
    if (app_id > 0) {
        int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
        size_t need = 0;
        if (!sysctl(mib, 4, NULL, &need, NULL, 0) && need) {
            need += need / 8 + 8192;
            char *buf = (char *)malloc(need);
            if (buf) {
                if (!sysctl(mib, 4, buf, &need, NULL, 0)) {
                    for (char *p = buf; p < buf + need; ) {
                        struct kinfo_proc *ki = (struct kinfo_proc *)p;
                        if (ki->ki_structsize <= 0 || p + ki->ki_structsize > buf + need) break;
                        p += ki->ki_structsize;

                        unsigned char info[0x100];
                        memset(info, 0, sizeof(info));
                        if (getappinfo(ki->ki_pid, info)) continue;
                        if (*(unsigned int *)info != (unsigned int)app_id) continue;

                        char tid[PMS_APPINFO_TID_LEN + 1];
                        memcpy(tid, info + PMS_APPINFO_TID_OFF, PMS_APPINFO_TID_LEN);
                        tid[PMS_APPINFO_TID_LEN] = 0;
                        for (int i = 0; tid[i]; i++)
                            if (tid[i] < 32 || tid[i] > 126) { tid[i] = 0; break; }
                        /* A GAME, AND ONLY A GAME - which is what the comment at the top of
                           this function has always said and what the PS5 does at the same point.
                           This used to accept NPXS as well, and NPXS is precisely what it must
                           not accept: those are the system processes, and the shell, the store and
                           THE BROWSER are all of them. So the moment the owner opened this page on
                           the console itself, the "running game" became a system app - matching no
                           card in the library, floating nothing to the top, and naming a title
                           with no cheats to /api/cheat/running. */
                        if (!strncmp(tid, "CUSA", 4) || !strncmp(tid, "PPSA", 4)) {
                            snprintf(found, sizeof(found), "%s", tid);
                            break;
                        }
                    }
                }
                free(buf);
            }
        }
    }

    pthread_mutex_lock(&g_rt_lock);
    snprintf(g_rt_id, sizeof(g_rt_id), "%s", found);
    g_rt_at = now_ms();
    pthread_mutex_unlock(&g_rt_lock);
}

/* Defined further down, beside the channel it reads. Declared here because the watcher below is the
   cheapest place to notice that an agent has appeared. */
static int agent_alive_fresh(void);

/* Defined beside agent_info, far below. Declared here because BOTH the watcher and agent_purge sit
   above it and both end a session whose cached status must not outlive it. */
static void agent_info_forget(void);

/* RAISED WHEN WHAT IS INSTALLED CHANGES, lowered by the watcher once it has re-decided who should be
   armed. A flag rather than a direct call because the place that knows an install finished holds
   g_job_lock, and re-deciding reads app.db and rewrites the owner's plugin list - neither belongs
   under a lock that a progress poll is waiting on.

   THE WAIT IS NOT WHAT MAKES THE DECISION FRESH - the watcher dropping the cache itself is. This
   comment used to claim the two-second wait let the cache be rebuilt first; it cannot, because the
   TTL is five seconds and the one fresh read the install branch's drop buys is taken by whoever
   asks next (console_lists_title four lines later, or any poll of the library). So the watcher
   drops it again immediately before reconciling, and the reconcile IS the read that goes to
   app.db. */
static volatile int g_autoarm_dirty;

/* Both live far below, beside the rest of autoarm - declared here because the watcher above them is
   the thread that acts on the flag. */
static int autoarm_enabled(void);
static int agent_autoarm_reconcile(void);

/* THE HANDOVER FLAG, declared here so the watcher can test it - its definition is ~2,600 lines below,
   which is exactly why the watcher never tested it and leaked on every reload. A tentative definition
   at file scope is legal C and the one with the initialiser still owns the storage. */
static volatile int g_quit;

static void *rt_thread(void *arg) {
    (void)arg;
    /* WHICH GAME WE HAVE ALREADY ANNOUNCED. Not a boolean: the owner can close one game and open
       another without the shop restarting, and each deserves its own message exactly once.
       CLEARED BY THE AGENT'S HEARTBEAT GOING STALE - never by the running title going empty, which is
       the bug this replaced. See the note beside the clear below. */
    static char announced_for[16];
    static int  no_agent_polls = 0;

    /* NOT `for (;;)`, AND THAT IS THE WHOLE POINT. GoldHEN injects every payload into one shared host
       process, so /api/quit cannot _exit() - it sets g_quit, stops the accept loop and closes the
       listening socket so the new instance can bind. Its comment claimed "our threads end"; this one
       did not, because it never tested the flag. Every reload therefore left another copy of this loop
       walking the entire process list every two seconds, for ever, inside ScePartyDaemon.
       The owner found it the hard way: the engine's own message arrived once per leaked watcher, so it
       went 2, then 3, in step with the number of payload pushes. I had blamed a flicker in the running
       title and been wrong - the count going UP after that "fix" was the proof. */
    while (!g_quit) {
        rt_refresh_once();

        /* SOMETHING WAS INSTALLED (or re-installed) SINCE WE LAST DECIDED. Re-deciding is cheap when
           the answer has not moved - agent_autoarm_apply compares the whole result with what is on
           disk and writes nothing if they match - so this costs a directory read and a compare. */
        /* DID THE CONSOLE'S CONTENT CHANGE, whoever changed it? content_sig is a stat of app.db and
           addcont.db - the same string /api/health reports - so this notices an install, an update,
           a DELETE from the console's own menu, or an add-on, for the price of two stats every two
           seconds. It matters because the install-completion branch is the only other thing that
           raises this flag, and it fires on install only: uninstalling a game used to leave the
           in-game helper listed for a title that no longer exists until the next reboot.
           The FIRST observation only remembers - startup_extras has already reconciled by then, and
           a second pass for the same state would rewrite the owner's plugin list for nothing. */
        {
            static char last_sig[64];
            static long long last_act_ms = 0;
            static int sig_pending = 0;
            char sig_now[64];
            content_sig(sig_now, sizeof(sig_now));
            if (!last_sig[0]) {
                snprintf(last_sig, sizeof(last_sig), "%s", sig_now);
            } else if (strcmp(last_sig, sig_now)) {
                snprintf(last_sig, sizeof(last_sig), "%s", sig_now);
                sig_pending = 1;
            }
            /* NOT ON EVERY TICK. Measured in the console's own log: a single tile install moved the
               signature three times in four seconds, and each one re-read app.db and re-decided the
               owner's plugin list. Re-deciding is idempotent (gh_ini_write_whole writes nothing when
               the answer is unchanged), so this is waste rather than damage - but it is waste inside a
               system daemon whose heap we do not own. Ten seconds collapses an install's worth of
               writes into one pass, and `sig_pending` is why a change during the cooldown is not lost. */
            if (sig_pending && now_ms() - last_act_ms > 10000) {
                sig_pending = 0;
                last_act_ms = now_ms();
                titles_cache_drop();
                g_autoarm_dirty = 1;
                ilog("content: what is installed changed - re-reading and re-deciding the helper");
            }
        }

        if (g_autoarm_dirty) {
            g_autoarm_dirty = 0;
            if (autoarm_enabled()) {
                /* THE RECONCILE MUST BE THE READ THAT GOES TO app.db. The drop the install branch
                   made two seconds ago has already been spent by whoever asked next, and the cache
                   holds that answer for five seconds - so without this, the decision about which
                   titles carry the helper is made from a snapshot taken at the instant the install
                   finished, which is exactly when app.db may not carry the row yet. */
                titles_cache_drop();
                int armed = agent_autoarm_reconcile();
                if (armed >= 0)
                    ilog("autoarm: %d installed title(s) with cheats are armed", armed);
            }
        }

        /* OUR OWN MESSAGE, INSTEAD OF GOLDHEN'S GOLD ONE.
           Its loader draws "Loaded 1 plugin(s) 1. <name>" the instant the module is mapped, in its own
           styling - and "mapped" is not the useful moment. The agent sleeps six seconds before it
           touches anything, so for those six seconds that banner is telling the owner something is
           ready when nothing is. This fires when alive.bin says the agent is actually serving, which is
           the moment cheats will really work. Arming switches GoldHEN's banner off (see
           gh_set_load_notification) so this is the only message. One stat, no round trip - the watcher
           already runs every two seconds and this costs it nothing. */
        char cur[16] = {0};
        pthread_mutex_lock(&g_rt_lock);
        snprintf(cur, sizeof(cur), "%s", g_rt_id);
        pthread_mutex_unlock(&g_rt_lock);

        /* ONE MESSAGE PER GAME.
           A SCAR ABOUT DIAGNOSIS, not about this code. The owner saw this message twice and I blamed a
           flicker in the running title during a game load - having sampled the title and observed ZERO
           flicker, and asserted the cause anyway. The real cause was that every payload reload leaked
           this whole thread (see the while (!g_quit) above), so the message arrived once per leaked
           watcher. The count went 2, then 3, in step with the pushes - and my "fix" made it worse,
           which should have ended the theory on the spot.
           The keying on alive.bin is kept because it IS the better signal: the agent rewrites it every
           two seconds and it is stale only when there is no agent, which is exactly when another
           announcement is warranted - whereas the running title also moves for reasons that have
           nothing to do with our helper. Two consecutive misses are required so one slow beat cannot
           produce a repeat. But it was never the bug. */
        if (!agent_alive_fresh()) {
            /* No agent: whatever the cached status describes is a session that has ended. */
            agent_info_forget();
            if (++no_agent_polls >= 2) announced_for[0] = 0;
        } else {
            no_agent_polls = 0;
            if (cur[0] && strcmp(announced_for, cur) != 0) {
                notify("PKG MUTANT SHOP: the cheat engine is on for this game. "
                       "Switch cheats on and off from the app.");
                snprintf(announced_for, sizeof(announced_for), "%s", cur);
            }
        }

        usleep(RT_TTL_MS * 1000);
    }
    ilog("watcher: standing down for the new instance");
    return NULL;
}

/* ---- THIS CONSOLE'S DURABLE ID -----------------------------------------------------------------
 * Sixteen hex characters in a file beside the shop's own data, generated once and kept for ever.
 * It exists so a PC can recognise this console after its ADDRESS changes - which happens on any
 * network with DHCP, and which used to leave the app showing a healthy console as offline because
 * the only name it had for it was the address that moved.
 *
 * Random and local. Not a serial number, not a MAC, not an account. Delete the file and the console
 * gets a new one; a PC then treats it as a console it has never met, which is the honest reading.
 */
#define CONSOLE_ID_PATH SHOP_DATA_DIR "/console-id"

static char g_console_id[20];

static const char *console_id(void) {
    if (g_console_id[0]) return g_console_id;

    long n = 0;
    char *have = slurp(CONSOLE_ID_PATH, &n);
    if (have) {
        int k = 0;
        for (long i = 0; i < n && k < 16; i++) {
            char c = have[i];
            if ((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f')) g_console_id[k++] = c;
            else if (c == '\n' || c == '\r' || c == ' ' || c == '\t') continue;
            else { k = 0; break; }          /* not ours - regenerate rather than trust it */
        }
        free(have);
        if (k == 16) { g_console_id[16] = 0; return g_console_id; }
        g_console_id[0] = 0;
    }

    /* Enough for a name that only has to be unique across the consoles in one house: the clock,
       our pid, and two addresses that move with ASLR from run to run. */
    unsigned long long seed = (unsigned long long)now_ms();
    seed ^= ((unsigned long long)getpid() << 32);
    seed ^= (unsigned long long)(uintptr_t)&seed;
    seed ^= ((unsigned long long)(uintptr_t)g_console_id) << 13;
    static const char HEX[] = "0123456789abcdef";
    for (int i = 0; i < 16; i++) {
        seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
        g_console_id[i] = HEX[(seed >> 33) & 0xF];
    }
    g_console_id[16] = 0;

    mkdir(SHOP_DATA_DIR, 0777);
    int f = open(CONSOLE_ID_PATH, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (f >= 0) { ssize_t w = write(f, g_console_id, 16); (void)w; close(f); }
    return g_console_id;
}

/* ---- THE IN-GAME HELPER'S OWN SWITCH ---------------------------------------------------------
 * GoldHEN's loader reads /data/GoldHEN/plugins/plugins.ini when a game starts: a line naming a
 * .prx loads it, the same line behind a ';' does not. That is the whole mechanism, and it is what
 * these two functions edit - one line, ours, leaving every other line exactly as it was.
 */
/* /data/GoldHEN/plugins.ini - NOT inside the plugins/ folder, which is where this file put
   it at first. The plugin loader names the path in its own log when it cannot read it:
     [GoldHEN] <Plugins Loader> Config parser failed to parse config: /data/GoldHEN/plugins.ini
   The folder holds the .prx files; the list of which ones to load sits beside it. Measured
   on a real game launch - our plugin was installed, listed, enabled and never loaded, and
   the only sign was that one line. */
#define GH_PLUGINS_INI  "/data/GoldHEN/plugins.ini"
#define PMS_AGENT_PRX   "/data/GoldHEN/plugins/pms-agent.prx"
/* Written once, the first time this console lists the plugin for itself. See agent_deploy(). */
#define AGENT_SETUP_MARK SHOP_DATA_DIR "/agent-listed-once"

/* IS THIS LINE A LISTING OF OUR PLUGIN - not "does this line mention it". It was strstr() of the
   bare name, which is true of any comment that talks about the file, including the prose header
   agent_set_enabled itself writes ("PKG MUTANT SHOP in-game helper ... pms-agent.prx" never appears
   there today, but the next edit to that text is one word away from arming the reporting).

   What counts: optional leading whitespace, then optionally our own "off" spelling of ';' plus
   whitespace, then the FIRST token - ending at space, tab, CR, or a ';' that begins a trailing note,
   none of which can occur inside a path. That token is a listing when it is exactly the bare name
   or ends in "/pms-agent.prx".

   Accepts: the absolute path; "; " + the path; a CRLF line (the callers' line buffers keep the
   trailing CR, and agent_enable_for_title already special-cases it); a trailing inline comment; the
   file under any other directory; the bare name. Rejects prose that merely names the file. */
static int agent_line_is_ours(const char *line) {
    const char *p = line;
    while (*p == ' ' || *p == '\t') p++;
    if (*p == ';') { p++; while (*p == ' ' || *p == '\t') p++; }
    const char *start = p;
    while (*p && *p != ' ' && *p != '\t' && *p != '\r' && *p != ';') p++;
    size_t tl = (size_t)(p - start);
    static const char NAME[] = "pms-agent.prx";
    const size_t nl = sizeof(NAME) - 1;
    if (tl < nl) return 0;
    if (memcmp(start + tl - nl, NAME, nl) != 0) return 0;
    return tl == nl || start[tl - nl - 1] == '/';
}

/* ONE WHOLE-FILE WRITER FOR THE OWNER'S PLUGIN LIST, used by every site that rewrites it.
   Written to a .part and renamed, so an interrupted write can never leave GoldHEN's loader a half
   file. Deliberately NOT modelled on fs_recv_write's unlink-then-rename: there is no need to remove
   the target first here, and doing so would open a window in which the console has no plugin list
   at all. open()/write(), not stdio, for the same measured reason as everywhere else in this
   payload - fopen() does not work from here. Returns 0 on success. */
/* THE OWNER'S PLUGIN LIST HAS ONE WRITER AT A TIME.
 *
 * Five functions mutate plugins.ini, each read-modify-write, and gh_ini_write_whole writes one fixed
 * "<path>.part" before renaming it. Two of them at once shared that scratch file: one's bytes landed in
 * the other's .part and whichever renamed last published a mixture. Three independent things trigger
 * those writes on a threaded server - the watcher when the console's content changes, the
 * /api/engine/agent route when the owner presses the control, and /api/cheat/rescan after filing new
 * files - and this is not our file: every other plugin the owner runs is listed in it, and it survives
 * a reboot and a re-jailbreak.
 *
 * Held across the whole read-modify-write, not just the write, because the read is where the decision
 * comes from. GH_INI_LOCK/UNLOCK rather than bare calls so the pairing is visible at every site. */
static pthread_mutex_t g_gh_ini_lock = PTHREAD_MUTEX_INITIALIZER;
#define GH_INI_LOCK()   pthread_mutex_lock(&g_gh_ini_lock)
#define GH_INI_UNLOCK() pthread_mutex_unlock(&g_gh_ini_lock)

static int gh_ini_write_whole(const char *buf, size_t len) {
    char part[sizeof(GH_PLUGINS_INI) + 8];
    snprintf(part, sizeof(part), "%s.part", GH_PLUGINS_INI);
    int f = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (f < 0) return -1;
    int ok = (write(f, buf, len) == (ssize_t)len);
    close(f);
    if (!ok) { unlink(part); return -1; }

    /* TRY THE REPLACE FIRST, and only clear the way if it is refused. rename() onto an existing file
       is NOT dependable here - this repo already records that, in the in-game agent's own
       write_atomic - and a host harness running the real function proved it: every toggle returned
       "could not be written" while the file itself was perfectly writable.
       The order matters and is not cosmetic. Unlinking first (which is what fs_recv_write does) would
       leave the console with NO plugin list for the width of that window, and a game launched inside
       it loads none of the owner's plugins. So the window is only ever opened when the platform has
       already refused to do it without one. */
    if (rename(part, GH_PLUGINS_INI) == 0) return 0;
    unlink(GH_PLUGINS_INI);
    if (rename(part, GH_PLUGINS_INI) == 0) return 0;
    unlink(part);
    return -1;
}

/* TURN GOLDHEN'S OWN LOAD BANNER OFF (and back on).
 *
 * With show_load_notification=true its loader draws "Loaded 1 plugin(s) 1. <name>" in its own gold
 * styling every time a game starts. That is GoldHEN telling the owner about OUR helper, in GoldHEN's
 * voice, and the shop says it better and at a more useful moment - when the agent is actually ready
 * rather than merely mapped. So the setting goes off while we are armed.
 *
 * IT IS RESTORED ON PURGE, because it is the OWNER'S setting and it governs every plugin they run,
 * not just ours. Measured on this console: plugins.ini lists no plugin but ours, so nothing else
 * loses a banner today - but that is a fact about today, not a licence.
 *
 * Only that one key is touched. Every other line, including any line longer than our buffers, is
 * copied through byte for byte, and the file is replaced whole through gh_ini_write_whole.
 * Returns 0 when the file now says what was asked, including when it already did.
 */
static int gh_set_load_notification_locked(int on) {
    long n = 0;
    char *doc = slurp(GH_PLUGINS_INI, &n);
    if (!doc) return -1;                        /* no file: nothing of ours is listed either */

    const char *KEY = "show_load_notification";
    const size_t KEYL = 22;                     /* strlen(KEY) */
    size_t cap = (size_t)n + 256;
    char *out = (char *)malloc(cap);
    if (!out) { free(doc); return -1; }
    size_t w = 0;
    int wrote = 0;

    char *p = doc;
    while (p && *p) {
        char *e = strchr(p, '\n');
        size_t len = e ? (size_t)(e - p) : strlen(p);
        const char *t = p;
        size_t skip = 0;
        while (skip < len && (*t == ' ' || *t == '\t')) { t++; skip++; }

        int is_key = (len - skip > KEYL) && !strncmp(t, KEY, KEYL);
        if (is_key) {
            /* Only the assignment, never a comment that happens to mention the key. */
            const char *q = t + KEYL;
            while (*q == ' ' || *q == '\t') q++;
            if (*q != '=') is_key = 0;
        }
        if (w + len + 64 > cap) { free(out); free(doc); return -1; }
        if (is_key && !wrote) {
            /* KEEP THE LINE'S OWN ENDING. plugins.ini belongs to the owner and they may have edited
               it on a PC, so a CRLF file must not come back with one LF line in the middle of it. */
            int cr = (len > 0 && p[len - 1] == '\r');
            int k = snprintf(out + w, cap - w, "%s=%s%s\n",
                             KEY, on ? "true" : "false", cr ? "\r" : "");
            if (k > 0) w += (size_t)k;
            wrote = 1;
        } else if (!is_key) {
            memcpy(out + w, p, len);
            w += len;
            out[w++] = '\n';
        }
        /* A SECOND assignment of the same key is dropped: one key, one value. */
        p = e ? e + 1 : NULL;
    }
    if (!wrote) {
        /* No such key anywhere. Adding it needs a section to put it in. */
        int k = snprintf(out + w, cap - w, "\n[settings]\n%s=%s\n", KEY, on ? "true" : "false");
        if (k > 0) w += (size_t)k;
    }

    /* WRITE ONLY IF SOMETHING ACTUALLY CHANGED, decided by comparing the whole result with what was
       read - not by guessing from a line's length, which is what the first version did and why it
       silently wrote nothing: with a trailing CR, "=true" and "=false" are the same number of bytes. */
    int rc = 0;
    if (w != (size_t)n || memcmp(out, doc, w) != 0) rc = gh_ini_write_whole(out, w);
    free(out);
    free(doc);
    return rc;
}

/* WHAT THE PLUGIN LIST ACTUALLY SAYS. There can be more than one mention of our line, and the old
   version of this function did not believe that: it stopped at the first one, with the comment "the
   first mention decides; we only ever write one". agent_enable_for_title falsifies that - it appends
   a SECOND mention inside a [TID] section and leaves the one under [default] commented out - so a
   per-title arm was invisible to the only instrument this project has for "is the helper wired into
   a game", and /api/engine/agent reported it as off. */
typedef struct {
    int  listed;            /* our line appears at all, commented or not */
    int  armed_default;     /* an uncommented mention in [default] (or before any section) */
    int  armed_titles;      /* how many title sections carry an uncommented mention */
    char titles[160];       /* those title ids, comma separated, truncated if there are many */
} agent_arm_t;

static void agent_scan_arm(agent_arm_t *a) {
    memset(a, 0, sizeof(*a));
    long n = 0;
    char *doc = slurp(GH_PLUGINS_INI, &n);
    if (!doc) return;

    char sec[40] = {0};                  /* the section we are inside; empty means none yet */
    char *p = doc;
    while (p && *p) {
        char *e = strchr(p, '\n');
        size_t len = e ? (size_t)(e - p) : strlen(p);
        char line[512];
        size_t cl = len < sizeof(line) - 1 ? len : sizeof(line) - 1;
        memcpy(line, p, cl);
        line[cl] = 0;

        const char *t = line;
        while (*t == ' ' || *t == '\t') t++;
        if (*t == '[') {
            size_t k = 0;
            const char *q = t + 1;
            while (*q && *q != ']' && k < sizeof(sec) - 1) sec[k++] = *q++;
            sec[k] = 0;
        } else if (agent_line_is_ours(line)) {
            a->listed = 1;
            if (*t != ';') {
                if (!sec[0] || !strcmp(sec, "default")) {
                    a->armed_default = 1;
                } else {
                    a->armed_titles++;
                    size_t have = strlen(a->titles);
                    /* + 2 for the separator, + 1 for the terminator */
                    if (have + strlen(sec) + 3 < sizeof(a->titles))
                        snprintf(a->titles + have, sizeof(a->titles) - have,
                                 "%s%s", have ? "," : "", sec);
                }
            }
        }
        p = e ? e + 1 : NULL;
    }
    free(doc);
}

/* 1 listed and active anywhere, 0 listed but every mention commented out, -1 not listed at all.
   Derived from the full scan so a per-title arm counts. */
static int agent_enabled_state(void) {
    agent_arm_t a;
    agent_scan_arm(&a);
    if (a.armed_default || a.armed_titles) return 1;
    return a.listed ? 0 : -1;
}

/* Returns 0 on success. Writes the file back with our line commented or uncommented, adding it
   under [default] when it was not there at all. */
static int agent_set_enabled_locked(int want_on) {
    long n = 0;
    char *doc = slurp(GH_PLUGINS_INI, &n);

    /* No file yet: write a minimal one that says what it is. GoldHEN creates its own when it
       first runs, and this is the same shape - its loader logs the section names it reads. */
    if (!doc) {
        /* open()/write(), not stdio. Every other writer in this file does the same, and that is
           not a style preference: fopen() does not work from this payload. Measured - the first
           version of this function refused every toggle with "could not be written", on a file
           that /api/fs/write had created a minute earlier without trouble. */
        char first[700];
        int fl = snprintf(first, sizeof(first),
            "; GoldHEN plugin loader configuration.\n"
            "; [default] loads a plugin into every game; [CUSAxxxxx] loads it into one title.\n"
            "; Lines starting with ; are comments.\n\n"
            "[settings]\nshow_load_notification=true\n\n"
            "[default]\n"
            "; PKG MUTANT SHOP in-game helper - what lets cheats be switched on while a PS4 game\n"
            "; is running. It does nothing until the shop asks it to.\n"
            "%s%s\n", want_on ? "" : "; ", PMS_AGENT_PRX);
        if (fl <= 0 || fl >= (int)sizeof(first)) return -1;
        return gh_ini_write_whole(first, (size_t)fl);
    }

    /* HEADROOM, AND ENOUGH OF IT. This was n + 512 while the loop below refused to continue once
       within 600 bytes of the end - so every file larger than about 570 bytes declared itself
       truncated and the toggle refused, on a 660-byte config. The margin has to exceed the guard,
       not sit under it. 8 KB is far more than the one line this ever adds. */
    size_t cap = (size_t)n + 8192;
    char *out = (char *)malloc(cap);
    if (!out) { free(doc); return -1; }
    size_t w = 0;
    int seen = 0, truncated = 0;

    /* PASS ONE: does a [default] section exist, and where does it END? The previous version tried to
       do this inline with one variable and could not: it recomputed in_default from the CURRENT line
       and then tested `in_default && *t == '['` - i.e. !X && X - so the branch that inserts our line
       inside an existing [default] was unreachable, `wrote_in_default` was dead, and control always
       reached the "if (!seen)" tail, which appends a SECOND "[default]" at the end of the file.
       default_end is the offset of the line that ends the section: the next section header, or the
       end of the document. */
    size_t default_end = 0;
    int    has_default = 0;
    {
        char *p = doc;
        int in_default = 0;
        while (p && *p) {
            char *e = strchr(p, '\n');
            size_t len = e ? (size_t)(e - p) : strlen(p);
            const char *t = p;
            size_t skip = 0;
            while (skip < len && (*t == ' ' || *t == '\t')) { t++; skip++; }
            if (skip < len && *t == '[') {
                int is_default = (len - skip >= 9) && !strncmp(t, "[default]", 9);
                if (in_default && !is_default) {          /* the section ends at THIS line */
                    default_end = (size_t)(p - doc);
                    break;
                }
                in_default = is_default;
                if (is_default) has_default = 1;
            }
            p = e ? e + 1 : NULL;
            if (!p || !*p) { if (in_default) default_end = (size_t)n; }
        }
        if (has_default && !default_end) default_end = (size_t)n;
    }

    /* PASS TWO: copy the document through verbatim, replace our own line with the wanted spelling,
       and insert our line at default_end when it was not already there.
       THE ORIGINAL SPAN IS WHAT GETS EMITTED, not the bounded copy. Both writers used to clamp every
       line into char[512] and then write the CLAMPED text, so any line of 512 bytes or more in the
       owner's config permanently lost its tail. The bounded copy survives for the TESTS only
       (whitespace skip, agent_line_is_ours), which need a terminated string. Because memcpy is not
       self-bounding the way snprintf was, the headroom guard now runs BEFORE the copy and accounts
       for the line's real length. */
    char *p = doc;
    while (p && *p) {
        char *e = strchr(p, '\n');
        size_t len = e ? (size_t)(e - p) : strlen(p);
        char line[512];
        size_t cl = len < sizeof(line) - 1 ? len : sizeof(line) - 1;
        memcpy(line, p, cl);
        line[cl] = 0;

        if (w + len + 1 + 1024 > cap) { truncated = 1; break; }   /* refuse to truncate - see below */

        if (!seen && has_default && (size_t)(p - doc) == default_end) {
            w += (size_t)snprintf(out + w, cap - w, "%s%s\n", want_on ? "" : "; ", PMS_AGENT_PRX);
            seen = 1;
        }

        if (agent_line_is_ours(line)) {
            seen = 1;
            w += (size_t)snprintf(out + w, cap - w, "%s%s\n", want_on ? "" : "; ", PMS_AGENT_PRX);
        } else {
            memcpy(out + w, p, len);
            w += len;
            out[w++] = '\n';
        }
        p = e ? e + 1 : NULL;
    }
    if (!seen && !truncated) {
        /* Either [default] runs to the end of the file, or there is no [default] at all. */
        if (!has_default)
            w += (size_t)snprintf(out + w, cap - w, "\n[default]\n");
        w += (size_t)snprintf(out + w, cap - w, "%s%s\n", want_on ? "" : "; ", PMS_AGENT_PRX);
    }

    /* WRITE ONLY A WHOLE FILE. `truncated` is set by the one break that can leave the copy
       incomplete; anything else means the walk finished. Testing `p == NULL` instead - which is
       what this did first - is wrong for the ordinary case of a file ending in a newline, because
       the loop then exits on *p == 0 with p still pointing at the terminator. The symptom was a
       toggle that refused every time and said the file could not be written, on a file that was
       perfectly writable. It failed safe, which is why the config survived it. */
    int rc = -1;
    if (!truncated) rc = gh_ini_write_whole(out, w);
    free(out);
    free(doc);
    /* The [default] path gets the same treatment as the per-title one: while our helper is armed our
       own message is the only one the owner sees. Switching OFF does not touch the setting here -
       agent_purge restores it, and that is the single place responsible for giving it back. */
    if (rc == 0 && want_on) (void)gh_set_load_notification_locked(0);  /* we hold the ini lock */
    return rc;
}

/* Put the load-safe agent on the console, byte for byte, WITHOUT listing it.
 *
 * Writing the file is safe on its own: nothing loads a plugin that is not named in plugins.ini, so
 * a console that merely carries the .prx behaves exactly as one that does not. Listing is a
 * separate, explicit step (agent_enable_for_title / agent_set_enabled). Content-compared so a
 * rebuilt shop refreshes a rebuilt agent, and written .part-then-rename so GoldHEN's loader can
 * never read a half-written file. Returns 0 if the file is present and current afterwards. */
/* Is something listening on one of OUR OWN ports? Used only to colour a tile.

   :9090 IS NEVER PASSED TO THIS. GoldHEN's payload loader stops listening when a connection is
   opened and closed without an ELF being posted, so the POST is the probe and there is no other
   way to ask. Every caller here asks about a service port (2121 and the like), never the loader. */
/* Declared here because cheat_core.h, which defines it, is included further down than the scan
   below needs it - the same forward-declaration the PS5 build keeps at the top of its file. */
static int path_ext_is(const char *path, const char *ext);


/* The title ids this console already has, so the panel can say "Installed" without a PC.

   Read from the folder the console itself keeps per installed title - appmeta on the PS5, the app
   directory on the PS4 - because that is the same evidence the library trusts. The page matches
   these against the catalogue's title_id; nothing here needs to know what a homebrew is. */
/* The title ids this console really has, so the panel can say "Installed" without a PC.

   APPMETA IS ARTWORK, NOT EVIDENCE. This used to list the directories under /user/appmeta, and a
   folder there means only that the console once had the icon for a title: it is written early, it
   is left behind by an install that failed, and it survives a database reset. That is not a
   hypothesis - it is how 53 titles were once reported installed on a console that held none of
   them, and it is why pressing Install on a homebrew the console did not have could answer
   "Installed" seconds later while nothing had been downloaded.

   The proof used here is the one the rest of this file already trusts, and the one the install
   lane waits for before it will call a job done: the title's own **app.pkg, with bytes**, under a
   root a game can actually live on. An install that was registered and never completed has no such
   file, so it no longer counts. */
/* Is an install actually in flight? `active` outlives the job so its outcome can still be shown,
   so "running" is active AND not in a terminal state - the same test the accept gate uses. */
static int job_running(void) {
    return g_job.active && strcmp(g_job.state, "installed") && strcmp(g_job.state, "error");
}

static int app_ids_json(char *out, size_t outsz) {
    int n = 0;
    out[0] = 0;
    for (int r = 0; APP_ROOTS[r] && n < (int)outsz - 40; r++) {
        DIR *d = opendir(APP_ROOTS[r]);
        if (!d) continue;
        struct dirent *de;
        while ((de = readdir(d)) && n < (int)outsz - 40) {
            if (de->d_name[0] == '.') continue;
            size_t L = strlen(de->d_name);
            if (L < 6 || L > 12) continue;
            /* installed_app_pkg() is this file's own definition of "really installed". */
            if (installed_app_pkg(de->d_name) <= 0) continue;
            n += snprintf(out + n, outsz - (size_t)n, "%s\"%s\"", n ? "," : "", de->d_name);
        }
        closedir(d);
    }
    return n;
}

static const char *HB_ROOTS[] = {
    HB_DIR,
    "/mnt/usb0/homebrews", "/mnt/usb1/homebrews", "/mnt/usb2/homebrews", "/mnt/usb3/homebrews",
    "/mnt/usb0", "/mnt/usb1", "/mnt/usb2", "/mnt/usb3",
    NULL
};

/* Every homebrew package this console can reach BY ITSELF, as kept[] entries of /api/payloads:
   {"n":name,"s":bytes,"p":path,"v":release,"t":title id,"ns":note sha,"pv":APP_VER}.

   THIS IS WHAT "NO PC AT ALL" ACTUALLY NEEDS. The owner installs this app from a USB stick or over
   FTP with no companion running, so the packages have to be findable the same way: drop them on a
   stick, or in our data folder, and the panel lists them.

   MATCHED BY TITLE ID FIRST, THEN BY SIZE (3.99.5, A1). `t` is characters 7-15 of the content id
   in the package's own header and `pv` its APP_VER, both read once per path, size and mtime; the
   byte count stays for the readers that match on it, because the owner renames files and a length
   is a fact about the contents rather than the label.

   Only the top level of each root is read. A full walk of a 2 TB drive, for a panel that redraws
   every few seconds, is not a trade worth making.

   AND WHICH RELEASE EACH ONE IS (3.99.3), when this lane fetched it - `v`, the note's first line,
   and `ns`, the sha of the bytes the note names. Without them the page had a package's byte count
   and nothing else: the 511 MB RArch cores package sat here, downloaded and verified, and the
   Updates drawer called it "? -> rarch-v1.22.2-15" with an offer to take it again. */
static void dl_taken_version(const char *dir, const char *name, char *out, size_t outsz);
static void p4_note_digest(const char *dir, const char *name, char *out, size_t outsz);
static void pkg_kept_facts(const char *path, const struct stat *st, char *tid, size_t tsz,
                           char *pv, size_t psz);
static int hb_list_json(p4l_t *l) {
    int n = 0;
    for (int r = 0; HB_ROOTS[r] && !l->truncated; r++) {
        DIR *d = opendir(HB_ROOTS[r]);
        if (!d) continue;
        struct dirent *de;
        while ((de = readdir(d))) {
            if (de->d_name[0] == '.' || !path_ext_is(de->d_name, ".pkg")) continue;
            char full[700];
            if ((size_t)snprintf(full, sizeof(full), "%s/%s", HB_ROOTS[r], de->d_name) >= sizeof(full))
                continue;
            struct stat st;
            if (stat(full, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0) continue;
            char hv[160], ehv[200], en[320], ep[800], ns[72], tid[16], etid[40], pv[24], epv[56];
            dl_taken_version(HB_ROOTS[r], de->d_name, hv, sizeof(hv));
            ver_trim(hv);
            p4_note_digest(HB_ROOTS[r], de->d_name, ns, sizeof(ns));
            pkg_kept_facts(full, &st, tid, sizeof(tid), pv, sizeof(pv));
            json_escape(hv, ehv, sizeof(ehv));
            json_escape(de->d_name, en, sizeof(en));
            json_escape(full, ep, sizeof(ep));
            json_escape(tid, etid, sizeof(etid));
            json_escape(pv, epv, sizeof(epv));
            /* ONE WHOLE ENTRY OR NONE (p4l_add): a half-written object is invalid JSON, and on this
               route that blanks the whole panel. */
            p4b_t e;
            memset(&e, 0, sizeof(e));
            p4b_putf(&e, "{\"n\":\"%s\",\"s\":%lld,\"p\":\"%s\",\"v\":\"%s\",\"t\":\"%s\","
                         "\"ns\":\"%s\",\"pv\":\"%s\"}",
                     en, (long long)st.st_size, ep, ehv, etid, ns, epv);
            if (!p4l_add(l, &e)) break;
            n++;
        }
        closedir(d);
    }
    return n;
}

/* The comparable stem of a payload filename: lowercase, no extension, no -ps4/-ps5, no _v1.2.3.

   The page asks for a payload using the name the OWNER sees, and this ELF carries it under the
   stable catalogue id - a versioned path in an .incbin breaks the build the first time an upstream
   release lands. This is what makes the two names meet. */
static void p4_stem(const char *name, char *out, size_t outsz) {
    size_t n = 0;
    for (const char *p = name; *p && n + 1 < outsz; p++)
        out[n++] = (char)((*p >= 'A' && *p <= 'Z') ? *p - 'A' + 'a' : *p);
    out[n] = 0;
    /* .bin IS STRIPPED EXACTLY AS .elf (4.0.0, CONTRACT E5): a raw PS4 payload is one payload under
       one stem - onefamily.bin is "onefamily" - and stem(stem(x) + ".elf") == stem(x) holds for it.
       One extension, the last one, as before. */
    if (n >= 4 && (!strcmp(out + n - 4, ".elf") || !strcmp(out + n - 4, ".bin"))) { n -= 4; out[n] = 0; }
    /* A FIXPOINT, NOT ONE PASS (3.99.5, CONTRACT E8). One pass left OmniPad's published
       "OmniPad-PS5-1.0.4.elf" as "omnipad-ps5" while its offer and the console lane's copy were
       "omnipad", so the lanes never matched one payload. Each round strips a trailing [-_](ps4|ps5),
       then a trailing [-_]v?\d+(\.\d+)*[a-z0-9]* - the regex phbStem and payloads.proc_stem use,
       read here as "the FIRST [-_] whose remainder is entirely that shape", which is what a leftmost
       regex match anchored at the end finds - until a round changes nothing, at most four rounds.
       Self-contained on purpose: tools/test_payloads.py compiles this one function on its own. */
    for (int round = 0; round < 4; round++) {
        size_t before = n;
        if (n >= 4 && (out[n - 4] == '-' || out[n - 4] == '_') && out[n - 3] == 'p' &&
            out[n - 2] == 's' && (out[n - 1] == '4' || out[n - 1] == '5')) {
            n -= 4;
            out[n] = 0;
        }
        for (size_t i = 0; i < n; i++) {
            if (out[i] != '-' && out[i] != '_') continue;
            size_t j = i + 1;
            if (j < n && out[j] == 'v') j++;
            size_t d = j;
            while (j < n && out[j] >= '0' && out[j] <= '9') j++;
            if (j == d) continue;                          /* \d+ needs one digit */
            while (j + 1 < n && out[j] == '.' && out[j + 1] >= '0' && out[j + 1] <= '9') {
                j++;
                while (j < n && out[j] >= '0' && out[j] <= '9') j++;
            }
            while (j < n && ((out[j] >= 'a' && out[j] <= 'z') || (out[j] >= '0' && out[j] <= '9'))) j++;
            /* 4.0.2: a pre-release tag right after the version goes with it, (-pre(-[0-9a-f]{7,40})?)? -
               the same rule as pm_stem, proc_stem and phbStem */
            if (j + 4 <= n && out[j] == '-' && out[j + 1] == 'p' && out[j + 2] == 'r' && out[j + 3] == 'e') {
                size_t h = j + 4, e = h + 1;
                if (h == n) j = n;
                else if (out[h] == '-') {
                    while (e < n && ((out[e] >= '0' && out[e] <= '9') || (out[e] >= 'a' && out[e] <= 'f'))) e++;
                    if (e == n && e - h - 1 >= 7 && e - h - 1 <= 40) j = n;
                }
            }
            if (j != n) continue;                          /* the rest is not all [a-z0-9] */
            n = i;
            out[n] = 0;
            break;
        }
        /* 4.0.2: a firmware family on the end, [-_. ]?1[0-9]\.?xx, while something is left before it -
           kstuff14.xx and kstuff-14xx are kstuff (the same rule as proc_stem, phbStem and the PS5's
           pm_stem; tools/test_fw_rule.py holds the four to one table) */
        if (n >= 4 && out[n - 1] == 'x' && out[n - 2] == 'x') {
            size_t k = n - 2;
            if (out[k - 1] == '.') k--;
            if (k >= 2 && out[k - 1] >= '0' && out[k - 1] <= '9' && out[k - 2] == '1') {
                k -= 2;
                if (k > 0 && (out[k - 1] == '-' || out[k - 1] == '_' || out[k - 1] == '.' || out[k - 1] == ' ')) k--;
                if (k > 0) { n = k; out[n] = 0; }
            }
        }
        if (n == before) break;
    }
}

/* Is a UDP port already taken? That is the only honest test for a service that listens on UDP and
   replies to nobody.

   nanodns is exactly that. A TCP connect to :53 proves nothing, and a DNS query sent to the console
   from the LAN gets no answer even when nanodns IS running - measured on both consoles, against its
   own spoofing domains as well as ordinary ones. What CAN be observed is that the port is occupied:
   bind it, and if the bind is refused because the address is in use, something else holds it.

   NO SO_REUSEADDR, deliberately: with it the bind would succeed alongside the running server and
   the test would report "free" for ever, which is the same shape of permanently-wrong answer the
   9021-vs-10101 mix-up gave. The socket is closed immediately either way, so a port that really was
   free is left exactly as it was found.

   Both 127.0.0.1 and 0.0.0.0 are tried, because a server bound to one does not always conflict with
   the other, and either conflict is proof. */
static int udp_port_taken(int port) {
    if (port <= 0) return 0;
    const char *addrs[2] = { "127.0.0.1", "0.0.0.0" };
    for (int i = 0; i < 2; i++) {
        int s = socket(AF_INET, SOCK_DGRAM, 0);
        if (s < 0) continue;
        struct sockaddr_in a;
        memset(&a, 0, sizeof(a));
        a.sin_family = AF_INET;
        a.sin_port = htons((unsigned short)port);
        a.sin_addr.s_addr = inet_addr(addrs[i]);
        int rc = bind(s, (struct sockaddr *)&a, sizeof(a));
        int err = errno;
        close(s);
        if (rc != 0 && (err == EADDRINUSE || err == EACCES)) return 1;
    }
    return 0;
}

static int p4_port_open(int port) {
    /* :9090 IS REFUSED HERE, not only by the callers. /api/payloads now probes ports the PAGE names
       (?ports=), and a connect-and-close on GoldHEN's loader stops it listening until the next
       boot - so the rule lives in the one function every probe goes through. */
    if (port <= 0 || port > 65535 || port == 9090) return 0;
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (s < 0) return 0;
    struct timeval tv; tv.tv_sec = 1; tv.tv_usec = 0;
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    setsockopt(s, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET;
    a.sin_port = htons((unsigned short)port);
    a.sin_addr.s_addr = inet_addr("127.0.0.1");
    int rc = connect(s, (struct sockaddr *)&a, sizeof(a));
    close(s);
    return rc == 0;
}

/* THE PORTS THE PAGE ASKS ABOUT, AFTER THIS CONSOLE'S OWN RULES (3.99.4).
 *
 * `live` above only ever covered the payloads this ELF carries, so a payload the owner downloaded -
 * PS4Mount listening on 8770 - read as stopped with no PC around to look from outside. The page
 * knows each catalogue entry's port and now sends them as ?ports=8770,1234; this turns that list
 * into what may actually be probed:
 *   - each comma-separated piece must be a whole number 1-65535, or it is dropped;
 *   - 9090 is dropped WHATEVER the page sends - see p4_port_open;
 *   - a repeat is dropped, so one port is never dialled twice in one answer;
 *   - at most `max` survive (16 on the route), because every probe is a connect on this thread.
 * Returns how many were written to `out`. A last piece cut short by the caller's buffer is the
 * caller's to drop (see the route), because "877" from "8770" would be a different port. */
#define P4_PORTS_MAX 16
static int p4_ports_parse(const char *list, int *out, int max) {
    int n = 0;
    const char *p = list ? list : "";
    while (*p && n < max) {
        const char *e = strchr(p, ',');
        size_t len = e ? (size_t)(e - p) : strlen(p);
        size_t a = 0, b = len;
        while (a < b && (p[a] == ' ' || p[a] == '\t')) a++;
        while (b > a && (p[b - 1] == ' ' || p[b - 1] == '\t')) b--;
        long v = -1;
        if (b > a && b - a <= 5) {
            v = 0;
            for (size_t i = a; i < b; i++) {
                if (p[i] < '0' || p[i] > '9') { v = -1; break; }
                v = v * 10 + (p[i] - '0');
            }
        }
        if (v >= 1 && v <= 65535 && v != 9090) {
            int dup = 0;
            for (int i = 0; i < n; i++) if (out[i] == (int)v) { dup = 1; break; }
            if (!dup) out[n++] = (int)v;
        }
        if (!e) break;
        p = e + 1;
    }
    return n;
}

/* FORWARD, BECAUSE github_lane.h IS INCLUDED FURTHER DOWN and pb_deploy_all needs to ask whether
   the owner took an update before it overwrites one. Declared here rather than moving the include:
   that header pulls in the whole download lane and its position is deliberate. */
static void dl_taken_version(const char *dir, const char *name, char *out, size_t outsz);
/* ...and where that note lives, so a note the bundle has just made untrue can be removed. */
static void dl_note_path(const char *dir, const char *name, char *out, size_t outsz);
/* ...and THE one version rule (github_lane.h): 1 the first is newer, -1 it is older, 0 the same
   release, -2 CANNOT TELL. Ask "== 1" for newer and "== -1" for older, never "> 0" or "< 0", so
   "cannot tell" can pass for neither. This ELF carried a second copy of the rule until 3.99.4 whose
   "cannot tell" was +2 - the sign that turns a careless "> 0" into "newer". One copy, one sentinel. */
static int ver_cmp(const char *, const char *);

/* The release this build's copy of `file` is, from payload_versions.h, or NULL when the header
   does not say - which means "unknown", and an unknown version never overrules an owner's update. */
static const char *p4_bundled_version(const char *file) {
    for (int i = 0; i < PAYLOAD_VERSIONS_COUNT; i++)
        if (PAYLOAD_VERSIONS[i].file && !strcmp(PAYLOAD_VERSIONS[i].file, file))
            return (PAYLOAD_VERSIONS[i].version && PAYLOAD_VERSIONS[i].version[0])
                   ? PAYLOAD_VERSIONS[i].version : NULL;
    return NULL;
}

/* Write the payloads this ELF carries into PB_DIR, by the boot keep rule (B4) - defined after the
   staging helpers, below github_lane.h. */
static int pb_deploy_all(void);


/* THE HAND-OVER TO GOLDHEN'S LOADER (gh_send_payload_fd) is defined below #include "github_lane.h":
   it takes the sha256 of what it streams with the lane's own sha256 (4.0.0). */


static int agent_deploy(void) {
    size_t len = (size_t)(ab_pms_agent_prx_end - ab_pms_agent_prx);
    if (!len) return -1;

    long have_n = 0;
    char *have = slurp(PMS_AGENT_PRX, &have_n);
    if (have && (size_t)have_n == len && !memcmp(have, ab_pms_agent_prx, len)) {
        free(have);
        return 0;                                  /* already exactly this build */
    }
    free(have);

    mkdir("/data/GoldHEN", 0777);
    mkdir("/data/GoldHEN/plugins", 0777);
    char part[300];
    snprintf(part, sizeof(part), "%s.part", PMS_AGENT_PRX);
    int f = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (f < 0) return -1;
    int ok = (write(f, ab_pms_agent_prx, len) == (ssize_t)len);
    close(f);
    if (!ok) { unlink(part); return -1; }
    if (rename(part, PMS_AGENT_PRX) != 0) { unlink(part); return -1; }
    klog_puts("pms: load-safe in-game agent written (unlisted) to /data/GoldHEN/plugins\n");
    return 0;
}

/* List the agent for ONE TITLE only, by appending a [TID] section. This is the safe way to switch
 * the helper on: it modifies no existing line, so every other GoldHEN plugin the owner runs is left
 * exactly as it was, and only the named game loads our agent. Idempotent - if the title already has
 * our line (commented or not), it is set to on and nothing is duplicated. Returns 0 on success. */
static int agent_enable_for_title_locked(const char *tid) {
    if (!tid || !tid[0]) return -1;
    /* sanitise: a title id is CUSA/PPSA + digits, nothing that could inject a line */
    for (const char *c = tid; *c; c++)
        if (!((*c >= 'A' && *c <= 'Z') || (*c >= 'a' && *c <= 'z') ||
              (*c >= '0' && *c <= '9'))) return -1;

    if (agent_deploy() != 0) return -1;            /* the file must exist before it is listed */

    long n = 0;
    char *doc = slurp(GH_PLUGINS_INI, &n);
    size_t cap = (size_t)(doc ? n : 0) + 1024;
    char *out = (char *)malloc(cap);
    if (!out) { free(doc); return -1; }
    size_t w = 0;
    char want_sec[24];
    snprintf(want_sec, sizeof(want_sec), "[%s]", tid);

    /* Copy the whole file through, and inside an existing [TID] section make sure our line is
       present and uncommented. Track whether we saw the section at all. */
    int in_sec = 0, wrote_line = 0, saw_sec = 0;
    char *p = doc;
    while (p && *p) {
        char *e = strchr(p, '\n');
        size_t len = e ? (size_t)(e - p) : strlen(p);
        char line[512];
        size_t cl = len < sizeof(line) - 1 ? len : sizeof(line) - 1;
        memcpy(line, p, cl); line[cl] = 0;
        const char *t = line; while (*t == ' ' || *t == '\t') t++;

        if (*t == '[') {
            /* leaving a section: if it was ours and we never wrote the line, add it now */
            if (in_sec && !wrote_line) {
                w += (size_t)snprintf(out + w, cap - w, "%s\n", PMS_AGENT_PRX);
                wrote_line = 1;
            }
            in_sec = !strncmp(t, want_sec, strlen(want_sec)) &&
                     (t[strlen(want_sec)] == 0 || t[strlen(want_sec)] == '\r');
            if (in_sec) saw_sec = 1;
        }
        /* Guard BEFORE the copy and for the line's real length: the pass-through is the original
           span, not the bounded copy, so it is not self-bounding the way snprintf was. */
        if (w + len + 1 + 256 > cap) { free(out); free(doc); return -1; }   /* refuse to truncate */

        if (in_sec && agent_line_is_ours(line)) {
            /* our line, possibly commented - write it uncommented, once */
            if (!wrote_line) { w += (size_t)snprintf(out + w, cap - w, "%s\n", PMS_AGENT_PRX); wrote_line = 1; }
        } else {
            memcpy(out + w, p, len);
            w += len;
            out[w++] = '\n';
        }
        p = e ? e + 1 : NULL;
    }
    if (in_sec && !wrote_line)      /* file ended still inside our section */
        w += (size_t)snprintf(out + w, cap - w, "%s\n", PMS_AGENT_PRX);
    if (!saw_sec)                   /* the title had no section at all - append one */
        w += (size_t)snprintf(out + w, cap - w, "\n%s\n%s\n", want_sec, PMS_AGENT_PRX);

    int rc = gh_ini_write_whole(out, w);
    free(out); free(doc);
    /* Our own message replaces GoldHEN's gold one while the helper is armed. Best-effort: a helper
       that is listed but whose banner could not be switched off is still a working helper. */
    if (rc == 0) (void)gh_set_load_notification_locked(0);             /* we hold the ini lock */
    return rc;
}

/* ---- AUTO-ARM ---------------------------------------------------------------------------------
 * Which installed titles should carry the helper, decided from facts we already have, and written
 * into GoldHEN's plugin list before any game starts - because its loader reads that file only when a
 * game launches, so a decision made after the launch is a decision made too late.
 */
#define AUTOARM_OFF_PATH  SHOP_DATA_DIR "/autoarm-off"
#define AUTOARM_SKIP_PATH SHOP_DATA_DIR "/autoarm-skip"
#define AUTOARM_MAX 64

static int autoarm_enabled(void) {
    struct stat st;
    return stat(AUTOARM_OFF_PATH, &st) != 0;      /* the file's presence is the "off" switch */
}

/* Titles autoarm must never touch. One id per line, '#' comments. Seeded once with the one title the
   owner has told us to leave alone; after that the file is theirs. */
static void autoarm_seed_skip(void) {
    struct stat st;
    if (stat(AUTOARM_SKIP_PATH, &st) == 0) return;
    static const char seed[] =
        "# Titles PKG MUTANT SHOP will NEVER switch the in-game helper on for by itself.\n"
        "# One title id per line. Lines starting with # are ignored. Delete a line to allow it.\n"
        "#\n"
        "# CUSA23827 is here because the owner said they do not run it, to avoid a ban - putting our\n"
        "# code inside an online game is the risk they are avoiding. Their call, not ours.\n"
        "CUSA23827\n";
    int f = open(AUTOARM_SKIP_PATH, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (f < 0) return;
    (void)!write(f, seed, sizeof(seed) - 1);
    close(f);
}

static int autoarm_skipped(const char *tid) {
    long n = 0;
    char *doc = slurp(AUTOARM_SKIP_PATH, &n);
    if (!doc) return 0;
    int hit = 0;
    char *p = doc;
    while (p && *p && !hit) {
        char *e = strchr(p, '\n');
        size_t len = e ? (size_t)(e - p) : strlen(p);
        const char *t = p;
        size_t skip = 0;
        while (skip < len && (*t == ' ' || *t == '\t')) { t++; skip++; }
        if (skip < len && *t != '#') {
            size_t k = 0;
            while (skip + k < len && t[k] > 32 && t[k] != '#') k++;
            if (k && k == strlen(tid) && !strncmp(t, tid, k)) hit = 1;
        }
        p = e ? e + 1 : NULL;
    }
    free(doc);
    return hit;
}

/* Rewrite GoldHEN's plugin list so our line is present and uncommented in EXACTLY the wanted [TID]
   sections, and nowhere else among the title sections.
 *
 * [default] IS PASSED THROUGH UNTOUCHED. The blanket form is a deliberate, separate decision (Settings)
 * and this must never reach for it - autoarm's whole argument is that a game with nothing should not
 * load our module at all.
 * Every other line in the file is copied byte for byte, including one longer than our buffers. The file
 * is written only if the result differs from what was read. */
static int agent_autoarm_apply_locked(const char wanted[][16], int nwanted, int *out_armed) {
    if (out_armed) *out_armed = 0;
    long n = 0;
    char *doc = slurp(GH_PLUGINS_INI, &n);
    if (!doc) return -1;

    size_t cap = (size_t)n + (size_t)AUTOARM_MAX * 80 + 1024;
    char *out = (char *)malloc(cap);
    if (!out) { free(doc); return -1; }
    size_t w = 0;

    /* DOES THIS FILE USE CRLF? Decided once, from its first line ending, and applied to every line we
       emit ourselves. Without this our inserted line would be the one odd line out in a config the
       owner edited on a PC - and it would compare unequal on every boot and be rewritten for ever,
       which is the same pointless churn the purge gate was fixed to avoid. */
    const char *NL = "\n";
    {
        const char *nl = strchr(doc, '\n');
        if (nl && nl > doc && nl[-1] == '\r') NL = "\r\n";
    }

    char written[AUTOARM_MAX];      /* our line emitted inside that title's section */
    char seen[AUTOARM_MAX];         /* the title has a section at all */
    memset(written, 0, sizeof(written));
    memset(seen, 0, sizeof(seen));

    int cur = -1;                   /* index into wanted[] of the section we are inside, or -1 */
    int in_default = 0;

    char *p = doc;
    while (p && *p) {
        char *e = strchr(p, '\n');
        size_t len = e ? (size_t)(e - p) : strlen(p);
        char line[512];
        size_t cl = len < sizeof(line) - 1 ? len : sizeof(line) - 1;
        memcpy(line, p, cl);
        line[cl] = 0;
        const char *t = line;
        while (*t == ' ' || *t == '\t') t++;

        if (w + len + 128 > cap) { free(out); free(doc); return -1; }

        if (*t == '[') {
            /* Leaving a wanted section without having written our line: write it now. */
            if (cur >= 0 && !written[cur]) {
                w += (size_t)snprintf(out + w, cap - w, "%s%s", PMS_AGENT_PRX, NL);
                written[cur] = 1;
            }
            in_default = !strncmp(t, "[default]", 9);
            cur = -1;
            for (int i = 0; i < nwanted; i++) {
                size_t wl = strlen(wanted[i]);
                if (!strncmp(t + 1, wanted[i], wl) && t[1 + wl] == ']') { cur = i; seen[i] = 1; break; }
            }
            memcpy(out + w, p, len); w += len; out[w++] = '\n';
        } else if (in_default) {
            /* Untouched, whatever it says. */
            memcpy(out + w, p, len); w += len; out[w++] = '\n';
        } else if (agent_line_is_ours(line)) {
            if (cur >= 0 && !written[cur]) {
                w += (size_t)snprintf(out + w, cap - w, "%s%s", PMS_AGENT_PRX, NL);
                written[cur] = 1;
            }
            /* else: dropped - a stale arm in a title we no longer want, or a duplicate. */
        } else {
            /* The original span including any trailing '\r', then the newline that terminated it:
               a CRLF line comes back out as CRLF without this needing to know. */
            memcpy(out + w, p, len); w += len; out[w++] = '\n';
        }
        p = e ? e + 1 : NULL;
    }
    if (cur >= 0 && !written[cur]) {
        w += (size_t)snprintf(out + w, cap - w, "%s%s", PMS_AGENT_PRX, NL);
        written[cur] = 1;
    }
    for (int i = 0; i < nwanted; i++) {
        if (seen[i]) continue;
        w += (size_t)snprintf(out + w, cap - w, "%s[%s]%s%s%s",
                              NL, wanted[i], NL, PMS_AGENT_PRX, NL);
        written[i] = 1;
    }

    int armed = 0;
    for (int i = 0; i < nwanted; i++) if (written[i]) armed++;
    if (out_armed) *out_armed = armed;

    int rc = 0;
    if (w != (size_t)n || memcmp(out, doc, w) != 0) rc = gh_ini_write_whole(out, w);
    free(out);
    free(doc);
    return rc;
}

/* ---- THE FOUR WRAPPERS -----------------------------------------------------------------------
 * Every write of the owner's plugin list goes through one of these, and the lock is held across the
 * whole read-modify-write because the read is where the decision comes from. The _locked forms exist
 * for the calls BETWEEN writers - agent_set_enabled and agent_enable_for_title both set the loader
 * notification from inside their own update - which would otherwise lock a non-recursive mutex twice.
 */
static int gh_set_load_notification(int on) {
    GH_INI_LOCK();
    int rc = gh_set_load_notification_locked(on);
    GH_INI_UNLOCK();
    return rc;
}

static int agent_set_enabled(int want_on) {
    GH_INI_LOCK();
    int rc = agent_set_enabled_locked(want_on);
    GH_INI_UNLOCK();
    return rc;
}

static int agent_enable_for_title(const char *tid) {
    GH_INI_LOCK();
    int rc = agent_enable_for_title_locked(tid);
    GH_INI_UNLOCK();
    return rc;
}

static int agent_autoarm_apply(const char wanted[][16], int nwanted, int *out_armed) {
    GH_INI_LOCK();
    int rc = agent_autoarm_apply_locked(wanted, nwanted, out_armed);
    GH_INI_UNLOCK();
    return rc;
}


/* TAKE THE IN-GAME PLUGIN BACK OFF THE CONSOLE.
 *
 * We used to write pms-agent.prx into /data/GoldHEN/plugins and list it under [default], so that
 * GoldHEN's loader put it inside every game and the shop could reach that game's memory through
 * it. IT HANGS GAMES: with it listed, Dark Souls II sticks for ever on the PS4's "Please wait..."
 * screen - measured twice on the owner's console - and the plugin's own socket never comes up, so
 * it is hanging at or before plugin_load rather than misbehaving afterwards.
 *
 * The architecture was the mistake and not the detail. Our PS5 payload reaches a running game's
 * memory from OUTSIDE it and has never destabilised one; code of ours INSIDE somebody's game can
 * hang it, crash it or corrupt it, and all three look like a broken app to the person holding the
 * controller.
 *
 * WHY THIS IS AN ACTIVE REMOVAL AND NOT JUST "WE STOPPED WRITING IT". Both the .prx and the line
 * in plugins.ini survive a reboot AND a re-jailbreak. A console left with the helper listed would
 * hang on the next game launch with nothing of ours running at all, and there would be nothing to
 * press to fix it. Undoing our own change has to be something this payload does on its own.
 *
 * Returns the number of things it removed, or 0 when there was nothing of ours left.
 */
static int agent_purge(void) {
    int did = 0;
    agent_info_forget();          /* nothing cached about a helper we are taking away is still true */

    /* Take our line out of GoldHEN's plugin list first. If anything below fails, the console is
       still safe: an unlisted plugin is never loaded, whether or not its file is still there. */
    /* == 1, NOT >= 0. A line we already commented out on an earlier boot is harmless - an unlisted
       plugin is never loaded - so re-entering here bought nothing and cost something: it rewrote the
       owner's plugin list to byte-identical content on EVERY payload load, while klog announced
       "unlisted the in-game plugin" and startup_extras reported "purge removed 1 item(s)" for ever.
       Measured in a host harness carved from these same functions: boot 1 state=1, 213 -> 215 bytes,
       did=1; boots 2 to 5 state=0, and with the old gate the file went 215 -> 215 BYTE-IDENTICAL
       with did=1 every time. Reporting a removal that did not happen is how a real failure hides. */
    if (agent_enabled_state() == 1) {
        if (agent_set_enabled(0) == 0) {
            klog_puts("pms: unlisted the in-game plugin in GoldHEN's plugins.ini\n");
            did++;
        }
    }
    /* GIVE THE OWNER THEIR BANNER BACK. Arming switches GoldHEN's load notification off so our own
       message is the only one; nothing of ours is listed any more, so the setting is not ours to keep
       holding down. Unconditional and best-effort: it is one key, and it is theirs. */
    (void)gh_set_load_notification(1);

    struct stat st;
    if (stat(PMS_AGENT_PRX, &st) == 0) {
        if (unlink(PMS_AGENT_PRX) == 0) {
            klog_puts("pms: removed /data/GoldHEN/plugins/pms-agent.prx\n");
            did++;
        }
    }
    /* A .part left behind by an interrupted write of an earlier build. */
    char part[300];
    snprintf(part, sizeof(part), "%s.part", PMS_AGENT_PRX);
    if (stat(part, &st) == 0 && unlink(part) == 0) did++;

    /* The marker that used to record "this console has been set up once". Nothing reads it any
       more, and leaving it would quietly change the meaning of a future first install. */
    if (stat(AGENT_SETUP_MARK, &st) == 0 && unlink(AGENT_SETUP_MARK) == 0) did++;

    return did;
}

/* ================= THE FILE CHANNEL TO THE IN-GAME AGENT =================
 *
 * The agent used to serve memory over a loopback socket. It does not any more, and that is the
 * whole point: opening a listening socket inside a game process is the ONE thing our plugin did
 * that no plugin known to load cleanly on this console does, and every edition that did it broke
 * games - ending with a console that needed a reboot and a re-jailbreak. Files are a mechanism the
 * console's own plugins demonstrate is safe in exactly this context.
 *
 * One request at a time, written to a ".tmp" and renamed into place so neither side can read a
 * half-written file:
 *     cmd.bin   WE write it, the agent reads and deletes it
 *     res.bin   the AGENT writes it, we read and delete it
 *
 *     request   "PMSC" seq:u32 op:u8 pad:u8[3] addr:u64 len:u32   (24 bytes) [+len for WRITE]
 *     response  "PMSR" seq:u32 st:u8 pad:u8[3] len:u32            (16 bytes) [+len for READ]
 *
 * `seq` is echoed so a reply can never be taken for the answer to a different question. `len` is
 * the length the request is ABOUT - for a read nothing follows the header. The agent polls twice a
 * second, so a round trip settles well inside the timeout below.
 * ======================================================================================= */
#define AGENT_OP_PING   1
#define AGENT_OP_STATUS 2
#define AGENT_OP_READ   3
#define AGENT_OP_WRITE  4
/* ONE WIRE CONSTANT, THREE COPIES - they move together or the channel mismatches. The others are
   PMS_MAX_CHUNK (ps4-app/plugin/source/main.c) and CHUNK (ps4-app/plugin/test/harness.c), and the
   PC test compares a real exchange against the real agent, so a drift shows up as a red suite.
   4 KiB, not the 64 KiB this used to be: the agent sizes two static buffers from it and so reserved
   128 KiB inside somebody's game for a path that never moves more than 256 bytes. */
#define AGENT_CHUNK   (4 * 1024)
_Static_assert(AGENT_CHUNK >= 420, "the agent's OP_STATUS answer can be 420 bytes");
#define AGENT_REQ_HDR 24
#define AGENT_RES_HDR 16
#define AGENT_REQ_MAGIC "PMSC"
#define AGENT_RES_MAGIC "PMSR"
/* Generous next to the agent's half-second poll, short enough that a panel never feels hung: the
   answer either arrives within a couple of polls or the agent is not in the game. */
#define AGENT_WAIT_MS 2500
#define AGENT_PORT    0          /* kept so /api/engine/agent's reply shape does not change */

/* The same two candidates the agent tries, in the same order. Whichever it could write in is the
   one its files appear in, so we simply look in both. */
#define AGENT_DIR "/data/pkg-mutant-shop/agent"
static const char *const AGENT_DIRS[] = {
    AGENT_DIR,
    "/data/GoldHEN/pms-agent",
    NULL
};

/* HOW STALE IS TOO STALE, in one place. The agent rewrites alive.bin every couple of seconds while
   it is inside a running game, so its mtime answers "is anyone home" without asking anything. Both
   readers - agent_req before every exchange, and the watcher once every two seconds - use this
   number, because two copies of it would drift and the symptom would be a panel that disagrees with
   a toast. */
#define AGENT_ALIVE_MAX_AGE 8

/* IS AN AGENT ALIVE IN A GAME RIGHT NOW - one stat per candidate directory, no round trip at all.
   This is what makes "no agent" cost a tenth of a second instead of waiting out the full timeout on
   a route the panel polls. */
static int agent_alive_fresh(void) {
    for (int d = 0; AGENT_DIRS[d]; d++) {
        char alive[160];
        snprintf(alive, sizeof(alive), "%s/alive.bin", AGENT_DIRS[d]);
        struct stat st;
        if (stat(alive, &st) != 0) continue;
        long long age = (long long)time(NULL) - (long long)st.st_mtime;
        if (age < 0) age = 0;
        if (age <= AGENT_ALIVE_MAX_AGE) return 1;
    }
    return 0;
}

static int agent_write_atomic(const char *path, const char *tmp,
                              const unsigned char *buf, size_t n) {
    int f = open(tmp, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (f < 0) return -1;
    size_t done = 0;
    while (done < n) {
        ssize_t w = write(f, buf + done, n - done);
        if (w <= 0) { close(f); unlink(tmp); return -1; }
        done += (size_t)w;
    }
    close(f);
    /* UNLINK FIRST, and only here. The agent empties cmd.bin with O_TRUNC rather than deleting it -
       sceKernelUnlink has no precedent among the plugins this console loads cleanly - so this is now
       a rename onto an EXISTING file, which is not dependable on this platform (it failed every
       single plugins.ini write until gh_ini_write_whole stopped relying on it).
       Safe here for a reason that does NOT apply to plugins.ini: the only reader of cmd.bin is our
       own agent, and a momentarily absent cmd.bin means "no request pending", which is the state it
       held a moment ago. plugins.ini is read by GoldHEN's loader when a GAME starts, so a window with
       no file there costs the owner their plugins. */
    unlink(path);
    if (rename(tmp, path) != 0) { unlink(tmp); return -1; }
    return 0;
}

static int agent_read_whole(const char *path, unsigned char *buf, size_t cap, size_t *out_n) {
    int f = open(path, O_RDONLY);
    if (f < 0) return -1;
    size_t n = 0;
    for (;;) {
        ssize_t r = read(f, buf + n, cap - n);
        if (r <= 0) break;
        n += (size_t)r;
        if (n >= cap) break;
    }
    close(f);
    *out_n = n;
    return 0;
}

/* ONE request, ONE answer. Returns 0, or negative: -1 nowhere to talk, -2 could not post the
   request, -3 no answer in time (no agent in the game), -4 malformed answer, -5 answer too big,
   and -(100+status) when the AGENT ITSELF refused - which is a different thing from not being
   there, and the panel says so. `wirelen` is the length the request is about; `inlen` is how many
   bytes actually follow it. They differ for a read, where nothing follows at all. */
/* ONE EXCHANGE AT A TIME. main() spawns a thread per connection and conn_thread takes no global
   request lock, so two agent-touching requests genuinely do run at once - and this function shares
   four things with no protection at all: the static seq counter (incremented non-atomically), the
   static req buffer, the static rsp buffer, and the single pair of cmd.bin/res.bin files on disk.
   Two callers interleaving there do not merely confuse each other's answers; one can read the other's
   reply and act on it, and acting on it means writing bytes into a running game.
   Implemented as a wrapper rather than by hand-placing unlocks: the body below has six returns and
   two continues, and six hand-placed unlocks is how a deadlock ships. */
static pthread_mutex_t g_agent_lock = PTHREAD_MUTEX_INITIALIZER;

static int agent_req_locked(int op, unsigned long long addr,
                            const void *in, unsigned int inlen, unsigned int wirelen,
                            void *out, unsigned int outcap, unsigned int *outlen) {
    if (outlen) *outlen = 0;
    /* THE WHOLE GUARD, not a third of it. wirelen was checked and inlen was not, while the memcpy
       below copies inlen bytes into a buffer sized for AGENT_CHUNK and agent_write_atomic then
       over-READS the same buffer by the same margin. inlen > wirelen is strictly stronger than
       inlen > AGENT_CHUNK here (wirelen is bounded on the line above) and it additionally rejects a
       header that declares more bytes than actually follow - which would make the agent write
       whatever happens to sit after our data into the game. */
    if (wirelen > AGENT_CHUNK || inlen > wirelen) return -5;
    if (op == AGENT_OP_WRITE && inlen != wirelen) return -5;

    static unsigned int g_seq = 0;
    unsigned int seq = ++g_seq;

    static unsigned char req[AGENT_CHUNK + AGENT_REQ_HDR];
    memcpy(req, AGENT_REQ_MAGIC, 4);
    memcpy(req + 4, &seq, 4);
    req[8] = (unsigned char)op;
    req[9] = req[10] = req[11] = 0;
    memcpy(req + 12, &addr, 8);
    memcpy(req + 20, &wirelen, 4);
    if (inlen) memcpy(req + AGENT_REQ_HDR, in, inlen);

    for (int d = 0; AGENT_DIRS[d]; d++) {
        char cmd[160], cmdt[176], res[160], alive[160];
        snprintf(cmd,  sizeof(cmd),  "%s/cmd.bin", AGENT_DIRS[d]);
        snprintf(cmdt, sizeof(cmdt), "%s/cmd.tmp", AGENT_DIRS[d]);
        snprintf(res,  sizeof(res),  "%s/res.bin", AGENT_DIRS[d]);
        snprintf(alive, sizeof(alive), "%s/alive.bin", AGENT_DIRS[d]);

        /* IS ANYONE HOME? The agent rewrites alive.bin every few seconds while it is inside a
           running game. No file, or a stale one, means there is nothing to ask - and answering
           that in one stat() is the difference between a panel that refreshes instantly and one
           that waits out the full timeout on every poll. Both sides read the same filesystem
           clock, so comparing its mtime to now needs nothing shared but the disk. */
        struct stat ast;
        if (stat(alive, &ast) != 0) continue;
        long long age = (long long)time(NULL) - (long long)ast.st_mtime;
        if (age < 0) age = 0;
        if (age > AGENT_ALIVE_MAX_AGE) continue;   /* the game it was in is gone */

        /* A stale answer from a previous round must never be read as this one's. */
        unlink(res);
        if (agent_write_atomic(cmd, cmdt, req, (size_t)AGENT_REQ_HDR + inlen) != 0) continue;

        static unsigned char rsp[AGENT_CHUNK + AGENT_RES_HDR];
        int waited = 0, stale = 0;
        while (waited < AGENT_WAIT_MS) {
            struct stat st;
            if (stat(res, &st) == 0 && st.st_size >= AGENT_RES_HDR) {
                size_t n = 0;
                if (agent_read_whole(res, rsp, sizeof(rsp), &n) == 0 && n >= AGENT_RES_HDR) {
                    /* NOTHING IS UNLINKED UNTIL THE ANSWER PARSES. The agent writes res.bin straight
                       into place now (no .tmp, no rename - see write_whole in the plugin), so this
                       can catch it mid-write. Unlinking first, which is what this used to do,
                       DELETED the agent's in-progress file: the request could then never be answered
                       and the agent's next write recreated a file nobody was waiting for. */
                    if (memcmp(rsp, AGENT_RES_MAGIC, 4) != 0) { unlink(res); return -4; }
                    unsigned int rseq = 0, rlen = 0;
                    memcpy(&rseq, rsp + 4, 4);
                    memcpy(&rlen, rsp + 12, 4);
                    if (rseq != seq) {
                        /* A LATE ANSWER IS NOT A MALFORMED ONE. The agent empties cmd.bin the moment
                           it reads it and writes res.bin only when it finishes, so after one timeout
                           its reply carries the PREVIOUS seq and lands somewhere inside the next
                           request's wait - where treating it as a protocol error charged a healthy
                           agent two failures for one slow beat. Drop that answer and keep waiting for
                           ours; bounded, because an agent that only ever answers the wrong question
                           must still end up as a timeout rather than a loop. The clock is advanced
                           explicitly - a bare continue would skip the usleep below. */
                        unlink(res);
                        if (++stale > 2) break;
                        usleep(10 * 1000);
                        waited += 10;
                        continue;
                    }
                    if (rlen > AGENT_CHUNK) { unlink(res); return -4; }
                    if ((size_t)AGENT_RES_HDR + rlen > n) {
                        /* STILL BEING WRITTEN. The header is there and it is ours, but the payload it
                           declares has not all landed - a 200 KB write spans several sceKernelWrite
                           calls. This is the ordinary case for a large read, not an error: leave the
                           file alone and look again. Measured - the PC harness turned red on exactly
                           two checks, both large payloads, when this returned -4. */
                        usleep(10 * 1000);
                        waited += 10;
                        continue;
                    }
                    int st8 = rsp[8];
                    unlink(res);
                    if (rlen) {
                        if (rlen > outcap) return -5;
                        memcpy(out, rsp + AGENT_RES_HDR, rlen);
                    }
                    if (outlen) *outlen = rlen;
                    return st8 ? -(100 + st8) : 0;
                }
            }
            /* 10 ms, NOT 50. With the agent now looking every 25 ms while a session is in
               progress, a 50 ms poll on this side would be the new floor - it would have thrown away
               half of what the other change just won. This runs only while a request is actually
               outstanding, never at rest. */
            usleep(10 * 1000);
            waited += 10;
        }
        /* No answer: take our request back so it cannot be executed later, out of order, by an
           agent that loads into the NEXT game. */
        unlink(cmd);
    }
    return -3;
}

/* The gate. TRYLOCK, not lock: /api/cheat/running and /api/mods are polled by the panel, and a
   queue on a polled route is a stall the owner reads as a hung app. Somebody else mid-exchange is a
   fact worth reporting, not worth waiting for - the next poll is half a second away. */
static int agent_req(int op, unsigned long long addr,
                     const void *in, unsigned int inlen, unsigned int wirelen,
                     void *out, unsigned int outcap, unsigned int *outlen) {
    /* A SHORT WAIT, THEN BUSY - never an open-ended queue. A bare trylock would have been wrong in
       the other direction: /api/cheat/running is polled about once a second and an exchange can take
       longer than that, so two overlapping polls would report "no helper" and the panel would gray
       the toggle out mid-session. 300 ms covers an overlap without ever holding a polled route long
       enough to read as a stall. */
    int got = 0;
    for (int t = 0; t < 6; t++) {
        if (pthread_mutex_trylock(&g_agent_lock) == 0) { got = 1; break; }
        usleep(50 * 1000);
    }
    if (!got) {
        if (outlen) *outlen = 0;
        return -6;                      /* busy: another request owns the channel right now */
    }
    int rc = agent_req_locked(op, addr, in, inlen, wirelen, out, outcap, outlen);
    pthread_mutex_unlock(&g_agent_lock);
    return rc;
}

/* THE TWO FUNCTIONS THE WHOLE CHEAT STACK IS BUILT ON. Same signatures as the PS5's, same return
   convention (0 good, negative bad), so every function above them ports across untouched. */
static int mem_read(pid_t pid, intptr_t addr, void *buf, size_t len) {
    (void)pid;                                 /* the agent IS the process - see the note above */
    unsigned char *p = (unsigned char *)buf;
    while (len) {
        unsigned int take = len > AGENT_CHUNK ? AGENT_CHUNK : (unsigned int)len;
        unsigned int got = 0;
        int rc = agent_req(AGENT_OP_READ, (unsigned long long)addr, NULL, 0, take, p, take, &got);
        if (rc != 0) return rc;
        if (got != take) return -7;
        p += take;
        addr += take;
        len -= take;
    }
    return 0;
}

static int mem_write(pid_t pid, intptr_t addr, const void *buf, size_t len) {
    (void)pid;
    const unsigned char *p = (const unsigned char *)buf;
    while (len) {
        unsigned int take = len > AGENT_CHUNK ? AGENT_CHUNK : (unsigned int)len;
        int rc = agent_req(AGENT_OP_WRITE, (unsigned long long)addr, p, take, take, NULL, 0, NULL);
        if (rc != 0) return rc;
        p += take;
        addr += take;
        len -= take;
    }
    return 0;
}

/* Is the agent in the game that is running, and what is its image base?
   Returns 0 and fills `json` with the agent's own status document, or negative when there is no
   agent to ask. The shop never invents a base: the agent reports what the module actually says. */
/* THE AGENT'S STATUS, CACHED - because every poller asks for it and they were fighting each other.
 *
 * MEASURED on a live session: seven concurrent readers, which is what an open Cheats panel plus the
 * library page produce, and 71 of 289 reads returned can_cheat=false with NO writes involved. They
 * were all queueing on the channel mutex, and a reader that cannot get it within its budget returns
 * -6, which /api/cheat/running reports as "no helper in this game" - tiles greyed, the game dropped
 * off the top of the library, the whole thing looking like a disconnect.
 *
 * A bigger timeout would only move the stall onto a polled route. The real observation is that they
 * are all asking the same question, and its answer CANNOT CHANGE while a game runs: pid, image base,
 * module name and title id are fixed from the moment the agent starts serving. So one exchange
 * answers every caller for a second.
 *
 * THE CACHE IS DELIBERATELY ONLY THE STATUS DOCUMENT. Reads and writes of game memory are never
 * cached - they are the live state a cheat is gated on, and serving a stale one would apply a cheat
 * against bytes that are no longer there.
 */
#define AGENT_INFO_TTL_MS   1000        /* one exchange serves every poller in this window */
#define AGENT_INFO_STALE_MS 8000        /* ...and a busy channel may reuse it this far back */

static pthread_mutex_t g_info_lock = PTHREAD_MUTEX_INITIALIZER;
static char            g_info_doc[512];
static long long       g_info_at;       /* now_ms() when g_info_doc was last refreshed */

static int agent_info(char *json, size_t jsz) {
    if (jsz) json[0] = 0;

    long long now = now_ms();
    pthread_mutex_lock(&g_info_lock);
    if (g_info_doc[0] && (now - g_info_at) < AGENT_INFO_TTL_MS) {
        snprintf(json, jsz, "%s", g_info_doc);
        pthread_mutex_unlock(&g_info_lock);
        return 0;
    }
    pthread_mutex_unlock(&g_info_lock);

    unsigned int n = 0;
    char tmp[512];
    int rc = agent_req(AGENT_OP_STATUS, 0, NULL, 0, 0, tmp, sizeof(tmp) - 1, &n);
    if (rc != 0) {
        /* BUSY IS NOT GONE. Another caller holds the channel; if we had a good answer moments ago it
           is still true, because none of what this document says can change while the game runs.
           Anything older than the heartbeat's own staleness window is not reused - "the agent is
           gone" has to remain reportable when it is actually true. */
        if (rc == -6) {
            pthread_mutex_lock(&g_info_lock);
            int fresh = (g_info_doc[0] && (now - g_info_at) < AGENT_INFO_STALE_MS);
            if (fresh) snprintf(json, jsz, "%s", g_info_doc);
            pthread_mutex_unlock(&g_info_lock);
            if (fresh) return 0;
        }
        return rc;
    }
    if (n >= sizeof(tmp)) n = sizeof(tmp) - 1;
    tmp[n] = 0;

    pthread_mutex_lock(&g_info_lock);
    snprintf(g_info_doc, sizeof(g_info_doc), "%s", tmp);
    g_info_at = now_ms();
    pthread_mutex_unlock(&g_info_lock);

    snprintf(json, jsz, "%s", tmp);
    return 0;
}

/* Forget it. Called where the agent may have changed under us - a new game, or the helper being
   purged - so the next question is asked for real instead of answered from a session that is over. */
static void agent_info_forget(void) {
    pthread_mutex_lock(&g_info_lock);
    g_info_doc[0] = 0;
    g_info_at = 0;
    pthread_mutex_unlock(&g_info_lock);
}

/* The game the agent is sitting in, as pid + base, in the shape the PS5's running_game() returns.
   Named the same for the same reason mem_read is: the ported cheat code calls it. */
/* DOES THE AGENT AGREE WITH THE CONSOLE ABOUT WHICH GAME THIS IS?
   1 they agree, 0 they disagree, -1 the agent reported no title of its own.

   Written once because it has to hold at TWO places and only held at one. The pid and base describe
   the process the agent is sitting in; the title comes from the console's foreground app. They are
   normally the same game and can come apart - the owner closes one game and opens another, and for a
   moment an agent still answering from the old process hands out a live pid and base belonging to a
   title that is no longer running. Writing a cheat then writes it into the wrong game, which is the
   exact class of fault this project has already shipped once (a PS4 game's toggles reaching the PS5).
   Refusing is the right answer rather than preferring one source: whichever is stale, we cannot tell
   which, and "the game is not ready" is a true thing to say until they agree again. */
static int agent_title_agrees(const char *info, const char *console_tid,
                              char *seen_out, size_t seen_sz) {
    if (seen_sz) seen_out[0] = 0;
    const char *at = info ? strstr(info, "\"title_id\":\"") : NULL;
    if (!at) return -1;
    char seen[16] = {0};
    const char *q = at + 12;
    size_t k = 0;
    while (q[k] && q[k] != '"' && k < sizeof(seen) - 1) { seen[k] = q[k]; k++; }
    if (!seen[0]) return -1;
    if (seen_sz) snprintf(seen_out, seen_sz, "%s", seen);
    return (console_tid && !strcmp(seen, console_tid)) ? 1 : 0;
}

/* THE IMAGE BASE IS A FACT SOMEBODY CAN BE ASKED FOR, not a default to fall back on first. Two
   routes used to reach straight for the PS4's no-ASLR load address whenever the caller left `base`
   out, so a game that did NOT load there had every cheat offset computed from the wrong place - and
   nothing downstream could tell a guessed base from a measured one. The agent measures it for
   itself and reports it, so the order is: what the caller said, then what the agent says, and only
   then the no-ASLR address - the same order ps4_patch_action_json already uses. */
static intptr_t agent_image_base(void) {
    char info[512];
    if (agent_info(info, sizeof(info)) != 0) return 0;
    const char *b = strstr(info, "\"base\":\"0x");
    if (!b) return 0;
    return (intptr_t)strtoull(b + 10, NULL, 16);
}

/* The module's size, straight out of the same reply agent_image_base() reads. Needed so "search the
   whole module" is a measured span rather than a guessed one. 0 when the agent cannot say. */
static long long agent_image_size(void) {
    char info[512];
    if (agent_info(info, sizeof(info)) != 0) return 0;
    const char *z = strstr(info, "\"size\":");
    if (!z) return 0;
    return strtoll(z + 7, NULL, 10);
}

static int running_game(char *title, size_t tsz, pid_t *out_pid, intptr_t *out_base) {
    if (tsz) title[0] = 0;
    if (out_pid) *out_pid = 0;
    if (out_base) *out_base = 0;

    char info[512];
    if (agent_info(info, sizeof(info)) != 0) return -1;      /* no agent -> no live game for us */

    const char *b = strstr(info, "\"base\":\"0x");
    const char *p = strstr(info, "\"pid\":");
    if (!b || !p) return -1;
    if (out_base) *out_base = (intptr_t)strtoull(b + 10, NULL, 16);
    if (out_pid)  *out_pid  = (pid_t)strtol(p + 6, NULL, 10);

    /* The TITLE comes from the console, not from the agent: the agent knows which module it is in,
       and app.db plus sceKernelGetAppInfo know which game that is. One fact, one source. */
    running_title_id(title, tsz);
    if (!title[0]) return -1;

    /* AND THE TWO SOURCES MUST AGREE - see agent_title_agrees above for why this is a refusal. */
    char seen[16] = {0};
    if (agent_title_agrees(info, title, seen, sizeof(seen)) == 0) {
        ilog("running_game: the agent is in %s but the console says %s - refusing", seen, title);
        if (out_pid) *out_pid = 0;
        if (out_base) *out_base = 0;
        if (tsz) title[0] = 0;
        return -1;
    }
    return 0;
}

/* THE CHEAT ENGINE ITSELF - the PS5's, copied by tools/ps4_sync_cheat_core.py and checked by both
   builds. It is included HERE and not at the top of the file because everything in it is written
   against mem_read, mem_write and running_game, which are defined immediately above. */
/* WHAT A FILE IS, READ THE WAY BOTH CONSOLES READ IT (4.0.0, CONTRACT A9/B4): the package header
   reader (pms_pkg_facts), the ELF gate (pms_elf_kind) and the cheat file test (pms_is_cheat_json).
   INCLUDED BEFORE cheat_core.h ON PURPOSE: that file is the PS5's cheat_sniff copied verbatim, and
   once the PS5's sniff asks pms_is_cheat_json the copy asks it too - so the test has to be declared
   ahead of it. The header declares json_str_after itself; cheat_core.h defines it just below. */
#include "../../shared/pms_ftype.h"
#include "cheat_core.h"

/* ONE CHEAT INTAKE AT A TIME (4.0.0, CONTRACT B4). The shared intake counts every file it leaves
   where it is in ONE counter (cheat_intake_dir's), and the rescan answers that count as not_cheat:
   reset, intake, read. The boot's intake runs on its own thread after the listener is up, so a
   rescan pressed meanwhile would count the boot's files as its own, and two rescans at once would
   each reset the other's count. This lock is held around the rescan's three steps and around the
   boot's intake, and around nothing else: no other lock is taken while it is held, and it is never
   taken while another one is (this payload is threaded). */
static pthread_mutex_t g_cheat_intake_lock = PTHREAD_MUTEX_INITIALIZER;

/* /api/cheat/rescan's intake: what it filed, and in `not_cheat` what it left where it was. */
static int p4_cheat_rescan(int *not_cheat) {
    pthread_mutex_lock(&g_cheat_intake_lock);
    (void)cheat_intake_dir(NULL, 0, 0);          /* what an earlier intake left counted is not ours */
    int filed = cheat_intake_all();
    int left = cheat_intake_dir(NULL, 0, 0);
    pthread_mutex_unlock(&g_cheat_intake_lock);
    if (not_cheat) *not_cheat = left;
    return filed;
}

/* The boot's intake (startup_extras), under the same lock. */
static int p4_cheat_intake_boot(void) {
    pthread_mutex_lock(&g_cheat_intake_lock);
    int filed = cheat_intake_all();
    pthread_mutex_unlock(&g_cheat_intake_lock);
    return filed;
}

/* ---------------- bringing this console's network libraries up ------------------------------
 *
 * THE SHARED LANE NEVER DID. github_lane.h goes straight to sceNetPoolCreate -> sceSslInit ->
 * sceHttpInit. On the PS5 that works because its payload environment already has the stack up; on
 * the PS4 it depends on what the process inherited, and the measurement is stark. Two processes,
 * the same ELF code, the same loader:
 *
 *     loaded 12:41   read five projects from GitHub fine, two never seen before, nine seconds
 *     loaded 12:55   send=0x804101e2 on 12 asks out of 12, sixty seconds of timeout each
 *                    - and the download lane failed the same way
 *     the PS5        6 of 6, two seconds each, throughout
 *
 * 0x804101e2 is libnet's RESOLVER_ETIMEDOUT: the name never resolves. Not TLS, not a certificate -
 * the request never leaves.
 *
 * WHAT THE SDK ON THIS MACHINE SAYS IS MISSING, in its own sample
 * (ps4tool/OpenOrbis/.../samples/net_http/net_http/main.c:30-50): load the NET, HTTP and SSL
 * sysmodules, call sceNetInit(), and only then create the pool and the contexts.
 *
 * AND IT IS NOT THE CURE. This was built and loaded and measured, and it changed nothing: all
 * five calls return 0 - including sceNetInit() - and the same twelve asks still failed twelve
 * times. Starting nanodns did not help either. It is kept because it is the initialisation the
 * SDK documents, it costs nothing, and it removes one variable from whatever the real cause turns
 * out to be; it is NOT kept because it fixes anything.
 *
 * WHAT IS KNOWN, SO THE NEXT ATTEMPT DOES NOT REPEAT THESE:
 *   the transport is fine     by name http://example.com/ fails 0x804101e2; by IP, the same lane
 *                             downloaded 4096 bytes from this PC. No TLS is involved either way.
 *   it is process-local       the process loaded at 12:41 read five projects; 12:55 and 13:42 read
 *                             none out of twelve. Same ELF, same loader.
 *   the BROWSER resolves      throughout all of it, the page in the console's own browser read
 *                             five projects from api.github.com - which is why phbGhRelease is
 *                             load-bearing on this console and not a nicety.
 *   not the sysmodules        see above, all zeros.
 *   not nanodns               started it, re-measured, no change.
 *
 * EVERY ID AND SIGNATURE HERE WAS READ OUT OF A REAL HEADER, not inferred - this project has paid
 * for an inferred system call before, with a crashed console:
 *     include/orbis/_types/sysmodule.h:153-171   NETCTL 0x80000009   HTTP 0x8000000A
 *                                                SSL 0x8000000B      NET 0x8000001C
 *     include/orbis/Sysmodule.h:40               uint32_t sceSysmoduleLoadModuleInternal(enum)
 *     include/orbis/net.h:251                    int32_t sceNetInit()
 * and nm over the SDK we link against finds both exported.
 *
 * NON-FATAL IN EVERY DIRECTION. A module that will not load and an init that refuses are both
 * recorded and then ignored: the console that inherits a working stack must go on working, and a
 * refusal there means "already up", which is the good case. The codes are kept so that
 * /api/net/init can show them rather than leaving the next person to guess again.
 * ------------------------------------------------------------------------------------------- */
#define ORBIS_SYSMODULE_INTERNAL_NETCTL  0x80000009
#define ORBIS_SYSMODULE_INTERNAL_HTTP    0x8000000A
#define ORBIS_SYSMODULE_INTERNAL_SSL     0x8000000B
#define ORBIS_SYSMODULE_INTERNAL_NET     0x8000001C

unsigned int sceSysmoduleLoadModuleInternal(unsigned int moduleId);
int sceNetInit(void);

static char g_net_up_log[260];
static int  g_net_up_done;

/* Load the net libraries and initialise them. Idempotent; returns 1 if it ran this time. */
static int p4_net_bring_up(void) {
    if (g_net_up_done) return 0;
    g_net_up_done = 1;
    /* THE ORDER THE SDK'S OWN SAMPLE USES. NETCTL is loaded as well because the resolver reads the
       console's network configuration through it, and it costs nothing when it is already there. */
    unsigned int mnetctl = sceSysmoduleLoadModuleInternal(ORBIS_SYSMODULE_INTERNAL_NETCTL);
    unsigned int mnet    = sceSysmoduleLoadModuleInternal(ORBIS_SYSMODULE_INTERNAL_NET);
    unsigned int mhttp   = sceSysmoduleLoadModuleInternal(ORBIS_SYSMODULE_INTERNAL_HTTP);
    unsigned int mssl    = sceSysmoduleLoadModuleInternal(ORBIS_SYSMODULE_INTERNAL_SSL);
    int ni = sceNetInit();
    snprintf(g_net_up_log, sizeof(g_net_up_log),
             "netctl=0x%x net=0x%x http=0x%x ssl=0x%x netinit=0x%x",
             mnetctl, mnet, mhttp, mssl, (unsigned)ni);
    ilog("net: brought the stack up - %s", g_net_up_log);
    return 1;
}

/* ---------------- THE ARCHIVE AND THE ART, both of which needed a decompressor ---------------
 *
 * THE SAME FILES THE PS5 BUILD INCLUDES. Not a generated copy like github_lane.h below: these
 * were written after both builds existed, so neither had to be left alone, and a copy is a thing
 * that rots. Everything they need from a host - mkparents, ilog, json_str_after, SHOP_DATA_DIR -
 * this file already had.
 *
 * tools/test_archive.py and tools/test_thumb.py are the only reason to trust any of it. See the
 * same block in ps5-app/onconsole/server.c for what each file does.
 * -------------------------------------------------------------------------------------------- */
#define THUMB_CACHE_DIR  SHOP_DATA_DIR "/thumbs"

/* json_str_after, which the shared planner reads param.json with, is already here: cheat_core.h
   defines it. Writing a second one next to it was a redefinition the compiler caught at once -
   which is the right outcome, and the reason these headers name what they need from a host. */

#include "../../shared/pms_inflate.h"
#include "../../shared/pms_zip.h"
#include "../../shared/pms_zplan.h"
#include "../../shared/pms_install.h"
#include "../../shared/pms_thumb.h"

/* ---- the console's own cover art -----------------------------------------------------------
 *
 * WHY THIS CONSOLE ESPECIALLY. /thumb/<TID>.jpg falls back to the title's full-size icon0.png
 * when there is no small copy, and on this console there never was one - the cache was filled
 * only by a companion. Measured on the owner's PS4: 23 covers, 7.1 MB, mean 325 KB each, and this
 * is the browser that least tolerates it. Through pms_thumb.h the same covers are under 1 MB.
 */
static volatile int g_thumb_busy;

static int thumb_fill_one(const char *tid) {
    char src[700], dst[700];
    struct stat st;
    if (!tid || !tid[0]) return -1;
    snprintf(dst, sizeof(dst), "%s/%s.jpg", THUMB_CACHE_DIR, tid);
    /* ALREADY THERE IS ALREADY DONE, whoever made it. A companion that filled this cache is not
       second-guessed; this only fills the gaps. */
    if (stat(dst, &st) == 0 && S_ISREG(st.st_mode) && st.st_size > 0) return 1;
    if (!icon_path_for(tid, src, sizeof(src))) return -1;
    int rc = thumb_make(src, dst, THUMB_PX, THUMB_QUALITY);
    if (rc != THUMB_OK) {
        ilog("thumb: %s could not be made (%d)", tid, rc);
        return -1;
    }
    return 0;
}

static void *thumb_worker(void *arg) {
    (void)arg;
    mkparents(THUMB_CACHE_DIR "/x");
    mkdir(THUMB_CACHE_DIR, 0777);
    int made = 0, skipped = 0, failed = 0;
    DIR *d = opendir(APPMETA_ROOT);
    if (d) {
        struct dirent *e;
        while ((e = readdir(d))) {
            if (e->d_name[0] == '.') continue;
            /* A TITLE, NOT WHATEVER ELSE THE SYSTEM KEEPS HERE - see thumb_tid_ok(). */
            if (!thumb_tid_ok(e->d_name)) continue;
            int rc = thumb_fill_one(e->d_name);
            if (rc == 0) made++;
            else if (rc == 1) skipped++;
            else failed++;
        }
        closedir(d);
    }
    if (made || failed)
        ilog("thumb: %d made, %d already there, %d could not be made", made, skipped, failed);
    __sync_lock_release(&g_thumb_busy);
    return NULL;
}

/* ON A THREAD, even though this server is thread-per-connection: one pass decodes every PNG in
   the library, and doing that on the connection that asked for the first cover would make that
   one request pay for all of them.
   ONE SWEEP AT A TIME, CLAIMED IN ONE STEP: a page asks for a screenful of covers on as many connections,
   each on a thread of its own. Tested and then set, two of them could each find it free, and two sweeps
   write the JPEG encoder's static tables at once. */
static void thumb_fill_start(void) {
    if (__sync_lock_test_and_set(&g_thumb_busy, 1)) return;
    pthread_t t;
    pthread_attr_t a;
    pthread_attr_init(&a);
    pthread_attr_setstacksize(&a, 512 * 1024);
    if (pthread_create(&t, &a, thumb_worker, NULL) != 0) __sync_lock_release(&g_thumb_busy);
    else pthread_detach(t);
    pthread_attr_destroy(&a);
}

/* ---------------- downloading from a project, with no PC on the network ----------------------
 * The shared half of this - TLS, sha256, reading a release document, the six-hour cache - is
 * github_lane.h, generated from ps5-app/onconsole/server.c by tools/ps4_sync_github_lane.py and
 * checked for drift by both ELF builds. What is below is the PS4's own half.
 *
 * ITS OWN JOB RECORD. g_job in this file is the install/spawn job: it has a task, a title id and
 * a free-form state string, and the companion reads that shape. A download is a different thing
 * and gets a different record, rather than changing a contract that works.
 * -------------------------------------------------------------------------------------------- */
#define DL_BUF (1 << 20)

/* ONE STEP OF A DOWNLOAD JOB (3.99.5, D1/D2): what was done, on which console when the page reported
   it, how it went, and one line of what happened. */
typedef struct { char k[16]; char console[24]; char state[12]; char msg[124]; } p4_step_t;

typedef struct {
    int       id;
    int       active, cancel;
    long long done, total;
    char      state[16];              /* downloading | done | error | idle */
    char      name[200];
    char      msg[300];
    char      path[700], final[700];  /* <final>.part while it is arriving, then <final> */
    char      digest[72];
    char      purpose[16];
    int       stem_clean;
    /* GOLDHEN'S OWN COPY, by the name the catalogue gives it. A bare filename ending .elf, from
       the PAGE - it holds the catalogue, and this console must not invent a second name for a
       payload that already has one in /data/payloads. Empty for anything that is not a payload,
       and then nothing is published. */
    char      pm_file[200];
    /* The release this file came from, written beside it when the transfer finishes so the panel
       can stop offering an update that has already been taken. */
    char      tag[120];
    /* THE ARCHIVE HALF, exactly as the PS5's record carries it - the page sends one request shape
       to either console. See the note on dl_job_t in ps5-app/onconsole/server.c. */
    int       archive;
    char      ar_root[400];
    char      ar_tid[32];
    char      ar_data[400];
    /* WHICH CATALOGUE ITEM THIS JOB IS (3.99.5, CONTRACT A1/D2). A job that carries `item` is a PHB
       job: it is the row /api/queue shows as console-dl-<n>, the `job` /api/payloads reports, and
       the one the PC mirrors. A plain fetch carries none and is reported exactly as in 3.99.4. */
    char      item[64];
    char      platform[8];
    char      title[120];              /* the catalogue's name for it, for the queue row */
    int       apply;                   /* apply=1: a payload's note, journal line and GoldHEN copy */
    int       want_restart;            /* restart=1: asked for, and this console cannot do it */
    long long ended;                   /* epoch it finished, 0 while running */
    /* THE JOB'S OWN STEPS, and the ones the page reported with POST /api/payloads/step (D2). At
       most 12, one per (k, console), a repeat replaced. The console reports the steps it runs so
       every window's view of the job shows them. */
    p4_step_t steps[12];
    int       nsteps;
    /* HOW IT ENDED (C4/D2): downloaded | staged | installed | failed, what it staged and the sha of
       it, the restart answer (this console has none - "unsupported" when one was asked for), and
       what is left to do (`next`, D1). */
    char      outcome[16], restart[16], staged[700], sha[65], next[24], staged_how[12], why[40];
} p4_dlj_t;

static p4_dlj_t        g_dlj;
/* THE LAST PHB JOB BEFORE A PLAIN FETCH REPLACED IT (A1 `job` is "the current or last download job
   that carries an item"), and the console-dl-<n> row the owner dismissed. Both under g_dlj_lock. */
static p4_dlj_t        g_dlj_prev;
static int             g_dlj_dismissed;
static void dlj_progress_files(long long done, long long total);  /* with the other hooks below */
static int             g_dlj_seq;
static pthread_mutex_t g_dlj_lock = PTHREAD_MUTEX_INITIALIZER;
static void pl_gen_bump(void);         /* the writer generation, with the payload bookkeeping below */

/* THE STEP WORDS THIS CONSOLE RECORDS (D1/D2), and nothing else. */
static int p4_step_k_ok(const char *k) {
    static const char *const K[] = { "download", "unpack", "extras", "deliver", "install", "restart",
                                     "note", "helpers", "lines", "data", "partners", "stage", NULL };
    for (int i = 0; k && K[i]; i++) if (!strcmp(K[i], k)) return 1;
    return 0;
}
static int p4_step_state_ok(const char *s) {
    static const char *const S[] = { "todo", "doing", "done", "skipped", "queued", "error", NULL };
    for (int i = 0; s && S[i]; i++) if (!strcmp(S[i], s)) return 1;
    return 0;
}
/* One step on a job, by (k, console): a repeat is replaced in place; 0 when the job already holds
   twelve others. The sentence is one line of at most 120 bytes, never cut inside a character.
   Caller holds g_dlj_lock. */
static int p4_job_step_in(p4_dlj_t *j, const char *k, const char *console, const char *state,
                          const char *msg) {
    int i;
    if (!console) console = "";
    for (i = 0; i < j->nsteps; i++)
        if (!strcmp(j->steps[i].k, k) && !strcmp(j->steps[i].console, console)) break;
    if (i == j->nsteps) {
        if (j->nsteps >= (int)(sizeof(j->steps) / sizeof(j->steps[0]))) return 0;
        j->nsteps++;
    }
    snprintf(j->steps[i].k, sizeof(j->steps[i].k), "%s", k);
    snprintf(j->steps[i].console, sizeof(j->steps[i].console), "%s", console);
    snprintf(j->steps[i].state, sizeof(j->steps[i].state), "%s", state ? state : "");
    pms_note_clean(msg ? msg : "", msg ? strlen(msg) : 0, j->steps[i].msg, 120);
    return 1;
}

/* A step the job runs itself (no console of its own), when the job carries an item. */
static void dlj_step(const char *k, const char *state, const char *msg) {
    pthread_mutex_lock(&g_dlj_lock);
    if (g_dlj.item[0]) p4_job_step_in(&g_dlj, k, "", state, msg);
    pthread_mutex_unlock(&g_dlj_lock);
    pl_gen_bump();
}

static void dlj_say(const char *state, const char *msg) {
    pthread_mutex_lock(&g_dlj_lock);
    if (state) snprintf(g_dlj.state, sizeof(g_dlj.state), "%s", state);
    if (msg)   snprintf(g_dlj.msg, sizeof(g_dlj.msg), "%s", msg);
    pthread_mutex_unlock(&g_dlj_lock);
}

/* The three hooks github_lane.h reports through. Each console implements them over whatever it
   tracks a transfer with; that is why the shared code does not carry a job struct. */
static void pms_dl_progress(long long done, long long total) {
    pthread_mutex_lock(&g_dlj_lock);
    g_dlj.done = done;
    if (total >= 0) g_dlj.total = total;
    pthread_mutex_unlock(&g_dlj_lock);
}

/* The same two numbers, for the UNPACKING half of a job. Files rather than bytes: the compressed
   total is known before a byte is written and the uncompressed one is not, so counting entries is
   the honest fraction and the bar reaches the end exactly once. */
static void dlj_progress_files(long long done, long long total) {
    pthread_mutex_lock(&g_dlj_lock);
    g_dlj.done = done;
    g_dlj.total = total;
    pthread_mutex_unlock(&g_dlj_lock);
}

static int pms_dl_cancelled(void) {
    pthread_mutex_lock(&g_dlj_lock);
    int c = g_dlj.cancel;
    pthread_mutex_unlock(&g_dlj_lock);
    return c;
}

static long long pms_dl_expected(void) {
    pthread_mutex_lock(&g_dlj_lock);
    long long t = g_dlj.total;
    pthread_mutex_unlock(&g_dlj_lock);
    return t;
}

/* The two questions the shared same-stem cleanup asks this console. */
static void pms_file_stem(const char *name, char *out, size_t outsz) {
    p4_stem(name, out, outsz);
}

static int pms_name_is_bundled(const char *name) {
    for (int i = 0; i < PS4_PAYLOAD_BUNDLE_COUNT; i++)
        if (!strcmp(PS4_PAYLOAD_BUNDLE[i].filename, name)) return 1;
    return 0;
}

/* THE PC THIS CONSOLE ASKS ABOUT A RELEASE BEFORE IT ASKS GITHUB (3.99.5, CONTRACT E7): the first
   one in the order /api/companion gives every window - the newest build, then the lowest address
   (pc_better) - among those that announced themselves in the last 45 s and are another machine
   (pc_table_fresh). "http://<ip>:<port>" and 1, or "" and 0. The shared upstream worker
   (github_lane.h) asks it with a 3 s limit and takes the answer only whole; a PC that does not
   answer sits out a minute alone (pms_companion_failed, below) and the next one in line is asked
   meanwhile. WORTH MORE HERE THAN ON THE PS5: this console's TLS lives on one kept stack per
   process, and a release the PC already read is one GitHub request it never has to make. THE
   SWITCHES SIT HERE, ABOVE THE INCLUDE, beside the two helpers they announce: one defined after it
   reaches the lane too late, and the worker goes back to one shared minute for every PC without a
   word. tools/test_ps4_send_guards.py compiles the lane's up_ask_pc after this block, as the build
   does, to hold that order. */
#define PMS_HAVE_COMPANION_FIRST 1
#define PMS_HAVE_COMPANION_FAILED 1
#define PMS_COMPANION_PLATFORM "PS4"
#define PC_DIAL_STALE_MS (45 * 1000LL)
#define PC_FAIL_BACKOFF_MS (60 * 1000LL)
static int pms_companion_first(char *url, size_t usz) {
    pcpeer_t pcs[PC_MAX];
    if (url && usz) url[0] = 0;
    pc_table_fresh(pcs, PC_DIAL_STALE_MS);
    long long now = now_ms();
    int best = -1;
    for (int i = 0; i < PC_MAX; i++) {
        if (!pcs[i].ip[0] || pcs[i].port <= 0) continue;
        if (pcs[i].up_fail_ms && now - pcs[i].up_fail_ms < PC_FAIL_BACKOFF_MS) continue;
        if (best < 0 || pc_better(&pcs[best], &pcs[i])) best = i;
    }
    if (best < 0 || !url || !usz) return 0;
    return (size_t)snprintf(url, usz, "http://%s:%d", pcs[best].ip, pcs[best].port) < usz;
}

/* THE PC THAT DID NOT ANSWER SITS OUT A MINUTE, ALONE (E7). The shared worker kept one "not for a
   minute" for every PC, so the best-ranked one failing sent every project on this console to
   GitHub for 60 s - spending the anonymous calls this console and its PCs share - even with a
   second PC that would have answered, and then asked the failing one first again. `url` is what
   pms_companion_first handed out ("http://<ip>:<port>"); that PC, and only that one, is skipped
   for PC_FAIL_BACKOFF_MS. github_lane.h's up_ask_pc calls this where PMS_HAVE_COMPANION_FAILED is
   defined. A url that names no registered PC marks nothing. The PS5's twin is in its server.c. */
static void pms_companion_failed(const char *url) {
    char ip[24];
    const char *h = (url && !strncmp(url, "http://", 7)) ? url + 7 : NULL;
    const char *colon = h ? strrchr(h, ':') : NULL;
    if (!h || !colon || colon == h || (size_t)(colon - h) >= sizeof(ip)) return;
    memcpy(ip, h, (size_t)(colon - h));
    ip[colon - h] = 0;
    int port = atoi(colon + 1);
    if (port <= 0) return;
    pthread_mutex_lock(&g_pcs_lock);
    for (int i = 0; i < PC_MAX; i++)
        if (g_pcs[i].port == port && !strcmp(g_pcs[i].ip, ip)) { g_pcs[i].up_fail_ms = now_ms(); break; }
    pthread_mutex_unlock(&g_pcs_lock);
}

/* ONE TLS STACK FOR THE LIFE OF THIS PROCESS. This console's ninth sceSslInit/sceHttpInit stack
   in a process is refused - sceHttpsLoadCert answers 0x8095f006 from then on, measured, predicted
   and confirmed - and the shared lane used to build one per call. The reasoning, the measurement
   and the two helpers are in the generated header (and in server.c, which it is copied from). */
#define PMS_TLS_KEEP 1
/* A DOWNLOAD IS HELD TO THE SIZE ITS SOURCE'S OWN CATALOGUE LISTS (4.0.0, CONTRACT E7.5), as on the PS5.
   pkg-zone publishes no checksum, and what it serves here - PS4-Xplorer, which exists for this console
   alone, and Itemzflow's PS4 build - goes on to the installer: without the switch nothing but the
   transfer's own Content-Length would vouch for it. pms_dl_exact is generated with the lane. */
#define PMS_HAVE_DL_EXACT 1
#include "github_lane.h"

/* Hand a payload to GoldHEN's loader on this console.

   THE POST IS THE PROBE. There is deliberately no connect-first check: opening :9090 and closing
   it again stops the loader listening, which is the standing rule everywhere else in this project
   that touches that port.

   FROM A FILE ALREADY OPEN (4.0.0): `in`, at offset 0, is sent and closed - the very file
   p4_send_checked looked at, so a delivery that replaces the name meanwhile (every writer on this
   console puts a new file in place by rename) never gets unchecked bytes to the loader. `path` only
   names it.

   AND IT SAYS WHICH BYTES WENT (4.0.0). `sent_sha` (65 bytes, may be NULL) gets
   the sha256 of exactly the bytes the loader took, hashed chunk by chunk as they are written - no
   second read of the file, not even of our own 51 MB ELF - and only when the whole file went (0); it
   is left as it was otherwise. A ran record names THESE bytes: a sha taken of the name before the file
   was opened can name a copy a delivery has replaced since, and the updates drawer then names a
   version that is not the one running. This is why the hand-over sits below github_lane.h: the
   sha256 is the lane's.

   NOTHING IS SENT BY NAME ANY MORE (4.0.0). Every caller hands over a file
   it opened and checked itself: p4_send_checked (Run, the place) and c6_thread (the self-swap). The
   by-name form the self-swap used, gh_send_payload, is gone with that. */
static int gh_send_payload_fd(int in, const char *path, char *why, size_t wsz, char *sent_sha) {
    (void)path;
    /* STREAMED FROM DISK IN CHUNKS (3.99.5, CONTRACT C6/G5.2), never slurped: our own ELF is 13-51 MB
       and reading it whole into this console's tight heap failed under load, which reported the
       payload as "not on this console". */
    struct stat st;
    if (in < 0 || fstat(in, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0) {
        if (in >= 0) close(in);
        snprintf(why, wsz, "that payload is not on this console");
        return -1;
    }
    /* THE BUFFER AND THE FIRST BYTES COME BEFORE THE PORT IS OPENED. A connect that is closed with
       nothing sent is the bare probe that stops the loader listening, so a heap that refuses or a
       file that cannot be read is answered here, with :9090 never touched. The buffer is the heap's,
       never a stack one (G5.2): this is reached from handle_get's Run. */
    size_t bufsz = 0;
    char *buf = p4_heap_buf(&bufsz);
    if (!buf) {
        close(in);
        snprintf(why, wsz, "the console is short of memory right now - try again");
        return -1;
    }
    ssize_t r;
    do { r = read(in, buf, bufsz); } while (r < 0 && errno == EINTR);
    if (r <= 0) {
        free(buf);
        close(in);
        snprintf(why, wsz, "that payload could not be read on this console - send it again");
        return -1;
    }
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (s < 0) { free(buf); close(in); snprintf(why, wsz, "no socket"); return -1; }
    struct timeval tv; tv.tv_sec = 20; tv.tv_usec = 0;
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    setsockopt(s, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET;
    a.sin_port = htons(9090);
    a.sin_addr.s_addr = inet_addr("127.0.0.1");
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) != 0) {
        close(s); free(buf); close(in);
        snprintf(why, wsz, "the payload loader is not listening");
        return -1;
    }
    long long sent = 0;
    int ok = 1, cut = 0;
    pms_sha256_t hc;
    pms_sha256_init(&hc);
    for (;;) {
        if (write_all(s, buf, (size_t)r) != 0) { ok = 0; break; }   /* the loader stopped taking it */
        pms_sha256_update(&hc, buf, (size_t)r);                     /* what it took, as it took it */
        sent += (long long)r;
        do { r = read(in, buf, bufsz); } while (r < 0 && errno == EINTR);
        if (r == 0) break;
        if (r < 0) { ok = 0; cut = 1; break; }
    }
    if (ok && sent != (long long)st.st_size) { ok = 0; cut = 1; }   /* it changed while it was read */
    /* A FILE THAT STOPPED PART-WAY IS NOT HANDED OVER AS IF IT WERE WHOLE. A clean close tells the
       loader "that is all of it", and it would start a cut ELF inside GoldHEN's own process. A reset
       (SO_LINGER 0) tells it the transfer failed. This happens only when the file cannot be read to
       its end, which slurp never had to handle. */
    if (cut) {
        struct linger lg;
        lg.l_onoff = 1;
        lg.l_linger = 0;
        setsockopt(s, SOL_SOCKET, SO_LINGER, &lg, sizeof(lg));
    }
    free(buf);
    close(s);
    close(in);
    if (cut) {
        snprintf(why, wsz, "that payload could not be read whole on this console - send it again");
        return -1;
    }
    if (!ok) { snprintf(why, wsz, "the payload loader did not take all of it"); return -1; }
    snprintf(why, wsz, "sent it to the payload loader");
    if (sent_sha) {
        char hex[72];
        pms_sha256_final(&hc, hex, sizeof(hex));
        memcpy(sent_sha, hex, 65);
    }
    return 0;
}

/* ---- A TAKEN NOTE CAN CARRY THE FILE'S CHECKSUM (3.99.4) ----------------------------------------
 * A note used to be the release tag alone, and some projects publish under a tag that MOVES - Vita3K
 * re-uploads "alpha" - so "same tag" could not tell the build already here from a newer one put out
 * under the old name. The note is now "<tag>\n<sha256 of the file>" whenever this console checked
 * the file against the release's own sha256, and stays one line when it did not (an unchecked
 * digest would be a claim, not a fact).
 *
 * READERS NEED NO CHANGE for the tag: dl_taken_version stops at the first control character, so it
 * returns the first line of either shape. p4_note_digest below is the one reader of the second line.
 *
 * dl_take_note writes whatever text it is handed, which is why the two lines are composed here. */
/* ONE NOTE FORMAT FOR BOTH CONSOLES (3.99.5, CONTRACT B1): shared/pms_note.h writes it. With no
   writer and no time this is exactly the 3.99.4 shape - the tag, and the sha on a second line only
   when it is 64 hex - so the install lane's TAKEN notes read as they always did. */
static void p4_note_text(char *out, size_t outsz, const char *tag, const char *sha) {
    out[0] = 0;
    if (!tag || !tag[0]) return;               /* no tag, no note - dl_take_note says the same */
    if (pms_note_format(out, outsz, tag, sha, NULL, 0, NULL, NULL) < 0) snprintf(out, outsz, "%s", tag);
}

/* The checksum line of a note, or "" when the note is one line (or is not there). */
static void p4_note_digest(const char *dir, const char *name, char *out, size_t outsz) {
    char p[800], raw[260];
    out[0] = 0;
    dl_note_path(dir, name, p, sizeof(p));
    if (!p[0] || outsz < 65) return;
    int f = open(p, O_RDONLY);
    if (f < 0) return;
    ssize_t r = read(f, raw, sizeof(raw) - 1);
    close(f);
    if (r <= 0) return;
    raw[r] = 0;
    char *nl = strchr(raw, '\n');
    if (!nl) return;
    const char *d = nl + 1;
    for (int i = 0; i < 64; i++)
        if (!((d[i] >= '0' && d[i] <= '9') || (d[i] >= 'a' && d[i] <= 'f'))) return;
    if (d[64] && d[64] != '\n' && d[64] != '\r') return;
    memcpy(out, d, 64);
    out[64] = 0;
}

/* ============================ PAYLOAD BOOKKEEPING (3.99.5, CONTRACT A2-A5, B4, C6, G5) ========
 *
 * The PS4 used to report only a DOWNLOADED tag and nothing about what runs or what the console
 * really holds. From 3.99.5 /api/payloads answers api:2: every file is named by its sha256, the
 * console keeps a journal of which release a sha is, and a ran record of what it last started, so
 * a power cycle never brings an old version back and every window reads the same truth.
 *
 * THE PS5's DESIGN, PORTED. The pure byte logic (the note, the journal line, the ran record, the
 * boot keep rule, the restart decisions) is shared/pms_note.h and shared/pms_keep.h, one copy for
 * both consoles. What is here is the PS4's file I/O around it, held to G5: one staging lock,
 * instance-unique .part names, no hashing on a request thread except a payload-sized file right
 * after a write, persisted files recovered from a whole .part after a power cut, every buffer that
 * holds file bytes on the heap (this build is -O0, where a stack array sits in the frame of every
 * caller), and every thread ending at a hand-over (GoldHEN keeps every reload in one process).
 *
 * tools/test_ps4_send_guards.py lifts this whole block, from the line above to the end of
 * p4_dlj_thread, and runs it on a PC against a temporary folder standing in for the console's /.
 * ============================================================================================ */

/* THE WRITER GENERATION. Every writer of a payload file, a note, the journal or a ran record bumps
   this; /api/payloads rebuilds its memoised lists and /api/health recomputes payloads_sig at once
   when it moved. */
static volatile long long g_pl_gen;
static void pl_gen_bump(void) { __sync_add_and_fetch(&g_pl_gen, 1); }

/* THE STAGING LOCK (G5.4). Held around every copy of a payload into GoldHEN's folder or into
   PB_DIR and its hash, never while waiting on a process or the network. Every connection here runs
   on its own thread and the download on another, so two of them could interleave bytes in one
   file. */
static pthread_mutex_t g_stage_lock   = PTHREAD_MUTEX_INITIALIZER;
/* THE PERSIST LOCK (G5.5). .shacache, the journal, the ran records and selfswap are written
   through an instance-unique .part, then unlink, then rename, under this. It takes no other lock. */
static pthread_mutex_t g_persist_lock = PTHREAD_MUTEX_INITIALIZER;
/* THE SHA CACHE LOCK (G5.6). No file I/O while it is held. g_stage_lock may be taken before it,
   never the reverse. */
static pthread_mutex_t g_fp_lock      = PTHREAD_MUTEX_INITIALIZER;

/* THIS INSTANCE, IN MS. GoldHEN keeps every reload in one host process, so a pid is not unique to a
   load; the instance's start time is. Taken the first time a .part name is built. */
static long long g_inst_ms;
static long long pms_inst_ms(void) {
    if (!g_inst_ms) g_inst_ms = now_ms() + (long long)time(NULL) * 1000LL;
    return g_inst_ms;
}
static unsigned g_part_seq;
/* <dest>.part-<inst>-<seq>, unique to this instance and this call (G5.4/G5.5). 0, or -1 when the
   name does not fit - a .part cut short would be some other file's name. */
static int pms_part_name(const char *dest, char *out, size_t osz) {
    unsigned s = __sync_add_and_fetch(&g_part_seq, 1);
    int n = snprintf(out, osz, "%s.part-%lld-%u", dest, pms_inst_ms(), s);
    if (n < 0 || (size_t)n >= osz) { if (osz) out[0] = 0; return -1; }
    return 0;
}
/* A .part this app left behind: "<name>.part-<digits>-<digits>", nothing else - every other file in
   those folders is somebody's. */
static int p4_is_our_part(const char *nm) {
    const char *p = nm ? strstr(nm, ".part-") : NULL;
    if (!p) return 0;
    p += 6;
    int d1 = 0, d2 = 0;
    while (*p >= '0' && *p <= '9') { p++; d1++; }
    if (!d1 || *p != '-') return 0;
    p++;
    while (*p >= '0' && *p <= '9') { p++; d2++; }
    return d2 && *p == 0;
}

/* THE CONSOLE'S UPTIME IN SECONDS, for the ran record's `up` and /api/payloads `up`. */
static long long pms_uptime_s(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) return 0;
    return (long long)ts.tv_sec;
}

static const char *p4_base(const char *p) {
    const char *b = p ? strrchr(p, '/') : NULL;
    return b ? b + 1 : (p ? p : "");
}

/* 1 when the file starts with \x7fELF. */
static int p4_file_is_elf(const char *path) {
    unsigned char mg[4] = {0, 0, 0, 0};
    int f = open(path, O_RDONLY);
    if (f < 0) return 0;
    ssize_t r = read(f, mg, 4);
    close(f);
    return r == 4 && mg[0] == 0x7F && mg[1] == 'E' && mg[2] == 'L' && mg[3] == 'F';
}

/* THE ELF GATE (4.0.0, CONTRACT B4) over a file: PMS_ELF_PAYLOAD (64-bit x86-64, ET_EXEC or ET_DYN),
   PMS_ELF_PRX (an SCE module - a plugin, never a payload), PMS_ELF_WRONG_ARCH (any other ELF) or
   PMS_ELF_NONE (not an ELF at all: a raw .bin, or not a payload). -1 when the file cannot be read.
   `size` (may be NULL) gets its length. 64 bytes on the stack, the first ones of the file. The fd
   form reads an open file from offset 0 and leaves it at offset 0 (p4_vet_fd). */
static int p4_fd_elf_kind(int f, long long *size) {
    unsigned char head[64];
    struct stat st;
    if (size) *size = 0;
    if (f < 0 || fstat(f, &st) != 0 || !S_ISREG(st.st_mode) || lseek(f, 0, SEEK_SET) != 0) return -1;
    ssize_t r = read(f, head, sizeof(head));
    if (r < 0 || lseek(f, 0, SEEK_SET) != 0) return -1;
    if (size) *size = (long long)st.st_size;
    return pms_elf_kind(head, (size_t)r);
}
static int p4_file_elf_kind(const char *path, long long *size) {
    if (size) *size = 0;
    int f = open(path, O_RDONLY);
    if (f < 0) return -1;
    int k = p4_fd_elf_kind(f, size);
    close(f);
    return k;
}

/* THE sha256 OF AN OPEN FILE'S BYTES, from offset 0, the offset put back - the bytes the same fd then
   hands over (p4_send_checked). `hex` gets 64 hex characters. 0 when it was read to its end. The
   buffer is the heap's (G5.2). */
static int p4_fd_sha(int f, char *hex) {
    size_t bsz = 0;
    char h[72];
    hex[0] = 0;
    if (lseek(f, 0, SEEK_SET) != 0) return -1;
    char *buf = p4_heap_buf(&bsz);
    if (!buf) return -1;
    pms_sha256_t c;
    pms_sha256_init(&c);
    int bad = 0;
    for (;;) {
        ssize_t r = read(f, buf, bsz);
        if (r < 0) { bad = 1; break; }
        if (r == 0) break;
        pms_sha256_update(&c, buf, (size_t)r);
    }
    free(buf);
    pms_sha256_final(&c, h, sizeof(h));
    if (bad || lseek(f, 0, SEEK_SET) != 0) return -1;
    memcpy(hex, h, 65);
    return 0;
}

/* A RAW PS4 PAYLOAD IS SMALL (4.0.0, CONTRACT E5): the loader takes a .bin that is no ELF, and a .bin
   that size is a payload, not a disc image somebody named .bin - the rule payloads_place has kept
   since 3.99.4, now one number for every lane. */
#define P4_RAW_BIN_MAX (8LL << 20)

/* A bare .bin file name this console may hold as a payload: not a dot file, not one of our .part
   files, nothing that could be a path. */
static int p4_bin_name(const char *n) {
    size_t nl = n ? strlen(n) : 0;
    return nl > 4 && n[0] != '.' && !strchr(n, '/') && !strchr(n, 0x5C) && !strstr(n, "..") &&
           !strcasecmp(n + nl - 4, ".bin") && !p4_is_our_part(n);
}

/* COPY ONE FILE THROUGH AN INSTANCE-UNIQUE .part, HASHING IT ON THE WAY (G5.4). With `want_sha`
   the .part's own bytes are compared before the rename and a mismatch unlinks it, leaving the old
   copy in place - so a corrupt image is never published under a good name. `need_elf` refuses a
   source that is not an ELF before a byte is written (B4.7). `got` (65 bytes, may be NULL) gets
   the sha of what was written. 0 on success. The caller holds g_stage_lock. */
static int p4_copy_checked(const char *src, const char *dst, const char *want_sha, int need_elf,
                           char *got) {
    char part[800];
    if (got) got[0] = 0;
    if (need_elf && !p4_file_is_elf(src)) return -1;
    if (pms_part_name(dst, part, sizeof(part)) != 0) return -1;
    int in = open(src, O_RDONLY);
    if (in < 0) return -1;
    int of = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (of < 0) { close(in); return -1; }
    size_t bsz = 0;
    char *buf = p4_heap_buf(&bsz);
    int bad = !buf;
    pms_sha256_t c;
    pms_sha256_init(&c);
    while (!bad) {
        ssize_t r = read(in, buf, bsz);
        if (r < 0) { bad = 1; break; }
        if (r == 0) break;
        pms_sha256_update(&c, buf, (size_t)r);
        if (write_all(of, buf, (size_t)r) != 0) bad = 1;
    }
    free(buf);
    close(in);
    close(of);
    char hex[72];
    pms_sha256_final(&c, hex, sizeof(hex));
    if (!bad && want_sha && want_sha[0] && !pms_sha_eq(hex, want_sha)) {
        ilog("stage: %s did not come out as the bytes asked for - the old copy was left", dst);
        bad = 1;
    }
    if (bad) { unlink(part); return -1; }
    /* rename onto an existing file does not replace on this console - unlink, then rename */
    if (rename(part, dst) != 0) {
        unlink(dst);
        if (rename(part, dst) != 0) { unlink(part); return -1; }
    }
    if (got) memcpy(got, hex, 65);
    return 0;
}

/* The bundled bytes of one row into a file through an instance-unique .part. 0 on success. */
static int p4_write_mem(const char *dst, const unsigned char *data, size_t len) {
    char part[800];
    if (pms_part_name(dst, part, sizeof(part)) != 0) return -1;
    int fd = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (fd < 0) return -1;
    int ok = (!len || write_all(fd, (const char *)data, len) == 0);
    close(fd);
    if (ok && rename(part, dst) != 0) {
        unlink(dst);
        ok = rename(part, dst) == 0;
    }
    if (!ok) unlink(part);
    return ok ? 0 : -1;
}

/* ---- the sha256 cache (A4) ------------------------------------------------------------------ */

#define FP_MAX          320                       /* the payload folders, PB_DIR, headroom */
#define FP_QMAX         64
#define FP_PATH         512
#define FP_CHUNK        (64 * 1024)
#define FP_HASH_NOW_MAX (64LL << 20)              /* what a decider hashes inline: a payload's cap */
#define SHACACHE_PATH   SHOP_DATA_DIR "/.shacache"
/* The nanoseconds of a file's mtime. tools/test_ps4_send_guards.py defines its own for a PC whose
   struct stat has no st_mtim. */
#ifndef P4_ST_MNS
#define P4_ST_MNS(st) ((long long)(st).st_mtim.tv_nsec)
#endif

typedef struct {
    char      path[FP_PATH];
    long long size, mtime, ino, mns, used;
    int       weak;        /* read back from .shacache: no inode or nanoseconds known */
    int       failed;      /* could not be hashed as it is now: not queued again until it changes */
    char      sha[65];
    char      ver[48];     /* our own ELF only: the APP_VERSION it carries (A3 step 0) */
    int       scanned;     /* ...and whether `ver` is the answer ("" then means it carries none) */
} fp_ent_t;
static fp_ent_t g_fp[FP_MAX];
static int      g_fp_n;
static long long g_fp_tick;
static char     g_fpq[FP_QMAX][FP_PATH];
static int      g_fpq_n, g_fp_working, g_fp_dirty, g_fp_idle_once, g_fp_running;

static int fp_is_ours(const char *path) {
    char st[128];
    p4_stem(p4_base(path), st, sizeof(st));
    return !strcmp(st, "pkg-mutant-shop");
}

/* Caller holds g_fp_lock. */
static fp_ent_t *fp_find_locked(const char *path) {
    for (int i = 0; i < g_fp_n; i++)
        if (!strcmp(g_fp[i].path, path)) return &g_fp[i];
    return NULL;
}
static fp_ent_t *fp_slot_locked(const char *path) {
    fp_ent_t *e = fp_find_locked(path);
    if (e) return e;
    if (g_fp_n < FP_MAX) e = &g_fp[g_fp_n++];
    else {
        e = &g_fp[0];
        for (int i = 1; i < FP_MAX; i++) if (g_fp[i].used < e->used) e = &g_fp[i];
    }
    memset(e, 0, sizeof(*e));
    snprintf(e->path, sizeof(e->path), "%s", path);
    return e;
}
static int fp_same(const fp_ent_t *e, const struct stat *st) {
    return e->size == (long long)st->st_size && e->mtime == (long long)st->st_mtime &&
           (e->weak || (e->ino == (long long)st->st_ino && e->mns == P4_ST_MNS(*st)));
}
static void fp_stamp(fp_ent_t *e, const struct stat *st) {
    e->size = (long long)st->st_size;
    e->mtime = (long long)st->st_mtime;
    e->ino = (long long)st->st_ino;
    e->mns = P4_ST_MNS(*st);
    e->weak = 0;
}

static void *fp_worker(void *arg);
/* Hand a path to the worker; starts it when it is not running. Caller holds g_fp_lock; returns 1
   when the caller must start the thread (after letting go of the lock). */
static int fp_queue_locked(const char *path) {
    int have = 0;
    for (int i = 0; i < g_fpq_n && !have; i++) if (!strcmp(g_fpq[i], path)) have = 1;
    if (!have) {
        if (g_fpq_n >= FP_QMAX) return 0;
        snprintf(g_fpq[g_fpq_n++], FP_PATH, "%s", path);
    }
    /* a worker that could not start, or ended, is started again even for a path already queued */
    if (g_fp_running) return 0;
    g_fp_running = 1;
    return 1;
}
/* ONE DETACHED THREAD WITH A STACK OF ITS OWN (G5.3: default worker stacks here are tiny), AND NO
   PRIORITY SET (CONTRACT A4 as amended for the PS4, 2026-10-25). Which way this kernel's priority
   numbers run has never been measured, and a guess the wrong way round would put the hashing above
   every connection thread of the shared process this payload runs in. So the worker keeps the
   priority it is born with and gives way for 1 ms after every 64 KB chunk (fp_hash_scan's
   give_way) - the part that is known to be harmless. */
static void fp_start_worker(void) {
    pthread_t t;
    pthread_attr_t a;
    pthread_attr_init(&a);
    pthread_attr_setstacksize(&a, 256 * 1024);
    int rc = pthread_create(&t, &a, fp_worker, NULL);
    pthread_attr_destroy(&a);
    if (rc == 0) { pthread_detach(t); return; }
    pthread_mutex_lock(&g_fp_lock);
    g_fp_running = 0;
    pthread_mutex_unlock(&g_fp_lock);
}

/* The cached sha when it still describes the file; `queue` hands a miss to the worker. */
static int fp_lookup(const char *path, char *out, int queue) {
    struct stat st;
    out[0] = 0;
    if (!path || strlen(path) >= FP_PATH || stat(path, &st) != 0 || !S_ISREG(st.st_mode)) return 0;
    int start = 0;
    pthread_mutex_lock(&g_fp_lock);
    fp_ent_t *e = fp_find_locked(path);
    int hit = e && e->sha[0] && fp_same(e, &st);
    if (hit) {
        memcpy(out, e->sha, 65);
        e->used = ++g_fp_tick;
        /* OUR OWN ELF IS NAMED BY THE VERSION INSIDE IT, which .shacache does not keep: a sha read
           back from it is scanned once more, by the worker. */
        if (queue && !e->scanned && fp_is_ours(path)) start = fp_queue_locked(path);
    } else if (queue && !(e && e->failed && fp_same(e, &st))) {
        start = fp_queue_locked(path);
    }
    pthread_mutex_unlock(&g_fp_lock);
    if (start) fp_start_worker();
    return hit;
}

/* FOR READERS (/api/payloads): never hashes. "" and the path is queued when the cache misses, so a
   request never pays for our own 13-51 MB ELF. */
static void fp_sha(const char *path, char out[65]) { (void)fp_lookup(path, out, 1); }

/* FOR DECIDERS (apply's sha check, the load guard, the A5 inference, the boot keep rule): a miss is
   hashed NOW, so a check made right after the PC's fs_write - always a miss - never answers
   sha_mismatch or slot-unknown by mistake. A file over a payload's cap goes to the worker instead.
   0 and `out` filled on success, -1 otherwise. */
static int fp_sha_now(const char *path, char out[65]) {
    struct stat st, st2;
    if (fp_lookup(path, out, 0)) return 0;
    if (!path || strlen(path) >= FP_PATH || stat(path, &st) != 0 || !S_ISREG(st.st_mode)) return -1;
    if ((long long)st.st_size > FP_HASH_NOW_MAX) { (void)fp_lookup(path, out, 1); out[0] = 0; return -1; }
    char hex[72];
    if (sha256_file(path, hex, sizeof(hex)) != 0) { out[0] = 0; return -1; }
    memcpy(out, hex, 65);
    if (stat(path, &st2) != 0 || st2.st_size != st.st_size || st2.st_mtime != st.st_mtime ||
        st2.st_ino != st.st_ino || P4_ST_MNS(st2) != P4_ST_MNS(st))
        return 0;                                   /* the bytes read, not worth remembering */
    pthread_mutex_lock(&g_fp_lock);
    fp_ent_t *e = fp_slot_locked(path);
    if (strcmp(e->sha, hex)) { e->scanned = 0; e->ver[0] = 0; }
    fp_stamp(e, &st);
    e->failed = 0;
    memcpy(e->sha, hex, 65);
    e->used = ++g_fp_tick;
    g_fp_dirty = 1;
    pthread_mutex_unlock(&g_fp_lock);
    pl_gen_bump();
    return 0;
}

/* EVERY WRITER RECORDS WHAT IT HAS JUST WRITTEN (a stage, a boot rewrite or adoption, a download
   whose digest it verified, an apply whose sha it checked), so the next read names those bytes
   without hashing them. Bumps g_pl_gen. */
static void fp_put(const char *path, const char *sha) {
    struct stat st;
    char low[65];
    if (!path || strlen(path) >= FP_PATH || !sha || !pms_hex64_ok(sha)) return;
    if (stat(path, &st) != 0 || !S_ISREG(st.st_mode)) return;
    pms_hex64_copy(sha, 64, low);
    int start = 0;
    pthread_mutex_lock(&g_fp_lock);
    fp_ent_t *e = fp_slot_locked(path);
    if (strcmp(e->sha, low)) { e->scanned = 0; e->ver[0] = 0; }
    fp_stamp(e, &st);
    e->failed = 0;
    memcpy(e->sha, low, 65);
    e->used = ++g_fp_tick;
    g_fp_dirty = 1;
    if (!e->scanned && fp_is_ours(path)) start = fp_queue_locked(path);
    pthread_mutex_unlock(&g_fp_lock);
    if (start) fp_start_worker();
    pl_gen_bump();
}

/* A3 step 0 - the version our own ELF carries, by its sha. 1 once it was scanned. */
static int fp_embedded_of(const char *sha, char *out, size_t osz) {
    int got = 0;
    out[0] = 0;
    if (!pms_hex64_ok(sha)) return 0;
    pthread_mutex_lock(&g_fp_lock);
    for (int i = 0; i < g_fp_n; i++)
        if (g_fp[i].scanned && pms_sha_eq(g_fp[i].sha, sha)) {
            snprintf(out, osz, "%s", g_fp[i].ver);
            got = 1;
            break;
        }
    pthread_mutex_unlock(&g_fp_lock);
    return got;
}

/* How many files are still being hashed (A1 fp_pending). */
static int fp_pending(void) {
    pthread_mutex_lock(&g_fp_lock);
    int n = g_fpq_n + g_fp_working;
    pthread_mutex_unlock(&g_fp_lock);
    return n;
}
/* HAS THE WORKER BEEN IDLE ONCE SINCE THIS INSTANCE STARTED (A1 usig)? Also true the first time
   nothing at all is waiting: a console whose every file came back from .shacache never starts the
   worker, and its usig must not stay "" for ever. */
static int fp_idle_once(void) {
    pthread_mutex_lock(&g_fp_lock);
    if (!g_fpq_n && !g_fp_working) g_fp_idle_once = 1;
    int v = g_fp_idle_once;
    pthread_mutex_unlock(&g_fp_lock);
    return v;
}

/* HASH ONE FILE IN 64 KB CHUNKS FROM A HEAP BUFFER, never a whole-file read - and, for our own ELF,
   find the version string in the same pass: payloads.OURS_VER_RE, var APP_VERSION="<digits and
   dots>", the first one that matches. `win` holds FP_CHUNK + 128 bytes. `give_way` sleeps 1 ms
   between chunks: the worker's thread priority is NOT changed, because what a "lowest" priority
   number means on this kernel's scheduler is unmeasured, and this runs inside a shared system
   daemon - giving way between chunks is the part that is known to be harmless. 0 on success.
   FROM AN OPEN FILE (4.0.0): fp_hash_scan_fd reads `fd` from where it stands
   to its end and leaves it open, so the self-swap (c6_thread) names, vets and sends one open file;
   fp_hash_scan opens the path for it (the worker). */
#define FP_NEEDLE "var APP_VERSION=\""
static int fp_hash_scan_fd(int fd, char *win, int scan, int give_way, char hex[72],
                           char *ver, size_t vsz, int *found) {
    const size_t NL = sizeof(FP_NEEDLE) - 1;
    pms_sha256_t c;
    pms_sha256_init(&c);
    size_t keep = 0;
    *found = 0;
    ver[0] = 0;
    for (;;) {
        ssize_t r = read(fd, win + keep, FP_CHUNK);
        if (r < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        if (r > 0) pms_sha256_update(&c, win + keep, (size_t)r);
        int eof = (r == 0);
        if (scan && !*found) {
            size_t wl = keep + (size_t)r, i = 0, stop = wl;
            while (!*found && i + NL <= wl) {
                if (memcmp(win + i, FP_NEEDLE, NL)) { i++; continue; }
                size_t j = i + NL, k;
                if (j >= wl) { if (!eof) stop = i; break; }
                if (win[j] < '0' || win[j] > '9') { i++; continue; }
                for (k = j; k < wl && k - j < vsz - 1 &&
                            ((win[k] >= '0' && win[k] <= '9') || win[k] == '.'); k++) {}
                if (k >= wl && !eof) { stop = i; break; }
                if (k < wl && win[k] == '"') {
                    memcpy(ver, win + j, k - j);
                    ver[k - j] = 0;
                    *found = 1;
                    break;
                }
                i++;
            }
            if (!*found && !eof) {
                size_t from = stop < wl ? stop : (wl > NL - 1 ? wl - (NL - 1) : 0);
                if (wl - from > 128) from = wl - 128;    /* never more than the window keeps */
                keep = wl - from;
                memmove(win, win + from, keep);
            }
        }
        if (eof) break;
        if (!scan || *found) keep = 0;
        if (give_way) usleep(1000);
    }
    pms_sha256_final(&c, hex, 72);
    return 0;
}
static int fp_hash_scan(const char *path, char *win, int scan, int give_way, char hex[72],
                        char *ver, size_t vsz, int *found) {
    int fd = open(path, O_RDONLY);
    if (fd < 0) return -1;
    int rc = fp_hash_scan_fd(fd, win, scan, give_way, hex, ver, vsz, found);
    close(fd);
    return rc;
}

/* .shacache, rewritten whole through an instance-unique .part (G5.5). Copied out under g_fp_lock
   and written under g_persist_lock, never both at once. */
static void fp_persist(void) {
    typedef struct { char path[FP_PATH]; long long size, mtime; char sha[65]; } snap_t;
    snap_t *s = (snap_t *)malloc(sizeof(snap_t) * FP_MAX);
    if (!s) return;
    int n = 0;
    pthread_mutex_lock(&g_fp_lock);
    for (int i = 0; i < g_fp_n && n < FP_MAX; i++) {
        if (!g_fp[i].sha[0] || strchr(g_fp[i].path, '\n') || strchr(g_fp[i].path, '\r')) continue;
        snprintf(s[n].path, FP_PATH, "%s", g_fp[i].path);
        s[n].size = g_fp[i].size;
        s[n].mtime = g_fp[i].mtime;
        memcpy(s[n].sha, g_fp[i].sha, 65);
        n++;
    }
    g_fp_dirty = 0;
    pthread_mutex_unlock(&g_fp_lock);
    p4b_t t;
    memset(&t, 0, sizeof(t));
    for (int i = 0; i < n; i++) p4b_putf(&t, "%s %lld %lld %s\n", s[i].sha, s[i].size, s[i].mtime, s[i].path);
    free(s);
    if (t.bad) { p4b_free(&t); return; }
    char part[700];
    pthread_mutex_lock(&g_persist_lock);
    if (pms_part_name(SHACACHE_PATH, part, sizeof(part)) == 0) {
        int f = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
        int ok = f >= 0 && (t.n == 0 || write_all(f, t.b, t.n) == 0);
        if (f >= 0) close(f);
        if (ok) { unlink(SHACACHE_PATH); ok = rename(part, SHACACHE_PATH) == 0; }
        if (!ok) unlink(part);
    }
    pthread_mutex_unlock(&g_persist_lock);
    p4b_free(&t);
}

/* .shacache back into memory at start: "<sha64> <size> <mtime> <path>" a line. Weak entries: the
   file carries no inode or nanoseconds, so size and whole-second mtime decide. */
static void fp_cache_load(void) {
    long len = 0;
    char *doc = slurp(SHACACHE_PATH, &len);
    if (!doc) return;
    int n = 0;
    pthread_mutex_lock(&g_fp_lock);
    char *p = doc;
    while (*p) {
        char *nl = strchr(p, '\n');
        if (!nl) break;                               /* a torn last line is not a record */
        *nl = 0;
        char sha[72] = {0};
        long long sz = -1, mt = -1;
        int off = 0;
        if (sscanf(p, "%71s %lld %lld %n", sha, &sz, &mt, &off) == 3 && off > 0 && pms_hex64_ok(sha) &&
            sz >= 0 && p[off] == '/' && strlen(p + off) < FP_PATH && !fp_find_locked(p + off)) {
            fp_ent_t *e = fp_slot_locked(p + off);
            pms_hex64_copy(sha, 64, e->sha);
            e->size = sz;
            e->mtime = mt;
            e->weak = 1;
            e->used = ++g_fp_tick;
            n++;
        }
        p = nl + 1;
    }
    pthread_mutex_unlock(&g_fp_lock);
    free(doc);
    if (n) ilog("shacache: %d file(s) known by their bytes from the last start", n);
}

/* THE WORKER (A4). Runs while there is something to hash and ends when there is not; the next miss
   starts it again. It ends at a hand-over too (g_quit), and then writes nothing: GoldHEN keeps every
   reload in one process, and an old instance rewriting .shacache beside the new one is what the
   instance-unique .part names alone would not prevent. */
static void *fp_worker(void *arg) {
    (void)arg;
    char *win = (char *)malloc(FP_CHUNK + 128);
    for (;;) {
        char path[FP_PATH];
        pthread_mutex_lock(&g_fp_lock);
        if (!win || g_quit || g_fpq_n == 0) {
            int dirty = g_fp_dirty && !g_quit && win;
            if (g_fpq_n == 0) g_fp_idle_once = 1;
            g_fp_running = 0;
            pthread_mutex_unlock(&g_fp_lock);
            if (dirty) fp_persist();
            free(win);
            return NULL;
        }
        snprintf(path, sizeof(path), "%s", g_fpq[0]);
        if (g_fpq_n > 1) memmove(g_fpq[0], g_fpq[1], (size_t)(g_fpq_n - 1) * FP_PATH);
        g_fpq_n--;
        g_fp_working = 1;
        pthread_mutex_unlock(&g_fp_lock);

        struct stat st, st2;
        char hex[72], ver[48];
        int found = 0, ok = 0, ours = fp_is_ours(path);
        if (stat(path, &st) == 0 && S_ISREG(st.st_mode) &&
            fp_hash_scan(path, win, ours, 1, hex, ver, sizeof(ver), &found) == 0 &&
            stat(path, &st2) == 0 && st2.st_size == st.st_size && st2.st_mtime == st.st_mtime &&
            st2.st_ino == st.st_ino && P4_ST_MNS(st2) == P4_ST_MNS(st))
            ok = 1;
        int first_fail = 0;
        pthread_mutex_lock(&g_fp_lock);
        g_fp_working = 0;
        if (!ok && stat(path, &st) == 0 && S_ISREG(st.st_mode)) {
            /* A PATH THAT FAILS TO HASH IS DROPPED AND SAID ONCE (A4) - tried again only once the
               file changes, never re-queued by every poll. */
            fp_ent_t *e = fp_slot_locked(path);
            first_fail = !(e->failed && fp_same(e, &st));
            fp_stamp(e, &st);
            e->sha[0] = 0;
            e->failed = 1;
        }
        if (ok) {
            fp_ent_t *e = fp_slot_locked(path);
            fp_stamp(e, &st);
            e->failed = 0;
            memcpy(e->sha, hex, 65);
            e->used = ++g_fp_tick;
            if (ours) {
                snprintf(e->ver, sizeof(e->ver), "%s", found ? ver : "");
                e->scanned = 1;
            }
            g_fp_dirty = 1;
        }
        pthread_mutex_unlock(&g_fp_lock);
        if (ok) pl_gen_bump();
        else if (first_fail) ilog("shacache: %s could not be hashed - left unnamed", path);
    }
}

/* ---- the journal (B3): /data/pkg-mutant-shop/payloads/.known -------------------------------- */

#define JOURNAL_PATH PB_DIR "/.known"
#define JOURNAL_KEEP 400
#define JOURNAL_TRIM 300

typedef struct { char sha[65]; char stem[64]; char tag[PMS_NOTE_TAG_MAX + 1]; long long at; } jrec_t;
static jrec_t  *g_jr;
static int      g_jr_n, g_jr_cap, g_jr_loaded;
static long long g_jr_size, g_jr_mtime, g_jr_mns;
/* THIS INSTANCE'S OWN WRITES, COUNTED: a line rewritten to the same length in the same second (a tag
   of the same width) is invisible to size and whole-second mtime on a drive that keeps no finer
   time, and the memo would go on naming the bytes by the line that was replaced. */
static volatile long long g_jr_writes, g_jr_seen = -1;
static pthread_mutex_t g_jr_lock = PTHREAD_MUTEX_INITIALIZER;

/* Parse the journal once, kept in memory by the file's size and mtime (A3/G5.5): a lookup never
   reads the file. A missing journal is an empty one - recovering a .part is the start's job
   (p4_persist_recover), never a reader's, which could otherwise race a writer's own rename. Each
   line is handed to pms_journal_parse WITH its LF: a line a power cut tore off is not a record. */
static void journal_load_locked(void) {
    struct stat st;
    if (stat(JOURNAL_PATH, &st) != 0) {
        g_jr_n = 0;
        g_jr_loaded = 1;
        g_jr_size = g_jr_mtime = g_jr_mns = -1;
        return;
    }
    long long writes = g_jr_writes;
    if (g_jr_loaded && g_jr_size == (long long)st.st_size && g_jr_mtime == (long long)st.st_mtime &&
        g_jr_mns == P4_ST_MNS(st) && g_jr_seen == writes)
        return;
    long len = 0;
    char *data = slurp(JOURNAL_PATH, &len);
    g_jr_n = 0;
    g_jr_loaded = 1;
    g_jr_seen = writes;
    g_jr_size = (long long)st.st_size;
    g_jr_mtime = (long long)st.st_mtime;
    g_jr_mns = P4_ST_MNS(st);
    if (!data) return;
    char *p = data;
    while (*p) {
        char *nl = strchr(p, '\n');
        size_t linelen = nl ? (size_t)(nl - p + 1) : strlen(p);
        pms_journal_line j;
        if (pms_journal_parse(p, linelen, &j)) {
            if (g_jr_n >= g_jr_cap) {
                int nc = g_jr_cap ? g_jr_cap * 2 : 64;
                jrec_t *nb = (jrec_t *)realloc(g_jr, sizeof(jrec_t) * (size_t)nc);
                if (!nb) break;
                g_jr = nb;
                g_jr_cap = nc;
            }
            jrec_t *r = &g_jr[g_jr_n++];
            snprintf(r->sha, sizeof(r->sha), "%s", j.sha);
            snprintf(r->stem, sizeof(r->stem), "%s", j.stem);
            snprintf(r->tag, sizeof(r->tag), "%s", j.tag);
            r->at = j.at;
        }
        if (!nl) break;
        p = nl + 1;
    }
    free(data);
}

/* The newest journal tag for a sha (A3 step 1): 1 and `out` when there is one with a tag. The
   newest line wins: the later line of two with the same time. */
static int journal_name(const char *sha, char *out, size_t osz) {
    out[0] = 0;
    if (!pms_hex64_ok(sha)) return 0;
    int got = 0;
    pthread_mutex_lock(&g_jr_lock);
    journal_load_locked();
    long long best_at = -1;
    for (int i = 0; i < g_jr_n; i++)
        if (pms_sha_eq(g_jr[i].sha, sha) && g_jr[i].at >= best_at && g_jr[i].tag[0]) {
            best_at = g_jr[i].at;
            snprintf(out, osz, "%s", g_jr[i].tag);
            got = 1;
        }
    pthread_mutex_unlock(&g_jr_lock);
    return got;
}

/* APPEND ONE RECORD (B3). Past JOURNAL_KEEP lines the file is rewritten with the newest
   JOURNAL_TRIM through an instance-unique .part, then unlink, then rename. 0, or -1 when nothing was
   written (logged after the lock is let go, G5.6). */
static int journal_add(const char *sha, const char *stem, const char *by, long long at,
                       const char *tag) {
    char line[PMS_JOURNAL_MAX + 2];
    if (pms_journal_format(line, sizeof(line), sha, stem, by, at, tag) < 0) {
        ilog("journal: %.12s for %s not recorded - the line would not be valid", sha ? sha : "",
             stem ? stem : "");
        return -1;
    }
    int rc = -1, torn = 0, unread = 0;
    pthread_mutex_lock(&g_persist_lock);
    mkdir(SHOP_DATA_DIR, 0777);
    mkdir(PB_DIR, 0777);
    long len = 0;
    char *data = slurp(JOURNAL_PATH, &len);
    /* A JOURNAL THAT IS THERE BUT COULD NOT BE READ gets nothing added: its last line may be one a
       power cut tore off, and a line run on from it would be a record nobody wrote. */
    struct stat jst;
    if (!data && stat(JOURNAL_PATH, &jst) == 0 && jst.st_size > 0) unread = 1;
    /* A LINE A POWER CUT TORE OFF IS CUT OFF, NOT FINISHED (the PS5's rule, pl_journal_add). An LF
       written after "<sha> ftpsrv pc 200 v1.2", cut from "v1.23", would make it a whole record: the
       newest for its sha, ahead of the note and PAYLOAD_KNOWN (A3 step 1). So only the file's whole
       lines are kept (`keep` bytes), and a file that ends in a torn one is rewritten through a .part
       without it. */
    long keep = (data && len > 0) ? len : 0;
    if (keep > 0 && data[keep - 1] != '\n') {
        torn = 1;
        while (keep > 0 && data[keep - 1] != '\n') keep--;
    }
    int lines = 0;
    for (long i = 0; i < keep; i++) if (data[i] == '\n') lines++;
    if (unread) {
        rc = -1;
    } else if (torn || lines + 1 > JOURNAL_KEEP) {
        /* past JOURNAL_KEEP, the newest JOURNAL_TRIM - 1 whole lines; then this one */
        long start = 0;
        if (lines + 1 > JOURNAL_KEEP) {
            int seen = 0;
            for (long i = keep - 2; i >= 0; i--)
                if (data[i] == '\n' && ++seen >= JOURNAL_TRIM - 1) { start = i + 1; break; }
        }
        char part[700];
        if (pms_part_name(JOURNAL_PATH, part, sizeof(part)) == 0) {
            int f = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
            int ok = f >= 0 &&
                     (keep - start <= 0 || write_all(f, data + start, (size_t)(keep - start)) == 0) &&
                     write_all(f, line, strlen(line)) == 0;
            if (f >= 0) close(f);
            if (ok) { unlink(JOURNAL_PATH); ok = rename(part, JOURNAL_PATH) == 0; }
            if (!ok) unlink(part);
            rc = ok ? 0 : -1;
        }
    } else {
        int f = open(JOURNAL_PATH, O_WRONLY | O_CREAT | O_APPEND, 0777);
        if (f >= 0) {
            rc = write_all(f, line, strlen(line)) == 0 ? 0 : -1;
            close(f);
        }
    }
    __sync_add_and_fetch(&g_jr_writes, 1);
    pthread_mutex_unlock(&g_persist_lock);
    free(data);
    if (unread) ilog("journal: it could not be read, so %.12s for %s was not recorded", sha, stem);
    else if (rc != 0) ilog("journal: could not write %.12s for %s", sha, stem);
    else if (torn) ilog("journal: a line a power cut left unfinished was dropped");
    pl_gen_bump();
    return rc;
}

/* ---- naming a copy by its bytes (A3) ------------------------------------------------------- */

/* The bundle's sha for a stem, from the generated table ("" when this build carries none). */
static const char *bundle_sha_of_stem(const char *stem) {
    for (int i = 0; i < PAYLOAD_VERSIONS_COUNT; i++) {
        char bs[128];
        p4_stem(PAYLOAD_VERSIONS[i].file, bs, sizeof(bs));
        if (!strcmp(bs, stem)) return PAYLOAD_VERSIONS[i].sha256 ? PAYLOAD_VERSIONS[i].sha256 : "";
    }
    return "";
}

/* THE BUILD'S OWN NAME FOR A SHA (4.0.4, the PS5's pl_table_version_of): PAYLOAD_KNOWN's version for these bytes, else
   that of the PAYLOAD_VERSIONS row that embeds them - what this build proved those very bytes to be when it was made.
   1 when the tables name the sha (`out` gets the name). */
static int p4_table_version_of(const char *sha, char *out, size_t osz) {
    if (out && osz) out[0] = 0;
    if (!out || !osz || !pms_hex64_ok(sha)) return 0;
    for (int i = 0; i < PAYLOAD_KNOWN_COUNT; i++)
        if (PAYLOAD_KNOWN[i].version && PAYLOAD_KNOWN[i].version[0] && pms_sha_eq(PAYLOAD_KNOWN[i].sha256, sha)) {
            snprintf(out, osz, "%s", PAYLOAD_KNOWN[i].version);
            return 1;
        }
    for (int i = 0; i < PAYLOAD_VERSIONS_COUNT; i++)
        if (PAYLOAD_VERSIONS[i].version && PAYLOAD_VERSIONS[i].version[0] &&
            pms_sha_eq(PAYLOAD_VERSIONS[i].sha256, sha)) {
            snprintf(out, osz, "%s", PAYLOAD_VERSIONS[i].version);
            return 1;
        }
    return 0;
}

/* A CLAIM THE BUILD'S OWN TABLE CONTRADICTS (4.0.4, the PS5's pl_claim_contradicted, C1): a journal line's or a note's
   tag for these bytes that the tables above name as ANOTHER release by rule V is not believed - the table's name stands
   (`tv`). 1 when the claim gives way. Only where the two compare and differ (4.0.4: rule V's 1 or -1):
   "cannot tell" - a table name with no number in it, "latest" - contradicts nothing, as on the PS5. ...But a claim with
   no number gives way to a table name with one (4.0.4): "latest" or "nightly" over bytes the tables call
   v2.4.4 or nightly-2026-12-04 is the table's name, as on the PS5 (pl_names_a_number there). */
static int p4_names_a_number(const char *v) {
    return ver_cmp(v, "0") != -2;       /* -2 only where `v` has no digit rule V reads (a build hash's are not) */
}
static int p4_claim_contradicted(const char *sha, const char *claim, char *tv, size_t tsz) {
    if (!p4_table_version_of(sha, tv, tsz) || !claim || !claim[0]) return 0;
    int c = ver_cmp(claim, tv);
    return c == 1 || c == -1 || (!p4_names_a_number(claim) && p4_names_a_number(tv));
}

/* THE NAME A PRESS RECORDS (4.0.4, C1's writing side, the PS5's pl_tag_for_bytes): the tag it came with, unless this
   build's own tables name the bytes as another release - then theirs, said in the log. */
static void p4_tag_for_bytes(const char *sha, const char *tag, char *out, size_t osz, const char *who) {
    char tv[PMS_NOTE_TAG_MAX + 1];
    snprintf(out, osz, "%s", tag ? tag : "");
    if (p4_claim_contradicted(sha, out, tv, sizeof(tv))) {
        ilog("%s: %.12s came named %s - this build knows those bytes as %s, and records them so", who, sha, out, tv);
        snprintf(out, osz, "%s", tv);
    }
}

/* The journal and PAYLOAD_KNOWN alone (B4's known_v) - (4.0.4, C1) a journal line this build's own tables contradict
   giving way to the tables' name for those bytes. */
static void known_version_of(const char *sha, char *out, size_t osz) {
    out[0] = 0;
    if (journal_name(sha, out, osz)) {
        char tv[PMS_NOTE_TAG_MAX + 1];
        if (!p4_claim_contradicted(sha, out, tv, sizeof(tv))) return;
        snprintf(out, osz, "%s", tv);
        return;
    }
    for (int i = 0; i < PAYLOAD_KNOWN_COUNT; i++)
        if (pms_sha_eq(PAYLOAD_KNOWN[i].sha256, sha)) {
            snprintf(out, osz, "%s", PAYLOAD_KNOWN[i].version);
            return;
        }
}

/* pb_version_of (A3): a copy's version by its bytes, the first that answers - 0 our own ELF's
   embedded string; 1 the journal; 2 PB_DIR's note for the stem when its sha line is these bytes;
   3 PAYLOAD_KNOWN; 4 the bundle's own row; 5 a legacy one-line note, for PB_DIR's own file
   (`pb_file`) and any other copy of the same bytes, and only over bytes that are not the bundle's.
   `vf` names the step, "" for none. The same function names have[], gh[] and ran[], so two copies
   with one sha read one version. */
static void pb_version_of(const char *stem, const char *sha, int pb_file, char *out, size_t osz,
                          const char **vf) {
    out[0] = 0;
    *vf = "";
    if (!stem || !stem[0] || !pms_hex64_ok(sha)) return;
    if (!strcmp(stem, "pkg-mutant-shop")) {
        if (fp_embedded_of(sha, out, osz)) *vf = "embedded";
        return;
    }
    /* (4.0.4, C1) the journal and the note are believed only where this build's own tables do not name these bytes as
       another release - otherwise PAYLOAD_KNOWN and the bundle's row below give the tables' name */
    char tv[PMS_NOTE_TAG_MAX + 1];
    if (journal_name(sha, out, osz)) {
        if (!p4_claim_contradicted(sha, out, tv, sizeof(tv))) { *vf = "journal"; return; }
        out[0] = 0;
    }
    pms_note n;
    char nm[160];
    snprintf(nm, sizeof(nm), "%s.elf", stem);
    int has_note = dl_taken_note(PB_DIR, nm, &n);
    if (has_note && n.tag[0] && pms_sha_eq(n.sha, sha) && !p4_claim_contradicted(sha, n.tag, tv, sizeof(tv))) {
        snprintf(out, osz, "%s", n.tag);
        *vf = "note";
        return;
    }
    for (int i = 0; i < PAYLOAD_KNOWN_COUNT; i++)
        if (pms_sha_eq(PAYLOAD_KNOWN[i].sha256, sha)) {
            snprintf(out, osz, "%s", PAYLOAD_KNOWN[i].version);
            *vf = "known";
            return;
        }
    const char *bsha = bundle_sha_of_stem(stem);
    for (int i = 0; i < PAYLOAD_VERSIONS_COUNT; i++) {
        char bs[128];
        p4_stem(PAYLOAD_VERSIONS[i].file, bs, sizeof(bs));
        if (strcmp(bs, stem) || !pms_sha_eq(PAYLOAD_VERSIONS[i].sha256, sha)) continue;
        if (PAYLOAD_VERSIONS[i].version && PAYLOAD_VERSIONS[i].version[0]) {
            snprintf(out, osz, "%s", PAYLOAD_VERSIONS[i].version);
            *vf = "bundle";
            return;
        }
    }
    /* THE LEGACY NOTE SPEAKS FOR PB_DIR'S BYTES WHEREVER THEY ARE. Kept to PB_DIR's own entry, a
       GoldHEN copy of the same bytes read no version beside it - and GoldHEN's copy is the one a PS4
       tile reads first (A7.3). PB_DIR's sha comes from the cache, as a reader takes it: never a hash. */
    int pb_bytes = pb_file;
    if (!pb_bytes && has_note && !pms_note_is_v2(&n) && n.tag[0]) {
        char pf[700], ps[65];
        snprintf(pf, sizeof(pf), "%s/%s", PB_DIR, nm);
        fp_sha(pf, ps);
        pb_bytes = ps[0] && pms_sha_eq(ps, sha);
    }
    if (pb_bytes && has_note && !pms_note_is_v2(&n) && n.tag[0] && !pms_sha_eq(bsha, sha)) {
        snprintf(out, osz, "%s", n.tag);
        *vf = "note1";
    }
}

/* ---- which PROJECT a copy is, for a stem two projects share (4.0.0, CONTRACT D2) -------------
 * Two catalogue projects can publish one file name (on the PS5, kstuff-lite and Kstuff-NG are both
 * kstuff.elf). Ranking a version of one against a version of the other means nothing, and a copy of
 * one written over the other swaps the project the console starts. So for a FAMILY stem - one with
 * rows in the generated PAYLOAD_PROJECTS table - a copy is named by its project before anything is
 * written over it: (1) its sha's PAYLOAD_KNOWN `from`, else (2) the ONE marker of that stem's
 * projects found in its bytes. "" is unproven: no row names the sha and its bytes carry no marker,
 * or more than one. A stem with no row is no family, and none of this applies to it.
 * No PS4 stem is a family in 4.0.0; tools/test_ps4_send_guards.py drives all of it with a two-project
 * family of its own. The table is generated (tools/sync_payload_bins.py), so a header from before it
 * (no PAYLOAD_PROJECTS_COUNT, a PAYLOAD_KNOWN without `from`) compiles with no family at all. */
#define P4_FROM_MAX       160                     /* owner/repo, as curated.json spells it */
#define P4_MARK_SCAN_MAX  (16LL << 20)            /* a copy past this is unproven by its bytes */
#define P4_ERR_OTHER_PROJECT (-2)                 /* the copy there is another project's */
#define P4_ERR_UNPROVEN      (-3)                 /* the copy there cannot be named */

/* 1 when the generated table names projects for `stem` (a family stem). */
static int p4_family_stem(const char *stem) {
#ifdef PAYLOAD_PROJECTS_COUNT
    if (!stem || !stem[0]) return 0;
    for (int i = 0; i < PAYLOAD_PROJECTS_COUNT; i++)
        if (PAYLOAD_PROJECTS[i].stem && PAYLOAD_PROJECTS[i].stem[0] && !strcmp(PAYLOAD_PROJECTS[i].stem, stem))
            return 1;
#else
    (void)stem;
#endif
    return 0;
}

/* The project PAYLOAD_KNOWN records for a sha ("" when it records none). */
static void p4_known_from(const char *sha, char *out, size_t osz) {
    out[0] = 0;
#ifdef PAYLOAD_PROJECTS_COUNT
    if (!pms_hex64_ok(sha)) return;
    for (int i = 0; i < PAYLOAD_KNOWN_COUNT; i++)
        if (pms_sha_eq(PAYLOAD_KNOWN[i].sha256, sha) && PAYLOAD_KNOWN[i].from && PAYLOAD_KNOWN[i].from[0]) {
            snprintf(out, osz, "%s", PAYLOAD_KNOWN[i].from);
            return;
        }
#else
    (void)sha; (void)osz;
#endif
}

#ifdef PAYLOAD_PROJECTS_COUNT
/* 1 when `hay` holds `needle`. Only the marker scan asks, and it reads markers only from a header
   that has them, so against one from before D2 this is not compiled at all (no unused function). */
static int p4_mem_has(const unsigned char *hay, size_t hn, const char *needle, size_t nn) {
    if (!nn || nn > hn) return 0;
    for (size_t i = 0; i + nn <= hn; i++)
        if (hay[i] == (unsigned char)needle[0] && !memcmp(hay + i, needle, nn)) return 1;
    return 0;
}
#endif

/* THE MARKERS IN ONE PASS. Which of `stem`'s project markers the bytes carry - a file read in 64 KB
   heap chunks that overlap by the longest marker, so one split across two reads is still found, or
   `mem` - and, for a file, the sha of the very bytes searched (`sha_out`, "" for `mem`): a project is
   only ever remembered for the bytes it was read from. `from` gets the row's project when exactly
   one marker is there. 0 when the bytes were searched; -1 when they could not be, or are past
   P4_MARK_SCAN_MAX (then unproven). */
#define P4_FAM_ROWS 8
static int p4_scan_markers(const char *stem, const char *path, const unsigned char *mem, size_t mlen,
                           char *sha_out, char *from, size_t fsz) {
    from[0] = 0;
    if (sha_out) sha_out[0] = 0;
#ifdef PAYLOAD_PROJECTS_COUNT
    int rows[P4_FAM_ROWS], hit[P4_FAM_ROWS], nr = 0;
    size_t maxl = 0;
    for (int i = 0; i < PAYLOAD_PROJECTS_COUNT && nr < P4_FAM_ROWS; i++) {
        const char *m = PAYLOAD_PROJECTS[i].marker;
        size_t ml = m ? strlen(m) : 0;
        /* an empty marker is found in every file; one longer than the overlap could be missed */
        if (!PAYLOAD_PROJECTS[i].stem || strcmp(PAYLOAD_PROJECTS[i].stem, stem ? stem : "") || !ml || ml > 255)
            continue;
        hit[nr] = 0;
        rows[nr++] = i;
        if (ml > maxl) maxl = ml;
    }
    if (!nr) return -1;
    if (mem) {
        if ((long long)mlen > P4_MARK_SCAN_MAX) return -1;
        for (int k = 0; k < nr; k++)
            hit[k] = p4_mem_has(mem, mlen, PAYLOAD_PROJECTS[rows[k]].marker, strlen(PAYLOAD_PROJECTS[rows[k]].marker));
    } else {
        int fd = path ? open(path, O_RDONLY) : -1;
        if (fd < 0) return -1;
        unsigned char *win = (unsigned char *)malloc(FP_CHUNK + 256);
        if (!win) { close(fd); return -1; }
        size_t keep = 0, ov = maxl - 1;
        long long total = 0;
        int bad = 0;
        pms_sha256_t c;
        pms_sha256_init(&c);
        for (;;) {
            ssize_t r = read(fd, win + keep, FP_CHUNK);
            if (r < 0) {
                if (errno == EINTR) continue;
                bad = 1;
                break;
            }
            if (r == 0) break;
            total += (long long)r;
            if (total > P4_MARK_SCAN_MAX) { bad = 1; break; }
            pms_sha256_update(&c, win + keep, (size_t)r);
            size_t wl = keep + (size_t)r;
            for (int k = 0; k < nr; k++)
                if (!hit[k])
                    hit[k] = p4_mem_has(win, wl, PAYLOAD_PROJECTS[rows[k]].marker,
                                        strlen(PAYLOAD_PROJECTS[rows[k]].marker));
            /* the last bytes go round again: a marker cut by this read ends in the next one */
            keep = wl < ov ? wl : ov;
            memmove(win, win + wl - keep, keep);
        }
        close(fd);
        free(win);
        if (bad) return -1;
        char hex[72];
        pms_sha256_final(&c, hex, sizeof(hex));
        if (sha_out) memcpy(sha_out, hex, 65);
    }
    int hits = 0, which = -1;
    for (int k = 0; k < nr; k++) if (hit[k]) { hits++; which = rows[k]; }
    if (hits == 1 && PAYLOAD_PROJECTS[which].from) snprintf(from, fsz, "%s", PAYLOAD_PROJECTS[which].from);
    return 0;
#else
    (void)stem; (void)path; (void)mem; (void)mlen; (void)fsz;
    return -1;
#endif
}

/* WHAT THE MARKERS SAID, BY SHA (D2: never one pass per request). Sixteen (stem, sha) answers, the
   least used one replaced; "" (unproven) is an answer too. A sha names the bytes, so an answer never
   goes stale. No file I/O while g_proj_lock is held, and no other lock is taken under it. */
#define P4_PROJ_CACHE 16
typedef struct { char sha[65]; char stem[64]; char from[P4_FROM_MAX]; long long used; } p4_proj_t;
static p4_proj_t       g_proj[P4_PROJ_CACHE];
static int             g_proj_n;
static long long       g_proj_tick;
static pthread_mutex_t g_proj_lock = PTHREAD_MUTEX_INITIALIZER;

static int p4_proj_cached(const char *stem, const char *sha, char *out, size_t osz) {
    int got = 0;
    pthread_mutex_lock(&g_proj_lock);
    for (int i = 0; i < g_proj_n; i++)
        if (pms_sha_eq(g_proj[i].sha, sha) && !strcmp(g_proj[i].stem, stem)) {
            snprintf(out, osz, "%s", g_proj[i].from);
            g_proj[i].used = ++g_proj_tick;
            got = 1;
            break;
        }
    pthread_mutex_unlock(&g_proj_lock);
    return got;
}
static void p4_proj_store(const char *stem, const char *sha, const char *from) {
    if (!pms_hex64_ok(sha) || !stem || strlen(stem) >= sizeof(g_proj[0].stem)) return;
    pthread_mutex_lock(&g_proj_lock);
    p4_proj_t *e = NULL;
    for (int i = 0; i < g_proj_n && !e; i++)
        if (pms_sha_eq(g_proj[i].sha, sha) && !strcmp(g_proj[i].stem, stem)) e = &g_proj[i];
    if (!e && g_proj_n < P4_PROJ_CACHE) e = &g_proj[g_proj_n++];
    if (!e) {
        e = &g_proj[0];
        for (int i = 1; i < P4_PROJ_CACHE; i++) if (g_proj[i].used < e->used) e = &g_proj[i];
    }
    pms_hex64_copy(sha, 64, e->sha);
    snprintf(e->stem, sizeof(e->stem), "%s", stem);
    snprintf(e->from, sizeof(e->from), "%s", from ? from : "");
    e->used = ++g_proj_tick;
    pthread_mutex_unlock(&g_proj_lock);
}

/* p4_project_of (D2): the project of the copy at `path` - whose bytes are `sha` when the caller
   knows it - for `stem`. A stem that is no family is named by PAYLOAD_KNOWN alone (no file is
   read). A family copy: the known `from`, else the remembered answer for those bytes, else one pass
   over the file (p4_scan_markers) - and when that pass finds bytes other than `sha`, the file moved
   under the caller and the answer is "" (unproven). "" = unproven. */
static void p4_project_of(const char *path, const char *stem, const char *sha, char *out, size_t osz) {
    out[0] = 0;
    int named = pms_hex64_ok(sha);
    if (named) p4_known_from(sha, out, osz);
    if (out[0] || !p4_family_stem(stem)) return;
    if (named && p4_proj_cached(stem, sha, out, osz)) return;
    char got[72] = {0}, from[P4_FROM_MAX];
    if (p4_scan_markers(stem, path, NULL, 0, got, from, sizeof(from)) != 0) return;
    if (got[0]) p4_proj_store(stem, got, from);
    if (named && !pms_sha_eq(got, sha)) return;
    snprintf(out, osz, "%s", from);
}

/* The same for bytes in memory - the copy this build carries - whose sha the caller computed. */
static void p4_project_of_mem(const char *stem, const char *sha, const unsigned char *data, size_t len,
                              char *out, size_t osz) {
    out[0] = 0;
    p4_known_from(sha, out, osz);
    if (out[0] || !p4_family_stem(stem)) return;
    if (pms_hex64_ok(sha) && p4_proj_cached(stem, sha, out, osz)) return;
    char from[P4_FROM_MAX];
    if (p4_scan_markers(stem, NULL, data, len, NULL, from, sizeof(from)) != 0) return;
    p4_proj_store(stem, sha, from);
    snprintf(out, osz, "%s", from);
}

/* THE `from` A ROW REPORTS (have[], gh[], ran[]): the project of the bytes the row names - "" when
   the row has no sha yet. */
static void p4_row_from(const char *stem, const char *path, const char *sha, char *out, size_t osz) {
    out[0] = 0;
    if (!pms_hex64_ok(sha)) return;
    p4_project_of(path, stem, sha, out, osz);
}

/* MAY `src_from`'s bytes go over the copy at `slot` (D2)? 0 when they may - the stem is no family,
   there is no copy there, the copy there holds these very bytes (`src_sha`), or it is the same
   project; P4_ERR_UNPROVEN when the copy there cannot be named; P4_ERR_OTHER_PROJECT when it is
   another project's, or the bytes going in cannot be shown to be its project (`src_from` "").
   `other` (may be NULL) gets the project the copy there belongs to. Never ranks a version. */
static int p4_identity_check(const char *stem, const char *src_from, const char *src_sha,
                             const char *slot, char *other, size_t osz) {
    if (other && osz) other[0] = 0;
    if (!p4_family_stem(stem) || !slot || !slot[0]) return 0;
    struct stat st;
    if (stat(slot, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0) return 0;
    char ssha[65] = {0}, sfrom[P4_FROM_MAX];
    if (fp_sha_now(slot, ssha) != 0) ssha[0] = 0;
    if (ssha[0] && pms_hex64_ok(src_sha) && pms_sha_eq(ssha, src_sha)) return 0;
    p4_project_of(slot, stem, ssha, sfrom, sizeof(sfrom));
    if (other && osz) snprintf(other, osz, "%s", sfrom);
    if (!sfrom[0]) return P4_ERR_UNPROVEN;
    if (src_from && src_from[0] && !strcasecmp(src_from, sfrom)) return 0;
    return P4_ERR_OTHER_PROJECT;
}

/* The word and the sentence a refusal is reported with - the same on every route and every row. A
   job's step keeps 120 bytes, so the sentence fits one with a stem of thirty. */
static const char *p4_identity_word(int rc) {
    return rc == P4_ERR_OTHER_PROJECT ? "slot-other-project" : rc == P4_ERR_UNPROVEN ? "slot-unproven" : "";
}
static void p4_identity_said(int rc, const char *stem, char *out, size_t osz) {
    if (rc == P4_ERR_OTHER_PROJECT)
        snprintf(out, osz, "The payload menu holds another project's %s, so it was kept. To replace it, "
                           "send this one from its tile.", stem ? stem : "");
    else if (rc == P4_ERR_UNPROVEN)
        snprintf(out, osz, "The payload menu's %s could not be named, so it was kept. Send the one you "
                           "want from its tile.", stem ? stem : "");
    else if (osz) out[0] = 0;
}

/* THE 409 A ROUTE ANSWERS WHEN THE CHOKE POINT KEPT GOLDHEN'S COPY (D2) - apply and the phone's place
   alike: {"ok":false,"error":"slot-other-project","other":"<owner/repo>","detail":"..."} or
   {"ok":false,"error":"slot-unproven","detail":"..."}. `steps` (may be NULL) is apply's step list so
   far; the stage step is added to it as skipped. Run's refusal (O1) answers it too. A heap that says
   no still answers the refusal's OWN word - only the detail is lost - as the PS5's
   pl_send_family_refusal does: another project's copy is never reported as one nobody can name. */
static void p4_send_kept(int fd, int rc, const char *stem, const char *held, const char *steps) {
    char said[200];
    p4_identity_said(rc, stem, said, sizeof(said));
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_putf(&o, "{\"ok\":false,\"error\":\"%s\",", p4_identity_word(rc));
    if (rc == P4_ERR_OTHER_PROJECT) { p4b_kv(&o, "other", held ? held : ""); p4b_put(&o, ","); }
    p4b_kv(&o, "detail", said);
    if (steps) p4b_putf(&o, ",\"steps\":[%s%s{\"k\":\"stage\",\"state\":\"skipped\"}]", steps, steps[0] ? "," : "");
    p4b_put(&o, "}");
    const char *bare = rc == P4_ERR_OTHER_PROJECT ? "{\"ok\":false,\"error\":\"slot-other-project\"}"
                                                  : "{\"ok\":false,\"error\":\"slot-unproven\"}";
    send_status(fd, "409 Conflict", "application/json", o.b && !o.bad ? o.b : bare);
    p4b_free(&o);
}

/* THE PROJECT A DOWNLOAD URL NAMES (D2, "before downloading"): the `from` of `stem`'s project whose
   owner/repo the url's GitHub path carries - github.com/<owner>/<repo>/... or
   api.github.com/repos/<owner>/<repo>/... - in any case. "" when it names none of them (a PC's
   address, another repo): then the bytes decide, after the download. */
static void p4_url_project(const char *url, const char *stem, char *out, size_t osz) {
    out[0] = 0;
#ifdef PAYLOAD_PROJECTS_COUNT
    const char *p = url ? url : "";
    if (!strncasecmp(p, "https://", 8)) p += 8;
    else if (!strncasecmp(p, "http://", 7)) p += 7;
    else return;
    if (!strncasecmp(p, "github.com/", 11)) p += 11;
    else if (!strncasecmp(p, "www.github.com/", 15)) p += 15;
    else if (!strncasecmp(p, "api.github.com/repos/", 21)) p += 21;
    else return;
    const char *sl = strchr(p, '/');
    if (!sl || sl == p) return;
    size_t rl = strcspn(sl + 1, "/?#");
    if (!rl) return;
    size_t n = (size_t)(sl - p) + 1 + rl;
    for (int i = 0; i < PAYLOAD_PROJECTS_COUNT; i++) {
        const char *f = PAYLOAD_PROJECTS[i].from;
        if (!PAYLOAD_PROJECTS[i].stem || strcmp(PAYLOAD_PROJECTS[i].stem, stem ? stem : "") || !f || !f[0])
            continue;
        if (strlen(f) == n && !strncasecmp(f, p, n)) { snprintf(out, osz, "%s", f); return; }
    }
#else
    (void)url; (void)stem; (void)osz;
#endif
}

/* ---- the catalogue's PS4 .bin payloads (4.0.0, CONTRACT E5) ---------------------------------
 * PAYLOAD_BINS, generated into payload_versions.h by tools/sync_payload_bins.py beside PAYLOAD_KNOWN:
 *   static const struct { const char *from; const char *asset; const char *file_as; } PAYLOAD_BINS[];
 *   #define PAYLOAD_BINS_COUNT ...
 * one row per catalogued PS4 payload whose file is a .bin: the owner/repo that publishes it (its
 * `repo`), the needle its releases name the file with (its `asset`, read as the PC's pick_asset reads
 * it) and `file_as`, the one name it lands under ("" when its releases keep one name). Two things
 * read it: the name a .bin lands under (p4_file_as) and whether the console's own download of a raw
 * .bin was a catalogued delivery (p4_bin_catalogued). WITHOUT THE TABLE (a header generated before
 * it) every name lands as it was given and no download of a raw .bin is a catalogued one - so a raw
 * .bin is run only when PAYLOAD_KNOWN names its sha (J order 8: it compiles and is safe without it). */
#ifdef PAYLOAD_BINS_COUNT
/* The owner/repo a release url names - p4_url_project's reading (github.com/<owner>/<repo>/...,
   www.github.com/..., api.github.com/repos/<owner>/<repo>/...) - and only from a url in which a
   server could read no other path: no "/." (a parent or a hidden segment), no "%" (an encoded one),
   no backslash and no "@". `*rp`/`*rn` the span; 1 when it names one. */
static int p4_url_repo(const char *url, const char **rp, size_t *rn) {
    const char *p = url ? url : "";
    if (!strncasecmp(p, "https://", 8)) p += 8;
    else if (!strncasecmp(p, "http://", 7)) p += 7;
    else return 0;
    if (strstr(p, "/.") || strchr(p, '%') || strchr(p, 0x5C) || strchr(p, '@')) return 0;
    if (!strncasecmp(p, "github.com/", 11)) p += 11;
    else if (!strncasecmp(p, "www.github.com/", 15)) p += 15;
    else if (!strncasecmp(p, "api.github.com/repos/", 21)) p += 21;
    else return 0;
    const char *sl = strchr(p, '/');
    if (!sl || sl == p) return 0;
    size_t rl = strcspn(sl + 1, "/?#");
    if (!rl) return 0;
    *rp = p;
    *rn = (size_t)(sl - p) + 1 + rl;
    return 1;
}
#endif

/* The PAYLOAD_BINS row a file name is: the row's file_as itself, or a .bin name that holds the row's
   asset needle, in any case (pick_asset's rule). -1 for none - always, without the table. */
static int p4_bin_row(const char *name) {
#ifdef PAYLOAD_BINS_COUNT
    for (int i = 0; name && i < PAYLOAD_BINS_COUNT; i++) {
        const char *fa = PAYLOAD_BINS[i].file_as, *nd = PAYLOAD_BINS[i].asset;
        if (fa && fa[0] && !strcasecmp(name, fa)) return i;
        if (nd && nd[0] && path_ext_is(name, ".bin") && strcasestr_local(name, nd)) return i;
    }
#else
    (void)name;
#endif
    return -1;
}

/* THE NAME A .bin LANDS UNDER (CONTRACT E5): its catalogue row's file_as - so every release of one
   payload (ps4debug-ng_v1.3.4_release_2026-11-05.bin, then the next) is ONE file in GoldHEN's menu
   and one stem on this console - and any other name as it was given. The phone's place and the
   download job's name and GoldHEN copy (pm=) all land through this. `out` may be `name`. */
static void p4_file_as(const char *name, char *out, size_t osz) {
    int k = p4_bin_row(name);
#ifdef PAYLOAD_BINS_COUNT
    if (k >= 0 && PAYLOAD_BINS[k].file_as && PAYLOAD_BINS[k].file_as[0]) {
        snprintf(out, osz, "%s", PAYLOAD_BINS[k].file_as);
        return;
    }
#endif
    (void)k;
    if (out != name) snprintf(out, osz, "%s", name ? name : "");
}

/* WAS THIS RAW .bin A CATALOGUED DELIVERY? (CONTRACT E5) The download job is a GET
   any page can ask for, and its by=console note is what p4_raw_bin_known takes as "a catalogued
   delivery wrote it" - so the url it was handed is no proof by itself. 1 only when `name` (the file
   it landed as) is a catalogued .bin and `url` names exactly that row's repo; 0 always without the
   table. */
static int p4_bin_catalogued(const char *url, const char *name) {
    int k = p4_bin_row(name);
#ifdef PAYLOAD_BINS_COUNT
    const char *p = NULL, *f = k >= 0 ? PAYLOAD_BINS[k].from : NULL;
    size_t n = 0;
    return f && f[0] && p4_url_repo(url, &p, &n) && strlen(f) == n && !strncasecmp(f, p, n);
#else
    (void)url; (void)k;
    return 0;
#endif
}

/* ---- one primary GoldHEN copy per stem (A1.1) ---------------------------------------------- */

/* A file in GoldHEN's folder this app reports and writes: a .elf, not a dot file, not one of our
   own .part files. A .bin is a phone-placed payload outside the primary rule (A1.1). */
static int gh_listed(const char *name) {
    size_t nl = name ? strlen(name) : 0;
    return nl > 4 && name[0] != '.' && !strcasecmp(name + nl - 4, ".elf") && !p4_is_our_part(name);
}

/* A PAYLOAD FILE IN OUR OWN FOLDER (PB_DIR): an .elf as gh_listed says, or since 4.0.0 a .bin
   (CONTRACT E5) - what /api/payloads/load may start and have[] lists. GoldHEN's folder keeps the
   .elf-only rule (gh[] and the primary copy are the .elf copies'). */
static int p4_pb_listed(const char *name) {
    return gh_listed(name) || p4_bin_name(name);
}

/* OUR OWN PS4 BUILD, BY ITS NAME (C6). p4_stem folds a "-ps5" away, so the PS5's builds of this shop
   (PKG-MUTANT-SHOP.elf, as its releases name it, or PKG-MUTANT-SHOP-PS5.elf) share our stem with
   PKG-MUTANT-SHOP-PS4.elf - and the PS5's ELF does not run here. For our stem only a name that says
   ps4 is a copy of this program: a PS5 build left in GoldHEN's folder is listed, but it is never the
   primary, never written over our copy and never handed to the loader. 1 for a name with a
   [-_]ps4 word in it and no [-_]ps5 word, in any case. */
#define P4_OURS_STEM "pkg-mutant-shop"
#define P4_OURS_GH   "PKG-MUTANT-SHOP-PS4.elf"
static int p4_ours_ps4_name(const char *name) {
    size_t n = name ? strlen(name) : 0;
    int ps4 = 0;
    for (size_t i = 1; i + 3 <= n; i++) {
        if (name[i - 1] != '-' && name[i - 1] != '_') continue;
        if ((name[i] | 0x20) != 'p' || (name[i + 1] | 0x20) != 's') continue;
        char after = i + 3 < n ? name[i + 3] : 0;
        if (after && after != '-' && after != '_' && after != '.') continue;
        if (name[i + 2] == '5') return 0;
        if (name[i + 2] == '4') ps4 = 1;
    }
    return ps4;
}

/* A copy that can be its stem's primary: any copy of any stem, and for ours only our PS4 build. */
static int gh_counts_for(const char *stem, const char *name) {
    return strcmp(stem, P4_OURS_STEM) || p4_ours_ps4_name(name);
}
/* The name a stem's primary takes whenever it is there: the bundle's own file (what pb_mirror
   writes), and for ours the one name GoldHEN's payloads.ini starts at boot. */
static int gh_preferred(const char *name) {
    return pms_name_is_bundled(name) || !strcmp(name, P4_OURS_GH);
}
#define GH_SCAN_MAX 1024                      /* the copies /api/payloads reads to find primaries */

/* gh_primary_name(stem, fallback, out): the /data/payloads .elf whose p4_stem is `stem` (for ours,
   only our PS4 build, gh_counts_for); when several are, the preferred name (gh_preferred: the
   bundle's file, or PKG-MUTANT-SHOP-PS4.elf), else the newest mtime, else the first by name - the
   same answer whichever order the folder lists them in. `fallback` when there is none.
   EVERY PS4 WRITER OF GOLDHEN'S FOLDER ASKS THIS (pb_mirror, the publish behind a download and an
   apply, the phone place), so the payload menu shows one file per payload from 3.99.5 on -
   p4_publish_payload used to write the catalogue's file name beside the bundle's, which is how one
   ftpsrv became ftpsrv.elf AND ftpsrv-ps4.elf. */
static void gh_primary_name(const char *stem, const char *fallback, char *out, size_t osz) {
    snprintf(out, osz, "%s", fallback ? fallback : "");
    if (!stem || !stem[0]) return;
    DIR *d = opendir(GH_PAYLOAD_DIR);
    if (!d) return;
    char best[256] = {0}, bundled[256] = {0};
    long long newest = -1;
    struct dirent *e;
    while ((e = readdir(d))) {
        if (!gh_listed(e->d_name) || strlen(e->d_name) >= sizeof(best)) continue;
        char s[128];
        p4_stem(e->d_name, s, sizeof(s));
        if (strcmp(s, stem) || !gh_counts_for(s, e->d_name)) continue;
        char full[700];
        struct stat st;
        snprintf(full, sizeof(full), "%s/%s", GH_PAYLOAD_DIR, e->d_name);
        if (stat(full, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0) continue;
        if (gh_preferred(e->d_name) && (!bundled[0] || strcmp(e->d_name, bundled) < 0))
            snprintf(bundled, sizeof(bundled), "%s", e->d_name);
        /* the FIRST candidate always counts: a file whose mtime reads as -1 is still a copy */
        if (!best[0] || (long long)st.st_mtime > newest ||
            ((long long)st.st_mtime == newest && strcmp(e->d_name, best) < 0)) {
            newest = (long long)st.st_mtime;
            snprintf(best, sizeof(best), "%s", e->d_name);
        }
    }
    closedir(d);
    if (bundled[0]) snprintf(out, osz, "%s", bundled);
    else if (best[0]) snprintf(out, osz, "%s", best);
}

/* THE NAME A PUBLISH WRITES IN GOLDHEN'S FOLDER: for an .elf the stem's primary copy (above); A .bin
   KEEPS ITS OWN NAME (4.0.0, CONTRACT E5) - the primary-copy rule is the .elf copies' (gh[] lists those
   alone), and a raw .bin under an .elf name would be raw bytes the menu calls an ELF. The name a .bin
   lands under is the one it was given: the catalogue's file_as. */
static void gh_slot_name(const char *stem, const char *pm_name, char *out, size_t osz) {
    if (pm_name && path_ext_is(pm_name, ".bin")) snprintf(out, osz, "%s", pm_name);
    else gh_primary_name(stem, pm_name, out, osz);
}

/* ---- ran records (A5) ----------------------------------------------------------------------- */

#define RAN_DIR SHOP_DATA_DIR "/ran"

/* A stem that can be a ran record's file name: one printable word, no path, no dot first, never
   one of our .part names. 0 and `out` = RAN_DIR/<stem>, or -1. */
static int ran_file(const char *stem, char *out, size_t osz) {
    out[0] = 0;
    if (!stem || !stem[0] || stem[0] == '.' || strchr(stem, '/') || strchr(stem, 0x5C) ||
        strstr(stem, "..") || strstr(stem, ".part-") || !pms_journal_stem_ok(stem, strlen(stem)))
        return -1;
    int n = snprintf(out, osz, "%s/%s", RAN_DIR, stem);
    return (n > 0 && (size_t)n < osz) ? 0 : -1;
}

/* What this app last started for a stem, and in which boot (A5). Through an instance-unique .part
   under the persist lock (G5.5). A `by` A5 does not know is refused by pms_ran_format, said here
   once. 0 when written. */
static int ran_write(const char *stem, const char *sha, const char *path, const char *by) {
    pms_ran r;
    char full[700], part[800], text[PMS_RAN_MAX + 8];
    if (ran_file(stem, full, sizeof(full)) != 0) return -1;
    memset(&r, 0, sizeof(r));
    snprintf(r.sha, sizeof(r.sha), "%s", sha ? sha : "");
    snprintf(r.path, sizeof(r.path), "%s", path ? path : "");
    snprintf(r.by, sizeof(r.by), "%s", by ? by : "");
    r.boot = tls_boot_mark();
    r.up = pms_uptime_s();
    r.at = (long long)time(NULL);
    int n = pms_ran_format(text, sizeof(text), &r);
    if (n < 0) {
        ilog("ran: %s not recorded - the record would not be valid (by %s)", stem, by ? by : "");
        return -1;
    }
    int ok = 0;
    pthread_mutex_lock(&g_persist_lock);
    mkdir(SHOP_DATA_DIR, 0777);
    mkdir(RAN_DIR, 0777);
    if (pms_part_name(full, part, sizeof(part)) == 0) {
        int f = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
        ok = f >= 0 && write_all(f, text, (size_t)n) == 0;
        if (f >= 0) close(f);
        if (ok) { unlink(full); ok = rename(part, full) == 0; }
        if (!ok) unlink(part);
    }
    pthread_mutex_unlock(&g_persist_lock);
    pl_gen_bump();
    if (ok) ilog("ran: %s started from %s (%.12s, by %s)", stem, path, r.sha, r.by);
    return ok ? 0 : -1;
}

/* A stem's ran record, when it is a whole one (pms_ran_parse). */
static int ran_read(const char *stem, pms_ran *r) {
    char full[700];
    memset(r, 0, sizeof(*r));
    if (ran_file(stem, full, sizeof(full)) != 0) return 0;
    long len = 0;
    char *data = slurp(full, &len);
    if (!data) return 0;
    int ok = pms_ran_parse(data, r);
    free(data);
    return ok;
}

/* A ran record from THIS boot (A5 `now`). */
static int ran_now(const char *stem) {
    pms_ran r;
    return ran_read(stem, &r) && pms_ran_now(&r, tls_boot_mark(), pms_uptime_s());
}

/* ---- what runs, by the PS4's A1 live rule -------------------------------------------------- */

/* The bundle row for a stem, or NULL. */
static const p4pb_entry_t *p4_bundle_row(const char *stem) {
    for (int i = 0; stem && i < PS4_PAYLOAD_BUNDLE_COUNT; i++) {
        char s[128];
        p4_stem(PS4_PAYLOAD_BUNDLE[i].filename, s, sizeof(s));
        if (!strcmp(s, stem)) return &PS4_PAYLOAD_BUNDLE[i];
    }
    return NULL;
}

/* IS A BUNDLED PAYLOAD RUNNING (A1)? A port on GoldHEN's list - or no port at all - proves nothing,
   so it counts only with a ran record from this boot (measured: 2121 answers "220 GoldHEN FTP server
   v2.2" whether or not ftpsrv runs); a UDP service by its port being taken; any other by its port
   answering. */
static int p4_bundle_live(const p4pb_entry_t *e) {
    char s[128];
    p4_stem(e->filename, s, sizeof(s));
    if (e->port <= 0 || p4_goldhen_port(e->port)) return ran_now(s);
    if (e->udp) return udp_port_taken(e->port);
    return p4_port_open(e->port);
}

/* 1 running, 0 not, -1 UNKNOWN - a stem this build does not carry, about which this console knows
   no port. The load guard loads an unknown one as it always has (B4). */
static int p4_stem_running(const char *stem) {
    const p4pb_entry_t *e = p4_bundle_row(stem);
    if (!e) return -1;
    return p4_bundle_live(e) ? 1 : 0;
}

/* ---- publishing into GoldHEN's folder (A1.1, A5, B4) ---------------------------------------- */

/* Put a payload this console holds into GoldHEN's own folder, under `pm_name`.
 *
 * WHY THE PS4 DOES THIS AT ALL: PB_DIR is ours and nothing outside this app reads it. GoldHEN's
 * payload menu lists /data/payloads and nothing else, so a payload that only reached PB_DIR was
 * invisible there - the owner took an update on the console, opened GoldHEN's menu, and found the
 * previous build still listed.
 *
 * ALREADY THE SAME BYTES, BY SHA (3.99.5, CONTRACT B4). The size-only early return left the old
 * bytes in place whenever a release kept its length - this project's notes say several do - and
 * "updated" was a no-op. The digest decides: the caller's verified one, else both files hashed
 * (fp_sha_now; a payload is small). Only a PAYLOAD is published (4.0.0, CONTRACT B4/E5): ELF bytes
 * that pass the ELF gate - never a plugin or a program for another machine - under an .elf or a .bin
 * name, or a raw .bin (no ELF at all) under 8 MiB and only under its own .bin name, so raw bytes can
 * never take an .elf name. The copy goes through an instance-unique .part checked against the sha
 * before the rename (G5.4), and the buffer is the heap's (G5.2). The caller holds g_stage_lock.
 * `same` (may be NULL) says whether the copy there already held these bytes. 0 on success. */
static int p4_publish_payload(const char *src, const char *pm_name, const char *want_sha, int *same) {
    if (same) *same = 0;
    if (!src || !src[0] || !pm_name || !pm_name[0]) return -1;
    if (strchr(pm_name, '/') || strchr(pm_name, 0x5C) || strstr(pm_name, "..") || pm_name[0] == '.')
        return -1;
    int bin_name = path_ext_is(pm_name, ".bin");
    if (!path_ext_is(pm_name, ".elf") && !bin_name) return -1;
    struct stat ss;
    if (stat(src, &ss) != 0 || !S_ISREG(ss.st_mode) || ss.st_size <= 0) return -1;
    long long ssz = 0;
    int ek = p4_file_elf_kind(src, &ssz);
    int raw_bin = ek == PMS_ELF_NONE && bin_name && ssz < P4_RAW_BIN_MAX;
    if (ek != PMS_ELF_PAYLOAD && !raw_bin) {
        ilog("stage: %s is not a payload (%s) - GoldHEN's copy was not touched", src,
             ek == PMS_ELF_PRX ? "a plugin" : ek == PMS_ELF_WRONG_ARCH ? "built for another machine"
                                                                         : "not an ELF");
        return -1;
    }
    char dst[700], src_sha[65] = {0}, dst_sha[65] = {0};
    mkdir(GH_PAYLOAD_DIR, 0777);
    if ((size_t)snprintf(dst, sizeof(dst), "%s/%s", GH_PAYLOAD_DIR, pm_name) >= sizeof(dst))
        return -1;
    if (want_sha && pms_hex64_ok(want_sha)) pms_hex64_copy(want_sha, 64, src_sha);
    else if (fp_sha_now(src, src_sha) != 0) src_sha[0] = 0;
    struct stat ds;
    if (src_sha[0] && stat(dst, &ds) == 0 && S_ISREG(ds.st_mode) && fp_sha_now(dst, dst_sha) == 0 &&
        pms_sha_eq(src_sha, dst_sha)) {
        if (same) *same = 1;
        return 0;
    }
    char got[65];
    /* need_elf only for ELF bytes: a raw .bin has no \x7fELF to find, and was vetted above */
    if (p4_copy_checked(src, dst, src_sha[0] ? src_sha : NULL, !raw_bin, got) != 0) return -1;
    fp_put(dst, got);
    ilog("fetch: GoldHEN's copy refreshed at %s", dst);
    return 0;
}

/* `flags` for p4_publish_keep_ran: 0 is the default (the A5 inference by the live rule). */
#define P4_PUB_NO_INFER      1
/* ANOTHER PROJECT'S COPY MAY BE REPLACED (D2) - only a tile's second press sends replace_other=1, and
   only a marked POST's is honoured (R14): /api/payloads/apply and /api/payloads/place. The download
   job, Run and the boot never pass it (p4_publish_keep_ran takes it away). */
#define P4_PUB_REPLACE_OTHER 2

/* THE ONE CHOKE POINT IN FRONT OF GOLDHEN'S COPY (4.0.0, CONTRACT D2). Every writer of a stem's
   primary /data/payloads copy - the download job, apply, the phone's place, Run's guard and the boot
   keep - comes through this function. For a FAMILY stem, the copy there is named by its project first, and
   when it is ANOTHER project's, or cannot be named, nothing is written - not the copy, not the A5
   record - and P4_ERR_OTHER_PROJECT / P4_ERR_UNPROVEN is returned, `other` (may be NULL) naming the
   project it holds, unless `flags` carries P4_PUB_REPLACE_OTHER. Our own staging copy in PB_DIR is
   never a reason to refuse: it follows whatever was delivered last.
   A5 INFERENCE AROUND THE PUBLISH. A payload GoldHEN's menu or an earlier instance started has no
   ran record of ours, so before this replaces the primary GoldHEN copy of a RUNNING stem whose copy
   predates this boot and has no ran record from this boot, it writes a ran record for THAT copy's
   own sha (by=autoload): A7.2 can then still name the build that is actually running after the file
   on disk has moved on. The copy goes to the stem's primary name (gh_primary_name), whatever
   `pm_name` says, so one payload keeps one file. Caller holds g_stage_lock; `running` was asked
   before it (a probe is not done under the lock). `staged` (may be NULL) gets the path written. */
static int p4_publish_keep_ran_locked(const char *src, const char *pm_name, const char *want_sha,
                                      const char *stem, int running, int flags, char *staged, size_t ssz,
                                      int *same, char *other, size_t osz) {
    char prim[256], cur[700];
    if (staged && ssz) staged[0] = 0;
    if (other && osz) other[0] = 0;
    /* NEVER THE PS5'S BUILD OVER OURS (C6): our stem's primary is the copy GoldHEN starts at boot,
       and a name of our stem that does not say ps4 is the PS5's ELF. */
    if (stem && !strcmp(stem, P4_OURS_STEM) && !p4_ours_ps4_name(pm_name)) {
        ilog("stage: %s is not this console's build of the shop - GoldHEN's copy was not touched",
             pm_name ? pm_name : "");
        return -1;
    }
    gh_slot_name(stem, pm_name, prim, sizeof(prim));
    snprintf(cur, sizeof(cur), "%s/%s", GH_PAYLOAD_DIR, prim);
    if (p4_family_stem(stem)) {
        char ssha[65] = {0}, sfrom[P4_FROM_MAX], held[P4_FROM_MAX];
        if (want_sha && pms_hex64_ok(want_sha)) pms_hex64_copy(want_sha, 64, ssha);
        else if (fp_sha_now(src, ssha) != 0) ssha[0] = 0;
        p4_project_of(src, stem, ssha, sfrom, sizeof(sfrom));
        int idr = p4_identity_check(stem, sfrom, ssha, cur, held, sizeof(held));
        if (other && osz) snprintf(other, osz, "%s", held);
        if (idr && !(flags & P4_PUB_REPLACE_OTHER)) {
            ilog("stage: %s left as it is - it holds %s, and these bytes are %s (%s)", cur,
                 held[0] ? held : "a copy nobody can name", sfrom[0] ? sfrom : "unnamed", p4_identity_word(idr));
            return idr;
        }
        if (idr) ilog("stage: %s holds %s - replaced with %s, as the press asked", cur,
                      held[0] ? held : "a copy nobody can name", sfrom[0] ? sfrom : "unnamed bytes");
    }
    if (running && stem && stem[0] && !ran_now(stem)) {
        struct stat cs;
        if (stat(cur, &cs) == 0 && S_ISREG(cs.st_mode) && (long long)cs.st_mtime < tls_boot_mark()) {
            char csha[65];
            if (fp_sha_now(cur, csha) == 0) ran_write(stem, csha, cur, "autoload");
        }
    }
    int rc = p4_publish_payload(src, prim, want_sha, same);
    if (rc == 0 && staged && ssz) snprintf(staged, ssz, "%s", cur);
    return rc;
}

/* The same, taking the staging lock itself - the download thread, the boot and the load guard. NONE
   OF THEM MAY REPLACE ANOTHER PROJECT'S COPY (D2): the download job and Run are GETs and the boot is
   nobody's press, so this wrapper takes P4_PUB_REPLACE_OTHER away, whatever a caller passes. The refusal
   comes back as P4_ERR_OTHER_PROJECT / P4_ERR_UNPROVEN, `other` (may be NULL) naming the project the
   copy there holds - Run answers it (O1). */
static int p4_publish_keep_ran_held(const char *src, const char *pm_name, const char *want_sha,
                                    const char *stem, int flags, char *other, size_t osz) {
    int running = (flags & P4_PUB_NO_INFER) ? 0 : (p4_stem_running(stem) == 1);
    pthread_mutex_lock(&g_stage_lock);
    int rc = p4_publish_keep_ran_locked(src, pm_name, want_sha, stem, running, flags & ~P4_PUB_REPLACE_OTHER,
                                        NULL, 0, NULL, other, osz);
    pthread_mutex_unlock(&g_stage_lock);
    return rc;
}
static int p4_publish_keep_ran(const char *src, const char *pm_name, const char *want_sha,
                               const char *stem, int flags) {
    return p4_publish_keep_ran_held(src, pm_name, want_sha, stem, flags, NULL, 0);
}

/* ---- what may go to the loader at all (4.0.0, CONTRACT B4, E5) ----------------------------- */

/* p4_run_vet's answers: why a file is not handed to GoldHEN's loader. */
#define P4_RUN_OK          0
#define P4_RUN_PLUGIN      1     /* an SCE module (e_type 0xFE18/0xFE10): a plugin, not a payload */
#define P4_RUN_WRONG_ARCH  2     /* an ELF built for another machine */
#define P4_RUN_NOT_PAYLOAD 3     /* no ELF in it, and not a .bin under 8 MiB */
#define P4_RUN_UNKNOWN_RAW 4     /* a raw .bin nothing on this console can name */
#define P4_RUN_GONE        5     /* not there, or not readable */

/* A RAW .bin IS RUN ONLY WHEN IT IS KNOWN. GoldHEN's loader runs whatever it is
   handed, and arbitrary bytes there are a kernel panic - so a .bin with no ELF in it goes to the
   loader only when its sha is one the catalogue knows (PAYLOAD_KNOWN), or when the PB_DIR note a
   catalogued delivery wrote for that file - a release tag, written by this console's download job
   (by=console) or by the PC's apply (by=pc) - names exactly these bytes. A phone's place writes no
   such note, and a note naming other bytes names nothing here. 1 known, 0 not. */
static int p4_raw_bin_known(const char *path, const char *sha) {
    if (!path || !pms_hex64_ok(sha)) return 0;
    for (int i = 0; i < PAYLOAD_KNOWN_COUNT; i++)
        if (pms_sha_eq(PAYLOAD_KNOWN[i].sha256, sha)) return 1;
    pms_note n;
    return dl_taken_note(PB_DIR, p4_base(path), &n) && n.tag[0] && pms_sha_eq(n.sha, sha) &&
           (pms_note_by_is(&n, "console") || pms_note_by_is(&n, "pc"));
}

/* MAY THIS FILE BE HANDED TO THE LOADER? The ELF gate first (B4): a payload goes; a plugin and a
   program for another machine never do. Then a file that is no ELF at all: only a .bin under 8 MiB,
   and only a known one (above), by the sha of its own bytes. Asked of the OPEN FILE `f` (named
   `path`: its extension and its note), which is left at offset 0 - so the bytes looked at are the
   bytes p4_send_checked then hands over. `sha` (65, may be NULL) gets a raw .bin's sha, read from
   those bytes, and is left as it was for anything else. Asked before :9090 is touched, so a refusal
   never opens it. P4_RUN_*. */
static int p4_vet_fd(int f, const char *path, char *sha) {
    long long sz = 0;
    char h[65];
    int ek = p4_fd_elf_kind(f, &sz);
    if (ek < 0) return P4_RUN_GONE;
    if (ek == PMS_ELF_PAYLOAD) return P4_RUN_OK;
    if (ek == PMS_ELF_PRX) return P4_RUN_PLUGIN;
    if (ek == PMS_ELF_WRONG_ARCH) return P4_RUN_WRONG_ARCH;
    if (!path_ext_is(path, ".bin") || sz >= P4_RAW_BIN_MAX) return P4_RUN_NOT_PAYLOAD;
    if (p4_fd_sha(f, h) != 0) return P4_RUN_GONE;
    if (sha) memcpy(sha, h, 65);
    return p4_raw_bin_known(path, h) ? P4_RUN_OK : P4_RUN_UNKNOWN_RAW;
}

/* VETTED AND HANDED OVER AS ONE FILE (4.0.0). The payload is opened once, vetted from that
   descriptor (p4_vet_fd) and sent from it (gh_send_payload_fd): this payload is threaded, and a
   delivery that replaces the name between a check by path and a send by path - the download job's
   unlink+rename into PB_DIR, a second place of the same name, a PC's fs_write - would have handed
   unchecked bytes to the loader. `vr` (may be NULL) gets the vet's P4_RUN_*; anything but P4_RUN_OK
   sends nothing and never opens :9090. `sha` (65, may be NULL): WHEN IT WAS SENT, the sha256 of the
   very bytes the loader took, for every kind - an ELF and a raw .bin alike (hashed as
   gh_send_payload_fd streams them); when it was not, p4_vet_fd's (a raw .bin's vetted sha, anything
   else left as it was). The caller's ran record names this sha, never one it took of the name
   before. 0 when it was sent, -1 otherwise. */
static int p4_send_checked(const char *path, char *why, size_t wsz, int *vr, char *sha) {
    int f = open(path, O_RDONLY);
    int v = f < 0 ? P4_RUN_GONE : p4_vet_fd(f, path, sha);
    if (vr) *vr = v;
    if (v != P4_RUN_OK) {
        if (f >= 0) close(f);
        snprintf(why, wsz, "it is not a payload this console runs");
        return -1;
    }
    return gh_send_payload_fd(f, path, why, wsz, sha);
}

/* The same vet by name, for a decision taken before the send (which copy goes). P4_RUN_*. */
static int p4_run_vet(const char *path) {
    int f = open(path, O_RDONLY);
    if (f < 0) return P4_RUN_GONE;
    int vr = p4_vet_fd(f, path, NULL);
    close(f);
    return vr;
}

/* Where a refusal is said (p4_send_run_refused): Run; a place refused before anything was written; a
   place that put the file in the payload menu and then did not start it. */
#define P4_RUN_CTX_RUN          0
#define P4_RUN_CTX_NOT_PLACED   1
#define P4_RUN_CTX_PLACED       2

/* THE ANSWER TO A REFUSED HAND-OVER: a code - the PS5's own for the same refusal (its
   payload_place_vet answers elf_not_payload / elf_wrong_arch), so one request gets one answer on
   either console - the page's sentence key (`why`, CONTRACT G3), and the sentence for a page that has
   no key for it (`detail` for the readers of payloads_place's answers, `message` for Run's - the same
   words). The sentence never claims more or less than happened: `ctx` is P4_RUN_CTX_*. */
static void p4_send_run_refused(int fd, int why, int ctx) {
    const char *code, *key = "", *msg, *status = "409 Conflict";
    switch (why) {
    case P4_RUN_PLUGIN:
        code = "elf_not_payload";
        key = "send_elf_not_payload";
        msg = ctx == P4_RUN_CTX_NOT_PLACED
              ? "This is a plugin, not a payload, so it was not put in the payload menu."
              : "This is a plugin, not a payload, so it was not started.";
        break;
    case P4_RUN_WRONG_ARCH:
        code = "elf_wrong_arch";
        key = "send_elf_wrong_arch";
        msg = ctx == P4_RUN_CTX_NOT_PLACED
              ? "This program is not built for a PlayStation, so it was not put in the payload menu."
              : "This program is not built for a PlayStation, so it was not started.";
        break;
    case P4_RUN_UNKNOWN_RAW:
        code = "unknown-raw-payload";
        key = "phb_not_runnable";
        msg = ctx == P4_RUN_CTX_PLACED
              ? "It is in the payload menu, but it was not started: this raw payload is not one this "
                "app recognises. Get it from Payloads & Homebrews, which checks it first."
              : "This raw payload is not one this app recognises, so it was not started. Get it from "
                "Payloads & Homebrews, which checks it first.";
        break;
    case P4_RUN_GONE:
        status = "404 Not Found";
        code = "no_such_file";
        msg = "That payload is not on this console any more - send it again.";
        break;
    default:
        code = "not_an_elf";
        msg = "That is not a payload - a payload is an .elf file, or a .bin under 8 MB.";
        break;
    }
    /* a place refused for what the file IS answers as its other refusals of the bytes do (400) */
    if (ctx == P4_RUN_CTX_NOT_PLACED && why != P4_RUN_GONE && why != P4_RUN_UNKNOWN_RAW)
        status = "400 Bad Request";
    char o[760];
    snprintf(o, sizeof(o), "{\"ok\":false,\"error\":\"%s\",\"why\":\"%s\",\"placed\":%s,\"detail\":\"%s\","
             "\"message\":\"%s\"}", code, key, ctx == P4_RUN_CTX_PLACED ? "true" : "false", msg, msg);
    send_status(fd, status, "application/json", o);
}

/* ---- the boot (B4) ------------------------------------------------------------------------- */

/* A copy of one bundled payload in /data/payloads, where everyone else keeps them.

   Best effort on purpose: a full disk, a read-only mount or a folder somebody deleted must never
   stop the shop from starting. This exists so that somebody installing from a USB stick or over
   FTP, with no PC anywhere, finds the folder already there with the right name and something in
   it. CREATE ONLY, AND BY THE STEM (3.99.5, A1.1): nothing is written when the folder already holds
   ANY copy of this payload - the owner's own build under another name included - because GoldHEN's
   folder is the owner's to manage, and two files for one payload is the thing A1.1 ends. */
static void pb_mirror(const p4pb_entry_t *e, size_t len) {
    char stem[128], prim[256], mir[600];
    p4_stem(e->filename, stem, sizeof(stem));
    gh_primary_name(stem, "", prim, sizeof(prim));
    if (prim[0]) return;
    snprintf(mir, sizeof(mir), "%s/%s", GH_PAYLOAD_DIR, e->filename);
    pthread_mutex_lock(&g_stage_lock);
    if (p4_write_mem(mir, e->data, len) == 0) ilog("payloads: put a copy of %s in %s", e->filename, GH_PAYLOAD_DIR);
    pthread_mutex_unlock(&g_stage_lock);
}

/* THE BOOT KEEP RULE FOR ONE BUNDLED ROW (3.99.5, CONTRACT B4). The decision is pms_keep_decide in
   shared/pms_keep.h, one copy for both consoles; this gathers the console's own facts - the sha of
   PB_DIR's file, its note, the primary GoldHEN copy and its version by A3 - and does the writes the
   answer asks for. The "slot" is that primary /data/payloads copy. It replaces the 3.99.4 rule that
   dropped a note and wrote the bundle back over anything it could not prove newer. */
static int pb_keep_one(const p4pb_entry_t *e) {
    size_t len = (size_t)(e->end - e->data);
    char full[700], stem[128], bundle_sha[72], file_sha[65] = {0};
    snprintf(full, sizeof(full), "%s/%s", PB_DIR, e->filename);
    p4_stem(e->filename, stem, sizeof(stem));
    {
        pms_sha256_t c;
        pms_sha256_init(&c);
        pms_sha256_update(&c, e->data, len);
        pms_sha256_final(&c, bundle_sha, sizeof(bundle_sha));
    }
    /* The generated table describes what this build embedded - unless it was not regenerated with
       the payloads. Said, not guessed at: the embedded bytes decide. */
    const char *tsha = bundle_sha_of_stem(stem);
    if (tsha[0] && !pms_sha_eq(tsha, bundle_sha))
        ilog("payloads: %s in this ELF is not the build payload_versions.h names - regenerate it",
             e->filename);
    struct stat st;
    int have_file = (stat(full, &st) == 0 && S_ISREG(st.st_mode) && st.st_size > 0);
    if (have_file && fp_sha_now(full, file_sha) != 0) {
        /* "" IS "THERE IS NONE", NEVER "COULD NOT TELL" (pms_keep.h): bytes somebody may have
           delivered are left as they are, not read as no file and overwritten. */
        ilog("payloads: %s could not be read - left as it is this boot", e->filename);
        return 0;
    }
    pms_note note;
    int have_note = dl_taken_note(PB_DIR, e->filename, &note);
    char known_v[PMS_NOTE_TAG_MAX + 1] = {0};
    if (file_sha[0]) known_version_of(file_sha, known_v, sizeof(known_v));
    char prim[256], slot_full[700] = {0}, slot_sha[65] = {0}, slot_v[PMS_NOTE_TAG_MAX + 1] = {0};
    gh_primary_name(stem, "", prim, sizeof(prim));
    if (prim[0]) {
        const char *vf = "";
        snprintf(slot_full, sizeof(slot_full), "%s/%s", GH_PAYLOAD_DIR, prim);
        if (fp_sha_now(slot_full, slot_sha) == 0) pb_version_of(stem, slot_sha, 0, slot_v, sizeof(slot_v), &vf);
        else slot_sha[0] = 0;
    }
    const char *bver = p4_bundled_version(e->filename);
    /* WHOSE BYTES EACH COPY IS (4.0.0, CONTRACT D2) - only for a stem two projects share; "" three
       times for every other stem, and pms_keep_decide is then 3.99.5's to the byte. A file of another
       project than the bundle is kept, never ranked against it; slots are adopted and staged only
       within one project. */
    char ffrom[P4_FROM_MAX] = {0}, bfrom[P4_FROM_MAX] = {0}, sfrom[P4_FROM_MAX] = {0};
    if (p4_family_stem(stem)) {
        if (file_sha[0]) p4_project_of(full, stem, file_sha, ffrom, sizeof(ffrom));
        p4_project_of_mem(stem, bundle_sha, e->data, len, bfrom, sizeof(bfrom));
        if (slot_sha[0]) p4_project_of(slot_full, stem, slot_sha, sfrom, sizeof(sfrom));
    }
    /* WHAT THIS BUILD'S OWN TABLES CALL THE FILE'S BYTES (4.0.4, C2, the PS5's pb_keep_row): PAYLOAD_KNOWN, else this
       row's own release when they are the bundle's - never the journal, never a note. A note that calls them newer
       than that names nothing (shared/pms_keep.h). */
    char table_v[PMS_NOTE_TAG_MAX + 1] = {0};
    if (file_sha[0] && !p4_table_version_of(file_sha, table_v, sizeof(table_v)) && bver &&
        pms_sha_eq(file_sha, bundle_sha))
        snprintf(table_v, sizeof(table_v), "%s", bver);
    if (have_note && note.tag[0] && table_v[0] && pms_sha_eq(note.sha, file_sha) && ver_cmp(note.tag, table_v) == 1)
        ilog("payloads: %s's note calls its bytes %s - this build knows them as %s, and names them so", e->filename,
             note.tag, table_v);
    pms_keep_in in;
    pms_keep_out out;
    memset(&in, 0, sizeof(in));
    in.file_sha = file_sha;
    in.bundle_sha = bundle_sha;
    in.bver = bver ? bver : "";
    in.note = have_note ? &note : NULL;
    in.known_v = known_v;
    in.table_v = table_v;
    in.slot_sha = slot_sha;
    in.slot_v = slot_v;
    in.slot_writable = !(pms_never_auto(stem) || !strcmp(stem, "pkg-mutant-shop") ||
                         !strcmp(stem, "pms-installer"));
    in.may_stage = 1;
    in.own_build = 0;
    in.file_from = ffrom;
    in.bundle_from = bfrom;
    in.slot_from = sfrom;
    pms_keep_decide(&in, &out, ver_cmp);

    int ok = 1, fallback = 0;
    if (out.write_bytes) {
        pthread_mutex_lock(&g_stage_lock);
        if (out.action == PMS_WRITE_BUNDLE) ok = p4_write_mem(full, e->data, len) == 0;
        else {
            ok = slot_full[0] && p4_copy_checked(slot_full, full, slot_sha, 1, NULL) == 0;
            /* A GOLDHEN COPY THAT WILL NOT COPY (not an ELF, a read error) IS NOT ADOPTED - and with
               no file of our own the bundle goes in instead, rather than leaving PB_DIR with nothing
               for Run to start. A file we already hold is left as it is. */
            if (!ok && !have_file) {
                ilog("payloads: GoldHEN's %s could not be adopted - this build's copy instead", prim);
                ok = p4_write_mem(full, e->data, len) == 0;
                fallback = 1;
            }
        }
        pthread_mutex_unlock(&g_stage_lock);
        if (ok) fp_put(full, fallback ? bundle_sha : out.ps);
    }
    if (ok && (out.write_note || fallback)) {
        char nt[PMS_NOTE_MAX + 1];
        int k = fallback ? pms_note_format(nt, sizeof(nt), bver ? bver : "", bundle_sha, "bundle", 0, NULL, NULL)
                         : pms_note_format(nt, sizeof(nt), out.note_tag, out.note_sha, out.note_by, 0, NULL, NULL);
        if (k > 0) dl_take_note(PB_DIR, e->filename, nt);
    }
    if (fallback) out.stage_slot = 0;
    if (ok && out.stage_slot) {
        /* THE CHOKE POINT DECIDES FOR THE BOOT TOO (D2): it never puts one project over another */
        int src_rc = p4_publish_keep_ran(full, prim, out.ps, stem, 0);
        if (src_rc == 0)
            ilog("payloads: %s at %s put into GoldHEN's folder as %s (it held %s)", e->filename,
                 out.pv, prim, slot_v);
        else if (p4_identity_word(src_rc)[0])
            ilog("payloads: %s was not put into GoldHEN's folder - %s holds another project's build or one "
                 "nobody can name (%s)", e->filename, prim, p4_identity_word(src_rc));
        else
            ilog("payloads: %s could not be put into GoldHEN's folder", e->filename);
    }
    ilog("payloads: %s %s (%s) - file %s, this build %s, GoldHEN's copy %s", e->filename,
         out.action == PMS_KEEP_FILE ? "kept" : out.action == PMS_ADOPT_SLOT ? "adopted from GoldHEN's folder"
                                                                            : "written from this build",
         out.why, out.fv[0] ? out.fv : (file_sha[0] ? "unnamed" : "none"), bver ? bver : "(unknown)",
         slot_v[0] ? slot_v : (slot_sha[0] ? "unnamed" : "none"));
    return ok ? 0 : -1;
}

/* WHAT A POWER CUT LEFT (G5.5), at start and only then. A persisted file that is missing while a
   WHOLE .part of it exists - one that parses complete - is what a cut between the unlink and the
   rename leaves, and the newest such .part goes into place; the other .part files of ours there are
   removed. Never at runtime: a reader that "recovered" a writer's .part between its unlink and its
   rename would race that rename. And only a .part OLDER THAN THIS BOOT: this runs before the port
   is taken over, while the instance being replaced is still serving, and a .part it is writing
   right now is its own. `kind`: 0 a line file (ends in LF), 1 a ran record (pms_ran_parse). */
static int p4_part_whole(const char *path, int kind) {
    long len = 0;
    char *d = slurp(path, &len);
    if (!d) return 0;
    int ok = len > 0 && d[len - 1] == '\n';
    if (ok && kind == 1) { pms_ran r; ok = pms_ran_parse(d, &r); }
    free(d);
    return ok;
}
/* `bases`: the files that may be put back (NULL: any base, the ran records); `sweep`: our .part
   files of any other name - a copy a cut left in PB_DIR or GoldHEN's folder - are removed too. */
static int p4_recover_dir(const char *dir, const char *const *bases, int kind, int sweep) {
    long long boot = tls_boot_mark();
    int put_back = 0;
    if (boot <= 0) return 0;                      /* no clock to tell an old .part from a new one */
    DIR *d = opendir(dir);
    if (!d) return 0;
    /* the bases with a whole .part, each with its newest one */
    char (*base)[160] = (char (*)[160])calloc(64, 160);
    char (*best)[200] = (char (*)[200])calloc(64, 200);
    long long *at = (long long *)calloc(64, sizeof(long long));
    char (*junk)[200] = (char (*)[200])calloc(128, 200);
    int nb = 0, nj = 0;
    struct dirent *e;
    while (base && best && at && junk && (e = readdir(d))) {
        if (!p4_is_our_part(e->d_name) || strlen(e->d_name) >= 200) continue;
        char b[160];
        const char *cut = strstr(e->d_name, ".part-");
        snprintf(b, sizeof(b), "%.*s", (int)(cut - e->d_name), e->d_name);
        char pp[900], bp[900];
        snprintf(pp, sizeof(pp), "%s/%s", dir, e->d_name);
        snprintf(bp, sizeof(bp), "%s/%s", dir, b);
        struct stat ps, bs;
        if (stat(pp, &ps) != 0 || (long long)ps.st_mtime >= boot) continue;   /* this boot's */
        int allowed = !bases;
        for (int i = 0; bases && bases[i]; i++) if (!strcmp(bases[i], b)) allowed = 1;
        if (!allowed) {
            if (sweep && nj < 128) snprintf(junk[nj++], 200, "%s", e->d_name);
            continue;
        }
        int wanted = b[0] && stat(bp, &bs) != 0 && p4_part_whole(pp, kind);
        int k = -1;
        for (int i = 0; i < nb; i++) if (!strcmp(base[i], b)) k = i;
        if (wanted && k < 0 && nb < 64) { k = nb++; snprintf(base[k], 160, "%s", b); best[k][0] = 0; at[k] = -1; }
        if (wanted && k >= 0 && (long long)ps.st_mtime >= at[k]) {
            if (best[k][0] && nj < 128) snprintf(junk[nj++], 200, "%s", best[k]);
            snprintf(best[k], 200, "%s", e->d_name);
            at[k] = (long long)ps.st_mtime;
        } else if (nj < 128) {
            snprintf(junk[nj++], 200, "%s", e->d_name);
        }
    }
    closedir(d);
    for (int i = 0; base && best && i < nb; i++) {
        char from[900], to[900];
        snprintf(from, sizeof(from), "%s/%s", dir, best[i]);
        snprintf(to, sizeof(to), "%s/%s", dir, base[i]);
        if (rename(from, to) == 0) put_back++;
    }
    for (int i = 0; junk && i < nj; i++) {
        char p[900];
        snprintf(p, sizeof(p), "%s/%s", dir, junk[i]);
        unlink(p);
    }
    free(base); free(best); free(at); free(junk);
    return put_back;
}
static void p4_persist_recover(void) {
    static const char *const DATA[] = { ".shacache", "selfswap", ".keptpart", NULL };
    static const char *const JOURNAL[] = { ".known", NULL };
    static const char *const NONE[] = { NULL };
    /* SAID AFTER THE LOCK IS LET GO: g_persist_lock takes no other lock inside it (G5.6), and the
       log is a file of its own with a lock of its own. */
    int nrec = 0;
    pthread_mutex_lock(&g_persist_lock);
    nrec += p4_recover_dir(SHOP_DATA_DIR, DATA, 0, 0);
    nrec += p4_recover_dir(PB_DIR, JOURNAL, 0, 1);
    nrec += p4_recover_dir(RAN_DIR, NULL, 1, 0);
    nrec += p4_recover_dir(GH_PAYLOAD_DIR, NONE, 0, 1);
    pthread_mutex_unlock(&g_persist_lock);
    if (nrec) ilog("recover: %d file(s) put back from a whole .part a power cut left", nrec);
}

/* THE WORKER IS HANDED EVERY COPY /api/payloads WILL NAME, AT START (A4): the .elf in PB_DIR and in
   GoldHEN's folder whose sha the cache does not already hold - our own 13-51 MB ELF among them, which
   the PC waits at most 30 s to see named (C6). A reader never hashes; this only queues. */
static void fp_prime(void) {
    const char *dirs[] = { PB_DIR, GH_PAYLOAD_DIR, NULL };
    for (int d = 0; dirs[d]; d++) {
        DIR *dd = opendir(dirs[d]);
        struct dirent *e;
        while (dd && (e = readdir(dd))) {
            if (d == 0 ? !p4_pb_listed(e->d_name) : !gh_listed(e->d_name)) continue;   /* PB_DIR: a .bin too */
            char full[700], sha[65];
            if ((size_t)snprintf(full, sizeof(full), "%s/%s", dirs[d], e->d_name) >= sizeof(full)) continue;
            fp_sha(full, sha);
        }
        if (dd) closedir(dd);
    }
}

/* Write the payloads this ELF carries into PB_DIR - or keep what is there - by B4, at every start.
   NOTHING IS STARTED HERE: the only loader on this console is GoldHEN's, reached by POSTing an ELF
   to :9090, which is also the only way to learn whether it listens. */
static int pb_deploy_all(void) {
    mkdir("/data", 0777);
    mkdir(SHOP_DATA_DIR, 0777);
    mkdir(PB_DIR, 0777);
    mkdir(HB_DIR, 0777);
    /* /data/payloads IS WHERE EVERYONE ELSE PUTS THEM, so it is made whether or not we are the ones
       filling it - somebody installing from a USB stick finds the folder already there. */
    mkdir(GH_PAYLOAD_DIR, 0777);
    p4_persist_recover();
    fp_cache_load();
    int bad = 0;
    for (int i = 0; i < PS4_PAYLOAD_BUNDLE_COUNT; i++) {
        const p4pb_entry_t *e = &PS4_PAYLOAD_BUNDLE[i];
        pb_mirror(e, (size_t)(e->end - e->data));
        if (pb_keep_one(e) != 0) bad++;
    }
    fp_prime();
    return bad ? -1 : 0;
}

/* THE PHONE'S PAYLOAD, PLACED THE WAY EVERY OTHER WRITER PLACES ONE (3.99.5, A1.1/B2/C4): GoldHEN's
   primary copy of its stem (after the A5 inference), the copy in our own folder that /api/payloads
   and Run read, and the record - "tag\nsha\nby=phone" beside our copy (the tag may be empty) and a
   journal line when it is named. THE NOTE IS NEVER DELETED: the boot keep rule keeps a file whose
   note names its bytes, so a payload sent from a phone survives the next power cycle instead of
   being replaced by the bundled build. All under the staging lock. `dst` gets GoldHEN's copy, `sha`
   the bytes, `mirror` ours ("" when it could not be refreshed). 0 on success, -1 on a failure, and
   the choke point's P4_ERR_OTHER_PROJECT / P4_ERR_UNPROVEN (D2) - then NOTHING was written, our copy
   included, `other` names what GoldHEN's copy holds, and the upload is left for the second press.
   `flags` is P4_PUB_REPLACE_OTHER only for a marked POST that asked for it (payloads_place). */
static int p4_place_elf(const char *src, const char *name, const char *stem, const char *tag,
                        const char *by, int running, int flags, char *dst, size_t dsz, char sha[65],
                        char *mirror, size_t msz, char *other, size_t osz) {
    sha[0] = 0;
    if (dsz) dst[0] = 0;
    if (msz) mirror[0] = 0;
    if (other && osz) other[0] = 0;
    if (fp_sha_now(src, sha) != 0) return -1;
    char staged[700];
    pthread_mutex_lock(&g_stage_lock);
    int rc = p4_publish_keep_ran_locked(src, name, sha, stem, running, flags & P4_PUB_REPLACE_OTHER, staged,
                                        sizeof(staged), NULL, other, osz);
    if (rc == 0) {
        snprintf(dst, dsz, "%s", staged);
        if (stem && stem[0]) {
            char mname[160], mp[700];
            snprintf(mname, sizeof(mname), "%s.elf", stem);
            snprintf(mp, sizeof(mp), "%s/%s", PB_DIR, mname);
            mkdir(SHOP_DATA_DIR, 0777);
            mkdir(PB_DIR, 0777);
            if (strcmp(mp, src) && p4_copy_checked(src, mp, sha, 1, NULL) != 0) {
                ilog("place: GoldHEN has %s, but our own copy at %s was not refreshed", staged, mp);
            } else {
                snprintf(mirror, msz, "%s", mp);
                fp_put(mp, sha);
                /* (4.0.4, C1) under the name this build's own tables give those bytes, where the tag says another release */
                char ptag[PMS_NOTE_TAG_MAX + 8];
                p4_tag_for_bytes(sha, tag, ptag, sizeof(ptag), "place");
                char note[PMS_NOTE_MAX + 1];
                if (pms_note_format(note, sizeof(note), ptag, sha, by, (long long)time(NULL), NULL, NULL) > 0)
                    dl_take_note(PB_DIR, mname, note);
                if (ptag[0]) journal_add(sha, stem, by, (long long)time(NULL), ptag);
            }
        }
    }
    pthread_mutex_unlock(&g_stage_lock);
    if (rc == P4_ERR_OTHER_PROJECT || rc == P4_ERR_UNPROVEN) return rc;
    return rc == 0 ? 0 : -1;
}

/* ---- C6: OUR OWN ELF AFTER A POWER CYCLE (3.99.5, CONTRACT C6) ------------------------------
 * The icon and the PC autostart can leave an OLDER build of the shop running than the one in
 * /data/payloads - the PC posts the copy inside its exe, which is whatever was current when the exe
 * was built. On a thread of its own after listen, this names the primary GoldHEN copy of our ELF
 * by the version string inside it (A3 step 0: one streamed pass, no journal, no PC), and when that
 * build is newer than the one running by rule V, it is a payload by the ELF gate, and selfswap does
 * not hold a boot mark within 120 s of this boot's (a clock correction after boot never fires it
 * twice), it writes this boot there and POSTs that very file - the one it opened and named, held open
 * from the check to the send - to 127.0.0.1:9090, the only contact with that port. The newer
 * instance takes over by the existing hand-over. At most once per boot; both outcomes are logged;
 * if the newer build fails to start, this one simply stays.
 *
 * NOT IN THE MIDDLE OF SOMETHING. The hand-over stops this instance's listener at once, and an
 * install it is serving from its own package stream dies with it - the home-screen app's own
 * install runs right after listen (tile_start). So the swap waits until no install and no download
 * is running, for at most ten minutes, and gives up (logged) rather than cut one off. */
#define SELFSWAP_PATH SHOP_DATA_DIR "/selfswap"
static int c6_idle(void) {
    pthread_mutex_lock(&g_job_lock);
    int inst = job_running();
    pthread_mutex_unlock(&g_job_lock);
    pthread_mutex_lock(&g_dlj_lock);
    int dl = g_dlj.active;
    pthread_mutex_unlock(&g_dlj_lock);
    return !inst && !dl;
}
static void *c6_thread(void *arg) {
    (void)arg;
    char prim[256], full[700], ver[48], hex[72], ssha[72];
    /* OUR PS4 BUILD AND NOTHING ELSE: a PS5 build of the shop left in GoldHEN's folder can carry a
       newer version string, and it does not run here (gh_counts_for already skips it). */
    gh_primary_name(P4_OURS_STEM, "", prim, sizeof(prim));
    if (!prim[0] || !p4_ours_ps4_name(prim)) return NULL;
    snprintf(full, sizeof(full), "%s/%s", GH_PAYLOAD_DIR, prim);
    /* ONE OPEN FILE FROM THE CHECK TO THE SEND (4.0.0), as Run and the place
       have it. The copy is opened once, here. Its version is read from that
       descriptor, the ELF gate (B4) is asked of it, and that descriptor is what the loader is handed,
       up to ten minutes later (the wait below). A delivery that puts another build at the name in
       between - every writer of this path renames a whole file into place - leaves these bytes as they
       are. So an older build put there is never handed over on the strength of a newer one's version
       (a downgrade C6 forbids), and the ran record names the bytes that went, hashed as they were
       streamed - never the sha read before the wait. */
    int sfd = open(full, O_RDONLY);
    if (sfd < 0) return NULL;
    int found = 0, cached = 0;
    struct stat st;
    if (fstat(sfd, &st) != 0 || p4_vet_fd(sfd, full, NULL) != P4_RUN_OK) { close(sfd); return NULL; }
    /* THE WORKER MAY HAVE NAMED IT ALREADY (fp_prime queued it at start): one pass, not two - when
       the cache describes this descriptor's own file (fp_same over its fstat: size, mtime, inode) */
    pthread_mutex_lock(&g_fp_lock);
    {
        fp_ent_t *e = fp_find_locked(full);
        if (e && e->scanned && e->sha[0] && fp_same(e, &st)) {
            memcpy(hex, e->sha, 65);
            snprintf(ver, sizeof(ver), "%s", e->ver);
            found = ver[0] != 0;
            cached = 1;
        }
    }
    pthread_mutex_unlock(&g_fp_lock);
    if (!cached) {
        char *win = (char *)malloc(FP_CHUNK + 128);
        if (!win) { close(sfd); return NULL; }
        int rc = fp_hash_scan_fd(sfd, win, 1, 1, hex, ver, sizeof(ver), &found);
        free(win);
        if (rc != 0) { close(sfd); return NULL; }
        /* what was learned is the cache's too: /api/payloads names this copy without a second pass */
        pthread_mutex_lock(&g_fp_lock);
        fp_ent_t *e = fp_slot_locked(full);
        fp_stamp(e, &st);
        e->failed = 0;
        memcpy(e->sha, hex, 65);
        snprintf(e->ver, sizeof(e->ver), "%s", found ? ver : "");
        e->scanned = 1;
        e->used = ++g_fp_tick;
        g_fp_dirty = 1;
        pthread_mutex_unlock(&g_fp_lock);
        pl_gen_bump();
    }
    if (!found || ver_cmp(ver, SHOP_VERSION) != 1) { close(sfd); return NULL; }   /* not newer than what runs */
    long long thisboot = tls_boot_mark();
    {
        long len = 0;
        char *d = slurp(SELFSWAP_PATH, &len);
        long long prev = d ? atoll(d) : 0;
        free(d);
        long long dd = prev - thisboot;
        if (dd < 0) dd = -dd;
        if (prev > 0 && thisboot > 0 && dd <= 120) {
            ilog("self: /data/payloads holds %s, and a swap was already tried this boot - left as it is", ver);
            close(sfd);
            return NULL;
        }
    }
    int waited = 0;
    while (!g_quit && !c6_idle() && waited < 600) { sleep(5); waited += 5; }
    if (g_quit) { close(sfd); return NULL; }
    if (!c6_idle()) {
        ilog("self: /data/payloads holds %s, but an install or a download kept running for ten "
             "minutes - not swapped this boot", ver);
        close(sfd);
        return NULL;
    }
    /* this boot first, so a failed swap does not loop on every reload in this boot */
    pthread_mutex_lock(&g_persist_lock);
    {
        char part[800], line[32];
        int k = snprintf(line, sizeof(line), "%lld\n", thisboot);
        if (pms_part_name(SELFSWAP_PATH, part, sizeof(part)) == 0) {
            int f = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
            int ok = f >= 0 && write_all(f, line, (size_t)k) == 0;
            if (f >= 0) close(f);
            if (ok) { unlink(SELFSWAP_PATH); ok = rename(part, SELFSWAP_PATH) == 0; }
            if (!ok) unlink(part);
        }
    }
    pthread_mutex_unlock(&g_persist_lock);
    /* ...AND ITS BYTES ARE STILL THE ONES CHECKED. A delivery by rename cannot touch this descriptor,
       but a write INTO the file (an FTP upload writes in place) can, and it moves the size or the
       mtime: then what was named is not what would go, and nothing goes this boot. */
    {
        struct stat now;
        if (fstat(sfd, &now) != 0 || now.st_size != st.st_size || now.st_mtime != st.st_mtime ||
            P4_ST_MNS(now) != P4_ST_MNS(st)) {
            ilog("self: %s was written to after it was checked - not swapped this boot", full);
            close(sfd);
            return NULL;
        }
    }
    /* THE DESCRIPTOR THAT WAS CHECKED GOES, from its first byte (the scan read it to its end).
       gh_send_payload_fd closes it; `ssha` is the sha of what the loader took, only when it all went. */
    char why[160];
    int sent = -1;
    ssha[0] = 0;
    snprintf(why, sizeof(why), "it could not be read again");
    if (lseek(sfd, 0, SEEK_SET) == 0) sent = gh_send_payload_fd(sfd, full, why, sizeof(why), ssha);
    else close(sfd);
    ilog("self: /data/payloads holds a newer shop (%s, this one is %s) - %s (%s)",
         ver, SHOP_VERSION, sent == 0 ? "handed it to the loader" : "could not hand it over", why);
    if (sent == 0 && ssha[0]) {
        if (!pms_sha_eq(ssha, hex))
            ilog("self: %s changed while it was handed over - the ran record names the bytes that went", full);
        ran_write("pkg-mutant-shop", ssha, full, "self");
    }
    return NULL;
}
static void c6_start(void) {
    pthread_t t;
    pthread_attr_t a;
    pthread_attr_init(&a);
    pthread_attr_setstacksize(&a, 256 * 1024);
    if (pthread_create(&t, &a, c6_thread, NULL) == 0) pthread_detach(t);
    pthread_attr_destroy(&a);
}

/* HOW A DOWNLOAD JOB ENDS, said once (D2): its state and sentence and its outcome. The end time
   the queue row ages out from is set where the thread finishes. */
static void dlj_end(const char *state, const char *msg, const char *outcome) {
    pthread_mutex_lock(&g_dlj_lock);
    if (state) snprintf(g_dlj.state, sizeof(g_dlj.state), "%s", state);
    if (msg) snprintf(g_dlj.msg, sizeof(g_dlj.msg), "%s", msg);
    if (outcome) snprintf(g_dlj.outcome, sizeof(g_dlj.outcome), "%s", outcome);
    pthread_mutex_unlock(&g_dlj_lock);
}

/* WHAT IS LEFT TO DO FOR A PAYLOAD STAGED WHILE IT RUNS (D1 `next`), from the explicit decision on
   this console's own facts - the same rule the PC and the page apply (A7.2). This console stops
   nothing (X6), so a running payload's new copy starts after the console restarts; our own shop
   switches by the hand-over, which is a Restart press on the PC. "" when it is not running. */
static void p4_next_for(const char *stem, char *out, size_t osz) {
    out[0] = 0;
    if (!stem || !stem[0]) return;
    if (!strcmp(stem, "pkg-mutant-shop")) { snprintf(out, osz, "restart"); return; }
    if (p4_stem_running(stem) != 1) return;
    pms_restart_in in;
    pms_restart_out ro;
    pms_policy row;
    memset(&in, 0, sizeof(in));
    memset(&row, 0, sizeof(row));
    in.stem = stem;
    in.plat = "PS4";
    in.running = 1;
    int k = PMS_POLICY_FIND(PAYLOAD_POLICY, PAYLOAD_POLICY_COUNT, stem, NULL);
    if (k >= 0) PMS_POLICY_ROW(PAYLOAD_POLICY, k, &row);
    in.proc = (k >= 0 && PAYLOAD_POLICY[k].proc && PAYLOAD_POLICY[k].proc[0]) ? PAYLOAD_POLICY[k].proc : NULL;
    pms_console_restart_decide(&in, k >= 0 ? &row : NULL, 1, &ro);
    /* no row: a stem the catalogue does not know is never restarted - it too waits for a restart */
    const char *why = pms_pending_why(&ro, 0);
    snprintf(out, osz, "%s", pms_next_for_why(why[0] ? why : "restart-console"));
}

/* A DOWNLOAD JOB THAT KEPT ANOTHER PROJECT'S COPY (4.0.0, CONTRACT D2): its `stage` step skipped in
   words, and - for the refusal BEFORE the download only - the job ended skipped with the refusal's
   word in `why`. A refusal after the download (the backstop) ends `downloaded` with that `why`, as the
   PS5's does: the bytes did land in our own folder. Functions of their own, so their sentence buffers
   are not in the download thread's frame for the whole job (-O0, tight stacks). */
static void p4_dlj_kept_step(int idr, const char *stem) {
    char said[200];
    p4_identity_said(idr, stem, said, sizeof(said));
    dlj_step("stage", "skipped", said);
}
static void p4_dlj_kept_end(int idr, const char *stem) {
    char said[200];
    p4_identity_said(idr, stem, said, sizeof(said));
    pthread_mutex_lock(&g_dlj_lock);
    snprintf(g_dlj.why, sizeof(g_dlj.why), "%s", p4_identity_word(idr));
    pthread_mutex_unlock(&g_dlj_lock);
    dlj_end("done", said, "skipped");
}

/* NOT DOWNLOADED AT ALL WHEN IT COULD NOT BE STAGED (4.0.0, CONTRACT D2). A payload the job will put
   into GoldHEN's copy (the job's own test: pm=, or apply=1 on an .elf), of a stem two projects share,
   from a release url that names one of them: when GoldHEN's copy is the OTHER project's, or one nobody
   can name, the job ends at once, skipped - nothing downloaded, our own copy untouched - and says why.
   1 when it ended the job. A url that names no project (a PC's) is decided by its bytes, after the
   download, at the choke point. The download job is a GET: it never replaces another project. */
static int p4_dlj_refused_before(const char *url, const char *final, const char *pmf, int apply, int ar_want) {
    char ppm[200] = {0}, pst[128] = {0}, ufrom[P4_FROM_MAX] = {0};
    if (!ar_want) {
        if (pmf[0]) snprintf(ppm, sizeof(ppm), "%s", pmf);
        else if (apply && path_ext_is(final, ".elf")) snprintf(ppm, sizeof(ppm), "%s", p4_base(final));
    }
    if (!ppm[0]) return 0;
    p4_stem(ppm, pst, sizeof(pst));
    p4_url_project(url, pst, ufrom, sizeof(ufrom));
    if (!ufrom[0]) return 0;
    char prim[256], slot[700], held[P4_FROM_MAX];
    gh_slot_name(pst, ppm, prim, sizeof(prim));
    snprintf(slot, sizeof(slot), "%s/%s", GH_PAYLOAD_DIR, prim);
    pthread_mutex_lock(&g_stage_lock);
    int idr = p4_identity_check(pst, ufrom, "", slot, held, sizeof(held));
    pthread_mutex_unlock(&g_stage_lock);
    if (!idr) return 0;
    ilog("fetch: %s was not downloaded - GoldHEN's copy of %s holds %s and this release is %s (%s)",
         final, pst, held[0] ? held : "a copy nobody can name", ufrom, p4_identity_word(idr));
    dlj_step("download", "skipped", "");
    p4_dlj_kept_step(idr, pst);
    p4_dlj_kept_end(idr, pst);
    return 1;
}

/* THE PART A DOWNLOAD MAY STILL PICK UP (4.0.4): its path and the address it comes from, a line each, in
   KEPT_PART_PATH. The shared lane resumes whatever part it finds (https_download, with Range), and this
   console deleted every part on any failure - so a PS4 on Wi-Fi that lost the link at 90% of a 750 MB archive
   fetched all 750 MB again. A job names its part here before a byte comes (p4_part_take), and the name stays
   when what failed was the road (p4_dl_part_keeps) or the console went down under it; only a later job for
   the same file from the same address picks the part up. Any other part found there is started over, because
   the lane has nothing to tell old bytes from new ones by: a new release under the same asset name (several
   projects use one name) would be appended to the old one's bytes. ON DISK, NOT IN MEMORY: every boot loads
   the shop again, and a note kept in memory left its part behind with no name - counted as used by the room
   check, which then refused the very press that would have removed it, and on the drive for good when that
   file was not fetched again. One part at a time: the next job removes a part noted for another file. Each
   try still opens a TLS stack of its own (eight per boot): this saves bytes, never stacks, and no try is made
   again by itself. Written as the other persisted files are (G5.5), read whole or not at all, and never
   under a job lock. */
#define KEPT_PART_PATH SHOP_DATA_DIR "/.keptpart"

/* The noted part and its address into `part` and `url`; 1 when a whole note was read. */
static int p4_kept_read(char *part, size_t psz, char *url, size_t usz) {
    long len = 0;
    char *d = slurp(KEPT_PART_PATH, &len);
    char *nl1 = d ? strchr(d, '\n') : NULL, *nl2 = nl1 ? strchr(nl1 + 1, '\n') : NULL;
    int ok = nl2 && nl1 > d && nl2 > nl1 + 1 && (size_t)(nl1 - d) < psz && (size_t)(nl2 - nl1 - 1) < usz;
    part[0] = url[0] = 0;
    if (ok) {
        memcpy(part, d, (size_t)(nl1 - d));
        part[nl1 - d] = 0;
        memcpy(url, nl1 + 1, (size_t)(nl2 - nl1 - 1));
        url[nl2 - nl1 - 1] = 0;
    }
    free(d);
    return ok;
}

/* Names `part`, from `url`, as the one a later job may pick up - or, with url NULL, names none. 0 when the
   note on disk says so. A part or an address with a line break in it cannot be noted. */
static int p4_kept_write(const char *part, const char *url) {
    char text[2100], tmp[800];
    int n = 0, ok = 0;
    if (url) {
        if (strpbrk(part, "\r\n") || strpbrk(url, "\r\n")) return -1;
        n = snprintf(text, sizeof(text), "%s\n%s\n", part, url);
        if (n < 0 || (size_t)n >= sizeof(text)) return -1;
    }
    pthread_mutex_lock(&g_persist_lock);
    if (!url) {
        ok = unlink(KEPT_PART_PATH) == 0 || errno == ENOENT;
    } else if (pms_part_name(KEPT_PART_PATH, tmp, sizeof(tmp)) == 0) {
        mkdir(SHOP_DATA_DIR, 0777);
        int f = open(tmp, O_WRONLY | O_CREAT | O_TRUNC, 0777);
        ok = f >= 0 && write_all(f, text, (size_t)n) == 0;
        if (f >= 0) close(f);
        if (ok) { unlink(KEPT_PART_PATH); ok = rename(tmp, KEPT_PART_PATH) == 0; }
        if (!ok) unlink(tmp);
    }
    pthread_mutex_unlock(&g_persist_lock);
    return ok ? 0 : -1;
}

/* 1 when `part` is the one noted for `url`, and it is still there - the part a job for that file from that
   address picks up. */
static int p4_part_resumable(const char *part, const char *url) {
    char kp[700], ku[1300];
    struct stat st;
    return p4_kept_read(kp, sizeof(kp), ku, sizeof(ku)) && !strcmp(kp, part) && !strcmp(ku, url) &&
           stat(part, &st) == 0 && S_ISREG(st.st_mode);
}

/* A JOB TAKES ITS PART (p4_dlj_thread, before a byte comes): a part noted for another file goes - no job would
   pick it up any more - and so does one at `part` that is not the one noted for `url`; then `part` and `url`
   are the note. 1 when the note names them: a part the note cannot name is not kept after a failure, as it
   would be nobody's. */
static int p4_part_take(const char *part, const char *url) {
    char kp[700], ku[1300];
    int had = p4_kept_read(kp, sizeof(kp), ku, sizeof(ku));
    if (had && strcmp(kp, part)) unlink(kp);
    if (!had || strcmp(kp, part) || strcmp(ku, url)) unlink(part);
    return p4_kept_write(part, url) == 0;
}

/* A part no job will pick up: removed, and the note forgotten. NULL `part` forgets the note alone - for a part
   that went into place under its own name. */
static void p4_part_drop(const char *part) {
    if (part) unlink(part);
    p4_kept_write(NULL, NULL);
}

/* THE ROOM A JOB GIVES BACK BEFORE IT FETCHES A BYTE (4.0.4), for the route's room check: what p4_part_take
   removes - a part at `rpart` that is not the one noted for `url`, and a part noted for another file when it
   is on the drive `dest` is on. Both are counted as used by that drive, so a press was refused "Not enough
   room" for a part its own job was about to delete, and the part stayed. */
static long long p4_part_gives_back(const char *rpart, const char *url, const char *dest) {
    char kp[700], ku[1300];
    struct stat ds, st;
    long long back = 0;
    int had = p4_kept_read(kp, sizeof(kp), ku, sizeof(ku));
    if ((!had || strcmp(kp, rpart) || strcmp(ku, url)) && stat(rpart, &st) == 0 && S_ISREG(st.st_mode))
        back += (long long)st.st_size;
    if (had && strcmp(kp, rpart) && stat(dest, &ds) == 0 && stat(kp, &st) == 0 && S_ISREG(st.st_mode) &&
        st.st_dev == ds.st_dev)
        back += (long long)st.st_size;
    return back;
}

/* WHETHER A FAILED DOWNLOAD'S PART STAYS (4.0.4): not after a cancel, not when the far end said the file is
   gone or answered with something that is not it ("gone"; "answer", a size other than its catalogue's among
   them), and not when the part could not be written at all ("open"). Every other failure - the connection
   dropped, the body ended short, the site could not be reached - leaves it to be picked up. */
static int p4_dl_part_keeps(int rc, const char *err) {
    if (rc == -2 || !err) return 0;
    return strcmp(err, https_fail_words("gone")) && strcmp(err, https_fail_words("answer")) &&
           strcmp(err, https_fail_words("open"));
}

/* THE ROOM A FETCH STILL NEEDS ON ITS DRIVE (4.0.4), the PS5's rule: `want` bytes - three times that for an
   archive, which is unpacked beside itself - less what `part` already holds, the part this fetch picks up
   (NULL when it picks up none: p4_part_resumable). Only a regular file shorter than the download counts. A
   download that dropped at 90% was otherwise asked for its whole size again on a drive it had nearly
   filled. 0 when `want` is unknown. */
static long long fetch_room_need(const char *part, long long want, int archive) {
    struct stat st;
    long long had = 0;
    if (want <= 0) return 0;
    if (part && stat(part, &st) == 0 && S_ISREG(st.st_mode) && (long long)st.st_size < want)
        had = (long long)st.st_size;
    return (archive ? want * 3 : want) - had;
}

static void *p4_dlj_thread(void *arg) {
    (void)arg;
    /* `purpose` is accepted by the route and recorded, so the page sends one request shape to
       either console - but this console has no backup service to name, so there is only one
       sentence to say and the thread does not read it. */
    char url[1300], part[700], final[700], want[72], name[200], rtag[120], pmf[200];
    int clean, apply, want_restart;
    char err[260] = {0};
    pthread_mutex_lock(&g_dlj_lock);
    snprintf(url, sizeof(url), "%s", g_dlj.path);        /* path carried the url in; see the route */
    snprintf(part, sizeof(part), "%s.part", g_dlj.final);
    snprintf(final, sizeof(final), "%s", g_dlj.final);
    snprintf(want, sizeof(want), "%s", g_dlj.digest);
    snprintf(name, sizeof(name), "%s", g_dlj.name);
    snprintf(rtag, sizeof(rtag), "%s", g_dlj.tag);
    snprintf(pmf, sizeof(pmf), "%s", g_dlj.pm_file);
    clean = g_dlj.stem_clean;
    apply = g_dlj.apply;
    want_restart = g_dlj.want_restart;
    int ar_want = g_dlj.archive;
    char ar_root[400], ar_tid[32], ar_data[400], ar_tag[120];
    snprintf(ar_tag, sizeof(ar_tag), "%s", g_dlj.tag);
    snprintf(ar_root, sizeof(ar_root), "%s", g_dlj.ar_root);
    snprintf(ar_tid, sizeof(ar_tid), "%s", g_dlj.ar_tid);
    snprintf(ar_data, sizeof(ar_data), "%s", g_dlj.ar_data);
    snprintf(g_dlj.path, sizeof(g_dlj.path), "%s", part);
    pthread_mutex_unlock(&g_dlj_lock);

    /* ANOTHER PROJECT'S COPY IN GOLDHEN'S FOLDER ENDS THE JOB BEFORE A BYTE IS FETCHED (D2) */
    if (p4_dlj_refused_before(url, final, pmf, apply, ar_want)) goto finish;

    dlj_say("downloading", "Downloading");
    dlj_step("download", "doing", "");
    /* ONLY THE PART NOTED FOR THIS FILE FROM THIS ADDRESS IS PICKED UP (4.0.4); any other is started over, and
       this job's part is noted before a byte comes, so a console that goes down under it still knows it */
    int noted = p4_part_take(part, url);
    int rc = https_download(url, part, err, sizeof(err));
    if (rc != 0) {
        /* A DOWNLOAD THAT DID NOT FINISH SAYS WHY IN WORDS A PERSON CAN READ, as the PS5's dl_worker
           does. This sentence is the step's, the job's msg and A1's `err`, which every PC's mirror of
           the job shows. The transport's words are kept, made plain first (pms_plain_words, shared
           with the PS5): a raw code ("send=0x8095f006", as the lane wrote it before 3.99.5) or a
           path tells the person reading the row nothing. The raw words go to the log whole, for
           whoever has to find out why. */
        char plain[260], m[340];
        ilog("fetch: the download did not finish: %s", err[0] ? err : (rc == -2 ? "canceled" : "no reason given"));
        pms_plain_words(err, plain, sizeof(plain));
        snprintf(m, sizeof(m), "The download did not finish (%s).",
                 plain[0] ? plain : (rc == -2 ? "canceled" : "unknown"));
        if (!noted || !p4_dl_part_keeps(rc, err)) p4_part_drop(part);   /* else the road broke: the next press picks it up */
        dlj_step("download", "error", rc == -2 ? "Canceled" : m);
        dlj_end(rc == -2 ? "idle" : "error", m, rc == -2 ? "" : "failed");
        goto finish;
    }
    /* IS IT THE FILE WE WERE PROMISED? Checked while it is still the .part, so a file that is not
       what the release described never reaches the name something would run. */
    if (want[0]) {
        char got[72] = {0};
        dlj_say("downloading", "Checking the download");
        if (sha256_file(part, got, sizeof(got)) != 0 || strcasecmp(got, want)) {
            ilog("fetch: %s does not match the release's sha256", final);
            p4_part_drop(part);
            dlj_step("download", "error", "The download does not match what the project published");
            dlj_end("error", "The download does not match what the project published - it was not "
                             "kept.", "failed");
            goto finish;
        }
    }
    if (clean) dl_drop_same_stem(final);
    unlink(final);                     /* rename-onto-existing does not replace on this console */
    if (rename(part, final) != 0) {
        /* whole, and noted: the next press finds every byte there (4.0.4) */
        if (!noted) p4_kept_write(part, url);
        dlj_step("download", "error", "The file could not be put in place");
        dlj_end("error", "Downloaded, but the file could not be put in place.", "failed");
        goto finish;
    }
    p4_part_drop(NULL);                /* in place under its own name: there is no part left to pick up */
    pthread_mutex_lock(&g_dlj_lock);
    snprintf(g_dlj.path, sizeof(g_dlj.path), "%s", final);
    pthread_mutex_unlock(&g_dlj_lock);
    dlj_step("download", "done", "");
    /* A PAYLOAD (3.99.5, B2): no archive, and the page named GoldHEN's copy (pm=) or asked for the
       apply steps (apply=1, which names the copy after the file). Its note, its journal line and
       its GoldHEN copy describe one set of bytes: the release's verified digest, or the file
       hashed now - a payload is small, and fp_put/fp_sha_now remember it so /api/payloads does not
       hash it again. Anything else (a package, an archive) is not hashed here: it can be a GB. */
    if (ar_want) pmf[0] = 0;
    else if (!pmf[0] && apply && path_ext_is(final, ".elf")) snprintf(pmf, sizeof(pmf), "%s", p4_base(final));
    int payload = !ar_want && pmf[0];
    char fsha[65] = {0};
    if (want[0] && pms_hex64_ok(want)) pms_hex64_copy(want, 64, fsha);
    if (payload) {
        if (fsha[0]) fp_put(final, fsha);
        else if (fp_sha_now(final, fsha) != 0) fsha[0] = 0;
    }
    if (!ar_want) {
        /* A v2 NOTE BESIDE THE FILE (CONTRACT B1/B2): tag, the sha of these bytes, by=console. Old
           readers still take line 1. An archive's note goes beside what it held instead. */
        char ndir[700], nbase[300], note[PMS_NOTE_MAX + 1];
        snprintf(ndir, sizeof(ndir), "%s", final);
        char *nsl = strrchr(ndir, '/');
        /* NOTHING TO SAY, NOTHING WRITTEN: with neither a tag nor a sha the note would name nothing,
           and it would replace the one this stem already has. */
        if (nsl && (rtag[0] || fsha[0])) {
            *nsl = 0;
            snprintf(nbase, sizeof(nbase), "%s", nsl + 1);
            /* by=console SAYS "A CATALOGUED DELIVERY" FOR A RAW .bin (CONTRACT E5): p4_raw_bin_known
               runs one on that word. This job is a GET with any url, so a raw .bin's note carries it
               only when the url is the catalogue's repo for that .bin (p4_bin_catalogued); any other
               raw .bin is noted with its tag and sha and nobody's word - placed, never run on it. */
            const char *nby = "console";
            if (path_ext_is(final, ".bin") && p4_file_elf_kind(final, NULL) == PMS_ELF_NONE &&
                !p4_bin_catalogued(url, nbase))
                nby = NULL;
            if (pms_note_format(note, sizeof(note), rtag, fsha, nby,
                                (long long)time(NULL), NULL, NULL) > 0)
                dl_take_note(ndir, nbase, note);
        }
        /* AND THE JOURNAL (B3), for a payload: which release this sha is, so the console names its
           bytes with no PC. */
        if (payload && fsha[0] && rtag[0]) {
            char jstem[128];
            p4_stem(p4_base(final), jstem, sizeof(jstem));
            journal_add(fsha, jstem, "console", (long long)time(NULL), rtag);
        }
        if (payload) dlj_step("note", "done", "");
    }
    ilog("fetch: delivered %s", final);
    /* AND GOLDHEN GETS ITS COPY. After the rename and after the note, never from the .part: a
       half-written ELF that GoldHEN then loads is a crash with no explanation. Under the staging
       lock, by sha, into the stem's primary copy (A1.1, B4), with the A5 inference first. */
    int staged_ok = 0, idr = 0;
    char pstem_out[128] = {0};
    if (pmf[0]) {
        char pstem[128];
        p4_stem(pmf, pstem, sizeof(pstem));
        int prc = p4_publish_keep_ran(final, pmf, fsha[0] ? fsha : NULL, pstem, 0);
        if (prc == P4_ERR_OTHER_PROJECT || prc == P4_ERR_UNPROVEN) {
            /* ANOTHER PROJECT'S COPY IS KEPT (D2, THE BACKSTOP): the download stays in our own folder,
               which follows what was delivered, and the step says why; the job ends `downloaded` with
               the refusal's word in `why` - the PS5's words for the same event */
            idr = prc;
            ilog("fetch: GoldHEN's copy of %s was kept - %s", pmf, p4_identity_word(prc));
            p4_dlj_kept_step(prc, pstem);
        } else if (prc != 0) {
            ilog("fetch: could not refresh GoldHEN's copy of %s", pmf);
            dlj_step("stage", "error", "The copy in /data/payloads was not replaced");
        } else {
            char prim[256];
            gh_slot_name(pstem, pmf, prim, sizeof(prim));
            pthread_mutex_lock(&g_dlj_lock);
            snprintf(g_dlj.staged, sizeof(g_dlj.staged), "%s/%s", GH_PAYLOAD_DIR, prim);
            snprintf(g_dlj.sha, sizeof(g_dlj.sha), "%s", fsha);
            pthread_mutex_unlock(&g_dlj_lock);
            dlj_step("stage", "done", "");
            staged_ok = 1;
        }
        snprintf(pstem_out, sizeof(pstem_out), "%s", pstem);
    }
    /* AND IF IT IS AN ARCHIVE, THE JOB IS NOT OVER. Opening it is the rest of the same job, so
       the owner watches one progress bar and ends up with an installed emulator. It writes its
       own state and its own sentence either way. */
    if (ar_want) {
        static arinst_t r;
        dlj_say("installing", "Unpacking");
        dlj_step("unpack", "doing", "");
        int arc = archive_install(final, ar_root, ar_tid, ar_data, &r, dlj_progress_files);
        if (arc != 0) {
            dlj_step("unpack", "error", r.why[0] ? r.why : "That archive could not be opened");
            dlj_end("error", r.why[0] ? r.why : "That archive could not be opened on this console.",
                    "failed");
            ilog("archive: %s failed (%d) %s", final, arc, r.why);
            goto finish;
        }
        /* WRITE DOWN WHICH RELEASE THIS APP FOLDER NOW IS, before the archive goes - beside the
           FOLDER, not beside the archive, which is deleted on the next line and would take the
           note with it. See the same block in ps5-app/onconsole/server.c for the measurement
           that produced this. */
        if (r.placed[0] && r.tid[0] && ar_tag[0]) {
            /* OUR FOLDER, NOT THE WATCH FOLDER - see the same block in the PS5's server.c. A v2
               TAKEN note: tag, the archive's sha when it was checked, by=console. */
            char anote[PMS_NOTE_MAX + 1];
            if (pms_note_format(anote, sizeof(anote), ar_tag, want, "console",
                                (long long)time(NULL), NULL, NULL) > 0) {
                mkparents(TAKEN_DIR "/x");
                mkdir(TAKEN_DIR, 0777);
                dl_take_note(TAKEN_DIR, r.tid, anote);
            }
        }
        /* THE RELEASE NOTE BESIDE THE EXTRACTED PKG (3.99.5, CONTRACT B2 MUST). An archive holding a
           .pkg is installed from r.pkg, so the note sits beside THAT file - not beside the zip that
           is deleted on the next line and would take the note with it - and the package is named
           by its release (the archive's digest is the release asset's) instead of offered again. */
        else if (r.pkg[0] && ar_tag[0]) {
            char pdir[1200], pnote[PMS_NOTE_MAX + 1];
            snprintf(pdir, sizeof(pdir), "%s", r.pkg);
            char *psl = strrchr(pdir, '/');
            if (psl && pms_note_format(pnote, sizeof(pnote), ar_tag, want, "console",
                                       (long long)time(NULL), NULL, NULL) > 0) {
                *psl = 0;
                dl_take_note(pdir, psl + 1, pnote);
            }
        }
        /* THE ARCHIVE GOES: it is the biggest file on the console at this point and everything
           inside it that matters is now on disk under its own name. */
        unlink(final);
        pthread_mutex_lock(&g_dlj_lock);
        snprintf(g_dlj.path, sizeof(g_dlj.path), "%s", r.pkg[0] ? r.pkg : r.placed);
        pthread_mutex_unlock(&g_dlj_lock);
        dlj_step("unpack", "done", "");
        dlj_end("done", r.pkg[0] ? "Unpacked - the package is ready to install"
                                 : (r.why[0] ? r.why : "Installed"),
                r.pkg[0] ? "downloaded" : "installed");
        ilog("archive: %s -> %s (%lld files, %lld MB)", final,
             r.pkg[0] ? r.pkg : r.placed, r.files, r.bytes >> 20);
        notifyf("%s is on your console", r.tid[0] ? r.tid : (name[0] ? name : "Your download"));
        goto finish;
    }
    {
        /* WHAT IT DID AND WHAT IS LEFT (D1/D2): a payload put into GoldHEN's folder is "staged" and
           starts from its tile (`idle` - nothing here autoloads); a restart was asked for and this
           console cannot stop a payload, so the step says so and `next` says what will switch it. */
        char next[24] = {0};
        const char *outcome = (payload && staged_ok) ? "staged" : "downloaded";
        if (payload && staged_ok) {
            if (want_restart)
                dlj_step("restart", "skipped",
                         "This console cannot stop a payload - the new copy starts when the console restarts");
            p4_next_for(pstem_out, next, sizeof(next));
        }
        pthread_mutex_lock(&g_dlj_lock);
        snprintf(g_dlj.next, sizeof(g_dlj.next), "%s", next);
        snprintf(g_dlj.staged_how, sizeof(g_dlj.staged_how), "%s", (payload && staged_ok) ? "idle" : "");
        if (idr) {
            /* KEPT BY THE CHOKE POINT AFTER THE DOWNLOAD (D2): `downloaded`, with whose copy GoldHEN's
               folder kept in `why` and the sentence in the stage step - exactly the PS5's job. Nothing
               was staged, so no restart is said either. */
            snprintf(g_dlj.why, sizeof(g_dlj.why), "%s", p4_identity_word(idr));
        } else if (want_restart) {
            snprintf(g_dlj.restart, sizeof(g_dlj.restart), "unsupported");
            snprintf(g_dlj.why, sizeof(g_dlj.why), "ps4-cannot-stop");
        }
        pthread_mutex_unlock(&g_dlj_lock);
        dlj_end("done", "Downloaded", outcome);
    }
    notifyf("%s is on your console", name[0] ? name : "Your download");
finish:
    pthread_mutex_lock(&g_dlj_lock);
    g_dlj.active = 0;
    if (!g_dlj.ended) g_dlj.ended = (long long)time(NULL);
    pthread_mutex_unlock(&g_dlj_lock);
    pl_gen_bump();
    return NULL;
}


/* Defined further down, beside the cache it guards. Declared here because the cheat routes need a
   title's installed version and they are wired in above it. */
static int console_titles_cached(ps4_title_t *out, int max);

/* The installed version of a title, from the console's own app.db. cheat_pick_file() needs it to
   choose between several files for one game, and an empty answer is fine - it then picks the best
   it has and says so in `reason`. */
static void installed_ver_for(const char *tid, char *out, size_t outsz) {
    if (outsz) out[0] = 0;
    ps4_title_t *rows = (ps4_title_t *)calloc(MAX_TITLES, sizeof(ps4_title_t));
    if (!rows) return;
    int n = console_titles_cached(rows, MAX_TITLES);
    for (int i = 0; i < n; i++)
        if (!strcmp(rows[i].tid, tid)) { snprintf(out, outsz, "%s", rows[i].ver); break; }
    free(rows);
}

/* Does the library hold anything at all for this title - a cheat file for any version, or a game
   patch? Either one needs the helper, because both are written into the running game. Defined here
   rather than beside the rest of autoarm because it needs installed_ver_for, cheat_pick_file and
   patch_file_for, none of which exist that early in this file. */
static int title_wants_agent(const char *tid) {
    char iver[48] = {0};
    installed_ver_for(tid, iver, sizeof(iver));
    char pick[600]; const char *why = "none";
    (void)cheat_pick_file(tid, iver, pick, sizeof(pick), &why);
    if (pick[0]) return 1;
    char pf[600] = {0};
    return patch_file_for(tid, pf, sizeof(pf)) == 0;
}

/* DECIDE AND APPLY: the helper is listed for exactly those installed titles the library has something
 * for, and for no others. Cheap and exact - both halves are facts we already hold.
 *
 * Measured on this console: 14 installed titles, 5 with cheats. So this writes five small [TID]
 * sections and a game with nothing never loads our module at all, which is strictly better than the
 * blanket [default] form.
 *
 * Returns the number of titles armed, or -1 if the list could not be written. Writes nothing when the
 * result would be identical to what is already there, so this is safe to call on every boot and after
 * every library change.
 */
static int agent_autoarm_reconcile(void) {
    if (!autoarm_enabled()) return 0;
    autoarm_seed_skip();

    ps4_title_t *rows = (ps4_title_t *)calloc(MAX_TITLES, sizeof(ps4_title_t));
    if (!rows) return -1;
    int n = console_titles_cached(rows, MAX_TITLES);

    /* A LOCAL, NOT A STATIC. 64 x 16 is one kilobyte, and a function-local static is shared by
       every thread in the function - the watcher and /api/cheat/rescan both reach this. */
    char wanted[AUTOARM_MAX][16];
    int nw = 0;
    for (int i = 0; i < n && nw < AUTOARM_MAX; i++) {
        const char *tid = rows[i].tid;
        if (!tid[0]) continue;
        /* A title id and nothing else can become a section header. */
        int ok = 1;
        for (const char *c = tid; *c; c++)
            if (!((*c >= 'A' && *c <= 'Z') || (*c >= 'a' && *c <= 'z') ||
                  (*c >= '0' && *c <= '9'))) { ok = 0; break; }
        if (!ok) continue;
        if (autoarm_skipped(tid)) continue;
        if (!title_wants_agent(tid)) continue;
        int dup = 0;
        for (int k = 0; k < nw; k++) if (!strcmp(wanted[k], tid)) { dup = 1; break; }
        if (!dup) snprintf(wanted[nw++], sizeof(wanted[0]), "%s", tid);
    }
    free(rows);

    /* The module has to be on the console before it is listed - listing a file that is not there is
       harmless but pointless, and this is also what refreshes it after the shop is rebuilt. */
    if (nw && agent_deploy() != 0) return -1;

    int armed = 0;
    if (agent_autoarm_apply((const char (*)[16])wanted, nw, &armed) != 0) return -1;
    /* Our own message replaces GoldHEN's gold banner whenever anything of ours is listed. */
    (void)gh_set_load_notification(armed ? 0 : 1);
    return armed;
}

/* WHICH FILE DOES THIS REQUEST MEAN? Without a version, the installed one - which is what
   mods_file_for has always answered. With a version, THAT version's file, and if the library has no
   file for exactly that version the request is REFUSED rather than quietly served from another one.
   The refusal is the whole point: a mod is applied by its INDEX into the file the panel listed, so
   serving a different file under the same index applies a different cheat and reports success under
   the wrong name. Returns 0 resolved, -1 nothing at all, -2 nothing for that exact version. */
static int mods_file_for(const char *tid, char *out, size_t outsz);

static int mods_file_for_req(const char *tid, const char *want_ver, char *out, size_t outsz) {
    if (outsz) out[0] = 0;
    if (!want_ver || !want_ver[0]) return mods_file_for(tid, out, outsz);
    const char *why = "none";
    int exact = cheat_pick_file(tid, want_ver, out, outsz, &why);
    if (!out[0]) return -1;
    if (!exact) { if (outsz) out[0] = 0; return -2; }
    return 0;
}

/* Which cheat file would we use for this title? Same two steps as the PS5's mods_file_for(). */
static int mods_file_for(const char *tid, char *out, size_t outsz) {
    char iver[48] = {0};
    installed_ver_for(tid, iver, sizeof(iver));
    const char *why = "none";
    cheat_pick_file(tid, iver, out, outsz, &why);
    return out[0] ? 0 : -1;
}

/* ---- WHY THERE IS NO "START A GAME" HERE ------------------------------------------------------
 * It was written and then taken out again, because it cannot be done from this payload on this
 * firmware. Measured with /api/engine/symprobe against all five libraries this payload loads:
 *
 *     sceLncUtilLaunchApp              false      <- the only one with a real signature
 *     sceLncUtilGetAppStatus           false
 *     sceSystemServiceLaunchApp        true       <- declared `void f()`: no arguments, no shape
 *     sceSystemServiceKillApp          true       <- typed, but three of its four ints are unnamed
 *     sceUserServiceGetForegroundUser  true
 *     sceSystemServiceGetAppIdOfBigApp true
 *
 * The toolchain declares sceLncUtilLaunchApp in full - (const char *title_id, const char *argv[],
 * LncAppParam *param) - and there is no libSceLncUtil.sprx to resolve it from: /system/common/lib
 * has 439 entries and /system/priv/lib has 23, both listed from the console, and it is in neither.
 * Its exports live inside ShellCore.
 *
 * sceSystemServiceLaunchApp resolves, and using it would mean inventing its arguments - the same
 * shape as sceSystemServiceLaunchWebBrowser, which ps4-app/tile-pkg/pms/main.c already carries a
 * comment about. This project crashed a console once by inferring a call it had not read, and the
 * rule that came out of that has no exceptions. sceSystemServiceKillApp fails the same test from
 * the other side: typed, but three of its four integers have no documented meaning, so there would
 * be no honest way to close what we had opened.
 *
 * The consequence is worth stating plainly rather than leaving implicit: the last step of the PS4
 * cheat chain - a cheat actually landing in a running game - is verified by somebody starting a
 * game, and nothing here can stand in for that.
 */

/* The PS5's patch_action_json, written against this payload's row type. Everything it actually
   does lives in patch_apply/patch_revert, which ARE shared; this only gathers the answer. */
static void ps4_patch_action_json(const char *tid, int index, int force, int dry, int is_revert,
                                  char *out, size_t outsz) {
    char iver[48] = {0};
    installed_ver_for(tid, iver, sizeof(iver));

    /* DOES THIS TITLE HAVE A PATCH FILE AT ALL - asked FIRST. Asking "is the game running" first
       told an owner to launch a game in order to be refused for a completely different reason,
       which is a wrong answer dressed as a helpful one. */
    char pfile[600] = {0};
    if (patch_file_for(tid, pfile, sizeof(pfile)) != 0) {
        snprintf(out, outsz,
                 "{\"ok\":false,\"error\":\"no_patch_file\",\"title_id\":\"%s\","
                 "\"message\":\"There is no game patch file for this title on the console.\"}",
                 tid);
        return;
    }

    /* THE VERSION GATE, which the PS5 has had from the start and this did not. A game patch is a
       list of byte offsets into one exact build of a game; applied to another build those offsets
       point at unrelated code. The expect-gate below refuses most of it, but "most" is not a thing
       to rely on inside a running game. force=1 is still honoured - that is what it is for. */
    char aver[32] = {0}, pname[160] = {0};
    patch_meta_attr(tid, index, "AppVer", aver, sizeof(aver));
    patch_meta_attr(tid, index, "Name", pname, sizeof(pname));
    if (!is_revert && !force && aver[0] && iver[0] && strcmp(aver, iver) != 0) {
        char ea[64], eb[64];
        json_escape(aver, ea, sizeof(ea));
        json_escape(iver, eb, sizeof(eb));
        snprintf(out, outsz,
                 "{\"ok\":false,\"error\":\"version_mismatch\",\"title_id\":\"%s\","
                 "\"app_ver\":\"%s\",\"installed_version\":\"%s\",\"message\":\"This patch "
                 "was written for version %s and version %s is installed.\"}",
                 tid, ea, eb, ea, eb);
        return;
    }

    char rtid[24] = {0};
    pid_t pid = 0; intptr_t base = 0;
    int live = (running_game(rtid, sizeof(rtid), &pid, &base) == 0 && !strcmp(rtid, tid));
    if (!live) {
        snprintf(out, outsz,
                 "{\"ok\":false,\"error\":\"game_not_running\",\"title_id\":\"%s\","
                 "\"message\":\"Launch the game first - a patch is written into its live "
                 "memory.\"}", tid);
        return;
    }
    /* 0x400000 is the PS4's no-ASLR load address and what every offset in the library is relative
       to. The agent reports the real one and that is what is used; this only covers an agent that
       answered without a base, where guessing nothing would mean writing to offset-from-zero. */
    if (!base) base = (intptr_t)PATCH_NO_ASLR;

    char detail[400] = {0};
    int rc = is_revert ? patch_revert(tid, index, iver, pid, base, detail, sizeof(detail))
                       : patch_apply(tid, index, iver, pid, base, force, dry, detail, sizeof(detail));
    if (!dry) patch_result_toast(pname[0] ? pname : "Game patch", is_revert, rc, detail, tid);

    /* The same keys the PS5 answers with, because the panel reads them by name and a missing key
       is a blank line in the UI, not an error anybody can see. */
    int partial = 0, written = 0, failed = 0;
    {
        const char *w = strstr(detail, "written=");
        const char *f = strstr(detail, "failed=");
        if (w) written = atoi(w + 8);
        if (f) failed = atoi(f + 7);
        partial = (written > 0 && failed > 0);
    }
    char ed[800], en[400], ea2[64], eb2[64];
    json_escape(detail, ed, sizeof(ed));
    json_escape(pname, en, sizeof(en));
    json_escape(aver, ea2, sizeof(ea2));
    json_escape(iver, eb2, sizeof(eb2));
    const char *msg = rc >= 0
        ? (partial ? "The patch was only partly applied." : (is_revert ? "Patch reverted."
                                                                       : "Patch applied."))
        : "The console refused this patch.";
    snprintf(out, outsz,
             "{\"ok\":%s,\"rc\":%d,\"index\":%d,\"title_id\":\"%s\",\"name\":\"%s\","
             "\"app_ver\":\"%s\",\"installed_version\":\"%s\",\"revert\":%s,\"dry\":%s,"
             "\"partial\":%s,\"pid\":%d,\"base\":\"0x%llx\",\"detail\":\"%s\","
             "\"message\":\"%s\"}",
             rc >= 0 ? "true" : "false", rc, index, tid, en, ea2, eb2,
             is_revert ? "true" : "false", dry ? "true" : "false",
             partial ? "true" : "false",
             (int)pid, (unsigned long long)base, ed, msg);
}




static void bgft_bootstrap(void) {
    static const char *LIBS[] = {
        "/system/common/lib/libSceBgft.sprx",
        "/system/common/lib/libSceAppInstUtil.sprx",
        "/system/common/lib/libSceUserService.sprx",
        "/system/common/lib/libSceSystemService.sprx",
        /* MEASURED BY /api/engine/proclist, which came back have_getappinfo:false on a console
           that plainly has the call. sceKernelGetAppInfo lives in libkernel, which was never in
           this list - and RTLD_DEFAULT does not reach it, exactly as it did not reach a single
           BGFT symbol when this file was first written. Same lesson, second library. */
        "/system/common/lib/libkernel.sprx",
        NULL
    };
    for (int i = 0; LIBS[i]; i++) {
        int mres = 0;
        sceKernelLoadStartModule(LIBS[i], 0, 0, 0, 0, &mres);
        void *h = dlopen(LIBS[i], RTLD_LAZY | RTLD_GLOBAL);
        if (h && g_dl_n < DL_MAX) g_dl[g_dl_n++] = h;
    }
    bgft_init_fn     = (pfn_bgft_init_t)      dlsym_any("sceBgftServiceIntInit");
    bgft_register_fn = (pfn_bgft_register_t)  dlsym_any("sceBgftServiceIntDebugDownloadRegisterPkg");
    bgft_start_fn    = (pfn_bgft_start_t)     dlsym_any("sceBgftServiceIntDownloadStartTask");
    bgft_stop_fn     = (pfn_bgft_stop_t)      dlsym_any("sceBgftServiceIntDownloadStopTask");
    bgft_unreg_fn    = (pfn_bgft_unregister_t)dlsym_any("sceBgftServiceIntDownloadUnregisterTask");
    bgft_progress_fn = (pfn_bgft_progress_t)  dlsym_any("sceBgftServiceIntDownloadGetProgress");
    ai_tid_from_pkg_fn   = (pfn_ai_tid_from_pkg_t)  dlsym_any("sceAppInstUtilGetTitleIdFromPkg");
    ai_exists_fn         = (pfn_ai_exists_t)        dlsym_any("sceAppInstUtilAppExists");
    ai_prep_overwrite_fn = (pfn_ai_prep_overwrite_t)dlsym_any("sceAppInstUtilAppPrepareOverwritePkg");
    ai_install_pkg_fn    = (pfn_ai_install_pkg_t)   dlsym_any("sceAppInstUtilAppInstallPkg");
    ai_progress_info_fn  = (pfn_ai_progress_info_t) dlsym_any("sceAppInstUtilGetInstallProgressInfo");
    ai_is_installing_fn  = (pfn_ai_is_installing_t) dlsym_any("sceAppInstUtilAppIsInInstalling");

    sceUserServiceInitialize(NULL);
    int air = sceAppInstUtilInitialize();

    if (!bgft_init_fn || !bgft_register_fn || !bgft_start_fn) {
        ilog("install: BGFT is incomplete on this firmware (init=%p reg=%p start=%p) - installs refused",
             (void *)bgft_init_fn, (void *)bgft_register_fn, (void *)bgft_start_fn);
        return;
    }
    g_bgft_heap = malloc(BGFT_HEAP_SIZE);
    if (!g_bgft_heap) { ilog("install: no memory for the BGFT heap"); return; }
    memset(g_bgft_heap, 0, BGFT_HEAP_SIZE);
    OrbisBgftInitParams p;
    memset(&p, 0, sizeof(p));
    p.heap = g_bgft_heap;
    p.heapSize = BGFT_HEAP_SIZE;
    int rc = bgft_init_fn(&p);
    /* A NON-ZERO INIT IS NORMAL ON A RELOAD. GoldHEN injects every payload into the SAME host
       process, so when this build replaces a previous one the service is already initialised and
       init answers 0x80990001 - measured, first load rc=0 and the very next load rc=0x80990001.
       Refusing installs on that would mean the shop only ever worked until its first update.
       So we stay ready and record the code; if the service really were unusable, the register call
       below is where it shows up, with a message that says so. */
    g_bgft_ready = 1;
    if (rc == 0)
        ilog("install: BGFT ready (init rc=0, AppInstUtil rc=0x%08X)", (unsigned)air);
    else {
        /* GIVE THE HEAP BACK WHEN THE SERVICE DID NOT TAKE IT.
           A non-zero init means BGFT was already initialised by an earlier load of this payload,
           and it is still using THAT load's heap - so the megabyte just allocated here is dead
           weight that is never freed, in a SHARED system daemon, once per reload.
           Measured after roughly fifteen reloads in one session: /api/library began answering
           "out of memory" because a 256 KB allocation for the library JSON could no longer be
           satisfied, and a BGFT register failed with 0x8099002C. The payload image and its threads
           from each reload cannot be reclaimed from inside - a console restart is the only cure for
           those - but this part is ours to not waste. */
        free(g_bgft_heap);
        g_bgft_heap = NULL;
        ilog("install: BGFT already initialised in this process (init rc=0x%08X, AppInstUtil rc=0x%08X) "
             "- continuing, and the spare heap was given back", (unsigned)rc, (unsigned)air);
    }
}

/* A PS4 PKG's content id sits at 0x40 in the header. We only need it to name the BGFT task. */
static int pkg_content_id_from_url_name(const char *name, char *out, size_t outsz) {
    /* The companion puts the content id in the file name when it knows it; otherwise the title id
       is enough for BGFT to accept the task. Pull a CUSAxxxxx out of whatever we were given. */
    const char *p = name;
    while (*p) {
        if ((p[0] == 'C' && p[1] == 'U' && p[2] == 'S' && p[3] == 'A') ||
            (p[0] == 'N' && p[1] == 'P' && p[2] == 'X' && p[3] == 'S')) {
            int digits = 1;
            for (int i = 4; i < 9; i++) if (p[i] < '0' || p[i] > '9') { digits = 0; break; }
            if (digits) { snprintf(out, outsz, "%.9s", p); return 1; }
        }
        p++;
    }
    out[0] = 0;
    return 0;
}

/* ------------------------------------------------- not leaving tasks behind
 *
 * BGFT keeps one directory per registered task under /user/bgft/task and that table is NOT
 * unlimited. After a handful of test installs on this console every new register started coming
 * back 0x80990086 while the directories of those dead tasks were still sitting there - which was
 * read as a full table and is not (see bgft_sweep_ours): a task only
 * disappears when somebody unregisters it, so a shop that does not clean up after itself ends up
 * unable to install anything at all - including the packages it installed fine an hour earlier.
 *
 * Two halves, because one is not enough on its own:
 *   - going forward, a job that reaches a terminal state releases its own task (bgft_release);
 *   - for anything already stranded, we sweep. A payload reload loses the ids we were holding, and
 *     an install interrupted by a crash or a power cut leaves a task nobody remembers, so the ids
 *     have to be recovered from the console rather than from memory.
 *
 * WHICH TASKS ARE OURS. BGFT writes the task record as plain text inside d0.pdb, download url and
 * all. Every install we start is plain http on one of two routes we own - /library/ on a companion,
 * or /pkgfile/ on this console itself - and a real PlayStation Store task is https on a Sony host.
 * Both halves must match before we touch anything, so the tasks this PS4 already had from the
 * user's own store downloads are left exactly as they are. Requiring http alone would not be
 * enough: this console's own firmware-update task is plain http too, and carries neither route.
 *
 * BOTH ROUTES, NOT JUST /library/. The first version of this matched only the companion route, so a
 * task left behind by an install from the console's own storage was invisible to the sweep and sat
 * in the table forever - the exact leak this function exists to clear.
 *
 * We never sweep the job we are currently following either; the install route refuses to start a
 * second job while one is live, so at sweep time ours is the only one that can be running.
 */
#define BGFT_TASK_ROOT "/user/bgft/task"

static int bgft_task_is_ours(const char *dir) {
    char p[320];
    snprintf(p, sizeof(p), "%s/%s/d0.pdb", BGFT_TASK_ROOT, dir);
    long n = 0;
    char *b = slurp(p, &n);
    if (!b) return 0;
    /* The record is binary with NUL-terminated strings in it, so this walks the bytes rather than
       treating the buffer as one string - a strstr would stop at the first NUL. */
    int ours = 0;
    for (long i = 0; i + 7 <= n && !ours; i++) {
        if (memcmp(b + i, "http://", 7)) continue;
        for (long j = i + 7; j < n && b[j]; j++) {
            if (j + 9 <= n && !memcmp(b + j, "/library/", 9)) { ours = 1; break; }
            if (j + 9 <= n && !memcmp(b + j, "/pkgfile/", 9)) { ours = 1; break; }
        }
    }
    free(b);
    return ours;
}

/* The title id a task names, read out of the content id inside its own record. "" if not found.

   A content id is fixed-shape - six characters, '-', a nine-character title id, '_', two digits,
   '-' - so it can be recognised in a binary record by its punctuation without knowing the format.
   This walks bytes rather than using strstr, for the same reason bgft_task_is_ours does: the
   record is full of NULs. */
static void bgft_task_title(const char *dir, char *out, size_t outsz) {
    out[0] = 0;
    char p[320];
    snprintf(p, sizeof(p), "%s/%s/d0.pdb", BGFT_TASK_ROOT, dir);
    long n = 0;
    char *b = slurp(p, &n);
    if (!b) return;
    for (long i = 0; i + 20 <= n; i++) {
        if (b[i + 6] != '-' || b[i + 16] != '_' || b[i + 19] != '-') continue;
        int ok = 1;
        for (int k = 0; k < 19 && ok; k++) {
            unsigned char c = (unsigned char)b[i + k];
            if (c < '!' || c > '~') ok = 0;
        }
        if (!ok) continue;
        snprintf(out, outsz, "%.9s", b + i + 7);
        break;
    }
    free(b);
}

/* Stop and unregister one task. Stop first: unregistering a task that is still transferring is
   how you get a half-written package left on the drive. Both codes are ignored on purpose - a
   task that is already stopped answers non-zero and that is a success for our purposes. */
/* Defined further down with the other title-id helpers; needed here so an install can release the
   tasks of the title it is about to replace. */
static void tid_from_cid(const char *cid, char *out, size_t outsz);

static void bgft_release(OrbisBgftTaskId task) {
    if (task == BGFT_INVALID_TASK_ID) return;
    if (bgft_stop_fn)  bgft_stop_fn(task);
    if (bgft_unreg_fn) bgft_unreg_fn(task);
}

/* Free stranded tasks of ours. `keep` is the live job's task, or BGFT_INVALID_TASK_ID.
   Returns how many were released.
 *
 * A FINISHED TASK IS THE TITLE'S LAUNCH TICKET. THIS IS THE WHOLE REASON THE ICON NEVER OPENED.
 *
 * Measured on 13.52. Pressing an installed title made ShellCore call sceBgftNotifyGameWillStart,
 * BGFT answered `[BGFT] ERROR: [3568] task not found. (PKGM00001)`, that call returned 0x80990019,
 * and ShellCore unmounted the package it had ALREADY MOUNTED SUCCESSFULLY and refused to start it -
 * CE-32930-7 on screen. Leaving one task registered for the title and pressing again:
 *
 *     [BGFT] [606] GameWillStart(PKGM00001, 2) start
 *     [BGFT] [576] task(00000075) PKGM00001            <- found instead of "task not found"
 *     [Syscore App] createApp PKGM00001
 *     EXEC /app0/eboot.bin [user]
 *
 * It launched. So this sweep - written to stop the table filling up, which is a real measured
 * problem - was also quietly making every title it had installed unlaunchable, games included.
 *
 * The rule: a task whose title actually has an app.pkg on disk is KEPT - that is its launch ticket.
 * Only tasks whose title installed nothing (failed, abandoned, orphaned by a payload reload) are
 * released here, because those are pure waste.
 *
 * WHAT DOES NOT HAPPEN HERE IS RECLAIMING UNDER "TABLE PRESSURE", because there is no measured
 * table pressure. This project believed for a long time that `/user/bgft/task` had about twelve
 * slots and that 0x80990086 meant it was full. klog says otherwise, in words:
 *
 *     [BGFT] ERROR: [2283] SCE_BGFT_ERROR_CONTENT_ALREADY_DOWNLOADING
 *
 * printed for the very register that answered 0x80990086. The conflict is PER CONTENT ID, not a
 * global count - which is also why releasing tasks always appeared to "make room": the task being
 * released was the one holding that content id. Measured since: registering worked fine with
 * thirteen directories in the table. So nothing is given up to make room, and no title loses its
 * place on the home screen so that another can install. See bgft_release_title(). */
static int bgft_sweep_ours(OrbisBgftTaskId keep) {
    if (!bgft_unreg_fn) return 0;
    DIR *d = opendir(BGFT_TASK_ROOT);
    if (!d) return 0;

    int freed = 0, kept = 0;
    struct dirent *e;
    while ((e = readdir(d))) {
        if (e->d_name[0] == '.') continue;
        /* the directory name is the task id in hex, which is how a task we no longer hold an id
           for is addressable at all */
        char *end = NULL;
        long id = strtol(e->d_name, &end, 16);
        if (!end || *end || id < 0 || id > 0x7fffffff) continue;
        if ((OrbisBgftTaskId)id == keep) continue;
        if (!bgft_task_is_ours(e->d_name)) continue;
        char tid[16];
        bgft_task_title(e->d_name, tid, sizeof(tid));
        if (tid[0] && installed_app_pkg(tid) > 0) { kept++; continue; }   /* its launch ticket */
        bgft_release((OrbisBgftTaskId)id);
        freed++;
    }
    closedir(d);
    if (freed)
        ilog("install: released %d task%s of ours that installed nothing%s",
             freed, freed == 1 ? "" : "s",
             kept ? " (kept the ones their titles need to open)" : "");
    return freed;
}

/* How many of our BGFT tasks name this title - i.e. does it still have a launch ticket?
 *
 * Needed because a title can be perfectly installed and still refuse to open. Measured after a
 * console restart: our app's app.pkg, app.pbm, app.json and app.xml were all present and byte-correct
 * and app.db listed it at 01.04, yet pressing the icon did nothing - because the task table had been
 * emptied of our tasks and ShellCore's sceBgftNotifyGameWillStart answers "task not found", which is
 * fatal (see bgft_sweep_ours). Bytes are not launchability. */
static int ticket_count_for(const char *tid) {
    if (!tid || !tid[0]) return 0;
    /* SAME REASON AS console_titles_cached: this reads every task's d0.pdb - a dozen small files -
       and /api/tile/status is polled. The count only changes when an install does something, and
       every one of those paths drops the cache. */
    static pthread_mutex_t lk = PTHREAD_MUTEX_INITIALIZER;
    static char  last_tid[16] = {0};
    static int   last_n = -1;
    static long long last_at = 0;
    pthread_mutex_lock(&lk);
    if (last_n >= 0 && !strcmp(last_tid, tid) && now_ms() - last_at < TITLES_TTL_MS) {
        int cached = last_n;
        pthread_mutex_unlock(&lk);
        return cached;
    }
    pthread_mutex_unlock(&lk);

    DIR *d = opendir(BGFT_TASK_ROOT);
    if (!d) return 0;
    int n = 0;
    struct dirent *e;
    while ((e = readdir(d))) {
        if (e->d_name[0] == '.') continue;
        char *end = NULL;
        long id = strtol(e->d_name, &end, 16);
        if (!end || *end || id < 0) continue;
        char t[16];
        bgft_task_title(e->d_name, t, sizeof(t));
        if (t[0] && !strcmp(t, tid)) n++;
    }
    closedir(d);
    pthread_mutex_lock(&lk);
    snprintf(last_tid, sizeof(last_tid), "%s", tid);
    last_n = n;
    last_at = now_ms();
    pthread_mutex_unlock(&lk);
    return n;
}

/* Release the tasks belonging to ONE title, which is what has to happen before that same title is
 * installed again.
 *
 * Keeping a finished task is what makes a title launchable, and it is also what makes BGFT refuse
 * to register the title a second time. Measured, updating our own app from 01.03 to 01.04 with its
 * ticket in place:
 *
 *     register failed rc=0x80990088
 *     [BGFT] ERROR: [2289] SCE_BGFT_ERROR_SAME_APPLICATION_ALREADY_INSTALLED
 *
 * Our register call carries a content id and a size, not a version, so BGFT cannot tell an update
 * from a pointless reinstall - it sees a task saying this application is already here and stops.
 * Every earlier update succeeded only because the old sweep had just deleted that task, which is
 * also what left the title unlaunchable afterwards.
 *
 * So the ticket for the title being installed goes, and nothing else does. It is about to be
 * replaced by the new install's own task, so nothing is lost even if the install then fails - and
 * no OTHER title pays for it. */
static int bgft_release_title(const char *tid) {
    if (!bgft_unreg_fn || !tid || !tid[0]) return 0;
    DIR *d = opendir(BGFT_TASK_ROOT);
    if (!d) return 0;
    int freed = 0;
    struct dirent *e;
    while ((e = readdir(d))) {
        if (e->d_name[0] == '.') continue;
        char *end = NULL;
        long id = strtol(e->d_name, &end, 16);
        if (!end || *end || id < 0 || id > 0x7fffffff) continue;
        if (!bgft_task_is_ours(e->d_name)) continue;
        char t[16];
        bgft_task_title(e->d_name, t, sizeof(t));
        if (strcmp(t, tid)) continue;
        bgft_release((OrbisBgftTaskId)id);
        freed++;
    }
    closedir(d);
    if (freed) {
        titles_cache_drop();
        ilog("install: %s is being installed again - released its %d old task%s first",
             tid, freed, freed == 1 ? "" : "s");
    }
    return freed;
}

/* Register + start one download-install. Returns 0 on success.
 *
 * `cid` is the package's CONTENT id (EP0786-CUSA02365_00-RIPTIDEGP2PS4001), not its title id, and
 * `size` is the real file size. Both come from the companion, which has already parsed the PKG
 * header - the console cannot read a header it has not downloaded yet. Passing a title id here
 * (which is what a filename gives you) is refused by the firmware with 0x80990008, and a zero
 * size is not enough for the task to be accepted either. */
static int bgft_install_url(const char *uri, const char *label, const char *cid, long long size,
                            const char *ptype, char *err, size_t errsz, OrbisBgftTaskId *out_task) {
    if (!g_bgft_ready) {
        snprintf(err, errsz, "This console cannot start installs - the background transfer service did not start");
        return -1;
    }
    int user_id = 0;
    if (sceUserServiceGetForegroundUser(&user_id) != 0 || user_id == 0)
        sceUserServiceGetInitialUser(&user_id);

    char fallback[16] = {0};
    if (!cid || !*cid) pkg_content_id_from_url_name(label && *label ? label : uri, fallback, sizeof(fallback));

    /* Always before registering, never after a failure: a sweep is cheap and idempotent, so the
       shop cannot be stopped by its own history. Two different things happen here, and conflating
       them is what made this hard to see. The sweep drops tasks that installed nothing. The release
       drops the tasks of the ONE title about to be installed, because BGFT will not register a
       content id that already has a task - and nothing else is touched. */
    bgft_sweep_ours(BGFT_INVALID_TASK_ID);
    char want_tid[16] = {0};
    tid_from_cid(cid, want_tid, sizeof(want_tid));

    OrbisBgftDownloadParam p;
    memset(&p, 0, sizeof(p));
    p.userId = user_id;
    p.entitlementType = 5;
    p.id = (cid && *cid) ? cid : fallback;
    p.contentUrl = uri;
    p.contentName = (label && *label) ? label : "PKG MUTANT SHOP";
    p.iconPath = "";
    p.playgoScenarioId = "0";
    p.option = ORBIS_BGFT_TASK_OPT_DISABLE_CDN_QUERY_PARAM;
    p.packageType = (ptype && *ptype) ? ptype : "PS4GD";
    p.packageSubType = "";
    /* THIS FIELD IS 32 BITS IN THE FIRMWARE'S OWN STRUCT - see bgft.h, which is the canonical
       OpenOrbis layout - so a package over 4 GiB is necessarily registered modulo 2^32 and there
       is nothing to widen. It is not the corruption it looks like: BGFT sizes the transfer from
       the HTTP Content-Length, and an 11,409,948,672-byte game registered here as 2,820,014,080
       still installed byte-for-byte correctly (verified at eight offsets spanning the whole file
       with tools/verify_console_install.py). The value is advisory - free-space estimate and the
       progress UI - and the finished check uses g_job.expect, which is the untruncated size. */
    p.packageSize = (uint32_t)(size > 0 ? size : 0);

    OrbisBgftTaskId task = BGFT_INVALID_TASK_ID;
    int rc = bgft_register_fn(&p, &task);
    /* RELEASE THE TITLE'S OLD TASK ONLY WHEN THAT IS WHAT IS IN THE WAY.
       This used to release it BEFORE registering, and a register that then failed for some unrelated
       reason left the title with no task at all - which is to say unlaunchable, because the console
       will not start a title BGFT has no task for. Measured: with PlayStation Network unreachable,
       register answers 0x80991404 ("CDN Auth Expired" in klog) and our own app lost the ticket it
       already had and could not get it back. The conflict codes are the only ones a release can fix,
       so it is spent on those and nothing else. */
    if (((unsigned)rc == 0x80990086u || (unsigned)rc == 0x80990088u) && want_tid[0]) {
        if (bgft_release_title(want_tid) > 0) rc = bgft_register_fn(&p, &task);
    }
    /* TWO REFUSALS WORTH SAYING IN WORDS, because their codes have been misread here before.
       0x80990086 is CONTENT_ALREADY_DOWNLOADING and 0x80990088 is SAME_APPLICATION_ALREADY_INSTALLED
       - both mean "a task for this content id is in the way", and the release above should already
       have cleared ours. Reaching here means the task belongs to something else, most likely the
       console's own Store download for the same title, and that is not ours to remove. */
    if ((unsigned)rc == 0x80990086u || (unsigned)rc == 0x80990088u) {
        snprintf(err, errsz,
                 "The PS4 is already handling this title itself - check its Downloads, cancel what "
                 "is there, then try again");
        ilog("install: refused rc=0x%08X (a task for %s already exists and is not ours) id=%.48s",
             (unsigned)rc, want_tid[0] ? want_tid : "this title", cid ? cid : "");
        return -2;
    }
    if (rc != 0) {
        /* NO CODE IN THE SENTENCE. It is on screen, often on a television, and it means nothing
           to the person reading it; the install log below keeps every one of them. */
        /* ...BUT ONE FAMILY OF THEM IS NOT A REFUSAL AT ALL, and saying "refused" about it sent
           the owner looking at the package. 0x809914xx is the HTTP status the address answered,
           written in the low digits: 0x80991404 is a 404 and 0x80991400 a 400. The console never
           looked at the package - it could not get it. Measured in this console's own log: nine
           of these, all DolphinPS4, each within a minute of a new release replacing the file on
           the PC, while two other packages installed from that same PC in the same minute. The
           PC had been asked for a file name it no longer held. So the sentence names the thing
           to check, and "queued" stays false exactly as before. */
        if (((unsigned)rc & 0xFFFFFF00u) == 0x80991400u)
            snprintf(err, errsz, "The PS4 could not get this package from where it was offered. "
                                 "Check the file is still there, then send it again");
        else
        snprintf(err, errsz, "The console refused this package. The install log on the PS4 says why");
        ilog("install: register failed rc=0x%08X id=%.48s type=%s size=%lld uri=%.140s",
             (unsigned)rc, p.id ? p.id : "", p.packageType, size, uri);
        return -2;
    }
    rc = bgft_start_fn(task);
    if (rc != 0) {
        snprintf(err, errsz, "The console accepted the package but would not start it. "
                             "The install log on the PS4 says why");
        ilog("install: start failed rc=0x%08X task=%d", (unsigned)rc, (int)task);
        if (bgft_unreg_fn) bgft_unreg_fn(task);
        return -3;
    }
    if (out_task) *out_task = task;
    ilog("install: started task=%d id=%.48s uri=%.160s", (int)task, p.id ? p.id : "?", uri);
    return 0;
}

/* Defined below, with the app.db reader it uses. Declared here because job_refresh needs it. */
static int console_lists_title(const char *tid);
/* Both defined with the dashboard-app code further down; job_refresh needs them so that a finished
   install of the icon records itself, whoever started it. */
static void tile_repair_mark(void);
static int  tile_repair_tried(void);

/* Refresh g_job from the console's own progress. Called by /api/engine/job. */
static void job_refresh(void) {
    pthread_mutex_lock(&g_job_lock);
    /* A FINISHED JOB IS FINISHED. Once we have handed the task back, BGFT no longer knows it and
       answers every progress call with an error - which read as "no error, no bytes yet" and
       rewrote a job that had already failed back to "downloading". The verdict is reached once. */
    if (!g_job.active || g_job.released) { pthread_mutex_unlock(&g_job_lock); return; }
    /* A CLAIMED SLOT HAS NOTHING TO ASK ABOUT YET. The registration is still in flight, so
       g_job.task is BGFT_INVALID_TASK_ID and handing that to the service is the one thing this
       design will not do - see the claim block beside g_job. The commit is milliseconds away.

       The deadline is insurance. A claim can only leak if a thread dies between claiming and
       committing, which would take this whole daemon with it - but a slot that could then never be
       freed except by reloading the payload is a lock-out, and this shop has shipped one of those
       before. Three minutes, then the row goes back to exactly what it was. */
    if (g_job_claim) {
        if (g_job_claim_ms && now_ms() - g_job_claim_ms > JOB_CLAIM_TIMEOUT_MS) {
            g_job = g_job_before;
            g_job_claim = 0;
            ilog("job: a claim was never committed - the slot has been put back");
        }
        pthread_mutex_unlock(&g_job_lock);
        return;
    }
    OrbisBgftTaskId task = g_job.task;
    char tid[16];
    snprintf(tid, sizeof(tid), "%s", g_job.tid);
    pthread_mutex_unlock(&g_job_lock);

    long long done = 0, total = 0;
    int have = 0;
    unsigned err = 0;
    /* A DIRECT INSTALL HAS NO BGFT TASK, so asking BGFT about it answers an error that would be
       read as a failure. Its progress comes from the console's own installer, and its VERDICT comes
       from app.pkg changing on disk - the same proof the BGFT lane uses and the only one that has
       ever been trustworthy here. */
    int direct = 0;
    pthread_mutex_lock(&g_job_lock);
    direct = g_job.direct;
    char cid_copy[64];
    snprintf(cid_copy, sizeof(cid_copy), "%s", g_job.cid);
    unsigned direct_rc = g_job.rc;
    pthread_mutex_unlock(&g_job_lock);
    if (direct) {
        if (ai_progress_info_fn && cid_copy[0]) {
            unsigned st8 = 0, pc = 0, dsz = 0, tsz = 0, rs = 0;
            if (ai_progress_info_fn(cid_copy, &st8, &pc, &dsz, &tsz, &rs) == 0 && tsz) {
                done = (long long)dsz;
                total = (long long)tsz;
                have = 1;
            }
        }
        /* ONLY AN SCE-SHAPED CODE IS A FAILURE. sceAppInstUtilAppInstallPkg does not answer 0 for
           success: it answered 0x00000064 - one hundred - for an install that demonstrably worked,
           putting all 737,869,824 bytes of the package at /user/app/CUSA58072/app.pkg and the
           game's artwork under /user/appmeta. Treating non-zero as failure reported a completed
           install as an error. Every real error this console has produced has the top bit set
           (0x80020012 when the installer could not see the file, 0x8099xxxx from BGFT), so that is
           the test - and the verdict still comes from app.pkg changing on disk, not from here. */
        err = (direct_rc & 0x80000000u) ? direct_rc : 0;
    } else if (bgft_progress_fn) {
        OrbisBgftTaskProgress pr;
        memset(&pr, 0, sizeof(pr));
        if (bgft_progress_fn(task, &pr) == 0) {
            done  = (long long)pr.transferredTotal;
            total = (long long)pr.lengthTotal;
            err   = (unsigned)pr.errorResult;
            have  = 1;
        }
    }
    char jcat[8];
    pthread_mutex_lock(&g_job_lock);
    snprintf(jcat, sizeof(jcat), "%s", g_job.cat);
    pthread_mutex_unlock(&g_job_lock);
    long long onDisk = 0, onDiskMtime = 0;
    if (tid[0]) title_proof_facts(tid, jcat, &onDisk, &onDiskMtime);

    pthread_mutex_lock(&g_job_lock);
    /* BEFORE the assignment below, because the movement test further down compares against it. It
       used to read g_job.done after this line had already set it to `done`, i.e. `done > done`. */
    long long prev_done = g_job.done;
    /* THE COUNT ONLY GOES FORWARD. The progress read happens outside this lock, so two polls can
       land out of order and store an older count over a newer one - and the owner watches the
       percentage go down. Keeping the larger is honest: BGFT's counter does not rewind. */
    if (have) {
        if (done > g_job.done) g_job.done = done;
        g_job.total = total;
    }
    if (total > g_job.seen_total) g_job.seen_total = total;
    /* WHAT COUNTS AS DONE. app.pkg on disk at the expected size is the honest proof, exactly as on
       the PS5 side - the console's own progress counter is useful for showing movement but has
       been seen sitting at 0 for a transfer that had already finished, so it is never the verdict
       on its own. Where we know the size we require it; where we do not, any bytes plus a task
       that BGFT no longer reports is a finished install. */
    /* A DIRECT INSTALL NEEDS A DEADLINE. It has no task for BGFT to fail, so if the console simply
       never writes app.pkg - the metadata-only outcome the PS5 side warns about - the job would sit
       at "installing" until the payload was reloaded, and nothing would ever say why. Twenty minutes
       is far longer than any local install measured here (the largest so far finished in seconds
       once the path was right) and short enough that a person is not left staring at it. */
    if (direct && !err && g_job.started_ms &&
        now_ms() - g_job.started_ms > 20LL * 60 * 1000) {
        snprintf(g_job.state, sizeof(g_job.state), "error");
        snprintf(g_job.msg, sizeof(g_job.msg),
                 "The console started installing this and never finished. Nothing was changed - "
                 "try it again, or install it from the PC");
        g_job.released = 1;
        pthread_mutex_unlock(&g_job_lock);
        return;
    }

    /* A JOB THAT STOPS MOVING HAS TO SAY SO. Measured: an update whose finished check looked in the
       wrong place sat at "installing" for ever, and the PC showed 99% with nothing behind it. Even
       with the check corrected, a console can accept a package and quietly do nothing, and silence
       is the one answer this shop must never give. Movement is more bytes transferred OR the title's
       own file changing; fifteen minutes without either, on a transfer the service is not reporting
       an error for, is a stall. Generous, because a large game on a slow link is slow, not stuck. */
    if (have && done > prev_done) g_job.last_move_ms = now_ms();
    /* AGAINST THE PREVIOUS POLL, not the start of the job. Against the baseline this fired on every
       poll once the file had changed once (so a dead transfer could never be detected) and never at
       all while BGFT was still staging into /user/bgft/task/<id>/ (so a healthy download was on a
       fifteen-minute wall clock from handoff). */
    if (!g_job.last_seen || onDisk != g_job.last_size || onDiskMtime != g_job.last_mtime) {
        g_job.last_move_ms = now_ms();
        g_job.last_size = onDisk;
        g_job.last_mtime = onDiskMtime;
        g_job.last_seen = 1;
    }
    /* A STALL IS "NOTHING IS HAPPENING", NOT "I CANNOT TELL" - and the first version of this guard
       asked the wrong question. It asked whether the console LISTS the title, which for an update, an
       add-on or a reinstall is true before the transfer even starts: the guard always held and a dead
       one could never be detected. It was written for the case where a large FIRST install finished
       and its app.pkg did not match the package size.
       So: a job whose package file has changed since it started is not stalled, whatever the size
       says - and the app.db fallback stays for a first install, which is the case it is for. */
    int file_moved = onDisk > 0 && (!g_job.base_had ||
                                    onDisk != g_job.base_size || onDiskMtime != g_job.base_mtime);
    int looks_alive = file_moved || (!g_job.base_had && g_job.tid[0] && console_lists_title(g_job.tid));
    if (!err && g_job.last_move_ms && now_ms() - g_job.last_move_ms > 15LL * 60 * 1000
        && !looks_alive) {
        snprintf(g_job.state, sizeof(g_job.state), "error");
        snprintf(g_job.msg, sizeof(g_job.msg),
                 "This install stopped making progress and the console has not said why. Nothing "
                 "was changed - try it again");
        g_job.released = 1;
        pthread_mutex_unlock(&g_job_lock);
        return;
    }
    long long want = g_job.expect > 0 ? g_job.expect : 0;
    /* THE FILE HAS TO HAVE CHANGED, not merely be present - see app_pkg_facts. With no file at the
       start (a first install) this is the same test as before: any file of the right size is the
       install. With one already there (an update) nothing counts until the console replaces it. */
    int replaced = onDisk > 0 && (!g_job.base_had ||
                                  onDisk != g_job.base_size || onDiskMtime != g_job.base_mtime);
    int big_enough = replaced && (want <= 0 || onDisk >= (want - want / 50));

    /* THE SIZE TEST IS NOT THE ONLY WAY AN INSTALL CAN BE FINISHED.
     *
     * Measured: BO3 downloaded, installed and ran, and this said it stopped at 99%. Its installed
     * app.pkg is 43.6 GB and need not land within 2% of the package we handed over - a console
     * writing a large base game does not owe us a byte-identical file. When the size test misses, the
     * job never leaves "transferring", so it shows BGFT's last byte count for fifteen minutes and is
     * then failed by the stall detector, having actually succeeded.
     *
     * So there is a second route, and it is three facts together because no ONE of them is safe:
     *   done >= total       the console says it moved every byte it asked for - but a counter can
     *                       reach its total before the install step has run;
     *   replaced            this package file really changed - but so does a download in progress;
     *   console_lists_title the console's own database has the title - but a registered title can be
     *                       a phantom with no bytes behind it, which this project has already shipped
     *                       once and written a memory about.
     * Each alone is a false positive. All three at once is what "installed" means.
     *
     * The database read is why this is guarded: it happens only when the cheap size test has already
     * failed AND the transfer is otherwise complete, so the ordinary polling path is untouched. */
    if (!big_enough && replaced && !err && g_job.total > 0 && g_job.done >= g_job.total
        && tid[0] && console_lists_title(tid)) {
        big_enough = 1;
        ilog("install: %s - the size test missed (%lld on disk vs %lld expected) but the console "
             "transferred every byte and lists the title, so it is installed",
             tid, (long long)onDisk, (long long)want);
    }

    if (err) {
        g_job.rc = err;
        snprintf(g_job.state, sizeof(g_job.state), "error");
        /* WHY IT STOPPED, WHEN WE CAN ACTUALLY TELL.
           A console that can reach PlayStation Network checks every title for an update before it
           downloads anything. When it finds one it tries to MERGE that update into the install, and
           it cannot fetch it - the package came from here, not from the store - so it abandons the
           whole thing with nothing written.

           0x80990004 IS THAT CASE, and it is measured twice on this console rather than guessed.
           The second time the console spelled the sequence out in klog:

               [ScePatchChecker] check (title_id='CUSA14409', app_version='01.00'): status=1
               [BGFT] Patch Check [UP2015-CUSA14409_00-CASTLECRASHERSNA]
               [PATCH MERGE] : CheckDeltaPatchInfo error. [0x80f00640]
               Task 0000007c ... ended (state=0,runstate=2,error=0x80990004)

           status=1 is PlayStation Network saying a newer version exists. The first time, the only
           fingerprint we had was arithmetic - BGFT asked for 238,419,968 bytes against a
           227,540,992-byte package, the difference being the update - and that test is kept because
           it catches the case where the code differs.

           It still has to be paired with "nothing landed on disk": a code on its own is not a
           diagnosis, and this project has twice shipped a confident wrong one. Anything else gets
           the plain sentence. */
        int psn_patch_check = onDisk <= 0 &&
                              ((unsigned)err == 0x80990004u ||
                               (want > 0 && g_job.seen_total > want + (1LL << 20)));
        if (psn_patch_check)
            snprintf(g_job.msg, sizeof(g_job.msg),
                     "The PS4 found a newer version of this game on PlayStation Network and tried to "
                     "merge it instead of installing this package. Add the update package to your "
                     "library and install it too, or stop the console reaching PlayStation Network, "
                     "then try again");
        else
            snprintf(g_job.msg, sizeof(g_job.msg),
                     "The console stopped this install. The install log on the PS4 says why");
    } else if (big_enough) {
        /* Something just appeared on this console, so a remembered list of what it has is wrong. */
        titles_cache_drop();
        /* ...and so is the decision about which titles carry the in-game helper. The owner installed
           a game the library has cheats for and had to arm it by hand, because that decision was only
           ever made at boot. Deferred to the watcher: this runs under g_job_lock. */
        g_autoarm_dirty = 1;
        snprintf(g_job.state, sizeof(g_job.state), "installed");
        snprintf(g_job.msg, sizeof(g_job.msg), "Installed on this PS4");
        /* THE RELEASE IT WAS INSTALLED FROM, against the title, now that it really is installed -
           the same TAKEN_DIR note an archive install writes, and the list /api/payloads reports
           as `taken`. Once: cleared as it is written. Two tiny files, safe under this lock. */
        if (g_job.taken[0] && g_job.tid[0]) {
            mkparents(TAKEN_DIR "/x");
            mkdir(TAKEN_DIR, 0777);
            dl_take_note(TAKEN_DIR, g_job.tid, g_job.taken);
            /* the tag only - a checksum line would split this log entry in two */
            ilog("install: %s is recorded as %.*s", g_job.tid,
                 (int)strcspn(g_job.taken, "\n"), g_job.taken);
            g_job.taken[0] = 0;
        }
        /* A FINISHED REPAIR OF THE ICON RECORDS ITSELF, whoever started it. The PC's lane is the
           one that works here - the console's own is refused with 0x80991404 - and nothing was
           marking it, so /api/tile/status went on reporting the icon stale after every successful
           repair and the PC reinstalled it every ten minutes for ever. */
        if (!strcmp(g_job.tid, PS4_TILE_TID)) tile_repair_mark();
        /* AND THE CONSOLE HAS TO AGREE THAT IT HAS IT. app.pkg appearing proves the files arrived;
           it does not prove the console registered the title, and the two really can disagree - a
           package written to /user/app with no row in app.db is a title that exists on disk and
           nowhere else, which is the "phantom install" this project has been caught by before. The
           state stays "installed" because the install genuinely happened; the sentence stops
           short of promising it is playable. */
        if (direct && tid[0] && !console_lists_title(tid))
            snprintf(g_job.msg, sizeof(g_job.msg),
                     "The files are on this PS4 but the console has not listed it yet - "
                     "restart the console, and if it is still missing install it again");
    } else {
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        snprintf(g_job.msg, sizeof(g_job.msg), "The PS4 is downloading and installing it");
    }
    /* THE VERDICT IS REACHED ONCE - but only a FAILED job gives its task back.
       A task that installed something is what lets that title open from the home screen at all
       (see bgft_sweep_ours), so handing it back here is how this shop used to install a game and
       silently make it unlaunchable. A failed job installed nothing, so its task is pure waste and
       goes immediately. `released` now means "the verdict is in, stop re-reading it". */
    int over   = strcmp(g_job.state, "downloading") != 0;
    int failed = !strcmp(g_job.state, "error");
    OrbisBgftTaskId spent = (over && failed && !g_job.released) ? g_job.task : BGFT_INVALID_TASK_ID;
    if (over) g_job.released = 1;
    pthread_mutex_unlock(&g_job_lock);
    if (spent != BGFT_INVALID_TASK_ID) bgft_release(spent);
}

/* THE CATEGORY AND THE EXPECTED SIZE the finished check needs, from the package type the companion
   named. Call with g_job_lock HELD, before job_baseline_locked().

   `cat` is WHERE title_proof_facts looks: "gp" is /user/patch/<TID>/patch.pkg, "ac" is an add-on's
   ac.pkg, "gd" is the game's own app.pkg. `expect` is what the size test compares against. Four start
   paths set both; the queue release and the retry set neither, so a queued or retried UPDATE looked
   for a game's app.pkg - which an update never writes - and ran to completion with the row still
   saying "downloading". One function now, so a fifth path cannot forget. */
static void job_set_kind_locked(const char *ptype, long long psize, const char *cid) {
    g_job.expect = psize;
    if (ptype) {
        if (!strcmp(ptype, "PS4GP"))      snprintf(g_job.cat, sizeof(g_job.cat), "gp");
        else if (!strcmp(ptype, "PS4AC")) snprintf(g_job.cat, sizeof(g_job.cat), "ac");
        else if (!strcmp(ptype, "PS4GD")) snprintf(g_job.cat, sizeof(g_job.cat), "gd");
    }
    if (!g_job.tid[0] && cid) tid_from_cid(cid, g_job.tid, sizeof(g_job.tid));
}

/* Remember what app.pkg looked like before an install starts. Call with g_job_lock HELD, straight
   after g_job.tid is final: the finished check is only as honest as this snapshot. */
static void job_baseline_locked(void) {
    g_job.base_had = g_job.tid[0]
                     ? title_proof_facts(g_job.tid, g_job.cat, &g_job.base_size, &g_job.base_mtime)
                     : 0;
    g_job.last_size = g_job.base_size;
    g_job.last_mtime = g_job.base_mtime;
    g_job.last_seen = 1;
    g_job.last_move_ms = now_ms();
}

/* ------------------------------------------- packages the console already has
 *
 * A PS4 with a stick full of PKGs has to be installable with this PC switched off - that is what
 * the PS5 build's /api/install does, and PS4 owners keep packages on USB far more often than PS5
 * owners do. THE PS5'S SHAPE IS REUSED DELIBERATELY: the package is served over HTTP and the
 * console's own installer fetches it, because that is the pipeline that produces a playable game.
 * Registering a local path with an install call instead is what left a tile that crashes on launch
 * (see the note above /api/install in ps5-app/onconsole/server.c - it cost a console).
 *
 * The PS5 needed a whole second server for this, since its shop answers on one accept loop and a
 * multi-gigabyte transfer through it would freeze the UI. Ours gives every connection its own
 * thread, so the stream rides the normal port: /pkgfile/<token>, registered below.
 */
#define LOCALPKG_MAX 16
static pthread_mutex_t g_lp_lock = PTHREAD_MUTEX_INITIALIZER;
static struct { char path[1024]; } g_lp[LOCALPKG_MAX];
static int g_lp_n;

/* Tokens rather than the path in the URL. BGFT re-requests the URL on its own schedule, so a path
   with spaces or brackets in it would have to survive re-encoding every time; and a path in a URL
   is an invitation to ask this server to open any file on the console. Returns the token, or -1. */
static int localpkg_register(const char *path) {
    pthread_mutex_lock(&g_lp_lock);
    for (int i = 0; i < g_lp_n; i++)
        if (!strcmp(g_lp[i].path, path)) { pthread_mutex_unlock(&g_lp_lock); return i; }
    int t = -1;
    if (g_lp_n < LOCALPKG_MAX) {
        t = g_lp_n++;
        snprintf(g_lp[t].path, sizeof(g_lp[t].path), "%s", path);
    }
    pthread_mutex_unlock(&g_lp_lock);
    return t;
}

static int localpkg_path(int token, char *out, size_t outsz) {
    int ok = 0;
    pthread_mutex_lock(&g_lp_lock);
    if (token >= 0 && token < g_lp_n) { snprintf(out, outsz, "%s", g_lp[token].path); ok = 1; }
    pthread_mutex_unlock(&g_lp_lock);
    return ok;
}

/* ---------------------------------------------------- reading a PKG's own header
 *
 * The console will not accept an install task without the content id, the real size and the right
 * package type, and for a package that is already on this console there is no companion to supply
 * them - so they are read out of the file, the same way companion/pkg_meta.py reads them. The PKG
 * header is BIG-endian, the param.sfo inside it is LITTLE-endian, and in an fpkg that param.sfo
 * (entry id 0x1000) is stored in the clear.
 *
 * CATEGORY is what decides the package type, and it is the file describing itself rather than a
 * guess of ours: gd = game, gp = game patch, ac = additional content. Measured across this library,
 * a base game and its update are BOTH content_type 0x1A and differ only in flag bits, so reading
 * the type out of the header alone would have called every update a base game.
 */
#define PKG_MAGIC_PS4 0x7F434E54u
#define PKG_ENTRY_PARAM_SFO 0x1000u

static unsigned be32(const unsigned char *p) {
    return ((unsigned)p[0] << 24) | ((unsigned)p[1] << 16) | ((unsigned)p[2] << 8) | (unsigned)p[3];
}
static unsigned le32(const unsigned char *p) {
    return ((unsigned)p[3] << 24) | ((unsigned)p[2] << 16) | ((unsigned)p[1] << 8) | (unsigned)p[0];
}
static unsigned le16(const unsigned char *p) {
    return ((unsigned)p[1] << 8) | (unsigned)p[0];
}

/* One key out of a param.sfo. Strings only - every field we want is one. */
static void sfo_find(const unsigned char *sfo, long n, const char *want, char *out, size_t outsz) {
    out[0] = 0;
    if (n < 0x14 || memcmp(sfo, "\0PSF", 4)) return;
    unsigned key_tbl = le32(sfo + 8), data_tbl = le32(sfo + 12), cnt = le32(sfo + 16);
    size_t wl = strlen(want);
    if (cnt > 1024) return;
    for (unsigned i = 0; i < cnt; i++) {
        long base = 0x14 + (long)i * 16;
        if (base + 16 > n) return;
        unsigned ko = le16(sfo + base), ln = le32(sfo + base + 4), doff = le32(sfo + base + 12);
        long kp = (long)key_tbl + (long)ko;
        if (kp < 0 || kp + (long)wl + 1 > n) continue;
        if (memcmp(sfo + kp, want, wl) || sfo[kp + (long)wl] != 0) continue;
        long dp = (long)data_tbl + (long)doff;
        if (dp < 0 || dp >= n) return;
        long avail = n - dp;
        long take = (long)ln < avail ? (long)ln : avail;
        if (take >= (long)outsz) take = (long)outsz - 1;
        if (take < 0) take = 0;
        memcpy(out, sfo + dp, (size_t)take);
        out[take] = 0;
        return;
    }
}

/* Fills whatever it can and returns 1 when the file really is a PS4 package. */
static int pkg_file_facts(const char *path, char *cid, size_t cidsz, char *cat, size_t catsz,
                          char *title, size_t titlesz, long long *out_size) {
    if (cid && cidsz) cid[0] = 0;
    if (cat && catsz) cat[0] = 0;
    if (title && titlesz) title[0] = 0;
    if (out_size) *out_size = 0;
    int f = open(path, O_RDONLY);
    if (f < 0) return 0;
    struct stat st;
    if (fstat(f, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size < 0x100) { close(f); return 0; }
    unsigned char head[0x80];
    if (read(f, head, sizeof(head)) != (ssize_t)sizeof(head)) { close(f); return 0; }
    if (be32(head) != PKG_MAGIC_PS4) { close(f); return 0; }
    if (out_size) *out_size = (long long)st.st_size;
    /* The content id is at 0x40 in the header, so even a package whose param.sfo we cannot reach
       still yields the one field an install task cannot do without. */
    if (cid && cidsz) {
        size_t k = 0;
        for (; k < 36 && k + 1 < cidsz && head[0x40 + k]; k++) cid[k] = (char)head[0x40 + k];
        cid[k] = 0;
    }
    unsigned ecount = be32(head + 0x10), toff = be32(head + 0x18);
    if (ecount && ecount <= 100000 &&
        (long long)toff + (long long)ecount * 32 <= (long long)st.st_size) {
        unsigned char *tbl = (unsigned char *)malloc((size_t)ecount * 32);
        if (tbl) {
            if (lseek(f, (off_t)toff, SEEK_SET) == (off_t)toff &&
                read(f, tbl, (size_t)ecount * 32) == (ssize_t)((size_t)ecount * 32)) {
                for (unsigned i = 0; i < ecount; i++) {
                    const unsigned char *e = tbl + (size_t)i * 32;
                    if (be32(e) != PKG_ENTRY_PARAM_SFO) continue;
                    unsigned off = be32(e + 16), sz = be32(e + 20);
                    if (!sz || sz > (1u << 20) || (long long)off + sz > (long long)st.st_size) break;
                    unsigned char *sfo = (unsigned char *)malloc(sz);
                    if (!sfo) break;
                    if (lseek(f, (off_t)off, SEEK_SET) == (off_t)off &&
                        read(f, sfo, sz) == (ssize_t)sz) {
                        char buf[160];
                        if (cat && catsz) {
                            sfo_find(sfo, (long)sz, "CATEGORY", buf, sizeof(buf));
                            snprintf(cat, catsz, "%s", buf);
                        }
                        if (title && titlesz) {
                            sfo_find(sfo, (long)sz, "TITLE", buf, sizeof(buf));
                            if (buf[0]) snprintf(title, titlesz, "%s", buf);
                        }
                        sfo_find(sfo, (long)sz, "CONTENT_ID", buf, sizeof(buf));
                        if (buf[0] && cid && cidsz) snprintf(cid, cidsz, "%s", buf);
                    }
                    free(sfo);
                    break;
                }
            }
            free(tbl);
        }
    }
    close(f);
    return 1;
}

/* A PACKAGE'S OWN TITLE ID AND APP_VER (3.99.5, CONTRACT A1 kept.t / kept.pv): `t` is characters
   7-15 of the content id in the header at 0x40, `pv` the APP_VER out of its param.sfo - the same
   header walk pkg_file_facts does. MEMOISED BY PATH, SIZE AND MTIME, because kept[] is rebuilt
   whenever any payload file moves and a stick full of packages would otherwise be re-read for each
   rebuild. "" for either when it cannot be read. */
#define KEPT_MEMO 64
static struct { unsigned long long key; long long size, mtime; char tid[16], pv[24]; } g_kept_memo[KEPT_MEMO];
static int g_kept_memo_next;
static pthread_mutex_t g_kept_memo_lock = PTHREAD_MUTEX_INITIALIZER;
static void pkg_kept_facts(const char *path, const struct stat *pst, char *tid, size_t tsz,
                           char *pv, size_t psz) {
    tid[0] = 0;
    pv[0] = 0;
    unsigned long long key = 1469598103934665603ULL;
    for (const unsigned char *p = (const unsigned char *)path; *p; p++) { key ^= *p; key *= 1099511628211ULL; }
    pthread_mutex_lock(&g_kept_memo_lock);
    for (int i = 0; i < KEPT_MEMO; i++)
        if (g_kept_memo[i].key == key && g_kept_memo[i].size == (long long)pst->st_size &&
            g_kept_memo[i].mtime == (long long)pst->st_mtime) {
            snprintf(tid, tsz, "%s", g_kept_memo[i].tid);
            snprintf(pv, psz, "%s", g_kept_memo[i].pv);
            pthread_mutex_unlock(&g_kept_memo_lock);
            return;
        }
    pthread_mutex_unlock(&g_kept_memo_lock);
    int f = open(path, O_RDONLY);
    if (f < 0) return;
    struct stat st;
    unsigned char head[0x80];
    if (fstat(f, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size < 0x100 ||
        read(f, head, sizeof(head)) != (ssize_t)sizeof(head) || be32(head) != PKG_MAGIC_PS4) {
        close(f);
        return;
    }
    char cid[40] = {0};
    for (size_t k = 0; k < 36 && head[0x40 + k]; k++) cid[k] = (char)head[0x40 + k];
    if (strlen(cid) >= 16) {
        int ok = 1;
        for (int k = 7; k < 16; k++)
            if (!((cid[k] >= 'A' && cid[k] <= 'Z') || (cid[k] >= '0' && cid[k] <= '9'))) ok = 0;
        if (ok) snprintf(tid, tsz, "%.9s", cid + 7);
    }
    unsigned ecount = be32(head + 0x10), toff = be32(head + 0x18);
    if (ecount && ecount <= 100000 &&
        (long long)toff + (long long)ecount * 32 <= (long long)st.st_size) {
        unsigned char *tbl = (unsigned char *)malloc((size_t)ecount * 32);
        if (tbl) {
            if (lseek(f, (off_t)toff, SEEK_SET) == (off_t)toff &&
                read(f, tbl, (size_t)ecount * 32) == (ssize_t)((size_t)ecount * 32)) {
                for (unsigned i = 0; i < ecount; i++) {
                    const unsigned char *e = tbl + (size_t)i * 32;
                    if (be32(e) != PKG_ENTRY_PARAM_SFO) continue;
                    unsigned off = be32(e + 16), sz = be32(e + 20);
                    if (!sz || sz > (1u << 20) || (long long)off + sz > (long long)st.st_size) break;
                    unsigned char *sfo = (unsigned char *)malloc(sz);
                    if (!sfo) break;
                    if (lseek(f, (off_t)off, SEEK_SET) == (off_t)off && read(f, sfo, sz) == (ssize_t)sz) {
                        char buf[64];
                        sfo_find(sfo, (long)sz, "APP_VER", buf, sizeof(buf));
                        if (buf[0]) snprintf(pv, psz, "%s", buf);
                    }
                    free(sfo);
                    break;
                }
            }
            free(tbl);
        }
    }
    close(f);
    pthread_mutex_lock(&g_kept_memo_lock);
    int slot = g_kept_memo_next++ % KEPT_MEMO;
    g_kept_memo[slot].key = key;
    g_kept_memo[slot].size = (long long)pst->st_size;
    g_kept_memo[slot].mtime = (long long)pst->st_mtime;
    snprintf(g_kept_memo[slot].tid, sizeof(g_kept_memo[slot].tid), "%s", tid);
    snprintf(g_kept_memo[slot].pv, sizeof(g_kept_memo[slot].pv), "%s", pv);
    pthread_mutex_unlock(&g_kept_memo_lock);
}

/* CATEGORY -> what BGFT calls this kind of package. The same two letters, and the same mapping the
   companion uses in PS4_PACKAGE_TYPE, so a package installs identically from either side. */
static const char *pkg_type_for_category(const char *cat) {
    if (cat && !strncmp(cat, "gp", 2)) return "PS4GP";
    if (cat && !strncmp(cat, "ac", 2)) return "PS4AC";
    if (cat && !strncmp(cat, "al", 2)) return "PS4AL";
    if (cat && !strncmp(cat, "dp", 2)) return "PS4DP";
    return "PS4GD";                       /* gd, and anything we could not read */
}

static const char *kind_for_category(const char *cat) {
    if (cat && !strncmp(cat, "gp", 2)) return "update";
    if (cat && !strncmp(cat, "ac", 2)) return "dlc";
    return "base";
}

/* --------------------------------------------- packages on removable media
   /mnt/usb0..7, three levels deep. The companion asks for these through /api/library and lists
   them beside its own, so a stick is installable from any device with the PC switched off. Same
   contract as the PS5 build, whose console_usb_packages() reads exactly this. */
#define USBPKG_MAX 200

typedef struct {
    char path[1024];
    char file[256];
    char drive[12];
    char cid[64];
    char cat[16];
    char title[160];
    long long size;
    /* 4.0.0 (CONTRACT A9): what the HEADER says. plat "PS4" for a \x7FCNT package (the facts above
       are pkg_file_facts', exactly as the install lane reads them), "PS5" for a \x7FFIH or \x7FLIH
       one - listed so what is on the stick can be seen, never offered for Install on a PS4. For a PS5
       package `tid` is the header's when it has a title id's shape, else the file name's, and
       `kind` is the header's (pms_pkg_facts); a PS4 row's come from its content id and CATEGORY as
       before. */
    char plat[4];
    char tid[16];
    char kind[8];
} usbpkg_t;

/* WHERE THE LISTER PUTS WHAT IT FINDS (4.0.0, CONTRACT A9). The list holds USBPKG_MAX rows, and a
   PS5 package must never cost a PS4 one its row: 3.99.5 did not count a PS5 package at all, so a
   stick holding many of them would otherwise push PS4 packages 3.99.5 listed out of the list,
   depending on the order the folder is read in. PS4 rows fill the list from the front, PS5 rows from
   the back; a PS4 package found when the list is full takes the newest PS5 row's place, and a PS5
   package found then is left out. usb_scan puts the PS5 rows behind the PS4 ones at the end.
   g_usb_one is the row a file is read into before it is known which end it belongs to: static,
   under g_scan_lock with g_usb, never a connection thread's stack. */
typedef struct { usbpkg_t *out; int max, n4, n5; } usb_fill_t;
static usbpkg_t g_usb_one;

/* A PACKAGE'S FACTS FOR THE USB LISTER, MEMOISED BY PATH, SIZE AND MTIME (4.0.0, CONTRACT A9 - the
   pkg_kept_facts pattern). Every /api/library rebuild walks the sticks again, and a stick full of
   packages was a header read per package per rebuild; an unchanged file is now read once. A file
   that is no package is remembered too, so it is not re-read either.
   THE MEMO HOLDS WHAT THE LAST SCAN VISITED. The walk goes on until the list
   is all PS4 rows, so it can visit any number of files; a fixed ring smaller than that missed
   on every file once a scan visited more of them than it had rows, in the same order each time. So
   the table grows on the heap as a scan needs it, an entry is never put out during a scan, and what a
   scan did not visit is dropped when it ends (usb_facts_sweep). Past USB_FACTS_MAX rows (~600 KB) a
   file is not remembered: only those are read again, never the ones before them. Rows of ~300 bytes
   on the heap, never on a connection thread's stack; only usb_scan touches them (under g_scan_lock).
   A file that is no PS4 package, met when no PS5 package can take a row any more, is remembered as
   just that (USBF_NOT_PS4): its PS5 header is read only if a later scan has a row for it. */
#define USB_FACTS_MAX 2048
#define USBF_NONE    0                    /* no package to list */
#define USBF_ROW     1                    /* a package to list: plat says which console's */
#define USBF_NOT_PS4 2                    /* not a PS4 package; the PS5 reader not asked yet */
static void tid_from_cid(const char *cid, char *out, size_t outsz);   /* below, beside the lister */
typedef struct {
    unsigned long long key;
    long long size, mtime;
    int state;
    unsigned seen;                        /* the last scan that visited it (g_usb_facts_gen) */
    char cid[64], cat[16], title[160], plat[4], tid[16], kind[8];
} usb_facts_t;
static usb_facts_t *g_usb_facts;
static int g_usb_facts_n, g_usb_facts_cap, g_usb_facts_hint;
static unsigned g_usb_facts_gen;
static long g_usb_facts_reads;       /* header reads done - what a second listing must not add to */
static pthread_mutex_t g_usb_facts_lock = PTHREAD_MUTEX_INITIALIZER;

/* The entry for (key, size, mtime), or NULL. Looked for from the one after the last found: a scan
   visits the files in the order the last one did, so that is where the next one is. Under the lock. */
static usb_facts_t *usb_facts_find(unsigned long long key, const struct stat *st) {
    int n = g_usb_facts_n;
    if (g_usb_facts_hint >= n) g_usb_facts_hint = 0;
    for (int k = 0; k < n; k++) {
        int i = g_usb_facts_hint + k;
        if (i >= n) i -= n;
        usb_facts_t *m = &g_usb_facts[i];
        if (m->key == key && m->size == (long long)st->st_size && m->mtime == (long long)st->st_mtime) {
            g_usb_facts_hint = i + 1;
            return m;
        }
    }
    return NULL;
}

/* Remembers what was read of (key, size, mtime) - `u`'s facts for a USBF_ROW - in this scan. A new
   file takes a new row while there is room (the table doubles up to USB_FACTS_MAX); none is ever put
   out for it. Under the lock. */
static void usb_facts_keep(unsigned long long key, const struct stat *st, int state, const usbpkg_t *u) {
    usb_facts_t *m = usb_facts_find(key, st);
    if (!m) {
        if (g_usb_facts_n >= g_usb_facts_cap) {
            if (g_usb_facts_cap >= USB_FACTS_MAX) return;
            int nc = g_usb_facts_cap ? g_usb_facts_cap * 2 : 64;
            if (nc > USB_FACTS_MAX) nc = USB_FACTS_MAX;
            usb_facts_t *p = (usb_facts_t *)realloc(g_usb_facts, (size_t)nc * sizeof(*p));
            if (!p) return;                                    /* read again next time, nothing lost */
            g_usb_facts = p;
            g_usb_facts_cap = nc;
        }
        m = &g_usb_facts[g_usb_facts_n++];
        m->key = key;
        m->size = (long long)st->st_size;
        m->mtime = (long long)st->st_mtime;
    }
    int row = state == USBF_ROW;
    m->state = state;
    m->seen = g_usb_facts_gen;
    snprintf(m->cid, sizeof(m->cid), "%s", row ? u->cid : "");
    snprintf(m->cat, sizeof(m->cat), "%s", row ? u->cat : "");
    snprintf(m->title, sizeof(m->title), "%s", row ? u->title : "");
    snprintf(m->plat, sizeof(m->plat), "%s", row ? u->plat : "");
    snprintf(m->tid, sizeof(m->tid), "%s", row ? u->tid : "");
    snprintf(m->kind, sizeof(m->kind), "%s", row ? u->kind : "");
}

/* At the end of a scan: what it did not visit is dropped (a stick taken out, a file deleted or
   changed), in order, and the table shrinks to fit what is left - nothing at all with no stick in. */
static void usb_facts_sweep(void) {
    pthread_mutex_lock(&g_usb_facts_lock);
    int k = 0;
    for (int i = 0; i < g_usb_facts_n; i++)
        if (g_usb_facts[i].seen == g_usb_facts_gen) {
            if (k != i) g_usb_facts[k] = g_usb_facts[i];
            k++;
        }
    g_usb_facts_n = k;
    g_usb_facts_hint = 0;
    if (!k) {
        free(g_usb_facts);
        g_usb_facts = NULL;
        g_usb_facts_cap = 0;
    } else {
        int want = 64;
        while (want < k) want *= 2;
        if (want < g_usb_facts_cap) {
            usb_facts_t *p = (usb_facts_t *)realloc(g_usb_facts, (size_t)want * sizeof(*p));
            if (p) { g_usb_facts = p; g_usb_facts_cap = want; }
        }
    }
    pthread_mutex_unlock(&g_usb_facts_lock);
}

/* A TITLE ID'S SHAPE: [A-Z]{4}[0-9]{5} and nothing else - the PS5's lib_tid_ok, character for
   character (p4_tid_ok, further down, also takes lower case: it reads a request). */
static int usb_tid_ok(const char *t) {
    return t && strlen(t) == 9 && pms_ft_tid_at(t, 9, 0);
}

/* Fills `u`'s facts for the package at `full` (whose stat is `st`): 1 when it is a package to list
   - a PS4 one by pkg_file_facts (byte for byte what install_local_pkg reads), or a PS5 one (FIH or
   LIH, with a title id) by shared/pms_ftype.h's header reader - 0 when it is neither. With `ps5_room`
   0 no PS5 package can take a row any more, so only the PS4 reader is asked (one open, not the PS5
   header's two) - unless the memo already knows the file. THE STACK: pms_pkg_facts keeps its own
   buffers under 4 KiB and mallocs the param file; the facts struct here is ~1.4 KiB, and this frame
   is not part of usb_scan_dir's recursion. */
static int usb_pkg_facts(const char *full, const struct stat *st, usbpkg_t *u, int ps5_room) {
    unsigned long long key = 1469598103934665603ULL;
    for (const unsigned char *p = (const unsigned char *)full; *p; p++) { key ^= *p; key *= 1099511628211ULL; }
    int not_ps4 = 0;
    pthread_mutex_lock(&g_usb_facts_lock);
    usb_facts_t *m = usb_facts_find(key, st);
    if (m) {
        m->seen = g_usb_facts_gen;
        if (m->state != USBF_NOT_PS4 || !ps5_room) {
            snprintf(u->cid, sizeof(u->cid), "%s", m->cid);
            snprintf(u->cat, sizeof(u->cat), "%s", m->cat);
            snprintf(u->title, sizeof(u->title), "%s", m->title);
            snprintf(u->plat, sizeof(u->plat), "%s", m->plat);
            snprintf(u->tid, sizeof(u->tid), "%s", m->tid);
            snprintf(u->kind, sizeof(u->kind), "%s", m->kind);
            u->size = (long long)st->st_size;
            int ok = m->state == USBF_ROW;
            pthread_mutex_unlock(&g_usb_facts_lock);
            return ok;
        }
        not_ps4 = 1;          /* the PS4 reader said no to these very bytes: only the PS5 one is asked */
    }
    g_usb_facts_reads++;
    pthread_mutex_unlock(&g_usb_facts_lock);
    u->plat[0] = u->tid[0] = u->kind[0] = 0;
    int state = USBF_NONE;
    if (!not_ps4 && pkg_file_facts(full, u->cid, sizeof(u->cid), u->cat, sizeof(u->cat), u->title,
                                   sizeof(u->title), &u->size)) {
        /* A PS4 PACKAGE: exactly as before 4.0.0 - the install lane's own reader */
        snprintf(u->plat, sizeof(u->plat), "PS4");
        tid_from_cid(u->cid, u->tid, sizeof(u->tid));
        snprintf(u->kind, sizeof(u->kind), "%s", kind_for_category(u->cat));
        state = USBF_ROW;
    } else if (!ps5_room) {
        state = USBF_NOT_PS4;
    } else {
        int f = open(full, O_RDONLY);
        if (f >= 0) {
            pms_pkg_facts_t pf;
            pms_pkg_facts(f, (long long)st->st_size, &pf);
            close(f);
            if (!strcmp(pf.wrapper, "fih") || !strcmp(pf.wrapper, "lih")) {
                /* A PS5 PACKAGE: its id, title and kind from its own header. THE PS5'S OWN LISTER'S
                   RULE for the id, so one package has one title id on either console: the header's
                   when it has a title id's shape (lib_tid_ok on the PS5, usb_tid_ok - a param.json
                   can say "titleId":12345), else the file name's (D1: the name is a fallback). A
                   package with an id in neither is not listed - the PS5 does not list it either. */
                if (pf.header_ok && usb_tid_ok(pf.title_id)) snprintf(u->tid, sizeof(u->tid), "%s", pf.title_id);
                else pms_ft_tid_in(pms_ft_base(full), u->tid, sizeof(u->tid));
                if (u->tid[0]) {
                    snprintf(u->plat, sizeof(u->plat), "PS5");
                    snprintf(u->cid, sizeof(u->cid), "%s", pf.content_id);
                    snprintf(u->cat, sizeof(u->cat), "%s", pf.category);
                    snprintf(u->title, sizeof(u->title), "%s", pf.title);
                    /* a PS5 package whose header names no kind is a base game, never an add-on (D1) */
                    snprintf(u->kind, sizeof(u->kind), "%s", pf.kind[0] ? pf.kind : "base");
                    u->size = (long long)st->st_size;
                    state = USBF_ROW;
                }
            }
        }
    }
    pthread_mutex_lock(&g_usb_facts_lock);
    usb_facts_keep(key, st, state, u);
    pthread_mutex_unlock(&g_usb_facts_lock);
    return state == USBF_ROW;
}

static void usb_scan_dir(const char *dir, const char *drive, usb_fill_t *f, int depth) {
    if (f->n4 >= f->max || depth > 3) return;
    DIR *d = opendir(dir);
    if (!d) return;
    struct dirent *e;
    /* ON UNTIL THE LIST IS ALL PS4 ROWS: a PS5 row can still give its place to a PS4 package */
    while ((e = readdir(d)) && f->n4 < f->max) {
        if (e->d_name[0] == '.') continue;
        char full[1024];
        snprintf(full, sizeof(full), "%s/%s", dir, e->d_name);
        struct stat st;
        if (stat(full, &st) != 0) continue;
        if (S_ISDIR(st.st_mode)) { usb_scan_dir(full, drive, f, depth + 1); continue; }
        size_t l = strlen(e->d_name);
        if (l < 5 || strcasecmp(e->d_name + l - 4, ".pkg")) continue;
        usbpkg_t *u = &g_usb_one;
        memset(u, 0, sizeof(*u));
        snprintf(u->path, sizeof(u->path), "%s", full);
        snprintf(u->file, sizeof(u->file), "%.255s", e->d_name);
        snprintf(u->drive, sizeof(u->drive), "%.11s", drive);
        /* A file that is not really a package is not listed at all - better than a card that cannot
           install. A PS4 package by pkg_file_facts, a PS5 one by its own header (A9): two small
           pieces of the file, not the whole thing, and once per (path, size, mtime). With the list
           full only a PS4 package can still take a row, so only the PS4 reader is asked. */
        int room = f->n4 + f->n5 < f->max;
        if (!usb_pkg_facts(full, &st, u, room))
            continue;
        if (!strcmp(u->plat, "PS5")) {
            if (room) f->out[f->max - 1 - f->n5++] = *u;          /* from the back */
        } else if (room || f->n5 > 0) {
            if (!room) f->n5--;                     /* the newest PS5 row, at out[n4], gives way */
            f->out[f->n4++] = *u;
        }
    }
    closedir(d);
}

static int usb_scan(usbpkg_t *out, int max) {
    usb_fill_t f;
    f.out = out;
    f.max = max;
    f.n4 = f.n5 = 0;
    pthread_mutex_lock(&g_usb_facts_lock);
    g_usb_facts_gen++;                    /* this scan: what it visits is kept (usb_facts_sweep) */
    pthread_mutex_unlock(&g_usb_facts_lock);
    for (int i = 0; i < 8 && f.n4 < max; i++) {
        char root[32], drv[12];
        snprintf(root, sizeof(root), "/mnt/usb%d", i);
        snprintf(drv, sizeof(drv), "usb%d", i);
        struct stat st;
        if (stat(root, &st) != 0 || !S_ISDIR(st.st_mode)) continue;
        usb_scan_dir(root, drv, &f, 0);
    }
    usb_facts_sweep();
    /* THE PS5 ROWS SIT AT THE BACK, the last one found first: put back in the order they were found,
       straight behind the PS4 rows - the PS4 packages first, as 3.99.5 listed them, then the PS5 ones */
    for (int a = max - f.n5, b = max - 1; a < b; a++, b--) {
        g_usb_one = out[a];
        out[a] = out[b];
        out[b] = g_usb_one;
    }
    if (f.n5 > 0 && max - f.n5 != f.n4)
        memmove(&out[f.n4], &out[max - f.n5], (size_t)f.n5 * sizeof(out[0]));
    return f.n4 + f.n5;
}

/* Title id out of a content id (EP0786-CUSA02365_00-... -> CUSA02365), empty if there is none. */
static void tid_from_cid(const char *cid, char *out, size_t outsz) {
    out[0] = 0;
    const char *d = cid ? strchr(cid, '-') : NULL;
    if (!d) return;
    d++;
    size_t k = 0;
    while (d[k] && d[k] != '_' && k + 1 < outsz) { out[k] = d[k]; k++; }
    out[k] = 0;
}

/* --------------------------------------------------------------- the file API
   Same shapes as the PS5 build so the companion's fs_read/fs_list/fs_write work unchanged. */

/* The answer to a path or a file name that cannot be used whole (qparam_fit): one sentence for each
   reason, every route, the PS5's. QFIT_REFUSAL picks it from qparam_fit's answer. */
#define PATH_TOO_LONG_JSON "{\"ok\":false,\"error\":\"path_too_long\",\"detail\":\"" \
    "That file name is too long for the console. Shorten it and send it again.\"}"
#define PATH_BAD_CHAR_JSON "{\"ok\":false,\"error\":\"bad_path\",\"detail\":\"" \
    "That file name has a character the console cannot use. Rename it and send it again.\"}"
#define QFIT_REFUSAL(r) ((r) == -2 ? PATH_BAD_CHAR_JSON : PATH_TOO_LONG_JSON)

/* ?path=, percent-decoded once, and absolute. 1 = `out` is the path; 0 = there is none, or it is
 * not absolute; -1 = it is longer than `out` holds, -2 = it holds a NUL (both answered with
 * QFIT_REFUSAL).
 *
 * NEVER A SHORTENED PATH. A path longer than the buffer used to be cut and used: a stat, a listing
 * or a read of an 1100-byte name answered for its first 1023 bytes, which is another file. */
static int fs_param_path(const char *rawpath, char *out, size_t outsz) {
    int r = qparam_fit(rawpath, "path", out, outsz);
    if (r <= 0) return r;
    return out[0] == '/';
}

/* WHERE DELETE MAY ACT, AND NOWHERE ELSE.
 *
 * The PS5 build keeps a boundary of the same shape and lets it cover the drives, because on that
 * console a drive holds folders the app itself fills: the backup watch folders and the cheat
 * library. A PS4 is the other way round. Here the drives hold THE OWNER'S PACKAGES - usb_scan()
 * walks /mnt/usb0..7 three levels deep and every package it finds is a row in /api/library - so a
 * delete that reached them would be deleting the library this shop exists to serve. The PS5's
 * delete lane learned the same lesson from the other end: a drive root is not a folder that exists
 * to hold our things, and treating it as one hands the owner's own files the rules that were
 * written for a scan folder.
 *
 * Nothing on this console needs more than this. The only caller that has ever had to remove a file
 * here is the deploy and cleanup probe the tools write into the shop's own folder and then ask us
 * to take away again.
 *
 * The folder itself is not deletable either way it is spelt: the root is compared WITH its
 * trailing slash and something has to follow that slash, so neither /data/pkg-mutant-shop nor
 * /data/pkg-mutant-shop/ passes and only a path INSIDE it does. Reads and listings stay unbounded,
 * exactly as on the PS5 - the whole point of them is the console's own databases - but an
 * unauthenticated GET that could unlink any path on a root process is an exposure with no user. */
static int fs_deletable_path(const char *p) {
    if (!p || p[0] != '/' || strstr(p, "..")) return 0;
    size_t n = strlen(SHOP_DATA_DIR "/");
    return !strncmp(p, SHOP_DATA_DIR "/", n) && p[n] != 0;
}

/* ONE REFUSAL FOR mkdir AND delete, THE PS5'S WORDS (3.99.4). The two consoles keep different
   delete scopes on purpose - see above; this one is the narrower and the safer - but a caller told
   "no" is told it the same way by either. */
#define FS_OUTSIDE_JSON "{\"ok\":false,\"error\":\"that path is outside the folders the shop may " \
    "change\"}"

/* WHERE mkdir MAY ACT: the PS5's boundary (its fs_mutable_path_allowed) less the extended drives a
 * PS4 does not have - /data/ and its /user/data/ alias, and a numbered USB drive - and never "..".
 * It had none: GET /api/fs/mkdir made a folder at ANY absolute path, ".." included. Measured:
 * /system_x/made, /newtop and /data/../escaped (so /escaped) were all created, as
 * root - and the same was reachable by POST and by HEAD. Every folder anything here asks for lies
 * inside these: the companion's cheat tree and thumbnails (/data/pkg-mutant-shop/...), the
 * emulators' folders (/data/<emulator>), a drive's own folders. tools/test_ps4_send_guards.py runs
 * it. */
static int fs_mkdir_path_allowed(const char *p) {
    if (!p || p[0] != '/' || strstr(p, "..")) return 0;
    if (!strncmp(p, "/data/", 6) || !strncmp(p, "/user/data/", 11)) return 1;
    if (strncmp(p, "/mnt/usb", 8)) return 0;
    size_t i = 8;
    while (p[i] >= '0' && p[i] <= '9' && i < 11) i++;
    return i > 8 && (p[i] == '/' || p[i] == 0);
}

/* ---- WHERE A SEND MAY WRITE (3.99.4) ---------------------------------------------------------
 * /api/fs/write took ANY absolute path. That was survivable while only the companion called it; a
 * phone can call it now, a typo in a folder box is a path, and a same-named file is replaced
 * without asking - so /system_data or the owner's own plugins.ini were one slip away. The roots
 * below are every place something real is sent to on a PS4:
 *   /data/            the shop's own folders, the payload folder, the emulators' folders;
 *   /mnt/usb<N>/      a USB drive, which is where PS4 owners keep packages;
 *   /user/download/   the one catalogue file that has to land there.
 * The rest of the path is the caller's; ".." anywhere is refused rather than reasoned about, a
 * control character is refused because it is never part of a real name, and a path that ends in
 * "/" names a folder, which a file cannot be written as. tools/test_ps4_send_guards.py runs this. */
static int fs_write_path_allowed(const char *p) {
    if (!p || p[0] != '/' || strstr(p, "..")) return 0;
    size_t L = strlen(p);
    if (L < 2 || L > 1000 || p[L - 1] == '/') return 0;
    for (size_t i = 0; i < L; i++)
        if ((unsigned char)p[i] < 0x20 || p[i] == 0x7F) return 0;
    size_t root = 0;
    if (!strncmp(p, "/data/", 6)) root = 6;
    else if (!strncmp(p, "/user/download/", 15)) root = 15;
    else if (!strncmp(p, "/mnt/usb", 8)) {
        size_t i = 8;
        while (p[i] >= '0' && p[i] <= '9' && i < 11) i++;
        if (i > 8 && p[i] == '/') root = i + 1;
    }
    return root && p[root] != 0 && p[root] != '/';
}

/* "/mnt/<drive>" for a path on a drive, so the drive itself can be asked whether it is there.
   0 when the path is not under /mnt/<something>. */
static int fs_drive_root(const char *p, char *out, size_t outsz) {
    if (!p || strncmp(p, "/mnt/", 5)) return 0;
    size_t k = 5;
    while (p[k] && p[k] != '/') k++;
    if (k == 5 || k >= outsz) return 0;
    memcpy(out, p, k);
    out[k] = 0;
    return 1;
}

/* IS THAT DRIVE REALLY PLUGGED IN? /mnt/usb0 and /mnt/usb1 exist on this console as empty folders
   with nothing in either slot, and a write there lands on the filesystem they SIT ON - the same
   trap send_devices documents, where seven phantom 512 KB drives were offered in every picker. A
   mounted drive has a different st_dev from /mnt itself; that is the whole test. */
static int fs_drive_mounted(const char *droot) {
    struct stat ds, ms;
    if (stat(droot, &ds) != 0 || !S_ISDIR(ds.st_mode)) return 0;
    if (stat("/mnt", &ms) != 0) return 1;        /* nothing to compare against - do not block */
    return ds.st_dev != ms.st_dev;
}

/* What a write of `len` bytes must leave room for: the file, plus 16 MB of slack for a small one
   and 256 MB for anything from 64 MB up - a filesystem at absolute zero is a different kind of bad,
   and the 256 MB is the margin the download lane has always kept. */
static long long fs_write_need(long long len) {
    if (len < 0) len = 0;
    long long slack = (len < (64LL << 20)) ? (16LL << 20) : (256LL << 20);
    /* SATURATE, NEVER WRAP. A length near the top of the range plus the slack overflowed into a
       negative "need", and every drive has room for a negative number of bytes. fs_parse_len
       already refuses anything over 1 PiB; this is the floor under that. */
    if (len > LLONG_MAX - slack) return LLONG_MAX;
    return len + slack;
}

/* THE SIZE A REQUEST STATES, READ AS A NUMBER OR NOT AT ALL (3.99.4). atoll() read "abc" as 0 and
   "-5" as -5, and took 9223372036854775807 at its word - which, plus the room check's slack, came
   out negative, so "is there room?" answered yes for a request no drive could hold. Spaces either
   side are allowed; a sign, any other character, or more than FS_LEN_MAX is refused. 0 with the
   number in *out, -1 when it is not a number, -2 when it is larger than FS_LEN_MAX. */
#define FS_LEN_MAX (1LL << 50)          /* 1 PiB - past any drive this console can mount */
static int fs_parse_len(const char *s, long long *out) {
    *out = 0;
    if (!s) return -1;
    while (*s == ' ' || *s == '\t') s++;
    if (*s < '0' || *s > '9') return -1;
    long long v = 0;
    int big = 0;
    for (; *s >= '0' && *s <= '9'; s++)
        if (!big && (v = v * 10 + (*s - '0')) > FS_LEN_MAX) big = 1;
    while (*s == ' ' || *s == '\t') s++;
    if (*s && *s != '\r' && *s != '\n') return -1;
    if (big) return -2;
    *out = v;
    return 0;
}

/* Free bytes on the filesystem `path` would land on, asked of the deepest folder that already
   exists (the file's own folders may not have been made yet). -1 when nothing can be asked. */
static long long fs_free_for(const char *path) {
    char d[1100];
    snprintf(d, sizeof(d), "%s", path);
    for (;;) {
        char *sl = strrchr(d, '/');
        if (!sl) return -1;
        if (sl == d) d[1] = 0; else *sl = 0;
        struct statvfs v;
        if (statvfs(d, &v) == 0) return (long long)v.f_bavail * (long long)v.f_frsize;
        if (!strcmp(d, "/")) return -1;
    }
}

/* GET /api/fs/stat?path=  ->  {"ok":true,"path","exists","dir","size","mtime","mounted"}
 *
 * A MISSING FILE IS AN ANSWER, NOT AN ERROR (3.99.4). Send asks this before every upload - is the
 * .part from a broken send still here, and how big; is the drive plugged in - and "it is not there"
 * is the commonest reply of all. It used to be a 404 with ok:false, which a caller cannot tell
 * apart from a console that refused to answer. `mounted` is about the drive a /mnt/<x>/ path is
 * on; anything else lives on the console's own storage and reads true.
 *
 * NO SIZE FOR A FILE THAT IS NOT THERE - the field is left out rather than sent as 0, the same
 * answer the PS5 gives. The page's existing data-file lane decides "it is theirs, leave it" from
 * `size != null`, and a 0 would have read as a file that exists. */
static void fs_send_stat(int fd, const char *path) {
    struct stat st;
    int exists = (stat(path, &st) == 0);
    int mounted = 1;
    char droot[64];
    if (fs_drive_root(path, droot, sizeof(droot))) mounted = fs_drive_mounted(droot);
    char esc[1100], o[1400];
    json_escape(path, esc, sizeof(esc));
    if (!exists) {
        snprintf(o, sizeof(o),
                 "{\"ok\":true,\"path\":\"%s\",\"exists\":false,\"dir\":false,\"mounted\":%s}",
                 esc, mounted ? "true" : "false");
        send_json(fd, o);
        return;
    }
    snprintf(o, sizeof(o),
             "{\"ok\":true,\"path\":\"%s\",\"exists\":true,\"dir\":%s,\"size\":%lld,\"mtime\":%lld,"
             "\"mounted\":%s}",
             esc, S_ISDIR(st.st_mode) ? "true" : "false",
             (long long)st.st_size, (long long)st.st_mtime, mounted ? "true" : "false");
    send_json(fd, o);
}

#define FS_LIST_START (1 * 1024 * 1024)
#define FS_LIST_MAX   (8 * 1024 * 1024)

static void fs_send_list(int fd, const char *path) {
    DIR *d = opendir(path);
    if (!d) {
        send_status(fd, "404 Not Found", "application/json",
                    "{\"ok\":false,\"error\":\"cannot open directory\"}");
        return;
    }
    size_t cap = FS_LIST_START, len = 0;
    char *out = (char *)malloc(cap);
    if (!out) { closedir(d); send_json(fd, "{\"ok\":false,\"error\":\"oom\"}"); return; }
    len += (size_t)snprintf(out + len, cap - len, "{\"ok\":true,\"entries\":[");
    int wrote = 0, truncated = 0;
    struct dirent *e;
    while ((e = readdir(d))) {
        if (!strcmp(e->d_name, ".") || !strcmp(e->d_name, "..")) continue;
        char full[1200];
        snprintf(full, sizeof(full), "%s/%s", path, e->d_name);
        struct stat st;
        if (stat(full, &st) != 0) continue;
        char esc[600];
        json_escape(e->d_name, esc, sizeof(esc));
        if (len + strlen(esc) + 160 >= cap) {
            if (cap >= FS_LIST_MAX) { truncated = 1; break; }
            size_t ncap = cap * 2;
            if (ncap > FS_LIST_MAX) ncap = FS_LIST_MAX;
            char *n = (char *)realloc(out, ncap);
            if (!n) { truncated = 1; break; }
            out = n; cap = ncap;
        }
        len += (size_t)snprintf(out + len, cap - len,
                                "%s{\"name\":\"%s\",\"dir\":%s,\"size\":%lld,\"mtime\":%lld}",
                                wrote ? "," : "", esc, S_ISDIR(st.st_mode) ? "true" : "false",
                                (long long)st.st_size, (long long)st.st_mtime);
        wrote++;
    }
    closedir(d);
    len += (size_t)snprintf(out + len, cap - len, "],\"count\":%d,\"truncated\":%s}",
                            wrote, truncated ? "true" : "false");
    send_json(fd, out);
    free(out);
}

/* `req` is the whole request, so this can read a Range header; NULL means "no range", which is
   what every caller that does not have the request text passes. */
static void fs_send_read_ranged(int fd, const char *path, const char *req) {
    int f = open(path, O_RDONLY);
    if (f < 0) {
        send_status(fd, "404 Not Found", "application/json", "{\"ok\":false,\"error\":\"cannot open\"}");
        return;
    }
    struct stat st;
    if (fstat(f, &st) != 0 || !S_ISREG(st.st_mode)) {
        close(f);
        send_status(fd, "400 Bad Request", "application/json",
                    "{\"ok\":false,\"error\":\"not a regular file\"}");
        return;
    }

    /* EVERYTHING HERE IS 64-BIT ON PURPOSE. A PS4 game package is routinely over 4 GB - the one
       that prompted this is 11,409,948,672 bytes - and the reason this route exists at all is
       that GoldHEN's FTP reports such a file's size modulo 2^32 and refuses to seek past 2 GB.
       Repeating either mistake here would make this no better than the thing it replaces. */
    long long size = (long long)st.st_size;
    long long start = 0, end = size - 1;
    int partial = 0;

    const char *h = req ? strcasestr_local(req, "\nRange:") : NULL;
    if (h) {
        const char *p = strchr(h, ':');
        if (p) {
            p++;
            while (*p == ' ' || *p == '\t') p++;
            if (!strncasecmp(p, "bytes=", 6)) {
                p += 6;
                const char *dash = strchr(p, '-');
                if (dash) {
                    char a[32] = {0}, b[32] = {0};
                    size_t an = (size_t)(dash - p);
                    if (an < sizeof(a)) memcpy(a, p, an);
                    const char *q = dash + 1;
                    size_t bn = 0;
                    while (q[bn] && q[bn] != '\r' && q[bn] != '\n' && q[bn] != ',' && bn < sizeof(b) - 1) bn++;
                    memcpy(b, dash + 1, bn);
                    if (!a[0] && b[0]) {                 /* bytes=-N : the LAST N bytes */
                        long long n = strtoll(b, NULL, 10);
                        if (n > 0) { start = size > n ? size - n : 0; end = size - 1; partial = 1; }
                    } else if (a[0]) {
                        start = strtoll(a, NULL, 10);
                        if (b[0]) {
                            long long e = strtoll(b, NULL, 10);
                            if (e < end) end = e;
                        }
                        partial = 1;
                    }
                }
            }
        }
    }

    char cors[CORS_LINE_MAX];                     /* who may read it - see cors_line */
    cors_line(fd, cors, sizeof(cors));
    if (partial && (start < 0 || start >= size || start > end)) {
        char h416[200 + CORS_LINE_MAX];
        int n416 = snprintf(h416, sizeof(h416),
                            "HTTP/1.1 416 Range Not Satisfiable\r\nContent-Range: bytes */%lld\r\n"
                            "Content-Length: 0\r\n%s"
                            "Connection: close\r\n\r\n", size, cors);
        write_all(fd, h416, (size_t)n416);
        close(f);
        return;
    }

    long long length = end - start + 1;
    char hdr[400 + CORS_LINE_MAX];
    int hn;
    if (partial) {
        hn = snprintf(hdr, sizeof(hdr),
                      "HTTP/1.1 206 Partial Content\r\nContent-Type: application/octet-stream\r\n"
                      "Content-Length: %lld\r\nContent-Range: bytes %lld-%lld/%lld\r\n"
                      "Accept-Ranges: bytes\r\nCache-Control: no-store\r\n"
                      "%sConnection: close\r\n\r\n",
                      length, start, end, size, cors);
    } else {
        hn = snprintf(hdr, sizeof(hdr),
                      "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\n"
                      "Content-Length: %lld\r\nAccept-Ranges: bytes\r\n"
                      "Cache-Control: no-store\r\n"
                      "%sConnection: close\r\n\r\n",
                      size, cors);
    }
    write_all(fd, hdr, (size_t)hn);

    if (start && lseek(f, (off_t)start, SEEK_SET) < 0) { close(f); return; }
    char small[BULK_BUF_SMALL];
    size_t bufsz = 0;
    char *buf = bulk_buf_get(small, &bufsz);
    long long left = length;
    while (left > 0) {
        size_t want = left > (long long)bufsz ? bufsz : (size_t)left;
        ssize_t r = read(f, buf, want);
        if (r <= 0) break;
        if (write_all(fd, buf, (size_t)r) != 0) break;
        left -= r;
    }
    bulk_buf_free(buf, small);
    close(f);
}

static void fs_send_read(int fd, const char *path) {
    fs_send_read_ranged(fd, path, NULL);
}

/* A REFUSAL THE BROWSER CAN ACTUALLY READ. Every early "no" on the upload route - not allowed, drive
   not there, no room, wrong offset - is sent while the far end is still pushing its body. Closing a
   socket with unread bytes in it makes the kernel answer with a reset, and a browser that sees the
   reset first reports a network error and throws our sentence away - so Send would say "the console
   did not answer" about a console that said exactly what was wrong. Half-close, then swallow what is
   still arriving for a moment, bounded in both bytes and time so a multi-GB upload cannot hold this
   thread: the reply is on the wire by then. */
static void fs_refuse_as(int cl, const char *status, const char *ctype, const char *body) {
    send_status(cl, status, ctype, body);
    shutdown(cl, SHUT_WR);
    struct timeval to;
    to.tv_sec = 1; to.tv_usec = 0;
    setsockopt(cl, SOL_SOCKET, SO_RCVTIMEO, &to, sizeof(to));
    char sink[4096];
    long long left = 16LL << 20;
    long long until = now_ms() + 2000;
    while (left > 0 && now_ms() < until) {
        ssize_t r = read(cl, sink, sizeof(sink));
        if (r <= 0) break;
        left -= r;
    }
}

static void fs_refuse(int cl, const char *status, const char *body) {
    fs_refuse_as(cl, status, "application/json", body);
}

/* A header, searched for only inside the header, and only where a header can begin: at the start
   of a line. The request buffer also holds the first piece of the BODY, which is arbitrary bytes -
   a file that happens to contain "content-length:" must not be able to answer for a header the
   client never sent - and a match anywhere in a line let X-Content-Length:, Original-Content-Length:
   or a path such as /data/content-length:9 in the request target stand in for the real one. The
   request line is never a header, so the very first byte is never a match either. */
static const char *hdr_find(const char *req, int header_len, const char *name) {
    size_t n = strlen(name);
    for (int i = 1; i + (int)n <= header_len; i++) {
        if (req[i - 1] != '\n') continue;
        size_t k = 0;
        while (k < n) {
            char a = req[i + (int)k], b = name[k];
            if (a >= 'A' && a <= 'Z') a = (char)(a - 'A' + 'a');
            if (a != b) break;
            k++;
        }
        if (k == n) return req + i;
    }
    return NULL;
}

/* WHERE THE REQUEST'S HEADER ENDS: its length with the blank line, or 0 when no blank line is in
   the first `n` bytes. The first blank line of EITHER kind ends it - "\r\n\r\n", or the bare "\n\n"
   of a hand-typed request - for the upload and the generic POST alike, so the two can never
   disagree about where a body starts. The upload knew only "\r\n\r\n": a tool's bare-"\n\n" header
   was refused as one that never ended, and one whose BODY held "\r\n\r\n" had the body's first bytes
   taken for header, so the file was written without them. */
static int header_end(const char *buf, int n) {
    for (int i = 0; i + 1 < n; i++) {
        if (buf[i] == '\n' && buf[i + 1] == '\n') return i + 2;
        if (buf[i] == '\r' && i + 3 < n && buf[i + 1] == '\n' && buf[i + 2] == '\r' &&
            buf[i + 3] == '\n')
            return i + 4;
    }
    return 0;
}

/* A NUL IN THE HEADER IS NOT A HEADER (3.99.4). Every reader of it here - the Host test, the
   origin tests, the page's mark, Content-Length - is a C-string search and stops at the first NUL,
   so a line after one was never seen: a "Host: evil.example" placed after a NUL byte met the Host
   gate as no Host at all, and an upload whose header held one was written. No browser can send a
   NUL in a header; whatever does is refused, on every route (the PS5 reads its header with strstr,
   so there a NUL already reads as a header that never ended). 1 when a NUL comes before the blank
   line - or anywhere, when there is no blank line. */
static int header_nul(const char *buf, int n) {
    int hl = header_end(buf, n);
    return memchr(buf, 0, (size_t)(hl ? hl : n)) != NULL;
}

/* The header's length when it ended AND holds no NUL - what the upload and the generic POST take for
   a whole header - else 0, which both answer 431 header_incomplete, as the PS5 does. */
static int header_whole(const char *buf, int n) {
    return header_nul(buf, n) ? 0 : header_end(buf, n);
}

/* ---- ONE WRITER PER FILE (3.99.4) -------------------------------------------------------------
 * A phone whose Wi-Fi dropped leaves its connection behind: the thread serving it sits in read()
 * for up to 120 s, holding up to a megabyte it has received and not yet written. The page gives up
 * sooner, asks how big the .part is and resumes from there - and when the old thread finally woke,
 * it wrote its held bytes too, onto the end of the file the newer try had already finished and
 * renamed. Measured in a harness around this very code: a 3,000,000-byte file came out 3,100,000.
 *
 * So every upload in progress is listed here by its destination, and a newer upload of the same
 * file - or a /api/fs/check about it - first ends the earlier one: shutdown() makes its read()
 * return, it writes what it holds, leaves the list, and only THEN is the .part measured, so the
 * offset check sees every byte the console really has (a .part the old writer just grew answers
 * 409 offset_mismatch with the true size, which the page retries from). A writer that has not left
 * after 10 s is reported as busy rather than raced. The .part is never opened for appending either
 * (see fs_recv_write), so even a writer this list did not stop rewrites the same bytes at the same
 * offsets instead of adding them to the end.
 *
 * THE NEWEST REQUEST WINS, BY TICKET - the PS5's rule. Two tries waiting for one file used to poll
 * side by side, and whichever woke first after the old writer left took the file; the other then
 * shut ITS socket down. Measured in a harness around this code: the OLDER of two waiters won 10
 * times in 12, and the newer try - the one the page was waiting on - was cut off without a reply.
 * Now every request takes a ticket as it arrives and waits in the list under it. Only the highest
 * ticket may take the file once it is free, and an older waiter that sees a newer ticket answers
 * busy at once: it claims nothing and shuts nothing down.
 *
 * ONLY A NEWER WRITE TAKES OVER (as on the PS5). A check waits in the list too, but as
 * FS_FLY_CHECKS, which the newer-ticket test skips: it never writes the file, so it must never
 * displace a write that is waiting for it. Measured there: a write waiting behind a stale try and a
 * check that came after it - the write was told busy, the check answered its size, and nobody
 * wrote the file. A check still yields to a write newer than itself.
 *
 * A CHECK CUTS OFF ONLY THE TRY IT CAME ABOUT - the holder that was there when it arrived. A write
 * that takes the file while the check waits (the older waiter, once the stale try has gone) is the
 * very upload the page is about to continue, so to the check it is busy, never shut down.
 *
 * ONLY THE PAGE'S OWN SCRIPT CUTS AN UPLOAD OFF (may_kick = request_may_kick, as on the PS5).
 * Every check used to end the file's running writer, so any page on the network could cut a
 * multi-GB upload off with an <img> pointed at a guessed path - measured: such a check answered 200
 * and the upload was gone. The Sec-Fetch headers that were meant to tell the two apart never reach
 * this console's plain-http private address (Chrome 155, measured on the PS5), so the proof is the
 * page's own mark, X-PMS-Request: 1, which no <img>, no <form> and no other site's page can send
 * here. Without it nothing is shut down: a check takes no place in the order and does not wait - a
 * file still being written is simply busy - and a write still waits its turn like any write (a newer
 * one still takes over from it), up to FS_FLY_WAIT_MS for the earlier try to finish on its own,
 * then busy with what the .part holds. */
#define FS_FLY_MAX     16
#define FS_FLY_WAIT_MS 10000
#define FS_FLY_STEP_MS 20
#define FS_FLY_HOLDS   1                /* writing the file */
#define FS_FLY_WAITS   2                /* a write waiting for it, under its ticket */
#define FS_FLY_CHECKS  3                /* a check waiting for it - it never writes the file */
#define FS_FLY_FREE        1            /* fs_fly_enter: the file is this request's to go on with */
#define FS_FLY_BUSY        0            /* ...an earlier try is still writing it */
#define FS_FLY_SUPERSEDED (-1)          /* ...a newer write of the same file took over */
#define FS_SUPERSEDED_JSON "{\"ok\":false,\"error\":\"busy\",\"superseded\":true,\"detail\":\"A " \
    "newer send of this same file has taken over. Let that one finish, or send it again.\"}"
static pthread_mutex_t g_fs_fly_lock = PTHREAD_MUTEX_INITIALIZER;
static struct { int state, fd; unsigned gen; char path[1024]; } g_fs_fly[FS_FLY_MAX];
static unsigned g_fs_fly_gen;

/* Wait until no earlier request is writing `path`, ending it first when may_kick allows. With
   fd >= 0 the caller is then listed as the file's writer (pair with fs_fly_leave); with fd < 0 it
   only asks. FS_FLY_FREE when the path is this request's now; FS_FLY_BUSY when an earlier writer is
   still there after FS_FLY_WAIT_MS, or is one this check may not end; FS_FLY_SUPERSEDED when a
   NEWER write of the same file arrived while this one waited. A full list carries on without
   listing the caller, which is how every upload behaved before the list existed. */
static int fs_fly_enter(const char *path, int fd, int may_kick) {
    int claim = fd >= 0, ordered = claim || may_kick;
    int me = -1, free_now = FS_FLY_FREE, kicked_any = 0, looked = 0;
    unsigned kicked = 0, found = 0;
    pthread_mutex_lock(&g_fs_fly_lock);
    unsigned ticket = ++g_fs_fly_gen;
    for (int i = 0; ordered && i < FS_FLY_MAX; i++) {
        if (g_fs_fly[i].state) continue;
        g_fs_fly[i].state = claim ? FS_FLY_WAITS : FS_FLY_CHECKS;
        g_fs_fly[i].fd = fd;
        g_fs_fly[i].gen = ticket;
        snprintf(g_fs_fly[i].path, sizeof(g_fs_fly[i].path), "%s", path);
        me = i;
        break;
    }
    for (int waited = 0;; waited += FS_FLY_STEP_MS) {
        int at = -1, newer = 0;
        for (int i = 0; i < FS_FLY_MAX; i++) {
            if (i == me || !g_fs_fly[i].state || strcmp(g_fs_fly[i].path, path)) continue;
            /* A WRITE that arrived later (wrap-safe). A check never takes the file over. */
            if (g_fs_fly[i].state != FS_FLY_CHECKS && (int)(g_fs_fly[i].gen - ticket) > 0)
                newer = 1;
            if (g_fs_fly[i].state == FS_FLY_HOLDS) at = i;
        }
        if (!looked) {                                        /* the holder there on arrival */
            found = at >= 0 ? g_fs_fly[at].gen : 0;
            looked = 1;
        }
        if (newer && ordered) { free_now = FS_FLY_SUPERSEDED; break; }   /* that one goes ahead */
        if (at < 0) break;                                    /* nobody is writing it */
        if (!may_kick && !claim) { free_now = FS_FLY_BUSY; break; }   /* a check with no mark */
        /* a write that took the file after this check came is not the try it came about */
        if (!claim && g_fs_fly[at].gen != found) { free_now = FS_FLY_BUSY; break; }
        /* ONCE PER WRITER, AND ONLY WHILE IT IS LISTED - and only by a request that may cut one
           off; a write without the mark waits for it instead. A writer closes its socket after
           leaving this list, never before, so the fd named here is still that writer's and cannot
           be a connection that has since been given the same number. */
        if (may_kick && (!kicked_any || g_fs_fly[at].gen != kicked)) {
            kicked_any = 1;
            kicked = g_fs_fly[at].gen;
            shutdown(g_fs_fly[at].fd, SHUT_RDWR);
            ilog("fs/write: a newer try for %s arrived - ending the earlier one", path);
        }
        if (waited >= FS_FLY_WAIT_MS) { free_now = FS_FLY_BUSY; break; }
        pthread_mutex_unlock(&g_fs_fly_lock);
        usleep(FS_FLY_STEP_MS * 1000);
        pthread_mutex_lock(&g_fs_fly_lock);
    }
    if (free_now == FS_FLY_FREE && claim) {
        if (me >= 0) {
            g_fs_fly[me].state = FS_FLY_HOLDS;              /* its ticket stays its generation */
            me = -1;
        } else {
            for (int i = 0; i < FS_FLY_MAX; i++) {
                if (g_fs_fly[i].state) continue;
                g_fs_fly[i].state = FS_FLY_HOLDS;
                g_fs_fly[i].fd = fd;
                g_fs_fly[i].gen = ticket;
                snprintf(g_fs_fly[i].path, sizeof(g_fs_fly[i].path), "%s", path);
                break;
            }
        }
    }
    if (me >= 0) {
        g_fs_fly[me].state = 0;
        g_fs_fly[me].fd = -1;
        g_fs_fly[me].path[0] = 0;
    }
    pthread_mutex_unlock(&g_fs_fly_lock);
    return free_now;
}

static void fs_fly_leave(int fd) {
    if (fd < 0) return;
    pthread_mutex_lock(&g_fs_fly_lock);
    for (int i = 0; i < FS_FLY_MAX; i++)
        if (g_fs_fly[i].state == FS_FLY_HOLDS && g_fs_fly[i].fd == fd) {
            g_fs_fly[i].state = 0;
            g_fs_fly[i].fd = -1;
            g_fs_fly[i].path[0] = 0;
        }
    pthread_mutex_unlock(&g_fs_fly_lock);
}

/* How many files are arriving now: our own hand-over ends this process, and they with it. */
static int fs_fly_count(void) {
    int n = 0;
    pthread_mutex_lock(&g_fs_fly_lock);
    for (int i = 0; i < FS_FLY_MAX; i++) n += g_fs_fly[i].state == FS_FLY_HOLDS;
    pthread_mutex_unlock(&g_fs_fly_lock);
    return n;
}

/* ---- THE GUARDS A SEND MEETS, SHARED BY fs/write AND fs/check (3.99.4) ------------------------
 * One copy, so the question "would this upload be taken?" can never get a different answer from
 * the upload itself. Each fills `no` with the status and JSON a refusal is answered with.
 *
 * THE PS5'S ORDER, CHECK FOR CHECK, so one malformed request gets one answer from either console:
 * the length first (a Content-Length, or a check's size, that is not a plain number up to 1 PiB is
 * 413 too_large - and a check with no usable size is 400 bad_size), then the path (400, or 400
 * path_too_long for one too long to read whole, then 403), then a MISSING Content-Length (411),
 * then the offset (400 bad_offset: not a byte count, past 1 PiB, or for a check past the size),
 * then the disk (fs_guard_disk). The two consoles used to disagree on four malformed requests.
 * Nothing the page sends today, but the page and the companion act on the error code, never on
 * which console gave it. */
/* AND THE PS5'S SENTENCES (3.99.4): one detail per code on both consoles - the PS5's, except
 * bad_size, whose PS5 wording names a query parameter where it should say what happened; that one
 * is this console's. Every code and status was already the same. */
typedef struct { const char *status; char body[440]; } fs_no_t;

static void fs_no(fs_no_t *no, const char *status, const char *body) {
    no->status = status;
    snprintf(no->body, sizeof(no->body), "%s", body);
}

#define FS_TOO_LARGE "{\"ok\":false,\"error\":\"too_large\",\"detail\":\"The upload did not give a " \
                     "size this console can take, so nothing was written. Send the file again.\"}"

/* ?path= is there, whole, absolute, and inside the roots a Send may write to. */
static int fs_guard_path(const char *rawpath, char *path, size_t psz, fs_no_t *no) {
    int r = fs_param_path(rawpath, path, psz);
    if (r < 0) {
        fs_no(no, "400 Bad Request", QFIT_REFUSAL(r));
        return 0;
    }
    if (!r) {
        fs_no(no, "400 Bad Request", "{\"ok\":false,\"error\":\"absolute ?path= required\"}");
        return 0;
    }
    if (!fs_write_path_allowed(path)) {
        fs_no(no, "403 Forbidden",
              "{\"ok\":false,\"error\":\"path_not_allowed\",\"detail\":\"Files can be sent to /data, "
              "/user/download or a USB drive, and on a PS5 to an extended drive too - not to that "
              "folder.\"}");
        return 0;
    }
    return 1;
}

/* A BYTE COUNT IN THE QUERY (offset=, size=), READ EXACTLY AS THE PS5'S q_number READS ONE. 1 with
 * the number in *out; 0 when it is absent or empty; -1 when it is not a byte count (not all digits,
 * more than 16 significant digits, longer than this reads, or holding a NUL); -2 when it is more
 * than FS_LEN_MAX.
 *
 * NEVER A CUT NUMBER. This read the value into 32 bytes and qparam stops there without a word, so
 * offset=<forty zeros>7 became thirty-one zeros - 0, a NEW part: the one being resumed was
 * truncated and the 3 bytes that followed were answered 200 as the whole file. Every character is
 * a digit or the value is refused, leading zeros are still a number (000 is 0, <forty zeros>7 is
 * 7), and a value that does not fit is refused, never shortened. */
#define FS_Q_DIGITS 16                  /* 2^50, FS_LEN_MAX, is 16 digits */
static int fs_q_number(const char *rawpath, const char *key, long long *out) {
    char b[64] = {0};
    long long v = 0;
    *out = 0;
    int fit = qparam_fit(rawpath, key, b, sizeof(b));
    if (fit < 0) return -1;             /* first: offset=%00 is not "no offset", nor a number */
    if (fit == 0 || !b[0]) return 0;
    for (const char *c = b; *c; c++)
        if (*c < '0' || *c > '9') return -1;
    const char *d = b;
    while (*d == '0' && d[1]) d++;
    if (strlen(d) > FS_Q_DIGITS) return -1;
    for (; *d; d++) {
        v = v * 10 + (*d - '0');
        if (v > FS_LEN_MAX) return -2;
    }
    *out = v;
    return 1;
}

/* ?offset= - absent, empty or 0 starts a new .part whatever is there; n > 0 continues one that must
   be exactly n bytes. Not a byte count, past 1 PiB, or past `most` is 400 bad_offset: an offset
   over 1 PiB used to pass here and come back as 409 offset_mismatch, and a check's offset past its
   size as bad_size - the PS5 calls both a bad offset. `most` is a check's whole size; a write
   passes -1, because its body is only the rest of the file and says nothing about where it ends. */
static int fs_guard_offset(const char *rawpath, long long most, long long *off, fs_no_t *no) {
    int r = fs_q_number(rawpath, "offset", off);
    if (r < 0 || (r == 1 && most >= 0 && *off > most)) {
        *off = 0;
        fs_no(no, "400 Bad Request",
              "{\"ok\":false,\"error\":\"bad_offset\",\"detail\":\"That offset is not a byte count "
              "inside this file - send it again from the start.\"}");
        return 0;
    }
    return 1;
}

/* ?resume= - any value but "" and "0" keeps a broken part, as on the PS5 - READ WHOLE (N5). It was
   read with plain qparam into 8 bytes, so resume=%00 counted as "no resume" (a broken send then
   deleted the very part the page meant to continue) and resume=12345678 was cut to 7 bytes and
   counted as yes. A value that does not fit, or holds a NUL, is not one this console can read
   either way: 400 bad_resume, the PS5's answer, after the offset and before anything asks the disk.
   1 with *resume set; 0 with `no` filled. */
#define FS_BAD_RESUME_JSON "{\"ok\":false,\"error\":\"bad_resume\",\"detail\":\"That send asked to " \
    "keep a broken part in a way the console cannot read, so nothing was written. Send the file " \
    "again.\"}"
static int fs_guard_resume(const char *rawpath, int *resume, fs_no_t *no) {
    char rb[8] = {0};
    int fit = qparam_fit(rawpath, "resume", rb, sizeof(rb));
    *resume = fit == 1 && rb[0] && strcmp(rb, "0");
    if (fit < 0) {
        fs_no(no, "400 Bad Request", FS_BAD_RESUME_JSON);
        return 0;
    }
    return 1;
}

/* The checks that need the disk, in the order a Send is answered: the drive is plugged in (409
 * drive_not_mounted); no earlier try is still writing this file (409 busy - see fs_fly_enter, which
 * ends one that is); the .part ends where this piece starts (409 offset_mismatch); and there is room
 * for `want` more bytes plus fs_write_need's slack (507 no_space). With fd >= 0 the caller is listed
 * as the file's writer when - and only when - every check passes; fd < 0 asks without listing.
 * may_kick: this request may end an earlier try still writing the file (see fs_fly_enter) - only
 * one the page's own script marked (request_may_kick); without it a write waits and a check asks.
 * *have is the .part's size (-1 for none), *need and *freeb what the room check compared. */
static int fs_guard_disk(const char *path, const char *part, long long off, long long want, int fd,
                         int may_kick, long long *have, long long *need, long long *freeb,
                         fs_no_t *no) {
    struct stat ps;
    char droot[64];
    *have = -1;
    *need = fs_write_need(want);
    *freeb = -1;
    if (fs_drive_root(path, droot, sizeof(droot)) && !fs_drive_mounted(droot)) {
        fs_no(no, "409 Conflict",
              "{\"ok\":false,\"error\":\"drive_not_mounted\",\"detail\":\"That drive is not "
              "connected. Plug it in, or choose another drive.\"}");
        return 0;
    }
    int free_now = fs_fly_enter(path, fd, may_kick);
    *have = (stat(part, &ps) == 0 && S_ISREG(ps.st_mode)) ? (long long)ps.st_size : -1;
    if (free_now == FS_FLY_SUPERSEDED) {
        /* A NEWER SEND OF THIS FILE TOOK OVER - not an earlier one still arriving, so it says
           which. Still "busy", so the page's retry rule applies to it as before. */
        fs_no(no, "409 Conflict", FS_SUPERSEDED_JSON);
        return 0;
    }
    if (free_now != FS_FLY_FREE) {
        no->status = "409 Conflict";
        snprintf(no->body, sizeof(no->body),
                 "{\"ok\":false,\"error\":\"busy\",\"have\":%lld,\"detail\":\"That file is still "
                 "arriving from an earlier try. Wait a moment and send it again.\"}", *have);
        return 0;
    }
    if (off > 0 && *have != off) {
        if (fd >= 0) fs_fly_leave(fd);
        no->status = "409 Conflict";
        snprintf(no->body, sizeof(no->body),
                 "{\"ok\":false,\"error\":\"offset_mismatch\",\"have\":%lld,\"detail\":\"The "
                 "part already on the console does not end where this piece starts - continue from "
                 "the size it reports.\"}", *have);
        return 0;
    }
    *freeb = fs_free_for(path);
    if (*freeb >= 0 && *freeb < *need) {
        if (fd >= 0) fs_fly_leave(fd);
        no->status = "507 Insufficient Storage";
        snprintf(no->body, sizeof(no->body),
                 "{\"ok\":false,\"error\":\"no_space\",\"need\":%lld,\"free\":%lld,\"detail\":"
                 "\"Not enough room on that drive - this needs %lld MB and it has %lld MB free.\"}",
                 *need, *freeb, *need >> 20, *freeb >> 20);
        return 0;
    }
    return 1;
}

/* GET /api/fs/check?path=<abs>&size=<bytes>[&offset=<n>] - would POST /api/fs/write take this?
 *
 * Every refusal fs/write gives before it creates anything, asked BEFORE a byte is sent: the same
 * guards in the same order, the same JSON under the same status, and nothing written. fs/write can
 * only refuse while the client is still pushing its body, and a client that is still sending
 * often meets that refusal as a connection reset - a phone's browser, or the companion, which sends
 * the whole body before it reads - so "the drive is full" arrived as "the console went away", after
 * gigabytes. `size` is the whole file; the piece fs/write would be sent is size - offset, and that
 * is what the room check is asked about. An earlier try still writing this file is ended and waited
 * for here as well - when may_kick allows it (see fs_check_route) - so `have` is every byte the
 * console really holds; without it a file still being written is simply busy.
 *   200 {"ok":true,"path":"..","free":<bytes, -1 when the drive cannot say>,"need":<bytes>,
 *        "have":<.part size, -1 for none>}
 *   400 bad_size (no size, or not a byte count - see fs_q_number) or 413 too_large (over 1 PiB)
 *   first, as fs/write asks about its Content-Length first; then exactly what fs/write answers, in
 *   its order: 400 (path_too_long, or no absolute path), 403,
 *   400 bad_offset (an offset past the size too), 400 bad_resume (a resume= it cannot read whole),
 *   409 drive_not_mounted / busy / offset_mismatch, 507 no_space. Read-only, so not in
 *   route_changes_state. */
static void fs_send_check(int fd, const char *rawpath, int may_kick) {
    char path[1024] = {0};
    fs_no_t no;
    long long size = 0, off = 0;
    int sr = fs_q_number(rawpath, "size", &size);
    if (sr == 0 || sr == -1) {
        send_status(fd, "400 Bad Request", "application/json",
                    "{\"ok\":false,\"error\":\"bad_size\",\"detail\":\"The console was not told the "
                    "file's size in bytes, so it could not check for room. Send the file again.\"}");
        return;
    }
    if (sr == -2) {
        send_status(fd, "413 Payload Too Large", "application/json", FS_TOO_LARGE);
        return;
    }
    int resume = 0;                       /* a check keeps nothing, but asks in the write's order */
    if (!fs_guard_path(rawpath, path, sizeof(path), &no) ||
        !fs_guard_offset(rawpath, size, &off, &no) ||
        !fs_guard_resume(rawpath, &resume, &no)) {
        send_status(fd, no.status, "application/json", no.body);
        return;
    }
    (void)resume;
    char part[1100];
    snprintf(part, sizeof(part), "%s.part", path);
    long long hv = -1, need = 0, freeb = -1;
    if (!fs_guard_disk(path, part, off, size - off, -1, may_kick, &hv, &need, &freeb, &no)) {
        send_status(fd, no.status, "application/json", no.body);
        return;
    }
    char esc[1100], o[1400];
    json_escape(path, esc, sizeof(esc));
    snprintf(o, sizeof(o), "{\"ok\":true,\"path\":\"%s\",\"free\":%lld,\"need\":%lld,\"have\":%lld}",
             esc, freeb, need, hv);
    send_json(fd, o);
}

static int request_may_kick(const char *);

/* GET or POST /api/fs/check, from either half of the server. `req` is the request's own header,
 * NULL when the caller has none.
 *
 * IT MAY END AN EARLIER TRY ONLY WHEN THE PAGE'S SCRIPT ASKED, with X-PMS-Request: 1 - the PS5's
 * rule (request_may_kick). The page checks just before it sends a file again, so its check cuts a
 * stale try off and learns the true size; but a check loaded as an <img> by any page on the network
 * must never cut a running upload off, and the Sec-Fetch headers that were meant to tell the two
 * apart never reach this address. Without the mark it only answers - busy while the file is being
 * written. No request text, no say: NULL never ends anything. */
static void fs_check_route(int fd, const char *rawpath, const char *req) {
    fs_send_check(fd, rawpath, req ? request_may_kick(req) : 0);
}

/* POST /api/fs/write?path=<abs>[&offset=<n>][&resume=1] - a streamed upload, .part then rename, so a
 * half-written file never looks finished. 3.99.4 made it the lane a PHONE sends through, which is
 * what everything below is for:
 *
 *   WHERE: only the roots fs_write_path_allowed() names (403 path_not_allowed), and on a drive only
 *     when that drive is really plugged in (409 drive_not_mounted) - checked BEFORE anything is
 *     created, because mkparents on an empty /mnt/usbN builds the folders on the system partition.
 *   HOW MUCH: Content-Length must be a plain number no larger than 1 PiB (413 too_large - see
 *     fs_parse_len), asked before anything else, and is required (411, once the path has passed):
 *     the PS5's order - see THE GUARDS A SEND MEETS.
 *   ROOM: the body plus fs_write_need()'s slack must fit (507 no_space), before a byte moves - a
 *     phone that learns about a full drive after twenty minutes of upload has been told too late.
 *     GET /api/fs/check asks all of this without sending anything.
 *   RESUME: offset absent, empty or 0 starts a new .part, whatever is there; offset=n > 0 continues
 *     a <path>.part that must already be exactly n bytes (409 offset_mismatch, with what is there).
 *     resume=1 (any value but "" and "0") keeps the .part when the connection drops, so a phone that
 *     dimmed its screen carries on instead of starting a 4 GB file again; without it a failed .part
 *     is deleted, as it always was; a resume= that cannot be read whole is 400 bad_resume, before
 *     the disk is asked anything. An earlier try still writing the same file is ended first when
 *     the page marked the request, and waited for when it did not (409 busy when it will not go) -
 *     see ONE WRITER PER FILE above.
 *   SPEED: at least 256 KB is gathered before each write - a write per read() was one syscall for
 *     every few KB the network handed over. The buffer is the bulk ladder's heap one (1 MB, then
 *     256 KB); only when the heap refuses both does it fall back to the 64 KB stack buffer every
 *     build before this one used, so nothing can get slower than it was.
 *   TIME: 120 s of silence before giving up, as on the PS5 (it was 30 here) - a phone app switch or
 *     a Wi-Fi roam is longer than 30 s and used to cost the whole file. */
static int fs_recv_write(int cl, const char *rawpath, const char *req, int header_len, int have,
                         int may_kick) {
    char path[1024] = {0};
    fs_no_t no;
    long long want = 0, off = 0;
    /* THE LENGTH FIRST, as on the PS5: a Content-Length that is not one this console can take is
       413 whatever the path, and only a MISSING one waits for the path to pass (411). */
    const char *cl_h = hdr_find(req, header_len, "content-length:");
    if (cl_h && fs_parse_len(cl_h + 15, &want) != 0) {
        fs_refuse(cl, "413 Payload Too Large", FS_TOO_LARGE);
        return 0;
    }
    if (!fs_guard_path(rawpath, path, sizeof(path), &no)) {
        fs_refuse(cl, no.status, no.body);
        return 0;
    }
    if (!cl_h) {
        fs_refuse(cl, "411 Length Required",
                  "{\"ok\":false,\"error\":\"content-length required\"}");
        return 0;
    }
    if (!fs_guard_offset(rawpath, -1, &off, &no)) {
        fs_refuse(cl, no.status, no.body);
        return 0;
    }
    int resume = 0;
    if (!fs_guard_resume(rawpath, &resume, &no)) {
        fs_refuse(cl, no.status, no.body);
        return 0;
    }
    char part[1100];
    snprintf(part, sizeof(part), "%s.part", path);
    long long hv = -1, need = 0, freeb = -1;
    /* It ends an earlier try at its file only with the page's mark (may_kick, from
       fs_write_route); without it, it waits its turn - see ONE WRITER PER FILE. */
    if (!fs_guard_disk(path, part, off, want, cl, may_kick, &hv, &need, &freeb, &no)) {
        fs_refuse(cl, no.status, no.body);
        return 0;
    }
    /* FROM HERE THIS CONNECTION IS THE FILE'S ONE WRITER, until fs_fly_leave - which comes after the
       last thing done to the file and before the reply, so a newer try that is waiting never waits
       on a slow client reading its answer. */

    /* The upload's own patience, now that it is an upload - see TIME above. */
    {
        struct timeval to;
        to.tv_sec = 120; to.tv_usec = 0;
        setsockopt(cl, SOL_SOCKET, SO_RCVTIMEO, &to, sizeof(to));
    }
    mkparents(part);
    /* NEVER O_APPEND, NOT EVEN TO RESUME. A new .part is truncated; a resumed one is opened as it is
       and the writes start at `off`, which the check above proved is where it ends. Appending put
       every write wherever the end was AT THAT MOMENT - so a superseded connection flushing late
       added its bytes to a file a newer try had already finished. Positioned writes make the same
       late flush rewrite the same bytes at the same offsets, which changes nothing. */
    int f = open(part, O_WRONLY | O_CREAT | (off > 0 ? 0 : O_TRUNC), 0777);
    if (f < 0) {
        fs_fly_leave(cl);
        fs_refuse(cl, "500 Internal Server Error",
                  "{\"ok\":false,\"error\":\"cannot create file\",\"detail\":\"The console could not "
                  "create that file. Check the drive has room and is not read-only, then send it "
                  "again.\"}");
        return 0;
    }
    /* A PART THAT CANNOT BE CONTINUED IS SAID SO, with the PS5's code: "cannot create file" told
       the page to look at a drive that had just held the part. */
    if (off > 0 && lseek(f, (off_t)off, SEEK_SET) != (off_t)off) {
        close(f);
        fs_fly_leave(cl);
        snprintf(no.body, sizeof(no.body),
                 "{\"ok\":false,\"error\":\"cannot continue the part\",\"have\":%lld,\"detail\":\"The "
                 "console could not continue the part already there - send the file again from the "
                 "start.\"}", hv);
        fs_refuse(cl, "500 Internal Server Error", no.body);
        return 0;
    }
    char small[BULK_BUF_SMALL];
    size_t bufsz = 0;
    char *buf = bulk_buf_get(small, &bufsz);
    long long got = 0;         /* taken off the socket */
    long long put = 0;         /* safely on disk */
    size_t fill = 0;
    int rd_fail = 0, wr_fail = 0;
    /* THE BYTES THAT ARRIVED WITH THE HEADER GO IN FIRST, through the same checked write as the
       rest. They used to be written on their own and the result thrown away, so a failure on the
       very first piece of a file was never noticed. At most 8 KB, so they always fit. */
    if (have > 0 && want > 0) {
        size_t take = (size_t)have;
        if ((long long)take > want) take = (size_t)want;
        if (take > bufsz) take = bufsz;
        memcpy(buf, req + header_len, take);
        fill = take;
        got = (long long)take;
    }
    while (got < want || fill) {
        while (got < want && fill < bufsz) {
            size_t chunk = bufsz - fill;
            if ((long long)chunk > want - got) chunk = (size_t)(want - got);
            ssize_t rr = read(cl, buf + fill, chunk);
            if (rr <= 0) { rd_fail = 1; break; }
            fill += (size_t)rr;
            got += rr;
        }
        if (fill) {
            ssize_t r = (ssize_t)fill;
            /* write_all, NOT write. A short write is legal and this treated it as fatal, discarding
               a transfer of tens of GB that had nothing wrong with it. Moving to a 1 MB buffer makes
               a partial write more likely, not less, so the two belong in the same change. What did
               arrive before a dropped connection is written too, so a resumed send starts from
               every byte the console really has. */
            if (write_all(f, buf, (size_t)r) != 0) { wr_fail = 1; break; }
            put += r;
            fill = 0;
        }
        if (rd_fail) break;
    }
    bulk_buf_free(buf, small);
    close(f);
    if (rd_fail || wr_fail || put != want) {
        long long have_now = -1;
        if (resume) {
            struct stat ps;
            if (stat(part, &ps) == 0) have_now = (long long)ps.st_size;
        } else {
            unlink(part);
        }
        fs_fly_leave(cl);
        /* ONE CODE FOR A BREAK, THE PS5'S: "short write" whether the connection stopped or the
           drive refused a write. The page and the companion retry both alike and the PS5 gives no
           other, so a second code here only made one failure two answers. The sentence still says
           which it was, because only the owner can do anything about a full drive. */
        char o[520];
        snprintf(o, sizeof(o),
                 "{\"ok\":false,\"error\":\"short write\",\"written\":%lld,\"expected\":%lld,"
                 "\"kept\":%s,\"have\":%lld,\"detail\":\"%s%s\"}",
                 put, want,
                 (resume && have_now >= 0) ? "true" : "false", have_now,
                 wr_fail ? "The console could not write the file - the drive may be full or "
                           "read-only."
                         : "The connection stopped before the whole file arrived.",
                 (resume && have_now >= 0) ? " What arrived is kept, so the send can carry on." : "");
        if (wr_fail) fs_refuse(cl, "500 Internal Server Error", o);
        else         send_status(cl, "500 Internal Server Error", "application/json", o);
        return 0;
    }
    /* REPLACE IN THE ORDER THAT LEAVES NO GAP: try the rename first, and only when this console
       refuses to rename onto an existing file clear the way and try again. Unlinking first left a
       moment with no file at all - harmless for a package, not for something the console reads at
       launch, such as a plugin list. */
    if (rename(part, path) != 0) {
        unlink(path);
        if (rename(part, path) != 0) {
            if (!resume) unlink(part);
            fs_fly_leave(cl);
            send_status(cl, "500 Internal Server Error", "application/json",
                        "{\"ok\":false,\"error\":\"rename failed\"}");
            return 0;
        }
    }
    struct stat fst;
    long long final_sz = (stat(path, &fst) == 0) ? (long long)fst.st_size : off + put;
    fs_fly_leave(cl);
    char esc[1100], o[1400];
    json_escape(path, esc, sizeof(esc));
    snprintf(o, sizeof(o), "{\"ok\":true,\"path\":\"%s\",\"size\":%lld}", esc, final_sz);
    send_json(cl, o);
    return 0;
}

/* POST /api/fs/write as it came off the socket: `buf` is the `n` bytes read so far - the whole
 * header (conn_serve reads until its blank line) and whatever of the body came with it.
 *
 * NO BLANK LINE, NO UPLOAD. Treating everything that arrived as header and nothing as body is how
 * header text used to end up inside files, and a header still not whole after conn_serve's read
 * loop is one that never will be. Answered as the PS5 answers it, 431 header_incomplete. The blank
 * line is "\r\n\r\n" or a bare "\n\n", whichever comes first (header_end), and a header holding a
 * NUL before it is not whole either (header_whole): it was written, its lines after the NUL unread.
 *
 * IT MAY SHUT AN EARLIER TRY AT THIS FILE DOWN ONLY WHEN THE PAGE'S OWN SCRIPT SENT IT
 * (request_may_kick). It used to be allowed always, so a page on another site that could get a
 * write in - a rebinding page, say - could cut a multi-GB upload off; without the mark it waits its
 * turn like any write. */
static void fs_write_route(int fd, const char *path, const char *buf, int n) {
    int hl = header_whole(buf, n);
    if (!hl) {
        fs_refuse(fd, "431 Request Header Fields Too Large",
                  "{\"ok\":false,\"error\":\"header_incomplete\",\"detail\":\"The upload's request "
                  "header did not arrive in full, so nothing was written. Send the file again.\"}");
        return;
    }
    fs_recv_write(fd, path, buf, hl, n - hl, request_may_kick(buf));
}

/* GET /api/fs/<op>?path=..., and the same by POST, which handle_post hands over. `path` is the
 * route without its query, `rawpath` with it, `req` the request's header (NULL when the caller has
 * none).
 *
 * /api/fs/check FIRST, BEFORE THE ?path= TEST. A check runs its own guards in the PS5's order -
 * the size before the path (fs_send_check) - and the test in front of every other operation here
 * used to answer it first: ?size=abc with no path was "absolute ?path= required" here and bad_size
 * on the PS5, and a relative path with a size past 1 PiB was 400 here and 413 there.
 *
 * EXACT OPERATION NAMES, AND AN UNKNOWN ONE IS 404 "unknown fs op" (3.99.4, the PS5's). stat, list,
 * read and mkdir were matched by their first letters, so /api/fs/statx and /api/fs/readme were
 * served as stat and read; and an operation nobody has - /api/fs/foo, GET /api/fs/write,
 * /api/fs/checkx - was 200 "unknown file operation". The companion reads both words, and a 404, as
 * "this build does not have it". */
static void fs_route(int fd, const char *path, const char *rawpath, const char *req) {
    const char *op = path + 8;
    /* Read-only, and so not in route_changes_state - see fs_send_check. */
    if (!strcmp(op, "check")) { fs_check_route(fd, rawpath, req); return; }
    char p[1024];
    int pr = fs_param_path(rawpath, p, sizeof(p));
    if (pr < 0) {
        send_status(fd, "400 Bad Request", "application/json", QFIT_REFUSAL(pr));
        return;
    }
    if (!pr) {
        send_status(fd, "400 Bad Request", "application/json",
                    "{\"ok\":false,\"error\":\"absolute ?path= required\"}");
        return;
    }
    if (!strcmp(op, "stat")) { fs_send_stat(fd, p); return; }
    if (!strcmp(op, "list")) { fs_send_list(fd, p); return; }
    if (!strcmp(op, "read")) { fs_send_read_ranged(fd, p, req); return; }
    /* mkdir HAS A BOUNDARY NOW - see fs_mkdir_path_allowed - and the PS5's words for a failure. */
    if (!strcmp(op, "mkdir")) {
        if (!fs_mkdir_path_allowed(p)) {
            send_status(fd, "403 Forbidden", "application/json", FS_OUTSIDE_JSON);
            return;
        }
        char tmp[1100];
        snprintf(tmp, sizeof(tmp), "%s/", p);
        mkparents(tmp);
        mkdir(p, 0777);
        struct stat st;
        send_json(fd, (stat(p, &st) == 0 && S_ISDIR(st.st_mode))
                      ? "{\"ok\":true}" : "{\"ok\":false,\"error\":\"mkdir failed\"}");
        return;
    }
    /* THE ONE FILE OPERATION HERE THAT DESTROYS SOMETHING, so it is the one with a boundary -
       see fs_deletable_path(). Without this route every deploy and cleanup run left its probe
       file behind on the console: the tools write 4 KB through /api/fs/write, stat it, and then
       ask for it to be removed, and the asking fell through to "unknown file operation".
       unlink first and then rmdir, which is the order the PS5 uses. A folder with anything in
       it is left alone, deliberately: nothing in this project needs to remove a tree from a
       PS4, and a route that walks a directory is a route that can walk the wrong one. */
    if (!strcmp(op, "delete")) {
        if (!fs_deletable_path(p)) {
            send_status(fd, "403 Forbidden", "application/json", FS_OUTSIDE_JSON);
            return;
        }
        int rc = unlink(p);
        if (rc != 0) rc = rmdir(p);
        send_json(fd, rc == 0 ? "{\"ok\":true}"
                              : "{\"ok\":false,\"error\":\"delete failed\"}");
        return;
    }
    send_status(fd, "404 Not Found", "application/json", "{\"ok\":false,\"error\":\"unknown fs op\"}");
}

/* --------------------------------------------------------------- the library */

/* THESE THREE SCANS SHARE ONE BUFFER AND THIS SERVER IS THREADED.
 *
 * The PS5 payload keeps its scan buffer in a static safely because it answers on a single accept
 * loop. This one gives every connection its own thread, and a 512-entry title array is far too
 * large to put on a thread stack - so the buffers stay static and one lock covers every reader of
 * them. It is needed: the companion, the page on the television and a phone all poll /api/library,
 * and two of them landing together would have had one thread filling the array while another read
 * it. Not a hot path - the companion caches the answer for thirty seconds.
 */
static pthread_mutex_t g_scan_lock = PTHREAD_MUTEX_INITIALIZER;

/* Does the console's own database list this title? app.db is the console's answer to "what do I
   have", and it is a different question from "are there files on disk" - see job_refresh. */
/* A SHORT-LIVED ANSWER, BECAUSE THE QUESTION IS ASKED CONSTANTLY.
 *
 * read_console_titles() slurps the WHOLE of app.db into memory on every call - the file is megabytes
 * - and the companion polls /api/tile/status and the install job every few seconds. That is a
 * multi-megabyte malloc and free several times a minute, for ever, in a system daemon whose heap this
 * payload does not own and cannot compact.
 *
 * What that costs was measured today, and it is not theoretical: after about half an hour of polling,
 * a 256 KB allocation for the library JSON failed outright, and then accept() began failing on the
 * listening socket - 47,000 consecutive failures, the port still open, every request answered by a
 * reset. A kernel that cannot allocate a socket cannot accept one.
 *
 * Five seconds of staleness is invisible to a person watching an install and removes almost all of
 * that traffic. Anything that changes what is installed calls titles_cache_drop() so the next
 * question is answered from the console rather than from a memory of it. */
static pthread_mutex_t g_titles_lock = PTHREAD_MUTEX_INITIALIZER;
static ps4_title_t     g_titles[MAX_TITLES];
static int             g_titles_n = -1;
static long long       g_titles_at = 0;

/* BUMPED BY EVERY DROP, so a read that was already in flight cannot put its older answer back.
   console_titles_cached releases the lock while it reads app.db - it must, the read is slow and
   megabytes - and it used to store the result unconditionally on the way out. A drop landing in
   that window was silently undone, which for the autoarm decision means deciding from a snapshot
   taken before the game existed. */
static unsigned g_titles_gen = 0;

static void titles_cache_drop(void) {
    pthread_mutex_lock(&g_titles_lock);
    g_titles_n = -1;
    g_titles_gen++;
    pthread_mutex_unlock(&g_titles_lock);
}

/* Copies into the caller's array so nothing holds g_titles_lock while it works. */
/* NO g_scan_lock IN HERE, AND NOTHING SHARED TO PROTECT.
 *
 * This used to take g_scan_lock around its app.db read - and all three library builders call it from
 * inside a wrapper that is already holding that lock. A statically initialised mutex on this platform
 * does not block when the same thread locks it twice, so the INNER UNLOCK handed the caller's critical
 * section away, mid-scan, over the shared buffers the note beside g_scan_lock describes. With a
 * five-second TTL that was the ordinary path.
 *
 * The lock was only ever protecting the shared `fresh[]` static. read_console_titles keeps nothing
 * shared - it fills the caller's array and slurps app.db onto the heap - so `fresh` goes on the heap
 * too and the lock is not needed at all. 40 KB per cache miss, at most once every five seconds. */
static int console_titles_cached(ps4_title_t *out, int max) {
    pthread_mutex_lock(&g_titles_lock);
    long long now = now_ms();
    if (g_titles_n < 0 || now - g_titles_at > TITLES_TTL_MS) {
        unsigned gen = g_titles_gen;                  /* what we are answering for */
        pthread_mutex_unlock(&g_titles_lock);
        ps4_title_t *fresh = (ps4_title_t *)calloc(MAX_TITLES, sizeof(ps4_title_t));
        if (!fresh) {
            pthread_mutex_lock(&g_titles_lock);       /* fall through to whatever the cache has */
            int have = g_titles_n > 0 ? g_titles_n : 0;
            if (have > max) have = max;
            if (have > 0 && out) memcpy(out, g_titles, sizeof(ps4_title_t) * (size_t)have);
            pthread_mutex_unlock(&g_titles_lock);
            return have;
        }
        int n = read_console_titles(fresh, MAX_TITLES);
        pthread_mutex_lock(&g_titles_lock);
        /* A DROP WHILE WE WERE READING WINS. Our answer predates it, so storing it would undo an
           invalidation somebody raised on purpose - see g_titles_gen. The caller still gets this
           read's rows; only the cache is left empty so the next question goes to app.db again. */
        if (gen != g_titles_gen) {
            int m = n > 0 ? n : 0;
            if (m > max) m = max;
            if (m > 0 && out) memcpy(out, fresh, sizeof(ps4_title_t) * (size_t)m);
            pthread_mutex_unlock(&g_titles_lock);
            free(fresh);
            return m;
        }
        if (n > 0 || g_titles_n < 0) {
            memcpy(g_titles, fresh, sizeof(ps4_title_t) * (size_t)(n > 0 ? n : 0));
            g_titles_n = n;
            g_titles_at = now;
        }
        free(fresh);
    }
    int n = g_titles_n > 0 ? g_titles_n : 0;
    if (n > max) n = max;
    if (n > 0 && out) memcpy(out, g_titles, sizeof(ps4_title_t) * (size_t)n);
    pthread_mutex_unlock(&g_titles_lock);
    return n;
}

/* HOW MANY TITLES THIS CONSOLE HAS with their app.pkg on disk - the number /api/storage reports -
   for /api/network's count. Without a fourth 139 KB copy of the title table: the cache is refreshed
   if it is stale, only the ids are copied out (8 KB, on this thread's stack), and the app.pkg test
   runs after the lock is let go, because it stats a file per title. */
static int installed_title_count(void) {
    (void)console_titles_cached(NULL, 0);            /* refresh only - copies nothing */
    char ids[MAX_TITLES][16];
    pthread_mutex_lock(&g_titles_lock);
    int n = g_titles_n > 0 ? g_titles_n : 0;
    if (n > MAX_TITLES) n = MAX_TITLES;
    for (int i = 0; i < n; i++) memcpy(ids[i], g_titles[i].tid, sizeof(ids[i]));
    pthread_mutex_unlock(&g_titles_lock);
    int c = 0;
    for (int i = 0; i < n; i++) {
        ids[i][sizeof(ids[i]) - 1] = 0;
        if (installed_app_pkg(ids[i]) > 0) c++;
    }
    return c;
}

static int console_lists_title(const char *tid) {
    if (!tid || !tid[0]) return 0;
    /* HEAP, NOT A FUNCTION-LOCAL STATIC. A static inside a function is shared by every thread in it,
       and this one is called from the install poller, the stall detector and the routes at the same
       time - so one thread's rows were overwritten while another walked them. 40 KB is too much for a
       thread stack, which is why it was static; the heap is the answer. */
    ps4_title_t *rows = (ps4_title_t *)calloc(MAX_TITLES, sizeof(ps4_title_t));
    if (!rows) return 0;
    int n = console_titles_cached(rows, MAX_TITLES);
    int hit = 0;
    for (int i = 0; i < n; i++)
        if (!strcmp(rows[i].tid, tid)) { hit = 1; break; }
    free(rows);
    return hit;
}

/* The USB scan, remembered briefly. Every /api/library used to walk eight mount points and read
   the header of every package on them; the companion alone asks twice a minute, and the page asks
   too. A stick plugged in shows up within twenty seconds, which nobody notices - the console does.
   Guarded by g_scan_lock, like everything else that touches these buffers. */
static usbpkg_t g_usb[USBPKG_MAX];
static int g_usb_n = 0;
static long long g_usb_at = 0;
#define USB_SCAN_TTL_MS 20000

static int usb_scan_cached(void) {
    long long now = now_ms();
    if (!g_usb_at || now - g_usb_at > USB_SCAN_TTL_MS) {
        g_usb_n = usb_scan(g_usb, USBPKG_MAX);
        g_usb_at = now;
    }
    return g_usb_n;
}

/* A PS5 PACKAGE ON A PS4'S STICK, as its library row (4.0.0, CONTRACT A9 - see the caller). A
   function of its own so build_library_json_locked, already past 4 KiB at -O0, carries none of it.
   `en`/`ec`/`ep`/`ef` are the caller's escaped title, content id, path and file name. Its title id is
   one by its shape (usb_pkg_facts), escaped all the same. The new length. */
static size_t usb_ps5_row(char *buf, size_t len, size_t cap, const usbpkg_t *u, int comma,
                          const char *en, const char *ec, const char *ep, const char *ef) {
    char et[16];
    json_escape(u->tid, et, sizeof(et));
    return len + (size_t)snprintf(buf + len, cap - len,
        "%s{\"title_id\":\"%s\",\"name\":\"%s\",\"content_id\":\"%s\","
        "\"platform\":\"PS5\",\"size\":%lld,\"installed\":false,\"has_icon\":false,"
        "\"on_console\":false,\"source\":\"%s\",\"lane\":\"\",\"installable\":false,"
        "\"why\":\"snd_err_ps5_on_ps4\",\"local_path\":\"%s\",\"file\":\"%s\",\"kind\":\"%s\","
        "\"update_only\":false,\"base\":[],\"updates\":[],\"dlc\":[],\"cheats\":[]}",
        comma ? "," : "", et, en, ec, u->size, u->drive, ep, ef, u->kind[0] ? u->kind : "base");
}

static char *build_library_json_locked(void) {
    static ps4_title_t rows[MAX_TITLES];
    int n = console_titles_cached(rows, MAX_TITLES);

    /* SMALLER RATHER THAN NOTHING. This runs inside a shared system daemon whose heap this payload
       does not own, and after enough hot-reloads a 256 KB request can simply fail - which used to
       turn the whole library into {"ok":false,"error":"out of memory"}, a sentence that sounds like
       the PC ran out when it was the console. Half a library beats none, and the caller is told. */
    size_t cap = 256 * 1024, len = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) { cap = 64 * 1024; buf = (char *)malloc(cap); }
    if (!buf) { cap = 16 * 1024; buf = (char *)malloc(cap); }
    if (!buf) return NULL;
    len += (size_t)snprintf(buf + len, cap - len, "{\"ok\":true,\"platform\":\"ps4\",\"games\":[");
    int wrote = 0;
    for (int i = 0; i < n; i++) {
        long long pkg = installed_app_pkg(rows[i].tid);
        char ipath[600];
        int has_icon = icon_path_for(rows[i].tid, ipath, sizeof(ipath));
        char en[400], ec[160];
        json_escape(rows[i].name[0] ? rows[i].name : rows[i].tid, en, sizeof(en));
        json_escape(rows[i].cid, ec, sizeof(ec));
        if (len + 900 >= cap) {
            size_t ncap = cap * 2;
            char *nb = (char *)realloc(buf, ncap);
            if (!nb) break;
            buf = nb; cap = ncap;
        }
        len += (size_t)snprintf(buf + len, cap - len,
            "%s{\"title_id\":\"%s\",\"name\":\"%s\",\"content_id\":\"%s\",\"platform\":\"PS4\","
            "\"size\":%lld,\"installed\":%s,\"installed_version\":\"%s\",\"has_icon\":%s,"
            "\"on_console\":true,\"source\":\"console\"}",
            wrote ? "," : "", rows[i].tid, en, ec,
            rows[i].size, pkg > 0 ? "true" : "false", rows[i].ver, has_icon ? "true" : "false");
        wrote++;
    }

    /* PACKAGES ON A STICK, listed beside the installed games. The companion reads these out of the
       same document (its console_usb_packages filters on `source` starting "usb"), so a PS4 with a
       USB drive full of packages is installable from any device with this PC switched off - which is
       how PS4 owners actually keep their library. `install_key` is "local:<path>", exactly the form
       the PS5 build's /api/install already takes, so one shape covers both consoles. */
    {
        usbpkg_t *usb = g_usb;
        int un = usb_scan_cached();
        for (int i = 0; i < un; i++) {
            char tid[16];
            tid_from_cid(usb[i].cid, tid, sizeof(tid));
            char en[400], ec[160], ep[1400], ef[600];
            json_escape(usb[i].title[0] ? usb[i].title : usb[i].file, en, sizeof(en));
            json_escape(usb[i].cid, ec, sizeof(ec));
            json_escape(usb[i].path, ep, sizeof(ep));
            json_escape(usb[i].file, ef, sizeof(ef));
            if (len + 2600 >= cap) {
                size_t ncap = cap * 2;
                char *nb = (char *)realloc(buf, ncap);
                if (!nb) break;
                buf = nb; cap = ncap;
            }
            /* A PS5 PACKAGE ON A PS4'S STICK (4.0.0, CONTRACT A9) is listed for what its header
               says it is - platform PS5, its own title id, title and kind - and is NEVER offered
               for Install here: no install_key anywhere, nothing in base/updates/dlc, and
               installable:false with the page's own sentence (snd_err_ps5_on_ps4). It used to be
               no row at all, and before the header was read it would have been a PS4 card. */
            if (!strcmp(usb[i].plat, "PS5")) {
                len = usb_ps5_row(buf, len, cap, &usb[i], wrote, en, ec, ep, ef);
                wrote++;
                continue;
            }
            /* THE PACKAGE GOES IN THE ARRAY FOR WHAT IT IS. Every one of these used to be
               written into `base` whatever its category said, so a patch on a stick - category
               "gp", which kind_for_category correctly calls "update" - arrived as a full-game
               card with an update inside it, under the game's own name and size. Two cards for
               one game, and pressing the wrong one installs a patch as if it were the game. The
               category has been read correctly all along; only the array was wrong. */
            const char *pk = kind_for_category(usb[i].cat);
            int as_update = !strcmp(pk, "update");
            int as_dlc    = !strcmp(pk, "dlc");
            char row[1500];
            snprintf(row, sizeof(row),
                "{\"install_key\":\"local:%s\",\"file\":\"%s\",\"size\":%lld,"
                "\"kind\":\"%s\",\"content_id\":\"%s\",\"name\":\"%s\","
                "\"title_id\":\"%s\"}",
                ep, ef, usb[i].size, pk, ec, en, tid);
            /* ...AND SAY SO, which is the half that was missing. Sorting a patch into `updates`
               leaves `base` empty, and the page's whole update-only presentation - the "Install
               update" label, the "no base game on this console" note, the fixed destination -
               hangs off one flag this server never emitted. Without it updOnly() is false for
               every PS4 row, so the footer took the st==="none" road, found no base[0] and
               toasted "No installable base": a patch on a stick became uninstallable, which is
               worse than the mislabelled card the sorting fixed. The rule is the companion's,
               at companion/server.py:3474 - no base item means update-only. */
            len += (size_t)snprintf(buf + len, cap - len,
                "%s{\"title_id\":\"%s\",\"name\":\"%s\",\"content_id\":\"%s\","
                "\"platform\":\"PS4\",\"size\":%lld,\"installed\":false,\"has_icon\":false,"
                "\"on_console\":false,\"source\":\"%s\",\"lane\":\"install\","
                "\"local_path\":\"%s\",\"file\":\"%s\",\"kind\":\"%s\",\"update_only\":%s,"
                "\"base\":[%s],\"updates\":[%s],\"dlc\":[%s],\"cheats\":[]}",
                wrote ? "," : "", tid, en, ec, usb[i].size, usb[i].drive, ep, ef, pk,
                (as_update || as_dlc) ? "true" : "false",
                (as_update || as_dlc) ? "" : row,
                as_update ? row : "",
                as_dlc ? row : "");
            wrote++;
        }
    }
    len += (size_t)snprintf(buf + len, cap - len, "],\"count\":%d}", wrote);
    return buf;
}

static char *build_installed_json_locked(void) {
    static ps4_title_t rows[MAX_TITLES];
    int n = console_titles_cached(rows, MAX_TITLES);
    size_t cap = 32 * 1024, len = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) return NULL;
    len += (size_t)snprintf(buf + len, cap - len, "{\"ok\":true,\"installed\":[");
    int wrote = 0;
    for (int i = 0; i < n; i++) {
        if (installed_app_pkg(rows[i].tid) <= 0) continue;   /* bytes, not just a folder */
        if (len + 64 >= cap) break;
        len += (size_t)snprintf(buf + len, cap - len, "%s\"%s\"", wrote ? "," : "", rows[i].tid);
        wrote++;
    }
    len += (size_t)snprintf(buf + len, cap - len, "],\"count\":%d}", wrote);
    return buf;
}

/* THE FILE SYSTEM A DRIVE IS (4.0.0, CONTRACT B6): statfs's own name for it - "exfatfs", "msdosfs"
   (FAT32, which cannot hold a file over 4 GB), "ufs" - or "" when it cannot be read or is not a plain
   lower-case word, so the name goes into the reply as it is. THE PS5'S RULE (its drive_fs_type),
   character for character, so the page reads one vocabulary from either console. ON THE HEAP, with
   room past the SDK's struct: statvfs already reads this console's statfs through the same layout,
   but a kernel that wrote a longer one would write it over a connection thread's stack. */
static void p4_fs_name(const char *path, char *out, size_t osz) {
    if (!out || !osz) return;
    out[0] = 0;
    union { struct statfs s; char room[4096]; } *u = malloc(sizeof(*u));
    if (!u) return;
    memset(u, 0, sizeof(*u));
    if (path && statfs(path, &u->s) == 0) {
        size_t j = 0;
        for (size_t i = 0; i < sizeof(u->s.f_fstypename) && u->s.f_fstypename[i]; i++) {
            char c = u->s.f_fstypename[i];
            if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')) || j + 1 >= osz) { j = 0; break; }
            out[j++] = c;
        }
        out[j] = 0;
    }
    free(u);
}

/* Drives the console really has. The PS4 has its internal HDD plus usb0..usb6. Each says what file
   system it is ("fs", B6) - "" for a slot with nothing in it. */
static void send_devices(int fd) {
    char out[2048], fs[20];
    size_t len = 0;
    len += (size_t)snprintf(out + len, sizeof(out) - len, "{\"ok\":true,\"platform\":\"ps4\",\"ps5\":[");
    struct statvfs vfs;
    int wrote = 0;
    if (statvfs("/user", &vfs) == 0) {
        long long freeb = (long long)vfs.f_bavail * (long long)vfs.f_frsize;
        long long total = (long long)vfs.f_blocks * (long long)vfs.f_frsize;
        p4_fs_name("/user", fs, sizeof(fs));
        len += (size_t)snprintf(out + len, sizeof(out) - len,
                                "{\"id\":\"internal\",\"label\":\"Internal HDD\",\"free\":%lld,"
                                "\"total\":%lld,\"detected\":true,\"fs\":\"%s\"}", freeb, total, fs);
        wrote++;
    }
    /* IS ANYTHING ACTUALLY MOUNTED THERE? A DIFFERENT st_dev IS THE ONLY HONEST TEST.
       /mnt/usb0 and /mnt/usb1 exist on this console as empty directories with no stick in either
       slot, so stat() succeeds and statvfs() answers for the filesystem they SIT ON. Measured:
       /api/devices reported usb0 through usb6 as detected:true with total 524288 and free 311296 -
       seven identical phantom drives of 512 KB, offered in every drive picker in the app. The PS5
       has used the st_dev test for exactly this since a 100 GB backup was pulled onto a folder
       that only looked like a drive (see server.c:6602 and :9048); the PS4 never got it. */
    struct stat mroot;
    int have_mroot = (stat("/mnt", &mroot) == 0);
    for (int i = 0; i < 7; i++) {
        char p[32];
        snprintf(p, sizeof(p), "/mnt/usb%d", i);
        struct stat st;
        int detected = 0;
        long long freeb = 0, total = 0;
        if (stat(p, &st) == 0 && S_ISDIR(st.st_mode)
            && (!have_mroot || st.st_dev != mroot.st_dev)
            && statvfs(p, &vfs) == 0 && vfs.f_blocks > 0) {
            detected = 1;
            freeb = (long long)vfs.f_bavail * (long long)vfs.f_frsize;
            total = (long long)vfs.f_blocks * (long long)vfs.f_frsize;
        }
        if (len + 200 >= sizeof(out)) break;
        if (detected) {
            p4_fs_name(p, fs, sizeof(fs));
            len += (size_t)snprintf(out + len, sizeof(out) - len,
                                    "%s{\"id\":\"usb%d\",\"label\":\"USB%d\",\"free\":%lld,"
                                    "\"total\":%lld,\"detected\":true,\"fs\":\"%s\"}",
                                    wrote ? "," : "", i, i, freeb, total, fs);
        } else
            len += (size_t)snprintf(out + len, sizeof(out) - len,
                                    "%s{\"id\":\"usb%d\",\"label\":\"USB%d\",\"detected\":false,\"fs\":\"\"}",
                                    wrote ? "," : "", i, i);
        wrote++;
    }
    snprintf(out + len, sizeof(out) - len, "]}");
    send_json(fd, out);
}

/* The three wrappers, and they are the ONLY callers of the _locked builders (checked: one caller
   each). g_scan_lock is what makes the builders' function-local `static ps4_title_t rows[MAX_TITLES]`
   and the shared g_usb buffers safe, so a caller that skipped a wrapper would take that away silently.
   console_titles_cached no longer takes this lock itself - it used to, from inside these builders,
   which handed the critical section away mid-scan. */
static char *build_library_json(void) {
    pthread_mutex_lock(&g_scan_lock);
    char *r = build_library_json_locked();
    pthread_mutex_unlock(&g_scan_lock);
    return r;
}

static char *build_installed_json(void) {
    pthread_mutex_lock(&g_scan_lock);
    char *r = build_installed_json_locked();
    pthread_mutex_unlock(&g_scan_lock);
    return r;
}

static void storage_json(char *out, size_t outsz) {
    static ps4_title_t rows[MAX_TITLES];
    int n = console_titles_cached(rows, MAX_TITLES);
    long long games = 0;
    int count = 0;
    for (int i = 0; i < n; i++)
        if (installed_app_pkg(rows[i].tid) > 0) { games += rows[i].size; count++; }
    struct statvfs vfs;
    long long freeb = 0, total = 0;
    if (statvfs("/user", &vfs) == 0) {
        freeb = (long long)vfs.f_bavail * (long long)vfs.f_frsize;
        total = (long long)vfs.f_blocks * (long long)vfs.f_frsize;
    }
    snprintf(out, outsz,
             "{\"ok\":true,\"reachable\":true,\"drives\":[{\"id\":\"internal\","
             "\"label\":\"Internal HDD\",\"used\":%lld,\"games_bytes\":%lld,\"free\":%lld,"
             "\"total\":%lld,\"count\":%d,\"kind\":\"console\"}]}",
             total - freeb, games, freeb, total, count);
}

static void send_storage(int fd) {
    /* Built under the lock, sent outside it: a socket write can block on a peer that has stopped
       reading, and holding the scan lock through that would stall every other request. */
    char out[600];
    pthread_mutex_lock(&g_scan_lock);
    storage_json(out, sizeof(out));
    pthread_mutex_unlock(&g_scan_lock);
    send_json(fd, out);
}

/* --------------------------------------------------------------------- routes */

static volatile int g_quit = 0;
/* The listening socket, so /api/quit can break the accept loop out of its blocking wait without
   killing the process we are injected into. -1 once it has been handed over. */
static volatile int g_srv = -1;

/* ------------------------------------------- serving a local package to the installer
 *
 * GET/HEAD /pkgfile/<token>, with byte ranges, because the installer asks for them: it HEADs first
 * for the size, then pulls the package in pieces and re-requests from where it left off. A 200-only
 * server looks like it works and then fails partway through a large install.
 */
static void serve_pkgfile(int fd, const char *path, const char *req, int head_only) {
    char tok[24] = {0};
    const char *t = path + 9;                       /* after "/pkgfile/" */
    size_t k = 0;
    /* STOP AT THE DOT TOO. install_local_pkg registers the url /pkgfile/<n>.pkg - the extension
       is there because the console refuses a package url without one - and this loop stopped only
       at '?' and '/', so the token became "0.pkg", the digits test below failed on the '.', and
       this server answered its OWN url with 404. Every console-local install died there: a USB
       package, /api/engine/install-local, and the dashboard app installing itself.

       It is in the console's own log, and it was misread for a long time as a network problem:
           [BGFT] ERROR: [360] status = 404
           install: register failed rc=0x80991404 ... uri=http://10.0.0.86:8710/pkgfile/0.pkg
       0x80991404 was recorded as "who serves it, not loopback-vs-LAN". It was neither - it was
       this parser. The 404 in that line is ours.

       The PS5 twin has always done this correctly (ps5-app/onconsole/server.c, "const char *dot =
       strchr(path + 1, '.')"), which is the shape copied here. */
    while (t[k] && t[k] != '?' && t[k] != '/' && t[k] != '.' && k + 1 < sizeof(tok)) { tok[k] = t[k]; k++; }
    tok[k] = 0;
    char local[1024];
    /* DIGITS ONLY. atoi() answers 0 for anything it cannot parse, so /pkgfile/anything served
       whatever package happened to be token 0 - to any caller, and the installer is not the only
       thing that can ask. */
    int all_digits = 1;
    for (const char *q = tok; *q; q++)
        if (*q < '0' || *q > '9') { all_digits = 0; break; }
    if (!tok[0] || !all_digits || !localpkg_path(atoi(tok), local, sizeof(local))) {
        send_status(fd, "404 Not Found", "text/plain", "no such package");
        return;
    }
    int f = open(local, O_RDONLY);
    struct stat st;
    if (f < 0 || fstat(f, &st) != 0 || !S_ISREG(st.st_mode)) {
        if (f >= 0) close(f);
        send_status(fd, "404 Not Found", "text/plain", "the package is gone");
        return;
    }
    long long size = (long long)st.st_size, start = 0, end = size - 1;
    int partial = 0;
    const char *rh = strcasestr_local(req, "range:");
    if (rh) {
        const char *eq = strchr(rh, '=');
        if (eq) {
            eq++;
            while (*eq == ' ') eq++;
            if (*eq == '-') {                        /* suffix range: the last N bytes */
                long long n = atoll(eq + 1);
                if (n > 0) { start = size - n; if (start < 0) start = 0; }
            } else {
                start = atoll(eq);
                const char *dash = strchr(eq, '-');
                if (dash && dash[1] >= '0' && dash[1] <= '9') {
                    long long e2 = atoll(dash + 1);
                    if (e2 < end) end = e2;
                }
            }
            partial = 1;
        }
    }
    if (start > end || start >= size) {
        char h[200];
        int hn = snprintf(h, sizeof(h),
                          "HTTP/1.1 416 Range Not Satisfiable\r\nContent-Range: bytes */%lld\r\n"
                          "Content-Length: 0\r\nConnection: close\r\n\r\n", size);
        write_all(fd, h, (size_t)hn);
        close(f);
        return;
    }
    long long length = end - start + 1;
    char hdr[420];
    int hn;
    if (partial)
        hn = snprintf(hdr, sizeof(hdr),
                      "HTTP/1.1 206 Partial Content\r\nContent-Type: application/octet-stream\r\n"
                      "Accept-Ranges: bytes\r\nContent-Length: %lld\r\n"
                      "Content-Range: bytes %lld-%lld/%lld\r\nConnection: close\r\n\r\n",
                      length, start, end, size);
    else
        hn = snprintf(hdr, sizeof(hdr),
                      "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\n"
                      "Accept-Ranges: bytes\r\nContent-Length: %lld\r\nConnection: close\r\n\r\n",
                      length);
    write_all(fd, hdr, (size_t)hn);
    if (head_only) { close(f); return; }
    /* THE SEND TIMEOUT COMES OFF. conn_thread arms a 60 s SO_SNDTIMEO so a dead client cannot hold
       a thread forever, which is right for an API answer and wrong for this: the installer stops
       reading for as long as it takes to promote what it already has, and a write that times out
       part-way through is an install that fails for no reason the user can see. */
    struct timeval none;
    none.tv_sec = 0; none.tv_usec = 0;
    setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &none, sizeof(none));
    if (lseek(f, (off_t)start, SEEK_SET) != (off_t)start) { close(f); return; }
    char *chunk = (char *)malloc(256 * 1024);
    if (!chunk) { close(f); return; }
    long long left = length;
    while (left > 0) {
        size_t want = left > (long long)(256 * 1024) ? (size_t)(256 * 1024) : (size_t)left;
        ssize_t r = read(f, chunk, want);
        if (r <= 0) break;
        /* Stop when the reader goes away. With SIGPIPE ignored this is a plain EPIPE, and carrying
           on would spend the rest of the file writing into a socket nobody is holding. */
        if (write_all(fd, chunk, (size_t)r) != 0) break;
        left -= r;
    }
    free(chunk);
    close(f);
}

/* One string field out of a small JSON body. The shop's own page and the companion are the only
   callers, so this stays a reader rather than a parser: it finds "key" and takes the quoted value
   after the colon. */
static void json_str_field(const char *body, const char *key, char *out, size_t outsz) {
    out[0] = 0;
    if (!body || !key) return;
    char pat[64];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *k = strstr(body, pat);
    if (!k) return;
    const char *c = strchr(k + strlen(pat), ':');
    if (!c) return;
    const char *s1 = strchr(c, '"');
    if (!s1) return;
    s1++;
    size_t j = 0;
    while (*s1 && *s1 != '"' && j + 1 < outsz) {
        if (*s1 == '\\' && s1[1]) s1++;
        out[j++] = *s1++;
    }
    out[j] = 0;
}

/* One NUMBER out of the same small JSON body. json_str_field only reads quoted values, and the
   fields BGFT actually needs - size above all - arrive unquoted. There was no reader for them, so
   the on-console install route passed 0 and the console refused the task. Returns 0 when absent,
   which is what the callers already treat as "not stated". */
static long long json_num_field(const char *body, const char *key) {
    if (!body || !key) return 0;
    char pat[64];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *k = strstr(body, pat);
    if (!k) return 0;
    const char *c = strchr(k + strlen(pat), ':');
    if (!c) return 0;
    c++;
    while (*c == ' ' || *c == '\t' || *c == '"') c++;
    long long v = 0;
    int any = 0;
    while (*c >= '0' && *c <= '9') { v = v * 10 + (*c - '0'); c++; any = 1; }
    return any ? v : 0;
}

/* Install a package that is already on this console. Returns nothing - it answers `fd` itself. */
/* Install a package that is ALREADY on this console. Returns 0 when the console has taken it;
   `err` carries a sentence either way. Split out from the route below so the ELF's own dashboard-app
   install can use the identical lane - one install path, one set of failures, one place to fix. */
static int install_local_pkg(const char *local, char *err, size_t errsz) {
    struct stat st;
    if (stat(local, &st) != 0 || !S_ISREG(st.st_mode)) {
        snprintf(err, errsz, "That package is not on the console any more");
        return -1;
    }
    char cid[64], cat[16], title[160];
    long long size = 0;
    if (!pkg_file_facts(local, cid, sizeof(cid), cat, sizeof(cat), title, sizeof(title), &size)) {
        snprintf(err, errsz, "That file is not a PS4 package");
        return -2;
    }
    if (!cid[0]) {
        snprintf(err, errsz, "That package does not carry a content id, so the console will not "
                             "accept it");
        return -3;
    }
    job_refresh();
    /* TEST AND CLAIM UNDER ONE LOCK - see the claim block beside g_job. */
    long long claim = job_claim(JOB_CLAIM_FRESH, NULL);
    if (!claim) {
        snprintf(err, errsz, "An install is already running on this PS4");
        return -4;
    }
    int tok = localpkg_register(local);
    if (tok < 0) {
        job_claim_abort(claim);
        snprintf(err, errsz, "Too many packages are already queued from this console - reload the "
                             "shop and try again");
        return -5;
    }
    /* THE URL HAS TO END IN .pkg, and that cost an afternoon to find. Handing the transfer service
       `.../pkgfile/0` is refused with 0x80990033 no matter what address it is on - the console's
       own log says it in words: "[BGFT] ERROR: [2239] Not supported extension." It reads the
       EXTENSION out of the URL and will not touch a package whose url does not look like one. The
       byte-identical file offered from the PC as `/library/NAME.pkg` installed first time, which is
       what made the address look like the culprit when it never was.

       The token parser on the serving side stops at the dot, so `/pkgfile/0.pkg` is still token 0.
       Loopback rather than our LAN address: both are accepted now, and 127.0.0.1 cannot break if
       the console's address changes under us. */
    /* THE CONSOLE'S OWN LAN ADDRESS, NOT 127.0.0.1, AND THE DIFFERENCE IS NOT COSMETIC.
     *
     * With PlayStation Network unreachable - which is the configuration this shop asks for, because a
     * reachable PSN refuses to install any title the Store has an update for and deletes fake-signed
     * retail titles on restart - the download service refuses a LOOPBACK url outright:
     *
     *     uri=http://127.0.0.1:8710/pkgfile/0.pkg   register failed rc=0x80991404
     *     klog: [BGFT] ERROR: [360] status = 404 / [BGFT] [577] !!! CDN Auth Expired !!!
     *
     * The identical package offered at a LAN address registered first time and installed completely,
     * with app.pbm, app.json and app.xml written and a launch ticket created. Two attempts, one
     * difference. Whatever the service does with a loopback host, it ends in an authentication path
     * that cannot work with Sony unreachable.
     *
     * lan_ip_str() is still THIS console serving THIS package to itself - no PC involved, so the app
     * still installs itself with everything else switched off. It just says where it is by its
     * address on the network instead of by loopback. */
    char uri[256];
    snprintf(uri, sizeof(uri), "http://%s:%d/pkgfile/%d.pkg", lan_ip_str(), (int)PORT, tok);
    const char *label = title[0] ? title : local;
    OrbisBgftTaskId task = BGFT_INVALID_TASK_ID;
    if (bgft_install_url(uri, label, cid, size, pkg_type_for_category(cat), err, errsz, &task) != 0) {
        job_claim_abort(claim);
        return -6;
    }

    pthread_mutex_lock(&g_job_lock);
    /* THE CLAIM CAN BE TAKEN WHILE THE REGISTRATION IS IN FLIGHT - a cancel arriving in that window
       clears it. Filling a slot somebody else now owns would orphan a task, which is the whole
       thing this change exists to stop, so the task just made is handed straight back instead. */
    if (!job_claim_is_mine_locked(claim)) {
        pthread_mutex_unlock(&g_job_lock);
        bgft_release(task);
        snprintf(err, errsz, "That install was stopped before it started");
        return -7;
    }
    memset(&g_job, 0, sizeof(g_job));
    g_job.active = 1;
    g_job.task = task;
    g_job.job_id = now_ms();
    g_job.started_ms = now_ms();
    g_job.expect = size;
    snprintf(g_job.uri, sizeof(g_job.uri), "%s", uri);
    snprintf(g_job.name, sizeof(g_job.name), "%s", label);
    snprintf(g_job.cid, sizeof(g_job.cid), "%s", cid);
    snprintf(g_job.cat, sizeof(g_job.cat), "%s", cat ? cat : "");
    tid_from_cid(cid, g_job.tid, sizeof(g_job.tid));
    /* WHICH RELEASE THIS PACKAGE IS, if this console fetched it: the note beside the file. It is
       recorded against the title once the install has finished, so the panel knows what is
       installed here with no PC to ask - see the "installed" verdict in job_refresh. */
    {
        const char *sl = strrchr(local, '/');
        g_job.taken[0] = 0;
        if (sl && sl > local) {
            char ldir[600], tg[160], dg[72];
            snprintf(ldir, sizeof(ldir), "%.*s", (int)(sl - local), local);
            dl_taken_version(ldir, sl + 1, tg, sizeof(tg));
            ver_trim(tg);
            p4_note_digest(ldir, sl + 1, dg, sizeof(dg));
            p4_note_text(g_job.taken, sizeof(g_job.taken), tg, dg);
        }
    }
    job_baseline_locked();
    snprintf(g_job.state, sizeof(g_job.state), "downloading");
    snprintf(g_job.msg, sizeof(g_job.msg), "The PS4 is installing it from its own storage");
    g_job_claim = 0;
    pthread_mutex_unlock(&g_job_lock);
    ilog("install: local package %s (%s, %s, %lld bytes) -> task %d",
         local, cid, pkg_type_for_category(cat), size, (int)task);
    return 0;
}

/* ---------------------------------------------------------------- the direct lane
 *
 * Install a package that is ALREADY on this console's storage, using the console's own installer
 * rather than its downloader. No task, no URL, no transfer, and no patch check.
 *
 * Reports through the same g_job as every other install so the page and the companion need to know
 * nothing new; g_job.direct tells job_refresh to read progress from AppInstUtil instead of BGFT.
 */
static void *install_direct_thread(void *arg);

/* THE PATH WE WRITE AND THE PATH THE INSTALLER MUST BE GIVEN ARE NOT THE SAME PATH.
 *
 * Our process sees the shop's own storage as /data. SceShellCore, which is what actually performs
 * the install, sees that identical filesystem as /user/data. Hand it our view and it cannot find
 * the file - measured here as rc=0x80020012 (errno 18) for a package that was demonstrably present
 * and readable, whose title id the console had just read out of it successfully.
 *
 * The PS5 half of this project learned the same lesson and wrote it down (ps5-app/onconsole/server.c,
 * TILE_PKG_INSTALL): there the wrong path answers 0x80A40029. Different console, different code,
 * same trap - which is why this is a named function with the reason attached rather than a string
 * concatenation somewhere in the middle of an install.
 *
 * Anything that is not under /data is passed through untouched: /user/... is already the installer's
 * own view, and a package on USB is somewhere only it knows how to name. */
static void installer_path(const char *ours, char *out, size_t outsz) {
    if (!strncmp(ours, "/data/", 6))
        snprintf(out, outsz, "/user/data/%s", ours + 6);
    else
        snprintf(out, outsz, "%s", ours);
}

static int install_direct_start(const char *local, char *err, size_t errsz) {
    if (!ai_install_pkg_fn) {
        snprintf(err, errsz, "This PS4 does not have the direct installer this needs");
        return -1;
    }
    struct stat st;
    if (stat(local, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size < 4096) {
        snprintf(err, errsz, "There is no package at that path on the console");
        return -2;
    }
    /* A PS4 package begins \x7FCNT. Checking here means a truncated or half-copied file is caught
       before the console's installer is asked to look at it. */
    int f = open(local, O_RDONLY);
    if (f < 0) { snprintf(err, errsz, "The console cannot read that file"); return -3; }
    unsigned char magic[4] = {0};
    ssize_t got = read(f, magic, 4);
    close(f);
    if (got != 4 || magic[0] != 0x7F || magic[1] != 'C' || magic[2] != 'N' || magic[3] != 'T') {
        snprintf(err, errsz, "That file is not a PS4 package");
        return -4;
    }

    /* THE TITLE ID COMES FROM THE CONSOLE, not from our own parsing of the name or the header. */
    char tid[32] = {0};
    int is_app = 0;
    if (ai_tid_from_pkg_fn) {
        int rc = ai_tid_from_pkg_fn(local, tid, &is_app);
        if (rc != 0) {
            ilog("direct: the console could not read a title id from %s (rc=0x%08X)",
                 local, (unsigned)rc);
            tid[0] = 0;
        }
    }

    /* Same staleness guard as the other lanes: a job that finished but has not been polled still
       reads "downloading", and refusing on that would block every install after the first. */
    job_refresh();
    /* Claimed the same way as every other lane, and for the same reason - the gap here is file I/O
       rather than a service call, which is wider, not narrower. */
    long long dclaim = job_claim(JOB_CLAIM_DIRECT, NULL);
    if (!dclaim) {
        snprintf(err, errsz, "An install is already running on this PS4 - wait for it to finish");
        return -5;
    }

    /* THE CONTENT ID, for progress. sceAppInstUtilGetInstallProgressInfo is keyed on the content id,
       not the title id, and pkg_file_facts already reads it straight out of the package header - the
       same reader the BGFT lane uses. Progress is a nicety; the verdict never depends on it. */
    char cid[64] = {0}, cat[16] = {0}, title[160] = {0};
    long long psize = 0;
    pkg_file_facts(local, cid, sizeof(cid), cat, sizeof(cat), title, sizeof(title), &psize);

    /* AN UPDATE IS NOT A BASE GAME, and this lane will hand either one to the console without an
       opinion unless it is told to have one.
       Measured the hard way: a 10,682,368-byte UPDATE package for a game that was not installed was
       accepted and written to /user/app/CUSA14409/app.pkg - the base-game slot - with artwork under
       /user/appmeta and NO row in app.db. Two orphaned directories and a title the console did not
       list. The package's own param.sfo says what it is ('gd' a game, 'gp' a patch, 'ac' additional
       content), and the rule is the same one the PC companion already enforces: an add-on needs its
       base game present, because the console has nowhere to put it otherwise. */
    if (!strcmp(cat, "gp") || !strcmp(cat, "ac")) {
        char btid[32] = {0};
        if (tid[0]) snprintf(btid, sizeof(btid), "%s", tid);
        else        tid_from_cid(cid, btid, sizeof(btid));
        /* NOT sceAppInstUtilAppExists. It answered "exists" for a title whose /user/app directory
           had just been deleted by hand and which app.db had never listed - so whatever question it
           answers, it is not "is this game installed". Measured: the gate below passed on its word
           and a 10 MB update was written into the base-game slot for the second time.
           The two proofs this project already trusts are used instead, and both must agree: a row in
           the console's own database, and app.pkg on disk with bytes in it. */
        int listed = btid[0] && console_lists_title(btid);
        long long base_bytes = btid[0] ? installed_app_pkg(btid) : 0;
        if (!listed || base_bytes <= 0) {
            snprintf(err, errsz,
                     "This is %s, and %s is not installed on this PS4 yet. Install the game first, "
                     "then add this",
                     !strcmp(cat, "gp") ? "an update" : "extra content",
                     title[0] ? title : "the game it belongs to");
            ilog("direct: refused %s - category '%s' for %s, which the console %s and whose "
                 "app.pkg is %lld bytes", local, cat, btid[0] ? btid : "?",
                 listed ? "lists" : "does not list", base_bytes);
            job_claim_abort(dclaim);
            return -7;
        }
    }

    pthread_mutex_lock(&g_job_lock);
    if (!job_claim_is_mine_locked(dclaim)) {   /* taken from us - see install_local_pkg */
        pthread_mutex_unlock(&g_job_lock);
        snprintf(err, errsz, "That install was stopped before it started");
        return -8;
    }
    memset(&g_job, 0, sizeof(g_job));
    g_job.active = 1;
    g_job.direct = 1;
    g_job.task = BGFT_INVALID_TASK_ID;
    g_job.job_id = now_ms();
    g_job.started_ms = now_ms();
    g_job.expect = (long long)st.st_size;
    snprintf(g_job.uri, sizeof(g_job.uri), "%s", local);
    snprintf(g_job.cid, sizeof(g_job.cid), "%s", cid);
    snprintf(g_job.cat, sizeof(g_job.cat), "%s", cat);
    /* The console's own title id wins; the content id's is the fallback. */
    if (tid[0]) snprintf(g_job.tid, sizeof(g_job.tid), "%s", tid);
    else        tid_from_cid(cid, g_job.tid, sizeof(g_job.tid));
    const char *base = strrchr(local, '/');
    snprintf(g_job.name, sizeof(g_job.name), "%s", title[0] ? title : (base ? base + 1 : local));
    job_baseline_locked();
    snprintf(g_job.state, sizeof(g_job.state), "downloading");
    snprintf(g_job.msg, sizeof(g_job.msg), "The PS4 is installing it from its own storage");
    g_job_claim = 0;
    pthread_mutex_unlock(&g_job_lock);

    char ipath[1100];
    installer_path(local, ipath, sizeof(ipath));
    ilog("direct: installing %s (%lld bytes, title %s, category '%s') with the console's own "
         "installer%s%s", local, (long long)st.st_size, tid[0] ? tid : "?", cat[0] ? cat : "?",
         strcmp(ipath, local) ? " - it sees that file as " : "",
         strcmp(ipath, local) ? ipath : "");

    pthread_t t;
    pthread_attr_t at;
    pthread_attr_init(&at);
    pthread_attr_setstacksize(&at, 256 * 1024);
    char *copy = strdup(ipath);
    if (!copy || pthread_create(&t, &at, install_direct_thread, copy) != 0) {
        free(copy);
        pthread_attr_destroy(&at);
        pthread_mutex_lock(&g_job_lock);
        g_job.active = 0;
        pthread_mutex_unlock(&g_job_lock);
        snprintf(err, errsz, "The console could not start the install");
        return -6;
    }
    pthread_detach(t);
    pthread_attr_destroy(&at);
    return 0;
}

static void *install_direct_thread(void *arg) {
    char *local = (char *)arg;
    char tid[32];
    pthread_mutex_lock(&g_job_lock);
    snprintf(tid, sizeof(tid), "%s", g_job.tid);
    pthread_mutex_unlock(&g_job_lock);

    /* AN EXISTING TITLE HAS TO BE PREPARED FOR OVERWRITE, which is the console's own word for it.
       Skipped when we could not learn the title id - the installer is then left to decide. */
    if (tid[0] && ai_prep_overwrite_fn && installed_app_pkg(tid) > 0 && console_lists_title(tid)) {
        int rc = ai_prep_overwrite_fn(local);
        ilog("direct: %s is already installed - prepare-overwrite rc=0x%08X", tid, (unsigned)rc);
    }

    int rc = ai_install_pkg_fn(local, NULL);
    ilog("direct: the console's installer answered rc=0x%08X for %s", (unsigned)rc, local);

    /* THE VERDICT IS job_refresh'S TO WRITE, NOT THIS THREAD'S. Both of them writing it raced: a
       refresh that read the return code as zero (because this thread had not stored it yet) then
       wrote "downloading" over the failure this thread had just recorded, and the job reported a
       non-zero code beside a running state for ever. So this stores the code and nothing else, and
       one function turns codes into verdicts - which is how the BGFT lane has always worked. */
    pthread_mutex_lock(&g_job_lock);
    g_job.rc = (unsigned)rc;
    pthread_mutex_unlock(&g_job_lock);
    free(local);
    return NULL;
}

static void install_local_path(int fd, const char *local) {
    char err[320] = {0};
    if (install_local_pkg(local, err, sizeof(err)) != 0) {
        int busy = (strstr(err, "already running") != NULL);
        /* SAID IN THE LOG, not only to whoever asked. The RArch cores were downloaded onto this
           console, the page asked for them to be installed, and nothing was installed - and the
           log could not say why, because a refusal here went back to the page and nowhere else. */
        ilog("install: refused %s - %s", local, err);
        char esc[400], out[620];
        json_escape(err, esc, sizeof(esc));
        snprintf(out, sizeof(out), "{\"ok\":false,\"queued\":false,%s\"error\":\"%s\"}",
                 busy ? "\"busy\":true," : "", esc);
        if (busy) send_status(fd, "409 Conflict", "application/json", out);
        else      send_json(fd, out);
        return;
    }
    pthread_mutex_lock(&g_job_lock);
    long long jid = g_job.job_id;
    int task = (int)g_job.task;
    pthread_mutex_unlock(&g_job_lock);
    char out[260];
    snprintf(out, sizeof(out),
             "{\"ok\":true,\"queued\":true,\"local\":true,\"job_id\":%lld,\"task\":%d}",
             jid, task);
    send_json(fd, out);
}

/* ------------------------------------------------ the dashboard app this ELF carries
 *
 * The PS5 build installs its tile on boot; this does the same for the PS4, and for the same reason:
 * without it there is nothing on the console to press, and the shop only exists while this payload
 * happens to be loaded.
 *
 * INTELLIGENTLY, meaning it does the least it can get away with:
 *   - already installed at this version or newer  -> nothing at all, not even a write to disk
 *   - installed but older                         -> install over it, which is how the PS4 updates
 *   - not there                                   -> install it
 *
 * "Installed" is app.pkg on disk with bytes in it, never an app.db row on its own - the rule this
 * project learned on the PS5, where trusting the row produced 53 phantom installs. The version
 * comes from tbl_appinfo's APP_VER, which is the field the console itself updates when a package
 * is installed over another.
 *
 * Nothing here touches the jailbreak's folders or files. The staged copy lives under our own
 * /data/pkg-mutant-shop, and the install goes down our own BGFT lane - the same one a game from
 * the PC uses, serving the file to the console from this very process.
 */
/* THE VERSION THE ELF CARRIES. It must be HIGHER than what the console already has or the check
   below decides there is nothing to do - and "01.00" here against the package's "1.00" normalises
   to the same number, so every fix shipped in the package would have been invisible for ever.
   ps4-app/onconsole/build-wsl.sh now refuses to build when these two disagree. Bump BOTH whenever
   ps4-app/tile-pkg changes. Zero-padded NN.NN, which is the form every other title on the console
   uses. */
#define PS4_TILE_VER   "01.05"
#define TILE_PKG_DISK  SHOP_DATA_DIR "/pms-tile.pkg"

/* WHICH OF TWO TILE VERSIONS IS NEWER is ver_cmp's question now (3.99.4), the one rule every
   version comparison in this app follows. It is format-tolerant the way the old digits-only reading
   was meant to be - "01.04" and "1.4" are the same release, which the old reading (104 against 14)
   got wrong - and an empty or unreadable installed version still means "install it". */

/* The version of the app the console currently has, or "" if it has none. */
static void tile_installed_ver(char *out, size_t outsz) {
    out[0] = 0;
    /* No g_scan_lock and no shared static: console_titles_cached needs neither now, and taking that
       lock here was half of the recursive-lock defect it used to be on the other side of. */
    ps4_title_t *rows = (ps4_title_t *)calloc(MAX_TITLES, sizeof(ps4_title_t));
    if (!rows) return;
    int n = console_titles_cached(rows, MAX_TITLES);
    for (int i = 0; i < n; i++)
        if (!strcmp(rows[i].tid, PS4_TILE_TID)) { snprintf(out, outsz, "%s", rows[i].ver); break; }
    free(rows);
}

/* Write the embedded package out and hand it to the install lane. 0 = handed over. */
static int tile_stage_and_install(char *detail, size_t dsz) {
    size_t len = (size_t)(tb_ps4_tile_pkg_end - tb_ps4_tile_pkg);
    /* A PS4 package begins \x7FCNT. Checking it here means a truncated or mis-built bundle is
       caught before the console is asked to install anything. */
    if (len < 4096 || tb_ps4_tile_pkg[0] != 0x7F || tb_ps4_tile_pkg[1] != 'C' ||
        tb_ps4_tile_pkg[2] != 'N' || tb_ps4_tile_pkg[3] != 'T') {
        snprintf(detail, dsz, "the embedded package looks wrong (%zu bytes)", len);
        return -1;
    }
    mkdir(SHOP_DATA_DIR, 0777);
    int f = open(TILE_PKG_DISK, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (f < 0) { snprintf(detail, dsz, "cannot write %s", TILE_PKG_DISK); return -2; }
    size_t off = 0;
    while (off < len) {
        ssize_t w = write(f, tb_ps4_tile_pkg + off, len - off);
        if (w <= 0) break;
        off += (size_t)w;
    }
    close(f);
    if (off != len) { snprintf(detail, dsz, "short write %zu/%zu", off, len); return -3; }

    /* TWO LANES, AND THE SECOND ONE IS NOT A CONSOLATION PRIZE.
     *
     * The BGFT lane is preferred because a finished BGFT task is what makes the icon openable at all.
     * But BGFT refuses to register anything when it cannot authenticate with Sony's content network -
     * measured as 0x80991404, klog "!!! CDN Auth Expired !!!" - and a console with PlayStation Network
     * blocked is exactly the configuration this shop asks for, because a reachable PSN refuses to
     * install any title the Store has an update for and deletes fake-signed retail titles on restart.
     *
     * So when BGFT will not take it, the console's own installer will: the app is installed and up to
     * date either way. What the direct lane cannot produce is the launch ticket, and that is said out
     * loud rather than papered over - an icon that is present but will not open is a different problem
     * from an icon that is missing, and the log should let someone tell them apart. */
    char err[256] = {0};
    if (install_local_pkg(TILE_PKG_DISK, err, sizeof(err)) == 0) {
        snprintf(detail, dsz, "handed over to the download service (%zu bytes)", len);
        return 0;
    }
    /* THE FALLBACK MUST NOT MAKE THINGS WORSE, and it did.
     *
     * The console's own installer writes app.pkg and extracts the artwork, but NOT app.pbm, app.json
     * or app.xml, and it creates no launch ticket. Measured: it turned a COMPLETE five-file install of
     * this app into app.pkg alone, and the icon went from opening the shop to CE-32930-7. That is a
     * downgrade dressed up as a repair.
     *
     * So it is only used when there is nothing to lose - the app is not installed, or it is installed
     * but already unlaunchable. An install that is complete and has a ticket is left exactly as it is,
     * and the reason is logged, because "the shop declined to touch a working icon" is information and
     * silence is not. The PC repairs it properly when it can (see the companion's tile watchdog):
     * BGFT accepts a package served by the PC even when it refuses one this console serves itself. */
    long long have_bytes = installed_app_pkg(PS4_TILE_TID);
    int have_ticket = ticket_count_for(PS4_TILE_TID) > 0;
    if (have_bytes > 0 && have_ticket) {
        ilog("tile: the download service would not take it (%s) - and the icon on this console is "
             "already installed and openable, so it is being left alone rather than replaced by an "
             "install that cannot make a launch ticket", err);
        snprintf(detail, dsz, "%s - left the working icon alone", err);
        return -5;
    }
    ilog("tile: the download service would not take it (%s) - trying the console's own installer "
         "(it cannot create a launch ticket, so the icon may need the PC to finish the job)", err);
    char err2[256] = {0};
    if (install_direct_start(TILE_PKG_DISK, err2, sizeof(err2)) == 0) {
        snprintf(detail, dsz, "handed to the console's own installer (%zu bytes) - note that this "
                              "lane cannot create a launch ticket", len);
        return 0;
    }
    snprintf(detail, dsz, "%s, and the console's own installer said: %s", err, err2);
    return -4;
}

/* IS THE CONSOLE'S COPY THE PACKAGE THIS ELF CARRIES?
 *
 * The version number alone cannot answer that, and this console proved it: a cancelled update left
 * app.db saying 01.02 while /user/app/PKGM00001/app.pkg still held the 01.01 bytes. A version check
 * on its own then says "nothing to do" for ever and the console stays wrong permanently.
 *
 * So compare the bytes. One sequential read of the installed package against the copy already in
 * this process's memory, 64 KB at a time, no allocation, stopping at the first difference - which
 * for a mismatch is usually inside the first block. Measured twice on 13.52: the installed app.pkg
 * is byte-identical to the package we hand over, so equality is the right expectation.
 * Returns 1 when they match, and 1 when the file cannot be read through - an unreadable file is not
 * evidence of a mismatch, and guessing would reinstall on every boot. */
static int tile_bytes_match(void) {
    size_t len = (size_t)(tb_ps4_tile_pkg_end - tb_ps4_tile_pkg);
    long long sz = 0, mt = 0;
    if (!app_pkg_facts(PS4_TILE_TID, &sz, &mt)) return 1;
    if ((size_t)sz != len) return 0;
    for (int i = 0; APP_ROOTS[i]; i++) {
        char p[600];
        snprintf(p, sizeof(p), "%s/%s/app.pkg", APP_ROOTS[i], PS4_TILE_TID);
        int f = open(p, O_RDONLY);
        if (f < 0) continue;
        unsigned char buf[65536];
        size_t off = 0;
        int same = 1;
        while (off < len) {
            size_t want = len - off < sizeof(buf) ? len - off : sizeof(buf);
            ssize_t r = read(f, buf, want);
            if (r <= 0) { same = -1; break; }
            if (memcmp(buf, tb_ps4_tile_pkg + off, (size_t)r)) { same = 0; break; }
            off += (size_t)r;
        }
        close(f);
        if (same < 0) return 1;      /* could not finish reading - do not call that a mismatch */
        return same;
    }
    return 1;
}

/* ONE REPAIR ATTEMPT PER BUILD. If some future firmware re-wraps app.pkg as it installs it, the
 * compare above would differ on every boot and this shop would reinstall its own icon on every
 * boot. The stamp records which build already tried, so that costs one install, once.
 *
 * IT HAS TO IDENTIFY THE BUILD, NOT THE VERSION NUMBER. The first version of this wrote
 * PS4_TILE_VER alone, and that is not enough: the package changes whenever anything inside it
 * changes - a rebuilt eboot, a new icon - while the version stays put for a fix
 * that does not deserve a bump. Measured immediately: a rebuilt 01.04 package was refused with
 * "still differs after one repair" and the console kept the older 01.04 bytes for ever.
 *
 * So the stamp is the version plus a fingerprint of the package this ELF actually carries. A new
 * build is a new fingerprint and gets its one attempt; the same build hitting the same mismatch
 * twice is the runaway case the stamp exists to stop, and still stops. FNV-1a over a copy already
 * in memory - no file read, and it runs once at boot. */
#define TILE_STAMP SHOP_DATA_DIR "/tile-repair.stamp"

static void tile_build_id(char *out, size_t outsz) {
    size_t len = (size_t)(tb_ps4_tile_pkg_end - tb_ps4_tile_pkg);
    unsigned long long h = 1469598103934665603ULL;          /* FNV-1a 64 offset basis */
    for (size_t i = 0; i < len; i++) {
        h ^= (unsigned long long)tb_ps4_tile_pkg[i];
        h *= 1099511628211ULL;
    }
    snprintf(out, outsz, "%s-%zu-%016llx", PS4_TILE_VER, len, h);
}

static int tile_repair_tried(void) {
    char want[64];
    tile_build_id(want, sizeof(want));
    int f = open(TILE_STAMP, O_RDONLY);
    if (f < 0) return 0;
    char b[64] = {0};
    ssize_t n = read(f, b, sizeof(b) - 1);
    close(f);
    if (n <= 0) return 0;
    for (int i = 0; b[i]; i++)
        if (b[i] == '\n' || b[i] == '\r') { b[i] = 0; break; }
    return !strcmp(b, want);
}
static void tile_repair_mark(void) {
    char id[64];
    tile_build_id(id, sizeof(id));
    mkdir(SHOP_DATA_DIR, 0777);
    int f = open(TILE_STAMP, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (f < 0) return;
    (void)!write(f, id, strlen(id));
    close(f);
}

/* ------------------------------------------------------- install-path cleanup
 *
 * What an install leaves behind on this console, and what is safe to remove:
 *
 *   /data/pkg-mutant-shop/pms-tile.pkg   OURS. Staged so the console could fetch it. Once the
 *                                        console has its own copy under /user/app it is dead
 *                                        weight - and it is a second copy of a package this very
 *                                        ELF already carries, so it is 6.6 MB of the same thing
 *                                        twice.
 *   /user/bgft/task/<id>                 the console's, one directory per registered task. Swept
 *                                        by bgft_sweep_ours(), which only ever releases a task
 *                                        whose own record names one of our routes.
 *   the /pkgfile token table             in memory; it goes when the process does.
 *
 * NEVER removed: a package the console might still be reading - which is why this only runs after
 * app.pkg proves the install finished, not on a return code; anything under /user/app or
 * /user/appmeta, because that IS the installed app; and anything at all outside
 * /data/pkg-mutant-shop, because nothing this shop writes lives anywhere else. In particular it
 * does not touch the jailbreak's folders, which are not ours to tidy.
 */
static void install_path_cleanup(const char *why) {
    /* EVERY staged copy of the dashboard app in our own directory, not just the one this build
       happens to name. A package staged by an older build, or put there by hand while working out
       why an install stalled, is the same 6.6 MB of dead weight - and the name pattern is ours
       alone. Bounded to SHOP_DATA_DIR and to "pms-tile*.pkg": nothing else is ever a candidate. */
    DIR *d = opendir(SHOP_DATA_DIR);
    if (!d) return;
    struct dirent *e;
    int gone = 0;
    long long freed = 0;
    while ((e = readdir(d))) {
        const char *n = e->d_name;
        size_t ln = strlen(n);
        if (strncmp(n, "pms-tile", 8)) continue;
        if (ln < 4 || strcmp(n + ln - 4, ".pkg")) continue;
        char p[700];
        struct stat st;
        snprintf(p, sizeof(p), "%s/%s", SHOP_DATA_DIR, n);
        if (stat(p, &st) != 0 || !S_ISREG(st.st_mode)) continue;
        if (unlink(p) == 0) { gone++; freed += (long long)st.st_size; }
        else ilog("cleanup: could not remove %s", p);
    }
    closedir(d);
    if (gone)
        ilog("cleanup: removed %d staged package%s (%lld bytes) - %s",
             gone, gone == 1 ? "" : "s", freed, why);
}

/* Decide, then act. Runs on its own thread once the server is listening, because the install lane
   serves the package to the console from this very process - the socket has to be up first. */
static void *tile_thread(void *unused) {
    (void)unused;
    char have[16] = {0};
    long long bytes = 0, base_mtime = 0;
    int had = app_pkg_facts(PS4_TILE_TID, &bytes, &base_mtime);
    tile_installed_ver(have, sizeof(have));
    int vc = have[0] ? ver_cmp(have, PS4_TILE_VER) : -2;     /* -2: cannot tell */

    if (bytes > 0 && (vc == 0 || vc == 1)) {        /* this version or newer */
        /* A LAUNCH TICKET IS PART OF BEING INSTALLED. Without one the icon is on the home screen and
           does nothing - the console refuses to start a title BGFT has no task for. Reinstalling is
           what creates one, and it costs four seconds from a copy this ELF already carries, so an
           icon that cannot open is always worth that. */
        int tickets = ticket_count_for(PS4_TILE_TID);
        if (tile_bytes_match() && tickets > 0) {
            ilog("tile: already installed at %s (carrying %s) - nothing to do",
                 have[0] ? have : "?", PS4_TILE_VER);
            return NULL;
        }
        if (tile_bytes_match() && tickets == 0) {
            ilog("tile: installed at %s and correct, but it has no launch ticket - the console would "
                 "refuse to open it, so installing it again to make one", have[0] ? have : "?");
        } else {
        if (tile_repair_tried()) {
            ilog("tile: the console's copy still differs from this build after one repair "
                 "- leaving it alone");
            return NULL;
        }
        /* NOT MARKED HERE. This used to burn the one attempt before making it, and THIS lane is
           the one that cannot work: the download service refuses a package the console serves to
           itself once PlayStation Network is blocked (0x80991404). So a failure here consumed the
           attempt that the PC - which the service does accept a package from - was going to make.
           The stamp is set when an install actually finishes, in job_refresh. */
        ilog("tile: the console reports %s but its copy is not the package this build carries "
             "- reinstalling it", have[0] ? have : "?");
        }
    } else if (bytes > 0) {
        ilog("tile: installed at %s, this build carries %s - updating", have[0] ? have : "?",
             PS4_TILE_VER);
    } else {
        ilog("tile: not installed - installing %s", PS4_TILE_VER);
    }

    char detail[300] = {0};
    int rc = tile_stage_and_install(detail, sizeof(detail));
    if (rc != 0) {
        ilog("tile: could not install it - %s", detail);
        return NULL;
    }
    /* Wait for the console to finish, then check the FILE rather than the return code. */
    for (int i = 0; i < 90; i++) {
        sleep(2);
        /* CHANGED, not merely present. This loop used to fire on the first tick of an UPDATE,
           because app.pkg was already there from the version being replaced - and it then deleted
           the staged package the console was in the middle of downloading. */
        long long nsz = 0, nmt = 0;
        int now_has = app_pkg_facts(PS4_TILE_TID, &nsz, &nmt);
        if (now_has && (!had || nsz != bytes || nmt != base_mtime)) {
            ilog("tile: installed (%lld bytes on disk)", nsz);
            /* THE STAGED COPY GOES NOW. The console has its own copy under /user/app; ours
               was only ever the thing we served to it, and leaving it behind means carrying
               the package twice on the drive for ever - once there and once inside this very
               ELF. Only after the install is PROVEN by app.pkg on disk, never on a return
               code. */
            install_path_cleanup("the dashboard app finished installing");
            notify("PKG MUTANT SHOP is on your home screen\nOpen it from there any time");
            return NULL;
        }
        job_refresh();
        pthread_mutex_lock(&g_job_lock);
        int failed = g_job.active && !strcmp(g_job.state, "error");
        char why[200];
        snprintf(why, sizeof(why), "%s", g_job.msg);
        pthread_mutex_unlock(&g_job_lock);
        if (failed) { ilog("tile: the console stopped the install - %s", why); return NULL; }
    }
    ilog("tile: the console never finished installing it");
    return NULL;
}

static void tile_start(void) {
    pthread_t t;
    pthread_attr_t at;
    pthread_attr_init(&at);
    pthread_attr_setstacksize(&at, 256 * 1024);
    if (pthread_create(&t, &at, tile_thread, NULL) == 0) pthread_detach(t);
    pthread_attr_destroy(&at);
}

/* Does the request take a gzip body? "gzip" in Accept-Encoding, unless it is refused outright with
   q=0. Searched only up to the end of that one header line. */
static int accepts_gzip(const char *req) {
    const char *h = req ? strcasestr_local(req, "\naccept-encoding:") : NULL;
    if (!h) return 0;
    h += 17;
    const char *end = strstr(h, "\r\n");
    if (!end) end = h + strlen(h);
    for (const char *p = h; p + 4 <= end; p++) {
        if (strncasecmp(p, "gzip", 4)) continue;
        const char *q = p + 4;
        while (q < end && (*q == ' ' || *q == '\t')) q++;
        if (q < end && *q == ';') {
            q++;
            while (q < end && (*q == ' ' || *q == '\t')) q++;
            if (q + 1 < end && (*q == 'q' || *q == 'Q') && q[1] == '=') {
                q += 2;
                int nonzero = 0;
                for (; q < end && ((*q >= '0' && *q <= '9') || *q == '.'); q++)
                    if (*q >= '1' && *q <= '9') nonzero = 1;
                if (!nonzero) return 0;          /* "gzip;q=0" - explicitly not wanted */
            }
        }
        return 1;
    }
    return 0;
}

/* THE PAGE IN A THIRD OF THE BYTES (3.99.4). The UI bundle now carries a gzip copy of every text
 * file over 1 KB as "<name>.gz", and extract_web lays it down beside the original. A client that
 * takes gzip gets that copy with Content-Encoding: gzip - index.html is ~1.78 MB raw and ~0.5 MB
 * gzipped, over a console's Wi-Fi, after every ELF load. Its ETag is the PLAIN file's plus "-gz"
 * (send_file_ex), so a reload is still a 304.
 *
 * ONLY A .gz THAT IS AT LEAST AS NEW AS THE PLAIN FILE IS TRUSTED. extract_web removes a stale one
 * whenever it rewrites the plain file and the bundle carries no gzip copy of it, and this check is
 * the second guard: a compressed copy older than the file it claims to be must never be served for
 * it. config.js is never served compressed - it is the one file a deploy rewrites on the console,
 * so the bundle's copy of it is by definition the wrong one. */
static void serve_static(int fd, const char *path, const char *req) {
    if (strstr(path, "..")) { send_status(fd, "403 Forbidden", "text/plain", "no"); return; }
    char full[700];
    if (!strcmp(path, "/") || path[0] == 0)
        snprintf(full, sizeof(full), "%s/index.html", WEB_ROOT);
    else
        snprintf(full, sizeof(full), "%s%s", WEB_ROOT, path);
    size_t fl = strlen(full);
    int is_cfg = fl >= 10 && !strcmp(full + fl - 10, "/config.js");
    int is_gz = fl >= 3 && !strcmp(full + fl - 3, ".gz");
    if (!is_cfg && !is_gz) {
        char gzp[720];
        struct stat ps, gs;
        snprintf(gzp, sizeof(gzp), "%s.gz", full);
        if (stat(full, &ps) == 0 && S_ISREG(ps.st_mode) &&
            stat(gzp, &gs) == 0 && S_ISREG(gs.st_mode) && gs.st_size > 0 &&
            gs.st_mtime >= ps.st_mtime) {
            if (accepts_gzip(req) && send_file_ex(fd, gzp, req, full, &ps, 1, 1) == 0) return;
            /* the same file uncompressed, still saying that it varies */
            if (send_file_ex(fd, full, req, full, NULL, 0, 1) == 0) return;
        }
    }
    if (send_file_req(fd, full, req) != 0)
        send_status(fd, "404 Not Found", "text/plain", "not found");
}

/* ============================ /api/payloads, SCHEMA api:2 (3.99.5, CONTRACT A1, A2, C4, D2) ===
 *
 * Functions of their own (G5.2): handle_get is the deepest frame on a 256 KB connection stack at
 * -O0, where every branch's locals are held at once, and the old inline block carried an out[16384]
 * and four more arrays that grew every request. Everything that grows with the console's contents
 * is on the heap now (p4b_t), and a list that would still pass its ceiling stops at its last whole
 * entry with "truncated" added - neither a 3.99.4 page nor a 3.99.4 companion ever receives a cut
 * document, and a heap that says no is a 503, never a document with a list missing.
 *
 * Every 3.99.4 key keeps its name and meaning; the api:2 additions name each file by its sha256
 * (A3), say what runs (the GoldHEN-port rule, ran records) and carry the signatures that let a
 * window skip a repaint, or an update check, it does not need.
 * ============================================================================================ */

#define P4_FNV_INIT 1469598103934665603ULL
static unsigned long long p4_fnv(unsigned long long h, const char *s, size_t n) {
    for (size_t i = 0; i < n; i++) {
        h ^= (unsigned char)s[i];
        h *= 1099511628211ULL;
    }
    return h;
}
static unsigned long long p4_fnv_s(unsigned long long h, const char *s) {
    return p4_fnv(h, s ? s : "", s ? strlen(s) : 0);
}
static unsigned long long p4_fnv_ll(unsigned long long h, long long v) {
    char b[32];
    int n = snprintf(b, sizeof(b), "%lld;", v);
    return p4_fnv(h, b, (size_t)n);
}

/* A word the console takes from a query and writes back into a reply or a file name: lowercase
   letters, digits and . _ - only, 1 to max bytes, never starting with a dot. */
static int p4_word_ok(const char *s, size_t max) {
    size_t n = s ? strlen(s) : 0;
    if (!n || n > max || s[0] == '.') return 0;
    for (size_t i = 0; i < n; i++) {
        char c = s[i];
        if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '.' || c == '_' || c == '-'))
            return 0;
    }
    return !strstr(s, "..");
}
/* A title id as the consoles write them: four letters and five digits (CUSA, BGEN, XCLD...). */
static int p4_tid_ok(const char *t) {
    if (!t || strlen(t) != 9) return 0;
    for (int i = 0; i < 4; i++) if (!((t[i] >= 'A' && t[i] <= 'Z') || (t[i] >= 'a' && t[i] <= 'z'))) return 0;
    for (int i = 4; i < 9; i++) if (t[i] < '0' || t[i] > '9') return 0;
    return 1;
}
/* A bare .elf file name, nothing that could be a path. */
static int p4_bare_elf(const char *n) {
    return n && n[0] && n[0] != '.' && !strchr(n, '/') && !strchr(n, 0x5C) && !strstr(n, "..") &&
           path_ext_is(n, ".elf");
}

/* ---- the A2 signature: what /api/payloads reports, from stats alone ------------------------- */

/* One set's count, newest mtime, total size and an order-independent sum of each file's inode,
   mtime to the nanosecond and size - so a file replaced by one of the same length in the same
   second still moves it (consecutive builds of one payload share their length). */
typedef struct { long long cnt, mx, sz; unsigned long long mix, settling; } p4_set_t;
enum { P4S_ELF = 0, P4S_NOTE = 1, P4S_FILES = 2, P4S_PKG = 3, P4S_PB = 4 };
static void p4_sig_dir(p4_set_t *s, const char *dir, int kind, long long now) {
    DIR *d = opendir(dir);
    if (!d) return;
    struct dirent *e;
    while ((e = readdir(d))) {
        const char *n = e->d_name;
        size_t nl = strlen(n);
        if (kind == P4S_ELF) { if (!gh_listed(n)) continue; }
        else if (kind == P4S_PB) { if (!p4_pb_listed(n)) continue; }   /* PB_DIR: a .bin too (E5) */
        else if (kind == P4S_NOTE) { if (n[0] != '.' || nl < 6 || strcmp(n + nl - 4, ".ver")) continue; }
        else if (kind == P4S_FILES) { if (n[0] == '.' || p4_is_our_part(n)) continue; }
        else { if (n[0] == '.' || !path_ext_is(n, ".pkg")) continue; }
        char full[800];
        struct stat st;
        if ((size_t)snprintf(full, sizeof(full), "%s/%s", dir, n) >= sizeof(full)) continue;
        if (stat(full, &st) != 0 || !S_ISREG(st.st_mode)) continue;
        /* A PACKAGE STILL BEING WRITTEN COUNTS BY ITS NAME ONLY (A2): it moves the signature when it
           appears and once when it settles, not on every poll while it grows. */
        if (kind == P4S_PKG && (long long)st.st_mtime > now - 15) {
            s->settling += p4_fnv_s(P4_FNV_INIT, n);
            continue;
        }
        s->cnt++;
        s->sz += (long long)st.st_size;
        if ((long long)st.st_mtime > s->mx) s->mx = (long long)st.st_mtime;
        unsigned long long h = p4_fnv_ll(P4_FNV_INIT, (long long)st.st_ino);
        h = p4_fnv_ll(h, (long long)st.st_mtime);
        h = p4_fnv_ll(h, P4_ST_MNS(st));
        h = p4_fnv_ll(h, (long long)st.st_size);
        s->mix += h;
    }
    closedir(d);
}
static unsigned long long p4_sig_add(unsigned long long h, const p4_set_t *s) {
    h = p4_fnv_ll(h, s->cnt);
    h = p4_fnv_ll(h, s->mx);
    h = p4_fnv_ll(h, s->sz);
    h = p4_fnv_ll(h, (long long)s->mix);
    return p4_fnv_ll(h, (long long)s->settling);
}

/* payloads_sig (A2): FNV-1a over the writer generation and, for each set /api/payloads reports -
   the .elf in PB_DIR and in GoldHEN's folder, the notes in PB_DIR and TAKEN_DIR, the ran records,
   the journal and the .pkg in each HB_ROOTS directory - its count, newest mtime and total size.
   Stats only, no hashing, memoised 3 s (health is polled by every window) and recomputed at once
   after any writer bumped g_pl_gen. */
static pthread_mutex_t g_psig_lock = PTHREAD_MUTEX_INITIALIZER;
static char      g_psig[20];
static long long g_psig_ms, g_psig_gen = -1;
static void p4_payloads_sig(char out[20]) {
    long long gen = g_pl_gen, t = now_ms();
    pthread_mutex_lock(&g_psig_lock);
    int fresh = g_psig[0] && gen == g_psig_gen && t - g_psig_ms < 3000;
    if (fresh) memcpy(out, g_psig, 20);
    pthread_mutex_unlock(&g_psig_lock);
    if (fresh) return;
    long long now = (long long)time(NULL);
    unsigned long long h = p4_fnv_ll(P4_FNV_INIT, gen);
    struct { const char *dir; int kind; } S[] = {
        { PB_DIR, P4S_PB }, { GH_PAYLOAD_DIR, P4S_ELF }, { PB_DIR, P4S_NOTE },
        { TAKEN_DIR, P4S_NOTE }, { RAN_DIR, P4S_FILES },
    };
    for (size_t i = 0; i < sizeof(S) / sizeof(S[0]); i++) {
        p4_set_t s;
        memset(&s, 0, sizeof(s));
        p4_sig_dir(&s, S[i].dir, S[i].kind, now);
        h = p4_sig_add(h, &s);
    }
    {
        struct stat js;
        int have = stat(JOURNAL_PATH, &js) == 0;
        h = p4_fnv_ll(h, have ? (long long)js.st_size : -1);
        h = p4_fnv_ll(h, have ? (long long)js.st_mtime : -1);
        h = p4_fnv_ll(h, have ? P4_ST_MNS(js) : -1);
    }
    for (int r = 0; HB_ROOTS[r]; r++) {
        p4_set_t s;
        memset(&s, 0, sizeof(s));
        p4_sig_dir(&s, HB_ROOTS[r], P4S_PKG, now);
        h = p4_sig_add(h, &s);
    }
    char hx[20];
    snprintf(hx, sizeof(hx), "%016llx", h);
    pthread_mutex_lock(&g_psig_lock);
    memcpy(g_psig, hx, 20);
    g_psig_ms = t;
    g_psig_gen = gen;
    pthread_mutex_unlock(&g_psig_lock);
    memcpy(out, hx, 20);
}

/* ---- the lists that change only with a file (A1 memoisation) ------------------------------- */

/* One have[] entry: a PB_DIR file, named by its bytes (A3) beside its note's own words. */
static void p4_have_entry(p4l_t *l, const char *fn, const struct stat *st) {
    char sha[65], stem[128], rv[PMS_NOTE_TAG_MAX + 1], v[PMS_NOTE_TAG_MAX + 1], full[700];
    const char *vf = "";
    pms_note note;
    snprintf(full, sizeof(full), "%s/%s", PB_DIR, fn);
    fp_sha(full, sha);
    p4_stem(fn, stem, sizeof(stem));
    pb_version_of(stem, sha, 1, rv, sizeof(rv), &vf);
    dl_taken_note(PB_DIR, fn, &note);
    /* `v` KEEPS ITS 3.99.4 MEANING - the note's first line, cut to a tag - for the readers that
       had nothing else; `rv`/`vf` are the version of these bytes. */
    snprintf(v, sizeof(v), "%s", note.tag);
    ver_trim(v);
    /* `from` (4.0.0, D2): the project these bytes belong to, "" when nothing names it */
    char from[P4_FROM_MAX];
    p4_row_from(stem, full, sha, from, sizeof(from));
    p4b_t e;
    memset(&e, 0, sizeof(e));
    p4b_put(&e, "{");
    p4b_kv(&e, "n", fn);
    p4b_putf(&e, ",\"s\":%lld,", (long long)st->st_size);
    p4b_kv(&e, "v", v);
    p4b_putf(&e, ",\"m\":%lld,", (long long)st->st_mtime);
    p4b_kv(&e, "sha", sha);
    p4b_put(&e, ",");
    p4b_kv(&e, "ns", note.sha);
    p4b_put(&e, ",");
    p4b_kv(&e, "by", note.by);
    p4b_put(&e, ",");
    p4b_kv(&e, "rv", rv);
    p4b_put(&e, ",");
    p4b_kv(&e, "vf", vf);
    p4b_put(&e, ",");
    p4b_kv(&e, "from", from);
    p4b_put(&e, "}");
    p4l_add(l, &e);
}

typedef struct {
    int  valid;
    char sig[20];
    char *have, *gh, *kept, *taken, *ran;
    int  t_have, t_gh, t_kept, t_taken, t_ran;
} p4_vmemo_t;
static p4_vmemo_t      g_vm;
static pthread_mutex_t g_vm_lock = PTHREAD_MUTEX_INITIALIZER;

static char *p4_dup(const char *s) {
    size_t n = strlen(s ? s : "");
    char *d = (char *)malloc(n + 1);
    if (d) memcpy(d, s ? s : "", n + 1);
    return d;
}

/* Rebuild have/gh/kept/taken/ran. Caller holds g_vm_lock (only to keep two builds from racing;
   it is no job lock and no cache lock, so file I/O under it is allowed). */
static void p4_vmemo_build_locked(const char *sig) {
    p4l_t have, gh, kept, taken, ran;
    p4l_init(&have, "have", 128, 128 * 1024);
    p4l_init(&gh, "gh", 64, 64 * 1024);
    p4l_init(&kept, "kept", 512, 512 * 1024);
    p4l_init(&taken, "taken", 512, 256 * 1024);
    p4l_init(&ran, "ran", 128, 128 * 1024);

    /* have[]: what /api/payloads/load would start - the bundled names first - then every other
       payload in PB_DIR, a download of this console's own included (3.99.4's two lists), and since
       4.0.0 a .bin among them (CONTRACT E5, p4_pb_listed). */
    for (int i = 0; i < PS4_PAYLOAD_BUNDLE_COUNT; i++) {
        char full[700];
        struct stat st;
        snprintf(full, sizeof(full), "%s/%s", PB_DIR, PS4_PAYLOAD_BUNDLE[i].filename);
        if (stat(full, &st) != 0 || !S_ISREG(st.st_mode)) continue;
        p4_have_entry(&have, PS4_PAYLOAD_BUNDLE[i].filename, &st);
    }
    {
        DIR *pd = opendir(PB_DIR);
        struct dirent *pe;
        while (pd && !have.truncated && (pe = readdir(pd))) {
            if (!p4_pb_listed(pe->d_name) || pms_name_is_bundled(pe->d_name)) continue;
            char full[700];
            struct stat st;
            if ((size_t)snprintf(full, sizeof(full), "%s/%s", PB_DIR, pe->d_name) >= sizeof(full)) continue;
            if (stat(full, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0) continue;
            p4_have_entry(&have, pe->d_name, &st);
        }
        if (pd) closedir(pd);
    }

    /* gh[] (PS4): one entry per .elf in GoldHEN's folder, the primary per A1.1 - decided over the
       WHOLE folder by the rule gh_primary_name applies (gh_counts_for, gh_preferred), so every entry
       agrees with every writer. The primaries are listed first, so a folder with more copies than
       the list holds still names the one copy of each payload every reader takes, and the list
       stops at its last whole entry (p4l_add says so in `truncated`, once). The 64-file cap this
       replaces set `truncated` before a single entry went in, and answered gh:[] for the folder. */
    {
        typedef struct { char *n, *stem; long long s, m; int pref, cand, primary; } ghx_t;
        ghx_t *g = NULL;
        int ng = 0, cap = 0, over = 0, gone = 0;
        DIR *d = opendir(GH_PAYLOAD_DIR);
        struct dirent *de;
        while (d && (de = readdir(d))) {
            if (!gh_listed(de->d_name) || strlen(de->d_name) >= 256) continue;
            char full[700], stem[128];
            struct stat st;
            snprintf(full, sizeof(full), "%s/%s", GH_PAYLOAD_DIR, de->d_name);
            if (stat(full, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0) continue;
            if (ng >= GH_SCAN_MAX) { over = 1; break; }
            if (ng >= cap) {
                int nc = cap ? cap * 2 : 64;
                ghx_t *nb = (ghx_t *)realloc(g, sizeof(ghx_t) * (size_t)nc);
                if (!nb) { gone = 1; break; }
                g = nb;
                cap = nc;
            }
            p4_stem(de->d_name, stem, sizeof(stem));
            g[ng].n = p4_dup(de->d_name);
            g[ng].stem = p4_dup(stem);
            if (!g[ng].n || !g[ng].stem) { free(g[ng].n); free(g[ng].stem); gone = 1; break; }
            g[ng].s = (long long)st.st_size;
            g[ng].m = (long long)st.st_mtime;
            g[ng].pref = gh_preferred(de->d_name);
            g[ng].cand = gh_counts_for(stem, de->d_name);
            g[ng].primary = 0;
            ng++;
        }
        if (d) closedir(d);
        if (over) ilog("[payloads] GoldHEN's folder holds more than %d payload files - the rest were not read",
                       GH_SCAN_MAX);
        /* each stem's primary: its preferred name, else the newest, a tie to the first by name */
        for (int i = 0; i < ng; i++) {
            if (!g[i].cand) continue;
            int best = -1, pref = -1;
            for (int k = 0; k < ng; k++) {
                if (!g[k].cand || strcmp(g[k].stem, g[i].stem)) continue;
                if (g[k].pref && (pref < 0 || strcmp(g[k].n, g[pref].n) < 0)) pref = k;
                if (best < 0 || g[k].m > g[best].m || (g[k].m == g[best].m && strcmp(g[k].n, g[best].n) < 0))
                    best = k;
            }
            g[i].primary = (pref >= 0 ? pref : best) == i;
        }
        for (int pass = 0; pass < 2 && !gone && !gh.truncated && !gh.body.bad; pass++) {
            for (int i = 0; i < ng; i++) {
                if (g[i].primary != (pass == 0)) continue;
                char full[700], sha[65], rv[PMS_NOTE_TAG_MAX + 1], from[P4_FROM_MAX];
                const char *vf = "";
                snprintf(full, sizeof(full), "%s/%s", GH_PAYLOAD_DIR, g[i].n);
                fp_sha(full, sha);
                pb_version_of(g[i].stem, sha, 0, rv, sizeof(rv), &vf);
                p4_row_from(g[i].stem, full, sha, from, sizeof(from));
                p4b_t e;
                memset(&e, 0, sizeof(e));
                p4b_put(&e, "{");
                p4b_kv(&e, "n", g[i].stem);
                p4b_put(&e, ",");
                p4b_kv(&e, "f", g[i].n);
                p4b_putf(&e, ",\"primary\":%s,\"s\":%lld,\"m\":%lld,", g[i].primary ? "true" : "false",
                         g[i].s, g[i].m);
                p4b_kv(&e, "sha", sha);
                p4b_put(&e, ",");
                p4b_kv(&e, "rv", rv);
                p4b_put(&e, ",");
                p4b_kv(&e, "vf", vf);
                p4b_put(&e, ",");
                p4b_kv(&e, "from", from);
                p4b_put(&e, "}");
                if (!p4l_add(&gh, &e)) break;
            }
        }
        if (gone) gh.body.bad = 1;               /* a list the heap could not hold is lost, not short */
        for (int i = 0; i < ng; i++) { free(g[i].n); free(g[i].stem); }
        free(g);
    }

    /* kept[]: every package this console can install by itself (hb_list_json) */
    hb_list_json(&kept);

    /* taken[]: TAKEN_DIR/.<tid>.ver, dot and all - the notes live in our own folder */
    {
        DIR *vd = opendir(TAKEN_DIR);
        struct dirent *ve;
        while (vd && (ve = readdir(vd))) {
            size_t nl = strlen(ve->d_name);
            if (ve->d_name[0] != '.' || nl < 6 || nl > 21) continue;
            if (strcmp(ve->d_name + nl - 4, ".ver")) continue;
            char tid[20], v[PMS_NOTE_TAG_MAX + 1], np[400];
            snprintf(tid, sizeof(tid), "%.*s", (int)(nl - 5), ve->d_name + 1);
            pms_note note;
            struct stat st;
            if (!dl_taken_note(TAKEN_DIR, tid, &note)) continue;
            if (!note.tag[0] && !note.sha[0] && !note.eboot[0]) continue;
            snprintf(v, sizeof(v), "%s", note.tag);
            ver_trim(v);
            snprintf(np, sizeof(np), "%s/%s", TAKEN_DIR, ve->d_name);
            long long m = stat(np, &st) == 0 ? (long long)st.st_mtime : 0;
            p4b_t e;
            memset(&e, 0, sizeof(e));
            p4b_put(&e, "{");
            p4b_kv(&e, "t", tid);
            p4b_put(&e, ",");
            p4b_kv(&e, "v", v);
            p4b_put(&e, ",");
            p4b_kv(&e, "ns", note.sha);
            p4b_put(&e, ",");
            p4b_kv(&e, "by", note.by);
            p4b_put(&e, ",");
            p4b_kv(&e, "eboot", note.eboot);
            p4b_putf(&e, ",\"m\":%lld}", m);
            if (!p4l_add(&taken, &e)) break;
        }
        if (vd) closedir(vd);
    }

    /* ran[]: what this app last started for each stem (A5), named by its bytes (A3) */
    {
        DIR *d = opendir(RAN_DIR);
        struct dirent *de;
        long long cb = tls_boot_mark(), cu = pms_uptime_s();
        while (d && (de = readdir(d))) {
            if (de->d_name[0] == '.' || p4_is_our_part(de->d_name)) continue;
            pms_ran r;
            if (!ran_read(de->d_name, &r)) continue;
            char rv[PMS_NOTE_TAG_MAX + 1], from[P4_FROM_MAX];
            const char *vf = "";
            pb_version_of(de->d_name, r.sha, 0, rv, sizeof(rv), &vf);
            /* the file it was started from may hold other bytes now: p4_project_of reads it only
               when they are still the record's */
            p4_row_from(de->d_name, r.path, r.sha, from, sizeof(from));
            p4b_t e;
            memset(&e, 0, sizeof(e));
            p4b_put(&e, "{");
            p4b_kv(&e, "n", de->d_name);
            p4b_put(&e, ",");
            p4b_kv(&e, "sha", r.sha);
            p4b_put(&e, ",");
            p4b_kv(&e, "rv", rv);
            p4b_put(&e, ",");
            p4b_kv(&e, "path", r.path);
            p4b_putf(&e, ",\"at\":%lld,\"boot\":%lld,\"up\":%lld,\"now\":%s,", r.at, r.boot, r.up,
                     pms_ran_now(&r, cb, cu) ? "true" : "false");
            p4b_kv(&e, "by", r.by);
            p4b_put(&e, ",");
            p4b_kv(&e, "from", from);
            p4b_put(&e, "}");
            if (!p4l_add(&ran, &e)) break;
        }
        if (d) closedir(d);
    }

    /* A LIST THE HEAP COULD NOT HOLD IS NOT AN EMPTY LIST: the memo is then invalid and the route
       answers 503, which every reader keeps its last good answer over. */
    int lost = have.body.bad || gh.body.bad || kept.body.bad || taken.body.bad || ran.body.bad;
    free(g_vm.have); free(g_vm.gh); free(g_vm.kept); free(g_vm.taken); free(g_vm.ran);
    g_vm.have = p4_dup(p4b_text(&have.body));
    g_vm.gh = p4_dup(p4b_text(&gh.body));
    g_vm.kept = p4_dup(p4b_text(&kept.body));
    g_vm.taken = p4_dup(p4b_text(&taken.body));
    g_vm.ran = p4_dup(p4b_text(&ran.body));
    g_vm.t_have = have.truncated;
    g_vm.t_gh = gh.truncated;
    g_vm.t_kept = kept.truncated;
    g_vm.t_taken = taken.truncated;
    g_vm.t_ran = ran.truncated;
    p4b_free(&have.body); p4b_free(&gh.body); p4b_free(&kept.body);
    p4b_free(&taken.body); p4b_free(&ran.body);
    snprintf(g_vm.sig, sizeof(g_vm.sig), "%s", sig);
    g_vm.valid = !lost && g_vm.have && g_vm.gh && g_vm.kept && g_vm.taken && g_vm.ran;
}

/* ---- the download job, as every reader shows it (A1 `job`, D2, C4) ------------------------- */

static int p4_job_pct(const p4_dlj_t *j) {
    int p = (j->total > 0) ? (int)((j->done * 100) / j->total) : (!strcmp(j->state, "done") ? 100 : 0);
    return p > 100 ? 100 : (p < 0 ? 0 : p);
}
static int p4_job_running(const p4_dlj_t *j) {
    return j->active || !strcmp(j->state, "downloading") || !strcmp(j->state, "installing");
}
static const char *p4_job_outcome(const p4_dlj_t *j) {
    if (p4_job_running(j)) return "";
    if (j->outcome[0]) return j->outcome;
    if (!strcmp(j->state, "error")) return "failed";
    if (!strcmp(j->state, "done")) return "downloaded";
    return "";
}
/* Running, or ended less than 15 minutes ago (A1, D2). */
static int p4_job_live(const p4_dlj_t *j) {
    if (p4_job_running(j)) return 1;
    return j->ended && (long long)time(NULL) - j->ended < 15 * 60;
}
/* ONE WORD FOR A JOB'S STATE IN A1's `job` (CONTRACT 0.7.1). A download stopped by a cancel ends
   "idle" here, and A1 sent that word where the PS5 sends "canceled" for the same fact: two consoles,
   two words, and every reader had to know both. downloading, installing, done and error are said as
   they are; anything else is a cancel. The queue row (D2) already said "canceled" and keeps its own
   mapping; /api/download/status keeps the raw word, which the page's job watch reads. */
static const char *p4_job_word(const p4_dlj_t *j) {
    if (!strcmp(j->state, "downloading") || !strcmp(j->state, "installing") ||
        !strcmp(j->state, "done") || !strcmp(j->state, "error"))
        return j->state;
    return "canceled";
}
/* A DISMISSED ROW GOES ONCE ITS JOB HAS STOPPED, in A1 and D2 alike (CONTRACT 0.7). The dock posts
   its dismiss 1.4 s after its cancel, and the stage and the note never look at a cancel, so hiding the
   row at once left a download running that no window showed while `busy` refused the next one. The
   dismiss is kept and takes effect when the job ends. Caller holds g_dlj_lock. */
static int p4_job_hidden_locked(const p4_dlj_t *j) {
    return j->id > 0 && j->id == g_dlj_dismissed && !p4_job_running(j);
}
static void p4_steps_json(p4b_t *o, const p4_dlj_t *j) {
    p4b_put(o, "[");
    for (int i = 0; i < j->nsteps; i++) {
        p4b_putf(o, "%s{", i ? "," : "");
        p4b_kv(o, "k", j->steps[i].k);
        if (j->steps[i].console[0]) { p4b_put(o, ","); p4b_kv(o, "console", j->steps[i].console); }
        p4b_put(o, ",");
        p4b_kv(o, "state", j->steps[i].state);
        if (j->steps[i].msg[0]) { p4b_put(o, ","); p4b_kv(o, "msg", j->steps[i].msg); }
        p4b_put(o, "}");
    }
    p4b_put(o, "]");
}
/* THE PHB JOB A READER SHOWS: the current one when it carries an item, else the last one that did
   before a plain fetch replaced it. A heap copy, taken under g_dlj_lock and released at once
   (G5.6); 1 when there is one. */
static int p4_phb_job(p4_dlj_t *out) {
    int got = 0;
    pthread_mutex_lock(&g_dlj_lock);
    if (g_dlj.item[0] && g_dlj.id > 0) { *out = g_dlj; got = 1; }
    else if (g_dlj_prev.item[0] && g_dlj_prev.id > 0) { *out = g_dlj_prev; got = 1; }
    /* A ROW DISMISSED ON THE CONSOLE IS GONE FROM EVERY WINDOW. The console's own queue left a
       dismissed job out while A1 kept reporting it, so every PC went on mirroring it (D1.1) - on its
       own page and on this console's once it adopted that PC - for up to 15 minutes. */
    if (got && p4_job_hidden_locked(out)) got = 0;
    pthread_mutex_unlock(&g_dlj_lock);
    return got;
}

/* /api/download/status (C4): the job, with its steps, how it ended and what it staged. The 3.99.4
   keys first and unchanged; `path` is where its result is (the file, the app folder an archive was
   placed in, or the package an archive carried, which the page then installs). A heap buffer. */
static void p4_dlstatus_route(int fd) {
    p4_dlj_t *j = (p4_dlj_t *)malloc(sizeof(p4_dlj_t));
    if (!j) { send_json(fd, "{\"ok\":false,\"error\":\"The console is short of memory right now - try again in a moment.\"}"); return; }
    pthread_mutex_lock(&g_dlj_lock);
    *j = g_dlj;
    pthread_mutex_unlock(&g_dlj_lock);
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_putf(&o, "{\"ok\":true,\"job_id\":%d,\"state\":\"%s\",\"pct\":%d,\"done\":%lld,\"total\":%lld,",
             j->id, j->state[0] ? j->state : "idle", p4_job_pct(j), j->done, j->total);
    p4b_kv(&o, "name", j->name);
    p4b_put(&o, ",");
    p4b_kv(&o, "msg", j->msg);
    p4b_put(&o, ",");
    p4b_kv(&o, "path", j->path);
    if (j->item[0]) {
        p4b_put(&o, ",");
        p4b_kv(&o, "item", j->item);
        p4b_put(&o, ",");
        p4b_kv(&o, "platform", j->platform[0] ? j->platform : "PS4");
    }
    p4b_put(&o, ",\"steps\":");
    p4_steps_json(&o, j);
    p4b_put(&o, ",");
    p4b_kv(&o, "outcome", p4_job_outcome(j));
    p4b_put(&o, ",");
    p4b_kv(&o, "restart", j->restart);
    p4b_put(&o, ",\"rid\":0,");
    p4b_kv(&o, "staged", j->staged);
    p4b_put(&o, ",");
    p4b_kv(&o, "sha", j->sha);
    p4b_put(&o, ",");
    p4b_kv(&o, "next", j->next);
    p4b_put(&o, ",");
    p4b_kv(&o, "staged_how", j->staged_how);
    p4b_put(&o, ",");
    p4b_kv(&o, "why", j->why);
    p4b_put(&o, "}");
    free(j);
    send_json(fd, o.b && !o.bad ? o.b : "{\"ok\":false}");
    p4b_free(&o);
}

/* GET /api/queue (D2): the install slot's row (console-local, unchanged - it belongs to the game
   lanes), then a Payloads & Homebrews download job as a row of its own: console-dl-<n>, no
   title_id (so no page ever takes it for a game's), shown while it runs and for 15 minutes after,
   until the next job starts or it is dismissed and has stopped (p4_job_hidden_locked). Each row from
   a snapshot under its own lock, released before the next is taken - g_job_lock and g_dlj_lock are
   never nested (G5.6). */
static void p4_queue_route(int fd) {
    job_refresh();
    p4b_t lrow;
    memset(&lrow, 0, sizeof(lrow));
    pthread_mutex_lock(&g_job_lock);
    int show = g_job.held || g_job.active;
    if (show) {
        const char *st = g_job.held ? "held"
                       : !strcmp(g_job.state, "installed") ? "playable"
                       : !strcmp(g_job.state, "error") ? "error"
                       : g_job.active ? "transferring" : "queued";
        int pct = g_job.held ? 0
                : !strcmp(g_job.state, "installed") ? 100
                : !strcmp(g_job.state, "error") ? 0
                : (g_job.total > 0 ? (int)((g_job.done * 100) / g_job.total) : -1);
        if (pct > 100) pct = 100;
        p4b_put(&lrow, "{\"id\":\"console-local\",");
        p4b_kv(&lrow, "name", g_job.name[0] ? g_job.name : g_job.tid);
        p4b_putf(&lrow, ",\"state\":\"%s\",\"pct\":%d,", st, pct);
        p4b_kv(&lrow, "msg", g_job.msg);
        p4b_put(&lrow, ",\"lane\":\"console-local\",\"kind\":\"base\",");
        p4b_kv(&lrow, "title_id", g_job.tid);
        p4b_putf(&lrow, ",\"done\":%lld,\"total\":%lld}", g_job.done, g_job.total);
    }
    pthread_mutex_unlock(&g_job_lock);

    p4_dlj_t *j = (p4_dlj_t *)malloc(sizeof(p4_dlj_t));
    int has_job = 0;
    if (j) {
        pthread_mutex_lock(&g_dlj_lock);
        has_job = g_dlj.item[0] && g_dlj.id > 0 && !p4_job_hidden_locked(&g_dlj);
        if (has_job) *j = g_dlj;
        pthread_mutex_unlock(&g_dlj_lock);
        if (has_job && !p4_job_live(j)) has_job = 0;
    }
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_put(&o, "{\"tasks\":[");
    if (lrow.n) p4b_putn(&o, lrow.b, lrow.n);
    if (has_job) {
        const char *st = !strcmp(j->state, "downloading") ? "transferring"
                       : !strcmp(j->state, "installing")  ? "promoting"
                       : !strcmp(j->state, "done")        ? "playable"
                       : !strcmp(j->state, "error")       ? "error"
                       : "canceled";
        if (lrow.n) p4b_put(&o, ",");
        p4b_putf(&o, "{\"id\":\"console-dl-%d\",\"lane\":\"console-fetch\",", j->id);
        p4b_kv(&o, "name", j->title[0] ? j->title : j->item);
        p4b_putf(&o, ",\"state\":\"%s\",\"pct\":%d,", st, p4_job_pct(j));
        p4b_kv(&o, "msg", j->msg);
        p4b_putf(&o, ",\"done\":%lld,\"total\":%lld,", j->done, j->total);
        p4b_kv(&o, "item", j->item);
        p4b_put(&o, ",");
        p4b_kv(&o, "platform", j->platform[0] ? j->platform : "PS4");
        p4b_put(&o, ",\"phb\":{");
        p4b_kv(&o, "item", j->item);
        p4b_put(&o, ",");
        p4b_kv(&o, "platform", j->platform[0] ? j->platform : "PS4");
        p4b_put(&o, ",");
        p4b_kv(&o, "tag", j->tag);
        p4b_put(&o, ",\"steps\":");
        p4_steps_json(&o, j);
        p4b_put(&o, ",");
        p4b_kv(&o, "outcome", p4_job_outcome(j));
        p4b_put(&o, ",");
        p4b_kv(&o, "staged_how", j->staged_how);
        p4b_put(&o, ",");
        p4b_kv(&o, "next", j->next);
        p4b_put(&o, "}}");
    }
    p4b_put(&o, "]}");
    free(j);
    send_json(fd, o.b && !o.bad && !lrow.bad ? o.b : "{\"tasks\":[]}");
    p4b_free(&o);
    p4b_free(&lrow);
}

/* "CLEAR FINISHED" CLEARS A FINISHED DOWNLOAD'S ROW TOO, as on the PS5. The page drops every ended
   row and asks the console to clear, and this console cleared only its install slot, so the
   download row came back on the next poll and stayed for 15 minutes. A running one stays. 1 when
   there was one to hide. */
static int p4_dismiss_ended_job(void) {
    int did = 0;
    pthread_mutex_lock(&g_dlj_lock);
    if (g_dlj.item[0] && g_dlj.id > 0 && !p4_job_running(&g_dlj)) {
        g_dlj_dismissed = g_dlj.id;
        did = 1;
    }
    pthread_mutex_unlock(&g_dlj_lock);
    if (did) pl_gen_bump();
    return did;
}

/* ---- the reply ------------------------------------------------------------------------------ */

/* The usig a caller last saw with nothing being hashed, per query (A1, E2): frozen while files are
   still being named, "" until the worker has been idle once, so the boot-time hashing never sets
   off one update check per file. Keyed by the query (?ports= and ?tids=), because two callers that
   ask different questions get different answers. */
static struct { unsigned long long q; char usig[20]; } g_usig_memo[6];
static pthread_mutex_t g_usig_lock = PTHREAD_MUTEX_INITIALIZER;
static void p4_usig_for(unsigned long long qkey, unsigned long long h, int pending, int idle_once,
                        char *out, size_t osz) {
    pthread_mutex_lock(&g_usig_lock);
    int slot = -1;
    for (int i = 0; i < 6; i++) if (g_usig_memo[i].q == qkey && g_usig_memo[i].usig[0]) slot = i;
    if (!pending && idle_once) {
        if (slot < 0) {
            slot = 0;
            for (int i = 0; i < 6; i++) if (!g_usig_memo[i].usig[0]) { slot = i; break; }
            if (g_usig_memo[slot].usig[0]) slot = (int)(qkey % 6u);
        }
        g_usig_memo[slot].q = qkey;
        snprintf(g_usig_memo[slot].usig, sizeof(g_usig_memo[slot].usig), "%016llx", h);
    }
    snprintf(out, osz, "%s", slot >= 0 ? g_usig_memo[slot].usig : "");
    pthread_mutex_unlock(&g_usig_lock);
}

/* The console's own title list, de-duplicated: a title under two app roots is one title (A1;
   measured on the PS5, three titles twice). `ids` is app_ids_json's "A","B" text, rewritten in
   place. */
static void p4_apps_dedupe(char *ids) {
    char *w = ids, *r = ids;
    char (*seen)[16] = (char (*)[16])malloc(512 * 16);   /* the heap's: G5.2 */
    int ns = 0;
    if (!seen) return;                                   /* duplicates are harmless, a crash is not */
    while (*r) {
        if (*r != '"') { r++; continue; }
        char *e = strchr(r + 1, '"');
        if (!e) break;
        size_t n = (size_t)(e - r - 1);
        int dup = 0;
        for (int i = 0; i < ns && n < 16; i++) if (strlen(seen[i]) == n && !memcmp(seen[i], r + 1, n)) dup = 1;
        if (!dup) {
            if (w != ids) *w++ = ',';
            memmove(w, r, n + 2);
            w += n + 2;
            if (n < 16 && ns < 512) { memcpy(seen[ns], r + 1, n); seen[ns][n] = 0; ns++; }
        }
        r = e + 1;
    }
    *w = 0;
    free(seen);
}

/* GET /api/payloads (A1): everything 3.99.4 readers had, plus the api:2 facts. */
static void p4_payloads_route(int fd, const char *rawpath) {
    /* THE PORTS THE PAGE NAMED, after this console's rules: whole 1-65535, never 9090 (a connect
       there stops GoldHEN's loader listening), never GoldHEN's own (2121/1337 say nothing about our
       payloads), de-duplicated, at most 16. live_ports are those that answered, live_ports_asked
       every one that was tried. A list that filled its buffer may end in half a number ("877" of
       "8770" is another port), so its last piece is not trusted. */
    int pv[P4_PORTS_MAX], np = 0;
    {
        char *plist = (char *)malloc(1100);
        if (plist && qparam(rawpath, "ports", plist, 1100)) {
            if (strlen(plist) >= 1100 - 1) {
                char *lc = strrchr(plist, ',');
                if (lc) *lc = 0; else plist[0] = 0;
            }
            int raw[P4_PORTS_MAX];
            int rn = p4_ports_parse(plist, raw, P4_PORTS_MAX);
            for (int i = 0; i < rn; i++) if (!p4_goldhen_port(raw[i])) pv[np++] = raw[i];
        }
        free(plist);
    }
    char tids[16][12];
    int ntids = 0;
    {
        char tq[400] = {0};
        if (qparam_fit(rawpath, "tids", tq, sizeof(tq)) == 1) {
            char *p = tq;
            while (*p && ntids < 16) {
                char *c = strchr(p, ',');
                if (c) *c = 0;
                char w[16];
                snprintf(w, sizeof(w), "%.15s", p);
                for (char *q = w; *q; q++) if (*q >= 'a' && *q <= 'z') *q = (char)(*q - 'a' + 'A');
                int dup = 0;
                for (int i = 0; i < ntids; i++) if (!strcmp(tids[i], w)) dup = 1;
                if (p4_tid_ok(w) && !dup) snprintf(tids[ntids++], sizeof(tids[0]), "%s", w);
                if (!c) break;
                p = c + 1;
            }
        }
    }
    char want_sig[40] = {0};
    qparam(rawpath, "sig", want_sig, sizeof(want_sig));

    p4b_t lports, lpasked;
    memset(&lports, 0, sizeof(lports));
    memset(&lpasked, 0, sizeof(lpasked));
    for (int i = 0; i < np; i++) {
        p4b_putf(&lpasked, "%s%d", i ? "," : "", pv[i]);
        if (p4_port_open(pv[i])) p4b_putf(&lports, "%s%d", lports.n ? "," : "", pv[i]);
    }

    /* live[] by the A1 rule (p4_bundle_live), and live_asked: every stem checked in this call -
       on this console, the bundle's */
    p4l_t live, asked;
    p4l_init(&live, "live", 64, 8 * 1024);
    p4l_init(&asked, "live_asked", 64, 8 * 1024);
    for (int i = 0; i < PS4_PAYLOAD_BUNDLE_COUNT; i++) {
        const p4pb_entry_t *e = &PS4_PAYLOAD_BUNDLE[i];
        char st[128];
        p4_stem(e->filename, st, sizeof(st));
        p4b_t a;
        memset(&a, 0, sizeof(a));
        p4b_str(&a, st);
        p4l_add(&asked, &a);
        if (!p4_bundle_live(e)) continue;
        p4b_t l1;
        memset(&l1, 0, sizeof(l1));
        p4b_str(&l1, e->filename);
        p4l_add(&live, &l1);
    }

    /* the lists that change only with a file, from the memo while the A2 signature stands */
    char psig[20];
    p4_payloads_sig(psig);
    pthread_mutex_lock(&g_vm_lock);
    if (!g_vm.valid || strcmp(g_vm.sig, psig)) p4_vmemo_build_locked(psig);
    int memo_ok = g_vm.valid;
    char *m_have = p4_dup(g_vm.have), *m_gh = p4_dup(g_vm.gh), *m_kept = p4_dup(g_vm.kept);
    char *m_taken = p4_dup(g_vm.taken), *m_ran = p4_dup(g_vm.ran);
    int t_have = g_vm.t_have, t_gh = g_vm.t_gh, t_kept = g_vm.t_kept, t_taken = g_vm.t_taken;
    int t_ran = g_vm.t_ran;
    pthread_mutex_unlock(&g_vm_lock);

    /* apps: app.pkg with bytes, de-duplicated; apps_st: the stat that proved each ?tids= title
       that is in apps (k "pkg": the size and mtime of its app.pkg) - stat only, no hashing, and
       nothing without ?tids= (H28) */
    p4l_t apps, apps_st;
    p4l_init(&apps, "apps", 1024, 64 * 1024);
    p4l_init(&apps_st, "apps_st", 16, 4 * 1024);
    {
        size_t acap = 64 * 1024;
        char *ids = (char *)malloc(acap);
        int alen = ids ? app_ids_json(ids, acap) : 0;
        if (!ids) apps.body.bad = 1;
        if (ids && alen > 0) {
            if ((size_t)alen >= acap - 64) {
                apps.truncated = 1;
                ilog("[payloads] reply list apps truncated at %d bytes", alen);
            }
            p4_apps_dedupe(ids);
            p4b_put(&apps.body, ids);
            apps.count = 1;
        }
        for (int t = 0; ids && t < ntids; t++) {
            char q[20];
            snprintf(q, sizeof(q), "\"%s\"", tids[t]);
            long long s = 0, m = 0;
            if (!strstr(ids, q) || !app_pkg_facts(tids[t], &s, &m)) continue;
            p4b_t e;
            memset(&e, 0, sizeof(e));
            p4b_put(&e, "{");
            p4b_kv(&e, "t", tids[t]);
            p4b_putf(&e, ",\"k\":\"pkg\",\"s\":%lld,\"m\":%lld}", s, m);
            p4l_add(&apps_st, &e);
        }
        free(ids);
    }

    /* read on every call: game, busy, job */
    char game[16];
    running_title_id(game, sizeof(game));
    pthread_mutex_lock(&g_job_lock);
    int inst = job_running();
    pthread_mutex_unlock(&g_job_lock);
    pthread_mutex_lock(&g_dlj_lock);
    int dl = g_dlj.active;
    pthread_mutex_unlock(&g_dlj_lock);
    int busy = (inst || dl) ? 1 : 0;
    p4_dlj_t *job = (p4_dlj_t *)malloc(sizeof(p4_dlj_t));
    int has_job = job && p4_phb_job(job) && p4_job_live(job);
    int pending = fp_pending();
    int idle_once = fp_idle_once();

    /* the state object, exactly as emitted - the 3.99.4 keys first, in their old order */
    p4b_t st;
    memset(&st, 0, sizeof(st));
    p4b_put(&st, "{\"live\":[");
    p4b_put(&st, p4b_text(&live.body));
    p4b_put(&st, "],\"kept\":[");
    p4b_put(&st, m_kept ? m_kept : "");
    p4b_put(&st, "],\"apps\":[");
    p4b_put(&st, p4b_text(&apps.body));
    p4b_put(&st, "],\"have\":[");
    p4b_put(&st, m_have ? m_have : "");
    p4b_put(&st, "],\"taken\":[");
    p4b_put(&st, m_taken ? m_taken : "");
    p4b_put(&st, "],\"gh\":[");
    p4b_put(&st, m_gh ? m_gh : "");
    p4b_put(&st, "],\"ran\":[");
    p4b_put(&st, m_ran ? m_ran : "");
    p4b_put(&st, "],\"live_asked\":[");
    p4b_put(&st, p4b_text(&asked.body));
    p4b_put(&st, "],\"apps_st\":[");
    p4b_put(&st, p4b_text(&apps_st.body));
    p4b_put(&st, "]}");

    /* the two signatures (A1): sig repaints - the state text, the build, the game, busy, the port
       answers, and the job's id, state, pct/5 and step count, how it ended, what is left and each
       step's k, state and words; usig asks for an update check and leaves the job's progress, its
       steps and its ending out */
    const char *jstate = has_job ? p4_job_word(job) : "";
    unsigned long long hs = p4_fnv(P4_FNV_INIT, p4b_text(&st), st.n);
    unsigned long long hu = hs;
    hs = p4_fnv_s(p4_fnv_s(p4_fnv_ll(p4_fnv_s(hs, game), busy), SHOP_VERSION), p4b_text(&lports));
    hu = p4_fnv_s(p4_fnv_s(p4_fnv_ll(p4_fnv_s(hu, game), busy), SHOP_VERSION), p4b_text(&lports));
    if (has_job) {
        hs = p4_fnv_ll(p4_fnv_ll(p4_fnv_s(p4_fnv_ll(hs, job->id), jstate), p4_job_pct(job) / 5), job->nsteps);
        /* HOW IT ENDED MOVES THE REPAINT SIGNAL TOO. The outcome and `next` are set as the job ends,
           with its word already "done" and its step count unchanged, so a ?sig= reader - every PC
           mirroring it (D1.1) - kept the running copy with no outcome until something else moved.
           The thread's end and each step's own state likewise (a step done in place adds none).
           AND EACH STEP'S WORDS, as the PS5 folds them: a step posted again with the same state and
           new words (a second partner, POST /api/payloads/step) left sig as it was, so every ?sig=
           reader - every PC mirroring the job - kept the old words. Into sig only: a step's words
           are no reason for an update check (usig). */
        hs = p4_fnv_s(p4_fnv_s(p4_fnv_ll(hs, p4_job_running(job)), p4_job_outcome(job)), job->next);
        for (int i = 0; i < job->nsteps; i++)
            hs = p4_fnv_s(p4_fnv_s(p4_fnv_s(hs, job->steps[i].k), job->steps[i].state), job->steps[i].msg);
        hu = p4_fnv_ll(p4_fnv_s(p4_fnv_ll(hu, job->id), jstate), job->nsteps);
    }
    char sig[20], usig[20];
    snprintf(sig, sizeof(sig), "%016llx", hs);
    unsigned long long qkey = p4_fnv_s(P4_FNV_INIT, p4b_text(&lpasked));
    qkey = p4_fnv_s(qkey, "#");
    for (int i = 0; i < ntids; i++) qkey = p4_fnv_s(qkey, tids[i]);
    p4_usig_for(qkey, hu, pending > 0, idle_once, usig, sizeof(usig));

    p4b_t o;
    memset(&o, 0, sizeof(o));
    if (want_sig[0] && !strcmp(want_sig, sig)) {
        /* ?sig=<last>: nothing moved - the short answer instead of the whole document */
        p4b_putf(&o, "{\"ok\":true,\"api\":2,\"sig\":\"%s\",\"usig\":\"%s\",\"unchanged\":true}", sig, usig);
    } else {
        p4b_put(&o, "{\"ok\":true,\"on_console\":true,\"platform\":\"PS4\",");
        p4b_kv(&o, "console", console_id());
        /* THE BUILD THAT IS ANSWERING - see the matching note in the PS5's server.c */
        p4b_put(&o, ",\"shop_version\":\"" SHOP_VERSION "\",\"source_here\":false,\"items\":null,");
#ifdef P4_FW_SAID
        /* THE FIRMWARE THIS PS4 IS ON (4.0.2), in THIS answer - "" when the kernel will not say, never a guess */
        {
            char fwv[8];
            pms_fw_str(p4_fw(), fwv, sizeof(fwv));
            p4b_kv(&o, "fw", fwv);
            p4b_put(&o, ",");
        }
#endif
        p4b_kv(&o, "hb_dir", HB_DIR);
        /* NO APP-FOLDER ROOT ON THIS CONSOLE, SAID OUT LOUD: nothing here mounts a folder as a
           title. "" rather than no field tells "mounts none" from "too old to say". */
        p4b_put(&o, ",\"hb_root\":\"\",");
        /* CAN THIS CONSOLE FETCH ANYTHING ITSELF? "unknown" until it has tried - g_tls_state. */
        p4b_putf(&o, "\"tls\":\"%s\",\"tls_stacks\":%d,\"bundled\":%d,\"status\":\"\",",
                 (g_tls_state > 0 ? "ok" : (g_tls_state < 0 ? "failed" : "unknown")), g_ks_made,
                 PS4_PAYLOAD_BUNDLE_COUNT);
        p4b_putf(&o, "\"api\":2,\"sig\":\"%s\",\"usig\":\"%s\",\"boot\":%lld,\"up\":%lld,"
                     "\"fp_pending\":%d,", sig, usig, tls_boot_mark(), pms_uptime_s(), pending);
        p4b_kv(&o, "game", game);
        p4b_putf(&o, ",\"busy\":%d,\"job\":", busy);
        if (has_job) {
            p4b_putf(&o, "{\"id\":%d,", job->id);
            p4b_kv(&o, "state", jstate);
            p4b_put(&o, ",");
            p4b_kv(&o, "item", job->item);
            p4b_put(&o, ",");
            p4b_kv(&o, "platform", job->platform[0] ? job->platform : "PS4");
            p4b_putf(&o, ",\"pct\":%d,\"done\":%lld,\"total\":%lld,\"ended\":%lld,\"steps\":",
                     p4_job_pct(job), job->done, job->total, job->ended);
            p4_steps_json(&o, job);
            /* WHAT IT CAME TO, as this console's own queue row says it (D2, CONTRACT 0.7.1). A PC
               mirrors this job (D1.1), and with only its state it read "Downloaded on the console"
               with no next step, where this console's own Queue read "On the PS4 - start it from
               its tile" and "Restart the console, then start it". "" while it runs. */
            p4b_put(&o, ",");
            p4b_kv(&o, "tag", job->tag);
            p4b_put(&o, ",");
            p4b_kv(&o, "outcome", p4_job_outcome(job));
            p4b_put(&o, ",");
            p4b_kv(&o, "staged_how", job->staged_how);
            p4b_put(&o, ",");
            p4b_kv(&o, "next", job->next);
            /* AND THE LAST TWO KEYS OF THE PS5's SHAPE (CONTRACT 0.7.1): `n` is the file the job lands
               under, `err` this console's own sentence for a job that failed ("" otherwise, a
               canceled one included). Without them a PC mirroring a failed PS4 download could only
               say it did not finish, where it can say why for the PS5's. */
            p4b_put(&o, ",");
            p4b_kv(&o, "n", job->name);
            p4b_put(&o, ",");
            p4b_kv(&o, "err", !strcmp(jstate, "error") ? job->msg : "");
            p4b_put(&o, "}");
        } else {
            p4b_put(&o, "null");
        }
        p4b_put(&o, ",\"live_ports\":[");
        p4b_put(&o, p4b_text(&lports));
        p4b_put(&o, "],\"live_ports_asked\":[");
        p4b_put(&o, p4b_text(&lpasked));
        p4b_put(&o, "]");
#ifdef P4_FW_SAID
        /* WHAT THIS BUILD CAN DO (4.0.2): it says its firmware (`fw` above). Nothing else - a PS4 has none of the PS5's
           update routes, and a reader asks each cap by name (payloads.console_cap). */
        p4b_put(&o, ",\"caps\":{\"fw\":1}");
#endif
        const char *nm[9] = { "live", "live_asked", "apps", "apps_st", "have", "gh", "kept", "taken", "ran" };
        int fl[9] = { live.truncated, asked.truncated, apps.truncated, apps_st.truncated,
                      t_have, t_gh, t_kept, t_taken, t_ran };
        int any = 0;
        for (int i = 0; i < 9; i++) any |= fl[i];
        if (any) {
            p4b_put(&o, ",\"truncated\":[");
            int f2 = 1;
            for (int i = 0; i < 9; i++) if (fl[i]) { p4b_putf(&o, "%s\"%s\"", f2 ? "" : ",", nm[i]); f2 = 0; }
            p4b_put(&o, "]");
        }
        /* `state` is the reply's last field, as it always was */
        p4b_put(&o, ",\"state\":");
        p4b_put(&o, p4b_text(&st));
        p4b_put(&o, "}");
    }
    /* NEVER A DOCUMENT WITH A HOLE IN IT (G5.1) */
    int lost = !memo_ok || !m_have || !m_gh || !m_kept || !m_taken || !m_ran || !job || st.bad ||
               live.body.bad || asked.body.bad || apps.body.bad || apps_st.body.bad || lports.bad ||
               lpasked.bad || o.bad || !o.b;
    if (lost) {
        static int said;
        if (!said) { said = 1; ilog("[payloads] the reply could not be built whole (out of memory) - answered 503"); }
        send_status(fd, "503 Service Unavailable", "application/json",
                    "{\"ok\":false,\"error\":\"The console is short of memory right now - try again in a moment.\"}");
    } else {
        send_json(fd, o.b);
    }
    p4b_free(&o);
    p4b_free(&st);
    p4b_free(&lports);
    p4b_free(&lpasked);
    p4b_free(&live.body);
    p4b_free(&asked.body);
    p4b_free(&apps.body);
    p4b_free(&apps_st.body);
    free(m_have); free(m_gh); free(m_kept); free(m_taken); free(m_ran);
    free(job);
}

/* NO SECOND INSTANCE (3.99.5, CONTRACT B4/C4): 1 when Run must not load `stem` again. A bundled
   stem is asked by the A1 live rule; a stem this build does not carry by the port the page names,
   when one answers (never 9090, never GoldHEN's own, where an answer proves nothing). An unknown
   state loads as it always has. */
static int p4_load_running(const char *stem, int qport) {
    int run_now = p4_stem_running(stem);
    if (run_now < 0 && qport > 0 && qport <= 65535 && qport != 9090 && !p4_goldhen_port(qport))
        run_now = p4_port_open(qport) ? 1 : -1;
    return run_now == 1;
}

/* ---- /api/payloads/load: never a second instance, never a downgrade of GoldHEN's copy (B4) ---
   `pb_full` is the PB_DIR copy the route chose. Before it is sent, GoldHEN's primary copy of the
   stem is compared with it by sha (fp_sha_now): when they differ, both are named (A3), and PB_DIR's
   goes in - published into GoldHEN's folder and sent - only when its version is known and newer by
   rule V. Otherwise GoldHEN's own copy is sent as it is ("slot-newer" / "slot-unknown"), so a Run
   can no longer start an older bundled build than the one the owner's GoldHEN menu holds. A stem
   with no GoldHEN copy is sent from PB_DIR, as it always was. Then the ran record (by=run), naming
   the bytes the loader took.
   NEVER ACROSS PROJECTS (4.0.0, CONTRACT D2): for a stem two projects share, a
   GoldHEN copy of the other project - or one nobody can name - is not ranked against PB_DIR's at all,
   and the Run STARTS NOTHING: neither GoldHEN's copy (a project the press did not choose) nor ours
   (the choke point keeps GoldHEN's). It answers the refusal as apply and place do - 409
   {"ok":false,"error":"slot-other-project","other":...,"detail":...} or "slot-unproven" - and the
   tile's second press, a marked POST, is the only thing that replaces that copy. The same when the
   copy changed between the check and the stage (the choke point refused): nothing is sent. Run is a
   GET: it never replaces one.
   ONLY A PAYLOAD GOES TO THE LOADER (4.0.0, CONTRACT B4/E5): PB_DIR's copy is vetted before anything
   else - a plugin, a program for another machine, a file that is no payload or a raw .bin nothing
   here can name is refused (p4_send_run_refused) with nothing published and :9090 never opened. A
   GoldHEN copy that would be sent instead is vetted too, and when it is no payload PB_DIR's vetted
   copy goes in its place. */
static void p4_load_send(int fd, const char *pb_full, const char *stem, const char *shown,
                         const char *version) {
    char prim[256], post[700], s1[65] = {0}, s2[65] = {0}, ver[PMS_NOTE_TAG_MAX + 1];
    const char *why = "";
    int staged = 0;
    snprintf(post, sizeof(post), "%s", pb_full);
    snprintf(ver, sizeof(ver), "%s", version ? version : "");
    (void)fp_sha_now(pb_full, s1);
    {
        int vr = p4_run_vet(pb_full);
        if (vr != P4_RUN_OK) {
            ilog("load: %s - nothing was started: %s is not a payload this console runs (%d)", stem, pb_full, vr);
            p4_send_run_refused(fd, vr, P4_RUN_CTX_RUN);
            return;
        }
    }
    gh_primary_name(stem, "", prim, sizeof(prim));
    if (prim[0] && s1[0]) {
        char gh_full[700];
        snprintf(gh_full, sizeof(gh_full), "%s/%s", GH_PAYLOAD_DIR, prim);
        if (fp_sha_now(gh_full, s2) == 0 && !pms_sha_eq(s1, s2)) {
            char v1[PMS_NOTE_TAG_MAX + 1], v2[PMS_NOTE_TAG_MAX + 1], f_pb[P4_FROM_MAX], held[P4_FROM_MAX] = {0};
            const char *f1 = "", *f2 = "";
            pb_version_of(stem, s1, 1, v1, sizeof(v1), &f1);
            pb_version_of(stem, s2, 0, v2, sizeof(v2), &f2);
            int idr = 0, newer = v1[0] && v2[0] && ver_cmp(v1, v2) == 1;
            if (p4_family_stem(stem)) {
                p4_project_of(pb_full, stem, s1, f_pb, sizeof(f_pb));
                pthread_mutex_lock(&g_stage_lock);
                idr = p4_identity_check(stem, f_pb, s1, gh_full, held, sizeof(held));
                pthread_mutex_unlock(&g_stage_lock);
            }
            if (!idr && newer) {
                int prc = p4_publish_keep_ran_held(pb_full, prim, s1, stem, 0, held, sizeof(held));
                if (prc == P4_ERR_OTHER_PROJECT || prc == P4_ERR_UNPROVEN) idr = prc;   /* it changed meanwhile */
                staged = prc == 0;
            }
            if (idr) {
                /* O1: A REFUSED RUN STARTS NOTHING, and says whose copy GoldHEN's folder keeps */
                ilog("load: %s - nothing was started: GoldHEN's copy holds %s (%s)", stem,
                     held[0] ? held : "a copy nobody can name", p4_identity_word(idr));
                p4_send_kept(fd, idr, stem, held, NULL);
                return;
            }
            if (!newer && p4_run_vet(gh_full) != P4_RUN_OK) {
                /* GOLDHEN'S COPY IS NO PAYLOAD (B4): there is nothing to downgrade, so PB_DIR's
                   vetted copy is what starts - never the plugin or the foreign program */
                ilog("load: %s - GoldHEN's copy is not a payload this console runs; PB_DIR's was sent", stem);
            } else if (!newer) {
                why = v2[0] ? "slot-newer" : "slot-unknown";
                snprintf(post, sizeof(post), "%s", gh_full);
                snprintf(ver, sizeof(ver), "%s", v2);
                ilog("load: %s - GoldHEN's copy (%s) was sent as it is, PB_DIR's is %s", stem,
                     v2[0] ? v2 : "unnamed", v1[0] ? v1 : "unnamed");
            }
        }
    }
    /* THE COPY CHOSEN IS VETTED AGAIN AS IT IS SENT, from the one descriptor that sends it: a
       delivery that replaced it since the checks above is refused, never handed over unchecked */
    char msg[160], rsha[65] = {0};
    int svr = P4_RUN_OK;
    int rc = p4_send_checked(post, msg, sizeof(msg), &svr, rsha);
    if (svr != P4_RUN_OK) {
        ilog("load: %s - nothing was started: %s changed into something this console does not run (%d)",
             stem, post, svr);
        p4_send_run_refused(fd, svr, P4_RUN_CTX_RUN);
        return;
    }
    /* THE RAN RECORD NAMES THE BYTES THAT WENT (4.0.0): rsha is the sha of what
       the loader took, hashed as it was streamed, for an ELF and a raw .bin alike - never s1 or s2,
       taken of the name before the send opened it. A delivery that put another payload there in
       between is what ran, and the updates drawer names the version of that. The version this answer
       names was read for the earlier bytes; when those are not what went, it is read again for the
       bytes that did ("" when nothing here can name them). */
    if (rc == 0 && rsha[0]) {
        const char *early = strcmp(post, pb_full) ? s2 : s1;
        if (early[0] && !pms_sha_eq(early, rsha)) {
            const char *vf = "";
            ilog("load: %s - %s changed between its check and its send; the bytes that went are named", stem, post);
            pb_version_of(stem, rsha, !strcmp(post, pb_full), ver, sizeof(ver), &vf);
        }
        ran_write(stem, rsha, post, "run");
    }
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_putf(&o, "{\"ok\":%s,", rc == 0 ? "true" : "false");
    /* NAME WHAT WAS STARTED: a panel that cannot see which of two copies ran turns "I took the
       update and it is still offered" into a hunt through the update check. */
    p4b_kv(&o, "ran", strcmp(post, pb_full) ? prim : shown);
    if (ver[0]) { p4b_put(&o, ","); p4b_kv(&o, "version", ver); }
    p4b_putf(&o, ",\"staged\":%s", staged ? "true" : "false");
    if (why[0]) { p4b_put(&o, ","); p4b_kv(&o, "why", why); }
    p4b_put(&o, ",");
    p4b_kv(&o, "message", msg);
    p4b_put(&o, "}");
    send_json(fd, o.b && !o.bad ? o.b : (rc == 0 ? "{\"ok\":true}" : "{\"ok\":false}"));
    p4b_free(&o);
}

/* GET /api/companion and /api/pcs (E6): the PCs this console has heard from, in ONE order for
   every window - the newest build first, then the lowest address (pc_better) - and nothing that
   has gone quiet or is no longer another machine (pc_table_fresh). `urls` and `url` as before;
   `pcs` adds each one's name and version, so the panel can say which PC its facts come through.
   Copied out under the lock and sorted outside it. */
static void p4_companion_route(int fd, long long stale_ms) {
    pcpeer_t *pcs = (pcpeer_t *)malloc(sizeof(pcpeer_t) * PC_MAX);
    if (!pcs) { send_json(fd, "{\"urls\":[],\"url\":\"\",\"pcs\":[]}"); return; }
    pc_table_fresh(pcs, stale_ms);
    for (int a = 0; a < PC_MAX; a++)
        for (int b = a + 1; b < PC_MAX; b++)
            if (pc_better(&pcs[a], &pcs[b])) { pcpeer_t t = pcs[a]; pcs[a] = pcs[b]; pcs[b] = t; }
    p4b_t u, l;
    memset(&u, 0, sizeof(u));
    memset(&l, 0, sizeof(l));
    char best[64] = {0};
    int wrote = 0;
    for (int i = 0; i < PC_MAX; i++) {
        if (!pcs[i].ip[0]) continue;
        char url[80];
        snprintf(url, sizeof(url), "http://%s:%d", pcs[i].ip, pcs[i].port);
        if (!best[0]) snprintf(best, sizeof(best), "%s", url);
        p4b_put(&u, wrote ? "," : "");
        p4b_str(&u, url);
        p4b_put(&l, wrote ? ",{" : "{");
        p4b_kv(&l, "url", url);
        p4b_put(&l, ",");
        p4b_kv(&l, "name", pcs[i].name);
        p4b_put(&l, ",");
        p4b_kv(&l, "ver", pcs[i].ver);
        p4b_put(&l, "}");
        wrote++;
    }
    free(pcs);
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_put(&o, "{\"urls\":[");
    p4b_put(&o, p4b_text(&u));
    p4b_put(&o, "],");
    p4b_kv(&o, "url", best);
    p4b_put(&o, ",\"pcs\":[");
    p4b_put(&o, p4b_text(&l));
    p4b_put(&o, "]}");
    send_json(fd, o.b && !o.bad && !u.bad && !l.bad ? o.b : "{\"urls\":[],\"url\":\"\",\"pcs\":[]}");
    p4b_free(&o);
    p4b_free(&u);
    p4b_free(&l);
}

/* GET /api/network, THE DEVICES CARD, AND GET /api/sources, THE HEADER'S SOURCE BAR (3.99.5: static
   functions of their own, built on the heap - G5.2). A PC'S NAME IS THAT PC'S OWN TEXT: it is the
   decoded ?name= of /api/register-pc, and printed raw, one quote or backslash in it made both
   replies invalid JSON and blanked the card and the bar. Every value is escaped here, as
   /api/companion escapes it. The fixed buffers they had also dropped every PC past the fifth or so
   without a word; these list each one. The same keys in the same order as before, so a 3.99.4
   page reads them as it always did. */
static void p4_network_route(int fd, long long stale_ms) {
    /* THE DEVICES CARD WAS BOTH INVENTING A MACHINE AND DENYING THE REAL ONES.
     *
     * this_pc was null and peers was always empty, so on a PS4-served page the card showed a
     * green light beside "this PC - 0 titles" (there is no PC; the reader is on a PS4) and
     * "No other PCs found yet", even while a PC was registered with this console and serving
     * the very library being browsed. The PS5 build fills both in, so the same card was right
     * on one console and wrong on the other.
     *
     * `this_pc` is THIS CONSOLE, which is what the card means by it on a console-served page -
     * the machine you are reading on. The peers are the PCs that have announced themselves,
     * with the same ten-minute staleness rule /api/companion applies, so a PC that has gone
     * quiet stops being listed here too rather than sitting there with a green light - and the
     * same address rule (pc_table_fresh), so this console is never listed as a PC of its own. */
    /* AND HOW MANY TITLES (3.99.4). The card prints "N titles" beside this console from
       this_pc.counts, which this reply did not carry, so a PS4 holding seventy games read "0
       titles". The number is the one /api/storage reports - games with their app.pkg on disk -
       from the same five-second title cache, so asking costs a stat per title at most. ps5 is
       stated as 0 rather than left out: the card prints "PS4 n / PS5 m" once `ps4` is there, and
       a missing m would print as the word "undefined". */
    int ntitles = installed_title_count();
    char me[24];
    snprintf(me, sizeof(me), "%s", lan_ip_str());
    pcpeer_t *pcs = (pcpeer_t *)malloc(sizeof(pcpeer_t) * PC_MAX);
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_putf(&o, "{\"ok\":true,\"this_pc\":{\"id\":\"console\",\"name\":\"This PS4\","
                 "\"lan_ip\":\"%s\",\"port\":%d,\"url\":\"http://%s:%d\","
                 "\"os\":\"PS4\",\"version\":\"" SHOP_VERSION "\",\"local\":true,"
                 "\"count\":%d,\"counts\":{\"total\":%d,\"ps4\":%d,\"ps5\":0}},"
                 "\"console\":{\"ip\":\"%s\",\"name\":\"PS4\",\"online\":true,"
                 "\"platform\":\"ps4\"},\"peers\":[",
             me, PORT, me, PORT, ntitles, ntitles, ntitles, me);
    if (pcs) {
        pc_table_fresh(pcs, stale_ms);
        int first = 1;
        for (int i = 0; i < PC_MAX; i++) {
            if (!pcs[i].ip[0]) continue;
            char url[48];
            snprintf(url, sizeof(url), "http://%s:%d", pcs[i].ip, pcs[i].port);
            p4b_put(&o, first ? "{" : ",{");
            p4b_kv(&o, "id", pcs[i].ip);
            p4b_put(&o, ",");
            p4b_kv(&o, "name", pcs[i].name[0] ? pcs[i].name : pcs[i].ip);
            p4b_put(&o, ",");
            p4b_kv(&o, "lan_ip", pcs[i].ip);
            p4b_put(&o, ",");
            p4b_kv(&o, "url", url);
            p4b_put(&o, ",\"online\":true,\"os\":\"PC\"}");
            first = 0;
        }
    }
    p4b_put(&o, "]}");
    if (!pcs || o.bad || !o.b)
        send_status(fd, "503 Service Unavailable", "application/json",
                    "{\"ok\":false,\"error\":\"The console is short of memory right now - try again in a moment.\"}");
    else
        send_json(fd, o.b);
    free(pcs);
    p4b_free(&o);
}

/* The header's source bar reads sources / best / local_paths, and with none of them present it
   printed "(none configured) · 0 sources" on a console that is serving the page it is printed
   on. With no PC there are no mirrors - the source IS this console, and its own drives. The
   helper flags are the ones a PS4 can honestly answer: FTP is ours and is up whenever we are;
   ShadowMount is a PS5 service and is stated as absent rather than left for the page to guess. */
static void p4_sources_route(int fd, long long stale_ms) {
    /* AND NOT ONE THAT HAS GONE QUIET. This emits "ok":true per entry - a green light - and it
       was the only reader of g_pcs in this file without the ten-minute rule that /api/companion
       and /api/devices both apply, so a PC registered once and closed months ago still sat in
       the header's source bar claiming to be up. The same table copy as theirs (pc_table_fresh). */
    pcpeer_t *pcs = (pcpeer_t *)malloc(sizeof(pcpeer_t) * PC_MAX);
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_put(&o, "{\"sources\":[{\"name\":\"this PS4\",\"ok\":true,\"latency_ms\":0,"
                "\"kind\":\"local\"}");
    if (pcs) {
        pc_table_fresh(pcs, stale_ms);
        for (int i = 0; i < PC_MAX; i++) {
            if (!pcs[i].ip[0]) continue;
            p4b_put(&o, ",{");
            p4b_kv(&o, "name", pcs[i].name[0] ? pcs[i].name : pcs[i].ip);
            p4b_put(&o, ",\"ok\":true,\"kind\":\"peer\"}");
        }
    }
    int fport = ftp_live_port();
    p4b_putf(&o, "],\"best\":\"on-console\","
                 "\"local_paths\":[\"/user/app\",\"/mnt/usb0..usb7\"],"
                 "\"helpers\":{\"shadowmount\":false,\"shadowmount_port\":0,"
                 "\"ftp\":%s,\"ftp_port\":%d},"
                 "\"on_console\":true,\"platform\":\"ps4\"}",
             fport ? "true" : "false", fport);
    if (!pcs || o.bad || !o.b)
        send_status(fd, "503 Service Unavailable", "application/json",
                    "{\"ok\":false,\"error\":\"The console is short of memory right now - try again in a moment.\"}");
    else
        send_json(fd, o.b);
    free(pcs);
    p4b_free(&o);
}

static void handle_get(int fd, const char *rawpath, const char *req) {
    char path[1024];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *q = strchr(path, '?');
    if (q) *q = 0;

    if (!strcmp(path, "/api/health")) {
        /* MEASURED, not asserted - see ftp_live_port(). ftp_port is 0 when nothing is listening,
           and the page prints the port only when ftp_online is true, so that 0 is never shown. */
        int fport = ftp_live_port();
        /* running_title IS ANSWERED NOW. It stayed empty for as long as this file could not
           find a PS4 signature it was allowed to trust - the right call, and the note that used to
           sit here explained why. The signatures turned out to be readable after all, in the
           payload SDK's own sample and in OpenOrbis, and the one thing they disagreed about was
           measured on this console rather than picked. See running_title_id(). Empty still means
           "no game running", which is what the page has always treated it as. */
        char rt_now[16];
        running_title_id(rt_now, sizeof(rt_now));
        char csig[96];      /* four %lld (20 each) and three dashes is 83 - sized from the format */
        content_sig(csig, sizeof(csig));
        /* WHAT /api/payloads REPORTS MOVED (3.99.5, A2): a stat-only signature, memoised 3 s, so a PC
           drops its cached console state the moment a payload, a note or a package changes. */
        char psig[20];
        p4_payloads_sig(psig);
        /* THE FIRMWARE, AS THE PS5 SAYS IT HERE (4.0.2): "13.52", or "unknown" when the kernel will not say */
        char fwh[8];
        if (!pms_fw_str(p4_fw(), fwh, sizeof(fwh))[0]) snprintf(fwh, sizeof(fwh), "unknown");
        char out[1000];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"on_console\":true,\"thumb_route\":true,"
                 "\"server\":\"on-console\",\"platform\":\"ps4\","
                 "\"connected\":true,\"version\":\"%s\",\"built\":\"%s %s\",\"ps5_ip\":\"%s\","
                 "\"lan_ip\":\"%s\",\"companion_port\":%d,\"shop_port\":%d,"
                 "\"engine\":\"pms-bgft\",\"engine_ready\":%s,\"ftp_online\":%s,\"ftp_port\":%d,"
                 "\"shadowmount\":false,\"shadowmount_port\":0,\"running_title\":\"%s\","
                 "\"console_id\":\"%s\",\"fw\":\"%s\","
                 "\"apps_sig\":\"%s\","
                 "\"payload_api\":2,\"payloads_sig\":\"%s\",\"receiving\":%d,"
                 "\"uptime_s\":%lld,\"conns\":%lld}",
                 SHOP_VERSION, __DATE__, __TIME__, lan_ip_str(), lan_ip_str(), PORT, PORT,
                 g_bgft_ready ? "true" : "false",
                 fport ? "true" : "false", fport, rt_now, console_id(), fwh, csig, psig, fs_fly_count(),
                 g_boot_ms ? (now_ms() - g_boot_ms) / 1000 : 0, g_conns_served);
        send_json(fd, out);
        return;
    }
    /* WHICH INSTALL FUNCTIONS THIS FIRMWARE ACTUALLY HAS.
     *
     * A diagnostic, and it exists because of a measured problem rather than curiosity. Every install
     * this shop starts goes through BGFT, and BGFT asks PlayStation Network whether the title has a
     * newer version BEFORE it downloads: when it finds one it builds a two-part task, fetches our
     * package, cannot fetch the update, and abandons the whole thing. Measured on this console -
     * Bluey's Quest for the Gold Pen, a 737,869,824-byte package, BGFT asked for 1,348,665,344 and
     * gave up at 89%; Castle Crashers Remastered the same at 2%. Riptide GP2 installed first time
     * because the Store has no newer version of it. That is the difference, and it is not ours.
     *
     * klog shows the console finishing an install with two calls of its own, AFTER the download:
     *     begin AppPrePromotePkgExt(/user/bgft/task/<id>/app.pkg)
     *     begin sceAppInstaller::AppInstallApp(/user/bgft/task/<id>, 0)
     * If those are reachable from here, a package already on this console could be installed
     * directly - no BGFT, no download, and no patch check to fail. This route answers only whether
     * the symbols exist. It resolves names and reports addresses; it calls nothing. Guessing a
     * signature and calling it is how this project once crashed a console, so the calling comes
     * later, from the answer, not from a hunch. */
    if (!strcmp(path, "/api/engine/symprobe")) {
        char names[2048] = {0};
        if (!qparam(rawpath, "names", names, sizeof(names)) || !names[0]) {
            send_json(fd, "{\"ok\":false,\"error\":\"pass ?names=a,b,c\"}");
            return;
        }
        char out[4096];
        int len = snprintf(out, sizeof(out), "{\"ok\":true,\"libs\":%d,\"syms\":{", g_dl_n);
        char *p = names;
        int first = 1;
        while (p && *p && len < (int)sizeof(out) - 220) {
            char *comma = strchr(p, ',');
            if (comma) *comma = 0;
            while (*p == ' ') p++;
            if (*p) {
                void *a = dlsym_any(p);
                char esc[200];
                json_escape(p, esc, sizeof(esc));
                len += snprintf(out + len, sizeof(out) - len, "%s\"%s\":%s",
                                first ? "" : ",", esc, a ? "true" : "false");
                first = 0;
            }
            if (!comma) break;
            p = comma + 1;
        }
        snprintf(out + len, sizeof(out) - len, "}}");
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/state")) {
        /* The same measured answer /api/health gives. All the routes that name this port move
           together: correcting one and leaving the others asserting is the exact miss that cost
           this project a follow-up release when the ShadowMount port was fixed everywhere but two. */
        int fport = ftp_live_port();
        /* ASK THE CONSOLE BEFORE ANSWERING. job_refresh() is what turns a transfer that has ended
           into state "installed" or "error"; without it this route reports whatever the job last
           looked like, which is how a finished install kept reporting "busy" even after the busy
           test was corrected. /api/engine/job has always refreshed first - these two describe the
           same job and must not disagree. */
        job_refresh();
        pthread_mutex_lock(&g_job_lock);
        int running = job_running();
        pthread_mutex_unlock(&g_job_lock);
        char out[700];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"platform\":\"ps4\",\"mode\":\"bgft\",\"ours\":true,"
                 "\"name\":\"PKG MUTANT SHOP engine\",\"shop_port\":%d,\"shop_ok\":true,"
                 "\"shop_version\":\"%s\",\"ready\":%s,\"busy\":%s,\"busy_for\":0,"
                 "\"console_ip\":\"%s\",\"shadowmount\":false,\"ftp_port\":%d,"
                 "\"state\":\"%s\",\"detail\":\"%s\",\"how\":\"%s\"}",
                 PORT, SHOP_VERSION, g_bgft_ready ? "true" : "false",
                 /* A FINISHED JOB IS NOT A RUNNING ONE. `active` stays set after a job ends so
                    the panel can still show how it went, and the gate that accepts a new install
                    already knows that - it tests active AND a non-terminal state (see the check
                    beside g_job.held). This line did not, so once the payload installed its own
                    home-screen icon at boot the engine reported "busy" for ever, which reads as a
                    wedged install lane on a console that is perfectly free. */
                 running ? "true" : "false", lan_ip_str(), fport,
                 /* "engine-down", NOT "shop-down". The shop is plainly up - it is serving the
                    page this sentence is read on. What did not start is the console's transfer
                    service, and saying "shop-down" sent the reader off to re-run the jailbreak
                    instead of closing and reopening the app, which is the thing that would help.
                    The page has had an engine-down branch since the engine panel learned about
                    the PS4; this route was still answering the old word. */
                 g_bgft_ready ? (running ? "busy" : "ready") : "engine-down",
                 g_bgft_ready ? (running ? "An install is running on the console right now."
                                              : "Ready - installs can start straight away.")
                              : "The background transfer service did not start on this PS4.",
                 "The PS4 downloads and installs the package itself, straight from this PC.");
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/library")) {
        char *j = build_library_json();
        if (j) { send_json(fd, j); free(j); }
        else send_json(fd, "{\"ok\":false,\"error\":\"This PS4 is low on memory - restart the "
                            "console, run the jailbreak and load the shop again\"}");
        return;
    }
    if (!strcmp(path, "/api/installed")) {
        char *j = build_installed_json();
        if (j) { send_json(fd, j); free(j); }
        else send_json(fd, "{\"ok\":false,\"error\":\"This PS4 is low on memory - restart the "
                            "console, run the jailbreak and load the shop again\"}");
        return;
    }
    if (!strcmp(path, "/api/devices"))  { send_devices(fd); return; }
    if (!strcmp(path, "/api/storage"))  { send_storage(fd); return; }

    if (!strncmp(path, "/icon/", 6) || !strncmp(path, "/api/icon/", 10)) {
        const char *t = path + (path[1] == 'i' ? 6 : 10);
        char tid[16];
        snprintf(tid, sizeof(tid), "%.9s", t);
        char ip[600];
        /* `req`, as /thumb/ below has always passed. send_file() threw the request away, so this
           route could never answer 304: every reload, and every card built before the page knew it
           was on a console, fetched a ~360 KB original again. (3.99.4) */
        if (icon_path_for(tid, ip, sizeof(ip)) && send_file_req(fd, ip, req) == 0) return;
        send_status(fd, "404 Not Found", "text/plain", "no icon");
        return;
    }
    /* GET /thumb/<TID>.jpg - the card-sized cover.
     *
     * THIS CONSOLE MAKES IT ITSELF NOW. It could not before: there is no JPEG, PNG or zlib
     * library in this SDK and the console's other copy of the art is a BC7-compressed DDS, so the
     * cache was filled only by a companion - and with every PC off it was empty, so every card
     * fell back to the full-size icon0.png. Measured here: 23 covers, 7.1 MB, mean 325 KB, into
     * the browser that least tolerates it. shared/pms_thumb.h writes a 320 px JPEG instead.
     *
     * MADE INLINE when the boot sweep has not reached this title yet, and only while that sweep
     * is not running, so a request and the sweep cannot write the same file.
     *
     * AND THE FALLBACK STAYS, because it is what makes asking always safe. A 404 runs the cover's
     * error path and leaves initials in its place until the grid is rebuilt; a shape pms_thumb.h
     * will not decode still gets the original rather than nothing. */
    if (!strncmp(path, "/thumb/", 7)) {
        char tid[16];
        snprintf(tid, sizeof(tid), "%.9s", path + 7);
        char tp[600];
        struct stat tst;
        snprintf(tp, sizeof(tp), "%s/thumbs/%s.jpg", SHOP_DATA_DIR, tid);
        /* `req`, not NULL: this is the biggest thing this server sends and the art for a title id
           never changes, so a reload should cost a header rather than the body again. */
        if (stat(tp, &tst) == 0 && S_ISREG(tst.st_mode) && tst.st_size > 0
            && send_file_req(fd, tp, req) == 0) return;
        /* NOT ON THIS THREAD - see the same change in the PS5's send_thumb. This decoded a PNG
           and encoded a JPEG inline, and this server answers every request inline on one accept
           loop, which is the stated reason the sweep runs on a thread of its own. A page open
           asking for a screenful of unmade covers stopped the whole console API once per cover,
           download poll included. Ask for the sweep - it returns at once and is guarded - and
           serve the title's own icon this time; the next request reads the cache. */
        thumb_fill_start();
        char ip2[600];
        if (icon_path_for(tid, ip2, sizeof(ip2)) && send_file_req(fd, ip2, req) == 0) return;
        send_status(fd, "404 Not Found", "text/plain", "no icon");
        return;
    }

    /* ---- the install lane, named exactly as the PS5 build names it ---- */
    if (!strcmp(path, "/api/engine/install-spawn") || !strcmp(path, "/api/engine/install-url")) {
        char uri[1024] = {0}, name[240] = {0};
        if (!qparam(rawpath, "uri", uri, sizeof(uri)) || !uri[0]) {
            send_json(fd, "{\"ok\":false,\"error\":\"no package was named\"}");
            return;
        }
        qparam(rawpath, "name", name, sizeof(name));
        char cid[80] = {0}, szs[32] = {0}, ptype[24] = {0};
        qparam(rawpath, "cid", cid, sizeof(cid));
        qparam(rawpath, "size", szs, sizeof(szs));
        qparam(rawpath, "type", ptype, sizeof(ptype));
        long long psize = szs[0] ? atoll(szs) : 0;
        /* Ask the console how the last job actually ended before deciding we are busy. The state
           in g_job is only as fresh as the last refresh, and nothing refreshes it unless someone
           polls /api/engine/job - so a finished or failed install looked "still running" to the
           very next request and the shop refused it. */
        job_refresh();
        long long sclaim = job_claim(JOB_CLAIM_FRESH, NULL);
        if (!sclaim) {
            send_status(fd, "409 Conflict", "application/json",
                        "{\"ok\":false,\"busy\":true,\"error\":\"An install is already running on this PS4\"}");
            return;
        }
        char err[256] = {0};
        OrbisBgftTaskId task = BGFT_INVALID_TASK_ID;
        int rc = bgft_install_url(uri, name, cid, psize, ptype, err, sizeof(err), &task);
        if (rc != 0) {
            job_claim_abort(sclaim);
            char esc[300], out[600];
            json_escape(err, esc, sizeof(esc));
            snprintf(out, sizeof(out), "{\"ok\":false,\"queued\":false,\"error\":\"%s\"}", esc);
            send_json(fd, out);
            return;
        }
        pthread_mutex_lock(&g_job_lock);
        if (!job_claim_is_mine_locked(sclaim)) {   /* taken from us - see install_local_pkg */
            pthread_mutex_unlock(&g_job_lock);
            bgft_release(task);
            send_json(fd, "{\"ok\":false,\"queued\":false,"
                          "\"error\":\"That install was stopped before it started\"}");
            return;
        }
        memset(&g_job, 0, sizeof(g_job));
        g_job.active = 1;
        g_job.task = task;
        g_job.job_id = now_ms();
        g_job.started_ms = now_ms();
        g_job.expect = psize;
        snprintf(g_job.uri, sizeof(g_job.uri), "%s", uri);
        snprintf(g_job.name, sizeof(g_job.name), "%s", name);
        /* WHAT A RETRY WILL NEED. JOB_CLAIM_RETRY hands these to bgft_install_url, and only the
           queued lane used to write them - so retrying an ordinary install re-registered with no
           content id and size 0, which is not the package that failed. */
        snprintf(g_job.want_cid, sizeof(g_job.want_cid), "%s", cid);
        snprintf(g_job.want_type, sizeof(g_job.want_type), "%s", ptype);
        g_job.want_size = psize;
        /* The title id comes out of the CONTENT id first, by STRUCTURE - everything between the
           first '-' and the '_' - because that works for any title id there is. The older reader
           below only recognises a game's (CUSA/NPXS), and this shop installs one package that is
           not a game: its own dashboard app, PKGM00001. That install ran to completion on the
           console and the job never said so, because the title id it was looking for was "". Fall
           back to the game-shaped search for a request that carries no content id at all. */
        tid_from_cid(cid, g_job.tid, sizeof(g_job.tid));
        if (!g_job.tid[0])
            if (!pkg_content_id_from_url_name(name, g_job.tid, sizeof(g_job.tid)))
                pkg_content_id_from_url_name(uri, g_job.tid, sizeof(g_job.tid));
        /* The companion names the package type; turn it back into the category the console uses,
           so the finished check looks in the right place for an update or an add-on. */
        if (!strcmp(ptype, "PS4GP"))      snprintf(g_job.cat, sizeof(g_job.cat), "gp");
        else if (!strcmp(ptype, "PS4AC")) snprintf(g_job.cat, sizeof(g_job.cat), "ac");
        else if (!strcmp(ptype, "PS4GD")) snprintf(g_job.cat, sizeof(g_job.cat), "gd");
        job_baseline_locked();
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        snprintf(g_job.msg, sizeof(g_job.msg), "The PS4 is downloading and installing it");
        g_job_claim = 0;
        long long jid = g_job.job_id;
        pthread_mutex_unlock(&g_job_lock);

        notifyf("%s is installing\nThe PS4 is downloading it now - watch your home screen",
                name[0] ? name : "Your game");
        char out[420];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"queued\":true,\"job_id\":%lld,\"task\":%d,\"rc\":\"0x00000000\"}",
                 jid, (int)task);
        send_json(fd, out);
        return;
    }
    /* INSTALLING SOMETHING THE CONSOLE ALREADY HAS - a stick, or a package copied to the drive.
       It goes through exactly the same installer as a package from the PC: the file is registered,
       served back to the console over loopback, and that URL is handed to BGFT. No separate lane, no
       second verdict path, and nothing that writes a title without its data behind it. */
    /* ROUTES THE PS5 ANSWERS AND THIS CONSOLE CANNOT, answered in words.
     *
     * Unknown /api/ paths fall through to a bare {} so an older page keeps working, and that is
     * exactly what makes a missing route dangerous: the caller reads {} as "nothing to report"
     * rather than "this console does not do that". Each of these is a real button somewhere, so
     * each says what is true instead of going quiet. The POST side of cheats and mods already did
     * this; the GET side did not, which is how /api/cheat/paths answered {} to the settings panel.
     */
    /* /api/mem is here rather than in a second block further down. There WAS a second copy of
       this refusal, and because this one runs first it only ever saw /api/mem - where it answered
       the same refusal WITHOUT the "platform" key, so the one path that reached it got a different
       shape from every other path in the set. One list, one answer. */
    /* ---- THE TWO MEASUREMENTS THE CHEAT ENGINE IS WAITING ON -------------------------------
     * Both are read-only and neither touches a game. They are under /api/engine/ deliberately:
     * /api/mem is the refused prefix below, and a diagnostic must not answer on a path the app
     * uses for the real thing. They are also the ONLY two routes in this file that issue a syscall
     * by number, which is why the comment above pms_mdbg_op() is where the reasoning lives.
     */
    if (!strcmp(path, "/api/engine/ptraceprobe")) {
        /* Is ptrace implemented for us? Nothing is attached to - see the file note above. The pid
           is picked out of the live process list precisely so that "it does not exist" is measured
           rather than assumed, and the raw errno is reported rather than a verdict. */
        int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
        size_t need = 0;
        int live[512];
        int nlive = 0;
        if (!sysctl(mib, 4, NULL, &need, NULL, 0) && need) {
            need += need / 8 + 8192;
            char *buf = (char *)malloc(need);
            if (buf) {
                if (!sysctl(mib, 4, buf, &need, NULL, 0)) {
                    for (char *p = buf; p < buf + need && nlive < 512; ) {
                        struct kinfo_proc *ki = (struct kinfo_proc *)p;
                        if (ki->ki_structsize <= 0 || p + ki->ki_structsize > buf + need) break;
                        p += ki->ki_structsize;
                        live[nlive++] = (int)ki->ki_pid;
                    }
                }
                free(buf);
            }
        }
        /* The first number above every live pid, so it cannot collide with one that exists. */
        int free_pid = 30000;
        for (int i = 0; i < nlive; i++) if (live[i] >= free_pid) free_pid = live[i] + 1;

        errno = 0;
        int rc = ptrace(PT_ATTACH, (pid_t)free_pid, 0, 0);
        int er = errno;

        /* Named, because an errno number in a JSON field is a thing nobody can read at a glance -
           and the whole value of this probe is in WHICH refusal it is. */
        const char *meaning =
            (er == ENOSYS) ? "not implemented for us - ptrace is a dead end like mdbg"
          : (er == ESRCH)  ? "implemented and reachable - it looked for the process and did not "
                             "find it, which is the answer we wanted; credentials against a REAL "
                             "target are still unproven"
          : (er == EPERM)  ? "refused before it even looked - a harder no than ESRCH is a yes"
          : (er == EINVAL) ? "reached the call and rejected the request shape"
          : "unexpected - read the number";

        char out[520];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"platform\":\"ps4\",\"call\":\"ptrace\",\"request\":\"PT_ATTACH\","
                 "\"pid_tried\":%d,\"pid_exists\":false,\"live_procs\":%d,\"rc\":%d,\"errno\":%d,"
                 "\"meaning\":\"%s\",\"attached_to_anything\":false}",
                 free_pid, nlive, rc, er, meaning);
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/memprobe")) {
        /* OUR OWN PROCESS, OUR OWN BYTES, READ ONLY. The source is a local array we just filled;
           the destination is a second local array. If the kernel refuses the call, nothing has
           been touched; if it accepts it, `match` is 1 and the whole engine is unblocked. A game
           is never a valid target for this route - see /api/engine/proclist for finding one, and
           note that reading a game would prove nothing this does not. */
        volatile unsigned char src[16];
        unsigned char dst[16];
        for (int i = 0; i < 16; i++) src[i] = (unsigned char)(0xA5 ^ (i * 17));
        memset(dst, 0, sizeof(dst));

        pms_mdbg_args_t a;
        pms_mdbg_res_t  r;
        a.pid = (int)getpid();
        a.src = (unsigned long)(void *)src;
        a.dst = (unsigned long)dst;
        a.len = sizeof(dst);
        long rc = pms_mdbg_op(PMS_MDBG_READ, &a, &r);

        int match = 1;
        for (int i = 0; i < 16; i++)
            if (dst[i] != (unsigned char)(0xA5 ^ (i * 17))) { match = 0; break; }

        char hex[48];
        for (int i = 0; i < 8; i++) snprintf(hex + i * 2, 3, "%02x", dst[i]);
        hex[16] = 0;

        char out[420];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"platform\":\"ps4\",\"call\":\"mdbg_call\",\"syscall\":%d,"
                 "\"pid\":%d,\"rc\":%ld,\"status\":%d,\"len\":%lu,\"match\":%s,\"first8\":\"%s\","
                 "\"usable\":%s}",
                 PMS_SYS_MDBG_CALL, a.pid, rc, r.status, (unsigned long)r.len,
                 match ? "true" : "false", hex,
                 (rc >= 0 && match) ? "true" : "false");
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/credprobe")) {
        /* REVERSIBLE. Escalate with GoldHEN's own pair, test mdbg, restore, report. Guesses no
           credential value; modifies no game memory. */
        unsigned char src[16], dst[16];
        for (int i = 0; i < 16; i++) src[i] = (unsigned char)(0x5A ^ (i * 11));

        /* mdbg self-read BEFORE (baseline - expected to fail as it always has). */
        pms_mdbg_args_t a; pms_mdbg_res_t r;
        memset(dst, 0, sizeof(dst));
        a.pid = (int)getpid(); a.src = (unsigned long)src; a.dst = (unsigned long)dst; a.len = 16;
        long before = pms_mdbg_op(PMS_MDBG_READ, &a, &r);

        /* Escalate. jb is filled by the kernel; we treat it as opaque. */
        gh_jailbreak_backup_t jb;
        memset(&jb, 0, sizeof(jb));
        long jbrc = gh_orbis_syscall(GH_SDK_SYSCALL, GH_SDK_CMD_JAILBREAK, &jb);

        /* mdbg self-read WHILE escalated. */
        memset(dst, 0, sizeof(dst));
        long during = pms_mdbg_op(PMS_MDBG_READ, &a, &r);
        int during_match = 1;
        for (int i = 0; i < 16; i++) if (dst[i] != src[i]) { during_match = 0; break; }

        /* mdbg CROSS-PROCESS read (read-only) while escalated: read a few bytes of another live
           process. This is the real question - can we reach a process that is not us. No write. */
        int other_pid = 0; char other_comm[24] = {0};
        long xrc = 1; int xok = 0;
        {
            int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
            size_t need = 0;
            if (!sysctl(mib, 4, NULL, &need, NULL, 0) && need) {
                need += need / 8 + 8192;
                char *b = (char *)malloc(need);
                if (b && !sysctl(mib, 4, b, &need, NULL, 0)) {
                    for (char *p = b; p < b + need; ) {
                        struct kinfo_proc *ki = (struct kinfo_proc *)p;
                        if (ki->ki_structsize <= 0 || p + ki->ki_structsize > b + need) break;
                        p += ki->ki_structsize;
                        if ((int)ki->ki_pid != (int)getpid() && ki->ki_pid > 1) {
                            other_pid = (int)ki->ki_pid;
                            snprintf(other_comm, sizeof(other_comm), "%.19s", ki->ki_comm);
                            break;
                        }
                    }
                }
                free(b);
            }
            if (other_pid > 0) {
                unsigned char xbuf[16];
                memset(xbuf, 0, sizeof(xbuf));
                pms_mdbg_args_t xa; pms_mdbg_res_t xr;
                /* read the other process's low code region read-only; 0x400000 is the PS4 no-ASLR
                   image base and is a valid readable address in a normal process. */
                xa.pid = other_pid; xa.src = 0x400000UL; xa.dst = (unsigned long)xbuf; xa.len = 16;
                xrc = pms_mdbg_op(PMS_MDBG_READ, &xa, &xr);
                xok = (xrc >= 0 && xr.status == 0);
            }
        }

        /* Restore, immediately, from the untouched backup. */
        long unrc = gh_orbis_syscall(GH_SDK_SYSCALL, GH_SDK_CMD_UNJAILBREAK, &jb);

        /* mdbg self-read AFTER restore - so we can SEE we came back to the baseline. */
        memset(dst, 0, sizeof(dst));
        long after = pms_mdbg_op(PMS_MDBG_READ, &a, &r);

        char out[900];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"platform\":\"ps4\",\"reversible\":true,"
                 "\"jailbreak_rc\":%ld,\"unjailbreak_rc\":%ld,"
                 "\"authid\":\"0x%016lx\",\"caps0\":\"0x%016lx\",\"caps1\":\"0x%016lx\","
                 "\"uid\":%u,"
                 "\"mdbg_self_before\":%ld,\"mdbg_self_during\":%ld,\"during_match\":%s,"
                 "\"mdbg_self_after\":%ld,"
                 "\"xproc_pid\":%d,\"xproc_comm\":\"%s\",\"mdbg_xproc_rc\":%ld,"
                 "\"mdbg_xproc_ok\":%s,"
                 "\"unlocked\":%s}",
                 jbrc, unrc,
                 jb.cr_paid, jb.cr_caps[0], jb.cr_caps[1], jb.cr_uid,
                 before, during, during_match ? "true" : "false", after,
                 other_pid, other_comm, xrc, xok ? "true" : "false",
                 (xok || during_match) ? "true" : "false");
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/ghrwprobe")) {
        /* THE DECISIVE READ-ONLY TEST. Nothing here is a destination for a game's memory. It asks
           the gateway three questions and reports the raw answers; the console settles what they
           mean, exactly as /api/engine/proclist settles the app-info layout. */

        /* 1. The SDK version. A quirk worth noting: this errors on some builds while the info
              command below works fine, so "is the gateway usable" is decided by the info call, not
              by this. Reported for the record. */
        long ver = gh_orbis_syscall(GH_SDK_SYSCALL, GH_SDK_CMD_VERSION, (void *)0);

        /* 2. Our OWN process info. pid=0 in, so what comes back tells us whether the kernel FILLS
              the caller's identity (pid is an OUTPUT - bad, means caller-only) or would have used
              a pid we set (pid is an INPUT selector - good). */
        gh_proc_info_t self;
        memset(&self, 0, sizeof(self));
        long self_rc = gh_orbis_syscall(GH_SDK_SYSCALL, GH_SDK_CMD_PROCESS_INFO, &self);

        /* 2b. THE DISAMBIGUATOR, and it needs no game running. Ask about a DIFFERENT process by
               pid - the first live pid that is not ours. If the answer describes THAT process, the
               pid field is an input selector and the gateway is cross-process; if it comes back
               describing us again, the pid is caller-only and no outside-in route exists here. */
        int other_pid = 0;
        char other_comm[24] = {0};
        {
            int mib2[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
            size_t need2 = 0;
            if (!sysctl(mib2, 4, NULL, &need2, NULL, 0) && need2) {
                need2 += need2 / 8 + 8192;
                char *b2 = (char *)malloc(need2);
                if (b2 && !sysctl(mib2, 4, b2, &need2, NULL, 0)) {
                    for (char *p = b2; p < b2 + need2; ) {
                        struct kinfo_proc *ki = (struct kinfo_proc *)p;
                        if (ki->ki_structsize <= 0 || p + ki->ki_structsize > b2 + need2) break;
                        p += ki->ki_structsize;
                        if ((int)ki->ki_pid != (int)getpid() && ki->ki_pid > 1) {
                            other_pid = (int)ki->ki_pid;
                            snprintf(other_comm, sizeof(other_comm), "%.19s", ki->ki_comm);
                            break;
                        }
                    }
                }
                free(b2);
            }
        }
        gh_proc_info_t other;
        long other_rc = -1;
        int other_is_selected = 0;
        memset(&other, 0, sizeof(other));
        if (other_pid > 0) {
            other.pid = other_pid;
            other_rc = gh_orbis_syscall(GH_SDK_SYSCALL, GH_SDK_CMD_PROCESS_INFO, &other);
            /* the returned pid matches what we asked = pid is an input selector */
            other_is_selected = (other_rc == 0 && other.pid == other_pid && other.pid != self.pid);
        }

        /* 3. The RUNNING GAME's process info, asked by pid. If the gateway is cross-process this
              comes back describing the GAME (its titleid, its base_address); if the gateway only
              ever sees the caller, it comes back describing ScePartyDaemon no matter what pid we
              put in. Either answer is decisive and neither writes anything. */
        int game_pid = 0;
        char game_comm[24] = {0};
        {
            int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
            size_t need = 0;
            int (*getappinfo)(pid_t, void *) =
                (int (*)(pid_t, void *))dlsym_any("sceKernelGetAppInfo");
            int (*bigapp)(void) = (int (*)(void))dlsym_any("sceSystemServiceGetAppIdOfBigApp");
            int fg = bigapp ? bigapp() : -1;
            if (fg > 0 && getappinfo && !sysctl(mib, 4, NULL, &need, NULL, 0) && need) {
                need += need / 8 + 8192;
                char *buf = (char *)malloc(need);
                if (buf && !sysctl(mib, 4, buf, &need, NULL, 0)) {
                    for (char *p = buf; p < buf + need; ) {
                        struct kinfo_proc *ki = (struct kinfo_proc *)p;
                        if (ki->ki_structsize <= 0 || p + ki->ki_structsize > buf + need) break;
                        p += ki->ki_structsize;
                        unsigned char ai[0x100];
                        memset(ai, 0, sizeof(ai));
                        if (getappinfo(ki->ki_pid, ai)) continue;
                        if (*(unsigned int *)ai != (unsigned int)fg) continue;
                        game_pid = (int)ki->ki_pid;
                        snprintf(game_comm, sizeof(game_comm), "%.19s", ki->ki_comm);
                        break;
                    }
                }
                free(buf);
            }
        }

        gh_proc_info_t game;
        long game_rc = -1;
        int game_base_nonzero = 0, game_base_differs = 0;
        memset(&game, 0, sizeof(game));
        if (game_pid > 0) {
            game.pid = game_pid;
            game_rc = gh_orbis_syscall(GH_SDK_SYSCALL, GH_SDK_CMD_PROCESS_INFO, &game);
            game_base_nonzero = (game.base_address != 0);
            game_base_differs = (game.base_address != self.base_address);
        }

        /* Sanitise the text fields before they go into JSON: the structs are packed binary and a
           stray control byte would break the document. Non-printables become '.'. */
        char sn[48], stid[24], gn[48], gtid[24];
        snprintf(sn, sizeof(sn), "%.39s", self.name);
        snprintf(stid, sizeof(stid), "%.15s", self.titleid);
        snprintf(gn, sizeof(gn), "%.39s", game.name);
        snprintf(gtid, sizeof(gtid), "%.15s", game.titleid);
        for (char *c = sn;   *c; c++) if (*c < 32 || *c > 126) *c = '.';
        for (char *c = stid; *c; c++) if (*c < 32 || *c > 126) *c = '.';
        for (char *c = gn;   *c; c++) if (*c < 32 || *c > 126) *c = '.';
        for (char *c = gtid; *c; c++) if (*c < 32 || *c > 126) *c = '.';

        char on[48], otid[24];
        snprintf(on, sizeof(on), "%.39s", other.name);
        snprintf(otid, sizeof(otid), "%.15s", other.titleid);
        for (char *c = on;   *c; c++) if (*c < 32 || *c > 126) *c = '.';
        for (char *c = otid; *c; c++) if (*c < 32 || *c > 126) *c = '.';

        char out[1700];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"platform\":\"ps4\",\"syscall\":%d,"
                 "\"version_rc\":%ld,\"version\":\"0x%08lx\","
                 "\"gateway_reachable\":%s,"
                 "\"self\":{\"rc\":%ld,\"pid\":%d,\"name\":\"%s\",\"titleid\":\"%s\","
                 "\"base\":\"0x%lx\"},"
                 "\"other\":{\"asked_pid\":%d,\"comm\":\"%s\",\"rc\":%ld,\"pid\":%d,"
                 "\"name\":\"%s\",\"titleid\":\"%s\",\"base\":\"0x%lx\","
                 "\"is_selected\":%s},"
                 "\"pid_is_input_selector\":%s,"
                 "\"game\":{\"asked_pid\":%d,\"comm\":\"%s\",\"rc\":%ld,\"pid\":%d,"
                 "\"name\":\"%s\",\"titleid\":\"%s\",\"base\":\"0x%lx\","
                 "\"base_nonzero\":%s,\"base_differs_from_self\":%s},"
                 "\"cross_process\":%s}",
                 GH_SDK_SYSCALL,
                 ver, (unsigned long)(ver & 0xffffffff),
                 (self_rc == 0) ? "true" : "false",
                 self_rc, self.pid, sn, stid, self.base_address,
                 other_pid, other_comm, other_rc, other.pid, on, otid, other.base_address,
                 other_is_selected ? "true" : "false",
                 other_is_selected ? "true" : "false",
                 game_pid, game_comm, game_rc, game.pid, gn, gtid, game.base_address,
                 game_base_nonzero ? "true" : "false",
                 game_base_differs ? "true" : "false",
                 (game_pid > 0 && game_rc == 0 && game_base_nonzero && game_base_differs)
                     ? "true" : "false");
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/proclist")) {
        /* THE SIGNATURE THIS FILE SAID IT WAS WAITING FOR. /api/health's comment records that
           running_title stays empty because no PS4 signature for "which game is running" could be
           read anywhere - it turns out the SDK ships a working sample that uses two of them, so
           nothing here is inferred: sysctl{CTL_KERN,KERN_PROC,KERN_PROC_PROC,0} walked by each
           record's OWN ki_structsize, and sceKernelGetAppInfo per pid.

           THE LAYOUT IS REPORTED, NOT DECIDED. The two PS4 toolchains on this machine disagree
           about where the title id sits inside the app-info block - offset 12 with 14 bytes in the
           payload SDK's sample, offset 16 with 10 bytes in OpenOrbis - and they cannot both be
           right for 13.52. So both candidates come back as raw text and the console settles it. A
           wrong offset here yields a plausible wrong pid, and a wrong pid is what a memory write
           must never be handed. */
        int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PROC, 0 };
        size_t need = 0;
        if (sysctl(mib, 4, NULL, &need, NULL, 0) || !need) {
            send_json(fd, "{\"ok\":false,\"platform\":\"ps4\",\"error\":\"the kernel would not "
                          "say how many processes there are\"}");
            return;
        }
        need += need / 8 + 8192;                 /* the list can grow between the two calls */
        char *buf = (char *)malloc(need);
        if (!buf) { send_json(fd, "{\"ok\":false,\"error\":\"out of memory\"}"); return; }
        if (sysctl(mib, 4, buf, &need, NULL, 0)) {
            free(buf);
            send_json(fd, "{\"ok\":false,\"platform\":\"ps4\",\"error\":\"the kernel would not "
                          "list the processes\"}");
            return;
        }

        /* sceKernelGetAppInfo is a libkernel export; 0x100 is far larger than either candidate
           layout, so the call cannot write past it whichever one is right. */
        int (*getappinfo)(pid_t, void *) = (int (*)(pid_t, void *))dlsym_any("sceKernelGetAppInfo");
        int (*bigapp)(void) = (int (*)(void))dlsym_any("sceSystemServiceGetAppIdOfBigApp");
        int fg = bigapp ? bigapp() : -1;

        char *out = (char *)malloc(64000);
        if (!out) { free(buf); send_json(fd, "{\"ok\":false,\"error\":\"out of memory\"}"); return; }
        int n = snprintf(out, 64000,
                         "{\"ok\":true,\"platform\":\"ps4\",\"foreground_app_id\":%d,"
                         "\"have_getappinfo\":%s,\"procs\":[", fg,
                         getappinfo ? "true" : "false");
        int first = 1, count = 0;
        for (char *p = buf; p < buf + need && count < 400; ) {
            struct kinfo_proc *ki = (struct kinfo_proc *)p;
            if (ki->ki_structsize <= 0 || p + ki->ki_structsize > buf + need) break;
            p += ki->ki_structsize;
            count++;

            unsigned char info[0x100];
            memset(info, 0, sizeof(info));
            int got = (getappinfo && !getappinfo(ki->ki_pid, info)) ? 1 : 0;
            unsigned int app_id = got ? *(unsigned int *)info : 0u;

            /* Both candidates, printed as text and nothing else. */
            char a12[16], a16[12];
            memset(a12, 0, sizeof(a12)); memset(a16, 0, sizeof(a16));
            for (int i = 0; i < 14; i++) { unsigned char c = info[12 + i]; a12[i] = (c >= 32 && c < 127) ? (char)c : 0; }
            for (int i = 0; i < 10; i++) { unsigned char c = info[16 + i]; a16[i] = (c >= 32 && c < 127) ? (char)c : 0; }

            if (n > 62000) break;
            n += snprintf(out + n, 64000 - n,
                          "%s{\"pid\":%d,\"comm\":\"%.19s\",\"app_id\":%u,\"info\":%s,"
                          "\"tid_at12\":\"%.14s\",\"tid_at16\":\"%.10s\"}",
                          first ? "" : ",", (int)ki->ki_pid, ki->ki_comm, app_id,
                          got ? "true" : "false", a12, a16);
            first = 0;
        }
        snprintf(out + n, 64000 - n, "],\"count\":%d}", count);
        send_json(fd, out);
        free(out);
        free(buf);
        return;
    }
    /* ---- CHEATS AND PATCHES, answered for real ------------------------------------------
     * The engine is ps5-app/onconsole/server.c's, copied into cheat_core.h and kept in sync by
     * tools/ps4_sync_cheat_core.py. Memory is reached through the in-game agent - see the client
     * above it. When no game is running (or the agent is not in the one that is), everything here
     * still LISTS; only toggling needs the agent, which is exactly how the PS5 panel behaves with
     * a game closed.
     */
    if (!strcmp(path, "/api/cheat/list")) {
        /* /api/cheat/list?file=<path>[&pid=&base=]  -> the mods inside one cheat file.
           THE ROUTE THE MODS PANEL IS BUILT FROM. The companion composes its answer from find +
           list + patches; without this one the panel reported "no cheats" for every PS4 title
           while the console itself listed them perfectly. */
        char file[600] = {0};
        if (!qparam(rawpath, "file", file, sizeof(file)) || !file[0]) {
            send_json(fd, "{\"ok\":false,\"error\":\"need file\"}"); return;
        }
        char lp[16] = {0}, lb[32] = {0};
        qparam(rawpath, "pid", lp, sizeof(lp));
        qparam(rawpath, "base", lb, sizeof(lb));
        int lpid = lp[0] ? atoi(lp) : 0;
        /* WHAT THE CALLER SAID, THEN WHAT THE AGENT MEASURED, THEN the PS4's no-ASLR load address -
           which is what every offset in our library is relative to when a game does load there. It
           used to jump straight to that address, which quietly turned "I do not know this game's
           base" into "this game is at 0x400000". See agent_image_base(). */
        intptr_t lbase = lb[0] ? (intptr_t)strtoull(lb, NULL, 0) : 0;
        if (!lbase && lpid) lbase = agent_image_base();
        if (!lbase) lbase = (intptr_t)PATCH_NO_ASLR;
        int non_json = 0;
        char *json = cheat_load_doc(file, &non_json);
        if (!json) { send_json(fd, "{\"ok\":false,\"error\":\"cannot read file\"}"); return; }
        char title[160] = {0}, id[32] = {0}, ver[32] = {0}, proc[64] = {0};
        json_str_after(json, "name", title, sizeof(title));
        json_str_after(json, "id", id, sizeof(id));
        json_str_after(json, "version", ver, sizeof(ver));
        json_str_after(json, "process", proc, sizeof(proc));
        const char *fmt = path_ext_is(file, ".shn") ? "shn"
                        : path_ext_is(file, ".mc4") ? "mc4" : "json";
        cheat_entry_t *ents = (cheat_entry_t *)malloc(CHEAT_ENTS_BYTES);
        size_t OUTSZ = 65536;
        char *out = (char *)malloc(OUTSZ);
        if (!out || !ents) { free(out); free(ents); free(json); send_json(fd, "{\"ok\":false}"); return; }
        char et[200], ei[64], ev[64], ep[128];
        json_escape(title, et, sizeof(et)); json_escape(id, ei, sizeof(ei));
        json_escape(ver, ev, sizeof(ev));   json_escape(proc, ep, sizeof(ep));
        size_t len = 0;
        len += snprintf(out + len, OUTSZ - len,
                        "{\"ok\":true,\"title\":\"%s\",\"id\":\"%s\",\"version\":\"%s\","
                        "\"process\":\"%s\",\"format\":\"%s\",\"mods\":[", et, ei, ev, ep, fmt);
        const char *from = mods_array_start(json);
        for (int i = 0; from && i < CHEAT_MAX_MODS && len < OUTSZ - 1024; i++) {
            const char *end = NULL;
            const char *blk = next_mod_block(from, &end);
            if (!blk) break;
            from = end;
            char nm[240] = {0};
            json_str_after_lim(blk, end, "name", nm, sizeof(nm));   /* this block's name */
            int dropped = 0;
            int n = parse_mod_entries_ex(blk, end, ents, CHEAT_MAX_ENTRIES, &dropped);
            char esc2[500]; json_escape(nm, esc2, sizeof(esc2));
            const char *stt = (lpid > 0) ? cheat_mod_state_blk(json, blk, end, (pid_t)lpid, lbase,
                                                               non_json)
                                         : "unknown";
            len += snprintf(out + len, OUTSZ - len,
                            "%s{\"index\":%d,\"name\":\"%s\",\"entries\":%d,\"dropped\":%d,"
                            "\"state\":\"%s\",\"on\":%s}",
                            i ? "," : "", i, esc2, n, dropped, stt,
                            strcmp(stt, "on") == 0 ? "true" : "false");
        }
        char idbuf[24] = {0};
        snprintf(idbuf, sizeof(idbuf), "%s", id);
        char vers[600] = "[]";
        if (idbuf[0]) cheat_versions_json(idbuf, vers, sizeof(vers));
        /* A MASTER CODE CHANGES WHAT TURNING EVERYTHING OFF MEANS - see cheat_master_info. */
        int m_rem = 0, m_has = cheat_master_info(json, &m_rem);
        snprintf(out + len, OUTSZ - len, "],\"versions\":%s,\"master\":%s,\"master_removable\":%s}",
                 vers, m_has ? "true" : "false", m_rem ? "true" : "false");
        send_json(fd, out);
        free(out); free(ents); free(json);
        return;
    }
    if (!strcmp(path, "/api/patch/apply") || !strcmp(path, "/api/patch/revert")) {
        char tid[24] = {0}, ib[16] = {0}, fb[8] = {0}, db[8] = {0};
        if (!qparam(rawpath, "title", tid, sizeof(tid))) {
            send_json(fd, "{\"ok\":false,\"error\":\"need title\"}"); return;
        }
        qparam(rawpath, "index", ib, sizeof(ib));
        qparam(rawpath, "force", fb, sizeof(fb));
        qparam(rawpath, "dry", db, sizeof(db));
        char o[1400];
        ps4_patch_action_json(tid, ib[0] ? atoi(ib) : 0, fb[0] ? atoi(fb) : 0,
                              db[0] ? atoi(db) : 0,
                              !strcmp(path, "/api/patch/revert"), o, sizeof(o));
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/cheat/apply")) {
        /* /api/cheat/apply?file=&mod=&on=0|1&pid=&base=0x400000[&force=1][&name=] */
        char file[600] = {0}, mb[16] = {0}, ob[8] = {0}, pb[16] = {0}, bb[32] = {0},
             fb[8] = {0}, nm[160] = {0};
        if (!qparam(rawpath, "file", file, sizeof(file)) || !qparam(rawpath, "pid", pb, sizeof(pb))) {
            send_json(fd, "{\"ok\":false,\"error\":\"need file and pid\"}"); return;
        }
        qparam(rawpath, "mod", mb, sizeof(mb)); qparam(rawpath, "on", ob, sizeof(ob));
        qparam(rawpath, "base", bb, sizeof(bb)); qparam(rawpath, "force", fb, sizeof(fb));
        qparam(rawpath, "name", nm, sizeof(nm));
        /* &check=1 RUNS THE WHOLE DECISION AND WRITES NOTHING - see cheat_apply_blk's check_only. */
        char ckb[8] = {0};
        qparam(rawpath, "check", ckb, sizeof(ckb));
        int check_only = ckb[0] ? atoi(ckb) : 0;
        int idx = mb[0] ? atoi(mb) : 0, want = ob[0] ? atoi(ob) : 1, force = fb[0] ? atoi(fb) : 0;
        pid_t pid = (pid_t)atoi(pb);
        /* Same order as /api/cheat/list, and for the same reason - see agent_image_base(). */
        intptr_t base = bb[0] ? (intptr_t)strtoull(bb, NULL, 0) : 0;
        if (!base) base = agent_image_base();
        if (!base) base = (intptr_t)PATCH_NO_ASLR;
        char detail[200] = {0};
        int rc = cheat_apply_mod(file, idx, want, pid, base, force, check_only,
                                 detail, sizeof(detail));
        char gtitle[24] = {0};
        running_title_id(gtitle, sizeof(gtitle));
        const char *what = nm[0] ? nm : "Cheat";
        /* NOTHING HAPPENED, SO NOTHING IS ANNOUNCED. A toast for a question is noise. */
        if (!check_only) cheat_result_toast(what, want, rc, detail, gtitle);
        char ed[300], out[1100];
        /* A SENTENCE FOR THE OWNER, alongside the numbers for us. Without it errText() in the page
           falls through to `detail` and toasts "entries=3 written=0 skipped=0 failed=3". It is left
           out entirely when there is nothing to explain, so a success carries no message at all. */
        char msg[420] = {0}, emsg[500];
        cheat_rc_message(rc, detail, want, msg, sizeof(msg));
        json_escape(detail, ed, sizeof(ed));
        json_escape(msg, emsg, sizeof(emsg));
        snprintf(out, sizeof(out),
                 "{\"ok\":%s,\"rc\":%d,\"mod\":%d,\"on\":%d,\"pid\":%d,\"base\":\"0x%llx\","
                 "\"detail\":\"%s\"%s%s%s}",
                 rc >= 0 ? "true" : "false", rc, idx, want, (int)pid,
                 (unsigned long long)base, ed,
                 msg[0] ? ",\"message\":\"" : "", msg[0] ? emsg : "", msg[0] ? "\"" : "");
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/mem/find/status")) {
        char out[2048];
        sig_status_json(out, sizeof(out));
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/mem/find/cancel")) {
        sig_cancel();
        send_json(fd, "{\"ok\":true,\"cancelled\":true}");
        return;
    }
    if (!strcmp(path, "/api/mem/find")) {
        /* THE SIGNATURE SEARCH. Read-only, one at a time, in its own thread - see sig_start. This is
           the primitive that porting a cheat by signature, the mask patch lines and finding an address
           from scratch all need, and none of them can exist without it.
           Offsets are IMAGE-RELATIVE, like a cheat file's. */
        char pt[200] = {0}, pb[16] = {0}, bb[32] = {0}, f1[24] = {0}, f2[24] = {0};
        if (!qparam(rawpath, "pattern", pt, sizeof(pt)) || !pt[0]) {
            send_json(fd, "{\"ok\":false,\"error\":\"need a pattern, e.g. pattern=488B05????????89\"}");
            return;
        }
        qparam(rawpath, "pid", pb, sizeof(pb));
        qparam(rawpath, "base", bb, sizeof(bb));
        qparam(rawpath, "from", f1, sizeof(f1));
        qparam(rawpath, "to", f2, sizeof(f2));
        pid_t spid = (pid_t)atoi(pb);
        intptr_t sbase = bb[0] ? (intptr_t)strtoull(bb, NULL, 0) : 0;
        long long sfrom = f1[0] ? strtoll(f1, NULL, 0) : 0;
        long long sto = f2[0] ? strtoll(f2, NULL, 0) : 0;
                /* WHAT "THE WHOLE MODULE" MEANS HERE. The agent measures its own base and size and reports
           both, so neither is guessed; the no-ASLR address is the last resort it always was. */
        if (!spid || !sbase) {
            char rtid[24] = {0};
            pid_t apid = 0; intptr_t abase = 0;
            if (running_game(rtid, sizeof(rtid), &apid, &abase) == 1) {
                if (!spid) spid = apid;
                if (!sbase) sbase = abase;
            }
        }
        if (!sbase) sbase = agent_image_base();
        if (!sbase) sbase = (intptr_t)PATCH_NO_ASLR;
        if (sto <= 0) {
            long long sz = agent_image_size();
            sto = sz > 0 ? sz : (long long)(32 << 20);
        }
        int rc = sig_start(pt, spid, sbase, sfrom, sto);
        const char *why = rc == 0 ? "" :
                          rc == -1 ? "a search is already running - read /api/mem/find/status" :
                          rc == -2 ? "that is not a usable signature: at least 4 bytes, 3 of them real" :
                          rc == -3 ? "that range is empty, or wider than a single search will sweep" :
                          rc == -5 ? "there is no game running to search" :
                                     "could not start the search thread";
        char o[420], ew[300];
        json_escape(why, ew, sizeof(ew));
        snprintf(o, sizeof(o),
                 "{\"ok\":%s,\"rc\":%d,\"pid\":%d,\"base\":\"0x%llx\",\"from\":%lld,\"to\":%lld,"
                 "\"span_guessed\":%s%s%s%s}",
                 rc == 0 ? "true" : "false", rc, (int)spid, (unsigned long long)sbase, sfrom, sto,
                 agent_image_size() > 0 ? "false" : "true",
                 why[0] ? ",\"error\":\"" : "", why[0] ? ew : "", why[0] ? "\"" : "");
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/mem/read")) {
        /* Read-only, and the one call that proves the in-game agent is working before any cheat
           is written. Same shape the PS5 answers with. */
        char pb[16] = {0}, ab[32] = {0}, lb[16] = {0};
        if (!qparam(rawpath, "pid", pb, sizeof(pb)) || !qparam(rawpath, "addr", ab, sizeof(ab))) {
            send_json(fd, "{\"ok\":false,\"error\":\"need pid and addr\"}"); return;
        }
        qparam(rawpath, "len", lb, sizeof(lb));
        int pid = atoi(pb);
        intptr_t addr = (intptr_t)strtoull(ab, NULL, 0);
        int len = lb[0] ? atoi(lb) : 16;
        if (len < 1) len = 1;
        if (len > 256) len = 256;
        unsigned char buf[256];
        int rc = mem_read((pid_t)pid, addr, buf, (size_t)len);
        char hex[520]; hex[0] = 0;
        if (rc == 0) for (int i = 0; i < len; i++) snprintf(hex + i * 2, sizeof(hex) - i * 2, "%02X", buf[i]);
        char out[700];
        snprintf(out, sizeof(out),
                 "{\"ok\":%s,\"rc\":%d,\"pid\":%d,\"addr\":\"0x%llx\",\"len\":%d,\"hex\":\"%s\"}",
                 rc == 0 ? "true" : "false", rc, pid, (unsigned long long)addr, len, hex);
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/mem/write")) {
        /* /api/mem/write?pid=&addr=&hex=[&expect=]
           THE EXPECT GATE IS THE WHOLE POINT, and it is the same one the cheat engine uses: write
           only if what is there now is what the caller says it should be. Without it this is a
           hand-loaded gun pointed at a running game. `expect` is optional only because the PS5's
           is; a caller that omits it is saying it has already read the bytes itself. */
        char pb[16] = {0}, ab[32] = {0}, hb[600] = {0}, eb[600] = {0};
        if (!qparam(rawpath, "pid", pb, sizeof(pb)) || !qparam(rawpath, "addr", ab, sizeof(ab)) ||
            !qparam(rawpath, "hex", hb, sizeof(hb))) {
            send_json(fd, "{\"ok\":false,\"error\":\"need pid, addr and hex\"}"); return;
        }
        qparam(rawpath, "expect", eb, sizeof(eb));
        unsigned char want[256], expect[256], cur[256];
        int wl = hex2bytes(hb, want, sizeof(want));
        if (wl <= 0) { send_json(fd, "{\"ok\":false,\"error\":\"bad hex\"}"); return; }
        int el = eb[0] ? hex2bytes(eb, expect, sizeof(expect)) : 0;
        if (eb[0] && el != wl) {
            send_json(fd, "{\"ok\":false,\"error\":\"expect and hex are different lengths\"}");
            return;
        }
        pid_t pid = (pid_t)atoi(pb);
        intptr_t addr = (intptr_t)strtoull(ab, NULL, 0);
        if (!ADDR_OK(addr)) { send_json(fd, "{\"ok\":false,\"error\":\"address out of range\"}"); return; }
        if (el > 0) {
            if (mem_read(pid, addr, cur, (size_t)el) != 0) {
                send_json(fd, "{\"ok\":false,\"error\":\"cannot read that address\"}"); return;
            }
            if (memcmp(cur, expect, (size_t)el) != 0) {
                char gh[520]; gh[0] = 0;
                for (int i = 0; i < el; i++) snprintf(gh + i * 2, sizeof(gh) - i * 2, "%02X", cur[i]);
                char o[800];
                snprintf(o, sizeof(o),
                         "{\"ok\":false,\"error\":\"expect_mismatch\",\"addr\":\"0x%llx\","
                         "\"found\":\"%s\",\"message\":\"Nothing was written - that address "
                         "does not hold the bytes you expected.\"}",
                         (unsigned long long)addr, gh);
                send_json(fd, o);
                return;
            }
        }
        int rc = mem_write(pid, addr, want, (size_t)wl);
        char o[400];
        snprintf(o, sizeof(o),
                 "{\"ok\":%s,\"rc\":%d,\"pid\":%d,\"addr\":\"0x%llx\",\"len\":%d,"
                 "\"gated\":%s}",
                 rc == 0 ? "true" : "false", rc, (int)pid, (unsigned long long)addr, wl,
                 el > 0 ? "true" : "false");
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/cheat/rescan") || !strcmp(path, "/api/cheats/rescan")) {
        /* The Settings panel's Rescan button, and the thing that makes an FTP drop useful. It used
           to hit the "not implemented on the PS4 yet" catch-all below. */
        mkdir(CHEAT_ROOT, 0777);
        mkdir(CHEAT_JSON_DIR, 0777);
        mkdir(CHEAT_SHN_DIR, 0777);
        mkdir(CHEAT_MC4_DIR, 0777);
        mkdir(CHEAT_PATCH_DIR, 0777);
        mkdir(CHEAT_INBOX_DIR, 0777);
        /* ...AND WHAT IT LEFT WHERE IT WAS, because it is no cheat file (4.0.0, CONTRACT B4): the
           shared intake counts every file its sniff declines, and cheat_intake_dir(NULL, ...) hands the
           count over and starts it again - asked once before the intake (whatever the boot's intake
           left there is not this press's) and once after, exactly as the PS5 does, with no other
           intake in between (p4_cheat_rescan holds g_cheat_intake_lock across all three). */
        int not_cheat = 0;
        int filed = p4_cheat_rescan(&not_cheat);
        titles_cache_drop();
        /* NEW CHEAT FILES CAN CHANGE WHO SHOULD BE ARMED - a title that had nothing a moment ago may
           have something now. Writes nothing when the answer is unchanged. */
        if (filed > 0) (void)agent_autoarm_reconcile();
        char o[400];
        snprintf(o, sizeof(o),
                 "{\"ok\":true,\"platform\":\"ps4\",\"filed\":%d,\"not_cheat\":%d,\"drop_here\":\"%s\"}",
                 filed, not_cheat, CHEAT_INBOX_DIR);
        send_json(fd, o);
        notify_cheats_filed(filed);
        return;
    }
    if (!strcmp(path, "/api/cheat/library")) {
        /* How many of each kind are on this console - the one honest answer to "did my FTP copy
           actually land". The claim that the panel shows this in Settings has been removed: nothing
           in web/index.html fetches any library count, so it was describing UI that does not exist. */
        int nj = count_dir(CHEAT_JSON_DIR), nh = count_dir(CHEAT_SHN_DIR);
        int nm = count_dir(CHEAT_MC4_DIR), np = count_dir(CHEAT_PATCH_DIR);
        /* DERIVED, not asserted. "ready" was a literal, so a console with an entirely empty library
           reported the same status as a full one. Modelled on the PS5's g_lib_status. */
        const char *lib_status = (nj + nh + nm + np) ? "ready" : "empty";
        char o[700];
        snprintf(o, sizeof(o),
                 "{\"ok\":true,\"platform\":\"ps4\",\"status\":\"%s\",\"json\":%d,"
                 "\"shn\":%d,\"mc4\":%d,\"patches\":%d,\"total\":%d,\"root\":\"%s\","
                 "\"drop_here\":\"%s\",\"shipped\":false}",
                 lib_status, nj, nh, nm, np, nj + nh + nm + np, CHEAT_ROOT, CHEAT_INBOX_DIR);
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/cheat/running")) {
        /* Same shape the PS5 answers with, and the same keys the companion reads - see the note
           in tools about the one field that differs and why.

           THE TITLE DOES NOT DEPEND ON THE HELPER. running_title_id() asks the console (foreground
           app id, then a process walk) and is right whether or not our agent is in the game. The
           pid and base DO depend on it, because only code inside the process can report them, so
           they come back zero when the helper is not there and `can_cheat` says so plainly. */
        char tid[24] = {0};
        running_title_id(tid, sizeof(tid));
        if (!tid[0]) {
            send_json(fd, "{\"ok\":true,\"running\":false,\"platform\":\"ps4\"}");
            return;
        }

        /* The pid and image base come from the in-game agent, which only exists once the game has
           loaded it. When it is there, can_cheat is true and cheats can be toggled; when it is not,
           listing still works and can_cheat is false with `why` naming the reason the panel can
           act on. */
        pid_t pid = 0;
        intptr_t base = 0;
        char info[512];
        char agent_tid[16] = {0};
        int agrees = 1;
        int have_agent = (agent_info(info, sizeof(info)) == 0);
        if (have_agent) {
            const char *b = strstr(info, "\"base\":\"0x");
            const char *p = strstr(info, "\"pid\":");
            if (b) base = (intptr_t)strtoull(b + 10, NULL, 16);
            if (p) pid  = (pid_t)strtol(p + 6, NULL, 10);

            /* THIS ROUTE DID NOT COMPARE, and it is the one the panel decides can_cheat from. It
               took the title from the console and the pid and base from the agent and never asked
               whether they describe the same game - so an agent still answering from a game the
               owner has just closed would have reported the NEW title as ready to cheat, with the
               OLD game's pid and base. The first toggle then writes into whatever still holds that
               pid. running_game already refuses this; the route that gates the button did not.

               The reason reported stays "helper_not_loaded" rather than a new value: for the title
               being asked about, that is literally true - our helper is not in THAT game - and it
               keeps the panel's existing wording honest without inventing a state the UI has no
               sentence for. agent_title is added alongside so the disagreement is still visible to
               anyone reading the route. */
            if (agent_title_agrees(info, tid, agent_tid, sizeof(agent_tid)) == 0) {
                agrees = 0;
                have_agent = 0;
                pid = 0;
                base = 0;
            }
        }

        char ver[48] = {0};   /* 48: see the note on iver below - a version is a filename key */
        qparam(rawpath, "version", ver, sizeof(ver));
        if (!ver[0]) installed_ver_for(tid, ver, sizeof(ver));
        char pick[600]; const char *why = "none";
        int exact = cheat_pick_file(tid, ver, pick, sizeof(pick), &why);
        /* Why can't a cheat be written, if it can't: helper not loaded into this game yet, or an
           agent that answered without an image base. Empty when everything is ready. */
        const char *blocked = have_agent ? (base ? "" : "no_base") : "helper_not_loaded";
        char ef[700], o[1300], eat[40];
        json_escape(pick, ef, sizeof(ef));
        json_escape(agent_tid, eat, sizeof(eat));
        snprintf(o, sizeof(o),
                 "{\"ok\":true,\"running\":true,\"platform\":\"ps4\",\"title_id\":\"%s\","
                 "\"pid\":%d,\"base\":\"0x%llx\",\"cheat_file\":\"%s\",\"match\":\"%s\","
                 "\"exact\":%s,\"can_cheat\":%s,\"helper\":%s,\"why\":\"%s\","
                 "\"agent_title\":\"%s\",\"titles_agree\":%s}",
                 tid, (int)pid, (unsigned long long)base, ef, why,
                 exact ? "true" : "false",
                 (have_agent && base) ? "true" : "false",
                 have_agent ? "true" : "false", blocked,
                 eat, agrees ? "true" : "false");
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/engine/agent")) {
        /* The real state of the load-safe agent, read from the console. `agent_present` is the one
           that matters most: it is true only when the agent's socket answers, i.e. it is actually
           inside a running game and ready. `installed` = the file is on the console; `listed`/
           `enabled` = named in plugins.ini ([default] or a per-title section). */
        char info[512];
        int rc = agent_info(info, sizeof(info));
        char rt[24] = {0};
        running_title_id(rt, sizeof(rt));
        struct stat pst;
        int installed = (stat(PMS_AGENT_PRX, &pst) == 0 && pst.st_size > 0);
        /* WHICH SECTIONS ARM IT, not just whether something does. A per-title arm and an
           every-game arm have very different blast radii, and "enabled":true said nothing about
           which one is in force - so the one instrument for "is this module wired into a game"
           could not answer the question anybody actually asks of it. */
        agent_arm_t arm;
        agent_scan_arm(&arm);
        int en = (arm.armed_default || arm.armed_titles) ? 1 : (arm.listed ? 0 : -1);
        char armt[200];
        json_escape(arm.titles, armt, sizeof(armt));
        int aa = autoarm_enabled();
        char o[1300];
        snprintf(o, sizeof(o),
                 "{\"ok\":true,\"platform\":\"ps4\",\"agent_present\":%s,\"rc\":%d,"
                 "\"installed\":%s,\"enabled\":%s,\"listed\":%s,\"running_title\":\"%s\","
                 "\"armed_default\":%s,\"armed_titles\":%d,\"armed_for\":\"%s\","
                 "\"autoarm\":%s,"
                 "\"port\":%d,\"info\":%s,\"plugin\":\"%s\",\"config\":\"%s\"}",
                 rc == 0 ? "true" : "false", rc,
                 installed ? "true" : "false",
                 en == 1 ? "true" : "false",
                 en >= 0 ? "true" : "false",
                 rt,
                 arm.armed_default ? "true" : "false", arm.armed_titles, armt,
                 aa ? "true" : "false",
                 AGENT_PORT,
                 (rc == 0 && info[0] == '{') ? info : "null",
                 PMS_AGENT_PRX, GH_PLUGINS_INI);
        send_json(fd, o);
        return;
    }
    if (!strncmp(path, "/api/mods/", 10)) {
        const char *rest = path + 10;
        char tid[24] = {0};
        size_t ti = 0;
        while (rest[ti] && rest[ti] != '/' && ti < sizeof(tid) - 1) { tid[ti] = rest[ti]; ti++; }
        tid[ti] = 0;
        for (char *c = tid; *c; c++) {
            if (!((*c >= 'A' && *c <= 'Z') || (*c >= 'a' && *c <= 'z') ||
                  (*c >= '0' && *c <= '9') || *c == '-' || *c == '_')) { *c = 0; break; }
        }
        if (!tid[0]) { send_json(fd, "{\"ok\":false,\"reachable\":true,\"error\":\"bad title\"}"); return; }

        /* TWO VARIABLES, AND THE DISTINCTION IS LOAD-BEARING. `iver` is what is actually installed
           on this console: it feeds installed_version, the compatible test and patches_json, and none
           of those may report what the caller ASKED for as though it were a fact about the console.
           `pver` is the version the panel's picker selected, and all it does is choose which cheat
           file to read. Collapsing the two is exactly how /api/cheat/find came to report a requested
           version as the installed one. */
        char iver[48] = {0};
        installed_ver_for(tid, iver, sizeof(iver));
        char pver[48] = {0};
        if (!qparam(rawpath, "version", pver, sizeof(pver))) pver[0] = 0;

        /* ?state=1 - just the live on/off of each mod, which is the refresh the panel fires after
           every toggle. The page has always sent it and this console has always ignored it,
           composing the entire document (patches, the version list, more file reads) to answer a
           question about a handful of booleans. */
        char stq[8] = {0};
        int state_only = (qparam(rawpath, "state", stq, sizeof(stq)) && stq[0] && stq[0] != '0');

        char pick[600]; const char *why = "none";
        int exact = cheat_pick_file(tid, pver[0] ? pver : iver, pick, sizeof(pick), &why);
        /* A picked version the library has no file for is refused, not silently served from a
           neighbour: the caller is about to apply a mod by its index into what it was shown. */
        if (pver[0] && !exact) {
            char ev[110], o[600];
            json_escape(pver, ev, sizeof(ev));
            snprintf(o, sizeof(o),
                     "{\"ok\":false,\"reachable\":true,\"platform\":\"ps4\",\"title_id\":\"%s\","
                     "\"installed_version\":\"%s\",\"selected_version\":\"%s\","
                     "\"error\":\"no_cheat_file_for_version\",\"mods\":[],\"patches\":[],"
                     "\"candidates\":[]}", tid, iver, ev);
            send_json(fd, o);
            return;
        }
        if (!pick[0]) {
            /* No cheat file is not the same as nothing to show: a title can have game patches and
               no cheats at all, and returning an empty patches[] here hid them completely. */
            size_t PSZ = 32768;
            char *pj = (char *)malloc(PSZ);
            if (pj) patches_json(tid, iver, pj, PSZ);
            int has_patch = pj && pj[0] == '[' && pj[1] != ']';
            size_t OSZ = PSZ + 400;
            char *o = (char *)malloc(OSZ);
            if (!o) { free(pj); send_json(fd, "{\"ok\":false,\"reachable\":true}"); return; }
            snprintf(o, OSZ,
                     "{\"ok\":%s,\"reachable\":true,\"engine\":\"mutant\",\"platform\":\"ps4\","
                     "\"error\":\"%s\",\"title_id\":\"%s\",\"installed_version\":\"%s\","
                     "\"selected_version\":\"%s\","
                     "\"mods\":[],\"patches\":%s,\"candidates\":[]}",
                     has_patch ? "true" : "false",
                     has_patch ? "" : "no_local_cheat_found",
                     tid, iver, pver, pj ? pj : "[]");
            send_json(fd, o);
            free(o); free(pj);
            return;
        }

        char rtid[24] = {0};
        pid_t rpid = 0; intptr_t rbase = 0;
        int live = (running_game(rtid, sizeof(rtid), &rpid, &rbase) == 0 && !strcmp(rtid, tid));

        /* IS THE HELPER ALREADY SET UP FOR THIS TITLE? The panel cannot tell "you need to switch it
           on" from "it is on and will load when you start the game" without this, so it offered a
           button for something the app had already done. */
        int hv_autoarm = autoarm_enabled();
        int hv_armed = 0;
        {
            agent_arm_t aa;
            agent_scan_arm(&aa);
            if (aa.armed_default) hv_armed = 1;
            else if (aa.titles[0]) {
                const char *p2 = aa.titles;
                size_t tl = strlen(tid);
                while (*p2 && !hv_armed) {
                    const char *e2 = strchr(p2, ',');
                    size_t seg = e2 ? (size_t)(e2 - p2) : strlen(p2);
                    if (seg == tl && !strncmp(p2, tid, tl)) hv_armed = 1;
                    p2 = e2 ? e2 + 1 : p2 + seg;
                }
            }
        }

        int non_json = 0;
        char *doc = cheat_load_doc(pick, &non_json);
        if (!doc) { send_json(fd, "{\"ok\":false,\"reachable\":true,\"error\":\"cannot read cheat file\"}"); return; }
        char fver[32] = {0};
        json_str_after(doc, "version", fver, sizeof(fver));
        const char *fmt = path_ext_is(pick, ".shn") ? "shn"
                        : path_ext_is(pick, ".mc4") ? "mc4" : "json";
        /* COMPATIBLE WITH WHAT IS INSTALLED - not with what was asked for. `exact` is exact against
           the version in the REQUEST, so including it here meant that deliberately picking another
           version reported compatible:true and the panel painted it green with "matched", hiding the
           mismatch note entirely. The question this field answers is whether the cheat file suits the
           game on the console, and only iver can answer that. */
        int compatible = (!iver[0]) || (fver[0] && !strcmp(fver, iver));
        const char *reason = why;
        if (!iver[0] && !strcmp(why, "other version")) reason = "installed version unknown";

        cheat_entry_t *ents = (cheat_entry_t *)malloc(CHEAT_ENTS_BYTES);
        size_t OUTSZ = 65536;
        char *out = (char *)malloc(OUTSZ);
        if (!out || !ents) { free(out); free(ents); free(doc); send_json(fd, "{\"ok\":false}"); return; }
        const char *bn = strrchr(pick, '/');
        bn = bn ? bn + 1 : pick;
        char ep[700], eb[220];
        json_escape(pick, ep, sizeof(ep));
        json_escape(bn, eb, sizeof(eb));
        size_t len = 0;
        len += snprintf(out + len, OUTSZ - len,
            "{\"ok\":true,\"reachable\":true,\"engine\":\"mutant\",\"platform\":\"ps4\","
            "\"title_id\":\"%s\","
            "\"installed_version\":\"%s\",\"selected_version\":\"%s\","
            "\"file_version\":\"%s\",\"file\":\"%s\","
            "\"path\":\"%s\",\"format\":\"%s\",\"compatible\":%s,\"reason\":\"%s\","
            "\"running\":%s,\"pid\":%d,\"base\":\"0x%llx\","
            "\"helper_autoarm\":%s,\"helper_armed\":%s,\"mods\":[",
            tid, iver, pver, fver, eb, ep, fmt, compatible ? "true" : "false", reason,
            live ? "true" : "false", live ? (int)rpid : 0,
            (unsigned long long)(live ? rbase : 0),
            hv_autoarm ? "true" : "false", hv_armed ? "true" : "false");
        const char *from = mods_array_start(doc);
        for (int i = 0; from && i < CHEAT_MAX_MODS && len < OUTSZ - 1024; i++) {
            const char *end = NULL;
            const char *blk = next_mod_block(from, &end);
            if (!blk) break;
            from = end;
            char nm[240] = {0};
            json_str_after_lim(blk, end, "name", nm, sizeof(nm));   /* this block's name */
            int dropped = 0;
            int n = parse_mod_entries_ex(blk, end, ents, CHEAT_MAX_ENTRIES, &dropped);
            char en[500]; json_escape(nm, en, sizeof(en));
            const char *stt = live ? cheat_mod_state_blk(doc, blk, end, rpid, rbase, non_json)
                                   : "unknown";
            len += snprintf(out + len, OUTSZ - len,
                "%s{\"index\":%d,\"name\":\"%s\",\"entries\":%d,\"dropped\":%d,\"state\":\"%s\","
                "\"on\":%s,\"conflict\":%s,\"can_toggle\":%s,\"conflicts_with\":[]}",
                i ? "," : "", i, en, n, dropped, stt,
                !strcmp(stt, "on") ? "true" : "false",
                !strcmp(stt, "partial") ? "true" : "false",
                live ? "true" : "false");
        }
        /* INITIALISED, because state_only skips the call that fills it and this is formatted with
           %s straight into the reply - uninitialised stack there would put garbage inside "versions"
           and JSON.parse would throw, blanking the panel. */
        char vers[600] = "[]";
        char *pj = NULL;
        if (!state_only) {
            cheat_versions_json(tid, vers, sizeof(vers));
            size_t left = (len + 800 < OUTSZ) ? (OUTSZ - len - 800) : 0;
            size_t PSZ = left > 24576 ? 24576 : left;
            pj = (PSZ > 64) ? (char *)malloc(PSZ) : NULL;
            if (pj) patches_json(tid, iver, pj, PSZ);
        }
        int mm_rem = 0, mm_has = cheat_master_info(doc, &mm_rem);   /* see cheat_master_info */
        snprintf(out + len, OUTSZ - len,
                 "],\"patches\":%s,\"candidates\":[],\"master\":%s,\"master_removable\":%s,"
                 "\"versions\":%s}",
                 pj ? pj : "[]", mm_has ? "true" : "false", mm_rem ? "true" : "false", vers);
        send_json(fd, out);
        free(pj); free(out); free(ents); free(doc);
        return;
    }
    if (!strcmp(path, "/api/cheat/paths") || !strcmp(path, "/api/cheats/paths")) {
        /* NO ADDRESS FOR AN FTP THAT IS NOT THERE (3.99.4). This printed ftp://<ip>:0 whenever no
           FTP was running - an address to type that leads nowhere. "" says "none", which the page
           can word; ftp_port stays 0 as it always was. One probe, not two: the two calls could
           disagree if FTP came up between them. */
        int fport = ftp_live_port();
        char fu[64] = "";
        if (fport) snprintf(fu, sizeof(fu), "ftp://%s:%d", lan_ip_str(), fport);
        char o[1100];
        snprintf(o, sizeof(o),
                 "{\"ok\":true,\"platform\":\"ps4\",\"ftp\":\"%s\",\"ftp_port\":%d,"
                 "\"drop_here\":\"%s\",\"json\":\"%s\",\"shn\":\"%s\",\"mc4\":\"%s\","
                 "\"patches\":\"%s\"}",
                 fu, fport, CHEAT_INBOX_DIR,
                 CHEAT_JSON_DIR, CHEAT_SHN_DIR, CHEAT_MC4_DIR, CHEAT_PATCH_DIR);
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/cheat/find")) {
        char tid[24] = {0};
        qparam(rawpath, "title", tid, sizeof(tid));
        if (!tid[0]) { send_json(fd, "{\"ok\":false,\"error\":\"title required\"}"); return; }
        /* &version= IS HONOURED, and this route used to ignore it completely.
           A title often carries one cheat file per game version and they are NOT equal - Dark
           Souls II has 1 mod in its 01.00 file and 7 in its 01.02 one. The panel's version picker
           asks for a specific version; reading only the INSTALLED version here meant it always got
           the same file back, with `match` cheerfully reporting "exact version", so picking 01.02
           silently did nothing. The PS5's twin has always accepted this parameter. */
        /* TWO VARIABLES. `real` is what this console has installed; `iver` is the version to look
           the file up by, which is the request's when it names one. They were ONE variable, so asking
           for a version made the route report that version as installed - the request echoed back as
           a fact about the console, which is the kind of answer that makes a panel agree with itself
           and be wrong. */
        char real[48] = {0};
        installed_ver_for(tid, real, sizeof(real));
        char iver[48] = {0};
        if (!qparam(rawpath, "version", iver, sizeof(iver)) || !iver[0])
            snprintf(iver, sizeof(iver), "%s", real);
        char pick[600]; const char *why = "none";
        /* `match` and `exact`, not `reason`. The companion reads THOSE two by name to decide
           whether a file really fits the installed version (companion/server.py's mods handler);
           with a differently named key every PS4 answer read as "no reason given" and every cheat
           file looked like a guess. */
        int exact = cheat_pick_file(tid, iver, pick, sizeof(pick), &why);
        char ep[700], er[110], ei[110];
        json_escape(pick, ep, sizeof(ep));
        json_escape(real, er, sizeof(er));
        json_escape(iver, ei, sizeof(ei));
        char o[1000];
        snprintf(o, sizeof(o),
                 "{\"ok\":%s,\"platform\":\"ps4\",\"title_id\":\"%s\",\"installed_version\":\"%s\","
                 "\"asked_version\":\"%s\",\"cheat_file\":\"%s\",\"match\":\"%s\","
                 "\"reason\":\"%s\",\"exact\":%s}",
                 pick[0] ? "true" : "false", tid, er, ei, ep, why, why,
                 exact ? "true" : "false");
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/patch/list")) {
        char tid[24] = {0};
        qparam(rawpath, "title", tid, sizeof(tid));
        if (!tid[0]) { send_json(fd, "{\"ok\":false,\"error\":\"title required\"}"); return; }
        /* &version= IS HONOURED. The companion has always sent the installed version it read
           from its own library, and ignoring it meant the compatible flag on every row was decided
           against whatever this console happened to think - which for a title whose APP_VER it
           cannot read is nothing at all. */
        /* Same split as /api/cheat/find above: what is installed, and what to evaluate against. */
        char real[48] = {0};
        installed_ver_for(tid, real, sizeof(real));
        char iver[48] = {0};
        if (!qparam(rawpath, "version", iver, sizeof(iver)) || !iver[0])
            snprintf(iver, sizeof(iver), "%s", real);
        char pfile[600] = {0};
        int havefile = (patch_file_for(tid, pfile, sizeof(pfile)) == 0);
        size_t PSZ = 32768;
        char *pj = (char *)malloc(PSZ);
        if (!pj) { send_json(fd, "{\"ok\":false,\"error\":\"out of memory\"}"); return; }
        patches_json(tid, iver, pj, PSZ);
        size_t OSZ = PSZ + 1200;
        char *o = (char *)malloc(OSZ);
        if (!o) { free(pj); send_json(fd, "{\"ok\":false}"); return; }
        char ef[700];
        json_escape(pfile, ef, sizeof(ef));
        /* ok REFLECTS WHETHER THERE IS A FILE. It was hardcoded true, so "this title has no game
           patches" and "here are its game patches" were the same answer with a different array. */
        char er2[110], ei2[110];
        json_escape(real, er2, sizeof(er2));
        json_escape(iver, ei2, sizeof(ei2));
        snprintf(o, OSZ, "{\"ok\":%s,\"platform\":\"ps4\",\"title_id\":\"%s\","
                 "\"installed_version\":\"%s\",\"asked_version\":\"%s\",\"file\":\"%s\","
                 "\"patches\":%s}",
                 havefile ? "true" : "false", tid, er2, ei2, ef, pj);
        send_json(fd, o);
        free(o); free(pj);
        return;
    }
    /* Whatever is left in these families is genuinely not implemented here yet, and says so
       rather than falling through to the bare {} an unknown /api/ path returns - which reads as
       "nothing to report" instead of "this console does not do that". */
    if (!strncmp(path, "/api/cheat", 10) || !strncmp(path, "/api/mods", 9) ||
        !strncmp(path, "/api/patch", 10) || !strncmp(path, "/api/mem", 8)) {
        send_json(fd, "{\"ok\":false,\"unsupported\":true,\"platform\":\"ps4\","
                      "\"error\":\"This particular cheat route is not implemented on the PS4 yet\"}");
        return;
    }
    if (!strcmp(path, "/api/move") || !strcmp(path, "/api/move/status") ||
        !strcmp(path, "/api/game/delete-backup") || !strcmp(path, "/api/game/delete")) {
        /* These act on a mounted backup container, which is a PS5 arrangement. A PS4 game is
           installed or it is not there, so there is nothing here to move or unmount. */
        send_json(fd, "{\"ok\":false,\"unsupported\":true,\"platform\":\"ps4\","
                      "\"error\":\"Game backups are a PS5 feature - a PS4 game is installed "
                      "or it is not there\"}");
        return;
    }
    if (!strcmp(path, "/api/payloads/autostart")) {
        send_json(fd, "{\"ok\":false,\"unsupported\":true,\"platform\":\"ps4\","
                      "\"error\":\"Starting homebrew automatically is a PS5 feature\"}");
        return;
    }
    if (!strcmp(path, "/api/rest/prepare")) {
        /* On the PS5 this stops the payloads that crash the console on wake. The PS4 shop starts
           nothing and manages nothing, so there is genuinely nothing to stop - but the second
           sentence is worth saying, because it was measured: after a suspend and resume this
           console came back with the shop gone. */
        send_json(fd, "{\"ok\":true,\"platform\":\"ps4\",\"stopped\":[],\"survived\":[],"
                      "\"message\":\"Nothing of ours has to be stopped on the PS4 before rest "
                      "mode. The shop has to be loaded again after the console wakes.\"}");
        return;
    }
    /* ---------------------------------------------------- Payloads & Homebrews ---------------
     * The same two endpoints the PS5 answers, for the same reason: the catalogue is a static file
     * this ELF already carries, so the page reads that and this end answers only what is true right
     * now. Installing a seeded homebrew needs no route of its own - /api/install already takes a
     * path on this console.
     *
     * WHAT IS DIFFERENT HERE. There is no Payload Manager to ask which processes exist, so "is it
     * running" can only be a port that answered - and :9090 can never be one of those ports. A
     * payload with nothing to listen on therefore reports nothing, and the panel says so. */
    if (!strcmp(path, "/api/payloads")) { p4_payloads_route(fd, rawpath); return; }
    if (!strcmp(path, "/api/net/init")) {
        /* A PROBE, NOT A FEATURE, and gated for the same reason the PS5's /api/net/https is: it is
           the first thing in this project to call sceSysmoduleLoadModuleInternal, and the whole
           point of it is to answer one question before any user-facing lane depends on it. */
        struct stat ds;
        if (stat(SHOP_DATA_DIR "/allow-diagnostics", &ds) != 0) {
            send_status(fd, "403 Forbidden", "application/json",
                        "{\"ok\":false,\"error\":\"create "
                        "/data/pkg-mutant-shop/allow-diagnostics first\"}");
            return;
        }
        /* Startup has already run it; this reports what happened. `ran_now` is therefore false
           on a healthy build, and true only on one where the startup call did not happen. */
        int ran = p4_net_bring_up();
        char el[320], o[520];
        json_escape(g_net_up_log, el, sizeof(el));
        snprintf(o, sizeof(o), "{\"ok\":true,\"ran_now\":%s,\"codes\":\"%s\"}",
                 ran ? "true" : "false", el);
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/payloads/upstream")) {
        /* What ONE project has released, and where this console can get the bytes. Read-only and
           instant: the GitHub call happens on the worker thread in github_lane.h, so a project
           this console has not asked about yet answers {"ok":true,"pending":true} and the page
           polls. See the note on the PS5's copy of this route - both answer the same shape, and
           the page does not ask which console it is talking to. */
        char repo[160] = {0}, fb[8] = {0};
        qparam(rawpath, "repo", repo, sizeof(repo));
        int force = qparam(rawpath, "force", fb, sizeof(fb)) ? atoi(fb) : 0;
        int ok_repo = repo[0] && strchr(repo, '/') && !strstr(repo, "..") &&
                      !strchr(repo, '?') && !strchr(repo, '#') && !strchr(repo, ' ') &&
                      !strchr(repo, '&');
        if (!ok_repo) {
            send_json(fd, "{\"ok\":false,\"error\":\"no project was named\"}");
            return;
        }
        upstream_t snap;
        int fresh;
        memset(&snap, 0, sizeof(snap));
        pthread_mutex_lock(&g_up_lock);
        upstream_t *e = up_find(repo);
        long long now = (long long)time(NULL);
        fresh = (e && e->at && (now - e->at) < UP_TTL_S && !force);
        if (fresh) {
            snap = *e;
        } else {
            /* A FORCED CHECK MUST ACTUALLY ASK. Clearing `fresh` here is not enough: the page
               polls for the answer WITHOUT force, so the next poll found this slot still inside
               its six hours and handed back the very answer the owner asked us to refresh.
               Zeroing the timestamp is what makes the poll wait for the new one. */
            if (force && e) e->at = 0;
            up_enqueue(repo);
        }
        int qn = g_up_qn;
        pthread_mutex_unlock(&g_up_lock);
        if (!fresh) {
            char o[200];
            snprintf(o, sizeof(o), "{\"ok\":true,\"pending\":true,\"queued\":%d}", qn);
            send_json(fd, o);
            return;
        }
        char et[260], ep[700], es[260], ee[420], er[340];
        char *o = (char *)malloc(12000);
        if (!o) { send_json(fd, "{\"ok\":false,\"error\":\"out of memory\"}"); return; }
        json_escape(snap.tag, et, sizeof(et));
        json_escape(snap.page, ep, sizeof(ep));
        json_escape(snap.stable_tag, es, sizeof(es));
        json_escape(snap.error, ee, sizeof(ee));
        json_escape(repo, er, sizeof(er));
        int n = snprintf(o, 12000,
                 "{\"ok\":%s,\"repo\":\"%s\",\"tag\":\"%s\",\"page\":\"%s\","
                 "\"published\":\"%s\",\"prerelease\":%s,\"stable_tag\":\"%s\","
                 /* A VERSION WITH NOTHING ATTACHED TO IT. ok is true and `assets` is empty, which
                    on its own is indistinguishable from a release whose files we could not read -
                    so the page is told which it is and says the right sentence. */
                 "\"tags_only\":%s,"
                 /* MORE FILES THAN THIS CONSOLE KEEPS (3.99.4). release_assets in the shared lane
                    now skips what no catalogue entry could pick before it takes a slot, and says
                    when pickable files were still left over - so the page can read that release
                    itself instead of answering "no file" about one it never saw. Same field as the
                    PS5's reply. */
                 "\"truncated\":%s,"
                 /* WHO ANSWERED (3.99.5, E7): a registered PC's own cache, or this console's read of
                    GitHub - the same field the PS5 sends. */
                 "\"via\":\"%s\","
                 "\"error\":\"%s\",\"age\":%lld,\"assets\":[",
                 snap.error[0] ? "false" : "true", er, et, ep, snap.published,
                 snap.prerelease ? "true" : "false", es,
                 snap.tags_only ? "true" : "false", snap.truncated ? "true" : "false",
                 snap.via_pc ? "pc" : "console", ee, now - snap.at);
        for (int i = 0; i < snap.na && n > 0 && n < 11000; i++) {
            char an[420], au[420];
            json_escape(snap.a[i].name, an, sizeof(an));
            json_escape(snap.a[i].url, au, sizeof(au));
            n += snprintf(o + n, (size_t)(12000 - n),
                          "%s{\"name\":\"%s\",\"url\":\"%s\",\"size\":%lld,\"digest\":\"%s\"}",
                          i ? "," : "", an, au, snap.a[i].size, snap.a[i].digest);
        }
        /* ...and what its notes link to - see release_linked in github_lane.h. Same shape as
           the PS5's reply, because a field on one console only is a silent dead button. */
        if (n > 0 && n < 11000) n += snprintf(o + n, (size_t)(12000 - n), "],\"linked\":[");
        for (int i = 0; i < snap.nl && n > 0 && n < 11000; i++) {
            char an[420], au[420];
            json_escape(snap.l[i].name, an, sizeof(an));
            json_escape(snap.l[i].url, au, sizeof(au));
            n += snprintf(o + n, (size_t)(12000 - n),
                          "%s{\"name\":\"%s\",\"url\":\"%s\",\"size\":0,"
                          "\"digest\":\"%s\",\"linked\":true}",
                          i ? "," : "", an, au, snap.l[i].digest);
        }
        if (n > 0 && n < 11900) snprintf(o + n, (size_t)(12000 - n), "]}");
        else                    snprintf(o, 12000,
                                         "{\"ok\":false,\"error\":\"that release lists more files "
                                         "than this console can report\"}");
        send_json(fd, o);
        free(o);
        return;
    }
    if (!strcmp(path, "/api/download/status")) { p4_dlstatus_route(fd); return; }
    if (!strcmp(path, "/api/download/cancel")) {
        /* BY JOB ID, OR BARE AS BEFORE (3.99.5, CONTRACT C4). With ?job= the console cancels only
           when it names the current job - so a row up to 30 s stale on a PC, or an old page's X on
           the console-dl row, can never stop the NEXT download. Without it, today's behaviour. */
        char jb[24] = {0};
        long long wantj = 0;
        int asked = qparam(rawpath, "job", jb, sizeof(jb));
        /* a job= that is not a job number names no job: refused, never read as a bare cancel */
        int named = asked && pms_num_parse(jb, strlen(jb), &wantj) && wantj > 0;
        pthread_mutex_lock(&g_dlj_lock);
        int cur = g_dlj.id;
        int match = !asked || (named && wantj == cur);
        if (match) g_dlj.cancel = 1;
        pthread_mutex_unlock(&g_dlj_lock);
        if (!match) { send_status(fd, "409 Conflict", "application/json",
                                  "{\"ok\":false,\"error\":\"not_current_job\"}"); return; }
        send_json(fd, "{\"ok\":true}");
        return;
    }
    if (!strcmp(path, "/api/engine/fetch")) {
        /* GET /api/engine/fetch?url=&dest=&name=&size=&digest=&purpose=&stem_clean=
           Download a file and put it somewhere. The same request the PS5 build takes, so the page
           sends one shape to either console. */
        char url[1300] = {0}, dest[400] = {0}, name[400] = {0}, dgst[72] = {0};
        char purp[16] = {0}, sv[24] = {0}, scb[8] = {0}, rtag[120] = {0};
        if (!qparam(rawpath, "url", url, sizeof(url)) ||
            (strncmp(url, "http://", 7) && strncmp(url, "https://", 8))) {
            send_json(fd, "{\"ok\":false,\"error\":\"need an http:// or https:// url\"}");
            return;
        }
        /* THE FOLDER AND THE NAME WHOLE, OR NOT AT ALL - as on the PS5. qparam cuts a value at
           its buffer without a word: a dest cut short is another folder, created and downloaded
           into, and a name cut short is another file (qparam_fit). */
        int dest_fit = qparam_fit(rawpath, "dest", dest, sizeof(dest));
        int name_fit = qparam_fit(rawpath, "name", name, sizeof(name));
        if (dest_fit < 0 || name_fit < 0) {
            send_status(fd, "400 Bad Request", "application/json",
                        QFIT_REFUSAL(dest_fit < 0 ? dest_fit : name_fit));
            return;
        }
        if (!dest_fit || dest[0] != '/') {
            send_json(fd, "{\"ok\":false,\"error\":\"need an absolute dest folder\"}");
            return;
        }
        if (!name_fit || !name[0]) {
            const char *tail = strrchr(url, '/');
            snprintf(name, sizeof(name), "%s", (tail && tail[1]) ? tail + 1 : "download.bin");
        }
        /* Refuse only what could escape the destination folder - the owner chose these names. */
        if (strchr(name, '/') || strstr(name, "..")) {
            send_json(fd, "{\"ok\":false,\"error\":\"that file name is not allowed\"}");
            return;
        }
        /* ...but a catalogued .bin lands under its file_as (4.0.0, CONTRACT E5): one name per payload */
        p4_file_as(name, name, sizeof(name));
        qparam(rawpath, "digest", dgst, sizeof(dgst));
        qparam(rawpath, "purpose", purp, sizeof(purp));
        qparam(rawpath, "tag", rtag, sizeof(rtag));
        /* THE ARCHIVE HALF, all of it optional and all of it from the page - the same request
           shape the PS5 build takes. See the note on dl_job_t in ps5-app/onconsole/server.c. */
        char arb[8] = {0}, aroot[400] = {0}, atid[32] = {0}, adata[400] = {0};
        int want_archive = qparam(rawpath, "archive", arb, sizeof(arb)) ? atoi(arb) : 0;
        if (want_archive) {
            /* The folder a whole app is written into, and where its data goes: whole or refused. */
            int root_fit = qparam_fit(rawpath, "root", aroot, sizeof(aroot));
            int data_fit = qparam_fit(rawpath, "data", adata, sizeof(adata));
            if (root_fit < 0 || data_fit < 0) {
                send_status(fd, "400 Bad Request", "application/json",
                            QFIT_REFUSAL(root_fit < 0 ? root_fit : data_fit));
                return;
            }
            qparam(rawpath, "tid", atid, sizeof(atid));
            /* AN ABSOLUTE ROOT OR NOTHING. This is where a whole app is about to be written; a
               relative path would resolve against whatever directory this process happens to be
               in, which is not a thing to find out afterwards. */
            if (aroot[0] != '/' || strstr(aroot, "..")) {
                send_json(fd, "{\"ok\":false,\"error\":\"need an absolute folder to unpack "
                              "into\"}");
                return;
            }
        }
        /* 64 hex characters or nothing: a malformed digest must not silently mean "do not
           check". */
        if (dgst[0]) {
            int okd = (strlen(dgst) == 64);
            for (const char *h = dgst; okd && *h; h++)
                okd = (*h >= '0' && *h <= '9') || (*h >= 'a' && *h <= 'f') ||
                      (*h >= 'A' && *h <= 'F');
            if (!okd) {
                send_json(fd, "{\"ok\":false,\"error\":\"that is not a sha256\"}");
                return;
            }
        }
        pthread_mutex_lock(&g_dlj_lock);
        int busy = g_dlj.active;
        pthread_mutex_unlock(&g_dlj_lock);
        if (busy) {
            send_json(fd, "{\"ok\":false,\"error\":\"a download is already running - let it "
                          "finish first\"}");
            return;
        }
        mkparents(dest);
        mkdir(dest, 0777);
        {
            /* IS THERE ROOM? `size` is what the caller expects to write; when it is absent the
               check is skipped rather than guessed at. 256 MB of headroom, because a filesystem
               at absolute zero is a different kind of bad. AN ARCHIVE NEEDS ROOM FOR WHAT IS INSIDE
               IT TOO - see the same note in the PS5 build; the six real release archives expand 2.2x
               to 3.3x. AND A PART THIS FETCH PICKS UP IS NOT ASKED FOR AGAIN, WHILE THE PARTS ITS JOB
               REMOVES BEFORE A BYTE COMES ARE ROOM IT WILL HAVE (4.0.4, p4_part_gives_back). */
            char rpart[700];                 /* as p4_dlj_thread names it: <final>.part */
            snprintf(rpart, sizeof(rpart), "%s/%s.part", dest, name);
            long long wantb = fetch_room_need(p4_part_resumable(rpart, url) ? rpart : NULL,
                                              qparam(rawpath, "size", sv, sizeof(sv)) ? atoll(sv) : 0,
                                              want_archive);
            struct statvfs vfs;
            if (wantb > 0 && statvfs(dest, &vfs) == 0) {
                long long freeb = (long long)vfs.f_bavail * (long long)vfs.f_frsize +
                                  p4_part_gives_back(rpart, url, dest);
                if (freeb < wantb + (256LL << 20)) {
                    char ed[420], o[800];
                    json_escape(dest, ed, sizeof(ed));
                    snprintf(o, sizeof(o),
                             "{\"ok\":false,\"error\":\"Not enough room - %s needs %lld MB and %s "
                             "has %lld MB free.\",\"free\":%lld,\"need\":%lld}",
                             name, wantb >> 20, ed, freeb >> 20, freeb, wantb);
                    send_json(fd, o);
                    return;
                }
            }
        }
        {
            /* Prove we can write there BEFORE promising a transfer. */
            char probe[780];
            snprintf(probe, sizeof(probe), "%s/.pms-write-test", dest);
            int pf = open(probe, O_WRONLY | O_CREAT | O_TRUNC, 0777);
            if (pf < 0) {
                char ed[420], o[620];
                json_escape(dest, ed, sizeof(ed));
                snprintf(o, sizeof(o),
                         "{\"ok\":false,\"error\":\"Cannot write to %s\"}", ed);
                send_json(fd, o);
                return;
            }
            close(pf);
            unlink(probe);
        }
        pthread_mutex_lock(&g_dlj_lock);
        /* ...AND STILL FREE, under the lock that takes it. Every connection has a thread of its own
           here, so a second press made in the same moment passed the look above as well, and then both
           took the lane: two downloads in one record, the first to end leaving it reading free while
           the other still ran, and two archives unpacked through one set of buffers. */
        if (g_dlj.active) {
            pthread_mutex_unlock(&g_dlj_lock);
            send_json(fd, "{\"ok\":false,\"error\":\"a download is already running - let it "
                          "finish first\"}");
            return;
        }
        /* THE PHB JOB THIS ONE REPLACES IS KEPT, so /api/payloads can still report it (A1 "the
           current or last download job that carries an item") and its row ages out on its own. */
        if (g_dlj.item[0] && g_dlj.id > 0) {
            if (!g_dlj.ended) g_dlj.ended = (long long)time(NULL);
            g_dlj_prev = g_dlj;
        }
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = ++g_dlj_seq;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.msg, sizeof(g_dlj.msg), "Starting");
        snprintf(g_dlj.name, sizeof(g_dlj.name), "%s", name);
        snprintf(g_dlj.digest, sizeof(g_dlj.digest), "%s", dgst);
        snprintf(g_dlj.purpose, sizeof(g_dlj.purpose), "%s", purp);
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "%s", rtag);
        g_dlj.stem_clean = qparam(rawpath, "stem_clean", scb, sizeof(scb)) ? atoi(scb) : 0;
        /* AND THE NAME GOLDHEN'S FOLDER KEEPS IT UNDER. A bare .elf filename - or, since 4.0.0, a
           bare .bin (CONTRACT E5: the catalogue's file_as names a raw PS4 payload, and the publish
           keeps that name; p4_publish_payload still takes only a payload's bytes under it).
           Anything with a path separator, a parent reference or another extension is not taken,
           because this names a file that will later be RUN. */
        g_dlj.pm_file[0] = 0;
        {
            char pmq[200] = {0};
            if (qparam(rawpath, "pm", pmq, sizeof(pmq)) && pmq[0] &&
                !strchr(pmq, '/') && !strchr(pmq, 0x5C) && !strstr(pmq, "..") &&
                (path_ext_is(pmq, ".elf") || path_ext_is(pmq, ".bin")))
                p4_file_as(pmq, g_dlj.pm_file, sizeof(g_dlj.pm_file));   /* a catalogued .bin: file_as */
            else if (pmq[0])
                ilog("fetch: ignoring pm=%s - not a bare .elf or .bin filename", pmq);
        }
        g_dlj.archive = want_archive;
        snprintf(g_dlj.ar_root, sizeof(g_dlj.ar_root), "%s", aroot);
        snprintf(g_dlj.ar_tid, sizeof(g_dlj.ar_tid), "%s", atid);
        snprintf(g_dlj.ar_data, sizeof(g_dlj.ar_data), "%s", adata);
        /* WHICH CATALOGUE ITEM THIS IS (3.99.5, CONTRACT A1/D2). With item set, the job is the
           console-dl-<n> row every window shows; without it a plain fetch is reported as before.
           AN ITEM THAT DOES NOT FIT IS DROPPED, NOT THE DOWNLOAD: the job then runs as a 3.99.4
           page's would, with no Payloads & Homebrews row. IN EITHER CASE: a homebrew's catalogue id
           is its title id (XCLD00003, VCFG00001). The title is clipped. */
        {
            char it[80] = {0}, pf[16] = {0}, b2[8] = {0};
            int ok_item = qparam_fit(rawpath, "item", it, sizeof(it)) == 1 && it[0] &&
                          strlen(it) < sizeof(g_dlj.item) && it[0] != '.';
            for (const char *c = it; ok_item && *c; c++)
                if (!((*c >= 'a' && *c <= 'z') || (*c >= 'A' && *c <= 'Z') || (*c >= '0' && *c <= '9') ||
                      *c == '.' || *c == '_' || *c == '-')) { ok_item = 0; break; }
            if (ok_item)
                snprintf(g_dlj.item, sizeof(g_dlj.item), "%s", it);
            else if (it[0])
                ilog("fetch: item %.40s not taken - the download runs without a Payloads & Homebrews row", it);
            if (qparam(rawpath, "platform", pf, sizeof(pf)) && (!strcasecmp(pf, "PS4") || !strcasecmp(pf, "PS5")))
                for (int i = 0; pf[i] && i < 3; i++)
                    g_dlj.platform[i] = (pf[i] >= 'a' && pf[i] <= 'z') ? (char)(pf[i] - 32) : pf[i];
            char ti[400] = {0};
            qparam(rawpath, "title", ti, sizeof(ti));
            pms_note_clean(ti, strlen(ti), g_dlj.title, sizeof(g_dlj.title) - 1);
            g_dlj.apply = qparam(rawpath, "apply", b2, sizeof(b2)) && !strcmp(b2, "1");
            g_dlj.want_restart = qparam(rawpath, "restart", b2, sizeof(b2)) && !strcmp(b2, "1");
        }
        if (g_dlj.item[0]) p4_job_step_in(&g_dlj, "download", "", "doing", "");
        /* `path` carries the url across to the thread and then becomes the file's path, which
           keeps the record to one buffer per thing rather than two. */
        snprintf(g_dlj.path, sizeof(g_dlj.path), "%s", url);
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s/%s", dest, name);
        int jid = g_dlj.id;
        pthread_mutex_unlock(&g_dlj_lock);
        ilog("fetch: requested %s -> %s/%s", url, dest, name);
        pthread_t tid;
        pthread_attr_t fa;
        pthread_attr_init(&fa);
        pthread_attr_setstacksize(&fa, 512 * 1024);
        int frc = pthread_create(&tid, &fa, p4_dlj_thread, NULL);
        pthread_attr_destroy(&fa);
        if (frc != 0) {
            pthread_mutex_lock(&g_dlj_lock);
            g_dlj.active = 0;
            snprintf(g_dlj.state, sizeof(g_dlj.state), "error");
            pthread_mutex_unlock(&g_dlj_lock);
            send_json(fd, "{\"ok\":false,\"error\":\"could not start the download\"}");
            return;
        }
        pthread_detach(tid);
        char ef[780], o[1000];
        json_escape(g_dlj.final, ef, sizeof(ef));
        snprintf(o, sizeof(o),
                 "{\"ok\":true,\"started\":true,\"job_id\":%d,\"path\":\"%s\","
                 "\"note\":\"poll /api/download/status\"}", jid, ef);
        send_json(fd, o);
        return;
    }
    if (!strcmp(path, "/api/payloads/load")) {
        char want[256] = {0};
        /* rawpath, NOT req. qparam() takes the request PATH - every other caller in this file
           passes rawpath - and handing it the whole request text made it parse the query out of a
           line that still had " HTTP/1.1" on the end, so the name never matched anything and the
           console answered "this build does not carry that one" about a payload it was holding. */
        qparam(rawpath, "name", want, sizeof(want));
        char wstem[128];
        p4_stem(want, wstem, sizeof(wstem));
        /* NO SECOND INSTANCE (3.99.5, CONTRACT B4/C4). A running bundled stem is not loaded again -
           a second copy could not bind its port anyway, and the page should stop offering Run. An
           unknown state (a non-bundled stem) loads as today. */
        {
            /* ...AND A PAYLOAD THIS BUILD DOES NOT CARRY, when the page says which port it holds:
               a TCP port that answers is evidence too (never 9090, never GoldHEN's own). */
            char pq[16] = {0};
            int qport = qparam(rawpath, "port", pq, sizeof(pq)) ? atoi(pq) : 0;
            if (p4_load_running(wstem, qport)) {
                send_json(fd, "{\"ok\":true,\"already_running\":true,\"ran\":\"\"}");
                return;
            }
        }
        /* A COPY THIS LANE DOWNLOADED WINS - AND ONLY ONE THIS LANE DOWNLOADED.
           THE BUNDLE WAS ASKED FIRST AND RETURNED, so the scan further down could only ever be
           reached for a payload the bundle has no entry for at all. p4_stem strips the version
           suffix, so a downloaded update shares its stem with the shipped copy: the owner took an
           update, pressed Run, and this started the build compiled into the ELF - while the panel
           credited the new version to the old file. The PS5 has had the block below since the
           same trap was found there; this is its port.
           PREFERRING ANY NON-BUNDLED FILE WAS TRIED ON THE PS5 AND REVERSED, because "not one of
           ours" does not mean "newer" - a second copy left by a PC can be OLDER, and OnionHEN.elf
           there is 350 KB smaller than the onionhen.elf the build ships. The release note is the
           proof: only this lane writes one, so a non-empty tag means the owner asked for that
           exact file. With no note, the bundle still wins. */
        {
            DIR *pd = opendir(PB_DIR);
            if (pd) {
                struct dirent *pe;
                char pick[300] = {0}, ptag[160] = {0};
                while ((pe = readdir(pd))) {
                    /* .part files and the notes start with a dot; a .bin is a payload too (E5) */
                    if (!p4_pb_listed(pe->d_name)) continue;
                    int bundled = 0;
                    for (int i = 0; i < PS4_PAYLOAD_BUNDLE_COUNT; i++)
                        if (!strcmp(pe->d_name, PS4_PAYLOAD_BUNDLE[i].filename)) { bundled = 1; break; }
                    if (bundled) continue;
                    char dstem[128];
                    p4_stem(pe->d_name, dstem, sizeof(dstem));
                    if (strcmp(dstem, wstem)) continue;
                    char dtag[160];
                    dl_taken_version(PB_DIR, pe->d_name, dtag, sizeof(dtag));
                    if (!dtag[0]) continue;                    /* no note - not ours to prefer */
                    snprintf(pick, sizeof(pick), "%s", pe->d_name);
                    snprintf(ptag, sizeof(ptag), "%s", dtag);
                    break;
                }
                closedir(pd);
                if (pick[0]) {
                    /* NAME WHAT WAS STARTED, for the same reason the PS5 does - and only after the
                       B4 guard has compared it with GoldHEN's own copy (p4_load_send). */
                    char full[700];
                    snprintf(full, sizeof(full), "%s/%s", PB_DIR, pick);
                    p4_load_send(fd, full, wstem, pick, ptag);
                    return;
                }
            }
        }
        for (int i = 0; i < PS4_PAYLOAD_BUNDLE_COUNT; i++) {
            const p4pb_entry_t *e = &PS4_PAYLOAD_BUNDLE[i];
            char estem[128];
            p4_stem(e->filename, estem, sizeof(estem));
            if (strcmp(estem, wstem)) continue;
            char full[512];
            snprintf(full, sizeof(full), "%s/%s", PB_DIR, e->filename);
            p4_load_send(fd, full, wstem, e->filename, NULL);
            return;
        }
        /* AND A PAYLOAD THIS CONSOLE DOWNLOADED ITSELF, which is not in the bundle and was
           therefore answered "This build does not carry that one" - about a file sitting in its
           own payload folder, which the panel had just offered a Run for. Matched by stem, the
           same way the bundled ones are, so a name with a version in it still finds its file. */
        {
            DIR *pd = opendir(PB_DIR);
            if (pd) {
                struct dirent *pe;
                while ((pe = readdir(pd))) {
                    if (!p4_pb_listed(pe->d_name)) continue;
                    char dstem[128];
                    p4_stem(pe->d_name, dstem, sizeof(dstem));
                    if (strcmp(dstem, wstem)) continue;
                    char full[700], shown[300];
                    snprintf(full, sizeof(full), "%s/%s", PB_DIR, pe->d_name);
                    snprintf(shown, sizeof(shown), "%s", pe->d_name);
                    closedir(pd);
                    p4_load_send(fd, full, wstem, shown, NULL);
                    return;
                }
                closedir(pd);
            }
        }
        send_json(fd, "{\"ok\":false,\"message\":\"This build does not carry that one.\"}");
        return;
    }
    if (!strcmp(path, "/api/tile/status")) {
        /* Is the shop on the console's home screen? The PS5 build answers the same question, and
           the page and the companion both ask it - a PS4 that could not answer would simply look
           like a console with no app, which is the very thing this is here to report.

           Proof is the app's own app.pkg, exactly as for a game: a title can be registered in
           app.db and have nothing behind it, and that is the state that reads as "installed" while
           being unlaunchable. THE PACKAGE IS NOT INSTALLED FROM HERE: it carries this payload, so a
           payload that carried it would contain a copy of itself and grow with every build. The PC
           installs it, down the ordinary install lane. */
        long long onDisk = installed_app_pkg(PS4_TILE_TID);
        int tickets = ticket_count_for(PS4_TILE_TID);
        /* IS IT THE RIGHT BUILD? Separate from both "installed" and "will it open", and the state
           this console spent a day in: the icon was present, had its launch ticket and opened -
           and was an older build than the one this ELF carries. Nothing was looking for that.
           This ELF tries to replace it and the download service refuses a package the console
           serves to itself (0x80991404, PlayStation Network being blocked - which is the
           configuration the shop asks for), and the direct lane cannot make a launch ticket, so
           replacing a working icon with it would be a downgrade. The PC has no such problem: the
           download service takes a package served from the PC. So the honest thing this end can
           do is SAY the copy is old and let the PC act on it.

           -1 means "cannot tell": the console does not answer, so there is no package to compare
           against, and this must never report "stale" and send the PC into a repair loop over a
           comparison it could not make. */
        /* THE STAMP COUNTS HERE TOO, and leaving it out cost this console an install of its own
           icon every ten minutes. tile_bytes_match() cannot succeed on a firmware that re-wraps
           app.pkg as it installs it - the size matches and the bytes do not - so without the stamp
           this answer is "stale" for ever, and the PC's watchdog acts on it for ever. The console's
           own repair path has always obeyed one-attempt-per-build; this is the same rule, told to
           the only other thing that can act on it. */
        int stale = (onDisk > 0) ? ((tile_bytes_match() || tile_repair_tried()) ? 0 : 1) : -1;
        char out[420];
        /* `launchable` is reported separately from `registered` on purpose. A title can be installed,
           byte-correct and listed by the console and STILL refuse to open, because the console will
           not start a title BGFT has no task for. Anything that shows the icon's state needs to be
           able to tell those two apart. */
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"platform\":\"ps4\",\"title_id\":\"%s\",\"registered\":%s,"
                 "\"bytes\":%lld,\"tickets\":%d,\"launchable\":%s,\"stale\":%s,"
                 "\"carries_package\":%s,\"installed_by\":\"companion\"}",
                 PS4_TILE_TID, onDisk > 0 ? "true" : "false", onDisk, tickets,
                 (onDisk > 0 && tickets > 0) ? "true" : "false",
                 stale < 0 ? "null" : (stale ? "true" : "false"),
                 "true"
                 );
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/install/status")) {
        /* THE SAME SHAPE THE PS5 ANSWERS, because the companion's console-local lane polls this and
           nothing else. Without it that lane would have handed the package over, polled a route
           that does not exist, read {} as "not finished yet" and sat there for its full hour before
           reporting that the console never said anything - with the game installed the whole time.
           A route that exists on one payload and not the other is a silent dead button.

           `accepted_only` is false on purpose: unlike the PS5's path, this verdict is not "the
           installer took it", it is app.pkg on disk at the expected size, which is the proof the
           companion would otherwise go and gather for itself. */
        job_refresh();
        pthread_mutex_lock(&g_job_lock);
        int done = g_job.active && (!strcmp(g_job.state, "installed") || !strcmp(g_job.state, "error"));
        int act  = g_job.active && !strcmp(g_job.state, "downloading");
        int okf  = g_job.active && !strcmp(g_job.state, "installed");
        char en[400], em[500], o[1100];
        json_escape(g_job.name, en, sizeof(en));
        json_escape(g_job.msg, em, sizeof(em));
        pthread_mutex_unlock(&g_job_lock);
        snprintf(o, sizeof(o),
                 "{\"active\":%s,\"done\":%s,\"ok\":%s,\"accepted_only\":false,"
                 "\"name\":\"%s\",\"message\":\"%s\"}",
                 act ? "true" : "false", done ? "true" : "false", okf ? "true" : "false", en, em);
        send_json(fd, o);
        return;
    }
    /* Install a package the console already holds, with the console's own installer rather than its
       downloader - the lane that cannot be stopped by a PlayStation Network patch check. */
    if (!strcmp(path, "/api/engine/install-direct")) {
        char lp[1024] = {0};
        /* A package path cut short is another file (qparam_fit). */
        int lp_fit = qparam_fit(rawpath, "path", lp, sizeof(lp));
        if (lp_fit < 0) {
            send_status(fd, "400 Bad Request", "application/json", QFIT_REFUSAL(lp_fit));
            return;
        }
        if (!lp_fit || lp[0] != '/') {
            send_json(fd, "{\"ok\":false,\"error\":\"no package was named\"}");
            return;
        }
        char err[320] = {0};
        if (install_direct_start(lp, err, sizeof(err)) != 0) {
            char esc[400], out[600];
            json_escape(err, esc, sizeof(esc));
            snprintf(out, sizeof(out), "{\"ok\":false,\"queued\":false,\"error\":\"%s\"}", esc);
            send_json(fd, out);
            return;
        }
        pthread_mutex_lock(&g_job_lock);
        long long jid = g_job.job_id;
        char tid[16];
        snprintf(tid, sizeof(tid), "%s", g_job.tid);
        pthread_mutex_unlock(&g_job_lock);
        char out[300];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"queued\":true,\"direct\":true,\"job_id\":%lld,\"title_id\":\"%s\"}",
                 jid, tid);
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/install-local")) {
        char lp[1024] = {0};
        /* A package path cut short is another file (qparam_fit). */
        int lp_fit = qparam_fit(rawpath, "path", lp, sizeof(lp));
        if (lp_fit < 0) {
            send_status(fd, "400 Bad Request", "application/json", QFIT_REFUSAL(lp_fit));
            return;
        }
        if (!lp_fit || lp[0] != '/') {
            send_json(fd, "{\"ok\":false,\"error\":\"no package was named\"}");
            return;
        }
        install_local_path(fd, lp);
        return;
    }
    /* ---------------- THE QUEUE, AS THE DOCK EXPECTS IT ----------------------------------------
     *
     * This build served no /api/queue at all, and handle_get answers an unknown /api/ path with
     * 200 and an empty object - so on a console with no PC the dock did not merely stay empty, it
     * actively said "Nothing is installing. Pick a game and press Install." while a multi-gigabyte
     * install was writing to the drive. That is the failure the PS5 build's own comment warns
     * about: indistinguishable from a hang, and what makes someone power-cycle a console mid-write.
     *
     * One slot, because the console installs one package at a time. The shape is the PS5's, with
     * one difference in our favour: BGFT reports real byte counts, so `pct` is a measurement here
     * rather than the PS5's honest -1. */
    if (!strcmp(path, "/api/queue")) {
        /* TWO ROWS NOW, EACH FROM ITS OWN LOCK (3.99.5, CONTRACT D2, G5.6) - see p4_queue_route. */
        p4_queue_route(fd);
        return;
    }
    if (!strcmp(path, "/api/queue/start")) {
        /* Release the held install. Everything needed to start it is already in the slot, and it
           is read out under the same lock that claims the row - two callers pressing Start at once
           used to both read "held" and both register a task for it. */
        job_claim_out q;
        long long qclaim = job_claim(JOB_CLAIM_HELD, &q);
        if (!qclaim) { send_json(fd, "{\"ok\":true,\"started\":0}"); return; }
        const char *uri = q.uri, *qcid = q.cid, *qtype = q.type, *qnm = q.name;
        long long qsize = q.size;
        char err[256] = {0};
        OrbisBgftTaskId task = BGFT_INVALID_TASK_ID;
        if (bgft_install_url(uri, qnm, qcid, qsize, qtype, err, sizeof(err), &task) != 0) {
            job_claim_abort(qclaim);
            char esc[300], out[420];
            json_escape(err, esc, sizeof(esc));
            snprintf(out, sizeof(out), "{\"ok\":false,\"started\":0,\"error\":\"%s\"}", esc);
            send_json(fd, out);
            return;
        }
        pthread_mutex_lock(&g_job_lock);
        if (!job_claim_is_mine_locked(qclaim)) {   /* taken from us - see install_local_pkg */
            pthread_mutex_unlock(&g_job_lock);
            bgft_release(task);
            send_json(fd, "{\"ok\":false,\"started\":0,"
                          "\"error\":\"That install was stopped before it started\"}");
            return;
        }
        g_job.held = 0; g_job.active = 1; g_job.task = task;
        g_job.job_id = now_ms(); g_job.started_ms = now_ms();
        job_set_kind_locked(qtype, qsize, qcid);      /* where to look, and what size to expect */
        job_baseline_locked();
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        snprintf(g_job.msg, sizeof(g_job.msg), "The PS4 is downloading and installing it");
        g_job_claim = 0;
        pthread_mutex_unlock(&g_job_lock);
        send_json(fd, "{\"ok\":true,\"started\":1}");
        return;
    }
    if (!strcmp(path, "/api/queue/clear")) {
        /* "Clear done" - only ever the finished row. Clearing the slot under a running install
           would throw away the verdict that says whether it worked. */
        pthread_mutex_lock(&g_job_lock);
        int running = g_job.active && strcmp(g_job.state, "installed") && strcmp(g_job.state, "error");
        if (!running) memset(&g_job, 0, sizeof(g_job));
        pthread_mutex_unlock(&g_job_lock);
        /* ...and a finished download's row with it, as on the PS5; a running one stays. */
        p4_dismiss_ended_job();
        send_json(fd, running ? "{\"ok\":false,\"error\":\"That install is still running. "
                                "Let it finish, then this row will clear.\"}"
                              : "{\"ok\":true,\"cleared\":true}");
        return;
    }
    if (!strcmp(path, "/api/engine/job")) {
        job_refresh();
        pthread_mutex_lock(&g_job_lock);
        char en[400], em[400];
        json_escape(g_job.name, en, sizeof(en));
        json_escape(g_job.msg, em, sizeof(em));
        char out[1200];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"active\":%s,\"job_id\":%lld,\"task\":%d,\"title_id\":\"%s\","
                 "\"name\":\"%s\",\"done\":%lld,\"total\":%lld,\"state\":\"%s\",\"msg\":\"%s\","
                 "\"rc\":\"0x%08X\"}",
                 g_job.active ? "true" : "false", g_job.job_id, (int)g_job.task, g_job.tid,
                 en, g_job.done, g_job.total, g_job.state, em, g_job.rc);
        pthread_mutex_unlock(&g_job_lock);
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/spawn-status")) {
        job_refresh();
        pthread_mutex_lock(&g_job_lock);
        int running = g_job.active && !strcmp(g_job.state, "downloading");
        int has_result = g_job.active && (!strcmp(g_job.state, "installed") || !strcmp(g_job.state, "error"));
        long long secs = g_job.started_ms ? (now_ms() - g_job.started_ms) / 1000 : 0;
        pthread_mutex_unlock(&g_job_lock);
        char out[260];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"busy\":%s,\"stale\":false,\"busy_for\":%lld,\"has_result\":%s}",
                 running ? "true" : "false", secs, has_result ? "true" : "false");
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/spawn-result")) {
        job_refresh();
        pthread_mutex_lock(&g_job_lock);
        int done = g_job.active && (!strcmp(g_job.state, "installed") || !strcmp(g_job.state, "error"));
        int ok = g_job.active && !strcmp(g_job.state, "installed");
        char em[400];
        json_escape(g_job.msg, em, sizeof(em));
        char out[900];
        /* THE VERDICT IS ON THE HAND-OVER, NOT ON THE WHOLE INSTALL - the same contract the PS5
           build answers here, and the companion is built around it: it polls this for ninety
           seconds and then stops, while the queue that follows allows thirty-five minutes to prove
           the finish from the console's own files. Answering only when the download had completed
           made every install longer than ninety seconds - which is most of them - report "the
           console took this package but never reported back" while it was installing perfectly.
           `rc` is what the companion waits for, so a running job carries the rc the register and
           start calls actually returned: zero, because they succeeded. */
        if (!done && !g_job.active)
            snprintf(out, sizeof(out), "{\"ok\":false,\"pending\":true,\"state\":\"idle\"}");
        else if (!done)
            snprintf(out, sizeof(out),
                     "{\"ok\":true,\"rc\":\"0x00000000\",\"accepted\":true,\"state\":\"%s\","
                     "\"content_id\":\"%s\",\"uri\":\"%s\",\"via\":\"bgft\"}",
                     g_job.state, g_job.tid, g_job.uri);
        else
            snprintf(out, sizeof(out),
                     "{\"ok\":%s,\"rc\":\"0x%08X\",\"content_id\":\"%s\",\"uri\":\"%s\","
                     "\"via\":\"bgft\",\"msg\":\"%s\"}",
                     ok ? "true" : "false", g_job.rc, g_job.tid, g_job.uri, em);
        pthread_mutex_unlock(&g_job_lock);
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/spawn-cleanup")) {
        job_refresh();                 /* same reason as install-spawn: do not read a stale state */
        pthread_mutex_lock(&g_job_lock);
        int done = g_job.active && (!strcmp(g_job.state, "installed") || !strcmp(g_job.state, "error"));
        OrbisBgftTaskId live = (g_job.active && !done) ? g_job.task : BGFT_INVALID_TASK_ID;
        if (done) g_job.active = 0;
        /* NOT WHILE A CLAIM IS OUTSTANDING. The sweep frees every task of ours except `keep`, and
           during a claim `keep` is BGFT_INVALID_TASK_ID - so a registration that completed a moment
           earlier, but has not committed its id yet, is a task this would free out from under the
           install that just started it. */
        int claiming = (g_job_claim != 0);
        pthread_mutex_unlock(&g_job_lock);
        /* The companion calls this between installs. Sweeping here is what clears tasks left by a
           payload reload or a crash, which no longer have a job to finish them. */
        int freed = claiming ? 0 : bgft_sweep_ours(live);
        char out[96];
        snprintf(out, sizeof(out), "{\"ok\":true,\"cleaned\":true,\"freed\":%d}", freed);
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/cancel")) {
        pthread_mutex_lock(&g_job_lock);
        OrbisBgftTaskId t = g_job.task;
        int act = g_job.active;
        pthread_mutex_unlock(&g_job_lock);
        int rc = -1;
        /* THE SAME GUARD bgft_release() APPLIES ONE LINE DOWN. A direct install has no task at all
           and a claim has not been given one yet, so both hold BGFT_INVALID_TASK_ID - and this
           called stop with it. What the service does with an id it never issued is written down
           nowhere, and this payload is inside a shared system daemon: the answer is not to ask. */
        if (act && t != BGFT_INVALID_TASK_ID && bgft_stop_fn) rc = bgft_stop_fn(t);
        if (act) bgft_release(t);
        pthread_mutex_lock(&g_job_lock);
        /* A cancel that lands during a claim takes the slot from whoever claimed it; their commit
           sees this cleared and hands its task back instead of installing behind this. */
        g_job_claim = 0;
        if (act) { g_job.released = 1;
                   snprintf(g_job.state, sizeof(g_job.state), "error");
                   snprintf(g_job.msg, sizeof(g_job.msg), "Stopped from the shop"); }
        pthread_mutex_unlock(&g_job_lock);
        char out[160];
        snprintf(out, sizeof(out), "{\"ok\":%s,\"stopped\":%s}",
                 act ? "true" : "false", (rc == 0) ? "true" : "false");
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/engine/log")) {
        long len = 0;
        char *log = slurp(INSTALL_LOG, &len);
        if (!log) { send_status(fd, "200 OK", "text/plain", ""); return; }
        const char *tail = log;
        if (len > 60000) tail = log + (len - 60000);
        send_status(fd, "200 OK", "text/plain", tail);
        free(log);
        return;
    }

    /* ---- file API ---- */
    if (!strncmp(path, "/api/fs/", 8)) { fs_route(fd, path, rawpath, req); return; }

    /* ---- peers / identity ---- */
    if (!strcmp(path, "/api/register-pc")) {
        /* THE WHOLE DECODED VALUE OR NOTHING, as on the PS5 (pc_announce). qparam cut the address at
           23 bytes and kept a %00, and atoi read "8710abc" as 8710: now the address must fit whole,
           and a port given is one to five digits and nothing else (an absent one is still 8710).
           This console's own address is learned first from the connection the announcement came
           on, so the rule holds the announcement against it even where lan_ip_str cannot say.
           The reply stays {"ok":true} either way - anything on the network can send this. */
        char ip[24] = {0}, port[8] = {0}, name[64] = {0}, ver[16] = {0}, here[24] = {0};
        fd_local_ip(fd, here, sizeof(here));
        pc_self_heard(here);
        int pn = 8710;
        int pr = qparam_fit(rawpath, "port", port, sizeof(port));
        if (pr == 1) {
            size_t pd = strspn(port, "0123456789");
            pn = (pd >= 1 && pd <= 5 && !port[pd]) ? atoi(port) : 0;
        } else if (pr != 0) {
            pn = 0;
        }
        qparam(rawpath, "name", name, sizeof(name));
        qparam(rawpath, "version", ver, sizeof(ver));
        /* The PS5 build reads this as `ver` and older companions sent only that, so a PS4 ranked
           every such PC as version "" - last in the list the page tries. Either name will do. */
        if (!ver[0]) qparam(rawpath, "ver", ver, sizeof(ver));
        if (qparam_fit(rawpath, "ip", ip, sizeof(ip)) == 1 && pn > 0) {
            pc_register(ip, pn, name, ver);
            /* WHICH MACHINE IT IS (4.0.4): letters, digits, '-' and '_' only, whole or not at all */
            char idb[24];
            if (qparam_fit(rawpath, "id", idb, sizeof(idb)) == 1 && idb[0] &&
                idb[strspn(idb, "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_")] == 0)
                pc_set_identity(ip, pn, idb);
        }
        send_json(fd, "{\"ok\":true}");
        return;
    }
    if (!strcmp(path, "/api/companion") || !strcmp(path, "/api/pcs")) {
        /* ONE ORDER FOR EVERY WINDOW (3.99.5, E6), nothing that has gone quiet, and each PC's name
           and version beside its url - see p4_companion_route. */
        p4_companion_route(fd, PC_STALE_MS);
        return;
    }
    if (!strcmp(path, "/api/open")) {
        /* Open the shop on the PS4's OWN screen. This is how the app reaches the television without
           a dashboard tile: one tap in the app here, or on a phone, and the console's browser opens
           the shop. ?url= overrides, which is how a companion points the console at its library.

           FOUR ARGUMENTS, and that is deliberate. The PS5 build calls this same export with four,
           proven on hardware; the published PS4 declaration takes two. Extra arguments in registers
           are harmless on this ABI, whereas passing too few would leave whatever was already in the
           remaining registers to be read as parameters - so four zeros is the form that is correct
           whichever of the two this firmware really has. */
        char url[300] = {0};
        if (!qparam(rawpath, "url", url, sizeof(url)) || !url[0])
            snprintf(url, sizeof(url), "http://%s:%d/", lan_ip_str(), (int)PORT);
        int (*launch)(const char *, int, int, int) =
            (int (*)(const char *, int, int, int))dlsym_any("sceSystemServiceLaunchWebBrowser");
        int lrc = launch ? launch(url, 0, 0, 0) : -1;
        /* The message is not a consolation prize - it carries the address, so a browser that refuses
           to open still leaves the user something they can type on a phone. */
        /* ONE MESSAGE CARRIES THE ADDRESS, AND ONLY WHEN IT IS USEFUL. The browser opening IS the
           answer, so repeating the address there just puts a second near-identical toast on screen
           right after the startup one - which is what an owner sees as the app talking to itself.
           The address appears only in the fallback, where they actually have to type it. */
        if (launch && lrc == 0)
            notify("Opening PKG MUTANT SHOP");
        else
            notifyf("PKG MUTANT SHOP is running\nOpen %s in any browser", url);
        char eu[340], o[560];
        json_escape(url, eu, sizeof(eu));
        snprintf(o, sizeof(o),
                 "{\"ok\":true,\"launched\":%s,\"notified\":true,\"available\":%s,"
                 "\"url\":\"%s\"}",
                 (launch && lrc == 0) ? "true" : "false", launch ? "true" : "false", eu);
        send_json(fd, o);
        return;
    }
    /* THE DEVICES CARD - see p4_network_route */
    if (!strcmp(path, "/api/network")) { p4_network_route(fd, PC_STALE_MS); return; }
    /* "SAVED" WAS A GREEN LIE. Settings posts its form and then reads the answer; the PS5 build
       replies {"saved":false,"on_console":true}, which is what makes the page paint its read-only
       banner and leave the fields alone. This build had no such route, so handle_get fell through
       to 200 {} - no `saved`, no `on_console` - and the page took that for a successful save,
       showed a green tick, and then the next poll refilled every field from a config that had
       never changed. Nothing is lost, but the app said it had done something it had not.
       A console genuinely cannot save these: they live in the PC's config.json. Saying so is the
       whole job. */
    if (!strcmp(path, "/api/config")) {
        send_json(fd, "{\"ok\":true,\"saved\":false,\"on_console\":true,\"platform\":\"ps4\"}");
        return;
    }
    /* THE HEADER'S SOURCE BAR - see p4_sources_route */
    if (!strcmp(path, "/api/sources")) { p4_sources_route(fd, PC_STALE_MS); return; }
    /* WHAT IS RUNNING BESIDE THE SHOP ON THIS CONSOLE.
     *
     * The PS5 answers this because its backup mounter binds loopback-only and the PC therefore
     * cannot see it; the console is the only one that can. This build answered nothing at all - the
     * route fell through to the bare {} at the end of handle_get - and the companion overlays what
     * a console says only when the reply carries ok:true, so silence was read as "it did not say"
     * and the services panel had no answer about a PS4 at all. A missing route looks exactly like a
     * broken one.
     *
     * So it answers, and only about things this console really has. There is no backup mounter here
     * and none of the PS5's helper services, and shadowmount is stated as an explicit false rather
     * than left out, because a missing key and a false one read the same to a caller using .get();
     * the page has a PS4 branch that paints that row grey with a sentence instead of a red alarm.
     *
     * FTP IS PROBED, NOT DECLARED. It is the one thing named here that we do not ship: it belongs
     * to the jailbreak, the owner may never have started it, and the shop does not need it because
     * the companion moves files over our own file API on this port. Claiming somebody else's server
     * is up is how a panel ends up showing a green light for something that is not there. */
    if (!strcmp(path, "/api/helpers")) {
        int ftp = ftp_live_port();      /* the same one answer the other three give */
        char out[340];
        snprintf(out, sizeof(out),
                 "{\"ok\":true,\"platform\":\"ps4\",\"shadowmount\":false,"
                 "\"shadowmount_port\":0,\"ftp\":%s,\"ftp_port\":%d,"
                 "\"shop\":true,\"shop_port\":%d,\"file_api\":true}",
                 ftp ? "true" : "false", ftp ? 2121 : 0, PORT);
        send_json(fd, out);
        return;
    }
    if (!strcmp(path, "/api/consoles")) {
        char out[300];
        snprintf(out, sizeof(out),
                 "{\"consoles\":[{\"id\":\"ps4\",\"name\":\"PS4\",\"ip\":\"%s\","
                 "\"platform\":\"ps4\",\"online\":true}]}", lan_ip_str());
        send_json(fd, out);
        return;
    }

    if (!strcmp(path, "/api/notify")) {
        char text[1200] = {0};
        if (qparam(rawpath, "text", text, sizeof(text)) && text[0]) notify(text);
        send_json(fd, "{\"ok\":true}");
        return;
    }
    if (!strcmp(path, "/api/quit")) {
        send_json(fd, "{\"ok\":true,\"bye\":true}");
        /* THE CONNECTION IS NOT CLOSED HERE. conn_thread owns this descriptor and closes it when it
           returns, so closing it as well was a DOUBLE CLOSE - and in this process that is not a
           harmless untidiness. GoldHEN injects every payload into the SAME host process, so an old
           instance and the new one that just asked it to stand down share one descriptor table:
           the second close can free a number the host, another thread, or the NEW INSTANCE'S
           LISTENING SOCKET has since been given.
           That is the shape of a failure measured here - 28,000 consecutive accept() failures with
           the port still open, every browser request answered by a reset, and no way to reload
           because the loader had gone. The reply is self-delimiting (Content-Length and
           Connection: close), so nothing is lost by letting the one owner close it. */
        ilog("quit: handing :%d over", PORT);
        /* NEVER _exit() HERE. The PS5 build can, because its payload owns its process. GoldHEN
           injects us INTO A SHARED HOST PROCESS (ScePartyDaemon), so _exit() tears down that whole
           process - including the newly loaded copy of ourselves that just asked us to stand down.
           Measured: the new build asked, the old build exited, and both disappeared, leaving :8710
           dead and the console with no shop at all.
           Instead: stop the accept loop and close the listening socket, which is all the new
           instance needs in order to bind. The host process is untouched.
           "OUR THREADS END" IS WHAT THIS USED TO CLAIM, AND IT WAS NOT TRUE. The watcher
           (startup_extras -> rt_thread) was `for (;;)` with no test of g_quit, so every reload left one
           behind walking the process list every two seconds inside this shared daemon, for ever. It
           tests the flag now. Any thread added here must do the same, or it leaks on every update. */
        g_quit = 1;
        int s = g_srv;
        g_srv = -1;
        if (s >= 0) { shutdown(s, SHUT_RDWR); close(s); }
        return;
    }

    if (!strcmp(path, "/") || path[0] == 0 || strncmp(path, "/api/", 5)) {
        serve_static(fd, path, req);
        return;
    }
    /* Unknown /api/ stays a quiet 200 {} - the shared page probes routes that only one console
       has, and an error here would paint a failure on a healthy console. */
    send_json(fd, "{}");
}

/* ---- POST /api/payloads/place?src=<abs>&name=<file>&run=0|1 (3.99.4) ----------------------------
 * Send from a phone puts a payload on this console with /api/fs/write; this is the second half, the
 * part a phone cannot do by itself: put it where the payload menu lists it, and optionally start it.
 *
 *   WHERE: /data/payloads/<name>, flat - the folder this console's payload menu reads and where
 *     everyone keeps them (GH_PAYLOAD_DIR). A file already there under that name is REPLACED: the
 *     owner just sent it, which is the same reasoning p4_publish_payload gives for its own replace.
 *   WHAT: an ELF (it starts \x7fELF), or a .bin under 8 MB - the loader also takes raw .bin payloads,
 *     and a .bin that size is a payload, not a 700 MB disc image someone named .bin.
 *   NAME: whatever name was sent, made into one the payload folder can hold - A-Z a-z 0-9 . _ -
 *     only, and .elf when it has neither .elf nor .bin (p4_payload_name_fix). A src or a name too
 *     long to be read whole is 400 path_too_long, one holding a NUL 400 bad_path - never a
 *     shortened one.
 *   FROM: src must be inside the roots a Send may write to (fs_write_path_allowed), so this cannot
 *     be used to copy a system file into a folder the loader runs things from. A temporary upload
 *     under the shop's uploads/.incoming/ folder is moved rather than copied, and gone afterwards.
 *   RUN: with run=1 the file goes to the console's own loader exactly the way Run does, through
 *     p4_send_checked (checked and sent from one open file, gh_send_payload_fd): a POST of the ELF to
 *     127.0.0.1:9090, which is the only contact this app ever makes with that port - never a connect
 *     to see whether it is there.
 *
 * Answers {"ok":true,"slot":"/data/payloads","path":"/data/payloads/<name>","ran":bool,
 * "detail":"..."} - `ran` false with run=1 means placed but not started, and the detail says why -
 * or {"ok":false,"error":<code>,"detail":"..."}. */
#define P4_UPLOAD_TEMP SHOP_DATA_DIR "/uploads/.incoming/"
/* A PAYLOAD IS SMALL. The largest anyone ships is a few MB; 64 MB is far past that and far short
   of anything else somebody might name .elf by mistake - see payloads_place. */
#define P4_PAYLOAD_MAX (64LL << 20)

static int p4_payload_name_ok(const char *n) {
    size_t L = n ? strlen(n) : 0;
    /* 255: what a file name holds, and the PS5's limit. It was 200, so a 230-byte name the PS5
       places was "bad_name" here - one request, two answers - with a sentence that never said the
       name was too long. */
    if (L < 5 || L > 255 || n[0] == '.') return 0;
    if (strchr(n, '/') || strchr(n, 0x5C) || strstr(n, "..")) return 0;
    for (size_t i = 0; i < L; i++)
        if ((unsigned char)n[i] < 0x20 || n[i] == 0x7F) return 0;
    return path_ext_is(n, ".elf") || path_ext_is(n, ".bin");
}

/* THE NAME A PLACED PAYLOAD GETS, made from whatever name was sent - the PS5's rule, with the .bin
 * this console's loader also takes. `name` is left empty when it cannot be one.
 *   - a name that could be a path ("/", "\", "..") is refused outright, never repaired;
 *   - THE SAME NAME ON BOTH CONSOLES. The PS5 turns every character outside A-Z a-z 0-9 . _ - into
 *     "-", because a space split Payload Manager's request line and "My Payload" was placed and
 *     never started. This console's loader is handed bytes, not a name, but the page, the panel and
 *     Run's ?name= all find a payload by its file name, so one file sent to either console lands
 *     under one name - and no space, quote or ampersand ever reaches the payload folder;
 *   - .elf and .bin stay as they are; any other extension becomes .elf (x.zip -> x.elf) and a name
 *     with none gets it (x -> x.elf). NEVER A SECOND .elf: x.elf.zip is x.elf, not x.elf.elf. And
 *     NEVER A .bin THAT WAS NOT SENT AS ONE (x.bin.zip -> x.bin.elf): "a .bin under 8 MB" is the
 *     one payload this console takes on its name rather than its bytes. */
static void p4_payload_name_fix(char *name, size_t nsz) {
    if (strchr(name, '/') || strchr(name, 0x5C) || strstr(name, "..")) { name[0] = 0; return; }
    /* A PHONE'S SECOND DOWNLOAD OF A FILE IS STILL THAT PAYLOAD (CONTRACT 0.7, the PS5's rule).
       Android and desktop browsers name a file downloaded again "name (1).elf"; the map below made
       that "name--1-.elf", whose stem no lane knows, so the place put a second entry in GoldHEN's
       menu and a second copy in our folder beside the payload's own, and its tile kept the old
       bytes. A trailing " (<1-3 digits>)" just before the extension, or at the end of a name with
       none, is dropped with the spaces before it - before anyone takes the stem (p4_stem, the one
       stem rule of E8, is left as it is). Four digits or anything but digits are the name's own,
       and a name that is nothing but the marker keeps it. */
    {
        size_t l = strlen(name);
        char *dot = strrchr(name, '.');
        size_t e = (dot && dot != name) ? (size_t)(dot - name) : l;
        if (e > 0 && name[e - 1] == ')') {
            size_t j = e - 1, d = 0;
            while (j > 0 && d < 3 && name[j - 1] >= '0' && name[j - 1] <= '9') { j--; d++; }
            if (d > 0 && j > 0 && name[j - 1] == '(') {
                size_t k = j - 1;
                while (k > 0 && name[k - 1] == ' ') k--;
                if (k > 0) memmove(name + k, name + e, l - e + 1);
            }
        }
    }
    for (char *c = name; *c; c++)
        if (!((*c >= 'A' && *c <= 'Z') || (*c >= 'a' && *c <= 'z') || (*c >= '0' && *c <= '9') ||
              *c == '.' || *c == '_' || *c == '-'))
            *c = '-';
    if (!name[0] || path_ext_is(name, ".elf") || path_ext_is(name, ".bin")) return;
    char *dot = strrchr(name, '.');
    if (dot && dot != name) *dot = 0;                   /* x.zip -> x, then x.elf */
    if (path_ext_is(name, ".elf")) return;              /* x.elf.zip is x.elf already */
    size_t l = strlen(name);
    if (l + 5 > nsz) { name[0] = 0; return; }
    memcpy(name + l, ".elf", 5);
}

/* Copy one file through a temporary beside it, then put it in place in the order that leaves no
   gap. THE TEMPORARY'S NAME IS SHORT: "<dst>.part" is five bytes past the name, and a name may now
   be 255 bytes - all a file name holds - so a long one failed here as "the storage may be full".
   Numbered, so two copies at once never share one. */
static int p4_copy_replace(const char *src, const char *dst) {
    static unsigned g_copy_seq;
    char part[760];
    const char *sl = strrchr(dst, '/');
    if (!sl) return -1;
    unsigned seq = __sync_add_and_fetch(&g_copy_seq, 1);
    if ((size_t)snprintf(part, sizeof(part), "%.*s/.pms-copy-%u.part", (int)(sl - dst), dst, seq) >=
        sizeof(part))
        return -1;
    int in = open(src, O_RDONLY);
    if (in < 0) return -1;
    int of = open(part, O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (of < 0) { close(in); return -1; }
    char small[BULK_BUF_SMALL];
    size_t bufsz = 0;
    char *buf = bulk_buf_get(small, &bufsz);
    int bad = 0;
    for (;;) {
        ssize_t r = read(in, buf, bufsz);
        if (r < 0) { bad = 1; break; }
        if (r == 0) break;
        if (write_all(of, buf, (size_t)r) != 0) { bad = 1; break; }
    }
    bulk_buf_free(buf, small);
    close(in);
    close(of);
    if (bad) { unlink(part); return -1; }
    if (rename(part, dst) != 0) {
        unlink(dst);
        if (rename(part, dst) != 0) { unlink(part); return -1; }
    }
    return 0;
}

/* `marked`: the request carried X-PMS-Request: 1 (post_dispatch reads it). ANOTHER PROJECT'S COPY
   (4.0.0, CONTRACT D2): for a stem two projects share, an .elf is not placed over GoldHEN's copy of
   the other project, or over one nobody can name - 409 slot-other-project (with `other`, the project
   it holds) or slot-unproven, nothing written and the upload left for the second press - unless the
   request says replace_other=1 AND is marked (R14). The same parameter on an unmarked POST is
   ignored; a GET never reaches this. */
static void payloads_place(int fd, const char *rawpath, int marked) {
    char src[1024] = {0}, name[256] = {0}, rb[8] = {0}, tagq[PMS_NOTE_TAG_MAX + 8] = {0}, byq[24] = {0};
    /* Each refused whole when it does not fit or holds a NUL: a path cut short is another file, a
       name cut short another payload, a tag cut short another version (qparam_fit). */
    int src_fit = qparam_fit(rawpath, "src", src, sizeof(src));
    int name_fit = qparam_fit(rawpath, "name", name, sizeof(name));
    int tag_fit = qparam_fit(rawpath, "tag", tagq, sizeof(tagq));
    if (src_fit < 0 || name_fit < 0 || tag_fit < 0) {
        send_status(fd, "400 Bad Request", "application/json",
                    QFIT_REFUSAL(src_fit < 0 ? src_fit : name_fit < 0 ? name_fit : tag_fit));
        return;
    }
    /* A PRESS SIGNS IT, NOTHING ELSE (3.99.5, B4): by=slot or self would pass the file off as
       adopted, by=bundle or boot as the boot's own copy to overwrite at the next power cycle. */
    qparam(rawpath, "by", byq, sizeof(byq));
    if (!pms_by_press(byq)) snprintf(byq, sizeof(byq), "phone");
    int run = qparam(rawpath, "run", rb, sizeof(rb)) && !strcmp(rb, "1");
    int replace_other = qparam(rawpath, "replace_other", rb, sizeof(rb)) && !strcmp(rb, "1");
    if (replace_other && !marked) {
        ilog("place: replace_other ignored - the request did not carry X-PMS-Request");
        replace_other = 0;
    }
    if (!fs_write_path_allowed(src)) {
        send_status(fd, "400 Bad Request", "application/json",
                    "{\"ok\":false,\"error\":\"bad_src\",\"detail\":\"Send the payload to this "
                    "console first, into /data/, /user/download/ or a USB drive, then place it from "
                    "there.\"}");
        return;
    }
    /* THE BYTES DECIDE, NOT THE NAME, and in the PS5's order: where the file is, that it is there,
       its size, what it is - and only then whether its name can be one. The name was asked first,
       so a real ELF sent as "x" or "My Payload" was refused as bad_name, and a renamed archive got
       that same answer instead of the not_an_elf the page is written against. */
    struct stat ss;
    if (stat(src, &ss) != 0 || !S_ISREG(ss.st_mode) || ss.st_size <= 0) {
        send_status(fd, "404 Not Found", "application/json",
                    "{\"ok\":false,\"error\":\"no_such_file\",\"detail\":\"That file is not on "
                    "this console - send it again.\"}");
        return;
    }
    /* SIZE BEFORE ANYTHING ELSE IS DONE WITH IT. Whatever started with \x7fELF used to pass, so a
       file of hundreds of MB named .elf was copied into /data/payloads, and with run=1
       gh_send_payload read it whole into a heap this file calls tight - and then reported that the
       payload "is not on this console". 413, as the PS5 answers it. */
    if (ss.st_size > P4_PAYLOAD_MAX) {
        send_status(fd, "413 Payload Too Large", "application/json",
                    "{\"ok\":false,\"error\":\"too_big\",\"detail\":\"That file is too big to be "
                    "a payload, so it was not placed.\"}");
        return;
    }
    if (!name[0]) {
        const char *b = strrchr(src, '/');
        /* Cut to the buffer on purpose: a name that long is refused just below anyway. */
        snprintf(name, sizeof(name), "%.*s", (int)sizeof(name) - 1, b ? b + 1 : src);
    }
    p4_payload_name_fix(name, sizeof(name));
    /* ONE NAME PER PAYLOAD (4.0.0, CONTRACT E5): a catalogued .bin lands under its file_as, whatever its
       release named it - ps4debug-ng_v1.3.4_release_2026-11-05.bin is placed as ps4debug-ng.bin */
    p4_file_as(name, name, sizeof(name));
    /* THE ELF GATE (4.0.0, CONTRACT B4): an ELF is placed only when it is a payload - a plugin and a
       program built for another machine are refused here, before a byte is written, with the page's
       own sentence. A file that is no ELF keeps 3.99.4's rule: a .bin under 8 MiB. */
    int ek = p4_file_elf_kind(src, NULL);
    if (ek == PMS_ELF_PRX || ek == PMS_ELF_WRONG_ARCH) {
        p4_send_run_refused(fd, ek == PMS_ELF_PRX ? P4_RUN_PLUGIN : P4_RUN_WRONG_ARCH, P4_RUN_CTX_NOT_PLACED);
        return;
    }
    int is_elf = ek == PMS_ELF_PAYLOAD;
    int small_bin = path_ext_is(name, ".bin") && ss.st_size < P4_RAW_BIN_MAX;
    if (!is_elf && !small_bin) {
        send_status(fd, "400 Bad Request", "application/json",
                    "{\"ok\":false,\"error\":\"not_an_elf\",\"detail\":\"That is not a payload - "
                    "a payload is an .elf file, or a .bin under 8 MB.\"}");
        return;
    }
    if (!p4_payload_name_ok(name)) {
        send_status(fd, "400 Bad Request", "application/json",
                    "{\"ok\":false,\"error\":\"bad_name\",\"detail\":\"Give the payload a plain "
                    "file name, such as ftpsrv.elf.\"}");
        return;
    }
    char dst[700] = {0}, fsha[65] = {0}, mirror[700] = {0}, stem[128] = {0};
    int temp = !strncmp(src, P4_UPLOAD_TEMP, strlen(P4_UPLOAD_TEMP));
    int elf_name = path_ext_is(name, ".elf");
    int was_running = 0;
    mkdir("/data", 0777);
    mkdir(GH_PAYLOAD_DIR, 0777);
    if (elf_name) {
        /* AN .elf GOES WHERE EVERY OTHER WRITER PUTS ONE (3.99.5, A1.1/B2): GoldHEN's primary copy of
           its stem, the copy in our own folder, and the record (p4_place_elf). Running by the A1 rule,
           asked before the staging lock. */
        p4_stem(name, stem, sizeof(stem));
        /* THE PS5'S BUILD OF THE SHOP IS NOT PLACED HERE: it would land on PKG-MUTANT-SHOP-PS4.elf,
           our stem's primary, which GoldHEN starts at boot - and the PS5's ELF does not run here. */
        if (!strcmp(stem, P4_OURS_STEM) && !p4_ours_ps4_name(name)) {
            send_status(fd, "400 Bad Request", "application/json",
                        "{\"ok\":false,\"error\":\"wrong_console\",\"detail\":\"That is the PS5's build "
                        "of the shop, and it does not run on a PS4. Send PKG-MUTANT-SHOP-PS4.elf "
                        "instead.\"}");
            return;
        }
        was_running = (p4_stem_running(stem) == 1);
        char held[P4_FROM_MAX];
        int prc = p4_place_elf(src, name, stem, tagq, byq, was_running,
                               replace_other ? P4_PUB_REPLACE_OTHER : 0, dst, sizeof(dst), fsha, mirror,
                               sizeof(mirror), held, sizeof(held));
        if (prc == P4_ERR_OTHER_PROJECT || prc == P4_ERR_UNPROVEN) {
            p4_send_kept(fd, prc, stem, held, NULL);     /* the upload stays, for the second press */
            return;
        }
        if (prc != 0) {
            send_status(fd, "500 Internal Server Error", "application/json",
                        "{\"ok\":false,\"error\":\"stage_failed\",\"detail\":\"The payload "
                        "could not be put into /data/payloads - the console's storage may be "
                        "full.\"}");
            return;
        }
        /* The upload was only ever a way to get the bytes here. */
        if (temp && strcmp(src, dst) && strcmp(src, mirror)) unlink(src);
    } else {
        /* A .bin (accepted under 8 MB without ELF magic) KEEPS 3.99.4's OWN COPY into GoldHEN's
           folder under its own name - no PB_DIR mirror, no primary-copy rule (A1.1). */
        snprintf(dst, sizeof(dst), "%s/%s", GH_PAYLOAD_DIR, name);
        if (strcmp(src, dst)) {
            /* A TEMPORARY UPLOAD IS MOVED when it can be: same filesystem, so it is instant and
               never needs room for two copies. When the rename is refused - this console will not
               rename onto an existing file - it is copied over the old one instead, which never
               leaves the folder without that payload, and the upload is removed after. */
            pthread_mutex_lock(&g_stage_lock);
            int placed = temp && rename(src, dst) == 0;
            int bad = !placed && p4_copy_replace(src, dst) != 0;
            pthread_mutex_unlock(&g_stage_lock);
            if (bad) {
                send_status(fd, "500 Internal Server Error", "application/json",
                            "{\"ok\":false,\"error\":\"stage_failed\",\"detail\":\"The payload "
                            "could not be put into /data/payloads - the console's storage may be "
                            "full.\"}");
                return;
            }
            if (!placed && temp) unlink(src);
        }
    }
    ilog("payloads: placed %s in %s%s", name, GH_PAYLOAD_DIR, run ? " - starting it" : "");
    int ran = 0;
    char why[160] = {0};
    /* NEVER A SECOND INSTANCE: a payload that is already running is left to run, and the new copy
       is what starts next time.
       A RAW .bin IS STARTED ONLY WHEN IT IS KNOWN (4.0.0, CONTRACT E5): its sha is
       the catalogue's, or a catalogued delivery's note names it (p4_raw_bin_known). Anything else was
       placed - that is what a place is - and is not handed to the loader: 409 unknown-raw-payload,
       with :9090 never opened. CHECKED AND SENT FROM ONE OPEN FILE (p4_send_checked): what is
       handed over is what was checked, even when the file is replaced meanwhile. */
    if (run && !was_running) {
        /* SENT, fsha becomes the sha of the very bytes the loader took, for every kind (hashed
           as they were streamed) - a raw .bin's was "", an .elf's its place's, and a delivery that
           replaced the file between the place and this start is what ran; so the ran record (and the
           answer's "sha") name what went. Not sent, a raw .bin's is its vetted sha and an .elf's stays
           its place's. `ek` (the ELF gate's answer, spent) takes the vet's: this frame is past 4 KiB
           at -O0 already */
        ek = P4_RUN_OK;
        ran = p4_send_checked(dst, why, sizeof(why), &ek, fsha) == 0;
        if (ek != P4_RUN_OK) {
            ilog("payloads: %s was placed and not started - not a payload this console can name (%d)", name, ek);
            p4_send_run_refused(fd, ek, P4_RUN_CTX_PLACED);
            return;
        }
        if (!is_elf) p4_stem(name, stem, sizeof(stem));
        if (ran && (elf_name || !is_elf) && fsha[0] && stem[0]) ran_write(stem, fsha, dst, "place");
    }
    char det[400];
    if (!run)
        snprintf(det, sizeof(det), "Placed in /data/payloads - it is in the payload menu now.");
    else if (was_running)
        snprintf(det, sizeof(det), "Placed in /data/payloads. It was already running, so it was not "
                                   "started again.");
    else if (ran)
        snprintf(det, sizeof(det), "Placed in /data/payloads and sent to the payload loader.");
    else
        snprintf(det, sizeof(det), "Placed in /data/payloads, but it did not start - %s.", why);
    /* THE ANSWER ON THE HEAP (G5.2): two paths and a sentence pass 1 KB, and this runs on
       handle_post's stack. */
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_put(&o, "{\"ok\":true,");
    p4b_kv(&o, "slot", GH_PAYLOAD_DIR);
    p4b_put(&o, ",");
    p4b_kv(&o, "path", dst);
    p4b_put(&o, ",");
    p4b_kv(&o, "mirror", mirror);
    p4b_putf(&o, ",\"ran\":%s,\"already_running\":%s,", ran ? "true" : "false",
             (run && was_running) ? "true" : "false");
    p4b_kv(&o, "sha", fsha);
    p4b_put(&o, ",");
    p4b_kv(&o, "detail", det);
    p4b_put(&o, "}");
    send_json(fd, o.b && !o.bad ? o.b : "{\"ok\":true}");
    p4b_free(&o);
}

/* WHICH ROW A QUEUE VERB NAMES (3.99.5, CONTRACT C4/G0), from "/api/queue/<id>/<verb>": 0 the install
   slot ("console-local"), 1 a Payloads & Homebrews download ("console-dl-<n>", with *n), -1 no row of
   this console's - an empty id included. The verbs used to ignore the id, so a X on the download row
   reached the install slot, and on this console that is bgft_stop_fn on a running game install. */
static int p4_queue_row_of(const char *path, long long *n) {
    *n = 0;
    if (!path || strncmp(path, "/api/queue/", 11)) return -1;
    const char *id = path + 11, *sl = strchr(id, '/');
    size_t il = sl ? (size_t)(sl - id) : strlen(id);
    if (il == 13 && !strncmp(id, "console-local", 13)) return 0;
    if (il > 11 && !strncmp(id, "console-dl-", 11) && pms_num_parse(id + 11, il - 11, n) && *n > 0) return 1;
    *n = 0;
    return -1;
}

/* A console-dl-<n> row's buttons (C4, D2): X cancels THAT job only, Dismiss hides it (the id is kept,
   so the next job's row shows), Retry is refused - a download is started again from its tile, which
   knows the release, the asset and the targets (H32). */
static void p4_queue_dl_verb(int fd, const char *verb, long long n) {
    if (!strcmp(verb, "retry")) {
        send_json(fd, "{\"ok\":false,\"error\":\"A download is started again from its tile\"}");
        return;
    }
    if (!strcmp(verb, "dismiss")) {
        /* ONLY THE ROW A WINDOW CAN SHOW (CONTRACT 0.7). One id is kept, so a dismiss from a row a
           page or a PC had not yet repolled (its job long replaced - a PC's copy can be 30 s old)
           overwrote it and brought the newer, dismissed row back in D2 and A1, and so on every PC.
           The row shown is g_dlj's when it carries an item, else the last payloads job A1 still
           reports. Ids only grow within a run, so any other id has nothing left to hide: it is
           answered as done. */
        pthread_mutex_lock(&g_dlj_lock);
        const p4_dlj_t *shown = (g_dlj.item[0] && g_dlj.id > 0) ? &g_dlj
                              : (g_dlj_prev.item[0] && g_dlj_prev.id > 0) ? &g_dlj_prev : NULL;
        if (shown && n == (long long)shown->id) g_dlj_dismissed = shown->id;
        pthread_mutex_unlock(&g_dlj_lock);
        pl_gen_bump();
        send_json(fd, "{\"ok\":true,\"dismissed\":true}");
        return;
    }
    pthread_mutex_lock(&g_dlj_lock);
    int match = n > 0 && g_dlj.id == (int)n && g_dlj.active;
    int known = n > 0 && g_dlj.id == (int)n;
    if (match) g_dlj.cancel = 1;
    pthread_mutex_unlock(&g_dlj_lock);
    if (!known) {
        send_status(fd, "409 Conflict", "application/json", "{\"ok\":false,\"error\":\"not_current_job\"}");
        return;
    }
    send_json(fd, match ? "{\"ok\":true,\"cancelled\":true}" : "{\"ok\":true,\"cancelled\":false}");
}

static void handle_post(int fd, const char *rawpath, const char *body) {
    char path[1024];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *q = strchr(path, '?');
    if (q) *q = 0;

    /* THE DOCK'S PER-ROW BUTTONS. Without these the X, the retry arrow and the cancel cross were
       requests nothing answered - handle_post's fall-through sends 200 {}, which the page reads as
       a reply that simply did nothing.
       ONLY THE ROW NAMED (3.99.5, CONTRACT C4/G0): console-local is the install slot, with its three
       bodies below unchanged; console-dl-<n> is a download job (p4_queue_dl_verb); any other id is no
       row of this console's, so no button on a download row can stop, clear or re-run a game
       install. */
    if (!strncmp(path, "/api/queue/", 11) &&
        (strstr(path, "/cancel") || strstr(path, "/dismiss") || strstr(path, "/retry"))) {
        long long dln = 0;
        int kind = p4_queue_row_of(path, &dln);
        if (kind == 1) {
            const char *verb = strrchr(path, '/') + 1;
            p4_queue_dl_verb(fd, !strcmp(verb, "cancel") ? "cancel" : !strcmp(verb, "dismiss") ? "dismiss"
                                                                                                : "retry", dln);
            return;
        }
        if (kind < 0) {
            send_json(fd, "{\"ok\":false,\"error\":\"no_such_row\"}");
            return;
        }
    }
    if (!strncmp(path, "/api/queue/", 11) && strstr(path, "/cancel")) {
        pthread_mutex_lock(&g_job_lock);
        int held = g_job.held;
        if (held) memset(&g_job, 0, sizeof(g_job));
        pthread_mutex_unlock(&g_job_lock);
        if (held) { send_json(fd, "{\"ok\":true,\"cancelled\":true}"); return; }
        /* A running one is stopped the same way /api/engine/cancel stops it: tell BGFT to stop,
           hand the task back, and mark the slot. Written out rather than shared with that route
           because that one is a GET branch in another function; two short copies of six lines beat
           a refactor of the dispatch while the console is in the middle of a release. */
        pthread_mutex_lock(&g_job_lock);
        OrbisBgftTaskId qt = g_job.task;
        int qact = g_job.active;
        pthread_mutex_unlock(&g_job_lock);
        int qrc = -1;
        if (qact && qt != BGFT_INVALID_TASK_ID && bgft_stop_fn) qrc = bgft_stop_fn(qt);  /* see /api/engine/cancel */
        if (qact) bgft_release(qt);
        pthread_mutex_lock(&g_job_lock);
        g_job_claim = 0;        /* see /api/engine/cancel */
        if (qact) { g_job.released = 1;
                    snprintf(g_job.state, sizeof(g_job.state), "error");
                    snprintf(g_job.msg, sizeof(g_job.msg), "Stopped from the shop"); }
        pthread_mutex_unlock(&g_job_lock);
        char qo[160];
        snprintf(qo, sizeof(qo), "{\"ok\":%s,\"stopped\":%s}",
                 qact ? "true" : "false", (qrc == 0) ? "true" : "false");
        send_json(fd, qo);
        return;
    }
    if (!strncmp(path, "/api/queue/", 11) && strstr(path, "/dismiss")) {
        pthread_mutex_lock(&g_job_lock);
        int running = g_job.active && strcmp(g_job.state, "installed") && strcmp(g_job.state, "error");
        if (!running) memset(&g_job, 0, sizeof(g_job));
        pthread_mutex_unlock(&g_job_lock);
        send_json(fd, running ? "{\"ok\":false,\"error\":\"That install is still running. "
                                "Let it finish, then this row will clear.\"}"
                              : "{\"ok\":true,\"dismissed\":true}");
        return;
    }
    if (!strncmp(path, "/api/queue/", 11) && strstr(path, "/retry")) {
        /* The slot still holds the url from the attempt that failed, which is the whole point of
           retry on a console with no PC: there is nothing to re-send from anywhere. */
        job_claim_out rq;
        long long rclaim = job_claim(JOB_CLAIM_RETRY, &rq);
        if (!rclaim) {
            send_json(fd, "{\"ok\":false,\"error\":\"There is nothing here to try again\"}");
            return;
        }
        const char *uri = rq.uri, *rcid = rq.cid, *rtype = rq.type, *rnm = rq.name;
        long long rsize = rq.size;
        char err[256] = {0};
        OrbisBgftTaskId task = BGFT_INVALID_TASK_ID;
        if (bgft_install_url(uri, rnm, rcid, rsize, rtype, err, sizeof(err), &task) != 0) {
            job_claim_abort(rclaim);
            char esc[300], out[420];
            json_escape(err, esc, sizeof(esc));
            snprintf(out, sizeof(out), "{\"ok\":false,\"error\":\"%s\"}", esc);
            send_json(fd, out);
            return;
        }
        pthread_mutex_lock(&g_job_lock);
        if (!job_claim_is_mine_locked(rclaim)) {   /* taken from us - see install_local_pkg */
            pthread_mutex_unlock(&g_job_lock);
            bgft_release(task);
            send_json(fd, "{\"ok\":false,"
                          "\"error\":\"That install was stopped before it started\"}");
            return;
        }
        g_job.held = 0; g_job.active = 1; g_job.task = task;
        g_job.job_id = now_ms(); g_job.started_ms = now_ms();
        job_set_kind_locked(rtype, rsize, rcid);      /* the same two facts a retry also needs */
        job_baseline_locked();
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        snprintf(g_job.msg, sizeof(g_job.msg), "The PS4 is downloading and installing it");
        g_job_claim = 0;
        pthread_mutex_unlock(&g_job_lock);
        send_json(fd, "{\"ok\":true,\"retried\":true}");
        return;
    }
    if (!strcmp(path, "/api/install")) {
        /* The companion normally drives /api/engine/install-spawn; this exists so the on-console
           page can install too, and takes the same {"url": "..."} the PS5 build takes. */
        char uri[1024] = {0};
        const char *u = body ? strstr(body, "\"url\"") : NULL;
        if (u) {
            const char *c = strchr(u, ':');
            if (c) {
                const char *s1 = strchr(c, '"');
                if (s1) {
                    const char *s2 = strchr(s1 + 1, '"');
                    if (s2 && (size_t)(s2 - s1 - 1) < sizeof(uri)) {
                        memcpy(uri, s1 + 1, (size_t)(s2 - s1 - 1));
                        uri[s2 - s1 - 1] = 0;
                    }
                }
            }
        }
        /* The same {"install_key":"local:<path>"} / {"path":"<path>"} the PS5 build takes, so the
           page does not need to know which console it is talking to. */
        if (!uri[0]) {
            char lk[1200] = {0};
            json_str_field(body ? body : "", "install_key", lk, sizeof(lk));
            if (strncmp(lk, "local:", 6))
                json_str_field(body ? body : "", "path", lk, sizeof(lk));
            else
                memmove(lk, lk + 6, strlen(lk + 6) + 1);
            if (lk[0] == '/') { install_local_path(fd, lk); return; }
        }
        if (!uri[0]) { send_json(fd, "{\"ok\":false,\"error\":\"no package was named\"}"); return; }

        /* "+ QUEUE" MEANS LATER. This build ignored `mode` and installed on the spot, so the one
           button whose whole purpose is to postpone an install started one - and since
           install_local_pkg refuses a second while the first runs, every further queue press then
           answered with a red error on a console that was doing exactly what it was told. */
        char mode[24] = {0};
        json_str_field(body ? body : "", "mode", mode, sizeof(mode));
        char nm[160] = {0};
        json_str_field(body ? body : "", "name", nm, sizeof(nm));
        /* The companion and the page both send these; without them BGFT refuses the task. Falling
           back to the file name is what the old code did ALONE, and it is only ever right when the
           name happens to carry a full content id. */
        char cid[64] = {0}, ptype[8] = {0};
        json_str_field(body ? body : "", "content_id", cid, sizeof(cid));
        json_str_field(body ? body : "", "type", ptype, sizeof(ptype));
        long long psize = json_num_field(body ? body : "", "size");
        if (!cid[0]) pkg_content_id_from_url_name(uri, cid, sizeof(cid));
        /* ASK THE CONSOLE BEFORE REFUSING. Both busy checks below are only as true as the last
           poll: nothing in this process advances g_job.state on its own - it moves when a route
           reads it - so an install that finished while nobody was looking at the page leaves the
           slot still saying "downloading". Both guards then answer "An install is already running
           on this PS4" on a console that is doing nothing, and the guard that exists to stop a
           second install from orphaning the first becomes a lock-out that only a reload clears.
           Every other busy check in this file refreshes first (install_local_pkg, the direct lane,
           /api/engine/install-spawn); these two were the pair that did not. */
        job_refresh();
        if (!strcmp(mode, "queued")) {
            pthread_mutex_lock(&g_job_lock);
            int busy = g_job.active && strcmp(g_job.state, "installed") && strcmp(g_job.state, "error");
            if (!busy) {
                memset(&g_job, 0, sizeof(g_job));
                /* "NO TASK" IS -1 EVERYWHERE, NEVER 0. memset leaves task at 0, and 0 is a value
                   BGFT really does issue - the sweepers accept it, and observed ids are small
                   (00000075, 00000077). Only -1 is guarded, so a zeroed slot that ever reached a
                   stop call would be asking the service to stop somebody else's task. Nothing
                   reaches one today, because a held row is not active; this makes that safety a
                   property of the struct rather than of the routes that read it. */
                g_job.task = BGFT_INVALID_TASK_ID;
                g_job.held = 1;
                g_job.job_id = now_ms();
                snprintf(g_job.uri, sizeof(g_job.uri), "%s", uri);
                snprintf(g_job.name, sizeof(g_job.name), "%s", nm);
                snprintf(g_job.want_cid, sizeof(g_job.want_cid), "%s", cid);
                snprintf(g_job.want_type, sizeof(g_job.want_type), "%s", ptype);
                g_job.want_size = psize;
                pkg_content_id_from_url_name(uri, g_job.tid, sizeof(g_job.tid));
                snprintf(g_job.state, sizeof(g_job.state), "idle");
                snprintf(g_job.msg, sizeof(g_job.msg), "Waiting to start");
            }
            pthread_mutex_unlock(&g_job_lock);
            if (busy) {
                send_json(fd, "{\"ok\":false,\"busy\":true,"
                              "\"error\":\"An install is already running on this PS4\"}");
                return;
            }
            send_json(fd, "{\"ok\":true,\"queued\":true,\"held\":true,"
                          "\"message\":\"Added to the queue - press Start queue when you are ready\"}");
            return;
        }

        /* ONE INSTALL AT A TIME, and this route did not check. A second request overwrote the
           job slot wholesale, so the BGFT task the FIRST one started was orphaned: it carried on
           downloading while the shop's progress, its finished check and its cancel button all
           described the second package. install_local_pkg has had this guard for a while; the url
           branch never got it. The PS5 build refuses the second request outright, and so does
           this now - with the same sentence the local lane uses. */
        long long iclaim = job_claim(JOB_CLAIM_FRESH, NULL);
        if (!iclaim) {
            send_json(fd, "{\"ok\":false,\"busy\":true,"
                          "\"error\":\"An install is already running on this PS4\"}");
            return;
        }

        char err[256] = {0};
        OrbisBgftTaskId task = BGFT_INVALID_TASK_ID;
        /* The content id, the size and the package type, not four empty arguments. This call
           passed "" and 0 and then reported the console's refusal as if the package were at
           fault. */
        if (bgft_install_url(uri, nm, cid, psize, ptype, err, sizeof(err), &task) != 0) {
            job_claim_abort(iclaim);
            char esc[300], out[500];
            json_escape(err, esc, sizeof(esc));
            snprintf(out, sizeof(out), "{\"ok\":false,\"error\":\"%s\"}", esc);
            send_json(fd, out);
            return;
        }
        pthread_mutex_lock(&g_job_lock);
        if (!job_claim_is_mine_locked(iclaim)) {   /* taken from us - see install_local_pkg */
            pthread_mutex_unlock(&g_job_lock);
            bgft_release(task);
            send_json(fd, "{\"ok\":false,"
                          "\"error\":\"That install was stopped before it started\"}");
            return;
        }
        memset(&g_job, 0, sizeof(g_job));
        g_job.active = 1; g_job.task = task; g_job.job_id = now_ms(); g_job.started_ms = now_ms();
        g_job.expect = psize;
        snprintf(g_job.name, sizeof(g_job.name), "%s", nm);
        snprintf(g_job.uri, sizeof(g_job.uri), "%s", uri);
        pkg_content_id_from_url_name(uri, g_job.tid, sizeof(g_job.tid));
        /* THE CATEGORY AND THE BASELINE, which this one lane was starting without.
         *
         * Without a baseline g_job.base_had/base_size/base_mtime stay 0, and job_refresh's
         * `replaced` test is then true on the FIRST poll for any title that already has a file on
         * disk - so a reinstall, an update or an add-on flipped to "installed" while the download
         * was still running. A false success, of exactly the class this project has been caught by
         * before, and the reason the rule is that nothing counts as finished until app.pkg CHANGES.
         * Without the category, title_proof_facts also looks for the wrong file: an update proved
         * by the base game's app.pkg is a job that can never fail honestly.
         *
         * The other three lanes have done both since they were written; this one was missed
         * because it fills the slot by hand instead of sharing their block. */
        if (!strcmp(ptype, "PS4GP"))      snprintf(g_job.cat, sizeof(g_job.cat), "gp");
        else if (!strcmp(ptype, "PS4AC")) snprintf(g_job.cat, sizeof(g_job.cat), "ac");
        else if (!strcmp(ptype, "PS4GD")) snprintf(g_job.cat, sizeof(g_job.cat), "gd");
        job_baseline_locked();
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        g_job_claim = 0;
        pthread_mutex_unlock(&g_job_lock);
        send_json(fd, "{\"ok\":true,\"queued\":true}");
        return;
    }
    /* THE QUEUE BUTTONS ARE POSTs AND THEIR HANDLERS ARE GET BRANCHES, so Start queue and Clear
       both fell through to the 200 {} at the bottom of this function: two dead buttons on any page
       a PS4 serves, answering exactly like a success. Found while racing this route - the race test
       drives them with GET and passed, then the same two calls by POST did nothing at all. The PS5
       build delegates these the same way, for the same reason. */
    if (!strcmp(path, "/api/queue/start") || !strcmp(path, "/api/queue/clear")) {
        handle_get(fd, rawpath, NULL);
        return;
    }
    /* AND THE SAME TRAP, THIRD TIME: every /api/fs/ operation except write lives in the GET half,
       so a POST to /api/fs/delete or /api/fs/mkdir fell through to the bare 200 {} at the bottom
       of this function. Found while cleaning up after a test wrote a file to the console and then
       could not remove it - the delete answered {} and the caller read that as a success, which
       is exactly how the queue buttons and the Save button failed before it. Write itself never
       gets here: conn_serve hands it to the upload, where the request body is still in hand, and
       a POST check is answered by post_dispatch.
       EVERY OTHER /api/fs/ NAME TOO (3.99.4). The test here let "/api/fs/writeX" past by its first
       13 bytes, down to the bare 200 {} below; fs_route answers it 404 "unknown fs op" now, the
       PS5's answer for an operation that does not exist. These POSTs stay served - the page's Send
       removes a staged package with POST /api/fs/delete once it is installed. */
    if (!strncmp(path, "/api/fs/", 8)) {
        /* NULL, not `body`. handle_get's third argument is the RAW REQUEST TEXT - fs_send_read
           reads the Range header out of it - and handing it a POST body instead would have it
           looking for a header inside somebody's JSON. NULL is what "this caller has no request
           text" means everywhere else in this file. */
        handle_get(fd, rawpath, NULL);
        return;
    }
    /* THE SAVE BUTTON PAINTED GREEN AND SAVED NOTHING, and only the POST half of it. handle_get
       already answers /api/config with saved:false, which is what makes Settings show its
       read-only banner instead of live fields - but the page SAVES with a POST, and a POST for
       that path fell through to the 200 {} at the bottom of this function. No `saved`, no
       `on_console`: the page read that as a save that had worked, painted a green tick, and then
       the next poll refilled every field from a config that had never changed. These settings live
       in the PC's config.json and this console has nowhere to put them, so both verbs now answer
       the same sentence - which is the one the PS5 build answers too. */
    if (!strcmp(path, "/api/config")) {
        send_json(fd, "{\"ok\":true,\"saved\":false,\"on_console\":true,\"platform\":\"ps4\"}");
        return;
    }
    /* THE GAME PANEL'S TWO DESTRUCTIVE VERBS, IN WORDS RATHER THAN {}.
     *
     * The GET side of these has said "not on a PS4" for a while. The POST side - which is how the
     * page actually sends both of them - fell through to the bare {} at the end of this function,
     * and the two buttons read that reply differently and were both wrong for it. Delete tests
     * ok===false, so {} took the SUCCESS branch: the panel said the copy had been removed from the
     * console and reloaded the library, about a game nothing had touched. Move tests !ok, so it
     * showed its own fallback sentence and the owner was told the move could not be started with
     * no reason given.
     *
     * The page shows message-or-error out of the body, so the reason has to be IN the reply. It is
     * word for word the sentence the GET side already gives, because the same button must not get
     * two different answers depending on which verb carried it. */
    if (!strcmp(path, "/api/move") || !strcmp(path, "/api/game/delete") ||
        !strcmp(path, "/api/game/delete-backup")) {
        send_json(fd, "{\"ok\":false,\"unsupported\":true,\"platform\":\"ps4\","
                      "\"error\":\"Game backups are a PS5 feature - a PS4 game is installed "
                      "or it is not there\"}");
        return;
    }
    if (!strcmp(path, "/api/engine/agent")) {
        /* Switch the load-safe agent on or off.
             {"enabled":0}                      -> off everywhere: unlist and delete the file.
             {"enabled":1,"title":"CUSA01589"}  -> list for THAT ONE game only (a [TID] section).
                                                   The safe way to switch it on: no other game and
                                                   no other plugin the owner runs is touched, so if
                                                   anything is still wrong the blast radius is that
                                                   single title. This is what the first live test
                                                   uses. Takes effect the next time that game starts.
             {"enabled":1}                      -> list under [default] (every game). For after a
                                                   per-title test has proven it safe.
             {"enabled":1,"all_games":1}        -> the same thing, said out loud. Required, see below.
           A game already running does not pick this up - the loader reads plugins.ini at launch -
           so the message says to start the game. */

        /* THE KEY IS MANDATORY. It used to default to 1, so a POST with no body, an empty {}, or a
           misspelled {"enable":0} armed the helper for EVERY game - json_num_after returns its
           default for a NULL or empty body, an absent key, a literal null, and for any value that is
           not a bare number or true/false, including the STRING "0". The default is not moved to 0
           either: that would turn the same malformed POST into a silent agent_purge() and wipe a
           per-title arm somebody set up by hand. A sentinel is the only answer that cannot be wrong
           in one direction or the other. */
        /* {"autoarm":0|1} on its own switches the decision itself, without touching anything else.
           Off writes the marker and purges; on removes it and arms what should be armed. */
        long aa_l = json_num_after(body, "autoarm", -1);
        if (aa_l == 0 || aa_l == 1) {
            if (aa_l == 0) {
                int f = open(AUTOARM_OFF_PATH, O_WRONLY | O_CREAT | O_TRUNC, 0777);
                if (f >= 0) { (void)!write(f, "off\n", 4); close(f); }
                int n2 = agent_purge();
                char o[420];
                snprintf(o, sizeof(o),
                         "{\"ok\":true,\"platform\":\"ps4\",\"autoarm\":false,\"removed\":%d,"
                         "\"message\":\"The helper will not switch itself on any more. It is off now "
                         "for every game.\"}", n2);
                send_json(fd, o);
            } else {
                unlink(AUTOARM_OFF_PATH);
                int armed = agent_autoarm_reconcile();
                char o[460];
                snprintf(o, sizeof(o),
                         "{\"ok\":%s,\"platform\":\"ps4\",\"autoarm\":true,\"armed\":%d,"
                         "\"message\":\"The helper will switch itself on for games that have cheats. "
                         "%d game%s ready - start one and cheats will work.\"}",
                         armed >= 0 ? "true" : "false", armed,
                         armed < 0 ? 0 : armed, armed == 1 ? "" : "s");
                send_json(fd, o);
            }
            return;
        }

        long want_l = json_num_after(body, "enabled", -1);
        if (want_l != 0 && want_l != 1) {
            send_json(fd, "{\"ok\":false,\"platform\":\"ps4\",\"error\":\"This request has to "
                          "say \\\"enabled\\\":0 or \\\"enabled\\\":1 - it is not guessed\"}");
            return;
        }
        int want = (int)want_l;
        if (!want) {
            int n = agent_purge();
            char o[420];
            snprintf(o, sizeof(o),
                     "{\"ok\":true,\"platform\":\"ps4\",\"enabled\":false,\"removed\":%d,"
                     "\"message\":\"The in-game helper is off and its file removed.\"}", n);
            send_json(fd, o);
            return;
        }
        char tid[24] = {0};
        json_str_after(body, "title", tid, sizeof(tid));
        int rc;
        char o[600];
        if (tid[0]) {
            rc = agent_enable_for_title(tid);
            snprintf(o, sizeof(o),
                     "{\"ok\":%s,\"platform\":\"ps4\",\"enabled\":%s,\"scope\":\"title\","
                     "\"title\":\"%s\",\"message\":\"%s\"}",
                     rc == 0 ? "true" : "false", rc == 0 ? "true" : "false", tid,
                     rc == 0 ? "The in-game helper is on for this game. Start it (or close and "
                               "reopen it) and the cheats panel will work."
                             : "The plugin list could not be written.");
        } else if ((int)json_num_after(body, "all_games", 0) != 1) {
            /* ASK FOR THIS ONE OUT LOUD. Without a title, this arms the helper inside every game the
               console runs, and that is not something to reach by leaving a field out. It gets its
               own sentence rather than falling through to "The plugin list could not be written.",
               which would be a false cause for a deliberate refusal. */
            send_json(fd, "{\"ok\":false,\"platform\":\"ps4\",\"scope\":\"default\","
                          "\"error\":\"This would switch the in-game helper on for every game. "
                          "Turn it on for one game first by naming its title, or say "
                          "\\\"all_games\\\":1 if that is really what you want\"}");
            return;
        } else {
            if (agent_deploy() == 0) rc = agent_set_enabled(1); else rc = -1;
            snprintf(o, sizeof(o),
                     "{\"ok\":%s,\"platform\":\"ps4\",\"enabled\":%s,\"scope\":\"default\","
                     "\"message\":\"%s\"}",
                     rc == 0 ? "true" : "false", rc == 0 ? "true" : "false",
                     rc == 0 ? "The in-game helper is on for all games. Start a game (or close and "
                               "reopen one) to use cheats."
                             : "The plugin list could not be written.");
        }
        send_json(fd, o);
        return;
    }
    if (!strncmp(path, "/api/mods/", 10)) {
        char tid[24] = {0};
        const char *rest = path + 10;
        size_t i = 0;
        while (rest[i] && rest[i] != '/' && i < sizeof(tid) - 1) { tid[i] = rest[i]; i++; }
        tid[i] = 0;
        const char *action = rest[i] == '/' ? rest + i + 1 : "";
        for (char *c = tid; *c; c++) {
            if (!((*c >= 'A' && *c <= 'Z') || (*c >= 'a' && *c <= 'z') ||
                  (*c >= '0' && *c <= '9') || *c == '-' || *c == '_')) { *c = 0; break; }
        }
        if (!tid[0]) { send_json(fd, "{\"ok\":false,\"error\":\"bad title\"}"); return; }

        /* Kept only so an older page's "select" call still gets a sane answer: this engine
           resolves the cheat file per request and has no document to select. */
        if (!strcmp(action, "select")) { send_json(fd, "{\"ok\":true,\"selected\":true}"); return; }

        /* A game PATCH is not a cheat - it comes from the XML library and is applied once rather
           than toggled - so it is handled BEFORE the cheat-file lookup. On the PS5 this ordering
           was load-bearing for a real bug: "apply" had been a silent alias for "toggle", which
           would flip an unrelated cheat the moment a title turned out to have patches. */
        if (!strcmp(action, "apply") || !strcmp(action, "unapply")) {
            char o[1400];
            ps4_patch_action_json(tid, (int)json_num_after(body, "index", 0),
                                  (int)json_num_after(body, "force", 0),
                                  (int)json_num_after(body, "dry", 0),
                                  !strcmp(action, "unapply"), o, sizeof(o));
            send_json(fd, o);
            return;
        }

        /* THE SAME FILE THE PANEL LISTED. A mod is applied by its INDEX, so if the page is showing
           one version's cheats and this resolves another version's file, index i is a different cheat
           - applied, and reported ok:true under the name the page thinks it pressed. The version
           travels with the request for exactly that reason, and a version the library cannot match
           exactly is refused rather than approximated. */
        char wver[48] = {0};
        json_str_after(body, "version", wver, sizeof(wver));
        char file[600];
        int frc = mods_file_for_req(tid, wver, file, sizeof(file));
        if (frc == -2) {
            char ev[110], o[520];
            json_escape(wver, ev, sizeof(ev));
            snprintf(o, sizeof(o),
                     "{\"ok\":false,\"platform\":\"ps4\",\"error\":\"no_cheat_file_for_version\","
                     "\"version\":\"%s\",\"message\":\"There is no cheat file for that version of "
                     "this game, so nothing was changed. Pick a version the list offers.\"}", ev);
            send_json(fd, o);
            return;
        }
        if (frc != 0) {
            send_json(fd, "{\"ok\":false,\"error\":\"no_local_cheat_found\"}");
            return;
        }
        char rtid[24] = {0};
        pid_t pid = 0; intptr_t base = 0;
        if (running_game(rtid, sizeof(rtid), &pid, &base) != 0 || strcmp(rtid, tid)) {
            /* TWO CAUSES, ONE SYMPTOM - AND THEY ARE TOLD APART HERE rather than described as a
               pair and left to the owner to work out which they have. running_game() answers no
               both when nothing is running and when the helper is not inside the game that is,
               but running_title_id() is a separate fact that does not need the helper at all.
               Saying "start the game first" to somebody looking at that game on their television
               is the kind of wrong answer that sends people hunting through cheat files. */
            char cur[24] = {0};
            running_title_id(cur, sizeof(cur));
            if (cur[0] && !strcmp(cur, tid)) {
                /* The game is running but the agent is not inside it - it was not listed before
                   this game launched. Enable the helper for this title in the app and start the
                   game again. */
                send_json(fd, "{\"ok\":false,\"error\":\"helper_not_loaded\",\"platform\":\"ps4\","
                              "\"why\":\"helper_not_loaded\",\"message\":\"Turn the in-game helper "
                              "on for this game in the app, then close the game and open it again "
                              "- cheats load with the game.\"}");
            } else if (cur[0]) {
                send_json(fd, "{\"ok\":false,\"error\":\"other_game_running\",\"platform\":\"ps4\","
                              "\"message\":\"A different game is running - cheats are written "
                              "into the memory of the game that is actually on screen.\"}");
            } else {
                send_json(fd, "{\"ok\":false,\"error\":\"game_not_running\",\"platform\":\"ps4\","
                              "\"message\":\"Start the game first - cheats are written into its "
                              "live memory.\"}");
            }
            return;
        }

        if (!strcmp(action, "disable-all")) {
            int non_json = 0;
            char *doc = cheat_load_doc(file, &non_json);
            if (!doc) { send_json(fd, "{\"ok\":false,\"error\":\"cannot read cheat file\"}"); return; }
            int reverted = 0, already = 0, failed = 0;
            const char *from = mods_array_start(doc);
            for (int m = 0; from && m < CHEAT_MAX_MODS; m++) {
                const char *end = NULL;
                const char *blk = next_mod_block(from, &end);
                if (!blk) break;
                from = end;
                char detail[200] = {0};
                int rc = cheat_apply_blk(doc, non_json, blk, end, m, 0, pid, base, 0, 0,
                                         detail, sizeof(detail));
                if (rc > 0) reverted++;
                else if (rc == 0) already++;
                else failed++;
            }
            /* AND THE MASTER CODE, LAST. Every mod that was patching the master's own routine has
               just been put back, so the routine itself is no longer needed. Only the Trainer form
               can go: it documents the bytes it replaced. The json form answers "the file does not
               say what was there before it" and stays until the game is closed, which is exactly what
               the panel tells that owner. */
            char mrem[120] = {0};
            int master_gone = cheat_master_off(doc, pid, base, non_json, mrem, sizeof(mrem));
            if (mrem[0]) ilog("cheats: %s", mrem);
            free(doc);
            char o[260];
            snprintf(o, sizeof(o),
                     "{\"ok\":true,\"disabled\":%d,\"already_off\":%d,\"failed\":%d,"
                     "\"master_removed\":%s}",
                     reverted, already, failed, master_gone > 0 ? "true" : "false");
            send_json(fd, o);
            if (failed)
                notifyf("Cheats turned off\n%d undone, %d would not undo - close the game to "
                        "clear those completely", reverted, failed);
            else if (reverted)
                notifyf("All cheats turned off\n%d change%s put back to the game's original code",
                        reverted, reverted == 1 ? "" : "s");
            else
                notify("No cheats were on\nNothing needed changing");
            return;
        }

        if (!strcmp(action, "toggle")) {
            int idx  = (int)json_num_after(body, "index", 0);
            int want = (int)json_num_after(body, "on", 1);
            int force = (int)json_num_after(body, "force", 0);
            char nm[200] = {0};
            json_str_after(body ? body : "", "name", nm, sizeof(nm));
            char detail[200] = {0};
            int rc = cheat_apply_mod(file, idx, want, pid, base, force, 0, detail, sizeof(detail));
            const char *what = nm[0] ? nm : "Cheat";
            cheat_result_toast(what, want, rc, detail, rtid);
            char ed[300], o[1100];
        /* A SENTENCE FOR THE OWNER, alongside the numbers for us. Without it errText() in the page
           falls through to `detail` and toasts "entries=3 written=0 skipped=0 failed=3". It is left
           out entirely when there is nothing to explain, so a success carries no message at all. */
            char msg[420] = {0}, emsg[500];
            cheat_rc_message(rc, detail, want, msg, sizeof(msg));
            json_escape(detail, ed, sizeof(ed));
            json_escape(msg, emsg, sizeof(emsg));
            snprintf(o, sizeof(o),
                     "{\"ok\":%s,\"rc\":%d,\"mod\":%d,\"on\":%d,\"pid\":%d,\"base\":\"0x%llx\","
                     "\"detail\":\"%s\"%s%s%s}",
                     rc >= 0 ? "true" : "false", rc, idx, want, (int)pid,
                     (unsigned long long)base, ed,
                     msg[0] ? ",\"message\":\"" : "", msg[0] ? emsg : "", msg[0] ? "\"" : "");
            send_json(fd, o);
            return;
        }
        send_json(fd, "{\"ok\":false,\"error\":\"unknown action\"}");
        return;
    }
    if (!strncmp(path, "/api/cheat", 10) || !strncmp(path, "/api/mods", 9) ||
        !strncmp(path, "/api/patch", 10)) {
        send_json(fd, "{\"ok\":false,\"unsupported\":true,\"platform\":\"ps4\","
                      "\"error\":\"This particular cheat route is not implemented on the PS4 yet\"}");
        return;
    }
    /* THE PANEL'S WRITE ROUTES LIVE ON THE COMPANION, AND SAYING SO IS BETTER THAN SAYING NOTHING.
       Download, send, seed and install all need the owner's folder, so neither console serves
       them. Measured: this build answered POST /api/payloads/get with "{}", which gives the page
       nothing to show but its generic "That did not work", while the PS5 build has answered
       "not supported on console" for a while - a sentence the page already handles.

       SCOPED TO THIS FAMILY ON PURPOSE. The blanket "{}" below is not a mistake in general:
       seventeen places in web/index.html treat an explicit ok:false differently from an empty
       object, and some call routes opportunistically that this console does not serve. Making the
       blanket answer explicit would turn silent fall-through into error toasts all over the app.
       /api/payloads/load and /api/payloads/autostart are implemented and returned long ago.
       POST /api/payloads/place IS ANSWERED BY post_dispatch (4.0.0), which has the request's header:
       whether replace_other may be honoured is read from its X-PMS-Request (R14). */
    if (!strncmp(path, "/api/payloads/", 14)) {
        send_json(fd, "{\"ok\":false,\"error\":\"not supported on console\"}");
        return;
    }
    send_json(fd, "{}");
}

/* ------------------------------------------------------------ self-extraction
   Loading a new payload delivers the current UI with it, exactly like the PS5 build. */

/* Is the file on disk already exactly these bytes? Size first (one stat), then the contents. */
static int web_file_same(const char *full, const unsigned char *data, unsigned int len,
                         char *tmp, size_t tsz) {
    struct stat st;
    if (stat(full, &st) != 0 || !S_ISREG(st.st_mode) || (unsigned long long)st.st_size != len)
        return 0;
    int fd = open(full, O_RDONLY);
    if (fd < 0) return 0;
    unsigned int off = 0;
    int same = 1;
    while (off < len) {
        size_t want = len - off;
        if (want > tsz) want = tsz;
        ssize_t r = read(fd, tmp, want);
        if (r <= 0 || memcmp(tmp, data + off, (size_t)r)) { same = 0; break; }
        off += (unsigned int)r;
    }
    close(fd);
    return same;
}

/* Where this build carries a file under exactly this path, or -1 when it does not. */
static int web_bundle_index(const char *path) {
    for (int i = 0; i < WEB_FILES_COUNT; i++)
        if (!strcmp(WEB_FILES[i].path, path)) return i;
    return -1;
}

/* One embedded file laid down in place. 0 when every byte went down. */
static int web_put_file(const char *full, const unsigned char *data, unsigned int len) {
    int fd = open(full, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return -1;
    unsigned int left = len;
    while (left > 0) {
        int w = (int)write(fd, data, left);
        if (w <= 0) break;
        data += w; left -= (unsigned)w;
    }
    close(fd);
    return left ? -1 : 0;
}

/* THE GZIP COPY KEEPS UP WITH ITS PAGE. serve_static sends <name>.gz only while it is at least as
 * new as <name>, so a copy that has fallen behind its page is never sent again, and every client
 * downloads the whole page instead of a third of it - for good, because nothing else would ever
 * touch that copy. `rel` is the plain file's path in the bundle and `full` where it lies.
 *   rewritten (extract_web just laid the page down): this build's copy is written again with it,
 *     even when the copy's own bytes are unchanged - a page pushed by hand, or a switch to another
 *     build and back, left the old copy behind, older than the page. A copy this build does not
 *     carry goes, so a compressed older page can never outlive the page.
 *   kept (the page already matched the bundle): the same bytes may have been written by something
 *     other than extract_web after the copy was laid down. The copy is written again only when it
 *     is missing or older than the page, so an ordinary reload still writes nothing.
 * config.js never has one (see extract_web), and a copy that does not go down whole is removed. */
static void web_gz_follow(const char *rel, const char *full, int rewritten) {
    char gzrel[400], gzfull[620];
    snprintf(gzrel, sizeof(gzrel), "%s.gz", rel);
    snprintf(gzfull, sizeof(gzfull), "%s.gz", full);
    int g = strcmp(rel, "config.js") ? web_bundle_index(gzrel) : -1;
    if (g < 0) {
        if (rewritten) unlink(gzfull);
        return;
    }
    if (rewritten) {
        if (web_put_file(gzfull, WEB_FILES[g].data, WEB_FILES[g].len) != 0) unlink(gzfull);
        return;
    }
    struct stat ps, gs;
    if (stat(full, &ps) != 0) return;
    if (stat(gzfull, &gs) == 0 && S_ISREG(gs.st_mode) && gs.st_mtime >= ps.st_mtime) return;
    if (web_put_file(gzfull, WEB_FILES[g].data, WEB_FILES[g].len) != 0) {
        unlink(gzfull);
        return;
    }
    /* SETTLED, EVEN WITH THE CLOCK BEHIND THE PAGE. A kept page can carry an mtime later than this
       console's clock - it was written while the clock ran ahead - and a copy written now is still
       older than that: never served, and written again (about 0.3 MB) on every load. So the copy
       takes whichever is later, the page's mtime or now. The page itself is not touched, so its
       ETag stands, and from then on the copy counts as at least as new as it. */
    struct timeval tv[2];
    time_t t = time(NULL);
    if (ps.st_mtime > t) t = ps.st_mtime;
    tv[0].tv_sec = tv[1].tv_sec = t;
    tv[0].tv_usec = tv[1].tv_usec = 0;
    utimes(gzfull, tv);
}

/* AN UNCHANGED FILE IS LEFT ALONE (3.99.4). This rewrote every file on every load, so each one's
 * mtime - and with it the ETag "<size>-<mtime>" - changed every time the ELF was loaded, and every
 * browser that had the page cached downloaded all 1.78 MB of it again instead of getting a 304.
 * Now a file whose size AND bytes already match the embedded copy is not touched. Reading it to
 * compare costs a read of the bundle's size once per load, against a write of the same and a full
 * re-download per client.
 *
 * THE BUNDLE CAN ALSO CARRY "<name>.gz" copies (see serve_static) and files one folder down
 * (lang/<code>.js); both are written like any other file, mkparents making the folder. Every plain
 * file, rewritten or kept, then has its copy brought into step by web_gz_follow, so a copy is never
 * older than its page and never a copy of an older one. */
static void extract_web(void) {
    mkdir("/data", 0777);
    mkdir(SHOP_DATA_DIR, 0777);
    mkdir(WEB_ROOT, 0777);
    int wrote = 0, kept = 0;
    char tmp_small[4096];
    char *tmp = (char *)malloc(65536);
    size_t tsz = tmp ? 65536 : sizeof(tmp_small);
    if (!tmp) tmp = tmp_small;
    for (int i = 0; i < WEB_FILES_COUNT; i++) {
        char full[600];
        snprintf(full, sizeof(full), "%s/%s", WEB_ROOT, WEB_FILES[i].path);
        mkparents(full);
        /* config.js is configuration, not build output: deploy writes the companion URL into it
           and overwriting it on every load would throw that away. A gzip copy of it is never laid
           down either - it would be a copy of the bundle's config, not of the one in use. */
        if (!strcmp(WEB_FILES[i].path, "config.js.gz")) continue;
        if (!strcmp(WEB_FILES[i].path, "config.js")) {
            struct stat cst;
            if (stat(full, &cst) == 0 && cst.st_size > 0) continue;
        }
        size_t pl = strlen(WEB_FILES[i].path);
        int is_gz = pl >= 3 && !strcmp(WEB_FILES[i].path + pl - 3, ".gz");
        if (web_file_same(full, WEB_FILES[i].data, WEB_FILES[i].len, tmp, tsz)) {
            kept++;
            if (!is_gz) web_gz_follow(WEB_FILES[i].path, full, 0);
            continue;
        }
        if (web_put_file(full, WEB_FILES[i].data, WEB_FILES[i].len) != 0) {
            /* A gzip copy that did not go down whole is removed: serve_static would send it. */
            if (is_gz) unlink(full);
            continue;
        }
        wrote++;
        if (!is_gz) web_gz_follow(WEB_FILES[i].path, full, 1);
    }
    if (tmp != tmp_small) free(tmp);
    ilog("web: %d file(s) written, %d already current, in %s", wrote, kept, WEB_ROOT);
}

/* ---------------------------------------------------------------------- main */

typedef struct { int fd; } conn_t;

/* ============================ WHO IS ALLOWED TO ASK ============================================
 *
 * THE PS4 BUILD HAD NONE OF THIS AND THE PS5 BUILD HAS HAD IT FOR A LONG TIME. Ported across
 * rather than invented: same helpers, same sentences, same rule.
 *
 * WHY IT MATTERS MORE HERE THAN IT SOUNDS. This server answers on every interface, as root, inside
 * a shared system daemon, and it sent "Access-Control-Allow-Origin: *" on its JSON. Without a
 * guard, ANY page the console's own browser happens to open - an ad frame on a game-wiki, a
 * shortened link, anything - can fire a state-changing GET at 127.0.0.1:8710 and READ the reply.
 * Not theoretical on this console: /api/quit takes the shop down, /api/notify puts arbitrary text
 * on the television, /api/engine/install-spawn takes a package URL of the caller's choosing, and
 * POST /api/fs/write writes any absolute path. The owner browses on this machine; that is the
 * whole point of the app.
 *
 * WHAT IT DOES NOT DO. A request with no Origin and no Referer is allowed: that is curl, the
 * companion, our own tools, and the console's own download service fetching /pkgfile/. The test is
 * only ever "if a page names itself, is that page from a private address".
 *
 * ONE TEST FOR AN ADDRESS, host_is_local, WHETHER A HOST LINE OR A PAGE NAMES IT (3.99.4). A page's
 * address had a helper of its own here that copied 127 bytes and stopped without a word, then read
 * the octets with sscanf - which took "http://+192.168.1.5", "http:// 10.0.0.1", "http://0010.0.0.1"
 * and "http://4294967306.0.0.1" (it wraps to 10.0.0.1), all refused by the PS5, and knew no
 * 169.254, so a same-site page on a link-local address was refused where the PS5 serves it.
 */

/* One header's value, from the header block only: a line that STARTS with `name` (lowercase, with
   its colon), before the blank line that ends the header - never the request target and never the
   body, which the page writes. NULL when there is none; *vlen is its length, blanks left out. */
static const char *req_header_value(const char *req, const char *name, size_t *vlen) {
    size_t nl = strlen(name);
    for (const char *p = req ? strchr(req, '\n') : NULL; p; p = strchr(p, '\n')) {
        p++;
        if (!*p || *p == '\r' || *p == '\n') return NULL;          /* the blank line: header over */
        if (strncasecmp(p, name, nl)) continue;
        const char *v = p + nl;
        while (*v == ' ' || *v == '\t') v++;
        const char *e = v;
        while (*e && *e != '\r' && *e != '\n') e++;
        while (e > v && (e[-1] == ' ' || e[-1] == '\t')) e--;
        *vlen = (size_t)(e - v);
        return v;
    }
    return NULL;
}

/* ORIGIN "null" OUTSIDE THE API - the static files only. `Origin: null` is what a sandboxed iframe
   or a data: URL on ANY website sends, and on every /api/ route and every OPTIONS it is refused
   outright (origin_is_opaque, in request_refused): the Sec-Fetch-Site this used to trust never
   reaches this console's plain-http private address - Chrome 155, measured on the PS5, sent a
   sandboxed frame's request with no Sec-Fetch header at all, exactly as an older browser does. What
   is left here is the page itself and its files, which keep the old rule: same-origin is our own
   page, none is the user typing an address, same-site is a page on the host this request named - a
   private address, unless it named this console by a public name - and no Sec-Fetch-Site at all is
   an older browser, this console's own among them. Anything else is another site. */
static int opaque_origin_ok(const char *req) {
    size_t vl = 0;
    const char *v = req_header_value(req, "sec-fetch-site:", &vl);
    if (!v) return 1;
    if (vl == 11 && !strncasecmp(v, "same-origin", 11)) return 1;
    if (vl == 4 && !strncasecmp(v, "none", 4)) return 1;
    if (vl == 9 && !strncasecmp(v, "same-site", 9)) {
        size_t hl = 0;
        const char *h = req_header_value(req, "host:", &hl);
        return h && host_is_local(h, hl);
    }
    return 0;
}

/* A PAGE WITH NO ORIGIN OF ITS OWN: Origin or Referer is "null", in any case - a sandboxed frame,
   a data: URL, or a page with a no-referrer policy POSTing a form, on any website. The UI never runs
   at one: the console's own page is same-origin and a phone's is a real private address. Read from
   the header block only, so neither the request target nor a body can say it, or unsay it. */
static int origin_is_opaque(const char *req) {
    static const char *HDRS[2] = { "origin:", "referer:" };
    for (int k = 0; k < 2; k++) {
        size_t vl = 0;
        const char *v = req_header_value(req, HDRS[k], &vl);
        if (v && vl == 4 && !strncasecmp(v, "null", 4)) return 1;
    }
    return 0;
}

/* The page's address, when it gave one, is one of the names the API answers to (host_is_local -
   the test the Host line meets, so a page whose answers may be read, cors_origin_ok, is never
   refused here). The host ends at its path, query or fragment. Only the header block is read: an
   upload's body arrives in the same buffer, and a file that happened to hold the line
   "Origin: http://evil.example" used to have the upload refused (fixed as on the PS5). */
static int request_origin_ok(const char *req) {
    static const char *HDRS[2] = { "origin:", "referer:" };
    for (int k = 0; k < 2; k++) {
        size_t vl = 0;
        const char *h = req_header_value(req, HDRS[k], &vl);
        if (!h) continue;
        const char *end = h + vl;
        if (vl == 4 && !strncmp(h, "null", 4)) {
            /* No origin of its own - outside the API; see opaque_origin_ok. */
            if (!opaque_origin_ok(req)) return 0;
            continue;
        }
        const char *hostp = h;
        const char *sep = strstr(h, "://");
        if (sep && sep < end) hostp = sep + 3;
        const char *hend = hostp;
        while (hend < end && *hend != '/' && *hend != '?' && *hend != '#') hend++;
        if (!host_is_local(hostp, (size_t)(hend - hostp))) return 0;
    }
    return 1;
}

/* The browser's own statement of HOW a request was made.
 *
 * request_origin_ok() lets a request with no Origin and no Referer through on purpose. But a
 * browser can be made to send neither: a page with a no-referrer policy loading a state-changing
 * GET as an <img>, a <script> or a top-level navigation carries no Referer at all, and that walks
 * straight past the guard. Sec-Fetch-Mode and Sec-Fetch-Dest cannot be suppressed or forged by a
 * page, so on the routes that CHANGE something they are consulted as well. ABSENT headers are
 * allowed - older WebKit, curl and urllib send none - and everything our UI does is fetch(), so
 * nothing the app itself does changes. Read-only routes are not consulted at all, and the header
 * block alone is read: a file being sent that holds "Sec-Fetch-Dest: image" is not an image load.
 * DEFENCE IN DEPTH, AND IT DECIDES NOTHING ALONE: a browser sends these only to a trustworthy
 * address (https, localhost, 127.0.0.1), never to the plain-http private address this console is
 * reached on - measured with Chrome 155 on the PS5. Cutting an upload off rests on X-PMS-Request
 * (request_may_kick), and an opaque origin is refused outright (request_refused). */
static int sec_fetch_ok(const char *req) {
    static const char *BAD_MODES[] = { "no-cors", "navigate", "nested-navigate", NULL };
    static const char *BAD_DESTS[] = { "image", "script", "style", "iframe", "frame", "object",
                                       "embed", "font", "video", "audio", NULL };
    static const char *HDRS[2] = { "sec-fetch-mode:", "sec-fetch-dest:" };
    for (int k = 0; k < 2; k++) {
        size_t hv = 0;
        const char *h = req_header_value(req, HDRS[k], &hv);
        if (!h) continue;
        const char *end = h;
        while (end < h + hv && *end != ' ' && *end != '\t') end++;
        size_t vl = (size_t)(end - h);
        const char **bad = k ? BAD_DESTS : BAD_MODES;
        for (int i = 0; bad[i]; i++) {
            size_t bl = strlen(bad[i]);
            if (vl != bl) continue;
            int same = 1;
            for (size_t j = 0; j < bl; j++) {
                char a = h[j];
                if (a >= 'A' && a <= 'Z') a = (char)(a - 'A' + 'a');
                if (a != bad[i][j]) { same = 0; break; }
            }
            if (same) return 0;
        }
    }
    return 1;
}

/* THE NAME THIS REQUEST WAS SENT TO IS ONE OF OURS (host_is_local) - every Host line, should it
   carry more than one. No Host at all is an HTTP/1.0 tool and keeps today's rules: a browser always
   sends one, so a rebinding page cannot leave it out. Header block only. */
static int host_header_ok(const char *req) {
    for (const char *p = req ? strchr(req, '\n') : NULL; p; p = strchr(p, '\n')) {
        p++;
        if (!*p || *p == '\r' || *p == '\n') break;            /* the blank line: header over */
        if (strncasecmp(p, "host:", 5)) continue;
        const char *v = p + 5;
        while (*v == ' ' || *v == '\t') v++;
        const char *e = v;
        while (*e && *e != '\r' && *e != '\n') e++;
        while (e > v && (e[-1] == ' ' || e[-1] == '\t')) e--;
        if (!host_is_local(v, (size_t)(e - v))) return 0;
    }
    return 1;
}

/* THE PAGE'S OWN MARK: "X-PMS-Request: 1" - in the header block, at the start of a line, the name
   in any case, the value exactly 1. Another site's page cannot make a browser send it here: a custom
   header makes any cross-origin request one the browser asks about first (OPTIONS), and that answer
   approves only pages on a private address, while an <img>, a <form>, a <script> or a navigation
   cannot carry one at all. A page that REBINDS its own name to this console can send it - its
   fetch() is same-origin - which is why the mark counts only with a Host of ours
   (request_may_kick), and why every /api/ route refuses any other Host (request_refused). */
static int pms_request_marked(const char *req) {
    size_t vl = 0;
    const char *v = req_header_value(req, "x-pms-request:", &vl);
    return v && vl == 1 && v[0] == '1';
}

/* MAY THIS REQUEST CUT AN UPLOAD OFF? Shutting a stale try down is what lets the page resume once a
   phone's Wi-Fi has dropped - and what any page on the network could do to a multi-GB upload with
   an <img>. So only the page's own script may, and it says so with X-PMS-Request; the rest of the
   gate still holds the request to what it said - a Host of ours, a real origin, a private one, and
   the Sec-Fetch headers when a browser sends them. */
static int request_may_kick(const char *req) {
    return pms_request_marked(req) && host_header_ok(req) && !origin_is_opaque(req) &&
           request_origin_ok(req) && sec_fetch_ok(req);
}

/* The routes that change something on THIS console - the only ones sec_fetch_ok() is applied to.
   Re-derived from this file's own dispatch rather than copied from the PS5's list: the two builds
   do not serve the same routes. The stubs (/api/move, /api/game/delete*, /api/rest/prepare,
   /api/payloads/autostart) are here even though they currently change nothing, so that the day one
   of them grows a body it is already covered. */
static int route_changes_state(const char *rawpath, int is_post) {
    static const char *EXACT[] = {
        "/api/quit", "/api/notify", "/api/open", "/api/register-pc", "/api/install",
        "/api/payloads/load",
        /* Replaces a file in the payload folder and can hand it to the loader - a POST, but listed
           so a form or an <img> on somebody else's page can never be how it gets called. */
        "/api/payloads/place",
        /* /api/engine/fetch WRITES A FILE THE CONSOLE WILL LATER RUN, from a url in a query
           string - so an <img> on any page the owner opens could have aimed it at /data/payloads.
           It was missing from this list while the PS5's copy has carried it since the lane was
           written. It also now UNPACKS AN ARCHIVE into a folder of the caller's choosing, which
           makes the omission worse rather than better. */
        "/api/engine/fetch",
        /* CANCELS A DOWNLOAD FROM A QUERY STRING - an <img> on any page could aim it, and it was
           missing from this list while the PS5's copy carries it. It now takes ?job= to cancel only
           the current job (C4), but a bare call still stops the download, so it is state-changing. */
        "/api/download/cancel",
        /* THE api:2 WRITE ROUTES (C4): they write a note, a journal line, a TAKEN note or a job
           step, and each already refuses a request without X-PMS-Request: 1 (post_dispatch). Listed
           so a form or an <img> on somebody else's page can never be how they are called. */
        "/api/payloads/apply", "/api/payloads/record", "/api/payloads/taken", "/api/payloads/step",
        "/api/engine/cancel", "/api/engine/spawn-cleanup", "/api/fs/write", "/api/fs/mkdir",
        "/api/fs/delete",
        /* The cheat engine's write side. /api/mods/<TID>/<action> is matched by prefix further
           down rather than listed here, because the title id is part of the path. */
        "/api/cheat/apply", "/api/patch/apply", "/api/patch/revert",
        /* The in-game helper's own switch - it edits GoldHEN's plugin list. */
        "/api/engine/agent",
        /* WRITES BYTES INTO A RUNNING GAME, and it is a GET whose arguments all live in the query
           string - so an <img> tag on any page the owner opens could fire it. request_origin_ok
           deliberately answers yes when both Origin and Referer are absent, which is exactly what a
           no-referrer navigation, a <script src> and <img referrerpolicy="no-referrer"> send, and
           sec_fetch_ok is only consulted for routes named here. It was the one state-changing route
           on this console outside the guard. The two rescan spellings rebuild the cheat library
           index, which is cheap but still a change somebody else's page should not be making. */
        "/api/mem/write", "/api/cheat/rescan", "/api/cheats/rescan",
        "/api/move", "/api/game/delete", "/api/game/delete-backup",
        "/api/rest/prepare", "/api/payloads/autostart",
        /* The queue's own controls: start releases a held install, clear throws a row away. */
        "/api/queue/start", "/api/queue/clear", NULL
    };
    char path[1024];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *qs = strchr(path, '?');
    if (qs) *qs = 0;
    for (int i = 0; EXACT[i]; i++) if (!strcmp(path, EXACT[i])) return 1;
    /* install-spawn, install-url, install-direct, install-local: every one of them hands a package
       to the console. */
    if (!strncmp(path, "/api/engine/install-", 20)) return 1;
    /* The per-row POST verbs: cancel, dismiss, retry. Same rule the PS5 build uses. */
    if (is_post && !strncmp(path, "/api/queue", 10)) return 1;
    /* /api/mods/<TITLE_ID>/<toggle|disable-all|apply|unapply>: the title id sits in the middle of
       the path, so this cannot be an exact-match entry. Same rule the PS5 build uses. */
    if (is_post && !strncmp(path, "/api/mods/", 10)) return 1;
    return 0;
}

#define HOST_NOT_ALLOWED_JSON "{\"ok\":false,\"error\":\"host_not_allowed\",\"detail\":\"Open the " \
    "shop by the console's address, like http://192.168.1.20:8710, and try again.\"}"
#define OPAQUE_ORIGIN_JSON "{\"ok\":false,\"error\":\"opaque_origin\",\"detail\":\"That request came " \
    "from a page with no address of its own, so nothing was changed. Open the shop from the " \
    "console's or the PC's address and try again.\"}"

/* THE ONE GATE IN FRONT OF EVERY ROUTE (3.99.4, the PS5's), the package stream included.
 * 1 = refused, its 403 already sent - a POST's through fs_refuse_as, so a browser still sending its
 * body reads the reason instead of a reset. In this order:
 *   - EVERY /api/ ROUTE AND EVERY OPTIONS NAMED BY A HOST THAT IS NOT OURS (host_header_ok): DNS
 *     rebinding. A page that re-points its own name at this console is same-origin to it, sends no
 *     Origin and no Referer, and may add any header - so Host, the one line that still names the
 *     other site, decides. The page and its files keep today's rules, and no Host at all is a tool.
 *   - EVERY /api/ ROUTE AND EVERY OPTIONS FROM AN OPAQUE ORIGIN (origin_is_opaque), read-only ones
 *     included: a sandboxed frame on any website reached a private http address as `Origin: null`
 *     with no Sec-Fetch header (Chrome 155, measured on the PS5) and could read fs/read of any file.
 *     The UI never runs at one, and refusing the pre-check too means the console never approves
 *     X-PMS-Request for it.
 *   - A page with a public name (request_origin_ok).
 *   - A state-changing route the browser says it loaded as a page, an image or a no-cors fetch
 *     (sec_fetch_ok). */
static int request_refused(int cl, const char *req, const char *path, int is_post, int is_options) {
    int api = !strncmp(path, "/api/", 5);
    const char *ct = "application/json", *body = NULL;
    if ((api || is_options) && !host_header_ok(req)) body = HOST_NOT_ALLOWED_JSON;
    else if ((api || is_options) && origin_is_opaque(req)) body = OPAQUE_ORIGIN_JSON;
    else if (!request_origin_ok(req)) {
        /* A page with a public hostname is driving us. Nothing here is for it. */
        ct = "text/plain";
        body = "this server only answers pages served from a private address";
    } else if (route_changes_state(path, is_post) && !sec_fetch_ok(req)) {
        /* A browser loaded a state-changing route as an image, a script or a navigation. The
           PS5's sentence, word for word: one refusal, one wording, whichever console gave it. */
        ct = "text/plain";
        body = "this route is not a page or an image";
    }
    if (!body) return 0;
    if (is_post) fs_refuse_as(cl, "403 Forbidden", ct, body);
    else         send_status(cl, "403 Forbidden", ct, body);
    return 1;
}

#define HEADER_INCOMPLETE_JSON "{\"ok\":false,\"error\":\"header_incomplete\",\"detail\":\"The " \
    "request's header was too long or did not arrive in full, so nothing was changed. Reload the " \
    "page and try again.\"}"
#define BODY_INCOMPLETE_JSON "{\"ok\":false,\"error\":\"body_incomplete\",\"detail\":\"The request " \
    "did not arrive in full, so nothing was changed. Try again.\"}"
#define REQ_BODY_DEADLINE_MS 10000
#define REQ_READ_TIMEOUT_S   30         /* conn_thread's own, put back after the body's deadline */

/* THE BODY GETS ONE DEADLINE, enforced on every read - the PS5's. Each read here kept the
   connection's 30 s timeout with no total, so a client trickling a byte every 29 s held a thread for
   as long as POST_BODY_MAX bytes take at that pace. Each read now gets what is left of
   REQ_BODY_DEADLINE_MS, counted from before the first one, and the 30 s is put back afterwards.
   Returns how many body bytes `body` holds - fewer than blen when the deadline or a read error cut
   it off, which post_body_read refuses rather than hands on. */
static int read_body_within(int cl, char *body, int have, int blen) {
    long long t0 = now_ms();
    int shortened = 0;
    while (have < blen) {
        long long left = REQ_BODY_DEADLINE_MS - (now_ms() - t0);
        if (left <= 0) break;
        struct timeval tv;
        tv.tv_sec = left / 1000;
        tv.tv_usec = (left % 1000) * 1000;
        setsockopt(cl, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
        shortened = 1;
        int r = (int)read(cl, body + have, (size_t)(blen - have));
        if (r <= 0) break;
        have += r;
    }
    if (shortened) {
        struct timeval tv;
        tv.tv_sec = REQ_READ_TIMEOUT_S;
        tv.tv_usec = 0;
        setsockopt(cl, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    }
    return have;
}

/* THE GENERIC POST BODY, WHOLE OR NOT AT ALL. Returns it, NUL-terminated ("" for a request without
 * one), or NULL when it has already answered: 431 header_incomplete, 413 too large, 503 out of
 * memory, 408 body_incomplete. *heap is the caller's to free either way.
 *
 * THE HEADER ENDS AT ITS FIRST BLANK LINE OF EITHER KIND (header_end), and one that never ended -
 * or holds a NUL before it (header_whole) - is 431: what came is not a whole request - its
 * Content-Length may be in the part that never arrived - and it used to reach the handler with no
 * body at all. Content-Length is read only where a header
 * line starts, inside the header (hdr_find): the first "content-length:" anywhere in the buffer used
 * to answer for it, an X-Content-Length or a body's text included.
 *
 * THE BODY IS BOUNDED BY THE ROOM ACTUALLY LEFT IN buf, NOT BY ITS SIZE. This read used to test
 * against sizeof(buf) and then fill from `body`, which points INSIDE buf just past the headers - so
 * a request with 4 KB of headers and Content-Length: 8000 wrote about 4 KB past the end of an 8 KB
 * stack buffer, on a 256 KB thread stack, as root, inside a SHARED system daemon, reachable from
 * any machine on the LAN. A body that does not fit gets its own heap buffer instead of a 413: a long
 * library path or a name with wide characters can push a legitimate /api/install past what is left,
 * and refusing it would be a new bug in place of an old one. The cap is generous and finite.
 *
 * A BODY THAT DID NOT ARRIVE IS NOT A SHORTER BODY (the PS5's). One cut off by the deadline or a
 * read error was handed on as if whole, and the handlers fill what is missing with defaults: a cheat
 * toggle {"index":3,"on":0} cut after the index reads as on. So it is 408, and no handler sees it. */
static const char *post_body_read(int cl, char *buf, int n, int bufsz, char **heap) {
    *heap = NULL;
    int hl = header_whole(buf, n);
    if (!hl) {
        fs_refuse_as(cl, "431 Request Header Fields Too Large", "application/json",
                     HEADER_INCOMPLETE_JSON);
        return NULL;
    }
    int blen = 0;
    const char *cl_h = hdr_find(buf, hl, "content-length:");
    if (cl_h) {
        long long v = strtoll(cl_h + 15, NULL, 10);
        blen = v < 0 ? 0 : v > POST_BODY_MAX ? POST_BODY_MAX + 1 : (int)v;
    }
    char *body = buf + hl;
    int have = n - hl;
    if (have < 0) have = 0;
    int room = bufsz - 1 - hl;
    if (room < 0) room = 0;
    if (blen > POST_BODY_MAX) {
        fs_refuse_as(cl, "413 Payload Too Large", "application/json",
                     "{\"ok\":false,\"error\":\"that request is too large for this console\"}");
        return NULL;
    }
    if (blen > room) {
        /* Move what has already arrived onto the heap and finish reading there. */
        *heap = (char *)malloc((size_t)blen + 1);
        if (!*heap) {
            send_status(cl, "503 Service Unavailable", "application/json",
                        "{\"ok\":false,\"error\":\"the console is out of memory right now\"}");
            return NULL;
        }
        if (have > 0) memcpy(*heap, body, (size_t)have);
        body = *heap;
    }
    have = read_body_within(cl, body, have, blen);     /* one deadline - see there */
    body[have] = 0;
    if (have < blen) {
        send_status(cl, "408 Request Timeout", "application/json", BODY_INCOMPLETE_JSON);
        return NULL;
    }
    return body;
}

/* A POST, its body in hand. A POST /api/fs/check IS ANSWERED HERE, not through handle_post: that
   hands /api/fs/ routes to handle_get with no request text, and whether a check may end an earlier
   try at its file is read from this request's own header - its X-PMS-Request (fs_check_route). */
/* ============================ THE api:2 WRITE ROUTES (3.99.5, CONTRACT C4) ===================
 * apply, record, taken and step. Every one is POST, needs X-PMS-Request: 1 (post_dispatch checks
 * it before any of them runs), is in route_changes_state, and answers JSON only. They are reached
 * from post_dispatch, which has the request headers; handle_post does not, and the mark cannot be
 * read without them. Each is a function of its own (G5.2), its buffers small or on the heap.
 * ============================================================================================ */

static void p4_send_err(int fd, const char *status, const char *code, const char *detail) {
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_putf(&o, "{\"ok\":false,\"error\":\"%s\",", code);
    p4b_kv(&o, "detail", detail);
    p4b_put(&o, "}");
    send_status(fd, status, "application/json", o.b && !o.bad ? o.b : "{\"ok\":false}");
    p4b_free(&o);
}

/* POST /api/payloads/apply?name=&pm=&tag=&sha=&by=&host=&stage=1&restart=0|1&explicit=0|1&pc_busy=0|1
 *
 * WHAT A DELIVERY LEAVES BEHIND, DONE BY THE CONSOLE ITSELF: the PC (or the console lane) puts the
 * bytes in our own folder, and this checks them, records them and copies them into GoldHEN's
 * primary copy - so the A5 inference runs before the running copy is replaced, and the note, the
 * journal line and GoldHEN's copy always describe the same bytes. Steps 1-4 hold the staging lock.
 * A restart is never done here: GoldHEN's loader cannot stop a payload (C3.2 X6), so restart=1 is
 * answered "unsupported" and the new copy starts the next time the console starts it. stage=0 is the
 * owner's Restart press alone: nothing is vetted, noted or journaled, and it is answered the same.
 * ANOTHER PROJECT'S COPY (4.0.0, CONTRACT D2): for a stem two projects share, GoldHEN's copy of the
 * other project - or one nobody can name - is kept: 409 slot-other-project (with `other`) or
 * slot-unproven. Our own copy, its note and its journal line still describe what was delivered (they
 * follow the last delivery). replace_other=1 replaces it - a tile's second press - and is honoured
 * only on a marked POST (`marked`, R14; post_dispatch refuses an unmarked one before this). */
static void p4_apply_route(int fd, const char *rawpath, int marked) {
    char name[256] = {0}, pm[256] = {0}, tag[PMS_NOTE_TAG_MAX + 8] = {0}, sha[80] = {0};
    char by[24] = {0}, host[96] = {0}, b[16];
    int name_fit = qparam_fit(rawpath, "name", name, sizeof(name));
    int pm_fit = qparam_fit(rawpath, "pm", pm, sizeof(pm));
    int tag_fit = qparam_fit(rawpath, "tag", tag, sizeof(tag));
    if (name_fit < 0 || pm_fit < 0 || tag_fit < 0) {
        send_status(fd, "400 Bad Request", "application/json",
                    QFIT_REFUSAL(name_fit < 0 ? name_fit : pm_fit < 0 ? pm_fit : tag_fit));
        return;
    }
    qparam(rawpath, "sha", sha, sizeof(sha));
    qparam(rawpath, "by", by, sizeof(by));
    qparam(rawpath, "host", host, sizeof(host));
    int stage = qparam(rawpath, "stage", b, sizeof(b)) ? atoi(b) : 1;
    int restart = qparam(rawpath, "restart", b, sizeof(b)) ? atoi(b) : 0;
    int replace_other = qparam(rawpath, "replace_other", b, sizeof(b)) && !strcmp(b, "1") && marked;
    /* ONLY A PRESS SIGNS A DELIVERY. by=slot or self would make the boot keep rule read these bytes
       as adopted (delivered), by=bundle or boot as its own copy to overwrite at the next power
       cycle (B4) - one request could pass a file off as either. pc, console and phone are the lanes
       that press for an apply; anything else is the default. */
    if (!pms_by_press(by)) snprintf(by, sizeof(by), "console");
    char stem[128];
    p4_stem(name, stem, sizeof(stem));
    if (!stem[0] || !p4_word_ok(stem, 63) || strchr(name, '/') || strchr(name, 0x5C) ||
        (stage && !p4_bare_elf(name))) {
        p4_send_err(fd, "400 Bad Request", "bad_name",
                    "Name a payload file in the shop's payload folder, such as ftpsrv.elf.");
        return;
    }
    if (sha[0] && !pms_hex64_ok(sha)) {
        p4_send_err(fd, "400 Bad Request", "bad_sha",
                    "That is not a sha256 - send the file's sha256, 64 hex characters.");
        return;
    }
    if (pm[0] && !p4_bare_elf(pm)) {
        p4_send_err(fd, "400 Bad Request", "bad_name",
                    "The copy in /data/payloads needs a plain .elf file name, such as ftpsrv.elf.");
        return;
    }
    /* GOLDHEN'S COPY OF THIS PAYLOAD, NOT OF ANOTHER: pm names the copy by its file, and the copy is
       found by that file's stem - name=ftpsrv.elf&pm=nanodns.elf would have put ftpsrv's bytes
       where nanodns is listed. The stem, or the process name its PAYLOAD_POLICY row gives. */
    if (pm[0]) {
        char pst[128];
        p4_stem(pm, pst, sizeof(pst));
        int k = PMS_POLICY_FIND(PAYLOAD_POLICY, PAYLOAD_POLICY_COUNT, stem, NULL);
        const char *proc = (k >= 0 && PAYLOAD_POLICY[k].proc) ? PAYLOAD_POLICY[k].proc : "";
        if (strcmp(pst, stem) && (!proc[0] || strcmp(pst, proc))) {
            p4_send_err(fd, "400 Bad Request", "bad_name",
                        "That is another payload's copy in /data/payloads, so nothing was changed. "
                        "Send it again without naming one.");
            return;
        }
    }
    int running = (p4_stem_running(stem) == 1);       /* asked before the staging lock */
    char src[700], staged[700] = {0}, fsha[65] = {0};
    int same = 0;
    p4b_t steps;
    memset(&steps, 0, sizeof(steps));
    if (stage) {
        snprintf(src, sizeof(src), "%s/%s", PB_DIR, name);
        const char *pmn = pm[0] ? pm : name;
        pthread_mutex_lock(&g_stage_lock);
        /* 1. what GoldHEN would run: an ELF, a payload's size */
        struct stat st;
        if (stat(src, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0) {
            pthread_mutex_unlock(&g_stage_lock);
            p4_send_err(fd, "404 Not Found", "no_such_file",
                        "That file is not in the shop's payload folder - send it again.");
            return;
        }
        /* THE ELF GATE (4.0.0, CONTRACT B4) FIRST, before anything is written: a plugin or a program
           built for another machine is refused with the codes and sentences the phone's place and Run
           answer (400, "not put in the payload menu") - never noted, journaled and then refused by the
           publish as a 500 about free space. */
        int ek = p4_file_elf_kind(src, NULL);
        if (ek == PMS_ELF_PRX || ek == PMS_ELF_WRONG_ARCH) {
            pthread_mutex_unlock(&g_stage_lock);
            p4_send_run_refused(fd, ek == PMS_ELF_PRX ? P4_RUN_PLUGIN : P4_RUN_WRONG_ARCH, P4_RUN_CTX_NOT_PLACED);
            return;
        }
        if ((long long)st.st_size > P4_PAYLOAD_MAX || ek != PMS_ELF_PAYLOAD) {
            pthread_mutex_unlock(&g_stage_lock);
            p4_send_err(fd, "409 Conflict", "not_elf",
                        "That file is not a payload - a PS4 payload is an ELF file of a few MB.");
            return;
        }
        /* 2. its bytes - hashed now: right after the PC's fs_write the cache always misses */
        if (fp_sha_now(src, fsha) != 0) {
            pthread_mutex_unlock(&g_stage_lock);
            p4_send_err(fd, "500 Internal Server Error", "stage_failed",
                        "The console could not read that file. Send it again.");
            return;
        }
        if (sha[0] && !pms_sha_eq(sha, fsha)) {
            pthread_mutex_unlock(&g_stage_lock);
            p4_send_err(fd, "409 Conflict", "sha_mismatch",
                        "That file is not the one that was sent - nothing was changed. Send it again.");
            return;
        }
        /* 3. the record: the note beside it and, when it is named, the journal line - (4.0.4, C1) under the name this
           build's own tables give those bytes where the tag that came with them says another release */
        {
            char rtag[PMS_NOTE_TAG_MAX + 8];
            p4_tag_for_bytes(fsha, tag, rtag, sizeof(rtag), "apply");
            snprintf(tag, sizeof(tag), "%s", rtag);
        }
        {
            char note[PMS_NOTE_MAX + 1];
            if (pms_note_format(note, sizeof(note), tag, fsha, by, (long long)time(NULL),
                                host[0] ? host : NULL, NULL) > 0)
                dl_take_note(PB_DIR, name, note);
        }
        if (tag[0]) journal_add(fsha, stem, by, (long long)time(NULL), tag);
        p4b_put(&steps, "{\"k\":\"note\",\"state\":\"done\"}");
        /* 4. the primary GoldHEN copy, by sha, after the A5 inference - another project's kept (D2) */
        char held[P4_FROM_MAX];
        int rc = p4_publish_keep_ran_locked(src, pmn, fsha, stem, running,
                                            replace_other ? P4_PUB_REPLACE_OTHER : 0, staged, sizeof(staged),
                                            &same, held, sizeof(held));
        pthread_mutex_unlock(&g_stage_lock);
        fp_put(src, fsha);
        if (rc == P4_ERR_OTHER_PROJECT || rc == P4_ERR_UNPROVEN) {
            ilog("apply: %s was not put into GoldHEN's folder - %s", src, p4_identity_word(rc));
            p4_send_kept(fd, rc, stem, held, steps.bad ? "" : p4b_text(&steps));
            p4b_free(&steps);
            return;
        }
        if (rc != 0) {
            ilog("apply: %s could not be put into GoldHEN's folder as %s", src, pmn);
            p4_send_err(fd, "500 Internal Server Error", "stage_failed",
                        "The payload could not be copied into /data/payloads. Check the console "
                        "has free space and send it again.");
            p4b_free(&steps);
            return;
        }
        p4b_putf(&steps, ",{\"k\":\"stage\",\"state\":\"%s\"}", same ? "skipped" : "done");
        ilog("apply: %s (%.12s, %s) -> %s%s", name, fsha, tag[0] ? tag : "unnamed", staged,
             same ? " (already there)" : "");
    } else {
        char prim[256];
        gh_primary_name(stem, "", prim, sizeof(prim));
        if (prim[0]) snprintf(staged, sizeof(staged), "%s/%s", GH_PAYLOAD_DIR, prim);
    }
    /* 5. a restart - never on this console */
    const char *rword = restart ? "unsupported" : "skipped";
    const char *why = restart ? "ps4-cannot-stop" : "";
    if (restart) p4b_putf(&steps, "%s{\"k\":\"restart\",\"state\":\"skipped\"}", steps.n ? "," : "");
    p4b_t o;
    memset(&o, 0, sizeof(o));
    p4b_put(&o, "{\"ok\":true,");
    p4b_kv(&o, "name", name);
    p4b_put(&o, ",");
    p4b_kv(&o, "sha", fsha);
    p4b_put(&o, ",");
    p4b_kv(&o, "tag", tag);
    p4b_put(&o, ",");
    p4b_kv(&o, "staged", staged);
    p4b_putf(&o, ",\"same\":%s,\"restart\":\"%s\",\"rid\":0,", same ? "true" : "false", rword);
    p4b_kv(&o, "why", why);
    if (restart) {
        p4b_put(&o, ",");
        p4b_kv(&o, "message", "This console cannot stop a payload - the new copy starts when the console restarts.");
    }
    p4b_putf(&o, ",\"running\":%s,\"steps\":[%s]}", running ? "true" : "false", p4b_text(&steps));
    send_json(fd, o.b && !o.bad && !steps.bad ? o.b : "{\"ok\":true}");
    p4b_free(&o);
    p4b_free(&steps);
}

/* POST /api/payloads/record?sha=&tag=&name=&by=&host=   - one journal line (B3)
   POST /api/payloads/record?ran=1&path=<abs>[&sha=][&name=][&by=pc] - a ran record (A5)
   The PC teaching this console a name it can prove (A9), and the PC's own loads. It never touches
   a payload file. */
static void p4_record_route(int fd, const char *rawpath) {
    char sha[80] = {0}, tag[PMS_NOTE_TAG_MAX + 8] = {0}, name[256] = {0}, by[24] = {0};
    char path[700] = {0}, b[8];
    int tag_fit = qparam_fit(rawpath, "tag", tag, sizeof(tag));
    int name_fit = qparam_fit(rawpath, "name", name, sizeof(name));
    int path_fit = qparam_fit(rawpath, "path", path, sizeof(path));
    if (tag_fit < 0 || name_fit < 0 || path_fit < 0) {
        send_status(fd, "400 Bad Request", "application/json",
                    QFIT_REFUSAL(tag_fit < 0 ? tag_fit : name_fit < 0 ? name_fit : path_fit));
        return;
    }
    qparam(rawpath, "sha", sha, sizeof(sha));
    qparam(rawpath, "by", by, sizeof(by));
    int ran = qparam(rawpath, "ran", b, sizeof(b)) ? atoi(b) : 0;
    if (sha[0] && !pms_hex64_ok(sha)) {
        send_status(fd, "400 Bad Request", "application/json", "{\"ok\":false,\"error\":\"bad_sha\"}");
        return;
    }
    char stem[128] = {0};
    if (ran) {
        struct stat st;
        if (path[0] != '/' || strstr(path, "..") || stat(path, &st) != 0 || !S_ISREG(st.st_mode)) {
            p4_send_err(fd, "400 Bad Request", "bad_path",
                        "Name the file that was started, by its full path on the console.");
            return;
        }
        p4_stem(name[0] ? name : p4_base(path), stem, sizeof(stem));
        char rf[700];
        if (ran_file(stem, rf, sizeof(rf)) != 0) {
            p4_send_err(fd, "400 Bad Request", "bad_name",
                        "That payload's name cannot be recorded - name the file it was started from, "
                        "such as ftpsrv.elf, and send it again.");
            return;
        }
        char fsha[65] = {0};
        if (sha[0]) pms_hex64_copy(sha, 64, fsha);
        else if (fp_sha_now(path, fsha) != 0) {
            send_status(fd, "400 Bad Request", "application/json", "{\"ok\":false,\"error\":\"bad_sha\"}");
            return;
        }
        if (!by[0] || !pms_ran_by_ok(by, strlen(by))) snprintf(by, sizeof(by), "pc");
        if (ran_write(stem, fsha, path, by) != 0) {
            p4_send_err(fd, "500 Internal Server Error", "not_recorded",
                        "The console could not write the record. Check it has free space and send it again.");
            return;
        }
        send_json(fd, "{\"ok\":true}");
        return;
    }
    if (!pms_hex64_ok(sha)) {
        send_status(fd, "400 Bad Request", "application/json", "{\"ok\":false,\"error\":\"bad_sha\"}");
        return;
    }
    if (!tag[0]) {
        p4_send_err(fd, "400 Bad Request", "bad_tag", "Say which release those bytes are.");
        return;
    }
    /* <TID>/eboot.bin names an app folder's eboot: its stem is the lowercase title id */
    const char *eb = strstr(name, "/eboot.bin");
    if (eb && eb[10] == 0 && (size_t)(eb - name) < sizeof(stem)) {
        snprintf(stem, sizeof(stem), "%.*s", (int)(eb - name), name);
        for (char *q = stem; *q; q++) if (*q >= 'A' && *q <= 'Z') *q = (char)(*q - 'A' + 'a');
    } else {
        p4_stem(name, stem, sizeof(stem));
    }
    if (!stem[0] || !pms_journal_stem_ok(stem, strlen(stem))) {
        p4_send_err(fd, "400 Bad Request", "bad_name", "Name the file those bytes are, such as ftpsrv.elf.");
        return;
    }
    if (!by[0] || !pms_note_word_ok(by, strlen(by))) snprintf(by, sizeof(by), "pc");
    /* (4.0.4, C1) a name this build's own tables contradict is not taught: theirs is recorded */
    char rtag[PMS_NOTE_TAG_MAX + 8];
    p4_tag_for_bytes(sha, tag, rtag, sizeof(rtag), "record");
    if (journal_add(sha, stem, by, (long long)time(NULL), rtag) != 0) {
        p4_send_err(fd, "500 Internal Server Error", "not_recorded",
                    "The console could not write its journal. Check it has free space.");
        return;
    }
    send_json(fd, "{\"ok\":true}");
}

/* POST /api/payloads/taken?tid=&tag=&sha=&by=&eboot=&host= - which release an installed app is
   (B2), written after there is PROOF of an install, never on "accepted". */
static void p4_taken_route(int fd, const char *rawpath) {
    char tid[24] = {0}, tag[PMS_NOTE_TAG_MAX + 8] = {0}, sha[80] = {0}, by[24] = {0};
    char eboot[80] = {0}, host[96] = {0};
    int tag_fit = qparam_fit(rawpath, "tag", tag, sizeof(tag));
    if (tag_fit < 0) {
        send_status(fd, "400 Bad Request", "application/json", QFIT_REFUSAL(tag_fit));
        return;
    }
    qparam(rawpath, "tid", tid, sizeof(tid));
    qparam(rawpath, "sha", sha, sizeof(sha));
    qparam(rawpath, "by", by, sizeof(by));
    qparam(rawpath, "eboot", eboot, sizeof(eboot));
    qparam(rawpath, "host", host, sizeof(host));
    if (!p4_tid_ok(tid)) {
        p4_send_err(fd, "400 Bad Request", "bad_tid", "Name the app by its title id, such as CUSA12345.");
        return;
    }
    if ((sha[0] && !pms_hex64_ok(sha)) || (eboot[0] && !pms_hex64_ok(eboot))) {
        send_status(fd, "400 Bad Request", "application/json", "{\"ok\":false,\"error\":\"bad_sha\"}");
        return;
    }
    /* A NOTE THAT NAMES NOTHING IS NOT WRITTEN. With neither a tag nor a sha, the note the title
       already has - a tag and the package's sha, from a PC's verdict - would be overwritten with an
       empty one, and the title's version lost from every window. */
    if (!tag[0] && !sha[0]) {
        p4_send_err(fd, "400 Bad Request", "bad_tag",
                    "Nothing was recorded - say which release was installed, by its tag or its sha256.");
        return;
    }
    if (!pms_by_press(by)) snprintf(by, sizeof(by), "console");
    char tl[24];
    snprintf(tl, sizeof(tl), "%s", tid);
    for (char *q = tl; *q; q++) if (*q >= 'A' && *q <= 'Z') *q = (char)(*q - 'A' + 'a');
    char note[PMS_NOTE_MAX + 1];
    if (pms_note_format(note, sizeof(note), tag, sha, by, (long long)time(NULL),
                        host[0] ? host : NULL, eboot[0] ? eboot : NULL) <= 0) {
        p4_send_err(fd, "400 Bad Request", "bad_tag",
                    "That release name cannot be recorded - use the release tag as GitHub shows it, "
                    "and send it again.");
        return;
    }
    mkdir(SHOP_DATA_DIR, 0777);
    mkdir(TAKEN_DIR, 0777);
    dl_take_note(TAKEN_DIR, tl, note);
    if (eboot[0] && tag[0]) journal_add(eboot, tl, by, (long long)time(NULL), tag);
    pl_gen_bump();
    ilog("taken: %s is %s (by %s)", tid, tag[0] ? tag : "unnamed", by);
    send_json(fd, "{\"ok\":true}");
}

/* POST /api/payloads/step?job=<n>&k=&state=&msg=&console= - a step the console lane ran itself
   (install verdict, taken, lines, data, partners), added to that job's row so every window's view
   of it shows it (D2, D1.1). The current job, or the PHB job before it while its row still shows. */
static void p4_step_route(int fd, const char *rawpath) {
    char jb[24] = {0}, k[16] = {0}, state[16] = {0}, msg[400] = {0}, con[24] = {0};
    long long want = 0;
    qparam(rawpath, "job", jb, sizeof(jb));
    qparam(rawpath, "k", k, sizeof(k));
    qparam(rawpath, "state", state, sizeof(state));
    qparam(rawpath, "msg", msg, sizeof(msg));
    qparam(rawpath, "console", con, sizeof(con));
    /* WHICH CONSOLE A STEP RAN ON, as the page names it: a fleet id ("ps4"), a platform ("PS4") or
       a console_id (16 hex digits). Read in lower case; 16 bytes is the longest. */
    for (char *q = con; *q; q++) if (*q >= 'A' && *q <= 'Z') *q = (char)(*q - 'A' + 'a');
    if (!p4_step_k_ok(k) || !p4_step_state_ok(state) || (con[0] && !p4_word_ok(con, 16))) {
        p4_send_err(fd, "400 Bad Request", "bad_step", "That step is not one this console records.");
        return;
    }
    int found = 0, stored = 0;
    if (pms_num_parse(jb, strlen(jb), &want) && want > 0) {
        pthread_mutex_lock(&g_dlj_lock);
        if (g_dlj.id == (int)want && g_dlj.item[0]) {
            stored = p4_job_step_in(&g_dlj, k, con, state, msg);
            found = 1;
        } else if (g_dlj_prev.id == (int)want && g_dlj_prev.item[0]) {
            stored = p4_job_step_in(&g_dlj_prev, k, con, state, msg);
            found = 1;
        }
        pthread_mutex_unlock(&g_dlj_lock);
    }
    if (!found) {
        send_status(fd, "404 Not Found", "application/json", "{\"ok\":false,\"error\":\"no_such_job\"}");
        return;
    }
    /* A STEP THAT WAS NOT KEPT IS NOT ANSWERED "ok": the job already shows twelve others. */
    if (!stored) {
        p4_send_err(fd, "409 Conflict", "too_many_steps",
                    "That job already shows twelve steps, so this one was not added.");
        return;
    }
    pl_gen_bump();
    send_json(fd, "{\"ok\":true}");
}

#define MISSING_MARK_JSON "{\"ok\":false,\"error\":\"missing_request_header\"}"

/* 1 when `path` (query stripped at its own ?) equals `route`. */
static int p4_path_is(const char *path, const char *route) {
    size_t n = strlen(route);
    return !strncmp(path, route, n) && (path[n] == 0 || path[n] == '?');
}

static void post_dispatch(int fd, const char *path, const char *req, const char *body) {
    if (!strncmp(path, "/api/fs/check", 13) && (path[13] == 0 || path[13] == '?')) {
        fs_check_route(fd, path, req);
        return;
    }
    /* THE api:2 WRITE ROUTES (C4). Each needs X-PMS-Request: 1 - a header no other site's page can
       make a browser send here - or 403 missing_request_header. The conn_serve gate has already
       held the request to a private Host and a real origin. */
    if (p4_path_is(path, "/api/payloads/apply") || p4_path_is(path, "/api/payloads/record") ||
        p4_path_is(path, "/api/payloads/taken") || p4_path_is(path, "/api/payloads/step")) {
        if (!pms_request_marked(req)) {
            fs_refuse_as(fd, "403 Forbidden", "application/json", MISSING_MARK_JSON);
            return;
        }
        if (p4_path_is(path, "/api/payloads/apply"))  { p4_apply_route(fd, path, pms_request_marked(req)); return; }
        if (p4_path_is(path, "/api/payloads/record")) { p4_record_route(fd, path); return; }
        if (p4_path_is(path, "/api/payloads/taken"))  { p4_taken_route(fd, path); return; }
        if (p4_path_is(path, "/api/payloads/step"))   { p4_step_route(fd, path); return; }
    }
    /* THE PHONE'S PLACE (3.99.4) keeps answering an unmarked POST, as it always did - but only a marked
       one may replace another project's copy (replace_other, 4.0.0 D2 / R14), so post_dispatch answers
       it, with the request's header in hand. */
    if (p4_path_is(path, "/api/payloads/place")) { payloads_place(fd, path, pms_request_marked(req)); return; }
    handle_post(fd, path, body);
}

/* THE REQUEST TARGET, out of the request line: 1 = it is in `path`; 0 = the line has none (`path`
   is left as it was); -1 = it is longer than `path` holds. Any method, OPTIONS included, so the one
   gate sees what a request is about. The target ends at a space or at the end of the line. */
static int req_target(const char *buf, char *path, size_t psz) {
    const char *s = buf;
    while (*s && *s != ' ' && *s != '\r' && *s != '\n') s++;    /* the method */
    if (*s != ' ') return 0;
    s++;
    const char *e = s;
    while (*e && *e != ' ' && *e != '\r' && *e != '\n') e++;
    if (e == s) return 0;
    if ((size_t)(e - s) >= psz) return -1;
    memcpy(path, s, (size_t)(e - s));
    path[e - s] = 0;
    return 1;
}

/* A LISTENING SOCKET FOR :PORT, with the options that matter, or -1.

   Factored out because the accept loop has to be able to build a SECOND one: a listener that has
   stopped accepting is not worth keeping, and the only way to replace it is to close it and bind
   again. The buffer sizes are not decoration - they are negotiated during the handshake, so a
   replacement listener without them would quietly serve every later transfer at a fraction of the
   speed (measured elsewhere in this file: 78.6 MB/s against 108.7). */
static int pms_make_listener(void) {
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (s < 0) return -1;
    int opt = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));
    int bufsz = 2 << 20;
    setsockopt(s, SOL_SOCKET, SO_RCVBUF, &bufsz, sizeof(bufsz));
    setsockopt(s, SOL_SOCKET, SO_SNDBUF, &bufsz, sizeof(bufsz));
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET;
    a.sin_addr.s_addr = INADDR_ANY;
    a.sin_port = htons(PORT);
    if (bind(s, (struct sockaddr *)&a, sizeof(a)) != 0) { close(s); return -1; }
    if (listen(s, 16) != 0) { close(s); return -1; }
    return s;
}

/* THE WHOLE HEADER BEFORE ANYTHING ELSE, INSIDE ONE DEADLINE (3.99.4; the PS5's read_request_head).
 * This took ONE read() and treated it as the request. TCP owes nobody a header in one piece: a
 * request that arrived split - a phone on Wi-Fi, a proxy, a long Referer - had its tail read later
 * as BODY, so an upload wrote the rest of its own headers into the file and dropped as many real
 * bytes off the end. So this reads on until the blank line that ends the header has arrived
 * (header_end: "\r\n\r\n" or a bare "\n\n", the one rule every reader here uses), the buffer is
 * full, or the peer stops. Whatever arrived is still handled as before if the blank line never comes
 * (a client that closed early, or a header over 8 KB).
 * ONE DEADLINE FOR THE LOT, ENFORCED ON EVERY READ. It was 30 s and checked only BETWEEN reads,
 * each of which kept the connection's own 30 s timeout - so a header that never ended was answered
 * after about 31 s here against 10.2 s on the PS5 (measured), and a client
 * trickling a byte every 29 s held a thread for about a minute. Each read, the first included, now
 * gets what is left of REQ_HEAD_DEADLINE_MS - the PS5's 10 s - counted from before the first one,
 * and the connection's own timeout is put back for what follows. Returns what read() would: the
 * bytes in `buf` (NUL-terminated), or <= 0. */
#define REQ_HEAD_DEADLINE_MS 10000
static int read_request_head(int fd, char *buf, int cap) {
    long long t0 = now_ms();
    int n = 0;
    for (;;) {
        long long left = REQ_HEAD_DEADLINE_MS - (now_ms() - t0);
        if (left <= 0) break;
        struct timeval tv;
        tv.tv_sec = left / 1000;
        tv.tv_usec = (left % 1000) * 1000;
        setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
        int r = (int)read(fd, buf + n, (size_t)(cap - 1 - n));
        if (r <= 0) {
            if (!n) n = r;
            break;
        }
        n += r;
        if (header_end(buf, n) || n >= cap - 1) break;
    }
    struct timeval back;
    back.tv_sec = REQ_READ_TIMEOUT_S;
    back.tv_usec = 0;
    setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &back, sizeof(back));
    if (n > 0) buf[n] = 0;
    return n;
}

/* ONE CONNECTION, start to finish - everything but the close, which conn_thread does once it has
   forgotten the connection's CORS line. The PS5's order: the header whole (read_request_head), who
   may read the answer, the target whole (414), the one gate (403), and only then a route. */
static void conn_serve(int fd) {
    char buf[8192];
    int n = read_request_head(fd, buf, (int)sizeof(buf));
    if (n <= 0) return;

    /* WHO MAY READ THE ANSWER, noted before anything is answered - see cors_line. */
    {
        size_t ol = 0;
        const char *ov = req_header_value(buf, "origin:", &ol);
        cors_remember(fd, ov, ol);
    }
    int is_post = !strncmp(buf, "POST ", 5);
    int is_get  = !strncmp(buf, "GET ", 4);
    int is_head = !strncmp(buf, "HEAD ", 5);
    int is_options = strncmp(buf, "OPTIONS ", 8) == 0;
    /* A TARGET THAT DOES NOT FIT IS REFUSED, NEVER SERVED AS "/" (3.99.4). `path` stayed "/" when the
       target did not fit, so a 1024-character target - a legal 391-byte path on a USB drive, once
       percent-encoded - was answered as the page itself: fs/check came back as index.html, which the
       page reads as "go ahead", and a small fs/write reached handle_post("/") and got 200 {} - the
       phone said "sent" and nothing was written. 414 with the path_too_long sentence; a POST's
       through fs_refuse_as, so a browser still sending its body can read it. */
    char path[1024] = "/";
    if (req_target(buf, path, sizeof(path)) < 0) {
        if (is_post) fs_refuse_as(fd, "414 URI Too Long", "application/json", PATH_TOO_LONG_JSON);
        else         send_status(fd, "414 URI Too Long", "application/json", PATH_TOO_LONG_JSON);
        return;
    }

    /* ONE GATE IN FRONT OF EVERY ROUTE (request_refused) - the upload among them, which used to be
       let through by a condition of its own, and the package stream, which used to be served BEFORE
       it: a page on a public name, or a sandboxed frame saying it was cross-site, could pull a
       registered package where the PS5 answers 403. The console's own download service sends no
       Origin and no Referer, and /pkgfile/ is not an /api/ route, so it passes exactly as before. */
    if (request_refused(fd, buf, path, is_post, is_options)) return;
    /* A NUL IN THE HEADER - see header_nul. A POST is answered by its own reader (header_whole). */
    if (!is_post && header_nul(buf, n)) {
        send_status(fd, "431 Request Header Fields Too Large", "application/json",
                    HEADER_INCOMPLETE_JSON);
        return;
    }
    /* The package stream BGFT pulls. Handled here rather than in handle_get because it is the
       only route that needs the request HEADERS - a Range request - and because the send timeout
       set above must come off first: a multi-gigabyte transfer stalls for longer than a minute
       whenever the console pauses to promote what it already has, and a write that times out
       mid-stream ends the install. The ONE route a HEAD is for: the daemon HEADs before it fetches. */
    if ((is_get || is_head) && !strncmp(path, "/pkgfile/", 9)) {
        serve_pkgfile(fd, path, buf, is_head);
        return;
    }
    /* EXACTLY /api/fs/write or /api/fs/write?... - "/api/fs/writeX" is not the upload. */
    if (is_post && !strncmp(path, "/api/fs/write", 13) && (path[13] == 0 || path[13] == '?')) {
        fs_write_route(fd, path, buf, n);           /* a header that never ended: 431 - see there */
        return;
    }
    /* A CHECK WHOSE HEADER NEVER ENDED IS NOT A WHOLE REQUEST (the PS5's): the mark, or the Host it
       is held to, may be in the part that never came. Measured: such a check
       was answered 200 here and, with X-PMS-Request in what did arrive, cut a stale upload off. 431,
       and nothing is cut off. A POST check meets the same rule in post_body_read. */
    if (is_get && !strncmp(path, "/api/fs/check", 13) && (path[13] == 0 || path[13] == '?') &&
        !header_end(buf, n)) {
        send_status(fd, "431 Request Header Fields Too Large", "application/json",
                    HEADER_INCOMPLETE_JSON);
        return;
    }
    /* HEAD IS FOR THE PACKAGE STREAM ONLY (the PS5's rule). Everywhere else it ran the whole GET
       handler and then sent the body a HEAD answer must not carry - measured:
       HEAD /api/fs/delete deleted, HEAD /api/fs/mkdir made a folder, HEAD /api/fs/read sent the
       bytes, and a marked HEAD /api/fs/check cut an upload off. It falls to the 405 below, like any
       method this server does not serve. */
    if (is_get) {
        handle_get(fd, path, buf);
    } else if (is_post) {
        /* The body whole, inside one deadline - or an answer and nothing else (post_body_read). */
        char *heap = NULL;
        const char *body = post_body_read(fd, buf, n, (int)sizeof(buf), &heap);
        if (body) post_dispatch(fd, path, buf, body);
        free(heap);
    } else if (!strncmp(buf, "OPTIONS ", 8)) {
        /* THE BROWSER'S PRE-CHECK, answered (3.99.3). A page served by ANOTHER device - a phone
           that opened the PC's address - asking to upload with a progress bar, or with any
           non-simple header, first sends OPTIONS; refusing it with 405 made the browser refuse
           the upload itself before a byte was sent. The gate above refused a Host that is not
           ours, an opaque origin and a public name, so this approves only pages on a private
           address - which is what makes X-PMS-Request proof: listed here, the page may send it,
           and no other site's page can (request_may_kick). It names the page, never "*". */
        char cors[CORS_LINE_MAX], pre[300 + CORS_LINE_MAX];
        cors_line(fd, cors, sizeof(cors));
        int pn = snprintf(pre, sizeof(pre), "HTTP/1.1 204 No Content\r\n%s"
            "Access-Control-Allow-Methods: GET, POST, HEAD, OPTIONS\r\n"
            "Access-Control-Allow-Headers: Content-Type, X-PMS-Request\r\n"
            "Access-Control-Max-Age: 600\r\n"
            "Content-Length: 0\r\nConnection: close\r\n\r\n", cors);
        (void)write_all_checked(fd, pre, (size_t)pn);
    } else {
        send_status(fd, "405 Method Not Allowed", "text/plain", "GET or POST only");
    }
}

static void *conn_thread(void *arg) {
    conn_t *c = (conn_t *)arg;
    int fd = c->fd;
    free(c);
    struct timeval to;
    to.tv_sec = REQ_READ_TIMEOUT_S; to.tv_usec = 0;
    setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &to, sizeof(to));
    to.tv_sec = 60;
    setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &to, sizeof(to));
    conn_serve(fd);
    /* FORGOTTEN BEFORE THE CLOSE, NEVER AFTER: the moment close() returns, accept() may hand the
       same number to the next connection, and its answers must not name this one's origin. */
    cors_forget(fd);
    close(fd);
    return NULL;
}

/* The work that must not delay the socket. Each step names itself so a stall has an address:
   the last line in klog is the step that hung. */
static void *startup_extras(void *arg) {
    (void)arg;
    /* The install engine first: it is the one thing here anybody waits on, and health reports
       engine_ready from it. If it hangs, everything below simply never runs - and the shop is
       still up, which is the entire point of this thread. */
    ilog("startup: bringing up the install engine");
    bgft_bootstrap();
    ilog("startup: install engine ready");
    /* THE CHEAT LIBRARY HAS TO HAVE SOMEWHERE TO LIVE. cheat_pick_file() reads four of these and
       /api/cheat/paths tells the owner to drop files into a fifth over FTP; none of them existed
       until a PC happened to create them, so a console with no PC had nowhere to put a cheat.
       mkdir on something that is already there fails harmlessly, which is why this is not
       conditional. */
    /* THE AGENT'S MAILBOX, created HERE and not by the agent. The in-game module deliberately
       imports as little as possible - an import a game's libraries cannot resolve fails the module
       load, which is how it kept breaking games - so it has no mkdir. It only ever looks for a
       directory it can write in. This payload runs as root and already owns this tree, so making
       the folder is our job. */
    mkdir(AGENT_DIR, 0777);
    /* AND THE FALLBACK THE AGENT IS TOLD TO TRY. AGENT_DIRS lists /data/GoldHEN/pms-agent second,
       and the agent's choose_dir only probes a directory by trying to write in it - it cannot create
       a missing parent, because it has no mkdir at all. That directory does not exist on the console
       (checked: /data/GoldHEN holds plugins, config.ini, UPDATE, cheats, stats, git, tmp, patches and
       plugins.ini, and nothing else), so the advertised second chance was never a chance. Created
       here, from the root payload, which is the only side that can. */
    mkdir("/data/GoldHEN", 0777);
    mkdir("/data/GoldHEN/pms-agent", 0777);
    mkdir(CHEAT_ROOT, 0777);
    mkdir(CHEAT_JSON_DIR, 0777);
    mkdir(CHEAT_SHN_DIR, 0777);
    mkdir(CHEAT_MC4_DIR, 0777);
    mkdir(CHEAT_PATCH_DIR, 0777);
    mkdir(CHEAT_INBOX_DIR, 0777);
    int filed = p4_cheat_intake_boot();          /* never inside a rescan's count (B4) */
    ilog("startup: cheat library ready, filed %d dropped file(s)", filed);
    if (filed > 0)
        notifyf("Filed %d cheat file%s\nThey are ready in the game panel",
                filed, filed == 1 ? "" : "s");

    /* THE PAYLOAD NEVER ARMS THE IN-GAME PLUGIN. It removes it.
     *
     * Every build of that plugin has broken games on this console - first a freeze on "Please
     * wait...", and on the last attempt badly enough that the console had to be rebooted and
     * re-jailbroken. Both the .prx and its line in plugins.ini SURVIVE a reboot and a re-jailbreak,
     * so a console left armed breaks the next game launch with nothing of ours even running, and
     * there is nothing the owner can press to undo it. Cleaning up has to be automatic and it has
     * to happen on every boot.
     *
     * Deploying is still possible on explicit request through /api/engine/agent, for controlled
     * testing only. Nothing automatic writes it, and nothing automatic lists it. */
    /* THE HELPER SWITCHES ITSELF ON, for exactly the installed titles the library has something for.
     *
     * This used to purge unconditionally, and that was right while the module crashed games: a console
     * left armed re-broke the next launch with nothing of ours running. The cause of that was libc
     * stdio, it is fixed, and the engine is verified working in a real game - so what was left was
     * pure friction, because GoldHEN reads plugins.ini only when a game STARTS. The owner had to press
     * a button and then close and reopen the game. Deciding here removes both steps.
     *
     * THE PURGE IS STILL THE RECOVERY PATH, and it is one file away: with autoarm off, this behaves
     * exactly as it always did. So if an agent build ever misbehaves again, the owner opens the app,
     * turns autoarm off, and every game is clean on the next boot - no re-jailbreak needed. */
    if (autoarm_enabled()) {
        int armed = agent_autoarm_reconcile();
        if (armed >= 0)
            ilog("startup: in-game helper armed for %d installed title(s) with cheats", armed);
        else
            ilog("startup: in-game helper could not be armed - GoldHEN's plugin list was not writable");
    } else {
        int rc = agent_purge();
        ilog("startup: autoarm is off - purge removed %d item(s)", rc);
    }
    ilog("startup: running-title watcher starting");
    rt_thread(NULL);                 /* never returns - this thread becomes the watcher */
    return NULL;
}

int main(void) {
    klog_puts("[PMS] PKG MUTANT SHOP for PS4 starting");
    /* A WRITE TO A CLOSED SOCKET MUST NOT KILL US, and on this console that is not a theoretical
       worry: the transfer service opens the package stream, gives up part-way (a task it decides
       to abandon, a retry, a stop) and closes - and the next write raises SIGPIPE, whose default
       action is to terminate. We are injected into a SHARED system process, so "terminate" means
       the shop vanishes mid-install and takes whatever else lives in that process with it.
       Measured: klog logged "A user thread receives a fatal signal" the first time a package was
       served to the console's own downloader. Ignore it and let write() return EPIPE, which every
       loop here already checks. */
    signal(SIGPIPE, SIG_IGN);
    /* NOTHING OF OURS LOADS A SYSTEM MODULE HERE ANY MORE.
       p4_net_bring_up() used to be called on this line, before :8710 is open, to explain why one
       process of this ELF read five projects from GitHub and the next answered RESOLVER_ETIMEDOUT
       twelve times out of twelve. TWO REASONS IT IS GONE FROM BOOT:
       IT BOUGHT A MEASURED ZERO. All five calls return 0 and the PS4 still resolves 0 out of 12.
       Starting nanodns alongside it did not help either. It did not do what it was added to do.
       AND THIS IS THE SLOT THAT COSTS THE WHOLE SHOP. We are injected into a shared system
       process, and bgft_bootstrap() once stopped returning right here: no listener, no health, no
       way to see why. "Every code is non-fatal" is not a property of a call that never comes back,
       and sceSysmoduleLoadModuleInternal is the first thing in this project to do it.
       The function and its note block are kept, behind /api/net/init - which already refuses
       without /data/pkg-mutant-shop/allow-diagnostics - so the measurement can be repeated
       deliberately, by somebody watching, after the shop is already answering. */
    mkdir("/data", 0777);
    mkdir(SHOP_DATA_DIR, 0777);
    ilog("==== BOOT: PKG MUTANT SHOP PS4 %s (%s %s) ====", SHOP_VERSION, __DATE__, __TIME__);
    /* THE LIBRARY'S COVERS, MADE FROM THE GAMES' OWN FILES, before anybody asks for one. On a
       thread, because one pass decodes every PNG in the library and the connection that asked
       for the first cover must not pay for all of them. */
    thumb_fill_start();

    extract_web();
    /* The payloads this ELF carries, written to PB_DIR the same way the UI is written to WEB_ROOT.
       NOTHING IS STARTED HERE. The only loader on this console is GoldHEN's, and the only way to
       reach it is to POST an ELF at :9090 - which is also the only way to learn whether it is
       listening, because a bare connect stops it. Starting payloads unasked over a lane that
       cannot be probed first is not a thing to do on somebody's console every boot. */
    pb_deploy_all();
    ilog("startup: web extracted");
    /* bgft_bootstrap() USED TO BE HERE AND IT IS WHY THE SHOP VANISHED. klog, measured:

           [PMS] startup: web extracted
           <nothing, ever again>

       It loads four system modules and initialises the download service, and inside a
       ScePartyDaemon that has had several payloads injected into it during one session that call
       stops returning. :8710 then never opens, so there is no shop, no health, no UI and no way
       to see what happened - from outside it is indistinguishable from a payload that never ran.

       The install engine is not needed to LISTEN. It is needed to install, and every install
       route already refuses when g_bgft_ready is false. So it moves to startup_extras() with the
       rest of the optional work, after the socket is up. A console whose install engine is wedged
       now still serves its library, its settings and its cheats, and says engine_ready:false -
       which is a diagnosis instead of a silence. */

    int srv = socket(AF_INET, SOCK_STREAM, 0);
    if (srv < 0) {
        notify("PKG MUTANT SHOP could not start\nThe console would not give it a network socket");
        return 1;
    }
    g_srv = srv;
    int opt = 1;
    setsockopt(srv, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));
    {
        /* ON THE LISTENING SOCKET, where it still counts: accepted sockets inherit these, and the
           receive window is negotiated during the handshake - setting them after accept() is too
           late to widen it for that connection. Measured on the PS5, which had the identical
           omission: with the 1 MB bulk buffer alone a 128 MB write ran at 78.6 MB/s, and with these
           as well at 108.7 - the link. A failure here is ignored on purpose; it is a performance
           hint, and a console that will not take it must still serve. */
        int bufsz = 2 << 20;
        setsockopt(srv, SOL_SOCKET, SO_RCVBUF, &bufsz, sizeof(bufsz));
        setsockopt(srv, SOL_SOCKET, SO_SNDBUF, &bufsz, sizeof(bufsz));
    }
    struct sockaddr_in addr;
    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = INADDR_ANY;
    addr.sin_port = htons(PORT);

    /* If an older build of ourselves holds the port, ask it to stand down and take over - the
       normal way this payload is updated. */
    if (bind(srv, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        int taken = 0;
        /* 75 attempts at 400 ms is thirty seconds. Twelve was five, and five is not enough for an
           incumbent that is finishing a transfer before it stands down - the owner then got
           "already running" from a console with no shop on it. This path only runs when somebody
           has deliberately loaded the payload, so waiting is free. */
        for (int attempt = 0; attempt < 75 && !taken; attempt++) {
            if (attempt == 12)
                ilog("serve: :%d is still held - waiting for the incumbent to let go", (int)PORT);
            if (attempt == 0) {
                int q = socket(AF_INET, SOCK_STREAM, 0);
                struct sockaddr_in la;
                memset(&la, 0, sizeof(la));
                la.sin_family = AF_INET;
                la.sin_addr.s_addr = inet_addr("127.0.0.1");
                la.sin_port = htons(PORT);
                struct timeval t2; t2.tv_sec = 3; t2.tv_usec = 0;
                setsockopt(q, SOL_SOCKET, SO_RCVTIMEO, &t2, sizeof(t2));
                if (q >= 0 && connect(q, (struct sockaddr *)&la, sizeof(la)) == 0) {
                    const char *rq = "GET /api/quit HTTP/1.0\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n";
                    write_all(q, rq, strlen(rq));
                    char tmp[64];
                    ssize_t rr = read(q, tmp, sizeof(tmp));
                    (void)rr;
                }
                if (q >= 0) close(q);
            }
            /* STILL THERE AFTER ASKING NICELY? TAKE IT. Four attempts is about 1.6 seconds of
               polite waiting, which is long enough for a healthy instance to finish answering
               /api/quit and close its socket. Past that, the incumbent is not answering - and an
               incumbent that cannot answer is exactly the one the owner cannot get rid of. */
            usleep(400000);
            close(srv);
            srv = socket(AF_INET, SOCK_STREAM, 0);
            if (srv < 0) break;
            g_srv = srv;
            setsockopt(srv, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));
            if (bind(srv, (struct sockaddr *)&addr, sizeof(addr)) == 0) taken = 1;
        }
        if (!taken) {
            /* SAY WHAT IS ACTUALLY WRONG. "Already running, no need to load it again" was the
               message the owner got from a console that was serving nothing at all, every time
               they tried to fix it. If the port could not be taken even after reclaiming, the
               honest statement is that something else is holding it. */
            /* SAY WHAT IS ACTUALLY WRONG, AND WHAT FIXES IT. "Already running, no need to load
               it again" was the message the owner got from a console that was serving nothing at
               all, every single time they tried to fix it. An earlier instance whose accept loop
               has died holds :8710 in its own process, where nothing outside it can reach the
               socket - measured - so a restart is the honest answer, and this build's accept loop
               is what stops it happening again. */
            notifyf("PKG MUTANT SHOP could not take port %d\n"
                    "An earlier copy is stuck on it - restart the console, then open the app again",
                    (int)PORT);
            ilog("serve: :%d held by an unresponsive earlier instance for 30s - giving up",
                 (int)PORT);
            return 0;
        }
    }
    listen(srv, 16);
    /* WITH THE PROCESS ID. What this payload can do depends on the process GoldHEN put it in -
       name lookups were measured 5/5 in one and 0/12 in the next on identical code, and the
       secure-connection stack is counted per process - so the log has to say which one this is. */
    ilog("listening on :%d as %s (pid %d)", PORT, lan_ip_str(), (int)getpid());

    /* EVERYTHING OPTIONAL HAPPENS FROM HERE, ON ITS OWN THREAD, AFTER THE PORT IS OPEN.
       Laying the in-game agent on disk used to run BEFORE this line and stalled there once: the
       payload logged "web: 5 file(s) written" and was never heard from again, so :8710 never
       opened and the console had no shop at all. Nothing that merely helps cheats may be able to
       do that to a shop that installs games. It only has to finish before the next GAME launches,
       which is many seconds away and not something the accept loop is waiting on. */
    {
        pthread_t bg;
        if (pthread_create(&bg, NULL, startup_extras, NULL) == 0) pthread_detach(bg);
    }
    notifyf("PKG MUTANT SHOP v%s is ready\nOpen %s:%d in any browser", SHOP_VERSION, lan_ip_str(), PORT);

    /* THE DASHBOARD APP, after the socket is listening and not before: the install lane serves the
       package to the console from this very process, so there has to be something to serve it. On
       its own thread - a console that is mid-install must not hold up the shop opening. */
    tile_start();

    /* C6: if /data/payloads holds a NEWER build of this shop than the one running, hand it to
       the loader. On its own thread after listen - never on the accept loop. */
    c6_start();

    g_boot_ms = now_ms();
    long long accept_fails = 0;
    while (!g_quit) {
        /* NO LISTENER MEANS MAKE ONE. The failure branch below drops a socket that has stopped
           accepting, and this is where its replacement is built - so a rebind that does not work
           first time is simply tried again on the next pass instead of leaving the console with
           no shop at all. */
        if (srv < 0) {
            int fresh = pms_make_listener();
            if (fresh < 0) { usleep(250 * 1000); continue; }
            srv = fresh;
            g_srv = fresh;
            accept_fails = 0;
            ilog("serve: listening again on :%d", (int)PORT);
        }
        int cl = accept(srv, 0, 0);
        if (cl < 0) {
            /* accept() failing while g_quit is set IS the handover - the quit handler closed this
               socket on purpose so a newly loaded build can bind. */
            if (g_quit) break;
            /* ANYTHING ELSE IS TRANSIENT - BUT `continue` ON ITS OWN IS A BUSY SPIN, and this code
               runs inside a SHARED system daemon. A persistent failure (out of descriptors, say)
               would have pinned a console's core at 100% with no way to tell why. Back off, and say
               so once rather than every time. */
            /* SAY WHY, AND THEN FIX IT. The first version of this logged a count and nothing else,
               and the count is what caught a real failure - 22,800 consecutive failures with the
               port still open, so the kernel completed every handshake and this process could not
               take a single one. From the outside that is a browser saying the connection was
               forcibly closed, and from here it was invisible apart from the count. errno names it.

               A LISTENING SOCKET THAT CANNOT ACCEPT IS NOT WORTH KEEPING. After a run of failures
               this closes it and binds a new one, which recovers from a descriptor that has been
               closed underneath us or a listener the host has broken - the shop coming back by
               itself rather than waiting for someone to notice and reload it. If the rebind also
               fails it keeps the old socket and carries on trying, because a shop with a wounded
               listener is still better than one with none. */
            int e = errno;
            /* THE NUMBER AND NOTHING MORE. strerror() named this 163 on the console that failed,
               and ELAST is 96 - there is no such errno, so the name was invented. The only fact
               worth logging is that accept keeps failing. */
            if (++accept_fails == 1 || (accept_fails % 200) == 0)
                ilog("serve: accept failed %lld time(s) on :%d - errno %d",
                     accept_fails, (int)PORT, e);
            if ((accept_fails % 50) == 0) {
                /* CLOSE IT, THEN REBIND - IN THAT ORDER, WHICH IS THE WHOLE FIX. This used to
                   bind the replacement while the old socket was still listening on the same
                   port; SO_REUSEADDR does not allow that, so it returned EADDRINUSE every time
                   and this recovery never ran once. Measured: 119,000 consecutive failures with
                   :8710 open and the shop unreachable.
                   g_srv is cleared BEFORE the close so the quit handler cannot close a
                   descriptor number that has already been handed back. */
                int old = srv;
                srv = -1;
                g_srv = -1;
                close(old);
                ilog("serve: the listening socket was not accepting - dropped it after "
                     "%lld failure(s), rebinding", accept_fails);
                continue;                       /* the top of the loop builds the replacement */
            }
            usleep(20 * 1000);
            continue;
        }
        accept_fails = 0;
        g_conns_served++;
        /* One thread per connection: a multi-GB upload or a slow client must never stop the UI
           from answering, which is the trap the PS5 build hit with a single accept loop. */
        conn_t *c = (conn_t *)malloc(sizeof(conn_t));
        if (!c) { close(cl); continue; }
        c->fd = cl;
        pthread_t t;
        pthread_attr_t at;
        pthread_attr_init(&at);
        pthread_attr_setstacksize(&at, 256 * 1024);
        if (pthread_create(&t, &at, conn_thread, c) != 0) { free(c); close(cl); }
        else pthread_detach(t);
        pthread_attr_destroy(&at);
    }
    if (g_srv >= 0) { close(g_srv); g_srv = -1; }
    ilog("stopped serving :%d", PORT);
    return 0;
}
