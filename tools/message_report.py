#!/usr/bin/env python3
"""Every word PKG MUTANT SHOP says, pulled out of the source that says it.

WHY THIS IS GENERATED AND NOT WRITTEN
-------------------------------------
The first version of this list was written by hand, and it was out of date within a day - a toast
was reworded in server.c and the table still quoted the old sentence. A hand-kept list of strings
is a second copy of the strings, and second copies drift. This reads the real ones.

  python tools/message_report.py            -> research/message-reference.html
  python tools/message_report.py --check    -> exit 1 if any message breaks the house style

HOUSE STYLE (enforced by --check)
  * console toasts: at most two lines; line 1 is the event, line 2 is what it means or what to do
  * the words "PKG MUTANT SHOP" appear only when the shop itself is the subject
  * no raw error codes, JSON, or file paths on a television
  * no bare-verb failures ("Failed", "Rescan failed") anywhere
  * no reference to software we do not ship (etaHEN, Elf Arsenal, DPI, :12800) - anywhere

WHAT IS READ: every notify()/notifyf() in the two console binaries, every literal in the first
argument of every toast() in index.html (t("key") resolved to its English sentence), the ERR_TEXT
table, every queue-row msg= and every "error"/"message"/"detail" sentence in companion/server.py,
and the companion's sentence TABLES and constants (table_messages): what it answers is more and more
looked up - SENTENCE_EN[key], CONSOLE_REFUSALS[code], _FS_REFUSED_BEFORE[code] - and a sentence that
is a table's value is none of the shapes above.
"""
# THE TABLES, HELD BY A CONTROL (4.0.0): --check itself puts a banned name into a
# COPY of each named table and has to see it there, on every run (table_control). Watched red as well
# with --companion <an edited copy of server.py>; nothing in the tree was changed for any of these:
# PERTURBED: a banned name (etaHEN) put into a sentence of SENTENCE_EN, in a copy of server.py -> --check: names software we do not ship (SENTENCE_EN[send_firmware_refused]); the same for a sentence of CONSOLE_REFUSALS and one of _FS_REFUSED_BEFORE
# PERTURBED: a SENTENCE_EN sentence that is only "Failed." -> --check: bare-verb failure
# PERTURBED: a banned name in a table --check does not know by name (_PL_REFUSE) and in a sentence constant (_FS_CUT_OFF_SENTENCE) -> --check: names software we do not ship
# PERTURBED: SENTENCE_EN renamed in the copy -> --check: SENTENCE_EN is not there to be read
# PERTURBED: a SENTENCE_EN value that is a call -> --check: a sentence that cannot be read from the source
# PERTURBED: table_messages reads no table (the reader answers []) -> --check: the control (all three tables not read)
# PERTURBED: table_messages skips a table's tuples -> --check: the control names CONSOLE_REFUSALS
# PERTURBED: "etahen" taken out of BANNED -> --check: the control (the banned name is not refused)
import argparse
import ast
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# INSIDE internal/, WHICH IS WHERE OUR OWN NOTES LIVE. .gitignore has carried /internal/ and a
# paragraph explaining it since the research folder moved there; this path did not move with it,
# so every run recreated an untracked `research/` at the top of the repository - one `git add -A`
# away from publishing a document written for us.
OUT = os.path.join(ROOT, "internal", "research", "message-reference.html")

CONSOLE_C = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
PROBE_C = os.path.join(ROOT, "ps5-app", "onconsole", "installer_probe.c")
# The PS4 half of the shop. Both payloads say things to a person on a television, so both are held
# to the same rules - a gate that covered only one binary would have let the PS4 build drift.
PS4_C = os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")
# The PS4's dashboard app. Small, but everything it says lands on a television - and it had already
# drifted, naming the jailbreak software in a message, which this file has banned since the rule was
# written. A gate that does not read a binary cannot hold it to anything.
PS4_TILE_C = os.path.join(ROOT, "ps4-app", "tile-pkg", "pms", "main.c")
COMPANION = os.path.join(ROOT, "companion", "server.py")
PAYLOADS = os.path.join(ROOT, "companion", "payloads.py")
WEB = os.path.join(ROOT, "web", "index.html")

# Words that should not appear in anything a user reads. The docstring promised etaHEN, Elf
# Arsenal, DPI and :12800; the tuple only carried "dpiv2", so "DPI v2 host on :12800" sailed
# through the gate that was written for it. Regexes, so that "dpi" matches the word and not the
# inside of another one. Nothing shipped is exempt today: an ALLOW_WHERE used to name two
# "remove that software" controls that no longer exist anywhere in the three sources (and web
# rows all carry where="app toast", so it could never have matched them anyway). If a control
# that removes third-party software returns, exempt it here by its function name - do not
# pretend the rule does not exist.
BANNED = (r"etahen", r"elf\s*arsenal", r"\bdpi\b", r"dpiv2", r":12800\b", r"goldhen")
WHY_BANNED = "names software we do not ship"
BARE_VERBS = ("failed", "error", "failed.", "rescan failed", "scan failed", "hash failed",
              "copy failed", "move failed", "verify failed", "toggle failed", "patch failed",
              "retry failed", "reload failed", "could not save")


def _first_arg(call):
    """The text of a call's FIRST argument only, given `name(...)`.

    Taking every literal in the call swept up the arguments too, so a plural suffix written as
    `n == 1 ? "" : "s"` was concatenated onto the end of the sentence and the report quoted
    "...written to the running game - s". Stop at the first comma that is not inside brackets,
    a string, or a ternary's colon.
    """
    i = call.find("(")
    if i < 0:
        return ""
    depth, j, in_str, esc = 0, i, False, False
    while j < len(call):
        c = call[j]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
            if depth == 0:
                return call[i + 1:j]
        elif c == "," and depth == 1:
            return call[i + 1:j]
        j += 1
    return call[i + 1:]


def _join_c_string(text):
    """Turn a run of C string literals ("a" "b") into one string, keeping \\n as a marker."""
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', _first_arg(text) if "(" in text else text)
    return "".join(parts)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def console_messages():
    """Every notify()/notifyf()/notify_sync() call in the console binaries."""
    out = []
    for path, who in ((CONSOLE_C, "shop ELF"), (PROBE_C, "installer ELF"),
                      (PS4_C, "PS4 shop ELF"), (PS4_TILE_C, "PS4 app")):
        if not os.path.exists(path):
            continue
        src = read(path)
        lines = src.split("\n")
        for m in re.finditer(r'\bnotify(?:f|_sync|_icon)?\s*\(', src):
            start = m.start()
            # take up to the matching close paren, so multi-line literals come along
            depth, i = 0, m.end() - 1
            while i < len(src):
                if src[i] == "(":
                    depth += 1
                elif src[i] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            call = src[start:i + 1]
            body = _join_c_string(call)
            if not body or body.strip() in ("%s", ""):
                continue
            lineno = src.count("\n", 0, start) + 1
            # The enclosing function, for "where". Signatures are matched at COLUMN 0 only, and a
            # multi-line signature is matched on its first line - an earlier version required the
            # opening brace on the same line, so every message inside a function whose arguments
            # wrapped was attributed to whichever function was defined above it.
            where = ""
            for j in range(lineno - 1, -1, -1):
                mm = re.match(r'^(?:static\s+)?[A-Za-z_][\w]*[\w \*]*?\b(\w+)\s*\((?!\s*\))',
                              lines[j])
                if mm and not lines[j].rstrip().endswith(";"):
                    where = mm.group(1)
                    break
            out.append({"text": body, "file": os.path.basename(path), "line": lineno,
                        "where": where or who, "who": who})
    return out


def _en_dict(src):
    """{key: English text} out of the I18N literal, so a toast written as toast(t("key")) is
    linted by the sentence the user reads, not by the key."""
    i = src.find("var I18N=")
    j = src.find("\n  en:{", i) if i >= 0 else -1
    if j < 0:
        return {}
    # THE END OF THE ENGLISH BLOCK IS THE NEXT LANGUAGE, and find("\n  ") did not locate it: two
    # spaces are a PREFIX of the four that every key line is indented by, so the block ended at its
    # own second line and this dictionary held only the eleven keys sharing the opening line. Every
    # toast written as toast(t("key")) therefore resolved to "" and was skipped by the house-style
    # gate entirely - silent, and exactly the gutting that routing toasts through t() was once
    # postponed to avoid.
    # SINCE 3.99.4 THERE IS NO NEXT LANGUAGE in the page - English is the only one left in it, and
    # every other is its own file - so the block is found by matching its braces, strings skipped.
    # Ending it at "the next language marker" would have run to the end of the script and read
    # every ident:"..." in the code as an English sentence.
    b = src.index("{", j)
    body = src[b:_obj_end(src, b) + 1]
    return dict((m.group(1), m.group(2))
                for m in re.finditer(r'([A-Za-z_][A-Za-z0-9_]*):"((?:[^"\\]|\\.)*)"', body))


def _obj_end(text, start):
    """Index of the '}' closing the object whose '{' is at text[start]; strings are skipped."""
    depth, k, q, esc = 0, start, None, False
    while k < len(text):
        c = text[k]
        if q:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return k
        k += 1
    return len(text) - 1


def _js_literals(expr):
    """Every double-quoted literal in a JS expression, in order."""
    return re.findall(r'"((?:[^"\\]|\\.)*)"', expr)


def web_messages():
    """Every sentence the app can put in a toast.

    ONLY toast("literal") USED TO BE SEEN. 23 of the 123 toast() calls build their text from an
    expression - toast(r.message || "Already installed"), toast(on ? "Enabled" : "Disabled"),
    toast(t("key")) - and every literal in those was outside the gate, so a bare-verb or a banned
    name there shipped unchecked. Now every literal inside the FIRST argument counts, a t("key")
    or tsub("key", ...) inside it is replaced by the English sentence behind the key, and the
    ERR_TEXT table - the sentences errText() substitutes for the server's codes - is linted too."""
    src = read(WEB)
    en = _en_dict(src)
    out = []
    key_call = r'(?<![A-Za-z0-9_.$])(?:t|tsub)\(\s*"([A-Za-z0-9_]+)"'
    # confirm() and prompt() TOO, not just toast(). They are the longest sentences this app ever
    # shows - a clean reinstall, deleting a backup, stopping every payload before rest mode - and
    # they sat outside this gate entirely, which is the opposite of where the care should go.
    for m in re.finditer(r'(?<![A-Za-z0-9_.$])(?:toast|toastHtml|confirm|prompt)\(', src):
        arg = _first_arg(src[m.start():m.start() + 4000])
        lineno = src.count("\n", 0, m.start()) + 1
        # keys first, so a key's literal is not also reported as a sentence of its own
        texts = [en.get(km.group(1), "") for km in re.finditer(key_call, arg)]
        texts += _js_literals(re.sub(key_call, "", arg))
        for t in texts:
            if not t.strip():
                continue
            out.append({"text": t, "file": "web/index.html", "line": lineno,
                        "where": "app toast", "who": "app"})
    # the ones built from an expression get listed by their fallback sentence instead
    for m in re.finditer(r'errText\([^,]+,\s*("(?:[^"\\]|\\.)*")\s*\)', src):
        lineno = src.count("\n", 0, m.start()) + 1
        out.append({"text": m.group(1)[1:-1], "file": "web/index.html", "line": lineno,
                    "where": "app toast (fallback)", "who": "app"})
    # ERR_TEXT: what the app says in place of a server code
    i = src.find("var ERR_TEXT={")
    j = src.find("\n};", i) if i >= 0 else -1
    if i >= 0 and j > i:
        for m in re.finditer(r'"(?:[^"\\]|\\.)*"\s*:\s*"((?:[^"\\]|\\.)*)"', src[i:j]):
            lineno = src.count("\n", 0, i + m.start()) + 1
            out.append({"text": m.group(1), "file": "web/index.html", "line": lineno,
                        "where": "ERR_TEXT", "who": "app"})
    return out


# KEYS RENDERED AS FRAGMENTS, NOT AS SENTENCES. These are composed into a queue status label -
# the page builds err + " " + t("q_failed"), and the state word beside it - so "failed" and "Error"
# are correct English in the only place they appear. Holding them to the bare-verb rule would be a
# false positive, and a gate that cries wolf gets switched off.
DICT_FRAGMENT_KEYS = ("q_failed", "msg_q_state_error")


def dict_messages():
    """Every sentence in the I18N dictionary, in EVERY language.

    web_messages() only sees what reaches a toast()/confirm()/prompt() call, so a sentence that is
    defined and translated but NOT YET WIRED to a control sat outside this gate completely. That is
    exactly how a discovery message naming software this project does not ship lived in seven
    languages under a green check: nothing called it, so nothing looked at it, and the day someone
    wired it up it would have shipped without ever being read. A string that SHIPS is checked
    whether or not anything calls it yet.

    Checked, not listed: the report's job is to show the English the shop says, and 663 keys across
    15 languages would drown it.
    """
    src = read(WEB)
    i = src.find("var I18N=")
    if i < 0:
        return []
    kv = re.compile(r'([A-Za-z_][A-Za-z0-9_]*):"((?:[^"\\]|\\.)*)"')
    out = []
    # (file label, its text, [(code, index of the object's "{")])
    sources = []
    blocks = []
    for m in re.finditer(r"\n  ([a-z]{2}):\{", src[i:]):
        blocks.append((m.group(1), src.index("{", i + m.start())))
    sources.append(("web/index.html", src, blocks))
    # EVERY OTHER LANGUAGE IS ITS OWN FILE since 3.99.4, and a banned name in one of them ships in
    # both ELFs exactly as it would have from the page - so they are linted the same way.
    lang_dir = os.path.join(ROOT, "web", "lang")
    if os.path.isdir(lang_dir):
        for fn in sorted(os.listdir(lang_dir)):
            if not fn.endswith(".js"):
                continue
            t = read(os.path.join(lang_dir, fn))
            m = re.search(r'\["([A-Za-z-]+)"\]=\{', t)
            if m:
                sources.append(("web/lang/" + fn, t, [(m.group(1), m.end() - 1)]))
    for label, text, bl in sources:
        for code, j in bl:
            k = _obj_end(text, j)
            for km in kv.finditer(text[j:k + 1]):
                if km.group(1) in DICT_FRAGMENT_KEYS or not km.group(2).strip():
                    continue
                out.append({"text": km.group(2), "file": label,
                            "line": text.count("\n", 0, j + km.start()) + 1,
                            "where": "dictionary [%s] %s" % (code, km.group(1)), "who": "app"})
    return out


def queue_messages():
    src = read(COMPANION)
    out = []
    for m in re.finditer(r'msg=("(?:[^"\\]|\\.)*"(?:\s*\n?\s*"(?:[^"\\]|\\.)*")*)', src):
        text = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)))
        if not text or text.startswith("⟳"):
            continue
        lineno = src.count("\n", 0, m.start()) + 1
        out.append({"text": text, "file": "companion/server.py", "line": lineno,
                    "where": "queue row", "who": "queue"})
    return out


def server_messages():
    """The companion's own sentences: every "error"/"message"/"detail": "..." literal in
    server.py. errText() in the UI shows any of these to the user unchanged when it is shaped
    like a sentence, so they are user-facing whether or not a toast() names them. Python's
    implicit concatenation across lines is joined the way the interpreter joins it. Codes such
    as "no_space" are keys the UI translates, not sentences; they are skipped."""
    src = read(COMPANION)
    out = []
    pat = re.compile(r'"(error|message|detail)":\s*\(?\s*("(?:[^"\\]|\\.)*"'
                     r'(?:\s*\n?\s*"(?:[^"\\]|\\.)*")*)')
    for m in pat.finditer(src):
        text = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2)))
        if not text.strip() or re.match(r"^[a-z0-9_]+$", text):
            continue
        lineno = src.count("\n", 0, m.start()) + 1
        out.append({"text": text, "file": "companion/server.py", "line": lineno,
                    "where": "API %s" % m.group(1), "who": "companion"})
    return out


# THE TABLES THE COMPANION ANSWERS FROM, by name: each has to be found, and every value in it has to be
# read. Any other table of sentences is read too (a new one needs no entry here), but these three are
# what a relayed refusal, an added file and an Update say, so losing sight of one is itself a failure.
SENTENCE_TABLES = ("SENTENCE_EN", "CONSOLE_REFUSALS", "_FS_REFUSED_BEFORE")
_CODE_RE = re.compile(r"^[a-z0-9_.-]+$")


def _const_strings(node, tables):
    """[(line, text)] of every string an expression holds, as Python would put it together: implicit
    concatenation is one string already, an f-string's fields read as {}, and OTHER["code"] is that
    table's own sentence. [] when the expression holds no text that can be read."""
    if isinstance(node, ast.Constant):
        return [(node.lineno, node.value)] if isinstance(node.value, str) else []
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return [x for e in node.elts for x in _const_strings(e, tables)]
    if isinstance(node, ast.Dict):
        return [x for v in node.values for x in _const_strings(v, tables)]
    if isinstance(node, ast.JoinedStr):
        return [(node.lineno, "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values))]
    if isinstance(node, ast.BinOp):
        return _const_strings(node.left, tables) + (_const_strings(node.right, tables)
                                                    if isinstance(node.op, ast.Add) else [])
    if isinstance(node, ast.IfExp):
        return _const_strings(node.body, tables) + _const_strings(node.orelse, tables)
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and isinstance(node.slice, ast.Constant):
        got = tables.get(node.value.id, {}).get(node.slice.value)
        return [(node.lineno, got)] if isinstance(got, str) else []
    return []


def _assigned(tree):
    """(name, value node) of every plain assignment to one name, at any depth, in the order written."""
    got = [(n.targets[0].id, n.value) for n in ast.walk(tree)
           if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)]
    got += [(n.target.id, n.value) for n in ast.walk(tree)
            if isinstance(n, ast.AnnAssign) and n.value is not None and isinstance(n.target, ast.Name)]
    return sorted(got, key=lambda x: x[1].lineno)


def table_messages(src, label="companion/server.py", named=SENTENCE_TABLES):
    """(rows, problems): every sentence held as a VALUE in a table of the companion - {key: "sentence"},
    {code: (key, "sentence")} - and in a constant (NAME = "A whole sentence"), read with ast and never
    with a pattern over the text. `problems` are the `named` tables that are not there, and their values
    that could not be read: a sentence this cannot see is a sentence nothing checks.

    In a named table every value is a sentence, a bare "Failed." too, and a tuple's codes are not; in
    any other dictionary a value is one when it has a space in it."""
    tree = ast.parse(src)
    rows, problems, tables, seen = [], [], {}, set()

    def add(where, line, text):
        if text.strip():
            rows.append({"text": text.replace("\n", "\\n"), "file": label, "line": line, "where": where,
                         "who": "companion"})

    for name, value in _assigned(tree):
        if isinstance(value, ast.Dict):
            known = name in named
            if known:
                seen.add(name)
            for k, v in zip(value.keys, value.values):
                key = k.value if isinstance(k, ast.Constant) else None
                got = _const_strings(v, tables)
                if len(got) == 1 and isinstance(key, str):
                    tables.setdefault(name, {})[key] = got[0][1]
                if isinstance(v, (ast.Tuple, ast.List)) or not known:
                    got = [(n, t) for n, t in got if not _CODE_RE.match(t) and (known or " " in t.strip())]
                if known and not got:
                    problems.append("%s[%s] (line %d) is a sentence that cannot be read from the source - "
                                    "write it out" % (name, key, v.lineno))
                for n, t in got:
                    add("%s[%s]" % (name, key), n, t)
        elif (isinstance(value, ast.Constant) and isinstance(value.value, str) and name.upper() == name
              and value.value.count(" ") >= 2):
            add(name, value.lineno, value.value)
    problems += ["%s is not there to be read in %s - name the table that took its place in SENTENCE_TABLES"
                 % (n, label) for n in named if n not in seen]
    return rows, problems


def _with_word(src, names, word):
    """(`src` with `word` put into the first sentence written out in each table of `names`, the names of
    the tables where that could be done). Only values: a code with a space in it is not a sentence."""
    at = {}
    for name, value in _assigned(ast.parse(src)):
        if name not in names or name in at or not isinstance(value, ast.Dict):
            continue
        texts = [n for v in value.values for n in ast.walk(v)
                 if isinstance(n, ast.Constant) and isinstance(n.value, str) and " " in n.value]
        if texts:
            at[name] = (texts[0].lineno - 1, texts[0].col_offset)     # a column in UTF-8 bytes
    lines = src.encode("utf-8").split(b"\n")
    for i, q in sorted(at.values(), reverse=True):
        while lines[i][q:q + 1] not in (b'"', b"'"):
            q += 1
        lines[i] = lines[i][:q + 1] + word.encode("utf-8") + b" " + lines[i][q + 1:]
    return b"\n".join(lines).decode("utf-8"), set(at)


def table_control(src):
    """Why table_messages cannot be trusted over `src`, or []: a banned name put into a COPY of each
    named table has to come back as a complaint about that table. A reader that quietly stops seeing
    one is how a banned word sat in SENTENCE_EN under a green check."""
    bad, put = _with_word(src, SENTENCE_TABLES, "etaHEN")
    rows, _p = table_messages(bad)
    said = [r["where"] for r, why in lint(rows) if why == WHY_BANNED]
    return (["control: no sentence is written out in %s" % n for n in SENTENCE_TABLES if n not in put]
            + ["control: a banned name put into a copy of %s is not seen" % n for n in SENTENCE_TABLES
               if n in put and not [w for w in said if w.startswith(n + "[")]])


def lint(rows):
    """Return a list of (row, complaint). Empty means the whole app is on style."""
    bad = []
    for r in rows:
        t = r["text"]
        low = t.lower()
        if any(re.search(b, low) for b in BANNED):
            bad.append((r, WHY_BANNED))
        if low.strip().rstrip(".") in BARE_VERBS:
            bad.append((r, "bare-verb failure - says nothing about what to do"))
        if r["who"] not in ("app", "companion") and t.count("\\n") > 1:
            bad.append((r, "more than two lines on a television"))
        # No exception for messages that also carry a %s. That loophole let "%s could not be
        # installed (0x%08X)" through: a sentence in front of a hex code is still a hex code on
        # a television. The code belongs in the install log, which every one of these writes.
        if re.search(r'0x%0?8[xX]|0x[0-9A-Fa-f]{8}\b|\{\\"', t):
            bad.append((r, "puts a raw code or JSON on screen"))
        if r["who"] in ("shop ELF", "installer ELF", "PS4 shop ELF", "PS4 app") and t.startswith("PKG MUTANT SHOP\\n"):
            bad.append((r, "app name used as a title line - the icon already says who is speaking"))
    return bad


PAGE = """<title>What The Shop Says</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Newsreader:opsz,wght@6..72,400;6..72,600&display=swap">
<style>
  :root{
    --ink:#12100f; --ink-soft:#514a45; --ink-faint:#8b817a;
    --paper:#fbf9f6; --card:#ffffff; --rule:#e6e0d8;
    --mark:#b4442e; --mark-soft:#f3e3de; --good:#3f7d55; --warn:#9a6b12;
    --mono:"IBM Plex Mono",ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  }
  @media (prefers-color-scheme: dark){
    :root:not([data-theme="light"]){
      --ink:#f0ebe5; --ink-soft:#b6ada5; --ink-faint:#7d746d;
      --paper:#14120f; --card:#1c1916; --rule:#2f2a25;
      --mark:#e0765c; --mark-soft:#33221d; --good:#7fb98f; --warn:#d6a54a;
    }
  }
  :root[data-theme="dark"]{
    --ink:#f0ebe5; --ink-soft:#b6ada5; --ink-faint:#7d746d;
    --paper:#14120f; --card:#1c1916; --rule:#2f2a25;
    --mark:#e0765c; --mark-soft:#33221d; --good:#7fb98f; --warn:#d6a54a;
  }
  body{background:var(--paper);color:var(--ink);margin:0;
       font:16px/1.62 Newsreader,"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;}
  .wrap{max-width:1180px;margin:0 auto;padding:48px 22px 90px}
  h1{font-size:38px;line-height:1.1;margin:0 0 6px;letter-spacing:-.02em;text-wrap:balance}
  .sub{color:var(--ink-soft);margin:0 0 34px;font-size:16px}
  h2{font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--mark);
     margin:44px 0 12px;font-family:var(--mono);font-weight:600}
  .count{color:var(--ink-faint);font-weight:400;letter-spacing:.06em}
  .tablewrap{overflow-x:auto;border:1px solid var(--rule);border-radius:10px;background:var(--card)}
  table{border-collapse:collapse;width:100%;min-width:760px}
  th{font-family:var(--mono);font-size:10px;letter-spacing:.13em;text-transform:uppercase;
     color:var(--ink-faint);text-align:left;padding:11px 14px;border-bottom:1px solid var(--rule);
     font-weight:600;background:var(--card);position:sticky;top:0}
  td{padding:11px 14px;border-bottom:1px solid var(--rule);vertical-align:top}
  tr:last-child td{border-bottom:0}
  .msg{font-family:var(--mono);font-size:12.5px;line-height:1.65;white-space:pre-wrap;
       color:var(--ink);max-width:640px}
  .msg .l2{color:var(--ink-soft)}
  .msg var{color:var(--mark);font-style:normal;background:var(--mark-soft);
           padding:0 3px;border-radius:3px}
  .where{font-family:var(--mono);font-size:11px;color:var(--ink-faint);white-space:nowrap}
  .ok{color:var(--good);font-family:var(--mono);font-size:11px}
  .note{background:var(--mark-soft);border-left:3px solid var(--mark);padding:14px 18px;
        border-radius:0 8px 8px 0;margin:0 0 30px;color:var(--ink-soft);font-size:14px}
  .note b{color:var(--ink)}
  footer{margin-top:60px;padding-top:18px;border-top:1px solid var(--rule);
         color:var(--ink-faint);font-size:12.5px;font-family:var(--mono)}
</style>
<div class="wrap">
<h1>What the shop says</h1>
<p class="sub">Every message PKG MUTANT SHOP puts in front of you &mdash; on the television and in the
app &mdash; read straight out of the code that says it.</p>
<div class="note">
  <b>How to read the messages.</b> <var>%s</var> is filled in when the message is shown: a game name,
  a count, a drive. A second line is shown underneath in grey &mdash; on the PS5 that is the smaller
  line under the title. Every console message carries the shop icon, which is why almost none of them
  say &ldquo;PKG MUTANT SHOP&rdquo;: the artwork already says who is speaking.
</div>
__BODY__
<footer>__FOOT__</footer>
</div>
"""


def fmt(text):
    parts = text.split("\\n")
    esc = [html.escape(p) for p in parts]
    esc = [re.sub(r'(%\w|%\d*\.?\d*[dsfxX]|%08X|%lld)', r'<var>\1</var>', p) for p in esc]
    if len(esc) == 1:
        return esc[0]
    return esc[0] + "\n" + '<span class="l2">' + "\n".join(esc[1:]) + "</span>"


def table(rows, cols=("Message", "Where it comes from")):
    out = ['<div class="tablewrap"><table><thead><tr>']
    out.append("<th>%s</th><th>%s</th>" % cols)
    out.append("</tr></thead><tbody>")
    for r in sorted(rows, key=lambda x: x["text"].lower()):
        out.append('<tr><td class="msg">%s</td><td class="where">%s<br>%s:%d</td></tr>'
                   % (fmt(r["text"]), html.escape(r["where"]), html.escape(r["file"]), r["line"]))
    out.append("</tbody></table></div>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if any message breaks the house style")
    ap.add_argument("--companion", default=None, metavar="FILE",
                    help="read this copy of companion/server.py instead (how a check here is proven red)")
    args = ap.parse_args()
    if args.companion:
        global COMPANION
        COMPANION = os.path.abspath(args.companion)

    con = console_messages()
    web = web_messages()
    tabs, problems = table_messages(read(COMPANION))
    tabs += table_messages(read(PAYLOADS), "companion/payloads.py", ())[0]
    que = queue_messages() + server_messages() + tabs
    allrows = con + web + que
    # The dictionary is CHECKED but not rendered into the report - see dict_messages. With --check
    # off this is exactly allrows, so the generated page is unchanged byte for byte.
    check_rows = allrows + (dict_messages() if args.check else [])

    bad = lint(check_rows)
    if args.check:
        for r, why in bad:
            print("%s:%d  %s\n    %r" % (r["file"], r["line"], why, r["text"][:110]))
        problems += table_control(read(COMPANION))
        for p in problems:
            print("companion/server.py  %s" % p)
        print("%d message(s) checked (%d from the companion's tables), %d off style%s"
              % (len(check_rows), len(tabs), len(bad),
                 ", %d table(s) or sentence(s) not read" % len(problems) if problems else ""))
        return 1 if bad or problems else 0

    body = []
    body.append('<h2>On the television <span class="count">&mdash; %d</span></h2>' % len(con))
    body.append(table(con))
    body.append('<h2>In the app <span class="count">&mdash; %d</span></h2>' % len(web))
    body.append(table(web))
    body.append('<h2>In the install queue <span class="count">&mdash; %d</span></h2>' % len(que))
    body.append(table(que))

    foot = "%d messages &middot; generated by tools/message_report.py &middot; %s" % (
        len(allrows), "off style: %d" % len(bad) if bad else "all on style")
    page = PAGE.replace("__BODY__", "\n".join(body)).replace("__FOOT__", foot)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        f.write(page)
    print("wrote %s (%d messages, %d off style)" % (OUT, len(allrows), len(bad)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
