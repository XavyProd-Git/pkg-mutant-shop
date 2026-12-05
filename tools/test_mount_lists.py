#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PERTURBED: [filetypes] MOUNT_EXTS gains .iso -> filetypes: MOUNT_EXTS is CONTRACT B3's tuple
# PERTURBED: [filetypes] MOUNT_EXTS loses .exfat -> filetypes: MOUNT_EXTS is CONTRACT B3's tuple
# PERTURBED: [server.py] MOUNT_EXTS gains .iso -> server.py: MOUNT_EXTS is the mount list; server.py: library_signature fingerprints the package names and exactly the mount list; server.py: library_signature, run over a file of every extension; none of the 12 homes names .iso
# PERTURBED: [server.py] MOUNT_EXTS loses .ffpfs -> server.py: MOUNT_EXTS is the mount list
# PERTURBED: [server.py] MOUNT_EXTS gains .iso by a += after its declaration -> server.py: MOUNT_EXTS, PKG_FILE_EXTS and every endswith() of library_signature are read
# PERTURBED: [server.py] library_signature also counts low.endswith(".img") -> server.py: library_signature fingerprints the package names and exactly the mount list; server.py: library_signature, run over a file of every extension; none of the 12 homes names .iso
# PERTURBED: [server.py] library_signature counts .iso by a slice of the name -> server.py: library_signature, run over a file of every extension; none of the 12 homes names .iso
# PERTURBED: [server.py] library_signature no longer counts MOUNT_EXTS -> server.py: library_signature fingerprints the package names and exactly the mount list; server.py: library_signature, run over a file of every extension
# PERTURBED: [server.c] BACKUP_EXTS gains .iso -> server.c: BACKUP_EXTS is the mount list; none of the 12 homes names .iso
# PERTURBED: [server.c] BACKUP_EXTS loses .ffpkg -> server.c: BACKUP_EXTS is the mount list
# PERTURBED: [server.c] lib_image_format's EXT swaps .exfat for .img -> server.c: every other list naming ffpfsc is the mount list
# PERTURBED: [page] MOUNT_FMTS gains iso:1 -> page: MOUNT_FMTS is the mount list; none of the 12 homes names .iso
# PERTURBED: [page] MOUNT_FMTS.iso=1 on the line after its declaration -> page: nothing sets or changes MOUNT_FMTS, SEND_BACKUP or FT after its declaration
# PERTURBED: [page] FT.mountExts.push(".iso") somewhere below -> page: nothing sets or changes MOUNT_FMTS, SEND_BACKUP or FT after its declaration
# PERTURBED: [page] MOUNT_FMTS[MORE[mi]]=1 in a loop below (an index with an index in it) -> page: nothing sets or changes MOUNT_FMTS, SEND_BACKUP or FT after its declaration
# PERTURBED: [page] FT.imageKind[FT.probeExts[4]]= somewhere below -> page: nothing sets or changes MOUNT_FMTS, SEND_BACKUP or FT after its declaration
# PERTURBED: [page] [].push.apply(FT.mountExts,...) somewhere below -> page: nothing sets or changes MOUNT_FMTS, SEND_BACKUP or FT after its declaration
# PERTURBED: [page] SEND_BACKUP loses exfat -> page: SEND_BACKUP's alternation is the mount list; page: SEND_BACKUP, run on every extension any home names
# PERTURBED: [page] SEND_BACKUP gains iso -> page: SEND_BACKUP's alternation is the mount list; page: SEND_BACKUP, run on every extension any home names; none of the 12 homes names .iso
# PERTURBED: [page] SEND_BACKUP loses its i flag -> page: SEND_BACKUP is \.(a|b|...)$ with the i flag; page: SEND_BACKUP, run on every extension any home names
# PERTURBED: [page] FT.mountExts gains .img -> page: FT.mountExts is filetypes.MOUNT_EXTS; none of the 12 homes names .iso
# PERTURBED: [page] FT.probeExts loses .bin -> page: FT.probeExts is filetypes.PROBE_EXTS
# PERTURBED: [page] FT.magicProven gains .ffpfs -> MAGIC_PROVEN: filetypes.MAGIC_PROVEN == PMS_FT_MAGIC_PROVEN == FT.magicProven
# PERTURBED: [page] FT.imageKind maps .img -> page: FT.imageKind maps exactly the mount list; none of the 12 homes names .iso
# PERTURBED: [pms_ftype.h] pms_ft_is_mount_ext answers "iso" too -> pms_ftype.h: pms_ft_is_mount_ext answers exactly the mount list; none of the 12 homes names .iso
# PERTURBED: [pms_ftype.h] PMS_FT_MAGIC_PROVEN gains PMS_FT_FMT_EXFAT -> MAGIC_PROVEN: filetypes.MAGIC_PROVEN == PMS_FT_MAGIC_PROVEN == FT.magicProven
# PERTURBED: [pms_ftype.h] pms_ft_fmt_bit loses exfat -> pms_ftype.h: pms_ft_fmt_bit gives one PMS_FT_FMT_* bit to each extension of the mount list
# PERTURBED: [pms_ftype.h] pms_image_magic_ok checks "img" as an exFAT image -> pms_ftype.h: pms_image_magic_ok checks exactly the mount list
# PERTURBED: [filetypes] MAGIC_PROVEN gains .ffpkg -> MAGIC_PROVEN: filetypes.MAGIC_PROVEN == PMS_FT_MAGIC_PROVEN == FT.magicProven
# PERTURBED: [filetypes] MAGIC_PROVEN is an empty frozenset() (named, never a crash) -> MAGIC_PROVEN: filetypes.MAGIC_PROVEN == PMS_FT_MAGIC_PROVEN == FT.magicProven
# PERTURBED: [filetypes] MAGIC_PROVEN is no literal -> filetypes: MOUNT_EXTS, PROBE_EXTS, MAGIC_PROVEN and IMAGE_KIND_BY_EXT are read
# PERTURBED: [filetypes] IMAGE_KIND_BY_EXT maps .img -> filetypes: IMAGE_KIND_BY_EXT maps exactly the mount list; none of the 12 homes names .iso
# PERTURBED: [filetypes] _image_verdict's "not a mount name" guard off -> classify: a PFS superblock named .iso is never sent to the mount lane; classify: a PFS superblock named .img is never sent to the mount lane; classify: a PFS superblock named .fpkg is never sent to the mount lane; classify: a PFS superblock named .ffpfsx is never sent to the mount lane
# PERTURBED: [filetypes] .ffpfsx dispatched to _mount_image by name again and given a kind -> classify: .ffpfsx with no image magic is no image_* kind; filetypes: IMAGE_KIND_BY_EXT maps exactly the mount list
"""ONE MOUNT LIST (CONTRACT B3, Tests B 2): every home of the list of disc images the mounters take
holds exactly companion/filetypes.py MOUNT_EXTS - and that is (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat").

WHY. ShadowMountPlus and Kraken Mount mount PFSC, PFS, UFS2 and exFAT images. 3.99.5 kept five lists
of "backup" extensions, and they carried .iso, .img, .fpkg and .ffpfsx as well - an emulator's disc, a
USB image, a package and nothing at all, each of which was then offered to the mount lane. This is the
test that holds the lists equal, read from each home's own source text - never from a copy of it.

THE HOMES (each read from its file, the literal parsed - the Python ones with ast, the C ones with
their comments taken out, the page's statements run in node):
  filetypes   companion/filetypes.py MOUNT_EXTS, the canonical list; PROBE_EXTS, MAGIC_PROVEN and
              IMAGE_KIND_BY_EXT beside it (the parse is held to what Python itself imports, a
              control on the reader)
  server.py   companion/server.py MOUNT_EXTS; library_signature (what the library's fingerprint
              counts: the package names PKG_FILE_EXTS and the mount images, nothing else); every
              other literal list of strings in the file that names .ffpfsc
  server.c    ps5-app/onconsole/server.c BACKUP_EXTS (NULL-terminated); every other list of strings
              in the file that names ffpfsc (lib_image_format's EXT and FMT)
  page        web/index.html MOUNT_FMTS, SEND_BACKUP (a regex: read as its alternation, and run over
              every extension any home names), FT.mountExts, FT.probeExts, FT.magicProven,
              FT.imageKind and FT.imageExt
  pms_ftype.h shared/pms_ftype.h pms_ft_is_mount_ext, pms_ft_fmt_bit, pms_image_magic_ok's formats,
              pms_ft_image_kind, and PMS_FT_MAGIC_PROVEN through its PMS_FT_FMT_* bits

WHAT MUST HOLD:
  * filetypes.MOUNT_EXTS is CONTRACT B3's tuple, and every home above equals it (a home that is a list
    has no extension twice);
  * .iso, .img, .fpkg and .ffpfsx are in none of them, no home maps them to an image_* kind, and the
    classifier (filetypes.classify) never makes one of those names a mount image: with a PFS
    superblock it is never sent to the mount lane (action mount_image / dest watch_folder), with no
    image magic it is never an image_* kind - while the same superblock named .ffpfsc is (the control);
  * MAGIC_PROVEN is the same set in its three homes (filetypes.MAGIC_PROVEN, PMS_FT_MAGIC_PROVEN,
    FT.magicProven) and a subset of the mount list; the page's FT.probeExts equals filetypes.PROBE_EXTS;
  * a list is what its declaration says: one that is set or changed anywhere else (`MOUNT_EXTS +=`, a
    function's `global`, `MOUNT_FMTS.iso=1`, `MOUNT_FMTS[X[i]]=1`, `FT.mountExts.push(...)`) is refused,
    and library_signature is RUN over a file of every extension, however it asks for one. On the page
    this follows the lists by their names: a second name for one (`var m=MOUNT_FMTS; m.iso=1`) is not
    followed.

    python tools/test_mount_lists.py              # everything
    python tools/test_mount_lists.py --perturb    # break a COPY of one home per PERTURBATIONS row; each
                                                  # named check must go red (under a minute). First the
                                                  # five homes as unchanged copies, which must stay green

PMS_MOUNT_LISTS_FILETYPES, _SERVER_PY, _SERVER_C, _PAGE and _FTYPE_H point one home at an edited copy -
for perturbation runs only (tools/ready_check.py starts every test without any PMS_* setting). Needs
node (the page's statements are run, not re-read by a pattern).
"""
import ast
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# CONTRACT B3, word for word: the canonical list, and the four that left it.
CONTRACT_MOUNT_EXTS = (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat")
GONE = (".iso", ".img", ".fpkg", ".ffpfsx")

SOURCES = (
    ("filetypes", "companion/filetypes.py", "PMS_MOUNT_LISTS_FILETYPES"),
    ("server.py", "companion/server.py", "PMS_MOUNT_LISTS_SERVER_PY"),
    ("server.c", "ps5-app/onconsole/server.c", "PMS_MOUNT_LISTS_SERVER_C"),
    ("page", "web/index.html", "PMS_MOUNT_LISTS_PAGE"),
    ("pms_ftype.h", "shared/pms_ftype.h", "PMS_MOUNT_LISTS_FTYPE_H"),
)

CHECKS, FAILS = [0], []


def ok(cond, what, why=""):
    CHECKS[0] += 1
    print("  %s %s%s" % ("ok  " if cond else "FAIL", what, ("  - " + why) if (why and not cond) else ""))
    if not cond:
        FAILS.append(what)
    return bool(cond)


def show(exts):
    return "(" + ", ".join(sorted(exts)) + ")" if exts is not None else "(not read)"


def same_list(got, want):
    """A home that is a list: the same extensions, none of them twice."""
    return got is not None and sorted(got) == sorted(want)


def path_of(key):
    for k, rel, env in SOURCES:
        if k == key:
            p = os.environ.get(env)
            return (os.path.abspath(p), True) if p else (os.path.join(ROOT, *rel.split("/")), False)
    raise KeyError(key)


def read_text(key):
    p, _ = path_of(key)
    with io.open(p, encoding="utf-8", errors="surrogateescape") as f:
        return f.read()


# --------------------------------------------------------------------------------------------- #
# Python: module-level literals, read with ast                                                    #
# --------------------------------------------------------------------------------------------- #
class Unreadable(Exception):
    pass


_OWN_SCOPE = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef, ast.ListComp, ast.SetComp,
              ast.DictComp, ast.GeneratorExp)


def module_env(tree):
    """{name: value node} for every module-level `NAME = <expr>` that is the ONLY thing setting NAME. A
    name that is set by anything else as well - a second assignment, `NAME += ...`, one inside an `if` or
    a loop, a function holding `global NAME` - maps to None: its literal is then not what the program
    runs with, and which of the two counts is not a thing to guess."""
    env, plain = {}, set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            n = node.targets[0].id
            env[n] = None if n in env else node.value
            plain.add(id(node.targets[0]))

    def sets(node, only):
        """Every other NAME set below `node`; `only` None for the module's own scope, else the names a
        function declares global."""
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, _OWN_SCOPE):
                g = set(x for n in ast.walk(ch) if isinstance(n, ast.Global) for x in n.names)
                if g:
                    sets(ch, g)
                continue
            if (isinstance(ch, ast.Name) and not isinstance(ch.ctx, ast.Load) and id(ch) not in plain
                    and (only is None or ch.id in only)):
                env[ch.id] = None
            sets(ch, only)
    sets(tree, None)
    return env


def py_eval(node, env, others=None, depth=0):
    """The value of a literal expression: constants, tuples, lists, sets, dicts, + of two of them,
    frozenset/set/tuple/list(<one of them>), a module-level name, and <module>.<name> for a module in
    `others` ({module name: its env}). Anything else is Unreadable - never a guess."""
    if depth > 20:
        raise Unreadable("names refer to each other too deeply")
    ev = lambda n: py_eval(n, env, others, depth + 1)       # noqa: E731
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, (ast.Tuple, ast.List)):
        return tuple(ev(e) for e in node.elts)
    if isinstance(node, ast.Set):
        return frozenset(ev(e) for e in node.elts)
    if isinstance(node, ast.Dict):
        if any(k is None for k in node.keys):
            raise Unreadable("a ** inside a dict")
        return dict((ev(k), ev(v)) for k, v in zip(node.keys, node.values))
    if isinstance(node, ast.Name):
        if node.id not in env:
            raise Unreadable("%s is not a module-level name" % node.id)
        if env[node.id] is None:
            raise Unreadable("%s is assigned or changed more than once" % node.id)
        return ev(env[node.id])
    if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and others
            and node.value.id in others):
        oenv = others[node.value.id]
        if oenv.get(node.attr) is None:
            raise Unreadable("%s.%s is not one module-level name" % (node.value.id, node.attr))
        return py_eval(oenv[node.attr], oenv, None, depth + 1)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return ev(node.left) + ev(node.right)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) <= 1
            and not node.keywords and node.func.id in ("frozenset", "set", "tuple", "list")):
        v = ev(node.args[0]) if node.args else ()              # frozenset() is the empty set
        return frozenset(v) if node.func.id in ("frozenset", "set") else tuple(v)
    raise Unreadable(ast.dump(node)[:100])


def py_value(env, name, others=None):
    if name not in env:
        raise Unreadable("%s is not assigned at module level" % name)
    if env[name] is None:
        raise Unreadable("%s is assigned or changed more than once" % name)
    return py_eval(env[name], env, others)


def py_lists_naming(tree, needle, skip=()):
    """Every tuple / list / set literal of strings in the file (anywhere) holding `needle` - but the
    ones inside the value of a module-level name in `skip`."""
    env = module_env(tree)
    skipped = set()
    for name in skip:
        if env.get(name) is not None:
            skipped.update(id(n) for n in ast.walk(env[name]))
    found = []
    for node in ast.walk(tree):
        if id(node) in skipped:
            continue
        if isinstance(node, (ast.Tuple, ast.List, ast.Set)) and node.elts and all(
                isinstance(e, ast.Constant) and isinstance(e.value, str) for e in node.elts):
            vals = [e.value for e in node.elts]
            if needle in vals:
                found.append((node.lineno, vals))
    return found


def signature_counts(fn, mount, pkg, exts):
    """library_signature itself, run over a folder holding one file of every extension in `exts` (lower
    and upper case): the extensions whose file it counts. The function is the file's own; what it calls
    beside the os module is stubbed (one plain root, no game folder, no archive, nothing misplaced) and
    MOUNT_EXTS and PKG_FILE_EXTS are the values the file's literals give them."""
    root = tempfile.mkdtemp(prefix="pms-mount-lists-")
    try:
        for i, e in enumerate(sorted(exts)):
            for nm in ("low%d%s" % (i, e), "UP%d%s" % (i, e.upper())):
                with open(os.path.join(root, nm), "wb") as f:
                    f.write(b"x")
        ns = {"os": os, "MOUNT_EXTS": mount, "PKG_FILE_EXTS": pkg, "is_game_folder": lambda *a: False,
              "archive_group": lambda *a: None, "misplaced_game_files": lambda *a: ([], root),
              "pcfolders": types.SimpleNamespace(walk_root=lambda r, *a, **k: os.walk(r))}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), "server.py", "exec"), ns)
        sig = ns["library_signature"]({}, roots=[{"path": root, "state": "ok"}])
        got = [os.path.basename(str(r[0])) for r in sig if os.path.dirname(str(r[0])) == root]
        low = set(os.path.splitext(n)[1].lower() for n in got if n.startswith("low"))
        up = set(os.path.splitext(n)[1].lower() for n in got if n.startswith("UP"))
        if low != up:
            raise Unreadable("it counts %s in lower case and %s in upper case" % (show(low), show(up)))
        return low
    finally:
        shutil.rmtree(root, ignore_errors=True)


def endswith_exts(fn, env, others=None):
    """Every extension a function asks .endswith() about: [(line, value)], each argument read as a
    literal (Unreadable for anything else)."""
    out = []
    for node in ast.walk(fn):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "endswith" and node.args):
            v = py_eval(node.args[0], env, others)
            out.append((node.lineno, (v,) if isinstance(v, str) else tuple(v)))
    return out


# --------------------------------------------------------------------------------------------- #
# C: comments out, strings kept                                                                  #
# --------------------------------------------------------------------------------------------- #
def c_code(text):
    """The text with every comment replaced by a space; strings and character literals kept whole."""
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(" " + "\n" * text.count("\n", i, j))
            i = j
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
            out.append(" ")
        elif ch in "\"'":
            j = i + 1
            while j < n and text[j] != ch:
                j += 2 if text[j] == "\\" else 1
            out.append(text[i:j + 1])
            i = j + 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


_C_STR = r'"(?:[^"\\\n]|\\.)*"'


def c_string_lists(code):
    """Every brace initializer made only of string literals (and a NULL / 0 terminator):
    [(line, [strings], terminated)]."""
    found = []
    for m in re.finditer(r"\{(\s*%s\s*(?:,\s*%s\s*)*(?:,\s*(?:NULL|0)\s*)?,?\s*)\}" % (_C_STR, _C_STR), code):
        body = m.group(1)
        vals = [bytes(s[1:-1], "utf-8").decode("unicode_escape") for s in re.findall(_C_STR, body)]
        found.append((code.count("\n", 0, m.start()) + 1, vals, bool(re.search(r",\s*(?:NULL|0)\s*,?\s*$", body))))
    return found


def as_ext(s):
    s = s.lower()
    return s if s.startswith(".") else "." + s


def c_function(code, name):
    """The body of `name`'s definition (the first `name(` followed by a `{` before any `;`)."""
    for m in re.finditer(r"\b%s\s*\(" % re.escape(name), code):
        j = m.end()
        depth = 1
        while j < len(code) and depth:
            depth += {"(": 1, ")": -1}.get(code[j], 0)
            j += 1
        k = j
        while k < len(code) and code[k] in " \t\r\n":
            k += 1
        if k < len(code) and code[k] == "{":
            depth, e = 0, k
            while e < len(code):
                if code[e] == "{":
                    depth += 1
                elif code[e] == "}":
                    depth -= 1
                    if depth == 0:
                        return code[k + 1:e]
                elif code[e] == '"':
                    e += 1
                    while code[e] != '"':
                        e += 2 if code[e] == "\\" else 1
                e += 1
            return None
    return None


# --------------------------------------------------------------------------------------------- #
# The page: its own statements, run in node                                                     #
# --------------------------------------------------------------------------------------------- #
def page_statements(html):
    """(statements, problems): the three declarations, each found exactly once."""
    stmts, bad = [], []
    for name in ("MOUNT_FMTS", "SEND_BACKUP"):
        hits = re.findall(r"^var %s=.*;[ \t]*$" % name, html, re.M)
        if len(hits) != 1:
            bad.append("var %s= is on %d line(s), not 1" % (name, len(hits)))
        else:
            stmts.append(hits[0])
    starts = [m.start() for m in re.finditer(r"^var FT=\{", html, re.M)]
    if len(starts) != 1:
        bad.append("var FT={ starts %d time(s), not 1" % len(starts))
    else:
        end = html.find("\n};", starts[0])
        if end < 0:
            bad.append("var FT={ has no closing line")
        else:
            stmts.append(html[starts[0]:end + 3])
    return stmts, bad


# An index, up to its own closing bracket: what is in it may hold an index too, three deep - X[A[B[i]]].
_PAGE_INDEX = r"\[[^\[\]\n]*\]"
for _ in range(3):
    _PAGE_INDEX = r"\[(?:[^\[\]\n]|%s)*\]" % _PAGE_INDEX
# One of the lists (or the table they are in), and what may follow it: a member, an index.
_PAGE_LIST = (r"(?<![\w$.])(?:window\s*\.\s*)?(?:MOUNT_FMTS|SEND_BACKUP|FT)"
              r"(?:\s*\.\s*[\w$]+|\s*%s){0,2}" % _PAGE_INDEX)
_PAGE_WRITES = re.compile(
    r"%(l)s\s*(?:[-+*/%%&|^]|<<|>>>?)?=(?![=>])|%(l)s\s*(?:\+\+|--)|(?:\+\+|--|\bdelete\s)\s*%(l)s"
    r"|%(l)s\s*\.\s*%(m)s\s*(?:\.\s*(?:apply|call)\s*)?\(|\b%(m)s\s*\.\s*(?:apply|call)\s*\(\s*%(l)s"
    r"|\bObject\s*\.\s*(?:assign|defineProperty|defineProperties|setPrototypeOf)\s*\(\s*%(l)s"
    % {"l": _PAGE_LIST, "m": "(?:push|unshift|splice|pop|shift|sort|reverse|fill|copyWithin|compile)"})


def page_writes(html, stmts):
    """Every statement of the page, beside the three declarations, that sets or changes MOUNT_FMTS,
    SEND_BACKUP or FT (or something in them): ["line N: ..."]. What node runs below is the declarations
    alone, so a list changed after its declaration would read as the list it no longer is."""
    for s in stmts:
        html = html.replace(s, "\n" * s.count("\n"), 1)
    out = []
    for m in _PAGE_WRITES.finditer(html):
        a = html.rfind("\n", 0, m.start()) + 1
        out.append("line %d: %s" % (html.count("\n", 0, m.start()) + 1, html[a:html.find("\n", m.end())].strip()[:100]))
    return out


NODE_MAIN = r"""
var U=%s, hits=[];
for(var i=0;i<U.length;i++){ var e=U[i];
  if(SEND_BACKUP.test("x"+e)&&SEND_BACKUP.test("GAME"+e.toUpperCase())) hits.push(e); }
var mf=[]; for(var k in MOUNT_FMTS) if(Object.prototype.hasOwnProperty.call(MOUNT_FMTS,k)&&MOUNT_FMTS[k]) mf.push(k);
var ik=[]; for(var k2 in FT.imageKind) if(Object.prototype.hasOwnProperty.call(FT.imageKind,k2)) ik.push(k2);
var iev=[]; for(var k3 in FT.imageExt) if(Object.prototype.hasOwnProperty.call(FT.imageExt,k3)) iev.push(FT.imageExt[k3]);
console.log(JSON.stringify({mount_fmts:mf, send_backup:{source:SEND_BACKUP.source, flags:SEND_BACKUP.flags, hits:hits},
  mountExts:FT.mountExts, probeExts:FT.probeExts, magicProven:FT.magicProven, imageKind:ik, imageExtValues:iev}));
"""


def run_node(stmts, universe):
    if not shutil.which("node"):
        return None, "node is not installed"
    js = "\n".join(stmts) + "\n" + (NODE_MAIN % json.dumps(sorted(universe)))
    fd, p = tempfile.mkstemp(suffix=".js", prefix="pms-mount-lists-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(js.encode("utf-8"))
        r = subprocess.run(["node", p], capture_output=True, encoding="utf-8", errors="replace", timeout=120)
    finally:
        os.unlink(p)
    if r.returncode != 0:
        return None, (r.stderr or r.stdout).strip()[:300]
    try:
        return json.loads(r.stdout.strip().splitlines()[-1]), ""
    except (ValueError, IndexError):
        return None, "node printed no answer: %r" % r.stdout[:200]


def regex_alternation(source, flags):
    """SEND_BACKUP read as what it is meant to be: \\.(a|b|c)$ with the i flag -> {".a", ".b", ".c"};
    None when it is any other shape."""
    m = re.match(r"^\\\.\(([A-Za-z0-9_]+(?:\|[A-Za-z0-9_]+)*)\)\$$", source or "")
    if not m or "i" not in (flags or ""):
        return None
    return ["." + a.lower() for a in m.group(1).split("|")]


# --------------------------------------------------------------------------------------------- #
# The classifier, on the four names that left                                                    #
# --------------------------------------------------------------------------------------------- #
def load_filetypes():
    p, overridden = path_of("filetypes")
    comp = os.path.join(ROOT, "companion")
    if comp not in sys.path:
        sys.path.insert(0, comp)
    if not overridden:
        import filetypes as ft      # noqa: E402 - the real module, as the companion imports it
        return ft
    spec = importlib.util.spec_from_file_location("filetypes_under_test", p)
    ft = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ft)
    return ft


def image_bytes(size, superblock):
    """A PFS superblock (version 2, its magic at 8) - or, without one, bytes that carry no magic at
    all and are not text (0, 1, ... 255 over and over): what an image of an unproven format with a
    damaged head looks like, which the classifier still files as the image its NAME says."""
    if not superblock:
        return (bytes(range(256)) * (size // 256 + 1))[:size]
    b = bytearray(size)
    b[0:8] = (2).to_bytes(8, "little")
    b[8:16] = (20130315).to_bytes(8, "little")
    b[0x20:0x30] = b"pms-mount-lists!"                # not all zero past the magic
    return bytes(b)


def reader(data):
    return lambda off, ln: data[off:off + ln]


# --------------------------------------------------------------------------------------------- #
def main():
    print("test_mount_lists")
    names, rows = header_lines(), ["[%s] %s" % (h, w) for h, w, _, _ in PERTURBATIONS]
    ok(names == rows, "self: the '# PERTURBED:' lines name exactly the PERTURBATIONS rows, in their order",
       repr(sorted(set(names) ^ set(rows)))[:400])
    for key, rel, env in SOURCES:
        p, over = path_of(key)
        if over:
            print("  (perturbation run: %s is read from %s)" % (key, p))
    canon = set(CONTRACT_MOUNT_EXTS)
    every_ext = set(CONTRACT_MOUNT_EXTS) | set(GONE)

    # ---- the readers themselves (controls) ---------------------------------------------------
    print("== the readers")
    t = ast.parse("A = ('.x', '.y')\nB = A + ('.z',)\nC = frozenset(['.x'])\nD = {'.x': 'k'}\n"
                  "def f(low):\n    return low.endswith(A) or low.endswith('.q')\n")
    e = module_env(t)
    fn = [n for n in t.body if isinstance(n, ast.FunctionDef)][0]
    ok(py_value(e, "B") == (".x", ".y", ".z") and py_value(e, "C") == frozenset([".x"])
       and py_value(e, "D") == {".x": "k"}
       and sorted(x for _, v in endswith_exts(fn, e) for x in v) == [".q", ".x", ".y"],
       "control: the Python reader evaluates tuples, +, frozenset, dicts and every endswith() argument")
    try:
        py_eval(ast.parse("f(1)").body[0].value, {})
        unread = False
    except Unreadable:
        unread = True
    ok(unread, "control: the Python reader refuses what is not a literal (a call it does not know)")
    base = "A = ('.x',)\nB = ('.y',)\n"
    again = ("A += ('.z',)\n", "A = ('.z',)\n", "if B:\n    A = ()\n", "for A in B:\n    pass\n", "A, C = B, B\n",
             "def g():\n    global A\n    A = A + ('.z',)\n", "del A\n")
    kept = ("def g():\n    A = 1\n    return A\n", "C = [A for A in B]\n", "C = A + B\n", "class K:\n    A = 1\n")
    ok(all(module_env(ast.parse(base + s)) .get("A", 1) is None for s in again)
       and all(py_value(module_env(ast.parse(base + s)), "A") == (".x",) for s in kept)
       and py_eval(ast.parse("frozenset()").body[0].value, {}) == frozenset(),
       "control: the Python reader refuses a name set or changed anywhere but in its one declaration (+=, an if, a "
       "loop, a function's global), not one another scope reuses - and reads an empty frozenset()")
    decl = "var MOUNT_FMTS={a:1};\n"
    writes = ("MOUNT_FMTS.iso=1;", 'MOUNT_FMTS["iso"]=1;', "MOUNT_FMTS={iso:1};", "window.MOUNT_FMTS.iso=1;",
              'FT.mountExts.push(".iso");', 'FT.mountExts[4]=".iso";', 'FT.imageKind[".iso"]="x";',
              "FT.probeExts=FT.mountExts;", "SEND_BACKUP=/x/;", "delete MOUNT_FMTS.a;", "Object.assign(MOUNT_FMTS,{iso:1});",
              'FT["magicProven"].push(".iso");', "MOUNT_FMTS[X[i]]=1;", 'FT.imageKind[FT.probeExts[4]]="x";',
              "MOUNT_FMTS[String(X[K[i+1]]).slice(1)]=1;", "delete FT.imageKind[X[i]];", "FT[N[0]][X[i]]+=1;",
              "FT.mountExts.push.apply(FT.mountExts,X);", "Array.prototype.push.apply(FT.mountExts,X);",
              "[].splice.call(FT[N[0]],0,1);")
    reads = ("if(MOUNT_FMTS[x]===1) y=1;", "y=MOUNT_FMTS[x];", "var e=FT.mountExts;", "if(FT.head<=n&&FT.head!=n) y=2;",
             "y=FT.mountExts.indexOf(x)>=0;", "SEND_BACKUP.test(n);", "z.FT=1;", "MYFT.a=1;", "kind=FT.imageKind[e]==k;",
             "y=MOUNT_FMTS[X[i]];", "if(MOUNT_FMTS[X[K[i]]]==1) y=1;", "z[MOUNT_FMTS[X[i]]]=1;", "z.push(FT.mountExts[X[i]]);",
             "z.push.apply(z,FT.mountExts);")
    ok(all(len(page_writes(decl + s + "\n", [decl.strip()])) == 1 for s in writes)
       and not any(page_writes(decl + s + "\n", [decl.strip()]) for s in reads),
       "control: the page reader sees a list set, grown, cut or reordered by its name after its declaration (%d ways, an "
       "index inside an index among them), and no mere use of one (%d)" % (len(writes), len(reads)),
       "; ".join([s for s in writes if not page_writes(decl + s, [decl.strip()])]
                 + [s for s in reads if page_writes(decl + s, [decl.strip()])]))
    sample = c_code('/* { ".iso", NULL } */\nstatic const char *A[] = { ".a", ".b", NULL };\n'
                    '// { ".img" }\nconst char *B[2] = { "X", "Y" };\nint f(const char *ext) {\n'
                    '    return !strcmp(ext, "q") || g("{");\n}\n')
    cl = c_string_lists(sample)
    ok([(v, term) for _, v, term in cl] == [([".a", ".b"], True), (["X", "Y"], False)]
       and "strcmp(ext, \"q\")" in (c_function(sample, "f") or ""),
       "control: the C reader skips comments, finds every list of strings and a function's body",
       repr(cl))

    # ---- filetypes: the canonical list ---------------------------------------------------------
    print("== companion/filetypes.py (the canonical list)")
    ft_env, ft_mount, ft_probe, ft_proven, ft_kinds = None, None, None, None, None
    try:
        ft_tree = ast.parse(read_text("filetypes"))
        ft_env = module_env(ft_tree)
        ft_mount = py_value(ft_env, "MOUNT_EXTS")
        ft_probe = py_value(ft_env, "PROBE_EXTS")
        ft_proven = py_value(ft_env, "MAGIC_PROVEN")
        ft_kinds = py_value(ft_env, "IMAGE_KIND_BY_EXT")
        why = ""
    except (Unreadable, SyntaxError, OSError) as ex:
        why = str(ex)
    ft_read = all(x is not None for x in (ft_mount, ft_probe, ft_proven, ft_kinds))
    ok(ft_read, "filetypes: MOUNT_EXTS, PROBE_EXTS, MAGIC_PROVEN and IMAGE_KIND_BY_EXT are read "
       "from their literals", why)
    ok(isinstance(ft_mount, tuple) and ft_mount == CONTRACT_MOUNT_EXTS,
       "filetypes: MOUNT_EXTS is CONTRACT B3's tuple %s" % show(CONTRACT_MOUNT_EXTS), "it is %r" % (ft_mount,))
    ft_real = None
    try:
        ft_real = load_filetypes()
    except Exception as ex:     # noqa: BLE001 - reported as the check's failure
        why = "%s: %s" % (type(ex).__name__, ex)
    if ft_real is not None and ft_read:
        ok(tuple(ft_real.MOUNT_EXTS) == ft_mount and tuple(ft_real.PROBE_EXTS) == tuple(ft_probe)
           and frozenset(ft_real.MAGIC_PROVEN) == frozenset(ft_proven)
           and dict(ft_real.IMAGE_KIND_BY_EXT) == dict(ft_kinds),
           "control: what the parse reads is what Python imports from the same file")
    else:
        ok(False, "control: what the parse reads is what Python imports from the same file", why)
    mount = set(ft_mount or ())
    ok(ft_kinds is not None and sorted(ft_kinds) == sorted(mount) and all(
        str(v).startswith("image_") for v in ft_kinds.values()),
       "filetypes: IMAGE_KIND_BY_EXT maps exactly the mount list to image_* kinds",
       "its keys are %s" % show(ft_kinds))
    ok(ft_probe is not None and set(ft_probe) >= mount,
       "filetypes: PROBE_EXTS holds the mount list", "it is %r" % (ft_probe,))
    ok(ft_proven is not None and set(ft_proven) <= mount,
       "filetypes: MAGIC_PROVEN is a subset of the mount list", "it is %s" % show(ft_proven))
    if ft_env is not None:
        # MOUNT_EXTS is the list and MAGIC_PROVEN a subset of it by design (both checked above).
        others = [(ln, v) for ln, v in py_lists_naming(ft_tree, ".ffpfsc", ("MOUNT_EXTS", "MAGIC_PROVEN"))]
        ok(all(sorted(v) == sorted(mount) or set(v) >= mount for _, v in others),
           "filetypes: no other list there names .ffpfsc without the rest of the mount list",
           "; ".join("line %d %r" % (ln, v) for ln, v in others))
    every_ext |= mount | set(ft_probe or ()) | set(ft_proven or ())

    # ---- server.py -------------------------------------------------------------------------------
    print("== companion/server.py")
    sv_mount = sv_pkg = None
    sig = []
    try:
        sv_tree = ast.parse(read_text("server.py"))
        sv_env = module_env(sv_tree)
        others = {"filetypes": ft_env} if ft_env else None
        sv_mount = py_value(sv_env, "MOUNT_EXTS", others)
        sv_pkg = py_value(sv_env, "PKG_FILE_EXTS", others)
        fns = [n for n in sv_tree.body if isinstance(n, ast.FunctionDef) and n.name == "library_signature"]
        if len(fns) != 1:
            raise Unreadable("library_signature is defined %d time(s)" % len(fns))
        sig = endswith_exts(fns[0], sv_env, others)
        why = ""
    except (Unreadable, SyntaxError, OSError) as ex:
        sv_tree = None
        why = str(ex)
    ok(sv_mount is not None and sv_pkg is not None and bool(sig),
       "server.py: MOUNT_EXTS, PKG_FILE_EXTS and every endswith() of library_signature are read", why)
    ok(same_list(sv_mount, mount), "server.py: MOUNT_EXTS is the mount list", "it is %r" % (sv_mount,))
    seen = set(x.lower() for _, v in sig for x in v)
    sig_mount = seen - set(sv_pkg or ())
    ok(sv_pkg is not None and not (set(sv_pkg) & canon) and not (set(sv_pkg) & {".iso", ".img", ".ffpfsx"}),
       "server.py: PKG_FILE_EXTS names packages only (no mount image, no disc)", "it is %r" % (sv_pkg,))
    ok(bool(sig) and sig_mount == mount,
       "server.py: library_signature fingerprints the package names and exactly the mount list",
       "beside the package names it counts %s" % show(sig_mount))
    # ...and RUN, so an extension it asks for in any other way than .endswith() counts too
    ran, why = None, "library_signature or a list it uses was not read"
    if sig and sv_mount is not None:
        try:
            ran = signature_counts(fns[0], sv_mount, sv_pkg, every_ext | seen | set(ft_probe or ()) | set(
                (".zip", ".rar", ".7z", ".elf", ".exe", ".part", ".txt", ".ffpfscx", ".pkgx")))
            why = "it counts %s" % show(ran)
        except Exception as ex:     # noqa: BLE001 - whatever the function raises is the check's failure
            why = "it could not be run: %s: %s" % (type(ex).__name__, ex)
        sig_mount |= (ran or set()) - set(sv_pkg or ())
    ok(ran is not None and ran == set(sv_pkg or ()) | mount,
       "server.py: library_signature, run over a file of every extension, counts the package names and exactly the "
       "mount list", why)
    if sv_tree is not None:
        others_l = py_lists_naming(sv_tree, ".ffpfsc")
        ok(bool(others_l) and all(sorted(v) == sorted(mount) for _, v in others_l),
           "server.py: every literal list naming .ffpfsc is the mount list (%d found)" % len(others_l),
           "; ".join("line %d %r" % (ln, v) for ln, v in others_l if sorted(v) != sorted(mount)))
    every_ext |= set(sv_mount or ()) | sig_mount

    # ---- server.c ------------------------------------------------------------------------------
    print("== ps5-app/onconsole/server.c")
    sc_back, lists, def_line = None, [], 0
    try:
        sc = c_code(read_text("server.c"))
        defs = list(re.finditer(r"\bBACKUP_EXTS\s*\[\s*\]\s*=\s*\{([^}]*)\}", sc))
        lists = [(ln, v, term) for ln, v, term in c_string_lists(sc) if any(as_ext(x) == ".ffpfsc" for x in v)]
        if len(defs) != 1:
            raise Unreadable("BACKUP_EXTS is defined %d time(s)" % len(defs))
        def_line = sc.count("\n", 0, defs[0].start(1) - 1) + 1      # the line of its "{"
        body = defs[0].group(1)
        if not re.fullmatch(r"\s*(?:%s\s*,\s*)*NULL\s*,?\s*" % _C_STR, body):
            raise Unreadable("BACKUP_EXTS is not a list of string literals ended by NULL: {%s}" % body.strip()[:120])
        sc_back = [bytes(s[1:-1], "utf-8").decode("unicode_escape") for s in re.findall(_C_STR, body)]
        why = ""
    except (Unreadable, OSError) as ex:
        why = str(ex)
    ok(sc_back is not None, "server.c: BACKUP_EXTS is read (string literals, NULL last)", why)
    ok(same_list(sc_back, mount), "server.c: BACKUP_EXTS is the mount list", "it is %r" % (sc_back,))
    rest = [(ln, v) for ln, v, _ in lists if ln != def_line]
    ok(sc_back is not None and all(sorted(as_ext(x) for x in v) == sorted(mount) for _, v in rest),
       "server.c: every other list naming ffpfsc is the mount list (lib_image_format's EXT and FMT; %d found)"
       % len(rest), "; ".join("line %d %r" % (ln, v) for ln, v in rest))
    every_ext |= set(sc_back or ()) | set(as_ext(x) for _, v, _ in lists for x in v)

    # ---- shared/pms_ftype.h --------------------------------------------------------------------
    print("== shared/pms_ftype.h")
    is_mount = fmt_map = proven_h = kind_exts = magic_exts = None
    try:
        hc = c_code(read_text("pms_ftype.h"))
        b = c_function(hc, "pms_ft_is_mount_ext")
        if b is None:
            raise Unreadable("pms_ft_is_mount_ext is not defined")
        if not re.fullmatch(r'\s*return\s+!strcmp\(ext,\s*"\w+"\)(?:\s*\|\|\s*!strcmp\(ext,\s*"\w+"\))*\s*;\s*', b):
            raise Unreadable("pms_ft_is_mount_ext is not one return of !strcmp(ext, \"...\") || ...: %s"
                             % b.strip()[:160])
        is_mount = ["." + x for x in re.findall(r'strcmp\(ext,\s*"(\w+)"\)', b)]
        bits = dict((n, int(v)) for n, v in re.findall(r"#define\s+(PMS_FT_FMT_\w+)\s+(\d+)u?\b", hc))
        fb = c_function(hc, "pms_ft_fmt_bit") or ""
        pairs = re.findall(r'!strcmp\(ext,\s*"(\w+)"\)\s*\?\s*(PMS_FT_FMT_\w+)', fb)
        if not pairs or any(n not in bits for _, n in pairs):
            raise Unreadable("pms_ft_fmt_bit does not map extensions to PMS_FT_FMT_* bits: %s" % fb.strip()[:160])
        fmt_map = dict((bits[n], "." + x) for x, n in pairs)
        m = re.search(r"#define\s+PMS_FT_MAGIC_PROVEN\s+([^\n]+)", hc)
        if not m:
            raise Unreadable("PMS_FT_MAGIC_PROVEN is not defined")
        proven_h = []
        for tok in [x.strip(" ()\t") for x in m.group(1).split("|")]:
            if re.fullmatch(r"0+u?", tok):
                continue
            if tok not in bits or bits[tok] not in fmt_map:
                raise Unreadable("PMS_FT_MAGIC_PROVEN names %r, not a format bit pms_ft_fmt_bit maps" % tok)
            proven_h.append(fmt_map[bits[tok]])
        kind_exts = ["." + x for x in re.findall(r'"(\w+)"', c_function(hc, "pms_ft_image_kind") or "")
                     if not x.startswith("image_")]
        mo = c_function(hc, "pms_image_magic_ok") or ""
        magic_exts = ["." + x for x in re.findall(r'pms_ft_eq_ci\(x,\s*"(\w+)"\)', mo)]
        why = ""
    except (Unreadable, OSError) as ex:
        why = str(ex)
    ok(is_mount is not None and fmt_map is not None and proven_h is not None,
       "pms_ftype.h: pms_ft_is_mount_ext, pms_ft_fmt_bit and PMS_FT_MAGIC_PROVEN are read", why)
    ok(same_list(is_mount, mount), "pms_ftype.h: pms_ft_is_mount_ext answers exactly the mount list",
       "it answers %r" % (is_mount,))
    ok(fmt_map is not None and sorted(fmt_map.values()) == sorted(mount) and len(fmt_map) == len(mount),
       "pms_ftype.h: pms_ft_fmt_bit gives one PMS_FT_FMT_* bit to each extension of the mount list",
       "it maps %r" % (fmt_map,))
    ok(magic_exts is not None and same_list(magic_exts, mount),
       "pms_ftype.h: pms_image_magic_ok checks exactly the mount list", "it checks %r" % (magic_exts,))
    ok(kind_exts is not None and bool(kind_exts) and set(kind_exts) <= mount,
       "pms_ftype.h: pms_ft_image_kind names no extension outside the mount list", "it names %r" % (kind_exts,))
    every_ext |= set(is_mount or ()) | set((fmt_map or {}).values()) | set(magic_exts or ()) | set(kind_exts or ())

    # ---- the page ------------------------------------------------------------------------------
    print("== web/index.html")
    pg, html = None, ""
    try:
        html = read_text("page")
        stmts, bad = page_statements(html)
    except OSError as ex:
        stmts, bad = [], [str(ex)]
    if not bad:
        pg, why = run_node(stmts, sorted(every_ext | {".pkg", ".zip", ".elf", ".bin", ".exe", ".ffpfs.part",
                                                     ".part", ".ffpfscx", ".xffpfsc"}))
    else:
        why = "; ".join(bad)
    ok(pg is not None, "page: MOUNT_FMTS, SEND_BACKUP and FT run in node from their own lines", why)
    changed = page_writes(html, stmts) if not bad else ["the declarations were not found"]
    ok(not changed, "page: nothing sets or changes MOUNT_FMTS, SEND_BACKUP or FT after its declaration",
       "; ".join(changed[:4]))
    pg = pg or {}
    mf = ["." + k.lower() for k in pg.get("mount_fmts", [])] if pg else None
    ok(same_list(mf, mount), "page: MOUNT_FMTS is the mount list", "it is %r" % (mf,))
    sb = pg.get("send_backup") or {}
    alts = regex_alternation(sb.get("source"), sb.get("flags"))
    ok(alts is not None, "page: SEND_BACKUP is \\.(a|b|...)$ with the i flag",
       "it is /%s/%s" % (sb.get("source"), sb.get("flags")))
    ok(same_list(alts, mount), "page: SEND_BACKUP's alternation is the mount list", "it is %r" % (alts,))
    hits = sb.get("hits")
    ok(hits is not None and sorted(hits) == sorted(mount),
       "page: SEND_BACKUP, run on every extension any home names, matches the mount list and only it "
       "(either case)", "it matches %r" % (hits,))
    ok(same_list(pg.get("mountExts"), mount) and same_list(pg.get("mountExts"), list(ft_mount or ())),
       "page: FT.mountExts is filetypes.MOUNT_EXTS", "it is %r" % (pg.get("mountExts"),))
    ok(ft_probe is not None and same_list(pg.get("probeExts"), list(ft_probe)),
       "page: FT.probeExts is filetypes.PROBE_EXTS", "it is %r, filetypes has %r" % (pg.get("probeExts"), ft_probe))
    ok(same_list(pg.get("imageKind"), mount), "page: FT.imageKind maps exactly the mount list to image_* kinds",
       "its keys are %r" % (pg.get("imageKind"),))
    ok(same_list(pg.get("imageExtValues"), mount), "page: FT.imageExt names exactly the mount list",
       "it names %r" % (pg.get("imageExtValues"),))

    # ---- MAGIC_PROVEN, three homes -------------------------------------------------------------
    print("== MAGIC_PROVEN")
    pp = pg.get("magicProven")
    ok(ft_proven is not None and proven_h is not None and pp is not None
       and set(ft_proven) == set(proven_h) == set(pp) and len(set(pp)) == len(pp),
       "MAGIC_PROVEN: filetypes.MAGIC_PROVEN == PMS_FT_MAGIC_PROVEN == FT.magicProven",
       "filetypes %s, pms_ftype.h %s, page %s" % (show(ft_proven), show(proven_h), show(pp)))

    # ---- the four that left --------------------------------------------------------------------
    print("== .iso, .img, .fpkg and .ffpfsx")
    homes = {"filetypes MOUNT_EXTS": ft_mount, "filetypes IMAGE_KIND_BY_EXT": list(ft_kinds or ()),
             "server.py MOUNT_EXTS": sv_mount, "library_signature": sorted(sig_mount),
             "server.c BACKUP_EXTS": sc_back, "pms_ft_is_mount_ext": is_mount,
             "pms_ft_fmt_bit": list((fmt_map or {}).values()), "pms_ft_image_kind": kind_exts,
             "MOUNT_FMTS": mf, "SEND_BACKUP": alts, "FT.mountExts": pg.get("mountExts"),
             "FT.imageKind": pg.get("imageKind")}
    holding = ["%s has %s" % (h, ", ".join(sorted(set(v or ()) & set(GONE)))) for h, v in sorted(homes.items())
               if set(v or ()) & set(GONE)]
    ok(not holding and all(v is not None for v in homes.values()),
       "none of the %d homes names .iso, .img, .fpkg or .ffpfsx" % len(homes),
       "; ".join(holding) or "a home was not read")
    if ft_real is not None:
        mb = 1 << 20
        ctl = ft_real.classify("GAME.ffpfsc", mb, reader(image_bytes(mb, True)))
        ok(ctl.get("action") == "mount_image" and str(ctl.get("kind")).startswith("image_"),
           "control: a PFS superblock named .ffpfsc is a mount image", "it is %r" % (ctl,))
        # With no format proven, a mount image's name alone makes it that image (sent with a
        # warning) - the path a name that left the list must never take.
        ctl2 = ft_real.classify("GAME.ffpkg", mb, reader(image_bytes(mb, False)), magic_proven=frozenset())
        ok(ctl2.get("kind") == "image_ufs2" and "image_magic_unverified" in (ctl2.get("warns") or []),
           "control: bytes with no magic named .ffpkg (no format proven) are the image the name says",
           "it is %r" % (ctl2,))
        for g in GONE:
            v = ft_real.classify("GAME" + g, mb, reader(image_bytes(mb, True)))
            ok(v.get("action") != "mount_image" and v.get("dest") != "watch_folder",
               "classify: a PFS superblock named %s is never sent to the mount lane" % g,
               "it is %s / %s / %s" % (v.get("kind"), v.get("action"), v.get("dest")))
            z = ft_real.classify("GAME" + g, mb, reader(image_bytes(mb, False)), magic_proven=frozenset())
            ok(not str(z.get("kind")).startswith("image_") and z.get("action") != "mount_image",
               "classify: %s with no image magic is no image_* kind" % g,
               "it is %s / %s" % (z.get("kind"), z.get("action")))
    else:
        ok(False, "classify: the four names that left (the classifier could not be loaded)")

    print()
    print("test_mount_lists: %s (%d checks%s)" % ("OK" if not FAILS else "FAILED", CHECKS[0],
                                                   (", %d failed" % len(FAILS)) if FAILS else ""))
    return 1 if FAILS else 0


# --------------------------------------------------------------------------------------------- #
# Perturbations: one home broken in a COPY per row                                               #
# --------------------------------------------------------------------------------------------- #
_FT_LIST = 'MOUNT_EXTS = (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat")'
_C_LIST = 'static const char *BACKUP_EXTS[] = { ".ffpfsc", ".ffpfs", ".ffpkg", ".exfat", NULL };'
_PAGE_FMTS = "var MOUNT_FMTS={ffpfsc:1,ffpfs:1,ffpkg:1,exfat:1};"
_PAGE_SEND = "var SEND_BACKUP=/\\.(ffpfsc|ffpkg|exfat|ffpfs)$/i;"
_SIG_IF = 'if not (low.endswith(".pkg") or low.endswith(MOUNT_EXTS) or low.endswith(".fpkg")):'
_IS_MOUNT = '!strcmp(ext, "ffpkg") || !strcmp(ext, "exfat");'
_READ4 = "filetypes: MOUNT_EXTS, PROBE_EXTS, MAGIC_PROVEN and IMAGE_KIND_BY_EXT are read"
_B3 = "filetypes: MOUNT_EXTS is CONTRACT B3's tuple"
_SIG = "server.py: library_signature fingerprints the package names and exactly the mount list"
_SIG_RUN = "server.py: library_signature, run over a file of every extension"
_HOMES12 = "none of the 12 homes names .iso"
_SAME3 = "MAGIC_PROVEN: filetypes.MAGIC_PROVEN == PMS_FT_MAGIC_PROVEN == FT.magicProven"
_SEND_ALT = "page: SEND_BACKUP's alternation is the mount list"
_SEND_RUN = "page: SEND_BACKUP, run on every extension any home names"
_AFTER = "page: nothing sets or changes MOUNT_FMTS, SEND_BACKUP or FT after its declaration"
_KINDS = "filetypes: IMAGE_KIND_BY_EXT maps exactly the mount list"

PERTURBATIONS = [
    # (home, what, [(old, new)], the checks that must go red)
    ("filetypes", "MOUNT_EXTS gains .iso", [(_FT_LIST, _FT_LIST[:-1] + ', ".iso")')], [_B3]),
    ("filetypes", "MOUNT_EXTS loses .exfat", [(_FT_LIST, _FT_LIST.replace(', ".exfat"', ""))], [_B3]),
    ("server.py", "MOUNT_EXTS gains .iso", [(_FT_LIST + "\n", _FT_LIST[:-1] + ', ".iso")\n')],
     ["server.py: MOUNT_EXTS is the mount list", _SIG, _SIG_RUN, _HOMES12]),
    ("server.py", "MOUNT_EXTS loses .ffpfs", [(_FT_LIST + "\n", _FT_LIST.replace(' ".ffpfs",', "") + "\n")],
     ["server.py: MOUNT_EXTS is the mount list"]),
    ("server.py", "MOUNT_EXTS gains .iso by a += after its declaration",
     [('PKG_FILE_EXTS = (".pkg", ".fpkg")', 'MOUNT_EXTS += (".iso",)\nPKG_FILE_EXTS = (".pkg", ".fpkg")')],
     ["server.py: MOUNT_EXTS, PKG_FILE_EXTS and every endswith() of library_signature are read"]),
    ("server.py", "library_signature also counts low.endswith(\".img\")",
     [(_SIG_IF, _SIG_IF[:-2] + ' or low.endswith(".img")):')], [_SIG, _SIG_RUN, _HOMES12]),
    ("server.py", "library_signature counts .iso by a slice of the name",
     [(_SIG_IF, _SIG_IF[:-2] + ' or low[-4:] == ".iso"):')], [_SIG_RUN, _HOMES12]),
    ("server.py", "library_signature no longer counts MOUNT_EXTS",
     [(_SIG_IF, 'if not (low.endswith(".pkg") or low.endswith(".fpkg")):')], [_SIG, _SIG_RUN]),
    ("server.c", "BACKUP_EXTS gains .iso", [(_C_LIST, _C_LIST.replace("NULL", '".iso", NULL'))],
     ["server.c: BACKUP_EXTS is the mount list", _HOMES12]),
    ("server.c", "BACKUP_EXTS loses .ffpkg", [(_C_LIST, _C_LIST.replace(' ".ffpkg",', ""))],
     ["server.c: BACKUP_EXTS is the mount list"]),
    ("server.c", "lib_image_format's EXT swaps .exfat for .img",
     [('static const char *EXT[4] = { ".ffpfs", ".ffpfsc", ".ffpkg", ".exfat" };',
       'static const char *EXT[4] = { ".ffpfs", ".ffpfsc", ".ffpkg", ".img" };')],
     ["server.c: every other list naming ffpfsc is the mount list"]),
    ("page", "MOUNT_FMTS gains iso:1", [(_PAGE_FMTS, _PAGE_FMTS.replace("exfat:1", "exfat:1,iso:1"))],
     ["page: MOUNT_FMTS is the mount list", _HOMES12]),
    ("page", "MOUNT_FMTS.iso=1 on the line after its declaration", [(_PAGE_FMTS, _PAGE_FMTS + "\nMOUNT_FMTS.iso=1;")],
     [_AFTER]),
    ("page", "FT.mountExts.push(\".iso\") somewhere below", [(_PAGE_SEND, _PAGE_SEND + '\nFT.mountExts.push(".iso");')],
     [_AFTER]),
    ("page", "MOUNT_FMTS[MORE[mi]]=1 in a loop below (an index with an index in it)",
     [(_PAGE_FMTS, _PAGE_FMTS + '\nvar MORE=["iso","img"]; for(var mi=0;mi<MORE.length;mi++) MOUNT_FMTS[MORE[mi]]=1;')],
     [_AFTER]),
    ("page", "FT.imageKind[FT.probeExts[4]]= somewhere below",
     [(_PAGE_SEND, _PAGE_SEND + '\nFT.imageKind[FT.probeExts[4]]="image_ufs2";')], [_AFTER]),
    ("page", "[].push.apply(FT.mountExts,...) somewhere below",
     [(_PAGE_SEND, _PAGE_SEND + '\n[].push.apply(FT.mountExts,[".iso",".img"]);')], [_AFTER]),
    ("page", "SEND_BACKUP loses exfat", [(_PAGE_SEND, _PAGE_SEND.replace("|exfat", ""))], [_SEND_ALT, _SEND_RUN]),
    ("page", "SEND_BACKUP gains iso", [(_PAGE_SEND, _PAGE_SEND.replace("|ffpfs)", "|ffpfs|iso)"))],
     [_SEND_ALT, _SEND_RUN, _HOMES12]),
    ("page", "SEND_BACKUP loses its i flag", [(_PAGE_SEND, _PAGE_SEND.replace("/i;", "/;"))],
     ["page: SEND_BACKUP is \\.(a|b|...)$ with the i flag", _SEND_RUN]),
    ("page", "FT.mountExts gains .img", [('  mountExts:[".ffpfsc",".ffpfs",".ffpkg",".exfat"],',
                                          '  mountExts:[".ffpfsc",".ffpfs",".ffpkg",".exfat",".img"],')],
     ["page: FT.mountExts is filetypes.MOUNT_EXTS", _HOMES12]),
    ("page", "FT.probeExts loses .bin", [('".exfat",".iso",".img",".bin"],', '".exfat",".iso",".img"],')],
     ["page: FT.probeExts is filetypes.PROBE_EXTS"]),
    ("page", "FT.magicProven gains .ffpfs", [('  magicProven:[".ffpfsc"],', '  magicProven:[".ffpfsc",".ffpfs"],')],
     [_SAME3]),
    ("page", "FT.imageKind maps .img", [('  imageKind:{".ffpfsc":"image_pfsc",',
                                         '  imageKind:{".img":"image_ufs2",".ffpfsc":"image_pfsc",')],
     ["page: FT.imageKind maps exactly the mount list", _HOMES12]),
    ("pms_ftype.h", "pms_ft_is_mount_ext answers \"iso\" too",
     [(_IS_MOUNT, _IS_MOUNT[:-1] + ' || !strcmp(ext, "iso");')],
     ["pms_ftype.h: pms_ft_is_mount_ext answers exactly the mount list", _HOMES12]),
    ("pms_ftype.h", "PMS_FT_MAGIC_PROVEN gains PMS_FT_FMT_EXFAT",
     [("#define PMS_FT_MAGIC_PROVEN PMS_FT_FMT_FFPFSC\n",
       "#define PMS_FT_MAGIC_PROVEN (PMS_FT_FMT_FFPFSC | PMS_FT_FMT_EXFAT)\n")], [_SAME3]),
    ("pms_ftype.h", "pms_ft_fmt_bit loses exfat",
     [('PMS_FT_FMT_FFPKG : !strcmp(ext, "exfat") ? PMS_FT_FMT_EXFAT : 0;', "PMS_FT_FMT_FFPKG : 0;")],
     ["pms_ftype.h: pms_ft_fmt_bit gives one PMS_FT_FMT_* bit to each extension of the mount list"]),
    ("pms_ftype.h", "pms_image_magic_ok checks \"img\" as an exFAT image",
     [('    if (pms_ft_eq_ci(x, "exfat"))\n        return pread(', '    if (pms_ft_eq_ci(x, "exfat") || '
       'pms_ft_eq_ci(x, "img"))\n        return pread(')],
     ["pms_ftype.h: pms_image_magic_ok checks exactly the mount list"]),
    ("filetypes", "MAGIC_PROVEN gains .ffpkg", [('MAGIC_PROVEN = frozenset([".ffpfsc"])',
                                                 'MAGIC_PROVEN = frozenset([".ffpfsc", ".ffpkg"])')], [_SAME3]),
    ("filetypes", "MAGIC_PROVEN is an empty frozenset() (named, never a crash)",
     [('MAGIC_PROVEN = frozenset([".ffpfsc"])', "MAGIC_PROVEN = frozenset()")], [_SAME3]),
    ("filetypes", "MAGIC_PROVEN is no literal", [('MAGIC_PROVEN = frozenset([".ffpfsc"])',
                                                  'MAGIC_PROVEN = frozenset(sorted([".ffpfsc"]))')], [_READ4]),
    ("filetypes", "IMAGE_KIND_BY_EXT maps .img",
     [('IMAGE_KIND_BY_EXT = {".ffpfsc": "image_pfsc",', 'IMAGE_KIND_BY_EXT = {".img": "image_ufs2", ".ffpfsc": "image_pfsc",')],
     [_KINDS, _HOMES12]),
    ("filetypes", "_image_verdict's \"not a mount name\" guard off",
     [('    if "." + c.ext not in MOUNT_EXTS:\n        # Image bytes under a name the mounters do not mount',
       '    if False:\n        # Image bytes under a name the mounters do not mount')],
     ["classify: a PFS superblock named %s is never sent to the mount lane" % g for g in GONE]),
    ("filetypes", ".ffpfsx dispatched to _mount_image by name again and given a kind",
     [('    if "." + c.ext in MOUNT_EXTS:\n        return _mount_image(c)',
       '    if "." + c.ext in MOUNT_EXTS + (".ffpfsx",):\n        return _mount_image(c)'),
      ('".exfat": "image_exfat"}', '".exfat": "image_exfat", ".ffpfsx": "image_pfs"}')],
     ["classify: .ffpfsx with no image magic is no image_* kind", _KINDS]),
]


def header_lines():
    with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
        return [ln[len("# PERTURBED: "):].split(" -> ")[0].strip() for ln in f if ln.startswith("# PERTURBED: ")]


def run_copy(over):
    """This test against the copies in `over` ({PMS_MOUNT_LISTS_*: path}): (rc, its output)."""
    env = dict((k, v) for k, v in os.environ.items() if not k.upper().startswith("PMS_"))
    env.update(over, PMS_TEST_MODE="1", PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, encoding="utf-8",
                       errors="replace", env=env, timeout=600)
    return r.returncode, r.stdout + r.stderr


def perturb():
    homes = dict((k, (os.path.join(ROOT, *rel.split("/")), env)) for k, rel, env in SOURCES)
    work, bad = tempfile.mkdtemp(prefix="pms-ml-perturb-"), 0
    try:
        over = {}
        for k, (p, env) in homes.items():
            over[env] = shutil.copyfile(p, os.path.join(work, "copy-" + os.path.basename(p)))
        rc, out = run_copy(over)
        print("  %-5s the five homes as unchanged copies" % ("green" if rc == 0 else "RED"))
        bad += rc != 0
        for n, (home, what, reps, want) in enumerate(PERTURBATIONS):
            p, env = homes[home]
            with io.open(p, encoding="utf-8", errors="surrogateescape", newline="") as f:
                text = f.read()
            counts = [text.count(old) for old, _ in reps]
            if counts != [1] * len(reps):
                print("  UNMATCHED: [%s] %s (%r matches)" % (home, what, counts))
                bad += 1
                continue
            for old, new in reps:
                text = text.replace(old, new)
            cp = os.path.join(work, "%02d-%s" % (n, os.path.basename(p)))
            with io.open(cp, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
                f.write(text)
            rc, out = run_copy({env: cp})
            fails = [ln[len("  FAIL "):] for ln in out.splitlines() if ln.startswith("  FAIL ")]
            green = [w for w in want if not any(f.startswith(w) for f in fails)]
            # a crash is no answer: the run ends by its own last line, naming what failed
            red = rc == 1 and not green and "test_mount_lists: FAILED" in out
            print("  %-5s [%s] %s%s" % ("red" if red else "MISS", home, what, "" if red else
                                        " - still green: %r (rc %d, red: %r)" % (green, rc, fails[:3])))
            bad += not red
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(perturb() if "--perturb" in sys.argv[1:] else main())
