# -*- coding: utf-8 -*-
"""Gate: the on-console servers must never be able to stop answering because a PC is switched off.

WHAT THIS IS ABOUT, MEASURED ON HARDWARE 2026-10-02.

The owner's laptop was off. The PS5 shop then did not work at all: the page would not load, the
browser left the bare URL in its title bar, and re-running the ELF said "already running" because
the port was still bound the whole time. A second, perfectly healthy PC on the same network did not
help. The PS4 was fine throughout. Starting the laptop fixed the PS5 instantly.

The cause was one line. ps5-app/onconsole/server.c serves every request INLINE on a single accept
loop, and /api/library merges each registered companion's library over HTTP from that loop. The
helper that does it set SO_RCVTIMEO and SO_SNDTIMEO and then called a plain blocking connect() -
and those two options bound read() and write(), NOT connect(). These headers are FreeBSD 11.4,
where an unanswered SYN runs net.inet.tcp.keepinit: 75 seconds. Worse, that loop was the ONE reader
of the companion table that did not apply the staleness rule every other reader applied, so a
laptop last seen hours earlier was still dialled on every cache miss. A healthy second PC could not
help because the loop blocks on the dead entry before it ever reaches the live one.

So this gate pins the invariants that keep the consoles independent of any PC:

  1. No raw connect() anywhere in the PS5 server. Every one goes through connect_deadline().
  2. The loop that dials companions skips the ones that have gone quiet, and has a total budget.
  3. The companion list handed to the page drops stale entries - it is what the page spends four
     seconds per entry on before falling back to the console's own API.
  4. The POST body read accounts for where the body STARTS inside the request buffer (and for the
     NUL after it), takes its length from a real Content-Length header line, and finishes inside one
     deadline - a body that did not arrive in full is answered 408 and a header that never ended
     431, and neither is ever handed to a handler.
  5. The console can always serve its own UI, from the copy inside the ELF, when the disk will not.
 10. The network-safety rule set N1-N5 holds on both consoles.
 11. The two consoles give ONE answer per code: the same sentence for each fs/write refusal, the same
     status and code for an unknown file operation, the same delete boundary and words, the same
     refusal of a header holding a NUL, the same host validator and origin cap, Vary: Origin on every
     answer. Each console is compared with the other, so whichever one drifts is named.

Each of these has been perturbed and watched go red. A gate nobody has seen fail is not a gate.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# PMS_SERVER_C points the gate at another copy of the PS5 server - how its checks are perturbed and
# watched fail without touching the real file.
PS5 = os.environ.get("PMS_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
PS4 = os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")

fails = []
n = 0


def ok(cond, what, detail=""):
    global n
    n += 1
    if not cond:
        fails.append("%s%s" % (what, (" - " + detail) if detail else ""))


def read(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def strip_comments(src):
    """Comments quote the old code on purpose; they must not satisfy a check.

    NEWLINES ARE KEPT. Collapsing a block comment to a single space renumbers every line after it,
    and this gate prints line numbers for a person to go and look at - the first run of it pointed
    at two lines that had nothing whatever to do with the finding."""
    def blank(m):
        return "\n" * m.group(0).count("\n")
    src = re.sub(r"/\*.*?\*/", blank, src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


def c_literals_joined(code):
    """C string literals that the compiler joins - across lines, line continuations and blanks - joined
    here too, so a sentence split over three source lines can be compared as one."""
    return re.sub(r'"[ \t]*\\?[ \t]*(?:\n[ \t]*)*"', "", code)


def details_of(joined, code):
    """Every `detail` sentence a server answers the JSON error `code` with, as written in the source."""
    out = set()
    pat = re.compile(r'\\"error\\":\\"%s\\"((?:(?!\\"error\\").){0,200}?)\\"detail\\":\\"(.*?)\\"[,}]'
                     % re.escape(code))
    for m in pat.finditer(joined):
        out.add(m.group(2))
    return out


def main():
    import io as _io2
    ps5 = read(PS5)
    ps5_code = strip_comments(ps5)
    ps4 = read(PS4)
    ps4_code = strip_comments(ps4)

    # ---- 1. EVERY OUTBOUND CONNECT IS BOUNDED ---------------------------------------------------
    ok("static int connect_deadline(" in ps5_code,
       "the PS5 server has a connect() with a deadline")
    ok("O_NONBLOCK" in ps5_code and "SO_ERROR" in ps5_code,
       "...implemented as a non-blocking connect checked for its real error",
       "SO_RCVTIMEO/SO_SNDTIMEO do not bound connect(); only this does")

    # A raw `connect(` that is not the one inside connect_deadline, and not a UDP route lookup.
    lines = ps5_code.splitlines()
    # The one raw connect() that MUST exist is the one inside connect_deadline itself. Find its
    # body so hits within it are not reported - matching only on the text of the line missed it,
    # because that line reads plainly `int rc = connect(s, sa, slen);`.
    helper_lo = helper_hi = -1
    hstart = ps5_code.find("static int connect_deadline(")
    if hstart >= 0:
        hend = ps5_code.find("\nstatic ", hstart + 10)
        helper_lo = ps5_code[:hstart].count("\n")
        helper_hi = ps5_code[:hend if hend > 0 else len(ps5_code)].count("\n")
    offenders = []
    for m in re.finditer(r"(?<![a-z_])connect\s*\(", ps5_code):
        ln = ps5_code[:m.start()].count("\n")
        text = lines[ln] if ln < len(lines) else ""
        if "connect_deadline" in text:
            continue                       # a call TO the helper
        if helper_lo <= ln <= helper_hi:
            continue                       # the helper's own, which is the whole point of it
        # lan_ip_str() connects a SOCK_DGRAM socket to read the routing table. No packet is sent
        # and no handshake happens, so it cannot block; it is the one legitimate raw connect.
        ctx = "\n".join(lines[max(0, ln - 12):ln + 1])
        if "SOCK_DGRAM" in ctx:
            continue
        offenders.append(ln + 1)
    ok(not offenders,
       "no raw connect() is left in the PS5 server - they all go through the deadline",
       "lines %s" % offenders)

    # ---- 2. THE DIAL LOOP ------------------------------------------------------------------------
    ok("#define PC_DIAL_STALE_MS" in ps5_code,
       "there is a separate, shorter silence before a companion stops being dialled")
    ok("PC_DIAL_STALE_MS" in ps5_code and "PC_FAIL_BACKOFF_MS" in ps5_code,
       "...and a backoff after one that refuses")
    ok("#define PEER_MERGE_BUDGET_MS" in ps5_code,
       "...and a ceiling on the whole merge, whatever the table holds")

    merge = ps5_code.split("merge_pc_library(local_copy[i].ip", 1)
    ok(len(merge) == 2, "the companion merge loop is where it was expected")
    if len(merge) == 2:
        before = merge[0][-1400:]
        ok("PC_DIAL_STALE_MS" in before,
           "the loop that DIALS a companion skips the ones that have gone quiet",
           "this was the one reader of the table without the rule, and the only one that opens a socket")
        ok("PC_FAIL_BACKOFF_MS" in before,
           "...and does not re-dial one that just refused")
        ok("PEER_MERGE_BUDGET_MS" in before,
           "...and gives up on the rest once the merge has cost enough")

    # ---- 3. WHAT THE PAGE IS OFFERED -------------------------------------------------------------
    for src, code, name in ((PS5, ps5_code, "PS5"), (PS4, ps4_code, "PS4")):
        head = code.split('"/api/companion"', 1)
        if len(head) == 2:
            body = head[1][:2200]
            ok("PC_STALE_MS" in body,
               "%s /api/companion drops companions that have gone quiet" % name,
               "the page spends four seconds on each one before it gives up")
    srcs = ps4_code.split('"/api/sources"', 1)
    if len(srcs) == 2:
        ok("PC_STALE_MS" in srcs[1][:1200],
           "PS4 /api/sources does not show a green light for a PC that left")

    # ---- 4. THE POST BODY ------------------------------------------------------------------------
    ok("POST_BODY_MAX" in ps5_code, "the PS5 server caps how large a POST body may be")
    # The accept loop's OWN body read - post_body_read, which it hands its 8 KB request buffer -
    # not the first content-length in the file: there are five, and the one this is about is the
    # request buffer on the serving path.
    ok("const char *body = post_body_read(cl, buf, n, (int)sizeof(buf), &heap);" in ps5_code,
       "the accept loop reads a POST body through post_body_read, handing it the request buffer's "
       "real size", "the room test below is only as good as the size it is given")
    pb = ps5_code.split("static const char *post_body_read(", 1)
    ok(len(pb) == 2, "the POST body read is where it was expected")
    post = (pb[1].split("\n}\n", 1)[0].split("int lr = req_content_length(buf, (int)(body - buf), &want);", 1)
            if len(pb) == 2 else [])
    ok(len(post) == 2, "the POST body read takes its length from req_content_length",
       "atoi wrapped: Content-Length 4294967296 read as 0 and 4294967297 as 1 - an empty or one-byte body handed on")
    if len(post) == 2:
        blk = post[1]
        # THE `room =` LINE ITSELF, EXACTLY, not "is (body - buf) mentioned anywhere near here". The
        # first version of this check asked the looser question and happily passed with the
        # subtraction deleted - because `int have = n - (int)(body - buf);` two lines up still
        # matched it - and the second still passed with the "- 1" gone, which is a body exactly the
        # room's length writing its NUL one byte past the accept loop's 8 KB stack array. The defect
        # it is supposed to catch is a remote stack overflow, so it gets the exact question.
        room_line = ""
        for ln_ in blk.splitlines():
            if re.search(r"\broom\s*=", ln_) and "bufsz" in ln_:
                room_line = ln_.strip()
                break
        ok(room_line == "int room = bufsz - 1 - (int)(body - buf);",
           "the POST body read measures the room LEFT after the headers, less one byte for the NUL",
           "comparing Content-Length against the WHOLE buffer overflows it by the header length, and "
           "without the - 1 by one byte; room line was %r" % (room_line or "(not found)"))
        ok("413" in blk, "...and refuses one that is too large rather than writing past the end")
        # THE LENGTH IS A HEADER'S, AND THE BODY HAS A DEADLINE. The first "content-length:"
        # anywhere used to win - an X-Content-Length: header, or the words in the request target -
        # and each body read kept the 8 s timeout with no total, so a client trickling one byte
        # every 7.9 s held this single accept loop for as long as it liked.
        rcl = ps5_code.split("static int req_content_length(", 1)
        rcl = rcl[1].split("\n}\n", 1)[0] if len(rcl) == 2 else ""
        ok("req[i - 1] != '\\n'" in rcl and "i + (int)nl <= header_len" in rcl and
           "if (v > FS_WRITE_MAX_LEN) return -1;" in rcl,
           "...takes Content-Length only from the start of a line inside the header, as a bounded number",
           "an X-Content-Length: header or the request target set the body length")
        ok("if (lr < 0 || want > POST_BODY_MAX) {" in blk and "atoi(" not in pb[1].split("\n}\n", 1)[0],
           "...and answers 413 for a length that is not one, or is over POST_BODY_MAX - never atoi")
        ok("read_body_within(cl, body, have, blen)" in blk,
           "...and reads the body inside one deadline",
           "a body trickled a byte at a time held the accept loop with no total")
        # A BODY THAT DID NOT ARRIVE IS NOT A SHORTER BODY. Cut off by that deadline, it was handed
        # on as if whole, and the handlers default what is missing: a cheat toggle cut after its
        # index read on=1 and turned the cheat on.
        tail = blk.split("read_body_within(cl, body, have, blen)", 1)[-1]
        ok(re.search(r"if \(have < blen\) \{\s*send_status\(cl, \"408 Request Timeout\"[^;]*;\s*return NULL;",
                     tail) is not None,
           "...and answers 408 for a body that did not arrive in full",
           "a body cut off by the deadline or a read error reached the handler with defaults filled in")
    if len(pb) == 2:
        fn = pb[1].split("\n}\n", 1)[0]
        # A HEADER THAT NEVER ENDED IS NOT A REQUEST: its Content-Length may be in the part that never
        # came, and a header over 8 KB cannot be made to fit by sending it again - so 431, as the
        # upload route answers it, not 408 "try again". And a bare blank line ends a header here as
        # it does in read_request_head, or a tool's request was told 408 for ever.
        ok(re.search(r'if \(!body\) \{\s*send_status\(cl, "431 Request Header Fields Too Large", '
                     r'"application/json",\s*HEADER_INCOMPLETE_JSON\);\s*refuse_drain\(cl, buf, n\);\s*'
                     r'return NULL;', fn) is not None,
           "...answers 431 header_incomplete for a header that never ended, drained",
           "a header over 8 KB was told 408 'try again', which can never succeed")
        ok(fn.count("refuse_drain(cl, buf, n);") == 3,
           "...and drains its 431, 413 and 503, so a client still sending reads them rather than a reset")
        ok("header_end(buf, n, &hdr_gap)" in fn and "hdr_end + hdr_gap" in fn,
           "...and takes the body from after the first blank line of either kind (header_end)",
           "post_body_read must find the body through the one header-end rule")
    # One helper decides where a header ends, for the upload, the check and the generic POST alike:
    # the first "\r\n\r\n" OR a bare "\n\n", whichever comes first. A reader that looked only for
    # "\r\n\r\n" told a bare-"\n\n" upload 431 for ever, and mistook a "\r\n\r\n" inside the body.
    he = ps5_code.split("static char *header_end(", 1)
    ok(len(he) == 2, "there is one header_end helper")
    if len(he) == 2:
        fn = he[1].split("\n}\n", 1)[0]
        ok("for (int i = 0; i + 1 < n; i++) {" in fn and "buf[i] == '\\n' && buf[i + 1] == '\\n'" in fn and
           "buf[i + 2] == '\\r'" in fn and "strstr(" not in fn,
           "header_end returns the first blank line of either kind, reading every byte",
           "a bare \\n\\n must end a header, the earliest blank line wins, and a NUL must not hide one")
    ok('char *he = strstr(buf, "\\r\\n\\r\\n");' not in ps5_code,
       "no route finds a header end with strstr(\"\\r\\n\\r\\n\") any more - all go through header_end",
       "the upload used to look for \\r\\n\\r\\n alone and disagree with the body reader")
    ok("if (body) handle_post(cl, path, body);" in ps5_code and
       "handle_post(cl, path, body ? body : \"\")" not in ps5_code,
       "...and the accept loop calls handle_post only with a body that arrived whole")
    rb = ps5_code.split("static int read_body_within(", 1)
    ok(len(rb) == 2 and "#define REQ_BODY_DEADLINE_MS" in ps5_code,
       "the PS5 server has a deadline for a whole POST body")
    if len(rb) == 2:
        fn = rb[1].split("\n}\n", 1)[0]
        ok("REQ_BODY_DEADLINE_MS - (now_ms_local() - t0)" in fn and "SO_RCVTIMEO" in fn,
           "...enforced on EVERY read, with the time that is left",
           "checked only between reads, each read still waits the full 8 s")

    # ---- 5. THE CONSOLE CAN ALWAYS SHOW ITS OWN PAGE ---------------------------------------------
    ok("serve_embedded(" in ps5_code,
       "the PS5 can serve the UI from inside the ELF when the disk will not")
    stat = ps5_code.split("static void serve_static(", 1)
    if len(stat) == 2:
        # the whole function, not its first 900 characters: 3.99.4 serves the gzip copy first
        ok("serve_embedded(" in stat[1].split("\n}\n", 1)[0],
           "...and serve_static actually falls back to it before answering 404")

    # ---- 6. THE CONSOLE'S OWN ADDRESS ------------------------------------------------------------
    lan = ps5_code.split("const char *lan_ip_str(void) {", 1)
    if len(lan) == 2:
        blk = lan[1][:1200]
        ok('strcmp(ip, "127.0.0.1")' in blk,
           "the console never remembers the loopback fallback as its own LAN address",
           "it is published to every PC as where to reach this console")

    # ---- 7. AND THE PS4 KEEPS THE SHAPE THAT MADE IT IMMUNE ---------------------------------------
    ok("pthread_create(&t, &at, conn_thread, c)" in ps4_code
       or "conn_thread" in ps4_code,
       "the PS4 still gives every connection its own thread",
       "that is the only reason it survived the fault this gate is about")

    # ---- 8. THE BYTES MOVE AT THE SPEED OF THE CABLE ---------------------------------------------
    # Measured on this hardware 2026-10-02. A 128 MB write to the PS5's /mnt/ext1: 42.7 MB/s with a
    # 64 KB buffer, 78.6 with 1 MB, 108.7 with 1 MB plus socket buffers - which is the link, and the
    # same speed the console reads at. /data went 16.1 -> 74.3. None of this is visible in any test
    # that only asks whether a transfer SUCCEEDS, so it is pinned here.
    for name, code in (("PS5", ps5_code), ("PS4", ps4_code)):
        ok("SO_RCVBUF" in code and "SO_SNDBUF" in code,
           "%s asks for a real socket buffer" % name,
           "without it the same transfer runs at 78.6 MB/s instead of 108.7")
    ok("#define COPY_BUF_BYTES (1 << 20)" in ps5_code,
       "the PS5 moves a megabyte per syscall on a bulk path",
       "64 KB costs 16x the read/write pairs and most of the throughput")
    ok("#define DL_BUF         (1 << 20)" in ps5_code or "#define DL_BUF (1 << 20)" in ps5_code,
       "...and so does the path it DOWNLOADS a game through",
       "the listening socket's buffers do not reach an outbound socket; this one is its own")
    dl = ps5_code.split("static int tcp_connect_host(", 1)
    if len(dl) == 2:
        ok("SO_RCVBUF" in dl[1][:900],
           "the console's own download socket gets a receive window",
           "an install PULLS - this is the socket a 50 GB game arrives through")
    pk = ps5_code.split("static void *pkgfile_thread(", 1)
    if len(pk) == 2:
        ok("SO_SNDTIMEO" in pk[1][:1200],
           "serving a package clears the accept loop's send timeout",
           "the installer stops reading while it promotes, for longer than 30s on a big title")
    ok("BULK_BUF_BYTES" in ps4_code and "bulk_buf_get(" in ps4_code,
       "the PS4 asks for a big buffer and falls back when its heap says no")
    ok("write_all(f, buf, (size_t)r)" in ps4_code,
       "the PS4 upload loop treats a short write as normal, not as a failure",
       "write() may legally write fewer bytes; this used to discard a multi-GB transfer")

    # ---- 9. AND THE FAST LANE IS REACHABLE -------------------------------------------------------
    # _run_mount decides pull-vs-push from t["url"] or t["key"], and the job for a backup on THIS PC
    # set neither - so the console was pushed to at 16.9 MB/s while the code to have it pull at 110
    # sat there unreachable. Measured off the owner's own console log: Marvel's Wolverine, 112 GB,
    # 1h50m pushed against about 17 minutes pulled.
    _srv = _io2.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _mnt = _srv.split('"local_path": path, "dest": dest,', 1)
    ok(len(_mnt) == 2, "the local backup mount job is where it was expected")
    if len(_mnt) == 2:
        ok('"key": key,' in _mnt[1][:1600],
           "a backup on THIS PC is PULLED by the console, not pushed to it",
           "without the key _run_mount cannot build a url and silently falls back to the slow push")

    # ---- 10. THE NETWORK-SAFETY RULE SET (N1-N5) -------------------------------------------------
    # The spec is identical on both consoles, but each server names its own helpers (PS5
    # request_host_ok / cors_note, PS4 host_header_ok / cors_remember), so these check the invariant,
    # not the names. A page whose NAME was re-pointed at the console (DNS rebinding) is same-origin to
    # itself and may add any header with no pre-check; the Host line is the one thing that still names
    # the site.
    for name, code, raw in (("PS5", ps5_code, ps5), ("PS4", ps4_code, ps4)):
        rr = code.split("static int request_refused(", 1)
        if len(rr) != 2:
            ok(False, "%s has one request_refused gate" % name)
            continue
        body = rr[1].split("\n}\n", 1)[0]
        hp = body.find("HOST_NOT_ALLOWED_JSON")
        op = body.find("OPAQUE_ORIGIN_JSON")
        ok("(api || is_options)" in body and hp >= 0,
           "%s N1: the gate refuses, on every /api/ route and every pre-check, a Host that is not this "
           "console's address (host_not_allowed)" % name,
           "DNS rebinding: a same-origin page on a re-pointed name, which no Origin or Sec-Fetch tells apart")
        ok(op >= 0 and "origin_is_opaque(req)" in body,
           "%s N2: and an opaque origin on every /api/ route, read-only ones included, and every pre-check"
           % name, "a sandboxed frame reaches the console as Origin: null and could read any file")
        ok(0 <= hp < op, "%s the Host test comes before the opaque-origin test in the gate" % name)
        ok('int api = !strncmp(path, "/api/", 5);' in body,
           "%s the gate's `api` is a /api/ prefix test" % name)
        ok("HOST_NOT_ALLOWED_JSON" in code and
           "shop by the console's address, like http://192.168.1.20:8710, and try again." in raw,
           "%s N1: the host_not_allowed answer is the spec sentence" % name)
        mk = code.split("static int request_may_kick(const char *req) {", 1)
        if len(mk) == 2:
            mb = mk[1].split("\n}\n", 1)[0]
            ok("pms_request_marked(req)" in mb and ("request_host_ok(req)" in mb or "host_header_ok(req)" in mb),
               "%s N4: only a marked request from a private Host may cut an upload off" % name,
               "the one page that can send the mark same-origin is a rebinding one - held to a real Host")
        ok("Access-Control-Allow-Origin: *" not in code,
           "%s N3: no answer carries Access-Control-Allow-Origin: *" % name,
           "it would let any site read a file under /system_data or the whole library")
        ok("cors_origin_ok(" in code and "Vary: Origin" in code,
           "%s N3: an answer names the one private origin that asked, with Vary: Origin (cors_origin_ok)"
           % name)

    # ---- 11. ONE ANSWER PER CODE ON BOTH CONSOLES ------------------------------------------------
    # The page and the companion act on the code and show the sentence, whichever console gave it, so
    # the two must not say different things for one refusal. Each console is compared with the other:
    # the message names both sentences, so whichever drifted can be brought back.
    j5, j4 = c_literals_joined(ps5_code), c_literals_joined(ps4_code)
    for code_ in ("bad_size", "too_large", "bad_offset", "drive_not_mounted", "offset_mismatch", "no_space",
                  "cannot continue the part", "busy", "short write", "path_not_allowed", "header_incomplete"):
        d5, d4 = details_of(j5, code_), details_of(j4, code_)
        ok(d5 and d5 == d4,
           "%s: both consoles give one sentence (the same detail) for the fs code %r" % ("parity", code_),
           "PS5 %s / PS4 %s" % (sorted(d5) or "(none)", sorted(d4) or "(none)"))
    for frag in ("The console could not write the file - the drive may be full or read-only.",
                 "The connection stopped before the whole file arrived.",
                 " What arrived is kept, so the send can carry on."):
        ok(frag in j5 and frag in j4, "parity: the short write's detail says which break it was, on both: %r" % frag)
    for name, j in (("PS5", j5), ("PS4", j4)):
        ok(re.search(r'"404 Not Found", "application/json",\s*"\{\\"ok\\":false,\\"error\\":\\"unknown fs op\\"\}"',
                     j) is not None and '\\"error\\":\\"unknown file operation\\"' not in j,
           "parity: %s answers an unknown file operation 404 {\"ok\":false,\"error\":\"unknown fs op\"}" % name,
           "one status and one code for /api/fs/foo, /api/fs/statx, a GET of write, on both consoles")
    # The fs routes' own answers: one refusal for mkdir and delete, one word for each failure.
    for words in ("that path is outside the folders the shop may change", "delete failed", "mkdir failed"):
        lit = '{\\"ok\\":false,\\"error\\":\\"%s\\"}' % words.replace('"', '\\"')
        ok(lit in j5 and lit in j4, "parity: both consoles answer the fs routes' %r the same way" % words,
           "PS5 %s / PS4 %s" % ("has it" if lit in j5 else "does not", "has it" if lit in j4 else "does not"))
    for gone in ("could not remove it", "could not create it", "that path is outside the folder the shop may delete from",
                 "unknown file operation"):
        ok('\\"error\\":\\"%s\\"' % gone not in j5 and '\\"error\\":\\"%s\\"' % gone not in j4,
           "parity: neither console answers %r - the other's word for the same thing" % gone)
    cap5 = re.search(r"#define CORS_ORIGIN_MAX\s+(\d+)", ps5_code)
    cap4 = re.search(r"#define CORS_ORIGIN_MAX\s+(\d+)", ps4_code)
    ok(cap5 and cap4 and cap5.group(1) == cap4.group(1),
       "parity: both consoles echo an origin under one length cap (CORS_ORIGIN_MAX)",
       "PS5 %s / PS4 %s" % (cap5 and cap5.group(1), cap4 and cap4.group(1)))
    for name, code in (("PS5", ps5_code), ("PS4", ps4_code)):
        ok('return !strncmp(p, SHOP_DATA_DIR "/", n) && p[n] != 0;' in code,
           "parity: %s deletes only inside the shop's own folder (one boundary on both)" % name,
           "the PS5 deleted under /data/, every drive and /user/data/ on an unauthenticated GET")
        ok("if (!resume) unlink(part);" in code,
           "parity: %s keeps a resumable send's part when its rename fails" % name)
        ok("memchr(buf, 0, " in code and "HEADER_INCOMPLETE_JSON" in code,
           "parity: %s looks for a NUL in the header block itself and answers 431 header_incomplete" % name,
           "every header reader stops at a NUL, so the lines after one are never seen")
        ok("if (d < 1 || d > 5) return 0;" in code and
           "if (b[0] == '.' || b[0] == '-' || strstr(b, \"..\")) return 0;" in code,
           "parity: %s validates a Host or an origin's host with the one strict rule (port 1-5 digits, "
           "no leading '.'/'-', no '..')" % name)
        ok(re.search(r'"Vary: Origin\\r\\n"', code) is not None,
           "parity: %s sends Vary: Origin on every answer, beside an echo or not" % name,
           "the line differs by who asked, so a cache must never hand one page's copy to another")
        ok("this route is not a page or an image" in code and
           "this route changes something and cannot be loaded that way" not in code,
           "parity: %s words the Sec-Fetch refusal as the other console does" % name)
        ok("HTTP/1.1 416 Range Not Satisfiable" in code and "Accept-Ranges: bytes" in code,
           "parity: %s honours Range on fs/read (206, 416, Accept-Ranges)" % name)
        ok("p[klen] == '='" in code,
           "parity: %s reads a query key whole, after '?' or '&'" % name,
           "?xpath=..&path=.. wrote one file on the PS5 and another on the PS4")
        ok("if (L < 2 || L > 1000 || p[L - 1] == '/') return 0;" in code and
           "while (p[i] >= '0' && p[i] <= '9' && i < 11) i++;" in code,
           "parity: %s takes a sent file only where the other console would (one write allow-list)" % name)

    print("")
    if fails:
        print("check_console_net: FAIL")
        for f in fails:
            print("   " + f)
        return 1
    print("check_console_net: OK (%d checks)" % n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
