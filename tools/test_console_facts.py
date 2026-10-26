# -*- coding: utf-8 -*-
"""The con block - what one console holds and runs - computed twice and held equal (CONTRACT A7).

    python tools/test_console_facts.py                  # both halves, the queries, the table
    python tools/test_console_facts.py --fixture-only   # only that the table itself is sound
    python tools/test_console_facts.py --py             # the companion's half alone
    python tools/test_console_facts.py --node           # the page's half alone

WHY. The owner's first point was "different versions in each window". The PC lane names a
console's payloads with payloads.console_facts, a console-served page with phbConsoleFacts; given
the same console answer they must say the same thing, or two windows disagree by construction. So
every case of tools/fixtures/console_facts_cases.json goes through both on the SAME inputs, and:

  * the two `con` blocks are equal, every field but pc_ahead, pc_behind, answered, age_s and the
    caller's own `console` (the fleet id);
  * every field the case's `expect` names has exactly that value - written by hand from the
    contract, so this checks both halves against the contract, not only against each other;
  * the tile line (phbTileLine) reads what `tile` says, and on the PC lane what `tile_pc` says -
    there the con it reads is the PC LANE'S OWN (payloads.console_facts, through JSON, as the PC
    sends it), carrying pc_ahead / pc_behind (A6), and it.pc only gives the sub its {v};
  * on EVERY case the tile line drawn from the PC lane's con is the console lane's, word for word
    (pc_ahead / pc_behind aside): "different versions in each window" is a tile that reads
    something the con block does not carry, which equal con blocks alone cannot see;
  * payloads.console_have().have equals con.version whenever that is not "" and not the folder's;
  * the ?stems= / ?ports= queries are the same string from both lanes, on the rows each lane
    really has (the PC's live rows against the baked rows of the same fixture folder), the real
    catalogue's PS5 query holds every payload and helper run stem, and the PS4 query asks for TCP
    ports only - never a UDP service's, never ours.

The legacy section of tools/fixtures/update_rows_cases.json (its cases_3995 rows with `expect_con`,
CONTRACT A7.L) runs through both halves too. The three literal lists are read out of the page,
never declared here.

A half that does not exist yet FAILS, by name: a check that passes because there was nothing to
check is how a broken lane ships. No console is contacted - the PC half is served the case's own
answer in place of the network.
"""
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
os.environ.setdefault("PMS_CONFIG", os.path.join(tempfile.mkdtemp(prefix="pms-facts-cfg-"),
                                                 "config.json"))
sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P                                               # noqa: E402

CASES = os.path.join(HERE, "fixtures", "console_facts_cases.json")
PAGE = os.path.join(ROOT, "web", "index.html")
CAT = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")
UPDATE_ROWS = os.path.join(HERE, "fixtures", "update_rows_cases.json")

# The con fields of CONTRACT A6/A7, and the ones the two lanes may legitimately differ in.
CON_FIELDS = ("console", "console_id", "api", "answered", "age_s", "held", "version",
              "version_from", "running", "run_version", "run_sha", "pending", "restart_needed",
              "installed", "inst_ver", "pb", "pm", "gh", "autoload", "taken", "kept", "fp",
              "copies_differ", "other", "note_stale", "cannot_compare", "job", "pc_ahead",
              "pc_behind")
NOT_COMPARED = ("pc_ahead", "pc_behind", "answered", "age_s", "console")
# What the table must cover (CONTRACT G2.1's list), by the `covers` tags its cases carry.
MUST_COVER = ("ps4mount-copies", "same-size", "pc-ahead", "cannot-compare", "own-numbers",
              "note-stale-mtime", "param-is-tag-beats-stale", "pc-behind", "ps4-goldhen-port",
              "ps4-ran", "stems-running", "stems-null", "stems-false", "ports-running",
              "omnipad-names", "autoload-inferred", "running-unknown", "running-unnamed",
              "pending-restart", "pending-game", "pending-game-folder-app", "pending-transfer",
              "pending-next-boot", "pending-console", "no-pending-stopped", "never-answered",
              "stale-answer", "ours", "pc-behind-ours", "legacy", "legacy-goldhen-port",
              "offer-held", "phone-placed", "kept-not-installed", "placed", "run-unknown-subs",
              # CONTRACT 0.7 "py (small)" and the integration review: a port-only OmniPad (it names
              # no process, 0.5.2), a canceled job read as ended, the other copy named on both
              # windows, a payload that runs from bytes no longer on the console, a same_size
              # package a length must not find
              "omnipad-port-only", "job-canceled", "other-named", "other-pc-lane",
              "running-no-copy", "same-size-kept",
              # the final gate: OUR item on a PS4 counts only a PS4-named copy (the PS5's build alone,
              # both builds, our build alone); a stem with no copy marked primary has none (A7.1);
              # a shop_version that is not a string, and two TAKEN notes for one title (the fuzz)
              "ours-ps4-ps5-build-only", "ours-ps4-both-builds", "ours-ps4-ps4-build-only",
              "none-marked-primary", "shop-version-not-a-string", "two-taken-notes",
              # ...and A7.3 beside a copy nobody marked: never this app's folder copy's version
              "never-pb-beside-a-copy")
# The page's functions the node half lifts. page-2 extends this list with whatever its two
# functions call (CONTRACT G1: the node half is the page owner's).
NODE_FUNCS = ["phbConsoleFacts", "phbTileLine", "phbStem", "phbRunStem", "phbOursPs4Name",
              # the con block's two text rules, shared with the drawer (Python's strip, note_tag)
              "phbPyStrip", "phbNoteTag",
              "phbVerSame", "phbNewer",
              "phbMajorMinor", "phbKeptFor", "phbAppFolder", "phbExplicitRestart",
              "phbRestartWanted", "phbRestartRule", "phbPendingWhy", "phbRestartIn",
              # what the tile line reads besides the facts: a press still at work on it, the
              # update rows, how long ago the console answered, and - for a tile with no facts
              # at all - whether this PC could fetch the item
              "phbBusyOf", "phbAka", "phbNow", "phbUpsMine", "phbUpFor", "phbAgeText",
              "phbCanFetchFor", "phbHasUpstream", "phbSourceKey"]
# THE THREE LITERAL LISTS ARE THE PAGE'S OWN (PHB_NEVER_AUTO, PHB_GAME_GUARD, PHB_GOLDHEN_PORTS),
# lifted out of web/index.html by _page_vars(). The harness declares none of them: a copy here would
# let the page lose or rename one and still pass on the harness's list.
PAGE_LISTS = ("PHB_NEVER_AUTO", "PHB_GAME_GUARD", "PHB_GOLDHEN_PORTS")
NODE_PRELUDE = r"""
var PHB={console:"",cid:"",busy:{},busyAt:{},busyAka:{},items:[],ups:[],upsFor:"",pcApi:2,pcName:"",
         base:"",consoleVer:"",onConsole:false,conGame:"",conBusy:0,pcBusy:false};
var state={games:[],consoles:[],onConsole:false};
function t(k){return k;}
function tsub(k,o){return k;}
"""

fails = []
n = [0]


def ok(cond, what, why=""):
    n[0] += 1
    if not cond:
        fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:400]) if why else ""))


def jsfn(src, name):
    """One top-level `function name(...) {...}` out of the page, or ""."""
    at = src.find("function %s(" % name)
    if at < 0:
        return ""
    d, j = 0, src.index("{", at)
    for k in range(j, len(src)):
        c = src[k]
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
            if d == 0:
                return src[at:k + 1]
    return ""


def _page_vars(src):
    """The page's own declarations of the three literal lists. Each one it lacks FAILS by name."""
    out = []
    for name in PAGE_LISTS:
        m = re.search(r"\bvar\s+%s\s*=\s*\[[^\]]*\]\s*;" % name, src)
        ok(bool(m), "the page declares %s itself (CONTRACT \"Words\": one list, every home)" % name)
        if m:
            out.append(m.group(0))
    return "\n".join(out)


def update_rows_legacy(doc=None):
    """The legacy section of tools/fixtures/update_rows_cases.json, as console-facts cases.

    Its rows (cases_3995 with `expect_con`) pin what a 3.99.4 console's con block holds (CONTRACT
    A7.L); both con implementations run them here beside this table's own cases."""
    if doc is None:
        doc = json.load(io.open(UPDATE_ROWS, encoding="utf-8"))
    out = []
    for c in doc.get("cases_3995") or []:
        if not c.get("expect_con"):
            continue
        out.append({"id": "update-rows:%s" % c.get("id"), "what": c.get("what"),
                    "it": c.get("item"), "answer": c.get("answer"),
                    "answered": c.get("answered", c.get("answer") is not None), "age_s": None,
                    "apps": c.get("apps") or [], "pc_busy": False, "expect": c["expect_con"]})
    return out


def check_update_rows_legacy(rows):
    ok(len(rows) >= 5, "update_rows_cases.json has its A7.L legacy section (CONTRACT A7.L, G2.6)",
       len(rows))
    for c in rows:
        ok(isinstance(c.get("it"), dict) and isinstance(c.get("answer"), dict)
           and not c["answer"].get("api"),
           "%s is a 3.99.4 console's answer for a catalogue row" % c["id"])
        ok(all(k in CON_FIELDS for k in c["expect"])
           and ("running" in c["expect"] or c["it"].get("kind") == "homebrew"),
           "%s pins con fields only, `running` among them for a payload" % c["id"],
           sorted(c["expect"]))


def _strip(con):
    return dict((k, v) for k, v in (con or {}).items() if k not in NOT_COMPARED)


def _view(a, b):
    """The two con blocks as compared: every contract field and any other either one carries, a
    missing one read as null - so a field one lane lacks fails only the cases where it matters,
    and the console lane's "has every field" check says which field it is."""
    keys = sorted((set(CON_FIELDS) | set(a or {}) | set(b or {})) - set(NOT_COMPARED))
    return (dict((k, (a or {}).get(k)) for k in keys), dict((k, (b or {}).get(k)) for k in keys))


# A TIME THE TABLE CANNOT WRITE DOWN: "@now-<n>" in an answer is this run's clock minus n seconds,
# the same integer on both lanes - a job that ended a minute ago is shown, one twenty minutes ago
# is not (A7.1's 15-minute window), and neither depends on when the table was written.
_NOW_RE = re.compile(r"^@now-(\d+)$")


def resolve_now(o, now):
    if isinstance(o, dict):
        return dict((k, resolve_now(v, now)) for k, v in o.items())
    if isinstance(o, list):
        return [resolve_now(v, now) for v in o]
    if isinstance(o, str):
        m = _NOW_RE.match(o)
        if m:
            return int(now) - int(m.group(1))
    return o


# ---- the table itself ------------------------------------------------------------------------
def check_fixture(doc):
    cases = doc.get("cases") or []
    ids = [c.get("id") for c in cases]
    ok(len(cases) >= 70, "the table has at least 70 cases (CONTRACT G2.1)", len(cases))
    ok(len(set(ids)) == len(ids) and all(ids), "...each with its own id")
    for c in cases:
        ok(isinstance(c.get("it"), dict) and c["it"].get("platform") in ("PS4", "PS5")
           and c["it"].get("kind") in ("payload", "homebrew"),
           "case %s names a catalogue row with a platform and a kind" % c.get("id"))
        ok(c.get("answer") is None or isinstance(c["answer"], dict),
           "case %s: the answer is a console reply or null" % c.get("id"))
        ok(isinstance(c.get("expect"), dict) and c["expect"]
           and all(k in CON_FIELDS for k in c["expect"]),
           "case %s expects only con fields" % c.get("id"), sorted(c.get("expect") or {}))
        ok(("pc" in c) == ("expect_pc" in c),
           "case %s: a pc block comes with its hand-written pc_ahead/pc_behind" % c.get("id"))
        if c.get("answer") is None:
            ok(c.get("answered") is False, "case %s: no answer is never answered" % c.get("id"))
    tags = {t for c in cases for t in c.get("covers") or []}
    missing = [t for t in MUST_COVER if t not in tags]
    ok(not missing, "the table covers every case CONTRACT G2.1 lists", missing)
    # G2.1 names three non-bundled PS5 payloads found running through ?stems= (live_x): each one
    # has its own case, by its own stem, that expects it running.
    for stem in ("omnipad", "hyperhen", "ps5-linux-loader"):
        ok(any(c["it"].get("platform") == "PS5" and c["expect"].get("running") is True
               and stem in [x.get("n") for x in ((c.get("answer") or {}).get("state") or {})
                            .get("live_x") or []]
               and stem in (((c.get("answer") or {}).get("state") or {}).get("live_asked") or [])
               for c in cases),
           "the table has %s running through ?stems= (CONTRACT G2.1)" % stem)
    # ...AND OMNIPAD AS IT REALLY IS FOUND (0.5.2: it names no process): by its port alone, listed
    # in `live` and in live_x with pid 0, and still running.
    ok(any(c["it"].get("platform") == "PS5" and c["expect"].get("running") is True
           and {"n": "omnipad", "pid": 0} in (((c.get("answer") or {}).get("state") or {})
                                              .get("live_x") or [])
           and "omnipad.elf" in (((c.get("answer") or {}).get("state") or {}).get("live") or [])
           for c in cases),
       "the table has OmniPad running by its port alone, pid 0 (CONTRACT 0.5.2, 0.7)")
    # ...and a console job that was canceled: an ended job, reported for 15 minutes, never busy.
    ok(any(((c.get("answer") or {}).get("job") or {}).get("state") == "canceled"
           and (c["expect"].get("job") or {}).get("state") == "canceled"
           and (c.get("tile") or {}).get("word") not in ("phb_busy_on", "phb_busy_install_on")
           for c in cases),
       "the table has a canceled console job, read as ended (CONTRACT 0.7)")
    # ...and OUR item on a PS4 whose GoldHEN folder holds only the PS5's build: no gh, nothing
    # pending, no "Running the old copy" line (the final gate's two-sided defect).
    def _ours_ps5_only(c):
        gh = (((c.get("answer") or {}).get("state") or {}).get("gh") or [])
        return (c["it"].get("ours") and c["it"].get("platform") == "PS4" and gh
                and all(not P.ours_ps4_name(x.get("f")) for x in gh)
                and "gh" in c["expect"] and c["expect"]["gh"] is None
                and "pending" in c["expect"] and c["expect"]["pending"] is None
                and (c.get("tile") or {}).get("sub") is None)
    ok(any(_ours_ps5_only(c) for c in cases),
       "the table has OUR item on a PS4 holding only the PS5's build: no gh, nothing pending")
    api2 = [c for c in cases if (c.get("answer") or {}).get("api") == 2]
    legacy = [c for c in cases if c.get("answer") and not c["answer"].get("api")]
    ok(len(api2) >= 50 and len(legacy) >= 8, "...api:2 consoles and 3.99.4 consoles both",
       (len(api2), len(legacy)))
    return cases


# ---- the companion's half --------------------------------------------------------------------
class _Resp(object):
    def __init__(self, body):
        self._b = body

    def read(self, *a):
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def py_half(cases):
    """{case id: (con, extras)} from payloads.console_facts, or None when it is not there yet."""
    if not callable(getattr(P, "console_facts", None)):
        ok(False, "payloads.console_facts exists (CONTRACT A7; py-2, wave 2)")
        return None
    served = {}

    def fake_urlopen(req, timeout=None, *a, **k):
        url = req if isinstance(req, str) else req.get_full_url()
        m = re.match(r"https?://([0-9.]+):8710/api/payloads", str(url))
        if not m or m.group(1) not in served:
            raise IOError("the harness serves only its own cases' consoles: %s" % url)
        return _Resp(json.dumps(served[m.group(1)]).encode("utf-8"))

    saved = P.urllib.request.urlopen
    P.urllib.request.urlopen = fake_urlopen
    out = {}
    try:
        for i, c in enumerate(cases):
            it, ans = c["it"], c.get("answer")
            ip = "10.254.%d.%d" % (i // 250, i % 250 + 1)
            cst = None
            if ans is not None:
                served[ip] = ans
                try:
                    cst = P.console_state(ip)
                except Exception as e:
                    ok(False, "PC lane %s: console_state parses the answer" % c["id"], repr(e))
                    continue
                ok(cst is not None, "PC lane %s: console_state parses the answer" % c["id"])
                if cst is None:
                    continue
                if not c.get("answered", True):
                    cst["answered"] = False
                    cst["age_s"] = c.get("age_s")
                if c.get("extra_live") is not None:
                    cst["extra_live"] = set(c["extra_live"])
            try:
                con = P.console_facts(it, cst, c.get("apps") or [], pc_busy=bool(c.get("pc_busy")))
            except Exception as e:
                ok(False, "PC lane %s: console_facts runs" % c["id"], repr(e))
                continue
            con = json.loads(json.dumps(con))
            extras = {}
            if c.get("pc") is not None:
                fn = getattr(P, "pc_ahead_behind", None)
                if not callable(fn):
                    ok(False, "payloads.pc_ahead_behind(it, con, pc) exists (CONTRACT A7.4)")
                else:
                    r = fn(it, con, c["pc"])
                    if isinstance(r, dict):
                        r = (r.get("pc_ahead"), r.get("pc_behind"))
                    extras["pc"] = (bool(r[0]), bool(r[1]))
            if cst is not None and con.get("version") not in ("", None):
                try:
                    ch = P.console_have(it, it.get("platform"), cst, c.get("apps") or [])
                    extras["have"] = (ch.get("have"), ch.get("from"))
                except Exception as e:
                    extras["have"] = ("<%r>" % e, "")
            out[c["id"]] = (con, extras)
    finally:
        P.urllib.request.urlopen = saved
    for c in cases:
        if c["id"] not in out:
            continue
        con, extras = out[c["id"]]
        for k, v in c["expect"].items():
            ok(con.get(k) == v, "PC lane %s: %s" % (c["id"], k), "got %r want %r" % (con.get(k), v))
        missing = [k for k in CON_FIELDS if k not in con and k != "console"]
        ok(not missing, "PC lane %s: the con block has every field" % c["id"], missing)
        if "pc" in extras:
            want = (c["expect_pc"]["pc_ahead"], c["expect_pc"]["pc_behind"])
            ok(extras["pc"] == want, "PC lane %s: pc_ahead/pc_behind" % c["id"],
               "got %r want %r" % (extras["pc"], want))
        if "have" in extras and extras["have"][1] != "folder":
            ok(extras["have"][0] == con.get("version"),
               "PC lane %s: console_have().have is con.version" % c["id"],
               "%r against %r" % (extras["have"], con.get("version")))
    return out


# ---- the page's half -------------------------------------------------------------------------
def node_half(cases, pc=None):
    """{case id: {"con", "tile", "tile_pc", "tile_pclane"}} from the page, or None when it is not
    there yet. `pc` is py_half's answer: the tiles of the PC's window are drawn from the PC lane's
    own con block, exactly as /api/payloads sends it (through JSON)."""
    src = io.open(PAGE, encoding="utf-8").read()
    have = dict((f, jsfn(src, f)) for f in NODE_FUNCS)
    for f in ("phbConsoleFacts", "phbTileLine"):
        ok(bool(have.get(f)), "the page has %s() (CONTRACT A7/A8; page-2, wave 3)" % f)
    if not (have.get("phbConsoleFacts") and have.get("phbTileLine")):
        return None
    feed = []
    for c in cases:
        a = c.get("answer")
        if a is not None:
            a = json.loads(json.dumps(a))
            if not c.get("answered", True):
                a["answered"] = False
                a["age_s"] = c.get("age_s")
            if c.get("extra_live") is not None:
                a["extra_live"] = list(c["extra_live"])
        pcc = ((pc or {}).get(c["id"]) or (None,))[0]
        feed.append({"id": c["id"], "it": c["it"], "cst": a, "apps": c.get("apps") or [],
                     "pc_busy": bool(c.get("pc_busy")), "pc": c.get("pc"),
                     "pc_ab": c.get("expect_pc"), "pccon": pcc})
    lists = _page_vars(src)
    if lists.count("var ") != len(PAGE_LISTS):
        return None
    js = (NODE_PRELUDE + lists + "\n" + "\n".join(v for v in have.values() if v) +
          "\nvar C=" + json.dumps(feed) + ";\n" + r"""
var out={};
C.forEach(function(c){
  var r={};
  try{
    var con=phbConsoleFacts(c.it,c.cst,c.apps,c.pc_busy);
    r.con=con;
    var it=JSON.parse(JSON.stringify(c.it)); it.con=con;
    r.tile=phbTileLine(it);
    // THE PC LANE'S TILE READS THE PC'S COMPARISON FROM con, as the PC's /api/payloads sends it
    // (CONTRACT A6: pc_ahead/pc_behind are con fields there; the console lane has none, A7.0).
    // it.pc only gives the sub its {v}; the page never ranks the two versions itself. The con is
    // the PC LANE'S OWN when there is one - what /api/payloads really sends, through JSON.
    var pcon=c.pccon?c.pccon:con;
    if(c.pc){ var it2=JSON.parse(JSON.stringify(c.it)); it2.con=JSON.parse(JSON.stringify(pcon));
      it2.con.pc_ahead=!!(c.pc_ab&&c.pc_ab.pc_ahead); it2.con.pc_behind=!!(c.pc_ab&&c.pc_ab.pc_behind);
      it2.pc=c.pc; r.tile_pc=phbTileLine(it2); }
    // ...AND EVERY CASE'S TILE IN THE PC'S WINDOW, with no comparison of this PC's copy in it.
    if(c.pccon){ var it3=JSON.parse(JSON.stringify(c.it)); it3.con=JSON.parse(JSON.stringify(c.pccon));
      it3.con.pc_ahead=false; it3.con.pc_behind=false; r.tile_pclane=phbTileLine(it3); }
  }catch(e){ r.error=String(e&&e.stack||e); }
  out[c.id]=r;
});
console.log(JSON.stringify(out));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        # node writes UTF-8 whatever this PC's code page is: decoded as the locale's, a version with
        # a non-ASCII character read as two different strings on the two lanes
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's half runs clean in node", (r.stderr or "")[:400])
    if r.returncode:
        return None
    got = json.loads(r.stdout)
    lacks = {}
    for c in cases:
        g = got.get(c["id"]) or {}
        ok(not g.get("error"), "console lane %s runs" % c["id"], g.get("error"))
        con = g.get("con") or {}
        for k in CON_FIELDS:
            if k != "console" and g.get("con") is not None and k not in con:
                lacks.setdefault(k, []).append(c["id"])
        for k, v in c["expect"].items():
            ok(con.get(k) == v, "console lane %s: %s" % (c["id"], k),
               "got %r want %r" % (con.get(k), v))
        for key in ("tile", "tile_pc"):
            want = c.get(key)
            if not want:
                continue
            tl = g.get(key) or {}
            for f2 in ("word", "ver", "sub"):
                ok(tl.get(f2) == want.get(f2), "%s %s: %s" % (key, c["id"], f2),
                   "got %r want %r" % (tl.get(f2), want.get(f2)))
            if "sub_v" in want:
                ok(tl.get("sub_v") == want["sub_v"], "%s %s: sub_v" % (key, c["id"]),
                   "got %r want %r" % (tl.get("sub_v"), want["sub_v"]))
        # ONE CONSOLE ANSWER, ONE TILE LINE, IN EVERY WINDOW (owner point 1).
        if g.get("tile") is not None and g.get("tile_pclane") is not None:
            a, b = g["tile"], g["tile_pclane"]
            diff = [f2 for f2 in ("word", "ver", "sub", "sub_v", "tip") if a.get(f2) != b.get(f2)]
            ok(not diff, "both windows draw the same tile line for %s" % c["id"],
               "; ".join("%s: console %r, PC %r" % (f2, a.get(f2), b.get(f2)) for f2 in diff))
    ok(not lacks, "the console lane's con block has every field (CONTRACT A6, A7)",
       "; ".join("%s missing in %d case(s), e.g. %s" % (k, len(v), v[0])
                 for k, v in sorted(lacks.items())))
    return got


# ---- our own PS4 build, by its name ---------------------------------------------------------
# Written by hand from C6 and the PS4's p4_ours_ps4_name: a [-_]ps4 word and no [-_]ps5 word, in any
# case; a word ends at the name's end or at - _ or a dot.
OURS_NAMES = (("PKG-MUTANT-SHOP-PS4.elf", True), ("pkg-mutant-shop-ps4.elf", True),
              ("PKG_MUTANT_SHOP_ps4.elf", True), ("PKG-MUTANT-SHOP-PS4", True),
              ("PKG-MUTANT-SHOP-PS4-3.99.5.elf", True), ("PKG-MUTANT-SHOP.elf", False),
              ("PKG-MUTANT-SHOP-PS5.elf", False), ("PKG-MUTANT-SHOP-PS4-PS5.elf", False),
              ("PKG-MUTANT-SHOP-PS5-PS4.elf", False), ("PKG-MUTANT-SHOP-PS4X.elf", False),
              ("PKG-MUTANT-SHOPPS4.elf", False), ("ps4.elf", False), ("-ps4", True), ("-ps", False),
              ("", False), ("PKG-MUTANT-SHOP-pS4.elf", True), ("PKG-MUTANT-SHOP-PS4 (1).elf", False),
              ("PKG-MUTANT-SHOP-PS44.elf", False), ("x_Ps4.bin", True))


def name_rule():
    """payloads.ours_ps4_name and the page's phbOursPs4Name give every name the same answer, and
    the answer C6 gives it."""
    src = io.open(PAGE, encoding="utf-8").read()
    fn = jsfn(src, "phbOursPs4Name")
    ok(bool(fn), "the page has phbOursPs4Name() (OUR item on a PS4: the final gate)")
    ok(callable(getattr(P, "ours_ps4_name", None)), "payloads has ours_ps4_name()")
    if not fn or not callable(getattr(P, "ours_ps4_name", None)):
        return
    names = [x[0] for x in OURS_NAMES]
    js = (fn + "\nconsole.log(JSON.stringify(" + json.dumps(names) +
          ".map(function(n){ return phbOursPs4Name(n); })));\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's name rule runs in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    page = json.loads(r.stdout)
    for (name, want), got in zip(OURS_NAMES, page):
        py = P.ours_ps4_name(name)
        ok(py == want and got == want,
           "%r is %sour PS4 build on both lanes" % (name, "" if want else "not "),
           "PC %r, page %r" % (py, got))


# ---- one trim, both lanes -------------------------------------------------------------------
# Every character either language calls white space, and a few neither does (a byte-order mark, a
# zero-width space, NUL, DEL): each one around and inside a shop_version, a console id and a game,
# through both lanes. Python's str.strip() is the rule (payloads.console_state); the page's
# phbPyStrip must give the same string for every one.
STRIP_CHARS = sorted(set(c for c in range(0x3001) if chr(c).isspace())
                     | {0x0, 0x7f, 0x180e, 0x200b, 0x2060, 0xfeff, 0x1680, 0x85, 0xa0, 0x1c, 0x1f})


def strip_rule():
    src = io.open(PAGE, encoding="utf-8").read()
    have = dict((f, jsfn(src, f)) for f in NODE_FUNCS)
    lists = _page_vars(src)
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True,
            "file": "PKG-MUTANT-SHOP.elf"}
    feed = []
    for cp in STRIP_CHARS:
        ch = chr(cp)
        for shape in ("%s3.99.5%s", "%s%s3.99.5", "3.99.5%s%s", "3.99%s.5%s"):
            v = shape % (ch, ch)
            feed.append({"cp": cp, "v": v, "doc": {
                "ok": True, "on_console": True, "platform": "PS5", "api": 2, "shop_version": v,
                "console": v, "game": v, "state": {"live": [], "have": [], "pm": [], "kept": [],
                                                    "taken": [], "apps": []}}})
    js = (NODE_PRELUDE + lists + "\n" + "\n".join(v for v in have.values() if v) +
          "\nvar C=" + json.dumps(feed) + ";\n" + r"""
var out=C.map(function(c){
  try{ var con=phbConsoleFacts(%s,c.doc,[],false);
       return [con.version,con.console_id]; }catch(e){ return ["<"+String(e)+">",""]; }
});
console.log(JSON.stringify(out));
""" % json.dumps(ours))
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's trim runs in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    page = json.loads(r.stdout)
    bad = []
    for c, (pv, pid) in zip(feed, page):
        cst = P.parse_console_doc(json.loads(json.dumps(c["doc"])))
        con = P.console_facts(ours, cst, [])
        want = c["v"].strip()
        if not (con["version"] == pv == want and con["console_id"] == pid == want):
            bad.append("U+%04X %r: PC %r/%r, page %r/%r, str.strip %r" % (
                c["cp"], c["v"], con["version"], con["console_id"], pv, pid, want))
    ok(not bad, "both lanes trim a console's fields exactly as Python's str.strip() does (%d "
                "characters, four places each)" % len(STRIP_CHARS), "; ".join(bad[:6]))


# ---- the queries -----------------------------------------------------------------------------
def queries():
    """?stems= and ?ports= from both lanes, on the rows each lane really has."""
    src = io.open(PAGE, encoding="utf-8").read()
    fns = [jsfn(src, f) for f in ("phbStem", "phbRunStem", "phbLiveQuery", "phbLivePortsQuery")]
    ok(all(fns), "the page has phbLiveQuery and phbLivePortsQuery (CONTRACT A7.0)")
    ok(callable(getattr(P, "live_query", None)) and callable(getattr(P, "live_ports_query", None)),
       "payloads has live_query and live_ports_query (CONTRACT A7.0)")
    if not (all(fns) and callable(getattr(P, "live_query", None))):
        return
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    wd = tempfile.mkdtemp(prefix="pms-facts-q-")
    try:
        def elf(rel, text):
            p = os.path.join(wd, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with io.open(p, "wb") as fh:
                fh.write(b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + text.encode() + b"\x00" * 64)
        elf("Payloads/PS5/ShadowMountPlus/shadowmountplus.elf", "ShadowMount+ v%s 1.7beta6")
        elf("Payloads/PS5/FTP/ftpsrv-ps5.elf", "220-Welcome to ftpsrv")
        elf("Payloads/PS5/OmniPad/OmniPad-PS5-1.0.4.elf", "OmniPad PS5 v%s-b%d Active!")
        elf("Payloads/PS5/kstuff/kstuff.elf", "Welcome To Kstuff Lite 1.11")
        elf("Payloads/PS4/FTP/ftpsrv-ps4.elf", "220-Welcome to ftpsrv")
        elf("Payloads/PS4/PS4Mount PS4/ps4mount-ps4.elf", "PS4Mount 0.4.17-beta <PS4 IP>:8770")
        # A UDP service, so a lane that asks for its port differs here too (ours is checked on the
        # shipped catalogue below).
        elf("Payloads/PS4/nanodns/nanodns-ps4.elf", "nanodns 0.4")
        live = P.apply_curated(P.scan(wd, cur), cur)
        live += P.available_items(cur, live)
        baked = P.build(wd, cur, known={})["items"]
    finally:
        shutil.rmtree(wd, ignore_errors=True)
    real = json.load(io.open(CAT, encoding="utf-8"))["items"]
    lists = _page_vars(src)
    if "PHB_GOLDHEN_PORTS" not in lists:
        return
    js = (lists + "\n" + "\n".join(fns) +
          "\nvar R=" +
          json.dumps({"baked": baked, "real": real}) + ";\n"
          "console.log(JSON.stringify({b5:phbLiveQuery(R.baked,'PS5'),b4:phbLivePortsQuery(R.baked),"
          "r5:phbLiveQuery(R.real,'PS5'),r4:phbLivePortsQuery(R.real)}));\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's queries run in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    g = json.loads(r.stdout)
    ok(P.live_query(live, "PS5") == g["b5"],
       "PS5 ?stems=: the PC's live rows give the page's string over the baked rows",
       "%r / %r" % (P.live_query(live, "PS5"), g["b5"]))
    ok(P.live_ports_query(live) == g["b4"],
       "PS4 ?ports=: the PC's live rows give the page's string over the baked rows",
       "%r / %r" % (P.live_ports_query(live), g["b4"]))
    ok(P.live_query(real, "PS5") == g["r5"] and P.live_ports_query(real) == g["r4"],
       "...and on the shipped catalogue", "%r / %r" % ((P.live_query(real, "PS5"),
                                                         P.live_ports_query(real)), g))
    asked = set(P.live_query(real, "PS5").split(","))
    want = set()
    for it in real:
        if it.get("platform") != "PS5":
            continue
        if (it.get("kind") == "payload" and not it.get("ours") and not it.get("place")
                and it.get("shape") != "file"):
            want.add(P.run_stem(it))
        for x in it.get("extras") or []:
            if str(x.get("ext") or "").lower() == ".elf" and not x.get("place"):
                want.add(P.proc_stem(str(x["proc"])) if x.get("proc")
                         else P.proc_stem(str(x.get("stem") or x.get("asset")) + ".elf"))
    ok(want <= asked, "the shipped PS5 query asks about every payload and helper run stem "
                      "(sixteen at most - a catalogue that outgrows it fails here)",
       sorted(want - asked))
    for lane, q in (("PC", P.live_ports_query(real)), ("page", g["r4"])):
        ports = [int(p) for p in q.split(",") if p]
        ok(9090 not in ports and not (set(ports) & set(P.P4_GOLDHEN_PORTS)),
           "...and the %s lane's PS4 query never names 9090 or GoldHEN's ports" % lane, ports)
        # TCP PORTS ONLY, AND NEVER OURS (A7.0, A7.1): a UDP service's port cannot answer a
        # connect, and a console that answered at all is running ours.
        bad = sorted({int(i.get("port") or 0) for i in real
                      if i.get("kind") == "payload" and str(i.get("platform")).upper() == "PS4"
                      and (i.get("ours") or str(i.get("probe") or "").lower() == "udp")}
                     & set(ports))
        ok(not bad and ports, "...and the %s lane's PS4 query asks for no UDP service's port and "
                              "not for ours" % lane, "%s asks %r" % (q, bad))


def main():
    args = set(sys.argv[1:])
    doc = json.load(io.open(CASES, encoding="utf-8"))
    cases = check_fixture(doc)
    legacy_rows = update_rows_legacy()
    check_update_rows_legacy(legacy_rows)
    import time
    _now = int(time.time())
    run = [dict(c, answer=resolve_now(c.get("answer"), _now)) for c in cases + legacy_rows]
    if "--fixture-only" not in args:
        both = not ({"--py", "--node"} & args)
        pc = py_half(run) if (both or "--py" in args) else None
        page = node_half(run, pc) if (both or "--node" in args) else None
        if pc is not None and page is not None:
            for c in run:
                a = (pc.get(c["id"]) or (None,))[0]
                b = (page.get(c["id"]) or {}).get("con")
                if a is None or b is None:
                    continue
                va, vb = _view(a, b)
                ok(va == vb, "both lanes give %s the same con" % c["id"],
                   sorted(k for k in va if va[k] != vb[k]))
        if both:
            queries()
            name_rule()
            strip_rule()
    print("test_console_facts: %s (%d checks, %d cases)" % ("FAIL" if fails else "OK", n[0],
                                                           len(cases)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
