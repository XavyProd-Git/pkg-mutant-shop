#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PERTURBED: master's list never compared -> update: master's crt1.o goes in when master knows firmwares the release lacks
# PERTURBED: the superset guard dropped -> update: the release's crt1.o stays when master drops a firmware it has
# PERTURBED: PMS-CRT.txt written to /dev/null -> update: the stamp names the release, the master commit, crt1=master and master's list
# PERTURBED: the replaced SDK removed instead of kept -> update: the SDK it replaced is kept as <sdk>.bak-<date>, as it was
# PERTURBED: --check never reads the stamp -> check: a stamped SDK is reported from its stamp
# PERTURBED: a stamp believed when crt1.o no longer matches it -> check: a stamp whose crt1.o has changed is not believed
# PERTURBED: a crt1.o that did not build carries on -> crt build fails: the installed SDK is exactly as it was
# PERTURBED: a test link that failed carries on -> test link fails: the installed SDK is exactly as it was
# PERTURBED: PMS_PS5_SDK ignored -> update: the folder PMS_PS5_SDK names is the one updated, and the default one is never touched
# PERTURBED: an unstamped crt1.o never matched to a release -> check: an unstamped crt1.o is matched to the release that shipped it
# PERTURBED: the terminal / PMS_SDK_YES guard removed -> no terminal: the update refuses and changes nothing
# PERTURBED: the clang shim not written -> update: the clang shim points at PMS_CLANG_BIN
# PERTURBED: the PS5_FW_SUPPORTED warning replaced by the all-clear -> check: warns when the SDK does not know PS5_FW_SUPPORTED
# PERTURBED: the stage folder left behind on a failure -> crt build fails: nothing is left beside the SDK
# PERTURBED: any BCD-shaped constant read as a firmware -> update: every firmware list is exactly the case labels of crt/kernel.c
# PERTURBED: git run from the folder it was started in -> check: ...compared with upstream master (from a hostile starting folder), nothing missing
# PERTURBED: latest_tag ignores where GitHub's latest page points -> web update: with no PMS_SDK_TAG it installs the release GitHub's latest page points at, not the highest tag
# PERTURBED: latest_tag takes the highest tag instead -> web update: with no PMS_SDK_TAG it installs the release GitHub's latest page points at, not the highest tag
# PERTURBED: the release zip read whole (no Range asked) -> web check: the release zips are read by ranges (206), never whole
# PERTURBED: range reads come back as zero bytes -> web check: an unstamped crt1.o is matched to its release through HTTP range reads
# PERTURBED: --check names no latest release -> web check: the latest release it names is the one GitHub's latest page points at
# PERTURBED: the release's crt1.o not kept beside master's -> update: the release's own crt1.o stays beside it as crt1.o.<tag>
# PERTURBED: the stamp's crt1_sha256 taken from the zip -> update: the stamp's crt1_sha256 is the installed crt1.o's
# PERTURBED: the temporary folder kept -> update: its temporary folder is gone afterwards
# PERTURBED: the dropped firmware not named -> drop: ...and says which firmware master dropped
# PERTURBED: the test link never run -> test link fails: the update stops, non-zero
# PERTURBED: a relative PMS_PS5_SDK read after the cd to the temporary folder -> relative: a relative PMS_PS5_SDK names the folder updated, read from the folder it was started in
# PERTURBED: a relative PMS_CLANG_BIN read after the cd to the temporary folder -> relative: a relative PMS_CLANG_BIN is the clang folder the shim names, made absolute
# PERTURBED: the old SDK not moved back when the new one cannot go in -> swap fails: the previous SDK is back at its path, exactly as it was
# PERTURBED: an unreadable release list carries on -> no tag list: the update stops, non-zero
# PERTURBED: the update's own PS5_FW_SUPPORTED line dropped -> update: says the SDK it installed knows PS5_FW_SUPPORTED
# PERTURBED: the cannot-tell line dropped -> unknown: --check on an SDK whose firmwares cannot be told says, in one line, that it cannot tell whether it knows PS5_FW_SUPPORTED
# PERTURBED: cannot tell said where there is no SDK -> unknown: ...and with no SDK at all it says there is none, and nothing about PS5_FW_SUPPORTED
# PERTURBED: the build-script scan finds nothing -> static: the scan finds a line that runs the updater, and passes comments and messages (control)
# PERTURBED: check_docs.py left out of the scan -> static: tools/check_docs.py is scanned, and a run planted beside its pattern and message is found (control)
# PERTURBED: every line of check_docs.py taken as text -> static: tools/check_docs.py is scanned, and a run planted beside its pattern and message is found (control)
# PERTURBED: check_docs.py's text lines passed in every script -> static: check_docs.py's pattern and message are text only there - the same lines in another script are found (control)
# PERTURBED: the fetch scan finds nothing -> static: the fetch scan finds a line that fetches, and passes comments and messages (control)
# PERTURBED: check_docs no longer holds the README's firmware list -> docs: check_docs refuses a README whose full firmware list stops short of PS5_FW_SUPPORTED
# PERTURBED: the README list's end no longer compared with PS5_FW_SUPPORTED -> docs: check_docs refuses a README whose full firmware list stops short of PS5_FW_SUPPORTED
# PERTURBED: the README list's own count no longer compared -> docs: check_docs refuses a README whose firmware list miscounts itself
# PERTURBED: the PS5 row's count no longer compared -> docs: check_docs refuses a README whose PS5 row miscounts the list
# PERTURBED: the README list's order no longer held -> docs: check_docs refuses a README firmware list that is not oldest first, each once
# PERTURBED: the README list's numbers no longer held -> docs: check_docs refuses a README firmware list holding something that is no firmware number
# PERTURBED: release notes no longer held to the ceiling their release shipped -> docs: check_docs refuses the note of the release that ships PS5_FW_SUPPORTED when it names another firmware
# PERTURBED: only the current version's note held -> docs: check_docs refuses an older note that names another firmware than its release shipped
# PERTURBED: SETUP.md's PS5 row no longer held -> docs: check_docs refuses a SETUP.md whose PS5 ELF row names another firmware
# PERTURBED: PS5_FW_SUPPORTED no longer held to PS5_FW_FROM's newest row -> docs: check_docs refuses a PS5_FW_SUPPORTED that PS5_FW_FROM has no row for
# PERTURBED: a newest row from any release passes -> docs: check_docs refuses a newest PS5_FW_FROM row that ships neither in this version nor the next
# PERTURBED: PS5_FW_FROM's order no longer held -> docs: check_docs refuses a PS5_FW_FROM whose rows are not oldest first
# PERTURBED: the first-setup sentence no longer held -> docs: check_docs refuses a SETUP.md that tells a first setup to reach another firmware than PS5_FW_SUPPORTED
# PERTURBED: only SETUP.md's first-setup sentence held -> docs: check_docs refuses a README that tells a first setup to reach another firmware than PS5_FW_SUPPORTED
# PERTURBED: the build gate lets every SDK through -> build gate: an SDK whose PMS-CRT.txt lists firmwares without PS5_FW_SUPPORTED stops the build before anything is compiled
# PERTURBED: the build gate's missing-stamp warning dropped -> build gate: an SDK with no PMS-CRT.txt gets one warning line, and the build goes on
# PERTURBED: the build gate believes a stamp written for another crt1.o -> build gate: a PMS-CRT.txt written for another crt1.o is not believed - one warning line, and the build goes on
# PERTURBED: the build gate believes a stamp that names no crt1.o -> build gate: a PMS-CRT.txt that names no crt1.o is not believed, also when the SDK has none - one warning line, and the build goes on
# PERTURBED: the build gate compares an empty list -> build gate: a PMS-CRT.txt that lists no firmwares gets one warning line saying so, and the build goes on
# PERTURBED: the build gate compares with no number -> build gate: with no PS5_FW_SUPPORTED to compare with, one warning line, and the build goes on
"""THE PS5 SDK UPDATER, AGAINST A STAND-IN UPSTREAM - THE BUILD THAT READS WHAT IT WROTE - AND THE DOCUMENTS
THAT NAME ITS FIRMWARE.

ps5-app/update-sdk-wsl.sh decides which crt1.o every PS5 build links: the one the latest SDK release
shipped, or one it builds from upstream master when master knows firmwares the release does not (the
latest release, v0.50, stopped at 14.22; a PS5 on 14.42 started nothing built from it). It records what
it did in PMS-CRT.txt inside the SDK, and --check reports from that file - never from crt1.o, whose
switch the compiler folds into ranges so that most firmwares are not in it as a number.

WHAT IS HELD:
  update    master's crt1.o goes in only when master knows more and drops nothing; it is built by the
            SDK's crt Makefile with LLVM_CONFIG = the SDK's clang shim; the release's own crt1.o stays
            beside it; the stamp records release, master commit, crt1.o and its sha256 and the firmware
            lists (exactly the `case` labels - a BCD-shaped constant elsewhere is no firmware); the SDK
            it replaces is kept as <sdk>.bak-<date>; PMS_PS5_SDK is the folder it works on and the
            default one is never touched, also when it is given relative to the folder the updater was
            started in (PMS_CLANG_BIN too); a failed crt build, a failed test link or a release whose
            crt/kernel.c cannot be read stops it with the installed SDK exactly as it was and nothing
            left beside it, and when the new SDK cannot be moved into place the old one goes back; with
            no terminal it refuses unless PMS_SDK_YES=1; a first install works; it says whether the SDK
            it installed knows PS5_FW_SUPPORTED.
  check     a stamped SDK is reported from the stamp and compared with master, and nothing changes; a
            stamp whose crt1.o was replaced is not believed; an unstamped crt1.o is matched to the
            release that shipped it (by the zip's directory) and reported by that tag's source; it says
            when the SDK does not know companion/server.py's PS5_FW_SUPPORTED, and that it cannot tell
            when the SDK's list cannot be read (nothing of the kind when there is no SDK).
  build     ps5-app/onconsole/build-wsl.sh reads PMS-CRT.txt before it compiles anything: a stamp listing
            firmwares without PS5_FW_SUPPORTED stops it in one sentence naming the updater; no stamp, a
            stamp written for another crt1.o, one that names no crt1.o (also over an SDK that has none), one
            that lists no firmwares, or no PS5_FW_SUPPORTED to compare with is one warning line saying
            which, and the build goes on; a stamp listing it goes on saying nothing.
  web       what only happens against GitHub itself: with no PMS_SDK_TAG the release installed is the
            one GitHub's "latest" page redirects to (here an older tag than the highest, as a newer tag
            can be a release not called latest yet), and --check names it; an unstamped crt1.o is
            matched by reading each release zip's directory through HTTP ranges, never the whole zip.
  static    no build script runs the updater (an SDK changes only when a person runs it) - check_docs.py
            included, where exactly its pattern line and its message line are text - and the PS5 build
            fetches nothing.
  docs      tools/check_docs.py itself, run on a copy of the tree: it passes the tree as it is, and it
            refuses a copy whose README firmware list stops short of PS5_FW_SUPPORTED, miscounts, is out
            of order or holds a non-number; whose release note names another firmware than its release
            shipped (the note of the release that first ships PS5_FW_SUPPORTED, and an older one); whose
            SETUP.md PS5 row names another firmware; whose PS5_FW_SUPPORTED has no PS5_FW_FROM row, or
            whose newest row ships in neither this version nor the next, or whose rows are out of order;
            whose README or SETUP.md tells a first setup to run the updater to reach another firmware.
  self      the "# PERTURBED:" lines above name exactly the perturbation rows.

HOW. The upstream is three git repositories, release zips and raw files made in a temporary folder. They
are served as file:// URLs, and for the web cases by a small HTTP server inside WSL on 127.0.0.1 and a
port the system picks (it redirects "latest" and the downloads as GitHub does, answers ranges with 206
and logs every request; it lives for one run of the updater). Master knows more / the same / drops one;
the compiler wrapper in the zip and the crt Makefile are stand-ins that write what they were asked. The
updater itself runs, unchanged, in WSL's bash with an empty environment. So does the PS5 build script, in a
folder laid out like the repository with whole bundles, over a home whose ~/sdk/ps5-payload-sdk is a
stand-in: its compiler notes that it was called and fails, so every run ends at the build's first compile
(a stand-in companion/server.py names 14.40, not 14.42, so a gate that names its own number is caught). The
updater cases that fail on purpose do it with a stand-in `mv` early on PATH, or a raw folder that holds
nothing. The docs cases copy what
check_docs reads into the temporary folder (the version stamp targets as stand-ins) and run the copied
check_docs.py - as it is, or broken by a perturbation. Nothing reaches the network or a console, nothing
outside the temporary folder is written, and the real SDK is not read.
The static and docs parts need nothing; the rest needs WSL with git, make, curl and python3 (skipped,
and said, without it).

    python tools/test_update_sdk.py              # everything (about a minute)
    python tools/test_update_sdk.py --perturb    # break a copy of the updater, the PS5 build or check_docs
                                                 # once per PERTURBED line; each named check must go red
                                                 # (minutes)
    python tools/test_update_sdk.py --keep       # keep the temporary folder
"""
import hashlib
import io
import json
import os
import posixpath
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, "ps5-app", "update-sdk-wsl.sh")
CHECK_DOCS = os.path.join(HERE, "check_docs.py")
SERVER_PY = os.path.join(ROOT, "companion", "server.py")
sys.path.insert(0, HERE)

import check_docs                                              # noqa: E402

FW_OLD = ["1.00", "13.60"]                                     # release v9.98
FW_REL = ["1.00", "13.60", "14.00", "14.22"]                   # release v9.99
FW_MORE = FW_REL + ["14.23", "14.40", "14.42"]                 # master that knows more
FW_DROP = ["1.00", "13.60", "14.22", "14.42"]                  # master that drops 14.00 and adds 14.42
SUPPORTED = "14.42"                                            # the stand-in companion/server.py's promise

# (name, [(kernel list, tag or None)], master list)
UPSTREAMS = (
    ("more", [(FW_OLD, "v9.98"), (FW_REL, "v9.99"), (FW_MORE, None)]),
    ("same", [(FW_REL, "v9.99"), (FW_REL, None)]),
    ("drop", [(FW_REL, "v9.99"), (FW_DROP, None)]),
)
# The release the stand-in GitHub calls latest. GitHub's "latest" is the newest RELEASE, not the highest
# tag: "more"'s points at v9.98 while v9.99 exists, so a lookup that takes the highest tag is caught.
WEB_LATEST = {"more": "v9.98", "same": "v9.99", "drop": "v9.99"}

PROSPERO_CLANG = r'''#!/usr/bin/env bash
# stand-in for the SDK's compiler wrapper: writes the -o file, or fails when the test asks it to
out=""
while [ $# -gt 0 ]; do
  if [ "$1" = "-o" ]; then out="$2"; shift; fi
  shift
done
if [ -n "${PMS_TEST_LINK_FAIL:-}" ]; then echo "ld.lld: error: undefined symbol: stand-in" >&2; exit 1; fi
[ -z "$out" ] || echo linked > "$out"
'''
# The crt Makefile: crt1.o says who built it and which clang the SDK's shim named. A failing build
# writes half a file first, as a real one can.
CRT_MAKEFILE = ("include ../Makefile.inc\n"
                "crt1.o:\n"
                "\t@if [ -n \"$$PMS_TEST_CRT_FAIL\" ]; then echo half > $@; "
                "echo 'crt: error: stand-in failure' >&2; exit 1; fi\n"
                "\t@echo \"built-by-master $$($(LLVM_CONFIG) --bindir)\" > $@\n"
                "clean:\n"
                "\trm -f crt1.o\n")
MAKEFILE_INC = "LLVM_CONFIG ?= no-llvm-config-given\n"
# A stand-in `mv`, early on PATH: the rename that puts the new SDK in place fails (a full or locked folder),
# after the old SDK was moved aside; every other rename is the real one.
MV_FAILS = r'''#!/bin/bash
case "$1" in
  */.pms-sdk-stage-*) echo "mv: cannot move '$1' to '$2': stand-in failure" >&2; exit 1 ;;
esac
exec /bin/mv "$@"
'''

# THE STAND-IN GITHUB, for the web cases. Run inside WSL (python3 -I) for one run of the updater.
WEB_SERVER = r'''# Stand-in for github.com and raw.githubusercontent.com, written by tools/test_update_sdk.py. It
# listens on 127.0.0.1, on a port the system picks, for one run of the updater, and logs every request.
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import urllib.parse

ROOT, PORTFILE, LOG, LATEST_FILE, LIFE = sys.argv[1:6]
ROOT = os.path.realpath(ROOT)
with open(LATEST_FILE) as f:
    LATEST = json.load(f)
LOCK = threading.Lock()


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *args):
        pass

    def answer(self, status, body=b"", headers=()):
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        sent = 0
        if self.command != "HEAD":
            self.wfile.write(body)
            sent = len(body)
        with LOCK:
            with open(LOG, "a") as f:
                f.write(json.dumps({"m": self.command, "p": self.path, "range": self.headers.get("Range"),
                                    "st": status, "n": sent}) + "\n")

    def file(self, parts):
        p = os.path.realpath(os.path.join(ROOT, *parts))
        if not p.startswith(ROOT + os.sep) or not os.path.isfile(p):
            return self.answer(404, b"not found\n")
        with open(p, "rb") as f:
            data = f.read()
        size, rng = len(data), self.headers.get("Range")
        if not rng:
            return self.answer(200, data, [("Accept-Ranges", "bytes")])
        m = re.match(r"^bytes=([0-9]*)-([0-9]*)$", rng.strip())
        a, b = 1, 0
        if m and m.group(1):
            a, b = int(m.group(1)), (int(m.group(2)) if m.group(2) else size - 1)
        elif m and m.group(2):
            a, b = max(0, size - int(m.group(2))), size - 1
        b = min(b, size - 1)
        if a > b:
            return self.answer(416, b"", [("Content-Range", "bytes */%d" % size)])
        return self.answer(206, data[a:b + 1], [("Content-Range", "bytes %d-%d/%d" % (a, b, size)),
                                                 ("Accept-Ranges", "bytes")])

    def do_GET(self):
        parts = [x for x in urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).split("/") if x]
        here = "http://127.0.0.1:%d" % self.server.server_address[1]
        if len(parts) == 4 and parts[0] == "web" and parts[2:] == ["releases", "latest"]:
            # GitHub answers .../releases/latest with a redirect to the page of the release it calls latest
            if parts[1] not in LATEST:
                return self.answer(404, b"no release\n")
            return self.answer(302, b"", [("Location", "%s/web/%s/releases/tag/%s"
                                           % (here, parts[1], LATEST[parts[1]]))])
        if len(parts) == 6 and parts[0] == "web" and parts[2:4] == ["releases", "download"]:
            # ...and sends a release's file from another address
            return self.answer(302, b"", [("Location", "%s/objects/%s" % (here, "/".join(parts[1:])))])
        if len(parts) == 6 and parts[0] == "objects":
            return self.file(["web"] + parts[1:])
        if len(parts) >= 3 and parts[0] == "raw":
            return self.file(parts)
        return self.answer(404, b"not found\n")

    do_HEAD = do_GET


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


srv = Server(("127.0.0.1", 0), Handler)
if srv.server_address[1] == 8710:            # the app's own port - never that one
    sys.exit("the system offered port 8710")
with open(PORTFILE + ".tmp", "w") as f:
    f.write("%d\n" % srv.server_address[1])
os.rename(PORTFILE + ".tmp", PORTFILE)
threading.Timer(float(LIFE), os._exit, [0]).start()        # it never outlives the test that started it
srv.serve_forever()
'''


def bcd(fw):
    a, b = fw.split(".")
    return "0x%d%s0000" % (int(a), b)


def kernel_c(fws):
    """Upstream's crt/kernel.c in miniature: the switch, plus BCD-shaped numbers that are not cases."""
    cases = "".join("  case %s:\n" % bcd(f) for f in fws)
    return ("/* stand-in for upstream's crt/kernel.c */\n"
            "#define PMS_DECOY 0x13370000\n"
            "int __kernel_init(void) {\n"
            "  if(kernel_get_fw_version() < 0x7000000) {\n    return -1;\n  }\n"
            "  switch(kernel_get_fw_version() & 0xffff0000) {\n"
            + cases +
            "    break;\n  default:\n    return -78;\n  }\n  return 0;\n}\n")


def wsl_path(p):
    p = os.path.abspath(p)
    return "/mnt/%s%s" % (p[0].lower(), p[2:].replace("\\", "/"))


def file_url(wp):
    return "file://" + urllib.parse.quote(wp, safe="/")


def wsl(cmd, timeout=300):
    r = subprocess.run(["wsl", "-e", "bash", "-c", cmd], stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def put(path, text, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, mode, encoding=None if "b" in mode else "utf-8", newline=None if "b" in mode else "\n") as f:
        f.write(text)


def tree(p):
    """{relative path: sha256 or "dir"} - what a folder holds, to say it did not change."""
    out = {}
    if not os.path.isdir(p):
        return out
    for root, dirs, files in os.walk(p):
        for d in dirs:
            out[os.path.relpath(os.path.join(root, d), p)] = "dir"
        for f in files:
            fp = os.path.join(root, f)
            with open(fp, "rb") as h:
                out[os.path.relpath(fp, p)] = hashlib.sha256(h.read()).hexdigest()
    return out


def stamp(sdk):
    p = os.path.join(sdk, "PMS-CRT.txt")
    if not os.path.isfile(p):
        return {}
    d = {}
    for line in io.open(p, encoding="utf-8"):
        if "=" in line and not line.startswith("#"):
            k, v = line.rstrip("\n").split("=", 1)
            d[k] = v
    return d


def text(p):
    try:
        return io.open(p, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        return ""


# ------------------------------------------------------------------------------------------------
# THE STAND-IN UPSTREAM
# ------------------------------------------------------------------------------------------------
def release_zip(path, tag):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("ps5-payload-sdk/bin/prospero-clang", PROSPERO_CLANG)
        z.writestr("ps5-payload-sdk/bin/clang", "#!/bin/sh\nexit 0\n")
        z.writestr("ps5-payload-sdk/target/lib/crt1.o", "release-crt %s\n" % tag)
        z.writestr("ps5-payload-sdk/target/include/ps5/kernel.h", "int kernel_get_fw_version(void);\n")
        z.writestr("ps5-payload-sdk/toolchain/prospero.mk", "# stand-in\n")
        # bulk, as a real SDK has (9 MB): reading only the zip's directory has to show in the bytes served
        z.writestr("ps5-payload-sdk/target/lib/libpms-bulk.a", os.urandom(256 * 1024), zipfile.ZIP_STORED)


def build_upstreams(fx):
    """fx/up/<name> (git), fx/web/<name>/releases/download/<tag>/<zip>, fx/raw/<name>/<ref>/crt/kernel.c,
    and the stand-in GitHub that serves fx/web and fx/raw (fx/web-server.py, fx/web-latest.json)."""
    heads = {}
    put(os.path.join(fx, "web-server.py"), WEB_SERVER)
    put(os.path.join(fx, "web-latest.json"), json.dumps(WEB_LATEST))
    for name, steps in UPSTREAMS:
        src = os.path.join(fx, "src", name)
        put(os.path.join(src, "Makefile.inc"), MAKEFILE_INC)
        put(os.path.join(src, "crt_Makefile"), CRT_MAKEFILE)
        lines = ["set -e", "U=%s" % shlex.quote(wsl_path(os.path.join(fx, "up", name))),
                 "S=%s" % shlex.quote(wsl_path(src)), 'mkdir -p "$U/crt"', 'cd "$U"',
                 "git -c init.defaultBranch=master init -q",
                 'cp "$S/Makefile.inc" Makefile.inc', 'cp "$S/crt_Makefile" crt/Makefile']
        for i, (fws, tag) in enumerate(steps):
            put(os.path.join(src, "k%d.c" % i), kernel_c(fws))
            lines += ['cp "$S/k%d.c" crt/kernel.c' % i, 'echo "step %d" > README.md' % i, "git add -A",
                      "git -c user.name=t -c user.email=t@example.invalid commit -q -m 'step %d'" % i]
            if tag:
                lines.append("git tag %s" % tag)
                put(os.path.join(fx, "raw", name, tag, "crt", "kernel.c"), kernel_c(fws))
                release_zip(os.path.join(fx, "web", name, "releases", "download", tag, "ps5-payload-sdk.zip"), tag)
        lines.append("git rev-parse HEAD")
        rc, out = wsl("\n".join(lines))
        head = out.strip().splitlines()[-1] if out.strip() else ""
        if rc != 0 or not re.match(r"^[0-9a-f]{40}$", head):
            raise SystemExit("could not build the stand-in upstream %s:\n%s" % (name, out))
        heads[name] = head
        put(os.path.join(fx, "raw", name, head, "crt", "kernel.c"), kernel_c(steps[-1][0]))
    return heads


class Lab(object):
    """One copy of the updater (as it is, or perturbed) with its own home, temporary folder, clang
    folder and cases, over the shared stand-in upstream."""

    def __init__(self, base, fx, heads, script_text, label):
        self.dir = os.path.join(base, "lab-" + label)
        self.fx, self.heads, self.n, self.webs, self.weblog = fx, heads, 0, 0, ""
        self.script = os.path.join(self.dir, "repo", "ps5-app", "update-sdk-wsl.sh")
        put(self.script, script_text)
        put(os.path.join(self.dir, "repo", "companion", "server.py"),
            '# stand-in\nVERSION = "9.9.9"\nPS5_FW_SUPPORTED = "%s"\n' % SUPPORTED)
        put(os.path.join(self.dir, "clangbin", "clang"), "#!/bin/sh\nexit 0\n")
        os.makedirs(os.path.join(self.dir, "home"), exist_ok=True)
        os.makedirs(os.path.join(self.dir, "tmp"), exist_ok=True)
        # THE FOLDER IT IS STARTED FROM IS HOSTILE: a git worktree made on Windows (its .git file names a
        # C:/ path WSL's git cannot follow - every `git ls-remote` died there) and a zipfile.py that
        # Python would import from the current folder.
        put(os.path.join(self.dir, "cwd", ".git"), "gitdir: C:/no/such/repository/.git/worktrees/x\n")
        put(os.path.join(self.dir, "cwd", "zipfile.py"), "raise SystemExit('the zipfile.py of the starting folder ran')\n")

    def case(self, name):
        self.n += 1
        d = os.path.join(self.dir, "case%02d-%s" % (self.n, name))
        os.makedirs(d)
        return d

    def run(self, upstream, sdk, args=(), env=None, yes=True, web=False):
        """Run the updater. web=False: file:// URLs and PMS_SDK_TAG=v9.99. web=True: no PMS_SDK_TAG, and
        github.com / raw.githubusercontent.com are the stand-in server, started for this run only."""
        w = wsl_path(self.dir)
        e = {"HOME": w + "/home", "PATH": "/usr/local/bin:/usr/bin:/bin", "TMPDIR": w + "/tmp",
             "LANG": "C.UTF-8", "PMS_PS5_SDK": wsl_path(sdk), "PMS_CLANG_BIN": w + "/clangbin",
             "PMS_SDK_REPO": file_url(wsl_path(os.path.join(self.fx, "up", upstream)))}
        if not web:
            e.update({"PMS_SDK_TAG": "v9.99",
                      "PMS_SDK_GITHUB": file_url(wsl_path(os.path.join(self.fx, "web", upstream))),
                      "PMS_SDK_RAW": file_url(wsl_path(os.path.join(self.fx, "raw", upstream)))})
        if yes:
            e["PMS_SDK_YES"] = "1"
        e.update(env or {})
        assigns = " ".join("%s=%s" % (k, shlex.quote(v)) for k, v in sorted(e.items()))
        if web:                       # the port is known once the server listens: bash fills it in
            assigns += (' PMS_SDK_GITHUB="http://127.0.0.1:$PORT/web/%s" PMS_SDK_RAW="http://127.0.0.1:$PORT/raw/%s"'
                        % (upstream, upstream))
        updater = "cd %s && env -i %s bash %s %s" % (
            shlex.quote(w + "/cwd"), assigns, shlex.quote(wsl_path(self.script)), " ".join(args))
        if not web:
            return wsl(updater)
        self.webs += 1
        wd = os.path.join(self.dir, "web%02d" % self.webs)
        os.makedirs(wd)
        self.weblog = os.path.join(wd, "requests.jsonl")

        def q(p):
            return shlex.quote(wsl_path(p))
        port, log = q(os.path.join(wd, "port")), q(os.path.join(wd, "server.out"))
        return wsl("\n".join([
            "python3 -I %s %s %s %s %s 900 </dev/null >%s 2>&1 &" % (
                q(os.path.join(self.fx, "web-server.py")), q(self.fx), port, q(self.weblog),
                q(os.path.join(self.fx, "web-latest.json")), log),
            "SRV=$!",
            "for i in $(seq 1 200); do [ -s %s ] && break; sleep 0.05; done" % port,
            'PORT="$(cat %s 2>/dev/null)"' % port,
            'if [ -z "$PORT" ]; then kill "$SRV" 2>/dev/null; echo "the stand-in web server did not start:"; '
            'cat %s; exit 97; fi' % log,
            "(%s)" % updater,
            "rc=$?",
            'kill "$SRV" 2>/dev/null; wait "$SRV" 2>/dev/null',
            'exit "$rc"']))

    def web_requests(self):
        """[{m, p, range, st, n}] - what the stand-in server was asked in the last web run."""
        out = []
        try:
            for line in io.open(self.weblog, encoding="utf-8"):
                if line.strip():
                    out.append(json.loads(line))
        except (OSError, ValueError):
            pass
        return out

    def old_sdk(self, sdk):
        put(os.path.join(sdk, "README-old.txt"), "the SDK that was there before\n")
        put(os.path.join(sdk, "target", "lib", "crt1.o"), "old-crt\n")


# ------------------------------------------------------------------------------------------------
# THE CASES - each returns [(check, ok, detail)]
# ------------------------------------------------------------------------------------------------
def beside(sdk):
    """What sits next to the SDK folder, other than it."""
    par = os.path.dirname(sdk)
    return sorted(n for n in os.listdir(par) if n != os.path.basename(sdk)) if os.path.isdir(par) else []


def case_more(lab):
    res = []
    d = lab.case("more")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    lab.old_sdk(sdk)
    old = tree(sdk)
    rc, out = lab.run("more", sdk)
    st = stamp(sdk)
    crt = text(os.path.join(sdk, "target", "lib", "crt1.o"))
    clangbin = wsl_path(os.path.join(lab.dir, "clangbin"))
    res.append(("update: exits 0", rc == 0, out[-600:]))
    res.append(("update: master's crt1.o goes in when master knows firmwares the release lacks",
                crt.startswith("built-by-master"), "crt1.o holds %r" % crt[:80]))
    res.append(("update: master's crt1.o is built by the crt Makefile with LLVM_CONFIG = the SDK's clang shim",
                crt.strip() == "built-by-master " + clangbin, "crt1.o holds %r" % crt[:120]))
    res.append(("update: the release's own crt1.o stays beside it as crt1.o.<tag>",
                text(os.path.join(sdk, "target", "lib", "crt1.o.v9.99")) == "release-crt v9.99\n",
                "crt1.o.v9.99: %r" % text(os.path.join(sdk, "target", "lib", "crt1.o.v9.99"))[:60]))
    want = {"release": "v9.99", "crt1": "master", "master_commit": lab.heads["more"],
            "firmwares": " ".join(FW_MORE), "master_firmwares": " ".join(FW_MORE),
            "release_firmwares": " ".join(FW_REL)}
    res.append(("update: the stamp names the release, the master commit, crt1=master and master's list",
                all(st.get(k) == v for k, v in want.items()),
                "stamp %r" % {k: st.get(k) for k in want}))
    res.append(("update: every firmware list is exactly the case labels of crt/kernel.c",
                st.get("firmwares") == " ".join(FW_MORE) and st.get("release_firmwares") == " ".join(FW_REL)
                and "13.37" not in " ".join(st.values()) and "7.00" not in st.get("firmwares", ""),
                "firmwares=%r release_firmwares=%r" % (st.get("firmwares"), st.get("release_firmwares"))))
    res.append(("update: the stamp's crt1_sha256 is the installed crt1.o's",
                bool(st) and st.get("crt1_sha256") == hashlib.sha256(crt.encode()).hexdigest(),
                "%s" % st.get("crt1_sha256")))
    baks = [n for n in beside(sdk) if n.startswith("ps5-payload-sdk.bak-")]
    res.append(("update: the SDK it replaced is kept as <sdk>.bak-<date>, as it was",
                len(baks) == 1 and tree(os.path.join(os.path.dirname(sdk), baks[0])) == old,
                "beside the SDK: %s" % beside(sdk)))
    res.append(("update: nothing is left beside the SDK but its backup",
                beside(sdk) == baks, "beside the SDK: %s" % beside(sdk)))
    shim = text(os.path.join(sdk, "bin", "prospero-llvm-config"))
    res.append(("update: the clang shim points at PMS_CLANG_BIN",
                ('--bindir) echo "%s";;' % clangbin) in shim, shim[:200]))
    res.append(("update: the folder PMS_PS5_SDK names is the one updated, and the default one is never touched",
                not os.path.exists(os.path.join(lab.dir, "home", "sdk")) and st.get("release") == "v9.99",
                "home holds %s" % os.listdir(os.path.join(lab.dir, "home"))))
    res.append(("update: its temporary folder is gone afterwards",
                os.listdir(os.path.join(lab.dir, "tmp")) == [], "tmp holds %s" % os.listdir(os.path.join(lab.dir, "tmp"))))
    res.append(("update: says the SDK it installed knows PS5_FW_SUPPORTED",
                ("PS5_FW_SUPPORTED in companion/server.py is %s - this SDK knows it" % SUPPORTED) in out, out[-300:]))

    # --check on what the update made
    before = tree(os.path.dirname(sdk))
    rc, out = lab.run("more", sdk, ["--check"])
    res.append(("check: a stamped SDK is reported from its stamp",
                rc == 0 and "crt1.o built from upstream master" in out
                and ("it knows these %d firmwares" % len(FW_MORE)) in out and "highest: 14.42" in out,
                out[-700:]))
    res.append(("check: ...compared with upstream master (from a hostile starting folder), nothing missing",
                "nothing missing" in out and "MISSING" not in out, out[-400:]))
    res.append(("check: says the SDK knows PS5_FW_SUPPORTED",
                ("PS5_FW_SUPPORTED in companion/server.py is %s - this SDK knows it" % SUPPORTED) in out, out[-300:]))
    res.append(("check: changes nothing", tree(os.path.dirname(sdk)) == before, ""))

    # a stamp whose crt1.o was replaced afterwards
    put(os.path.join(sdk, "target", "lib", "crt1.o"), "rebuilt-by-hand\n")
    rc, out = lab.run("more", sdk, ["--check"])
    res.append(("check: a stamp whose crt1.o has changed is not believed",
                "has changed since it was written" in out and "highest: 14.42" not in out, out[-700:]))
    return res


def case_same(lab):
    d = lab.case("same")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    lab.old_sdk(sdk)
    rc, out = lab.run("same", sdk)
    st = stamp(sdk)
    crt = text(os.path.join(sdk, "target", "lib", "crt1.o"))
    return [
        ("same: exits 0", rc == 0, out[-600:]),
        ("same: the release's crt1.o stays when master knows nothing more, and nothing is built",
         crt == "release-crt v9.99\n" and not os.path.exists(os.path.join(sdk, "target", "lib", "crt1.o.v9.99")),
         "crt1.o holds %r" % crt[:60]),
        ("same: the stamp says crt1=release with the release's list",
         st.get("crt1") == "release" and st.get("firmwares") == " ".join(FW_REL), "stamp %r" % st),
    ]


def case_drop(lab):
    d = lab.case("drop")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    lab.old_sdk(sdk)
    rc, out = lab.run("drop", sdk)
    st = stamp(sdk)
    crt = text(os.path.join(sdk, "target", "lib", "crt1.o"))
    return [
        ("drop: exits 0", rc == 0, out[-600:]),
        ("update: the release's crt1.o stays when master drops a firmware it has",
         crt == "release-crt v9.99\n" and st.get("crt1") == "release" and st.get("firmwares") == " ".join(FW_REL),
         "crt1.o holds %r, stamp crt1=%r" % (crt[:60], st.get("crt1"))),
        ("drop: ...and says which firmware master dropped", "no longer lists 14.00" in out, out[-400:]),
    ]


def case_unstamped(lab):
    d = lab.case("unstamped")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    put(os.path.join(sdk, "target", "lib", "crt1.o"), "release-crt v9.98\n")
    before = tree(os.path.dirname(sdk))
    rc, out = lab.run("more", sdk, ["--check"])
    return [
        ("check: an unstamped crt1.o is matched to the release that shipped it",
         rc == 0 and "release v9.98 shipped" in out, out[-900:]),
        ("check: ...and reported by that tag's source",
         ("it knows these %d firmwares" % len(FW_OLD)) in out and "highest: 13.60" in out, out[-700:]),
        ("check: ...with what upstream master has that it lacks",
         "MISSING vs upstream master: 14.00 14.22 14.23 14.40 14.42" in out, out[-500:]),
        ("check: warns when the SDK does not know PS5_FW_SUPPORTED",
         ("WARNING: PS5_FW_SUPPORTED in companion/server.py is %s and this SDK does not know" % SUPPORTED) in out,
         out[-400:]),
        ("check: an unstamped SDK is not changed", tree(os.path.dirname(sdk)) == before, ""),
    ]


def case_failure(lab, label, upstream, env, said=""):
    d = lab.case(label)
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    lab.old_sdk(sdk)
    old = tree(sdk)
    rc, out = lab.run(upstream, sdk, env=env)
    res = [
        ("%s: the update stops, non-zero" % label, rc != 0 and "ABORT" in out, "rc %d: %s" % (rc, out[-500:])),
        ("%s: the installed SDK is exactly as it was" % label, tree(sdk) == old, ""),
        ("%s: nothing is left beside the SDK" % label, beside(sdk) == [], "beside the SDK: %s" % beside(sdk)),
    ]
    if said:
        res.append(("%s: ...and says why" % label, said in out, "wanted %r in: %s" % (said, out[-500:])))
    return res


def case_crtfail(lab):
    return case_failure(lab, "crt build fails", "more", {"PMS_TEST_CRT_FAIL": "1"})


def case_linkfail(lab):
    return case_failure(lab, "test link fails", "same", {"PMS_TEST_LINK_FAIL": "1"})


def case_norel(lab):
    """The release's own crt/kernel.c cannot be read (raw files from a folder that holds nothing)."""
    return case_failure(lab, "no tag list", "more",
                        {"PMS_SDK_RAW": file_url(wsl_path(os.path.join(lab.dir, "no-raw-files")))},
                        said="could not read the firmware list of v9.99 (crt/kernel.c) - nothing was changed")


def case_relative(lab):
    """PMS_PS5_SDK and PMS_CLANG_BIN given relative to the folder it is started from (the Lab's cwd)."""
    d = lab.case("relative")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    lab.old_sdk(sdk)
    old = tree(sdk)
    cwd = os.path.join(lab.dir, "cwd")
    env = {"PMS_PS5_SDK": os.path.relpath(sdk, cwd).replace(os.sep, "/"),
           "PMS_CLANG_BIN": os.path.relpath(os.path.join(lab.dir, "clangbin"), cwd).replace(os.sep, "/")}
    rc, out = lab.run("more", sdk, env=env)
    st = stamp(sdk)
    baks = [n for n in beside(sdk) if n.startswith("ps5-payload-sdk.bak-")]
    tmp = os.listdir(os.path.join(lab.dir, "tmp"))
    m = re.search(r'--bindir\) echo "([^"]*)";;', text(os.path.join(sdk, "bin", "prospero-llvm-config")))
    bindir = m.group(1) if m else ""
    rc2, out2 = lab.run("more", sdk, ["--check"], env=env)
    return [
        ("relative: a relative PMS_PS5_SDK names the folder updated, read from the folder it was started in",
         rc == 0 and st.get("release") == "v9.99" and st.get("crt1") == "master" and len(baks) == 1
         and tree(os.path.join(os.path.dirname(sdk), baks[0])) == old and tmp == [],
         "rc %d, stamp release=%r, beside the SDK %s, tmp holds %s: %s" % (rc, st.get("release"), beside(sdk), tmp,
                                                                          out[-400:])),
        ("relative: a relative PMS_CLANG_BIN is the clang folder the shim names, made absolute",
         bindir.startswith("/") and posixpath.normpath(bindir) == wsl_path(os.path.join(lab.dir, "clangbin")),
         "the shim's --bindir is %r" % bindir),
        ("relative: --check reads the SDK a relative PMS_PS5_SDK names",
         rc2 == 0 and "crt1.o built from upstream master" in out2 and "there is none" not in out2, out2[-500:]),
    ]


def case_swapfail(lab):
    """The last step fails - the new SDK cannot be moved into place after the old one was moved aside."""
    d = lab.case("swap fails")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    lab.old_sdk(sdk)
    old = tree(sdk)
    put(os.path.join(d, "bin", "mv"), MV_FAILS)
    rc, out = lab.run("same", sdk, env={"PATH": wsl_path(os.path.join(d, "bin")) + ":/usr/local/bin:/usr/bin:/bin"})
    return [
        ("swap fails: the update stops, non-zero, saying the previous SDK is back",
         rc != 0 and "stand-in failure" in out and "the previous one is back where it was" in out,
         "rc %d: %s" % (rc, out[-500:])),
        ("swap fails: the previous SDK is back at its path, exactly as it was", tree(sdk) == old,
         "beside the SDK: %s" % beside(sdk)),
        ("swap fails: nothing is left beside the SDK", beside(sdk) == [], "beside the SDK: %s" % beside(sdk)),
    ]


def case_unknown(lab):
    """--check on an SDK whose firmwares cannot be told (no stamp, a crt1.o no release shipped), and on none."""
    d = lab.case("unknown")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    put(os.path.join(sdk, "target", "lib", "crt1.o"), "built-by-hand\n")
    rc, out = lab.run("more", sdk, ["--check"])
    rc2, out2 = lab.run("more", os.path.join(d, "none", "ps5-payload-sdk"), ["--check"])
    cannot = ("cannot tell whether this SDK knows %s (PS5_FW_SUPPORTED in companion/server.py) - running this script "
              "without --check writes PMS-CRT.txt" % SUPPORTED)
    return [
        ("unknown: --check on an SDK whose firmwares cannot be told says, in one line, that it cannot tell whether "
         "it knows PS5_FW_SUPPORTED",
         rc == 0 and "cannot be read from it" in out and out.count(cannot) == 1
         and "this SDK knows it" not in out and "WARNING" not in out, out[-700:]),
        ("unknown: ...and with no SDK at all it says there is none, and nothing about PS5_FW_SUPPORTED",
         rc2 == 0 and "there is none" in out2 and "PS5_FW_SUPPORTED" not in out2, out2[-500:]),
    ]


def case_fresh(lab):
    d = lab.case("fresh")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    rc, out = lab.run("same", sdk)
    return [("first install: an SDK goes in where there was none, with no backup",
             rc == 0 and stamp(sdk).get("release") == "v9.99" and beside(sdk) == [],
             "rc %d, beside %s: %s" % (rc, beside(sdk), out[-400:]))]


def case_noterminal(lab):
    d = lab.case("noterminal")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    lab.old_sdk(sdk)
    old = tree(os.path.dirname(sdk))
    rc, out = lab.run("same", sdk, yes=False)
    return [("no terminal: the update refuses and changes nothing",
             rc != 0 and "a person starts it" in out and tree(os.path.dirname(sdk)) == old,
             "rc %d: %s" % (rc, out[-400:]))]


def case_latest(lab):
    """Over HTTP with no PMS_SDK_TAG: the release installed is the one the latest page redirects to."""
    d = lab.case("latest")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    lab.old_sdk(sdk)
    rc, out = lab.run("more", sdk, web=True)
    log = lab.web_requests()
    st = stamp(sdk)
    asked = [r for r in log if r["m"] == "HEAD" and r["p"] == "/web/more/releases/latest" and r["st"] == 302]
    return [("web update: with no PMS_SDK_TAG it installs the release GitHub's latest page points at, not the highest tag",
             rc == 0 and bool(asked) and st.get("release") == WEB_LATEST["more"]
             and st.get("release_firmwares") == " ".join(FW_OLD),
             "rc %d, stamp release=%r release_firmwares=%r, the latest page asked %d time(s): %s"
             % (rc, st.get("release"), st.get("release_firmwares"), len(asked), out[-500:]))]


def case_unstamped_web(lab):
    """Over HTTP: an unstamped crt1.o is matched by reading the release zips' directories in ranges."""
    d = lab.case("unstamped-web")
    sdk = os.path.join(d, "sdk", "ps5-payload-sdk")
    put(os.path.join(sdk, "target", "lib", "crt1.o"), "release-crt v9.98\n")
    rc, out = lab.run("more", sdk, ["--check"], web=True)
    log = lab.web_requests()
    zips = [r for r in log if r["m"] == "GET" and r["p"].startswith("/objects/")]
    served = {}
    for r in zips:
        served[r["p"]] = served.get(r["p"], 0) + r["n"]
    whole = {p: os.path.getsize(os.path.join(lab.fx, "web", *p.split("/")[2:])) for p in served}
    return [
        ("web check: an unstamped crt1.o is matched to its release through HTTP range reads",
         rc == 0 and "release v9.98 shipped" in out and ("it knows these %d firmwares" % len(FW_OLD)) in out,
         out[-700:]),
        ("web check: the release zips are read by ranges (206), never whole",
         len(served) == 2 and all(r["range"] and r["st"] == 206 for r in zips)
         and all(served[p] * 8 < whole[p] for p in served),
         "bytes served %r of %r; requests %r" % (served, whole, zips[:6])),
        ("web check: the latest release it names is the one GitHub's latest page points at",
         ("latest release: %s, highest %s" % (WEB_LATEST["more"], FW_OLD[-1])) in out, out[-300:]),
    ]


CASES = {"more": case_more, "same": case_same, "drop": case_drop, "unstamped": case_unstamped,
         "crtfail": case_crtfail, "linkfail": case_linkfail, "fresh": case_fresh,
         "noterminal": case_noterminal, "latest": case_latest, "unstamped-web": case_unstamped_web,
         "norel": case_norel, "relative": case_relative, "swapfail": case_swapfail, "unknown": case_unknown}


# ------------------------------------------------------------------------------------------------
# THE PS5 BUILD'S SDK GATE: ps5-app/onconsole/build-wsl.sh itself, over stand-in SDKs
# ------------------------------------------------------------------------------------------------
BUILD = os.path.join(ROOT, "ps5-app", "onconsole", "build-wsl.sh")
GATE_FW = "14.40"                                   # the stand-in PS5_FW_SUPPORTED: not 14.42, on purpose
GATE_KNOWS = "1.00 13.60 14.00 14.22 14.23 14.40"   # a stamp that lists it
GATE_SHORT = "1.00 13.60 14.00 14.22"               # ...and one that stops short of it
# The SDK's compiler: notes that it was called and fails, so every run ends at the build's first compile.
GATE_CLANG = '#!/usr/bin/env bash\necho "compiled $*" >> "$HOME/compiled.log"\nexit 1\n'
GATE_CRT = "crt1.o of the stand-in SDK\n"


class BuildGate(object):
    """ps5-app/onconsole/build-wsl.sh (as it is, or perturbed) in a folder laid out like the repository, run by
    WSL's bash with an empty environment and a home whose ~/sdk/ps5-payload-sdk is a stand-in."""

    def __init__(self, base, script_text, label):
        self.dir = os.path.join(base, "gate-" + label)
        self.script_text, self.n = script_text, 0

    def run(self, name, listed=None, crt_sha=None, server=True, crt=True):
        """(rc, output, what the compiler was asked) for one build. listed: the firmwares PMS-CRT.txt lists (None:
        no PMS-CRT.txt; "": an empty firmwares= line); crt_sha: the crt1_sha256 it names (None: the stand-in
        crt1.o's; "": no crt1_sha256 line); server: whether companion/server.py is there to name
        PS5_FW_SUPPORTED; crt: whether the SDK has a crt1.o."""
        self.n += 1
        d = os.path.join(self.dir, "%02d-%s" % (self.n, name))
        onc = os.path.join(d, "repo", "ps5-app", "onconsole")
        put(os.path.join(onc, "build-wsl.sh"), self.script_text)
        for b in ("web_bundle.h", "cheat_bundle.h"):         # whole, so the build makes neither before it compiles
            put(os.path.join(onc, b), "/* stand-in */\n#endif\n")
        if server:
            put(os.path.join(d, "repo", "companion", "server.py"),
                '# stand-in\nVERSION = "9.9.9"\nPS5_FW_SUPPORTED = "%s"\n' % GATE_FW)
        sdk = os.path.join(d, "home", "sdk", "ps5-payload-sdk")
        put(os.path.join(sdk, "bin", "prospero-clang"), GATE_CLANG)
        if crt:
            put(os.path.join(sdk, "target", "lib", "crt1.o"), GATE_CRT)
        if listed is not None:
            sha = hashlib.sha256(GATE_CRT.encode()).hexdigest() if crt_sha is None else crt_sha
            put(os.path.join(sdk, "PMS-CRT.txt"), "# stand-in\nrelease=v9.99\ncrt1=master\n%sfirmwares=%s\n"
                % ("crt1_sha256=%s\n" % sha if sha else "", listed))
        rc, out = wsl("cd %s && env -i HOME=%s PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 bash %s" % (
            shlex.quote(wsl_path(d)), shlex.quote(wsl_path(os.path.join(d, "home"))),
            shlex.quote(wsl_path(os.path.join(onc, "build-wsl.sh")))))
        return rc, out, text(os.path.join(d, "home", "compiled.log"))


def warnings(out):
    return [ln for ln in out.splitlines() if ln.startswith("WARNING")]


def gcase_knows(g):
    rc, out, comp = g.run("knows", GATE_KNOWS)
    return [("build gate: an SDK whose PMS-CRT.txt lists PS5_FW_SUPPORTED goes on to the first compile, saying nothing",
             bool(comp) and not warnings(out) and "ABORT: the PS5 SDK" not in out,
             "rc %d, compiled %r: %s" % (rc, comp[:80], out[-500:]))]


def gcase_lacks(g):
    rc, out, comp = g.run("lacks", GATE_SHORT)
    said = [ln for ln in out.splitlines() if ln.strip()]
    return [
        ("build gate: an SDK whose PMS-CRT.txt lists firmwares without PS5_FW_SUPPORTED stops the build before "
         "anything is compiled", rc != 0 and not comp, "rc %d, compiled %r: %s" % (rc, comp[:80], out[-500:])),
        ("build gate: ...in one sentence naming the firmware, where the SDK stops and bash ps5-app/update-sdk-wsl.sh",
         len(said) == 1 and said[0].startswith("ABORT:") and GATE_FW in said[0] and GATE_SHORT.split()[-1] in said[0]
         and "bash ps5-app/update-sdk-wsl.sh " in said[0] and "--check" not in said[0], "%r" % said),
    ]


def gcase_nostamp(g):
    rc, out, comp = g.run("no stamp")
    w = warnings(out)
    return [("build gate: an SDK with no PMS-CRT.txt gets one warning line, and the build goes on",
             len(w) == 1 and "PMS-CRT.txt" in w[0] and GATE_FW in w[0] and bool(comp),
             "compiled %r: %s" % (comp[:80], out[-500:]))]


def gcase_stale(g):
    rc, out, comp = g.run("stale stamp", GATE_KNOWS, crt_sha="0" * 64)
    w = warnings(out)
    return [("build gate: a PMS-CRT.txt written for another crt1.o is not believed - one warning line, and the build "
             "goes on", len(w) == 1 and "does not describe its crt1.o" in w[0] and bool(comp),
             "compiled %r: %s" % (comp[:80], out[-500:]))]


def gcase_nosha(g):
    # A stamp that names no crt1.o, over an SDK that has none: the two empty "sha256"s are no match. The list
    # stops short, so a stamp believed here would stop the build instead of warning.
    rc, out, comp = g.run("no sha no crt1", GATE_SHORT, crt_sha="", crt=False)
    w = warnings(out)
    return [("build gate: a PMS-CRT.txt that names no crt1.o is not believed, also when the SDK has none - one "
             "warning line, and the build goes on",
             len(w) == 1 and "does not describe its crt1.o" in w[0] and bool(comp) and "ABORT: the PS5 SDK" not in out,
             "compiled %r: %s" % (comp[:80], out[-500:]))]


def gcase_empty(g):
    # Its crt1.o is the one it names, and it lists nothing: no comparison, so no stop, and the warning says so
    # (not that the stamp is stale).
    rc, out, comp = g.run("empty list", "")
    w = warnings(out)
    return [("build gate: a PMS-CRT.txt that lists no firmwares gets one warning line saying so, and the build "
             "goes on", len(w) == 1 and "lists no firmwares" in w[0] and bool(comp) and "ABORT: the PS5 SDK" not in out,
             "compiled %r: %s" % (comp[:80], out[-500:]))]


def gcase_nofw(g):
    rc, out, comp = g.run("no number", GATE_SHORT, server=False)
    w = warnings(out)
    return [("build gate: with no PS5_FW_SUPPORTED to compare with, one warning line, and the build goes on",
             len(w) == 1 and "names no PS5_FW_SUPPORTED" in w[0] and bool(comp),
             "compiled %r: %s" % (comp[:80], out[-500:]))]


GATE_CASES = {"knows": gcase_knows, "lacks": gcase_lacks, "nostamp": gcase_nostamp, "stale": gcase_stale,
              "nosha": gcase_nosha, "empty": gcase_empty, "nofw": gcase_nofw}


def gate_checks(gate, only=None):
    res = []
    for name, fn in GATE_CASES.items():
        if only is None or name in only:
            res += fn(gate)
    return res


# ------------------------------------------------------------------------------------------------
# STATIC
# ------------------------------------------------------------------------------------------------
SCAN_EXT = (".sh", ".py", ".cmd", ".bat", ".ps1", ".spec", ".mk")
NOT_SCANNED = ("ps5-app/update-sdk-wsl.sh", "tools/test_update_sdk.py")
# check_docs.py holds the documents' first-setup sentence, so two of its lines name the updater: the pattern and
# the message (release.py and ready_check run check_docs.py, so it is scanned like every other script). Exactly
# these two lines, in that one file, are text - any other line of it that names the updater is still found, and
# the same lines in another script are too. A change to either line has to be made here as well.
NAMED_AS_TEXT = {"tools/check_docs.py": (
    r'TOOLCHAIN_RE = re.compile(r"run\s+`bash ps5-app/update-sdk-wsl\.sh`\s+once\s+after\s+(?:that|the)\s+first\s+setup"',
    '"%s says to run bash ps5-app/update-sdk-wsl.sh once after the first setup to reach PS5_FW_SUPPORTED" % _name,')}
_TEXT_LINE = re.compile(r"^(?:echo|printf|say|die|warn|print\(|log\(|@?echo)\b")
_COMMENT = ("#", "::", "rem ", "REM ", "//", "* ")


def runs_updater(rel, body, as_text=None):
    """[the lines of one file that RUN the updater] - a comment or a message naming it is no run, and neither is
    a line NAMED_AS_TEXT lists for that file (as_text: other lines instead, for a perturbation)."""
    as_text = NAMED_AS_TEXT.get(rel, ()) if as_text is None else as_text
    hits = []
    for n, line in enumerate(body.splitlines(), 1):
        if "update-sdk-wsl" not in line:
            continue
        s = line.strip()
        if s.startswith(_COMMENT) or _TEXT_LINE.match(s) or s in as_text:
            continue
        hits.append("%s:%d: %s" % (rel, n, s[:140]))
    return hits


def build_scripts(skip=None):
    """{repo-relative path: text} of every tracked script but those in skip (NOT_SCANNED)."""
    skip = NOT_SCANNED if skip is None else skip
    r = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True)
    names = r.stdout.splitlines() if r.returncode == 0 else []
    out = {}
    for rel in names:
        base = rel.rsplit("/", 1)[-1]
        if rel in skip or not (rel.endswith(SCAN_EXT) or base == "Makefile"):
            continue
        out[rel] = text(os.path.join(ROOT, rel.replace("/", os.sep)))
    return out


# The PS5 build: build-wsl.sh and the installer build it runs. Its SDK gate reads what is installed - the
# SDK changes only when a person runs the updater, and nothing is fetched on the way to an ELF.
NO_FETCH = ("ps5-app/onconsole/build-wsl.sh", "ps5-app/onconsole/build-installer-wsl.sh")
_FETCH = re.compile(r"\b(?:curl|wget)\b|\bgit\s+(?:clone|fetch|pull|ls-remote)\b")


def fetches(rel, body):
    """[the lines of one script that FETCH something] - a comment or a message naming curl is no fetch."""
    hits = []
    for n, line in enumerate(body.splitlines(), 1):
        s = line.strip()
        if not _FETCH.search(s) or s.startswith(_COMMENT) or _TEXT_LINE.match(s):
            continue
        hits.append("%s:%d: %s" % (rel, n, s[:140]))
    return hits


def static_checks(scan=None, fetch=None, skip=None):
    scan = runs_updater if scan is None else scan
    fetch = fetches if fetch is None else fetch
    res = []
    files = build_scripts(skip)
    hits = [h for rel, body in sorted(files.items()) for h in scan(rel, body)]
    res.append(("static: no build script runs the updater - an SDK changes only when a person runs it",
                bool(files) and not hits, "; ".join(hits) or "%d scripts read" % len(files)))
    ctl = ("set -e\n# bash ps5-app/update-sdk-wsl.sh --check\necho \"run: bash ps5-app/update-sdk-wsl.sh\"\n"
           "PMS_SDK_YES=1 bash \"$HERE/../update-sdk-wsl.sh\"\n")
    got = scan("ps5-app/onconsole/build-wsl.sh", ctl)
    res.append(("static: the scan finds a line that runs the updater, and passes comments and messages (control)",
                len(got) == 1 and got[0].startswith("ps5-app/onconsole/build-wsl.sh:4:"), "%r" % got))
    # check_docs.py as the scan read it, with a run planted at the top of main(): found, beside the two lines it
    # takes as text there.
    cd_rel, run = "tools/check_docs.py", 'subprocess.run(["bash", "ps5-app/update-sdk-wsl.sh"])'
    cd_body = files.get(cd_rel, "")
    planted = cd_body.replace("\ndef main():\n", "\ndef main():\n    %s\n" % run, 1)
    got = scan(cd_rel, planted)
    res.append(("static: tools/check_docs.py is scanned, and a run planted beside its pattern and message is found "
                "(control)", planted != cd_body and len(got) == 1 and got[0].endswith(run),
                "%r" % (got if cd_body else "check_docs.py is not among the scripts scanned")))
    named = NAMED_AS_TEXT[cd_rel]
    got = scan("tools/release.py", "".join("    %s\n" % ln for ln in named))
    res.append(("static: check_docs.py's pattern and message are text only there - the same lines in another script "
                "are found (control)", len(got) == len(named), "%r" % got))
    bodies = dict((rel, text(os.path.join(ROOT, *rel.split("/")))) for rel in NO_FETCH)
    hits = [h for rel, body in sorted(bodies.items()) for h in fetch(rel, body)]
    res.append(("static: the PS5 build fetches nothing - its SDK gate reads only what is installed",
                all(bodies.values()) and not hits, "; ".join(hits) or "unread: %s" % [r for r, b in bodies.items() if not b]))
    ctl = ("set -e\n# curl is never run here\necho \"fetch it with curl -L yourself\"\n"
           "curl -fsSL -o \"$HOME/sdk.zip\" https://example.invalid/ps5-payload-sdk.zip\n")
    got = fetch("ps5-app/onconsole/build-wsl.sh", ctl)
    res.append(("static: the fetch scan finds a line that fetches, and passes comments and messages (control)",
                len(got) == 1 and got[0].startswith("ps5-app/onconsole/build-wsl.sh:4:"), "%r" % got))
    return res


# ------------------------------------------------------------------------------------------------
# DOCS: tools/check_docs.py itself, on copies of what it reads
# ------------------------------------------------------------------------------------------------
DOCS_COPY = ("README.md", "SETUP.md", "CHANGELOG.md", "companion/server.py", "docs/FEATURES.md",
             "tools/stamp_version.py", "tools/release.py")
# check_docs runs stamp_version, which needs its targets; their content is not what is checked here.
STAMP_STANDINS = {"ps5-app/onconsole/server.c": '#define SHOP_VERSION "0.0.0"\n',
                  "ps4-app/onconsole/server_ps4.c": '#define SHOP_VERSION "0.0.0"\n',
                  "web/index.html": 'var APP_VERSION="0.0.0";\n',
                  "ps5-app/homebrew.js": '{"version": "0.0.0"}\n'}
NOTE_FW = re.compile(r"PS5 — firmware up to [0-9]+\.[0-9]+")


def vkey(v):
    return tuple(int(x) for x in v.split("."))


def edit(path, fn):
    """Rewrite a file through fn; True when that changed it."""
    s = io.open(path, encoding="utf-8", newline="").read()
    t = fn(s)
    io.open(path, "w", encoding="utf-8", newline="").write(t)
    return t != s


class Docs(object):
    """Copies of what tools/check_docs.py reads, each with check_docs.py as given (as it is, or perturbed)."""

    def __init__(self, base, cd_text, label):
        self.dir = os.path.join(base, "docs-" + label)
        self.cd_text, self.n = cd_text, 0
        src = text(SERVER_PY)
        m = re.search(r'^VERSION\s*=\s*"([^"]+)"', src, re.M)
        self.ver = m.group(1) if m else "0.0.0"
        m = re.search(r'^PS5_FW_SUPPORTED\s*=\s*"([^"]+)"', src, re.M)
        self.fw = m.group(1) if m else ""
        rows = check_docs.PS5_FW_FROM
        self.first = rows[-1][0]                                  # the release that ships PS5_FW_SUPPORTED
        self.prev = rows[-2][1] if len(rows) > 1 else "1.00"     # the ceiling before it

    def copy(self, name):
        self.n += 1
        d = os.path.join(self.dir, "%02d-%s" % (self.n, name))
        for rel in DOCS_COPY:
            dst = os.path.join(d, *rel.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, *rel.split("/")), dst)
        shutil.copytree(os.path.join(ROOT, "docs", "release-notes"), os.path.join(d, "docs", "release-notes"))
        for rel, body in STAMP_STANDINS.items():
            put(os.path.join(d, *rel.split("/")), body)
        with io.open(os.path.join(d, "tools", "check_docs.py"), "w", encoding="utf-8", newline="") as f:
            f.write(self.cd_text)
        return d

    def run(self, d, stamp_first=False):
        """check_docs on copy d (after stamp_version, as a build does, when asked) -> (rc, output)."""
        env = dict((k, v) for k, v in os.environ.items() if not k.upper().startswith("PMS_"))
        env.update(PMS_TEST_MODE="1", PYTHONIOENCODING="utf-8")
        out = ""
        for tool in (["stamp_version.py"] if stamp_first else []) + ["check_docs.py"]:
            r = subprocess.run([sys.executable, os.path.join(d, "tools", tool)], cwd=d, env=env,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            out += r.stdout + r.stderr
        return r.returncode, out

    def note(self, d, ver):
        return os.path.join(d, "docs", "release-notes", "v%s.md" % ver)

    def bump(self, d, say):
        """In copy d: VERSION moves to the release that ships PS5_FW_SUPPORTED if it is not there yet (with
        a CHANGELOG entry and a note copied from the current one, as a release is written); that release's
        note then says `say`. Returns the note's file name."""
        target = self.ver
        if vkey(self.ver) < vkey(self.first):
            target = self.first
            edit(os.path.join(d, "companion", "server.py"),
                 lambda s: re.sub(r'^VERSION = "[^"]+"', 'VERSION = "%s"' % target, s, count=1, flags=re.M))
            edit(os.path.join(d, "CHANGELOG.md"), lambda s: s + "\n## [%s] - stand-in\n\n- stand-in\n" % target)
            shutil.copyfile(self.note(d, self.ver), self.note(d, target))
        edit(self.note(d, target), lambda s: NOTE_FW.sub("PS5 — firmware up to " + say, s))
        return "v%s.md" % target


def refused(docs, name, check, change, wanted, stamp_first=False):
    """check_docs on a copy that change(d) broke must refuse it, saying `wanted`."""
    d = docs.copy(name)
    why = change(d)
    if why:
        return [(check, False, "the copy could not be broken: %s" % why)]
    rc, out = docs.run(d, stamp_first)
    return [(check, rc != 0 and wanted in out, "rc %d, wanted %r in: %s" % (rc, wanted, out[-700:]))]


def readme_change(fn, what):
    def change(d):
        return "" if edit(os.path.join(d, "README.md"), fn) else what
    return change


def dcase_tree(docs):
    d = docs.copy("as-is")
    rc, out = docs.run(d)
    return [("docs: check_docs passes a copy of this tree", rc == 0, out[-700:])]


def dcase_list_short(docs):
    pat = r"\n[^\n]*%s\n```" % re.escape(docs.fw)
    return refused(docs, "list-short",
                   "docs: check_docs refuses a README whose full firmware list stops short of PS5_FW_SUPPORTED",
                   readme_change(lambda s: re.sub(pat, "\n```", s, count=1), "no list row ending at %s" % docs.fw),
                   "not at PS5_FW_SUPPORTED %s" % docs.fw)


def dcase_list_count(docs):
    return refused(docs, "list-count", "docs: check_docs refuses a README whose firmware list miscounts itself",
                   readme_change(lambda s: re.sub(r"supports</b> \((\d+)\)", "supports</b> (1)", s, count=1),
                                 "no count beside the list"),
                   "firmware list says (1) and holds")


def dcase_row_count(docs):
    return refused(docs, "row-count", "docs: check_docs refuses a README whose PS5 row miscounts the list",
                   readme_change(lambda s: re.sub(r"(\d+) firmwares are supported", "1 firmwares are supported", s,
                                                  count=1), "no count in the PS5 row"),
                   "PS5 row says 1 firmwares")


def dcase_list_order(docs):
    return refused(docs, "list-order",
                   "docs: check_docs refuses a README firmware list that is not oldest first, each once",
                   readme_change(lambda s: s.replace("\n1.00 1.01 ", "\n1.01 1.00 ", 1), "no list starting 1.00 1.01"),
                   "is not oldest first, each once")


def dcase_list_number(docs):
    return refused(docs, "list-number",
                   "docs: check_docs refuses a README firmware list holding something that is no firmware number",
                   readme_change(lambda s: s.replace("\n1.00 1.01 ", "\n1.00 1.0x ", 1), "no list starting 1.00 1.01"),
                   "holds something that is not a firmware number")


def dcase_note(docs):
    res = []
    d = docs.copy("note-old-ceiling")
    name = docs.bump(d, docs.prev)
    rc, out = docs.run(d, stamp_first=True)
    res.append(("docs: check_docs refuses the note of the release that ships PS5_FW_SUPPORTED when it names another firmware",
                rc != 0 and ("%s names the PS5 firmware its release shipped, firmware up to %s" % (name, docs.fw))
                in out, "rc %d: %s" % (rc, out[-700:])))
    d = docs.copy("note-new-ceiling")
    docs.bump(d, docs.fw)
    rc, out = docs.run(d, stamp_first=True)
    res.append(("docs: ...and passes it when it names PS5_FW_SUPPORTED (control)", rc == 0, "rc %d: %s" % (rc, out[-700:])))
    return res


def dcase_old_note(docs):
    older = sorted((vkey(f[1:-3]), f[1:-3]) for f in os.listdir(os.path.join(ROOT, "docs", "release-notes"))
                   if re.match(r"^v[0-9]+\.[0-9]+\.[0-9]+\.md$", f) and vkey(f[1:-3]) < vkey(docs.ver)
                   and check_docs.ceiling_of(f[1:-3]) not in (None, docs.fw))
    ver = older[-1][1] if older else ""

    def change(d):
        if not ver:
            return "no note older than %s of another ceiling" % docs.ver
        return "" if edit(docs.note(d, ver), lambda s: NOTE_FW.sub("PS5 — firmware up to " + docs.fw, s)) \
            else "v%s.md names no PS5 firmware" % ver
    return refused(docs, "old-note",
                   "docs: check_docs refuses an older note that names another firmware than its release shipped",
                   change, "v%s.md names the PS5 firmware its release shipped" % ver)


def dcase_setup(docs):
    def change(d):
        return "" if edit(os.path.join(d, "SETUP.md"), lambda s: re.sub(
            r"(\| `PKG-MUTANT-SHOP\.elf` \|[^|\n]*firmware up to )[0-9]+\.[0-9]+",
            lambda m: m.group(1) + docs.prev, s, count=1)) else "no PS5 ELF row naming a firmware"
    return refused(docs, "setup", "docs: check_docs refuses a SETUP.md whose PS5 ELF row names another firmware",
                   change, "SETUP.md's PS5 ELF row says firmware up to PS5_FW_SUPPORTED")


def dcase_raise(docs):
    def change(d):
        return "" if edit(os.path.join(d, "companion", "server.py"), lambda s: re.sub(
            r'^PS5_FW_SUPPORTED = "[^"]+"', 'PS5_FW_SUPPORTED = "99.99"', s, count=1, flags=re.M)) \
            else "no PS5_FW_SUPPORTED"
    return refused(docs, "raise", "docs: check_docs refuses a PS5_FW_SUPPORTED that PS5_FW_FROM has no row for",
                   change, "the newest row of PS5_FW_FROM")


def dcase_far(docs):
    row = check_docs.PS5_FW_FROM[-1]
    old, new = '("%s", "%s"),' % row, '("9.9.9", "%s"),' % row[1]

    def change(d):
        p = os.path.join(d, "tools", "check_docs.py")
        s = io.open(p, encoding="utf-8", newline="").read()
        if s.count(old) != 1:
            return "PS5_FW_FROM's newest row is not written %s in check_docs.py" % old
        io.open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
        return ""
    return refused(docs, "far",
                   "docs: check_docs refuses a newest PS5_FW_FROM row that ships neither in this version nor the next",
                   change, "neither this version")


def dcase_from_order(docs):
    rows = check_docs.PS5_FW_FROM
    a, b = ['    ("%s", "%s"),\n' % r for r in rows[:2]] if len(rows) > 1 else ("", "")

    def change(d):
        p = os.path.join(d, "tools", "check_docs.py")
        s = io.open(p, encoding="utf-8", newline="").read()
        if not a or s.count(a + b) != 1:
            return "PS5_FW_FROM's first two rows are not written %r in check_docs.py" % (a + b)
        io.open(p, "w", encoding="utf-8", newline="").write(s.replace(a + b, b + a))
        return ""
    return refused(docs, "from-order", "docs: check_docs refuses a PS5_FW_FROM whose rows are not oldest first",
                   change, "PS5_FW_FROM in tools/check_docs.py is not a list of releases, oldest first, each once")


def toolchain_case(doc, check):
    """A copy whose `doc` tells a first setup to run the updater to reach the ceiling before PS5_FW_SUPPORTED."""
    def fn(docs):
        def change(d):
            return "" if edit(os.path.join(d, doc), lambda s: check_docs.TOOLCHAIN_RE.sub(
                lambda m: m.group(0)[:m.start(1) - m.start(0)] + docs.prev, s)) else "%s has no first-setup sentence" % doc
        return refused(docs, "toolchain-" + doc.split(".")[0].lower(), check, change,
                       "%s says to run bash ps5-app/update-sdk-wsl.sh once after the first setup to reach "
                       "PS5_FW_SUPPORTED - it says %s" % (doc, docs.prev))
    return fn


DOCS_CASES = {"tree": dcase_tree, "list-short": dcase_list_short, "list-count": dcase_list_count,
              "row-count": dcase_row_count, "list-order": dcase_list_order, "list-number": dcase_list_number,
              "note": dcase_note, "old-note": dcase_old_note, "setup": dcase_setup, "raise": dcase_raise,
              "far": dcase_far, "from-order": dcase_from_order,
              "toolchain-readme": toolchain_case(
                  "README.md", "docs: check_docs refuses a README that tells a first setup to reach another firmware "
                  "than PS5_FW_SUPPORTED"),
              "toolchain-setup": toolchain_case(
                  "SETUP.md", "docs: check_docs refuses a SETUP.md that tells a first setup to reach another firmware "
                  "than PS5_FW_SUPPORTED")}


def docs_checks(docs, only=None):
    res = []
    for name, fn in DOCS_CASES.items():
        if only is None or name in only:
            res += fn(docs)
    return res


# ------------------------------------------------------------------------------------------------
# PERTURBATIONS: (label, old text in the updater, new text, cases to run, the check that must go red)
# ------------------------------------------------------------------------------------------------
PERTURBATIONS = (
    ("master's list never compared",
     'if [ -n "$added" ] && [ -z "$dropped" ]; then', "if false; then", ["more"],
     "update: master's crt1.o goes in when master knows firmwares the release lacks"),
    ("the superset guard dropped",
     'if [ -n "$added" ] && [ -z "$dropped" ]; then', 'if [ -n "$added" ]; then', ["drop"],
     "update: the release's crt1.o stays when master drops a firmware it has"),
    ("PMS-CRT.txt written to /dev/null",
     '} > "$new/$STAMP_NAME" || die', "} > /dev/null || die", ["more"],
     "update: the stamp names the release, the master commit, crt1=master and master's list"),
    ("the replaced SDK removed instead of kept",
     'mv "$SDK" "$bak" || die', 'rm -rf "$SDK" || die', ["more"],
     "update: the SDK it replaced is kept as <sdk>.bak-<date>, as it was"),
    ("--check never reads the stamp",
     'elif [ -f "$st" ] && [ "$(stamp_get "$st" crt1_sha256)" = "$(sha256 "$crt")" ]; then', "elif false; then",
     ["more"], "check: a stamped SDK is reported from its stamp"),
    ("a stamp believed when crt1.o no longer matches it",
     ' && [ "$(stamp_get "$st" crt1_sha256)" = "$(sha256 "$crt")" ]; then', "; then", ["more"],
     "check: a stamp whose crt1.o has changed is not believed"),
    ("a crt1.o that did not build carries on",
     'die "crt1.o did not build from master - nothing was changed"',
     'say "crt1.o did not build from master - nothing was changed"', ["crtfail"],
     "crt build fails: the installed SDK is exactly as it was"),
    ("a test link that failed carries on",
     'die "a test program does not link against the new SDK - nothing was changed"; }',
     'say "a test program does not link against the new SDK - nothing was changed"; }', ["linkfail"],
     "test link fails: the installed SDK is exactly as it was"),
    ("PMS_PS5_SDK ignored",
     'SDK="${PMS_PS5_SDK:-$HOME/sdk/ps5-payload-sdk}"', 'SDK="$HOME/sdk/ps5-payload-sdk"', ["more"],
     "update: the folder PMS_PS5_SDK names is the one updated, and the default one is never touched"),
    ("an unstamped crt1.o never matched to a release",
     'if tag="$(release_of_crt "$crt")"; then', "if false; then", ["unstamped"],
     "check: an unstamped crt1.o is matched to the release that shipped it"),
    ("the terminal / PMS_SDK_YES guard removed",
     'if [ ! -t 0 ] && [ "${PMS_SDK_YES:-}" != "1" ]; then', "if false; then", ["noterminal"],
     "no terminal: the update refuses and changes nothing"),
    ("the clang shim not written",
     'write_shim "$new" || die', 'true || die', ["more"],
     "update: the clang shim points at PMS_CLANG_BIN"),
    ("the PS5_FW_SUPPORTED warning replaced by the all-clear",
     'say "WARNING: PS5_FW_SUPPORTED in companion/server.py is $sup and this SDK does not know $sup -"',
     'say "PS5_FW_SUPPORTED in companion/server.py is $sup - this SDK knows it."', ["unstamped"],
     "check: warns when the SDK does not know PS5_FW_SUPPORTED"),
    ("the stage folder left behind on a failure",
     'cleanup() { rm -rf "$WORK"; if [ -n "$STAGE" ]; then rm -rf "$STAGE"; fi; }',
     'cleanup() { rm -rf "$WORK"; }', ["crtfail"],
     "crt build fails: nothing is left beside the SDK"),
    ("any BCD-shaped constant read as a firmware",
     "grep -oiE 'case[[:space:]]+0x[0-9a-f]{7,8}[[:space:]]*:' \"$1\"", "grep -oiE '0x[0-9a-f]{7,8}' \"$1\"",
     ["more"], "update: every firmware list is exactly the case labels of crt/kernel.c"),
    ("git run from the folder it was started in",
     'cd "$WORK" || { echo "ABORT: no temporary folder" >&2; exit 1; }', ":", ["more"],
     "check: ...compared with upstream master (from a hostile starting folder), nothing missing"),
    ("latest_tag ignores where GitHub's latest page points",
     r'''*/releases/tag/?*) printf '%s\n' "${loc##*/releases/tag/}" ;;''', "*/releases/tag/?*) return 1 ;;",
     ["latest"],
     "web update: with no PMS_SDK_TAG it installs the release GitHub's latest page points at, not the highest tag"),
    ("latest_tag takes the highest tag instead",
     r'''printf '%s\n' "${loc##*/releases/tag/}"''',
     r'''git ls-remote --tags --refs "$REPO" 2>/dev/null | sed 's#.*refs/tags/##' | sort -V | tail -n 1''',
     ["latest"],
     "web update: with no PMS_SDK_TAG it installs the release GitHub's latest page points at, not the highest tag"),
    ("the release zip read whole (no Range asked)",
     'headers=dict(UA, Range="bytes=0-0")', "headers=dict(UA)", ["unstamped-web"],
     "web check: the release zips are read by ranges (206), never whole"),
    ("range reads come back as zero bytes",
     "out = urllib.request.urlopen(req, timeout=40).read()", r'out = b"\0" * (end - self.pos)', ["unstamped-web"],
     "web check: an unstamped crt1.o is matched to its release through HTTP range reads"),
    ("--check names no latest release",
     r'''if [ -n "$ll" ]; then say "latest release: $lt, highest $(printf '%s\n' "$ll" | tail -n 1)"; fi''', ":",
     ["unstamped-web"], "web check: the latest release it names is the one GitHub's latest page points at"),
    ("the release's crt1.o not kept beside master's",
     'cp -p "$new/target/lib/crt1.o" "$new/target/lib/crt1.o.$tag" || die', "true || die", ["more"],
     "update: the release's own crt1.o stays beside it as crt1.o.<tag>"),
    ("the stamp's crt1_sha256 taken from the zip",
     'say "crt1_sha256=$csha"', 'say "crt1_sha256=$zsha"', ["more"],
     "update: the stamp's crt1_sha256 is the installed crt1.o's"),
    ("the temporary folder kept",
     'cleanup() { rm -rf "$WORK"; if', "cleanup() { : ; if", ["more"],
     "update: its temporary folder is gone afterwards"),
    ("the dropped firmware not named",
     '''say "[update] upstream master no longer lists $dropped - $tag's own crt1.o stays"''',
     '''say "[update] $tag's own crt1.o stays"''', ["drop"],
     "drop: ...and says which firmware master dropped"),
    ("the test link never run",
     'if [ -x "$BIN/clang" ]; then\n    smoke "$new"', 'if false; then\n    smoke "$new"', ["linkfail"],
     "test link fails: the update stops, non-zero"),
    ("a relative PMS_PS5_SDK read after the cd to the temporary folder",
     'case "$SDK" in /*) ;; *) SDK="$PWD/$SDK" ;; esac', ":", ["relative"],
     "relative: a relative PMS_PS5_SDK names the folder updated, read from the folder it was started in"),
    ("a relative PMS_CLANG_BIN read after the cd to the temporary folder",
     'case "$BIN" in /*) ;; *) BIN="$PWD/$BIN" ;; esac', ":", ["relative"],
     "relative: a relative PMS_CLANG_BIN is the clang folder the shim names, made absolute"),
    ("the old SDK not moved back when the new one cannot go in",
     'if [ -n "$bak" ]; then mv "$bak" "$SDK"; fi', ":", ["swapfail"],
     "swap fails: the previous SDK is back at its path, exactly as it was"),
    ("an unreadable release list carries on",
     '[ -n "$rel" ] || die "could not read the firmware list of $tag (crt/kernel.c) - nothing was changed"', ":",
     ["norel"], "no tag list: the update stops, non-zero"),
    ("the update's own PS5_FW_SUPPORTED line dropped",
     '  show_list "$knows"\n  promise "$knows"', '  show_list "$knows"\n  :', ["more"],
     "update: says the SDK it installed knows PS5_FW_SUPPORTED"),
    ("the cannot-tell line dropped",
     'say "cannot tell whether this SDK knows $sup', ': "cannot tell whether this SDK knows $sup', ["unknown"],
     "unknown: --check on an SDK whose firmwares cannot be told says, in one line, that it cannot tell whether "
     "it knows PS5_FW_SUPPORTED"),
    ("cannot tell said where there is no SDK",
     'if [ -f "$SDK/target/lib/crt1.o" ]; then\n      say "cannot tell', 'if true; then\n      say "cannot tell',
     ["unknown"], "unknown: ...and with no SDK at all it says there is none, and nothing about PS5_FW_SUPPORTED"),
)
STATIC_PERTURBATIONS = (
    ("the build-script scan finds nothing", {"scan": lambda rel, body: []},
     "static: the scan finds a line that runs the updater, and passes comments and messages (control)"),
    ("check_docs.py left out of the scan", {"skip": NOT_SCANNED + ("tools/check_docs.py",)},
     "static: tools/check_docs.py is scanned, and a run planted beside its pattern and message is found (control)"),
    ("every line of check_docs.py taken as text",
     {"scan": lambda rel, body: [] if rel == "tools/check_docs.py" else runs_updater(rel, body)},
     "static: tools/check_docs.py is scanned, and a run planted beside its pattern and message is found (control)"),
    ("check_docs.py's text lines passed in every script",
     {"scan": lambda rel, body: runs_updater(rel, body, as_text=NAMED_AS_TEXT["tools/check_docs.py"])},
     "static: check_docs.py's pattern and message are text only there - the same lines in another script are found "
     "(control)"),
    ("the fetch scan finds nothing", {"fetch": lambda rel, body: []},
     "static: the fetch scan finds a line that fetches, and passes comments and messages (control)"),
)
# (label, old text in tools/check_docs.py, new text, docs cases to run, the check that must go red)
DOCS_PERTURBATIONS = (
    ("check_docs no longer holds the README's firmware list",
     '    ok(not _fwl, "the README\'s full PS5 firmware list ends at PS5_FW_SUPPORTED and matches its counts",\n'
     '       "; ".join(_fwl))\n', "", ["list-short"],
     "docs: check_docs refuses a README whose full firmware list stops short of PS5_FW_SUPPORTED"),
    ("the README list's end no longer compared with PS5_FW_SUPPORTED",
     "if not lst or lst[-1] != fw:", "if False:", ["list-short"],
     "docs: check_docs refuses a README whose full firmware list stops short of PS5_FW_SUPPORTED"),
    ("the README list's own count no longer compared",
     "if int(blk.group(1)) != len(lst):", "if False:", ["list-count"],
     "docs: check_docs refuses a README whose firmware list miscounts itself"),
    ("the PS5 row's count no longer compared",
     "if not cnt or int(cnt.group(1)) != len(lst):", "if False:", ["row-count"],
     "docs: check_docs refuses a README whose PS5 row miscounts the list"),
    ("the README list's order no longer held",
     "elif lst != sorted(set(lst), key=_fw_key):", "elif False:", ["list-order"],
     "docs: check_docs refuses a README firmware list that is not oldest first, each once"),
    ("the README list's numbers no longer held",
     r'if not all(re.match(r"^[0-9]{1,2}\.[0-9]{2}$", x) for x in lst):', "if False:", ["list-number"],
     "docs: check_docs refuses a README firmware list holding something that is no firmware number"),
    ("release notes no longer held to the ceiling their release shipped",
     "ok(set(said) == {want},", "ok(True,", ["note"],
     "docs: check_docs refuses the note of the release that ships PS5_FW_SUPPORTED when it names another firmware"),
    ("only the current version's note held",
     "want = ceiling_of(f[1:-3])", 'want = ceiling_of(f[1:-3]) if f == "v%s.md" % ver else None', ["old-note"],
     "docs: check_docs refuses an older note that names another firmware than its release shipped"),
    ("SETUP.md's PS5 row no longer held",
     "ok(bool(_said) and set(_said) == {fw},", "ok(True,", ["setup"],
     "docs: check_docs refuses a SETUP.md whose PS5 ELF row names another firmware"),
    ("PS5_FW_SUPPORTED no longer held to PS5_FW_FROM's newest row",
     "if last_fw != fw:", "if False:", ["raise"],
     "docs: check_docs refuses a PS5_FW_SUPPORTED that PS5_FW_FROM has no row for"),
    ("a newest row from any release passes",
     "elif k > v and (k + (0, 0))[:3] not in _next_releases(ver):", "elif False:", ["far"],
     "docs: check_docs refuses a newest PS5_FW_FROM row that ships neither in this version nor the next"),
    ("PS5_FW_FROM's order no longer held",
     "if not keys or None in keys or keys != sorted(set(keys)):", "if False:", ["from-order"],
     "docs: check_docs refuses a PS5_FW_FROM whose rows are not oldest first"),
    ("the first-setup sentence no longer held",
     "ok(bool(_reach) and set(_reach) == {fw},", "ok(True,", ["toolchain-setup"],
     "docs: check_docs refuses a SETUP.md that tells a first setup to reach another firmware than PS5_FW_SUPPORTED"),
    ("only SETUP.md's first-setup sentence held",
     'for _name, _txt in (("README.md", rd), ("SETUP.md", _su)):', 'for _name, _txt in (("SETUP.md", _su),):',
     ["toolchain-readme"],
     "docs: check_docs refuses a README that tells a first setup to reach another firmware than PS5_FW_SUPPORTED"),
)
# (label, old text in ps5-app/onconsole/build-wsl.sh, new text, gate cases to run, the check that must go red)
BUILD_PERTURBATIONS = (
    ("the build gate lets every SDK through",
     '    *" $FW_PROMISED "*) ;;', "    *) ;;", ["lacks"],
     "build gate: an SDK whose PMS-CRT.txt lists firmwares without PS5_FW_SUPPORTED stops the build before "
     "anything is compiled"),
    ("the build gate's missing-stamp warning dropped",
     'echo "WARNING: the PS5 SDK has no PMS-CRT.txt', ': "WARNING: the PS5 SDK has no PMS-CRT.txt', ["nostamp"],
     "build gate: an SDK with no PMS-CRT.txt gets one warning line, and the build goes on"),
    ("the build gate believes a stamp written for another crt1.o",
     'elif [ -z "$SDK_CRT_SHA" ] || [ "$SDK_CRT_SHA" != "$SDK_CRT_NOW" ]; then', 'elif [ -z "$SDK_CRT_SHA" ]; then',
     ["stale"],
     "build gate: a PMS-CRT.txt written for another crt1.o is not believed - one warning line, and the build goes on"),
    ("the build gate believes a stamp that names no crt1.o",
     'elif [ -z "$SDK_CRT_SHA" ] || [ "$SDK_CRT_SHA" != "$SDK_CRT_NOW" ]; then',
     'elif [ "$SDK_CRT_SHA" != "$SDK_CRT_NOW" ]; then', ["nosha"],
     "build gate: a PMS-CRT.txt that names no crt1.o is not believed, also when the SDK has none - one warning line, "
     "and the build goes on"),
    ("the build gate compares an empty list",
     'elif [ -z "$SDK_KNOWS" ]; then', "elif false; then", ["empty"],
     "build gate: a PMS-CRT.txt that lists no firmwares gets one warning line saying so, and the build goes on"),
    ("the build gate compares with no number",
     'elif [ -z "$FW_PROMISED" ]; then', "elif false; then", ["nofw"],
     "build gate: with no PS5_FW_SUPPORTED to compare with, one warning line, and the build goes on"),
)


def header_lines():
    with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
        return [ln[len("# PERTURBED: "):].split(" -> ")[0].strip() for ln in f if ln.startswith("# PERTURBED: ")]


def self_checks():
    rows = ([p[0] for p in PERTURBATIONS] + [p[0] for p in STATIC_PERTURBATIONS] + [p[0] for p in DOCS_PERTURBATIONS]
            + [p[0] for p in BUILD_PERTURBATIONS])
    names = header_lines()
    return [("self: the '# PERTURBED:' lines name exactly the perturbation rows, in order", names == rows,
             "only in the header: %s; only in the tables: %s"
             % (sorted(set(names) - set(rows)) or "-", sorted(set(rows) - set(names)) or "-"))]


def remove_tree(p):
    """The temporary folder, all of it. WSL's git writes its objects read-only, which Windows will not
    delete without a chmod - so WSL removes what it made, then Python whatever is left."""
    if shutil.which("wsl"):
        try:
            wsl("rm -rf %s" % shlex.quote(wsl_path(p)), timeout=300)
        except (OSError, subprocess.TimeoutExpired):
            pass

    def again(func, path, _exc):
        try:
            os.chmod(path, stat.S_IWRITE)
            func(path)
        except OSError:
            pass
    if os.path.exists(p):
        shutil.rmtree(p, **({"onexc": again} if sys.version_info >= (3, 12) else {"onerror": again}))
    if os.path.exists(p):
        print("note: the temporary folder %s could not be removed completely" % p)


def have_wsl():
    if not shutil.which("wsl"):
        return "no WSL here"
    try:
        rc, out = wsl("for t in bash git make curl python3 sha256sum; do command -v $t >/dev/null || echo missing:$t; done",
                      timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return "WSL did not answer (%s)" % e
    return "" if rc == 0 and "missing:" not in out else ("WSL lacks %s" % out.strip())


def report(results):
    bad = [r for r in results if not r[1]]
    for name, ok, detail in results:
        print("  [%s] %s" % ("OK " if ok else "FAIL", name))
        if not ok and detail:
            for ln in detail.strip().splitlines()[-12:]:
                print("         %s" % ln)
    return bad


def verdict(label, res, must):
    """(it went red as it must, the line to print) for one perturbation."""
    red = [n for n, ok, _ in res if not ok]
    hit = must in red
    return hit, "  [%s] %s -> %s" % ("red" if hit else "GREEN", label,
                                      must if hit else "no named check went red (red: %s)" % (red or "none"))


def main(argv):
    perturb, keep = "--perturb" in argv, "--keep" in argv
    original = io.open(SCRIPT, encoding="utf-8", newline="").read()
    cd_text = io.open(CHECK_DOCS, encoding="utf-8", newline="").read()
    build_text = io.open(BUILD, encoding="utf-8", newline="").read()
    base = tempfile.mkdtemp(prefix="pms-sdk-upd-")
    try:
        results = self_checks() + static_checks() + docs_checks(Docs(base, cd_text, "real"))
        why = have_wsl()
        if why:
            print("test_update_sdk: the updater and the build gate were NOT run - %s (the static and docs parts ran)"
                  % why)
        else:
            fx = os.path.join(base, "fx")
            heads = build_upstreams(fx)
            lab = Lab(base, fx, heads, original, "real")
            for name in CASES:
                results += CASES[name](lab)
            results += gate_checks(BuildGate(base, build_text, "real"))
        bad = report(results)
        if not perturb:
            if bad:
                print("test_update_sdk: FAIL (%d of %d checks)" % (len(bad), len(results)))
                return 1
            print("test_update_sdk: OK (%d checks%s)" % (len(results), "" if not why else ", updater not run"))
            return 0
        if bad:
            print("test_update_sdk: FAIL before perturbing - fix the real failures first")
            return 1
        print("\nperturbing - each must turn its named check red:")
        survived = []
        for label, changes, must in STATIC_PERTURBATIONS:
            hit, line = verdict(label, static_checks(**changes), must)
            print(line)
            if not hit:
                survived.append(label)
        for i, (label, old, new, cases, must) in enumerate(DOCS_PERTURBATIONS):
            if cd_text.count(old) != 1:
                print("  [GREEN] %s -> its text is in check_docs.py %d times, not once" % (label, cd_text.count(old)))
                survived.append(label)
                continue
            hit, line = verdict(label, docs_checks(Docs(base, cd_text.replace(old, new), "p%02d" % i), cases), must)
            print(line)
            if not hit:
                survived.append(label)
        if why:
            print("  (the updater and build gate perturbations need WSL - %s)" % why)
        else:
            for i, (label, old, new, cases, must) in enumerate(PERTURBATIONS):
                if original.count(old) != 1:
                    print("  [GREEN] %s -> its text is in the updater %d times, not once" % (label, original.count(old)))
                    survived.append(label)
                    continue
                plab = Lab(base, fx, heads, original.replace(old, new), "p%02d" % i)
                res = []
                for name in cases:
                    res += CASES[name](plab)
                hit, line = verdict(label, res, must)
                print(line)
                if not hit:
                    survived.append(label)
            for i, (label, old, new, cases, must) in enumerate(BUILD_PERTURBATIONS):
                if build_text.count(old) != 1:
                    print("  [GREEN] %s -> its text is in build-wsl.sh %d times, not once" % (label, build_text.count(old)))
                    survived.append(label)
                    continue
                hit, line = verdict(label, gate_checks(BuildGate(base, build_text.replace(old, new), "p%02d" % i), cases),
                                    must)
                print(line)
                if not hit:
                    survived.append(label)
        if survived:
            print("test_update_sdk --perturb: FAIL - these perturbations left every named check green: %s"
                  % "; ".join(survived))
            return 1
        print("test_update_sdk --perturb: OK (every perturbation turned its check red)")
        return 0
    finally:
        if keep:
            print("kept: %s" % base)
        else:
            remove_tree(base)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
