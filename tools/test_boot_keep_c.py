#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the boot keep rule, the restart decisions and the version note, as BOTH consoles run them.

WHY THIS EXISTS. A power cycle used to bring old payload versions back: the boot compared a note's
TAG and a file's SIZE with the bundle, so a phone place with no tag, a 3.99.4 companion's send (no
note) and every update whose tag this build could not compare were overwritten at the next boot.
3.99.5 decides by sha256 in ONE pure function both consoles call - shared/pms_keep.h - and writes
and reads its notes through ONE parser - shared/pms_note.h (CONTRACT_3995 B1, B4, C3).

WHAT IT RUNS (tools/fixtures/boot_keep_cases.json):
  * keep     every B4 case; then each one BOOTED A SECOND TIME with the first answer applied
             (bytes, note, slot): the second boot must write nothing - a power cycle never undoes
             what the previous one settled;
  * restart  every C3.1 and C3.2 row through pms_restart_decide / pms_explicit_restart_decide,
             pms_pending_why (A7.2) and pms_next_for_why (D1);
  * console  the console's own guard from its PAYLOAD_POLICY row (C3.3 defence in depth): a stem
             with no row is never restarted, and restart=1 for a jailbreak, helper or manual stem
             is refused whatever the request claims - over hand-written rows, and over EVERY row
             of the generated PAYLOAD_POLICY tables of both consoles, found the way the consoles
             find them (PMS_POLICY_FIND: by stem, then by process name);
  * notes    parse and format cases; every formatted note is read back by the new parser and by
             the 3.99.4 readers - dl_taken_version LIFTED from server.c AND from github_lane.h,
             and payloads.note_tag - which must all see its tag;
  * journal  the .known line (B3) and the ran record with its "started in this boot" rule (A5),
             which both consoles read with pms_note.h's helpers;
  * said     pms_restart_said, the sentence a restart step that did not run carries instead of
             its reason code: word for word the PC's own (_PL_SKIP_SAID in companion/server.py,
             read as text, never imported) for every code the PC has words for, and a sentence -
             never a bare code - for any other;
  * plain    pms_plain_words, the transport's words as a download's sentence carries them in its
             brackets: a raw code ("connect=0x80431234", "(0x8095f006)") or a path it could not
             write never reaches a screen, everything else is kept, and an answer is never cut
             inside a character;
  * style    every sentence those two give, held to tools/message_report.py's own house-style rules
             (lint) - that gate reads the consoles' .c files, not shared/;
  * pcs      pms_pc_addr_ok, what an address a device announced may leave in a console's PC table
             (E6, E7): the PS4's 24 refused announcements, both consoles' own ports on any address,
             the console's own address on any port, and the shapes that are kept.
Plus, when they exist: tools/fixtures/restart_cases.json (the companion's and the page's shared
table, G2.3) - its `cases` through both C decisions and pms_pending_why, its `policy_cases`
through the console's guard - and payloads.parse_note on every parse case.

HOW. The version rule (ver_cmp) and the 3.99.4 note reader are lifted out of server.c and out of
github_lane.h by text, both copies into one program, so the PS4's copies are what run its half.
Built with the host gcc, or WSL's. Then both headers are compiled on their own with the PS5 and
the PS4 console toolchains (-Wall -Wextra -Werror, into /tmp) when WSL has them; say so when not.

    python tools/test_boot_keep_c.py               # everything
    python tools/test_boot_keep_c.py --no-consoles # skip the two console toolchains

PMS_KEEP_SHARED, PMS_KEEP_SERVER_C and PMS_KEEP_GITHUB_LANE point the test at edited copies of
shared/, server.c and github_lane.h - for perturbation runs only.
"""
import ast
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
# PERTURBATION RUNS point these at edited copies, so proving that a check bites never means
# editing the shipped files. Unset, they are the repository's own.
SHARED = os.environ.get("PMS_KEEP_SHARED") or os.path.join(ROOT, "shared")
CASES = os.path.join(HERE, "fixtures", "boot_keep_cases.json")
RESTART_CASES = os.path.join(HERE, "fixtures", "restart_cases.json")
SERVER_C = os.environ.get("PMS_KEEP_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
GITHUB_LANE = (os.environ.get("PMS_KEEP_GITHUB_LANE")
               or os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h"))
# The generated tables (py's, from the catalogue): the console's guard is run over their rows.
POLICY_HEADERS = (("POL_PS5", "PS5", os.path.join(ROOT, "ps5-app", "onconsole", "payload_versions.h")),
                  ("POL_PS4", "PS4", os.path.join(ROOT, "ps4-app", "onconsole", "payload_versions.h")))

from ps4_sync_cheat_core import defn                           # noqa: E402

ACTIONS = {1: "KEEP_FILE", 2: "WRITE_BUNDLE", 3: "ADOPT_SLOT"}
# B1's seven writers: the only `by` a note carries (pms_note_by_ok).
NOTE_BY = ("pc", "console", "phone", "boot", "slot", "bundle", "self")
# D1: a pending reason as the queue row's `next`.
NEXT_FOR_WHY = {"game-running": "after-game", "transfer-running": "after-transfer"}
# The PC's words for why a restart was left out (S._PL_SKIP_SAID), which the consoles' restart step
# says too. PMS_KEEP_COMPANION points it at another copy, for perturbation runs only.
COMPANION_SERVER = (os.environ.get("PMS_KEEP_COMPANION")
                    or os.path.join(ROOT, "companion", "server.py"))
# A reason code, not a sentence: one lower-case word with dashes. The page hides such a msg.
BARE_CODE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Codes the PC has no words for, which a console's step can still meet: each must read as a sentence.
SAID_EXTRA = {"not-running": "It is not running", "": "It was not restarted",
              "no-such-reason": "It was not restarted"}
# THE TRANSPORT'S WORDS MADE PLAIN (pms_plain_words, D2): what a download's sentence carries in its
# brackets. (raw, osz, want). The two sentences that stand in for a reply of codes or for a path:
PLAIN_LINK = "this console's connection to that site failed"
PLAIN_FILE = "the file could not be created on that drive"
PLAIN_CASES = [
    # the https lane's own shapes (PMS_HD_FAIL, https_download)
    ("connect=0x80431234", 220, PLAIN_LINK),
    ("netpool=0x80020001", 220, PLAIN_LINK),
    ("ssl=0x1 http=0x2", 220, PLAIN_LINK),
    ("open=0x2", 220, PLAIN_FILE),
    ("this console refused the site's security certificate (0x8095f006)", 220,
     "this console refused the site's security certificate"),
    ("the connection dropped at 1234 bytes (0x80431234)", 220, "the connection dropped at 1234 bytes"),
    ("(0x80020001)", 220, PLAIN_LINK),
    # the plain-http lane's (http_download): a path is not something to act on
    ("cannot write /mnt/usb0/homebrew/x.elf.part", 220, PLAIN_FILE),
    # a code in a shape neither lane writes today still never reaches the screen
    ("rc 0x80020002 while reading", 220, PLAIN_LINK),
    # words are kept as they are
    ("connection dropped at 1234 bytes", 220, "connection dropped at 1234 bytes"),
    ("server returned HTTP 404", 220, "server returned HTTP 404"),
    ("the server answered HTTP 403", 220, "the server answered HTTP 403"),
    ("canceled", 220, "canceled"),
    ("could not write to storage at 12 bytes (disk full?)", 220,
     "could not write to storage at 12 bytes (disk full?)"),
    ("this console could not look up the address - load the shop again", 220,
     "this console could not look up the address - load the shop again"),
    ("cannot reach 10.0.0.5:8710", 220, "cannot reach 10.0.0.5:8710"),
    ("short transfer: got 1 of 2 bytes", 220, "short transfer: got 1 of 2 bytes"),
    ("rate=fast", 220, "rate=fast"),
    ("got 0x", 220, "got 0x"),
    ("", 220, ""),
    # one line, and never half of a character
    ("dropped\nsecond line", 220, "dropped"),
    ("\u00e9" * 300, 21, "\u00e9" * 10),
    ("\u00e9" * 300, 600, "\u00e9" * 255),
]

# WHAT AN ANNOUNCEMENT MAY LEAVE IN A CONSOLE'S PC TABLE (pms_pc_addr_ok, E6/E7): (ip, port, self, kept).
# None is a NULL pointer. Every address in the table is dialled - by the release ask, the library
# merge and every window's adoption - and /api/register-pc is a GET anything on the network can send.
PC_SELF = "10.0.0.123"
PC_ADDR_CASES = [
    # the PS4's 24 refused announcements (test_ps4_send_guards, pc_addr_ok), word for word
    ("127.0.0.1", 8710, PC_SELF, 0), ("127.9.9.9", 8710, PC_SELF, 0), (PC_SELF, 8710, PC_SELF, 0),
    ("10.0.0.50", 9090, PC_SELF, 0), ("10.0.0.50", 2121, PC_SELF, 0), ("10.0.0.50", 1337, PC_SELF, 0),
    ("10.0.0.50", 0, PC_SELF, 0), ("10.0.0.50", -1, PC_SELF, 0), ("10.0.0.50", 65536, PC_SELF, 0),
    ("", 8710, PC_SELF, 0), ("0.0.0.0", 8710, PC_SELF, 0), ("255.255.255.255", 8710, PC_SELF, 0),
    ("10.0.0", 8710, PC_SELF, 0), ("10.0.0.256", 8710, PC_SELF, 0), ("10.0.0.5.6", 8710, PC_SELF, 0),
    ("010.0.0.5", 8710, PC_SELF, 0), ("10.0.0.5 ", 8710, PC_SELF, 0), (" 10.0.0.5", 8710, PC_SELF, 0),
    ("10.0.0.5\"", 8710, PC_SELF, 0), ("pc.local", 8710, PC_SELF, 0), ("::1", 8710, PC_SELF, 0),
    ("1e1.0.0.5", 8710, PC_SELF, 0), ("10..0.5", 8710, PC_SELF, 0), ("1000.0.0.5", 8710, PC_SELF, 0),
    (None, 8710, PC_SELF, 0),
    # the PS5's own stack, on another machine's address as on its own: an ELF loader reads an HTTP
    # request as a payload, and OmniPad's injector must never be touched
    ("10.0.0.50", 9020, PC_SELF, 0), ("10.0.0.50", 9021, PC_SELF, 0), ("10.0.0.50", 3232, PC_SELF, 0),
    ("10.0.0.50", 8084, PC_SELF, 0), ("10.0.0.50", 9028, PC_SELF, 0), ("10.0.0.50", 9045, PC_SELF, 0),
    ("10.0.0.50", 9081, PC_SELF, 0), ("10.0.0.50", 10101, PC_SELF, 0), ("10.0.0.50", 12800, PC_SELF, 0),
    # the ports the catalogue names for a console's own payloads: OmniPad's API, ps4mount's, nanodns
    ("10.0.0.50", 8095, PC_SELF, 0), ("10.0.0.50", 8770, PC_SELF, 0), ("10.0.0.50", 53, PC_SELF, 0),
    # this console on any port of its own: 8710 above, and the rest
    (PC_SELF, 8799, PC_SELF, 0), (PC_SELF, 9021, PC_SELF, 0), (PC_SELF, 65535, PC_SELF, 0),
    # more shapes that are not four dotted numbers of another machine
    ("0.1.2.3", 8710, PC_SELF, 0), ("127.0.0.1", 8799, PC_SELF, 0), ("10.0.0.5\n", 8710, PC_SELF, 0),
    ("10.0.0.05", 8710, PC_SELF, 0), ("10.0.0.-1", 8710, PC_SELF, 0), ("10.0.0.5", 99999, PC_SELF, 0),
    ("4294967306.0.0.1", 8710, PC_SELF, 0), ("10.0.0.1/24", 8710, PC_SELF, 0),
    # kept: another machine, on a port of its own - private, public or link-local alike, as the PS4
    ("10.0.0.50", 8710, PC_SELF, 1), ("192.168.1.200", 65535, PC_SELF, 1), ("10.0.0.5", 8799, PC_SELF, 1),
    ("1.2.3.4", 1, PC_SELF, 1), ("172.16.0.9", 8710, PC_SELF, 1), ("169.254.1.1", 8710, PC_SELF, 1),
    ("255.255.255.254", 8710, PC_SELF, 1), ("10.0.0.0", 8710, PC_SELF, 1),
    ("10.0.0.5", 9019, PC_SELF, 1), ("10.0.0.5", 9022, PC_SELF, 1), ("10.0.0.5", 8085, PC_SELF, 1),
    ("10.0.0.5", 8094, PC_SELF, 1), ("10.0.0.5", 8771, PC_SELF, 1), ("10.0.0.5", 54, PC_SELF, 1),
    ("10.0.0.1", 8710, PC_SELF, 1), ("10.0.0.12", 8710, PC_SELF, 1), ("10.0.0.99", 8710, PC_SELF, 1),
    # with this console's own address not known yet, nothing can be refused for being it
    (PC_SELF, 8710, None, 1), (PC_SELF, 8710, "", 1),
]
PC_OWN_PORTS = (9020, 9021, 9090, 2121, 1337, 8084, 9045, 8095, 10101, 8770, 53, 3232, 9081, 9028, 12800)
CATALOGUE = os.path.join(ROOT, "assets", "payloads", "curated.json")


def catalogue_port_cases():
    """EVERY PORT THE CATALOGUE NAMES FOR A CONSOLE'S PAYLOAD, but our own 8710 (which is also a
    companion's), as an announcement that must not be kept: the shared list and the catalogue cannot
    drift apart. ([cases], why-not-read or "")."""
    try:
        doc = json.loads(io.open(CATALOGUE, encoding="utf-8").read())
    except (OSError, ValueError) as e:
        return [], "the catalogue could not be read: %s" % e
    ports = set()

    def walk(x):
        if isinstance(x, dict):
            p = x.get("port")
            if isinstance(p, int) and not isinstance(p, bool) and p > 0 and p != 8710:
                ports.add(p)
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(doc)
    if len(ports) < 5:
        return [], "the catalogue names only %d console port(s) - the reader lost its place" % len(ports)
    return [("10.0.0.50", p, PC_SELF, 0) for p in sorted(ports)], ""


def pc_addr_line(c):
    ip, port, self_ip, _ = c
    return "N %s %d %s" % ("~" if ip is None else hx(ip), port, "~" if self_ip is None else hx(self_ip))


# ---- case helpers ------------------------------------------------------------------------------

def sha_of(label):
    """A label's 64-hex digest; '!U' at the end asks for upper case; 64 hex is used as it is."""
    if label is None or label == "":
        return ""
    if re.fullmatch(r"[0-9a-fA-F]{64}", label):
        return label
    up = label.endswith("!U")
    base = label[:-2] if up else label
    h = hashlib.sha256(("pms-keep:" + base).encode("utf-8")).hexdigest()
    return h.upper() if up else h


def expand(text):
    text = re.sub(r"\{sha:([^}]*)\}", lambda m: sha_of(m.group(1)), text)
    return re.sub(r"\{rep:(.):(\d+)\}", lambda m: m.group(1) * int(m.group(2)), text)


def note_text(note):
    if note is None:
        return None
    if "text" in note:
        return expand(note["text"])
    if "legacy" in note:
        return note["legacy"]
    t = note.get("tag", "") + "\n" + sha_of(note.get("sha", ""))
    if note.get("by"):
        t += "\nby=" + note["by"]
    return t


def hx(s):
    return "-" if s in ("", None) else s.encode("utf-8").hex()


def flag(v):
    """A yes/no input; absent or null is no."""
    return "1" if v else "0"


def tri(v):
    """`running`: true, false, or null for "nobody knows" (-1, which the C reads as not running)."""
    if v is None:
        return "-1"
    return "1" if v else "0"


def keep_line(f):
    """f: {file, bundle, bver, note_text, known_v, slot, slot_v, slot_writable, may_stage, own_build}"""
    nt = f["note_text"]
    return " ".join(["K", hx(f["file"]), hx(f["bundle"]), hx(f["bver"]),
                     "0" if nt is None else "1", hx(nt or ""), hx(f["known_v"]), hx(f["slot"]),
                     hx(f["slot_v"]), flag(f["slot_writable"]), flag(f["may_stage"]),
                     flag(f["own_build"])])


def keep_inputs(c):
    i = c["in"]
    known = {sha_of(k).lower(): v for k, v in (i.get("known") or {}).items()}
    file_sha = sha_of(i.get("file", ""))
    return {
        "file": file_sha, "bundle": sha_of(i.get("bundle", "")), "bver": i.get("bver", ""),
        "note_text": note_text(i.get("note")), "known_v": known.get(file_sha.lower(), ""),
        "known": known, "slot": sha_of(i.get("slot", "")), "slot_v": i.get("slot_v", ""),
        "slot_writable": i.get("slot_writable", 1), "may_stage": i.get("may_stage", 1),
        "own_build": i.get("own_build", 0),
    }


def restart_line(i):
    return " ".join(["R", hx(i["stem"]), hx(i.get("proc") or ""), hx(i.get("plat", "")),
                     tri(i.get("running")), flag(i.get("ours")), hx(i.get("on_update") or ""),
                     flag(i.get("jailbreak")), flag(i.get("helper")), flag(i.get("game_guard")),
                     flag(i.get("game_running")), flag(i.get("transfer_running")),
                     flag(i.get("autoload"))])


def console_line(c):
    f, row = c["facts"], c.get("row")
    cl = f.get("claimed") or {}
    return " ".join(["C", hx(f["stem"]), hx(f.get("proc") or ""), hx(f["plat"]),
                     tri(f.get("running")), flag(f.get("ours")),
                     flag(f.get("game_running")), str(int(f.get("busy", 0))),
                     str(int(f.get("pc_busy", 0))), "0" if row is None else "1",
                     flag((row or {}).get("jailbreak")), flag((row or {}).get("helper")),
                     flag((row or {}).get("game_guard")), hx((row or {}).get("on_update") or ""),
                     hx((row or {}).get("stem") or ""),
                     flag(c.get("explicit")), flag(cl.get("jailbreak")), flag(cl.get("helper")),
                     flag(cl.get("game_guard")), hx(cl.get("on_update") or "")])


def format_sha_arg(v):
    """A format case's sha: a label, or "not-hex", which is handed over as it is."""
    return v if v in (None, "", "not-hex") else sha_of(v)


def journal_line(c):
    a = c["args"]
    return " ".join(["J", hx(format_sha_arg(a.get("sha", ""))), hx(a.get("stem", "")),
                     hx(a.get("by", "")), str(int(a.get("at", 0))), hx(a.get("tag", "")),
                     str(int(c.get("osz", 400)))])


def ran_line(c):
    tail = [str(int(c.get("cur_boot", 0))), str(int(c.get("cur_up", 0)))]
    if "rec" in c:
        r = c["rec"]
        return " ".join(["A", hx(format_sha_arg(r.get("sha", ""))), hx(r.get("path", "")),
                         str(int(r.get("boot", 0))), str(int(r.get("up", 0))), str(int(r.get("at", 0))),
                         hx(r.get("by", "")), str(int(c.get("osz", 800)))] + tail)
    return " ".join(["a", hx(expand(c["text"]))] + tail)


def format_line(a, osz):
    return " ".join(["F", hx(expand(a.get("tag", ""))), hx(format_sha_arg(a.get("sha", ""))),
                     hx(a.get("by", "")), str(int(a.get("at", 0))), hx(a.get("host", "")),
                     hx(format_sha_arg(a.get("eboot", ""))), str(int(osz))])


# ---- the program -------------------------------------------------------------------------------

PRELUDE = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <sys/types.h>
#include <sys/stat.h>
#ifdef _WIN32
#include <io.h>
#define strncasecmp _strnicmp
#define strcasecmp _stricmp
#undef O_RDONLY
#define O_RDONLY (_O_RDONLY | _O_BINARY)
#else
#include <unistd.h>
#include <strings.h>
#endif
#include "pms_keep.h"

/* What dl_note_path asks the console for: the comparable stem of a file name. The note file the
   driver writes is named the same way, so the old reader finds it. */
static void pms_file_stem(const char *name, char *out, size_t outsz) {
    size_t n = 0;
    while (name[n] && name[n] != '.' && n + 1 < outsz) { out[n] = name[n]; n++; }
    out[n] = 0;
}
'''

DRIVER = r'''
/* A hand-made table in the generated row type, with the clashes the real ones do not have yet: a
   row whose stem is another row's process name, and a NEVER stem behind a process name. */
static const struct { const char *stem; const char *proc; unsigned char jailbreak, helper, game_guard; char on_update; } POL_TEST[] = {
    { "helper", "", 0, 0, 0, 'r' },
    { "xpsemu-helper", "helper", 0, 1, 0, 's' },
    { "pldmgr", "payload_manager", 0, 0, 0, 's' },
    { "smp-loader", "shadowmountplus-run", 0, 0, 1, 'r' },
};
#define POL_TEST_COUNT ((int)(sizeof(POL_TEST) / sizeof(POL_TEST[0])))
static int hv(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    return -1;
}
/* A hex token back to its bytes; "-" is the empty string. */
static char *unhex(const char *t) {
    size_t n = strlen(t);
    char *o = (char *)malloc(n / 2 + 2);
    size_t k = 0;
    if (!o) exit(3);
    if (strcmp(t, "-") != 0)
        for (size_t i = 0; i + 1 < n; i += 2) o[k++] = (char)(hv(t[i]) * 16 + hv(t[i + 1]));
    o[k] = 0;
    return o;
}
static void js(const char *s) {
    putchar('"');
    for (const unsigned char *p = (const unsigned char *)(s ? s : ""); *p; p++) {
        if (*p == '"' || *p == '\\') { putchar('\\'); putchar(*p); }
        else if (*p < 0x20) printf("\\u%04x", *p);
        else putchar(*p);
    }
    putchar('"');
}
static void keep_json(const pms_keep_out *o) {
    printf("{\"action\":%d,\"why\":", o->action); js(o->why);
    printf(",\"fv\":"); js(o->fv);
    printf(",\"delivered\":%d,\"paired\":%d,\"write_bytes\":%d,\"write_note\":%d,\"note_tag\":",
           o->delivered, o->paired, o->write_bytes, o->write_note);
    js(o->note_tag); printf(",\"note_sha\":"); js(o->note_sha);
    printf(",\"note_by\":"); js(o->note_by); printf(",\"pv\":"); js(o->pv);
    printf(",\"ps\":"); js(o->ps); printf(",\"pby\":"); js(o->pby);
    printf(",\"stage_slot\":%d}", o->stage_slot);
}
static void note_json(const pms_note *n) {
    printf("{\"tag\":"); js(n->tag); printf(",\"sha\":"); js(n->sha); printf(",\"by\":"); js(n->by);
    printf(",\"at\":%lld,\"host\":", n->at); js(n->host); printf(",\"eboot\":"); js(n->eboot);
    printf(",\"lines\":%d,\"v2\":%d}", n->lines, pms_note_is_v2(n));
}
#define TOK() (tok = strtok(NULL, " \r\n"), tok ? tok : "-")
int main(int argc, char **argv) {
    static char line[1 << 16];
    if (argc < 3) return 2;
    FILE *in = fopen(argv[1], "rb");
    if (!in) return 2;
    while (fgets(line, sizeof(line), in)) {
        char *tok = strtok(line, " \r\n");
        if (!tok) continue;
        if (!strcmp(tok, "K")) {
            char *file = unhex(TOK()), *bundle = unhex(TOK()), *bver = unhex(TOK());
            int has_note = atoi(TOK());
            char *nt = unhex(TOK()), *known = unhex(TOK()), *slot = unhex(TOK()), *slot_v = unhex(TOK());
            int w = atoi(TOK()), ms = atoi(TOK()), own = atoi(TOK());
            pms_note note;
            pms_note_parse(nt, &note);
            pms_keep_in ki;
            ki.file_sha = file; ki.bundle_sha = bundle; ki.bver = bver;
            ki.note = has_note ? &note : NULL; ki.known_v = known;
            ki.slot_sha = slot; ki.slot_v = slot_v;
            ki.slot_writable = w; ki.may_stage = ms; ki.own_build = own;
            pms_keep_out a, b;
            int ra = pms_keep_decide(&ki, &a, ver_cmp);
            int rb = pms_keep_decide(&ki, &b, ver_cmp_gl);
            printf("{\"c5\":"); keep_json(&a); printf(",\"gl\":"); keep_json(&b);
            printf(",\"ret\":[%d,%d]}\n", ra, rb);
        } else if (!strcmp(tok, "R")) {
            pms_restart_in ri;
            memset(&ri, 0, sizeof(ri));
            ri.stem = unhex(TOK()); ri.proc = unhex(TOK()); ri.plat = unhex(TOK());
            ri.running = atoi(TOK());
            ri.ours = atoi(TOK()); ri.on_update = unhex(TOK()); ri.jailbreak = atoi(TOK());
            ri.helper = atoi(TOK()); ri.game_guard = atoi(TOK()); ri.game_running = atoi(TOK());
            ri.transfer_running = atoi(TOK());
            int autoload = atoi(TOK());
            pms_restart_out u, x;
            pms_restart_decide(&ri, &u);
            pms_explicit_restart_decide(&ri, &x);
            const char *pw = pms_pending_why(&x, autoload > 0);
            printf("{\"update\":["); js(u.action); putchar(','); js(u.why);
            printf("],\"explicit\":["); js(x.action); putchar(','); js(x.why);
            printf("],\"pending\":"); js(pw); printf(",\"next\":"); js(pms_next_for_why(pw));
            printf("}\n");
        } else if (!strcmp(tok, "C")) {
            pms_restart_in f;
            memset(&f, 0, sizeof(f));
            f.stem = unhex(TOK()); f.proc = unhex(TOK()); f.plat = unhex(TOK());
            f.running = atoi(TOK());
            f.ours = atoi(TOK()); f.game_running = atoi(TOK());
            int busy = atoi(TOK()), pc_busy = atoi(TOK()), has_row = atoi(TOK());
            pms_policy row;
            memset(&row, 0, sizeof(row));
            row.jailbreak = atoi(TOK()) > 0; row.helper = atoi(TOK()) > 0;
            row.game_guard = atoi(TOK()) > 0;
            const char *ou = unhex(TOK());
            row.on_update = ou[0];
            const char *rs = unhex(TOK());
            row.stem = rs[0] ? rs : NULL;
            int ex = atoi(TOK()) > 0;
            /* what a request might claim about the stem: the guard must ignore all of it */
            f.jailbreak = atoi(TOK()) > 0; f.helper = atoi(TOK()) > 0; f.game_guard = atoi(TOK()) > 0;
            f.on_update = unhex(TOK());
            f.transfer_running = pms_transfer_running(busy, pc_busy);
            pms_restart_out o;
            pms_console_restart_decide(&f, has_row ? &row : NULL, ex, &o);
            printf("{\"action\":"); js(o.action); printf(",\"why\":"); js(o.why); printf("}\n");
        } else if (!strcmp(tok, "Q")) {
            /* the console's guard over the GENERATED PAYLOAD_POLICY table, looked up the way the
               consoles look it up (PMS_POLICY_FIND, then PMS_POLICY_ROW) */
            int tab = atoi(TOK()), ps4 = tab == 4;
            pms_restart_in f;
            memset(&f, 0, sizeof(f));
            f.stem = unhex(TOK()); f.proc = unhex(TOK());
            f.plat = ps4 ? "PS4" : "PS5";
            f.running = atoi(TOK()); f.ours = atoi(TOK()); f.game_running = atoi(TOK());
            int busy = atoi(TOK()), pc_busy = atoi(TOK()), ex = atoi(TOK()) > 0;
            f.transfer_running = pms_transfer_running(busy, pc_busy);
            int k = tab == 4 ? PMS_POLICY_FIND(POL_PS4, POL_PS4_COUNT, f.stem, f.proc)
                  : tab == 5 ? PMS_POLICY_FIND(POL_PS5, POL_PS5_COUNT, f.stem, f.proc)
                             : PMS_POLICY_FIND(POL_TEST, POL_TEST_COUNT, f.stem, f.proc);
            pms_policy row;
            memset(&row, 0, sizeof(row));
            if (k >= 0) {
                if (tab == 4)      PMS_POLICY_ROW(POL_PS4, k, &row);
                else if (tab == 5) PMS_POLICY_ROW(POL_PS5, k, &row);
                else               PMS_POLICY_ROW(POL_TEST, k, &row);
            }
            pms_restart_out o;
            pms_console_restart_decide(&f, k >= 0 ? &row : NULL, ex, &o);
            printf("{\"idx\":%d,\"row\":", k);
            js(k < 0 ? "" : tab == 4 ? POL_PS4[k].stem : tab == 5 ? POL_PS5[k].stem : POL_TEST[k].stem);
            printf(",\"action\":"); js(o.action); printf(",\"why\":"); js(o.why); printf("}\n");
        } else if (!strcmp(tok, "P")) {
            pms_note n;
            pms_note_parse(unhex(TOK()), &n);
            note_json(&n); putchar('\n');
        } else if (!strcmp(tok, "F")) {
            char *tag = unhex(TOK()), *sha = unhex(TOK()), *by = unhex(TOK());
            long long at = atoll(TOK());
            char *host = unhex(TOK()), *eboot = unhex(TOK());
            size_t osz = (size_t)atoi(TOK());
            char *out = (char *)malloc(osz ? osz : 1);
            if (!out) return 3;
            int rc = pms_note_format(out, osz, tag, sha, by, at, host, eboot);
            pms_note n;
            pms_note_parse(out, &n);
            printf("{\"rc\":%d,\"text\":", rc); js(out); printf(",\"parsed\":"); note_json(&n);
            printf("}\n");
            free(out);
        } else if (!strcmp(tok, "J") || !strcmp(tok, "j")) {
            /* J: format a journal line and read it back; j: read one as it is */
            int fmt = tok[0] == 'J';
            char *text = NULL, *own = NULL;
            int rc = 0;
            if (fmt) {
                char *sha = unhex(TOK()), *stem = unhex(TOK()), *by = unhex(TOK());
                long long at = atoll(TOK());
                char *tag = unhex(TOK());
                size_t osz = (size_t)atoi(TOK());
                own = (char *)malloc(osz ? osz : 1);
                if (!own) return 3;
                rc = pms_journal_format(own, osz, sha, stem, by, at, tag);
                text = own;
            } else {
                text = unhex(TOK());
            }
            pms_journal_line jl;
            int ok = pms_journal_parse(text, strlen(text), &jl);
            printf("{\"rc\":%d,\"text\":", rc); js(text);
            printf(",\"ok\":%d,\"sha\":", ok); js(jl.sha); printf(",\"stem\":"); js(jl.stem);
            printf(",\"by\":"); js(jl.by); printf(",\"at\":%lld,\"tag\":", jl.at); js(jl.tag);
            printf("}\n");
            free(own);
        } else if (!strcmp(tok, "A") || !strcmp(tok, "a")) {
            /* A: format a ran record and read it back; a: read one as it is */
            int fmt = tok[0] == 'A';
            char *text = NULL, *own = NULL;
            int rc = 0;
            if (fmt) {
                pms_ran r;
                memset(&r, 0, sizeof(r));
                snprintf(r.sha, sizeof(r.sha), "%s", unhex(TOK()));
                snprintf(r.path, sizeof(r.path), "%s", unhex(TOK()));
                r.boot = atoll(TOK()); r.up = atoll(TOK()); r.at = atoll(TOK());
                snprintf(r.by, sizeof(r.by), "%s", unhex(TOK()));
                size_t osz = (size_t)atoi(TOK());
                own = (char *)malloc(osz ? osz : 1);
                if (!own) return 3;
                rc = pms_ran_format(own, osz, &r);
                text = own;
            } else {
                text = unhex(TOK());
            }
            long long cb = atoll(TOK()), cu = atoll(TOK());
            pms_ran pr;
            int ok = pms_ran_parse(text, &pr);
            printf("{\"rc\":%d,\"text\":", rc); js(text);
            printf(",\"ok\":%d,\"sha\":", ok); js(pr.sha); printf(",\"path\":"); js(pr.path);
            printf(",\"boot\":%lld,\"up\":%lld,\"at\":%lld,\"by\":", pr.boot, pr.up, pr.at); js(pr.by);
            printf(",\"now\":%d}\n", pms_ran_now(&pr, cb, cu));
            free(own);
        } else if (!strcmp(tok, "S")) {
            /* the sentence a restart step carries for a reason code */
            printf("{\"said\":"); js(pms_restart_said(unhex(TOK()))); printf("}\n");
        } else if (!strcmp(tok, "W")) {
            /* the transport's words, as a download's sentence carries them (D2) */
            char *raw = unhex(TOK());
            size_t osz = (size_t)atoi(TOK());
            char *out = (char *)malloc(osz ? osz : 1);
            if (!out) return 3;
            memset(out, 'Z', osz ? osz : 1);           /* an answer left unterminated shows */
            pms_plain_words(raw, out, osz);
            printf("{\"plain\":"); js(osz ? out : ""); printf("}\n");
            free(out);
        } else if (!strcmp(tok, "N")) {
            /* what an announcement may leave in a console's PC table (E6, E7); "~" is NULL */
            const char *ti = TOK();
            char *ip = strcmp(ti, "~") ? unhex(ti) : NULL;
            int port = atoi(TOK());
            const char *ts = TOK();
            char *self = strcmp(ts, "~") ? unhex(ts) : NULL;
            printf("{\"ok\":%d,\"own_port\":%d}\n", pms_pc_addr_ok(ip, port, self),
                   pms_pc_port_refused(port));
        } else if (!strcmp(tok, "O")) {
            char *text = unhex(TOK());
            char path[1200], a[160], b[160];
            snprintf(path, sizeof(path), "%s/.x.ver", argv[2]);
            FILE *f = fopen(path, "wb");
            if (!f) return 4;
            fwrite(text, 1, strlen(text), f);
            fclose(f);
            dl_taken_version(argv[2], "x.elf", a, sizeof(a));
            dl_taken_version_gl(argv[2], "x.elf", b, sizeof(b));
            printf("{\"c5\":"); js(a); printf(",\"gl\":"); js(b); printf("}\n");
        }
        fflush(stdout);
    }
    fclose(in);
    return 0;
}
'''

# Both headers on their own, every function used once - what the console builds will see. The
# first TU includes them and uses nothing, so a header that warns merely by being included fails.
TU_BARE = '#include <stdio.h>\n#include "pms_keep.h"\nint pms_keep_bare(void);\nint pms_keep_bare(void) { return 0; }\n'
TU_USE = r'''
#include <stdio.h>
#include <string.h>
#include "pms_keep.h"
/* the generated PAYLOAD_POLICY row type, as payload_versions.h declares it */
static const struct { const char *stem; const char *proc; unsigned char jailbreak, helper, game_guard; char on_update; } POL[] = {
    { "ftpsrv", "", 0, 0, 0, 'r' }, { "xpsemu-helper", "helper", 0, 1, 0, 's' },
};
#define POL_COUNT ((int)(sizeof(POL) / sizeof(POL[0])))
static int vc(const char *a, const char *b) { int c = strcmp(a, b); return c > 0 ? 1 : c < 0 ? -1 : 0; }
int pms_keep_use(void);
int pms_keep_use(void) {
    char buf[PMS_NOTE_MAX];
    pms_note n;
    int r = pms_note_format(buf, sizeof(buf), "v1", "", "pc", 1, "host", "");
    r += pms_note_parse(buf, &n) + pms_note_is_v2(&n) + pms_note_by_is(&n, "pc") + pms_hex64_ok(buf);
    pms_keep_in in;
    memset(&in, 0, sizeof(in));
    in.file_sha = ""; in.bundle_sha = ""; in.bver = ""; in.known_v = ""; in.slot_sha = ""; in.slot_v = "";
    in.note = &n;
    pms_keep_out o;
    r += pms_keep_decide(&in, &o, vc);
    pms_restart_in ri;
    memset(&ri, 0, sizeof(ri));
    ri.stem = "ftpsrv"; ri.plat = "PS5"; ri.running = 1;
    pms_restart_out ro;
    pms_restart_decide(&ri, &ro);
    pms_explicit_restart_decide(&ri, &ro);
    pms_policy pol;
    memset(&pol, 0, sizeof(pol));
    pol.on_update = 'r';
    int k = PMS_POLICY_FIND(POL, POL_COUNT, "helper", "");
    if (k >= 0) PMS_POLICY_ROW(POL, k, &pol);
    ri.proc = "ftpsrv-ps5";
    pms_console_restart_decide(&ri, k >= 0 ? &pol : NULL, 1, &ro);
    r += (int)strlen(pms_pending_why(&ro, 0)) + (int)strlen(pms_next_for_why(ro.why));
    r += (int)strlen(pms_restart_said(ro.why)) + (int)strlen(pms_restart_said(NULL));
    char pw[64];
    pms_plain_words("connect=0x80431234", pw, sizeof(pw));
    r += (int)strlen(pw);
    r += pms_transfer_running(0, 1) + pms_never_auto("kstuff") + pms_game_guard("nanodns");
    r += pms_pc_addr_ok("10.0.0.5", 8710, "10.0.0.123") + pms_pc_addr_ok(NULL, 1, NULL) + pms_pc_port_refused(9090);
    r += PMS_NEVER_AUTO_COUNT + PMS_GAME_GUARD_COUNT + pms_sha_eq(buf, buf);
    return r;
}
'''


def lift(path, suffix):
    lines = io.open(path, encoding="utf-8", errors="replace").read().split("\n")
    got = []
    for fn in ("ver_cmp", "dl_note_path", "dl_taken_version"):
        t = defn(lines, fn)
        if t is None:
            return None, "%s was not found in %s" % (fn, os.path.basename(path))
        got.append(t)
    text = "\n\n".join(got)
    if suffix:
        text = re.sub(r"\b(ver_cmp|dl_note_path|dl_taken_version)\b", r"\1" + suffix, text)
    return text, ""


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


class Runner:
    """Builds the driver once (host gcc, else WSL cc) and runs it over a case file."""

    def __init__(self, work):
        self.work, self.exe, self.how = work, None, ""

    def build(self, src):
        cfile = os.path.join(self.work, "t.c")
        io.open(cfile, "w", encoding="utf-8", newline="\n").write(src)
        gcc = shutil.which("gcc")
        if gcc:
            exe = os.path.join(self.work, "t.exe")
            # gnu99, not c99: MinGW hides open/read/close (the lifted 3.99.4 reader) under strict ANSI
            r = subprocess.run([gcc, "-std=gnu99", "-Wall", "-Werror", "-O1", "-I", SHARED, "-o", exe,
                                cfile], capture_output=True, text=True)
            if r.returncode != 0:
                return "gcc: " + (r.stderr or r.stdout)[:3000]
            self.exe, self.how = [exe], "host gcc"
            return ""
        if shutil.which("wsl"):
            exe = "/tmp/pms-keep-test-%d" % os.getpid()
            r = subprocess.run(["wsl", "-e", "bash", "-lc",
                                "cc -std=gnu99 -Wall -Werror -O1 -I '%s' -o %s '%s'"
                                % (wsl_path(SHARED), exe, wsl_path(cfile))],
                               capture_output=True, text=True, timeout=180)
            if r.returncode != 0:
                return "wsl cc: " + (r.stderr or r.stdout)[:3000]
            self.exe, self.how, self.wsl_exe = ["wsl", "-e", exe], "WSL cc", exe
            return ""
        return "skip"

    def run(self, lines):
        tag = "%d" % len(os.listdir(self.work))
        cases = os.path.join(self.work, "cases-%s.txt" % tag)
        io.open(cases, "w", encoding="ascii", newline="\n").write("\n".join(lines) + "\n")
        notes = os.path.join(self.work, "notes-%s" % tag)
        os.makedirs(notes)
        if self.exe[0] == "wsl":
            args = self.exe + [wsl_path(cases), wsl_path(notes)]
        else:
            args = self.exe + [cases, notes]
        r = subprocess.run(args, capture_output=True, timeout=120)
        out = r.stdout.decode("utf-8", "replace").splitlines()
        if r.returncode != 0 or len(out) != len(lines):
            raise RuntimeError("the driver stopped (rc %d) after %d of %d lines: %s"
                               % (r.returncode, len(out), len(lines),
                                  r.stderr.decode("utf-8", "replace")[:500]))
        return [json.loads(x) for x in out]

    def close(self):
        if getattr(self, "wsl_exe", None):
            subprocess.run(["wsl", "-e", "rm", "-f", self.wsl_exe], capture_output=True)


# ---- restart_cases.json (the companion's and the page's table) --------------------------------

def rc_inputs(c):
    holders = [c[k] for k in ("in", "input", "inputs", "facts", "args") if isinstance(c.get(k), dict)]
    for d in holders + [c]:
        if "stem" not in d:
            continue
        gr = d.get("game_running")
        if gr is None and "game" in d:
            gr = bool(d.get("game"))
        tr = d.get("transfer_running")
        if tr is None and ("busy" in d or "pc_busy" in d):
            tr = bool(d.get("busy")) or bool(d.get("pc_busy"))
        # autoload is an input of pending_why only; the table keeps it beside `in`
        al = d.get("autoload", c.get("autoload"))
        return {"stem": d.get("stem") or "", "proc": d.get("proc") or "",
                "plat": d.get("plat", d.get("platform", "")) or "",
                "running": d.get("running"), "ours": d.get("ours"),
                "on_update": d.get("on_update") or "", "jailbreak": d.get("jailbreak"),
                "helper": d.get("helper"), "game_guard": d.get("game_guard"),
                "game_running": gr, "transfer_running": tr, "autoload": al}
    return None


def rc_pair(v):
    if isinstance(v, dict) and "action" in v:
        return v["action"], v.get("why")
    if isinstance(v, (list, tuple)) and 1 <= len(v) <= 2 and isinstance(v[0], str):
        return v[0], (v[1] if len(v) > 1 else None)
    if isinstance(v, str):
        return v, None
    return None


def rc_expect(c, which, hint):
    names = {"update": ("update", "restart_decision", "auto"),
             "explicit": ("explicit", "explicit_restart_decision", "press")}[which]
    holders = [c] + [c[k] for k in ("want", "expect", "expected", "out", "result")
                     if isinstance(c.get(k), dict)]
    for h in holders:
        for n in names:
            if n in h and rc_pair(h[n]):
                return rc_pair(h[n])
    fn = str(c.get("fn") or c.get("decision") or c.get("kind") or c.get("which") or hint or "")
    is_explicit = "explicit" in fn or "press" in fn
    if fn and (is_explicit == (which == "explicit")):
        for k in ("want", "expect", "expected"):
            if k in c and rc_pair(c[k]):
                return rc_pair(c[k])
    return None


def restart_table():
    """({"cases": [(name, inputs, want_update, want_explicit, want_pending)],
         "policy": [console case in boot_keep_cases.json's own shape]}, "") or (None, why).

    The companion's file: `cases` go through both C3 decisions and pms_pending_why; `policy_cases`
    (the console's own guard, run by this C half only) through pms_console_restart_decide. A list
    this test does not know is a failure, never a silent skip."""
    if not os.path.exists(RESTART_CASES):
        return None, "absent"
    try:
        doc = json.load(io.open(RESTART_CASES, encoding="utf-8"))
    except ValueError as e:
        return None, "restart_cases.json does not parse: %s" % e
    groups, policy, unknown = [], [], []
    if isinstance(doc, list):
        groups.append(("", doc))
    elif isinstance(doc, dict):
        for k, v in doc.items():
            if k.startswith("_"):
                continue
            if k == "policy_cases" and isinstance(v, list):
                policy = v
            elif k == "cases" and isinstance(v, list):
                groups.append(("", v))
            elif isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
                groups.append((k, v))
            else:
                unknown.append(k)
    if unknown:
        return None, "restart_cases.json has key(s) this test does not read: %s" % ", ".join(unknown)
    rows, bad = [], []
    for hint, items in groups:
        for n, c in enumerate(items):
            name = str(c.get("name") or c.get("id") or "%s#%d" % (hint or "case", n))
            i = rc_inputs(c)
            u, x = rc_expect(c, "update", hint), rc_expect(c, "explicit", hint)
            if i is None or (u is None and x is None):
                bad.append(name)
                continue
            p = c.get("pending_why", c.get("pending"))
            if not isinstance(p, str):
                p = None
            elif i.get("autoload") is None:
                bad.append(name + " (pending_why without autoload)")
                continue
            rows.append((name, i, u, x, p))
    pol = []
    for n, c in enumerate(policy):
        name = str(c.get("name") or "policy#%d" % n)
        f, want = c.get("facts"), rc_pair(c.get("out") or c.get("want"))
        if not isinstance(f, dict) or "stem" not in f or want is None or "row" not in c:
            bad.append(name)
            continue
        f = dict(f)
        if "busy" not in f and "pc_busy" not in f:
            f["busy"] = 1 if f.get("transfer_running") else 0
        pol.append({"name": name, "facts": f, "row": c["row"], "explicit": c.get("explicit"),
                    "want": [want[0], want[1] if want[1] is not None else ""]})
    if bad:
        return None, ("%d case(s) of restart_cases.json have no inputs this test can find (a 'stem' "
                      "in the case or in its in/input/facts) or no expected answer (update / "
                      "restart_decision and explicit / explicit_restart_decision, as {action, why} "
                      "or [action, why]; policy_cases: facts, row, out): %s"
                      % (len(bad), ", ".join(bad[:8])))
    if not rows and not pol:
        return None, "restart_cases.json holds no cases"
    return {"cases": rows, "policy": pol}, ""


# ---- the generated PAYLOAD_POLICY tables (G2.3: the console's own guard) ---------------------

POLICY_RE = re.compile(r"static const struct \{ const char \*stem; const char \*proc;[^}]*\} "
                       r"PAYLOAD_POLICY\[\][^=]*=\s*\{(?P<rows>.*?)\n\};", re.S)
POLICY_ROW_RE = re.compile(r'\{\s*"([^"]*)",\s*"([^"]*)",\s*(\d+),\s*(\d+),\s*(\d+),\s*\'(.)\'\s*\}')


def policy_tables():
    """([(cname, plat, rows)], C text defining each table, "") or (None, None, why). The row text
    is the generated header's own, only renamed, so the console's struct is what is compiled."""
    out, text = [], []
    for cname, plat, path in POLICY_HEADERS:
        if not os.path.exists(path):
            return None, None, "%s is missing" % path
        m = POLICY_RE.search(io.open(path, encoding="utf-8").read())
        if not m:
            return None, None, ("%s has no PAYLOAD_POLICY table in the shape this test reads "
                                "(F4: stem, proc, jailbreak, helper, game_guard, on_update)" % path)
        rows = [(a, b, int(c), int(d), int(e), f) for a, b, c, d, e, f in POLICY_ROW_RE.findall(m.group("rows"))]
        if not rows or len(rows) != m.group("rows").count("{"):
            return None, None, "the PAYLOAD_POLICY rows of %s are not in the shape this test reads" % path
        text.append(m.group(0).replace("PAYLOAD_POLICY[]", cname + "[]"))
        text.append("#define %s_COUNT ((int)(sizeof(%s) / sizeof(%s[0])))" % (cname, cname, cname))
        out.append((cname, plat, rows))
    return out, "\n".join(text), ""


def pc_skip_said():
    """S._PL_SKIP_SAID out of companion/server.py, read as text (the module is never imported)."""
    try:
        tree = ast.parse(io.open(COMPANION_SERVER, encoding="utf-8").read())
    except (OSError, SyntaxError) as e:
        return None, "companion/server.py could not be read: %r" % e
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "_PL_SKIP_SAID"
                                                for t in node.targets):
            try:
                d = ast.literal_eval(node.value)
            except ValueError:
                return None, "_PL_SKIP_SAID in companion/server.py is not a literal dict"
            if isinstance(d, dict) and d and all(isinstance(k, str) and isinstance(v, str) for k, v in d.items()):
                return d, ""
            return None, "_PL_SKIP_SAID in companion/server.py is not a dict of sentences"
    return None, "companion/server.py has no _PL_SKIP_SAID"


def literal_list(name):
    """A literal list out of shared/pms_keep.h, e.g. PMS_NEVER_AUTO."""
    src = io.open(os.path.join(SHARED, "pms_keep.h"), encoding="utf-8").read()
    m = re.search(r"%s\[\]\s*=\s*\{(.*?)\};" % name, src, re.S)
    return set(re.findall(r'"([^"]*)"', m.group(1))) if m else set()


def guard_expect(names, row, plat, explicit, game, busy, never, guard):
    """C3.1 / C3.2 as the console applies them with its own row (C3.3), written from the contract's
    tables. `names` are the payload's stem and process name; running is true."""
    no = "refuse" if explicit else "stage"
    names = {n.lower() for n in names if n}
    ours = "pkg-mutant-shop" in names
    if ours:
        return [no, "ours" if explicit else "never"]
    if names & never:
        return [no, "never"]
    jb, hp, gg, ou = (row[2], row[3], row[4], row[5]) if row else (0, 0, 0, "")
    if jb:
        return [no, "jailbreak-layer"]
    if hp:
        return [no, "helper"]
    if plat == "PS4":
        return [no, "ps4-cannot-stop"]
    word = {"r": "restart", "m": "manual"}.get(ou, "stage") if row else "restart"
    if word == "manual":
        return [no, "manual"]
    if not explicit and word != "restart":
        return [no, "stage-only"]
    if (gg or names & guard) and game:
        return [no, "game-running"]
    if "ftpsrv" in names and busy:
        return [no, "transfer-running"]
    return [no, "not-in-catalogue"] if row is None else ["restart", ""]


def policy_cases(tables):
    """Q lines and what each must answer: every generated row looked up by its stem (and by its
    process name, and by that name given as the stem, as the companion's table writes it), with
    and without a press, a game and a transfer; and a stem no row has."""
    never, guard = literal_list("PMS_NEVER_AUTO"), literal_list("PMS_GAME_GUARD")
    cases = []
    for cname, plat, rows in tables:
        tab = 4 if plat == "PS4" else 5
        lookups = []
        for k, r in enumerate(rows):
            lookups.append((r[0], "", k, "%s by its stem" % r[0]))
            if r[1]:
                lookups.append(("", r[1], k, "%s by its process name %s" % (r[0], r[1])))
                lookups.append((r[1], "", k, "%s by %s given as the stem" % (r[0], r[1])))
        lookups.append(("no-such-payload", "", -1, "a stem with no row"))
        for stem, proc, k, label in lookups:
            row = rows[k] if k >= 0 else None
            for ex in (0, 1):
                for game in (0, 1):
                    for busy in (0, 1):
                        names = (stem, proc, row[0] if row else "")
                        ours = int("pkg-mutant-shop" in {n.lower() for n in names if n})
                        line = " ".join(["Q", str(tab), hx(stem), hx(proc), "1", str(ours), str(game),
                                         str(busy), "0", str(ex)])
                        want = guard_expect(names, row, plat, ex, game, busy, never, guard)
                        cases.append({"line": line, "idx": k, "row": row[0] if row else "",
                                      "want": want, "flagged": bool(row and (row[2] or row[3] or row[5] == "m")),
                                      "name": "%s %s: %s%s%s" % (plat, label, "press" if ex else "update",
                                                                 ", a game" if game else "",
                                                                 ", a transfer" if busy else "")})
    # POL_TEST, the driver's hand-made table: which row wins a clash, and the row's own stem.
    for stem, proc, ex, game, k, row, want, label in (
            ("helper", "", 1, 0, 0, "helper", ["restart", ""],
             "a stem match beats another row's process-name match"),
            ("x", "helper", 1, 0, 0, "helper", ["restart", ""],
             "two process-name matches: the first row wins"),
            ("xpsemu-helper", "", 1, 0, 1, "xpsemu-helper", ["refuse", "helper"], "found by its stem"),
            ("xpsemu-helper", "helper", 1, 0, 1, "xpsemu-helper", ["refuse", "helper"],
             "its stem beats an earlier row that matches its process name"),
            ("", "payload_manager", 1, 0, 2, "pldmgr", ["refuse", "never"],
             "a NEVER stem found by its process name is still never restarted"),
            ("payload_manager", "", 0, 0, 2, "pldmgr", ["stage", "never"],
             "...nor when the process name came as the stem"),
            ("", "shadowmountplus-run", 0, 1, 3, "smp-loader", ["stage", "game-running"],
             "the row's game guard holds when found by its process name"),
            ("nothing", "", 1, 0, -1, "", ["refuse", "not-in-catalogue"], "no row")):
        cases.append({"line": " ".join(["Q", "9", hx(stem), hx(proc), "1", "0", str(game), "0", "0", str(ex)]),
                      "idx": k, "row": row, "want": want, "flagged": False,
                      "name": "hand-made table: %s" % label})
    return cases


# ---- the run -----------------------------------------------------------------------------------

def check_keep(name, i, o, want, fails):
    def bad(msg):
        fails.append("keep: %s - %s" % (name, msg))
    if o["c5"] != o["gl"]:
        bad("the PS4's ver_cmp copy answers differently: %r vs %r" % (o["c5"], o["gl"]))
    k = o["c5"]
    if o["ret"][0] != k["action"]:
        bad("the return value %r is not the action %r" % (o["ret"][0], k["action"]))
    act = ACTIONS.get(k["action"], "?%r" % k["action"])
    for req in ("action", "write_bytes", "note", "stage_slot"):
        if req not in want:
            bad("the case does not say %r" % req)
    if "action" in want and act != want["action"]:
        bad("action %s, want %s (why %s)" % (act, want["action"], k["why"]))
    for key in ("write_bytes", "stage_slot", "delivered", "paired"):
        if key in want and bool(k[key]) != bool(want[key]):
            bad("%s %r, want %r" % (key, bool(k[key]), want[key]))
    for key in ("fv", "why", "pby"):
        if key in want and k[key] != want[key]:
            bad("%s %r, want %r" % (key, k[key], want[key]))
    if "note" in want:
        wn = want["note"]
        if wn is None:
            if k["write_note"]:
                bad("writes the note %r/%s/%r, want it left as it is"
                    % (k["note_tag"], k["note_sha"][:8], k["note_by"]))
        else:
            got = [k["note_tag"], k["note_sha"].lower(), k["note_by"]]
            exp = [wn[0], sha_of(wn[1]).lower(), wn[2]]
            if not k["write_note"] or got != exp:
                bad("note %s, want %s" % (got if k["write_note"] else "left as it is", exp))


def second_boot(i, k):
    """The inputs of the next boot once the first answer has been carried out."""
    act = ACTIONS.get(k["action"])
    nxt = dict(i)
    nxt["file"] = {"KEEP_FILE": i["file"], "WRITE_BUNDLE": i["bundle"], "ADOPT_SLOT": i["slot"]}[act]
    if k["write_note"]:
        nxt["note_text"] = "%s\n%s\nby=%s" % (k["note_tag"], k["note_sha"].lower(), k["note_by"])
    if k["stage_slot"]:
        # A3 NAMES THE STAGED SLOT JOURNAL-FIRST, not by the note step 1 read: the same bytes can
        # come back under another name, and the next boot must still leave them alone.
        nxt["slot"] = nxt["file"]
        nxt["slot_v"] = i["known"].get(nxt["file"].lower()) or k["pv"]
    nxt["known_v"] = i["known"].get(nxt["file"].lower(), "")
    return nxt


def main(argv):
    consoles = "--no-consoles" not in argv
    # A FAILURE MUST PRINT, NOT CRASH. A tag cut inside a UTF-8 character decodes to U+FFFD, which
    # a Windows console's code page cannot print - that turned a failed case into a traceback.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError):
            pass
    print("test_boot_keep_c")
    for p in (CASES, SERVER_C, GITHUB_LANE, os.path.join(SHARED, "pms_keep.h"),
              os.path.join(SHARED, "pms_note.h")):
        if not os.path.exists(p):
            print("  FAIL: %s is missing" % p)
            return 1
    doc = json.load(io.open(CASES, encoding="utf-8"))
    c5, why = lift(SERVER_C, "")
    gl, why2 = lift(GITHUB_LANE, "_gl")
    if c5 is None or gl is None:
        print("  FAIL: %s" % (why or why2))
        return 1
    rtab, rwhy = restart_table()
    if rtab is None and rwhy != "absent":
        print("  FAIL: %s" % rwhy)
        return 1
    ptabs, ptext, pwhy = policy_tables()
    if ptabs is None:
        print("  FAIL: %s" % pwhy)
        return 1
    pcases = policy_cases(ptabs)
    pc_said, swhy = pc_skip_said()
    if pc_said is None:
        print("  FAIL: %s" % swhy)
        return 1
    said_codes = list(pc_said) + [c for c in SAID_EXTRA if c not in pc_said]

    work = tempfile.mkdtemp(prefix="pms-keep-")
    runner = Runner(work)
    fails = []
    try:
        err = runner.build(PRELUDE + "\n" + c5 + "\n\n" + gl + "\n" + ptext + "\n" + DRIVER)
        if err == "skip":
            print("SKIP: no C compiler here (host gcc or WSL) - the rule was not run")
            return 0
        if err:
            print("  FAIL: the headers and the lifted rule do not build together:\n    "
                  + err.replace("\n", "\n    "))
            return 1

        keeps = [(c["name"], keep_inputs(c), c["want"]) for c in doc["keep"]]
        lines = [keep_line(i) for _, i, _ in keeps]
        lines += [restart_line(c["in"]) for c in doc["restart"]]
        lines += [console_line(c) for c in doc["console"]]
        lines += ["P " + hx(expand(c["text"])) for c in doc["note_parse"]]
        lines += [format_line(c["args"], c.get("osz", 400)) for c in doc["note_format"]]
        lines += [journal_line(c) for c in doc["journal_format"]]
        lines += ["j " + hx(expand(c["text"])) for c in doc["journal_parse"]]
        lines += [ran_line(c) for c in doc["ran"]]
        if rtab:
            lines += [restart_line(i) for _, i, _, _, _ in rtab["cases"]]
            lines += [console_line(c) for c in rtab["policy"]]
        lines += [c["line"] for c in pcases]
        lines += ["S " + hx(c) for c in said_codes]
        lines += ["W %s %d" % (hx(raw), osz) for raw, osz, _ in PLAIN_CASES]
        cat_cases, cat_why = catalogue_port_cases()
        if cat_why:
            fails.append("the catalogue's console ports: " + cat_why)
        pc_cases = PC_ADDR_CASES + cat_cases
        lines += [pc_addr_line(c) for c in pc_cases]
        res = runner.run(lines)
        at = 0

        first = []
        for name, i, want in keeps:
            check_keep(name, i, res[at], want, fails)
            first.append(res[at]["c5"])
            at += 1
        n_keep = len(keeps)

        for c in doc["restart"]:
            o = res[at]
            at += 1
            for key in ("update", "explicit", "pending", "next"):
                if key not in c:
                    fails.append("restart: %s - the case does not say %r" % (c["name"], key))
                elif o[key] != c[key]:
                    fails.append("restart: %s - %s %r, want %r" % (c["name"], key, o[key], c[key]))
        n_restart = len(doc["restart"])

        for c in doc["console"]:
            o = res[at]
            at += 1
            if [o["action"], o["why"]] != c["want"]:
                fails.append("console: %s - %r, want %r" % (c["name"], [o["action"], o["why"]], c["want"]))

        parsed = []
        for c in doc["note_parse"]:
            o = res[at]
            at += 1
            parsed.append(o)
            for key, v in c["want"].items():
                exp = v
                if key in ("sha", "eboot"):
                    exp = sha_of(v).lower()
                elif key in ("tag", "host"):
                    exp = expand(v)
                if o[key] != exp:
                    fails.append("note_parse: %r - %s %r, want %r" % (c["text"][:40], key, o[key], exp))

        formatted = []
        for c in doc["note_format"]:
            o = res[at]
            at += 1
            want_text = expand(c["want"])
            want_rc = c.get("want_rc", len(want_text.encode("utf-8")))
            if o["text"] != want_text or o["rc"] != want_rc:
                fails.append("note_format: %r - %r (rc %d), want %r (rc %d)"
                             % (c["args"], o["text"], o["rc"], want_text, want_rc))
            if o["rc"] >= 0:
                p = o["parsed"]
                a = c["args"]
                exp = {"tag": want_text.split("\n")[0],
                       "sha": (format_sha_arg(a.get("sha", "")) or "").lower()
                       if a.get("sha") != "not-hex" else "",
                       "by": a.get("by", "") if a.get("by", "") in NOTE_BY else "",
                       "at": int(a.get("at", 0)) if 0 < int(a.get("at", 0)) < 10 ** 18 else 0}
                for key, v in exp.items():
                    if p[key] != v:
                        fails.append("note round trip: %r - %s %r, want %r" % (a, key, p[key], v))
                if o["text"]:
                    formatted.append((c, o["text"], p["tag"]))

        for c in doc["journal_format"]:
            o = res[at]
            at += 1
            a, want_text = c["args"], expand(c["want"])
            want_rc = c.get("want_rc", len(want_text.encode("utf-8")))
            if o["rc"] != want_rc or (want_rc >= 0 and o["text"] != want_text):
                fails.append("journal_format: %r - %r (rc %d), want %r (rc %d)"
                             % (a, o["text"], o["rc"], want_text, want_rc))
            elif want_rc >= 0:
                fields = want_text.rstrip("\n").split(" ", 4)
                exp = {"ok": 1, "sha": fields[0], "stem": fields[1], "by": fields[2],
                       "at": int(fields[3]), "tag": fields[4]}
                for key, v in exp.items():
                    if o[key] != v:
                        fails.append("journal round trip: %r - %s %r, want %r" % (a, key, o[key], v))
        for c in doc["journal_parse"]:
            o = res[at]
            at += 1
            for key, v in c["want"].items():
                exp = sha_of(v).lower() if key == "sha" else v
                if o[key] != exp:
                    fails.append("journal_parse: %r - %s %r, want %r" % (c["text"][:50], key, o[key], exp))
        for c in doc["ran"]:
            o = res[at]
            at += 1
            label = c.get("why") or (c["rec"] if "rec" in c else c["text"][:40])
            if "rec" in c:
                # no want_text and no want_rc: the record only has to be written at all
                want_text = expand(c.get("want_text", ""))
                want_rc = c.get("want_rc", len(want_text.encode("utf-8")) if "want_text" in c else None)
                if (o["rc"] < 0 if want_rc is None else o["rc"] != want_rc) \
                        or ("want_text" in c and o["text"] != want_text):
                    fails.append("ran format: %r - %r (rc %d), want %r (rc %r)"
                                 % (label, o["text"], o["rc"], want_text, want_rc))
                if want_rc is None or want_rc >= 0:
                    r = c["rec"]

                    def clamp(v):
                        return v if 0 <= v < 10 ** 18 else 0
                    exp = {"ok": 1, "sha": sha_of(r["sha"]).lower(), "path": r["path"],
                           "boot": clamp(r["boot"]), "up": clamp(r["up"]), "at": clamp(r["at"]),
                           "by": r["by"]}
                    for key, v in exp.items():
                        if o[key] != v:
                            fails.append("ran round trip: %r - %s %r, want %r" % (label, key, o[key], v))
            else:
                for key, v in c["want"].items():
                    exp = sha_of(v).lower() if key == "sha" else v
                    if o[key] != exp:
                        fails.append("ran parse: %r - %s %r, want %r" % (label, key, o[key], exp))
            if "now" in c and o["now"] != c["now"]:
                fails.append("ran now: %r - %r, want %r" % (label, o["now"], c["now"]))

        n_rc = n_rc_why = n_rc_pending = n_rc_policy = 0
        if rtab:
            for name, i, u, x, pw in rtab["cases"]:
                o = res[at]
                at += 1
                n_rc += 1
                for key, w in (("update", u), ("explicit", x)):
                    if w is None:
                        continue
                    n_rc_why += w[1] is not None
                    if o[key][0] != w[0] or (w[1] is not None and o[key][1] != (w[1] or "")):
                        fails.append("restart_cases.json: %s - %s %r, want %r" % (name, key, o[key], list(w)))
                if pw is not None:
                    n_rc_pending += 1
                    if o["pending"] != pw:
                        fails.append("restart_cases.json: %s - pending %r, want %r" % (name, o["pending"], pw))
                    # D1: the queue row's `next` for that reason
                    nw = NEXT_FOR_WHY.get(pw, pw)
                    if o["next"] != nw:
                        fails.append("restart_cases.json: %s - next %r, want %r" % (name, o["next"], nw))
            for c in rtab["policy"]:
                o = res[at]
                at += 1
                n_rc_policy += 1
                if [o["action"], o["why"]] != c["want"]:
                    fails.append("restart_cases.json policy: %s - %r, want %r"
                                 % (c["name"], [o["action"], o["why"]], c["want"]))

        n_flagged = 0
        for c in pcases:
            o = res[at]
            at += 1
            if o["idx"] != c["idx"] or o["row"] != c["row"]:
                fails.append("PAYLOAD_POLICY lookup: %s - found row %d %r, want %d %r"
                             % (c["name"], o["idx"], o["row"], c["idx"], c["row"]))
            elif [o["action"], o["why"]] != c["want"]:
                fails.append("PAYLOAD_POLICY guard: %s - %r, want %r"
                             % (c["name"], [o["action"], o["why"]], c["want"]))
            if c["flagged"]:
                n_flagged += 1
                if o["action"] == "restart":
                    fails.append("PAYLOAD_POLICY guard: %s - a jailbreak, helper or manual row "
                                 "was restarted" % c["name"])

        # A RESTART STEP SAYS WHY IN WORDS, THE PC'S WORDS: the console's own Queue and every PC's
        # mirror of it print the step's msg, and the PC's own restart steps use _PL_SKIP_SAID.
        n_said = 0
        said_words = []
        for code in said_codes:
            o = res[at]
            at += 1
            n_said += 1
            got = o["said"]
            want = pc_said.get(code, SAID_EXTRA.get(code))
            if got != want:
                fails.append("pms_restart_said(%r) says %r, %s %r"
                             % (code, got, "the PC says" if code in pc_said else "want", want))
            if not got or BARE_CODE.match(got):
                fails.append("pms_restart_said(%r) is %r - a code, not a sentence" % (code, got))
            said_words.append(("pms_restart_said(%r)" % code, got))

        # THE TRANSPORT'S WORDS MADE PLAIN: a download's brackets keep its words and drop its codes
        # and paths, which every PC's mirror row and the mount lane's error row would show.
        n_plain = 0
        for raw, osz, want in PLAIN_CASES:
            o = res[at]
            at += 1
            n_plain += 1
            got = o["plain"]
            if got != want:
                fails.append("pms_plain_words(%r, %d) says %r, want %r" % (raw[:60], osz, got, want))
            if (re.search(r"0x[0-9A-Fa-f]", got) or "/mnt/" in got or "\ufffd" in got
                    or len(got.encode("utf-8")) > max(osz - 1, 0)):
                fails.append("pms_plain_words(%r, %d) puts a code, a path, half a character or too "
                             "many bytes on a screen: %r" % (raw[:60], osz, got))
            if got:
                said_words.append(("pms_plain_words(%r)" % raw[:40], got))
        said_words += [("PMS_PLAIN_NO_LINK", PLAIN_LINK), ("PMS_PLAIN_NO_FILE", PLAIN_FILE)]

        # WHAT A CONSOLE KEEPS AS A PC (pms_pc_addr_ok): another machine at four dotted numbers, on a
        # port that is not one of either console's own stack - the PS4's 24 refusals and the PS5's
        n_pcs = n_pcs_refused = 0
        for c in pc_cases:
            o = res[at]
            at += 1
            n_pcs += 1
            n_pcs_refused += c[3] == 0
            if o["ok"] != c[3]:
                fails.append("pms_pc_addr_ok(%r, %d, self %r) says %d, want %d - %s"
                             % (c[0], c[1], c[2], o["ok"], c[3],
                                "it must be kept" if c[3] else
                                "it would be dialled" + (" (a port the catalogue names for a console's payload)"
                                                         if c in cat_cases else "")))
            if o["own_port"] != (1 if c[1] in PC_OWN_PORTS else 0):
                fails.append("pms_pc_port_refused(%d) says %d - the own-stack ports are %r"
                             % (c[1], o["own_port"], PC_OWN_PORTS))

        # The next boot, with the first answer applied: nothing may be written again.
        seconds = [second_boot(i, k) for (_, i, _), k in zip(keeps, first)]
        olines = [("O " + hx(t)) for c, t, _ in formatted if c.get("old_c_reader", True)]
        # THE THREE C READERS OF ONE LINE AGREE on hand-made notes too: spaces, CR, a tab, DEL,
        # UTF-8 (the two 3.99.4 readers read up to 159 bytes, so only tags the new parser does
        # not cut at 119 are compared)
        raw = [(expand(c["text"]), o["tag"]) for c, o in zip(doc["note_parse"], parsed)
               if c["text"] and len(re.split(r"[\x00-\x1f\x7f]", expand(c["text"]))[0].encode("utf-8")) <= 119]
        olines += [("O " + hx(t)) for t, _ in raw]
        res2 = runner.run([keep_line(s) for s in seconds] + olines)
        for (name, _, _), k1, o in zip(keeps, first, res2[:n_keep]):
            k = o["c5"]
            if o["c5"] != o["gl"]:
                fails.append("second boot: %s - the PS4's ver_cmp copy answers differently" % name)
            if k["write_bytes"] or k["write_note"] or k["stage_slot"]:
                fails.append("second boot: %s - writes again (%s, bytes %d, note %d %r/%r, slot %d)"
                             % (name, ACTIONS.get(k["action"]), k["write_bytes"], k["write_note"],
                                k["note_tag"], k["note_by"], k["stage_slot"]))
            if k["ps"].lower() != k1["ps"].lower():
                fails.append("second boot: %s - PB_DIR changes from %s to %s"
                             % (name, k1["ps"][:8], k["ps"][:8]))
        old = [(c, t, tag) for c, t, tag in formatted if c.get("old_c_reader", True)]
        for (c, t, tag), o in zip(old, res2[n_keep:]):
            if o["c5"] != tag or o["gl"] != tag:
                fails.append("3.99.4 reader: %r - server.c reads %r, github_lane.h %r, want %r"
                             % (t[:40], o["c5"], o["gl"], tag))
        for (t, tag), o in zip(raw, res2[n_keep + len(old):]):
            if o["c5"] != tag or o["gl"] != tag:
                fails.append("dl_taken_version vs pms_note_parse: %r - server.c reads %r, "
                             "github_lane.h %r, pms_note_parse %r" % (t[:40], o["c5"], o["gl"], tag))
        n_old = len(old) + len(raw)
    except RuntimeError as e:
        print("  FAIL: %s" % e)
        return 1
    finally:
        runner.close()
        shutil.rmtree(work, ignore_errors=True)

    # The 3.99.4 companion's reader, and the 3.99.5 one when it exists.
    sys.path.insert(0, os.path.join(ROOT, "companion"))
    try:
        import payloads as P                                   # noqa: E402
    except Exception as e:                                      # noqa: BLE001
        print("  FAIL: companion/payloads.py does not import: %r" % e)
        return 1
    for c, t, tag in formatted:
        if P.note_tag(t) != tag:
            fails.append("payloads.note_tag: %r reads %r, want %r" % (t[:40], P.note_tag(t), tag))
    py_parse = getattr(P, "parse_note", None)
    n_py = 0
    if py_parse:
        for c, o in zip(doc["note_parse"], parsed):
            r = py_parse(expand(c["text"]))
            if not isinstance(r, dict):
                fails.append("payloads.parse_note returns %r, not a dict" % type(r).__name__)
                break
            for key in ("tag", "sha", "by", "at", "host", "eboot"):
                if key in r:
                    v = r[key]
                    v = (0 if key == "at" else "") if v is None else v
                    if v != o[key]:
                        fails.append("payloads.parse_note: %r - %s %r, the C parser %r"
                                     % (c["text"][:40], key, v, o[key]))
            n_py += 1

    # HELD TO THE HOUSE STYLE HERE, BY ITS OWN RULES. tools/message_report.py --check reads the
    # consoles' .c files, not shared/, so the sentences the shared headers give a console's Queue
    # (and every PC's mirror of it) would sit outside it; they are linted as a television's.
    n_style = 0
    try:
        import message_report as MR                           # noqa: E402
        rows = [{"text": s, "who": "shop ELF", "file": "shared/pms_keep.h", "line": 0, "where": w}
                for w, s in said_words]
        n_style = len(rows)
        for r, why in MR.lint(rows):
            fails.append("house style: %s says %r - %s" % (r["where"], r["text"], why))
    except Exception as e:                                      # noqa: BLE001 - said, not swallowed
        fails.append("house style: tools/message_report.py could not lint the shared sentences: %r" % e)

    for f in fails:
        print("  FAIL " + f)
    print("  %d keep case(s) and their second boots, %d restart, %d console guard, %d note parse, "
          "%d note format, %d old-reader check(s), %d journal, %d ran record - %s"
          % (n_keep, n_restart, len(doc["console"]), len(doc["note_parse"]),
             len(doc["note_format"]), n_old, len(doc["journal_format"]) + len(doc["journal_parse"]),
             len(doc["ran"]), runner.how))
    if rtab:
        print("  restart_cases.json: %d case(s) through both C decisions (%d answers with their why, "
              "%d pending_why), %d policy case(s) through the console's guard"
              % (n_rc, n_rc_why, n_rc_pending, n_rc_policy))
    else:
        print("  restart_cases.json is not there yet - only this test's own restart table ran")
    n_hand = sum(1 for c in pcases if c["name"].startswith("hand-made"))
    print("  PAYLOAD_POLICY: %d lookup(s) over the generated tables (%s), %d of them on a jailbreak, "
          "helper or manual row, and %d over the test's own clashing rows"
          % (len(pcases) - n_hand, ", ".join("%s %d rows" % (p, len(r)) for _, p, r in ptabs),
             n_flagged, n_hand))
    print("  payloads.parse_note: %s" % ("%d case(s) compared with the C parser" % n_py if py_parse
                                         else "not there yet - the Python half was not compared"))
    print("  pms_restart_said: %d reason(s), the PC's %d word for word, none said as a code"
          % (n_said, len(pc_said)))
    print("  pms_plain_words: %d case(s), no code, path or half a character on a screen; %d shared "
          "sentence(s) on the house style (message_report's lint)" % (n_plain, n_style))
    print("  pms_pc_addr_ok: %d announcement(s), %d of them refused (the PS4's 24, both consoles' own "
          "ports, this console's own address, and the %d port(s) the catalogue names for a console's "
          "payload)" % (n_pcs, n_pcs_refused, len(cat_cases)))

    if consoles:
        cfail = console_compile()
        fails += cfail
    if fails:
        print("test_boot_keep_c: FAIL (%d)" % len(fails))
        return 1
    print("test_boot_keep_c: OK")
    return 0


def console_compile():
    """Both headers through the PS5 and the PS4 toolchains, into /tmp only."""
    if not shutil.which("wsl"):
        print("  consoles: SKIP - no WSL here, the console toolchains were not tried")
        return []
    work = tempfile.mkdtemp(prefix="pms-keep-tc-")
    try:
        io.open(os.path.join(work, "bare.c"), "w", encoding="utf-8", newline="\n").write(TU_BARE)
        io.open(os.path.join(work, "use.c"), "w", encoding="utf-8", newline="\n").write(TU_USE)
        script = r'''
export LD_LIBRARY_PATH="$HOME/clang18/usr/lib/llvm-18/lib:$HOME/clang18/usr/lib/x86_64-linux-gnu"
export PATH="$HOME/bin:$PATH"
for pair in "PS5:$HOME/sdk/ps5-payload-sdk/bin/prospero-clang" "PS4:$HOME/sdk/ps4-payload-sdk/bin/orbis-clang"; do
  name="${pair%%:*}"; cc="${pair#*:}"
  if [ ! -x "$cc" ]; then echo "$name: MISSING"; continue; fi
  ok=1
  for tu in bare use; do
    o="/tmp/pms-keep-$name-$tu-$$.o"
    if ! "$cc" -Wall -Wextra -Werror -I"SHARED" -c "WORK/$tu.c" -o "$o" > "/tmp/pms-keep-$$.log" 2>&1; then
      ok=0; echo "$name: FAIL $tu"; sed -n 1,30p "/tmp/pms-keep-$$.log"
    fi
    rm -f "$o"
  done
  rm -f "/tmp/pms-keep-$$.log"
  [ "$ok" = 1 ] && echo "$name: OK"
done
'''.replace("SHARED", wsl_path(SHARED)).replace("WORK", wsl_path(work))
        r = subprocess.run(["wsl", "-e", "bash", "-lc", script], capture_output=True, timeout=300)
        out = r.stdout.decode("utf-8", "replace").strip()
        fails = []
        for line in out.splitlines():
            if line.endswith(": OK"):
                print("  consoles: %s toolchain compiles both headers (-Wall -Wextra -Werror)" % line[:3])
            elif line.endswith(": MISSING"):
                print("  consoles: SKIP %s - its SDK is not in WSL" % line[:3])
            elif ": FAIL" in line:
                fails.append("console toolchain: " + line)
            else:
                print("    " + line)
        if not out:
            fails.append("console toolchain: no answer from WSL: %s"
                         % r.stderr.decode("utf-8", "replace")[:300])
        return fails
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
