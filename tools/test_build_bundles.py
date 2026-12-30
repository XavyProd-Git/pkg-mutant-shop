#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PERTURBED: web_bundle.h written straight to its own name -> stopped: a generator that dies half way never leaves its half file as web_bundle.h; final: a generator that dies in the step the ELF is made from stops the build
# PERTURBED: cheat_bundle.h and cheats.pack written straight to their own names -> stopped: a generator that dies half way never leaves its half file as cheat_bundle.h; final: a generator that dies in the step the ELF is made from stops the build
# PERTURBED: a bundle kept whatever its age -> stale: web_bundle.h older than its generator is made again; stale: cheat_bundle.h older than its generator is made again
# PERTURBED: a bundle kept because it is there, whole or not -> empty: a 0-byte web_bundle.h newer than its generator is made again; cut off: the first half of web_bundle.h
# PERTURBED: a bundle kept because it is not empty -> cut off: the first half of web_bundle.h; cut off: the first half of cheat_bundle.h
# PERTURBED: nothing made before the syntax pass -> fresh: with no bundle at all both are made before the syntax pass
# PERTURBED: both made again whatever is there -> kept: a whole bundle newer than its generator is not made again
# PERTURBED: the temporary files left behind -> stopped: ...the build says ABORT, stops before the syntax pass and leaves no temporary file
# PERTURBED: what a killed build left never removed -> killed: the next build removes what it left; running: ...and goes with the first build after that one ended
# PERTURBED: every other build's folder removed, its process there or not -> running: the folder of a build that still runs is left alone
# PERTURBED: the temporary folder without its .gitignore -> killed: what a killed build leaves is no change to the repository
# PERTURBED: the step the ELF is made from keeps a bundle that looks current -> final: the bundles the ELF embeds are made from web/ and assets/cheats as they are then
"""THE PS5 BUILD'S GENERATED BUNDLES, IN EVERY STATE A CHECKOUT CAN HOLD THEM.

ps5-app/onconsole/build-wsl.sh embeds the page and the cheat library through two generated headers,
web_bundle.h and cheat_bundle.h (with its cheats.pack). They are gitignored, server.c includes both,
and the script's first step is a syntax pass over server.c - so it makes them first when they are
missing, cut off or older than their generator, and makes both again right before it links.

WHY THIS EXISTS. A build that was stopped while a generator was writing left an empty or cut-off
bundle that was NEWER than its generator. It was kept, and every later build stopped in the syntax pass
("use of undeclared identifier 'WEB_FILES_COUNT'") until someone deleted the file by hand. Each
bundle is written in a folder of that build's own now and renamed when it is whole, and one that is not
whole is made again. A build that is killed outright cannot remove its folder (up to 48 MB), so the next
build does, and the folder keeps itself out of `git status` until then - tools/release.py refuses a tree
with anything new in it. Nothing else in the suite runs the script over a bundle that is already there:
the link gate of tools/ready_check.py starts from none.

HOW. The script's own lines - everything up to the end of its syntax pass, then the two commands that
make the bundles again - are run by a real bash in a temporary folder laid out like the repository,
with the real generators over a two-file page and a four-file cheat library. The compiler is a stand-in
that asks what the syntax pass asks of the bundles: both there, whole, with the names server.c uses. A
generator that dies half way is one that writes the start of its file(s) and exits 3; a killed build is
one that gets a SIGKILL at that moment. What git says is asked of git, in a repository made in that
folder with this one's .gitignore.
Needs git and bash - on Windows the one Git brings, so no WSL and no console SDK. Nothing in the
repository is written.

    python tools/test_build_bundles.py              # everything (under half a minute)
    python tools/test_build_bundles.py --perturb    # break a copy of the script once per PERTURBATIONS
                                                    # row; each named check must go red (a few minutes)
"""
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ONC = os.path.join(ROOT, "ps5-app", "onconsole")
SCRIPT = os.path.join(ONC, "build-wsl.sh")
GENS = {"web_bundle.h": "gen_web_bundle.py", "cheat_bundle.h": "gen_cheat_bundle.py"}
OUTS = ("web_bundle.h", "cheat_bundle.h", "cheats.pack")

# What the syntax pass needs of the bundles, and the line it stops with when one is not whole.
CLANG = r'''#!/usr/bin/env bash
echo syntax >> "$PMS_BUNDLES_LOG"
for pair in web_bundle.h:WEB_FILES_COUNT cheat_bundle.h:CHEAT_FILES_COUNT; do
  f="${pair%%:*}"; sym="${pair#*:}"
  if ! grep -q "$sym" "$f" 2>/dev/null || [ "$(tail -n 1 "$f" | tr -d '\r')" != "#endif" ]; then
    echo "$f: error: use of undeclared identifier '$sym'"; exit 1
  fi
done
'''
# python3 as the script calls it. While <log>.kill is there, the build that called it is killed (no trap
# runs) when the generator ends - with the generator below that is with a half file written.
PY3 = r'''#!/usr/bin/env bash
echo "gen:$(basename "$1")" >> "$PMS_BUNDLES_LOG"
if [ -e "$PMS_BUNDLES_LOG.kill" ]; then "@PY@" "$@"; kill -9 "$PPID"; exit 0; fi
exec "@PY@" "$@"
'''
DIES = ("import sys\n"
        "for p in sys.argv[2:]:\n"
        "    with open(p, 'wb') as f:\n"
        "        f.write(b'/* AUTO-GENERATED - the first half of')\n"
        "sys.exit(3)\n")


def find_bash():
    """A bash that runs scripts here: Git's on Windows (never System32's, which is WSL's door)."""
    if os.name != "nt":
        return shutil.which("bash")
    git = shutil.which("git")
    if git:
        r = subprocess.run([git, "--exec-path"], capture_output=True, encoding="utf-8", errors="replace")
        d = (r.stdout or "").strip()
        while d and os.path.dirname(d) != d:
            for rel in (("bin", "bash.exe"), ("usr", "bin", "bash.exe")):
                p = os.path.join(d, *rel)
                if os.path.isfile(p):
                    return p
            d = os.path.dirname(d)
    return None


def unix(p):
    """The path as that bash spells it, safe inside a PATH."""
    p = os.path.abspath(p).replace("\\", "/")
    return "/%s%s" % (p[0].lower(), p[2:]) if os.name == "nt" else p


def script_parts(text):
    """(everything up to the end of the syntax pass, the later commands that make a bundle, why not)."""
    lines = text.splitlines()
    code = [not ln.lstrip().startswith("#") for ln in lines]
    syn = next((i for i, ln in enumerate(lines) if code[i] and "-fsyntax-only" in ln), None)
    end = next((i for i in range(syn or 0, len(lines)) if syn is not None and lines[i].strip() == "done"), None)
    if end is None:
        return None, None, "the script has no syntax pass (a loop running -fsyntax-only, closed by `done`)"
    later = [ln for i, ln in enumerate(lines[end + 1:], end + 1)
             if code[i] and re.search(r"\b(?:gen|make)_(?:web|cheat)_bundle\b", ln)]
    if len(later) != 2 or any(ln.endswith("\\") for ln in later):
        return None, None, "the step before the link is not two one-line commands: %r" % later
    return "\n".join(lines[:end + 1]) + "\n", "\n".join(later) + "\n", ""


class Tree(object):
    """A folder laid out like the repository, with what the script's first part reads and a home that
    holds the stand-in compiler."""

    def __init__(self, work, bash, first, later):
        self.work, self.bash = work, bash
        self.onc = os.path.join(work, "repo", "ps5-app", "onconsole")
        self.log = os.path.join(work, "log.txt")
        self.put("repo/web/index.html", "<!doctype html><title>shop</title>\n")
        self.put("repo/web/config.js", "var PMS={};\n")
        for i, sub in enumerate(("json", "mc4", "shn", "patches")):
            self.put("repo/assets/cheats/%s/CUSA0000%d_01.00.%s" % (sub, i, "xml" if sub == "patches" else sub), "x%d" % i)
        self.put("home/sdk/ps5-payload-sdk/bin/prospero-clang", CLANG, True)
        self.put("bin/python3", PY3.replace("@PY@", sys.executable.replace("\\", "/")), True)
        with io.open(os.path.join(ROOT, ".gitignore"), encoding="utf-8") as f:
            self.put("repo/.gitignore", f.read())
        self.git("init", "-q")
        self.put("repo/ps5-app/onconsole/first.sh", first + 'echo "@@PASSED"\n')
        self.put("repo/ps5-app/onconsole/whole.sh", first + 'echo "@@PASSED"\n' + later + 'echo "@@LINK"\n')
        for g in GENS.values():
            self.real(g)

    def put(self, rel, text, executable=False):
        p = os.path.join(self.work, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        if executable:
            os.chmod(p, 0o755)
        return p

    def path(self, name):
        return os.path.join(self.onc, name)

    def real(self, gen):
        shutil.copyfile(os.path.join(ONC, gen), self.path(gen))
        os.utime(self.path(gen), (1.6e9, 1.6e9))             # older than any bundle made here

    def dies(self, gen):
        with io.open(self.path(gen), "w", encoding="utf-8", newline="\n") as f:
            f.write(DIES)
        os.utime(self.path(gen), (1.6e9, 1.6e9))

    def age(self, name, when):
        os.utime(self.path(name), (when, when))

    def read(self, name):
        try:
            with open(self.path(name), "rb") as f:
                return f.read()
        except OSError:
            return None

    def state(self):
        return dict((n, (self.read(n), os.stat(self.path(n)).st_mtime_ns if self.read(n) is not None else 0))
                    for n in OUTS)

    def back(self, good):
        """The three bundles as they were in `good` and nothing beside them - so that what one broken state
        leaves does not redden the checks after it."""
        for n in self.left():
            shutil.rmtree(self.path(n), ignore_errors=True)
        for n in OUTS:
            if self.read(n) != good[n][0]:
                with open(self.path(n), "wb") as f:
                    f.write(good[n][0])

    def left(self):
        """What lies in the folder beside the generators, the two scripts and the bundles."""
        known = set(OUTS) | set(GENS.values()) | {"first.sh", "whole.sh", "__pycache__"}
        return sorted(set(os.listdir(self.onc)) - known)

    def git(self, *args):
        """What git prints about the folder's repository, with no setting of this machine's."""
        env = dict((k, v) for k, v in os.environ.items() if not k.upper().startswith(("GIT_", "XDG_")))
        env.update(HOME=os.path.join(self.work, "home"), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
        r = subprocess.run([shutil.which("git") or "git", "-C", os.path.join(self.work, "repo")] + list(args),
                           capture_output=True, encoding="utf-8", errors="replace", env=env, timeout=120)
        return r.stdout if r.returncode == 0 else "git %s: rc %d %s" % (args[0], r.returncode, r.stderr)

    def changes(self):
        """Every file git calls new or changed there."""
        return self.git("status", "--porcelain", "--untracked-files=all").splitlines()

    def run(self, script="first.sh", kill=False):
        """(rc, the output, [what ran: "gen:<generator>" / "syntax"]) of one build."""
        if os.path.exists(self.log):
            os.unlink(self.log)
        if kill:
            self.put("log.txt.kill", "")
        elif os.path.exists(self.log + ".kill"):
            os.unlink(self.log + ".kill")
        env = dict((k, v) for k, v in os.environ.items() if not k.upper().startswith("PMS_"))
        env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        boot = 'export HOME="$1" PMS_BUNDLES_LOG="$2" PATH="$3:/usr/bin:/bin:$PATH"; exec bash "$4"'
        r = subprocess.run([self.bash, "-c", boot, "build", unix(os.path.join(self.work, "home")), unix(self.log),
                            unix(os.path.join(self.work, "bin")), unix(self.path(script))],
                           capture_output=True, env=env, timeout=300)
        ran = []
        if os.path.exists(self.log):
            with io.open(self.log, encoding="utf-8") as f:
                ran = f.read().split()
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace"), ran


def whole(data):
    return bool(data) and data.replace(b"\r\n", b"\n").endswith(b"\n#endif\n")


class Suite(object):
    def __init__(self, text, quiet=False):
        self.text, self.quiet, self.n, self.fails = text, quiet, 0, []

    def ok(self, cond, what, why=""):
        self.n += 1
        if not cond:
            self.fails.append(what)
        if not self.quiet:
            print("  %s %s%s" % ("ok  " if cond else "FAIL", what, ("  - " + str(why)[:600]) if (why and not cond) else ""))
        return bool(cond)

    def run_all(self):
        bash = find_bash()
        if not self.ok(bash is not None, "a bash is here to run the script's lines (on Windows: the one Git installs)"):
            return
        first, later, why = script_parts(self.text)
        if not self.ok(first is not None, "the script's first part and its step before the link are read", why):
            return
        work = tempfile.mkdtemp(prefix="pms-bundles-")
        try:
            self.cases(Tree(work, bash, first, later))
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def passed(self, r):
        return r[0] == 0 and "@@PASSED" in r[1] and "syntax" in r[2]

    def cases(self, t):
        ok = self.ok
        # ---- no bundle, then two whole ones
        r = t.run()
        ok(self.passed(r) and r[2][:2] == ["gen:gen_web_bundle.py", "gen:gen_cheat_bundle.py"] and
           all(whole(t.read(n)) for n in GENS) and t.read("cheats.pack") == b"x0x1x3x2" and not t.left(),
           "fresh: with no bundle at all both are made before the syntax pass", (r, t.left()))
        for n in GENS:
            if not whole(t.read(n)):                         # (a script that makes none: the rest needs a start)
                t.put("repo/ps5-app/onconsole/" + n, "/* x */\n#endif\n")
        if t.read("cheats.pack") is None:
            t.put("repo/ps5-app/onconsole/cheats.pack", "x")
        good = t.state()
        r = t.run()
        ok(self.passed(r) and not [x for x in r[2] if x.startswith("gen:")] and t.state() == good,
           "kept: a whole bundle newer than its generator is not made again - not a byte of it, nor its time", r)

        # ---- one bundle in a bad state at a time: it is made again, the other is not
        def again(label, spoil):
            for n, gen in sorted(GENS.items(), reverse=True):
                for m in GENS:
                    if not whole(t.read(m)):
                        t.put("repo/ps5-app/onconsole/" + m, good[m][0].decode("utf-8"))
                for m in OUTS:
                    t.age(m, 1.7e9)
                spoil(n)
                before = t.state()
                r = t.run()
                other = [m for m in GENS if m != n][0]
                ok(self.passed(r) and [x for x in r[2] if x.startswith("gen:")] == ["gen:" + gen] and
                   t.read(n) == good[n][0] and t.state()[other] == before[other] and not t.left(),
                   label % n, (r, t.left()))

        def stale(n):
            with open(t.path(n), "wb") as f:
                f.write(b"/* an older generator's bundle */\n#endif\n")
            t.age(n, 1.5e9)                                  # ...and older than the generator

        def empty(n):
            open(t.path(n), "wb").close()
            t.age(n, 1.7e9)

        def cut(n):
            with open(t.path(n), "wb") as f:
                f.write(good[n][0][:len(good[n][0]) // 2])
            t.age(n, 1.7e9)
        again("stale: %s older than its generator is made again", stale)
        again("empty: a 0-byte %s newer than its generator is made again - the build a stopped one left behind goes on",
              empty)
        again("cut off: the first half of %s, newer than its generator, is made again", cut)

        # ---- a generator that dies half way: nothing it wrote is ever the bundle
        said = []
        for n, gen in sorted(GENS.items(), reverse=True):
            same = []
            for had in (True, False):
                for m in OUTS:
                    t.age(m, 1.7e9)
                mine = [n] if n == "web_bundle.h" else [n, "cheats.pack"]
                if had:
                    stale(n)
                else:
                    for m in mine:
                        os.unlink(t.path(m))
                t.dies(gen)
                before = t.state()
                r = t.run()
                same.append(t.state() == before)
                said.append(r[0] == 1 and "ABORT: could not make %s" % n in r[1] and "syntax" not in r[2] and not t.left())
                t.real(gen)
                r = t.run()                                  # ...and the next build, with a generator that lives
                same.append(self.passed(r) and t.read(n) == good[n][0] and t.read("cheats.pack") == good["cheats.pack"][0])
                t.back(good)
            ok(all(same), "stopped: a generator that dies half way never leaves its half file as %s - what was there "
               "(a bundle, or none) still is, and the next build goes on" % n, same)
        ok(all(said), "stopped: ...the build says ABORT, stops before the syntax pass and leaves no temporary file", said)

        # ---- a build killed outright: no trap runs, so the next build clears up after it
        kept, gone = [], []
        for n, gen in sorted(GENS.items(), reverse=True):
            os.unlink(t.path(n))
            was = t.changes()
            t.dies(gen)
            r = t.run(kill=True)
            left = t.left()
            kept.append(r[0] != 0 and "ABORT" not in r[1] and r[2] == ["gen:" + gen] and len(left) == 1 and
                        t.read(n) is None and "?? ps5-app/onconsole/" + gen in was and t.changes() == was or
                        (r, left, sorted(set(t.changes()) ^ set(was))))
            t.real(gen)
            r = t.run()
            gone.append(self.passed(r) and t.read(n) == good[n][0] and not t.left() or (r, t.left()))
            t.back(good)
        ok(kept == [True, True], "killed: what a killed build leaves is no change to the repository - one folder of its "
           "own, beside no half bundle", kept)
        ok(gone == [True, True], "killed: the next build removes what it left, and goes on", gone)

        # ---- ...and only after one that is gone
        other = subprocess.Popen([t.bash, "-c", "echo $$; read x"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            theirs = "bundles.tmp.%d" % int(other.stdout.readline())
            t.put("repo/ps5-app/onconsole/%s/web_bundle.h" % theirs, "/* half")
            r = t.run()
            ok(self.passed(r) and t.left() == [theirs] and os.listdir(t.path(theirs)) == ["web_bundle.h"],
               "running: the folder of a build that still runs is left alone, the one of this build gone", (r, t.left()))
        finally:
            other.communicate(b"\n", timeout=60)
        r = t.run()
        ok(self.passed(r) and not t.left(), "running: ...and goes with the first build after that one ended", (r, t.left()))
        t.back(good)

        # ---- the step the ELF is made from: always made again, and by the same way
        page = "<!doctype html><title>shop</title><p>changed</p>\n"
        t.put("repo/web/index.html", page)
        t.put("repo/assets/cheats/json/CUSA00009_01.00.json", "new")
        for m in OUTS:
            t.age(m, 1.7e9)
        r = t.run("whole.sh")
        ok(self.passed(r) and "@@LINK" in r[1] and r[2] == ["syntax", "syntax", "gen:gen_web_bundle.py", "gen:gen_cheat_bundle.py"]
           and hashlib.sha256(page.encode("utf-8")).hexdigest().encode("ascii") in (t.read("web_bundle.h") or b"")
           and b"new" in (t.read("cheats.pack") or b"") and not t.left(),
           "final: the bundles the ELF embeds are made from web/ and assets/cheats as they are then, current or not", r)
        res = []
        for n, gen in sorted(GENS.items(), reverse=True):
            for m in OUTS:
                t.age(m, 1.7e9)
            before = dict((m, t.read(m)) for m in OUTS)
            t.dies(gen)
            r = t.run("whole.sh")
            t.real(gen)
            mine = [n] if n == "web_bundle.h" else [n, "cheats.pack"]
            res.append(r[0] == 1 and "ABORT" in r[1] and "@@LINK" not in r[1] and not t.left() and
                       all(t.read(m) == before[m] for m in mine))
            for m in mine:
                with open(t.path(m), "wb") as f:
                    f.write(before[m] or b"")
        ok(all(res), "final: a generator that dies in the step the ELF is made from stops the build before the link, and "
           "the whole bundle is still the bundle", res)


# --------------------------------------------------------------------------------------------- #
# Perturbations                                                                                   #
# --------------------------------------------------------------------------------------------- #
_WEB_TMP = '"$BUNDLE_TMP/web_bundle.h" \\\n    && mv -f "$BUNDLE_TMP/web_bundle.h" "$HERE/web_bundle.h"\n'
_CHEAT_TMP = ('"$BUNDLE_TMP/cheat_bundle.h" "$BUNDLE_TMP/cheats.pack" \\\n'
              '    && mv -f "$BUNDLE_TMP/cheats.pack" "$HERE/cheats.pack" \\\n'
              '    && mv -f "$BUNDLE_TMP/cheat_bundle.h" "$HERE/cheat_bundle.h"\n')
_GONE = '! kill -0 "${d##*.}" 2>/dev/null'
_WHOLE = '[ "$(tail -n 1 "$1" 2>/dev/null | tr -d \'\\r\\000\')" = "#endif" ]'
_STOPPED = "stopped: a generator that dies half way never leaves its half file as "
_FINAL_STOP = "final: a generator that dies in the step the ELF is made from stops the build"
PERTURBATIONS = [
    # (what, [(old, new)], the checks that must go red)
    ("web_bundle.h written straight to its own name", [(_WEB_TMP, '"$HERE/web_bundle.h"\n')],
     [_STOPPED + "web_bundle.h", _FINAL_STOP]),
    ("cheat_bundle.h and cheats.pack written straight to their own names",
     [(_CHEAT_TMP, '"$HERE/cheat_bundle.h" "$HERE/cheats.pack"\n')], [_STOPPED + "cheat_bundle.h", _FINAL_STOP]),
    ("a bundle kept whatever its age", [(' && [ ! "$2" -nt "$1" ]', "")],
     ["stale: web_bundle.h older than its generator is made again", "stale: cheat_bundle.h older than its generator is made again"]),
    ("a bundle kept because it is there, whole or not", [(_WHOLE, '[ -f "$1" ]')],
     ["empty: a 0-byte web_bundle.h newer than its generator is made again", "cut off: the first half of web_bundle.h"]),
    ("a bundle kept because it is not empty", [(_WHOLE, '[ -s "$1" ]')],
     ["cut off: the first half of web_bundle.h", "cut off: the first half of cheat_bundle.h"]),
    ("nothing made before the syntax pass", [('if ! bundle_kept "$HERE/web_bundle.h"', 'if false && bundle_kept "$HERE/web_bundle.h"'),
                                              ('if ! bundle_kept "$HERE/cheat_bundle.h"', 'if false && bundle_kept "$HERE/cheat_bundle.h"')],
     ["fresh: with no bundle at all both are made before the syntax pass"]),
    ("both made again whatever is there", [('if ! bundle_kept "$HERE/web_bundle.h"', 'if true || bundle_kept "$HERE/web_bundle.h"'),
                                            ('if ! bundle_kept "$HERE/cheat_bundle.h"', 'if true || bundle_kept "$HERE/cheat_bundle.h"')],
     ["kept: a whole bundle newer than its generator is not made again"]),
    ("the temporary files left behind", [("trap 'rm -rf ", "trap ': ")],
     ["stopped: ...the build says ABORT, stops before the syntax pass and leaves no temporary file"]),
    ("what a killed build left never removed", [(_GONE, "false")],
     ["killed: the next build removes what it left", "running: ...and goes with the first build after that one ended"]),
    ("every other build's folder removed, its process there or not", [(_GONE, "true")],
     ["running: the folder of a build that still runs is left alone"]),
    ("the temporary folder without its .gitignore", [("echo '*' > ", "echo '*' > /dev/null # ")],
     ["killed: what a killed build leaves is no change to the repository"]),
    ("the step the ELF is made from keeps a bundle that looks current",
     [('\nmake_web_bundle || { echo "ABORT: could not regenerate', '\nbundle_kept "$HERE/web_bundle.h" "$HERE/gen_web_bundle.py" || '
       'make_web_bundle || { echo "ABORT: could not regenerate')],
     ["final: the bundles the ELF embeds are made from web/ and assets/cheats as they are then"]),
]


def header_lines():
    with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
        return [ln[len("# PERTURBED: "):].split(" -> ")[0].strip() for ln in f if ln.startswith("# PERTURBED: ")]


def perturb_one(text, row):
    """(is it red as it must be, the line to print) for one row."""
    what, reps, want = row
    counts = [text.count(old) for old, _ in reps]
    if counts != [1] * len(reps):
        return False, "  UNMATCHED: %s (%r matches)" % (what, counts)
    for old, new in reps:
        text = text.replace(old, new)
    s = Suite(text, quiet=True)
    s.run_all()
    green = [w for w in want if not any(f.startswith(w) for f in s.fails)]
    return not green, "  %-4s %s%s" % ("MISS" if green else "red", what, " - still green: %r (red: %r)" % (
        green, s.fails[:3]) if green else "")


def perturb(text):
    bad = 0
    with ThreadPoolExecutor(4) as pool:                      # each row in a folder of its own
        for red, line in pool.map(lambda row: perturb_one(text, row), PERTURBATIONS):
            print(line)
            bad += not red
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), bad))
    return 1 if bad else 0


def main(argv):
    with io.open(SCRIPT, encoding="utf-8", newline="") as f:
        text = f.read()
    if "--perturb" in argv:
        return perturb(text)
    print("test_build_bundles (%s)" % os.path.relpath(SCRIPT, ROOT).replace("\\", "/"))
    s = Suite(text)
    names, rows = header_lines(), [p[0] for p in PERTURBATIONS]
    s.ok(names == rows, "self: the '# PERTURBED:' lines name exactly the PERTURBATIONS rows", sorted(set(names) ^ set(rows)))
    s.run_all()
    print("test_build_bundles: %s (%d checks%s)" % ("OK" if not s.fails else "FAILED", s.n,
                                                     ", %d failed" % len(s.fails) if s.fails else ""))
    return 1 if s.fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
