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

  * the api:2 BOOKKEEPING (3.99.5, fifth program): the sha cache and its worker (a reader never
    hashes, a decider does, .shacache is read back and a torn line is not), the journal (newest line
    wins, an LF before an append after a torn line, the trim to 300), naming a copy by its bytes in
    A3's order, the one primary GoldHEN copy per stem, the publish by sha (never a non-ELF, never a
    copy that is not the sha asked for) with the A5 inference before it, ran records and the live rule
    (GoldHEN's 2121 alone is never "running"), the boot keep rule with pb_mirror and step 3 (a press's
    bytes reach GoldHEN's folder, the boot's own never do), the power-cut recovery (only a whole .part
    older than this boot), C6, and the routes - /api/payloads (read back as JSON: every 3.99.4 key, the
    api:2 fields, ?ports= never asking 9090 or GoldHEN's ports, ?sig=, a list that stops at a whole
    entry), the A2 signature, the download job's steps, queue row and status, the queue verbs by row
    id, apply / record / taken / step and their refusals, Run's guard against a second instance and a
    downgrade, the phone's place and the PCs' order. And CONTRACT 0.7's console rules: A1's `job`
    carries the queue row's tag, outcome, staged_how and next, then `n` and `err` (a failed job's own
    sentence), key for key and in the order the PS5's server.c writes them - read out of that file
    (--ps5), never copied here - a canceled job reads "canceled", its ending moves the repaint
    signal, and a dismiss is taken only for the row shown and hides a job only once it has stopped -
    in D2 and A1 alike - and "Clear finished" clears a finished download's row. A download the
    transport gave up on says why in plain words in A1's `err`, its step and its queue row (the raw
    words go to the log; a canceled one's step says "Canceled"), and a step given new words, or a
    new state alone, in place moves the repaint signal - all as the PS5 does them. E7 on this
    console's own PC table: a PC that leaves a release question unanswered sits out its minute alone
    while the next one in line is asked, its own announcements do not end that minute, and a slot
    handed to another PC starts empty; what is kept as a PC at all is the PS5's rule
    (pms_pc_addr_ok): another machine, never on a port of either console's own stack - and an entry
    this console's own address moved onto is neither asked nor offered by any reader
    (pc_table_fresh). The upload program pins the phone's "name (1).elf" rule, and a source check
    pins A4 as amended for the PS4: the sha worker sets no thread priority and gives way between
    chunks.

HOW: the same way tools/test_gh_ini.py does it. The functions are LIFTED OUT OF server_ps4.c BY TEXT,
never reimplemented, because a reimplementation tests this file's idea of the code instead of the
code. server_ps4.c cannot compile on a PC as a whole, so a short prelude supplies what the lifted
pieces need. Nothing is ever sent to a console and nothing outside a temporary folder is written.

    python tools/test_ps4_send_guards.py [--src server_ps4.c] [--lane github_lane.h] [--ps5 server.c]
                                         [--only api2]
Needs a C compiler on PATH (gcc, cc or clang); skips with a notice if there is none. --src/--lane/--ps5
run it against other copies (how each check is shown to bite without touching the real file).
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
ONC = os.path.join(ROOT, "ps4-app", "onconsole")
SRC = os.path.join(ONC, "server_ps4.c")
LANE = os.path.join(ONC, "github_lane.h")
CHEAT = os.path.join(ONC, "cheat_core.h")
SHARED = os.path.join(ROOT, "shared")
PS5_SRC = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")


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
    # A BRACE IN A STRING IS NOT A BRACE: the api:2 builders write JSON a piece at a time - ",{" and
    # "}" in separate calls - so string and character literals and comments are stepped over.
    depth = 0
    while k < len(src):
        c = src[k]
        if c == '"' or c == "'":
            k += 1
            while k < len(src) and src[k] != c:
                k += 2 if src[k] == "\\" else 1
        elif src.startswith("//", k):
            k = src.find("\n", k)
            if k < 0:
                break
        elif src.startswith("/*", k):
            k = src.find("*/", k + 2)
            if k < 0:
                break
            k += 1
        elif c == "{":
            depth += 1
        elif c == "}":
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
/* p4_note_text writes through the one note format both consoles share (3.99.5, B1) */
#include "pms_note.h"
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

    printf("== p4_stem: the stem rule is a FIXPOINT, agreeing with the page and the companion ==\n");
    {
        /* CONTRACT E8: one pass left OmniPad's OmniPad-PS5-1.0.4.elf as "omnipad-ps5" while its
           offer and the console lane's copy were "omnipad", so the lanes never matched one payload.
           The rule strips [-_](ps4|ps5) then [-_]v?<digits...> until a round changes nothing, and
           stem(stem(x) + ".elf") == stem(x) for every name. */
        struct { const char *in; const char *want; } S[] = {
            { "OmniPad-PS5-1.0.4.elf", "omnipad" }, { "omnipad-ps5.elf", "omnipad" },
            { "OmniPad-PS5.elf", "omnipad" }, { "x-PS4-0.7.0.elf", "x" },
            { "x-1.7beta7.elf", "x" }, { "x_v0.6.1b.elf", "x" },
            { "ftpsrv-ps5.elf", "ftpsrv" }, { "ftpsrv.elf", "ftpsrv" },
            { "pldmgr_v0.5.2.elf", "pldmgr" },
            { "webkit-autoloader-installer_v0.6.1.elf", "webkit-autoloader-installer" },
            { "PKG-MUTANT-SHOP-PS4.elf", "pkg-mutant-shop" }, { 0, 0 }
        };
        for (int i = 0; S[i].in; i++) {
            char o[256], o2[256], in2[300];
            p4_stem(S[i].in, o, sizeof(o));
            char m[200];
            snprintf(m, sizeof(m), "%s -> %s", S[i].in, S[i].want);
            ck(!strcmp(o, S[i].want), m);
            snprintf(in2, sizeof(in2), "%s.elf", o);
            p4_stem(in2, o2, sizeof(o2));
            snprintf(m, sizeof(m), "%s is a fixpoint", S[i].in);
            ck(!strcmp(o2, o), m);
        }
    }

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
/* 3.99.5: post_dispatch now routes the api:2 write verbs (apply/record/taken/step), each of which
   lives in the full server and needs the api:2 infrastructure. This program lifts post_dispatch to
   prove it still answers POST /api/fs/check itself, so those routes are stubbed (the api:2 program
   runs the real ones). */
#define MISSING_MARK_JSON "{\"ok\":false,\"error\":\"missing_request_header\"}"
static void p4_apply_route(int fd, const char *r)  { (void)r; send_json(fd, "{\"stub\":\"apply\"}"); }
static void p4_record_route(int fd, const char *r) { (void)r; send_json(fd, "{\"stub\":\"record\"}"); }
static void p4_taken_route(int fd, const char *r)  { (void)r; send_json(fd, "{\"stub\":\"taken\"}"); }
static void p4_step_route(int fd, const char *r)   { (void)r; send_json(fd, "{\"stub\":\"step\"}"); }
"""

# payloads_place hands an .elf to p4_place_elf (GoldHEN's primary copy, our copy, the record) - all
# of it the api:2 program runs for real. Here it stands in as "put it in /data/payloads under the
# name it was given", so this program goes on checking what it always checked: the bytes first, the
# names, the cap, the refusals.
PLACE_STUBS = r"""
#define PMS_NOTE_TAG_MAX 119
static pthread_mutex_t g_stage_lock = PTHREAD_MUTEX_INITIALIZER;
static int pms_by_press(const char *by) {
    return by && (!strcmp(by, "pc") || !strcmp(by, "console") || !strcmp(by, "phone"));
}
static int p4_stem_running(const char *stem) { (void)stem; return -1; }
static int ran_write(const char *a, const char *b, const char *c, const char *d) {
    (void)a; (void)b; (void)c; (void)d; return 0;
}
static int p4_place_elf(const char *src, const char *name, const char *stem, const char *tag,
                        const char *by, int running, char *dst, size_t dsz, char sha[65],
                        char *mirror, size_t msz) {
    (void)stem; (void)tag; (void)by; (void)running;
    sha[0] = 0;
    if (msz) mirror[0] = 0;
    snprintf(dst, dsz, "%s/%s", GH_PAYLOAD_DIR, name);
    return strcmp(src, dst) ? p4_copy_replace(src, dst) : 0;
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
            { "n13.elf", "PKG-MUTANT-SHOP.elf", 1, 0, "wrong_console",
              "the PS5's build of the shop is never placed on a PS4 (it would land on our boot copy)" },
            { "n14.elf", "pkg-mutant-shop-ps5.elf", 1, 0, "wrong_console", "...under any of its names" },
            { "n15.elf", "PKG-MUTANT-SHOP-PS4.elf", 1, "/data/payloads/PKG-MUTANT-SHOP-PS4.elf", 0,
              "...and the PS4's is" },
            /* A PHONE'S SECOND DOWNLOAD (CONTRACT 0.7): a browser names it "name (1).elf", and
               "name--1-.elf" was a stem of its own - a second GoldHEN entry beside the payload's */
            { "n16.elf", "ftpsrv-ps4 (1).elf", 1, "/data/payloads/ftpsrv-ps4.elf", 0,
              "a browser's \"name (1).elf\" is that payload's own name - the marker goes before the stem is taken" },
            { "n17.elf", "ftpsrv(12).elf", 1, "/data/payloads/ftpsrv.elf", 0,
              "...with no space before it too, and two digits" },
            { "n18.bin", "loader  (3).bin", 0, "/data/payloads/loader.bin", 0,
              "...before a .bin, every space with it, and the .bin kept" },
            { "n19.elf", "kstuff (2)", 1, "/data/payloads/kstuff.elf", 0, "...and at the end of a name with none" },
            { "n20.elf", "Tool (2024).elf", 1, "/data/payloads/Tool--2024-.elf", 0,
              "...but four digits are a name's own, not a browser's count" },
            { "n21.elf", "My Payload (v2).elf", 1, "/data/payloads/My-Payload--v2-.elf", 0,
              "...and so is anything but digits in the brackets" },
            { "n22.elf", "(1).elf", 1, "/data/payloads/-1-.elf", 0,
              "...and a name that is nothing but the marker keeps it" },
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
        {
            char nm[256] = "ftpsrv-ps4 (1).elf", st[128];
            p4_payload_name_fix(nm, sizeof(nm));
            p4_stem(nm, st, sizeof(st));
            ck(!strcmp(nm, "ftpsrv-ps4.elf") && !strcmp(st, "ftpsrv"),
               "...so its stem is the payload's own, ftpsrv - never ftpsrv-ps4--1-");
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

    /* 3.99.5: the boot keep rule moved into shared/pms_keep.h and is driven by test_boot_keep_c.py
       (G2.2). pb_deploy_all now pulls in the whole api:2 infrastructure and is no longer lifted as
       a small standalone program, so its keep test lives there now, against pms_keep_decide. */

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
    # /api/register-pc: the PS5's rules - the whole decoded address or nothing, a port of one to
    # five digits, and this console's own address learned from the connection first
    rp = hgb.split('    if (!strcmp(path, "/api/register-pc")) {', 1)
    rpb = rp[1].split("\n    }\n", 1)[0] if len(rp) == 2 else ""
    for needle, what in (
            ('fd_local_ip(fd, here, sizeof(here));', "learns this console's address from the connection"),
            ('pc_self_heard(here);', "remembers it before the rule is asked"),
            ('qparam_fit(rawpath, "port", port, sizeof(port));', "reads the port whole"),
            ('size_t pd = strspn(port, "0123456789");', "takes a port of digits only"),
            ('pn = (pd >= 1 && pd <= 5 && !port[pd]) ? atoi(port) : 0;', "takes one to five digits and nothing else"),
            ('if (qparam_fit(rawpath, "ip", ip, sizeof(ip)) == 1 && pn > 0) pc_register(ip, pn, name, ver);',
             "keeps only a whole address on a port it read")):
        if needle not in rpb:
            bad.append("/api/register-pc no longer %s (%s)" % (what, needle))
    if "qparam(rawpath, \"ip\"" in rpb or "atoi(port) : 8710" in rpb:
        bad.append("/api/register-pc reads the address or the port the old way (cut at 23 bytes, atoi)")
    # engine/fetch and the install routes live inside handle_get: their values are read whole
    for needle, n, what in (
            ('int dest_fit = qparam_fit(rawpath, "dest", dest, sizeof(dest));', 1, "engine/fetch dest="),
            ('int name_fit = qparam_fit(rawpath, "name", name, sizeof(name));', 1, "engine/fetch name="),
            ('int root_fit = qparam_fit(rawpath, "root", aroot, sizeof(aroot));', 1, "engine/fetch root="),
            ('int data_fit = qparam_fit(rawpath, "data", adata, sizeof(adata));', 1, "engine/fetch data="),
            ('int lp_fit = qparam_fit(rawpath, "path", lp, sizeof(lp));', 2, "install-direct/install-local path=")):
        if hgb.count(needle) != n:
            bad.append("handle_get reads %s without qparam_fit - a value cut short is another file" % what)
    # 3.99.5: the api:2 routes inside handle_get / handle_post / post_dispatch, which the api:2
    # program runs as functions of their own
    for needle, what in (
            ('if (!strcmp(path, "/api/payloads")) { p4_payloads_route(fd, rawpath); return; }',
             "handle_get hands /api/payloads to p4_payloads_route"),
            ('if (!strcmp(path, "/api/download/status")) { p4_dlstatus_route(fd); return; }',
             "handle_get hands /api/download/status to p4_dlstatus_route"),
            ('p4_queue_route(fd);', "handle_get hands /api/queue to p4_queue_route"),
            ('p4_companion_route(fd, PC_STALE_MS);', "handle_get hands /api/companion to p4_companion_route"),
            ('"\\"payload_api\\":2,\\"payloads_sig\\":\\"%s\\","', "/api/health says payload_api:2 and its payloads_sig"),
            ('p4_payloads_sig(psig);', "...computed by p4_payloads_sig"),
            ('int named = asked && pms_num_parse(jb, strlen(jb), &wantj) && wantj > 0;',
             "/api/download/cancel reads ?job= as a number or names no job"),
            ('int match = !asked || (named && wantj == cur);',
             "...and cancels only the current job when one is named"),
            ('p4_load_send(fd, full, wstem, pick, ptag);', "Run of a downloaded copy goes through the B4 guard"),
            ('p4_load_send(fd, full, wstem, e->filename, NULL);', "Run of a bundled copy goes through the B4 guard"),
            ('send_json(fd, "{\\"ok\\":true,\\"already_running\\":true,\\"ran\\":\\"\\"}");',
             "Run answers already_running for a running payload"),
            ('if (p4_load_running(wstem, qport)) {',
             "...decided by p4_load_running, which the api:2 program runs"),
            ('p4_dismiss_ended_job();',
             "Clear finished clears a finished download's row too (p4_dismiss_ended_job, which the api:2 program runs)"),
            ):
        if hgb.count(needle) != 1:
            bad.append("%s (missing from handle_get)" % what)
    if ("                if (!((*c >= 'a' && *c <= 'z') || (*c >= 'A' && *c <= 'Z') || (*c >= '0' && *c <= '9') ||\n"
            "                      *c == '.' || *c == '_' || *c == '-')) { ok_item = 0; break; }") not in hgb:
        bad.append("engine/fetch takes a catalogue id in any case (a homebrew's id is its title id)")
    pr = src.split("static void p4_persist_recover(void) {", 1)
    prb = pr[1].split("\n}\n", 1)[0] if len(pr) == 2 else ""
    held = prb.split("pthread_mutex_lock(&g_persist_lock);", 1)[-1].split("pthread_mutex_unlock(&g_persist_lock);", 1)[0]
    rd = src.split("static int p4_recover_dir(", 1)
    rdb = rd[1].split("\n}\n", 1)[0] if len(rd) == 2 else "ilog("
    if not prb or "ilog(" in held or "ilog(" in rdb:
        bad.append("p4_persist_recover logs nothing while it holds g_persist_lock (G5.6)")
    qv = hpb.split('if (!strncmp(path, "/api/queue/", 11) && strstr(path, "/cancel")) {', 1)
    if "int kind = p4_queue_row_of(path, &dln);" not in qv[0] or "if (kind < 0) {" not in qv[0]:
        bad.append("handle_post does not name a queue verb's row (p4_queue_row_of) before the install slot's bodies")
    if pdb.count("if (!pms_request_marked(req)) {") != 1 or "p4_apply_route(fd, path)" not in pdb:
        bad.append("post_dispatch does not hold the api:2 write routes to X-PMS-Request")
    rcs = src.split("static int route_changes_state(", 1)
    if len(rcs) != 2 or "/api/fs/check" in rcs[1].split("\n}\n", 1)[0]:
        bad.append("/api/fs/check is read-only and must not be in route_changes_state")
    rcb = rcs[1].split("\n}\n", 1)[0] if len(rcs) == 2 else ""
    for r in ("/api/download/cancel", "/api/payloads/apply", "/api/payloads/record", "/api/payloads/taken",
              "/api/payloads/step"):
        if '"%s"' % r not in rcb:
            bad.append("%s is not in route_changes_state" % r)
    return bad


def worker_checks(src):
    """CONTRACT A4 as amended for the PS4 (2026-10-25): the sha worker sets no thread priority - which way
    this kernel's priority numbers run is unmeasured, and a guess the wrong way round would put the
    hashing above every connection thread - and gives way for 1 ms after every 64 KB chunk instead. Its
    own 256 KB stack stays (G5.3). The bodies are read from the source; the worker itself runs in the
    api:2 program."""
    def body(sig):
        p = src.split(sig, 1)
        return p[1].split("\n}\n", 1)[0] if len(p) == 2 else ""
    fsw = body("static void fp_start_worker(void) {")
    fw = body("static void *fp_worker(void *arg) {")
    fh = body("static int fp_hash_scan(")
    if not (fsw and fw and fh):
        return ["cannot find fp_start_worker, fp_worker or fp_hash_scan in server_ps4.c - renamed?"]
    bad = []
    for name, b in (("fp_start_worker", fsw), ("fp_worker", fw), ("fp_hash_scan", fh)):
        hit = [w for w in ("schedparam", "sched_get_priority", "setpriority", "setprio", "inheritsched")
               if w in b.lower()]
        if hit:
            bad.append("the sha worker sets a thread priority (%s in %s) - A4 as amended for the PS4 says it "
                       "sets none" % (", ".join(hit), name))
    if "pthread_attr_setstacksize(&a, 256 * 1024);" not in fsw:
        bad.append("the sha worker no longer starts on a 256 KB stack of its own (G5.3)")
    if "fp_hash_scan(path, win, ours, 1, hex, ver, sizeof(ver), &found)" not in fw:
        bad.append("the sha worker no longer gives way between chunks (fp_hash_scan's give_way, A4)")
    if "if (give_way) usleep(1000);" not in fh:
        bad.append("fp_hash_scan no longer gives way for 1 ms after a chunk (A4)")
    return bad


def ps5_job_keys(ps5):
    """The keys of the PS5's A1 `job`, in the order its server.c writes them. The PS4 must send the same
    object, so the list is read out of that file and never copied here: a hard-coded copy went on
    agreeing with the PS4 after the PS5 had added `n` and `err` (3.99.5's last gate). None when the
    emitter cannot be found."""
    start = 'pl_putf(&o, "{\\"id\\":%d,", job->id);'
    if ps5.count(start) != 1:
        return None
    i = ps5.find(start)
    j = ps5.find('pl_put(&o, "}");', i)
    if j < 0:
        return None
    block = re.sub(r"/\*.*?\*/", "", ps5[i:j], flags=re.S)
    return [a or b for a, b in re.findall(r'\\"(\w+)\\":|pl_kv_str\(&o,\s*"(\w+)"', block)]


API2_PRELUDE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the api:2 program. Everything after this prelude is
   lifted verbatim from ps4-app/onconsole/server_ps4.c, github_lane.h and cheat_core.h; the console's
   file system is a temporary folder (every absolute path is moved under PMS_ROOT), its ports, its
   loader and its clock are stand-ins the checks below set. Nothing is sent anywhere. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <pthread.h>
#include <sched.h>
#include <dirent.h>
#include <utime.h>
#include <sys/types.h>
#include <sys/stat.h>
#if defined(_WIN32) || defined(__MINGW32__)
#include <direct.h>
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
static int pms_os_mkdir(const char *p) { return _mkdir(p); }
#else
static int pms_os_mkdir(const char *p) { return mkdir(p, 0777); }
#endif
#include "pms_keep.h"

#define PMS_ROOT "@ROOT@"
#define PMS_OUT  "@OUT@"
#define SOCK 1000
#define P4_ST_MNS(st) 0LL            /* a PC's struct stat may have no st_mtim */
#define SHOP_DATA_DIR  "/data/pkg-mutant-shop"
#define TAKEN_DIR      "/data/pkg-mutant-shop/taken"
#define PB_DIR         "/data/pkg-mutant-shop/payloads"
#define HB_DIR         "/data/pkg-mutant-shop/homebrews"
#define GH_PAYLOAD_DIR "/data/payloads"
#define SHOP_VERSION   "3.99.5"
#define P4_PAYLOAD_MAX (64LL << 20)
#define PKG_MAGIC_PS4 0x7F434E54u
#define PKG_ENTRY_PARAM_SFO 0x1000u
#ifndef CLOCK_MONOTONIC
#define CLOCK_MONOTONIC 1
#endif

static volatile int g_quit;
static char g_log[1 << 18];
static size_t g_log_n;
static pthread_mutex_t g_log_lock = PTHREAD_MUTEX_INITIALIZER;
static void ilog(const char *fmt, ...) {
    va_list ap;
    pthread_mutex_lock(&g_log_lock);
    va_start(ap, fmt);
    if (g_log_n < sizeof(g_log) - 512) {
        int k = vsnprintf(g_log + g_log_n, sizeof(g_log) - g_log_n - 2, fmt, ap);
        if (k > 0) { g_log_n += (size_t)k; g_log[g_log_n++] = '\n'; g_log[g_log_n] = 0; }
    }
    va_end(ap);
    pthread_mutex_unlock(&g_log_lock);
}
static void notifyf(const char *fmt, ...) { (void)fmt; }

/* THE CLOCKS: the console's monotonic ms and uptime, and the boot mark, all set by the checks. */
static long long g_ms = 1000000;
static long long now_ms(void) { return g_ms; }
static long long g_up = 5000;
static long long g_boot;
static long long tls_boot_mark(void) { return g_boot; }
static int pms_clock(struct timespec *ts) { ts->tv_sec = (time_t)g_up; ts->tv_nsec = 0; return 0; }
#define clock_gettime(c, ts) pms_clock(ts)

/* SOCK: every answer a route writes lands in g_out */
static char  *g_out;
static size_t g_out_n, g_out_cap;
static ssize_t pms_write(int fd, const void *b, size_t n) {
    if (fd != SOCK) return write(fd, b, n);
    if (g_out_n + n + 1 > g_out_cap) {
        size_t c = g_out_cap ? g_out_cap : 65536;
        while (c < g_out_n + n + 1) c *= 2;
        char *p = (char *)realloc(g_out, c);
        if (!p) return -1;
        g_out = p;
        g_out_cap = c;
    }
    memcpy(g_out + g_out_n, b, n);
    g_out_n += n;
    g_out[g_out_n] = 0;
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
static DIR *pms_opendir(const char *p) { char b[1400]; return opendir(rp(p, b, sizeof(b))); }
#define write(f, b, n)  pms_write(f, b, n)
#define open(...)       pms_open(__VA_ARGS__)
#define stat(p, s)      pms_stat(p, s)
#define unlink(p)       pms_unlink(p)
#define rename(a, b)    pms_rename(a, b)
#define mkdir(p, m)     pms_mkdir(p)
#define opendir(p)      pms_opendir(p)
#define CORS_LINE_MAX 264
static void cors_line(int fd, char *out, size_t osz) { (void)fd; (void)osz; out[0] = 0; }

/* THE CONSOLE'S PORTS AND ITS LOADER, as the checks set them. 9090 must never be dialled. */
static int g_open[16], g_nopen, g_udp[16], g_nudp, g_9090, g_dials;
static int p4_port_open(int port) {
    g_dials++;
    if (port == 9090) { g_9090++; return 0; }
    for (int i = 0; i < g_nopen; i++) if (g_open[i] == port) return 1;
    return 0;
}
static int udp_port_taken(int port) {
    for (int i = 0; i < g_nudp; i++) if (g_udp[i] == port) return 1;
    return 0;
}
static int g_gh_calls, g_gh_fail;
static char g_gh_last[800];
static int gh_send_payload(const char *path, char *why, size_t wsz) {
    g_gh_calls++;
    snprintf(g_gh_last, sizeof(g_gh_last), "%s", path);
    snprintf(why, wsz, "%s", g_gh_fail ? "the payload loader is not listening" : "sent it to the payload loader");
    return g_gh_fail ? -1 : 0;
}
static char g_title[16];
static void running_title_id(char *out, size_t n) { snprintf(out, n, "%s", g_title); }
static void job_refresh(void) {}
static pthread_mutex_t g_job_lock = PTHREAD_MUTEX_INITIALIZER;
static struct { int held, active; char state[24], name[160], tid[16], msg[300]; long long done, total; } g_job;
static int job_running(void) {
    return g_job.active && strcmp(g_job.state, "installed") && strcmp(g_job.state, "error");
}
static const char *console_id(void) { return "0123456789abcdef"; }
static volatile int g_tls_state;
static int g_ks_made;
static const char *APP_ROOTS[] = { "/user/app", "/mnt/usb1/user/app", NULL };
static const char *HB_ROOTS[] = { HB_DIR, "/mnt/usb0", NULL };
static void dl_drop_same_stem(const char *p) { (void)p; }
/* THE CONSOLE'S OWN ADDRESS, ITS TITLE COUNT AND ITS FTP, as /api/network and /api/sources read them */
static char g_lan_ip[24] = "10.0.0.123";
static const char *lan_ip_str(void) { return g_lan_ip; }
static int g_ntitles = 3;
static int installed_title_count(void) { return g_ntitles; }
static int ftp_live_port(void) { return 2121; }
#ifndef PORT
#define PORT 8710
#endif
/* A HOOK THE CHECKS SET, run once while a download or an unpack is still under way: A1 is read in
   the middle of a job, not only at its end */
static void (*g_dl_hook)(void), (*g_ar_hook)(void);
static void run_hook(void (**h)(void)) { void (*f)(void) = *h; *h = NULL; if (f) f(); }

/* THE DOWNLOAD: test:<console path> is copied, nothing else is fetched */
static int https_download(const char *url, const char *dest, char *err, size_t errsz) {
    /* cancel: - the owner's X arrived while it ran (github_lane.h answers -2 for a cancel) */
    if (!strncmp(url, "cancel:", 7)) { (void)dest; snprintf(err, errsz, "canceled"); return -2; }
    /* fail:<words> - the transport gave up and said <words> */
    if (!strncmp(url, "fail:", 5)) { snprintf(err, errsz, "%s", url + 5); return -1; }
    if (strncmp(url, "test:", 5)) { snprintf(err, errsz, "not a test url"); return -1; }
    run_hook(&g_dl_hook);
    int in = open(url + 5, O_RDONLY);
    if (in < 0) { snprintf(err, errsz, "no such test file"); return -1; }
    int of = open(dest, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (of < 0) { close(in); snprintf(err, errsz, "cannot write"); return -1; }
    char b[4096];
    ssize_t r;
    while ((r = read(in, b, sizeof(b))) > 0) write(of, b, (size_t)r);
    close(in);
    close(of);
    return 0;
}
/* AN ARCHIVE THAT HOLDS ONE PACKAGE: "extracted" as <its folder>/inner.pkg */
typedef struct { int ok; char kind[8]; char tid[20]; char placed[1200]; char pkg[1200]; char why[260];
                 long long files, bytes; } arinst_t;
static int archive_install(const char *zip, const char *root, const char *want_tid, const char *data,
                           arinst_t *out, void (*prog)(long long, long long)) {
    (void)root; (void)want_tid; (void)data; (void)prog;
    run_hook(&g_ar_hook);
    memset(out, 0, sizeof(*out));
    char dir[700];
    snprintf(dir, sizeof(dir), "%s", zip);
    char *sl = strrchr(dir, '/');
    if (sl) *sl = 0;
    snprintf(out->pkg, sizeof(out->pkg), "%s/inner.pkg", dir);
    int f = open(out->pkg, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (f < 0) return -1;
    write(f, "PKG", 3);
    close(f);
    out->ok = 1;
    out->files = 1;
    snprintf(out->kind, sizeof(out->kind), "pkg");
    return 0;
}

/* THE BUNDLE THIS "BUILD" CARRIES, and its generated tables (the shas are the bytes' own, put in by
   the test script). */
typedef struct { const char *name; const char *filename; int port; int autostart; int udp;
                 const unsigned char *data; const unsigned char *end; } p4pb_entry_t;
static const unsigned char tb_ftp[] = "\x7f" "ELF FTPSRV BUNDLED BUILD 1.16";
static const unsigned char tb_dns[] = "\x7f" "ELF NANODNS BUNDLED BUILD 0.4";
static const p4pb_entry_t PS4_PAYLOAD_BUNDLE[] = {
  { "ftpsrv",  "ftpsrv.elf",  2121, 0, 0, tb_ftp, tb_ftp + sizeof(tb_ftp) - 1 },
  { "nanodns", "nanodns.elf",   53, 0, 1, tb_dns, tb_dns + sizeof(tb_dns) - 1 },
};
#define PS4_PAYLOAD_BUNDLE_COUNT 2
static const struct { const char *file; const char *version; const char *sha256; } PAYLOAD_VERSIONS[] = {
  { "ftpsrv.elf", "1.16-ng-stable", "@SHA_FTP@" },
  { "nanodns.elf", "0.4", "@SHA_DNS@" },
};
#define PAYLOAD_VERSIONS_COUNT 2
static const struct { const char *stem; const char *sha256; const char *version; } PAYLOAD_KNOWN[] = {
  { "ftpsrv", "@SHA_FTP_OLD@", "1.15-ng-stable" },
  { "ftpsrv", "@SHA_FTP@", "1.16-ng-stable" },
};
#define PAYLOAD_KNOWN_COUNT 2
static const struct { const char *stem; const char *proc; unsigned char jailbreak, helper, game_guard; char on_update; } PAYLOAD_POLICY[] = {
  { "ftpsrv", "", 0, 0, 0, 'r' }, { "nanodns", "", 0, 0, 1, 'r' },
  { "pkg-mutant-shop", "", 0, 0, 0, 's' }, { "ps4mount", "", 0, 0, 1, 'r' },
};
#define PAYLOAD_POLICY_COUNT 4
static void dl_taken_version(const char *dir, const char *name, char *out, size_t outsz);
static void p4_note_digest(const char *dir, const char *name, char *out, size_t outsz);
static void pkg_kept_facts(const char *path, const struct stat *st, char *tid, size_t tsz,
                           char *pv, size_t psz);
static int path_ext_is(const char *path, const char *ext);
"""

API2_MAIN = r"""
/* ================================ the checks ================================================ */
static int g_n, g_fail;
static void ck(int c, const char *what) {
    g_n++;
    if (!c) g_fail++;
    printf("  %s %s\n", c ? "ok  " : "FAIL", what);
}
/* the value of "<key>":"..." in the last answer (sig or usig), "" when it has none */
static void out_str(const char *key, char *dst, size_t dsz) {
    char k[40];
    snprintf(k, sizeof(k), "\"%s\":\"", key);
    const char *p = g_out ? strstr(g_out, k) : NULL;
    size_t i = 0;
    if (p) for (p += strlen(k); i + 1 < dsz && p[i] && p[i] != '"'; i++) dst[i] = p[i];
    dst[i] = 0;
}
static void put(const char *p, const void *bytes, size_t n) {
    mkparents(p);
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (f < 0) { printf("  (could not write %s)\n", p); return; }
    if (n) write(f, bytes, n);
    close(f);
}
static void puts_(const char *p, const char *s) { put(p, s, strlen(s)); }
static long long fsz(const char *p) { struct stat st; return stat(p, &st) == 0 ? (long long)st.st_size : -1; }
static long long fmt_(const char *p) { struct stat st; return stat(p, &st) == 0 ? (long long)st.st_mtime : -1; }
static int has(const char *p, const char *needle) {
    long n = 0;
    char *d = slurp(p, &n);
    int r = d && strstr(d, needle) != NULL;
    free(d);
    return r;
}
static int same_text(const char *p, const char *want) {
    long n = 0;
    char *d = slurp(p, &n);
    int r = d && (size_t)n == strlen(want) && !memcmp(d, want, (size_t)n);
    if (!d && !want[0]) r = 1;
    free(d);
    return r;
}
static void set_mtime(const char *p, long long t) {
    char b[1400];
    struct utimbuf u;
    u.actime = (time_t)t;
    u.modtime = (time_t)t;
    utime(rp(p, b, sizeof(b)), &u);
}
static void wipe(const char *dir) {
    DIR *d = opendir(dir);
    struct dirent *e;
    char names[600][260];
    int n = 0;
    while (d && (e = readdir(d)) && n < 600) {
        if (!strcmp(e->d_name, ".") || !strcmp(e->d_name, "..")) continue;
        snprintf(names[n++], 260, "%s", e->d_name);
    }
    if (d) closedir(d);
    for (int i = 0; i < n; i++) {
        char p[900];
        snprintf(p, sizeof(p), "%s/%s", dir, names[i]);
        unlink(p);
    }
}
static void out_reset(void) { g_out_n = 0; if (g_out) g_out[0] = 0; }
static const char *out_body(void) {
    const char *b = g_out ? strstr(g_out, "\r\n\r\n") : NULL;
    return b ? b + 4 : "";
}
static void dump(const char *name) {
    char p[900];
    snprintf(p, sizeof(p), "%s/%s.json", PMS_OUT, name);
    FILE *f = fopen(p, "wb");
    if (!f) { printf("  (could not dump %s)\n", name); return; }
    fwrite(g_out ? g_out : "", 1, g_out_n, f);
    fclose(f);
}
static void wait_worker(void) {
    for (int i = 0; i < 3000 && fp_pending() > 0; i++) usleep(2000);
    for (int i = 0; i < 300; i++) {           /* and until it has let go of its thread */
        pthread_mutex_lock(&g_fp_lock);
        int running = g_fp_running;
        pthread_mutex_unlock(&g_fp_lock);
        if (!running) break;
        usleep(2000);
    }
}
static void sha_of(const char *p, char out[72]) { if (sha256_file(p, out, 72) != 0) out[0] = 0; }
static void cache_forget(void) {
    pthread_mutex_lock(&g_fp_lock);
    g_fp_n = 0;
    pthread_mutex_unlock(&g_fp_lock);
}

#define FTP_NEW "\x7f" "ELF FTPSRV 1.17 FROM A PRESS"
#define FTP_OLD "\x7f" "ELF FTPSRV OLD 1.15"
#define FTP_UNK "\x7f" "ELF FTPSRV SOMEBODY'S OWN BUILD"
#define FTP_NEW2 "\x7f" "ELF FTPSRV 1.18 FROM A PRESS"     /* the same length as FTP_NEW */
#define PB_FTP PB_DIR "/ftpsrv.elf"
#define GH_FTP GH_PAYLOAD_DIR "/ftpsrv.elf"

/* WHAT A1 SAYS IN THE MIDDLE OF A JOB: set as a hook just before p4_dlj_thread runs */
static const char *g_mid_doc;
static void mid_dump(void) { out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump(g_mid_doc); }

int main(void) {
    g_boot = (long long)time(NULL) - g_up;
    mkdir("/data", 0777);
    mkdir(SHOP_DATA_DIR, 0777);
    mkdir(PB_DIR, 0777);
    mkdir(GH_PAYLOAD_DIR, 0777);
    mkdir(TAKEN_DIR, 0777);
    mkdir(HB_DIR, 0777);
    mkdir(RAN_DIR, 0777);
    char sha_new[72], sha_old[72], sha_unk[72], s[72], v[160];
    const char *vf = "";
    put(SHOP_DATA_DIR "/src/new.elf", FTP_NEW, sizeof(FTP_NEW) - 1);
    put(SHOP_DATA_DIR "/src/old.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
    put(SHOP_DATA_DIR "/src/unk.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
    put(SHOP_DATA_DIR "/src/junk.elf", "PK\x03\x04 not an elf", 18);
    put(SHOP_DATA_DIR "/src/new2.elf", FTP_NEW2, sizeof(FTP_NEW2) - 1);
    sha_of(SHOP_DATA_DIR "/src/new.elf", sha_new);
    sha_of(SHOP_DATA_DIR "/src/old.elf", sha_old);
    sha_of(SHOP_DATA_DIR "/src/unk.elf", sha_unk);
    ck(!strcmp(sha_old, "@SHA_FTP_OLD@"), "the old build's sha is the one the test tables name");

    printf("== json_escape: well-formed UTF-8 only (RFC 3629), so a strict parser reads every reply ==\n");
    {
        char o[64];
        json_escape("v1.0-\xc3\xa9", o, sizeof(o));
        ck(!strcmp(o, "v1.0-\xc3\xa9"), "a two-byte character is kept");
        json_escape("a\xe0\x80\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "ab"), "an overlong form is dropped");
        json_escape("a\xed\xa0\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "ab"), "a surrogate is dropped");
        json_escape("a\xf4\x90\x80\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "ab"), "a code point above U+10FFFF is dropped");
        json_escape("a\xf5\x80\x80\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "ab"), "a lead byte F5 is dropped");
        json_escape("a\xf0\x9f\x98\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "a\xf0\x9f\x98\x80" "b"), "a four-byte character is kept");
    }

    printf("== the sha256 cache (A4): readers never hash, deciders do, and both remember ==\n");
    {
        put(PB_DIR "/a.elf", "\x7f" "ELF A", 5);
        char want[72];
        sha_of(PB_DIR "/a.elf", want);
        fp_sha(PB_DIR "/a.elf", s);
        ck(s[0] == 0, "a reader's first look is \"\" - nothing is hashed on the request thread");
        wait_worker();
        fp_sha(PB_DIR "/a.elf", s);
        ck(!strcmp(s, want), "...and the worker names it a moment later");
        ck(fp_pending() == 0 && fp_idle_once(), "...after which nothing is pending and the worker has been idle");
        ck(fp_sha_now(SHOP_DATA_DIR "/src/new.elf", s) == 0 && !strcmp(s, sha_new),
           "a decider hashes a miss at once");
        fp_persist();
        ck(has(SHACACHE_PATH, want) && has(SHACACHE_PATH, " " PB_DIR "/a.elf\n"),
           ".shacache holds <sha> <size> <mtime> <path> a line");
        cache_forget();
        fp_cache_load();
        fp_sha(PB_DIR "/a.elf", s);
        ck(!strcmp(s, want) && fp_pending() == 0, "read back at start, a file is named with no hashing");
        {
            long n = 0;
            char *d = slurp(SHACACHE_PATH, &n);
            char torn[2000];
            snprintf(torn, sizeof(torn), "%s%s 5 1 " PB_DIR "/torn.elf", d ? d : "", want);
            free(d);
            puts_(SHACACHE_PATH, torn);
            cache_forget();
            fp_cache_load();
            pthread_mutex_lock(&g_fp_lock);
            int found = fp_find_locked(PB_DIR "/torn.elf") != NULL;
            pthread_mutex_unlock(&g_fp_lock);
            ck(!found, "a last line a power cut tore off is not read as a record");
        }
        put(PB_DIR "/a.elf", "\x7f" "ELF A CHANGED", 13);
        fp_sha(PB_DIR "/a.elf", s);
        ck(s[0] == 0, "a file that changed size is a miss, never its old sha");
        wait_worker();
        unlink(PB_DIR "/a.elf");
    }

    printf("== the journal (B3): newest line wins, a torn line is not a record, the file is trimmed ==\n");
    {
        unlink(JOURNAL_PATH);
        ck(journal_add(sha_new, "ftpsrv", "pc", 100, "v1.0") == 0 &&
           journal_add(sha_new, "ftpsrv", "pc", 200, "v1.1") == 0, "two lines are written");
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "v1.1"), "the newer line names the bytes");
        {
            long n = 0;
            char *d = slurp(JOURNAL_PATH, &n);
            char t2[4000];
            snprintf(t2, sizeof(t2), "%s%s ftpsrv pc 300 v9.9-tor", d ? d : "", sha_new);
            free(d);
            puts_(JOURNAL_PATH, t2);
        }
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "v1.1"),
           "a line with no LF at its end (a power cut mid-append) names nothing");
        ck(journal_add(sha_old, "ftpsrv", "console", 400, "1.15-ng-stable") == 0, "the next append goes in");
        ck(!has(JOURNAL_PATH, "v9.9-tor") && journal_name(sha_old, v, sizeof(v)) &&
           !strcmp(v, "1.15-ng-stable"),
           "...after the torn line is CUT OFF: an LF after it would finish it into a record (PS5's rule)");
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "v1.1"),
           "...so those bytes are still named by their last whole line, not by the torn newest one");
        {
            long n2 = 0;
            char *d = slurp(JOURNAL_PATH, &n2);
            int lf = 0;
            for (long i = 0; d && i < n2; i++) if (d[i] == '\n') lf++;
            ck(d && n2 > 0 && d[n2 - 1] == '\n' && lf == 3 && !has(JOURNAL_PATH, ".part-"),
               "...the file is its three whole lines, rewritten through a .part");
            free(d);
        }
        {
            char tl[200], want[300];
            snprintf(tl, sizeof(tl), "%s ftpsrv pc 600 v-only-torn", sha_unk);
            puts_(JOURNAL_PATH, tl);
            ck(journal_add(sha_old, "ftpsrv", "console", 700, "1.15b") == 0, "a journal that is one torn line...");
            snprintf(want, sizeof(want), "%s ftpsrv console 700 1.15b\n", sha_old);
            ck(same_text(JOURNAL_PATH, want) && !journal_name(sha_unk, v, sizeof(v)),
               "...is replaced by the new line alone, and the torn one names nothing");
        }
        ck(journal_add(sha_old, "ftpsrv", "Not A Word", 500, "x") != 0, "a `by` that is not a word is refused");
        for (int i = 0; i < 420; i++) {
            char sh[72];
            snprintf(sh, sizeof(sh), "%064d", i);
            journal_add(sh, "bulk", "pc", 1000 + i, "b");
        }
        long n = 0;
        char *d = slurp(JOURNAL_PATH, &n);
        int lines = 0;
        for (long i = 0; d && i < n; i++) if (d[i] == '\n') lines++;
        free(d);
        char last[72], first[72];
        snprintf(last, sizeof(last), "%064d", 419);
        snprintf(first, sizeof(first), "%064d", 0);
        ck(lines <= 400 && lines >= 300 && journal_name(last, v, sizeof(v)) && !journal_name(first, v, sizeof(v)),
           "past 400 lines it is rewritten with the newest 300: the oldest gone, the newest kept");
        ck(!has(JOURNAL_PATH, ".part-"), "...through a .part that is gone afterwards");
        unlink(JOURNAL_PATH);
    }

    printf("== naming a copy by its bytes (A3): journal, note, known, bundle, legacy note ==\n");
    {
        unlink(JOURNAL_PATH);
        unlink(PB_DIR "/.ftpsrv.ver");
        pb_version_of("ftpsrv", "@SHA_FTP@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "1.16-ng-stable") && !strcmp(vf, "known"), "the bundle's bytes, by PAYLOAD_KNOWN first");
        pb_version_of("nanodns", "@SHA_DNS@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "0.4") && !strcmp(vf, "bundle"), "...and by the bundle row when KNOWN has none");
        char nt[400];
        pms_note_format(nt, sizeof(nt), "1.17", sha_new, "pc", 1, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        pb_version_of("ftpsrv", sha_new, 0, v, sizeof(v), &vf);
        ck(!strcmp(v, "1.17") && !strcmp(vf, "note"), "PB_DIR's note names the bytes its sha line names");
        journal_add(sha_new, "ftpsrv", "pc", 50, "1.17-journal");
        pb_version_of("ftpsrv", sha_new, 0, v, sizeof(v), &vf);
        ck(!strcmp(v, "1.17-journal") && !strcmp(vf, "journal"), "the journal answers before the note");
        unlink(JOURNAL_PATH);
        dl_take_note(PB_DIR, "ftpsrv.elf", "v7-legacy");
        pb_version_of("ftpsrv", sha_unk, 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "v7-legacy") && !strcmp(vf, "note1"), "a legacy note speaks for PB_DIR's own file");
        pb_version_of("ftpsrv", sha_unk, 0, v, sizeof(v), &vf);
        ck(!v[0] && !vf[0], "...and for no other copy while PB_DIR holds none of those bytes");
        put(PB_FTP, FTP_UNK, sizeof(FTP_UNK) - 1);
        ck(fp_sha_now(PB_FTP, s) == 0 && !strcmp(s, sha_unk), "(PB_DIR now holds them, and the cache knows it)");
        pb_version_of("ftpsrv", sha_unk, 0, v, sizeof(v), &vf);
        ck(!strcmp(v, "v7-legacy") && !strcmp(vf, "note1"),
           "...then GoldHEN's copy of the same bytes reads the same version (A3: one sha, one version)");
        pb_version_of("ftpsrv", "@SHA_DNS@", 0, v, sizeof(v), &vf);
        ck(!v[0] && !vf[0], "...and a copy of other bytes reads none from that note");
        unlink(PB_FTP);
        pb_version_of("ftpsrv", "@SHA_FTP@", 1, v, sizeof(v), &vf);
        ck(!strcmp(vf, "known"), "...and never over the bundle's own bytes");
        unlink(PB_DIR "/.ftpsrv.ver");
    }

    printf("== one primary GoldHEN copy per stem (A1.1) ==\n");
    {
        char prim[256];
        wipe(GH_PAYLOAD_DIR);
        put(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        gh_primary_name("ftpsrv", "fallback.elf", prim, sizeof(prim));
        ck(!strcmp(prim, "ftpsrv-ps4.elf"), "the one copy there is the primary");
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_FTP, 1500000100LL);
        gh_primary_name("ftpsrv", "fallback.elf", prim, sizeof(prim));
        ck(!strcmp(prim, "ftpsrv.elf"), "of two, the bundle's own name wins, however old");
        put(GH_PAYLOAD_DIR "/omnipad-ps5.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_PAYLOAD_DIR "/OmniPad-PS5-1.0.4.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_PAYLOAD_DIR "/omnipad-ps5.elf", 1500000200LL);
        set_mtime(GH_PAYLOAD_DIR "/OmniPad-PS5-1.0.4.elf", 1500000300LL);
        put(GH_PAYLOAD_DIR "/.omnipad.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_PAYLOAD_DIR "/omnipad.elf.part-1-2", FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_PAYLOAD_DIR "/omnipad.bin", FTP_OLD, sizeof(FTP_OLD) - 1);
        gh_primary_name("omnipad", "", prim, sizeof(prim));
        ck(!strcmp(prim, "OmniPad-PS5-1.0.4.elf"), "...else the newest, whatever the folder lists first");
        set_mtime(GH_PAYLOAD_DIR "/omnipad-ps5.elf", 1500000300LL);
        gh_primary_name("omnipad", "", prim, sizeof(prim));
        ck(!strcmp(prim, "OmniPad-PS5-1.0.4.elf"), "...and a tie goes to the first by name");
        gh_primary_name("nothing-here", "x.elf", prim, sizeof(prim));
        ck(!strcmp(prim, "x.elf"), "with none, the caller's name");
        wipe(GH_PAYLOAD_DIR);
        put(GH_PAYLOAD_DIR "/odd.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_PAYLOAD_DIR "/odd.elf", 100);           /* a PC reads this mtime back as -1 */
        gh_primary_name("odd", "", prim, sizeof(prim));
        ck(!strcmp(prim, "odd.elf"), "a copy whose mtime reads oddly is still the primary - never none");
        wipe(GH_PAYLOAD_DIR);
        static const char SHOP[] = "\x7f" "ELF shop var APP_VERSION=\"3.99.9\";";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", SHOP, sizeof(SHOP) - 1);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS5.elf", SHOP, sizeof(SHOP) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", 1500000900LL);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS5.elf", 1500000950LL);
        gh_primary_name("pkg-mutant-shop", "", prim, sizeof(prim));
        ck(!prim[0], "the PS5's builds of the shop share our stem, and are never our primary (C6)");
        put(GH_PAYLOAD_DIR "/pkg-mutant-shop-ps4-3.99.6.elf", SHOP, sizeof(SHOP) - 1);
        set_mtime(GH_PAYLOAD_DIR "/pkg-mutant-shop-ps4-3.99.6.elf", 1500000990LL);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", SHOP, sizeof(SHOP) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", 1500000100LL);
        gh_primary_name("pkg-mutant-shop", "", prim, sizeof(prim));
        ck(!strcmp(prim, "PKG-MUTANT-SHOP-PS4.elf"),
           "of our PS4 builds, the name GoldHEN's payloads.ini starts at boot, however old");
        unlink(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf");
        gh_primary_name("pkg-mutant-shop", "", prim, sizeof(prim));
        ck(!strcmp(prim, "pkg-mutant-shop-ps4-3.99.6.elf"), "...else the newest PS4 build");
        ck(p4_ours_ps4_name("PKG-MUTANT-SHOP-PS4.elf") && p4_ours_ps4_name("pkg-mutant-shop_ps4.elf") &&
           p4_ours_ps4_name("PKG-MUTANT-SHOP-PS4-3.99.6.elf") && !p4_ours_ps4_name("PKG-MUTANT-SHOP.elf") &&
           !p4_ours_ps4_name("PKG-MUTANT-SHOP-PS5.elf") && !p4_ours_ps4_name("pkg-mutant-shop-ps4x.elf") &&
           !p4_ours_ps4_name("PKG-MUTANT-SHOP-PS4-PS5.elf") && !p4_ours_ps4_name(""),
           "our PS4 build by its name: a [-_]ps4 word in any case, and no ps5 word");
        wipe(GH_PAYLOAD_DIR);
    }

    printf("== publishing into GoldHEN's folder (B4, G5.4) and the A5 inference ==\n");
    {
        int same = 0;
        pthread_mutex_lock(&g_stage_lock);
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/junk.elf", "zz.elf", NULL, &same) != 0 &&
           fsz(GH_PAYLOAD_DIR "/zz.elf") < 0, "a source that is not an ELF is never published as one");
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/new.elf", "zz.elf", NULL, &same) == 0 && !same &&
           fsz(GH_PAYLOAD_DIR "/zz.elf") == (long long)(sizeof(FTP_NEW) - 1), "an ELF is copied in");
        set_mtime(GH_PAYLOAD_DIR "/zz.elf", 1500012345LL);
        cache_forget();
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/new.elf", "zz.elf", NULL, &same) == 0 && same &&
           fmt_(GH_PAYLOAD_DIR "/zz.elf") == 1500012345LL, "the same bytes, by sha: nothing is written");
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/old.elf", "zz.elf", sha_unk, &same) != 0 &&
           has(GH_PAYLOAD_DIR "/zz.elf", "1.17 FROM A PRESS"),
           "bytes that are not the sha asked for: refused, and the old copy stays whole");
        ck(sizeof(FTP_NEW2) == sizeof(FTP_NEW) && fsz(GH_PAYLOAD_DIR "/zz.elf") == (long long)(sizeof(FTP_NEW2) - 1),
           "(the next build is the same length as the copy there)");
        set_mtime(GH_PAYLOAD_DIR "/zz.elf", 1500012345LL);
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/new2.elf", "zz.elf", NULL, &same) == 0 && !same &&
           has(GH_PAYLOAD_DIR "/zz.elf", "1.18 FROM A PRESS"),
           "a new build of the SAME LENGTH replaces the old one: the sha decides, never the size (B4)");
        pthread_mutex_unlock(&g_stage_lock);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/new.elf", "PKG-MUTANT-SHOP.elf", NULL, "pkg-mutant-shop",
                               P4_PUB_NO_INFER) != 0 &&
           has(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", "OLD 1.15") && fsz(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf") < 0,
           "the PS5's build of the shop is never published over the copy GoldHEN starts at boot");
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/new.elf", "PKG-MUTANT-SHOP-PS4.elf", NULL, "pkg-mutant-shop",
                               P4_PUB_NO_INFER) == 0 && has(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", "1.17"),
           "...the PS4's build is");
        unlink(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf");
        {
            DIR *d = opendir(GH_PAYLOAD_DIR);
            struct dirent *e;
            int parts = 0;
            while (d && (e = readdir(d))) if (strstr(e->d_name, ".part")) parts++;
            if (d) closedir(d);
            ck(parts == 0, "...and no .part is left behind");
        }
        /* nanodns runs (its UDP port is taken), GoldHEN's copy predates this boot, no ran record */
        wipe(RAN_DIR);
        g_nudp = 1; g_udp[0] = 53;
        put(GH_PAYLOAD_DIR "/nanodns.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_PAYLOAD_DIR "/nanodns.elf", g_boot - 600);
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/new.elf", "nanodns-ps4.elf", NULL, "nanodns", 0) == 0,
           "a running payload's copy is replaced");
        pms_ran r;
        ck(ran_read("nanodns", &r) && !strcmp(r.sha, sha_old) && !strcmp(r.by, "autoload"),
           "...after a ran record for the copy it RAN (by=autoload), so A7.2 still names it");
        ck(has(GH_PAYLOAD_DIR "/nanodns.elf", "1.17") && fsz(GH_PAYLOAD_DIR "/nanodns-ps4.elf") < 0,
           "...into its primary copy - the page's name makes no second file");
        put(GH_PAYLOAD_DIR "/nanodns.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        set_mtime(GH_PAYLOAD_DIR "/nanodns.elf", g_boot - 600);
        p4_publish_keep_ran(SHOP_DATA_DIR "/src/old.elf", "nanodns.elf", NULL, "nanodns", 0);
        ck(ran_read("nanodns", &r) && !strcmp(r.sha, sha_old),
           "a ran record of this boot is not overwritten by a guess");
        wipe(RAN_DIR);
        put(GH_PAYLOAD_DIR "/nanodns.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        set_mtime(GH_PAYLOAD_DIR "/nanodns.elf", g_boot - 600);
        p4_publish_keep_ran(SHOP_DATA_DIR "/src/old.elf", "nanodns.elf", NULL, "nanodns", P4_PUB_NO_INFER);
        ck(!ran_read("nanodns", &r), "P4_PUB_NO_INFER writes no record");
        put(GH_PAYLOAD_DIR "/nanodns.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        p4_publish_keep_ran(SHOP_DATA_DIR "/src/old.elf", "nanodns.elf", NULL, "nanodns", 0);
        ck(!ran_read("nanodns", &r), "...nor does a copy written during this boot (it is not what ran)");
        g_nudp = 0;
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
    }

    printf("== ran records (A5) and the PS4's live rule (A1) ==\n");
    {
        pms_ran r;
        ck(ran_write("ftpsrv", sha_new, PB_FTP, "run") == 0 && ran_read("ftpsrv", &r) &&
           !strcmp(r.by, "run") && r.boot == g_boot, "a ran record is written and read whole");
        ck(ran_write("ftpsrv", sha_new, PB_FTP, "robot") != 0, "a `by` A5 does not know is refused");
        ck(ran_write("../x", sha_new, PB_FTP, "run") != 0 && ran_write(".x", sha_new, PB_FTP, "run") != 0,
           "a stem that could be a path is refused");
        puts_(RAN_DIR "/torn", "sha=0000\npath=/data/x\n");
        ck(!ran_read("torn", &r), "a torn record is not a record");
        ck(p4_stem_running("ftpsrv") == 1, "ftpsrv, port 2121, with a ran record of this boot: running");
        char rec[800];
        snprintf(rec, sizeof(rec), "sha=%s\npath=/data/x.elf\nboot=%lld\nup=10\nat=1\nby=run\n", sha_new,
                 g_boot - 500);
        puts_(RAN_DIR "/ftpsrv", rec);
        ck(p4_stem_running("ftpsrv") == 0,
           "...a record from another boot: not running - GoldHEN's FTP answering 2121 proves nothing");
        g_nopen = 1; g_open[0] = 2121;
        ck(p4_stem_running("ftpsrv") == 0, "...however loudly the port answers");
        g_nopen = 0;
        snprintf(rec, sizeof(rec), "sha=%s\npath=/data/x.elf\nboot=%lld\nup=10\nat=1\nby=run\n", sha_new,
                 g_boot + 100);
        puts_(RAN_DIR "/ftpsrv", rec);
        ck(p4_stem_running("ftpsrv") == 1, "a boot mark 100 s off is this boot (the clock moved)");
        ck(p4_stem_running("nanodns") == 0, "nanodns with its UDP port free: not running");
        g_nudp = 1; g_udp[0] = 53;
        ck(p4_stem_running("nanodns") == 1, "...and with it taken: running");
        g_nudp = 0;
        ck(p4_stem_running("ps4mount") == -1, "a stem this build does not carry: unknown, never \"stopped\"");
        wipe(RAN_DIR);
    }

    printf("== the boot keep rule (B4), pb_mirror and step 3 ==\n");
    {
        char nt[400];
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(JOURNAL_PATH);
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16") && has(PB_DIR "/.ftpsrv.ver", "1.16-ng-stable\n@SHA_FTP@\nby=bundle"),
           "no file: the bundle, noted by=bundle with its sha");
        ck(has(GH_FTP, "BUNDLED BUILD 1.16"), "pb_mirror fills an empty GoldHEN folder");
        /* a press delivered a newer build: kept, note untouched */
        put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        pms_note_format(nt, sizeof(nt), "1.17", sha_new, "pc", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        pb_deploy_all();
        ck(has(PB_FTP, "1.17 FROM A PRESS") && same_text(PB_DIR "/.ftpsrv.ver", nt),
           "a newer build a press delivered survives the boot, its note untouched");
        ck(has(GH_FTP, "1.17 FROM A PRESS"),
           "...and the older GoldHEN copy is brought up to it (step 3, bytes a press delivered)");
        /* a press delivered something older than the bundle: the bundle comes back */
        put(PB_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        pms_note_format(nt, sizeof(nt), "1.15-ng-stable", sha_old, "pc", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        wipe(GH_PAYLOAD_DIR);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16") && has(PB_DIR "/.ftpsrv.ver", "by=bundle"),
           "an older named file gets the bundle");
        ck(has(GH_FTP, "OLD 1.15"),
           "...and a copy the boot wrote never changes GoldHEN's (H31: no upgrade nobody pressed for)");
        /* GoldHEN holds a newer named build and PB_DIR has nothing: adopted */
        wipe(PB_DIR);
        put(GH_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        journal_add(sha_new, "ftpsrv", "pc", 9, "1.17");
        pb_deploy_all();
        ck(has(PB_FTP, "1.17 FROM A PRESS") && has(PB_DIR "/.ftpsrv.ver", "by=slot"),
           "no file and a newer named GoldHEN copy: adopted, noted by=slot");
        /* a GoldHEN copy that is no ELF is never adopted, even named newer: the bundle instead */
        wipe(PB_DIR);
        unlink(JOURNAL_PATH);
        put(GH_FTP, "PK\x03\x04 junk", 9);
        {
            char js[72];
            sha_of(GH_FTP, js);
            journal_add(js, "ftpsrv", "pc", 9, "9.9");
        }
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16") && has(PB_DIR "/.ftpsrv.ver", "by=bundle"),
           "a GoldHEN copy that is not an ELF is never adopted, however it is named - the bundle instead");
        unlink(JOURNAL_PATH);
        /* pb_mirror is create-only by stem */
        wipe(GH_PAYLOAD_DIR);
        put(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        pb_deploy_all();
        ck(fsz(GH_FTP) < 0 && has(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", "SOMEBODY"),
           "pb_mirror makes no second file beside the owner's own copy, and leaves it alone");
        /* a hand-copied file nobody delivered gets the bundle */
        put(PB_FTP, FTP_UNK, sizeof(FTP_UNK) - 1);
        unlink(PB_DIR "/.ftpsrv.ver");
        wipe(GH_PAYLOAD_DIR);
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16"), "an unknown file nobody delivered gets the bundle");
        /* the same unknown bytes delivered by a phone (empty tag): kept */
        put(PB_FTP, FTP_UNK, sizeof(FTP_UNK) - 1);
        pms_note_format(nt, sizeof(nt), "", sha_unk, "phone", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        pb_deploy_all();
        ck(has(PB_FTP, "SOMEBODY") && same_text(PB_DIR "/.ftpsrv.ver", nt),
           "...and kept when a phone's note names them, tag or no tag");
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); unlink(JOURNAL_PATH);
    }

    printf("== what a power cut left (G5.5) ==\n");
    {
        char line[200];
        snprintf(line, sizeof(line), "%s ftpsrv pc 5 v-recovered\n", sha_new);
        unlink(JOURNAL_PATH);
        puts_(PB_DIR "/.known.part-11-1", line);
        set_mtime(PB_DIR "/.known.part-11-1", g_boot - 1000);
        puts_(PB_DIR "/.known.part-11-2", "torn");
        set_mtime(PB_DIR "/.known.part-11-2", g_boot - 900);
        puts_(PB_DIR "/ftpsrv.elf.part-11-3", "half a copy");
        set_mtime(PB_DIR "/ftpsrv.elf.part-11-3", g_boot - 1000);
        puts_(PB_DIR "/ftpsrv.elf.part-99-4", "a copy being written right now");
        char rec[800];
        snprintf(rec, sizeof(rec), "sha=%s\npath=/data/x.elf\nboot=1\nup=1\nat=1\nby=run\n", sha_new);
        puts_(RAN_DIR "/ftpsrv.part-11-5", rec);
        set_mtime(RAN_DIR "/ftpsrv.part-11-5", g_boot - 1000);
        puts_(RAN_DIR "/nanodns.part-11-6", "sha=12\n");
        set_mtime(RAN_DIR "/nanodns.part-11-6", g_boot - 1000);
        puts_(GH_PAYLOAD_DIR "/x.elf.part-11-7", "half");
        set_mtime(GH_PAYLOAD_DIR "/x.elf.part-11-7", g_boot - 1000);
        p4_persist_recover();
        ck(same_text(JOURNAL_PATH, line), "a missing journal is put back from its newest WHOLE .part");
        ck(fsz(PB_DIR "/.known.part-11-1") < 0 && fsz(PB_DIR "/.known.part-11-2") < 0,
           "...and the other .part files of it are removed");
        ck(fsz(PB_DIR "/ftpsrv.elf.part-11-3") < 0 && fsz(GH_PAYLOAD_DIR "/x.elf.part-11-7") < 0,
           "a copy a cut left in PB_DIR or GoldHEN's folder is removed");
        ck(fsz(PB_DIR "/ftpsrv.elf.part-99-4") > 0,
           "...but never one from this boot - the instance being replaced may still be writing it");
        pms_ran r;
        ck(ran_read("ftpsrv", &r) && fsz(RAN_DIR "/ftpsrv.part-11-5") < 0, "a whole ran record is put back");
        ck(fsz(RAN_DIR "/nanodns") < 0 && fsz(RAN_DIR "/nanodns.part-11-6") < 0,
           "...a torn one is not, and is removed");
        wipe(PB_DIR); wipe(RAN_DIR); wipe(GH_PAYLOAD_DIR); unlink(JOURNAL_PATH);
    }

    printf("== /api/payloads (A1): the document, its signatures and ?sig= ==\n");
    {
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); wipe(TAKEN_DIR); wipe(HB_DIR);
        cache_forget();
        put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        char nt[400];
        pms_note_format(nt, sizeof(nt), "1.17", sha_new, "pc", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        put(PB_DIR "/nanodns.elf", tb_dns, sizeof(tb_dns) - 1);
        put(PB_DIR "/ps4mount.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", FTP_NEW, sizeof(FTP_NEW) - 1);
        static const char OURS[] = "\x7f" "ELF ... var APP_VERSION=\"3.99.9\"; ...";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", OURS, sizeof(OURS) - 1);
        put(GH_PAYLOAD_DIR "/thing.bin", "BIN", 3);
        ran_write("ftpsrv", sha_new, PB_FTP, "run");
        /* a package with its title id in the header, and its note */
        unsigned char pk[0x100];
        memset(pk, 0, sizeof(pk));
        pk[0] = 0x7F; pk[1] = 'C'; pk[2] = 'N'; pk[3] = 'T';
        memcpy(pk + 0x40, "UP0001-CUSA12345_00-ABCDEFGHIJKLMNOP", 36);
        put(HB_DIR "/app.pkg", pk, sizeof(pk));
        pms_note_format(nt, sizeof(nt), "v2.0", sha_old, "console", 7, NULL, NULL);
        dl_take_note(HB_DIR, "app.pkg", nt);
        pms_note_format(nt, sizeof(nt), "v2.0", sha_old, "pc", 7, NULL, NULL);
        dl_take_note(TAKEN_DIR, "cusa12345", nt);
        put("/user/app/CUSA12345/app.pkg", "APPBYTES", 8);
        put("/user/app/CUSA99999/app.pkg", "APPBYTES", 8);
        put("/mnt/usb1/user/app/CUSA12345/app.pkg", "APPBYTES", 8);   /* the same title, twice */
        g_nopen = 1; g_open[0] = 8770;
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads?ports=8770,9090,2121,abc,8770,1337&tids=cusa12345,BAD");
        dump("payloads1");
        wait_worker();
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads?ports=8770,9090,2121,abc,8770,1337&tids=cusa12345,BAD");
        dump("payloads2");
        const char *sg = strstr(out_body(), "\"sig\":\"");
        char want[80] = {0};
        if (sg) snprintf(want, sizeof(want), "%.16s", sg + 7);
        char q[200];
        snprintf(q, sizeof(q), "/api/payloads?ports=8770,9090,2121,abc,8770,1337&tids=cusa12345,BAD&sig=%s", want);
        out_reset();
        p4_payloads_route(SOCK, q);
        dump("payloads3");
        ck(g_9090 == 0, "9090 was never dialled");
        /* six hundred packages: the list stops at a whole entry and says so */
        mkdir("/mnt", 0777);
        mkdir("/mnt/usb0", 0777);
        for (int i = 0; i < 600; i++) {
            char p[200];
            snprintf(p, sizeof(p), "/mnt/usb0/a-package-with-a-long-name-for-the-list-%04d.pkg", i);
            put(p, pk, sizeof(pk));
        }
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads");
        ck(!strstr(out_body(), "a-package-with-a-long-name"),
           "within the A2 signature's 3 s memo a new drive's packages are not read yet (stats once per 3 s)");
        g_ms += 3500;
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads");
        dump("payloads_big");
        wipe("/mnt/usb0");
        g_nopen = 0;
    }

    printf("== gh[] with more copies than the list holds (A1, G5.1): its last whole entry, primaries first ==\n");
    {
        wipe(GH_PAYLOAD_DIR);
        char p[300], prim[256];
        for (int i = 0; i < 60; i++) {
            snprintf(p, sizeof(p), GH_PAYLOAD_DIR "/a%02d.elf", i);
            put(p, FTP_OLD, sizeof(FTP_OLD) - 1);
            set_mtime(p, 1500000500LL);
        }
        for (int i = 0; i < 2; i++) {                    /* two older second copies */
            snprintf(p, sizeof(p), GH_PAYLOAD_DIR "/a%02d_1.0.elf", i);
            put(p, FTP_OLD, sizeof(FTP_OLD) - 1);
            set_mtime(p, 1500000000LL);
        }
        put(GH_PAYLOAD_DIR "/zeta.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_PAYLOAD_DIR "/zeta.elf", 1500000100LL);
        put(GH_PAYLOAD_DIR "/zeta_9.elf", FTP_NEW, sizeof(FTP_NEW) - 1);
        set_mtime(GH_PAYLOAD_DIR "/zeta_9.elf", 1500000900LL);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", FTP_OLD, sizeof(FTP_OLD) - 1);   /* the PS5's build */
        wait_worker();
        g_log_n = 0;
        g_log[0] = 0;
        pl_gen_bump();
        g_ms += 3500;
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads");
        dump("payloads_gh65");
        int said = 0;
        for (const char *q = g_log; (q = strstr(q, "reply list gh truncated")) != NULL; q++) said++;
        ck(said == 1, "65 copies: one log line says the list was cut (G5.1)");
        gh_primary_name("zeta", "", prim, sizeof(prim));
        ck(!strcmp(prim, "zeta_9.elf"), "(the writers' primary for zeta is its newest copy)");
        /* THE WORKER IS STILL NAMING THOSE 65 COPIES. Each sha it records bumps g_pl_gen, which is
           exactly what the next section's "the memo answers" must not see. */
        wait_worker();
        wipe(GH_PAYLOAD_DIR);
        pl_gen_bump();
        g_ms += 3500;
    }

    printf("== the A2 signature: stats only, memoised 3 s, a write moves it at once ==\n");
    {
        wait_worker();                  /* no writer may bump the generation while the memo is asked */
        char a[20], b[20], c[20];
        p4_payloads_sig(a);
        put(PB_DIR "/ps4mount.elf", FTP_NEW, sizeof(FTP_NEW) - 1);
        p4_payloads_sig(b);
        ck(!strcmp(a, b), "within 3 s and with no writer, the memo answers");
        g_ms += 3500;
        p4_payloads_sig(c);
        ck(strcmp(b, c) != 0, "...after 3 s a changed payload moves it");
        p4_payloads_sig(a);
        pl_gen_bump();
        p4_payloads_sig(b);
        ck(strcmp(a, b) != 0, "a writer's bump moves it without waiting");
        g_ms += 3500;
        p4_payloads_sig(a);
        put(HB_DIR "/growing.pkg", "ab", 2);
        g_ms += 3500;
        p4_payloads_sig(b);
        put(HB_DIR "/growing.pkg", "abcdef", 6);
        g_ms += 3500;
        p4_payloads_sig(c);
        ck(strcmp(a, b) != 0 && !strcmp(b, c),
           "a package still being written moves it once when it appears, not as it grows");
        set_mtime(HB_DIR "/growing.pkg", (long long)time(NULL) - 60);
        g_ms += 3500;
        p4_payloads_sig(a);
        ck(strcmp(a, c) != 0, "...and once more when it has settled");
        unlink(HB_DIR "/growing.pkg");
    }

    printf("== a console-lane download (D2, B2): steps, note, journal, GoldHEN's one copy ==\n");
    {
        wipe(GH_PAYLOAD_DIR);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        ran_write("ftpsrv", sha_new, PB_FTP, "run");                 /* it runs */
        unlink(PB_DIR "/ftpsrv.elf");
        pthread_mutex_lock(&g_dlj_lock);
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 7;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        snprintf(g_dlj.platform, sizeof(g_dlj.platform), "PS4");
        snprintf(g_dlj.title, sizeof(g_dlj.title), "FTP server");
        snprintf(g_dlj.name, sizeof(g_dlj.name), "ftpsrv.elf");
        snprintf(g_dlj.path, sizeof(g_dlj.path), "test:%s", SHOP_DATA_DIR "/src/new.elf");
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", PB_FTP);
        snprintf(g_dlj.digest, sizeof(g_dlj.digest), "%s", sha_new);
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "1.17");
        snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "ftpsrv-ps4.elf");
        g_dlj.apply = 1;
        g_dlj.want_restart = 1;
        p4_job_step_in(&g_dlj, "download", "", "doing", "");
        pthread_mutex_unlock(&g_dlj_lock);
        p4_dlj_thread(NULL);
        ck(has(PB_DIR "/.ftpsrv.ver", "1.17\n") && has(PB_DIR "/.ftpsrv.ver", sha_new) &&
           has(PB_DIR "/.ftpsrv.ver", "by=console"), "the note beside it: tag, sha, by=console");
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "1.17"), "...and the journal names the bytes");
        ck(has(GH_FTP, "1.17 FROM A PRESS") && fsz(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf") < 0,
           "GoldHEN's primary copy is replaced - no ftpsrv-ps4.elf beside ftpsrv.elf");
        ck(!strcmp(g_dlj.outcome, "staged") && !strcmp(g_dlj.restart, "unsupported") &&
           !strcmp(g_dlj.next, "restart-console") && !strcmp(g_dlj.staged_how, "idle"),
           "staged, the restart this console cannot do said so, and the restart that switches it named");
        out_reset(); p4_queue_route(SOCK); dump("queue1");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_job");
        out_reset(); p4_dlstatus_route(SOCK); dump("dlstatus1");
        long long n = 0;
        ck(p4_queue_row_of("/api/queue/console-dl-7/cancel", &n) == 1 && n == 7, "console-dl-7 names the job");
        ck(p4_queue_row_of("/api/queue/console-local/cancel", &n) == 0, "console-local names the install slot");
        ck(p4_queue_row_of("/api/queue//cancel", &n) < 0 && p4_queue_row_of("/api/queue/cancel", &n) < 0 &&
           p4_queue_row_of("/api/queue/console-dl-x/cancel", &n) < 0 &&
           p4_queue_row_of("/api/queue/console-dl-0/cancel", &n) < 0,
           "an empty, odd or zero id names no row - never the install slot");
        out_reset(); p4_queue_dl_verb(SOCK, "cancel", 8);
        ck(strstr(g_out, "409") && strstr(g_out, "not_current_job"), "a X on another job's row cancels nothing");
        out_reset(); p4_queue_dl_verb(SOCK, "retry", 7);
        ck(strstr(g_out, "A download is started again from its tile") != NULL, "Retry is refused in words");
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 7);
        ck(strstr(g_out, "\"dismissed\":true") != NULL, "Dismiss hides the row");
        out_reset(); p4_queue_route(SOCK); dump("queue2");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_dismissed");
        g_dlj_dismissed = 0;
        /* an archive holding a package: the release note beside what it held */
        put(HB_DIR "/rel.zip", "PK", 2);
        char zsha[72];
        sha_of(HB_DIR "/rel.zip", zsha);
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj_prev = g_dlj;
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 8;
        g_dlj.active = 1;
        snprintf(g_dlj.item, sizeof(g_dlj.item), "rarch");
        snprintf(g_dlj.path, sizeof(g_dlj.path), "test:%s", HB_DIR "/rel.zip");
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", HB_DIR "/dl.zip");
        snprintf(g_dlj.digest, sizeof(g_dlj.digest), "%s", zsha);
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "rarch-v1.22.2-15");
        g_dlj.archive = 1;
        pthread_mutex_unlock(&g_dlj_lock);
        g_mid_doc = "payloads_unpacking";             /* A1 while it is still unpacking */
        g_ar_hook = mid_dump;
        p4_dlj_thread(NULL);
        {
            char tg[160];
            dl_taken_version(HB_DIR, "inner.pkg", tg, sizeof(tg));
            ck(!strcmp(tg, "rarch-v1.22.2-15") && has(HB_DIR "/.inner.pkg.ver", zsha),
               "an archive's package carries the release note beside IT (B2), with the archive's sha");
        }
        ck(fsz(HB_DIR "/dl.zip") < 0 && fsz(HB_DIR "/.dl.zip.ver") < 0 &&
           !strcmp(g_dlj.path + strlen(g_dlj.path) - 9, "inner.pkg") && !strcmp(g_dlj.outcome, "downloaded"),
           "...the archive is gone, no note was left for it, and the job's path is the package");
        unlink(HB_DIR "/rel.zip");
        unlink(HB_DIR "/inner.pkg");
        unlink(HB_DIR "/.inner.pkg.ver");
    }

    printf("== the console-dl row's word, its ending and its dismiss (CONTRACT 0.7) ==\n");
    {
        static p4_dlj_t keep_cur, keep_prev;
        char s1[20], s2[20], s3[20], s4[20], u2[20], u3[20];
        pthread_mutex_lock(&g_dlj_lock);
        keep_cur = g_dlj;
        keep_prev = g_dlj_prev;
        int keep_dis = g_dlj_dismissed;
        /* a download the owner canceled: it ends "idle" here, and A1 says the PS5's word */
        memset(&g_dlj_prev, 0, sizeof(g_dlj_prev));
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj_dismissed = 0;
        g_dlj.id = 20;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "1.18");
        snprintf(g_dlj.path, sizeof(g_dlj.path), "cancel:");
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", PB_DIR "/canceled.elf");
        snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "ftpsrv-ps4.elf");
        g_dlj.apply = 1;
        p4_job_step_in(&g_dlj, "download", "", "doing", "");
        pthread_mutex_unlock(&g_dlj_lock);
        p4_dlj_thread(NULL);
        ck(!strcmp(g_dlj.state, "idle") && !g_dlj.active && g_dlj.ended > 0 && fsz(PB_DIR "/canceled.elf") < 0,
           "(a canceled download ends idle on this console and leaves nothing behind)");
        {
            /* ITS STEP SAYS "Canceled", as the PS5's dl_worker says it, never the failure sentence:
               the owner's own X is not a download that did not finish */
            int k = -1;
            for (int i = 0; i < g_dlj.nsteps; i++) if (!strcmp(g_dlj.steps[i].k, "download")) k = i;
            ck(k >= 0 && !strcmp(g_dlj.steps[k].state, "error") && !strcmp(g_dlj.steps[k].msg, "Canceled") &&
               !g_dlj.outcome[0],
               "...its download step says Canceled, as the PS5's does, and the job has no outcome");
        }
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_cancel");
        out_reset(); p4_queue_route(SOCK); dump("queue_cancel");
        out_reset(); p4_dlstatus_route(SOCK);
        ck(strstr(g_out, "\"state\":\"idle\"") != NULL,
           "...and /api/download/status keeps that word, which the page's job watch reads");

        /* A DOWNLOAD THAT FAILED: A1's `err` is this console's own sentence and `n` the file it was
           landing under, as the PS5 sends them (CONTRACT 0.7.1) - here bytes that are not the
           release's (a digest of zeros) */
        pthread_mutex_lock(&g_dlj_lock);
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 19;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        snprintf(g_dlj.name, sizeof(g_dlj.name), "ftpsrv-bad.elf");
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "1.19");
        snprintf(g_dlj.path, sizeof(g_dlj.path), "test:%s", SHOP_DATA_DIR "/src/new.elf");
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", PB_DIR "/ftpsrv-bad.elf");
        memset(g_dlj.digest, '0', 64);
        snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "ftpsrv-ps4.elf");
        g_dlj.apply = 1;
        p4_job_step_in(&g_dlj, "download", "", "doing", "");
        pthread_mutex_unlock(&g_dlj_lock);
        g_mid_doc = "payloads_running";               /* A1 while the same job is still downloading */
        g_dl_hook = mid_dump;
        p4_dlj_thread(NULL);
        ck(!strcmp(g_dlj.state, "error") && !g_dlj.active && g_dlj.ended > 0 && fsz(PB_DIR "/ftpsrv-bad.elf") < 0,
           "(a download that is not the release's bytes ends in error on this console and is not kept)");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_error");

        /* A DOWNLOAD THE TRANSPORT GAVE UP ON reads plain in every Queue, as the PS5's (dl_worker): its
           raw words go to the log, whole, and the brackets of its sentence get them made plain. The
           first three are worded as github_lane.h's https_download worded them before 3.99.5, the
           fourth as the PS5's transport does, and the last as the lane words a failed step now - a
           sentence, which is kept whole. */
        {
            static const char *const RAW[5][2] = {
                { "send=0x8095f006", "payloads_fail_code" },
                { "the connection dropped at 1234 bytes (0x80431234)", "payloads_fail_drop" },
                { "open=0x2", "payloads_fail_open" },
                { "cannot write /mnt/usb0/homebrews/ftpsrv-fail.elf.part", "payloads_fail_path" },
                { "this console could not open a connection to that site - try again in a moment",
                  "payloads_fail_words" },
            };
            for (int f = 0; f < 5; f++) {
                pthread_mutex_lock(&g_dlj_lock);
                memset(&g_dlj, 0, sizeof(g_dlj));
                g_dlj.id = 30 + f;
                g_dlj.active = 1;
                snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
                snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
                snprintf(g_dlj.title, sizeof(g_dlj.title), "FTP server");
                snprintf(g_dlj.name, sizeof(g_dlj.name), "ftpsrv-fail.elf");
                snprintf(g_dlj.tag, sizeof(g_dlj.tag), "1.19");
                snprintf(g_dlj.path, sizeof(g_dlj.path), "fail:%s", RAW[f][0]);
                snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", PB_DIR "/ftpsrv-fail.elf");
                snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "ftpsrv-ps4.elf");
                g_dlj.apply = 1;
                p4_job_step_in(&g_dlj, "download", "", "doing", "");
                pthread_mutex_unlock(&g_dlj_lock);
                pthread_mutex_lock(&g_log_lock);
                g_log_n = 0;
                g_log[0] = 0;
                pthread_mutex_unlock(&g_log_lock);
                p4_dlj_thread(NULL);
                char said[200];
                snprintf(said, sizeof(said), "fetch: the download did not finish: %s\n", RAW[f][0]);
                pthread_mutex_lock(&g_log_lock);
                int logged = strstr(g_log, said) != NULL;
                pthread_mutex_unlock(&g_log_lock);
                ck(!strcmp(g_dlj.state, "error") && !g_dlj.active && fsz(PB_DIR "/ftpsrv-fail.elf") < 0 && logged,
                   f == 0 ? "a download the transport gave up on ends in error, keeps nothing, and logs the "
                            "transport's raw words whole"
                          : "...and so does each other way the transport words a failure");
                out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump(RAW[f][1]);
                if (f == 0) { out_reset(); p4_queue_route(SOCK); dump("queue_fail_code"); }
            }
        }

        /* HOW IT ENDED MOVES THE REPAINT SIGNAL. Each change below alone: a step's state in place
           (its words stay "", or the words, which sig also folds, would move it with the state left
           out of the fold - a plain dlj_step("download", "done", "") changes the state only), the
           thread letting go (a cancel's word and outcome are the same before and after, and an
           install running beside it keeps `busy` at 1), the outcome and `next` of a job whose word
           is already "done". The worker settles first, so nothing else moves between two answers. */
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        wait_worker();
        pthread_mutex_lock(&g_job_lock);
        g_job.active = 1;
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        pthread_mutex_unlock(&g_job_lock);
        pthread_mutex_lock(&g_dlj_lock);
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 21;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "idle");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        g_dlj.done = g_dlj.total = 10;
        p4_job_step_in(&g_dlj, "download", "", "doing", "");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s1, sizeof(s1));
        pthread_mutex_lock(&g_dlj_lock);
        int nst0 = g_dlj.nsteps;
        p4_job_step_in(&g_dlj, "download", "", "error", "");
        int same0 = nst0 == 1 && g_dlj.nsteps == 1 && !strcmp(g_dlj.steps[0].k, "download") &&
                    !strcmp(g_dlj.steps[0].state, "error") && !g_dlj.steps[0].msg[0];
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s2, sizeof(s2));
        ck(same0 && s1[0] && s2[0] && strcmp(s1, s2),
           "a step's state changed in place - no step added, no word changed - moves the repaint signal");
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj.active = 0;
        g_dlj.ended = (long long)time(NULL);
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s3, sizeof(s3));
        ck(s3[0] && strcmp(s2, s3) && strstr(g_out, "\"busy\":1,"),
           "...and so does the thread letting go, with the word, the outcome and `busy` unchanged");
        pthread_mutex_lock(&g_job_lock);
        memset(&g_job, 0, sizeof(g_job));
        pthread_mutex_unlock(&g_job_lock);
        pthread_mutex_lock(&g_dlj_lock);
        snprintf(g_dlj.state, sizeof(g_dlj.state), "done");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s4, sizeof(s4));
        out_str("usig", u2, sizeof(u2));
        pthread_mutex_lock(&g_dlj_lock);
        snprintf(g_dlj.outcome, sizeof(g_dlj.outcome), "staged");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s1, sizeof(s1));
        ck(s1[0] && strcmp(s4, s1), "...and the outcome a job was given as it ended");
        pthread_mutex_lock(&g_dlj_lock);
        snprintf(g_dlj.next, sizeof(g_dlj.next), "restart-console");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s2, sizeof(s2));
        out_str("usig", u3, sizeof(u3));
        ck(s2[0] && strcmp(s1, s2), "...and what is left to do (`next`)");
        ck(!strcmp(u2, u3), "...none of which is the update check's (usig stays)");
        /* A STEP GIVEN NEW WORDS IN PLACE - the same step, the same state, no step added - as a second
           partner posted through POST /api/payloads/step gives it: every ?sig= reader, every PC
           mirroring the job, must see the new words. The PS5 folds them too. */
        pthread_mutex_lock(&g_dlj_lock);
        p4_job_step_in(&g_dlj, "partners", "PS5", "done", "RetroArch cores 1.22.0 are on the PS5");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s3, sizeof(s3));
        out_str("usig", u2, sizeof(u2));
        pthread_mutex_lock(&g_dlj_lock);
        int nst = g_dlj.nsteps;
        p4_job_step_in(&g_dlj, "partners", "PS5", "done", "RetroArch cores 1.22.2 are on the PS5");
        int same = g_dlj.nsteps == nst;
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s4, sizeof(s4));
        out_str("usig", u3, sizeof(u3));
        ck(same && s3[0] && s4[0] && strcmp(s3, s4),
           "a step given new words in place - the same step and state, no step added - moves the repaint signal");
        ck(same && u2[0] && !strcmp(u2, u3), "...and leaves the update check's (usig) as it was");

        /* A RUNNING JOB'S DISMISS IS KEPT, and its row and A1's job stay until it stops */
        pthread_mutex_lock(&g_dlj_lock);
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 22;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 22);
        ck(strstr(g_out, "\"dismissed\":true") && g_dlj_dismissed == 22, "a dismiss of a running download is answered and kept");
        out_reset(); p4_queue_route(SOCK);
        ck(strstr(g_out, "\"id\":\"console-dl-22\"") != NULL,
           "...but its row stays while it runs - no window loses a download that is still going");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":{\"id\":22,") != NULL, "...and so does A1's job, so every PC goes on mirroring it");
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj.active = 0;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "done");
        g_dlj.ended = (long long)time(NULL);
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_queue_route(SOCK);
        ck(!strstr(g_out, "console-dl-22"), "once it has stopped, the dismissed row is gone");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":null") != NULL,
           "...and A1 says job:null, so a dismiss on the console reaches every PC's mirror");

        /* A STALE ROW'S DISMISS: the next job, 23, ended and was dismissed; then a dismiss of 22
           arrives from a row a PC had not repolled */
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj_prev = g_dlj;
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 23;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "done");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "nanodns");
        g_dlj.ended = (long long)time(NULL);
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 23);
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 22);
        ck(strstr(g_out, "\"dismissed\":true") && g_dlj_dismissed == 23,
           "a stale row's dismiss is answered as done and changes nothing");
        out_reset(); p4_queue_route(SOCK);
        ck(!strstr(g_out, "console-dl-23"), "...so the row dismissed after it does not come back");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":null") != NULL, "...in A1 either");

        /* ACROSS A PLAIN FETCH (no item) A1 reports the last payloads job, and that is the row shown */
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj_dismissed = 0;
        g_dlj_prev = g_dlj;
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 24;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":{\"id\":23,") != NULL, "(across a plain fetch A1 still reports the last payloads job)");
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 24);
        ck(strstr(g_out, "\"dismissed\":true") && g_dlj_dismissed == 0,
           "a dismiss naming a job no row shows (a plain fetch) records nothing");
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 23);
        ck(g_dlj_dismissed == 23, "...and the last payloads job's own dismiss is taken");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":null") != NULL, "...so A1 drops it");

        /* CLEAR FINISHED: a finished download's row goes, a running one stays */
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj_dismissed = 0;
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 25;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        pthread_mutex_unlock(&g_dlj_lock);
        ck(p4_dismiss_ended_job() == 0 && g_dlj_dismissed == 0, "Clear finished leaves a running download's row alone");
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj.active = 0;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "done");
        g_dlj.ended = (long long)time(NULL);
        pthread_mutex_unlock(&g_dlj_lock);
        ck(p4_dismiss_ended_job() == 1 && g_dlj_dismissed == 25, "...and clears a finished one's");
        out_reset(); p4_queue_route(SOCK);
        ck(!strstr(g_out, "console-dl-25"), "...whose row is then gone");

        pthread_mutex_lock(&g_dlj_lock);
        g_dlj = keep_cur;
        g_dlj_prev = keep_prev;
        g_dlj_dismissed = keep_dis;
        pthread_mutex_unlock(&g_dlj_lock);
    }

    printf("== the write routes (C4): apply, record, taken, step ==\n");
    {
        char q[700];
        wipe(GH_PAYLOAD_DIR);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        unlink(JOURNAL_PATH);
        snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&tag=1.18&sha=%s&by=bundle&host=PC1", sha_new);
        out_reset(); p4_apply_route(SOCK, q); dump("apply1");
        ck(has(PB_DIR "/.ftpsrv.ver", "by=console") && !has(PB_DIR "/.ftpsrv.ver", "by=bundle"),
           "apply's by=bundle is read as console: only a press signs a delivery");
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "1.18") && has(GH_FTP, "1.17 FROM A PRESS"),
           "...the journal names it and GoldHEN's copy is replaced");
        snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&restart=1&explicit=1");
        out_reset(); p4_apply_route(SOCK, q); dump("apply2");
        snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&pm=nanodns.elf");
        out_reset(); p4_apply_route(SOCK, q);
        ck(strstr(g_out, "400") && strstr(g_out, "bad_name"), "pm naming another payload's copy: 400 bad_name");
        snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&sha=%s", sha_old);
        char before[400] = {0};
        { long n2 = 0; char *d = slurp(PB_DIR "/.ftpsrv.ver", &n2); if (d) snprintf(before, sizeof(before), "%s", d); free(d); }
        out_reset(); p4_apply_route(SOCK, q);
        ck(strstr(g_out, "409") && strstr(g_out, "sha_mismatch") && same_text(PB_DIR "/.ftpsrv.ver", before),
           "a sha that is not the file's: 409 sha_mismatch and nothing written");
        put(PB_DIR "/junk.elf", "PK\x03\x04", 4);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=junk.elf");
        ck(strstr(g_out, "409") && strstr(g_out, "not_elf"), "a file that is not an ELF: 409 not_elf");
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=missing.elf");
        ck(strstr(g_out, "404") && strstr(g_out, "no_such_file"), "a file that is not there: 404 no_such_file");
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=../x.elf");
        ck(strstr(g_out, "400") && strstr(g_out, "bad_name"), "a name that could be a path: 400 bad_name");
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=ftpsrv&stage=0&restart=1&explicit=1");
        dump("apply3");
        ck(same_text(PB_DIR "/.ftpsrv.ver", before), "stage=0 (a Restart press) writes no note");
        /* record */
        out_reset(); p4_record_route(SOCK, "/api/payloads/record?sha=abc&tag=x");
        ck(strstr(g_out, "400") && strstr(g_out, "bad_sha"), "record: a sha that is not one is refused");
        snprintf(q, sizeof(q), "/api/payloads/record?sha=%s&name=ftpsrv.elf", sha_unk);
        out_reset(); p4_record_route(SOCK, q);
        ck(strstr(g_out, "bad_tag") != NULL, "record: no tag, no line");
        snprintf(q, sizeof(q), "/api/payloads/record?sha=%s&tag=v-pc&name=ftpsrv-ps4.elf&by=pc&host=X", sha_unk);
        out_reset(); p4_record_route(SOCK, q);
        ck(strstr(g_out, "\"ok\":true") && journal_name(sha_unk, v, sizeof(v)) && !strcmp(v, "v-pc"),
           "record: the PC teaches a name (A9)");
        snprintf(q, sizeof(q), "/api/payloads/record?sha=%s&tag=Alpha-2&name=CUSA12345/eboot.bin", sha_old);
        out_reset(); p4_record_route(SOCK, q);
        ck(has(JOURNAL_PATH, " cusa12345 pc "), "record: an eboot's stem is its lowercase title id");
        snprintf(q, sizeof(q), "/api/payloads/record?ran=1&path=%s&name=ftpsrv.elf", PB_FTP);
        out_reset(); p4_record_route(SOCK, q);
        pms_ran r;
        ck(strstr(g_out, "\"ok\":true") && ran_read("ftpsrv", &r) && !strcmp(r.by, "pc") && !strcmp(r.sha, sha_new),
           "record ran=1: a ran record by=pc for the file's own bytes");
        out_reset(); p4_record_route(SOCK, "/api/payloads/record?ran=1&path=/data/nothing.elf");
        ck(strstr(g_out, "bad_path") != NULL, "record ran=1 of a file that is not there: bad_path");
        snprintf(q, sizeof(q), "/api/payloads/record?ran=1&path=%s&name=.x.elf", PB_FTP);
        out_reset(); p4_record_route(SOCK, q);
        ck(strstr(g_out, "400") && strstr(g_out, "bad_name") && strstr(g_out, "send it again"),
           "record ran=1 under a name no record can have: bad_name, and what to do");
        /* taken */
        out_reset(); p4_taken_route(SOCK, "/api/payloads/taken?tid=CUSA12345");
        ck(strstr(g_out, "400") && strstr(g_out, "bad_tag"), "taken with neither a tag nor a sha writes nothing");
        out_reset(); p4_taken_route(SOCK, "/api/payloads/taken?tid=../../x&tag=v1");
        ck(strstr(g_out, "bad_tid") != NULL, "taken: a title id or nothing");
        out_reset(); p4_taken_route(SOCK, "/api/payloads/taken?tid=CUSA54321&tag=v3.0&by=slot");
        ck(strstr(g_out, "\"ok\":true") && has(TAKEN_DIR "/.cusa54321.ver", "v3.0\n\nby=console"),
           "taken: written lowercase, by=slot read as console");
        /* step */
        pthread_mutex_lock(&g_dlj_lock);
        int jid = g_dlj.id;
        int had = g_dlj.nsteps;
        pthread_mutex_unlock(&g_dlj_lock);
        snprintf(q, sizeof(q), "/api/payloads/step?job=%d&k=install&state=done&console=PS4&msg=Installed", jid);
        out_reset(); p4_step_route(SOCK, q);
        pthread_mutex_lock(&g_dlj_lock);
        int got = g_dlj.nsteps == had + 1 && !strcmp(g_dlj.steps[had].console, "ps4");
        pthread_mutex_unlock(&g_dlj_lock);
        ck(strstr(g_out, "\"ok\":true") && got, "step: added, its console lowercased");
        out_reset(); p4_step_route(SOCK, q);
        pthread_mutex_lock(&g_dlj_lock);
        got = g_dlj.nsteps == had + 1;
        pthread_mutex_unlock(&g_dlj_lock);
        ck(got, "...and the same step on the same console replaces itself");
        snprintf(q, sizeof(q), "/api/payloads/step?job=%d&k=bogus&state=done", jid);
        out_reset(); p4_step_route(SOCK, q);
        ck(strstr(g_out, "bad_step") != NULL, "a step word this console does not record: refused");
        out_reset(); p4_step_route(SOCK, "/api/payloads/step?job=999&k=install&state=done");
        ck(strstr(g_out, "404") && strstr(g_out, "no_such_job"), "a job that is not this console's: 404");
        snprintf(q, sizeof(q), "/api/payloads/step?job=7&k=data&state=done");
        out_reset(); p4_step_route(SOCK, q);
        ck(strstr(g_out, "\"ok\":true") != NULL, "the PHB job before the current one still takes its steps");
        const char *ks[] = { "lines", "data", "partners", "helpers", "extras", "deliver", "note", "stage",
                             "restart", "unpack", "download", "install", NULL };
        int refused = 0;
        for (int i = 0; ks[i]; i++) {
            snprintf(q, sizeof(q), "/api/payloads/step?job=%d&k=%s&state=done&console=c%d", jid, ks[i], i);
            out_reset(); p4_step_route(SOCK, q);
            if (strstr(g_out, "too_many_steps")) refused = 1;
        }
        ck(refused, "a step past the twelfth answers 409 too_many_steps, never ok");
    }

    printf("== Run (B4 guard): never a second instance, never a downgrade of GoldHEN's copy ==\n");
    {
        unlink(JOURNAL_PATH);
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
        put(PB_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        journal_add(sha_new, "ftpsrv", "pc", 5, "1.17");
        g_gh_calls = 0;
        out_reset(); p4_load_send(SOCK, PB_FTP, "ftpsrv", "ftpsrv.elf", NULL);
        dump("load1");
        ck(g_gh_calls == 1 && !strcmp(g_gh_last, GH_FTP) && has(PB_FTP, "OLD 1.15"),
           "GoldHEN holds a newer build: it is sent as it is, and PB_DIR's older one is not staged");
        pms_ran r;
        ck(ran_read("ftpsrv", &r) && !strcmp(r.sha, sha_new) && !strcmp(r.by, "run"),
           "...and the ran record names what was really started");
        put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        out_reset(); p4_load_send(SOCK, PB_FTP, "ftpsrv", "ftpsrv.elf", NULL);
        dump("load2");
        ck(!strcmp(g_gh_last, PB_FTP) && has(GH_FTP, "1.17 FROM A PRESS"),
           "PB_DIR holds the newer: GoldHEN's copy is brought up to it, and it is sent");
        put(GH_FTP, FTP_UNK, sizeof(FTP_UNK) - 1);
        out_reset(); p4_load_send(SOCK, PB_FTP, "ftpsrv", "ftpsrv.elf", NULL);
        dump("load3");
        ck(!strcmp(g_gh_last, GH_FTP) && has(GH_FTP, "SOMEBODY"),
           "a GoldHEN copy nobody can name is sent as it is (slot-unknown)");
        unlink(JOURNAL_PATH);
        /* NO SECOND INSTANCE (B4/C4): what Run asks before it loads anything */
        wipe(RAN_DIR);
        g_dials = 0;
        g_9090 = 0;
        ck(!p4_load_running("ftpsrv", 0),
           "ftpsrv with no ran record of this boot is not running (GoldHEN's FTP proves nothing): Run loads it");
        ran_write("ftpsrv", sha_new, PB_FTP, "run");
        ck(p4_load_running("ftpsrv", 0), "...with one, Run loads nothing and answers already_running");
        ck(p4_load_running("ftpsrv", 9090) && g_9090 == 0, "...and a port= changes nothing for a bundled stem");
        g_nudp = 1; g_udp[0] = 53;
        ck(p4_load_running("nanodns", 0), "nanodns by its UDP port being taken");
        g_nudp = 0;
        g_nopen = 1; g_open[0] = 8770;
        ck(p4_load_running("ps4mount", 8770), "a stem this build does not carry, its named port answering: running");
        ck(!p4_load_running("ps4mount", 0), "...with no port named: unknown, so it loads as it always has");
        int d0 = g_dials;
        ck(!p4_load_running("ps4mount", 9090) && !p4_load_running("ps4mount", 2121) &&
           !p4_load_running("ps4mount", 1337) && !p4_load_running("ps4mount", 70000) && g_dials == d0 &&
           g_9090 == 0, "port=9090, GoldHEN's 2121 and 1337, or no port at all: never dialled, never proof");
        g_nopen = 0;
        wipe(RAN_DIR);
    }

    printf("== the phone's place (A1.1, B2): one copy, our copy, the record ==\n");
    {
        wipe(GH_PAYLOAD_DIR);
        wipe(PB_DIR);
        put(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        char dst[700], fs[65], mir[700];
        ck(p4_place_elf(SHOP_DATA_DIR "/src/new.elf", "ftpsrv.elf", "ftpsrv", "", "phone", 0, dst, sizeof(dst),
                        fs, mir, sizeof(mir)) == 0, "a phone's .elf is placed");
        ck(!strcmp(dst, GH_PAYLOAD_DIR "/ftpsrv-ps4.elf") && fsz(GH_FTP) < 0 &&
           has(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", "1.17"), "...over the stem's primary copy, not beside it");
        ck(!strcmp(mir, PB_FTP) && has(PB_FTP, "1.17") && has(PB_DIR "/.ftpsrv.ver", "\n") &&
           has(PB_DIR "/.ftpsrv.ver", sha_new) && has(PB_DIR "/.ftpsrv.ver", "by=phone"),
           "...into PB_DIR too, noted by=phone with its sha even with no tag");
        ck(!journal_name(sha_new, v, sizeof(v)), "...and no journal line without a tag");
    }

    printf("== C6: our own newer ELF in GoldHEN's folder is handed to the loader, once a boot ==\n");
    {
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
        unlink(SELFSWAP_PATH);
        static const char NEWER[] = "\x7f" "ELF shop var APP_VERSION=\"3.99.9\"; tail";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", NEWER, sizeof(NEWER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 10);
        g_gh_calls = 0;
        c6_thread(NULL);
        pms_ran r;
        ck(g_gh_calls == 1 && has(SELFSWAP_PATH, "\n") && ran_read("pkg-mutant-shop", &r) &&
           !strcmp(r.by, "self"), "a newer build is sent, the boot is marked, a ran record by=self");
        c6_thread(NULL);
        ck(g_gh_calls == 1, "...and not a second time in the same boot");
        unlink(SELFSWAP_PATH);
        static const char OLDER[] = "\x7f" "ELF shop var APP_VERSION=\"3.99.1\"; tail";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", OLDER, sizeof(OLDER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 20);
        c6_thread(NULL);
        ck(g_gh_calls == 1, "an older build is left where it is");
        static const char NONE[] = "\x7f" "ELF shop with no version in it";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", NONE, sizeof(NONE) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 30);
        c6_thread(NULL);
        ck(g_gh_calls == 1, "...and so is one that carries no version (older than any build)");
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", NEWER, sizeof(NEWER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 40);
        g_job.active = 1;
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        g_quit = 1;
        c6_thread(NULL);
        ck(g_gh_calls == 1, "while an install runs it waits, and a hand-over ends the wait with nothing sent");
        g_job.active = 0;
        c6_thread(NULL);
        ck(g_gh_calls == 1, "...and so does a hand-over with nothing running (the next instance decides)");
        g_quit = 0;
        wipe(GH_PAYLOAD_DIR);
        unlink(SELFSWAP_PATH);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", NEWER, sizeof(NEWER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", g_boot + 50);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS5.elf", NEWER, sizeof(NEWER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS5.elf", g_boot + 60);
        c6_thread(NULL);
        ck(g_gh_calls == 1, "the PS5's builds of the shop, however new, are never handed to this console's loader");
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", OLDER, sizeof(OLDER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 5);
        c6_thread(NULL);
        ck(g_gh_calls == 1, "...not even beside an older PS4 build: ours is the PS4's own copy");
        wipe(GH_PAYLOAD_DIR);
        unlink(SELFSWAP_PATH);
    }

    printf("== the PCs: one order for every window (E6) and the one asked first (E7) ==\n");
    {
        memset(g_pcs, 0, sizeof(g_pcs));
        pc_register("10.0.0.70", 8710, "CASITA", "3.99.4");
        pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");
        pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
        pc_register("10.0.0.200", 8710, "GONE", "3.99.9");
        for (int i = 0; i < PC_MAX; i++)
            if (!strcmp(g_pcs[i].ip, "10.0.0.200")) g_pcs[i].last_ms = g_ms - 11 * 60 * 1000LL;
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS); dump("companion");
        char url[96];
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.5:8710"),
           "the PC asked first is the one every window adopts");
        for (int i = 0; i < PC_MAX; i++) g_pcs[i].last_ms = g_ms - 60 * 1000LL;
        ck(!pms_companion_first(url, sizeof(url)) && !url[0], "...and none that has been quiet for 45 s");

        /* E7: A PC THAT LEAVES A RELEASE QUESTION UNANSWERED SITS OUT ITS MINUTE ALONE. One shared
           minute sent every project to GitHub while another PC would have answered, then asked the
           failing one first again. github_lane.h's up_ask_pc hands it to pms_companion_failed. */
        memset(g_pcs, 0, sizeof(g_pcs));
        pc_register("10.0.0.70", 8710, "CASITA", "3.99.4");
        pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");
        pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.5:8710"),
           "(three PCs: the newest build at the lowest address is asked first)");
        pms_companion_failed(url);
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.9:8710"),
           "a PC that left a release question unanswered sits out its minute, and the next PC in line is asked");
        {
            int marked = 0, others = 0;
            for (int i = 0; i < PC_MAX; i++) {
                if (!strcmp(g_pcs[i].ip, "10.0.0.5")) marked = g_pcs[i].up_fail_ms > 0;
                else if (g_pcs[i].up_fail_ms) others++;
            }
            ck(marked && !others, "...only that PC is marked");
        }
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "],\"url\":\"http://10.0.0.5:8710\"") != NULL,
           "...and the order every window adopts a PC by (/api/companion, E6) is not changed by it");
        pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.9:8710"),
           "...its next announcement, 8 s later, does not end that minute");
        g_ms += PC_FAIL_BACKOFF_MS + 1000;
        pc_register("10.0.0.70", 8710, "CASITA", "3.99.4");
        pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");
        pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.5:8710"),
           "...and once the minute is over it is asked first again");
        pms_companion_failed("http://10.0.0.5:8710");
        pms_companion_failed("http://10.0.0.9:8710");
        pms_companion_failed("http://10.0.0.70:8710");
        ck(!pms_companion_first(url, sizeof(url)) && !url[0],
           "with every PC silent none is asked until its minute is over - GitHub alone, as before");
        pc_register("10.0.0.5", 8799, "", "");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.5:8799"),
           "a PC that comes back on another port is another program, and is asked at once");
        {
            int k = -1;
            for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, "10.0.0.5")) k = i;
            ck(k >= 0 && !strcmp(g_pcs[k].name, "ASUS-LAP") && !strcmp(g_pcs[k].ver, "3.99.5"),
               "...and keeps its name and version when that announcement carries neither - the same machine");
        }
        {
            long long before[PC_MAX];
            for (int i = 0; i < PC_MAX; i++) before[i] = g_pcs[i].up_fail_ms;
            pms_companion_failed(NULL); pms_companion_failed(""); pms_companion_failed("http://");
            pms_companion_failed("http://10.0.0.5"); pms_companion_failed("http://:8799");
            pms_companion_failed("https://10.0.0.5:8799"); pms_companion_failed("http://10.0.0.5:0");
            pms_companion_failed("http://10.0.0.99:8799");
            pms_companion_failed("http://10.0.0.5:8710");      /* its address, but the port it has left */
            int same = 1;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].up_fail_ms != before[i]) same = 0;
            ck(same, "a url that names no registered PC marks nothing");
        }

        /* A FULL TABLE: the least recently seen slot goes to a PC whose announcement carried no name
           and no version. It must not inherit the old PC's, or it shows the old name in the Devices
           panel and ranks by the old version (E6, E7). */
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 1; i <= PC_MAX; i++) {
            char ipb[24], nmb[16];
            snprintf(ipb, sizeof(ipb), "10.0.1.%d", i);
            snprintf(nmb, sizeof(nmb), "PC-%d", i);
            pc_register(ipb, 8710, nmb, "3.99.5");
        }
        int oldp = -1, nwp = -1;
        for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, "10.0.1.3")) oldp = i;
        ck(oldp >= 0, "(eight PCs fill the table)");
        if (oldp >= 0) {
            snprintf(g_pcs[oldp].name, sizeof(g_pcs[oldp].name), "OLD-PC");
            snprintf(g_pcs[oldp].ver, sizeof(g_pcs[oldp].ver), "9.9.9");
            g_pcs[oldp].last_ms = g_ms - 100000;       /* the least recently seen */
        }
        pc_register("10.0.2.1", 8710, "", "");
        for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, "10.0.2.1")) nwp = i;
        ck(nwp >= 0 && nwp == oldp && !g_pcs[nwp].name[0] && !g_pcs[nwp].ver[0] && g_pcs[nwp].port == 8710,
           "a slot handed to another PC keeps nothing of the old one's - no name, no version");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.1.1:8710"),
           "...so a newcomer that said no version is not asked first on the old PC's");
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "],\"url\":\"http://10.0.1.1:8710\"") != NULL && strstr(g_out, "OLD-PC") == NULL,
           "...nor put first in every window's order, and the old PC's name is shown nowhere");
        /* ...and no release back-off either: the old PC had just failed, the newcomer is the newest
           build, and it is asked at once */
        if (nwp >= 0) {
            g_pcs[nwp].up_fail_ms = g_ms;
            g_pcs[nwp].last_ms = g_ms - 100000;
        }
        pc_register("10.0.2.2", 8710, "NEW-PC", "3.99.6");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.2.2:8710"),
           "...nor the old PC's release back-off: a newcomer on the newest build is asked at once");
        pc_register("10.0.1.1", 8710, "", "");
        ck(!strcmp(g_pcs[0].ip, "10.0.1.1") && !strcmp(g_pcs[0].name, "PC-1") && !strcmp(g_pcs[0].ver, "3.99.5"),
           "an announcement with no name or version keeps the ones that same PC gave before");

        /* WHAT IS KEPT AS A PC (3.99.5): another machine only, at four dotted numbers, on a port that
           is not GoldHEN's. /api/register-pc is a GET anything on the network can send, and what it
           leaves here is dialled - by the release question (E7) and by every window's adoption. A
           bare connection to GoldHEN's loader on 9090 stops it listening for the rest of the boot. */
        memset(g_pcs, 0, sizeof(g_pcs));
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
            };
            for (size_t i = 0; i < sizeof(REFUSED) / sizeof(REFUSED[0]); i++)
                pc_register(REFUSED[i].ip, REFUSED[i].port, "EVIL", "9.9.9");
            pc_register(NULL, 8710, "EVIL", "9.9.9");
            int kept = 0;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) kept++;
            ck(kept == 0, "an announcement that names this console, a loopback address, one of GoldHEN's "
                          "ports (9090 above all) or anything but four dotted numbers is not kept");
            ck(!pms_companion_first(url, sizeof(url)) && !url[0],
               "...so none of them is ever asked a release question");
            out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
            ck(!strstr(g_out, "EVIL") && !strstr(g_out, ":9090") && !strstr(g_out, "127."),
               "...nor offered to any window");
            /* THE OTHER CONSOLE IS AN ADDRESS TOO: a port of either console's own stack is refused on
               any address - the PS5's ELF loaders read an HTTP request as a payload. The PS5's rule
               (pms_pc_addr_ok), so both consoles keep the same PCs. */
            static const int STACK[] = { 9020, 9021, 8084, 9045, 10101, 3232, 9081, 9028, 12800 };
            for (size_t i = 0; i < sizeof(STACK) / sizeof(STACK[0]); i++)
                pc_register("10.0.0.60", STACK[i], "PS5-STACK", "9.9.9");
            kept = 0;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) kept++;
            ck(kept == 0, "an announcement on a port of either console's own stack - the PS5's ELF loaders, "
                          "Payload Manager, OmniPad's injector - is not kept on any address (the PS5's rule)");
            pc_register("10.0.0.50", 8710, "REAL-PC", "3.99.5");
            pc_register("192.168.1.200", 65535, "EDGE-PC", "3.99.4");
            kept = 0;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) kept++;
            ck(kept == 2 && pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.50:8710"),
               "a PC at four dotted numbers on a port of its own is kept, and asked");
        }

        /* AN ENTRY THIS CONSOLE'S OWN ADDRESS MOVED ONTO (the PS5's rule): kept while it was another
           machine's, then this console took that address (a new lease). It stayed dialled by the
           release question and offered to every window until it went quiet, so every reader asks
           the rule again (pc_table_fresh), as the PS5's do. The entry itself is left as it was. */
        memset(g_pcs, 0, sizeof(g_pcs));
        pc_register("10.0.0.77", 8710, "MOVED-PC", "3.99.9");
        pc_register("10.0.0.50", 8710, "REAL-PC", "3.99.5");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.77:8710"),
           "(two PCs: the newest build is asked first while it is another machine)");
        snprintf(g_lan_ip, sizeof(g_lan_ip), "10.0.0.77");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.50:8710"),
           "an entry this console's own address moved onto is never asked a release question - the next PC is");
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "REAL-PC") && !strstr(g_out, "MOVED-PC") && !strstr(g_out, "10.0.0.77"),
           "...nor offered to any window (/api/companion, /api/pcs)");
        out_reset(); p4_network_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "\"name\":\"REAL-PC\"") && !strstr(g_out, "MOVED-PC") &&
           !strstr(g_out, "\"id\":\"10.0.0.77\""),
           "...nor listed as a PC on the Devices card (/api/network)");
        out_reset(); p4_sources_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "REAL-PC") && !strstr(g_out, "MOVED-PC"),
           "...nor in the header's source bar (/api/sources)");
        snprintf(g_lan_ip, sizeof(g_lan_ip), "10.0.0.123");
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.77:8710") &&
           strstr(g_out, "MOVED-PC") != NULL,
           "...and with this console's address moved off it again it is that PC's, asked and offered again");

        /* THIS CONSOLE AS A PC REACHED IT (g_self_heard, the PS5's rule): lan_ip_str stays at its
           127.0.0.1 fallback on a network with no default route, so the address an announcement
           ARRIVED on is what tells this console's own address apart */
        memset(g_pcs, 0, sizeof(g_pcs));
        snprintf(g_lan_ip, sizeof(g_lan_ip), "127.0.0.1");
        pc_self_heard("10.0.0.86");
        pc_register("10.0.0.86", 8710, "SELF", "3.99.9");
        pc_register("10.0.0.51", 8710, "OTHER-PC", "3.99.5");
        {
            int k2 = 0, self_kept = 0;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) {
                k2++;
                if (!strcmp(g_pcs[i].ip, "10.0.0.86")) self_kept = 1;
            }
            ck(k2 == 1 && !self_kept,
               "this console's own address, learned from the connection an announcement came on, is never "
               "kept as a PC - even where lan_ip_str cannot name it");
        }
        pc_self_heard("");
        ck(!pc_addr_ok("10.0.0.86", 8710), "...an arrival that cannot say its address leaves the last one in place");
        pc_self_heard("10.0.0.99");
        ck(pc_addr_ok("10.0.0.86", 8710),
           "...and a new one replaces it, so an address this console has left is another machine's again");
        memset(g_self_heard, 0, sizeof(g_self_heard));
        snprintf(g_lan_ip, sizeof(g_lan_ip), "10.0.0.123");

        /* A PC'S NAME IS ITS OWN TEXT: the Devices card (/api/network) and the header's source bar
           (/api/sources) print it escaped, and list every PC heard from - the fixed buffers they had
           dropped a PC past the fifth or so without a word */
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 1; i <= PC_MAX; i++) {
            char ipb[24], nmb[64];
            snprintf(ipb, sizeof(ipb), "10.0.3.%d", i);
            snprintf(nmb, sizeof(nmb), "PC-%d, a name long enough to fill the old reply", i);
            pc_register(ipb, 8710, nmb, "3.99.5");
        }
        for (int i = 0; i < PC_MAX; i++) {
            if (!strcmp(g_pcs[i].ip, "10.0.3.2"))
                snprintf(g_pcs[i].name, sizeof(g_pcs[i].name), "%s", "Xavy's \"PC\" \\ one\x01\xff");
            if (!strcmp(g_pcs[i].ip, "10.0.3.8")) g_pcs[i].last_ms = g_ms - 11 * 60 * 1000LL;
        }
        pc_register("10.0.3.1", 8710, "ASUS-LAP", "3.99.5");
        out_reset(); p4_network_route(SOCK, PC_STALE_MS); dump("network");
        ck(strstr(out_body(), "{\"ok\":true,\"this_pc\":{\"id\":\"console\",\"name\":\"This PS4\","
                              "\"lan_ip\":\"10.0.0.123\",\"port\":8710,\"url\":\"http://10.0.0.123:8710\","
                              "\"os\":\"PS4\",\"version\":\"" SHOP_VERSION "\",\"local\":true,\"count\":3,"
                              "\"counts\":{\"total\":3,\"ps4\":3,\"ps5\":0}},\"console\":{\"ip\":\"10.0.0.123\","
                              "\"name\":\"PS4\",\"online\":true,\"platform\":\"ps4\"},\"peers\":["
                              "{\"id\":\"10.0.3.1\",\"name\":\"ASUS-LAP\",\"lan_ip\":\"10.0.3.1\","
                              "\"url\":\"http://10.0.3.1:8710\",\"online\":true,\"os\":\"PC\"},") == out_body(),
           "the Devices card's answer for a plain name is the 3.99.4 one, byte for byte");
        out_reset(); p4_sources_route(SOCK, PC_STALE_MS); dump("sources");
        ck(strstr(out_body(), "{\"sources\":[{\"name\":\"this PS4\",\"ok\":true,\"latency_ms\":0,"
                              "\"kind\":\"local\"},{\"name\":\"ASUS-LAP\",\"ok\":true,\"kind\":\"peer\"},")
           == out_body() &&
           strstr(out_body(), "],\"best\":\"on-console\",\"local_paths\":[\"/user/app\",\"/mnt/usb0..usb7\"],"
                              "\"helpers\":{\"shadowmount\":false,\"shadowmount_port\":0,\"ftp\":true,"
                              "\"ftp_port\":2121},\"on_console\":true,\"platform\":\"ps4\"}") != NULL,
           "...and so is the header's source bar's");
    }

    wait_worker();
    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


# ---- THE LOADER PROGRAM (3.99.5, C6/G0) ---------------------------------------------------------
# gh_send_payload and the heap ladder, lifted verbatim, with the socket calls, the heap and read()
# stood in for. GoldHEN's loader stops listening when :9090 is opened and closed with nothing sent,
# so the hand-over must have its buffer and its first bytes before it connects, and a file that
# stops part-way must never be handed over as if it were whole.
LOADER_PRE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the loader program. Nothing is sent anywhere: the
   "socket" only counts what it was given. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#if defined(_WIN32) || defined(__MINGW32__)
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
struct timeval { long tv_sec, tv_usec; };
#else
#include <sys/time.h>
#endif
#define SOCKFD 1077
struct sockaddr { int x; };
struct in_addr { unsigned s_addr; };
struct sockaddr_in { int sin_family; unsigned short sin_port; struct in_addr sin_addr; };
struct linger { int l_onoff, l_linger; };
#define AF_INET 2
#define SOCK_STREAM 1
#define SOL_SOCKET 0xffff
#define SO_RCVTIMEO 0x1006
#define SO_SNDTIMEO 0x1005
#define SO_LINGER 0x0080
static int g_socks, g_conn, g_conn_fail, g_closed, g_linger0, g_linger_at_close, g_write_fail;
static long long g_sent;
static int g_heap_ok = 1;
static size_t g_heap_max;
static int g_reads, g_read_fail_at, g_read_eof_at;
static int socket(int a, int b, int c) { (void)a; (void)b; (void)c; g_socks++; return SOCKFD; }
static int setsockopt(int s, int l, int o, const void *v, size_t n) {
    (void)l; (void)n;
    if (s == SOCKFD && o == SO_LINGER) {
        const struct linger *lg = (const struct linger *)v;
        if (lg->l_onoff == 1 && lg->l_linger == 0) g_linger0 = 1;
    }
    return 0;
}
static unsigned short htons(unsigned short p) { return p; }
static unsigned inet_addr(const char *s) { (void)s; return 0x0100007fu; }
static int connect(int s, const struct sockaddr *a, size_t n) {
    (void)s; (void)a; (void)n;
    g_conn++;
    return g_conn_fail ? -1 : 0;
}
static int write_all(int fd, const char *b, size_t n) {
    (void)b;
    if (fd != SOCKFD || g_write_fail) return -1;
    g_sent += (long long)n;
    return 0;
}
static int pms_close(int fd) {
    if (fd == SOCKFD) { g_closed++; g_linger_at_close = g_linger0; return 0; }
    return close(fd);
}
#define close(fd) pms_close(fd)
static void *pms_malloc(size_t n) {
    if (n > g_heap_max) g_heap_max = n;
    return g_heap_ok ? malloc(n) : NULL;
}
#define malloc(n) pms_malloc(n)
static ssize_t pms_read(int fd, void *b, size_t n) {
    g_reads++;
    if (g_read_fail_at && g_reads == g_read_fail_at) { errno = EIO; return -1; }
    if (g_read_eof_at && g_reads == g_read_eof_at) return 0;
    return read(fd, b, n);
}
#define read(fd, b, n) pms_read(fd, b, n)
"""

LOADER_MAIN = r"""
static int g_n, g_fail;
static void ck(int c, const char *what) {
    g_n++;
    if (!c) g_fail++;
    printf("  %s %s\n", c ? "ok  " : "FAIL", what);
}
static void reset(void) {
    g_socks = g_conn = g_conn_fail = g_closed = g_linger0 = g_linger_at_close = g_write_fail = 0;
    g_sent = 0;
    g_heap_ok = 1;
    g_heap_max = 0;
    g_reads = g_read_fail_at = g_read_eof_at = 0;
}
static void make(const char *p, long n) {
    FILE *f = fopen(p, "wb");
    for (long i = 0; f && i < n; i++) fputc(i ? (int)(i & 0x7f) : 0x7f, f);
    if (f) fclose(f);
}
int main(void) {
    char why[200];
    int rc;
    make("loader-big.elf", 200000);
    make("loader-small.elf", 1000);
    make("loader-empty.elf", 0);
    remove("loader-none.elf");
    printf("== gh_send_payload: :9090 is opened only with an ELF to send, and never told a cut one is whole ==\n");
    reset();
    rc = gh_send_payload("loader-big.elf", why, sizeof(why));
    ck(rc == 0 && g_conn == 1 && g_sent == 200000 && g_closed == 1 && !g_linger0,
       "a payload is sent whole, once, and the socket closed cleanly");
    ck(g_heap_max > 0 && g_heap_max <= 65536, "...in chunks of at most 64 KB of the heap, never a megabyte of GoldHEN's");
    reset(); g_heap_ok = 0;
    rc = gh_send_payload("loader-small.elf", why, sizeof(why));
    ck(rc != 0 && g_socks == 0 && g_conn == 0 && strstr(why, "short of memory") != NULL,
       "the heap refuses: said in words, and :9090 is never opened (a bare connect stops the loader)");
    reset(); g_read_fail_at = 1;
    rc = gh_send_payload("loader-small.elf", why, sizeof(why));
    ck(rc != 0 && g_socks == 0 && g_conn == 0 && strstr(why, "could not be read") != NULL,
       "the file cannot be read: :9090 is never opened");
    reset();
    rc = gh_send_payload("loader-empty.elf", why, sizeof(why));
    ck(rc != 0 && g_conn == 0 && strstr(why, "not on this console") != NULL, "an empty file: never opened");
    reset();
    rc = gh_send_payload("loader-none.elf", why, sizeof(why));
    ck(rc != 0 && g_conn == 0, "a missing file: never opened");
    reset(); g_read_fail_at = 2;
    rc = gh_send_payload("loader-big.elf", why, sizeof(why));
    ck(rc != 0 && g_conn == 1 && g_sent == 65536 && g_closed == 1 && g_linger_at_close &&
       strstr(why, "could not be read whole") != NULL,
       "a read that fails part-way: the loader gets a reset, never a clean end after a cut ELF");
    reset(); g_read_eof_at = 2;
    rc = gh_send_payload("loader-big.elf", why, sizeof(why));
    ck(rc != 0 && g_linger_at_close, "...and so does a file that ends before its size");
    reset(); g_write_fail = 1;
    rc = gh_send_payload("loader-big.elf", why, sizeof(why));
    ck(rc != 0 && g_conn == 1 && g_closed == 1 && !g_linger0 && strstr(why, "did not take all of it") != NULL,
       "the loader stops taking it: said so, and the socket closed as it is");
    reset(); g_conn_fail = 1;
    rc = gh_send_payload("loader-small.elf", why, sizeof(why));
    ck(rc != 0 && g_closed == 1 && strstr(why, "not listening") != NULL,
       "the loader is not listening: said so, and the socket closed");
    remove("loader-big.elf");
    remove("loader-small.elf");
    remove("loader-empty.elf");
    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


# ---- THE api:2 PROGRAM (3.99.5) ------------------------------------------------------------------
# The PS4's whole payload bookkeeping - the sha cache and its worker, the journal, the ran records,
# naming a copy by its bytes, the one primary GoldHEN copy, the publish with the A5 inference, the
# boot keep rule, the power-cut recovery, C6 - and the routes built on it (/api/payloads, the queue
# row, /api/download/status, apply, record, taken, step, the Run guard, the phone's place, the PC
# order), lifted out of server_ps4.c by its block markers and driven against a temporary folder.
# The documents the routes answer are written to files and read back below as JSON, which is how a
# 3.99.4 page or companion would read them: a cut document is a failure here as it is there.

E7_HEAD = "/* THE PC THIS CONSOLE ASKS ABOUT A RELEASE BEFORE IT ASKS GITHUB"
E7_INCLUDE = '#include "github_lane.h"'


def e7_block(src):
    """server_ps4.c from the E7 headline to the line before #include "github_lane.h", verbatim - what the
    shared lane has seen of this console's E7 switches and helpers by the time it is compiled. None when
    either end cannot be found, or the include is not there exactly once."""
    i = src.find(E7_HEAD)
    incs = [m.start() for m in re.finditer(r"^" + re.escape(E7_INCLUDE) + r"\s*$", src, re.M)]
    if i < 0 or len(incs) != 1 or incs[0] < i:
        return None
    return src[i:incs[0]]


def e7_order_checks(src):
    """E7's two switches, its platform and both helpers sit in the E7 block, ABOVE the include: a switch
    defined after it reaches the lane too late, and the shared worker goes back to one minute for every
    PC without a word (in 3.99.5, PMS_HAVE_COMPANION_FAILED moved below the include left every other gate
    green). The e7 program below proves the same thing by running the lane."""
    block = e7_block(src)
    if block is None:
        return ['cannot find the E7 block above #include "github_lane.h" in server_ps4.c - renamed or moved?']
    bad = []
    for piece in ("#define PMS_HAVE_COMPANION_FIRST 1", "#define PMS_HAVE_COMPANION_FAILED 1",
                  '#define PMS_COMPANION_PLATFORM "PS4"', "static int pms_companion_first(char *url, size_t usz) {",
                  "static void pms_companion_failed(const char *url) {"):
        if src.count(piece) != 1 or piece not in block:
            bad.append("%s is not once in the E7 block above the include" % piece)
    for name in ("PMS_HAVE_COMPANION_FIRST", "PMS_HAVE_COMPANION_FAILED", "PMS_COMPANION_PLATFORM"):
        if re.search(r"#\s*undef\s+" + name + r"\b", src):
            bad.append("%s is #undef'd somewhere in server_ps4.c" % name)
    return bad


def span_text(text, a, b):
    """text from a up to (not including) the first b after it."""
    i = text.find(a)
    j = text.find(b, i + 1) if i >= 0 else -1
    if i < 0 or j < 0:
        fail("could not find %r .. %r in the source - has it been renamed?" % (a[:40], b[:40]))
    return text[i:j]


# ---- THE E7 WIRING PROGRAM (3.99.5) -------------------------------------------------------------
# github_lane.h's real up_ask_pc, compiled AFTER this console's E7 block as the build compiles it: the
# block is lifted from its headline to the line before #include "github_lane.h", so a switch that
# moves below the include reaches the lane too late here exactly as it would on the console. The PCs'
# answers are stood in for; nothing is sent anywhere.
E7_PRE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the E7 wiring program. Everything after this prelude
   is lifted verbatim from server_ps4.c, github_lane.h and cheat_core.h, in the order the build sees it;
   https_get_text_to only writes down what it was asked. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <time.h>
#include <pthread.h>
/* THE SHARED RULES, where server_ps4.c includes them: near its top, before all that is lifted below
   (pc_addr_ok is the PS5's pms_pc_addr_ok) */
#include "pms_keep.h"
static long long g_ms = 1000000;
static long long now_ms(void) { return g_ms; }
static const char *lan_ip_str(void) { return "10.0.0.123"; }
"""

E7_FAKE = r"""
/* THE PCs, AS THE CHECKS NEED THEM: 10.0.0.5 never answers, 10.0.0.9 answers a whole release, any
   other is an old PC that does not know the route (404) */
static char g_asked[16][240];
static int g_nasked;
static const char PC_ANSWER[] =
    "{\"ok\":true,\"tag\":\"v1.2\",\"assets\":[{\"name\":\"thing.elf\",\"size\":10,"
    "\"digest\":\"sha256:@HEX64@\","
    "\"url\":\"https://github.com/o/b/releases/download/v1.2/thing.elf\","
    "\"api_url\":\"https://api.github.com/repos/o/b/releases/assets/1\"}],"
    "\"published\":\"2026-10-20T00:00:00Z\",\"prerelease\":false,\"stable_tag\":\"v1.2\","
    "\"tags_only\":false,\"lane\":\"releases\",\"age_s\":60,\"via\":\"pc\",\"older\":[]}";
static int https_get_text_to(const char *url, char *out, size_t outsz, long long *got,
                             char *err, size_t errsz, int timeout_s) {
    (void)timeout_s;
    if (g_nasked < 16) snprintf(g_asked[g_nasked], sizeof(g_asked[0]), "%s", url);
    g_nasked++;
    *got = 0;
    if (err && errsz) err[0] = 0;
    if (strstr(url, "//10.0.0.5:")) { if (err && errsz) snprintf(err, errsz, "connect=0x80410101"); return -1; }
    if (strstr(url, "//10.0.0.9:")) { *got = (long long)snprintf(out, outsz, "%s", PC_ANSWER); return 200; }
    return 404;
}
"""

E7_MAIN = r"""
/* ================================ the checks ================================================ */
static int g_n, g_fail;
static void ck(int c, const char *what) {
    g_n++;
    if (!c) g_fail++;
    printf("  %s %s\n", c ? "ok  " : "FAIL", what);
}
static int asked_is(int i, const char *part) { return i < g_nasked && i < 16 && strstr(g_asked[i], part) != NULL; }
static long long fail_ms_of(const char *ip) {
    for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, ip)) return g_pcs[i].up_fail_ms;
    return -1;
}

int main(void) {
    static char buf[8192];
    static upstream_t r;
    long long age = 0;
    printf("== E7 as this console builds it: github_lane.h's up_ask_pc after the E7 block ==\n");
    pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");     /* asked first; it does not answer */
    pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");         /* the next in line; it answers */
    int a = up_ask_pc("owner/a", &r, &age, buf, sizeof(buf));
    ck(!a && asked_is(0, "http://10.0.0.5:8710/api/payloads/release?key=owner%2Fa&platform=PS4"),
       "the release question goes first to the PC every window adopts, as this console (platform=PS4)");
    memset(&r, 0, sizeof(r));
    int b = up_ask_pc("owner/b", &r, &age, buf, sizeof(buf));
    int c = up_ask_pc("owner/c", &r, &age, buf, sizeof(buf));
    ck(g_nasked == 3 && asked_is(1, "//10.0.0.9:8710/") && asked_is(2, "//10.0.0.9:8710/"),
       "a PC that left it unanswered sits out its minute ALONE: the next projects ask the next PC in line, "
       "not GitHub alone - the switch reached the lane");
    ck(b && c && r.via_pc && !strcmp(r.tag, "v1.2") && r.na == 1 && age == 60 && fail_ms_of("10.0.0.9") == 0,
       "...whose whole answer is taken, and which sits out nothing for answering");
    ck(fail_ms_of("10.0.0.5") > 0, "...the one that did not answer is the one marked");
    g_ms += 61 * 1000;
    pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
    pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");
    up_ask_pc("owner/d", &r, &age, buf, sizeof(buf));
    ck(g_nasked == 4 && asked_is(3, "//10.0.0.5:8710/"), "once its minute is over it is asked first again");
    pc_register("10.0.0.7", 8710, "OLD-COMPANION", "3.99.6");    /* the newest build, too old for the route */
    up_ask_pc("owner/e", &r, &age, buf, sizeof(buf));
    up_ask_pc("owner/f", &r, &age, buf, sizeof(buf));
    ck(g_nasked == 6 && asked_is(4, "//10.0.0.7:8710/") && asked_is(5, "//10.0.0.7:8710/") &&
       fail_ms_of("10.0.0.7") == 0,
       "a PC that answers 404 (too old to know the route) did answer: it sits out nothing");
    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    return g_fail ? 1 : 0;
}
"""


def e7_parts(src, lane, cheat):
    block = e7_block(src)
    if block is None:
        fail('cannot find the E7 block above #include "github_lane.h" in server_ps4.c - renamed or moved?')
    # no P4_GOLDHEN_PORTS: pc_addr_ok holds the shared rule (pms_keep.h), which carries GoldHEN's ports
    return [
        extract(src, "#define PC_MAX 8", "pc_better"),
        block,
        extract(lane, "static int ver_cmp(", "ver_cmp"),
        span_text(lane, "/* One file attached to a release, as this console needs it.",
                  "static upstream_t      g_up[UP_MAX];"),
        extract(cheat, "static const char *json_str_after_lim(", "json_str_after_lim"),
        extract(cheat, "static long json_num_after(", "json_num_after"),
        extract(lane, "static int host_unreachable_here(", "host_unreachable_here"),
        extract(lane, "static int direct_key_split(", "direct_key_split"),
        extract(lane, "static const char *json_obj_end(", "json_obj_end"),
        extract(lane, "static int up_asset_pickable(", "up_asset_pickable"),
        E7_FAKE.replace("@HEX64@", "ab" * 32),
        extract(lane, "static int up_ask_pc(", "up_ask_pc"),
    ]


def api2_parts(src, lane, cheat):
    def between(text, a, b):
        i = text.find(a)
        j = text.find(b, i + 1) if i >= 0 else -1
        if i < 0 or j < 0:
            fail("could not find %r .. %r in the source - has it been renamed?" % (a[:40], b[:40]))
        return text[i:j]
    return [
        extract(src, "static const int P4_GOLDHEN_PORTS[]", "p4_goldhen_port"),
        extract(src, "static int write_all(", "write_all"),
        extract(src, "static char *p4_heap_buf(", "p4_heap_buf"),
        extract(src, "static int p4_utf8_need(", "p4_utf8_need"),
        extract(src, "static void json_escape(", "json_escape"),
        extract(src, "typedef struct { char *b; size_t n, cap; int bad; } p4b_t;", "p4l_add"),
        extract(src, "static void ver_trim(", "ver_trim"),
        extract(src, "static int hexval(", "hexval"),
        extract(src, "static void url_decode(", "url_decode"),
        extract(src, "static const char *qparam_raw(", "qparam_fit"),
        extract(src, "static char *slurp(", "slurp"),
        extract(src, "static void mkparents(", "mkparents"),
        extract(src, "static void send_status(", "send_status"),
        extract(src, "static void send_json(", "send_json"),
        extract(cheat, "static int path_ext_is(", "path_ext_is"),
        extract(src, "static void p4_stem(", "p4_stem"),
        between(src, "#define PATH_TOO_LONG_JSON", "/* ?path=, percent-decoded once"),
        extract(src, "#define P4_PORTS_MAX", "p4_ports_parse"),
        extract(src, "static long long installed_app_pkg(", "installed_app_pkg"),
        extract(src, "static int app_pkg_facts(", "app_pkg_facts"),
        extract(src, "static int app_ids_json(", "app_ids_json"),
        extract(src, "#define PC_MAX 8", "pc_better"),
        between(lane, "typedef struct {\n    unsigned int       h[8];", "#define GH_BUF_BYTES"),
        extract(lane, "static ssize_t write_all_checked(", "write_all_checked"),
        extract(lane, "static int ver_cmp(", "ver_cmp"),
        extract(lane, "static void pms_sha256_init(", "sha256_file"),
        extract(src, "/* ONE STEP OF A DOWNLOAD JOB", "pms_name_is_bundled"),
        extract(lane, "static void dl_note_path(", "dl_taken_note"),
        extract(src, "static const char *p4_bundled_version(", "p4_bundled_version"),
        extract(src, "static void p4_note_digest(const char *dir, const char *name, char *out, size_t outsz) {",
                "p4_note_digest"),
        extract(src, "static unsigned be32(", "le16"),
        extract(src, "static void sfo_find(", "sfo_find"),
        extract(src, "#define KEPT_MEMO 64", "pkg_kept_facts"),
        extract(src, "static int hb_list_json(p4l_t *l) {", "hb_list_json"),
        extract(src, "/* THE PC THIS CONSOLE ASKS ABOUT A RELEASE BEFORE IT ASKS GITHUB", "pms_companion_failed"),
        extract(src, "/* ============================ PAYLOAD BOOKKEEPING", "p4_dlj_thread"),
        extract(src, "/* ============================ /api/payloads, SCHEMA api:2", "p4_companion_route"),
        extract(src, "/* GET /api/network, THE DEVICES CARD, AND GET /api/sources", "p4_sources_route"),
        extract(src, "/* ============================ THE api:2 WRITE ROUTES", "p4_path_is"),
        extract(src, "/* WHICH ROW A QUEUE VERB NAMES (3.99.5", "p4_queue_dl_verb"),
    ]


def api2_doc(outdir, name):
    data = io.open(os.path.join(outdir, name + ".json"), "rb").read()
    try:
        raw = data.decode("utf-8")
    except UnicodeDecodeError as e:              # a strict reader - the companion's - refuses it whole
        return "", None, "not UTF-8: %s" % e
    head, sep, body = raw.partition("\r\n\r\n")
    if not sep:
        return head, None, "no HTTP answer at all"
    try:
        return head, json.loads(body), ""
    except Exception as e:                       # a cut or invalid document
        return head, None, "%s: %s" % (e, body[:200])


def api2_checks(outdir, shas, ps5_keys):
    bad = []
    n = [0]

    def ok(c, what, why=""):
        n[0] += 1
        print("  %s %s%s" % ("ok  " if c else "FAIL", what, "" if c else ("  (%s)" % why if why else "")))
        if not c:
            bad.append(what)

    print("== the documents, read as JSON the way a page or a companion reads them ==")
    docs = {}
    for name in ("payloads1", "payloads2", "payloads3", "payloads_big", "payloads_gh65", "queue1", "queue2",
                 "dlstatus1", "apply1", "apply2", "apply3", "load1", "load2", "load3", "companion",
                 "payloads_job", "payloads_dismissed", "payloads_cancel", "queue_cancel", "payloads_error",
                 "payloads_running", "payloads_unpacking", "network", "sources", "payloads_fail_code",
                 "payloads_fail_drop", "payloads_fail_open", "payloads_fail_path", "payloads_fail_words",
                 "queue_fail_code"):
        head, doc, err = api2_doc(outdir, name)
        ok(doc is not None, "%s is one whole JSON document" % name, err)
        docs[name] = (head, doc)
    p1, p2 = docs["payloads1"][1] or {}, docs["payloads2"][1] or {}
    ok("Cache-Control: no-store" in docs["payloads2"][0], "a JSON answer is never cached (E6)")
    old_keys = ("ok", "on_console", "platform", "console", "shop_version", "source_here", "items",
                "hb_dir", "hb_root", "tls", "tls_stacks", "bundled", "status", "state")
    ok(all(k in p2 for k in old_keys), "every 3.99.4 key is still there",
       repr([k for k in old_keys if k not in p2]))
    ok(all(k in (p2.get("state") or {}) for k in ("live", "kept", "apps", "have", "taken")),
       "...and every 3.99.4 state list")
    ok(p2.get("api") == 2 and re.match(r"^[0-9a-f]{16}$", str(p2.get("sig") or "")) and
       re.match(r"^[0-9a-f]{16}$", str(p2.get("usig") or "")), "api:2 with a sig and a usig")
    ok(isinstance(p2.get("boot"), int) and isinstance(p2.get("up"), int) and p2.get("busy") == 0 and
       p2.get("job") is None and p2.get("game") == "", "boot, up, busy, game and no job")
    ok(p1.get("fp_pending", 0) > 0 and p1.get("usig") == "" and p2.get("fp_pending") == 0,
       "while files are still being named fp_pending says so and usig waits; then it is set")
    ok(p2.get("live_ports") == [8770] and p2.get("live_ports_asked") == [8770],
       "?ports=: 9090, GoldHEN's 2121 and 1337, a word and a repeat are never asked",
       repr((p2.get("live_ports"), p2.get("live_ports_asked"))))
    st = p2.get("state") or {}
    ok(st.get("live") == ["ftpsrv.elf"] and st.get("live_asked") == ["ftpsrv", "nanodns"],
       "live by the A1 rule (ftpsrv by its ran record), live_asked the bundle's stems",
       repr((st.get("live"), st.get("live_asked"))))
    have = {e.get("n"): e for e in st.get("have") or []}
    ok([e.get("n") for e in st.get("have") or []][:2] == ["ftpsrv.elf", "nanodns.elf"] and "ps4mount.elf" in have,
       "have[]: the bundled names first, then the rest")
    hf = have.get("ftpsrv.elf") or {}
    ok(hf.get("sha") == shas["new"] and hf.get("rv") == "1.17" and hf.get("vf") == "note" and
       hf.get("v") == "1.17" and hf.get("ns") == shas["new"] and hf.get("by") == "pc" and
       isinstance(hf.get("m"), int), "a have[] entry: its sha, the version of its bytes, its note's words",
       repr(hf))
    hd = have.get("nanodns.elf") or {}
    ok(hd.get("rv") == "0.4" and hd.get("vf") == "bundle", "the bundle's own bytes are named by the bundle row")
    ok((have.get("ps4mount.elf") or {}).get("rv") == "" and (have.get("ps4mount.elf") or {}).get("sha") == shas["unk"],
       "bytes nobody can name: a sha and no version")
    gh = {e.get("f"): e for e in st.get("gh") or []}
    ok(set(gh) == {"ftpsrv.elf", "ftpsrv-ps4.elf", "PKG-MUTANT-SHOP-PS4.elf"},
       "gh[]: every .elf in GoldHEN's folder, never a .bin", repr(sorted(gh)))
    g1, g2, g3 = gh.get("ftpsrv.elf") or {}, gh.get("ftpsrv-ps4.elf") or {}, gh.get("PKG-MUTANT-SHOP-PS4.elf") or {}
    ok(g1.get("n") == "ftpsrv" and g1.get("primary") is True and g2.get("primary") is False,
       "one primary per stem - the bundle's own name over another")
    ok(g1.get("rv") == "1.15-ng-stable" and g1.get("vf") == "known" and g2.get("rv") == "1.17",
       "each copy named by its own bytes, so two copies of one stem read two versions")
    ok(g3.get("n") == "pkg-mutant-shop" and g3.get("rv") == "3.99.9" and g3.get("vf") == "embedded",
       "our own ELF is named by the version string inside it (A3 step 0)", repr(g3))
    g3a = {e.get("f"): e for e in (p1.get("state") or {}).get("gh") or []}.get("PKG-MUTANT-SHOP-PS4.elf") or {}
    ok(g3a.get("sha") == "" and g3a.get("rv") == "", "...but not on the request that first saw it (no hashing there)")
    kept = st.get("kept") or []
    ok(len(kept) == 1 and kept[0].get("t") == "CUSA12345" and kept[0].get("ns") == shas["old"] and
       kept[0].get("v") == "v2.0" and "pv" in kept[0] and kept[0].get("s") == 256,
       "kept[]: the package's own title id from its header, its note's sha", repr(kept))
    tk = st.get("taken") or []
    ok(len(tk) == 1 and tk[0].get("t") == "cusa12345" and tk[0].get("ns") == shas["old"] and
       tk[0].get("by") == "pc" and isinstance(tk[0].get("m"), int), "taken[]: the note's sha, by and mtime")
    rn = st.get("ran") or []
    ok(len(rn) == 1 and rn[0].get("n") == "ftpsrv" and rn[0].get("now") is True and rn[0].get("rv") == "1.17",
       "ran[]: what this app started, named by its bytes, `now` this boot", repr(rn))
    ok(sorted(st.get("apps") or []) == ["CUSA12345", "CUSA99999"], "apps: the titles with their app.pkg")
    ast = st.get("apps_st") or []
    ok(len(ast) == 1 and ast[0].get("t") == "CUSA12345" and ast[0].get("k") == "pkg" and ast[0].get("s") == 8,
       "apps_st: only the asked titles that are installed, by the stat of their app.pkg", repr(ast))
    p3 = docs["payloads3"][1] or {}
    ok(p3.get("unchanged") is True and p3.get("sig") == p2.get("sig") and "state" not in p3,
       "?sig= with nothing moved: the short answer, never the document", repr(p3)[:200])
    big = docs["payloads_big"][1] or {}
    bk = (big.get("state") or {}).get("kept") or []
    ok("kept" in (big.get("truncated") or []) and 0 < len(bk) <= 512 and all("t" in e for e in bk),
       "600 packages: the list stops at a whole entry and says so in `truncated`",
       repr((big.get("truncated"), len(bk))))

    g69 = docs["payloads_gh65"][1] or {}
    gl = (g69.get("state") or {}).get("gh") or []
    ok("gh" in (g69.get("truncated") or []) and len(gl) == 64 and all(e.get("f") and e.get("n") for e in gl),
       "gh[] past its 64 entries: 64 whole ones and `truncated`, never an empty list",
       repr((g69.get("truncated"), len(gl))))
    flags = [e.get("primary") is True for e in gl]
    ok(flags == sorted(flags, reverse=True), "...every primary before any other copy")
    want = set(["a%02d.elf" % i for i in range(60)] + ["zeta_9.elf"])
    ok(set(e.get("f") for e in gl if e.get("primary") is True) == want,
       "...each stem's primary decided over the WHOLE folder: zeta's newest, read past the 64th file",
       repr(sorted(set(e.get("f") for e in gl if e.get("primary") is True) ^ want)[:6]))
    ok(not [e for e in gl if e.get("primary") is not True and e.get("f") in want] and
       not [e for e in gl if e.get("f") == "PKG-MUTANT-SHOP.elf" and e.get("primary") is not False],
       "...and every other copy, the PS5's build of the shop included, is primary:false")

    print("== the download job: its queue row, its status ==")
    q1 = docs["queue1"][1] or {}
    rows = [t for t in q1.get("tasks") or [] if t.get("lane") == "console-fetch"]
    ok(len(rows) == 1, "a PHB download is a queue row of its own", repr(q1)[:300])
    if rows:
        r0 = rows[0]
        ph = r0.get("phb") or {}
        ok(r0.get("id") == "console-dl-7" and "title_id" not in r0 and r0.get("state") == "playable" and
           r0.get("name") == "FTP server" and r0.get("item") == "ftpsrv-ps4",
           "console-dl-<n>, no title_id (no page takes it for a game's), its title")
        ks = [(s.get("k"), s.get("state")) for s in ph.get("steps") or []]
        ok(ks == [("download", "done"), ("note", "done"), ("stage", "done"), ("restart", "skipped")],
           "its steps: downloaded, noted, staged, and the restart this console cannot do", repr(ks))
        ok(ph.get("outcome") == "staged" and ph.get("next") == "restart-console" and ph.get("staged_how") == "idle"
           and ph.get("tag") == "1.17", "staged, and what is left to do: restart the console", repr(ph)[:300])
    q2 = docs["queue2"][1] or {}
    ok(not [t for t in q2.get("tasks") or [] if t.get("lane") == "console-fetch"], "a dismissed row is gone")
    pj = (docs["payloads_job"][1] or {}).get("job") or {}
    ok(pj.get("id") == 7 and pj.get("state") == "done" and pj.get("tag") == "1.17" and
       pj.get("outcome") == "staged" and pj.get("staged_how") == "idle" and pj.get("next") == "restart-console",
       "A1's job says what its queue row says: the tag, staged, how, and what is left (0.7.1)", repr(pj)[:400])
    ok(list(pj) == ps5_keys,
       "...in the PS5's shape, key for key and in its order - read out of the PS5's server.c, not copied here",
       repr((list(pj), ps5_keys)))
    ok(pj.get("n") == "ftpsrv.elf" and pj.get("err") == "",
       "...`n` the file it landed under, and no `err` for a job that did not fail", repr(pj)[:400])
    pd = docs["payloads_dismissed"][1] or {}
    ok("job" in pd and pd.get("job") is None,
       "a job dismissed on the console, once it has stopped, is job:null in A1 - every PC's mirror drops it",
       repr(pd.get("job"))[:200])
    pcj = (docs["payloads_cancel"][1] or {}).get("job") or {}
    ok(pcj.get("id") == 20 and pcj.get("state") == "canceled" and pcj.get("outcome") == "" and
       [(s.get("k"), s.get("state")) for s in pcj.get("steps") or []] == [("download", "error")],
       "a canceled download reads canceled in A1 - the PS5's word, never idle", repr(pcj)[:300])
    ok(pcj.get("err") == "" and "err" in pcj,
       "...with no `err`: a cancel is not a failure, though its sentence says it did not finish", repr(pcj)[:300])
    pe = (docs["payloads_error"][1] or {}).get("job") or {}
    ok(pe.get("id") == 19 and pe.get("state") == "error" and pe.get("outcome") == "failed" and
       pe.get("n") == "ftpsrv-bad.elf" and
       pe.get("err") == "The download does not match what the project published - it was not kept.",
       "a failed download's `err` is this console's own sentence and `n` the file it was landing under - "
       "what the PS5 sends, so a PC's mirror can say why it failed (0.7.1)", repr(pe)[:400])
    ok(list(pe) == ps5_keys, "...in the same shape", repr(list(pe)))
    # THE SAME JOB WHILE IT RAN: `err` is a failed job's sentence and "" otherwise - "Downloading" and
    # "Unpacking" are what a job is doing, not why it failed (0.7.1)
    prn = (docs["payloads_running"][1] or {}).get("job") or {}
    ok(prn.get("id") == 19 and prn.get("state") == "downloading" and prn.get("n") == "ftpsrv-bad.elf" and
       prn.get("err") == "" and prn.get("outcome") == "",
       "A1's job while it is still downloading: `n` already the file it lands under, and no `err` - what "
       "it is doing is not a failure (0.7.1)", repr(prn)[:400])
    ok(list(prn) == ps5_keys, "...in the PS5's shape while it runs", repr(list(prn)))
    pun = (docs["payloads_unpacking"][1] or {}).get("job") or {}
    ok(pun.get("id") == 8 and pun.get("state") == "installing" and pun.get("err") == "" and "n" in pun,
       "...nor while it unpacks an archive", repr(pun)[:400])
    # A DOWNLOAD THE TRANSPORT GAVE UP ON: `err`, its step and its queue row say why in the words
    # pms_plain_words gives the PS5's dl_worker - never a code or a path (the raw words are in the log,
    # checked in the program)
    FAILS = (("payloads_fail_code", 30, "this console's connection to that site failed"),
             ("payloads_fail_drop", 31, "the connection dropped at 1234 bytes"),
             ("payloads_fail_open", 32, "the file could not be created on that drive"),
             ("payloads_fail_path", 33, "the file could not be created on that drive"),
             ("payloads_fail_words", 34, "this console could not open a connection to that site - try again "
                                         "in a moment"))
    for name, jid, words in FAILS:
        fj = (docs[name][1] or {}).get("job") or {}
        want = "The download did not finish (%s)." % words
        fsteps = fj.get("steps") or []
        ok(fj.get("id") == jid and fj.get("state") == "error" and fj.get("outcome") == "failed" and
           fj.get("err") == want and [(s.get("k"), s.get("state"), s.get("msg")) for s in fsteps] ==
           [("download", "error", want)],
           "a failed download's `err` and its step say %r - plain words, the PS5's sentence (%s)" % (want, name),
           repr(fj)[:400])
        words_said = [fj.get("err") or ""] + [s.get("msg") or "" for s in fsteps]
        ok(not [w for w in words_said if re.search(r"0x[0-9a-fA-F]", w) or "/mnt/" in w or "/data/" in w],
           "...no code and no path in any of its words (%s)" % name, repr(words_said))
    qf = [t for t in (docs["queue_fail_code"][1] or {}).get("tasks") or [] if t.get("lane") == "console-fetch"]
    ok(len(qf) == 1 and qf[0].get("state") == "error" and
       qf[0].get("msg") == "The download did not finish (this console's connection to that site failed)." and
       [s.get("msg") for s in (qf[0].get("phb") or {}).get("steps") or []] ==
       ["The download did not finish (this console's connection to that site failed)."],
       "...and this console's own Queue row says the same plain sentence", repr(qf)[:400])
    qc = [t for t in (docs["queue_cancel"][1] or {}).get("tasks") or [] if t.get("lane") == "console-fetch"]
    ok(len(qc) == 1 and qc[0].get("state") == "canceled" and qc[0].get("id") == "console-dl-20",
       "...and its queue row says canceled, as it always did", repr(qc)[:300])
    ds = docs["dlstatus1"][1] or {}
    ok(ds.get("job_id") == 7 and ds.get("state") == "done" and ds.get("outcome") == "staged" and
       ds.get("restart") == "unsupported" and ds.get("why") == "ps4-cannot-stop" and
       ds.get("staged") == "/data/payloads/ftpsrv.elf" and ds.get("sha") == shas["new"] and
       str(ds.get("path") or "").endswith("/ftpsrv.elf") and len(ds.get("steps") or []) == 4,
       "/api/download/status: the 3.99.4 keys, the steps, what it staged and why it did not restart",
       repr(ds)[:400])

    print("== the write routes' answers ==")
    a1, a2, a3 = docs["apply1"][1] or {}, docs["apply2"][1] or {}, docs["apply3"][1] or {}
    ok(a1.get("ok") is True and a1.get("restart") == "skipped" and a1.get("staged") == "/data/payloads/ftpsrv.elf"
       and a1.get("sha") == shas["new"] and a1.get("tag") == "1.18" and a1.get("running") is True and
       [s.get("k") for s in a1.get("steps") or []] == ["note", "stage"], "apply: noted and staged", repr(a1))
    ok(a2.get("restart") == "unsupported" and a2.get("why") == "ps4-cannot-stop" and a2.get("message") and
       "restart" in [s.get("k") for s in a2.get("steps") or []], "apply restart=1: unsupported, said in words")
    ok(a3.get("ok") is True and a3.get("restart") == "unsupported" and a3.get("sha") == "" and
       a3.get("steps") == [{"k": "restart", "state": "skipped"}], "apply stage=0: nothing vetted or noted",
       repr(a3))

    print("== Run's answers ==")
    l1, l2, l3 = docs["load1"][1] or {}, docs["load2"][1] or {}, docs["load3"][1] or {}
    ok(l1.get("ok") is True and l1.get("staged") is False and l1.get("why") == "slot-newer" and
       l1.get("ran") == "ftpsrv.elf" and l1.get("version") == "1.17", "GoldHEN's newer copy was the one sent",
       repr(l1))
    ok(l2.get("staged") is True and "why" not in l2, "PB_DIR's newer copy went into GoldHEN's folder")
    ok(l3.get("why") == "slot-unknown", "a copy nobody can name: slot-unknown")

    print("== the PCs, in one order ==")
    co = docs["companion"][1] or {}
    ok(co.get("urls") == ["http://10.0.0.5:8710", "http://10.0.0.9:8710", "http://10.0.0.70:8710"] and
       co.get("url") == "http://10.0.0.5:8710", "the newest build first, then the lowest address; a quiet one gone",
       repr(co.get("urls")))
    ok([(p.get("name"), p.get("ver")) for p in co.get("pcs") or []] ==
       [("ASUS-LAP", "3.99.5"), ("B-PC", "3.99.5"), ("CASITA", "3.99.4")], "pcs: each one's name and version")

    print("== the Devices card and the header's source bar: every PC, each under its own name ==")
    odd = 'Xavy\'s "PC" \\ one'
    nw = docs["network"][1] or {}
    peers = nw.get("peers") or []
    ok([p.get("id") for p in peers] == ["10.0.3.%d" % i for i in range(1, 8)],
       "/api/network lists every PC heard from in ten minutes - none dropped for room, the quiet one gone",
       repr([p.get("id") for p in peers]))
    two = [p for p in peers if p.get("id") == "10.0.3.2"]
    ok(bool(two) and two[0].get("name") == odd and two[0].get("url") == "http://10.0.3.2:8710",
       "...a PC's own name whole - its quote and backslash escaped, a control byte and a broken one dropped",
       repr(two))
    so = docs["sources"][1] or {}
    names = [s.get("name") for s in so.get("sources") or []]
    ok(names[:2] == ["this PS4", "ASUS-LAP"] and len(names) == 8 and odd in names and
       all(s.get("ok") is True for s in so.get("sources") or []),
       "/api/sources: this console, then every PC heard from, each under its own name", repr(names))
    print("\n%d JSON check(s), %d failure(s)" % (n[0], len(bad)))
    return bad


def main(argv):
    src_path, lane_path, ps5_path = SRC, LANE, PS5_SRC
    only = None
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--src" and args:
            src_path = args.pop(0)
        elif a == "--lane" and args:
            lane_path = args.pop(0)
        elif a == "--ps5" and args:
            ps5_path = args.pop(0)
        elif a == "--only" and args:
            only = args.pop(0)
        else:
            fail("unknown argument %r" % a)
    src = io.open(src_path, encoding="utf-8").read()
    lane = io.open(lane_path, encoding="utf-8").read()
    cheat = io.open(CHEAT, encoding="utf-8").read()

    for b in route_checks(src):
        fail(b)
    for b in worker_checks(src):
        fail(b)
    print("ok   the sha worker sets no thread priority and gives way between chunks (A4 as amended for "
          "the PS4)")
    # E7's switches where the lane sees them: reported now, failed at the end, so the e7 program below
    # still shows what the lane does with them
    e7_bad = e7_order_checks(src)
    for b in e7_bad:
        print("FAIL: %s" % b)
    if not e7_bad:
        print("ok   E7's switches, its platform and both helpers sit in the E7 block above "
              "#include \"github_lane.h\", where the shared lane sees them")
    ps5_keys = ps5_job_keys(io.open(ps5_path, encoding="utf-8").read() if os.path.exists(ps5_path) else "")
    if (not ps5_keys or ps5_keys[0] != "id" or not {"state", "item", "steps"} <= set(ps5_keys) or
            len(set(ps5_keys)) != len(ps5_keys)):
        fail("could not read A1's job keys out of the PS5's server.c (%s) - has its emitter changed?" % ps5_path)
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
        extract(src, "static void p4_stem(", "p4_stem"),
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
        extract(src, "static int p4_utf8_need(", "p4_utf8_need"),
        extract(src, "static void json_escape(", "json_escape"),
        extract(src, "typedef struct { char *b; size_t n, cap; int bad; } p4b_t;", "p4l_add"),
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
        extract(src, "static int p4_path_is(", "p4_path_is"),
        extract(src, "static void post_dispatch(", "post_dispatch"),
        # payloads_place and what it needs
        extract(cheat, "static int path_ext_is(", "path_ext_is"),
        extract(src, "#define P4_UPLOAD_TEMP", "p4_payload_name_fix"),
        extract(src, "static int p4_copy_replace(", "p4_copy_replace"),
        extract(src, "static void p4_stem(", "p4_stem"),
        extract(src, "#define P4_OURS_STEM", "p4_ours_ps4_name"),
        PLACE_STUBS,
        extract(src, "static void payloads_place(", "payloads_place"),
        # 3.99.5: the boot keep rule moved out of pb_deploy_all into shared/pms_keep.h, which
        # tools/test_boot_keep_c.py drives directly (G2.2). pb_deploy_all now depends on the whole
        # api:2 infrastructure (the sha cache, the journal, pms_keep_decide) and can no longer be
        # lifted as a small standalone program, so its keep test lives in test_boot_keep_c now.
    ]

    # PATH_TOO_LONG_JSON is defined in GATE_PRELUDE; it must match the console's.
    if ("That file name is too long for the console. Shorten it and send it again."
            not in src):
        fail("server_ps4.c no longer carries the path_too_long sentence the gate program pins")

    cc = shutil.which("gcc") or shutil.which("cc") or shutil.which("clang")
    if not cc:
        if e7_bad:
            fail("E7's switches are not where the shared lane sees them: %s" % "; ".join(e7_bad))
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
        a2_root = os.path.join(tmp, "api2root").replace("\\", "/")
        a2_out = os.path.join(tmp, "api2out").replace("\\", "/")
        os.makedirs(a2_root)
        os.makedirs(a2_out)
        shas = {"ftp": hashlib.sha256(b"\x7fELF FTPSRV BUNDLED BUILD 1.16").hexdigest(),
                "dns": hashlib.sha256(b"\x7fELF NANODNS BUNDLED BUILD 0.4").hexdigest(),
                "old": hashlib.sha256(b"\x7fELF FTPSRV OLD 1.15").hexdigest(),
                "new": hashlib.sha256(b"\x7fELF FTPSRV 1.17 FROM A PRESS").hexdigest(),
                "unk": hashlib.sha256(b"\x7fELF FTPSRV SOMEBODY'S OWN BUILD").hexdigest()}
        a2_code = (API2_PRELUDE.replace("@ROOT@", a2_root).replace("@OUT@", a2_out)
                   + "\n\n".join(api2_parts(src, lane, cheat)) + API2_MAIN)
        a2_code = (a2_code.replace("@SHA_FTP_OLD@", shas["old"]).replace("@SHA_FTP@", shas["ftp"])
                   .replace("@SHA_DNS@", shas["dns"]))
        loader_code = (LOADER_PRE + extract(src, "static char *p4_heap_buf(", "p4_heap_buf") + "\n\n" +
                       extract(src, "static int gh_send_payload(", "gh_send_payload") + LOADER_MAIN)
        e7_code = E7_PRE + "\n\n".join(e7_parts(src, lane, cheat)) + E7_MAIN
        for name, prog, what, extra in (("guards", code, "the lifted Send guards", ["-I" + SHARED]),
                                        ("web", web_code, "the lifted web-file lane", []),
                                        ("gate", gate_code, "the lifted N1-N5 gate", ["-pthread"]),
                                        ("upload", up_code, "the lifted upload lane", ["-pthread"]),
                                        ("api2", a2_code, "the lifted api:2 payload bookkeeping",
                                         ["-pthread", "-I" + SHARED, "-D__USE_MINGW_ANSI_STDIO=1"]),
                                        ("loader", loader_code, "the lifted loader hand-over", []),
                                        ("e7", e7_code, "the lifted E7 ask, in this console's file order",
                                         ["-pthread", "-I" + SHARED])):
            if only and name != only:
                continue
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
        bad = api2_checks(a2_out, shas, ps5_keys) if (not only or only == "api2") else []
        if bad:
            fail("the api:2 documents are not what the contract says: %s" % "; ".join(bad[:6]))
        if e7_bad:
            fail("E7's switches are not where the shared lane sees them: %s" % "; ".join(e7_bad))
        print("PASS: the PS4 payload's own Send guards, web-file lane, upload lane, api:2 "
              "bookkeeping, loader hand-over and E7 ask behave")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
