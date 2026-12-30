# -*- coding: utf-8 -*-
"""Keep ps4-app/onconsole/github_lane.h honest against its source in ps5-app/onconsole/server.c.

WHAT THIS COPIES, AND WHY IT IS A COPY. Reading a project's releases and downloading one of its
files is not console-specific in any part: a TLS GET through sceHttp, a sha256, a scan for the
object bounds in a JSON document, and a cache of the answers. Both SDKs export the same sceHttp
and sceSsl entry points - verified in libSceHttp.so on each before a line of this was written -
so there is nothing for a PS4 version to do differently.

So the PS4 does not get a second implementation of it; it gets THIS one. Copied, because the PS5
file is shipping and restructuring it into a library is all downside - the same judgement
cheat_core.h and sqmini.h were made under. Copied by a script rather than by hand, because a hand
copy rots silently: the PS5 gains a fix, the PS4 keeps the bug, and nothing says so.

    python tools/ps4_sync_github_lane.py            # regenerate the copy from server.c
    python tools/ps4_sync_github_lane.py --check    # exit 1 if it has drifted (both ELF builds)

WHAT THE PS4 MUST STILL PROVIDE ITSELF, and the list is short on purpose:
    pms_dl_progress / pms_dl_cancelled / pms_dl_expected  - over its own download job record
    mkparents, ilog, json_escape, qparam, send_json       - which it has had since it was written
    json_str_after_lim, json_num_after                    - through cheat_core.h
    strcasestr_local                                      - which it has
    DL_BUF                                                - its own read/write buffer size
    pms_note / pms_note_parse                             - shared/pms_note.h, included first
If a name goes missing from that list the PS4 build fails to link, loudly, which is the point.

AND WHAT IT SWITCHES ON (CONTRACT E7.5), with nothing of its own to provide:
    PMS_HAVE_DL_EXACT         - https_download holds a file to the size its source's catalogue lists
                                (pms_dl_exact, which is copied too)

AND WHAT IT MAY PROVIDE, for asking a PC about a release before GitHub (CONTRACT E7). Each switch
is defined with what it needs, or left out with it, and then the worker asks GitHub alone:
    PMS_HAVE_COMPANION_FIRST  - with PMS_COMPANION_PLATFORM, the platform's name as a string literal
                                ("PS4"), and int pms_companion_first(char *url, size_t usz): 1 when
                                it wrote a PC's "http://<ip>:<port>" into url, 0 when there is none
    PMS_HAVE_COMPANION_FAILED - with void pms_companion_failed(const char *url)

The extractor is cheat_core.h's, imported rather than copied: it already handles a brace inside a
character literal (json_obj_end is written in terms of '{' and '}', and a naive counter truncates
it silently) and carries the comment block above each function, which is where the reasoning is.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from ps4_sync_cheat_core import defn, region                   # noqa: E402

SRC = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
DST = os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h")

# Regions are types, tables and defines - things that are not functions and so cannot be found by
# name. Each `first` is a line that appears exactly once in server.c.
REGIONS = [
    # The sceNet/sceSsl/sceHttp entry points, every one of them checked against the SDK's own
    # exports before being declared.
    # Ends at the response-header setter, which is the newest of them: the region used to stop
    # one line earlier, so the PS4 copy CALLED it and never declared it - an implicit
    # declaration, which this build makes an error.
    ("int sceNetPoolCreate(", "int sceHttpSetResponseHeaderMaxSize("),
    # The read/write buffer both transports use. A define rather than a literal because it is a
    # measurement - see the comment that travels with it.
    ("#define DL_BUF", "#define DL_BUF"),
    # The sha256 context, its constant table and the rotate macro, with the note on what the
    # digest does and does not prove.
    ("/* ---------------- SHA-256 ---", "#define PMS_ROR"),
    # How big a release document this console will read, and one asset as it needs it.
    ("#define GH_BUF_BYTES", "#define GH_BUF_BYTES"),
    ("/* One file attached to a release", "#define UP_ASSETS"),
    # The cache itself: the type, the two limits and the three file statics the worker writes.
    ("/* ---------------- what projects have released", "static pthread_mutex_t g_up_lock"),
    # ONE TLS STACK IN THIS PROCESS AT A TIME. Both primitives below build their own
    # sceNet/sceSsl/sceHttp triple and nothing used to stop two existing at once, which is the
    # measured failure "open the panel, then press Update".
    # (Two regions, not one: the extractor reads sixty lines at most, and the reasoning that
    # travels with these statics is longer than that.)
    ("/* ONE TLS STACK IN THIS PROCESS AT A TIME.", "static int g_ks_adopted"),
    ("/* DOES TLS WORK IN THIS PROCESS?", "static volatile int g_tls_state"),
]

# Dependency order: emitted as one header with no forward declarations of its own, so a function
# must come after everything it calls that is also here.
FUNCS = [
    # The one call that makes TLS work on these consoles. Dereferences nothing, deliberately.
    "pms_ssl_accept_cb",
    # The kept stack is handed from one load of the payload to the next: GoldHEN puts every load
    # in the same host process, so a stack per load would still spend the eight.
    "tls_boot_mark", "tls_note_write", "tls_note_adopt",
    # The three calls that make TLS work on these consoles - one of them is not enough on both.
    "tls_relax", "tls_verdict",
    # The stack a request runs on. With PMS_TLS_KEEP - which the PS4 defines - it is made once and
    # kept: that console's ninth stack in a process is refused, measured, and a stack per call
    # spent all eight on one opening of the Updates drawer.
    "tls_stack_open", "tls_stack_close",
    # A write that says whether the bytes landed. The PS4 had only the void-returning write_all,
    # and "the counter climbed while every write failed" is a bug this file already carries the
    # scar of.
    "write_all_checked",
    # Dotted versions compared as numbers. The PS4 had no copy of this at all, and the direct
    # lane below needs it: pkg-zone lists its newest build first TODAY, and so did GitHub's
    # /releases until it did not, which cost this project a release.
    "ver_cmp",
    # sha256
    "pms_sha256_init", "pms_sha256_block", "pms_sha256_update", "pms_sha256_final", "sha256_file",
    # which hosts this console's TLS can reach, and the two it cannot
    "host_unreachable_here",
    # what a failed step of either one says to a person (3.99.5): a sentence per step, the code in
    # the log - so both consoles' Updates drawers and Queues read the same words
    "https_fail_words",
    # the size a direct source's catalogue lists for an address (E7.5), which the download is held to
    # where the console defines PMS_HAVE_DL_EXACT. It reads the cache above and nothing else, so it
    # stands before https_download here and needs no declaration of its own.
    "pms_dl_exact",
    # the shipping GET and the shipping download - the GET with a timeout of its own for asking a PC
    # (E7), and the old entry point over it with GitHub's times
    "https_get_text_to", "https_get_text", "https_download",
    # where a JSON object ends, and one of its OWN keys - before everything that reads a document - and
    # the GET that answers a document only when all of it is here, whatever length the reply announced
    "json_obj_end", "json_whole", "https_get_json", "json_own",
    # A project that publishes somewhere other than GitHub - read from its own page, by the
    # console, because a browser cannot (no Access-Control-Allow-Origin on that host).
    "direct_version_newer", "direct_latest", "direct_key_split",
    # replacing the previous copy of a payload, without eating the one the build carries
    "dl_drop_same_stem",
    # which release this console took, written beside the file - the only way the panel can stop
    # offering an update that has already been taken, and the proof that THIS lane put a file in
    # the payload folder rather than some PC.
    "dl_note_path", "dl_take_note", "dl_taken_version",
    # ...and the whole note, parsed (3.99.5, CONTRACT B1): its sha line and who wrote it, which the
    # boot keep rule and /api/payloads read. Calls pms_note_parse, so the PS4 includes
    # shared/pms_note.h (through pms_keep.h) before this header.
    "dl_taken_note",
    # reading a release document
    "release_choose", "github_releases", "release_assets",
    # ...and the files its notes LINK to instead of attaching (PS5-ECAM keeps its builds on a
    # branch) - rewritten to raw.githubusercontent.com, which both consoles' TLS can read.
    "release_linked",
    # ...and reading its TAGS instead, for a project that publishes no releases at all. The PS4
    # needs these as much as the PS5 does: Crema, the Wii U emulator this lane was written for, is
    # a PS4 package.
    "tag_number_part", "github_tags", "tags_newest",
    # the cache and its single worker - which asks the first fresh PC before GitHub (3.99.5, E7),
    # compiled only where the console defines PMS_HAVE_COMPANION_FIRST and pms_companion_first()
    # before including this; without them it asks GitHub alone, as before. Where it also defines
    # PMS_HAVE_COMPANION_FAILED and pms_companion_failed(), a PC that does not answer sits out its
    # minute alone; without them one shared minute holds every PC back (both in HEAD below)
    "up_find", "up_slot", "up_asset_pickable", "up_ask_pc", "upstream_worker", "up_enqueue",
]

HEAD = '''/* github_lane.h - the PS4's copy of the PS5's GitHub lane.
 *
 * GENERATED by tools/ps4_sync_github_lane.py from ps5-app/onconsole/server.c. DO NOT EDIT: the
 * next sync overwrites it, and a fix made here would be a fix the PS5 never gets. Change server.c
 * and re-run the tool. Both ELF builds run it with --check, so the two cannot drift apart quietly.
 *
 * Everything in here is the same on both consoles: a TLS GET through sceHttp, a sha256, finding
 * one release's bounds and its files inside a JSON document, and a six-hour cache of the answers
 * filled by one worker thread. Both SDKs export the same entry points.
 *
 * The PS4 must define, BEFORE including this:
 *   pms_dl_progress / pms_dl_cancelled / pms_dl_expected   over its own download job
 *   DL_BUF, mkparents, ilog, json_escape, write-side helpers
 *   json_str_after_lim and json_num_after                  (cheat_core.h provides both)
 *   strcasestr_local
 *   shared/pms_note.h                                      (pms_note, pms_note_parse - dl_taken_note)
 * Anything missing is a compile or link error, which is the intended failure.
 *
 * A SWITCH WITH NOTHING BEHIND IT TO WRITE, defined before the include (CONTRACT E7.5):
 *   PMS_HAVE_DL_EXACT          https_download holds a file to the size its source's own catalogue lists
 *                              for that address - pms_dl_exact(), which is in here
 *
 * OPTIONAL, for asking a PC about a release before GitHub (CONTRACT E7). Each switch is defined
 * with what it needs, before the include, or left out with it:
 *   PMS_HAVE_COMPANION_FIRST   with PMS_COMPANION_PLATFORM, the platform's name as a string literal
 *                              ("PS4"), which up_ask_pc pastes into the PC's URL, and
 *                              int pms_companion_first(char *url, size_t usz), which answers 1 when
 *                              it wrote the PC to ask first into url, as "http://<ip>:<port>", and
 *                              0 when there is none; without them upstream_worker asks GitHub alone
 *   PMS_HAVE_COMPANION_FAILED  with void pms_companion_failed(const char *url), handed the url
 *                              pms_companion_first gave when that PC did not answer: it sits out
 *                              its minute alone; without it one shared minute holds every PC back
 * tools/check_console_net.py holds both consoles to "each switch with its own function".
 */
#pragma once
'''


def build():
    lines = io.open(SRC, encoding="utf-8", errors="replace").read().split("\n")
    out, missing = [HEAD], []

    for first, last in REGIONS:
        t = region(lines, first, last)
        if t is None:
            missing.append("region:%s" % first[:46])
        else:
            out.append(t)
            out.append("")

    for fn in FUNCS:
        t = defn(lines, fn)
        if t is None:
            missing.append(fn)
        else:
            out.append(t)
            out.append("")
        # PMS_ROR is #undef'd between the last sha256 function and sha256_file in server.c, so it
        # is re-stated here rather than carried: it is a token, not logic.
        if fn == "pms_sha256_final":
            out.append("#undef PMS_ROR")
            out.append("")

    return "\n".join(out), missing


def main():
    check = "--check" in sys.argv
    text, missing = build()
    if missing:
        print("ps4_sync_github_lane: NOT FOUND in server.c: %s" % ", ".join(missing))
        return 1
    have = io.open(DST, encoding="utf-8").read() if os.path.exists(DST) else ""
    if check:
        if have != text:
            print("ps4_sync_github_lane: github_lane.h has DRIFTED from server.c - "
                  "run tools/ps4_sync_github_lane.py")
            return 1
        print("ps4_sync_github_lane: in sync (%d functions, %d regions)"
              % (len(FUNCS), len(REGIONS)))
        return 0
    io.open(DST, "w", encoding="utf-8", newline="\n").write(text)
    print("ps4_sync_github_lane: wrote %s (%d functions, %d lines)"
          % (os.path.relpath(DST, ROOT), len(FUNCS), text.count("\n") + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
