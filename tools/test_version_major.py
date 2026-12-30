# -*- coding: utf-8 -*-
"""Gate: every version comparator ranks 4.0.0 above 3.99.x - in this tree AND in 3.99.5's (G2).

A major bump is the one release a comparator that reads text instead of numbers gets wrong: "4.0.0"
against "3.99.5" happens to sort right as text, but "3.100.0" against "3.99.5" and "4.0.0" against
"4.0" do not, and a final release must outrank its own pre-release. A mixed fleet keeps 3.99.5's
comparators running (a second PC not yet updated, a console still on the old payload), so 3.99.5's
copies are loaded from commit 8401f8a and must rank 4.0.0 above 3.99.5 too - that is what offers
those machines the update at all.

THE COMPARATORS, each run as its own code (never a second copy of the rule):
  * companion/payloads.py  version_cmp, newer_than, same_version, version_tuple   (this tree, 3.99.5)
  * companion/server.py    self_update_once - the exe's "is GitHub's release newer than VERSION?" -
                           lifted out and run with every outside call stubbed (no network, nothing
                           replaced); plus a source gate: every comparison of VERSION goes through
                           payload_engine's rule, never an ordering operator             (this tree, 3.99.5)
  * tools/release.py       zip_changelog's newest-first order, main()'s version shape, check_version
  * web/index.html         rule V - phbNewer, phbVerSame - and verNewer, phbSelfCheck (the page's own
                           "is there a newer shop?"), lifted out and run under node      (this tree, 3.99.5)
  * ps5-app/onconsole/server.c   ver_cmp, pc_ver_cmp                                  (this tree, 3.99.5)
  * ps4-app/onconsole            ver_cmp (github_lane.h, the copy server_ps4.c includes), pc_better,
                                 and c6_thread's "ver_cmp(ver, SHOP_VERSION) != 1" - whether a PS4
                                 hands over to a newer shop found in /data/payloads       (this tree, 3.99.5)
    The C is lifted by text and compiled with gcc in WSL (the host gcc when there is no WSL).
  * the stamp: companion/server.py VERSION and every site tools/stamp_version.py writes (server.c,
    server_ps4.c, web/index.html APP_VERSION, ps5-app/homebrew.js, the README badge), read with
    stamp_version's own patterns, all equal; and tools/release.py's check_version agrees.
  * "VERSION is 4.0.0 or later" - red until the version is bumped; --pre-bump skips that one check only.

    python tools/test_version_major.py              # every check
    python tools/test_version_major.py --pre-bump   # every check but "VERSION is 4.0.0 or later"
    python tools/test_version_major.py --perturb    # break each comparator family in a temp copy
                                                    # (a per-character string compare) and require
                                                    # its checks to go red

Offline: no network, no console, nothing written outside a temporary folder. PMS_TEST_MODE=1 and a
temporary PMS_CONFIG are set for this process and everything it starts.
"""
# PERTURBED: payloads.version_cmp (this tree) replaced by a per-character string compare, in a temp copy -> py cur: version_cmp('4.0.0', '4.0') == 0 (and its newer_than / same_version checks)
# PERTURBED: payloads.version_cmp (3.99.5) replaced by a per-character string compare, in a temp copy -> py 3.99.5: version_cmp('4.0.0', '4.0') == 0 (and its newer_than / same_version checks)
# PERTURBED: self_update_once (this tree) asks tag.lstrip("vV") > VERSION instead of newer_than -> exe cur: running 3.99.5, release v3.100.0 -> update True
# PERTURBED: self_update_once (3.99.5) asks tag.lstrip("vV") > VERSION instead of newer_than -> exe 3.99.5: running 3.99.5, release v3.100.0 -> update True
# PERTURBED: tools/release.py zip_changelog sorts by the version text instead of its numbers -> release: zip_changelog lists the notes newest first by number
# PERTURBED: phbNewer (this tree) returns String(a)>String(b) -> page cur: phbNewer('4.0.0', '4.0.0-beta') == True (and phbSelfCheck's offers)
# PERTURBED: phbVerSame (this tree) returns String(a)===String(b) -> page cur: phbVerSame('4.0.0', '4.0') == True
# PERTURBED: verNewer (this tree) returns String(a)>String(b) -> page cur: verNewer('3.100.0', '3.99.5') == True
# PERTURBED: phbNewer (3.99.5) returns String(a)>String(b) -> page 3.99.5: phbNewer('4.0.0', '4.0.0-beta') == True (and phbSelfCheck's offers)
# PERTURBED: ver_cmp in server.c (this tree) returns strcmp's sign -> c ps5 cur: ver_cmp('4.0.0', '4.0') == 0 (and pc_ver_cmp)
# PERTURBED: ver_cmp in github_lane.h (this tree) returns strcmp's sign -> c ps4 cur: ver_cmp('4.0.0', '4.0') == 0 (and pc_better, c6)
# PERTURBED: ver_cmp in server.c (3.99.5) returns strcmp's sign -> c ps5 3.99.5: ver_cmp('4.0.0', '4.0') == 0 (and pc_ver_cmp)
# PERTURBED: ver_cmp in github_lane.h (3.99.5) returns strcmp's sign -> c ps4 3.99.5: ver_cmp('4.0.0', '4.0') == 0 (and pc_better, c6)
# PERTURBED: c6_thread's condition (this tree) asks strcmp(ver, SHOP_VERSION) <= 0 -> c ps4 cur: c6 found 3.100.0, running 3.99.5 -> hands over
# PERTURBED: c6_thread's condition (3.99.5) asks strcmp(ver, SHOP_VERSION) <= 0 -> c ps4 3.99.5: c6 found 3.100.0, running 3.99.5 -> hands over
# PERTURBED: ps5-app/homebrew.js read as 3.99.4 (in memory) -> stamp: ps5-app/homebrew.js version equals VERSION 3.99.5
# PERTURBED: VERSION read as 3.99.5 (the tree before the bump) -> bump: VERSION is 4.0.0 or later
# PERTURBED: companion/server.py's text (in memory) gains `if tag.lstrip("vV") > VERSION:` -> exe cur: no ordering operator and no other comparator takes VERSION
import argparse
import ast
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True                  # nothing of this test lands in tools/__pycache__

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE_COMMIT = "8401f8a"                         # 3.99.5, the last release
TARGET = "4.0.0"

# TEST MODE FOR EVERYTHING THIS IMPORTS OR STARTS, set before any import of the app's code: a
# temporary folder holds the config and the roots it names, and is removed at the end.
_TMP = tempfile.mkdtemp(prefix="pms-vmajor-")
_CFG_DIR = os.path.join(_TMP, "cfg")
_ROOTS = os.path.join(_TMP, "roots")
os.makedirs(_CFG_DIR)
os.makedirs(_ROOTS)
with io.open(os.path.join(_CFG_DIR, "config.json"), "w", encoding="utf-8") as _f:
    json.dump({"library": {"main_root": _ROOTS, "local_paths": []}, "payloads": {"root": _ROOTS}},
              _f, indent=2)
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")

sys.path.insert(0, HERE)
from ps4_sync_cheat_core import defn                           # noqa: E402

# ---------------------------------------------------------------------------------------------------
# The cases. (a, b, rule) - rule is the version rule's answer for "a against b": 1 newer, -1 older,
# 0 the same release. Every case is also asked the other way round.
# ---------------------------------------------------------------------------------------------------
CASES = [
    ("4.0.0", "3.99.5", 1),
    ("4.0.0", "3.100.0", 1),
    ("4.0.1", "4.0.0", 1),
    ("4.0.0", "4.0", 0),
    ("4.0.0", "4.0.0-beta", 1),
    ("4.0.0-beta.1", "4.0.0", -1),
    ("3.99.5", "4.0.0", -1),
    # A per-character compare gets "4.0.0" against "3.100.0" right by luck ('4' > '3'); these two
    # it gets wrong, so they are what really rules a text compare out.
    ("3.100.0", "3.99.5", 1),
    ("10.0.0", "4.0.0", 1),
    # The shapes the lanes really see: a GitHub tag against a stamped version.
    ("v4.0.0", "3.99.5", 1),
    ("v4.0.0", "v3.99.5", 1),
    ("v4.0.0", "4.0.0", 0),
    # Measured on 3.99.5's payloads.version_cmp before 4.0.0 began.
    ("4.0.0-beta.1", "3.99.5", 1),
]


def _ordered_pairs():
    seen, out = set(), []
    for a, b, r in CASES:
        for x, y, e in ((a, b, r), (b, a, -r)):
            if (x, y) not in seen:
                seen.add((x, y))
                out.append((x, y, e))
    return out


PAIRS = _ordered_pairs()
_DOTTED = re.compile(r"^[0-9]+(\.[0-9]+)*$")
# verNewer and release.py only ever see plain dotted numbers (release.py refuses any other version).
DOTTED = [bool(_DOTTED.match(a) and _DOTTED.match(b)) for a, b, _e in PAIRS]


def _self_pairs():
    """(running VERSION, release tag, update expected) for every ordered pair: the release is `a`
    (a tag, so "v" in front), the build that runs is `b` (a stamped version, never a "v")."""
    seen, out = set(), []
    for a, b, e in PAIRS:
        tag = a if a.startswith("v") else "v" + a
        run = b[1:] if b.startswith("v") else b
        if (run, tag) not in seen:
            seen.add((run, tag))
            out.append((run, tag, e == 1))
    return out


SELF_PAIRS = _self_pairs()

# release.py's notes, and the order zip_changelog must list them in (newest first, by number).
REL_NOTES = ["3.99.5", "3.100.0", "4.0.0", "4.0.1", "10.0.0"]
REL_ORDER = ["10.0.0", "4.0.1", "4.0.0", "3.100.0", "3.99.5"]

# ---------------------------------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------------------------------


class Results(object):
    def __init__(self):
        self.rows = []                  # (family, label, ok, detail)

    def ok(self, family, label, cond, detail=""):
        self.rows.append((family, label, bool(cond), "" if cond else str(detail)))
        return bool(cond)

    def failed(self, family=None):
        return [r for r in self.rows if not r[2] and (family is None or r[0] == family)]

    def count(self, family=None):
        return len([r for r in self.rows if family is None or r[0] == family])


def _tmpdir(name):
    d = os.path.join(_TMP, name)
    if not os.path.isdir(d):
        os.makedirs(d)
    return d


def _write(path, data):
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    if isinstance(data, str):
        data = data.encode("utf-8")
    with io.open(path, "wb") as f:
        f.write(data)


def _read(path):
    with io.open(path, "rb") as f:
        return f.read()


def _text(path):
    with io.open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def git_show(rel):
    """3.99.5's copy of one file, as bytes, or None."""
    try:
        r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (BASE_COMMIT, rel)],
                           capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


BASE_FILES = ("companion/payloads.py", "companion/netlane.py", "companion/server.py",
              "web/index.html", "ps5-app/onconsole/server.c", "ps4-app/onconsole/server_ps4.c",
              "ps4-app/onconsole/github_lane.h")


def load_base(res):
    """3.99.5's files into a temporary tree, read-only from git. {rel: path} or None."""
    base = _tmpdir("base")
    out = {}
    for rel in BASE_FILES:
        data = git_show(rel)
        if not res.ok("setup", "git show %s:%s" % (BASE_COMMIT, rel), data is not None,
                      "3.99.5's copy could not be read from git"):
            return None
        p = os.path.join(base, *rel.split("/"))
        _write(p, data)
        out[rel] = p
    return out


def cur(rel):
    return os.path.join(ROOT, *rel.split("/"))


# ---------------------------------------------------------------------------------------------------
# Python: payloads' rule and the exe's self-update, each in a subprocess of its own (python -I -B),
# so this tree's payloads and 3.99.5's never share a process and nothing is compiled to disk.
# ---------------------------------------------------------------------------------------------------
DRIVER = r'''
import json, sys, threading, time
spec = json.load(open(sys.argv[1], encoding="utf-8"))
for p in reversed(spec["path"]):
    sys.path.insert(0, p)
import payloads as P
out = {"file": P.__file__, "cmp": [], "self": []}
for a, b in spec["pairs"]:
    ta, tb = P.version_tuple(a), P.version_tuple(b)
    out["cmp"].append([P.version_cmp(a, b), bool(P.newer_than(a, b)), bool(P.same_version(a, b)),
                       (ta > tb) - (ta < tb)])
src = spec.get("self_src") or ""
if src:
    code = compile(open(src, encoding="utf-8").read(), "self_update_once", "exec")
    for running, tag in spec["self_pairs"]:
        calls = []

        def _replace(cfg, rel, log=None, _calls=calls):
            # the exe would be replaced at this point - recorded, nothing done
            _calls.append(rel)
            return True, "stub"

        eng = type("Engine", (), {})()
        eng.newer_than = P.newer_than                   # the rule under test, the module's own
        eng.running_exe = lambda: "stub.exe"
        eng.github_latest = lambda repo, force=False, token=None, _t=tag: {"tag": _t}
        eng.gh_token = lambda cfg: ""
        eng.update_self = _replace
        # Only this function's own globals: the real module is never imported, so nothing in it runs.
        # PMS_TEST_MODE is False in THIS namespace alone - the function would otherwise return before
        # it compares anything - while every call that could reach outside is a stub.
        ns = {"__name__": "self_update_under_test", "payload_engine": eng, "VERSION": running,
              "PMS_TEST_MODE": False, "TEST_NO_SELF_UPDATE": "test mode",
              "_update_lock": threading.Lock(), "_update_ready": {}, "_degraded": "",
              "our_repo": lambda cfg: "example/example", "update_own_exe": _replace,
              "schedule_relaunch": lambda *a, **k: True, "time": time}
        try:
            exec(code, ns)
            ok, msg = ns["self_update_once"]({"updates": {"auto_restart": False}}, force=False,
                                             log=lambda m: None)
            out["self"].append([bool(calls), bool(ok), str(msg)])
        except Exception as e:
            out["self"].append(["error", "%s: %s" % (type(e).__name__, e)])
sys.stdout.write(json.dumps(out))
'''


def py_fn_text(src, name):
    """The text of one top-level `def name(` in a Python source, or None (never two)."""
    hits = list(re.finditer(r"^def %s\(" % re.escape(name), src, re.M))
    if len(hits) != 1:
        return None
    start = hits[0].start()
    body = src.find("\n", hits[0].end()) + 1          # the def line itself starts at column 0
    nxt = re.search(r"^(?=\S)", src[body:], re.M)
    end = body + nxt.start() if nxt else len(src)
    text = src[start:end].rstrip() + "\n"
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef):
        return None
    return text


def py_family(res, fam, path_list, self_text):
    """Run payloads' rule (and self_update_once when its text is given) from `path_list`."""
    d = _tmpdir("py-" + re.sub(r"[^A-Za-z0-9]+", "-", fam))
    self_src = ""
    if self_text is not None:
        self_src = os.path.join(d, "self_update_once.py")
        _write(self_src, self_text)
    spec = {"path": path_list, "pairs": [[a, b] for a, b, _e in PAIRS], "self_src": self_src,
            "self_pairs": [[r, t] for r, t, _u in SELF_PAIRS]}
    sp = os.path.join(d, "spec.json")
    _write(sp, json.dumps(spec))
    drv = os.path.join(_TMP, "driver.py")
    if not os.path.exists(drv):
        _write(drv, DRIVER)
    try:
        r = subprocess.run([sys.executable, "-I", "-B", drv, sp], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=120)
    except subprocess.SubprocessError as e:
        res.ok(fam, "payloads runs", False, repr(e))
        return
    if not res.ok(fam, "payloads imports and runs", r.returncode == 0,
                  (r.stderr or r.stdout or "")[-600:]):
        return
    got = json.loads(r.stdout)
    want_dir = os.path.normcase(os.path.abspath(path_list[0]))
    res.ok(fam, "the payloads.py under test is the one asked for",
           os.path.normcase(os.path.dirname(os.path.abspath(got["file"]))) == want_dir, got["file"])
    for (a, b, e), (vc, nt, sv, ts) in zip(PAIRS, got["cmp"]):
        res.ok(fam, "version_cmp(%r, %r) == %d" % (a, b, e), vc == e, "got %r" % (vc,))
        res.ok(fam, "newer_than(%r, %r) == %s" % (a, b, e == 1), nt == (e == 1), "got %r" % (nt,))
        res.ok(fam, "same_version(%r, %r) == %s" % (a, b, e == 0), sv == (e == 0), "got %r" % (sv,))
        res.ok(fam, "version_tuple orders %r against %r as %d" % (a, b, e), ts == e, "got %r" % (ts,))
    if self_text is None:
        return
    efam = fam.replace("py ", "exe ", 1)
    for (run, tag, upd), g in zip(SELF_PAIRS, got["self"]):
        label = "running %s, release %s -> update %s" % (run, tag, upd)
        if g and g[0] == "error":
            res.ok(efam, label, False, "self_update_once raised %s" % g[1])
            continue
        res.ok(efam, label, g[0] == upd and g[1] == upd, "replaced=%r ok=%r (%s)" % tuple(g))


def perturb_payloads(text):
    """payloads.py with version_cmp replaced by a per-character string compare."""
    old = "def version_cmp(a, b):"
    if text.count(old) != 1:
        raise ValueError("payloads.py: %r found %d times, not once" % (old, text.count(old)))
    return (text.replace(old, "def _unperturbed_version_cmp(a, b):")
            + '\n\ndef version_cmp(a, b):\n    sa, sb = str(a or ""), str(b or "")\n'
              '    return (sa > sb) - (sa < sb)\n')


def perturb_self(text):
    old = "payload_engine.newer_than(tag, VERSION)"
    if text.count(old) != 1:
        raise ValueError("self_update_once: %r found %d times, not once" % (old, text.count(old)))
    return text.replace(old, '(tag.lstrip("vV") > VERSION)')


# THE SOURCE GATE: VERSION is never ordered by an operator, and every call that compares it is
# payload_engine's rule. (ast, so strings and comments never count.)
_RULE_FUNCS = ("newer_than", "version_cmp", "same_version", "version_tuple")
# A call whose name says it compares (set_running_version(VERSION) only records the number).
_CMP_NAME = re.compile(r"newer|older|cmp|compare|same|tuple|_key$|order|rank", re.I)


def version_misuses(src):
    """[(line, what)] for every ordering of VERSION and every comparator call that is not the rule;
    and the number of rule calls that take VERSION."""
    tree = ast.parse(src)
    bad, rule_calls = [], 0

    def is_version(n):
        return isinstance(n, ast.Name) and n.id == "VERSION"

    for n in ast.walk(tree):
        if isinstance(n, ast.Compare):
            sides = [n.left] + list(n.comparators)
            if any(is_version(s) for s in sides) and any(
                    isinstance(op, (ast.Lt, ast.Gt, ast.LtE, ast.GtE)) for op in n.ops):
                bad.append((n.lineno, "an ordering operator on VERSION"))
        elif isinstance(n, ast.Call) and any(is_version(a) for a in n.args):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
            if not _CMP_NAME.search(name or ""):
                continue
            if (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                    and f.value.id == "payload_engine" and f.attr in _RULE_FUNCS):
                rule_calls += 1
            else:
                bad.append((n.lineno, "%s() compares VERSION outside the rule" % name))
    return bad, rule_calls


def exe_source_gate(res, fam, src):
    ctl = ("if tag > VERSION:\n    pass\nx = VERSION <= y\nz = verNewer(tag, VERSION)\n"
           "w = payload_engine.newer_than(tag, VERSION)\n")
    cbad, crule = version_misuses(ctl)
    res.ok(fam, "the gate finds both in a control snippet (and passes the rule's call)",
           len(cbad) == 3 and crule == 1, "%r / %d" % (cbad, crule))
    bad, rule_calls = version_misuses(src)
    res.ok(fam, "no ordering operator and no other comparator takes VERSION", not bad,
           "; ".join("line %d: %s" % b for b in bad[:6]))
    res.ok(fam, "VERSION is compared by payload_engine's rule (%d calls)" % rule_calls,
           rule_calls >= 1, "no payload_engine.newer_than(..., VERSION) at all")


# ---------------------------------------------------------------------------------------------------
# tools/release.py, run in this process from a temporary ROOT
# ---------------------------------------------------------------------------------------------------
_mod_n = [0]


def load_module(path, stem):
    _mod_n[0] += 1
    spec = importlib.util.spec_from_file_location("%s_under_test_%d" % (stem, _mod_n[0]), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _quiet(fn, *a):
    """(returned, exit code or None, printed)"""
    buf = io.StringIO()
    code, got = None, None
    with contextlib.redirect_stdout(buf):
        try:
            got = fn(*a)
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
    return got, code, buf.getvalue()


def release_family(res, fam, path):
    try:
        R = load_module(path, "release")
    except Exception as e:
        res.ok(fam, "tools/release.py imports", False, repr(e))
        return
    tmp = _tmpdir("release-%d" % _mod_n[0])
    for v in REL_NOTES:
        _write(os.path.join(tmp, "docs", "release-notes", "v%s.md" % v),
               "## Added\n\n- Release %s.\n" % v)
    _write(os.path.join(tmp, "CHANGELOG.md"),
           "# Changelog\n\n" + "".join("## [%s] - 2026-12-02\n\n- Release %s.\n\n" % (v, v)
                                       for v in REL_ORDER))
    R.ROOT = tmp
    text, code, out = _quiet(R.zip_changelog, TARGET)
    heads = re.findall(r"^([0-9]+(?:\.[0-9]+)+)(?:  -  [0-9-]+)?(?:   \(this release\))?$",
                       text or "", re.M)
    res.ok(fam, "zip_changelog lists the notes newest first by number", heads == REL_ORDER,
           "got %r (exit %r) %s" % (heads, code, out[-200:]))
    this = re.findall(r"^(\S+)  -  \S+   \(this release\)$", text or "", re.M)
    res.ok(fam, "zip_changelog marks %s as this release" % TARGET, this == [TARGET], "got %r" % this)
    for arg, good in (("4.0.0", True), ("v4.0.0", True), ("4.0", False), ("4.0.0-beta", False),
                      ("4.0.0-beta.1", False)):
        got, code, out = _quiet(R.main, [arg, "--notes-only"])
        if good:
            res.ok(fam, "main(%r) takes the version and prints its notes" % arg,
                   code is None and got == 0 and ("Release %s." % TARGET) in out,
                   "exit %r returned %r: %s" % (code, got, out[-200:]))
        else:
            res.ok(fam, "main(%r) refuses: not a release version" % arg,
                   code not in (None, 0) and "is not a version like" in out,
                   "exit %r: %s" % (code, out[-200:]))
    # check_version: four files that say 4.0.0 pass; one left at 3.99.5 is refused.
    sites = {"companion/server.py": 'VERSION = "%s"\n',
             "ps5-app/onconsole/server.c": '#define SHOP_VERSION "%s"\n',
             "ps4-app/onconsole/server_ps4.c": '#define SHOP_VERSION "%s"\n',
             "web/index.html": 'var APP_VERSION="%s";\n'}
    res.ok(fam, "check_version reads the four sites this test writes",
           sorted(r for r, _x in R.VERSION_SITES) == sorted(sites), "%r" % (R.VERSION_SITES,))
    for rel, fmt in sites.items():
        _write(os.path.join(tmp, *rel.split("/")), fmt % TARGET)
    _g, code, out = _quiet(R.check_version, TARGET)
    res.ok(fam, "check_version(%r) passes when every site says %s" % (TARGET, TARGET), code is None,
           out[-300:])
    _write(os.path.join(tmp, "companion", "server.py"), sites["companion/server.py"] % "3.99.5")
    _g, code, out = _quiet(R.check_version, TARGET)
    res.ok(fam, "check_version(%r) refuses when server.py still says 3.99.5" % TARGET,
           code not in (None, 0) and "3.99.5" in out, out[-300:])


def perturb_release(text):
    old = 'key = tuple(int(x) for x in v.split("."))'
    if text.count(old) != 1:
        raise ValueError("release.py: %r found %d times, not once" % (old, text.count(old)))
    return text.replace(old, "key = v")


# ---------------------------------------------------------------------------------------------------
# The page: rule V and the shop's own update check, lifted out and run under node
# ---------------------------------------------------------------------------------------------------
PAGE_FUNCS = ("phbNewer", "phbVerSame", "verNewer", "phbSelfCheck")


def js_fn(src, name):
    """The text of `function name(`, bounded by its own braces; None unless defined exactly once."""
    if src.count("function %s(" % name) != 1:
        return None
    i = src.index("function %s(" % name)
    d, started = 0, False
    for j in range(i, len(src)):
        if src[j] == "{":
            d += 1
            started = True
        elif src[j] == "}":
            d -= 1
            if started and d == 0:
                return src[i:j + 1]
    return None


def page_impl(res, fam, html):
    funcs = {}
    for n in PAGE_FUNCS:
        t = js_fn(html, n)
        if not res.ok(fam, "%s can be lifted out of the page (defined once)" % n, t is not None):
            return None
        funcs[n] = t
    return funcs


def page_run(res, impls):
    """impls: [(family, {name: text})] - one node run for all of them."""
    blocks = []
    for k, (fam, funcs) in enumerate(impls):
        blocks.append("IMPL.push({fam:%s, f:(function(){\n%s\nreturn {phbNewer:phbNewer, "
                      "phbVerSame:phbVerSame, verNewer:verNewer, phbSelfCheck:phbSelfCheck};\n"
                      "})()});" % (json.dumps(fam), "\n".join(funcs[n] for n in PAGE_FUNCS)))
    # (4.0.4) PMS_REPO is the one slug the page writes - phbSelfCheck asks GitHub with it; 3.99.5's typed it in its URL
    js = ("var PHB={consoleVer:'', platform:'PS5'};\nvar __tag='';\nvar PMS_REPO='XavyProd-Git/pkg-mutant-shop';\n"
          "function fetch(u, o){ return Promise.resolve({ok:true, status:200, json:function(){\n"
          "  return Promise.resolve({tag_name:__tag, html_url:''}); }}); }\n"
          "var setTimeout=function(){ return 0; };\n"
          "var IMPL=[];\n" + "\n".join(blocks) + "\n"
          "var P=" + json.dumps([[a, b] for a, b, _e in PAIRS]) + ";\n"
          "var D=" + json.dumps(DOTTED) + ";\n"
          "var S=" + json.dumps([[r, t] for r, t, _u in SELF_PAIRS]) + ";\n"
          r"""var out=[], chain=Promise.resolve();
IMPL.forEach(function(m){
  var o={fam:m.fam, newer:[], same:[], vn:[], self:[]}; out.push(o);
  P.forEach(function(p, i){
    o.newer.push(m.f.phbNewer(p[0], p[1]));
    o.same.push(m.f.phbVerSame(p[0], p[1]));
    o.vn.push(D[i] ? m.f.verNewer(p[0], p[1]) : null);
  });
  S.forEach(function(s){
    chain=chain.then(function(){ PHB.consoleVer=s[0]; __tag=s[1]; return m.f.phbSelfCheck(); })
               .then(function(r){ o.self.push(r.length); },
                     function(e){ o.self.push('error: '+e); });
  });
});
chain.then(function(){ console.log(JSON.stringify(out)); process.exit(0); });
""")
    p = os.path.join(_tmpdir("node"), "page_%d.js" % len(os.listdir(_tmpdir("node"))))
    _write(p, js)
    try:
        r = subprocess.run(["node", p], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=90)
    except (OSError, subprocess.SubprocessError) as e:
        res.ok("page", "node runs the page's functions", False, repr(e))
        return
    if not res.ok("page", "node runs the page's functions", r.returncode == 0,
                  (r.stderr or r.stdout or "")[-600:]):
        return
    for o in json.loads(r.stdout):
        fam = o["fam"]
        for i, (a, b, e) in enumerate(PAIRS):
            res.ok(fam, "phbNewer(%r, %r) == %s" % (a, b, e == 1), o["newer"][i] is (e == 1),
                   "got %r" % (o["newer"][i],))
            res.ok(fam, "phbVerSame(%r, %r) == %s" % (a, b, e == 0), o["same"][i] is (e == 0),
                   "got %r" % (o["same"][i],))
            if DOTTED[i]:
                res.ok(fam, "verNewer(%r, %r) == %s" % (a, b, e == 1), o["vn"][i] is (e == 1),
                       "got %r" % (o["vn"][i],))
        for (run, tag, upd), g in zip(SELF_PAIRS, o["self"]):
            res.ok(fam, "phbSelfCheck: this build %s, GitHub's %s -> offered %s" % (run, tag, upd),
                   g == (1 if upd else 0), "got %r" % (g,))


def perturb_js(funcs, name):
    f = dict(funcs)
    t = f[name]
    if name == "phbNewer":
        old, new = "return cmp(a,b)===1;", "return String(a)>String(b);"
    elif name == "phbVerSame":
        old, new = "return cmp(a,b)===0;", "return String(a)===String(b);"
    else:
        old = t
        new = "function verNewer(a,b){return String(a)>String(b);}"
    if t.count(old) != 1:
        raise ValueError("%s: the text to replace was found %d times, not once" % (name, t.count(old)))
    f[name] = t.replace(old, new)
    return f


# ---------------------------------------------------------------------------------------------------
# The consoles: ver_cmp and its callers, lifted out by text and compiled
# ---------------------------------------------------------------------------------------------------


def c_fn(text, name):
    """One C function's text (without the comment above it), or None."""
    t = defn(text.split("\n"), name)
    if t is None:
        return None
    m = re.search(r"^[^\s/*].*\b%s\s*\(" % re.escape(name), t, re.M)
    return t[m.start():] if m else None


def c6_condition(text):
    """The condition of c6_thread's `if (...)` that asks ver_cmp(ver, SHOP_VERSION)."""
    fn = c_fn(text, "c6_thread")
    if fn is None or fn.count("ver_cmp(ver, SHOP_VERSION)") != 1:
        return None
    at = fn.index("ver_cmp(ver, SHOP_VERSION)")
    start = fn.rfind("if (", 0, at)
    if start < 0:
        return None
    d = 0
    for j in range(start + 3, len(fn)):
        if fn[j] == "(":
            d += 1
        elif fn[j] == ")":
            d -= 1
            if d == 0:
                return fn[start + 4:j]
    return None


def _ren(text, names, suffix):
    for n in names:
        text = re.sub(r"\b%s\b" % n, "%s_%s" % (n, suffix), text)
    return text


def c_impl(res, fam, cid, kind, src_text, lane_text=None):
    """A C implementation to compile: {cid, kind, fam, ver_cmp, ...}, or None. kind ps5: server.c's
    ver_cmp and pc_ver_cmp. kind ps4: github_lane.h's ver_cmp (server_ps4.c includes it and defines
    none of its own), server_ps4.c's pc_better (with its pcpeer_t and pc_ip_num) and c6_thread's
    condition."""
    impl = {"cid": cid, "kind": kind, "fam": fam}
    if kind == "ps5":
        impl["ver_cmp"] = c_fn(src_text, "ver_cmp")
        impl["pc_ver_cmp"] = c_fn(src_text, "pc_ver_cmp")
        for k in ("ver_cmp", "pc_ver_cmp"):
            if not res.ok(fam, "%s is lifted out of server.c" % k, impl[k] is not None):
                return None
        return impl
    res.ok(fam, "server_ps4.c includes github_lane.h", '#include "github_lane.h"' in src_text)
    res.ok(fam, "server_ps4.c defines no ver_cmp of its own (github_lane.h's is the one)",
           c_fn(src_text, "ver_cmp") is None)
    impl["ver_cmp"] = c_fn(lane_text, "ver_cmp")
    if not res.ok(fam, "ver_cmp is lifted out of github_lane.h", impl["ver_cmp"] is not None):
        return None
    td = re.findall(r"typedef struct \{[^{}]*\} pcpeer_t;", src_text)
    impl["pcpeer_t"] = td[0] if len(td) == 1 else None
    impl["pc_ip_num"] = c_fn(src_text, "pc_ip_num")
    impl["pc_better"] = c_fn(src_text, "pc_better")
    impl["c6"] = c6_condition(src_text)
    for k in ("pcpeer_t", "pc_ip_num", "pc_better", "c6"):
        if not res.ok(fam, "%s is lifted out of server_ps4.c" % k, impl[k] is not None):
            return None
    return impl


C_PRELUDE = r"""#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#define strncasecmp _strnicmp
#define strcasecmp _stricmp
#else
#include <strings.h>
#endif
static void out(const char *impl, const char *kind, int i, int v) {
    printf("%s\t%s\t%d\t%d\n", impl, kind, i, v);
}
"""


def c_program(impls):
    body = [C_PRELUDE]
    calls = []
    for im in impls:
        c = im["cid"]
        if im["kind"] == "ps5":
            names = ("ver_cmp", "pc_ver_cmp")
            body.append(_ren(im["ver_cmp"], names, c))
            body.append(_ren(im["pc_ver_cmp"], names, c))
            calls += ['out("%s", "ver_cmp", i, ver_cmp_%s(PA[i], PB[i]));' % (c, c),
                      'out("%s", "pc_ver_cmp", i, pc_ver_cmp_%s(PA[i], PB[i]));' % (c, c)]
            continue
        names = ("ver_cmp", "pcpeer_t", "pc_ip_num", "pc_better")
        body.append(_ren(im["ver_cmp"], names, c))
        body.append(_ren(im["pcpeer_t"], names, c))
        body.append(_ren(im["pc_ip_num"], names, c))
        body.append(_ren(im["pc_better"], names, c))
        body.append(
            # pc_better(a, b) is 1 when b should come first. a: the lower address, version y;
            # b: the higher address, version x - so b goes first only when x is newer.
            "static int pcb_%s(const char *x, const char *y) {\n"
            "    pcpeer_t_%s A, B;\n"
            "    memset(&A, 0, sizeof(A)); memset(&B, 0, sizeof(B));\n"
            "    snprintf(A.ip, sizeof(A.ip), \"%%s\", \"192.0.2.10\");\n"
            "    snprintf(B.ip, sizeof(B.ip), \"%%s\", \"192.0.2.20\");\n"
            "    A.port = B.port = 8710;\n"
            "    snprintf(A.ver, sizeof(A.ver), \"%%s\", y);\n"
            "    snprintf(B.ver, sizeof(B.ver), \"%%s\", x);\n"
            "    return pc_better_%s(&A, &B);\n"
            "}\n" % (c, c, c))
        body.append(
            "static const char *g_shop_%s;\n"
            "#define SHOP_VERSION g_shop_%s\n"
            "static int c6_swaps_%s(const char *ver, int found) {\n"
            "    if (%s) return 0;\n"
            "    return 1;\n"
            "}\n"
            "#undef SHOP_VERSION\n"
            "static int c6_%s(const char *found_ver, const char *running, int found) {\n"
            "    g_shop_%s = running;\n"
            "    return c6_swaps_%s(found_ver, found);\n"
            "}\n" % (c, c, c, _ren(im["c6"], names, c), c, c, c))
        calls += ['out("%s", "ver_cmp", i, ver_cmp_%s(PA[i], PB[i]));' % (c, c),
                  'out("%s", "pc_better", i, pcb_%s(PA[i], PB[i]));' % (c, c),
                  'out("%s", "c6", i, c6_%s(PA[i], PB[i], 1));' % (c, c),
                  'if (i == 0) out("%s", "c6_notfound", 0, c6_%s("4.0.0", "3.99.5", 0));' % (c, c)]
    body.append("static const char *PA[] = { %s };" % ", ".join(json.dumps(a) for a, _b, _e in PAIRS))
    body.append("static const char *PB[] = { %s };" % ", ".join(json.dumps(b) for _a, b, _e in PAIRS))
    body.append("int main(void) {\n  for (int i = 0; i < %d; i++) {\n    %s\n  }\n  puts(\"END\");\n"
                "  return 0;\n}\n" % (len(PAIRS), "\n    ".join(calls)))
    return "\n".join(body)


def run_c(src):
    """(output, compiler) - gcc in WSL, else the host gcc; (None, why) when neither can build it."""
    d = _tmpdir("c")
    cfile = os.path.join(d, "vmajor_%d.c" % len(os.listdir(d)))
    with io.open(cfile, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)
    flags = "-std=c99 -Wall -Werror -O1"
    if shutil.which("wsl"):
        try:
            wp = subprocess.run(["wsl", "-e", "wslpath", "-a", cfile], capture_output=True,
                                text=True, timeout=60).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            wp = ""
        if wp:
            exe = "/tmp/pms_vmajor_%d_%d" % (os.getpid(), len(os.listdir(d)))
            cmd = ("gcc %s -o %s '%s' 2>&1 && %s; rc=$?; rm -f %s; exit $rc"
                   % (flags, exe, wp, exe, exe))
            try:
                r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True,
                                   text=True, encoding="utf-8", errors="replace", timeout=180)
                return (r.stdout or "") + (r.stderr or ""), "gcc in WSL"
            except (OSError, subprocess.SubprocessError) as e:
                return None, "WSL did not run gcc: %r" % (e,)
    gcc = shutil.which("gcc")
    if gcc:
        exe = cfile[:-2] + ".exe"
        r = subprocess.run([gcc] + flags.split() + ["-o", exe, cfile], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=180)
        if r.returncode != 0:
            return (r.stdout or "") + (r.stderr or ""), "host gcc"
        r = subprocess.run([exe], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        return (r.stdout or "") + (r.stderr or ""), "host gcc"
    return None, "no gcc (WSL or host) - the consoles' comparators cannot be run"


def c_run(res, impls):
    out, how = run_c(c_program(impls))
    if not res.ok("c", "the consoles' comparators compile and run (%s)" % how,
                  out is not None and "\nEND" in "\n" + out, (out or how)[-1500:]):
        return
    got = {}
    for line in out.splitlines():
        p = line.split("\t")
        if len(p) == 4:
            got[(p[0], p[1], int(p[2]))] = int(p[3])
    for im in impls:
        c, fam = im["cid"], im["fam"]
        kinds = (("ver_cmp", "pc_ver_cmp") if im["kind"] == "ps5"
                 else ("ver_cmp", "pc_better", "c6"))
        for i, (a, b, e) in enumerate(PAIRS):
            for k in kinds:
                v = got.get((c, k, i))
                if k in ("ver_cmp", "pc_ver_cmp"):
                    want, label = e, "%s(%r, %r) == %d" % (k, a, b, e)
                elif k == "pc_better":
                    want = 1 if e == 1 else 0
                    label = ("pc_better: the PC on %s (higher address) before the one on %s -> %d"
                             % (a, b, want))
                else:
                    want = 1 if e == 1 else 0
                    label = ("c6 found %s, running %s -> %s"
                             % (a, b, "hands over" if want else "left as it is"))
                res.ok(fam, label, v == want, "got %r" % (v,))
        if im["kind"] == "ps4":
            res.ok(fam, "c6 with nothing found never hands over",
                   got.get((c, "c6_notfound", 0)) == 0, "got %r" % (got.get((c, "c6_notfound", 0)),))


def perturb_c_ver_cmp(fn_text):
    old = "static int ver_cmp(const char *a, const char *b) {"
    if fn_text.count(old) != 1:
        raise ValueError("ver_cmp: its signature was found %d times, not once" % fn_text.count(old))
    return fn_text.replace(old, old + "\n    { int _pc = strcmp(a ? a : \"\", b ? b : \"\");"
                                      " return _pc > 0 ? 1 : _pc < 0 ? -1 : 0; }", 1)


def perturb_c6(cond):
    old = "ver_cmp(ver, SHOP_VERSION) != 1"
    if cond.count(old) != 1:
        raise ValueError("c6: %r found %d times, not once" % (old, cond.count(old)))
    return cond.replace(old, "strcmp(ver, SHOP_VERSION) <= 0")


# ---------------------------------------------------------------------------------------------------
# The stamp, and the bump
# ---------------------------------------------------------------------------------------------------


def stamp_family(res, fam, override=None):
    """Every stamped site equals companion/server.py VERSION, read with stamp_version's patterns.
    `override` {path: bytes} replaces a file's bytes (the perturbation). Returns VERSION."""
    import stamp_version as SV
    override = dict((os.path.normcase(os.path.abspath(k)), v) for k, v in (override or {}).items())
    ver = SV.read_version()
    want = set(os.path.normcase(os.path.abspath(p)) for p in
               (SV.SHOP_C, SV.PS4_C, SV.INDEX, SV.HOMEBREW_JS, SV.README))
    have = set(os.path.normcase(os.path.abspath(p)) for p, _x, _l in SV.TARGETS)
    res.ok(fam, "stamp_version writes server.c, server_ps4.c, index.html, homebrew.js and the README",
           have == want, "TARGETS names %r" % sorted(have))
    for path, pat, label in SV.TARGETS:
        key = os.path.normcase(os.path.abspath(path))
        try:
            raw = override[key] if key in override else _read(path)
        except OSError as e:
            res.ok(fam, "%s equals VERSION %s" % (label, ver), False, repr(e))
            continue
        m = re.search(pat, raw)
        got = m.group(2).decode("utf-8", "replace") if m else None
        res.ok(fam, "%s equals VERSION %s" % (label, ver), got == ver, "it says %r" % (got,))
    try:
        R = load_module(cur("tools/release.py"), "release")
        _g, code, out = _quiet(R.check_version, ver)
        res.ok(fam, "tools/release.py check_version(%r) agrees on this tree" % ver, code is None,
               out[-300:])
    except Exception as e:
        res.ok(fam, "tools/release.py check_version agrees on this tree", False, repr(e))
    return ver


def bump_check(res, fam, ver):
    nums = [int(x) for x in re.findall(r"[0-9]+", str(ver))]
    res.ok(fam, "VERSION is %s or later" % TARGET, nums >= [int(x) for x in TARGET.split(".")],
           "companion/server.py says %s - bump it and run tools/stamp_version.py" % ver)


# ---------------------------------------------------------------------------------------------------
# The run
# ---------------------------------------------------------------------------------------------------


def gather(res):
    """Everything both trees need: the 3.99.5 files and the lifted functions. None on a setup failure."""
    base = load_base(res)
    if base is None:
        return None
    srv_cur, srv_old = _text(cur("companion/server.py")), _text(base["companion/server.py"])
    ctx = {"base": base, "srv_cur": srv_cur, "srv_old": srv_old}
    ctx["self_cur"] = py_fn_text(srv_cur, "self_update_once")
    ctx["self_old"] = py_fn_text(srv_old, "self_update_once")
    res.ok("exe cur", "self_update_once is lifted out of companion/server.py", ctx["self_cur"])
    res.ok("exe 3.99.5", "self_update_once is lifted out of 3.99.5's server.py", ctx["self_old"])
    for k in ("self_cur", "self_old"):
        t = ctx[k] or ""
        res.ok("exe cur" if k == "self_cur" else "exe 3.99.5",
               "self_update_once decides by payload_engine.newer_than(tag, VERSION)",
               t.count("payload_engine.newer_than(tag, VERSION)") == 1)
    ctx["page_cur"] = page_impl(res, "page cur", _text(cur("web/index.html")))
    ctx["page_old"] = page_impl(res, "page 3.99.5", _text(base["web/index.html"]))
    ctx["c_ps5_cur"] = c_impl(res, "c ps5 cur", "ps5_cur", "ps5",
                              _text(cur("ps5-app/onconsole/server.c")))
    ctx["c_ps4_cur"] = c_impl(res, "c ps4 cur", "ps4_cur", "ps4",
                              _text(cur("ps4-app/onconsole/server_ps4.c")),
                              _text(cur("ps4-app/onconsole/github_lane.h")))
    ctx["c_ps5_old"] = c_impl(res, "c ps5 3.99.5", "ps5_3995", "ps5",
                              _text(base["ps5-app/onconsole/server.c"]))
    ctx["c_ps4_old"] = c_impl(res, "c ps4 3.99.5", "ps4_3995", "ps4",
                              _text(base["ps4-app/onconsole/server_ps4.c"]),
                              _text(base["ps4-app/onconsole/github_lane.h"]))
    return ctx


def run_all(res, ctx, pre_bump):
    base = ctx["base"]
    cdir = cur("companion")
    bdir = os.path.dirname(base["companion/payloads.py"])
    py_family(res, "py cur", [cdir], ctx["self_cur"])
    py_family(res, "py 3.99.5", [bdir], ctx["self_old"])
    exe_source_gate(res, "exe cur", ctx["srv_cur"])
    exe_source_gate(res, "exe 3.99.5", ctx["srv_old"])
    release_family(res, "release", cur("tools/release.py"))
    impls = [(f, ctx[k]) for f, k in (("page cur", "page_cur"), ("page 3.99.5", "page_old")) if ctx[k]]
    if impls:
        page_run(res, impls)
    cims = [ctx[k] for k in ("c_ps5_cur", "c_ps4_cur", "c_ps5_old", "c_ps4_old") if ctx[k]]
    if cims:
        c_run(res, cims)
    ver = stamp_family(res, "stamp")
    if pre_bump:
        print("  SKIP (--pre-bump): VERSION is %s - companion/server.py says %s" % (TARGET, ver))
    else:
        bump_check(res, "bump", ver)


def run_perturbations(ctx):
    """Each comparator family broken once in a temporary copy; every one must turn its checks red.
    Returns [(name, red, detail)]."""
    out = []
    base = ctx["base"]

    def red_of(r, fams, kinds=None):
        bad = [row for row in r.failed() if row[0] in fams
               and (kinds is None or any(k in row[1] for k in kinds))]
        return bool(bad), ("%d red, e.g. %s: %s" % (len(bad), bad[0][0], bad[0][1]) if bad
                           else "nothing went red")

    # Python: payloads.version_cmp, this tree and 3.99.5
    for name, src, extra in (("payloads.version_cmp (this tree)", cur("companion/payloads.py"),
                              cur("companion")),
                             ("payloads.version_cmp (3.99.5)", base["companion/payloads.py"],
                              os.path.dirname(base["companion/payloads.py"]))):
        r = Results()
        try:
            d = _tmpdir("pert-" + re.sub(r"[^A-Za-z0-9]+", "-", name))
            _write(os.path.join(d, "payloads.py"), perturb_payloads(_text(src)))
            py_family(r, "py P", [d, extra], None)
            out.append((name,) + red_of(r, ("py P",), ("version_cmp", "newer_than", "same_version")))
        except ValueError as e:
            out.append((name, False, "the perturbation did not apply: %s" % e))
    # the exe's self-update, this tree and 3.99.5
    for name, text, pdir in (("self_update_once (this tree)", ctx["self_cur"], cur("companion")),
                             ("self_update_once (3.99.5)", ctx["self_old"],
                              os.path.dirname(base["companion/payloads.py"]))):
        r = Results()
        try:
            py_family(r, "py S", [pdir], perturb_self(text or ""))
            out.append((name,) + red_of(r, ("exe S",)))
        except ValueError as e:
            out.append((name, False, "the perturbation did not apply: %s" % e))
    # the source gate: server.py's text compares VERSION as text once more
    r = Results()
    exe_source_gate(r, "exe G", ctx["srv_cur"] + '\n\nif tag.lstrip("vV") > VERSION:\n    pass\n')
    out.append(("server.py orders VERSION by an operator",)
               + red_of(r, ("exe G",), ("no ordering operator",)))
    # release.py
    r = Results()
    try:
        p = os.path.join(_tmpdir("pert-release"), "release.py")
        _write(p, perturb_release(_text(cur("tools/release.py"))))
        release_family(r, "release P", p)
        out.append(("release.py zip_changelog order",) + red_of(r, ("release P",)))
    except ValueError as e:
        out.append(("release.py zip_changelog order", False, "the perturbation did not apply: %s" % e))
    # the page: phbNewer, phbVerSame, verNewer (this tree), phbNewer (3.99.5) - one node run
    r = Results()
    impls, names = [], []
    for fam, funcs, fn in (("page P1", ctx["page_cur"], "phbNewer"),
                           ("page P2", ctx["page_cur"], "phbVerSame"),
                           ("page P3", ctx["page_cur"], "verNewer"),
                           ("page P4", ctx["page_old"], "phbNewer")):
        label = "%s (%s)" % (fn, "3.99.5" if fam == "page P4" else "this tree")
        try:
            impls.append((fam, perturb_js(funcs, fn)))
            names.append((label, fam, fn))
        except (ValueError, TypeError) as e:
            out.append((label, False, "the perturbation did not apply: %s" % e))
    page_run(r, impls)
    for label, fam, fn in names:
        out.append((label,) + red_of(r, (fam,), (fn,)))
    # the consoles: ver_cmp in both files of both trees, and c6's condition - one compile
    r = Results()
    cims, cnames = [], []
    for label, key, cid, field, kinds in (
            ("ver_cmp in server.c (this tree)", "c_ps5_cur", "ps5_curP", "ver_cmp", ("ver_cmp",)),
            ("ver_cmp in github_lane.h (this tree)", "c_ps4_cur", "ps4_curP", "ver_cmp", ("ver_cmp",)),
            ("ver_cmp in server.c (3.99.5)", "c_ps5_old", "ps5_3995P", "ver_cmp", ("ver_cmp",)),
            ("ver_cmp in github_lane.h (3.99.5)", "c_ps4_old", "ps4_3995P", "ver_cmp", ("ver_cmp",)),
            ("c6_thread's condition (this tree)", "c_ps4_cur", "ps4_curC6", "c6", ("c6 found",)),
            ("c6_thread's condition (3.99.5)", "c_ps4_old", "ps4_3995C6", "c6", ("c6 found",))):
        im = dict(ctx[key] or {})
        if not im:
            out.append((label, False, "not lifted"))
            continue
        try:
            im[field] = (perturb_c_ver_cmp(im[field]) if field == "ver_cmp"
                         else perturb_c6(im[field]))
        except ValueError as e:
            out.append((label, False, "the perturbation did not apply: %s" % e))
            continue
        im["cid"], im["fam"] = cid, "c " + cid
        cims.append(im)
        cnames.append((label, "c " + cid, kinds))
    c_run(r, cims)
    for label, fam, kinds in cnames:
        out.append((label,) + red_of(r, (fam,), kinds))
    # the stamp (also with --pre-bump: the flag skips the bump check only)
    import stamp_version as SV
    raw = _read(SV.HOMEBREW_JS)
    m = re.search(SV.TARGETS[3][1], raw) if len(SV.TARGETS) > 3 else None
    if m is None or not SV.TARGETS[3][0] == SV.HOMEBREW_JS:
        out.append(("ps5-app/homebrew.js read as 3.99.4", False, "the homebrew.js stamp point moved"))
    else:
        r = Results()
        bad = raw[:m.start(2)] + b"3.99.4" + raw[m.end(2):]
        stamp_family(r, "stamp P", {SV.HOMEBREW_JS: bad})
        out.append(("ps5-app/homebrew.js read as 3.99.4",) + red_of(r, ("stamp P",), ("homebrew",)))
    # the bump check, with the version this tree had before the bump
    r = Results()
    bump_check(r, "bump P", "3.99.5")
    out.append(("VERSION read as 3.99.5",) + red_of(r, ("bump P",)))
    return out


def report(res, verbose):
    fams = []
    for f, _l, _o, _d in res.rows:
        if f not in fams:
            fams.append(f)
    for f in fams:
        n, bad = res.count(f), res.failed(f)
        print("  %-14s %4d check(s)%s" % (f, n, "" if not bad else ", %d FAILED" % len(bad)))
    shown = 0
    for f, label, ok, detail in res.rows:
        if ok and not verbose:
            continue
        if not ok:
            shown += 1
            if shown > 40:
                continue
        print("  %s %s: %s%s" % ("ok  " if ok else "FAIL", f, label, ("  [%s]" % detail) if detail else ""))
    if shown > 40:
        print("  ... and %d more failures" % (shown - 40))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pre-bump", action="store_true",
                    help="skip only the 'VERSION is %s' check (the tree before the bump)" % TARGET)
    ap.add_argument("--perturb", action="store_true",
                    help="break each comparator family in a temporary copy and require red")
    ap.add_argument("-v", "--verbose", action="store_true", help="list every check")
    a = ap.parse_args(argv)
    print("test_version_major")
    res = Results()
    if git_show(BASE_FILES[0]) is None:
        # A copy of the sources without the project's history (a download of them): there is no 3.99.5 to
        # compare with. The version the files carry is still checked.
        bump_check(res, "bump", stamp_family(res, "stamp"))
        report(res, a.verbose)
        print("test_version_major: %s (%d checks; 3.99.5's copies are not in this folder's history)"
              % ("FAIL" if res.failed() else "OK", res.count()))
        return 1 if res.failed() else 0
    try:
        ctx = gather(res)
        if ctx is not None and not a.perturb:
            run_all(res, ctx, a.pre_bump)
        if ctx is not None and a.perturb:
            bad_setup = res.failed()
            if bad_setup:
                report(res, False)
                print("test_version_major --perturb: FAIL (the functions could not be lifted)")
                return 1
            results = run_perturbations(ctx)
            green = [x for x in results if not x[1]]
            for name, red, detail in results:
                print("  PERTURB %-42s %s  (%s)" % (name, "RED" if red else "STAYED GREEN", detail))
            if green:
                print("test_version_major --perturb: FAIL (%d of %d perturbations stayed green)"
                      % (len(green), len(results)))
                return 1
            print("test_version_major --perturb: OK (%d perturbations, every one red)" % len(results))
            return 0
        report(res, a.verbose)
        n, bad = res.count(), res.failed()
        if bad:
            print("test_version_major: FAIL (%d of %d checks)" % (len(bad), n))
            return 1
        print("test_version_major: OK (%d checks)" % n)
        return 0
    finally:
        shutil.rmtree(_TMP, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
