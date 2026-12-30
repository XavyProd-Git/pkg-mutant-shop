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
 15. A payload that names no process (OmniPad) is seen running by its own port - through the bounded
     loopback connect only, on a port the generated PAYLOAD_PORTS table gives it, never on 9045,
     9090 or a loader port two homebrew enablers share - and the generator emits only such ports.
     Since 4.0.0 a row says how its port is asked: "" that connect, "http" one GET (Kraken Mount's
     8097, never a bare connect), "udp" whether it is taken, with nothing sent (ps5debug-NG's 1010,
     the one port of a debugger this app looks at; 744, 755 and 3232 are in no table and no code);
     every row of the table is read, or the table is not trusted.
 16. Neither console sets a thread priority (CONTRACT A4, amended 2026-10-25: which way their POSIX
     scale runs is unmeasured, so "the lowest" could be the highest) - in either server, the synced
     github_lane.h, the headers beside them or shared/*.h, through POSIX, FreeBSD (rtprio) or Sony's
     own calls; the PS5's sha worker gives way between its chunks instead.
 17. The PS5's own download says why a restart it was asked for did not run IN WORDS on the step -
     pms_restart_said or C3.3's sentence - and never hands the reason code over as the step's msg.
 18. Each console keeps only ANOTHER MACHINE as a PC: one door into its table (pc_register, behind the
     shared pms_pc_addr_ok, whose port list holds both consoles' own stacks and every port the
     catalogue names for a console's payload; on the PS5 also never the address an announcement
     arrived on, whatever lan_ip_str says), /api/register-pc's whole
     decoded address on the PS5, and every PS5 reader that dials or offers an entry - the release ask,
     the library merge, /api/network, /api/pcs, /api/companion - asking again; the PS5's replies of
     PCs built on the heap. (tools/test_pldmgr_c.py and test_boot_keep_c.py run the rule itself.)

Each of these has been perturbed and watched go red. A gate nobody has seen fail is not a gate.
"""
# PERTURBED: a header whose omnipad row says 8096 (PMS_VERSIONS_H_PS5) -> the PS5's generated PAYLOAD_PORTS gives OmniPad 8095 and no shared, forbidden or own port
# PERTURBED: a header with a three-field { "injector", 9045, "" } row (and one with 9090) -> the PS5's generated PAYLOAD_PORTS gives OmniPad 8095 and no shared, forbidden or own port
# PERTURBED: a header whose kraken-mount row has the probe "" -> ...and Kraken Mount's 8097 only with its "http" probe, never for a bare connect
# PERTURBED: a header with a two-field row under #define PAYLOAD_PORTS_PROBE -> every row of the PS5's PAYLOAD_PORTS is read, in the shape its #define says
# PERTURBED: a header whose 9045 row is written { "injector", 0x2355, "" }, which no pattern here reads -> every row of the PS5's PAYLOAD_PORTS is read, in the shape its #define says
# PERTURBED: the table read with 3.99.5's two-field pattern again (this file, over a regenerated header) -> every row of the PS5's PAYLOAD_PORTS is read, in the shape its #define says
# PERTURBED: port_rows gives every row the probe "" (PMS_SYNC_BINS) -> the generator gives a port only to a PS5 payload that names no process ...
# PERTURBED: port_rows lets a probe word it does not know through (PMS_SYNC_BINS) -> ...and refuses a probe word no console knows
# PERTURBED: pl_table_port_up asks a "udp" row with port_busy (PMS_SERVER_C) -> PS5: a table port is asked the way its row says, in one place
# PERTURBED: pl_running_evidence without pl_table_port_up, or with a port_busy of its own -> PS5: the load and place guards (pl_running_evidence) read a port-only payload's own port
# PERTURBED: ?stems= asks port_busy itself -> PS5: ?stems= lists a port-only payload as running (pid 0) from its own table port, and tries no other
# PERTURBED: a header whose ps5debug-ng row has the probe "" (PMS_VERSIONS_H_PS5) -> ...and ps5debug-NG's 1010 only with its "udp" probe
# PERTURBED: a header with a { "dbg", 744, "udp" } row -> the PS5's generated PAYLOAD_PORTS gives OmniPad 8095 and no shared, forbidden or own port
# PERTURBED: a port_busy(744) anywhere in the PS5's server -> no console dials a debugger's port
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# PMS_SERVER_C points the gate at another copy of the PS5 server - how its checks are perturbed and
# watched fail without touching the real file.
PS5 = os.environ.get("PMS_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
# PMS_SERVER_PS4_C and PMS_GITHUB_LANE_H do the same for the PS4 server and the shared header.
PS4 = os.environ.get("PMS_SERVER_PS4_C") or os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")
GITHUB_LANE_H = os.environ.get("PMS_GITHUB_LANE_H") or os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h")
# PMS_SYNC_BINS points section 15 at another copy of tools/sync_payload_bins.py, for perturbation runs.
# PMS_CCN_SHARED points section 16 at another copy of shared/, for the same reason.
SHARED_DIR = os.environ.get("PMS_CCN_SHARED") or os.path.join(ROOT, "shared")
SYNC_BINS = os.environ.get("PMS_SYNC_BINS") or os.path.join(HERE, "sync_payload_bins.py")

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
    # E6 (3.99.5): one order of PCs for every window - newest version, then the lowest address -
    # never "most recently seen", which a re-announcement every 8 s turned into a coin toss.
    # (3.99.5: the reply is built by pc_companion_json, the route sends it)
    cp = ps5_code.split('if (!strcmp(path, "/api/companion")) {', 1)
    cp = cp[1].split('if (!strcmp(path, "/api/credscan")) {', 1)[0] if len(cp) == 2 else ""
    cj = ps5_code.split("static char *pc_companion_json(long long stale_ms) {", 1)
    cj = cj[1].split("\n}\n", 1)[0] if len(cj) == 2 else ""
    ok("pc_companion_json(PC_STALE_MS)" in cp and
       "pc_ip_order(pcs[b].ip, pcs[a].ip) < 0" in cj and "last_ms > pcs[a].last_ms" not in cj and
       '\\"pcs\\":[' in cj,
       "PS5 /api/companion orders PCs by version, then by address, and lists each with its name (pcs)")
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

    # ---- 12. THE api:2 ROUTES (3.99.5, CONTRACT C4) ------------------------------------------------
    # Every NEW route that changes something is a POST, refuses a request without X-PMS-Request: 1 -
    # which a form, an <img> or a navigation from another page cannot send - and is in
    # route_changes_state, so the Sec-Fetch and opaque-origin gate holds it as well. A bare
    # /api/download/cancel stops a download from a query string, so it is in BOTH lists. And the
    # restart poll only reads: it is a GET and in neither list.
    NEW_POST = ("/api/payloads/apply", "/api/payloads/record", "/api/payloads/taken", "/api/payloads/step")
    for name, code in (("PS5", ps5_code), ("PS4", ps4_code)):
        rcs = code.split("static int route_changes_state(", 1)
        exact = rcs[1].split("\n}\n", 1)[0] if len(rcs) == 2 else ""
        lits = set(re.findall(r'"(/api/[^"]*)"', exact))
        ok("/api/download/cancel" in lits,
           "%s: /api/download/cancel is in route_changes_state (an <img> cannot stop a download)" % name)
        ok("/api/payloads/restarted" not in lits,
           "%s: the restart poll is read-only and not in route_changes_state" % name)
        for r_ in NEW_POST:
            if ('"%s"' % r_) not in code.replace(exact, ""):
                # the PS5 serves all four; a console that does not carry a route yet is not pinned
                ok(name != "PS5", "%s serves %s" % (name, r_))
                continue
            ok(r_ in lits, "%s: %s is in route_changes_state" % (name, r_))
    # The PS5: the four are answered only by handle_post, behind the page's mark, before any of them
    # runs - never by the GET handler.
    hp = ps5_code.split("static void handle_post(", 1)
    hp = hp[1].split("\n}\n", 1)[0] if len(hp) == 2 else ""
    gi = hp.find('!strcmp(path, "/api/payloads/apply") || !strcmp(path, "/api/payloads/record")')
    gm = hp.find("if (!g_post_req || !pms_request_marked(g_post_req)) {", gi)
    gr = hp.find("pl_route_apply(fd, rawpath)", gi)
    ok(gi >= 0 and 0 <= gm < gr and '\\"error\\":\\"missing_request_header\\"' in hp[gm:gr],
       "PS5: apply/record/taken/step are refused without X-PMS-Request: 1 (403 missing_request_header) "
       "before they run")
    ok("g_post_req = buf;" in ps5_code and "g_post_req = NULL;" in ps5_code,
       "PS5: the accept loop hands handle_post the request's header, and takes it back after")
    hg = ps5_code.split("static void handle(int fd, const char *rawpath, const char *req) {", 1)
    hg = hg[1].split("\n}\n", 1)[0] if len(hg) == 2 else ""
    ok(hg and all(('"%s"' % r_) not in hg for r_ in NEW_POST),
       "PS5: no new state-changing payload route is answered by GET")
    ok('if (!strcmp(path, "/api/payloads/restarted")) {' in hg,
       "PS5: the restart poll is a GET")
    # ...and a queue verb acts on the row it names: only console-local is the install slot.
    qv = hp.split('(strstr(path, "/dismiss") || strstr(path, "/retry") || strstr(path, "/cancel"))', 1)
    qv = qv[1][:1200] if len(qv) == 2 else ""
    qr = ps5_code.split("static int queue_row_of(const char *path, long long *n) {", 1)
    qr = qr[1].split("\n}\n", 1)[0] if len(qr) == 2 else ""
    ok("int kind = queue_row_of(path, &n);" in qv and "if (kind < 0) {" in qv and
       '\\"error\\":\\"no_such_row\\"' in qv and 'strncmp(id, "console-local", 13)' in qr and
       'strncmp(id, "console-dl-", 11)' in qr,
       "PS5: /api/queue/<id>/cancel|dismiss|retry act on that row only - a download row never reaches "
       "the install slot (queue_row_of; tools/test_pldmgr_c.py drives it)")
    cj = ps5_code.split('if (!strcmp(path, "/api/engine/cancel") || !strcmp(path, "/api/download/cancel")) {', 1)
    cj = cj[1][:1500] if len(cj) == 2 else ""
    ok('qparam(rawpath, "job", jb, sizeof(jb))' in cj and 'pl_queue_dl_verb(fd, "cancel", want)' in cj,
       "PS5: a cancel with ?job= cancels that job only (409 not_current_job otherwise)")
    # The phone place is a POST only, answered by pl_route_place (which tools/test_pldmgr_c.py runs).
    ok('if (!strcmp(path, "/api/payloads/place")) {\n        pl_route_place(fd, rawpath);' in hp and
       '"/api/payloads/place"' not in hg,
       "PS5: /api/payloads/place is answered by handle_post alone, through pl_route_place")
    # Run never starts a second copy: the load route asks A1's evidence (a listed process, or a
    # bundled payload's own port) before anything is staged or loaded.
    ld = hg.split('if (!strcmp(path, "/api/payloads/load")) {', 1)
    ld = ld[1][:4000] if len(ld) == 2 else ""
    ok("if (run[0] && pl_running_evidence(wstem, run, NULL)) {" in ld and
       ld.find("pl_running_evidence(") < ld.find("pl_load_guarded("),
       "PS5: /api/payloads/load answers already_running from A1's evidence before it stages or loads")
    # /api/health carries A2's pair in BOTH the reply and the length guard that checks it.
    ok(ps5_code.count('\\"payload_api\\":2,\\"payloads_sig\\":\\"%s\\",') == 2 and
       "pl_payloads_sig(psig, sizeof(psig));" in hg,
       "PS5: /api/health says payload_api:2 and its payloads_sig (A2), in the reply and its length guard")

    # ---- 14. THE PC FIRST (3.99.5, CONTRACT E7) -----------------------------------------------------
    # The upstream worker asks the first fresh PC before GitHub - with its own 3 s limit, never
    # GitHub's twenty, so a PC that is off does not hold every update check - and the ask is
    # compiled only where a console provides the helper, so the shared copy is inert on the PS4
    # until server_ps4.c defines it.
    ua = ps5_code.split("static int up_ask_pc(", 1)
    ua = ua[1].split("\n}\n", 1)[0] if len(ua) == 2 else ""
    ok("#ifdef PMS_HAVE_COMPANION_FIRST" in ua and "https_get_text_to(url, buf, bufsz, &got, err, sizeof(err), 3)" in ua
       and "host_unreachable_here(pick)" in ua and "/api/payloads/release?key=" in ua,
       "PS5: up_ask_pc asks the PC with a 3 s limit, takes only files this console can fetch, and is "
       "compiled only where pms_companion_first exists")
    pf = ps5_code.find("#define PMS_HAVE_COMPANION_FIRST 1")
    uw = ps5_code.find("static void *upstream_worker(void *arg) {")
    ok(0 <= pf < uw and "static int pms_companion_first(char *url, size_t usz) {" in ps5_code,
       "PS5: pms_companion_first and its switch are defined before the shared worker")
    gl_path = GITHUB_LANE_H
    gl = read(gl_path) if os.path.exists(gl_path) else ""
    ok("#ifdef PMS_HAVE_COMPANION_FIRST" in gl and
       ("#define PMS_HAVE_COMPANION_FIRST" in ps4_code) == ("pms_companion_first(char *url" in ps4_code),
       "PS4: the synced PC ask is behind PMS_HAVE_COMPANION_FIRST, which server_ps4.c defines only "
       "together with its own pms_companion_first")
    # A PC THAT DOES NOT ANSWER SITS OUT ITS MINUTE ALONE: one shared "not for a minute" sent every
    # project to GitHub while a second PC would have answered, then asked the failing one first again.
    # The PS5 marks that PC (its own field: an announcement every 8 s must not end the minute), and
    # the synced ask calls the hook only where a console has one; without it, the shared minute.
    pfail = ps5_code.find("#define PMS_HAVE_COMPANION_FAILED 1")
    pff = ps5_code.find("static void pms_companion_failed(const char *url) {")
    pcf = ps5_code.split("static int pms_companion_first(char *url, size_t usz) {", 1)
    pcf = pcf[1].split("\n}\n", 1)[0] if len(pcf) == 2 else ""
    reg = ps5_code.split("static int pc_register(const char *ip, int port, const char *row_id) {", 1)
    reg = reg[1].split("\n}\n", 1)[0] if len(reg) == 2 else ""
    ok(0 <= pfail < pff < uw and "now - pcs[i].up_fail_ms < PC_FAIL_BACKOFF_MS) continue;" in pcf and
       "int handed = strcmp(g_pcs[slot].ip, ip) != 0 || g_pcs[slot].last_ms == PC_RETIRED_MS;" in reg and
       "if (handed) memset(&g_pcs[slot], 0, sizeof(g_pcs[slot]));" in reg and
       "else if (g_pcs[slot].port != port) g_pcs[slot].up_fail_ms = 0;" in reg and
       reg.count("up_fail_ms") == 1,
       "PS5: pms_companion_failed marks only the PC that did not answer, before the shared worker; "
       "pms_companion_first skips it for PC_FAIL_BACKOFF_MS; an announcement does not end that minute "
       "(pc_register clears it only for a slot that changes hands, and a slot handed to another "
       "machine - or one retired for a machine that moved - starts empty)")
    ok("#ifdef PMS_HAVE_COMPANION_FAILED\n        pms_companion_failed(base);\n#else\n        skip_until = now + 60;" in ua
       and ua.count("pms_companion_failed(") == 1 and "#ifdef PMS_HAVE_COMPANION_FAILED" in gl,
       "up_ask_pc (synced): a PC that does not answer is handed to pms_companion_failed where the console "
       "defines it, and holds every PC back for a minute only where it does not")
    ok(("#define PMS_HAVE_COMPANION_FAILED" in ps4_code) == ("pms_companion_failed(const char *url" in ps4_code) and
       ("#define PMS_HAVE_COMPANION_FAILED" not in ps4_code or "#define PMS_HAVE_COMPANION_FIRST" in ps4_code),
       "PS4: PMS_HAVE_COMPANION_FAILED is defined only together with its own pms_companion_failed, "
       "and only beside pms_companion_first")
    # THE HEADER SAYS WHAT A CONSOLE MAY DEFINE BEFORE IT, not only what it must: a console that
    # reads its top comment learns of both optional E7 hooks (tools/ps4_sync_github_lane.py's HEAD).
    gl_head = gl.split("#pragma once", 1)[0]
    ok(all(w in gl_head for w in ("PMS_HAVE_COMPANION_FIRST", "PMS_COMPANION_PLATFORM", "pms_companion_first(",
                                  "PMS_HAVE_COMPANION_FAILED", "pms_companion_failed(")),
       "github_lane.h's top comment lists the optional E7 hooks: PMS_HAVE_COMPANION_FIRST and "
       "PMS_COMPANION_PLATFORM with pms_companion_first, PMS_HAVE_COMPANION_FAILED with pms_companion_failed")
    # ...AND WHAT EACH ONE IS, so a console written from that comment alone gets them right: the
    # platform is a string literal up_ask_pc pastes into the PC's URL, and pms_companion_first answers
    # 1 when it wrote a PC's base and 0 when there is none (up_ask_pc tests !pms_companion_first(...)),
    # each hook in the very signature both consoles define.
    head1 = re.sub(r"\s+", " ", re.sub(r"\n\s*\*", "\n", gl_head))
    sig_first = "int pms_companion_first(char *url, size_t usz)"
    sig_failed = "void pms_companion_failed(const char *url)"
    defined = all(("static %s {" % s) in c for s in (sig_first, sig_failed) for c in (ps5_code, ps4_code))
    ok(defined and sig_first in head1 and sig_failed in head1 and
       re.search(r"PMS_COMPANION_PLATFORM, the platform's name as a string literal", head1) and
       re.search(r"answers 1 when it wrote .{0,80}?0 when there is none", head1) and
       "if (!pms_companion_first(base, sizeof(base)) || !base[0]) return 0;" in ua,
       "github_lane.h's top comment says what each E7 hook is: PMS_COMPANION_PLATFORM a string literal, "
       "int pms_companion_first answering 1 when it wrote a PC's base and 0 when there is none, "
       "void pms_companion_failed - in the signatures both consoles define")

    # ---- 13. A PC'S NAME IS THE PC'S OWN TEXT --------------------------------------------------------
    # It comes from that PC's /api/federation and can hold a quote. Printed raw, one quote made
    # /api/network (the Devices panel) and /api/sources (the header's source count) invalid JSON
    # (3.99.5). Every line of the PS5's server that puts a PC's name into a reply escapes it; the one
    # line that STORES it from a federation document is the only other reader - and, from 4.0.4, the
    # one line in pc_set_identity that carries a machine's name from its retired entry to its new one
    # (an entry to an entry, never a reply), and the one that then clears it from the retired entry.
    nm_lines = [ln.strip() for ln in ps5_code.splitlines()
                if re.search(r"\bg?_?pcs\[\w+\]\.name\b", ln) and "json_escape(" not in ln]
    stored = [ln for ln in nm_lines if ln.startswith("if (pcname[0]) snprintf(g_pcs[i].name, sizeof(g_pcs[i].name)")
              or ln == 'if (!e->name[0] && g_pcs[i].name[0]) snprintf(e->name, sizeof(e->name), "%s", g_pcs[i].name);'
              or ln == "g_pcs[i].name[0] = 0;"]
    ok(len(stored) == 3 and len(nm_lines) == 3,
       "PS5: every reply that carries a PC's name escapes it (/api/network, /api/sources, /api/companion)",
       "; ".join(l for l in nm_lines if l not in stored)[:400])

    # ---- 15. A PAYLOAD THAT NAMES NO PROCESS, BY ITS OWN PORT (3.99.5, CONTRACT 0.5.3) ----------------
    # OmniPad sets no process name, so Payload Manager lists it as payload.elf and the process list can
    # never say it runs; its catalogue port is the evidence. That evidence must cost no more than the
    # bundle's ports already do - a loopback connect bounded by connect_deadline (an unbounded connect
    # once took the PS5 shop down) - and must never touch a port nobody gave it: OmniPad's 9045 is a
    # frame injector, 9090 GoldHEN's loader, and 9020/9021 are loaders more than one HEN opens.
    def _body(code, head):
        s = code.split(head, 1)
        return s[1].split("\n}\n", 1)[0] if len(s) == 2 else ""
    pb = _body(ps5_code, "static int port_busy(int port) {")
    cl = _body(ps5_code, "static int connect_local(int port, int rcv_ms, int snd_ms) {")
    ok("connect_local(port," in pb and "connect_deadline(s, (struct sockaddr *)&a, sizeof(a), CONNECT_MS)" in cl,
       "PS5: port_busy is a loopback connect bounded by connect_deadline")
    pp = _body(ps5_code, "static int pl_port_of_stem(const char *stem) {")
    ok("PAYLOAD_PORTS[i].port" in pp and "p != 9045" in pp and "p != 9090" in pp and "port_busy" not in pp and
       "connect" not in pp,
       "PS5: pl_port_of_stem reads only the generated PAYLOAD_PORTS, and never hands back 9045 or 9090")
    re_ = _body(ps5_code, "static int pl_running_evidence(const char *stem, const char *run, int *pid_seen) {")
    # REWRITTEN 4.0.0: a third way of asking (udp) made the choice a function of its own, and both readers call it.
    tu = _body(ps5_code, "static int pl_table_port_up(const char *stem, int port, int max_age_ms) {")
    ok([ln.strip() for ln in tu.strip().splitlines()] ==
       ["const char *how = pl_port_probe(stem);", "if (port <= 0) return 0;",
        'if (!strcmp(how, "http")) return port_http_ask(port, max_age_ms);',
        'if (!strcmp(how, "udp")) return udp_port_taken(port);', "return port_busy(port);"],
       "PS5: a table port is asked the way its row says, in one place: one GET, whether it is taken, or the bounded "
       "connect", tu[:400])
    ok("int tp = pl_port_of_stem(stem);" in re_ and
       "if (tp && pl_table_port_up(stem, tp, HTTP_PROBE_FRESH_MS)) return 1;" in re_ and
       "port_busy(" not in re_ and "udp_port_taken" not in re_,
       "PS5: the load and place guards (pl_running_evidence) read a port-only payload's own port")
    pr = _body(ps5_code, "static char *pl_payloads_reply(const char *rawpath) {")
    sl = pr.split("for (int i = 0; i < nstems; i++) {", 1)
    sl = sl[1].split("free(procs);", 1)[0] if len(sl) == 2 else ""
    ok("int tport = pl_port_of_stem(stems[i]);" in sl and
       "if (!pl_table_port_up(stems[i], tport, HTTP_PROBE_TTL_MS)) continue;" in sl and
       sl.count("pl_table_port_up(") == 1 and "port_busy(" not in sl and "udp_port_taken" not in sl,
       "PS5: ?stems= lists a port-only payload as running (pid 0) from its own table port, and tries no other")
    dial = re.compile(r"\b(?:port_busy|port_open|port_http_ask|port_http_alive|udp_port_taken|connect_local|htons)\s*\(\s*"
                      r"(?:\(\w[\w ]*\)\s*)?(744|755|3232)\b")
    ok(dial.search("if (port_busy(744)) x();") and not dial.search(ps5_code) and not dial.search(ps4_code),
       "no console dials a debugger's port: 744, 755 and 3232 are in no call that asks or opens one")
    v5 = read(os.environ.get("PMS_VERSIONS_H_PS5") or os.path.join(ROOT, "ps5-app", "onconsole", "payload_versions.h"))
    v4 = read(os.path.join(ROOT, "ps4-app", "onconsole", "payload_versions.h"))
    m = re.search(r"PAYLOAD_PORTS\[\][^=]*=\s*\{(.*?)\n\};", v5, re.S)
    table = m.group(1) if m else ""
    # 4.0.0: { "stem", port, "probe" }, announced by PAYLOAD_PORTS_PROBE; 3.99.5's rows had two fields.
    # A row this cannot read could be the one that names 9045, so every "{" of the table has to be one.
    probed = re.search(r"^#define PAYLOAD_PORTS_PROBE 1$", v5, re.M) is not None
    rows = re.findall(r'\{\s*"([^"]*)",\s*(\d+)(?:,\s*"([^"]*)")\s*\}' if probed else
                      r'\{\s*"([^"]*)",\s*(\d+)()\s*\}', table)
    ok(rows and len(rows) == table.count("{") and all(pr in ("", "http", "udp") for _s, _p, pr in rows),
       "every row of the PS5's PAYLOAD_PORTS is read, in the shape its #define says",
       "%d of %d rows read (PAYLOAD_PORTS_PROBE %s): %s" % (len(rows), table.count("{"),
                                                            "defined" if probed else "not defined", table[:300]))
    ports = {int(p) for _s, p, _pr in rows}
    ok(m and ("omnipad", "8095", "") in rows and not (ports & {744, 755, 3232, 9020, 9021, 9045, 9090, 8710}) and
       "#define PAYLOAD_PORTS_COUNT" in v5,
       "the PS5's generated PAYLOAD_PORTS gives OmniPad 8095 and no shared, forbidden or own port", repr(rows))
    kraken = [(st, pr) for st, p, pr in rows if st == "kraken-mount" or p == "8097"]
    ok(kraken == ([("kraken-mount", "http")] if probed else []),
       "...and Kraken Mount's 8097 only with its \"http\" probe, never for a bare connect", repr(kraken))
    udp = [(st, p) for st, p, pr in rows if pr == "udp"]
    ok(udp == [("ps5debug-ng", "1010")] and [pr for st, p, pr in rows if st == "ps5debug-ng" or p == "1010"] == ["udp"],
       "...and ps5debug-NG's 1010 only with its \"udp\" probe, the one row asked that way", repr(udp))
    ok("PAYLOAD_PORTS" not in v4, "the PS4's header has no PAYLOAD_PORTS (its live rule is its own)")
    try:
        import importlib.util
        # companion code is imported below: in test mode, before the import (its temporary config
        # comes with it - companion/pcfolders.py)
        os.environ["PMS_TEST_MODE"] = "1"
        sys.path.insert(0, os.path.join(ROOT, "companion"))
        spec = importlib.util.spec_from_file_location("_pms_sync_bins", SYNC_BINS)
        spb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(spb)

        def row(i, port, **kw):
            d = {"kind": "payload", "platform": "PS5", "id": i, "asset": i, "port": port}
            d.update(kw)
            return d
        fake = [row("plainpl", 7001), row("httppl", 7012, probe="http"),
                row("udppl", 7002, probe="udp"), row("procpl", 7003, proc="other"),
                row("jbpl", 7004, layer="jailbreak"), row("jbudppl", 7014, layer="jailbreak", probe="udp"),
                row("dbgpl", 744), row("dbgudp", 755, probe="udp"), row("ourspl", 7005, ours=True),
                row("helperpl", 7006, helper_for="x"), row("placedpl", 7007, place="/data/x.bin"),
                row("injpl", 9045), row("sharea", 7008), row("shareb", 7008), row("ps4pl", 7009, platform="PS4"),
                {"kind": "homebrew", "platform": "PS5", "id": "APP", "port": 7010}]
        saved = spb._curated_rows
        spb._curated_rows = lambda plat, cur=None: []
        try:
            got = spb.port_rows("PS5", fake)
            got4 = spb.port_rows("PS4", fake)
            try:
                odd = repr(spb.port_rows("PS5", [row("oddpl", 7013, probe="ping")]))
            except ValueError as e:
                odd = "refused: %s" % e
        finally:
            spb._curated_rows = saved
        # REWRITTEN 4.0.0: a UDP port qualifies, of the jailbreak layer too - it is looked at, never connected to.
        ok(got == [("httppl", 7012, "http"), ("jbudppl", 7014, "udp"), ("plainpl", 7001, ""), ("udppl", 7002, "udp")]
           and got4 == [],
           "the generator gives a port only to a PS5 payload that names no process, of the jailbreak layer a UDP one "
           "alone, not ours, a helper or a placed file, on a port no other payload names and never 9045 or a "
           "debugger's 744, 755 and 3232 - with how it is asked (\"\", \"http\" or \"udp\") - and the PS4 none",
           repr((got, got4)))
        ok(odd.startswith("refused: ") and "'ping'" in odd, "...and refuses a probe word no console knows", odd)
        spb._curated_rows = lambda plat, cur=None: []
        try:
            bundled = [r for r in spb.port_rows("PS5", [row("shadowmountplus", 7011), row("plainpl", 7001)])]
        finally:
            spb._curated_rows = saved
        ok(bundled == [("plainpl", 7001, "")],
           "...and none to a bundled payload, whose port the bundle already carries", repr(bundled))
    except Exception as e:                                   # noqa: BLE001 - said, not swallowed
        ok(False, "the generator's PAYLOAD_PORTS rule could be run", repr(e))

    # ---- 16. NO THREAD PRIORITY IS SET (3.99.5, CONTRACT A4 amended 2026-10-25) --------------------
    # Which way these consoles' POSIX priority scale runs is unmeasured - on Sony's kernels a smaller
    # number can be the HIGHER priority - so "the lowest it can set" (the PS5's old
    # fp_lower_priority) could put the sha worker above the accept loop it has to give way to. Neither
    # console sets one; the PS5's worker gives way between its 64 KB chunks, which holds either way.
    # Every setter by its shape, not a list of names that a new one slips past: anything with "set"
    # and then "sched" or "prio" in its name, in any case (pthread_setschedparam, the attribute
    # setters, setpriority, Sony's scePthreadSetprio and scePthreadAttrSetschedpolicy,
    # sceKernelSetThreadPriority), the sched_set* family, FreeBSD's rtprio and rtprio_thread (both
    # consoles' libc has them), nice, and the two calls that only exist to pick a value to set.
    prio = re.compile(r"\b(?:(?i:\w*set\w*(?:sched|prio)\w*)|sched_set\w*|sched_get_priority_m(?:in|ax)|"
                      r"rtprio(?:_thread)?|nice)\s*\(")
    known = ("pthread_setschedparam(", "pthread_attr_setschedparam(", "pthread_attr_setschedpolicy(",
             "pthread_attr_setinheritsched(", "pthread_setschedprio(", "sched_setscheduler(", "sched_setparam(",
             "setpriority(", "nice(", "sched_get_priority_min(", "sched_get_priority_max(", "rtprio(",
             "rtprio_thread(", "scePthreadSetprio(", "scePthreadSetschedparam(", "scePthreadAttrSetschedparam(",
             "scePthreadAttrSetschedpolicy(", "scePthreadAttrSetinheritsched(", "sceKernelSetThreadPriority(")
    ok(all(prio.search("x = " + k + "0);") for k in known) and not prio.search("pthread_getschedparam(") and
       not prio.search("pl_settings_read(") and not prio.search("pthread_attr_setstacksize("),
       "the no-priority pattern knows every way a thread's priority is set here, and takes no other call",
       ", ".join(k for k in known if not prio.search("x = " + k + "0);")))
    # EVERY FILE OF EITHER CONSOLE'S CODE: the two servers, the synced header, the headers beside them
    # and shared/*.h, comments stripped. Not the generated bundles and tables, which are data.
    prio_files = [("PS5 server.c", PS5, ps5_code), ("PS4 server_ps4.c", PS4, ps4_code)]
    for rel in ("ps5-app/onconsole/jb.c", "ps5-app/onconsole/jb.h", "ps5-app/onconsole/installer_probe.c",
                "ps4-app/onconsole/cheat_core.h", "ps4-app/onconsole/sqmini.h", "ps4-app/onconsole/bgft.h"):
        p = os.path.join(ROOT, *rel.split("/"))
        if os.path.exists(p):
            prio_files.append((rel, p, None))
    prio_files.append(("github_lane.h", GITHUB_LANE_H, None))
    sh = sorted(f for f in os.listdir(SHARED_DIR) if f.endswith(".h")) if os.path.isdir(SHARED_DIR) else []
    prio_files += [("shared/" + f, os.path.join(SHARED_DIR, f), None) for f in sh]
    ok(len(sh) >= 2 and "pms_keep.h" in sh and os.path.exists(GITHUB_LANE_H),
       "the no-priority scan reads shared/*.h and github_lane.h", "%r in %s" % (sh, SHARED_DIR))
    for name, path, code in prio_files:
        if code is None:
            code = strip_comments(read(path))
        hits = [ln.strip() for ln in code.splitlines() if prio.search(ln)]
        ok(not hits, "%s: no thread priority is set anywhere - the direction of the scale is unmeasured (A4)" % name,
           "; ".join(hits)[:300])
    fw = _body(ps5_code, "static void *fp_worker(void *arg) {")
    fh = _body(ps5_code, "static int fp_hash_scan(")
    ok("fp_hash_scan(path, win," in fw and "fp_lower_priority" not in ps5_code and
       0 <= fh.find("pms_sha256_update(") < fh.find("usleep(1000);"),
       "PS5: the sha worker sets no priority and gives way between chunks instead (fp_hash_scan's usleep)")

    # ---- 17. A RESTART STEP SAYS WHY IN WORDS (3.99.5, D2) --------------------------------------------
    # The step's msg is what the console's own Queue and every PC's mirror of it print. The reason code
    # ("game-running") used to be the whole of it; it stays in the job's `why` instead.
    dw = _body(ps5_code, "static void *dl_worker(void *arg) {")
    rst = re.findall(r'pl_job_step\("restart",[^;]*;', dw)
    ok(len(rst) >= 4 and not any(re.search(r"(,|:)\s*why\s*\)\s*;$", s) for s in rst) and
       'pl_job_step("restart", "", "skipped", pms_restart_said(why));' in dw and
       "snprintf(g_job.why, sizeof(g_job.why), \"%s\", why);" in dw,
       "PS5: dl_worker's restart step carries a sentence (pms_restart_said, or C3.3's own msg) and never the "
       "reason code, which stays in the job's why", " | ".join(rst)[:400])

    # ---- 18. A CONSOLE KEEPS ONLY ANOTHER MACHINE AS A PC (3.99.5, E6/E7) -----------------------------
    # /api/register-pc is a GET anything on the network can send - a browser sends no Sec-Fetch headers
    # to a private http address - and every address the table holds is dialled: by the release ask, the
    # library merge and every window's adoption. The PS5 kept any digits and dots on any port, so a page
    # could make it send an HTTP request into its own ELF loader. One door into each table, the shared
    # rule behind it, and every PS5 reader that dials or offers an entry asking again.
    kp = read(os.path.join(SHARED_DIR, "pms_keep.h")) if os.path.isdir(SHARED_DIR) else ""
    pr = kp.split("static inline int pms_pc_port_refused(int port) {", 1)
    pr = pr[1].split("\n}\n", 1)[0] if len(pr) == 2 else ""
    pr_ports = set(int(x) for x in re.findall(r"\b(\d{2,5})\b", strip_comments(pr)))
    ok({9020, 9021, 9090, 2121, 1337, 8084, 9045, 8095, 10101, 8770, 53, 3232, 9081, 9028, 12800} <= pr_ports and
       8710 not in pr_ports,
       "shared: pms_pc_port_refused holds both consoles' own ports (ELF loaders, GoldHEN, Payload Manager, "
       "OmniPad's injector and API, ShadowMountPlus, ps4mount, nanodns) and never a companion's 8710",
       repr(sorted(pr_ports)))
    pa = _body(ps5_code, "static int pc_addr_ok(const char *ip, int port) {")
    rg = _body(ps5_code, "static int pc_register(const char *ip, int port, const char *row_id) {")
    rg_first = [ln.strip() for ln in strip_comments(rg).splitlines() if ln.strip()][:1]
    ok("return pms_pc_addr_ok(ip, port, lan_ip_str());" in pa and rg_first == ["if (!pc_addr_ok(ip, port)) return 0;"],
       "PS5: pc_register keeps nothing the shared rule refuses, against this console's own address - its "
       "first statement", repr(rg_first))
    # A PEER'S ROW IS ASKED ABOUT IN THE LOCK SECTION THAT KEEPS IT (4.0.4): pc_addr_ok first, outside g_pcs_lock
    # (it takes g_self_lock and lan_ip_str's lock, never held under this one), then pc_adopt_ok inside it - which
    # takes no lock itself and is asked nowhere else. Two sections let an announcement land between the two.
    ao = _body(ps5_code, "static int pc_adopt_ok(const char *ip, const char *id, long long now) {")
    i_ok, i_lk = rg.find("pc_addr_ok(ip, port)"), rg.find("pthread_mutex_lock(&g_pcs_lock);")
    i_ad = rg.find("if (row_id && !pc_adopt_ok(ip, row_id, now)) {")
    ok(ao and 0 <= i_ok < i_lk < i_ad and rg.count("pthread_mutex_lock(") == 1 and "pthread_mutex" not in ao and
       ps5_code.count("pc_adopt_ok(") == 2,
       "PS5: a peer's row is asked about (pc_adopt_ok, which takes no lock) inside the one g_pcs_lock section of "
       "pc_register that keeps it, after pc_addr_ok outside it, and nowhere else")
    # THE ADDRESS AN ANNOUNCEMENT ARRIVED ON IS THIS CONSOLE'S: lan_ip_str answers 127.0.0.1 for good on a
    # network with no gateway, and the console's own 8710 was then kept and dialled by its own merge
    hd = _body(ps5_code, "static void pc_self_heard(const char *ip) {")
    ok("snprintf(heard, sizeof(heard), \"%s\", g_self_heard);" in pa and
       "if (heard[0] && ip && !strcmp(ip, heard)) return 0;" in pa and
       pa.find("pthread_mutex_unlock(&g_self_lock);") < pa.find("lan_ip_str()") and
       "if (!ip || !ip[0]) return;" in hd and "g_self_heard" in hd,
       "PS5: pc_addr_ok also refuses the address the last announcement arrived on (g_self_heard), its lock "
       "released before lan_ip_str's is taken; an arrival that names none leaves it")
    an = _body(ps5_code, "static int pc_announce(const char *rawpath, const char *arrived) {")
    rp = ps5_code.split('if (!strcmp(path, "/api/register-pc")) {', 1)
    rp = rp[1].split('if (!strcmp(path, "/api/network")) {', 1)[0] if len(rp) == 2 else ""
    fl = _body(ps5_code, "static void fd_local_ip(int fd, char *out, size_t osz) {")
    ok("fd_local_ip(fd, here, sizeof(here));" in rp and "pc_announce(rawpath, here);" in rp and
       "pc_register(" not in rp and "g_pc_url" not in strip_comments(rp) and
       0 <= an.find("pc_self_heard(arrived);") < an.find('qparam_fit(rawpath, "ip", ipb, sizeof(ipb)) != 1') and
       'qparam_fit(rawpath, "port", ptb, sizeof(ptb)) != 1' in an and 'strspn(ptb, "0123456789")' in an and
       "atoi(pt)" not in an and
       0 <= an.find("if (!pc_register(ipb, port, NULL)) {") < an.find("snprintf(g_pc_url") and
       "getsockname(fd," in fl and "== 127" in fl,
       "PS5: /api/register-pc keeps an address only through pc_announce - its whole decoded value and a "
       "whole port of digits, never the address it arrived on (fd_local_ip), through pc_register, and the "
       "UI's last-announced url only for one that was kept")
    writers = [ln.strip() for ln in strip_comments(ps5_code).splitlines()
               if re.search(r"(snprintf|strcpy|strncpy|memcpy)\s*\(\s*g_pcs\[\w+\]\.ip\b", ln)]
    ok(len(writers) == 1 and "g_pcs[slot].ip" in writers[0] and "g_pcs[slot].ip" in rg,
       "PS5: pc_register is the only writer of a PC's address", "; ".join(writers)[:300])
    readers = {}
    for head in ("static int pms_companion_first(char *url, size_t usz) {",
                 "static char *pc_network_json(long long stale_ms) {",
                 "static char *pc_pcs_json(long long stale_ms) {",
                 "static char *pc_companion_json(long long stale_ms) {",
                 "static char *pc_sources_json(long long stale_ms, int smp, int dpi, int fport) {",
                 "static int pc_fresh_count(long long stale_ms) {",
                 "static int lib_drives_json(char *out, size_t osz, int int_count, int ext_count, long long ext_used) {"):
        b = _body(ps5_code, head)
        readers[head.split("(")[0].split()[-1].lstrip("*")] = ("pc_table_fresh(pcs," in b and "g_pcs" not in strip_comments(b))
    tf = _body(ps5_code, "static void pc_table_fresh(pcpeer_t pcs[PC_MAX], long long stale_ms) {")
    ok(all(readers.values()) and len(readers) == 7 and "!pc_addr_ok(pcs[i].ip, pcs[i].port)" in tf,
       "PS5: the release ask, the /api/network, /api/pcs, /api/companion and /api/sources replies, the scan's "
       "count and the storage bar's PC tiles read the table only through pc_table_fresh, which drops what "
       "is not another machine's", repr(readers))
    # NO OTHER FUNCTION READS THE TABLE ITSELF: the copy every reader takes, the one writer and the three
    # that write a field of an entry back, the dial signature, and the library merge (which asks again)
    sc5 = strip_comments(ps5_code)
    uses, inside = set(), 0
    for m in re.finditer(r"^(?:static\s+)?(?:inline\s+)?[A-Za-z_][\w \t\*]*?\b(\w+)\s*\([^;{]*?\)\s*\{\n(.*?)\n\}\n",
                         sc5, re.M | re.S):
        k = len(re.findall(r"\bg_pcs\b", m.group(2)))
        if k:
            uses.add(m.group(1))
            inside += k
    # pc_set_identity writes an entry's id and name back and retires the same machine's old entry;
    # pc_adopt_ok only reads, for the library merge's peer-of-peer discovery, inside pc_register's own
    # lock section; pc_dial_note writes back what one dial of the merge found, and pc_dial_cut that the
    # merge's budget left a PC out (4.0.4); pc_note_reach writes back whether the merge's dial got through
    # (4.0.4, Wi-Fi), which the replies say through pc_reach_word
    want_uses = {"pc_table_fresh", "pms_companion_failed", "pc_register", "pc_set_version", "merge_pc_library",
                 "pcs_dial_sig", "build_library_json_raw", "pc_set_identity", "pc_adopt_ok", "pc_dial_note",
                 "pc_dial_cut", "pc_note_reach"}
    ok(uses == want_uses and inside + 1 == len(re.findall(r"\bg_pcs\b", sc5)),
       "PS5: no window reply reads g_pcs itself - only pc_table_fresh, the writers of an entry, the dial "
       "signature and the library merge", repr(sorted(uses ^ want_uses)))
    mg = ps5_code.split("merge_pc_library(local_copy[i].ip", 1)
    mg = mg[0][-1600:] if len(mg) == 2 else ""
    ok("if (!pc_addr_ok(local_copy[i].ip, local_copy[i].port)) continue;" in mg,
       "PS5: the library merge does not dial an entry this console's own address moved onto")
    for rt, fn in (('"/api/network"', "pc_network_json(PC_STALE_MS)"), ('"/api/pcs"', "pc_pcs_json(PC_STALE_MS)"),
                   ('"/api/sources"', "pc_sources_json(PC_STALE_MS, smp, dpi, fport)")):
        blk = ps5_code.split("if (!strcmp(path, %s)) {" % rt, 1)
        blk = blk[1].split("if (!strcmp(path,", 1)[0] if len(blk) == 2 else ""
        ok(fn in blk and "char o[" not in blk and "pcsrc" not in blk,
           "PS5: %s is built on the heap by %s, every fresh PC listed (G5.1)" % (rt, fn.split("(")[0]))
    blk = ps5_code.split('if (!strcmp(path, "/api/network/scan")) {', 1)
    blk = blk[1].split("if (!strcmp(path,", 1)[0] if len(blk) == 2 else ""
    ok("pc_fresh_count(PC_STALE_MS)" in blk and "g_pcs" not in strip_comments(blk),
       "PS5: /api/network/scan counts the PCs /api/network lists (pc_fresh_count)")
    p4r = _body(ps4_code, "static void pc_register(const char *ip, int port, const char *name, const char *ver) {")
    p4_first = [ln.strip() for ln in strip_comments(p4r).splitlines() if ln.strip()][:1]
    ok(p4_first == ["if (!pc_addr_ok(ip, port)) return;"],
       "PS4: pc_register keeps nothing its pc_addr_ok refuses - its first statement", repr(p4_first))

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
