#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run the PS4 payload's Send guards - lifted out of server_ps4.c - on a PC.

WHAT IS UNDER TEST, and why each piece is worth a gate of its own:

  * fs_write_path_allowed() - where POST /api/fs/write may write. Until 3.99.4 it took ANY absolute
    path, and a phone can call it now: a typo in a folder box could replace /system_data files or
    the owner's plugin list without a word. A guard nobody runs is a guard that has quietly let one
    more root through, so the allowed AND the refused paths are both pinned here.
  * fs_drive_root() / fs_write_need() / fs_parse_len() - which drive a path is on (an empty /mnt/usbN
    is a folder on the system partition, so it must be asked whether it is mounted), how much room a
    write must leave - without ever wrapping negative - and a Content-Length read as a number or not
    at all.
  * p4_ports_parse() - the list /api/payloads?ports= turns into loopback probes. 9090 must never
    survive it, whatever the page sends: a bare connect there stops GoldHEN's loader listening.
  * ver_cmp() - the one version rule, from github_lane.h, which every PS4 comparison now uses (the
    ELF's own second copy, p4_vcmp, is gone): the 39 real (have, tag) pairs from the 3.99.4 notes,
    the contract's cases and the tile versions the ELF compares. The expected answers are the
    reference implementation's (vercmp.js), copied here so this test needs nothing but a compiler.
  * accepts_gzip(), hdr_find(), p4_note_text() - the small parsers the gzip lane, the upload
    header (a header name counts only at the start of a line) and the two-line taken notes need.
  * extract_web() + serve_static() (second program) - an unchanged file keeps its mtime and so its
    ETag, gzip goes only to a client that takes it and only from a copy at least as new as the page,
    a page rewritten under an unchanged gzip row takes its gzip copy along, a page KEPT whose copy
    fell behind it (or lost it) gets the copy back while the page itself is not touched, a gzip copy
    that fails half way down is removed rather than served, its ETag is the plain one plus "-gz",
    Vary is sent, config.js is never served compressed, and a rebuilt page loses a gzip copy the new
    build does not carry.
  * fs_recv_write() + fs_send_check() + fs_send_stat() (third program) - the upload itself, through
    stand-in sockets and a temporary folder standing in for the console's /: every refusal before
    anything is made, in THE PS5'S ORDER and with the PS5's codes (a bad length before the path, a
    missing one after it, the offset - digits, at most 1 PiB, and for a check at most the size -
    before the disk), the query's byte counts read as the PS5 reads them, the Content-Length clamp,
    offset absent / empty / 0 starting a new .part, offset/resume, at least 256 KB per write, a write
    whose .part cannot be created or renamed still letting go of the file (no later try is told
    busy), /api/fs/check answering exactly what fs/write would refuse while creating nothing, and THE
    RESUME RACE - two connections writing the same file on real threads, the stale one holding bytes
    it flushes late - with the one-writer list on (it is ended first, and the newer try learns the
    true size; or it will not go and the newer try is told busy) and off (positioned writes alone
    keep the file whole: once with no rename, so Windows runs it too, and once across the rename),
    and on POSIX the same race on REAL socketpairs with the kernel's own shutdown(), which is the
    property the whole fix rests on. Then payloads_place's 64 MiB cap and pb_deploy_all's keep rule
    (keep a taken payload only when ver_cmp says it is NEWER).
  * the ROUTES in front of those (third program, round 3), lifted too, so a check is asked the way
    the console is asked: fs_route (/api/fs/check before the ?path= test, so its own order holds;
    400 path_too_long for a path too long to read whole, never a shorter one), fs_check_route (a
    check from a script may end a stale try; one a browser loaded as an <img>, a script or a page,
    or one with no request text at all, only answers - busy while the file is written, at once, and
    the upload is left alone), fs_write_route (a header that never ends is 431 header_incomplete,
    the PS5's answer), the one-writer list's TICKETS (of two tries waiting for one file the newest
    goes ahead and the older is told busy at once), qparam_fit and fs_q_number read as the PS5 reads
    them (a value that does not fit, is not all digits or has more than 16 significant digits is
    refused, never cut - offset=<forty zeros>7 resumes at 7), a .part that cannot be continued (a
    failed lseek) still letting go of the file, one error code for a broken write, and the names
    payloads_place gives (A-Z a-z 0-9 . _ - only, never a second .elf, never a .bin that was not
    sent as one, the bytes checked before the name). And the PS5's own round-3 rules: a value
    holding a NUL (%00) is refused as 400 bad_path, never read as the part before it; a check never
    displaces a write that is waiting for the file, and cuts off only the try that was there when
    it came; an older waiting write is told it was superseded. In the web program: a kept page whose
    copy shares its mtime is left alone, and one dated ahead of the clock settles after one rewrite.
  * request_origin_ok() (first program): an opaque origin (Origin: null - a sandboxed frame on any
    site) is a page, not a tool, and passes only when Sec-Fetch-Site says it is our own page, an
    address typed in, or a same-site page on a private address; no Sec-Fetch-Site is an older
    browser and passes as before. A page's address is judged by host_is_local, the Host line's own
    test: no sign, no blank, no four-digit or wrapping octet, and 169.254 is private.
  * the LAST PASS (round 5). In the gate program conn_serve ITSELF is lifted and run request by
    request: HEAD is the package stream's only (405 elsewhere - it ran the GET handler, deletes
    included), the one gate stands in front of /pkgfile/ too, a check whose header never ended is 431
    and runs nothing, a NUL in a header is 431 on every route (the Host gate never saw the lines after
    one), and the header is read inside ONE 10 s deadline enforced on every read. CORS: Vary: Origin
    on every answer, a slot per socket, the PS5's 80-byte cap. In the upload program: fs_route's exact
    operation names and 404 "unknown fs op", mkdir's boundary (the PS5's), mkdir and delete sharing the
    PS5's refusal and codes, resume= read whole (400 bad_resume, in the PS5's order), a NUL in an
    upload's header, and one sentence per refusal code.

HOW: the same way tools/test_gh_ini.py does it. The functions are LIFTED OUT OF server_ps4.c BY TEXT,
never reimplemented, because a reimplementation tests this file's idea of the code instead of the
code. server_ps4.c cannot compile on a PC as a whole, so a short prelude supplies what the lifted
pieces need. Nothing is ever sent to a console and nothing outside a temporary folder is written.

    python tools/test_ps4_send_guards.py [--src server_ps4.c] [--lane github_lane.h]
Needs a C compiler on PATH (gcc, cc or clang); skips with a notice if there is none. --src/--lane run
it against other copies (how each check is shown to bite without touching the real file).
"""
import io
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ONC = os.path.join(ROOT, "ps4-app", "onconsole")
SRC = os.path.join(ONC, "server_ps4.c")
LANE = os.path.join(ONC, "github_lane.h")
CHEAT = os.path.join(ONC, "cheat_core.h")


def fail(msg):
    print("FAIL: %s" % msg)
    sys.exit(1)


def extract(src, start_marker, end_func_name):
    """src from start_marker through the closing brace of end_func_name's body."""
    i = src.find(start_marker)
    if i < 0:
        fail("could not find %r in the source - has it been renamed?" % start_marker)
    j = src.find(end_func_name + "(", i)
    if j < 0:
        fail("could not find %r after %r" % (end_func_name, start_marker))
    k = src.find("{", j)
    if k < 0:
        fail("no body for %s" % end_func_name)
    depth = 0
    while k < len(src):
        if src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    fail("unbalanced braces after %s" % end_func_name)


PRELUDE = r"""
/* GENERATED by tools/test_ps4_send_guards.py - do not edit. Everything after this prelude is lifted
   verbatim from ps4-app/onconsole/server_ps4.c (and ver_cmp from github_lane.h). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <limits.h>
static const char *strcasestr_local(const char *hay, const char *needle) {
    size_t n = strlen(needle);
    for (; *hay; hay++) if (!strncasecmp(hay, needle, n)) return hay;
    return NULL;
}
"""

# (have, tag, vcmp(tag, have)) - the 39 live pairs of the 3.99.4 notes, answered by vercmp.js.
# None means "cannot tell".
PAIRS = [
    ("04.16", "v04.17", 1), ("v3.0", "v4.0", 1), ("v0.6.0", "v1.0.0", 1), ("v1.3.2", "v1.4.0", 1),
    ("1.7beta6-fix2", "1.7beta7", 1), ("1.7-beta5fix1", "1.7beta7", 1), ("v0.9.0-beta2", "v0.9.0", 1),
    ("01.08", "1.08", 0), ("1.14", "1.14", 0), ("v1.11", "v1.11", 0), ("0.4", "0.4", 0),
    ("v0.6.3", "v0.6.3", 0), ("3.99.3", "v3.99.3", 0), ("v1.005.000", "v1.005.000", 0),
    ("v1.003.000", "v1.005.000", 1), ("02.08", "2.07", -1), ("v0.6.1", "v0.6.1", 0),
    ("v0.5.1", "v0.6.1", 1), ("v5.0.0", "v5.0.1", 1), ("vk-285-171", "vk-285-177", 1),
    ("vk-285-177", "vk-285-177", 0), ("rarch-v1.22.2-15", "rarch-v1.22.2-15", 0),
    ("v2.0.0-beta-2", "v4.0.0-beta-4", 1), ("v4.0.0-beta-4", "v4.0.0-beta-4", 0),
    ("v0.39", "v0.39", 0), ("00.39", "v0.39", 0), ("Alpha-2.1", "Alpha-2.1", 0),
    ("v1.0.2-254c85f", "v1.0.3-185cdf8", 1), ("v1.0.3-185cdf8", "v1.0.3-185cdf8", 0),
    ("v0.9.8", "v1.4.0", 1), ("alpha", "alpha", 0), ("01.00", "01.00", 0), ("01.39", "v01.41", 1),
    ("01.002.064", "v1.3.0", 1), ("1.16-ng-stable", "1.16-ng-stable", 0),
    ("v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", 1), ("v0.4.16-beta", "v0.4.17-beta", 1),
    ("v0.4.17-beta", "v0.4.17", 1), ("1.7beta5", "1.7-beta5fix1", 1),
]
# (a, b, vcmp(a, b)) - the contract's named cases, and the tile versions the ELF compares.
EXTRA = [
    ("1.7beta6-fix2", "1.7beta7", -1), ("1.7-beta5fix1", "1.7beta6", -1),
    ("v0.9.0-beta2", "v0.9.0", -1), ("alpha", "alpha", 0), ("alpha", "beta", None),
    ("02.08", "2.07", 1), ("Alpha-2.1", "Alpha-2.1", 0), ("v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", -1),
    ("01.04", "1.4", 0), ("01.03", "01.04", -1), ("01.05", "01.04", 1), ("", "01.04", None),
    ("1.00", "01.00", 0), ("v1.2", "1.2.0", 0), ("12345678901234567890", "12345678901234567891", -1),
    # The commit-hash rule, which none of the live pairs can tell apart from "keep every digit":
    # a hash is dropped only when it has a hex LETTER, so a 7-digit build number still counts.
    ("v1.0.0-abc1234", "v1.0.0", 0), ("v1.0-9f8e7d6", "v1.0-1a2b3c4", 0), ("v2.0-1234567", "v2.0", 1),
    ("1.0.0-RC1", "1.0.0", -1), ("1.0.0rc2", "1.0.0-rc1", 1), ("V1.2", "v1.2", 0), ("Beta", "beta", 0),
    ("1.0-test", "1.0.0", -1),
]

PATHS_OK = [
    "/data/pkg-mutant-shop/uploads/game.pkg", "/data/payloads/ps4mount-ps4.elf", "/data/x",
    "/data/pkg-mutant-shop/uploads/.incoming/tmp-1.elf", "/mnt/usb0/homebrews/x.pkg",
    "/mnt/usb7/a", "/mnt/usb12/deep/folder/file.bin", "/user/download/CUSA00001/download0.dat",
]
PATHS_REFUSED = [
    "", "relative/x", "/", "/data", "/data/", "/data/a/", "/data//x", "/datax/a",
    "/data/../system_data/priv/mms/app.db", "/data/a..b", "/mnt/usb0/../../system/x",
    "/system_data/priv/mms/app.db", "/user/app/CUSA00001/app.pkg", "/mnt/usb0", "/mnt/usb0/",
    "/mnt/usb/a", "/mnt/usbx/a", "/mnt/usb0123/a", "/mnt/ext0/homebrew/x.ffpkg", "/user/download/",
    "/user/download", "/data/a\nb", "/data/tab\tname",
]

PORTS = [
    ("8770,1234", [8770, 1234]),
    ("9090", []),
    ("9090,9090,9090", []),
    ("8770,9090,8770, 2121 ,abc,0,65536,70000,-1,1e3,123456,53", [8770, 2121, 53]),
    ("", []),
    (",,,", []),
    ("  8770", [8770]),
    (",".join(str(p) for p in range(8000, 8020)), list(range(8000, 8016))),
    (",".join(["9090"] * 20 + ["8770"]), [8770]),
]

GZIP = [
    ("GET / HTTP/1.1\r\nAccept-Encoding: gzip, deflate\r\n\r\n", 1, "the ordinary browser"),
    ("GET / HTTP/1.1\r\naccept-encoding: GZIP\r\n\r\n", 1, "header and value in any case"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: br\r\n\r\n", 0, "a client that does not take gzip"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: gzip;q=0\r\n\r\n", 0, "gzip refused with q=0"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: gzip; q=0.000\r\n\r\n", 0, "q=0.000 is still a refusal"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: gzip;q=0.5\r\n\r\n", 1, "a low but real preference"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: deflate\r\nX-Other: gzip\r\n\r\n", 0,
     "gzip in a DIFFERENT header does not count"),
    ("GET / HTTP/1.1\r\nHost: x\r\n\r\n", 0, "no header at all"),
]

# (request, request_origin_ok's answer, why) - who may ask at all.
ORIGINS = [
    ("GET / HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n", 1, "no Origin and no Referer: curl, the companion, our tools"),
    ("GET / HTTP/1.1\r\nOrigin: http://10.0.0.5:8710\r\n\r\n", 1, "a page from a private address"),
    ("GET / HTTP/1.1\r\nOrigin: https://evil.example\r\n\r\n", 0, "a page with a public name"),
    ("GET / HTTP/1.1\r\nReferer: https://evil.example/x\r\n\r\n", 0, "...named by its Referer"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\n\r\n", 1,
     "Origin: null from an older browser that sends no Sec-Fetch-Site: as before"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: cross-site\r\nSec-Fetch-Mode: cors\r\n\r\n", 0,
     "OPAQUE ORIGIN: a sandboxed frame on another site is refused"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nsec-fetch-site: CROSS-SITE\r\n\r\n", 0, "...in any case"),
    ("GET / HTTP/1.1\r\nReferer: null\r\nSec-Fetch-Site: cross-site\r\n\r\n", 0,
     "...and so is Referer: null from another site"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: same-origin\r\n\r\n", 1,
     "Origin: null and same-origin: our own page"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: none\r\n\r\n", 1, "...none: an address typed in"),
    ("GET / HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nOrigin: null\r\nSec-Fetch-Site: same-site\r\n\r\n", 1,
     "...same-site, asking a private address"),
    ("GET / HTTP/1.1\r\nHost: shop.example.com\r\nOrigin: null\r\nSec-Fetch-Site: same-site\r\n\r\n", 0,
     "...same-site, but asking this console by a public name"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: same-sitex\r\n\r\n", 0, "...a value it does not know"),
    ("POST / HTTP/1.1\r\nOrigin: null\r\n\r\nx\nsec-fetch-site: cross-site", 1,
     "a Sec-Fetch-Site in the BODY never answers for the header (an older browser still passes)"),
    # ONE TEST FOR AN ADDRESS (round 5): the old helper read the octets with sscanf, which took these.
    ("GET / HTTP/1.1\r\nOrigin: http://+192.168.1.5\r\n\r\n", 0, "a sign before the address is not an address"),
    ("GET / HTTP/1.1\r\nOrigin: http:// 10.0.0.1\r\n\r\n", 0, "...nor a blank"),
    ("GET / HTTP/1.1\r\nOrigin: http://0010.0.0.1\r\n\r\n", 0, "...nor an octet of four digits"),
    ("GET / HTTP/1.1\r\nOrigin: http://4294967306.0.0.1\r\n\r\n", 0, "...nor one that wraps round to 10"),
    ("GET / HTTP/1.1\r\nOrigin: http://10.0.0.5:abc\r\n\r\n", 0, "...nor a port that is not a number"),
    ("GET / HTTP/1.1\r\nReferer: http://10.0.0.5:8710/index.html?x=1#y\r\n\r\n", 1,
     "a Referer with a path, a query and a fragment, on a private address"),
    ("GET / HTTP/1.1\r\nReferer: http://10.0.0.5:8710?x=1\r\n\r\n", 1, "...a query straight after the port"),
    ("GET / HTTP/1.1\r\nOrigin: http://ps5.local:8710\r\n\r\n", 1, "an mDNS page"),
    ("GET / HTTP/1.1\r\nOrigin: http://169.254.3.9\r\n\r\n", 1, "a link-local page"),
    ("GET / HTTP/1.1\r\nHost: 169.254.3.4\r\nOrigin: null\r\nSec-Fetch-Site: same-site\r\n\r\n", 1,
     "same-site, asking a link-local address: served, as on the PS5 (the old helper knew no 169.254)"),
]

# (text, fs_parse_len's answer, the number) - how a stated size is read.
LENS = [
    ("17", 0, 17), (" 17 \r\nHost: c", 0, 17), ("00017\r\n", 0, 17), ("0", 0, 0),
    ("1125899906842624", 0, 1125899906842624),            # exactly 1 PiB is still a size
    ("1125899906842625", -2, 0), ("9223372036854775807", -2, 0),
    ("99999999999999999999999999999999", -2, 0),
    ("", -1, 0), ("\r\n", -1, 0), ("abc", -1, 0), ("-5", -1, 0), ("+5", -1, 0), ("17abc", -1, 0),
    ("17 18", -1, 0), ("0x10", -1, 0),
]

MAIN = r"""

static int g_fail, g_n;
static void ck(int cond, const char *what) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n", what); g_fail++; }
}
static const char *vname(int r) {
    return r == 1 ? "newer" : r == -1 ? "older" : r == 0 ? "same" : r == -2 ? "cannot tell" : "?";
}

struct vcase { const char *a, *b; int want; };
static const struct vcase VC[] = {
@VC@
  { 0, 0, 0 }
};
static const char *P_OK[] = { @POK@ 0 };
static const char *P_NO[] = { @PNO@ 0 };
struct pcase { const char *list; int n; int want[20]; };
static const struct pcase PC[] = {
@PC@
  { 0, 0, {0} }
};
struct gcase { const char *req; int want; const char *why; };
static const struct gcase GC[] = {
@GC@
  { 0, 0, 0 }
};
struct lcase { const char *s; int rc; long long v; };
static const struct lcase LC[] = {
@LC@
  { 0, 0, 0 }
};
struct ocase { const char *req; int want; const char *why; };
static const struct ocase OC[] = {
@OC@
  { 0, 0, 0 }
};

/* hdr_find's answer for one request, as the number after the colon or -1 for none */
static long long hdr_val(const char *req) {
    const char *e = strstr(req, "\r\n\r\n");
    int hl = e ? (int)(e - req) + 4 : (int)strlen(req);
    const char *h = hdr_find(req, hl, "content-length:");
    return h ? atoll(h + 15) : -1;
}

int main(void) {
    char msg[600];
    printf("== fs_write_path_allowed: where a Send may write ==\n");
    for (int i = 0; P_OK[i]; i++) {
        snprintf(msg, sizeof(msg), "allowed: %s", P_OK[i]);
        ck(fs_write_path_allowed(P_OK[i]) == 1, msg);
    }
    for (int i = 0; P_NO[i]; i++) {
        snprintf(msg, sizeof(msg), "refused: %s", P_NO[i]);
        ck(fs_write_path_allowed(P_NO[i]) == 0, msg);
    }
    ck(fs_write_path_allowed(NULL) == 0, "refused: NULL");

    printf("== fs_drive_root: which drive must be asked whether it is plugged in ==\n");
    {
        char d[64];
        ck(fs_drive_root("/mnt/usb0/homebrews/x.pkg", d, sizeof(d)) == 1 && !strcmp(d, "/mnt/usb0"),
           "a file on usb0 is asked about /mnt/usb0");
        ck(fs_drive_root("/mnt/usb1", d, sizeof(d)) == 1 && !strcmp(d, "/mnt/usb1"),
           "the drive root itself");
        ck(fs_drive_root("/data/payloads/x.elf", d, sizeof(d)) == 0, "/data is not a drive");
        ck(fs_drive_root("/mnt/", d, sizeof(d)) == 0, "/mnt/ alone names no drive");
        ck(fs_drive_root("/mnt/usb0/x", d, 6) == 0, "a drive name that does not fit is refused, not cut");
    }

    printf("== fs_write_need: the room a write must leave, never wrapping ==\n");
    {
        long long MB = 1LL << 20;
        ck(fs_write_need(0) == 16 * MB, "an empty file still needs the small slack");
        ck(fs_write_need(64 * MB - 1) == 64 * MB - 1 + 16 * MB, "under 64 MB: +16 MB");
        ck(fs_write_need(64 * MB) == 64 * MB + 256 * MB, "64 MB and up: +256 MB");
        ck(fs_write_need(-5) == 16 * MB, "a negative length is treated as nothing");
        ck(fs_write_need(1LL << 50) == (1LL << 50) + 256 * MB, "1 PiB: +256 MB, exactly");
        ck(fs_write_need(LLONG_MAX) == LLONG_MAX, "the largest length saturates instead of wrapping negative");
        ck(fs_write_need(LLONG_MAX - 256 * MB + 1) == LLONG_MAX, "...and so does one just under the slack");
        ck(fs_write_need(LLONG_MAX - 256 * MB) == LLONG_MAX, "...and one exactly at it");
    }

    printf("== fs_parse_len: a stated size is a plain number or nothing ==\n");
    for (int i = 0; LC[i].s; i++) {
        long long v = -7;
        int rc = fs_parse_len(LC[i].s, &v);
        snprintf(msg, sizeof(msg), "\"%s\" -> %s", LC[i].s,
                 LC[i].rc == 0 ? "a size" : LC[i].rc == -2 ? "too large" : "not a number");
        ck(rc == LC[i].rc && (rc != 0 || v == LC[i].v), msg);
    }
    {
        long long v = 5;
        ck(fs_parse_len(NULL, &v) == -1 && v == 0, "no text at all: not a number");
    }

    printf("== p4_ports_parse: what /api/payloads?ports= may probe ==\n");
    for (int i = 0; PC[i].list; i++) {
        int out[P4_PORTS_MAX + 4];
        for (int k = 0; k < P4_PORTS_MAX + 4; k++) out[k] = -7;
        int n = p4_ports_parse(PC[i].list, out, P4_PORTS_MAX);
        int same = (n == PC[i].n);
        for (int k = 0; same && k < n; k++) same = (out[k] == PC[i].want[k]);
        int no9090 = 1;
        for (int k = 0; k < n; k++) if (out[k] == 9090) no9090 = 0;
        snprintf(msg, sizeof(msg), "\"%.60s%s\" -> %d port(s)", PC[i].list,
                 strlen(PC[i].list) > 60 ? "..." : "", PC[i].n);
        ck(same, msg);
        ck(no9090, "...and 9090 never survives");
        ck(n <= P4_PORTS_MAX, "...and never more than 16");
        ck(out[P4_PORTS_MAX] == -7, "...and nothing is written past the 16th slot");
    }

    printf("== ver_cmp: the one version rule the PS4 compares with (39 live pairs + its own cases) ==\n");
    for (int i = 0; VC[i].a; i++) {
        int got = ver_cmp(VC[i].a, VC[i].b);
        snprintf(msg, sizeof(msg), "%-22s vs %-20s want %-11s got %s", VC[i].a, VC[i].b,
                 vname(VC[i].want), vname(got));
        ck(got == VC[i].want, msg);
        /* and it is antisymmetric: swapping the sides flips the answer */
        int back = ver_cmp(VC[i].b, VC[i].a);
        int flip = VC[i].want == -2 ? -2 : -VC[i].want;
        snprintf(msg, sizeof(msg), "%s vs %s swapped gives the opposite", VC[i].b, VC[i].a);
        ck(back == flip, msg);
    }

    printf("== accepts_gzip: who gets the compressed page ==\n");
    for (int i = 0; GC[i].req; i++) ck(accepts_gzip(GC[i].req) == GC[i].want, GC[i].why);
    ck(accepts_gzip(NULL) == 0, "a caller with no request gets the plain file");

    printf("== hdr_find: a header is looked for only in the header, and only where a line starts ==\n");
    {
        const char *r1 = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nContent-Length: 17\r\n\r\n"
                         "content-length: 9";
        int hl1 = (int)(strstr(r1, "\r\n\r\n") - r1) + 4;
        const char *h = hdr_find(r1, hl1, "content-length:");
        ck(h && atoll(h + 15) == 17, "the real header is found");
        const char *r2 = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: c\r\n\r\ncontent-length: 9";
        int hl2 = (int)(strstr(r2, "\r\n\r\n") - r2) + 4;
        ck(hdr_find(r2, hl2, "content-length:") == NULL,
           "a body that CONTAINS the header name cannot answer for a header that was never sent");
        ck(hdr_val("POST / HTTP/1.1\r\nX-Content-Length: 5\r\nContent-Length: 17\r\n\r\n") == 17,
           "X-Content-Length: earlier in the header is not Content-Length");
        ck(hdr_val("POST / HTTP/1.1\r\nOriginal-Content-Length: 99\r\nHost: c\r\n\r\n") == -1,
           "...and Original-Content-Length: alone is no Content-Length at all");
        ck(hdr_val("POST /api/fs/write?note=content-length:9 HTTP/1.1\r\nContent-Length: 17\r\n\r\n") == 17,
           "the name inside the request target does not count");
        ck(hdr_val("Content-Length: 3\r\nHost: c\r\n\r\n") == -1,
           "the request line is never a header, so the very first byte never matches");
        ck(hdr_val("POST / HTTP/1.1\nHost: c\ncontent-LENGTH: 21\n\n") == 21,
           "LF-only line ends and any case still count");
    }

    printf("== host_is_local: the names the API answers to (N1) ==\n");
    {
        struct { const char *h; int want; } H[] = {
            { "10.0.0.86", 1 }, { "192.168.1.20", 1 }, { "172.16.0.1", 1 }, { "172.31.255.254", 1 },
            { "172.32.0.1", 0 }, { "169.254.1.1", 1 }, { "127.0.0.1", 1 }, { "localhost", 1 },
            { "ps5.local", 1 }, { "LOCALHOST", 1 }, { "10.0.0.86:8710", 1 }, { "shop.example.com", 0 },
            { "10.0.0.1.evil.example", 0 }, { "10.0.0", 0 }, { "10.0.0.256", 0 }, { "", 0 },
            { "evil.local.example", 0 }, { "a..b.local", 0 }, { "8.8.8.8", 0 }, { "::1", 0 },
            { 0, 0 } };
        for (int i = 0; H[i].h; i++) {
            char m[120];
            snprintf(m, sizeof(m), "%s -> %s", H[i].h, H[i].want ? "ours" : "not ours");
            ck(host_is_local(H[i].h, strlen(H[i].h)) == H[i].want, m);
        }
        ck(host_is_local("10.0.0.86:8710x", 15) == 0, "junk after the port is not ours");
        ck(host_is_local("10.0.0.86:", 10) == 0, "an empty port is not an address");
    }

    printf("== request_origin_ok: who may ask at all, an opaque origin included ==\n");
    for (int i = 0; OC[i].req; i++) ck(request_origin_ok(OC[i].req) == OC[i].want, OC[i].why);

    printf("== p4_note_text: the two-line taken note ==\n");
    {
        char o[200];
        const char *up = "0123456789ABCDEF0123456789abcdef0123456789ABCDEF0123456789abcdef";
        p4_note_text(o, sizeof(o), "v1.2.3", up);
        ck(!strcmp(o, "v1.2.3\n0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"),
           "tag, newline, the checksum in lower case");
        p4_note_text(o, sizeof(o), "v1.2.3", "");
        ck(!strcmp(o, "v1.2.3"), "no checksum: one line, exactly as before");
        p4_note_text(o, sizeof(o), "v1.2.3", "not-a-sha");
        ck(!strcmp(o, "v1.2.3"), "a malformed checksum is not written down");
        p4_note_text(o, sizeof(o), "", up);
        ck(o[0] == 0, "no tag: no note at all");
    }

    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


# ---- the second program: the web files on disk and how they are served -----------------------------
# extract_web() and serve_static() run against a temporary folder standing in for /data, with a
# small WEB_FILES table that the checks swap between "builds". Nothing may be created outside that
# folder: extract_web makes "/data" and the shop folder by literal name, so mkdir is routed through
# a guard that refuses any path outside the temporary root - on a PC "/data" would be C:\data.
WEB_PRELUDE = r"""
/* GENERATED by tools/test_ps4_send_guards.py - do not edit. Lifted verbatim from server_ps4.c below. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/time.h>
#if defined(_WIN32) || defined(__MINGW32__)
#include <direct.h>
#include <sys/utime.h>
/* stdlib.h declares _fmode on this platform; setting it makes open() binary, as on the console */
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
static int pms_os_mkdir(const char *p) { return _mkdir(p); }
/* the console's utimes(), from what this platform has: whole seconds are all the checks compare */
static int pms_utimes(const char *p, const struct timeval *tv) {
    struct utimbuf u;
    u.actime = (time_t)tv[0].tv_sec;
    u.modtime = (time_t)tv[1].tv_sec;
    return utime(p, &u);
}
#define utimes(p, tv) pms_utimes(p, tv)
#else
#include <utime.h>
static int pms_os_mkdir(const char *p) { return mkdir(p, 0777); }
#endif
#define PMS_ROOT "@ROOT@"
static int pms_guard_mkdir(const char *p) {
    if (strncmp(p, PMS_ROOT, strlen(PMS_ROOT))) return -1;   /* never outside the test folder */
    return pms_os_mkdir(p);
}
#define mkdir(p, m) pms_guard_mkdir(p)
/* A drive that fills up half way through a gzip copy: while g_fail_gz is set, a write to a file
   whose name ends in .gz puts half its bytes down and then fails, as a full disk does. */
static int g_fail_gz;
static signed char g_fd_gz[256];
static int g_gz_writes;                 /* writes to .gz files: how "nothing was written" is seen */
static int pms_web_open(const char *p, int fl, ...) {
    int mode = 0;
    if (fl & O_CREAT) { va_list ap; va_start(ap, fl); mode = va_arg(ap, int); va_end(ap); }
    int fd = open(p, fl, mode);
    size_t n = strlen(p);
    if (fd >= 0 && fd < 256) g_fd_gz[fd] = (signed char)(n >= 3 && !strcmp(p + n - 3, ".gz"));
    return fd;
}
static ssize_t pms_web_write(int fd, const void *b, size_t n) {
    if (fd >= 0 && fd < 256 && g_fd_gz[fd]) g_gz_writes++;
    if (g_fail_gz && fd >= 0 && fd < 256 && g_fd_gz[fd]) {
        if (g_fd_gz[fd] == 2 || n < 2) return -1;
        g_fd_gz[fd] = 2;
        return (ssize_t)write(fd, b, n / 2);
    }
    return (ssize_t)write(fd, b, n);
}
#define open(...)      pms_web_open(__VA_ARGS__)
#define write(f, b, n) pms_web_write(f, b, n)
#define SHOP_DATA_DIR PMS_ROOT
#define WEB_ROOT      PMS_ROOT "/web"
static void ilog(const char *fmt, ...) { (void)fmt; }
static const char *strcasestr_local(const char *hay, const char *needle) {
    size_t n = strlen(needle);
    for (; *hay; hay++) if (!strncasecmp(hay, needle, n)) return hay;
    return NULL;
}
#define CORS_LINE_MAX 264
static void cors_line(int fd, char *out, size_t osz) { (void)fd; (void)osz; out[0] = 0; }
typedef struct { const char *path; const unsigned char *data; unsigned int len; } web_file_t;
static web_file_t WEB_FILES[8];
static int WEB_FILES_COUNT;
"""

WEB_MAIN = r"""

static int g_fail, g_n;
static void ck(int cond, const char *what) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n", what); g_fail++; }
    else       printf("  ok   %s\n", what);
}
static char g_resp[8192];
/* serve_static into a file, then read back what went on the wire */
static const char *serve(const char *path, const char *req) {
    char f[600];
    snprintf(f, sizeof(f), "%s/resp.txt", PMS_ROOT);
    int fd = open(f, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    serve_static(fd, path, req);
    close(fd);
    int r = open(f, O_RDONLY);
    int n = (int)read(r, g_resp, sizeof(g_resp) - 1);
    close(r);
    g_resp[n > 0 ? n : 0] = 0;
    return g_resp;
}
static const char *body_of(const char *resp) {
    const char *b = strstr(resp, "\r\n\r\n");
    return b ? b + 4 : "";
}
static long long mtime_of(const char *rel) {
    char p[600]; struct stat st;
    snprintf(p, sizeof(p), "%s/%s", WEB_ROOT, rel);
    return stat(p, &st) == 0 ? (long long)st.st_mtime : -1;
}
static long long size_of(const char *rel) {
    char p[600]; struct stat st;
    snprintf(p, sizeof(p), "%s/%s", WEB_ROOT, rel);
    return stat(p, &st) == 0 ? (long long)st.st_size : -1;
}
static void set_mtime(const char *rel, long long t) {
    char p[600];
    snprintf(p, sizeof(p), "%s/%s", WEB_ROOT, rel);
    struct utimbuf u; u.actime = (time_t)t; u.modtime = (time_t)t;
    utime(p, &u);
}
static void put(int i, const char *path, const char *text) {
    WEB_FILES[i].path = path;
    WEB_FILES[i].data = (const unsigned char *)text;
    WEB_FILES[i].len = (unsigned int)strlen(text);
}

int main(void) {
    char msg[300], etag[80];
    pms_os_mkdir(PMS_ROOT);
    printf("== extract_web lays the bundle down ==\n");
    put(0, "config.js", "window.PMS_CONFIG={};");
    put(1, "config.js.gz", "NOT-A-REAL-GZIP");
    put(2, "index.html", "<html>build one</html>");
    put(3, "index.html.gz", "GZIP-OF-BUILD-ONE");
    put(4, "lang/ru.js", "(window.PMS_I18N=window.PMS_I18N||{}).ru={};");
    WEB_FILES_COUNT = 5;
    extract_web();
    ck(size_of("index.html") == 22 && size_of("index.html.gz") == 17, "the page and its gzip copy");
    ck(size_of("lang/ru.js") > 0, "a language pack one folder down, folder made on the way");
    ck(size_of("config.js") > 0, "config.js the first time");
    ck(size_of("config.js.gz") < 0, "but NEVER a gzip copy of config.js");

    printf("== an unchanged file keeps its mtime, so its ETag survives a reload of the ELF ==\n");
    long long now = (long long)time(NULL);
    set_mtime("index.html", now - 100);
    set_mtime("index.html.gz", now - 50);
    set_mtime("lang/ru.js", now - 100);
    extract_web();
    ck(mtime_of("index.html") == now - 100, "index.html was not rewritten");
    ck(mtime_of("index.html.gz") == now - 50, "nor was its gzip copy");
    ck(mtime_of("lang/ru.js") == now - 100, "nor the language pack");

    printf("== serve_static: gzip to a client that takes it ==\n");
    snprintf(etag, sizeof(etag), "\"%llx-%llx-gz\"", 22ULL, (unsigned long long)(now - 100));
    const char *r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip, deflate\r\n\r\n");
    ck(strstr(r, "200 OK") != NULL, "200");
    ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL, "Content-Encoding: gzip");
    ck(strstr(r, "Vary: Accept-Encoding\r\n") != NULL, "Vary: Accept-Encoding");
    ck(strstr(r, "Content-Type: text/html; charset=utf-8\r\n") != NULL, "still typed as the page");
    snprintf(msg, sizeof(msg), "ETag is the PLAIN file's tag plus -gz: %s", etag);
    ck(strstr(r, etag) != NULL, msg);
    ck(!strcmp(body_of(r), "GZIP-OF-BUILD-ONE"), "the body is the gzip copy");
    {
        char req[300];
        snprintf(req, sizeof(req), "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\nIf-None-Match: %s\r\n\r\n", etag);
        r = serve("/", req);
        ck(strstr(r, "304 Not Modified") != NULL, "a reload with that tag is a 304");
        ck(strstr(r, "Vary: Accept-Encoding\r\n") != NULL, "...which says it varies too");
        ck(body_of(r)[0] == 0, "...with no body");
    }

    printf("== serve_static: the plain file to a client that does not ==\n");
    r = serve("/index.html", "GET /index.html HTTP/1.1\r\nHost: x\r\n\r\n");
    ck(strstr(r, "Content-Encoding") == NULL, "no Content-Encoding");
    ck(strstr(r, "Vary: Accept-Encoding\r\n") != NULL, "but Vary, because a gzip copy exists");
    snprintf(etag, sizeof(etag), "\"%llx-%llx\"", 22ULL, (unsigned long long)(now - 100));
    ck(strstr(r, etag) != NULL, "and the plain tag");
    ck(!strcmp(body_of(r), "<html>build one</html>"), "and the plain body");
    r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip;q=0\r\n\r\n");
    ck(strstr(r, "Content-Encoding") == NULL, "gzip;q=0 gets the plain file");

    printf("== .js is typed UTF-8, and a file with no gzip copy says nothing about varying ==\n");
    r = serve("/lang/ru.js", "GET /lang/ru.js HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
    ck(strstr(r, "Content-Type: application/javascript; charset=utf-8\r\n") != NULL,
       "application/javascript; charset=utf-8");
    ck(strstr(r, "Vary:") == NULL && strstr(r, "Content-Encoding") == NULL, "no Vary, no encoding");

    printf("== config.js is never served compressed, whatever is on disk ==\n");
    {
        char p[600];
        snprintf(p, sizeof(p), "%s/config.js.gz", WEB_ROOT);
        int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "STALE", 5);
        close(fd);
        r = serve("/config.js", "GET /config.js HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding") == NULL && !strcmp(body_of(r), "window.PMS_CONFIG={};"),
           "the deployed config.js, uncompressed");
        unlink(p);
    }

    printf("== a gzip copy OLDER than its page is never served for it ==\n");
    set_mtime("index.html.gz", now - 200);
    r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
    ck(strstr(r, "Content-Encoding") == NULL && !strcmp(body_of(r), "<html>build one</html>"),
       "the plain page instead");

    printf("== a page rewritten under an UNCHANGED gzip row takes its gzip copy along ==\n");
    {
        /* an index.html pushed by hand (or a switch to another build and back): the plain file
           differs from the bundle, the gzip copy on disk is byte-identical to the bundle's row
           and older than the page */
        char p[600];
        snprintf(p, sizeof(p), "%s/index.html", WEB_ROOT);
        int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "<html>pushed by hand</html>", 27);
        close(fd);
        set_mtime("index.html", now - 300);
        set_mtime("index.html.gz", now - 500);
        extract_web();
        ck(size_of("index.html") == 22, "the page is put back to the bundle's");
        ck(size_of("index.html.gz") == 17 && mtime_of("index.html.gz") >= mtime_of("index.html"),
           "...and its gzip copy, the same bytes, is at least as new as the page again");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL && !strcmp(body_of(r), "GZIP-OF-BUILD-ONE"),
           "...so a gzip client gets the compressed page, not the whole one");
        ck(size_of("config.js.gz") < 0, "...and config.js still has no gzip copy");
    }

    printf("== a page KEPT as it is, whose gzip copy fell behind it, gets its copy back ==\n");
    {
        /* the bundle's own bytes, written over the page by something other than extract_web after
           its gzip copy was laid down: the page is kept, so only its copy can be brought up */
        char p[600];
        snprintf(p, sizeof(p), "%s/index.html", WEB_ROOT);
        int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "<html>build one</html>", 22);
        close(fd);
        set_mtime("index.html", now - 300);
        set_mtime("index.html.gz", now - 500);
        extract_web();
        ck(mtime_of("index.html") == now - 300, "the page is not rewritten - its ETag survives");
        ck(size_of("index.html.gz") == 17 && mtime_of("index.html.gz") >= mtime_of("index.html"),
           "...but its gzip copy is laid down again, at least as new as the page");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL && !strcmp(body_of(r), "GZIP-OF-BUILD-ONE"),
           "...so a gzip client gets the compressed page again");
        set_mtime("index.html.gz", now - 200);
        extract_web();
        ck(mtime_of("index.html.gz") == now - 200, "a copy already as new as its page is not touched");
        snprintf(p, sizeof(p), "%s/index.html.gz", WEB_ROOT);
        unlink(p);
        extract_web();
        ck(size_of("index.html.gz") == 17 && mtime_of("index.html.gz") >= mtime_of("index.html"),
           "a missing copy is laid down again");
        ck(mtime_of("index.html") == now - 300, "...and still the page itself is not touched");
    }

    printf("== a kept page whose copy is dated the SAME second is left alone ==\n");
    {
        /* extract_web writes a page and its copy in the same second, so equal mtimes are the
           ordinary state - a copy rewritten then would be rewritten on every load */
        set_mtime("index.html", now - 300);
        set_mtime("index.html.gz", now - 300);
        g_gz_writes = 0;
        extract_web();
        ck(g_gz_writes == 0 && mtime_of("index.html.gz") == now - 300,
           "a copy exactly as new as its page is not written again, and keeps its mtime");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL, "...and it is the one a gzip client gets");
    }

    printf("== a kept page dated AHEAD of the clock: its copy is laid down once, then settles ==\n");
    {
        /* the page was written while the console's clock ran ahead: a copy dated "now" is still
           older than it - never served, and rewritten on every load */
        set_mtime("index.html", now + 100000);
        set_mtime("index.html.gz", now - 300);
        g_gz_writes = 0;
        extract_web();
        ck(g_gz_writes > 0 && mtime_of("index.html.gz") >= now + 100000,
           "the copy is laid down again and dated no earlier than its page");
        ck(mtime_of("index.html") == now + 100000, "...the page itself is not touched - its ETag stands");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL && !strcmp(body_of(r), "GZIP-OF-BUILD-ONE"),
           "...so a gzip client gets the compressed page");
        g_gz_writes = 0;
        extract_web();
        ck(g_gz_writes == 0, "...and the next load writes nothing: it has settled");
        set_mtime("index.html", now - 300);
        set_mtime("index.html.gz", now - 200);
    }

    printf("== a gzip copy that does not go down whole is removed, never left to be served ==\n");
    {
        char p[600];
        snprintf(p, sizeof(p), "%s/index.html", WEB_ROOT);
        /* the gzip row itself fails half way (this bundle has the page first, its copy after it) */
        int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "<html>pushed by hand</html>", 27);
        close(fd);
        g_fail_gz = 1;
        extract_web();
        g_fail_gz = 0;
        ck(size_of("index.html") == 22, "the page goes down");
        ck(size_of("index.html.gz") < 0, "...its gzip copy fails half way and is removed, not left half written");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding") == NULL && !strcmp(body_of(r), "<html>build one</html>"),
           "...so a gzip client gets the whole page, not a broken one");
        extract_web();
        ck(size_of("index.html.gz") == 17, "the next load lays the copy down");
        /* the copy written WITH its page fails: here the gzip row comes first and is kept, so
           nothing after it in the bundle would ever clean up */
        web_file_t sw = WEB_FILES[2]; WEB_FILES[2] = WEB_FILES[3]; WEB_FILES[3] = sw;
        fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "<html>pushed by hand</html>", 27);
        close(fd);
        g_fail_gz = 1;
        extract_web();
        g_fail_gz = 0;
        ck(size_of("index.html") == 22 && size_of("index.html.gz") < 0,
           "a copy rewritten along with its page that fails half way is removed too");
        sw = WEB_FILES[2]; WEB_FILES[2] = WEB_FILES[3]; WEB_FILES[3] = sw;
        extract_web();
        ck(size_of("index.html.gz") == 17 && mtime_of("index.html.gz") >= mtime_of("index.html"),
           "...and is back, current, on the next load");
    }

    printf("== a new build: the changed page is rewritten and a gzip copy it no longer carries goes ==\n");
    put(2, "index.html", "<html>build two!</html>");
    WEB_FILES[3] = WEB_FILES[4];          /* drop index.html.gz from the bundle */
    WEB_FILES_COUNT = 4;
    extract_web();
    ck(size_of("index.html") == 23, "index.html is the new build");
    ck(size_of("index.html.gz") < 0, "and the old build's gzip copy is gone");
    r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
    ck(strstr(r, "Content-Encoding") == NULL && !strcmp(body_of(r), "<html>build two!</html>"),
       "so a gzip client gets the new page, not the old compressed one");

    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


# ---- the third program: the upload itself -------------------------------------------------------
# fs_recv_write(), fs_send_check() and fs_send_stat() run unchanged against stand-ins:
#   * SOCK is a "socket" whose reads come from a buffer the check fills (and can cut short, which is
#     a dropped phone) and whose writes are captured - for the checks that need one connection;
#   * PS_BASE.. are pipe sockets for the race: a read BLOCKS until the client sends more, closes, or
#     the server shuts the socket down - which is what a stalled phone looks like to the thread
#     serving it - so two connections run on real threads against one file;
#   * every absolute console path is moved under the temporary folder, so "/data/x" here is
#     <tmp>/console/data/x and nothing on this PC outside that folder is touched;
#   * statvfs answers a free-space figure the checks choose, which is how "no room" is reached
#     without filling a disk; every write() to a file is measured, which is how "at least 256 KB per
#     write" is checked rather than trusted;
#   * usleep sleeps for real, except while a check waits out a writer it has made deaf on purpose
#     (the busy case), where the ten seconds pass as fast as the threads can yield;
#   * gh_send_payload, the one function that would reach GoldHEN's loader, is a stub that only
#     counts its calls. Nothing here opens a network connection.
UP_PRELUDE = r"""
/* GENERATED by tools/test_ps4_send_guards.py - do not edit. Lifted verbatim from server_ps4.c below. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <limits.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <pthread.h>
#include <sched.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/time.h>
#if defined(_WIN32) || defined(__MINGW32__)
#include <direct.h>
/* stdlib.h declares _fmode on this platform; setting it makes open() binary, as on the console */
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
static int pms_os_mkdir(const char *p) { return _mkdir(p); }
#else
#include <signal.h>
#include <sys/socket.h>
#include <sys/ioctl.h>
static int pms_os_mkdir(const char *p) { return mkdir(p, 0777); }
#endif
#ifndef SHUT_RD
#define SHUT_RD 0
#endif
#ifndef SHUT_WR
#define SHUT_WR 1
#endif
#ifndef SHUT_RDWR
#define SHUT_RDWR 2
#endif
#ifndef SOL_SOCKET
#define SOL_SOCKET 0xffff
#endif
#ifndef SO_RCVTIMEO
#define SO_RCVTIMEO 0x1006
#endif
#define PMS_ROOT "@ROOT@"
#define SOCK 1000
#define SHOP_DATA_DIR  "/data/pkg-mutant-shop"
#define PB_DIR         "/data/pkg-mutant-shop/payloads"
#define HB_DIR         "/data/pkg-mutant-shop/homebrews"
#define GH_PAYLOAD_DIR "/data/payloads"

static void ilog(const char *fmt, ...) { (void)fmt; }
static long long now_ms(void) { static long long t = 0; return t += 1; }
/* the socket's options have no meaning for a buffer */
static int pms_noop(int fd, ...) { (void)fd; return 0; }

/* SOCK: reads from g_in (at most g_in_cut bytes in all), writes into g_out */
static const char *g_in; static long long g_in_len, g_in_pos, g_in_cut;
static char g_out[8192]; static size_t g_out_len;
static long long g_wsz[4096]; static int g_wn;          /* sizes of writes to files */
static int g_fail_fwrite;                               /* a drive that refuses every write */
static pthread_mutex_t g_wlock = PTHREAD_MUTEX_INITIALIZER;

/* PIPE SOCKETS: what the client has sent so far is data[0..avail); a read blocks for more */
#define PS_BASE 2000
#define PS_N 16
typedef struct {
    pthread_mutex_t m; pthread_cond_t c;
    const char *data; long long avail, pos;
    int eof;        /* the client closed */
    int shut;       /* shutdown(SHUT_RD or SHUT_RDWR): reads end, as on the console's FreeBSD */
    int wshut;      /* no more writes */
    int deaf;       /* a writer that does not wake when shut down - the busy case */
    int waiting;    /* a reader is blocked right now */
    char out[4096]; size_t outn;
} psock_t;
static psock_t g_ps[PS_N];
static int ps_is(int fd) { return fd >= PS_BASE && fd < PS_BASE + PS_N; }
static ssize_t ps_read(int fd, void *b, size_t n) {
    psock_t *s = &g_ps[fd - PS_BASE];
    pthread_mutex_lock(&s->m);
    for (;;) {
        if (s->shut && !s->deaf) { pthread_mutex_unlock(&s->m); return 0; }
        if (s->pos < s->avail) break;
        if (s->eof) { pthread_mutex_unlock(&s->m); return 0; }
        s->waiting = 1;
        pthread_cond_wait(&s->c, &s->m);
        s->waiting = 0;
    }
    long long left = s->avail - s->pos;
    if ((long long)n > left) n = (size_t)left;
    if (n > 70000) n = 70000;                            /* a network hands over pieces */
    memcpy(b, s->data + s->pos, n);
    s->pos += (long long)n;
    pthread_mutex_unlock(&s->m);
    return (ssize_t)n;
}
static ssize_t ps_write(int fd, const void *b, size_t n) {
    psock_t *s = &g_ps[fd - PS_BASE];
    pthread_mutex_lock(&s->m);
    if (s->shut || s->wshut) { pthread_mutex_unlock(&s->m); return -1; }
    size_t room = sizeof(s->out) - 1 - s->outn;
    if (n > room) n = room;
    memcpy(s->out + s->outn, b, n);
    s->outn += n;
    s->out[s->outn] = 0;
    pthread_mutex_unlock(&s->m);
    return (ssize_t)n;
}
static int pms_shutdown(int fd, int how) {
    if (!ps_is(fd)) {
#if !defined(_WIN32)
        /* a REAL socket (the real-socket race): the kernel's own shutdown() */
        if (fd >= 0 && fd != SOCK) return shutdown(fd, how);
#endif
        return 0;
    }
    psock_t *s = &g_ps[fd - PS_BASE];
    pthread_mutex_lock(&s->m);
    if (how == SHUT_WR) s->wshut = 1;
    else { s->shut = 1; if (how == SHUT_RDWR) s->wshut = 1; }
    pthread_cond_broadcast(&s->c);
    pthread_mutex_unlock(&s->m);
    return 0;
}

static ssize_t pms_read(int fd, void *b, size_t n) {
    if (ps_is(fd)) return ps_read(fd, b, n);
    if (fd != SOCK) return read(fd, b, n);
    long long end = g_in_cut < g_in_len ? g_in_cut : g_in_len;
    long long left = end - g_in_pos;
    if (left <= 0) return 0;
    if ((long long)n > left) n = (size_t)left;
    if (n > 70000) n = 70000;                            /* a network hands over pieces */
    memcpy(b, g_in + g_in_pos, n);
    g_in_pos += (long long)n;
    return (ssize_t)n;
}
static ssize_t pms_write(int fd, const void *b, size_t n) {
    if (ps_is(fd)) return ps_write(fd, b, n);
    if (fd != SOCK) {
        if (g_fail_fwrite) { errno = ENOSPC; return -1; }
        pthread_mutex_lock(&g_wlock);
        if (g_wn < 4096) g_wsz[g_wn++] = (long long)n;
        pthread_mutex_unlock(&g_wlock);
        return write(fd, b, n);
    }
    size_t room = sizeof(g_out) - 1 - g_out_len;
    if (n > room) n = room;
    memcpy(g_out + g_out_len, b, n);
    g_out_len += n;
    g_out[g_out_len] = 0;
    return (ssize_t)n;
}
/* every absolute console path lives under the test folder */
static const char *rp(const char *p, char *buf, size_t sz) {
    if (p && p[0] == '/') { snprintf(buf, sz, "%s%s", PMS_ROOT, p); return buf; }
    return p;
}
static int pms_open(const char *p, int fl, ...) {
    char b[1400]; int mode = 0;
    if (fl & O_CREAT) { va_list ap; va_start(ap, fl); mode = va_arg(ap, int); va_end(ap); }
    return open(rp(p, b, sizeof(b)), fl, mode);
}
static int pms_stat(const char *p, struct stat *st) { char b[1400]; return stat(rp(p, b, sizeof(b)), st); }
static int pms_unlink(const char *p) { char b[1400]; return unlink(rp(p, b, sizeof(b))); }
static int pms_rename(const char *a, const char *z) {
    char b1[1400], b2[1400];
    return rename(rp(a, b1, sizeof(b1)), rp(z, b2, sizeof(b2)));
}
static int pms_mkdir(const char *p) { char b[1400]; return pms_os_mkdir(rp(p, b, sizeof(b))); }
static int pms_rmdir(const char *p) { char b[1400]; return rmdir(rp(p, b, sizeof(b))); }
/* A part that cannot be continued: while g_fail_lseek is set, a seek on a file fails. */
static int g_fail_lseek;
static off_t pms_lseek(int f, off_t o, int w) {
    if (g_fail_lseek && f != SOCK && !ps_is(f)) { errno = EIO; return (off_t)-1; }
    return lseek(f, o, w);
}
struct statvfs { unsigned long long f_bavail, f_frsize, f_blocks; };
static long long g_free = 1LL << 40;
static int pms_statvfs(const char *p, struct statvfs *v) {
    (void)p; v->f_frsize = 4096; v->f_bavail = (unsigned long long)(g_free / 4096); v->f_blocks = 1;
    return 0;
}
/* A wait the check KNOWS will run out (a writer made deaf on purpose) passes as fast as the
   threads can yield; every other wait is real, so the other thread gets the time it needs. */
static int g_fast_wait;
static volatile int g_sleeps;           /* every wait, counted: how "it did not wait" is seen */
/* The one-writer list's own polls (20 ms; this program's helpers poll every 2 ms), counted. A
   clock cannot say "before the list's wait ran out": on Windows a 2 ms sleep takes about 15, so a
   3 s helper wait outlasts the list's 500 polls. A count can. */
static volatile int g_fly_polls;
static int pms_usleep(unsigned us) {
    __sync_fetch_and_add(&g_sleeps, 1);
    if (us >= 10000) __sync_fetch_and_add(&g_fly_polls, 1);
    if (g_fast_wait) { sched_yield(); return 0; }
    return usleep(us);
}
/* the one function that would reach GoldHEN's loader: counted, never run */
static int g_gh_calls;
static int gh_send_payload(const char *path, char *why, size_t wsz) {
    (void)path; g_gh_calls++;
    snprintf(why, wsz, "this test does not run payloads");
    return -1;
}
/* pb_deploy_all's world: one bundled payload whose release the generated header knows */
#define TB_A "BUNDLED BYTES OF A"
typedef struct { const char *name; const char *filename; int port; int autostart; int udp;
                 const unsigned char *data; const unsigned char *end; } p4pb_entry_t;
static const unsigned char tb_a[] = TB_A;
static const p4pb_entry_t PS4_PAYLOAD_BUNDLE[] = {
  { "a", "a.elf", 0, 0, 0, tb_a, tb_a + sizeof(tb_a) - 1 },
};
#define PS4_PAYLOAD_BUNDLE_COUNT 1
static const struct { const char *file; const char *version; } PAYLOAD_VERSIONS[] = {
  { "a.elf", "v1.2.0" },
};
#define PAYLOAD_VERSIONS_COUNT 1
#define read(f, b, n)            pms_read(f, b, n)
#define write(f, b, n)           pms_write(f, b, n)
#define open(...)                pms_open(__VA_ARGS__)
#define stat(p, s)               pms_stat(p, s)
#define unlink(p)                pms_unlink(p)
#define rename(a, b)             pms_rename(a, b)
#define mkdir(p, m)              pms_mkdir(p)
#define statvfs(p, v)            pms_statvfs(p, v)
#define shutdown(a, b)           pms_shutdown(a, b)
#define setsockopt(a, b, c, d, e) pms_noop(a, b, c, d, e)
#define usleep(us)               pms_usleep(us)
#define lseek(f, o, w)           pms_lseek(f, o, w)
#define rmdir(p)                 pms_rmdir(p)
/* send_status names the asking origin on the real console (cors_line); this program does not test
   that - the gate program does - so a stub keeps it to the plain answer. */
#define CORS_LINE_MAX 264
static void cors_line(int fd, char *out, size_t osz) { (void)fd; (void)osz; out[0] = 0; }
"""

# Inserted right after the lifted one-writer list: the check of positioned writes ALONE switches the
# list off, which is the only way to show they keep a file whole without it.
FLY_SWITCH = r"""
static int g_no_fly;
static int pms_fly_enter(const char *p, int fd, int k) { return g_no_fly ? 1 : fs_fly_enter(p, fd, k); }
static void pms_fly_leave(int fd) { if (!g_no_fly) fs_fly_leave(fd); }
#define fs_fly_enter(p, fd, k) pms_fly_enter(p, fd, k)
#define fs_fly_leave(fd)       pms_fly_leave(fd)
"""

# fs_route's other operations, which this program does not run: each only says it was reached.
FS_STUBS = r"""
static void fs_send_list(int fd, const char *p) { (void)p; send_json(fd, "{\"stub\":\"list\"}"); }
static void fs_send_read_ranged(int fd, const char *p, const char *req) {
    (void)p; (void)req;
    send_json(fd, "{\"stub\":\"read\"}");
}
static void handle_post(int fd, const char *p, const char *b) {
    (void)p; (void)b; send_json(fd, "{\"stub\":\"post\"}");
}
"""

UP_MAIN = r"""

static int g_fail, g_n;
static void ck(int cond, const char *what) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n    reply: %.300s\n", what, g_out); g_fail++; }
    else       printf("  ok   %s\n", what);
}
static void ckr(int cond, const char *what, const char *reply) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n    reply: %.300s\n", what, reply); g_fail++; }
    else       printf("  ok   %s\n", what);
}
static char *g_body;
/* One request: `hdrs` (each line ending \r\n) after the request line, `pre` body bytes arriving
   with the header, the rest through the socket, and the socket going quiet after `cut` body bytes
   in all (-1: never). */
static void post_h(const char *rawpath, const char *hdrs, long long body_off, long long send, int pre,
                   long long cut) {
    static char req[8192];
    int hl = snprintf(req, sizeof(req), "POST %s HTTP/1.1\r\nHost: c\r\n%s\r\n", rawpath, hdrs);
    if (pre > send) pre = (int)send;
    memcpy(req + hl, g_body + body_off, (size_t)pre);
    g_in = g_body + body_off + pre;
    g_in_len = send - pre;
    g_in_pos = 0;
    g_in_cut = cut < 0 ? (1LL << 60) : (cut - pre);
    g_out_len = 0; g_out[0] = 0; g_wn = 0;
    fs_write_route(SOCK, rawpath, req, hl + pre);
}
static void post(const char *rawpath, long long clen, long long body_off, long long send, int pre,
                 long long cut, int with_len) {
    char h[80];
    if (with_len) snprintf(h, sizeof(h), "Content-Length: %lld\r\n", clen);
    else h[0] = 0;
    post_h(rawpath, h, body_off, send, pre, cut);
}
/* A GET through fs_route, the way handle_get hands one over: `hdrs` are the request's header lines
   (each ending \r\n), and NULL means the caller has no request text at all. */
static void check_h(const char *rawpath, const char *hdrs) {
    static char path[4096], req[8192];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *q = strchr(path, '?');
    if (q) *q = 0;
    snprintf(req, sizeof(req), "GET %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n%s\r\n",
             rawpath, hdrs ? hdrs : "");
    g_out_len = 0; g_out[0] = 0;
    fs_route(SOCK, path, rawpath, hdrs ? req : NULL);
}
/* the companion's check: no Sec-Fetch headers at all, which may end a stale try */
static void check(const char *rawpath) { check_h(rawpath, ""); }
static long long fsize(const char *p) {
    struct stat st;
    return stat(p, &st) == 0 ? (long long)st.st_size : -1;
}
static int same_as(const char *p, const char *base, long long n) {
    char b[1400];
    FILE *f = fopen(rp(p, b, sizeof(b)), "rb");
    if (!f) return 0;
    char *d = (char *)malloc((size_t)n + 1);
    size_t got = fread(d, 1, (size_t)n + 1, f);
    fclose(f);
    int ok = (long long)got == n && !memcmp(d, base, (size_t)n);
    free(d);
    return ok;
}
static int same_bytes(const char *p, long long off, long long n) { return same_as(p, g_body + off, n); }
/* The size a fresh handle sees. stat() on Windows can still report the size a file had before
   another handle, still open, wrote to it. */
static long long open_size(const char *p) {
    int f = open(p, O_RDONLY);
    if (f < 0) return -1;
    long long n = (long long)lseek(f, 0, SEEK_END);
    close(f);
    return n;
}
static void make_file(const char *p, const char *text) {
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    (void)!write(f, text, strlen(text));
    close(f);
}
static void make_from(const char *p, const char *base, long long n) {
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    while (n > 0) {
        long long k = n > (1 << 20) ? (1 << 20) : n;
        (void)!write(f, base, (size_t)k);
        base += k; n -= k;
    }
    close(f);
}
/* an ELF-looking file of exactly `size` bytes, without writing them all */
static void make_sized(const char *p, long long size) {
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    (void)!write(f, "\x7f" "ELF", 4);
    lseek(f, (off_t)(size - 1), SEEK_SET);
    (void)!write(f, "!", 1);
    close(f);
}
static int file_is(const char *p, const char *text) {
    char b[1400], d[256];
    FILE *f = fopen(rp(p, b, sizeof(b)), "rb");
    if (!f) return 0;
    size_t n = fread(d, 1, sizeof(d), f);
    fclose(f);
    return n == strlen(text) && !memcmp(d, text, n);
}
/* the reply's body, from the first '{' */
static const char *json_of(const char *resp) {
    const char *b = strchr(resp, '{');
    return b ? b : "";
}

/* ---- the race: pipe sockets and the connections on them ---- */
static void ps_open(int i, const char *data, long long avail, int eof) {
    psock_t *s = &g_ps[i];
    pthread_mutex_lock(&s->m);
    s->data = data; s->avail = avail; s->pos = 0; s->eof = eof;
    s->shut = s->wshut = s->deaf = s->waiting = 0;
    s->outn = 0; s->out[0] = 0;
    pthread_mutex_unlock(&s->m);
}
static void ps_feed(int i, long long avail, int eof) {
    psock_t *s = &g_ps[i];
    pthread_mutex_lock(&s->m);
    s->avail = avail; s->eof = eof;
    pthread_cond_broadcast(&s->c);
    pthread_mutex_unlock(&s->m);
}
static void ps_hear(int i) {
    psock_t *s = &g_ps[i];
    pthread_mutex_lock(&s->m);
    s->deaf = 0;
    pthread_cond_broadcast(&s->c);
    pthread_mutex_unlock(&s->m);
}
/* until the connection on socket i has read `want` bytes and is blocked waiting for more */
static int ps_wait_blocked(int i, long long want) {
    for (int t = 0; t < 3000; t++) {
        pthread_mutex_lock(&g_ps[i].m);
        int ok = g_ps[i].waiting && g_ps[i].pos == want;
        pthread_mutex_unlock(&g_ps[i].m);
        if (ok) return 1;
        usleep(2000);
    }
    return 0;
}
typedef struct { int fd; char raw[400]; char req[700]; int hl; pthread_t t; } job_t;
static void job_make(job_t *j, int sock, const char *path, long long off, long long cl) {
    j->fd = PS_BASE + sock;
    snprintf(j->raw, sizeof(j->raw), "/api/fs/write?path=%s&offset=%lld&resume=1", path, off);
    /* THE PAGE'S OWN WRITE: a private Host and the mark, so it may end a stale try (N4). */
    j->hl = snprintf(j->req, sizeof(j->req),
                     "POST %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nX-PMS-Request: 1\r\n"
                     "Content-Length: %lld\r\n\r\n", j->raw, cl);
}
static void *job_run(void *a) {
    job_t *j = (job_t *)a;
    fs_recv_write(j->fd, j->raw, j->req, j->hl, 0, request_may_kick(j->req));
    return NULL;
}
static void job_start(job_t *j, int sock, const char *path, long long off, long long cl) {
    job_make(j, sock, path, off, cl);
    pthread_create(&j->t, NULL, job_run, j);
}
static void job_now(job_t *j, int sock, const char *path, long long off, long long cl) {
    job_make(j, sock, path, off, cl);
    job_run(j);
}
static char *g_rb;
#define RN 3000000LL                 /* the whole file */
#define RK 300000LL                  /* what the .part held when the stalled piece started */
#define RHELD 100000LL               /* what that piece received and never wrote */
static void race_part(const char *path) {
    char part[400];
    snprintf(part, sizeof(part), "%s.part", path);
    unlink(path);
    make_from(part, g_rb, RK);
}
static void part_of(const char *path, char *out, size_t sz) { snprintf(out, sz, "%s.part", path); }
#if !defined(_WIN32)
static long long wall_ms(void) {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return (long long)tv.tv_sec * 1000 + tv.tv_usec / 1000;
}
/* until nothing is left unread on a real socket: its reader holds every byte sent */
static int sock_drained(int fd) {
    for (int t = 0; t < 3000; t++) {
        int n = -1;
        if (ioctl(fd, FIONREAD, &n) == 0 && n == 0) return 1;
        usleep(2000);
    }
    return 0;
}
static void sock_reply(int fd, char *out, size_t sz) {
    size_t o = 0;
    while (o + 1 < sz) {
        ssize_t r = read(fd, out + o, sz - 1 - o);
        if (r <= 0) break;
        o += (size_t)r;
    }
    out[o] = 0;
}
#endif

/* how many entries the one-writer list holds for `path` right now, and a wait for that number */
static int fly_count(const char *path) {
    int n = 0;
    pthread_mutex_lock(&g_fs_fly_lock);
    for (int i = 0; i < FS_FLY_MAX; i++)
        if (g_fs_fly[i].state && !strcmp(g_fs_fly[i].path, path)) n++;
    pthread_mutex_unlock(&g_fs_fly_lock);
    return n;
}
static int fly_wait(const char *path, int n) {
    for (int t = 0; t < 1500; t++) {
        if (fly_count(path) == n) return 1;
        usleep(2000);
    }
    return 0;
}
/* until the connection on socket i has answered with `needle` in its reply (3 s at most) */
static int ps_wait_out(int i, const char *needle) {
    for (int t = 0; t < 1500; t++) {
        pthread_mutex_lock(&g_ps[i].m);
        int ok = strstr(g_ps[i].out, needle) != NULL;
        pthread_mutex_unlock(&g_ps[i].m);
        if (ok) return 1;
        usleep(2000);
    }
    return 0;
}
static int ps_was_shut(int i) {
    pthread_mutex_lock(&g_ps[i].m);
    int v = g_ps[i].shut;
    pthread_mutex_unlock(&g_ps[i].m);
    return v;
}
/* a check on a thread of its own, for the cases where it must wait beside a write */
static char g_ck_raw[600];
static const char *g_ck_hdrs;
static void *check_run(void *a) { (void)a; check_h(g_ck_raw, g_ck_hdrs); return NULL; }
/* percent-encode everything outside A-Z a-z 0-9 . _ - (and /, so a src stays readable) */
static void pct(const char *in, char *out, size_t sz, int keep_slash) {
    static const char HX[] = "0123456789ABCDEF";
    size_t j = 0;
    for (; *in && j + 4 < sz; in++) {
        unsigned char c = (unsigned char)*in;
        if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '.' ||
            c == '_' || c == '-' || (keep_slash && c == '/'))
            out[j++] = (char)c;
        else { out[j++] = '%'; out[j++] = HX[c >> 4]; out[j++] = HX[c & 15]; }
    }
    out[j] = 0;
}

/* ---- pb_deploy_all's world ---- */
#define PA "/data/pkg-mutant-shop/payloads/a.elf"
#define PN "/data/pkg-mutant-shop/payloads/.a.ver"
static void deploy_with(const char *bytes, const char *note) {
    make_file(PA, bytes);
    if (note) make_file(PN, note); else unlink(PN);
    pb_deploy_all();
}

int main(void) {
    const long long BIG = 2621440 + 123;        /* 2.5 MB and a bit: several fills of any buffer */
    char raw[600], first[8192], pp[400];
    g_body = (char *)malloc((size_t)BIG);
    for (long long i = 0; i < BIG; i++) g_body[i] = (char)((i * 7 + i / 251) & 0xff);
    g_rb = (char *)malloc((size_t)RN);
    for (long long i = 0; i < RN; i++) g_rb[i] = (char)((i * 13 + i / 509) & 0xff);
    for (int i = 0; i < PS_N; i++) { pthread_mutex_init(&g_ps[i].m, NULL); pthread_cond_init(&g_ps[i].c, NULL); }
    pms_os_mkdir(PMS_ROOT);
    mkdir("/data", 0777); mkdir("/mnt", 0777); mkdir("/mnt/usb0", 0777);
#if !defined(_WIN32)
    signal(SIGPIPE, SIG_IGN);       /* a reply to a connection that was shut down is not a crash */
#endif

    printf("== qparam_fit: a value that does not fit is refused, never cut ==\n");
    {
        char b8[8];
        static char big[1400], ob[1100];
        ck(qparam_fit("/x?k=1234567&z=1", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "1234567"),
           "a value that fits exactly is all there (1)");
        ck(qparam_fit("/x?k=12345678", "k", b8, sizeof(b8)) == -1, "...one byte more does not fit (-1)");
        ck(qparam_fit("/x?k=%41%42%43%44%45%46%47", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "ABCDEFG"),
           "%XX counts as the one byte it decodes to");
        ck(qparam_fit("/x?k=%4", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "%4"),
           "a broken escape is the bytes url_decode keeps");
        ck(qparam_fit("/x?j=1", "k", b8, sizeof(b8)) == 0, "absent: 0");
        ck(qparam_fit("/x?k=", "k", b8, sizeof(b8)) == 1 && !b8[0], "empty: there, and empty");
        ck(qparam_fit("/x?kk=1&k=2", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "2"),
           "the same parameter qparam reads, not one whose name merely starts with it");
        ck(qparam_fit("/x?k=a%00b", "k", b8, sizeof(b8)) == -2, "a NUL (%00) inside it: -2, however short");
        ck(qparam_fit("/x?k=%00", "k", b8, sizeof(b8)) == -2, "...or as the whole of it");
        int k = snprintf(big, sizeof(big), "/x?k=");
        for (int i = 0; i < 400; i++) k += snprintf(big + k, sizeof(big) - (size_t)k, "%%41");
        ck(qparam_fit(big, "k", ob, sizeof(ob)) == -1,
           "a value longer than qparam copies (1200 encoded bytes) is refused, though it would decode to 400");
    }

    printf("== fs_q_number: a byte count in the query is read exactly as the PS5 reads one ==\n");
    {
        /* forty zeros then 7; 62 zeros then 7 (63 characters, the most it reads); 63 zeros then 7 */
        static char z40[120], z62[120], z63[120];
        snprintf(z40, sizeof(z40), "/x?size=%040d7", 0);
        snprintf(z62, sizeof(z62), "/x?size=%062d7", 0);
        snprintf(z63, sizeof(z63), "/x?size=%063d7", 0);
        struct { const char *raw; int rc; long long v; } Q[] = {
            { "/x?size=17", 1, 17 }, { "/x?a=1&size=00017&b=2", 1, 17 }, { "/x?size=0", 1, 0 },
            { "/x?size=0000", 1, 0 },
            { "/x?size=1125899906842624", 1, 1125899906842624LL },
            { "/x?size=1125899906842625", -2, 0 },
            { "/x?size=9999999999999999", -2, 0 },           /* 16 digits, past 1 PiB: too large */
            { "/x?size=99999999999999999", -1, 0 },          /* 17 significant digits: not a byte count */
            { "/x?size=99999999999999999999x", -1, 0 },      /* not all digits, however large */
            { "/x?size=1234567890123456x", -1, 0 },
            { "/x?size=00000000000000000000001", 1, 1 },     /* leading zeros are still a number */
            { z40, 1, 7 }, { z62, 1, 7 },
            { z63, -1, 0 },                                  /* longer than it reads: refused, not cut */
            { "/x?size=%00", -1, 0 },                        /* a NUL is not "no size": not a number */
            { "/x?size=7%00junk", -1, 0 },                   /* ...nor the 7 before it */
            { "/x?size=17x", -1, 0 }, { "/x?size=-5", -1, 0 }, { "/x?size=%2017", -1, 0 },
            { "/x?size=17%20", -1, 0 }, { "/x?size=1e3", -1, 0 },
            { "/x?size=", 0, 0 }, { "/x", 0, 0 }, { "/x?sizes=5", 0, 0 },
            { 0, 0, 0 } };
        for (int i = 0; Q[i].raw; i++) {
            long long v = -7;
            int rc = fs_q_number(Q[i].raw, "size", &v);
            char m[200];
            snprintf(m, sizeof(m), "%.80s -> %s", Q[i].raw, Q[i].rc == 1 ? "a number" : Q[i].rc == 0 ?
                     "absent" : Q[i].rc == -2 ? "past 1 PiB" : "not a byte count");
            ck(rc == Q[i].rc && v == (rc == 1 ? Q[i].v : 0), m);
        }
    }

    printf("== a whole upload ==\n");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/game.pkg", BIG, 0, BIG, 3000, -1, 1);
    ck(strstr(g_out, "200 OK") && strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":2621563"),
       "200 ok, with the final size");
    ck(same_bytes("/data/pkg-mutant-shop/uploads/game.pkg", 0, BIG),
       "every byte is in place, the ones that came with the header first");
    ck(fsize("/data/pkg-mutant-shop/uploads/game.pkg.part") < 0, "no .part left behind");
    {
        int small = 0;
        for (int i = 0; i + 1 < g_wn; i++) if (g_wsz[i] < 262144) small++;
        char m[160];
        snprintf(m, sizeof(m), "every write but the last is at least 256 KB (%d writes)", g_wn);
        ck(g_wn >= 2 && small == 0, m);
    }

    printf("== a file that is already there is replaced ==\n");
    make_file("/data/pkg-mutant-shop/uploads/small.txt", "the old contents, longer than the new");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/small.txt", 1000, 5, 1000, 1000, -1, 1);
    ck(strstr(g_out, "\"ok\":true") != NULL && same_bytes("/data/pkg-mutant-shop/uploads/small.txt", 5, 1000),
       "the new bytes, and only them");

    printf("== refusals, each before anything is created ==\n");
    post("/api/fs/write?path=/system_data/priv/mms/app.db", 10, 0, 10, 10, -1, 1);
    ck(strstr(g_out, "403") && strstr(g_out, "\"error\":\"path_not_allowed\"") && strstr(g_out, "\"detail\":"),
       "outside the allowed roots: 403 path_not_allowed with a sentence");
    ck(fsize("/system_data/priv/mms/app.db.part") < 0, "...and nothing was written");
    post("/api/fs/write?path=/mnt/usb0/homebrews/x.pkg", 10, 0, 10, 10, -1, 1);
    ck(strstr(g_out, "409") && strstr(g_out, "\"error\":\"drive_not_mounted\""),
       "an empty /mnt/usb0: 409 drive_not_mounted");
    ck(fsize("/mnt/usb0/homebrews") < 0, "...and no folder was made on the system partition");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/x.bin", 10, 0, 10, 10, -1, 0);
    ck(strstr(g_out, "411") != NULL, "no Content-Length: 411");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/x.bin&offset=abc", 10, 0, 10, 10, -1, 1);
    ck(strstr(g_out, "400") && strstr(g_out, "\"error\":\"bad_offset\""), "offset=abc: 400 bad_offset");
    g_free = 10LL << 20;
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/big.pkg", 1LL << 20, 0, 0, 0, -1, 1);
    ck(strstr(g_out, "507") && strstr(g_out, "\"error\":\"no_space\"") &&
       strstr(g_out, "\"need\":17825792") && strstr(g_out, "\"free\":10485760"),
       "1 MB into 10 MB free: 507 no_space, need = 1 MB + 16 MB, free = 10 MB");
    ck(fsize("/data/pkg-mutant-shop/uploads/big.pkg.part") < 0, "...before a byte was written");
    g_free = 1LL << 40;

    printf("== the Content-Length clamp: a size is a plain number up to 1 PiB, or 413 ==\n");
    {
        static const char *BAD[] = {
            "Content-Length: 9223372036854775807\r\n", "Content-Length: -5\r\n",
            "Content-Length: abc\r\n", "Content-Length: 1125899906842625\r\n",
            "Content-Length:\r\n", "Content-Length: 12x\r\n", 0 };
        for (int i = 0; BAD[i]; i++) {
            post_h("/api/fs/write?path=/data/pkg-mutant-shop/uploads/huge.pkg", BAD[i], 0, 10, 10, -1);
            char m[200];
            snprintf(m, sizeof(m), "\"%.*s\": 413 too_large with a sentence", (int)strlen(BAD[i]) - 2, BAD[i]);
            ck(strstr(g_out, "413 Payload Too Large") && strstr(g_out, "\"error\":\"too_large\"") &&
               strstr(g_out, "\"detail\":"), m);
            ck(fsize("/data/pkg-mutant-shop/uploads/huge.pkg.part") < 0, "...and nothing was created");
        }
        post_h("/api/fs/write?path=/data/pkg-mutant-shop/uploads/huge.pkg",
               "Content-Length: 1125899906842624\r\n", 0, 10, 10, -1);
        ck(strstr(g_out, "507") && strstr(g_out, "\"need\":1125900175278080"),
           "exactly 1 PiB is a size, and the room check answers it (507, need = 1 PiB + 256 MB)");
    }

    printf("== a header name counts only at the start of a line ==\n");
    post_h("/api/fs/write?path=/data/pkg-mutant-shop/uploads/h1.bin",
           "X-Content-Length: 5\r\nContent-Length: 1000\r\n", 0, 1000, 1000, -1);
    ck(strstr(g_out, "\"size\":1000") && same_bytes("/data/pkg-mutant-shop/uploads/h1.bin", 0, 1000),
       "X-Content-Length: 5 before the real header: all 1000 bytes are written");
    post_h("/api/fs/write?path=/data/pkg-mutant-shop/uploads/h2.bin&note=content-length:9",
           "Content-Length: 1000\r\n", 0, 1000, 1000, -1);
    ck(strstr(g_out, "\"size\":1000") && same_bytes("/data/pkg-mutant-shop/uploads/h2.bin", 0, 1000),
       "content-length:9 inside the request target: all 1000 bytes are written");

    printf("== the PS5's order: a bad length before the path, a missing one after it, the offset before "
           "the disk ==\n");
    {
        struct { int write; const char *raw; const char *hdr; const char *status; const char *err;
                 const char *what; } O[] = {
            { 1, "/api/fs/write?path=/system_data/priv/mms/app.db", "Content-Length: abc\r\n",
              "413 Payload Too Large", "too_large",
              "fs/write to a path it may not write, with a length that is not a number: 413, not 403" },
            { 1, "/api/fs/write?path=/system_data/priv/mms/app.db", "Content-Length: 1125899906842625\r\n",
              "413 Payload Too Large", "too_large", "...and with a length past 1 PiB: 413" },
            { 1, "/api/fs/write", "Content-Length: -5\r\n", "413 Payload Too Large", "too_large",
              "...and with no path at all: 413 still comes first" },
            { 1, "/api/fs/write?path=/system_data/priv/mms/app.db", "", "403 Forbidden", "path_not_allowed",
              "no Content-Length at all: the path is refused first (403)" },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/o.bin&offset=abc", "",
              "411 Length Required", "content-length required",
              "...and on an allowed path 411, before the offset is looked at" },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/o.bin&offset=1125899906842625",
              "Content-Length: 10\r\n", "400 Bad Request", "bad_offset",
              "an offset past 1 PiB: 400 bad_offset, not 409 offset_mismatch" },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/o.bin&offset=00000000000000000001",
              "Content-Length: 10\r\n", "409 Conflict", "offset_mismatch",
              "an offset of twenty digits reading 1 is offset 1 (no .part: 409), as on the PS5" },
            { 0, "/api/fs/check?path=/system_data/priv/mms/app.db&size=abc", 0, "400 Bad Request", "bad_size",
              "fs/check of a path it may not write, with a size that is not a number: 400 bad_size, not 403" },
            { 0, "/api/fs/check?path=/system_data/priv/mms/app.db&size=1125899906842625", 0,
              "413 Payload Too Large", "too_large", "...and with a size past 1 PiB: 413" },
            { 0, "/api/fs/check?path=/system_data/priv/mms/app.db", 0, "400 Bad Request", "bad_size",
              "...and with no size at all: 400 bad_size" },
            { 0, "/api/fs/check", 0, "400 Bad Request", "bad_size",
              "no path and no size: the size is asked about first" },
            { 0, "/api/fs/check?path=/system_data/priv/mms/app.db&size=10&offset=abc", 0, "403 Forbidden",
              "path_not_allowed", "a usable size: then the path (403), before the offset" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=100&offset=101", 0,
              "400 Bad Request", "bad_offset", "an offset past the size: 400 bad_offset, as on the PS5" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=100&offset=1125899906842625", 0,
              "400 Bad Request", "bad_offset", "an offset past 1 PiB: 400 bad_offset" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=100&offset=100", 0,
              "409 Conflict", "offset_mismatch",
              "an offset AT the size is inside the file: on to the disk checks (no .part: 409)" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=0&offset=5", 0,
              "400 Bad Request", "bad_offset", "an offset past a size of 0: 400 bad_offset" },
            { 0, "/api/fs/check?size=abc", 0, "400 Bad Request", "bad_size",
              "THE ROUTE: no path and a size that is not a number - bad_size, before the path is asked for" },
            { 0, "/api/fs/check?path=rel/x&size=2000000000000000", 0, "413 Payload Too Large", "too_large",
              "THE ROUTE: a relative path with a size past 1 PiB - 413, before the path" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=99999999999999999", 0,
              "400 Bad Request", "bad_size", "a size of 17 significant digits: 400 bad_size, as on the PS5" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=1234567890123456x", 0,
              "400 Bad Request", "bad_size", "...and 16 digits with junk after them: 400 bad_size, not 413" },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/o.bin&offset=99999999999999999",
              "Content-Length: 10\r\n", "400 Bad Request", "bad_offset",
              "an offset of 17 significant digits: 400 bad_offset" },
            { 0, 0, 0, 0, 0, 0 } };
        for (int i = 0; O[i].raw; i++) {
            if (O[i].write) post_h(O[i].raw, O[i].hdr, 0, 10, 10, -1);
            else check(O[i].raw);
            char e[80];
            snprintf(e, sizeof(e), "\"error\":\"%s\"", O[i].err);
            ck(!strncmp(g_out, "HTTP/1.1 ", 9) && !strncmp(g_out + 9, O[i].status, strlen(O[i].status)) &&
               strstr(g_out, e) != NULL, O[i].what);
        }
        ck(fsize("/data/pkg-mutant-shop/uploads/o.bin.part") < 0 && fsize("/system_data") < 0,
           "...and none of it created anything");
    }

    printf("== offset=<forty zeros>7 is offset 7: the part is continued, never started again ==\n");
    {
        char want[16];
        memcpy(want, g_rb, 7);
        memcpy(want + 7, g_body, 3);
        make_from("/data/pkg-mutant-shop/uploads/z.pkg.part", g_rb, 7);
        snprintf(raw, sizeof(raw), "/api/fs/write?path=/data/pkg-mutant-shop/uploads/z.pkg&offset=%040d7"
                 "&resume=1", 0);
        post(raw, 3, 0, 3, 3, -1, 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":10"),
           "the 3 bytes go on after the 7 already there: 200, size 10");
        ck(same_as("/data/pkg-mutant-shop/uploads/z.pkg", want, 10), "...and the part was not truncated first");
    }

    printf("== a value holding a NUL is refused - never read as the part before it ==\n");
    {
        make_from("/data/pkg-mutant-shop/uploads/n0.pkg.part", g_rb, 5000);
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/n0.pkg&offset=%00&resume=1", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_offset\""),
           "offset=%00: 400 bad_offset, not \"no offset\" (which starts a NEW part)");
        ck(fsize("/data/pkg-mutant-shop/uploads/n0.pkg.part") == 5000, "...and the part being resumed is untouched");
        unlink("/data/pkg-mutant-shop/uploads/n0.pkg.part");
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/n1.elf%00.bin", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_path\"") &&
           strstr(g_out, "That file name has a character the console cannot use. Rename it and send it again."),
           "path=...n1.elf%00.bin: 400 bad_path with the sentence");
        ck(fsize("/data/pkg-mutant-shop/uploads/n1.elf") < 0 && fsize("/data/pkg-mutant-shop/uploads/n1.elf.part") < 0,
           "...and nothing was written under the name before the NUL");
        check("/api/fs/stat?path=/data/pkg-mutant-shop/uploads/r.pkg%00x");
        ck(strstr(g_out, "\"error\":\"bad_path\"") != NULL, "fs/stat of such a path: bad_path, not the file before it");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/x%00y&size=10");
        ck(strstr(g_out, "\"error\":\"bad_path\"") != NULL, "fs/check of one: bad_path");
    }

    printf("== a path too long to read whole is refused, never cut to another file ==\n");
    {
        static char lp[1300], lr[1500];
        int k = snprintf(lp, sizeof(lp), "/data/pkg-mutant-shop/uploads/");
        while (k < 1100) lp[k++] = 'a';
        memcpy(lp + k, ".bin", 5);
        static const struct { const char *fmt, *what; } R[] = {
            { "/api/fs/stat?path=%s", "fs/stat" }, { "/api/fs/list?path=%s", "fs/list" },
            { "/api/fs/read?path=%s", "fs/read" }, { "/api/fs/check?path=%s&size=10", "fs/check" },
            { 0, 0 } };
        for (int i = 0; R[i].fmt; i++) {
            snprintf(lr, sizeof(lr), R[i].fmt, lp);
            check(lr);
            char m[200];
            snprintf(m, sizeof(m), "%s of an 1104-byte path: 400 path_too_long with the sentence", R[i].what);
            ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"path_too_long\"") &&
               strstr(g_out, "That file name is too long for the console. Shorten it and send it again."), m);
        }
        snprintf(lr, sizeof(lr), "/api/fs/write?path=%s", lp);
        post(lr, 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"path_too_long\""),
           "fs/write of it: 400 path_too_long, not the 403 its first 1023 bytes would get");
        lp[1023] = 0;                                    /* the most the buffer holds, whole */
        snprintf(lr, sizeof(lr), "/api/fs/stat?path=%s", lp);
        check(lr);
        ck(strstr(g_out, "200 OK") && !strstr(g_out, "path_too_long"), "a 1023-byte path still fits: 200");
        lp[1023] = 'a'; lp[1024] = 0;
        snprintf(lr, sizeof(lr), "/api/fs/stat?path=%s", lp);
        check(lr);
        ck(strstr(g_out, "path_too_long") != NULL, "...and one byte more does not");
    }

    printf("== an upload whose header never ends: 431 header_incomplete, the PS5's answer ==\n");
    {
        static const char HI[] = "POST /api/fs/write?path=/data/pkg-mutant-shop/uploads/hi.bin HTTP/1.1\r\n"
                                 "Host: c\r\nContent-Length: 5\r\nX-Pad: aaaaaaaa";
        g_out_len = 0; g_out[0] = 0;
        g_in = ""; g_in_len = 0; g_in_pos = 0; g_in_cut = 0;
        fs_write_route(SOCK, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/hi.bin", HI, (int)strlen(HI));
        ck(!strncmp(g_out, "HTTP/1.1 431 Request Header Fields Too Large", 44) &&
           strstr(g_out, "\"error\":\"header_incomplete\"") &&
           strstr(g_out, "The upload's request header did not arrive in full, so nothing was written."),
           "431 header_incomplete with the sentence");
        ck(fsize("/data/pkg-mutant-shop/uploads/hi.bin.part") < 0 && fsize("/data/pkg-mutant-shop/uploads/hi.bin") < 0,
           "...and nothing was written");
    }

    printf("== a drive that refuses a write: \"short write\", the PS5's code, with a sentence that says why ==\n");
    g_fail_fwrite = 1;
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/wf.bin&resume=1", 1000, 0, 1000, 1000, -1, 1);
    g_fail_fwrite = 0;
    ck(strstr(g_out, "500 Internal Server Error") && strstr(g_out, "\"error\":\"short write\"") &&
       strstr(g_out, "the drive may be full or read-only") && !strstr(g_out, "write_failed"),
       "500 short write, and the sentence names the drive");
    unlink("/data/pkg-mutant-shop/uploads/wf.bin.part");

    printf("== resume: a dropped connection keeps what arrived, and the rest goes on after it ==\n");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/r.pkg&resume=1", 1000000, 0, 1000000, 500,
         600000, 1);
    ck(strstr(g_out, "500") && strstr(g_out, "\"kept\":true") && strstr(g_out, "\"have\":600000"),
       "a short read: kept, and it says how much is there");
    ck(fsize("/data/pkg-mutant-shop/uploads/r.pkg.part") == 600000 &&
       same_bytes("/data/pkg-mutant-shop/uploads/r.pkg.part", 0, 600000),
       "...and the .part holds exactly the bytes that arrived");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/r.pkg&offset=500000&resume=1", 10, 0, 10, 10,
         -1, 1);
    ck(strstr(g_out, "409") && strstr(g_out, "\"error\":\"offset_mismatch\"") && strstr(g_out, "\"have\":600000"),
       "the wrong offset: 409 offset_mismatch, with what is really there");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/r.pkg&offset=600000&resume=1", 400000, 600000,
         400000, 200, -1, 1);
    ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":1000000"),
       "the right offset: the rest goes on after it and the file is whole");
    ck(same_bytes("/data/pkg-mutant-shop/uploads/r.pkg", 0, 1000000), "...byte for byte");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/none.pkg&offset=10", 10, 0, 10, 10, -1, 1);
    ck(strstr(g_out, "409") && strstr(g_out, "\"have\":-1"), "an offset with no .part at all: have -1");
    ck(fsize("/data/pkg-mutant-shop/uploads/none.pkg.part") < 0, "...and none is made");

    printf("== offset absent, empty or 0: a NEW .part, whatever is already there ==\n");
    {
        static const char *Q[] = { "", "&offset=", "&offset=0", "&offset=000", 0 };
        for (int i = 0; Q[i]; i++) {
            make_from("/data/pkg-mutant-shop/uploads/f.pkg.part", g_rb, 5000);   /* an older, longer one */
            snprintf(raw, sizeof(raw), "/api/fs/write?path=/data/pkg-mutant-shop/uploads/f.pkg%s&resume=1", Q[i]);
            post(raw, 1000, 7, 1000, 300, -1, 1);
            char m[200];
            snprintf(m, sizeof(m), "\"%s\": 200, and the file is exactly the 1000 bytes sent", Q[i]);
            ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":1000") &&
               same_bytes("/data/pkg-mutant-shop/uploads/f.pkg", 7, 1000), m);
        }
        unlink("/data/pkg-mutant-shop/uploads/f.pkg.part");
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/g.pkg&offset=0", 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":1000"),
           "offset=0 with no .part at all starts one, as on the PS5");
    }

    printf("== resume=1 is any value but \"\" and \"0\" ==\n");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/d.pkg", 1000000, 0, 1000000, 100, 300000, 1);
    ck(strstr(g_out, "500") && strstr(g_out, "\"kept\":false") &&
       fsize("/data/pkg-mutant-shop/uploads/d.pkg.part") < 0,
       "no resume: the .part is deleted, as it always was");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/d.pkg&resume=0", 1000000, 0, 1000000, 100, 300000, 1);
    ck(strstr(g_out, "\"kept\":false") && fsize("/data/pkg-mutant-shop/uploads/d.pkg.part") < 0,
       "resume=0: likewise");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/d.pkg&resume=", 1000000, 0, 1000000, 100, 300000, 1);
    ck(strstr(g_out, "\"kept\":false") && fsize("/data/pkg-mutant-shop/uploads/d.pkg.part") < 0,
       "resume= (empty): likewise");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/d.pkg&resume=yes", 1000000, 0, 1000000, 100, 300000, 1);
    ck(strstr(g_out, "\"kept\":true") && fsize("/data/pkg-mutant-shop/uploads/d.pkg.part") == 300000,
       "resume=yes: kept");
    unlink("/data/pkg-mutant-shop/uploads/d.pkg.part");

    printf("== a write that fails after taking the file still lets go of it ==\n");
    {
        /* open() fails: the folder the .part would go in is a regular file */
        const char *PO = "/api/fs/write?path=/data/pkg-mutant-shop/uploads/plain.txt/x.pkg";
        make_file("/data/pkg-mutant-shop/uploads/plain.txt", "a file, not a folder");
        post(PO, 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "500 Internal Server Error") && strstr(g_out, "\"error\":\"cannot create file\"") &&
           strstr(g_out, "\"detail\":"), "a .part that cannot be created: 500 cannot create file, with a sentence");
        /* A writer left in the list makes every later try of that file wait out FS_FLY_WAIT_MS and
           then be told busy; the wait is instant here, so a leak costs nothing but the verdict. */
        g_fast_wait = 1;
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/plain.txt/x.pkg&size=1000");
        ck(strstr(g_out, "200 OK") && !strstr(g_out, "busy"),
           "...and it let go of the file: a check of it is not told busy");
        post(PO, 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "cannot create file") && !strstr(g_out, "busy"), "...nor is the next try at it");
        g_fast_wait = 0;
        unlink("/data/pkg-mutant-shop/uploads/plain.txt");

        /* rename() fails: a folder with something in it stands where the file would go */
        const char *PR = "/api/fs/write?path=/data/pkg-mutant-shop/uploads/taken";
        mkdir("/data/pkg-mutant-shop/uploads/taken", 0777);
        make_file("/data/pkg-mutant-shop/uploads/taken/inside.txt", "keeps the folder from being empty");
        post(PR, 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "500 Internal Server Error") && strstr(g_out, "\"error\":\"rename failed\""),
           "a whole file that cannot be renamed into place: 500 rename failed");
        ck(fsize("/data/pkg-mutant-shop/uploads/taken.part") < 0 &&
           file_is("/data/pkg-mutant-shop/uploads/taken/inside.txt", "keeps the folder from being empty"),
           "...its .part is removed (no resume) and the folder is left as it was");
        g_fast_wait = 1;
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/taken&size=1000");
        ck(strstr(g_out, "200 OK") && !strstr(g_out, "busy"),
           "...and it let go of the file: a check of it is not told busy");
        post(PR, 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "rename failed") && !strstr(g_out, "busy"), "...nor is the next try at it");
        g_fast_wait = 0;
        unlink("/data/pkg-mutant-shop/uploads/taken/inside.txt");

        /* lseek() fails: the part is there but cannot be continued */
        const char *PL = "/api/fs/write?path=/data/pkg-mutant-shop/uploads/seek.pkg&offset=1000&resume=1";
        make_from("/data/pkg-mutant-shop/uploads/seek.pkg.part", g_rb, 1000);
        g_fail_lseek = 1;
        post(PL, 500, 0, 500, 100, -1, 1);
        g_fail_lseek = 0;
        ck(strstr(g_out, "500 Internal Server Error") && strstr(g_out, "\"error\":\"cannot continue the part\"") &&
           strstr(g_out, "\"have\":1000") &&
           strstr(g_out, "\"detail\":\"The console could not continue the part already there - send the "
                         "file again from the start.\""),
           "a part that cannot be continued: 500 cannot continue the part, with have and the PS5's sentence");
        ck(fsize("/data/pkg-mutant-shop/uploads/seek.pkg.part") == 1000 &&
           same_as("/data/pkg-mutant-shop/uploads/seek.pkg.part", g_rb, 1000), "...and the part is as it was");
        g_fast_wait = 1;
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/seek.pkg&size=1500&offset=1000");
        ck(strstr(g_out, "200 OK") && !strstr(g_out, "busy"),
           "...and it let go of the file: a check of it is not told busy");
        post(PL, 500, 0, 500, 500, -1, 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":1500") && !strstr(g_out, "busy"),
           "...nor is the next try, which continues the part");
        g_fast_wait = 0;
    }

    printf("== /api/fs/check answers exactly what fs/write would refuse ==\n");
    {
        struct { const char *w; const char *wh; const char *c; const char *what; } P[] = {
            { "/api/fs/write?path=/system_data/priv/mms/app.db", "Content-Length: 10\r\n",
              "/api/fs/check?path=/system_data/priv/mms/app.db&size=10", "403 path_not_allowed" },
            { "/api/fs/write", "Content-Length: 10\r\n", "/api/fs/check?size=10", "400 no path" },
            { "/api/fs/write?path=/mnt/usb0/homebrews/x.pkg", "Content-Length: 10\r\n",
              "/api/fs/check?path=/mnt/usb0/homebrews/x.pkg&size=10", "409 drive_not_mounted" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg&offset=abc", "Content-Length: 10\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=10&offset=abc", "400 bad_offset" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg&offset=500000", "Content-Length: 10\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=500010&offset=500000",
              "409 offset_mismatch, with the .part's real size" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg&offset=600000", "Content-Length: 1048576\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1648576&offset=600000",
              "507 no_space, asked about size - offset (with 10 MB free)" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg", "Content-Length: 1125899906842625\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1125899906842625", "413 too_large" },
            { "/api/fs/write?path=/system_data/priv/mms/app.db", "Content-Length: 1125899906842625\r\n",
              "/api/fs/check?path=/system_data/priv/mms/app.db&size=1125899906842625",
              "413 too_large before 403 path_not_allowed, on both" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg&offset=1125899906842625",
              "Content-Length: 10\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1125899906842624&offset=1125899906842625",
              "400 bad_offset past 1 PiB, on both" },
            { 0, 0, 0, 0 } };
        make_from("/data/pkg-mutant-shop/uploads/c.pkg.part", g_rb, 600000);
        for (int i = 0; P[i].w; i++) {
            if (strstr(P[i].what, "507")) g_free = 10LL << 20;
            post_h(P[i].w, P[i].wh, 0, 10, 10, -1);
            snprintf(first, sizeof(first), "%s", g_out);
            check(P[i].c);
            g_free = 1LL << 40;
            ckr(first[0] && !strcmp(first, g_out), P[i].what, g_out);
        }
        ck(fsize("/data/pkg-mutant-shop/uploads/c.pkg.part") == 600000, "...and none of it touched the .part");
        ck(fsize("/mnt/usb0/homebrews") < 0, "...or made a folder on an unplugged drive");

        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/new/deeper/f.bin&size=1000");
        ck(strstr(g_out, "200 OK") && !strcmp(json_of(g_out),
           "{\"ok\":true,\"path\":\"/data/pkg-mutant-shop/uploads/new/deeper/f.bin\",\"free\":1099511627776,"
           "\"need\":16778216,\"have\":-1}"),
           "a send that would be taken: 200 with free, need (size + 16 MB) and have -1");
        ck(fsize("/data/pkg-mutant-shop/uploads/new") < 0 &&
           fsize("/data/pkg-mutant-shop/uploads/new/deeper/f.bin.part") < 0,
           "...and asking made nothing - no .part, no folder");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1000000&offset=600000");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":600000") && strstr(g_out, "\"need\":17177216"),
           "a resume that would be taken: have is the .part, need is for the 400000 still to come");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1000000");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":600000") && strstr(g_out, "\"need\":17777216"),
           "no offset: a new file of the whole size, and have still says what is there");
        static const char *BS[] = {
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg",
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=",
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=abc",
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=-5",
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=%2017", 0 };
        for (int i = 0; BS[i]; i++) {
            check(BS[i]);
            char m[300];
            snprintf(m, sizeof(m), "%s: 400 bad_size with a sentence", BS[i] + 14);
            ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_size\"") &&
               strstr(g_out, "\"detail\":"), m);
        }
        unlink("/data/pkg-mutant-shop/uploads/c.pkg.part");
    }

    printf("== the resume race: a newer try ENDS the stalled one first, then measures ==\n");
    {
        const char *P1 = "/data/pkg-mutant-shop/uploads/race1.pkg";
        job_t A, B, C;
        race_part(P1);
        part_of(P1, pp, sizeof(pp));
        ps_open(0, g_rb + RK, RHELD, 0);           /* 100 KB arrive, then the phone's Wi-Fi drops */
        job_start(&A, 0, P1, RK, RN - RK);
        ck(ps_wait_blocked(0, RHELD), "the stalled piece has 100 KB in hand and waits for more");
        ck(fsize(pp) == RK, "...none of it written, so the page is told the .part is 300000");
        ps_open(1, g_rb + RK, RN - RK, 1);         /* the page's retry from what it was told */
        job_now(&B, 1, P1, RK, RN - RK);
        ps_feed(0, RHELD, 1);                      /* its client finally closes (a no-op if it ended) */
        pthread_join(A.t, NULL);
        ckr(strstr(g_ps[1].out, "409") && strstr(g_ps[1].out, "\"error\":\"offset_mismatch\"") &&
            strstr(g_ps[1].out, "\"have\":400000"),
            "the retry ended the stalled piece and was told the TRUE size: 409 offset_mismatch, have 400000",
            g_ps[1].out);
        ck(fsize(pp) == RK + RHELD && same_as(pp, g_rb, RK + RHELD),
           "...because the stalled piece wrote its 100 KB, where they belong, before the retry looked");
        ps_open(2, g_rb + RK + RHELD, RN - RK - RHELD, 1);
        job_now(&C, 2, P1, RK + RHELD, RN - RK - RHELD);
        ckr(strstr(g_ps[2].out, "\"ok\":true") && strstr(g_ps[2].out, "\"size\":3000000"),
            "the page's next try, from 400000, finishes the file", g_ps[2].out);
        ck(fsize(P1) == RN && same_as(P1, g_rb, RN), "...and it is whole and byte for byte right");
    }

    printf("== ...and /api/fs/check does the same before anything is sent ==\n");
    {
        const char *P2 = "/data/pkg-mutant-shop/uploads/race2.pkg";
        job_t A, C;
        race_part(P2);
        part_of(P2, pp, sizeof(pp));
        ps_open(3, g_rb + RK, RHELD, 0);
        job_start(&A, 3, P2, RK, RN - RK);
        ck(ps_wait_blocked(3, RHELD), "a stalled piece holding 100 KB");
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P2, RN, RK);
        check_h(raw, "X-PMS-Request: 1\r\n");           /* the page's check: marked, so it may kick */
        snprintf(first, sizeof(first), "%s", g_out);
        ps_feed(3, RHELD, 1);
        pthread_join(A.t, NULL);
        ckr(strstr(first, "409") && strstr(first, "\"error\":\"offset_mismatch\"") && strstr(first, "\"have\":400000"),
           "the check ended it and reports the true size: 409 offset_mismatch, have 400000", first);
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P2, RN, RK + RHELD);
        check(raw);
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":400000"), "asked again from 400000: 200");
        ps_open(4, g_rb + RK + RHELD, RN - RK - RHELD, 1);
        job_now(&C, 4, P2, RK + RHELD, RN - RK - RHELD);
        ck(fsize(P2) == RN && same_as(P2, g_rb, RN), "...and the send from there makes the whole file");
    }

    printf("== a stalled writer that will NOT go: busy, and nothing is touched ==\n");
    {
        const char *P3 = "/data/pkg-mutant-shop/uploads/race3.pkg";
        job_t A, B;
        race_part(P3);
        part_of(P3, pp, sizeof(pp));
        ps_open(5, g_rb + RK, RHELD, 0);
        g_ps[5].deaf = 1;
        job_start(&A, 5, P3, RK, RN - RK);
        ck(ps_wait_blocked(5, RHELD), "a stalled piece that does not wake when its socket is shut down");
        g_fast_wait = 1;
        ps_open(6, g_rb + RK, RN - RK, 1);
        job_now(&B, 6, P3, RK, RN - RK);
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P3, RN, RK);
        check(raw);
        g_fast_wait = 0;
        ckr(strstr(g_ps[6].out, "409 Conflict") && strstr(g_ps[6].out, "\"error\":\"busy\"") &&
            strstr(g_ps[6].out, "\"have\":300000") &&
            strstr(g_ps[6].out, "That file is still arriving from an earlier try. Wait a moment and send it again."),
            "after the wait: 409 busy, with the .part's size and the sentence", g_ps[6].out);
        ckr(!strcmp(g_ps[6].out, g_out), "/api/fs/check gives the very same answer", g_out);
        ck(fsize(pp) == RK && same_as(pp, g_rb, RK), "...and neither touched the .part");
        ps_hear(5);
        ps_feed(5, RHELD, 1);
        pthread_join(A.t, NULL);
        ck(fsize(pp) == RK + RHELD && same_as(pp, g_rb, RK + RHELD),
           "once the stalled piece does end, what it held is written where it belongs");
    }

    printf("== a check loaded as an image, or with no request text, never cuts an upload off ==\n");
    {
        const char *P8 = "/data/pkg-mutant-shop/uploads/race8.pkg";
        job_t A;
        race_part(P8);
        part_of(P8, pp, sizeof(pp));
        ps_open(11, g_rb + RK, RHELD, 0);
        job_start(&A, 11, P8, RK, RN - RK);
        ck(ps_wait_blocked(11, RHELD), "an upload running, 100 KB in hand");
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P8, RN, RK);
        static const struct { const char *hdrs, *what; } NO[] = {
            { "Sec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: image\r\n", "an <img> on another page" },
            { "Sec-Fetch-Dest: image\r\n", "Sec-Fetch-Dest: image alone" },
            { "Sec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: script\r\n", "a <script src>" },
            { "Sec-Fetch-Mode: navigate\r\nSec-Fetch-Dest: document\r\n", "a link or a redirect" },
            { "Sec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: empty\r\n", "a no-cors fetch() from another page" },
            { 0, 0 } };
        for (int i = 0; NO[i].hdrs; i++) {
            int before = g_sleeps;
            check_h(raw, NO[i].hdrs);
            char m[200];
            snprintf(m, sizeof(m), "%s: 409 busy at once, with the .part's size, and the upload not shut down",
                     NO[i].what);
            ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"error\":\"busy\"") &&
               strstr(g_out, "\"have\":300000") && g_sleeps == before && !ps_was_shut(11), m);
        }
        int before = g_sleeps;
        check_h(raw, NULL);
        ck(strstr(g_out, "\"error\":\"busy\"") && g_sleeps == before && !ps_was_shut(11),
           "no request text at all (a hand-over with none): busy at once, nothing shut down");
        ck(fsize(pp) == RK, "...and none of them touched the .part");
        check_h(raw, "X-PMS-Request: 1\r\nSec-Fetch-Site: same-origin\r\nSec-Fetch-Mode: cors\r\n");
        ck(strstr(g_out, "409") && strstr(g_out, "\"error\":\"offset_mismatch\"") && strstr(g_out, "\"have\":400000"),
           "the page's own marked check may: the stale try is ended and the TRUE size comes back (have 400000)");
        ps_feed(11, RHELD, 1);
        pthread_join(A.t, NULL);
        ck(fsize(pp) == RK + RHELD && same_as(pp, g_rb, RK + RHELD), "...its bytes written where they belong");
        unlink(pp);
    }

    printf("== two tries waiting for one file: the NEWEST goes ahead, the older is told busy at once ==\n");
    {
        const char *P9 = "/data/pkg-mutant-shop/uploads/race9.pkg";
        job_t A, B, C;
        race_part(P9);
        part_of(P9, pp, sizeof(pp));
        ps_open(12, g_rb + RK, 0, 0);
        g_ps[12].deaf = 1;                         /* a stale try that does not wake when ended */
        job_start(&A, 12, P9, RK, 1000);
        ck(ps_wait_blocked(12, 0), "a stale try holds the file");
        int polls0 = g_fly_polls;
        ps_open(13, g_rb + RK, 0, 0);
        job_start(&B, 13, P9, RK, 1000);
        ck(fly_wait(P9, 2), "an older retry waits for it");
        ps_open(14, g_rb + RK, 0, 0);
        job_start(&C, 14, P9, RK, 1000);
        int b_busy = ps_wait_out(13, "409");
        int polls = g_fly_polls - polls0;
        /* B alone needs FS_FLY_WAIT_MS / FS_FLY_STEP_MS polls to be told busy by the timeout */
        char m9[200];
        snprintf(m9, sizeof(m9), "the OLDER retry answers busy as soon as a newer one arrives - not when "
                 "its wait runs out (%d of the list's polls, it would take %d)", polls,
                 FS_FLY_WAIT_MS / FS_FLY_STEP_MS);
        ckr(b_busy && strstr(g_ps[13].out, "\"error\":\"busy\"") && polls < FS_FLY_WAIT_MS / FS_FLY_STEP_MS / 2,
            m9, g_ps[13].out);
        ckr(strstr(g_ps[13].out, "\"superseded\":true") && strstr(g_ps[13].out, "A newer send of this same file"),
            "...and is told a NEWER send took over, not that an earlier one is still arriving", g_ps[13].out);
        ck(fly_wait(P9, 2), "...claiming nothing: the stale try and the newest are all the list holds");
        ps_hear(12);
        ps_feed(12, 0, 1);                         /* the stale try finally goes */
        pthread_join(A.t, NULL);
        ps_feed(14, 1000, 1);                      /* the newest try's bytes */
        pthread_join(C.t, NULL);
        ps_feed(13, 0, 1);                         /* and the older client hangs up */
        pthread_join(B.t, NULL);
        ckr(strstr(g_ps[14].out, "\"ok\":true") && strstr(g_ps[14].out, "\"size\":301000"),
            "the NEWEST try takes the file and finishes it", g_ps[14].out);
        ck(fsize(P9) == RK + 1000 && same_as(P9, g_rb, RK + 1000), "...byte for byte");
        ck(fly_count(P9) == 0, "...and the list is empty again");
        unlink(P9);
    }

    printf("== a check that comes after a waiting write never displaces it ==\n");
    {
        const char *P10 = "/data/pkg-mutant-shop/uploads/race10.pkg";
        job_t A, W;
        pthread_t ct;
        race_part(P10);
        ps_open(12, g_rb + RK, 0, 0);
        g_ps[12].deaf = 1;                         /* a stale try that does not wake when ended */
        job_start(&A, 12, P10, RK, 1000);
        ck(ps_wait_blocked(12, 0), "a stale try holds the file");
        ps_open(13, g_rb + RK, 0, 0);
        job_start(&W, 13, P10, RK, 1000);
        ck(fly_wait(P10, 2), "a write waits for it");
        snprintf(g_ck_raw, sizeof(g_ck_raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P10, RK + 1000, RK);
        g_ck_hdrs = "X-PMS-Request: 1\r\n";              /* a marked check: listed, so it can wait */
        pthread_create(&ct, NULL, check_run, NULL);
        ck(fly_wait(P10, 3), "a check comes after it and waits too");
        int p0 = g_fly_polls;
        for (int t = 0; t < 3000 && g_fly_polls - p0 < 20; t++) usleep(2000);
        pthread_mutex_lock(&g_ps[13].m);
        size_t wout = g_ps[13].outn;
        pthread_mutex_unlock(&g_ps[13].m);
        ck(g_fly_polls - p0 >= 20 && wout == 0 && fly_count(P10) == 3,
           "the write is NOT told busy by the newer check: twenty polls on, it has no answer and is still waiting");
        ps_hear(12);
        ps_feed(12, 0, 1);                         /* the stale try goes */
        pthread_join(A.t, NULL);
        ps_feed(13, 1000, 1);
        pthread_join(W.t, NULL);
        pthread_join(ct, NULL);
        ckr(strstr(g_ps[13].out, "\"ok\":true") && strstr(g_ps[13].out, "\"size\":301000"),
            "the write takes the file and finishes it", g_ps[13].out);
        ck(!ps_was_shut(13), "...and the check never cut it off");
        ck(fly_count(P10) == 0, "...and the list is empty again");
        unlink(P10);
    }

    printf("== a check cuts off only the try it came about, never a write that took the file after ==\n");
    {
        /* By hand, so the order is exact: a stale holder and a write waiting behind it, listed on
           sockets nobody reads; then a check, which ends the stale try and waits - and then the
           waiting write (OLDER than the check) takes the file while the check still waits. */
        const char *P11 = "/data/pkg-mutant-shop/uploads/race11.pkg";
        pthread_t ct;
        int hs = -1, ws = -1;
        race_part(P11);
        ps_open(15, g_rb, 0, 0);
        ps_open(14, g_rb, 0, 0);
        pthread_mutex_lock(&g_fs_fly_lock);
        for (int i = 0; i < FS_FLY_MAX && (hs < 0 || ws < 0); i++) {
            if (g_fs_fly[i].state) continue;
            if (hs < 0) hs = i; else ws = i;
        }
        g_fs_fly[hs].state = FS_FLY_HOLDS;
        g_fs_fly[hs].fd = PS_BASE + 15;
        g_fs_fly[hs].gen = ++g_fs_fly_gen;
        snprintf(g_fs_fly[hs].path, sizeof(g_fs_fly[hs].path), "%s", P11);
        g_fs_fly[ws].state = FS_FLY_WAITS;
        g_fs_fly[ws].fd = PS_BASE + 14;
        g_fs_fly[ws].gen = ++g_fs_fly_gen;
        snprintf(g_fs_fly[ws].path, sizeof(g_fs_fly[ws].path), "%s", P11);
        pthread_mutex_unlock(&g_fs_fly_lock);
        snprintf(g_ck_raw, sizeof(g_ck_raw), "/api/fs/check?path=%s&size=%lld", P11, RN);
        g_ck_hdrs = "X-PMS-Request: 1\r\n";              /* a marked check: it may end the stale try */
        pthread_create(&ct, NULL, check_run, NULL);
        ck(fly_wait(P11, 3) && ps_was_shut(15) && !ps_was_shut(14),
           "the check ends the stale try that was there when it came, and waits");
        pthread_mutex_lock(&g_fs_fly_lock);
        g_fs_fly[hs].state = 0;                    /* the stale try leaves... */
        g_fs_fly[hs].fd = -1;
        g_fs_fly[hs].path[0] = 0;
        g_fs_fly[ws].state = FS_FLY_HOLDS;         /* ...and the older waiter takes the file */
        pthread_mutex_unlock(&g_fs_fly_lock);
        pthread_join(ct, NULL);
        ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"error\":\"busy\"") && !strstr(g_out, "superseded"),
           "...a write that took the file while it waited is busy to it");
        ck(!ps_was_shut(14), "...and is never shut down");
        fs_fly_leave(PS_BASE + 14);
        ck(fly_count(P11) == 0, "...and the list is empty again");
        unlink("/data/pkg-mutant-shop/uploads/race11.pkg.part");
    }

    printf("== a check without the page's mark is busy at once and cuts nothing off (N4) ==\n");
    {
        const char *P12 = "/data/pkg-mutant-shop/uploads/race12.pkg";
        job_t A;
        race_part(P12);
        part_of(P12, pp, sizeof(pp));
        ps_open(11, g_rb + RK, RHELD, 0);
        job_start(&A, 11, P12, RK, RN - RK);
        ck(ps_wait_blocked(11, RHELD), "an upload running, 100 KB in hand");
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P12, RN, RK);
        int before = g_sleeps;
        check_h(raw, "");                                 /* a check with no mark, nothing else wrong */
        ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"error\":\"busy\"") &&
           strstr(g_out, "\"have\":300000") && g_sleeps == before && !ps_was_shut(11),
           "no X-PMS-Request: 409 busy at once, with the .part's size, and the upload not shut down");
        check_h(raw, "X-PMS-Request: 1\r\n");            /* the same check, now marked: it may kick */
        ck(strstr(g_out, "409") && strstr(g_out, "\"error\":\"offset_mismatch\"") &&
           strstr(g_out, "\"have\":400000"),
           "...and with the mark it ends the stale try and learns the true size (have 400000)");
        ps_feed(11, RHELD, 1);
        pthread_join(A.t, NULL);
        unlink(pp);
    }

    printf("== a marked check waiting behind a stale try gives way to a newer write (N4 superseded) ==\n");
    {
        /* The r3 verifier's gap: a check that is ORDERED (it carries the mark) must be superseded by
           a newer write, exactly as a write is - or `newer && claim` in place of `newer && ordered`
           would leave it waiting while a newer write took the file under it. Built like the two-write
           race, with the OLDER waiter a check. */
        const char *P13 = "/data/pkg-mutant-shop/uploads/race13.pkg";
        job_t A, C;
        pthread_t ct;
        race_part(P13);
        ps_open(12, g_rb + RK, 0, 0);
        g_ps[12].deaf = 1;                                /* a stale try that will not wake */
        job_start(&A, 12, P13, RK, 1000);
        ck(ps_wait_blocked(12, 0), "a stale try holds the file");
        snprintf(g_ck_raw, sizeof(g_ck_raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P13, RK + 1000, RK);
        g_ck_hdrs = "X-PMS-Request: 1\r\n";              /* a marked check: ordered, so superseding applies */
        int p0 = g_fly_polls;
        pthread_create(&ct, NULL, check_run, NULL);
        ck(fly_wait(P13, 2) && ps_was_shut(12),
           "the marked check waits and has ended the stale try that was there");
        ps_open(14, g_rb + RK, 0, 0);
        job_start(&C, 14, P13, RK, 1000);                 /* a NEWER write arrives */
        pthread_join(ct, NULL);                           /* the check sees it and gives way at once */
        int polls = g_fly_polls - p0;
        char m13[200];
        snprintf(m13, sizeof(m13), "the marked check answers 409 superseded as soon as the newer write "
                 "arrives, not when its wait runs out (%d polls, it would take %d)",
                 polls, FS_FLY_WAIT_MS / FS_FLY_STEP_MS);
        ckr(strstr(g_out, "409 Conflict") && strstr(g_out, "\"superseded\":true") &&
            strstr(g_out, "A newer send of this same file") && polls < FS_FLY_WAIT_MS / FS_FLY_STEP_MS / 2,
            m13, g_out);
        ck(!ps_was_shut(14), "...and it never shut the newer write down");
        ps_hear(12);
        ps_feed(12, 0, 1);                                /* the stale try finally goes */
        pthread_join(A.t, NULL);
        ps_feed(14, 1000, 1);                             /* the newer write's bytes */
        pthread_join(C.t, NULL);
        ckr(strstr(g_ps[14].out, "\"ok\":true") && strstr(g_ps[14].out, "\"size\":301000"),
            "the newer write takes the file and finishes it", g_ps[14].out);
        ck(fly_count(P13) == 0, "...and the list is empty again");
        unlink(P13);
    }

    printf("== the POST /api/fs/check hand-off goes to the check, not to handle_post (N4 runtime) ==\n");
    {
        /* The r3 verifier's gap: changing the hand-off condition to `if (0)` passed the whole suite,
           because nothing RAN it. post_dispatch is the real helper and is lifted here. `path` is the
           whole target, as conn_serve hands it over - query and all. */
        g_out_len = 0; g_out[0] = 0;
        post_dispatch(SOCK, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/hoff.bin&size=1000",
                      "POST /api/fs/check?path=/data/pkg-mutant-shop/uploads/hoff.bin&size=1000 HTTP/1.1\r\n"
                      "Host: 10.0.0.86:8710\r\nX-PMS-Request: 1\r\n\r\n", "");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":-1") && !strstr(g_out, "\"stub\":\"post\""),
           "a POST /api/fs/check is answered by the check (200, have -1), never by handle_post");
        g_out_len = 0; g_out[0] = 0;
        post_dispatch(SOCK, "/api/other", "POST /api/other HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n", "{}");
        ck(strstr(g_out, "\"stub\":\"post\"") != NULL,
           "...while any other POST goes to handle_post, so the two are really told apart");
        g_out_len = 0; g_out[0] = 0;
        post_dispatch(SOCK, "/api/fs/checkX",
                      "POST /api/fs/checkX HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n", "{}");
        ck(strstr(g_out, "\"stub\":\"post\"") != NULL,
           "...and /api/fs/checkX is not the check route either");
    }

    printf("== the payload-name cap is 255, the PS5's (was 200) - p4_payload_name_ok ==\n");
    {
        /* The r3 verifier's gap: a name of 201..255 bytes is a legal file name the PS5 places, and
           was refused here as bad_name. Checked on the real predicate rather than by placing a file,
           so a long temp path on Windows (MAX_PATH) cannot stand in for a short console path. */
        char nm[300];
        memset(nm, 'n', 229); memcpy(nm + 229, ".elf", 5);          /* 233 */
        ck(p4_payload_name_ok(nm) == 1, "a 233-byte .elf name is accepted");
        memset(nm, 'n', 251); memcpy(nm + 251, ".elf", 5);          /* 255, the cap */
        ck(p4_payload_name_ok(nm) == 1, "...255, the cap itself, is accepted");
        memset(nm, 'n', 252); memcpy(nm + 252, ".elf", 5);          /* 256 */
        ck(p4_payload_name_ok(nm) == 0, "...256, one past the cap, is refused");
        memset(nm, 'n', 196); memcpy(nm + 196, ".elf", 5);          /* 200, the OLD cap */
        ck(p4_payload_name_ok(nm) == 1, "a 200-byte name - once the cap - is accepted now");
    }

    printf("== fs_route: exact operation names, and an unknown one is 404 unknown fs op (the PS5's) ==\n");
    {
        static const char *U[] = {
            "/api/fs/statx?path=/data/x", "/api/fs/readme?path=/data/x", "/api/fs/listing?path=/data",
            "/api/fs/foo?path=/data/x", "/api/fs/write?path=/data/x", "/api/fs/checkx?path=/data/x&size=1",
            "/api/fs/?path=/data/x", "/api/fs/mkdirs?path=/data/pkg-mutant-shop/zz",
            "/api/fs/deletex?path=/data/pkg-mutant-shop/zz", 0 };
        for (int i = 0; U[i]; i++) {
            check(U[i]);
            char m[200];
            snprintf(m, sizeof(m), "%s: 404 unknown fs op", U[i]);
            ck(!strncmp(g_out, "HTTP/1.1 404 Not Found", 22) &&
               !strcmp(json_of(g_out), "{\"ok\":false,\"error\":\"unknown fs op\"}"), m);
        }
        ck(fsize("/data/pkg-mutant-shop/zz") < 0, "...and /api/fs/mkdirs made nothing");
        check("/api/fs/stat?path=/data");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"exists\":true"), "the real names still answer: stat");
        check("/api/fs/list?path=/data");
        ck(strstr(g_out, "\"stub\":\"list\"") != NULL, "...list");
        check("/api/fs/read?path=/data/x");
        ck(strstr(g_out, "\"stub\":\"read\"") != NULL, "...read");
    }

    printf("== fs/mkdir: the PS5's boundary - /data/, /user/data/, a USB drive - and never .. ==\n");
    {
        static const struct { const char *p, *made; } NO[] = {
            { "/system_x/made", "/system_x" }, { "/newtop", "/newtop" }, { "/data/../escaped", "/escaped" },
            { "/mnt/ext0/homebrew", "/mnt/ext0" }, { "/user/app/CUSA00001", "/user/app" },
            { "/mnt/usbx/a", "/mnt/usbx" }, { "/mnt/usb1234/a", "/mnt/usb1234" }, { "/datax/a", "/datax" },
            { "/mnt/a", "/mnt/a" }, { 0, 0 } };
        for (int i = 0; NO[i].p; i++) {
            snprintf(raw, sizeof(raw), "/api/fs/mkdir?path=%s", NO[i].p);
            check(raw);
            char m[200];
            snprintf(m, sizeof(m), "mkdir %s: 403 with the PS5's sentence, and nothing made", NO[i].p);
            ck(!strncmp(g_out, "HTTP/1.1 403 Forbidden", 22) &&
               !strcmp(json_of(g_out),
                       "{\"ok\":false,\"error\":\"that path is outside the folders the shop may change\"}") &&
               fsize(NO[i].made) < 0, m);
        }
        static const char *YES[] = { "/data/pkg-mutant-shop/mk/deeper", "/user/data/pms-mk", "/mnt/usb0/pms-mk",
                                     "/mnt/usb0", 0 };
        for (int i = 0; YES[i]; i++) {
            snprintf(raw, sizeof(raw), "/api/fs/mkdir?path=%s", YES[i]);
            check(raw);
            struct stat st;
            char m[200];
            snprintf(m, sizeof(m), "mkdir %s: made, 200 ok", YES[i]);
            ck(strstr(g_out, "200 OK") && !strcmp(json_of(g_out), "{\"ok\":true}") &&
               stat(YES[i], &st) == 0 && S_ISDIR(st.st_mode), m);
        }
        make_file("/data/pkg-mutant-shop/mkfile", "a file where the folder would go");
        check("/api/fs/mkdir?path=/data/pkg-mutant-shop/mkfile");
        ck(!strcmp(json_of(g_out), "{\"ok\":false,\"error\":\"mkdir failed\"}"),
           "a folder that cannot be made: mkdir failed, the PS5's code");
        unlink("/data/pkg-mutant-shop/mkfile");
    }

    printf("== fs/delete: only inside the shop's own folder, refused in the PS5's words ==\n");
    {
        mkdir("/data/p", 0777);
        make_file("/data/p/del.txt", "the owner's");
        check("/api/fs/delete?path=/data/p/del.txt");
        ck(!strncmp(g_out, "HTTP/1.1 403 Forbidden", 22) &&
           !strcmp(json_of(g_out), "{\"ok\":false,\"error\":\"that path is outside the folders the shop may change\"}") &&
           file_is("/data/p/del.txt", "the owner's"),
           "outside the shop's folder: 403 with the PS5's sentence (mkdir's too), and the file stays");
        check("/api/fs/delete?path=/data/pkg-mutant-shop");
        ck(strstr(g_out, "403 Forbidden") != NULL, "...the shop's folder itself: 403");
        check("/api/fs/delete?path=/data/pkg-mutant-shop/../p/del.txt");
        ck(strstr(g_out, "403 Forbidden") && file_is("/data/p/del.txt", "the owner's"), "...a .. out of it: 403");
        make_file("/data/pkg-mutant-shop/del.txt", "a probe");
        check("/api/fs/delete?path=/data/pkg-mutant-shop/del.txt");
        ck(strstr(g_out, "200 OK") && !strcmp(json_of(g_out), "{\"ok\":true}") &&
           fsize("/data/pkg-mutant-shop/del.txt") < 0, "inside it: removed, 200 ok");
        check("/api/fs/delete?path=/data/pkg-mutant-shop/del.txt");
        ck(!strcmp(json_of(g_out), "{\"ok\":false,\"error\":\"delete failed\"}"),
           "...once more: delete failed, the PS5's code");
        unlink("/data/p/del.txt");
    }

    printf("== resume= is read whole: one the console cannot read is 400 bad_resume, before the disk ==\n");
    {
        const char *RS = "/data/pkg-mutant-shop/uploads/rs.pkg.part";
        static const char BR[] = "That send asked to keep a broken part in a way the console cannot read, so "
                                 "nothing was written. Send the file again.";
        make_from(RS, g_rb, 5000);
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/rs.pkg&offset=5000&resume=%00", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_resume\"") && strstr(g_out, BR),
           "resume=%00: 400 bad_resume with the sentence - not \"no resume\", which deletes the part on a break");
        ck(fsize(RS) == 5000, "...and the part being resumed is untouched");
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/rs.pkg&offset=5000&resume=12345678", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_resume\""),
           "resume=12345678 (8 bytes): 400 bad_resume - not cut to 1234567 and read as yes");
        post("/api/fs/write?path=/mnt/usb5/x.pkg&resume=%00", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_resume\""),
           "the PS5's order: bad_resume before the drive is asked (not 409 drive_not_mounted)");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/rs.pkg&size=5010&offset=5000&resume=%00");
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_resume\""),
           "fs/check asks it in the write's order: 400 bad_resume");
        check("/api/fs/check?path=/mnt/usb5/x.pkg&size=10&resume=12345678");
        ck(strstr(g_out, "\"error\":\"bad_resume\"") != NULL, "...before the drive there too");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/rs.pkg&size=5010&offset=5000&resume=1");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":5000"), "a resume=1 it can read: on to the disk, 200");
        unlink(RS);
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/rs2.pkg&resume=1234567", 1000000, 0, 1000000, 100,
             300000, 1);
        ck(strstr(g_out, "\"kept\":true") && fsize("/data/pkg-mutant-shop/uploads/rs2.pkg.part") == 300000,
           "resume=1234567 (7 bytes, it fits): read whole, a yes - the part is kept");
        unlink("/data/pkg-mutant-shop/uploads/rs2.pkg.part");
    }

    printf("== an upload whose header holds a NUL: 431, and nothing written ==\n");
    {
        static const char HN[] = "POST /api/fs/write?path=/data/pkg-mutant-shop/uploads/hn.bin HTTP/1.1\r\n"
                                 "Host: c\r\nX-A: \0b\r\nContent-Length: 5\r\n\r\nhello";
        g_out_len = 0; g_out[0] = 0;
        g_in = ""; g_in_len = 0; g_in_pos = 0; g_in_cut = 0;
        fs_write_route(SOCK, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/hn.bin", HN, (int)sizeof(HN) - 1);
        ck(!strncmp(g_out, "HTTP/1.1 431 Request Header Fields Too Large", 44) &&
           strstr(g_out, "\"error\":\"header_incomplete\"") &&
           strstr(g_out, "The upload's request header did not arrive in full, so nothing was written."),
           "431 header_incomplete, the upload's own sentence - its lines after the NUL were never read");
        ck(fsize("/data/pkg-mutant-shop/uploads/hn.bin") < 0 && fsize("/data/pkg-mutant-shop/uploads/hn.bin.part") < 0,
           "...and nothing was written");
        static const char HB[] = "POST /api/fs/write?path=/data/pkg-mutant-shop/uploads/hb.bin HTTP/1.1\r\n"
                                 "Host: c\r\nContent-Length: 5\r\n\r\nh\0l\0o";
        g_out_len = 0; g_out[0] = 0;
        fs_write_route(SOCK, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/hb.bin", HB, (int)sizeof(HB) - 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":5") &&
           same_as("/data/pkg-mutant-shop/uploads/hb.bin", "h\0l\0o", 5),
           "a NUL in the BODY is only bytes: all 5 written");
        unlink("/data/pkg-mutant-shop/uploads/hb.bin");
    }

    printf("== one sentence per refusal code: the PS5's (bad_size this console's), on both ==\n");
    {
        make_from("/data/pkg-mutant-shop/uploads/sn.pkg.part", g_rb, 1000);
        static const char TL[] = "The upload did not give a size this console can take, so nothing was written. "
                                 "Send the file again.";
        struct { int write; const char *raw, *hdr, *err, *detail; } S[] = {
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/sn.pkg", "Content-Length: abc\r\n", "too_large", TL },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/sn.pkg&size=1125899906842625", 0, "too_large", TL },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/sn.pkg", 0, "bad_size",
              "The console was not told the file's size in bytes, so it could not check for room. Send the file "
              "again." },
            { 1, "/api/fs/write?path=/system_data/x", "Content-Length: 1\r\n", "path_not_allowed",
              "Files can be sent to /data, /user/download or a USB drive, and on a PS5 to an extended drive too "
              "- not to that folder." },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/sn.pkg&offset=abc", "Content-Length: 1\r\n",
              "bad_offset", "That offset is not a byte count inside this file - send it again from the start." },
            { 1, "/api/fs/write?path=/mnt/usb0/sn.pkg", "Content-Length: 1\r\n", "drive_not_mounted",
              "That drive is not connected. Plug it in, or choose another drive." },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/sn.pkg&offset=7", "Content-Length: 1\r\n",
              "offset_mismatch", "The part already on the console does not end where this piece starts - continue "
              "from the size it reports." },
            { 0, 0, 0, 0, 0 } };
        for (int i = 0; S[i].raw; i++) {
            if (S[i].write) post_h(S[i].raw, S[i].hdr, 0, 1, 1, -1);
            else check(S[i].raw);
            char e[80], m[300];
            snprintf(e, sizeof(e), "\"error\":\"%s\"", S[i].err);
            snprintf(m, sizeof(m), "%s: \"%.70s...\"", S[i].err, S[i].detail);
            ck(strstr(g_out, e) && strstr(g_out, S[i].detail), m);
        }
        g_free = 10LL << 20;
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/sn2.pkg", 1LL << 20, 0, 0, 0, -1, 1);
        g_free = 1LL << 40;
        ck(strstr(g_out, "\"error\":\"no_space\"") &&
           strstr(g_out, "Not enough room on that drive - this needs 17 MB and it has 10 MB free."),
           "no_space: \"Not enough room on that drive - this needs 17 MB and it has 10 MB free.\"");
        unlink("/data/pkg-mutant-shop/uploads/sn.pkg.part");
    }

    printf("== positioned writes ALONE, on any system: a late flush lands where it belongs ==\n");
    {
        /* The one-writer list off, so nothing stops the stale piece, and no rename, so Windows runs
           this too. The newer try has written PAST where the stalled piece stopped, and is itself
           still sending when that piece finally flushes: positioned, the late 100 KB rewrite bytes
           already there; appended (O_APPEND, or no seek), they would land after the newer try's
           bytes, and its own last piece after those. */
        const char *P6 = "/data/pkg-mutant-shop/uploads/race6.pkg";
        const long long BSENT = 1200000;
        job_t A, B;
        g_no_fly = 1;
        race_part(P6);
        part_of(P6, pp, sizeof(pp));
        ps_open(8, g_rb + RK, RHELD, 0);
        job_start(&A, 8, P6, RK, RN - RK);
        ck(ps_wait_blocked(8, RHELD), "a stalled piece holding 100 KB, nothing to stop it");
        ps_open(9, g_rb + RK, BSENT, 0);
        job_start(&B, 9, P6, RK, RN - RK);
        ck(ps_wait_blocked(9, BSENT), "a newer try from the same offset, 1.2 MB in and waiting for more");
        ck(open_size(pp) > RK + RHELD, "...which has already written past where the stalled piece's bytes go");
        ps_feed(8, RHELD, 1);                      /* the stalled piece's connection ends: it flushes */
        pthread_join(A.t, NULL);
        ps_feed(9, BSENT, 1);                      /* and the newer try's, before the file is whole */
        pthread_join(B.t, NULL);
        g_no_fly = 0;
        ckr(strstr(g_ps[9].out, "\"kept\":true") != NULL, "both broke off with resume=1 and the .part is kept",
            g_ps[9].out);
        ck(fsize(pp) == RK + BSENT && same_as(pp, g_rb, RK + BSENT),
           "...holding every byte once, in order: the late flush rewrote its own bytes in place");
        unlink(pp);
    }

#if !defined(_WIN32)
    printf("== the resume race on REAL sockets: the kernel's shutdown() wakes the stalled read() ==\n");
    {
        /* Everything above models a socket, and the fix rests on what a real one does. Here the
           stalled piece blocks in a real read() on a socketpair holding 100 KB, and the newer try
           ends it with the real shutdown() before it measures the .part. */
        const char *P5 = "/data/pkg-mutant-shop/uploads/race5.pkg";
        int sa[2] = { -1, -1 }, sb[2] = { -1, -1 };
        job_t A, B, C;
        char rbuf[4096];
        race_part(P5);
        part_of(P5, pp, sizeof(pp));
        ck(socketpair(AF_UNIX, SOCK_STREAM, 0, sa) == 0 && socketpair(AF_UNIX, SOCK_STREAM, 0, sb) == 0,
           "two real socketpairs");
        job_make(&A, 0, P5, RK, RN - RK);
        A.fd = sa[1];
        pthread_create(&A.t, NULL, job_run, &A);
        for (long long o = 0; o < RHELD;) {
            ssize_t w = write(sa[0], g_rb + RK + o, (size_t)(RHELD - o));
            if (w <= 0) break;
            o += (long long)w;
        }
        ck(sock_drained(sa[1]), "the stalled piece has taken its 100 KB off a real socket and waits for more");
        ck(fsize(pp) == RK, "...none of it written yet");
        shutdown(sb[0], SHUT_WR);                  /* the retry only asks: no body follows */
        job_make(&B, 0, P5, RK, RN - RK);
        B.fd = sb[1];
        long long t0 = wall_ms();
        job_run(&B);
        long long dt = wall_ms() - t0;
        close(sb[1]);
        sock_reply(sb[0], rbuf, sizeof(rbuf));
        close(sa[0]);                              /* the stalled client goes too: no join can hang */
        pthread_join(A.t, NULL);
        close(sa[1]);
        close(sb[0]);
        ckr(strstr(rbuf, "409") && strstr(rbuf, "\"error\":\"offset_mismatch\"") && strstr(rbuf, "\"have\":400000"),
            "the retry's shutdown() woke it: 409 offset_mismatch with the true size, have 400000", rbuf);
        char m[160];
        snprintf(m, sizeof(m), "...at once, not after the 10 s wait for a writer that will not go (%lld ms)", dt);
        ck(dt < 5000, m);
        ck(fsize(pp) == RK + RHELD && same_as(pp, g_rb, RK + RHELD),
           "...because its 100 KB were written where they belong before the retry looked");
        ps_open(10, g_rb + RK + RHELD, RN - RK - RHELD, 1);
        job_now(&C, 10, P5, RK + RHELD, RN - RK - RHELD);
        ck(fsize(P5) == RN && same_as(P5, g_rb, RN), "...and the send from 400000 makes the whole file");
    }

    printf("== positioned writes ALONE: the one-writer list off, the old interleaving forced ==\n");
    {
        const char *P4 = "/data/pkg-mutant-shop/uploads/race4.pkg";
        job_t A, B;
        g_no_fly = 1;
        race_part(P4);
        ps_open(6, g_rb + RK, RHELD, 0);
        job_start(&A, 6, P4, RK, RN - RK);
        ck(ps_wait_blocked(6, RHELD), "a stalled piece holding 100 KB, nothing to stop it");
        ps_open(7, g_rb + RK, RN - RK, 1);
        job_now(&B, 7, P4, RK, RN - RK);
        ckr(strstr(g_ps[7].out, "\"ok\":true") && strstr(g_ps[7].out, "\"size\":3000000"),
            "the retry goes ahead, finishes the file and renames it", g_ps[7].out);
        ps_feed(6, RHELD, 1);                      /* the old connection finally ends */
        pthread_join(A.t, NULL);
        ck(fsize(P4) == RN && same_as(P4, g_rb, RN),
           "the stalled piece's late flush rewrites the same bytes in place: the file stays whole");
        g_no_fly = 0;
    }
#else
    printf("== positioned writes ALONE across the rename: skipped here - Windows will not rename a file "
           "another handle has open, which is the very interleaving this needs; the WSL build runs it "
           "(the no-rename case above runs here) ==\n");
    printf("== the resume race on REAL sockets: skipped here - no socketpair() on Windows; the WSL "
           "build runs it ==\n");
#endif

    printf("== /api/fs/stat ==\n");
    g_out_len = 0; g_out[0] = 0;
    fs_send_stat(SOCK, "/data/pkg-mutant-shop/uploads/nothing-here.bin");
    ck(strstr(g_out, "200 OK") && strstr(g_out, "\"ok\":true") && strstr(g_out, "\"exists\":false") &&
       strstr(g_out, "\"mounted\":true"), "a missing file is an answer: ok, exists:false");
    ck(strstr(g_out, "\"size\"") == NULL,
       "...with no size at all, which the page's data-file lane reads as 'not there'");
    g_out_len = 0; g_out[0] = 0;
    fs_send_stat(SOCK, "/data/pkg-mutant-shop/uploads/r.pkg");
    ck(strstr(g_out, "\"exists\":true") && strstr(g_out, "\"size\":1000000") && strstr(g_out, "\"dir\":false"),
       "a file: exists, its size, not a folder");
    g_out_len = 0; g_out[0] = 0;
    fs_send_stat(SOCK, "/mnt/usb0/homebrews/x.pkg");
    ck(strstr(g_out, "\"mounted\":false") != NULL, "a path on an empty /mnt/usb0: mounted:false");

    printf("== /api/payloads/place: a payload is small ==\n");
    {
        const char *HUGE = "/data/pkg-mutant-shop/uploads/.incoming/huge.elf";
        mkdir("/data/pkg-mutant-shop/uploads/.incoming", 0777);
        make_sized(HUGE, (64LL << 20) + 1);
        g_out_len = 0; g_out[0] = 0; g_gh_calls = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/huge.elf"
                             "&name=huge.elf&run=1");
        ck(strstr(g_out, "413 Payload Too Large") && strstr(g_out, "\"error\":\"too_big\"") &&
           strstr(g_out, "That file is too big to be a payload, so it was not placed."),
           "64 MiB and one byte: 413 too_big (the PS5's status), with the sentence");
        ck(g_gh_calls == 0, "...nothing was handed to the loader");
        ck(fsize("/data/payloads/huge.elf") < 0, "...nothing was placed");
        ck(fsize(HUGE) == (64LL << 20) + 1, "...and the upload is where it was");
        unlink(HUGE);
        const char *EDGE = "/data/pkg-mutant-shop/uploads/.incoming/edge.elf";
        make_sized(EDGE, 64LL << 20);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/edge.elf"
                             "&name=edge.elf&run=0");
        ck(strstr(g_out, "\"ok\":true") && fsize("/data/payloads/edge.elf") == (64LL << 20),
           "exactly 64 MiB is still a payload, and it is placed");
        unlink("/data/payloads/edge.elf");
        make_sized("/data/pkg-mutant-shop/uploads/.incoming/small.elf", 4096);
        g_out_len = 0; g_out[0] = 0; g_gh_calls = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/small.elf"
                             "&name=small.elf&run=1");
        ck(strstr(g_out, "\"ok\":true") && g_gh_calls == 1 && fsize("/data/payloads/small.elf") == 4096,
           "a small ELF with run=1: placed, and handed to the loader (a stub here) once");
    }

    printf("== /api/payloads/place: the name a payload is placed under, and the bytes first ==\n");
    {
        struct { const char *file; const char *name; int elf; const char *want; const char *err;
                 const char *what; } N[] = {
            { "n1.elf", "My Payload.elf", 1, "/data/payloads/My-Payload.elf", 0,
              "a space becomes -: no space ever reaches the payload folder" },
            { "n2.elf", "a b&c'd.ELF", 1, "/data/payloads/a-b-c-d.ELF", 0,
              "...nor &, ' or anything outside A-Z a-z 0-9 . _ -, and an upper-case .ELF is kept as it is" },
            { "n3.elf", "x", 1, "/data/payloads/x.elf", 0, "an ELF with no extension gets .elf" },
            { "n4.elf", "x.zip", 1, "/data/payloads/x.elf", 0, "an ELF sent as x.zip: the bytes decide, x.elf" },
            { "n5.elf", "w.elf.zip", 1, "/data/payloads/w.elf", 0, "w.elf.zip is w.elf - never w.elf.elf" },
            { "n6.bin", "small.bin", 0, "/data/payloads/small.bin", 0,
              "a small .bin keeps its name: this console's loader takes .bin payloads" },
            { "n7.zip", "y.bin.zip", 0, 0, "not_an_elf",
              "a .bin is never MADE from another name: y.bin.zip that is no ELF is not a payload" },
            { "n8.zip", "z.zip", 0, 0, "not_an_elf", "a renamed archive: not_an_elf, not bad_name" },
            { "n9.zip", "../z.zip", 0, 0, "not_an_elf", "...even under a bad name: the bytes are asked first" },
            { "n10.elf", "../evil.elf", 1, 0, "bad_name", "an ELF under a name that could be a path: bad_name" },
            { "n11.elf", ".hidden.elf", 1, 0, "bad_name", "...or one that starts with a dot" },
            { "n12.elf", "", 1, "/data/payloads/n12.elf", 0, "no name: the uploaded file's own" },
            { 0, 0, 0, 0, 0, 0 } };
        for (int i = 0; N[i].file; i++) {
            char srcp[300], es[400], en[400], q[1000], pe[300];
            snprintf(srcp, sizeof(srcp), "/data/pkg-mutant-shop/uploads/.incoming/%s", N[i].file);
            if (N[i].elf) make_sized(srcp, 4096); else make_file(srcp, "PK\x03\x04 not a payload at all");
            pct(srcp, es, sizeof(es), 1);
            pct(N[i].name, en, sizeof(en), 0);
            snprintf(q, sizeof(q), "/api/payloads/place?src=%s&name=%s&run=0", es, en);
            g_out_len = 0; g_out[0] = 0;
            payloads_place(SOCK, q);
            if (N[i].want) {
                snprintf(pe, sizeof(pe), "\"path\":\"%s\"", N[i].want);
                ck(strstr(g_out, "\"ok\":true") && strstr(g_out, pe) && fsize(N[i].want) > 0, N[i].what);
                unlink(N[i].want);
            } else {
                snprintf(pe, sizeof(pe), "\"error\":\"%s\"", N[i].err);
                ck(strstr(g_out, pe) != NULL, N[i].what);
            }
            unlink(srcp);
        }
        static char lsrc[1300], lq[3000];
        int k = snprintf(lsrc, sizeof(lsrc), "/data/pkg-mutant-shop/uploads/.incoming/");
        while (k < 1100) lsrc[k++] = 'a';
        memcpy(lsrc + k, ".elf", 5);
        snprintf(lq, sizeof(lq), "/api/payloads/place?src=%s&name=x.elf&run=0", lsrc);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, lq);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"path_too_long\""),
           "a src too long to read whole: 400 path_too_long, never a shorter path");
        char ln[400];
        memset(ln, 'n', 300); memcpy(ln + 300, ".elf", 5);
        snprintf(lq, sizeof(lq), "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/s.elf&name=%s&run=0", ln);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, lq);
        ck(strstr(g_out, "\"error\":\"path_too_long\"") != NULL, "...and so is a name too long to read whole");
        make_sized("/data/pkg-mutant-shop/uploads/.incoming/z0.elf", 4096);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/z0.elf%00.zip&name=z.elf");
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_path\""),
           "a src holding a NUL: 400 bad_path, not the file before it");
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/z0.elf&name=a.elf%00b");
        ck(strstr(g_out, "\"error\":\"bad_path\"") && fsize("/data/payloads/a.elf") < 0,
           "...and a name holding one: bad_path, nothing placed as a.elf");
        unlink("/data/pkg-mutant-shop/uploads/.incoming/z0.elf");
    }

    printf("== pb_deploy_all keeps a taken payload only when ver_cmp says it is NEWER ==\n");
    {
        mkdir("/data/pkg-mutant-shop/payloads", 0777);
        deploy_with("THE OWNER'S NEWER BUILD", "v1.3.0");
        ck(file_is(PA, "THE OWNER'S NEWER BUILD") && file_is(PN, "v1.3.0"),
           "the owner's v1.3.0 over a bundled v1.2.0 stays, note and all");
        deploy_with("THE OWNER'S OLD BUILD", "v1.2.0");
        ck(file_is(PA, TB_A) && fsize(PN) < 0, "the same release: the bundle goes back and the note goes");
        deploy_with("THE OWNER'S OLD BUILD", "v1.1.0");
        ck(file_is(PA, TB_A) && fsize(PN) < 0, "an older release: likewise");
        deploy_with("A BUILD UNDER A WORD", "beta");
        ck(file_is(PA, TB_A) && fsize(PN) < 0,
           "a tag that cannot be compared (\"beta\" against v1.2.0) is not newer: the bundle goes back");
        deploy_with(TB_A, "v1.0");
        ck(file_is(PA, TB_A) && fsize(PN) < 0, "the bundle's own bytes under an OLDER note: the stale note goes");
        deploy_with(TB_A, "beta");
        ck(file_is(PA, TB_A) && file_is(PN, "beta"),
           "...but a note that cannot be compared stays: only a provably older one is stale");
    }

    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


GATE_PRELUDE = r"""
/* GENERATED by tools/test_ps4_send_guards.py - do not edit. Lifted verbatim from server_ps4.c. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <pthread.h>
#include <sys/types.h>
#include <sys/time.h>
#define SOCK 1000
#define POST_BODY_MAX (256 * 1024)
#ifndef SHUT_WR
#define SHUT_WR 1
#endif
#ifndef SOL_SOCKET
#define SOL_SOCKET 0xffff
#endif
#ifndef SO_RCVTIMEO
#define SO_RCVTIMEO 0x1006
#endif
/* THE CLOCK: a tick per look, plus what each read is made to cost (g_read_cost) - so a client that
   trickles its header can be played out in fake time. */
static long long g_clock, g_read_cost;
static long long now_ms(void) { return ++g_clock; }
static int pms_shutdown(int fd, int how) { (void)fd; (void)how; return 0; }
/* THE CLIENT: g_feed is what it sends, at most g_feed_step bytes a read (0: whatever is asked). */
static const char *g_feed;
static size_t g_feed_len, g_feed_pos, g_feed_step;
static int g_reads;
static ssize_t pms_read(int fd, void *b, size_t n) {
    (void)fd;
    g_reads++;
    g_clock += g_read_cost;
    if (!g_feed || g_feed_pos >= g_feed_len) return 0;
    size_t k = g_feed_len - g_feed_pos;
    if (g_feed_step && k > g_feed_step) k = g_feed_step;
    if (k > n) k = n;
    memcpy(b, g_feed + g_feed_pos, k);
    g_feed_pos += k;
    return (ssize_t)k;
}
/* SO_RCVTIMEO as each call gave it, in ms - how "every read gets what is left" is seen */
static long long g_rcvto[64];
static int g_rcvto_n;
static int pms_setsockopt(int fd, int lvl, int opt, const void *v, size_t len) {
    (void)fd; (void)lvl; (void)len;
    if (opt == SO_RCVTIMEO && g_rcvto_n < 64) {
        const struct timeval *tv = (const struct timeval *)v;
        g_rcvto[g_rcvto_n++] = (long long)tv->tv_sec * 1000 + (long long)tv->tv_usec / 1000;
    }
    return 0;
}
#define shutdown(a, b)            pms_shutdown(a, b)
#define setsockopt(a, b, c, d, e) pms_setsockopt(a, b, c, d, e)
#define read(f, b, n)             pms_read(f, b, n)
/* THE ANSWER CAPTURED: write() into g_out, so the gate's 403/414 and the CORS header can be read. */
static char g_out[8192];
static size_t g_out_len;
static int write_all(int fd, const char *buf, size_t len) {
    (void)fd;
    if (g_out_len + len >= sizeof(g_out)) len = sizeof(g_out) - 1 - g_out_len;
    memcpy(g_out + g_out_len, buf, len);
    g_out_len += len;
    g_out[g_out_len] = 0;
    return 0;
}
static const char *strcasestr_local(const char *hay, const char *needle) {
    size_t n = strlen(needle);
    for (; *hay; hay++) if (!strncasecmp(hay, needle, n)) return hay;
    return NULL;
}
/* PATH_TOO_LONG_JSON is the console's; its text is pinned against the source in main() below. */
#define PATH_TOO_LONG_JSON "{\"ok\":false,\"error\":\"path_too_long\",\"detail\":\"" \
    "That file name is too long for the console. Shorten it and send it again.\"}"
static ssize_t write_all_checked(int fd, const char *buf, size_t len) {
    write_all(fd, buf, len);
    return (ssize_t)len;
}
/* THE ROUTES conn_serve hands a request to: each only says it was reached, and with what. */
static char g_route[400];
static void handle_get(int fd, const char *rawpath, const char *req) {
    (void)fd; (void)req;
    snprintf(g_route, sizeof(g_route), "get %.300s", rawpath);
}
static void serve_pkgfile(int fd, const char *path, const char *req, int head_only) {
    (void)fd; (void)req;
    snprintf(g_route, sizeof(g_route), "pkgfile %.300s head=%d", path, head_only);
}
static void fs_write_route(int fd, const char *path, const char *buf, int n) {
    (void)fd; (void)buf; (void)n;
    snprintf(g_route, sizeof(g_route), "write %.300s", path);
}
static void post_dispatch(int fd, const char *path, const char *req, const char *body) {
    (void)fd; (void)req;
    snprintf(g_route, sizeof(g_route), "post %.300s body=%.60s", path, body);
}
"""

GATE_MAIN = r"""

static int g_fail, g_n;
static void ck(int cond, const char *what) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n    reply: %.200s\n", what, g_out); g_fail++; }
    else       printf("  ok   %s\n", what);
}
/* req_target + request_refused the way conn_serve runs them: 2 = target too long (414), 1 =
   refused (403), 0 = allowed. The asking origin is noted first, so the CORS line can be read. */
static int gate(const char *req) {
    g_out_len = 0; g_out[0] = 0;
    g_feed = NULL;
    cors_forget(SOCK);
    size_t ol = 0;
    const char *ov = req_header_value(req, "origin:", &ol);
    cors_remember(SOCK, ov, ol);
    int is_post = !strncmp(req, "POST ", 5);
    int is_options = !strncmp(req, "OPTIONS ", 8);
    char path[1024] = "/";
    int tr = req_target(req, path, sizeof(path));
    if (tr < 0) {
        if (is_post) fs_refuse_as(SOCK, "414 URI Too Long", "application/json", PATH_TOO_LONG_JSON);
        else         send_status(SOCK, "414 URI Too Long", "application/json", PATH_TOO_LONG_JSON);
        return 2;
    }
    return request_refused(SOCK, req, path, is_post, is_options) ? 1 : 0;
}
/* ONE WHOLE REQUEST THROUGH conn_serve, the lifted original: the client sends `len` bytes of `req`,
   and g_route says which route - if any - was run. */
static void serve_n(const char *req, size_t len) {
    g_out_len = 0; g_out[0] = 0; g_route[0] = 0;
    g_feed = req; g_feed_len = len; g_feed_pos = 0;
    g_reads = 0; g_rcvto_n = 0;
    conn_serve(SOCK);
    cors_forget(SOCK);
    g_feed = NULL;
}
static void serve(const char *req) { serve_n(req, strlen(req)); }
/* The answer an ALLOWED request gets, so its CORS line can be read (gate() writes only a refusal). */
static void answer_for(const char *req) {
    g_out_len = 0; g_out[0] = 0;
    cors_forget(SOCK);
    size_t ol = 0;
    const char *ov = req_header_value(req, "origin:", &ol);
    cors_remember(SOCK, ov, ol);
    send_status(SOCK, "200 OK", "application/json", "{}");
}

int main(void) {
    char longreq[1300];
#define UA "User-Agent: Mozilla/5.0 (Windows NT 10.0) HeadlessChrome/155\r\n"

    printf("== N1 HOST: every /api/ route and OPTIONS must name one of our addresses ==\n");
    /* The DNS-rebinding shape the contract names: Host a public name, no Origin, no Referer, the
       mark set - it must be refused, and cut nothing off. */
    ck(gate("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: evil.example:8710\r\n"
            "X-PMS-Request: 1\r\n\r\n") == 1 && strstr(g_out, "\"error\":\"host_not_allowed\"") &&
       strstr(g_out, "Open the shop by the console's address"),
       "a rebinding GET of fs/check (public Host, mark, no Origin): 403 host_not_allowed with the sentence");
    ck(gate("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: evil.example\r\nX-PMS-Request: 1\r\n"
            "Content-Length: 1\r\n\r\nx") == 1 && strstr(g_out, "host_not_allowed"),
       "...and a rebinding POST of fs/write");
    ck(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: attacker.test\r\n\r\n") == 1 &&
       strstr(g_out, "host_not_allowed"), "...and any other /api/ route");
    ck(gate("OPTIONS /api/fs/write?path=/data/x HTTP/1.1\r\nHost: evil.example\r\n"
            "Access-Control-Request-Method: POST\r\n\r\n") == 1 && strstr(g_out, "host_not_allowed"),
       "...and every OPTIONS");
    ck(gate("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n") == 0,
       "a private IPv4 Host passes");
    ck(gate("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: ps5.local\r\n\r\n") == 0,
       "...an mDNS .local name passes (not reachable for rebinding)");
    ck(gate("GET /api/fs/read?path=/data/x HTTP/1.1\r\n\r\n") == 0,
       "no Host at all keeps today's behaviour (an HTTP/1.0 tool)");
    ck(gate("GET /index.html HTTP/1.1\r\nHost: evil.example\r\n\r\n") == 0,
       "a static file is not an /api/ route: today's rules (the page itself)");

    printf("== N2 OPAQUE ORIGIN: Origin/Referer null is refused on every /api/ route and OPTIONS ==\n");
    /* A sandboxed frame on any website reads a private http address as Origin: null with no
       Sec-Fetch header at all (Chrome 155). The read must be refused too. */
    ck(gate("GET /api/fs/read?path=/system_data/priv/mms/app.db HTTP/1.1\r\nHost: 10.0.0.86\r\n" UA
            "Origin: null\r\n\r\n") == 1 && strstr(g_out, "\"error\":\"opaque_origin\"") &&
       strstr(g_out, "That request came from a page with no address of its own"),
       "a sandboxed frame's GET of fs/read (Origin: null, no Sec-Fetch): 403 opaque_origin, on a READ");
    ck(gate("GET /api/fs/list?path=/ HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: null\r\n\r\n") == 1 &&
       strstr(g_out, "opaque_origin"), "...and fs/list");
    ck(gate("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: null\r\n"
            "Content-Length: 1\r\n\r\nx") == 1 && strstr(g_out, "opaque_origin"), "...and fs/write");
    ck(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nReferer: null\r\n\r\n") == 1 &&
       strstr(g_out, "opaque_origin"), "...Referer: null too");
    ck(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: NULL\r\n\r\n") == 1 &&
       strstr(g_out, "opaque_origin"), "...'NULL' in capitals too");
    ck(gate("OPTIONS /api/fs/check?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: null\r\n"
            "Access-Control-Request-Headers: x-pms-request\r\n\r\n") == 1 && strstr(g_out, "opaque_origin"),
       "...and the pre-check, so X-PMS-Request is never approved for an opaque origin");
    ck(gate("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n"
            "Origin: http://10.0.0.20:8710\r\nContent-Length: 30\r\n\r\nOrigin: null\r\nReferer: null\r\n") == 0,
       "a body that holds 'Origin: null' is not an opaque origin: only the header block is read");

    printf("== N3 CORS ANSWER: the asking private origin is echoed, never '*' ==\n");
    ck(gate("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n"
            "Origin: http://10.0.0.20:8710\r\n\r\n") == 0,
       "a phone's page on 10.x reading passes the gate");
    answer_for("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n"
               "Origin: http://10.0.0.20:8710\r\n\r\n");
    ck(strstr(g_out, "Access-Control-Allow-Origin: http://10.0.0.20:8710\r\n") &&
       strstr(g_out, "Vary: Origin\r\n"),
       "...and its answer echoes the origin, with Vary: Origin");
    ck(!strstr(g_out, "Access-Control-Allow-Origin: *"), "...never '*'");
    answer_for("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(!strstr(g_out, "Access-Control-Allow-Origin"),
       "a same-origin request (no Origin) gets no Access-Control-Allow-Origin at all");
    answer_for("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n"
               "Origin: http://evil.example\r\n\r\n");
    ck(!strstr(g_out, "Access-Control-Allow-Origin"),
       "a public origin is never echoed (same-origin needs no header)");
    ck(cors_origin_ok("http://10.0.0.20:8710", 21) && cors_origin_ok("http://ps5.local", 16) &&
       !cors_origin_ok("https://10.0.0.20", 17) && !cors_origin_ok("http://evil.example", 19),
       "cors_origin_ok: http:// to a private or .local host, and nothing else");

    printf("== N3: Vary on every answer, one slot per socket, the PS5's 80-byte cap ==\n");
    answer_for("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(strstr(g_out, "Vary: Origin\r\n") && !strstr(g_out, "Access-Control-Allow-Origin"),
       "an answer that names nobody still says Vary: Origin (the PS5's rule: a cache must not mix the two)");
    {
        char o79[100], o80[100], q[300], want[200];
        int k = snprintf(o79, sizeof(o79), "http://");
        while (k < 79 - 6) o79[k++] = 'a';
        memcpy(o79 + k, ".local", 7);
        k = snprintf(o80, sizeof(o80), "http://");
        while (k < 80 - 6) o80[k++] = 'a';
        memcpy(o80 + k, ".local", 7);
        snprintf(q, sizeof(q), "GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: %s\r\n\r\n", o79);
        answer_for(q);
        snprintf(want, sizeof(want), "Access-Control-Allow-Origin: %s\r\n", o79);
        ck(strlen(o79) == 79 && strstr(g_out, want) != NULL, "a 79-byte private .local origin is echoed");
        snprintf(q, sizeof(q), "GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: %s\r\n\r\n", o80);
        answer_for(q);
        ck(strlen(o80) == 80 && !strstr(g_out, "Access-Control-Allow-Origin") && strstr(g_out, "Vary: Origin"),
           "...an 80-byte one is not (the PS5's cap; it was 200 here)");
        ck(cors_origin_ok(o79, 79) && !cors_origin_ok(o80, 80), "...and cors_origin_ok holds the cap itself");
    }
    {
        char l[300];
        cors_remember(5, "http://10.0.0.5", 15);
        cors_remember(6, "http://10.0.0.6:8710", 20);
        cors_line(5, l, sizeof(l));
        int a = strstr(l, "Access-Control-Allow-Origin: http://10.0.0.5\r\nVary: Origin\r\n") != NULL;
        cors_line(6, l, sizeof(l));
        int b = strstr(l, "Access-Control-Allow-Origin: http://10.0.0.6:8710\r\n") != NULL;
        ck(a && b, "two sockets, two origins: each answer names its own");
        cors_forget(5);
        cors_line(5, l, sizeof(l));
        a = !strstr(l, "Access-Control") && strstr(l, "Vary: Origin\r\n");
        cors_line(6, l, sizeof(l));
        ck(a && strstr(l, "http://10.0.0.6:8710"), "forgetting one socket's origin leaves the other's alone");
        cors_remember(6, "http://evil.example", 19);
        cors_line(6, l, sizeof(l));
        ck(!strstr(l, "Access-Control") && strstr(l, "Vary: Origin"),
           "noting a new request clears what the socket held first");
        int all = 1;
        for (int fd = 100; fd < 300; fd++) cors_remember(fd, "http://10.0.0.9", 15);
        for (int fd = 100; fd < 300; fd++) {
            cors_line(fd, l, sizeof(l));
            if (!strstr(l, "Access-Control-Allow-Origin: http://10.0.0.9\r\n")) all = 0;
        }
        for (int fd = 100; fd < 300; fd++) cors_forget(fd);
        ck(all, "two hundred cross-origin requests at once each keep their line (the old table held 64)");
        cors_remember(CORS_FD_MAX, "http://10.0.0.9", 15);
        cors_line(CORS_FD_MAX, l, sizeof(l));
        ck(!strstr(l, "Access-Control") && strstr(l, "Vary: Origin"),
           "a descriptor past the table: no echo, and still Vary");
        cors_forget(6);
    }

    printf("== N4 THE KICK PROOF: only a marked, private, real request may cut an upload off ==\n");
    ck(request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\n"
                        "X-PMS-Request: 1\r\n\r\n"),
       "a private-Host check with X-PMS-Request: 1 may kick");
    ck(!request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: evil.example\r\n"
                         "X-PMS-Request: 1\r\n\r\n"),
       "...but a REBINDING page (public Host) with the mark may NOT (the DNS-rebinding read of the mark)");
    ck(!request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n"),
       "...nor one without the mark");
    ck(!request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\n"
                         "X-PMS-Request: 1\r\nSec-Fetch-Dest: image\r\n\r\n"),
       "...nor one a browser loaded as an image");
    ck(!request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\n"
                         "X-PMS-Request: 1\r\nOrigin: null\r\n\r\n"),
       "...nor one from an opaque origin");
    ck(pms_request_marked("GET /x HTTP/1.1\r\nHost: c\r\nx-pms-request:1\r\n\r\n") &&
       !pms_request_marked("GET /x HTTP/1.1\r\nHost: c\r\nX-PMS-Request: 11\r\n\r\n") &&
       !pms_request_marked("POST /x HTTP/1.1\r\nHost: c\r\nContent-Length: 18\r\n\r\nX-PMS-Request: 1\r\n"),
       "the mark is exactly 1, in the header block, in any case - not in the body");
    ck(gate("OPTIONS /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n"
            "Origin: http://10.0.0.20:8710\r\nAccess-Control-Request-Headers: x-pms-request\r\n\r\n") == 0,
       "a phone's pre-check on a private address passes the gate (conn_serve then approves the mark)");
    ck(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nSec-Fetch-Mode: navigate\r\n"
            "Sec-Fetch-Dest: document\r\n\r\n") == 1 && strstr(g_out, "403 Forbidden") &&
       strstr(g_out, "\r\n\r\nthis route is not a page or an image"),
       "a state-changing route loaded as a page: 403 in the PS5's words, \"this route is not a page or an image\"");

    printf("== N5 PARSING: a request target of 1024+ characters is refused, never served as / ==\n");
    {
        int k = snprintf(longreq, sizeof(longreq), "GET /api/fs/write?path=/data/");
        while (k < 1200) longreq[k++] = 'a';
        static const char TAIL[] = " HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n";
        memcpy(longreq + k, TAIL, sizeof(TAIL));
        char path[1024];
        ck(req_target(longreq, path, sizeof(path)) < 0,
           "a target longer than the 1024-byte buffer: req_target refuses it (-1), never cuts it to /");
    }
    ck(req_target("GET /api/health HTTP/1.1\r\nHost: x\r\n\r\n", (char[1024]){0}, 1024) == 1,
       "a normal target fits");
    ck(req_target("garbage-with-no-space\r\n", (char[1024]){0}, 1024) == 0,
       "a request line with no space after the method: no target");
    ck(gate(longreq) == 2 && strstr(g_out, "414 URI Too Long") && strstr(g_out, "\"error\":\"path_too_long\""),
       "the gate answers a 1024+ target 414 path_too_long, not a 403 for /");
    /* post_body_read: a bare \n\n header is accepted; a header that never ends is 431; a body cut
       short is 408 - the request never reaches a handler. */
    {
        char *heap = NULL;
        char b1[8192];
        int n1 = snprintf(b1, sizeof(b1), "POST /api/install HTTP/1.1\nHost: 10.0.0.86\nContent-Length: 2\n\nhi");
        g_out_len = 0; g_out[0] = 0;
        const char *body = post_body_read(SOCK, b1, n1, (int)sizeof(b1), &heap);
        ck(body && !strcmp(body, "hi"), "a bare \\n\\n header is a header: the body is read whole");
        free(heap);
        char b2[8192];
        int n2 = snprintf(b2, sizeof(b2), "POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nX-Pad: aaaa");
        g_out_len = 0; g_out[0] = 0; heap = NULL;
        body = post_body_read(SOCK, b2, n2, (int)sizeof(b2), &heap);
        ck(!body && strstr(g_out, "431") && strstr(g_out, "\"error\":\"header_incomplete\""),
           "a header that never ends: 431 header_incomplete, never handed on");
        free(heap);
        char b3[8192];
        int n3 = snprintf(b3, sizeof(b3), "POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nContent-Length: 50\r\n\r\nonly-a-bit");
        g_out_len = 0; g_out[0] = 0; heap = NULL;
        body = post_body_read(SOCK, b3, n3, (int)sizeof(b3), &heap);
        ck(!body && strstr(g_out, "408") && strstr(g_out, "\"error\":\"body_incomplete\""),
           "a body cut short by the deadline: 408 body_incomplete, never handed on");
        free(heap);
    }

    printf("== conn_serve, the real dispatch: HEAD, /pkgfile/, a check's header, a NUL, every method ==\n");
    serve("HEAD /api/fs/delete?path=/data/pkg-mutant-shop/x HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(strstr(g_out, "405 Method Not Allowed") && !g_route[0],
       "HEAD /api/fs/delete: 405, and no route is run (it used to delete)");
    serve("HEAD /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\nX-PMS-Request: 1\r\n\r\n");
    ck(strstr(g_out, "405 Method Not Allowed") && !g_route[0],
       "...a marked HEAD /api/fs/check: 405 (it used to cut an upload off)");
    serve("HEAD /index.html HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(strstr(g_out, "405") && !g_route[0], "...and HEAD on a static file: 405, as on the PS5");
    serve("HEAD /pkgfile/12 HTTP/1.1\r\nHost: 127.0.0.1:8710\r\n\r\n");
    ck(!strcmp(g_route, "pkgfile /pkgfile/12 head=1"), "HEAD /pkgfile/ is the package stream's, and served");
    serve("GET /pkgfile/12 HTTP/1.1\r\nHost: 127.0.0.1:8710\r\n\r\n");
    ck(!strcmp(g_route, "pkgfile /pkgfile/12 head=0"),
       "the console's download service (no Origin, no Referer) is served");
    serve("GET /pkgfile/12 HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: http://evil.example\r\n\r\n");
    ck(strstr(g_out, "403 Forbidden") && !g_route[0],
       "a page with a public name: 403 for /pkgfile/ - the gate stands in front of it now, as on the PS5");
    serve("GET /pkgfile/12 HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: null\r\nSec-Fetch-Site: cross-site\r\n\r\n");
    ck(strstr(g_out, "403 Forbidden") && !g_route[0], "...and a sandboxed frame that says it is cross-site");
    serve("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\nX-PMS-Request: 1\r\n");
    ck(strstr(g_out, "431 Request Header Fields Too Large") && strstr(g_out, "\"error\":\"header_incomplete\"") &&
       !g_route[0], "a check whose header never ended: 431 header_incomplete, and the check is never run");
    serve("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\nX-PMS-Request: 1\r\n\r\n");
    ck(!strcmp(g_route, "get /api/fs/check?path=/data/x&size=1"), "...the same check, whole: run");
    serve("GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\nX-Pad: a");
    ck(!strcmp(g_route, "get /api/health"),
       "any other GET whose header never ended is still served, as before (and as on the PS5)");
    {
        static const char N1[] = "GET /api/fs/read?path=/data/x HTTP/1.1\r\nX-A: b\0\r\nHost: evil.example\r\n\r\n";
        serve_n(N1, sizeof(N1) - 1);
        ck(strstr(g_out, "431") && strstr(g_out, "\"error\":\"header_incomplete\"") && !g_route[0],
           "a NUL in the header with a public Host after it: 431 - the Host gate never saw that line");
        static const char N2[] = "GET /index.html HTTP/1.1\r\nHost: 10.0.0.86\r\nX-A: \0\r\n\r\n";
        serve_n(N2, sizeof(N2) - 1);
        ck(strstr(g_out, "431") && !g_route[0], "...on a static file too");
        static const char N3[] = "POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nX-A: \0\r\nContent-Length: 2\r\n\r\nhi";
        serve_n(N3, sizeof(N3) - 1);
        ck(strstr(g_out, "431") && strstr(g_out, "\"error\":\"header_incomplete\"") && !g_route[0],
           "...and on a POST, whose body never reaches a handler");
        static const char N4[] = "POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nContent-Length: 3\r\n\r\na\0b";
        serve_n(N4, sizeof(N4) - 1);
        ck(!strncmp(g_route, "post /api/install", 17), "a NUL in a BODY is only bytes: the POST is handed on");
    }
    serve("POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nContent-Length: 2\r\n\r\nhi");
    ck(!strcmp(g_route, "post /api/install body=hi"), "a whole POST reaches its handler with its body");
    serve("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nContent-Length: 1\r\n\r\nx");
    ck(!strcmp(g_route, "write /api/fs/write?path=/data/x"), "the upload is handed to fs_write_route, after the gate");
    serve("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: evil.example\r\nContent-Length: 1\r\n\r\nx");
    ck(strstr(g_out, "host_not_allowed") && !g_route[0], "...and never before it");
    serve("OPTIONS /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nOrigin: http://10.0.0.20:8710\r\n"
          "Access-Control-Request-Method: POST\r\nAccess-Control-Request-Headers: content-type, x-pms-request\r\n\r\n");
    ck(strstr(g_out, "204 No Content") &&
       strstr(g_out, "Access-Control-Allow-Origin: http://10.0.0.20:8710\r\nVary: Origin\r\n") &&
       strstr(g_out, "Access-Control-Allow-Headers: Content-Type, X-PMS-Request\r\n"),
       "a phone's pre-check: 204, its origin echoed with Vary, and the page's mark approved");
    serve("PUT /api/fs/stat?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(strstr(g_out, "405 Method Not Allowed") && !g_route[0], "PUT: 405");
    serve("PUT /api/fs/stat?path=/data/x HTTP/1.1\r\nHost: evil.example\r\n\r\n");
    ck(strstr(g_out, "host_not_allowed") != NULL, "...and a PUT with a public Host meets the gate first (N1, any method)");

    printf("== the header read: ONE 10 s deadline, enforced on every read (the PS5's read_request_head) ==\n");
    g_feed_step = 1; g_read_cost = 3000;
    serve("GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    g_feed_step = 0; g_read_cost = 0;
    {
        char m[200];
        snprintf(m, sizeof(m), "a client trickling a byte every 3 s is read 4 times, not for 30 s (%d reads)",
                 g_reads);
        ck(g_reads == 4, m);
        int down = g_rcvto_n == 5;
        for (int i = 1; down && i < 4; i++) down = g_rcvto[i] < g_rcvto[i - 1];
        ck(down && g_rcvto[0] <= 10000 && g_rcvto[3] < 1000,
           "each read is given only what is left of the 10 s - the first one included");
        ck(g_rcvto_n == 5 && g_rcvto[4] == REQ_READ_TIMEOUT_S * 1000,
           "...and the connection's own 30 s is put back after");
    }
    serve("GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(g_reads == 1 && !strcmp(g_route, "get /api/health"), "a header that arrives whole is read once and served");

    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


def cstr(v):
    out = []
    for ch in v:
        if ch == "\r":
            out.append("\\r")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch in ('"', "\\"):
            out.append("\\" + ch)
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def route_checks(src):
    """The lines that hand a request to the routes the upload and gate programs lift and run
    (fs_route, fs_check_route, fs_write_route, request_refused, req_target, post_dispatch) -
    handle_get and handle_post themselves cannot be lifted (conn_serve is, since round 5, and runs in
    the gate program; these lines are kept as a second, cheaper witness)."""
    bad = []
    hg = src.split("static void handle_get(int fd, const char *rawpath, const char *req) {", 1)
    hgb = hg[1].split("\n}\n", 1)[0] if len(hg) == 2 else ""
    if 'if (!strncmp(path, "/api/fs/", 8)) { fs_route(fd, path, rawpath, req); return; }' not in hgb:
        bad.append("handle_get does not hand /api/fs/ to fs_route with its request text")
    ct = src.split("static void conn_serve(int fd) {", 1)
    ctb = ct[1].split("\nstatic void *conn_thread(", 1)[0] if len(ct) == 2 else ""
    if "if (request_refused(fd, buf, path, is_post, is_options)) return;" not in ctb:
        bad.append("conn_serve does not put the one gate (request_refused) in front of every route")
    if "if (req_target(buf, path, sizeof(path)) < 0) {" not in ctb:
        bad.append("conn_serve does not refuse a request target that does not fit (it would serve it as /)")
    gate_before_write = ctb.split("if (request_refused(", 1)
    if len(gate_before_write) != 2 or "fs_write_route(fd, path, buf, n);" not in gate_before_write[1]:
        bad.append("conn_serve does not gate BEFORE handing the upload to fs_write_route")
    if "fs_write_route(fd, path, buf, n);" not in ctb:
        bad.append("conn_serve does not hand POST /api/fs/write to fs_write_route")
    if len(gate_before_write) != 2 or "serve_pkgfile(fd, path, buf, is_head);" not in gate_before_write[1]:
        bad.append("conn_serve does not gate BEFORE serving /pkgfile/")
    hp = src.split("static void handle_post(int fd, const char *rawpath, const char *body) {", 1)
    hpb = hp[1].split("\n}\n", 1)[0] if len(hp) == 2 else ""
    hand = hpb.split('    if (!strncmp(path, "/api/fs/", 8)) {', 1)
    if len(hand) != 2 or "handle_get(fd, rawpath, NULL);" not in hand[1][:700]:
        bad.append("handle_post does not hand EVERY other /api/fs/ name to fs_route (POST /api/fs/writeX was 200 {})")
    if 'strncmp(path, "/api/fs/write", 13)' in hpb:
        bad.append("handle_post still lets /api/fs/write<anything> past its /api/fs/ hand-off")
    pd = src.split("static void post_dispatch(int fd, const char *path, const char *req, const char *body) {", 1)
    pdb = pd[1].split("\n}\n", 1)[0] if len(pd) == 2 else ""
    if ('if (!strncmp(path, "/api/fs/check", 13) && (path[13] == 0 || path[13] == \'?\'))' not in pdb
            or "fs_check_route(fd, path, req);" not in pdb or "handle_post(fd, path, body);" not in pdb):
        bad.append("post_dispatch does not answer a POST /api/fs/check itself, with its own request text")
    # engine/fetch and the install routes live inside handle_get: their values are read whole
    for needle, n, what in (
            ('int dest_fit = qparam_fit(rawpath, "dest", dest, sizeof(dest));', 1, "engine/fetch dest="),
            ('int name_fit = qparam_fit(rawpath, "name", name, sizeof(name));', 1, "engine/fetch name="),
            ('int root_fit = qparam_fit(rawpath, "root", aroot, sizeof(aroot));', 1, "engine/fetch root="),
            ('int data_fit = qparam_fit(rawpath, "data", adata, sizeof(adata));', 1, "engine/fetch data="),
            ('int lp_fit = qparam_fit(rawpath, "path", lp, sizeof(lp));', 2, "install-direct/install-local path=")):
        if hgb.count(needle) != n:
            bad.append("handle_get reads %s without qparam_fit - a value cut short is another file" % what)
    rcs = src.split("static int route_changes_state(", 1)
    if len(rcs) != 2 or "/api/fs/check" in rcs[1].split("\n}\n", 1)[0]:
        bad.append("/api/fs/check is read-only and must not be in route_changes_state")
    return bad


def main(argv):
    src_path, lane_path = SRC, LANE
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--src" and args:
            src_path = args.pop(0)
        elif a == "--lane" and args:
            lane_path = args.pop(0)
        else:
            fail("unknown argument %r" % a)
    src = io.open(src_path, encoding="utf-8").read()
    lane = io.open(lane_path, encoding="utf-8").read()
    cheat = io.open(CHEAT, encoding="utf-8").read()

    for b in route_checks(src):
        fail(b)
    if "p4_vcmp" in src or "P4_VCMP_UNKNOWN" in src:
        fail("server_ps4.c carries its own version rule again - every comparison uses ver_cmp")

    ver = extract(lane, "static int ver_cmp(", "ver_cmp")
    parts = [
        extract(src, "#define P4_PORTS_MAX", "p4_ports_parse"),
        extract(src, "static int fs_write_path_allowed(", "fs_write_path_allowed"),
        extract(src, "static int fs_drive_root(", "fs_drive_root"),
        extract(src, "static long long fs_write_need(", "fs_write_need"),
        extract(src, "#define FS_LEN_MAX", "fs_parse_len"),
        extract(src, "static const char *hdr_find(", "hdr_find"),
        extract(src, "static int accepts_gzip(", "accepts_gzip"),
        extract(src, "static void p4_note_text(", "p4_note_text"),
        extract(src, "static int host_is_local(", "host_is_local"),
        extract(src, "static const char *req_header_value(", "request_origin_ok"),
        ver,
    ]

    vc = []
    for have, tag, want in PAIRS:
        vc.append("  { %s, %s, %s }," % (cstr(tag), cstr(have), "-2" if want is None else str(want)))
    for a, b, want in EXTRA:
        vc.append("  { %s, %s, %s }," % (cstr(a), cstr(b), "-2" if want is None else str(want)))
    pc = []
    for lst, want in PORTS:
        pc.append("  { %s, %d, {%s} }," % (cstr(lst), len(want), ",".join(str(w) for w in want) or "0"))
    gc = ["  { %s, %d, %s }," % (cstr(r), w, cstr(why)) for r, w, why in GZIP]
    lc = ["  { %s, %d, %dLL }," % (cstr(t), rc, v) for t, rc, v in LENS]
    oc = ["  { %s, %d, %s }," % (cstr(r), w, cstr(why)) for r, w, why in ORIGINS]
    main_c = (MAIN.replace("@VC@", "\n".join(vc))
                  .replace("@POK@", " ".join(cstr(p) + "," for p in PATHS_OK))
                  .replace("@PNO@", " ".join(cstr(p) + "," for p in PATHS_REFUSED))
                  .replace("@PC@", "\n".join(pc))
                  .replace("@GC@", "\n".join(gc))
                  .replace("@LC@", "\n".join(lc))
                  .replace("@OC@", "\n".join(oc)))
    code = PRELUDE + "\n\n".join(parts) + main_c

    web_parts = [
        extract(src, "static int write_all(", "write_all"),
        extract(src, "static void send_status(", "send_status"),
        extract(src, "static const char *ctype_for(", "ctype_for"),
        extract(src, "static int etag_matches(", "etag_matches"),
        extract(src, "#define BULK_BUF_BYTES", "bulk_buf_get"),
        extract(src, "static void bulk_buf_free(", "bulk_buf_free"),
        extract(src, "static void mkparents(", "mkparents"),
        extract(src, "static int send_file_ex(", "send_file_req"),
        extract(src, "static int accepts_gzip(", "accepts_gzip"),
        extract(src, "static void serve_static(", "serve_static"),
        extract(src, "static int web_file_same(", "web_file_same"),
        extract(src, "static int web_bundle_index(", "web_bundle_index"),
        extract(src, "static int web_put_file(", "web_put_file"),
        extract(src, "static void web_gz_follow(", "web_gz_follow"),
        extract(src, "static void extract_web(", "extract_web"),
    ]

    gate_parts = [
        extract(src, "/* ---- WHO A REQUEST NAMED", "send_status"),
        extract(src, "static void fs_refuse_as(", "fs_refuse"),
        extract(src, "static const char *req_header_value(", "req_header_value"),
        extract(src, "static int opaque_origin_ok(", "opaque_origin_ok"),
        extract(src, "static int origin_is_opaque(", "origin_is_opaque"),
        extract(src, "static int request_origin_ok(", "request_origin_ok"),
        extract(src, "static int sec_fetch_ok(const char *req) {", "sec_fetch_ok"),
        extract(src, "static int host_header_ok(", "host_header_ok"),
        extract(src, "static int pms_request_marked(", "pms_request_marked"),
        extract(src, "static int request_may_kick(const char *req) {", "request_may_kick"),
        extract(src, "static int route_changes_state(", "route_changes_state"),
        extract(src, "#define HOST_NOT_ALLOWED_JSON", "request_refused"),
        extract(src, "static const char *hdr_find(", "hdr_find"),
        extract(src, "static int header_end(", "header_whole"),
        extract(src, "#define HEADER_INCOMPLETE_JSON", "post_body_read"),
        extract(src, "static int req_target(", "req_target"),
        # conn_serve itself, with the routes it hands a request to stubbed in GATE_PRELUDE
        extract(src, "#define REQ_HEAD_DEADLINE_MS", "read_request_head"),
        extract(src, "static void conn_serve(int fd) {", "conn_serve"),
    ]

    up_parts = [
        extract(src, "static int hexval(", "hexval"),
        extract(src, "static void url_decode(", "url_decode"),
        extract(src, "static const char *qparam_raw(", "qparam_fit"),
        extract(src, "static const char *strcasestr_local(const char *hay, const char *needle) {",
                "strcasestr_local"),
        extract(src, "static void json_escape(", "json_escape"),
        extract(src, "static int write_all(", "write_all"),
        extract(src, "static void send_status(", "send_status"),
        extract(src, "static void send_json(", "send_json"),
        extract(src, "#define BULK_BUF_BYTES", "bulk_buf_get"),
        extract(src, "static void bulk_buf_free(", "bulk_buf_free"),
        extract(src, "static char *slurp(", "slurp"),
        extract(src, "static void mkparents(", "mkparents"),
        extract(src, "#define PATH_TOO_LONG_JSON", "fs_param_path"),
        extract(src, "static int fs_deletable_path(", "fs_mkdir_path_allowed"),
        extract(src, "static int fs_write_path_allowed(", "fs_write_path_allowed"),
        extract(src, "static int fs_drive_root(", "fs_drive_root"),
        extract(src, "static int fs_drive_mounted(", "fs_drive_mounted"),
        extract(src, "static long long fs_write_need(", "fs_write_need"),
        extract(src, "#define FS_LEN_MAX", "fs_parse_len"),
        extract(src, "static long long fs_free_for(", "fs_free_for"),
        extract(src, "static void fs_send_stat(", "fs_send_stat"),
        extract(src, "static void fs_refuse_as(", "fs_refuse"),
        extract(src, "static const char *hdr_find(", "hdr_find"),
        extract(src, "static int header_end(", "header_whole"),
        # the gate chain, so a check and a write may cut a stale try off only with the page's mark
        extract(src, "static const char *req_header_value(", "req_header_value"),
        extract(src, "static int host_is_local(", "host_is_local"),
        extract(src, "static int opaque_origin_ok(", "opaque_origin_ok"),
        extract(src, "static int origin_is_opaque(", "origin_is_opaque"),
        extract(src, "static int request_origin_ok(", "request_origin_ok"),
        extract(src, "static int sec_fetch_ok(const char *req) {", "sec_fetch_ok"),
        extract(src, "static int host_header_ok(", "host_header_ok"),
        extract(src, "static int pms_request_marked(", "pms_request_marked"),
        extract(src, "static int request_may_kick(const char *req) {", "request_may_kick"),
        extract(src, "#define FS_FLY_MAX", "fs_fly_enter"),
        extract(src, "static void fs_fly_leave(", "fs_fly_leave"),
        FLY_SWITCH,
        extract(src, "typedef struct { const char *status; char body[", "fs_no"),
        extract(src, "#define FS_TOO_LARGE", "fs_guard_path"),
        extract(src, "#define FS_Q_DIGITS", "fs_q_number"),
        extract(src, "static int fs_guard_offset(", "fs_guard_offset"),
        extract(src, "#define FS_BAD_RESUME_JSON", "fs_guard_resume"),
        extract(src, "static int fs_guard_disk(", "fs_guard_disk"),
        extract(src, "static void fs_send_check(", "fs_send_check"),
        extract(src, "static void fs_check_route(", "fs_check_route"),
        extract(src, "static int fs_recv_write(", "fs_recv_write"),
        extract(src, "static void fs_write_route(", "fs_write_route"),
        FS_STUBS,
        extract(src, "static void fs_route(", "fs_route"),
        extract(src, "static void post_dispatch(", "post_dispatch"),
        # payloads_place and what it needs
        extract(cheat, "static int path_ext_is(", "path_ext_is"),
        extract(src, "#define P4_UPLOAD_TEMP", "p4_payload_name_fix"),
        extract(src, "static int p4_copy_replace(", "p4_copy_replace"),
        extract(src, "static void payloads_place(", "payloads_place"),
        # pb_deploy_all and what it needs (the note helpers and ver_cmp from the shared lane)
        extract(src, "static void p4_stem(", "p4_stem"),
        extract(src, "static void pms_file_stem(", "pms_file_stem"),
        extract(lane, "static void dl_note_path(", "dl_note_path"),
        extract(lane, "static void dl_taken_version(", "dl_taken_version"),
        ver,
        extract(src, "static const char *p4_bundled_version(", "p4_bundled_version"),
        extract(src, "static void pb_drop_note(", "pb_drop_note"),
        extract(src, "static void pb_mirror(", "pb_mirror"),
        extract(src, "static int pb_deploy_all(", "pb_deploy_all"),
    ]

    # PATH_TOO_LONG_JSON is defined in GATE_PRELUDE; it must match the console's.
    if ("That file name is too long for the console. Shorten it and send it again."
            not in src):
        fail("server_ps4.c no longer carries the path_too_long sentence the gate program pins")

    cc = shutil.which("gcc") or shutil.which("cc") or shutil.which("clang")
    if not cc:
        print("SKIP: no C compiler on PATH (gcc/cc/clang) - cannot run this gate here")
        return 0
    if len(PAIRS) != 39:
        fail("the live pair table has %d rows, the contract has 39" % len(PAIRS))
    tmp = tempfile.mkdtemp(prefix="pms-send-guards-")
    try:
        root = os.path.join(tmp, "data").replace("\\", "/")
        web_code = (WEB_PRELUDE.replace("@ROOT@", root) + "\n\n".join(web_parts) + WEB_MAIN)
        up_root = os.path.join(tmp, "console").replace("\\", "/")
        up_code = (UP_PRELUDE.replace("@ROOT@", up_root) + "\n\n".join(up_parts) + UP_MAIN)
        gate_code = (GATE_PRELUDE + "\n\n".join(gate_parts) + GATE_MAIN)
        for name, prog, what, extra in (("guards", code, "the lifted Send guards", []),
                                        ("web", web_code, "the lifted web-file lane", []),
                                        ("gate", gate_code, "the lifted N1-N5 gate", ["-pthread"]),
                                        ("upload", up_code, "the lifted upload lane", ["-pthread"])):
            cfile = os.path.join(tmp, name + ".c")
            io.open(cfile, "w", encoding="utf-8", newline="\n").write(prog)
            exe = os.path.join(tmp, name + ".exe")
            r = subprocess.run([cc, "-O1", "-Wall"] + extra + ["-o", exe, cfile],
                               capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout)
                print(r.stderr)
                fail("%s did not compile" % what)
            if r.stderr.strip():
                print(r.stderr.strip())
            try:
                r = subprocess.run([exe], capture_output=True, text=True, cwd=tmp, timeout=300)
            except subprocess.TimeoutExpired:
                fail("%s did not finish in 5 minutes - a writer that never left?" % what)
            print(r.stdout)
            if r.stderr.strip():
                print(r.stderr.strip())
            if r.returncode != 0:
                fail("%s misbehaves" % what)
        print("PASS: the PS4 payload's own Send guards, web-file lane and upload lane behave")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
