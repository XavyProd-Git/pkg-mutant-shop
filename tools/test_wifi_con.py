# -*- coding: utf-8 -*-
"""The consoles on Wi-Fi (4.0.4): what the PS5 and the PS4 do when the road to a PC is a radio link.

A laptop was moved from its cable to Wi-Fi while the app ran, and everything a console does with a PC was looked at
again for a link that stalls, drops and comes back with another address. What the consoles do now:

  * the PS5 merges a PC's library only from a WHOLE federation document - a 200 and every byte its Content-Length
    names: a document cut by a three-second stall used to merge part of that PC's games, as a success;
  * it dials the PCs that answer, and answer quickly, first; a build with a document to answer from runs on a worker
    behind it and gets the room a Wi-Fi PC needs; a build that left out a PC it should have had (a first failure in a
    row, or one the budget cut off) lives LIB_PARTIAL_MS from its end instead of a minute; a PC that keeps failing
    shortens none, and PCs that do not all fit in one budget take turns - the one left out is dialled first next time,
    and only the first cut in a row shortens a build;
  * a PS5 pull that dropped mid-way is picked up in place from its .part - http:// only, while each try moves bytes,
    at most three more times, the job saying so while it waits - and a pull that ends on the road says why "net" to the
    PC that asked;
  * the room check of a fetch counts what its .part already holds, on both consoles;
  * the PS4 keeps the part of a download that broke on the road, for a later job from the same address only, in a note
    on disk that a restart does not lose, and its room check counts as free the parts a job removes before a byte comes;
  * the PS5 asks for its own address again on a clock instead of keeping the first one for the life of the payload.

No console and no network: the C is the real functions lifted from both servers and compiled in WSL, against a
stand-in HTTP server on 127.0.0.1 inside the program itself; what cannot be lifted is read. Port 8710 is never used.

    python tools/test_wifi_con.py
    python tools/test_wifi_con.py --perturb     each perturbation below must turn a check red
"""
import io
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PS5_C = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
PS4_C = os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")
LANE_H = os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h")
os.environ.setdefault("PMS_TEST_MODE", "1")
sys.path.insert(0, HERE)
from ps4_sync_cheat_core import defn, region   # noqa: E402

# (perturbation, which file, the text in it, what it becomes) - each must turn at least one check red
PERTURB = [
    # the federation document, whole or not at all
    ("a federation document cut short is merged", "ps5",
     "if (!body || status != 200 || (clen >= 0 ? (long long)blen < clen : !ended)) { free(buf); return NULL; }",
     "if (!body) { free(buf); return NULL; }"),
    ("a federation document's status is not read", "ps5", "if (!body || status != 200 || (", "if (!body || ("),
    ("any 2xx answer is taken as a federation document", "ps5", "if (!body || status != 200 || (",
     "if (!body || status / 100 != 2 || ("),
    ("a document with no length, cut by a stall, is kept whole", "ps5",
     "        if (r == 0) { ended = 1; break; }\n        if (r < 0) break;",
     "        if (r == 0) { ended = 1; break; }\n        if (r < 0) { ended = 1; break; }"),
    ("a document running past its Content-Length is kept whole", "ps5", "    if (clen >= 0) blen = (size_t)clen;\n", ""),
    ("a PC that answered badly reads as one that could not be reached", "ps5",
     "    *how = 2;\n    char req[512];", "    char req[512];"),
    # the merge's record of each PC
    ("a document that came back cut buys a back-off", "ps5",
     "        if (mr == -1) g_pcs[k].fail_ms = now;\n", "        if (mr) g_pcs[k].fail_ms = now;\n"),
    ("every failure in a row shortens a build", "ps5",
     "            first = (g_pcs[k].dial_fails == 0);\n", "            first = 1;\n"),
    ("a whole document leaves the count of failures", "ps5",
     "        } else {\n            g_pcs[k].dial_fails = 0;\n        }\n", "        }\n"),
    ("a dial's record is written into an entry retired meanwhile", "ps5",
     "strcmp(g_pcs[k].ip, ip) || g_pcs[k].last_ms == PC_RETIRED_MS) continue;", "strcmp(g_pcs[k].ip, ip)) continue;"),
    ("a dial does not end the turn the budget gave a PC", "ps5",
     "        g_pcs[k].dial_cut = 0;                   /* dialled: its turn came */\n", ""),
    ("the dial order puts a failing PC first", "ps5",
     "(pcs[i].dial_fails ? 2 : (pcs[i].dial_ms > PEER_SLOW_MS && !pcs[i].dial_cut) ? 1 : 0)",
     "(pcs[i].dial_fails ? 0 : (pcs[i].dial_ms > PEER_SLOW_MS && !pcs[i].dial_cut) ? 1 : 0)"),
    ("the dial order leaves a PC the budget left out where it was", "ps5",
     "(pcs[i].dial_ms > PEER_SLOW_MS && !pcs[i].dial_cut) ? 1 : 0)", "(pcs[i].dial_ms > PEER_SLOW_MS) ? 1 : 0)"),
    ("a PC the budget left out is not marked", "ps5", "            g_pcs[k].dial_cut = 1;\n", ""),
    ("a PC the budget left out is marked in an entry retired meanwhile", "ps5",
     "!strcmp(g_pcs[k].ip, ip) && g_pcs[k].last_ms != PC_RETIRED_MS) {\n            g_pcs[k].dial_cut = 1;",
     "!strcmp(g_pcs[k].ip, ip)) {\n            g_pcs[k].dial_cut = 1;"),
    ("the merge dials in table order", "ps5",
     "        pc_dial_order(local_copy);           /* the answering and quick first (4.0.4) */\n", ""),
    ("a build on a worker keeps the accept loop's short ceiling", "ps5",
     "long long budget = have_doc ? PEER_MERGE_BUDGET_BG_MS : PEER_MERGE_BUDGET_MS;",
     "long long budget = PEER_MERGE_BUDGET_MS;"),
    ("the build the accept loop waits for gets the worker's ceiling", "ps5",
     "long long budget = have_doc ? PEER_MERGE_BUDGET_BG_MS : PEER_MERGE_BUDGET_MS;",
     "long long budget = PEER_MERGE_BUDGET_BG_MS;"),
    ("a peer block that left out a PC is kept twenty seconds", "ps5",
     "g_peer_cache_ms = partial ? kept_ms - (PEER_CACHE_MS - LIB_PARTIAL_MS) : kept_ms;", "g_peer_cache_ms = kept_ms;"),
    ("a document that left out a PC is kept a minute", "ps5",
     "g_lib_at = g_lib_partial ? built - (LIB_MEMO_MAX_S * 1000LL - LIB_PARTIAL_MS) : at;", "g_lib_at = at;"),
    ("a short-lived document's life counts from the start of its build", "ps5",
     "g_lib_at = g_lib_partial ? built - (", "g_lib_at = g_lib_partial ? at - ("),
    ("a budget that cut off an answering PC is not a short-lived build", "ps5",
     "                if (!local_copy[i].dial_fails) cut_answering = 1;   /* an answering PC was left out */\n", ""),
    ("a PC the budget left out is not dialled first next time", "ps5",
     "                pc_dial_cut(local_copy[i].ip, local_copy[i].port);\n", ""),
    ("the budget marks only the first PC it leaves out", "ps5",
     "                pc_dial_cut(local_copy[i].ip, local_copy[i].port);\n                continue;",
     "                pc_dial_cut(local_copy[i].ip, local_copy[i].port);\n                break;"),
    ("two budget cuts in a row both make short-lived builds", "ps5",
     "        if (cut_answering && !cut_before) partial = 1;", "        if (cut_answering) partial = 1;"),
    ("the merge forgets that it was cut", "ps5", "        cut_before = (cut > 0);\n", ""),
    ("a document built from a short-lived block lives a minute", "ps5",
     "                if (g_peer_cache_partial) g_lib_partial = 1;   /* short-lived as the block it carries */\n", ""),
    ("the merge reads the document with http_get_ip_to again", "ps5",
     "    char *doc = pc_fed_get(ip, port, connect_ms, &blen, &how);\n    if (!doc) return how == 1 ? -1 : -2;",
     "    char *doc = http_get_ip_to(ip, port, \"/api/federation\", &blen, 3);\n    (void)how; (void)connect_ms;\n"
     "    if (!doc) return -1;"),
    ("the merge writes a PC's name into the entry at its address on another port", "ps5",
     "            if (g_pcs[i].port == port && !strcmp(g_pcs[i].ip, ip) && g_pcs[i].last_ms != PC_RETIRED_MS) {",
     "            if (!strcmp(g_pcs[i].ip, ip) && g_pcs[i].last_ms != PC_RETIRED_MS) {"),
    ("the merge writes a PC's name into an entry retired while it read the document", "ps5",
     "            if (g_pcs[i].port == port && !strcmp(g_pcs[i].ip, ip) && g_pcs[i].last_ms != PC_RETIRED_MS) {",
     "            if (g_pcs[i].port == port && !strcmp(g_pcs[i].ip, ip)) {"),
    # a dropped pull
    ("a dropped pull is not picked up in place", "ps5",
     "    for (int t = 0; rc == DL_ERR_NET && t < 3 && !strncmp(url, \"http://\", 7); t++) {",
     "    for (int t = 0; 0; t++) {"),
    ("a try that moved nothing is made again", "ps5",
     "        if (now_has <= had) break;                          /* this try moved nothing */\n", ""),
    ("a pull is tried again until it is whole", "ps5", "rc == DL_ERR_NET && t < 3 &&", "rc == DL_ERR_NET && t < 9 &&"),
    ("a TLS download is tried again", "ps5", " && !strncmp(url, \"http://\", 7); t++) {", "; t++) {"),
    ("a Cancel does not stop the wait", "ps5",
     "            if (cancelled) { snprintf(err, errsz, \"canceled\"); return -2; }\n", ""),
    ("the waits are not five, fifteen and thirty seconds", "ps5",
     "DL_NET_WAIT_MS[3] = { 5000, 15000, 30000 };", "DL_NET_WAIT_MS[3] = { 1000, 1000, 1000 };"),
    ("the job says nothing while it waits to try again", "ps5",
     "        dl_job_msg(\"The connection dropped - trying again\", said, sizeof(said));\n", ""),
    ("the job keeps saying it waits once it tries again", "ps5", "        dl_job_msg(said, NULL, 0);\n", ""),
    ("a dropped connection reads as any other failure", "ps5",
     "            rc = DL_ERR_NET;\n            snprintf(err, errsz, \"the connection dropped at %lld bytes - try again\", have);",
     "            rc = -1;\n            snprintf(err, errsz, \"the connection dropped at %lld bytes - try again\", have);"),
    ("a short body reads as any other failure", "ps5",
     "        snprintf(err, errsz, \"%s\", https_fail_words(\"short\"));\n        return DL_ERR_NET;",
     "        snprintf(err, errsz, \"%s\", https_fail_words(\"short\"));\n        return -1;"),
    ("a PC that cannot be reached reads as any other failure", "ps5",
     "                             \"try again\", host);\n        return DL_ERR_NET;",
     "                             \"try again\", host);\n        return -1;"),
    ("a file that is gone reads as the road", "ps5",
     "        snprintf(err, errsz, \"%s\", https_fail_words((status == 404 || status == 410) ? \"gone\" : \"answer\"));\n"
     "        return -1;\n    }\n    if (have > 0 && status == 200) have = 0;",
     "        snprintf(err, errsz, \"%s\", https_fail_words((status == 404 || status == 410) ? \"gone\" : \"answer\"));\n"
     "        return DL_ERR_NET;\n    }\n    if (have > 0 && status == 200) have = 0;"),
    ("a directory is counted as bytes a pull already has", "ps5",
     "    return (stat(path, &st) == 0 && S_ISREG(st.st_mode)) ? (long long)st.st_size : 0;",
     "    return (stat(path, &st) == 0) ? (long long)st.st_size : 0;"),
    ("dl_worker does not say why \"net\"", "ps5", "        snprintf(g_job.why, sizeof(g_job.why), \"net\");\n", ""),
    ("dl_worker downloads once, as before", "ps5",
     "    int rc = dl_fetch_resuming(g_job.url, g_job.path, err, sizeof(err));",
     "    int rc = http_download(g_job.url, g_job.path, err, sizeof(err));"),
    # the room a fetch needs
    ("the PS5's room check asks for the whole file again", "ps5",
     "    return (archive ? want * 3 : want) - had;", "    (void)had; return archive ? want * 3 : want;"),
    ("a part longer than the download is subtracted", "ps5",
     "S_ISREG(st.st_mode) && (long long)st.st_size < want)", "S_ISREG(st.st_mode))"),
    ("the PS5's room check takes a directory for its part", "ps5",
     "if (part && stat(part, &st) == 0 && S_ISREG(st.st_mode) && (long long)st.st_size < want)",
     "if (part && stat(part, &st) == 0 && (long long)st.st_size < want)"),
    ("the PS5 route asks for room without its part", "ps5",
     "long long want = fetch_room_need(rpart, want_size, want_archive);",
     "long long want = fetch_room_need(NULL, want_size, want_archive);"),
    # the console's own address
    ("the address is kept for the life of the payload", "ps5",
     "    if (cur < 0 || now - asked_ms >= LAN_IP_ASK_MS) {", "    if (cur < 0) {"),
    ("the address is asked on every call", "ps5", "    if (cur < 0 || now - asked_ms >= LAN_IP_ASK_MS) {", "    if (1) {"),
    ("a lookup that finds nothing is asked again at every call", "ps5",
     "        asked_ms = now;\n        lan_ip_ask(ip, sizeof(ip));\n",
     "        lan_ip_ask(ip, sizeof(ip));\n        if (strcmp(ip, \"127.0.0.1\") != 0) asked_ms = now;\n"),
    ("a lookup that finds none forgets the real address", "ps5",
     "        if (strcmp(ip, \"127.0.0.1\") != 0 && (cur < 0 || strcmp(ips[cur], ip) != 0)) {",
     "        if (cur < 0 || strcmp(ips[cur], ip) != 0) {"),
    ("one buffer: the answer handed out is written over", "ps5", "            int nx = cur < 0 ? 0 : 1 - cur;",
     "            int nx = 0;"),
    # the PS4's own downloads
    ("the PS4 deletes the part on every failure", "ps4",
     "        if (!noted || !p4_dl_part_keeps(rc, err)) p4_part_drop(part);", "        p4_part_drop(part);"),
    ("the PS4 keeps a part its note could not name", "ps4",
     "        if (!noted || !p4_dl_part_keeps(rc, err)) p4_part_drop(part);",
     "        if (!p4_dl_part_keeps(rc, err)) p4_part_drop(part);"),
    ("the PS4 keeps a part after a cancel", "ps4", "    if (rc == -2 || !err) return 0;", "    if (!err) return 0;"),
    ("the PS4 keeps the part of a file that is gone", "ps4", "strcmp(err, https_fail_words(\"gone\")) && ", ""),
    ("the PS4 keeps every part, a road failure or not", "ps4",
     "    return strcmp(err, https_fail_words(\"gone\")) && strcmp(err, https_fail_words(\"answer\")) &&\n"
     "           strcmp(err, https_fail_words(\"open\"));", "    return 1;"),
    ("the route takes up a part another address left", "ps4",
     "return p4_kept_read(kp, sizeof(kp), ku, sizeof(ku)) && !strcmp(kp, part) && !strcmp(ku, url) &&",
     "return p4_kept_read(kp, sizeof(kp), ku, sizeof(ku)) && !strcmp(kp, part) &&"),
    ("a directory noted as a part is taken up", "ps4",
     "           stat(part, &st) == 0 && S_ISREG(st.st_mode);\n}", "           stat(part, &st) == 0;\n}"),
    ("a job picks up a part another address left", "ps4",
     "    if (!had || strcmp(kp, part) || strcmp(ku, url)) unlink(part);\n", "    if (!had || strcmp(kp, part)) unlink(part);\n"),
    ("a job picks up any part it finds", "ps4", "    if (!had || strcmp(kp, part) || strcmp(ku, url)) unlink(part);\n", ""),
    ("a part noted for another file stays on the drive for good", "ps4", "    if (had && strcmp(kp, part)) unlink(kp);\n", ""),
    ("the note removes the part of the very file whose job starts", "ps4",
     "    if (had && strcmp(kp, part)) unlink(kp);\n", "    if (had) unlink(kp);\n"),
    ("a job's part is not noted before a byte comes", "ps4",
     "    return p4_kept_write(part, url) == 0;\n}", "    (void)url; return 1;\n}"),
    ("a part that goes leaves its note behind", "ps4",
     "    if (part) unlink(part);\n    p4_kept_write(NULL, NULL);\n", "    if (part) unlink(part);\n"),
    ("a part with a line break in its path is noted", "ps4",
     "        if (strpbrk(part, \"\\r\\n\") || strpbrk(url, \"\\r\\n\")) return -1;\n", ""),
    ("a digest that does not match leaves the note behind", "ps4",
     "            p4_part_drop(part);\n            dlj_step(\"download\", \"error\", \"The download does not match",
     "            unlink(part);\n            dlj_step(\"download\", \"error\", \"The download does not match"),
    ("a file put in place leaves its part's note behind", "ps4",
     "    p4_part_drop(NULL);                /* in place under its own name: there is no part left to pick up */\n", ""),
    ("a whole part that could not be put in place goes unnoted", "ps4", "        if (!noted) p4_kept_write(part, url);\n", ""),
    ("the note is not among the files a power cut is mended for", "ps4",
     "\"selfswap\", \".keptpart\", NULL };", "\"selfswap\", NULL };"),
    ("the route counts no room a job gives back", "ps4",
     "                long long freeb = (long long)vfs.f_bavail * (long long)vfs.f_frsize +\n"
     "                                  p4_part_gives_back(rpart, url, dest);",
     "                long long freeb = (long long)vfs.f_bavail * (long long)vfs.f_frsize;"),
    ("the part a job picks up is counted as room it gives back", "ps4",
     "    if ((!had || strcmp(kp, rpart) || strcmp(ku, url)) && stat(rpart, &st) == 0 && S_ISREG(st.st_mode))",
     "    if (stat(rpart, &st) == 0 && S_ISREG(st.st_mode))"),
    ("a directory where the part should be is counted as room given back", "ps4",
     "    if ((!had || strcmp(kp, rpart) || strcmp(ku, url)) && stat(rpart, &st) == 0 && S_ISREG(st.st_mode))",
     "    if ((!had || strcmp(kp, rpart) || strcmp(ku, url)) && stat(rpart, &st) == 0)"),
    ("a part noted for another file is not counted as room given back", "ps4",
     "        back += (long long)st.st_size;\n    return back;", "        back += 0;\n    return back;"),
    ("a part noted on another drive is counted as room given back here", "ps4",
     "S_ISREG(st.st_mode) &&\n        st.st_dev == ds.st_dev)", "S_ISREG(st.st_mode))"),
    ("the PS4 route asks for room without its part", "ps4",
     "long long wantb = fetch_room_need(p4_part_resumable(rpart, url) ? rpart : NULL,",
     "long long wantb = fetch_room_need(NULL,"),
    ("the PS4's room check asks for the whole file again", "ps4",
     "    return (archive ? want * 3 : want) - had;", "    (void)had; return archive ? want * 3 : want;"),
    ("the PS4's room check takes a directory for its part", "ps4",
     "if (part && stat(part, &st) == 0 && S_ISREG(st.st_mode) && (long long)st.st_size < want)",
     "if (part && stat(part, &st) == 0 && (long long)st.st_size < want)"),
]

_SRC = {"ps5": PS5_C, "ps4": PS4_C, "lane": LANE_H}
_TEXT = {k: io.open(p, encoding="utf-8", errors="replace").read() for k, p in _SRC.items()}
_one = os.environ.get("PMS_WIFI_CON_PERTURB", "")
if _one and "--perturb" not in sys.argv:
    _lab, _which, _old, _new = PERTURB[int(_one)]
    if _TEXT[_which].count(_old) != 1:
        raise SystemExit("PERTURB-MISS: the text occurs %d times in %s, not once"
                         % (_TEXT[_which].count(_old), os.path.basename(_SRC[_which])))
    _TEXT[_which] = _TEXT[_which].replace(_old, _new)

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, ("" if cond or detail == "" else "  - %s" % (detail,))))
    return bool(cond)


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def lift(text, regions, funcs, swaps=None):
    """The regions and functions, in order, from `text` - with each swap made in its function, which must find it."""
    lines = text.split("\n")
    parts = []
    for first, last in regions:
        t = region(lines, first, last)
        if t is None:
            return None, "region %r not found" % first
        parts.append(t)
    body = []
    for fn in funcs:
        t = defn(lines, fn)
        if t is None:
            return None, "%s not found" % fn
        for old, new in (swaps or {}).get(fn, ()):
            if t.count(old) != 1:
                return None, "%s: the swap's text %r occurs %d times" % (fn, old, t.count(old))
            t = t.replace(old, new)
        body.append(t)
    return parts, body


def run_c(name, text):
    work = tempfile.mkdtemp(prefix="pms-wifi-con-")
    src = os.path.join(work, name + ".c")
    io.open(src, "w", encoding="utf-8", newline="\n").write(text)
    exe = "/tmp/pms-wifi-con-%s-%d" % (name, os.getpid())
    cmd = ('cc -O1 -w -pthread -o %s "%s" && %s; rc=$?; rm -f %s; exit $rc' % (exe, wsl_path(src), exe, exe))
    try:
        r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, timeout=600)
    except Exception as e:                           # noqa: BLE001
        return 99, "WSL could not run the program: %r" % (e,)
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


def run_program(label, out):
    rc, text = out
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("[PASS]") or s.startswith("[FAIL]"):
            ok(s[7:].strip(), s.startswith("[PASS]"))
    ok("%s: the program built and ran to its end" % label, rc in (0, 1) and "check(s)" in text,
       text[-900:] if rc not in (0, 1) or "check(s)" not in text else "")


# ---- the PS5: the merge's fetch and record, the pull, the room, the address - compiled from server.c ----------------
PRELUDE5 = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <stdint.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <time.h>
#include <unistd.h>
#include <netdb.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <arpa/inet.h>
static long long g_now = 5000000LL;             /* the console's clock, moved by the driver */
static long long now_ms_local(void) { return g_now; }
static void ilog(const char *fmt, ...) { (void)fmt; }
'''

REGIONS5 = (
    ("#define PC_MAX 8", "static pthread_mutex_t g_pcs_lock"),
    ("#define PC_STALE_MS", "#define PEER_SLOW_MS"),
    ("#define CONNECT_MS", "#define CONNECT_DL_MS"),
    ("#define DL_BUF", "#define DL_BUF"),
    # the download job record (three regions: the extractor reads sixty lines at most)
    ("enum { JOB_IDLE = 0", "int       ar_keep;"),
    ("/* ---- 3.99.5: A PAYLOADS & HOMEBREWS JOB", "struct { char k[12];"),
    ("} dl_job_t;", "static pthread_mutex_t g_job_mtx"),
    ("#define LAN_IP_ASK_MS", "#define LAN_IP_ASK_MS"),
)

AFTER_REGIONS5 = r'''
/* THE TLS LANE: a download that moves bytes and then breaks on the road - it must never be made again */
static int g_https_calls;
static int https_download(const char *url, const char *dest, char *err, size_t errsz) {
    (void)url;
    g_https_calls++;
    FILE *f = fopen(dest, "ab");
    if (f) { fputs("0123456789", f); fclose(f); }
    snprintf(err, errsz, "the connection dropped at 10 bytes - try again");
    return DL_ERR_NET;
}
/* THE ROUTING TABLE: what it answers, and how often it is asked */
static int g_ask_n;
static char g_ask_ip[24] = "127.0.0.1";
static void lan_ip_ask(char *ip, size_t isz) { g_ask_n++; snprintf(ip, isz, "%s", g_ask_ip); }
/* THE WAIT between two tries of a dropped pull: counted, never slept; a check may have a Cancel arrive in it, and
   what the job said while it waited is kept for the check */
static long long g_waited_us;
static int g_cancel_in_wait;
static char g_msg_in_wait[220];
static void test_wait(long us) {
    g_waited_us += us;
    pthread_mutex_lock(&g_job_mtx);
    snprintf(g_msg_in_wait, sizeof(g_msg_in_wait), "%s", g_job.msg);
    if (g_cancel_in_wait) g_job.cancel = 1;
    pthread_mutex_unlock(&g_job_mtx);
}
'''

FUNCS5 = ("write_all", "write_all_checked", "connect_deadline", "pc_fed_get", "pc_dial_note", "pc_dial_cut",
          "pc_dial_order", "url_split", "tcp_connect_host", "https_fail_words", "http_download", "dl_part_bytes",
          "dl_job_msg", "dl_fetch_resuming", "fetch_room_need", "lan_ip_str")
SWAPS5 = {"dl_fetch_resuming": [("usleep(", "test_wait(")]}

DRIVER5 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) fails++; printf("  [%s] %s\n", c ? "PASS" : "FAIL", what); }

/* ---- the stand-in PC: one HTTP server on 127.0.0.1, one connection at a time ---- */
#define FILE_N 300000
static unsigned char g_file[FILE_N];
static int g_ls = -1, g_port;
static pthread_mutex_t g_srv_lock = PTHREAD_MUTEX_INITIALIZER;
static int g_gets, g_heads, g_ranged;
static int g_cut_first = -1, g_cut_rest = -1;   /* body bytes a GET of /f sends before it is cut; -1 all */
static int g_cut_rst;                           /* cut with a reset, once the client has read what came */
static int g_fed_mode;
static const char FED_BODY[] = "{\"name\":\"WIFI-PC\",\"count\":0,\"games\":[]}";
static void srv_reset(void) {
    pthread_mutex_lock(&g_srv_lock);
    g_gets = g_heads = g_ranged = 0;
    g_cut_first = g_cut_rest = -1;
    g_cut_rst = 0;
    pthread_mutex_unlock(&g_srv_lock);
}
static void send_str(int c, const char *s) { write_all(c, s, strlen(s)); }
static void serve(int c, const char *req) {
    char h[256];
    size_t bl = strlen(FED_BODY);
    if (!strncmp(req, "HEAD /f ", 8)) {
        pthread_mutex_lock(&g_srv_lock); g_heads++; pthread_mutex_unlock(&g_srv_lock);
        snprintf(h, sizeof(h), "HTTP/1.1 200 OK\r\nContent-Length: %d\r\nConnection: close\r\n\r\n", FILE_N);
        send_str(c, h);
    } else if (!strncmp(req, "GET /f ", 7)) {
        long long from = 0;
        const char *rg = strcasestr(req, "\r\nRange: bytes=");
        if (rg) from = atoll(rg + 15);
        pthread_mutex_lock(&g_srv_lock);
        int nth = g_gets++;
        if (rg) g_ranged++;
        int cut = nth == 0 ? g_cut_first : g_cut_rest, rst = g_cut_rst;
        pthread_mutex_unlock(&g_srv_lock);
        if (from > 0)
            snprintf(h, sizeof(h), "HTTP/1.1 206 Partial Content\r\nContent-Length: %lld\r\nConnection: close\r\n\r\n",
                     (long long)FILE_N - from);
        else
            snprintf(h, sizeof(h), "HTTP/1.1 200 OK\r\nContent-Length: %d\r\nConnection: close\r\n\r\n", FILE_N);
        send_str(c, h);
        long long n = FILE_N - from;
        if (cut >= 0 && cut < n) n = cut;
        write_all(c, (const char *)g_file + from, (size_t)n);
        if (cut >= 0 && rst) {
            usleep(300000);
            struct linger lg;
            lg.l_onoff = 1; lg.l_linger = 0;
            setsockopt(c, SOL_SOCKET, SO_LINGER, &lg, sizeof(lg));
        }
    } else if (!strncmp(req, "GET /404 ", 9) || !strncmp(req, "HEAD /404 ", 10)) {
        if (req[0] == 'G') { pthread_mutex_lock(&g_srv_lock); g_gets++; pthread_mutex_unlock(&g_srv_lock); }
        send_str(c, "HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n");
    } else if (!strncmp(req, "GET /api/federation ", 20)) {
        if (g_fed_mode == 0 || g_fed_mode == 5) {          /* whole - and (5) with more after it than it said */
            snprintf(h, sizeof(h), "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n", (int)bl);
            send_str(c, h);
            write_all(c, FED_BODY, bl);
            if (g_fed_mode == 5) send_str(c, "XYZ");
        } else if (g_fed_mode == 1) {                      /* ends before its length */
            snprintf(h, sizeof(h), "HTTP/1.1 200 OK\r\nContent-Length: %d\r\n\r\n", (int)bl + 100);
            send_str(c, h);
            write_all(c, FED_BODY, bl);
        } else if (g_fed_mode == 2) {                      /* stalls in the middle, past the 3 s read */
            snprintf(h, sizeof(h), "HTTP/1.1 200 OK\r\nContent-Length: %d\r\n\r\n", (int)bl);
            send_str(c, h);
            write_all(c, FED_BODY, bl / 2);
            usleep(4000000);
            write_all(c, FED_BODY + bl / 2, bl - bl / 2);
        } else if (g_fed_mode == 3) {
            send_str(c, "HTTP/1.1 404 Not Found\r\nContent-Length: 9\r\n\r\nnot found");
        } else if (g_fed_mode == 6) {                      /* no length, and it stalls in the middle past the read */
            send_str(c, "HTTP/1.0 200 OK\r\nContent-Type: application/json\r\n\r\n");
            write_all(c, FED_BODY, bl / 2);
            usleep(4000000);
            write_all(c, FED_BODY + bl / 2, bl - bl / 2);
        } else if (g_fed_mode == 7) {                      /* a 2xx that is not a 200, whole as it says */
            snprintf(h, sizeof(h), "HTTP/1.1 206 Partial Content\r\nContent-Length: %d\r\n\r\n", (int)bl);
            send_str(c, h);
            write_all(c, FED_BODY, bl);
        } else {                                           /* (4) no length at all: a clean end says it is whole */
            send_str(c, "HTTP/1.0 200 OK\r\nContent-Type: application/json\r\n\r\n");
            write_all(c, FED_BODY, bl);
        }
    } else {
        send_str(c, "HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\n\r\n");
    }
}
static void *srv(void *a) {
    (void)a;
    for (;;) {
        int c = accept(g_ls, NULL, NULL);
        if (c < 0) continue;
        char req[4096];
        int n = 0;
        while (n < (int)sizeof(req) - 1) {
            ssize_t r = read(c, req + n, sizeof(req) - 1 - n);
            if (r <= 0) break;
            n += (int)r;
            req[n] = 0;
            if (strstr(req, "\r\n\r\n")) break;
        }
        req[n] = 0;
        serve(c, req);
        close(c);
    }
    return NULL;
}
static int closed_port(void) {
    int s = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
    bind(s, (struct sockaddr *)&a, sizeof(a));
    socklen_t al = sizeof(a);
    getsockname(s, (struct sockaddr *)&a, &al);
    close(s);
    return ntohs(a.sin_port);
}
static long long fsize(const char *p) { struct stat st; return stat(p, &st) == 0 ? (long long)st.st_size : -1; }
static int same_prefix(const char *p, long long n) {
    FILE *f = fopen(p, "rb");
    if (!f) return 0;
    unsigned char *b = (unsigned char *)malloc((size_t)n + 1);
    size_t got = fread(b, 1, (size_t)n + 1, f);
    fclose(f);
    int same = (long long)got == n && !memcmp(b, g_file, (size_t)n);
    free(b);
    return same;
}
static void job_reset(void) { pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx); }
static void make_file(const char *p, int n) {
    FILE *f = fopen(p, "wb");
    for (int i = 0; f && i < n; i++) fputc('x', f);
    if (f) fclose(f);
}
static int slot_of(const char *ip) { for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, ip)) return i; return -1; }
static void put_pc(int i, const char *ip, int fails_, int ms) {
    memset(&g_pcs[i], 0, sizeof(g_pcs[i]));
    snprintf(g_pcs[i].ip, sizeof(g_pcs[i].ip), "%s", ip);
    g_pcs[i].port = 8711;
    g_pcs[i].dial_fails = fails_;
    g_pcs[i].dial_ms = ms;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    for (int i = 0; i < FILE_N; i++) g_file[i] = (unsigned char)((i * 7 + 3) & 0xFF);
    {
        int one = 1;
        struct sockaddr_in a;
        g_ls = socket(AF_INET, SOCK_STREAM, 0);
        setsockopt(g_ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
        memset(&a, 0, sizeof(a));
        a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
        bind(g_ls, (struct sockaddr *)&a, sizeof(a));
        listen(g_ls, 16);
        socklen_t al = sizeof(a);
        getsockname(g_ls, (struct sockaddr *)&a, &al);
        g_port = ntohs(a.sin_port);
        pthread_t t;
        pthread_create(&t, NULL, srv, NULL);
    }
    char dir[] = "/tmp/pms-wifi5-XXXXXX";
    if (!mkdtemp(dir)) { printf("no temporary folder\n"); return 2; }
    char part[256], url[128], u404[128], ugone[128], utls[128];
    snprintf(part, sizeof(part), "%s/game.ffpfsc.part", dir);
    snprintf(url, sizeof(url), "http://127.0.0.1:%d/f", g_port);
    snprintf(u404, sizeof(u404), "http://127.0.0.1:%d/404", g_port);
    snprintf(ugone, sizeof(ugone), "http://127.0.0.1:%d/f", closed_port());
    snprintf(utls, sizeof(utls), "https://127.0.0.1:%d/f", g_port);
    char err[220];
    long blen;
    int how, rc;
    char *d;

    /* ==== the federation document, whole or not at all (pc_fed_get) ==== */
    g_fed_mode = 0;
    d = pc_fed_get("127.0.0.1", g_port, 1500, &blen, &how);
    ok(d && how == 0 && blen == (long)strlen(FED_BODY) && !strcmp(d, FED_BODY), "PS5: a whole federation document is read whole");
    free(d);
    g_fed_mode = 1;
    d = pc_fed_get("127.0.0.1", g_port, 1500, &blen, &how);
    ok(!d && how == 2, "PS5: one that ends before its Content-Length is no document - its PC answered, but not whole");
    g_fed_mode = 3;
    d = pc_fed_get("127.0.0.1", g_port, 1500, &blen, &how);
    ok(!d && how == 2, "PS5: nor is a 404 - its body is not a library");
    g_fed_mode = 7;
    d = pc_fed_get("127.0.0.1", g_port, 1500, &blen, &how);
    ok(!d && how == 2, "PS5: nor any answer but a 200 - a 206 whole as it says is still no document");
    free(d);
    g_fed_mode = 4;
    d = pc_fed_get("127.0.0.1", g_port, 1500, &blen, &how);
    ok(d && how == 0 && !strcmp(d, FED_BODY), "PS5: a document with no length is whole when the server ends it cleanly");
    free(d);
    g_fed_mode = 5;
    d = pc_fed_get("127.0.0.1", g_port, 1500, &blen, &how);
    ok(d && how == 0 && blen == (long)strlen(FED_BODY) && !strcmp(d, FED_BODY),
       "PS5: what comes after the length a document names is not part of it");
    free(d);
    d = pc_fed_get("127.0.0.1", closed_port(), 1500, &blen, &how);
    ok(!d && how == 1, "PS5: a PC that cannot be reached says so (1), apart from one that answered badly (2)");

    /* ==== the merge's record of each PC (pc_dial_note) and its dial order (pc_dial_order) ==== */
    memset(g_pcs, 0, sizeof(g_pcs));
    put_pc(0, "10.250.0.10", 0, 0);
    int s = slot_of("10.250.0.10");
    g_now += 1000;
    int f1 = pc_dial_note("10.250.0.10", 8711, -1, 3000);
    long long fail_at = g_pcs[s].fail_ms;
    g_now += 1000;
    int f2 = pc_dial_note("10.250.0.10", 8711, -1, 3000);
    ok(f1 == 1 && f2 == 0 && g_pcs[s].dial_fails == 2 && fail_at == g_now - 1000 && g_pcs[s].fail_ms == g_now,
       "PS5: a PC's first failure in a row shortens a build, its second does not - and one it could not reach is backed off");
    int f3 = pc_dial_note("10.250.0.10", 8711, 0, 120);
    ok(f3 == 0 && g_pcs[s].dial_fails == 0 && g_pcs[s].dial_ms == 120, "PS5: a whole document ends the count, and its time is kept");
    g_pcs[s].fail_ms = 0;
    int f4 = pc_dial_note("10.250.0.10", 8711, -2, 3000);
    ok(f4 == 1 && g_pcs[s].fail_ms == 0 && g_pcs[s].dial_fails == 1,
       "PS5: a PC that answered with no whole document is not backed off - it is there, and asked again at the next build");
    ok(pc_dial_note("10.250.0.99", 8711, -1, 10) == 0 && g_pcs[s].dial_fails == 1,
       "PS5: a dial of a PC the table no longer holds writes nothing back");
    put_pc(1, "10.250.0.11", 0, 0);
    g_pcs[1].last_ms = PC_RETIRED_MS;                         /* its machine moved while it was dialled */
    ok(pc_dial_note("10.250.0.11", 8711, -1, 3000) == 0 && g_pcs[1].fail_ms == 0 && g_pcs[1].dial_fails == 0 &&
       g_pcs[1].dial_ms == 0,
       "PS5: ...nor into an entry retired while it was dialled - the next PC on that address starts with nothing of it");
    put_pc(2, "10.250.0.12", 0, 2500);
    pc_dial_cut("10.250.0.12", 8711);                         /* the budget left it out */
    int cut_marked = g_pcs[2].dial_cut;
    pc_dial_cut("10.250.0.11", 8711);
    int cut_retired = g_pcs[1].dial_cut;
    pc_dial_note("10.250.0.12", 8711, 0, 2500);
    ok(cut_marked == 1 && cut_retired == 0 && g_pcs[2].dial_cut == 0,
       "PS5: a PC the budget left out is marked to be dialled first - never an entry retired meanwhile - and its next "
       "dial ends that turn");
    {
        pcpeer_t t[PC_MAX], u[PC_MAX];
        memset(t, 0, sizeof(t));
        snprintf(t[0].ip, 24, "A"); t[0].dial_fails = 1;          /* failed last time */
        snprintf(t[1].ip, 24, "B"); t[1].dial_ms = 2500;          /* slow */
        snprintf(t[2].ip, 24, "C"); t[2].dial_ms = 100;
        snprintf(t[3].ip, 24, "D");                               /* never dialled */
        snprintf(t[4].ip, 24, "E"); t[4].dial_ms = 900;
        memcpy(u, t, sizeof(t));
        pc_dial_order(t);
        char seq[16] = {0};
        int k = 0;
        for (int i = 0; i < PC_MAX; i++) if (t[i].ip[0] && k < 15) seq[k++] = t[i].ip[0];
        pc_dial_order(t);
        char seq2[16] = {0};
        k = 0;
        for (int i = 0; i < PC_MAX; i++) if (t[i].ip[0] && k < 15) seq2[k++] = t[i].ip[0];
        ok(!strcmp(seq, "CDEBA") && !strcmp(seq2, seq),
           "PS5: the merge dials the quick first, then the slow, then the ones that failed - each in table order, every build");
        memcpy(t, u, sizeof(t));
        t[1].dial_cut = 1;                                        /* B, slow, left out by the last budget */
        t[0].dial_cut = 1;                                        /* A failed as well: it stays last */
        pc_dial_order(t);
        char seq3[16] = {0};
        k = 0;
        for (int i = 0; i < PC_MAX; i++) if (t[i].ip[0] && k < 15) seq3[k++] = t[i].ip[0];
        ok(!strcmp(seq3, "BCDEA"),
           "PS5: a slow PC the last budget left out is dialled with the quick ones, in table order - so PCs that do not "
           "all fit take turns - while one that failed stays last");
    }

    /* ==== a pull: the real http_download against the stand-in PC ==== */
    job_reset(); srv_reset(); unlink(part);
    rc = http_download(url, part, err, sizeof(err));
    ok(rc == 0 && fsize(part) == FILE_N && same_prefix(part, FILE_N), "PS5: a pull that nothing breaks arrives whole");
    job_reset(); srv_reset(); unlink(part);
    g_cut_first = 100000;
    rc = http_download(url, part, err, sizeof(err));
    ok(rc == DL_ERR_NET && fsize(part) == 100000 && same_prefix(part, 100000),
       "PS5: one whose connection ends before its length is the road (DL_ERR_NET), and what came is kept");
    srv_reset();
    rc = http_download(url, part, err, sizeof(err));
    ok(rc == 0 && g_ranged == 1 && fsize(part) == FILE_N && same_prefix(part, FILE_N),
       "PS5: ...and the next try picks it up from the .part with a Range, whole and the same bytes");
    job_reset(); srv_reset(); unlink(part);
    g_cut_first = 120000; g_cut_rst = 1;
    rc = http_download(url, part, err, sizeof(err));
    ok(rc == DL_ERR_NET && fsize(part) == 120000, "PS5: so is one whose connection is reset in the middle");
    job_reset(); srv_reset(); unlink(part);
    rc = http_download(ugone, part, err, sizeof(err));
    ok(rc == DL_ERR_NET, "PS5: so is a PC that cannot be reached any more (it moved, or it is off)");
    job_reset(); srv_reset(); unlink(part);
    rc = http_download(u404, part, err, sizeof(err));
    ok(rc == -1, "PS5: a file that is gone is not the road");

    /* ==== a dropped pull picked up in place (dl_fetch_resuming) ==== */
    job_reset(); srv_reset(); unlink(part); g_waited_us = 0;
    snprintf(g_job.msg, sizeof(g_job.msg), "Downloading");
    g_msg_in_wait[0] = 0;
    g_cut_first = 100000;
    rc = dl_fetch_resuming(url, part, err, sizeof(err));
    ok(rc == 0 && g_gets == 2 && g_ranged == 1 && same_prefix(part, FILE_N) && g_waited_us == 5000000LL,
       "PS5: a pull that dropped is made again in place five seconds later and arrives whole, from its .part");
    ok(!strcmp(g_msg_in_wait, "The connection dropped - trying again") && !strcmp(g_job.msg, "Downloading"),
       "PS5: ...the job says so while it waits - a page that sees nothing move for two minutes calls a download stalled - "
       "and says what it said before once it tries again");
    job_reset(); srv_reset(); unlink(part); g_waited_us = 0;
    g_cut_first = 40000; g_cut_rest = 40000;
    rc = dl_fetch_resuming(url, part, err, sizeof(err));
    ok(rc == DL_ERR_NET && g_gets == 4 && fsize(part) == 160000 && g_waited_us == 50000000LL,
       "PS5: ...at most three more times, after 5, 15 and 30 s, and then it ends on the road with every byte kept");
    job_reset(); srv_reset(); unlink(part); g_waited_us = 0;
    g_cut_first = 50000; g_cut_rest = 0;
    rc = dl_fetch_resuming(url, part, err, sizeof(err));
    ok(rc == DL_ERR_NET && g_gets == 2 && fsize(part) == 50000,
       "PS5: a try that moved nothing ends it - the PC that asked hands it the address again");
    job_reset(); srv_reset(); unlink(part); g_waited_us = 0;
    rc = dl_fetch_resuming(ugone, part, err, sizeof(err));
    ok(rc == DL_ERR_NET && g_waited_us == 0, "PS5: a PC that cannot be reached at all is not waited for");
    job_reset(); srv_reset(); unlink(part); g_https_calls = 0;
    rc = dl_fetch_resuming(utls, part, err, sizeof(err));
    ok(rc == DL_ERR_NET && g_https_calls == 1, "PS5: a download over TLS is never made again by itself");
    job_reset(); srv_reset(); unlink(part);
    rc = dl_fetch_resuming(u404, part, err, sizeof(err));
    ok(rc == -1 && g_gets == 1, "PS5: nor is one the far end refused");
    job_reset(); srv_reset(); unlink(part); g_waited_us = 0;
    g_cut_first = 60000; g_cancel_in_wait = 1;
    rc = dl_fetch_resuming(url, part, err, sizeof(err));
    g_cancel_in_wait = 0;
    ok(rc == -2 && !strcmp(err, "canceled") && g_gets == 1, "PS5: a Cancel that arrives while it waits ends it, canceled");

    /* ==== the room a fetch still needs (fetch_room_need) ==== */
    {
        char p2[300], dd[300];
        snprintf(p2, sizeof(p2), "%s/room.part", dir);
        snprintf(dd, sizeof(dd), "%s/adir.part", dir);
        unlink(p2);
        long long r0 = fetch_room_need(p2, 100, 0);
        make_file(p2, 60);
        long long r1 = fetch_room_need(p2, 100, 0), r2 = fetch_room_need(p2, 100, 1);
        long long r3 = fetch_room_need(p2, 60, 0), r4 = fetch_room_need(p2, 50, 1);
        mkdir(dd, 0777);
        long long r5 = fetch_room_need(dd, 1 << 20, 0);       /* more than any directory's own size */
        ok(r0 == 100 && r1 == 40 && r2 == 240, "PS5: a fetch asks for room less what its .part holds - an archive three times its size less it");
        ok(r3 == 60 && r4 == 150,
           "PS5: ...and for the whole of it when the part is as long as the download or longer");
        ok(r5 == (1 << 20) && dl_part_bytes(dd) == 0 && dl_part_bytes(p2) == 60,
           "PS5: ...and when it is not a file - a directory of that name holds no byte of the download");
        ok(fetch_room_need(p2, 0, 0) == 0 && fetch_room_need(NULL, 100, 0) == 100, "PS5: ...and nothing when it names no size");
    }

    /* ==== this console's own address (lan_ip_str) ==== */
    {
        g_ask_n = 0;
        snprintf(g_ask_ip, sizeof(g_ask_ip), "127.0.0.1");
        const char *a1 = lan_ip_str(), *a2 = lan_ip_str(), *a3 = lan_ip_str();
        ok(g_ask_n == 3 && !strcmp(a1, "127.0.0.1") && !strcmp(a3, "127.0.0.1"),
           "PS5: with no real address yet, every call asks again - the fallback is never kept");
        (void)a2;
        snprintf(g_ask_ip, sizeof(g_ask_ip), "10.250.0.80");
        const char *r1 = lan_ip_str();
        g_now += 10000;
        const char *r1b = lan_ip_str();
        ok(!strcmp(r1, "10.250.0.80") && !strcmp(r1b, "10.250.0.80") && g_ask_n == 4,
           "PS5: a real address is kept between asks - not looked up for every entry of the table");
        snprintf(g_ask_ip, sizeof(g_ask_ip), "10.250.0.86");
        g_now += LAN_IP_ASK_MS;
        const char *r2 = lan_ip_str();
        ok(!strcmp(r2, "10.250.0.86") && g_ask_n == 5,
           "PS5: ...and asked again on its clock: a console moved to Wi-Fi, or given a new lease, says its new address");
        ok(!strcmp(r1, "10.250.0.80"), "PS5: ...while the answer handed out before it is not written over under its reader");
        snprintf(g_ask_ip, sizeof(g_ask_ip), "127.0.0.1");
        g_now += LAN_IP_ASK_MS;
        const char *r3 = lan_ip_str();
        ok(!strcmp(r3, "10.250.0.86") && g_ask_n == 6, "PS5: a lookup that finds no real address keeps the last real one");
        g_now += 1000;
        const char *r4 = lan_ip_str(), *r5 = lan_ip_str();
        ok(g_ask_n == 6 && !strcmp(r4, "10.250.0.86") && !strcmp(r5, "10.250.0.86"),
           "PS5: ...and is asked again on its clock too, not at every call while the lookup finds nothing");
    }

    /* ==== last, as each holds the stand-in for four seconds: a document that stalls in the middle ==== */
    g_fed_mode = 2;
    d = pc_fed_get("127.0.0.1", g_port, 1500, &blen, &how);
    ok(!d && how == 2, "PS5: a document that stalls past its read in the middle is no document - not part of a PC's games");
    g_fed_mode = 6;
    d = pc_fed_get("127.0.0.1", g_port, 1500, &blen, &how);
    ok(!d && how == 2,
       "PS5: nor is one that names no length and stalls past its read - only a clean end says such a document is whole");

    {   /* nothing left behind */
        char p[300];
        unlink(part);
        snprintf(p, sizeof(p), "%s/room.part", dir); unlink(p);
        snprintf(p, sizeof(p), "%s/adir.part", dir); rmdir(p);
        rmdir(dir);
    }
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

# ---- the PS4: which part stays, which part is picked up, and the room - compiled from server_ps4.c ------------------
PRELUDE4 = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <fcntl.h>
#include <time.h>
#include <pthread.h>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/types.h>
static pthread_mutex_t g_persist_lock = PTHREAD_MUTEX_INITIALIZER;
static long long g_inst_ms;
static unsigned g_part_seq;
static long long now_ms(void) { return 5000000LL; }
/* THE SHOP'S DATA FOLDER is the test's own temporary folder, which main() enters before anything else */
#define SHOP_DATA_DIR "."
'''

DRIVER4 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) fails++; printf("  [%s] %s\n", c ? "PASS" : "FAIL", what); }
static void make_file(const char *p, int n) {
    FILE *f = fopen(p, "wb");
    for (int i = 0; f && i < n; i++) fputc('x', f);
    if (f) fclose(f);
}
static int gone(const char *p) { return access(p, F_OK) != 0; }
int main(void) {
    char dir[] = "/tmp/pms-wifi4-XXXXXX", far[] = "/dev/shm/pms-wifi4-XXXXXX";
    if (!mkdtemp(dir) || chdir(dir) != 0) { printf("no temporary folder\n"); return 2; }
    int have_far = mkdtemp(far) != NULL;           /* another drive: tmpfs, where /tmp is not */
    char part[300], other[300], adir[300], farpart[300], kp[700], ku[1300];
    const char *url = "https://pkg-zone.invalid/download/ps4/ABCD00001/1.0";
    const char *url2 = "https://pkg-zone.invalid/download/ps4/ABCD00001/1.1";
    snprintf(part, sizeof(part), "%s/app.pkg.part", dir);
    snprintf(other, sizeof(other), "%s/other.zip.part", dir);
    snprintf(adir, sizeof(adir), "%s/adir.pkg.part", dir);
    snprintf(farpart, sizeof(farpart), "%s/far.zip.part", far);

    /* ==== which failure keeps the part (p4_dl_part_keeps) ==== */
    ok(p4_dl_part_keeps(-1, "the connection dropped at 702545920 bytes - try again") &&
       p4_dl_part_keeps(-1, https_fail_words("short")) && p4_dl_part_keeps(-1, https_fail_words("send")) &&
       p4_dl_part_keeps(-1, https_fail_words("connect")),
       "PS4: a download that broke on the road keeps its part - a drop, a short body, a site it could not reach");
    ok(!p4_dl_part_keeps(-2, "canceled") && !p4_dl_part_keeps(-1, https_fail_words("gone")) &&
       !p4_dl_part_keeps(-1, https_fail_words("answer")) && !p4_dl_part_keeps(-1, https_fail_words("open")),
       "PS4: ...and a cancel, a file that is gone, an answer that is not the file, or a part it could not write keeps none");

    /* ==== the note on disk: a job takes its part before a byte comes (p4_part_take) ==== */
    make_file(part, 60);                           /* a part nothing noted: what a crash left before this note existed */
    ok(!p4_part_resumable(part, url), "PS4: a part nothing noted is not picked up");
    ok(p4_part_take(part, url) == 1 && gone(part),
       "PS4: ...a job starts it over, and notes its own part before a byte comes");
    make_file(part, 60);                           /* the job moved 60 bytes, then the road broke: its note stays */
    ok(p4_kept_read(kp, sizeof(kp), ku, sizeof(ku)) && !strcmp(kp, part) && !strcmp(ku, url) && !gone(KEPT_PART_PATH),
       "PS4: the note is a file on disk - a restart of the console, which loads the shop again, still knows the part");
    ok(p4_part_resumable(part, url), "PS4: the part a road failure left is picked up by a later job for that file from that address");
    ok(!p4_part_resumable(part, url2), "PS4: ...and by no job from another address - a new release under the same name");
    ok(p4_part_take(part, url) == 1 && !gone(part) && p4_part_resumable(part, url),
       "PS4: a job for that file from that address keeps the part, to pick it up");
    ok(p4_part_take(part, url2) == 1 && gone(part) && p4_kept_read(kp, sizeof(kp), ku, sizeof(ku)) && !strcmp(ku, url2),
       "PS4: a job for it from another address starts it over, and the note names the new address");

    /* ==== the room a fetch still needs, and the room its job gives back (fetch_room_need, p4_part_gives_back) ==== */
    make_file(part, 60);
    p4_kept_write(part, url);                      /* the road broke at 60 bytes of the 1.0 download */
    ok(fetch_room_need(p4_part_resumable(part, url) ? part : NULL, 100, 0) == 40 &&
       fetch_room_need(p4_part_resumable(part, url2) ? part : NULL, 100, 0) == 100 &&
       fetch_room_need(part, 100, 1) == 240 && fetch_room_need(part, 50, 0) == 50 && fetch_room_need(part, 0, 0) == 0,
       "PS4: a fetch asks for room less the part it will pick up, and for the whole file when it picks none up");
    ok(p4_part_gives_back(part, url, dir) == 0 && p4_part_gives_back(part, url2, dir) == 60,
       "PS4: a part its job will start over is room that job gives back - the part it picks up is not");
    make_file(other, 10);
    ok(p4_part_gives_back(other, url, dir) == 70,
       "PS4: a fetch of another file counts as free the part noted for this one - its job removes it before a byte comes - "
       "and a part of its own name that nothing noted");
    ok(have_far, "PS4: the test has a second drive to note a part on (/dev/shm)");
    if (have_far) {
        make_file(farpart, 30);
        p4_kept_write(farpart, url2);
        ok(p4_part_gives_back(part, url, dir) == 60 && p4_part_gives_back(part, url, far) == 90,
           "PS4: ...but not a part noted on another drive - removing it makes no room on this one");
        unlink(farpart);
    }
    mkdir(adir, 0777);
    p4_kept_write(adir, url);
    ok(!p4_part_resumable(adir, url) && fetch_room_need(adir, 1 << 20, 0) == (1 << 20) &&
       p4_part_gives_back(adir, url2, dir) == 0,
       "PS4: a directory where the part should be is no part - not picked up, not subtracted, no room given back");
    rmdir(adir);

    /* ==== one part at a time, and a part no job will pick up goes with its note ==== */
    make_file(other, 10);
    p4_kept_write(other, url2);                    /* the road broke under another file's download */
    make_file(part, 60);
    ok(p4_part_take(part, url) == 1 && gone(other),
       "PS4: a part noted for another file goes when a job for this one starts - one kept part at a time, never a drive "
       "filling with them");
    make_file(part, 60);
    p4_part_drop(part);
    ok(gone(part) && gone(KEPT_PART_PATH), "PS4: a part no job will pick up goes, and so does its note");
    make_file(part, 60);
    p4_kept_write(part, url);
    p4_part_drop(NULL);
    ok(!gone(part) && gone(KEPT_PART_PATH), "PS4: ...and a file put in place under its own name forgets the note alone");
    ok(p4_kept_write("/x/a\nb.pkg.part", url) != 0 && p4_part_take("/x/a\nb.pkg.part", url) == 0,
       "PS4: a part whose path has a line break in it is never noted - its job keeps nothing after a failure");

    unlink(part); unlink(other); unlink(KEPT_PART_PATH);   /* nothing left behind */
    if (chdir("/") == 0) rmdir(dir);
    if (have_far) rmdir(far);
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

def t_ps5():
    got = lift(_TEXT["ps5"], REGIONS5, FUNCS5, SWAPS5)
    if got[0] is None:
        ok("PS5: the functions this test runs are found in server.c", False, got[1])
        return
    regions, funcs = got
    text = PRELUDE5 + "\n\n".join(regions) + AFTER_REGIONS5 + "\n\n".join(funcs) + DRIVER5
    run_program("PS5", run_c("wifi5", text))


def t_ps4():
    lines4, lane = _TEXT["ps4"].split("\n"), _TEXT["lane"].split("\n")
    fw = defn(lane, "https_fail_words")
    kept = region(lines4, "#define KEPT_PART_PATH", "#define KEPT_PART_PATH")
    names = ("write_all", "slurp", "pms_inst_ms", "pms_part_name", "p4_kept_read", "p4_kept_write", "p4_part_resumable",
             "p4_part_take", "p4_part_drop", "p4_part_gives_back", "p4_dl_part_keeps", "fetch_room_need")
    funcs = [defn(lines4, f) for f in names]
    if not fw or not kept or not all(funcs):
        ok("PS4: the functions this test runs are found in server_ps4.c and github_lane.h", False,
           ", ".join(n for n, f in zip(names, funcs) if not f))
        return
    run_program("PS4", run_c("wifi4", PRELUDE4 + fw + "\n\n" + kept + "\n\n" + "\n\n".join(funcs) + DRIVER4))


def code_of(s):
    return re.sub(r"/\*.*?\*/", "", s or "", flags=re.S)


def body(which, name):
    return code_of(defn(_TEXT[which].split("\n"), name) or "")


def t_read():
    """What a compiled program cannot run - the merge loop, the build's memo, the worker and the routes - read."""
    b = body("ps5", "build_library_json_raw")
    i_cp = b.find("memcpy(local_copy, g_pcs, sizeof(local_copy));")
    i_or = b.find("pc_dial_order(local_copy);")
    i_lp = b.find("for (int i = 0; i < PC_MAX; i++) {", max(i_or, 0))
    ok("PS5: the merge dials its own copy of the table in the dial order (pc_dial_order)", 0 <= i_cp < i_or < i_lp)
    ok("PS5: the merge's ceiling and its dial's deadline come from whether a document exists to answer from",
       "have_doc = (g_lib_doc != NULL);" in b and
       "long long budget = have_doc ? PEER_MERGE_BUDGET_BG_MS : PEER_MERGE_BUDGET_MS;" in b and
       "int conn_ms = have_doc ? CONNECT_BG_MS : CONNECT_MS" in b and "if (nowpc - merge_t0 > budget) {" in b and
       "&buf, &cap, &len, &first, seen, &nseen, 192, conn_ms);" in b)
    cut = b.split("if (nowpc - merge_t0 > budget) {", 1)
    cut = cut[1].split("long long t0 = now_ms_local();", 1)[0] if len(cut) == 2 else ""
    ok("PS5: every PC the budget leaves out is marked to be dialled first next time (pc_dial_cut), and the merge goes on "
       "to mark the rest instead of stopping at the first",
       "pc_dial_cut(local_copy[i].ip, local_copy[i].port);\n                continue;" in cut and "break;" not in cut)
    ok("PS5: a budget that left out a PC that had been answering is noted",
       "if (!local_copy[i].dial_fails) cut_answering = 1;" in cut)
    i_st = b.find("static int cut_before = 0;")
    i_pa = b.find("if (cut_answering && !cut_before) partial = 1;", max(i_st, 0))
    i_cb = b.find("cut_before = (cut > 0);", max(i_pa, 0))
    i_kp = b.find("long long kept_ms = now_ms_local();", max(i_cb, 0))
    ok("PS5: ...and makes the build short-lived only when the merge before it was not cut too - PCs that do not fit one "
       "budget take turns at the memo's pace, not in a full merge every few seconds",
       0 <= i_st < i_pa < i_cb < i_kp)
    ok("PS5: each dial's outcome is written back by pc_dial_note, and a first failure in a row makes the build short-lived",
       "if (pc_dial_note(local_copy[i].ip, local_copy[i].port, mr, now_ms_local() - t0)) partial = 1;" in b and
       "g_pcs[k].fail_ms" not in b)
    ok("PS5: the peer block of such a build is kept LIB_PARTIAL_MS, and a build that serves it is short-lived too",
       "g_peer_cache_ms = partial ? kept_ms - (PEER_CACHE_MS - LIB_PARTIAL_MS) : kept_ms;" in b and
       "g_peer_cache_partial = partial;" in b and "if (partial) g_lib_partial = 1;" in b and
       0 <= b.find("g_lib_partial = 0;") < b.find("if (g_peer_cache_partial) g_lib_partial = 1;"))
    lb = body("ps5", "lib_build_and_store")
    ok("PS5: a document built without a PC it should have had is stale LIB_PARTIAL_MS after its build ENDED, not a minute "
       "- a build that spent its whole budget is not stale before it is stored",
       0 <= lb.find("char *doc = build_library_json_raw();") < lb.find("long long built = now_ms_local();") and
       "g_lib_at = g_lib_partial ? built - (LIB_MEMO_MAX_S * 1000LL - LIB_PARTIAL_MS) : at;" in lb)
    mg = body("ps5", "merge_pc_library")
    ok("PS5: the merge reads a PC's document only whole (pc_fed_get): -1 for a PC it could not reach, -2 for one that "
       "answered badly",
       "char *doc = pc_fed_get(ip, port, connect_ms, &blen, &how);" in mg and
       "if (!doc) return how == 1 ? -1 : -2;" in mg and "http_get_ip_to(" not in mg)
    ok("PS5: the merge writes a PC's name and counts back only into the entry its document came from - its address and "
       "its port - and never into one retired while it read the document",
       "if (g_pcs[i].port == port && !strcmp(g_pcs[i].ip, ip) && g_pcs[i].last_ms != PC_RETIRED_MS) {" in mg and
       mg.count("!strcmp(g_pcs[i].ip, ip)") == 1)
    dw = body("ps5", "dl_worker")
    i1 = dw.find("int rc = dl_fetch_resuming(g_job.url, g_job.path, err, sizeof(err));")
    i2 = dw.find("if (rc == DL_ERR_NET) {", max(i1, 0))
    i3 = dw.find('snprintf(g_job.why, sizeof(g_job.why), "net");', max(i2, 0))
    i4 = dw.find("if (rc != 0) {", max(i3, 0))
    ok("PS5: the console's download picks a dropped pull up in place, and one that ends on the road says why \"net\" "
       "before the job ends", 0 <= i1 < i2 < i3 < i4 and "http_download(" not in dw)
    hd = body("ps5", "http_download")
    ok("PS5: http_download calls the road's four ways of breaking - unreachable, no answer, a drop, a short body - "
       "DL_ERR_NET, and nothing else", hd.count("return DL_ERR_NET;") == 3 and hd.count("rc = DL_ERR_NET;") == 1 and
       hd.count("DL_ERR_NET") == 4)
    fr = _TEXT["ps5"].split('if (!strcmp(path, "/api/engine/fetch")) {', 1)
    fr = code_of(fr[1].split('if (!strcmp(path, "/api/engine/lprobe")) {', 1)[0]) if len(fr) == 2 else ""
    ok("PS5: /api/engine/fetch asks for room less what the job's own .part holds",
       'snprintf(rpart, sizeof(rpart), "%s/%s.part", dest, name);' in fr and
       "long long want = fetch_room_need(rpart, want_size, want_archive);" in fr and
       'snprintf(g_job.path, sizeof(g_job.path), "%s/%s.part", dest, name);' in fr)
    # ---- the PS4's own downloads: the thread and the route around the note on disk ----
    th = body("ps4", "p4_dlj_thread")
    a = th.find("int noted = p4_part_take(part, url);")
    c = th.find("int rc = https_download(url, part, err, sizeof(err));", max(a, 0))
    ok("PS4: a download takes its part through the note - picked up only when noted for this file from this address, "
       "and noted before a byte comes", 0 <= a < c and th.count("p4_part_take(") == 1 and "unlink(part);" not in th)
    fb = th[c:].split("goto finish;", 1)[0] if c >= 0 else ""
    ok("PS4: a failed download keeps its part only when the road broke and the note names it, and drops it otherwise",
       "if (!noted || !p4_dl_part_keeps(rc, err)) p4_part_drop(part);" in fb and fb.count("p4_part_drop(") == 1)
    dg = th.split('dlj_say("downloading", "Checking the download");', 1)
    dg = dg[1].split("goto finish;", 1)[0] if len(dg) == 2 else ""
    ok("PS4: a download that does not match its digest goes, and so does its note", "p4_part_drop(part);" in dg)
    rn = th.split("if (rename(part, final) != 0) {", 1)
    ok("PS4: a whole part that could not be put in place stays noted, so the next press finds every byte there - and a "
       "file put in place forgets the note",
       len(rn) == 2 and "if (!noted) p4_kept_write(part, url);" in rn[1].split("goto finish;", 1)[0] and
       rn[1].split("goto finish;", 1)[-1].lstrip().startswith("}\n    p4_part_drop(NULL);"))
    kw = body("ps4", "p4_kept_write")
    i_lk = kw.find("pthread_mutex_lock(&g_persist_lock);")
    i_pn = kw.find("pms_part_name(KEPT_PART_PATH, tmp, sizeof(tmp))", max(i_lk, 0))
    i_rn = kw.find("unlink(KEPT_PART_PATH); ok = rename(tmp, KEPT_PART_PATH) == 0;", max(i_pn, 0))
    i_ul = kw.find("pthread_mutex_unlock(&g_persist_lock);", max(i_rn, 0))
    pr = body("ps4", "p4_persist_recover")
    ok("PS4: the note is written as the other persisted files are - an instance-unique .part, then unlink and rename, "
       "under g_persist_lock - and a power cut between the two is mended at start like theirs",
       0 <= i_lk < i_pn < i_rn < i_ul and '"selfswap", ".keptpart", NULL };' in pr and
       '#define KEPT_PART_PATH SHOP_DATA_DIR "/.keptpart"' in _TEXT["ps4"])
    r4 = _TEXT["ps4"].split('    if (!strcmp(path, "/api/engine/fetch")) {', 1)
    r4 = code_of(r4[1].split('    if (!strcmp(path, "/api/payloads/load")) {', 1)[0]) if len(r4) == 2 else ""
    ok("PS4: /api/engine/fetch asks for room less the part this fetch will pick up, and the whole file when none",
       'snprintf(rpart, sizeof(rpart), "%s/%s.part", dest, name);' in r4 and
       "long long wantb = fetch_room_need(p4_part_resumable(rpart, url) ? rpart : NULL," in r4)
    ok("PS4: ...and counts as free the parts its job removes before a byte comes (p4_part_gives_back)",
       "long long freeb = (long long)vfs.f_bavail * (long long)vfs.f_frsize +\n"
       "                                  p4_part_gives_back(rpart, url, dest);" in r4)


def run():
    for t in (t_ps5, t_ps4, t_read):
        try:
            t()
        except Exception as e:                       # noqa: BLE001 - a check that raised is a check that failed
            import traceback
            traceback.print_exc()
            ok("%s ran to its end" % t.__name__, False, repr(e))
    bad = [n for n, good in RESULTS if not good]
    print("\n%d check(s), %d failure(s)" % (len(RESULTS), len(bad)))
    return 1 if bad else 0


def perturb():
    """Each perturbation must turn at least one check red - else that check cannot fail."""
    missed = []
    for i, (lab, _w, _old, _new) in enumerate(PERTURB):
        env = dict(os.environ, PMS_WIFI_CON_PERTURB=str(i))
        p = subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=900)
        out = p.stdout + p.stderr
        if "PERTURB-MISS" in out:
            missed.append("%s (the text is not in its file once)" % lab)
            print("  [MISS] %s" % lab)
        elif p.returncode == 0:
            missed.append(lab)
            print("  [GREEN] %s - nothing noticed" % lab)
        else:
            reds = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("[FAIL]")]
            print("  [red] %s -> %s" % (lab, reds[0] if reds else out.strip().splitlines()[-1:]))
    print("\n%d perturbation(s), %d unnoticed" % (len(PERTURB), len(missed)))
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(perturb() if "--perturb" in sys.argv else run())
