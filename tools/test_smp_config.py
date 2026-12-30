# -*- coding: utf-8 -*-
"""Gate: ShadowMountPlus's config.ini and the mount lane's register step (CONTRACT B5) - companion/server.py.

ShadowMountPlus registers a new game through sceAppInstUtilAppInstallAll only when its config says so:
version 1 configs with a top-level app_install_all, version 2 (ShadowMountPlus 1.7beta12 and newer) with
install_all in the [library] section. The PC's mount lane reads that file before it sends a backup and
fixes it only when it must. Everything runs on SYNTHETIC config bytes and a fake console file API -
never a console:

  plan    smp_register_plan over v1 / v2 files, LF and CRLF, with and without a byte order mark, comments,
          missing, duplicate and commented-out keys, inline comments, a version that is not a number,
          section headers with a comment after them and lines that start with [ but are no header:
          v2 with install_all = 1 -> already (nothing written); v2 without it -> fixed, ONE line more
          inside [library] (or a [library] section added); v2 with install_all = 0 -> user-off (never
          written back); v1 -> 3.99.5's behaviour; a version 1 key never goes into a version 2 file; the
          measured shape (v2 + a stray app_install_all under [emulators]) -> already, byte-identical;
          a broken header -> unknown, nothing written.
  write   Ps5Bridge.ensure_register_path on a fake console whose rename will not replace a file:
          already / user-off / unknown write nothing; fixed writes config.ini.part, reads it back,
          keeps config.ini.bak, then replaces config.ini (unlink + rename) and reads it back - and a
          failure or an exception injected at EACH step leaves the original bytes in config.ini,
          answering failed; a console lost half way leaves config.ini.bak, which the next run reports
          (missing) and does not write over - missing only when the console's listing of the folder
          confirms config.ini is gone (a failed read of a config.ini that is there is unknown).
  lane    Queue._run_mount's register step: fixed restarts ShadowMountPlus - never while a game runs:
          a console that can wait (caps.defer) is handed the restart in one marked apply, any other is
          OWED one by this PC, which does it at the next mount that finds no game running although the
          file then reads already - per console, until it was done or the console itself restarted;
          user-off restarts nothing and says what to do, also when the mount ends unregistered; already
          with nothing owed restarts nothing; missing says so on the row and in the log.
  caller  the mount lane is the only code that calls ensure_register_path (read from the source).

    python tools/test_smp_config.py                   every group
    python tools/test_smp_config.py --file <config>   only: what the register step would do with these
                                                      bytes (H21 runs it on the console's own file,
                                                      saved by GET /api/fs/read) - nothing is written
    python tools/test_smp_config.py --perturb         break each behaviour in an in-memory copy of
                                                      server.py and require its checks to go red
    python tools/test_smp_config.py --texts           only: does every perturbation text match once

THE ROUTE THAT RUNS ensure_register_path on a real console is the mount lane: POST /api/install of a
library backup (a .ffpfsc / .ffpfs / .ffpkg / .exfat file or a game folder) for a PS5 queues lane
"mount", and Queue._run_mount calls it before anything is sent.
"""
# PERTURBED: a version 2 file read as version 1 (the v1 key appended to it again) -> plan: v2 without install_all - fixed, install_all = 1 right after [library], one line more, nothing else changed
# PERTURBED: install_all = 0 written over (taken for absent) -> plan: v2 with install_all = 0 - user-off, nothing written (the user's choice)
# PERTURBED: the read-back of config.ini.part skipped -> write: a failure injected at each step leaves the original bytes in config.ini and answers failed
# PERTURBED: the read-back of the replaced config.ini skipped -> write: a failure injected at each step leaves the original bytes in config.ini and answers failed
# PERTURBED: no config.ini.bak kept -> write: fixed - config.ini.part written and read back, config.ini.bak kept, then config.ini unlinked and renamed, and read back
# PERTURBED: nothing written back after a failed replace -> write: a failure injected at each step leaves the original bytes in config.ini and answers failed
# PERTURBED: every added line in LF (CRLF lost) -> plan: a CRLF file keeps CRLF on every line, the added one included
# PERTURBED: the byte order mark not looked past -> plan: a file with a byte order mark keeps it, and its [config] is read
# PERTURBED: an install_all = 1 file rewritten as fixed -> write: already - nothing written, nothing read but config.ini
# PERTURBED: ShadowMountPlus restarted while a game runs -> lane: fixed while a game runs on a console that cannot wait - ShadowMountPlus is not stopped or started, the row says it takes effect later ...
# PERTURBED: the user-off sentence never said -> lane: user-off - nothing restarted, the row says to turn on Install all, also when the mount ends unregistered
# PERTURBED: a duplicate install_all read first-wins -> plan: duplicates - the last install_all decides (0 then 1 -> already, 1 then 0 -> user-off)
# PERTURBED: a commented install_all taken for a setting -> plan: a commented-out install_all (# or ;) is no setting - fixed
# PERTURBED: a section header with a comment after it not read as one -> plan: a section header followed by a comment is that section; write: a section header with a comment (off) / (on)
# PERTURBED: a line that starts with [ and is no header let through (its section guessed) -> plan: a line that starts with [ and is no section header - unknown, nothing written
# PERTURBED: the first parser's header rule (a header must end in ]; any other [ line ignored) -> write: a section header with a comment (off) - user-off / (on) - already, config.ini byte-identical, nothing written
# PERTURBED: a version 1 file's byte order mark dropped from a replaced first line -> plan: a version 1 file keeps its byte order mark when its first line is the one replaced
# PERTURBED: an exception at the replace step not followed by a write back -> write: an exception at each step (the replace step included) leaves the original bytes in config.ini and answers failed
# PERTURBED: config.ini.bak not looked for when config.ini is missing -> write: the console lost between removing config.ini and renaming the new one ...; lane: config.ini missing and config.ini.bak there ...; write: missing only when the console's listing has config.ini.bak and no config.ini ... (RETARGETED 4.0.0: the missing rule is now the listing's)
# PERTURBED: a lost read-back said as an original that could not be written back -> write: the console lost at the last read-back ...; write: the console lost between removing config.ini ...
# PERTURBED: the missing sentence never said -> lane: config.ini missing and config.ini.bak there - the row and the log say so ...
# PERTURBED: ensure_register_path called from somewhere other than the mount lane -> caller: Queue._run_mount is the only code that calls ensure_register_path (the mount lane)
# PERTURBED: ensure_register_path reached by name from another place -> caller: Queue._run_mount is the only code that calls ensure_register_path (the mount lane)
# PERTURBED: missing said while the folder's listing names config.ini (its read failed once) -> write: missing only when the console's listing has config.ini.bak and no config.ini ...; lane: a config.ini that is there but whose read failed once ...
# PERTURBED: missing said whenever config.ini.bak reads (the absence never confirmed) -> write: missing only when the console's listing has config.ini.bak and no config.ini ...; lane: a config.ini that is there but whose read failed once ...
# PERTURBED: a cut-off listing taken as the whole folder (fs_list instead of fs_list_complete) -> write: a listing that was cut short before config.ini proves nothing - unknown, nothing written
# PERTURBED: a restart the game held back forgotten (the next run reads already) -> lane: the next mount with no game running restarts it although the file reads already - once ...
# PERTURBED: the game not asked about again at the next mount -> lane: ...and while a game still runs it stays owed
# PERTURBED: one note for every console -> lane: a restart owed to one console is not another's
# PERTURBED: a console that restarted since still owed one -> lane: a console that has restarted since is owed nothing
# PERTURBED: two boot marks a second apart taken for two starts -> lane: ...and one whose boot mark reads a second or two minutes off is the same start ...
# PERTURBED: caps.defer not asked for -> lane: a console that can wait is handed the restart ...
# PERTURBED: the hand-over without defer=1 -> lane: a console that can wait is handed the restart ...
# PERTURBED: a hand-over the console refused taken as done -> lane: ...and one that did not take it on is owed it by this PC
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-smpcfg-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
for _k in ("PMS_SYSTEM_DRIVE", "PMS_ALLOW_MIGRATION", "PMS_PAYLOAD_SRC"):
    os.environ.pop(_k, None)
sys.path.insert(0, COMPANION)
SERVER_PATH = os.path.join(COMPANION, "server.py")
if "--server" in sys.argv:
    SERVER_PATH = sys.argv[sys.argv.index("--server") + 1]
CFG = "/data/shadowmount/config.ini"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


RESULTS = []
SAID = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    if not cond:
        # ASCII only: a detail holding a sentence with an arrow or a dash must never crash the group on
        # a console whose encoding cannot show it (its checks would then go missing, not red).
        print(("FAIL %s\n      %s" % (name, str(detail)[:900])).encode("ascii", "backslashreplace")
              .decode("ascii"))


def lf(*lines):
    return "".join(x + "\n" for x in lines).encode("ascii")


def crlf(*lines):
    return "".join(x + "\r\n" for x in lines).encode("ascii")


# ---- synthetic configs (the shapes ShadowMountPlus writes; none is a copy of a real file) ----
V2_HEAD = ("# ShadowMountPlus settings", "[config]", "version = 2", "", "[scan]",
           "# path = /mnt/ext1/homebrew", "")
V2_ON = lf(*(V2_HEAD + ("[library]", "install_all = 1", "fakelib_skip = 1", "", "[emulators]",
                        "auto_update_ampr = 1")))
V2_ABSENT = lf(*(V2_HEAD + ("[library]", "fakelib_skip = 1", "", "[emulators]", "auto_update_ampr = 1")))
V2_NO_LIBRARY = lf(*(V2_HEAD + ("[emulators]", "auto_update_ampr = 1")))
V2_OFF = lf(*(V2_HEAD + ("[library]", "install_all = 0", "fakelib_skip = 1", "", "[emulators]",
                         "auto_update_ampr = 1")))
# THE MEASURED SHAPE: version 2 with [library] install_all = 1, and 3.99.5's appended block (a version 1
# key) sitting at the end - inside [emulators], where ShadowMountPlus ignores it.
MEASURED = lf(*(V2_HEAD + ("[library]", "install_all = 1", "", "[emulators]", "auto_update_ampr = 1", "",
                        "# --- REGISTER PATH (set by PKG MUTANT SHOP) ------------------------------",
                        "# This routes registration through sceAppInstUtilAppInstallAll instead.",
                        "app_install_all=1")))
V1_ABSENT = lf("# ShadowMount config", "# scanpath=/mnt/ext1/homebrew", "kstuff=1", "fakelib_skip=1")
V1_OFF = lf("# ShadowMount config", "kstuff=1", "app_install_all=0", "fakelib_skip=1", "app_install_all=0")
V1_ON = lf("kstuff=1", "app_install_all=1")


class FakeConsole(object):
    """The PS5's file API as Ps5Bridge meets it: fs_write(p) writes p.part, then renames it over p - and
    rename() will not replace a file on these consoles, so the rename onto an existing file is refused
    and p is unlinked first (the FTP fallback's STOR, DELE, RNTO are the same three steps). `fail` =
    (step, occurrence) breaks one step once: "write <name>" (a short write: the part is dropped),
    "unlink <name>", "rename <name>" (the part is dropped, as the console does), "read <name>" (the
    bytes read back differ) or "list <folder>" (the listing does not answer); (step, occurrence,
    "raise") raises at that step instead (the link cut in the middle of a call); (step, occurrence,
    "none") makes that read answer None while the file is there (what fs_read gives for an error status
    or a link that failed on HTTP and FTP). `down` = (step, occurrence): that step happens, and then the
    console stops answering - every later step fails and every read finds nothing."""

    def __init__(self, files, fail=None, down=None):
        self.files = dict(files)
        self.ops = []
        self.fail = fail
        self.down = down
        self.is_down = False
        self.seen = {}
        self.none_now = False

    def _ok(self, step):
        self.ops.append(step)
        if self.is_down:
            return False
        self.seen[step] = self.seen.get(step, 0) + 1
        if self.fail and self.fail[0] == step and self.fail[1] == self.seen[step]:
            mode = self.fail[2] if len(self.fail) > 2 else ""
            self.fail = None
            if mode == "raise":
                raise OSError("the link dropped at " + step)
            self.none_now = mode == "none"
            return False
        if self.down and self.down[0] == step and self.down[1] == self.seen[step]:
            self.is_down = True                      # this step happened; nothing after it does
        return True

    @staticmethod
    def _n(p):
        return p.rsplit("/", 1)[-1]

    def fs_write(self, path, data, timeout=900, size=None):
        part = path + ".part"
        if not self._ok("write " + self._n(part)):
            self.files.pop(part, None)
            return False
        self.files[part] = bytes(data)
        if path in self.files:
            self.ops.append("rename refused " + self._n(path))
            if self._ok("unlink " + self._n(path)):
                del self.files[path]
            else:
                self.files.pop(part, None)
                return False
        if not self._ok("rename " + self._n(part)):
            self.files.pop(part, None)
            return False
        self.files[path] = self.files.pop(part)
        return True

    def fs_read(self, path, timeout=60):
        d = self.files.get(path)
        if not self._ok("read " + self._n(path)):
            if self.is_down or self.none_now:
                self.none_now = False
                return None                          # a console that does not answer has nothing
            return (d + b"#") if d is not None else None
        return d

    def fs_list(self, path, timeout=20):
        """The files directly in one folder, as the console's listing gives them; None when it does
        not answer. With `cut` (a name) the page was cut short there: that name and everything after it
        left out, and the listing says so (server._FsListing.truncated)."""
        if not self._ok("list " + self._n(path.rstrip("/"))):
            return None
        pre = path.rstrip("/") + "/"
        rows = [{"name": p[len(pre):], "dir": False, "size": len(d), "mtime": 0}
                for p, d in sorted(self.files.items()) if p.startswith(pre) and "/" not in p[len(pre):]]
        if self.cut:
            rows = self.listing([r for r in rows if r["name"] not in self.cut])
            rows.truncated = True
        return rows

    cut, listing = (), list


def bridge(S, fc, game=None, pm=None):
    b = S.Ps5Bridge.__new__(S.Ps5Bridge)
    b.c = {"name": "PS5", "ip": "10.255.0.5"}
    b.cfg = {}
    b.fs_write = fc.fs_write
    b.fs_read = fc.fs_read
    b.fs_list = fc.fs_list
    b.running_title = lambda ttl=4.0: ({"titleId": game} if game else {})
    b._pldmgr = pm
    return b


class FakePM(object):
    def __init__(self):
        self.killed, self.loaded, self.running = [], [], True

    def payload_path(self, needle):
        return "/data/pldmgr/payloads/shadowmountplus/shadowmountplus.elf"

    def pids_named(self, prefix):
        return [77] if self.running else []

    def kill(self, pid):
        self.killed.append(pid)

    def load(self, path):
        self.loaded.append(path)
        return True


# ------------------------------------------------------------------------------------------------ #
# plan                                                                                             #
# ------------------------------------------------------------------------------------------------ #
def added_lines(old, new):
    """The lines `new` has more than `old`, when `new` is `old` with lines inserted (else None)."""
    a, b = old.splitlines(True), new.splitlines(True)
    out, i = [], 0
    for ln in b:
        if i < len(a) and ln == a[i]:
            i += 1
        elif i < len(a) and not a[i].endswith((b"\n", b"\r")) and ln.startswith(a[i]):
            i += 1                               # the old last line, now with a line ending
        else:
            out.append(ln)
    return out if i == len(a) else None


def t_plan(S):
    P = S.smp_register_plan
    p = P(V2_ON)
    ok("plan: v2 with install_all = 1 - already, nothing written",
       p["answer"] == "already" and p["new"] is None and p["version"] == 2, p)
    p = P(MEASURED)
    ok("plan: the measured shape (v2 + a stray app_install_all under [emulators]) - already, nothing "
       "written (the file stays byte-identical)", p["answer"] == "already" and p["new"] is None, p)
    p = P(V2_ABSENT)
    add = added_lines(V2_ABSENT, p["new"] or b"")
    want = V2_ABSENT.replace(b"[library]\n", b"[library]\ninstall_all = 1\n", 1)
    ok("plan: v2 without install_all - fixed, install_all = 1 right after [library], one line more, "
       "nothing else changed",
       p["answer"] == "fixed" and p["new"] == want and add == [b"install_all = 1\n"]
       and b"app_install_all" not in (p["new"] or b""), (p["answer"], p["new"], add))
    p2 = P(p["new"])
    ok("plan: ...and the fixed file is already (fixed once)", p2["answer"] == "already", p2)
    p = P(V2_NO_LIBRARY)
    ok("plan: v2 with no [library] section - one is added at the end with install_all = 1",
       p["answer"] == "fixed" and p["new"] == V2_NO_LIBRARY + b"\n[library]\ninstall_all = 1\n"
       and P(p["new"])["answer"] == "already", p["new"])
    p = P(V2_OFF)
    ok("plan: v2 with install_all = 0 - user-off, nothing written (the user's choice)",
       p["answer"] == "user-off" and p["new"] is None and p["value"] == 0, p)
    offs = [P(V2_OFF.replace(b"install_all = 0", b"install_all = " + w))["answer"]
            for w in (b"false", b"no", b"off", b"OFF", b"0 # off for now", b"2")]
    ons = [P(V2_ON.replace(b"install_all = 1", b"install_all = " + w))["answer"]
           for w in (b"true", b"yes", b"on", b"ON", b"1 ; on")]
    ok("plan: every spelling of off is user-off and of on is already (an inline comment ignored)",
       offs == ["user-off"] * 6 and ons == ["already"] * 5, (offs, ons))
    dup01 = V2_ABSENT.replace(b"[library]\n", b"[library]\ninstall_all = 0\ninstall_all = 1\n", 1)
    dup10 = V2_ABSENT.replace(b"[library]\n", b"[library]\ninstall_all = 1\ninstall_all = 0\n", 1)
    ok("plan: duplicates - the last install_all decides (0 then 1 -> already, 1 then 0 -> user-off)",
       P(dup01)["answer"] == "already" and P(dup10)["answer"] == "user-off",
       (P(dup01)["answer"], P(dup10)["answer"]))
    com = V2_ABSENT.replace(b"[library]\n", b"[library]\n# install_all = 1\n; install_all = 1\n", 1)
    pc = P(com)
    ok("plan: a commented-out install_all (# or ;) is no setting - fixed",
       pc["answer"] == "fixed" and pc["new"].count(b"install_all = 1\n") == 3, pc)
    other = lf(*(V2_HEAD + ("[emulators]", "install_all = 1", "[library]", "fakelib_skip = 1")))
    po = P(other)
    ok("plan: install_all under another section is not [library]'s - fixed inside [library]",
       po["answer"] == "fixed" and added_lines(other, po["new"]) == [b"install_all = 1\n"]
       and po["new"].index(b"[library]\ninstall_all = 1\n") > 0, po)
    case = V2_ABSENT.replace(b"[library]", b"[ Library ]").replace(b"fakelib_skip = 1",
                                                                     b"INSTALL_ALL = 1")
    ok("plan: section and key names are read in any case", P(case)["answer"] == "already", P(case))
    # line endings and the byte order mark
    v2c = crlf(*(V2_HEAD + ("[library]", "fakelib_skip = 1", "", "[emulators]", "auto_update_ampr = 1")))
    pcr = P(v2c)
    lines = (pcr["new"] or b"").splitlines(True)
    v1c = crlf("kstuff=1", "fakelib_skip=1")
    p1c = P(v1c)
    lines1 = (p1c["new"] or b"").splitlines(True)
    nolib = crlf(*(V2_HEAD + ("[emulators]", "auto_update_ampr = 1")))
    pnl = P(nolib)
    ok("plan: a CRLF file keeps CRLF on every line, the added one included",
       pcr["answer"] == "fixed" and lines and all(x.endswith(b"\r\n") for x in lines)
       and b"install_all = 1\r\n" in pcr["new"] and added_lines(v2c, pcr["new"]) == [b"install_all = 1\r\n"]
       and lines1 and all(x.endswith(b"\r\n") for x in lines1)
       and all(x.endswith(b"\r\n") for x in (pnl["new"] or b"x").splitlines(True)),
       (pcr["new"], p1c["new"], pnl["new"]))
    bom = b"\xef\xbb\xbf" + lf(*(V2_HEAD[1:] + ("[library]", "fakelib_skip = 1")))
    pb = P(bom)
    ok("plan: a file with a byte order mark keeps it, and its [config] is read",
       pb["answer"] == "fixed" and pb["version"] == 2
       and (pb["new"] or b"").startswith(b"\xef\xbb\xbf[config]\n")
       and added_lines(bom, pb["new"]) == [b"install_all = 1\n"] and b"app_install_all" not in pb["new"],
       pb)
    bom_head = b"\xef\xbb\xbf" + lf("[config]", "version = 2", "[library]", "install_all = 1")
    ok("plan: ...also when [config] is its first line", P(bom_head)["answer"] == "already", P(bom_head))
    last = lf(*V2_HEAD)[:] + b"[library]"                   # [library] is the last line, no line end
    pl = P(last)
    ok("plan: a [library] line with no line ending gets one, then install_all = 1",
       pl["answer"] == "fixed" and pl["new"] == last + b"\ninstall_all = 1\n", pl["new"])
    # version 1 (3.99.5's behaviour)
    p = P(V1_ON)
    ok("plan: v1 with app_install_all=1 - already", p["answer"] == "already" and p["version"] == 1, p)
    p = P(V1_OFF)
    ok("plan: v1 with app_install_all=0 (twice) - fixed: the first becomes 1, the second goes",
       p["answer"] == "fixed" and p["new"] == lf("# ShadowMount config", "kstuff=1", "app_install_all=1",
                                                  "fakelib_skip=1"), p["new"])
    p = P(V1_ABSENT)
    ok("plan: v1 without the key - fixed, the register block appended (no 'FW 12.70' in it)",
       p["answer"] == "fixed" and p["new"].startswith(V1_ABSENT + b"\n# --- REGISTER PATH")
       and p["new"].endswith(b"\napp_install_all=1\n") and b"12.70" not in p["new"]
       and added_lines(V1_ABSENT, p["new"]) is not None and P(p["new"])["answer"] == "already", p["new"])
    # a version 1 key never goes into a version 2 file
    v2s = [V2_ON, V2_ABSENT, V2_NO_LIBRARY, V2_OFF, MEASURED, v2c, bom, com, other]
    grew = [i for i, d in enumerate(v2s)
            if P(d)["new"] is not None and P(d)["new"].count(b"app_install_all") != d.count(b"app_install_all")]
    ok("plan: a version 1 key is never added to a version 2 file", not grew, grew)
    # unreadable
    bad = [P(x)["answer"] for x in (b"", b"   \r\n", None, "text", lf("[config]", "version = two"))]
    ok("plan: empty, unreadable or a version that is not a number - unknown, nothing written",
       bad == ["unknown"] * 5, bad)
    # A SECTION HEADER WITH A COMMENT AFTER IT IS THAT SECTION: the user's 0 under "[library] ; mine" is
    # never overridden by a second [library], and "[config] ; v2" is a version 2 file (no v1 key added).
    hc_off = lf("[config]", "version = 2", "", "[library] ; mine", "install_all = 0")
    hc_on = lf("[config] ; v2", "version = 2", "[library]", "install_all = 1")
    hc_abs = lf("[config]\t# set by its page", "version = 2", "[library]#x", "fakelib_skip = 1")
    ph_off, ph_on, ph_abs = P(hc_off), P(hc_on), P(hc_abs)
    ok("plan: a section header followed by a comment is that section (# or ;, blanks or none between)",
       ph_off["answer"] == "user-off" and ph_off["new"] is None
       and ph_on["answer"] == "already" and ph_on["new"] is None and ph_on["version"] == 2
       and ph_abs["answer"] == "fixed" and ph_abs["version"] == 2
       and added_lines(hc_abs, ph_abs["new"] or b"") == [b"install_all = 1\n"]
       and b"app_install_all" not in (ph_abs["new"] or b""), (ph_off, ph_on, ph_abs))
    # ...and a line that starts with [ but is no clean header leaves the section of everything after it
    # unknown: nothing is written.
    broken = [lf("[config]", "version = 2", "[library] install_all = 1"),
              lf("[config]", "version = 2", "[library", "install_all = 0"),
              lf("[config] version = 2", "[library]", "fakelib_skip = 1"),
              lf("app_install_all=0", "[a]b]", "kstuff=1")]
    pb_ = [P(x) for x in broken]
    ok("plan: a line that starts with [ and is no section header - unknown, nothing written",
       [x["answer"] for x in pb_] == ["unknown"] * 4 and all(x["new"] is None for x in pb_),
       [(x["answer"], x["reason"]) for x in pb_])
    # a version 1 file's byte order mark stays in front when its first line is the one replaced
    v1bom = b"\xef\xbb\xbfapp_install_all=0\nkstuff=1\n"
    v1bom_crlf = b"\xef\xbb\xbfapp_install_all=no\r\nkstuff=1\r\napp_install_all=0\r\n"
    pv1, pv1c = P(v1bom), P(v1bom_crlf)
    ok("plan: a version 1 file keeps its byte order mark when its first line is the one replaced",
       pv1["answer"] == "fixed" and pv1["new"] == b"\xef\xbb\xbfapp_install_all=1\nkstuff=1\n"
       and pv1c["new"] == b"\xef\xbb\xbfapp_install_all=1\r\nkstuff=1\r\n"
       and P(pv1["new"])["answer"] == "already", (pv1["new"], pv1c["new"]))
    import inspect
    reg_src = "".join(inspect.getsource(f) for f in (S.Ps5Bridge.register_path, S.Ps5Bridge.ensure_register_path,
                                                      S.smp_register_plan))
    ok("plan: the old 'FW 12.70' comment block is gone from the register code and what it writes",
       "FW 12.70" not in reg_src and "12.70" not in "\n".join(S.SMP_V1_BLOCK)
       and "never installed on this console" not in reg_src, "")


# ------------------------------------------------------------------------------------------------ #
# write                                                                                            #
# ------------------------------------------------------------------------------------------------ #
def t_write(S):
    for name, data, want in (("already", V2_ON, "already"), ("user-off", V2_OFF, "user-off"),
                             ("measured", MEASURED, "already")):
        fc = FakeConsole({CFG: data})
        got = bridge(S, fc).ensure_register_path()
        if name == "already":
            ok("write: already - nothing written, nothing read but config.ini",
               got == want and fc.ops == ["read config.ini"] and fc.files == {CFG: data}, (got, fc.ops))
        elif name == "user-off":
            ok("write: user-off - nothing written", got == want and fc.ops == ["read config.ini"]
               and fc.files == {CFG: data}, (got, fc.ops))
        else:
            ok("write: the measured shape - nothing written, config.ini byte-identical",
               got == want and fc.files == {CFG: data} and not [o for o in fc.ops if o.startswith("write")],
               (got, fc.ops))
    fc = FakeConsole({})
    ok("write: no config on the console - unknown, nothing written",
       bridge(S, fc).ensure_register_path() == "unknown" and not fc.files, fc.ops)
    new = S.smp_register_plan(V2_ABSENT)["new"]
    fc = FakeConsole({CFG: V2_ABSENT, CFG + ".bak": b"an older backup"})
    got = bridge(S, fc).ensure_register_path()
    ok("write: fixed - config.ini.part written and read back, config.ini.bak kept, then config.ini "
       "unlinked and renamed, and read back",
       got == "fixed" and fc.files == {CFG: new, CFG + ".bak": V2_ABSENT}
       and fc.ops == ["read config.ini",
                      "write config.ini.part.part", "rename config.ini.part.part", "read config.ini.part",
                      "write config.ini.bak.part", "rename refused config.ini.bak", "unlink config.ini.bak",
                      "rename config.ini.bak.part", "read config.ini.bak",
                      "write config.ini.part", "rename refused config.ini", "unlink config.ini",
                      "rename config.ini.part", "read config.ini"], (got, fc.ops, sorted(fc.files)))
    steps = [("write config.ini.part.part", 1), ("rename config.ini.part.part", 1), ("read config.ini.part", 1),
             ("write config.ini.bak.part", 1), ("rename config.ini.bak.part", 1), ("read config.ini.bak", 1),
             ("write config.ini.part", 1), ("unlink config.ini", 1), ("rename config.ini.part", 1),
             ("read config.ini", 2)]
    bad = []
    for st in steps:
        fc = FakeConsole({CFG: V2_ABSENT}, fail=st)
        got = bridge(S, fc).ensure_register_path()
        if got != "failed" or fc.files.get(CFG) != V2_ABSENT or fc.fail is not None:
            bad.append((st, got, fc.files.get(CFG), fc.ops))
    ok("write: a failure injected at each step leaves the original bytes in config.ini and answers failed",
       not bad, bad[:3])
    # THE LINK CUT IN THE MIDDLE OF A CALL (an exception, not an answer): the replace step included, the
    # original bytes are back in config.ini.
    bad = []
    for st in steps:
        fc = FakeConsole({CFG: V2_ABSENT}, fail=st + ("raise",))
        try:
            got = bridge(S, fc).ensure_register_path()
        except Exception as e:                                         # noqa: BLE001
            got = "raised %r" % e
        if got != "failed" or fc.files.get(CFG) != V2_ABSENT or fc.fail is not None:
            bad.append((st, got, fc.files.get(CFG), fc.ops[-4:]))
    ok("write: an exception at each step (the replace step included) leaves the original bytes in config.ini "
       "and answers failed", not bad, bad[:3])
    # A HEADER WITH A COMMENT, through the whole register step: the user's 0 stays, a correct v2 file stays.
    for nm, data, want in (("off", lf("[config]", "version = 2", "", "[library] ; mine", "install_all = 0"),
                            "user-off"),
                           ("on", lf("[config] ; v2", "version = 2", "[library]", "install_all = 1"), "already")):
        fc = FakeConsole({CFG: data})
        got = bridge(S, fc).ensure_register_path()
        ok("write: a section header with a comment (%s) - %s, config.ini byte-identical, nothing written"
           % (nm, want), got == want and fc.files == {CFG: data} and fc.ops == ["read config.ini"],
           (got, fc.ops))
    # THE CONSOLE LOST HALF WAY (the FTP fallback's DELE done, its RNTO never): config.ini is gone and
    # config.ini.bak holds the original. That run answers failed; the next one finds config.ini missing and
    # the copy there - it answers missing and writes nothing (only the user knows the copy is the one).
    fc = FakeConsole({CFG: V2_ABSENT}, down=("unlink config.ini", 1))
    del SAID[:]
    got1 = bridge(S, fc).ensure_register_path()
    said1 = list(SAID)
    fc2 = FakeConsole(fc.files)
    got2 = bridge(S, fc2).ensure_register_path()
    ok("write: the console lost between removing config.ini and renaming the new one - failed; the next run "
       "finds config.ini missing and config.ini.bak there, answers missing and writes nothing",
       got1 == "failed" and CFG not in fc.files and fc.files.get(CFG + ".bak") == V2_ABSENT
       and got2 == "missing" and fc2.files == fc.files
       and not [o for o in fc2.ops if not o.startswith(("read ", "list "))]
       and [x for x in said1 if "could not be confirmed" in x], (got1, got2, sorted(fc.files), fc2.ops, said1))
    # "MISSING" ONLY WHEN THE CONSOLE'S LISTING CONFIRMS IT. Every fix leaves config.ini.bak (the
    # ORIGINAL bytes) behind for good, and fs_read answers None for any error status or a link that
    # failed on HTTP and FTP - so one failed read of a config.ini that is there answers unknown, never
    # missing (which would send the user to rename the original back over the fixed file); nor does a
    # listing that did not answer.
    fc = FakeConsole({CFG: V2_ABSENT})
    first = bridge(S, fc).ensure_register_path()
    kept = dict(fc.files)
    fc_r = FakeConsole(kept, fail=("read config.ini", 1, "none"))
    rp_r = bridge(S, fc_r).register_path()
    fc_r2 = FakeConsole(kept, fail=("read config.ini", 1, "none"))
    got_r = bridge(S, fc_r2).ensure_register_path()
    gone = {CFG + ".bak": V2_ABSENT}
    fc_l = FakeConsole(gone, fail=("list shadowmount", 1))
    got_l = bridge(S, fc_l).ensure_register_path()
    fc_m = FakeConsole(gone)
    got_m = bridge(S, fc_m).ensure_register_path()
    ok("write: missing only when the console's listing has config.ini.bak and no config.ini - a config.ini "
       "that is there but whose read failed once, or a listing that did not answer, is unknown, nothing written",
       first == "fixed" and sorted(kept) == [CFG, CFG + ".bak"]
       and rp_r.get("answer") == "unknown" and got_r == "unknown" and fc_r2.files == kept
       and "list shadowmount" in fc_r2.ops
       and got_l == "unknown" and fc_l.files == gone and got_m == "missing" and fc_m.files == gone
       and not [o for c in (fc_r2, fc_l, fc_m) for o in c.ops if not o.startswith(("read ", "list "))],
       (first, sorted(kept), rp_r, got_r, fc_r2.ops, got_l, fc_l.ops, got_m))
    # ...AND A LISTING THAT WAS CUT SHORT IS NOT THE FOLDER: the console said truncated, config.ini.bak
    # was on the page and config.ini was not, and there is no FTP to read the rest - unknown, never missing.
    fc_c = FakeConsole(kept, fail=("read config.ini", 1, "none"))
    fc_c.cut, fc_c.listing = ("config.ini",), S._FsListing
    bc = bridge(S, fc_c)
    asked = []
    bc._fs_list_ftp = lambda path: asked.append(path) or None
    got_c = bc.ensure_register_path()
    ok("write: a listing that was cut short before config.ini proves nothing - unknown, nothing written",
       got_c == "unknown" and asked == ["/data/shadowmount"] and fc_c.files == kept
       and not [o for o in fc_c.ops if not o.startswith(("read ", "list "))], (got_c, asked, fc_c.ops))
    # ...and lost at the very last read-back: config.ini holds the new bytes whole - the log says what it
    # holds could not be confirmed, never that the original "could NOT be written back".
    fc = FakeConsole({CFG: V2_ABSENT}, down=("rename config.ini.part", 1))
    del SAID[:]
    got = bridge(S, fc).ensure_register_path()
    ok("write: the console lost at the last read-back - failed, and the log says what config.ini holds could "
       "not be confirmed (it holds the new bytes)",
       got == "failed" and fc.files.get(CFG) == S.smp_register_plan(V2_ABSENT)["new"]
       and [x for x in SAID if "could not be confirmed" in x and "config.ini.bak" in x]
       and not [x for x in SAID if "could NOT be written back" in x], (got, SAID[-2:]))
    # a v1 file is written the same way
    fc = FakeConsole({CFG: V1_OFF})
    ok("write: a version 1 file is fixed the same way (app_install_all=1)",
       bridge(S, fc).ensure_register_path() == "fixed" and fc.files[CFG] == S.smp_register_plan(V1_OFF)["new"]
       and fc.files[CFG + ".bak"] == V1_OFF, sorted(fc.files))


# ------------------------------------------------------------------------------------------------ #
# lane                                                                                             #
# ------------------------------------------------------------------------------------------------ #
def new_queue(S, cst=None, calls=None, answer=None):
    """A Queue with no workers; with `cst` (a console's /api/payloads answer) one whose server reads it, and
    whose marked apply is answered by `answer` and recorded in `calls`."""
    q = S.Queue.__new__(S.Queue)
    q.lock = __import__("threading").Lock()
    q.cfg = {"companion": {"port": 8710}}
    if cst is not None:
        q.server = types.SimpleNamespace(cfg=q.cfg)
        q._smp_cst = lambda b_, _c=cst: dict(_c)
        S.payload_engine.console_json = lambda ip, path, post=False, timeout=8: (
            calls.append((ip, path, post)), (200, answer))[1]
    return q


def run_lane(S, b, register_path=None, q=None):
    """Queue._run_mount on a game FOLDER (never image-checked) as far as the register step: the fake
    bridge's mkdir answers no, so the lane stops right after it with nothing sent. `q` is the queue of an
    earlier run (what it remembers stays)."""
    folder = os.path.join(WORK, "Game-PPSA01234")
    os.makedirs(os.path.join(folder, "sce_sys"), exist_ok=True)
    q = q or new_queue(S)
    q.fleet = types.SimpleNamespace(bridge=lambda cid: b)
    t = {"id": "m1", "console": "ps5", "local_path": folder, "dest": "/mnt/ext1/homebrew", "lane": "mount",
         "cancel": False, "state": "transferring", "title_id": "PPSA01234"}
    if register_path:
        b.ensure_register_path = lambda: register_path
    b.fs_mkdir = lambda *a, **k: False
    msgs = []
    real_set = S.Queue._set
    q._set = lambda tt, **kw: (msgs.append(kw.get("msg")), real_set(q, tt, **kw))
    q._run_mount(t)
    return t, [m for m in msgs if m]


def t_lane(S):
    real_sleep = time.sleep
    time.sleep = lambda s: None
    try:
        # fixed while a game runs: restart_shadowmount answers busy and stops nothing
        pm = FakePM()
        fc = FakeConsole({CFG: V2_ABSENT})
        del SAID[:]
        t, msgs = run_lane(S, bridge(S, fc, game="PPSA00999", pm=pm))
        # REWRITTEN 4.0.0: (CONTRACT D6) the PC no longer leaves it at "reads the new setting at
        # its next start": a console that can wait is handed the restart, any other is owed it.
        ok("lane: fixed while a game runs on a console that cannot wait - ShadowMountPlus is not stopped or "
           "started, the row says it takes effect later and the log says when this PC restarts it",
           t.get("register_path") == "fixed" and not pm.killed and not pm.loaded
           and any("takes effect once a game is not running" in m for m in msgs)
           and [x for x in SAID if "This PC restarts it at the next backup it sends there" in x],
           (t, msgs, pm.killed, SAID[-3:]))
        # THE FILE IS FIXED, SHADOWMOUNTPLUS IS NOT: every later run reads `already` - and used to leave
        # every mount in between unregistered for ever.
        q = new_queue(S)
        pmo, fco = FakePM(), FakeConsole({CFG: V2_ABSENT})
        ta, _m = run_lane(S, bridge(S, fco, game="PPSA00999", pm=pmo), q=q)
        tb, _m = run_lane(S, bridge(S, fco, game="PPSA00999", pm=pmo), q=q)
        still = (list(pmo.killed), list(pmo.loaded))
        tc2, _m = run_lane(S, bridge(S, fco, pm=pmo), q=q)
        once = (list(pmo.killed), len(pmo.loaded))
        td, _m = run_lane(S, bridge(S, fco, pm=pmo), q=q)
        ok("lane: the next mount with no game running restarts it although the file reads already - once, and "
           "the one after that leaves it alone",
           [x.get("register_path") for x in (ta, tb, tc2, td)] == ["fixed", "already", "already", "already"]
           and once == ([77], 1) and (pmo.killed, len(pmo.loaded)) == ([77], 1), (once, pmo.killed, pmo.loaded))
        ok("lane: ...and while a game still runs it stays owed", still == ([], []), still)
        q = new_queue(S)
        pa, pb = FakePM(), FakePM()
        ba = bridge(S, FakeConsole({CFG: V2_ABSENT}), game="PPSA00999", pm=pa)
        ba.c = {"name": "PS5", "ip": "10.255.0.5", "id": "ps5", "console_id": "a"}
        run_lane(S, ba, q=q)
        bb = bridge(S, FakeConsole({CFG: V2_ON}), pm=pb)
        bb.c = {"name": "PS5 B", "ip": "10.255.0.6", "id": "ps5-b", "console_id": "b"}
        run_lane(S, bb, q=q)
        ok("lane: a restart owed to one console is not another's", not pb.killed and not pb.loaded, pb.killed)
        q = new_queue(S)
        q._smp_boot = lambda b_: q.boot
        q.boot, pr, fcr = 1000, FakePM(), FakeConsole({CFG: V2_ABSENT})
        run_lane(S, bridge(S, fcr, game="PPSA00999", pm=pr), q=q)
        q.boot = 2000
        run_lane(S, bridge(S, fcr, pm=pr), q=q)
        q.boot = 2000
        run_lane(S, bridge(S, fcr, pm=pr), q=q)
        ok("lane: a console that has restarted since is owed nothing", not pr.killed and not pr.loaded, pr.killed)
        # ONE BOOT'S MARK IS A SECOND OFF BETWEEN TWO ANSWERS (its clock minus its uptime, each cut to seconds) - and
        # another one when its clock was set since: neither is a restart, and the restart stays owed.
        left = []
        for boot in (999, 1001, 1120):
            q = new_queue(S)
            q._smp_boot = lambda b_: q.boot
            q.boot, pr, fcr = 1000, FakePM(), FakeConsole({CFG: V2_ABSENT})
            run_lane(S, bridge(S, fcr, game="PPSA00999", pm=pr), q=q)
            q.boot = boot
            run_lane(S, bridge(S, fcr, pm=pr), q=q)
            left.append((pr.killed, len(pr.loaded)))
        ok("lane: ...and one whose boot mark reads a second or two minutes off is the same start - it is still owed",
           left == [([77], 1)] * 3, left)
        # A CONSOLE THAT CAN WAIT FOR THE GAME (caps.defer, CONTRACT B5 -> D6).
        real_json = S.payload_engine.console_json
        try:
            caps = {"caps": {"defer": 1}, "boot": 5, "answered": True}
            calls = []
            q = new_queue(S, caps, calls, {"ok": True, "restart": "deferred", "deferred": True, "why": "game-running"})
            pd_, fcd = FakePM(), FakeConsole({CFG: V2_ABSENT})
            del SAID[:]
            te, me = run_lane(S, bridge(S, fcd, game="PPSA00999", pm=pd_), q=q)
            qs = dict(x.split("=", 1) for x in (calls[0][1] if calls else "?").partition("?")[2].split("&") if "=" in x)
            run_lane(S, bridge(S, fcd, pm=pd_), q=q)
            ok("lane: a console that can wait is handed the restart in one marked apply (shadowmountplus, stage=0, "
               "restart=1, defer=1, no pc_busy), nothing is owed, and the row says it restarts by itself",
               te.get("register_path") == "fixed" and len(calls) == 1 and calls[0][2] is True
               and calls[0][1].startswith("/api/payloads/apply?")
               and (qs.get("name"), qs.get("stage"), qs.get("restart"), qs.get("defer")) == ("shadowmountplus", "0",
                                                                                             "1", "1")
               and "pc_busy" not in qs and not pd_.killed and not pd_.loaded
               and any("restarts by itself when the game closes" in m for m in me), (calls, me, pd_.killed))
            calls2 = []
            q = new_queue(S, caps, calls2, {"ok": True, "restart": "skipped", "deferred": False, "why": "game-running"})
            pe, fce = FakePM(), FakeConsole({CFG: V2_ABSENT})
            run_lane(S, bridge(S, fce, game="PPSA00999", pm=pe), q=q)
            run_lane(S, bridge(S, fce, pm=pe), q=q)
            ok("lane: ...and one that did not take it on is owed it by this PC", len(calls2) == 1
               and pe.killed == [77] and len(pe.loaded) == 1, (calls2, pe.killed))
            calls3 = []
            q = new_queue(S, {"caps": {}, "boot": 5, "answered": True}, calls3, {"ok": True, "restart": "deferred"})
            pf = FakePM()
            run_lane(S, bridge(S, FakeConsole({CFG: V2_ABSENT}), game="PPSA00999", pm=pf), q=q)
            ok("lane: a console without caps.defer is asked for nothing", not calls3 and not pf.killed, calls3)
        finally:
            S.payload_engine.console_json = real_json
        pm2 = FakePM()
        t2, _m2 = run_lane(S, bridge(S, FakeConsole({CFG: V2_ABSENT}), pm=pm2))
        ok("lane: fixed with no game running - ShadowMountPlus is restarted (stopped, then loaded)",
           t2.get("register_path") == "fixed" and pm2.killed == [77] and len(pm2.loaded) == 1, (pm2.killed, pm2.loaded))
        pm3 = FakePM()
        fc3 = FakeConsole({CFG: V2_OFF})
        del SAID[:]
        t3, m3 = run_lane(S, bridge(S, fc3, pm=pm3))
        # ...and the end of a mount that did not register says the same
        q = S.Queue.__new__(S.Queue)
        q.lock = __import__("threading").Lock()
        q._set = lambda tt, **kw: tt.update(kw)
        bt = types.SimpleNamespace(name="PS5", title_is_mounted=lambda tid: False)
        tc = {"id": "m2", "title_id": "PPSA01234", "register_path": "user-off", "cancel": False}
        real_time = time.time
        clock = [real_time()]
        time.time = lambda: clock.__setitem__(0, clock[0] + 60) or clock[0]
        try:
            q._mount_confirm(tc, bt, "/mnt/ext1/homebrew")
        finally:
            time.time = real_time
        ok("lane: user-off - nothing restarted, the row says to turn on Install all, also when the mount "
           "ends unregistered",
           t3.get("register_path") == "user-off" and not pm3.killed and not pm3.loaded
           and S.SMP_USER_OFF_SENTENCE in m3 and fc3.files == {CFG: V2_OFF}
           and tc.get("state") == "error" and S.SMP_USER_OFF_SENTENCE in (tc.get("msg") or "")
           and "restart the console" not in (tc.get("msg") or ""), (t3, m3, tc.get("msg")))
        pm4 = FakePM()
        t4, m4 = run_lane(S, bridge(S, FakeConsole({CFG: V2_ON}), pm=pm4))
        ok("lane: already - nothing restarted, no register message",
           t4.get("register_path") == "already" and not pm4.killed and not pm4.loaded
           and not [m for m in m4 if "ShadowMount" in m], (t4, m4))
        pm5 = FakePM()
        fc5 = FakeConsole({CFG: V2_ABSENT}, fail=("rename config.ini.part", 1))
        t5, _m5 = run_lane(S, bridge(S, fc5, pm=pm5))
        ok("lane: failed - nothing restarted, config.ini as it was",
           t5.get("register_path") == "failed" and not pm5.killed and fc5.files.get(CFG) == V2_ABSENT,
           (t5, pm5.killed))
        # config.ini missing, config.ini.bak there: the row and the log say so, nothing is written or
        # restarted, and a mount that then does not register says it again.
        pm6 = FakePM()
        fc6 = FakeConsole({CFG + ".bak": V2_ABSENT})
        del SAID[:]
        t6, m6 = run_lane(S, bridge(S, fc6, pm=pm6))
        said6 = list(SAID)
        tm = {"id": "m3", "title_id": "PPSA01234", "register_path": "missing", "cancel": False}
        clock = [real_time()]
        time.time = lambda: clock.__setitem__(0, clock[0] + 60) or clock[0]
        try:
            q._mount_confirm(tm, bt, "/mnt/ext1/homebrew")
        finally:
            time.time = real_time
        ok("lane: config.ini missing and config.ini.bak there - the row and the log say so, nothing written or "
           "restarted, and an unregistered mount says it again",
           t6.get("register_path") == "missing" and S.SMP_MISSING_SENTENCE in m6 and not pm6.killed
           and not pm6.loaded and fc6.files == {CFG + ".bak": V2_ABSENT}
           and not [o for o in fc6.ops if not o.startswith(("read ", "list "))]
           and [x for x in said6 if "config.ini is missing and config.ini.bak is there" in x]
           and tm.get("state") == "error" and S.SMP_MISSING_SENTENCE in (tm.get("msg") or ""),
           (t6, m6, said6[-2:], tm.get("msg")))
        # ...but a config.ini that is there, after an earlier fix, whose read failed once: the row never
        # tells the user to rename config.ini.bak (the original bytes) back over it.
        fc0 = FakeConsole({CFG: V2_ABSENT})
        bridge(S, fc0).ensure_register_path()
        pm7 = FakePM()
        fc7 = FakeConsole(fc0.files, fail=("read config.ini", 1, "none"))
        del SAID[:]
        t7, m7 = run_lane(S, bridge(S, fc7, pm=pm7))
        ok("lane: a config.ini that is there but whose read failed once - unknown; the row and the log never "
           "say it is missing, nothing written or restarted",
           t7.get("register_path") == "unknown" and S.SMP_MISSING_SENTENCE not in m7
           and not [x for x in SAID if "config.ini is missing" in x] and fc7.files == fc0.files
           and not pm7.killed and not pm7.loaded, (t7, m7, SAID[-2:]))
    finally:
        time.sleep = real_sleep


def t_caller(S):
    """H21 runs the register step's unit on a console's own bytes because ONE place writes that file:
    the mount lane. Read from server.py's source, so a second caller cannot be added unseen."""
    import ast
    src = io.open(SERVER_PATH, encoding="utf-8").read()
    tree = ast.parse(src)
    callers = []

    def visit(node, where):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, ast.ClassDef):
                visit(ch, where + [ch.name])
            elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                visit(ch, where + [ch.name])
            else:
                if (isinstance(ch, ast.Call) and isinstance(ch.func, ast.Attribute)
                        and ch.func.attr == "ensure_register_path"):
                    callers.append(".".join(where))
                visit(ch, where)
    visit(tree, [])
    # ...and no call by another spelling: getattr(x, "ensure_register_path") or a name bound to it.
    attrs = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "ensure_register_path"]
    strs = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value == "ensure_register_path"]
    ok("caller: Queue._run_mount is the only code that calls ensure_register_path (the mount lane)",
       callers == ["Queue._run_mount"] and len(attrs) == 1 and not strs, (callers, attrs, strs))


# ------------------------------------------------------------------------------------------------ #
# perturbations                                                                                    #
# ------------------------------------------------------------------------------------------------ #
PERTURBATIONS = [
    ("a version 2 file read as version 1 (the v1 key appended to it again)",
     [("    if version >= 2:\n        hits = [(i, v) for (i, sec, k, v) in keys if sec == \"library\" and k == \"install_all\"]\n",
       "    if False:\n        hits = [(i, v) for (i, sec, k, v) in keys if sec == \"library\" and k == \"install_all\"]\n")],
     ["plan: v2 without install_all - fixed, install_all = 1 right after [library]",
      "plan: a version 1 key is never added to a version 2 file"]),
    ("install_all = 0 written over (taken for absent)",
     [("        if hits:\n            val = hits[-1][1]\n",
       "        if hits and hits[-1][1].lower() in _SMP_TRUE:\n            val = hits[-1][1]\n")],
     ["plan: v2 with install_all = 0 - user-off, nothing written"]),
    ("the read-back of config.ini.part skipped",
     [("            return self.fs_read(p, timeout=10) == data\n", "            return True\n")],
     ["write: a failure injected at each step leaves the original bytes in config.ini"]),
    ("the read-back of the replaced config.ini skipped",
     [("            if self.fs_write(path, new, timeout=20) and self.fs_read(path, timeout=10) == new:\n",
       "            if self.fs_write(path, new, timeout=20):\n")],
     ["write: a failure injected at each step leaves the original bytes in config.ini"]),
    ("no config.ini.bak kept",
     [("            if not put_and_check(bak, original):\n", "            if False:\n")],
     ["write: fixed - config.ini.part written and read back, config.ini.bak kept"]),
    ("nothing written back after a failed replace",
     [("            back = bool(self.fs_write(path, original, timeout=20)) and \\\n",
       "            back = False and \\\n")],
     ["write: a failure injected at each step leaves the original bytes in config.ini"]),
    ("every added line in LF (CRLF lost)",
     [("        if ln.endswith(b\"\\r\\n\"):\n            eol = b\"\\r\\n\"\n",
       "        if ln.endswith(b\"\\r\\n\"):\n            eol = b\"\\n\"\n")],
     ["plan: a CRLF file keeps CRLF on every line"]),
    ("the byte order mark not looked past",
     [("            text = text[len(_UTF8_BOM):]\n", "            pass\n")],
     ["plan: a file with a byte order mark keeps it, and its [config] is read"]),
    ("an install_all = 1 file rewritten as fixed",
     [("                return {\"answer\": \"already\", \"version\": version, \"value\": 1, \"new\": None,\n"
       "                        \"reason\": \"[library] install_all is on\"}\n",
       "                return {\"answer\": \"fixed\", \"version\": version, \"value\": 1, \"new\": bytes(data),\n"
       "                        \"reason\": \"[library] install_all is on\"}\n")],
     ["write: already - nothing written"]),
    ("ShadowMountPlus restarted while a game runs",
     [("            if (self.running_title() or {}).get(\"titleId\"):\n                return \"busy\"\n",
       "            if False:\n                return \"busy\"\n")],
     ["lane: fixed while a game runs on a console that cannot wait"]),
    ("the user-off sentence never said",
     [("                    self._set(t, msg=SMP_USER_OFF_SENTENCE)\n", ""),
      ("                if t.get(\"register_path\") == \"user-off\":\n", "                if False:\n")],
     ["lane: user-off - nothing restarted, the row says to turn on Install all"]),
    ("a duplicate install_all read first-wins",
     [("            val = hits[-1][1]\n", "            val = hits[0][1]\n")],
     ["plan: duplicates - the last install_all decides"]),
    ("a commented install_all taken for a setting",
     [("        if not s or s[:1] in (b\"#\", b\";\"):\n            continue\n",
       "        if not s:\n            continue\n        s = s.lstrip(b\"#; \")\n")],
     ["plan: a commented-out install_all (# or ;) is no setting"]),
    ("a section header with a comment after it not read as one",
     [("            m = _SMP_HEADER.match(s)\n", "            m = _SMP_HEADER.match(s) if s[-1:] == b\"]\" else None\n")],
     ["plan: a section header followed by a comment is that section",
      "write: a section header with a comment (off)", "write: a section header with a comment (on)"]),
    ("a line that starts with [ and is no header let through (its section guessed)",
     [("    if p[\"bad\"]:\n", "    if False:\n")],
     ["plan: a line that starts with [ and is no section header"]),
    ("the first parser's header rule (a header must end in ]; any other [ line ignored)",
     [("            m = _SMP_HEADER.match(s)\n", "            m = _SMP_HEADER.match(s) if s[-1:] == b\"]\" else None\n"),
      ("    if p[\"bad\"]:\n", "    if False:\n")],
     ["write: a section header with a comment (off)", "write: a section header with a comment (on)"]),
    ("a version 1 file's byte order mark dropped from a replaced first line",
     [("        lead = _UTF8_BOM if (first == 0 and p[\"bom\"]) else b\"\"      # the file's BOM stays first\n",
       "        lead = b\"\"\n")],
     ["plan: a version 1 file keeps its byte order mark"]),
    ("an exception at the replace step not followed by a write back",
     [("            if step != \"replace\":\n                return False\n", "            return False\n")],
     ["write: an exception at each step (the replace step included)"]),
    ("config.ini.bak not looked for when config.ini is missing",
     [("            if names is not None and bak_row is not None and not bak_row.get(\"dir\") and cname not in names:\n",
       "            if False:\n")],
     ["write: the console lost between removing config.ini", "lane: config.ini missing and config.ini.bak there",
      "write: missing only when the console's listing has config.ini.bak and no config.ini"]),
    ("a lost read-back said as an original that could not be written back",
     [("                 \"what config.ini holds now could not be confirmed (the console did not answer); the \"\n"
       "                 \"original is kept as %s\" % bak))\n",
       "                 \"the original could NOT be written back; it is kept as %s\" % bak))\n")],
     ["write: the console lost at the last read-back", "write: the console lost between removing config.ini"]),
    ("the missing sentence never said",
     [("                    self._set(t, msg=SMP_MISSING_SENTENCE)\n", ""),
      ("                if t.get(\"register_path\") == \"missing\":\n", "                if False:\n")],
     ["lane: config.ini missing and config.ini.bak there"]),
    ("ensure_register_path called from somewhere other than the mount lane",
     [("        if path == \"/api/cheats/rescan\":\n            if not self._origin_ok():\n",
       "        if path == \"/api/cheats/rescan\":\n            if self.headers.get(\"X-Probe-Register\"):\n"
       "                _bridge_for(srv, self).ensure_register_path()\n            if not self._origin_ok():\n")],
     ["caller: Queue._run_mount is the only code that calls ensure_register_path"]),
    ("ensure_register_path reached by name from another place",
     [("    def restart_shadowmount(self, wait=45):\n",
       "    def restart_shadowmount(self, wait=45):\n        getattr(self, \"ensure_register_path\")\n")],
     ["caller: Queue._run_mount is the only code that calls ensure_register_path"]),
    ("missing said while the folder's listing names config.ini (its read failed once)",
     [("            if names is not None and bak_row is not None and not bak_row.get(\"dir\") and cname not in names:\n",
       "            if names is not None and bak_row is not None and not bak_row.get(\"dir\"):\n")],
     ["write: missing only when the console's listing has config.ini.bak and no config.ini",
      "lane: a config.ini that is there but whose read failed once"]),
    ("missing said whenever config.ini.bak reads (the absence never confirmed)",
     [("            bak_row = (names or {}).get(cname + \".bak\")\n"
       "            if names is not None and bak_row is not None and not bak_row.get(\"dir\") and cname not in names:\n",
       "            bak_row = None\n"
       "            if self.fs_read(self.SMP_CONFIG + \".bak\", timeout=8) is not None:\n")],
     ["write: missing only when the console's listing has config.ini.bak and no config.ini",
      "lane: a config.ini that is there but whose read failed once"]),
    ("a cut-off listing taken as the whole folder (fs_list instead of fs_list_complete)",
     [("                rows = self.fs_list_complete(sdir, timeout=8)\n",
       "                rows = self.fs_list(sdir, timeout=8)\n")],
     ["write: a listing that was cut short before config.ini proves nothing"]),
    ("a restart the game held back forgotten (the next run reads already)",
     [("                    self._smp_restart_owed(t, bridge)\n", "                    pass\n")],
     ["lane: the next mount with no game running restarts it although the file reads already"]),
    ("the game not asked about again at the next mount",
     [("            if (self.running_title() or {}).get(\"titleId\"):\n                return \"busy\"\n",
       "            if (self.running_title() or {}).get(\"titleId\") and not self.__dict__.setdefault(\"_n\", 0):\n"
       "                self._pldmgr._n = getattr(self._pldmgr, \"_n\", 0) + 1\n"
       "                if self._pldmgr._n < 2:\n                    return \"busy\"\n")],
     ["lane: ...and while a game still runs it stays owed"]),
    ("one note for every console",
     [("        return str(c.get(\"console_id\") or c.get(\"id\") or getattr(bridge, \"ip\", \"\") or \"\")\n",
       "        return \"one\"\n")],
     ["lane: a restart owed to one console is not another's"]),
    ("a console that restarted since still owed one",
     [("        if payload_engine.other_boot(owed[key], self._smp_boot(bridge)):\n", "        if False:\n")],
     ["lane: a console that has restarted since is owed nothing"]),
    ("two boot marks a second apart taken for two starts",
     [("        if payload_engine.other_boot(owed[key], self._smp_boot(bridge)):\n",
       "        if owed[key] and self._smp_boot(bridge) and owed[key] != self._smp_boot(bridge):\n")],
     ["lane: ...and one whose boot mark reads a second or two minutes off is the same start"]),
    ("caps.defer not asked for",
     [("        if cst is None or not payload_engine.console_cap(cst, \"defer\"):\n            return False\n",
       "        return False\n")],
     ["lane: a console that can wait is handed the restart"]),
    ("the hand-over without defer=1",
     [("                                                restart=1, defer=1)\n        j = j if isinstance(j, dict) else {}\n",
       "                                                restart=1)\n        j = j if isinstance(j, dict) else {}\n")],
     ["lane: a console that can wait is handed the restart"]),
    ("a hand-over the console refused taken as done",
     [("        if r == \"busy\" and self._smp_hand_restart(t, bridge):\n",
       "        if r == \"busy\" and (self._smp_hand_restart(t, bridge), getattr(self, \"server\", None))[1]:\n")],
     ["lane: ...and one that did not take it on is owed it by this PC"]),
]


def perturb():
    src = io.open(os.path.join(COMPANION, "server.py"), encoding="utf-8").read()
    bad = []
    dry = "--texts" in sys.argv
    for label, reps, reds in PERTURBATIONS:
        t = src
        miss = False
        for old, new in reps:
            n = t.count(old)
            if n != 1:
                bad.append("%s: its replacement matched %d times" % (label, n))
                miss = True
                break
            t = t.replace(old, new)
        if miss:
            print("%-90s UNMATCHED" % label[:90])
            continue
        if dry:
            continue
        d = tempfile.mkdtemp(prefix="pms-smpcfg-p-")
        p = os.path.join(d, "server_under_test.py")
        io.open(p, "w", encoding="utf-8").write(t)
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--server", p, "--json"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        out = r.stdout.decode("utf-8", "replace")
        line = [x for x in out.splitlines() if x.startswith("RESULTS ")]
        res = json.JSONDecoder().raw_decode(line[-1][8:])[0] if line else {}   # (a thread's print can follow it on the line)
        hit = dict((nm, [k for k in res if k.startswith(nm)]) for nm in reds)
        still = [nm for nm in reds if not hit[nm] or any(res.get(k) is not False for k in hit[nm])]
        print("%-90s %s" % (label[:90], "red" if not still else "STILL GREEN: %s" % still))
        if still:
            bad.append(label)
        shutil.rmtree(d, ignore_errors=True)
    recorded = [x[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for x in io.open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
                if x.startswith("# PERTURBED: ")]
    if recorded != [p_[0] for p_ in PERTURBATIONS]:
        bad.append("the # PERTURBED: header lines are not the PERTURBATIONS list")
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), len(bad)))
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


def file_mode(S, path):
    """H21: what the register step would do with the bytes of a saved config.ini - nothing written."""
    with io.open(path, "rb") as f:
        data = f.read()
    p = S.smp_register_plan(data)
    out = {"answer": p["answer"], "version": p["version"], "value": p["value"], "reason": p["reason"],
           "would_write": p["new"] is not None, "bytes": len(data),
           "crlf": b"\r\n" in data, "bom": data.startswith(b"\xef\xbb\xbf")}
    if p["new"] is not None:
        out["added_lines"] = [x.decode("latin-1") for x in (added_lines(data, p["new"]) or [])]
    print(json.dumps(out, indent=1))
    return 0


def main():
    if "--perturb" in sys.argv or "--texts" in sys.argv:
        rc = perturb()
        shutil.rmtree(WORK, ignore_errors=True)
        return rc
    S = _load("server", SERVER_PATH)
    S._real_print = lambda *a, **k: SAID.append(" ".join(str(x) for x in a))
    if "--file" in sys.argv:
        rc = file_mode(S, sys.argv[sys.argv.index("--file") + 1])
        shutil.rmtree(WORK, ignore_errors=True)
        return rc
    for fn in (t_plan, t_write, t_lane, t_caller):
        try:
            fn(S)
        except Exception:                                             # noqa: BLE001
            import traceback
            ok("(no group crashes: %s)" % fn.__name__, False, traceback.format_exc()[-1500:])
    failed = [n for n, good, _d in RESULTS if not good]
    names = [n for n, _g, _d in RESULTS]
    if len(set(names)) != len(names):
        failed.append("(check names are unique)")
        print("FAIL check names are not unique")
    if "--json" in sys.argv:
        print("RESULTS " + json.dumps(dict((n, good) for n, good, _d in RESULTS)))
    shutil.rmtree(WORK, ignore_errors=True)
    if failed:
        print("test_smp_config: %d of %d checks FAILED" % (len(failed), len(RESULTS)))
        return 1
    print("test_smp_config: OK (%d checks)" % len(RESULTS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
