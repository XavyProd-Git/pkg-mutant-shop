#!/usr/bin/env python3
"""The Payloads & Homebrews update rows on a console with no PC awake - run, not read.

WHY. "Some updates say 'open its page' instead of offering the update" was a family of decisions
on the console's own lane: which version the console holds (a note this lane wrote, the installed
title's own number, or neither), and how that compares with the release. Each case below was read
off a live console or a real release, and is put through the page's real functions in node:
phbFromConsole (what the console holds), phbRowsFor (the row) and phbUpsBuckets (where the drawer
puts it: an update, "Update to" when it cannot tell, or nothing).

Exit 0 when every case lands where it must; 1 otherwise.
"""
import io
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_fails = []
_n = [0]


def ok(cond, what, why=""):
    _n[0] += 1
    if not cond:
        _fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + why) if why else ""))


def jsfn(src, name):
    at = src.find("function %s(" % name)
    if at < 0:
        return ""
    d, j = 0, src.index("{", at)
    for k in range(j, len(src)):
        if src[k] == "{":
            d += 1
        elif src[k] == "}":
            d -= 1
            if d == 0:
                return src[at:k + 1]
    return ""


# (label, catalogue item, console facts, installed version on the console, release, expected bucket)
# console facts: cver = what this lane wrote down ({"t<TID>": tag} for a title, {"<stem>": tag} for a payload)
FLY = {"id": "psflycast", "kind": "homebrew", "platform": "PS5", "title_id": "PPSA99247",
       "shape": "folder", "ext": ".zip", "asset": "PSFlyCast", "repo": "x/psflycast",
       "param_is_tag": "major.minor"}
PSP5 = {"id": "psp5", "kind": "homebrew", "platform": "PS5", "title_id": "PPSA99131",
        "shape": "folder", "ext": ".zip", "asset": "PSP5", "repo": "x/psp5", "param_is_tag": True}
RESO = {"id": "resonance", "kind": "homebrew", "platform": "PS4", "title_id": "DCST00001",
        "ext": ".pkg", "repo": "x/resonance"}
RA5 = {"id": "PPSA99169", "kind": "homebrew", "platform": "PS5", "title_id": "PPSA99169",
       "shape": "folder", "ext": ".zip", "asset": "RetroArch", "repo": "x/ra"}
ITEM = {"id": "itemzflow", "kind": "homebrew", "platform": "PS5", "title_id": "ITEM00001",
        "ext": ".pkg", "repo": "x/itemz"}


def rel(tag, name):
    return {"tag": tag, "assets": [{"name": name, "size": 1000}]}


CASES = [
    ("PSFlyCast 01.002.064 installed, v1.3.0 out: an update", FLY, {}, "01.002.064",
     rel("v1.3.0", "PSFlyCast-v1.3.0.zip"), "rows"),
    ("PSFlyCast 01.003.079 installed IS v1.3.0: nothing to offer", FLY, {}, "01.003.079",
     rel("v1.3.0", "PSFlyCast-v1.3.0.zip"), "nowhere"),
    ("...even when this lane's note still says v1.2.0 (it updated itself since)", FLY,
     {"tPPSA99247": "v1.2.0"}, "01.003.079", rel("v1.3.0", "PSFlyCast-v1.3.0.zip"), "nowhere"),
    ("PSFlyCast 01.003.079 against v1.3.1: cannot tell - offered as 'Update to', never hidden", FLY, {},
     "01.003.079", rel("v1.3.1", "PSFlyCast-v1.3.1.zip"), "unsure"),
    ("PSFlyCast installed by this lane as v1.3.1 (note) with 01.003.085: the note decides", FLY,
     {"tPPSA99247": "v1.3.1"}, "01.003.085", rel("v1.3.1", "PSFlyCast-v1.3.1.zip"), "nowhere"),
    ("...and v1.3.2 after it is an update", FLY, {"tPPSA99247": "v1.3.1"}, "01.003.085",
     rel("v1.3.2", "PSFlyCast-v1.3.2.zip"), "rows"),
    ("PSP5 01.000.100 is v1.000.100 (all three numbers)", PSP5, {}, "01.000.100",
     rel("v1.000.100", "PSP5-v1.000.100.zip"), "nowhere"),
    ("PSP5 01.000.100 against v1.000.101: an update", PSP5, {}, "01.000.100",
     rel("v1.000.101", "PSP5-v1.000.101.zip"), "rows"),
    ("Resonance (a package) 01.39 installed, v01.41 out: an update, not its page", RESO, {}, "01.39",
     rel("v01.41", "Resonance-v01.41.pkg"), "rows"),
    ("an installed copy AHEAD of the release is not offered a downgrade", ITEM, {}, "1.14",
     rel("1.08", "Itemzflow-1.08.pkg"), "nowhere"),
    ("RetroArch's own 01.00 is not ranked against v1.0.0-beta.1", RA5, {}, "01.00",
     rel("v1.0.0-beta.1", "RetroArch-v1.0.0-beta.1.zip"), "not-newer"),
]


def shared(src):
    """THE SAME TABLE THE PC LANE ANSWERS. tools/fixtures/update_rows_cases.json holds every case the
    per-console and PC-lane decisions must give (tools/test_payloads.py runs it through the companion).
    Each one is put through the page's real functions here, with the console's facts mapped the way
    the table's _README says: a payload {stem,size} is what the console holds and its length, a note is
    what this lane wrote down, `installed` is the title's own number in the library."""
    p = os.path.join(ROOT, "tools", "fixtures", "update_rows_cases.json")
    doc = json.load(io.open(p, encoding="utf-8"))
    cases = doc.get("cases") or []
    ok(len(cases) >= 80, "the shared table has its cases", "%d" % len(cases))
    js = ("var state; var PHB={consoleVer:''};\n" + "\n".join(src) + "\nvar C=" + json.dumps(cases) +
          r""";
var out=C.map(function(c){
  var it=c.item, f=c.console||{}, tid=String(it.title_id||"").toUpperCase();
  var chave={}, cver={}, apps=[], extra={csize:{},ports:{}};
  state={games:[]};
  if(c.console){
    if(f.payload){ chave[f.payload.stem]=true; extra.csize[f.payload.stem]=f.payload.size;
                   if(f.note) cver[f.payload.stem]=f.note; }
    else if(f.note && it.kind!=="payload") cver["t"+tid]=f.note;
    if(f.installed!==undefined && f.installed!==null){ apps.push(tid);
      state.games.push({title_id:tid, installed_version:f.installed}); }
  }
  var o=phbFromConsole(it,{},{},chave,apps,cver,extra);
  var rels={}; rels[phbSourceKey(it)||it.repo]=c.release;
  var row=phbRowsFor([o],rels)[0]||{};
  var w=phbUpsBuckets([row],it.platform);
  var b=w.rows.length?'rows':w.probs.length?'probs':w.unsure.length?'unsure':'nowhere';
  return {b:b,have:row.have,why:row.why};
});
console.log(JSON.stringify(out));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the shared cases run clean through the page", (r.stderr or "")[:400])
    if r.returncode:
        return
    for c, g in zip(cases, json.loads(r.stdout)):
        e = dict(c["expect"])
        e.update(c.get("expect_page") or {})
        good = g["b"] == e["bucket"]
        if good and "why" not in (c.get("expect_page") or {}):
            good = g["have"] == e["have"]
        ok(good, "shared %s -> %s (%s)" % (c["id"], e["bucket"], e.get("have")),
           "the page gives %s, have %r, why %r" % (g["b"], g["have"], g["why"]))


def jsvar(src, name):
    """One top-level `var name=<object or array>;` out of the page, or ""."""
    at = src.find("\nvar %s=" % name)
    if at < 0:
        return ""
    at += 1
    j = src.index("=", at) + 1
    while src[j] in " \t":
        j += 1
    if src[j] not in "{[":
        return src[at:src.index(";", j) + 1]
    d = 0
    for k in range(j, len(src)):
        if src[k] in "{[":
            d += 1
        elif src[k] in "}]":
            d -= 1
            if d == 0:
                return src[at:k + 1] + ";"
    return ""


# THE CONSOLE LANE, RUN WHOLE (CONTRACT A7.5, A8 "Drawer", G2.6): the page's real phbLoad reads a
# console's reply - the con block included - and its real phbRowsFor and phbUpRowSay build and word
# the drawer's row. Everything a window served by the console needs, nothing faked but the network.
LANE_FNS = ["phbLoad", "phbStem", "phbRunStem", "phbOursPs4Name", "phbPyStrip", "phbNoteTag",
            "phbLiveQuery",
            "phbLivePortsQuery", "phbSort",
            "phbFromConsole", "phbKeptFor", "phbAppFolder", "phbVerSame", "phbNewer", "phbMajorMinor",
            "phbConsoleFacts", "phbExplicitRestart", "phbRestartWanted", "phbRestartRule",
            "phbPendingWhy", "phbRestartIn", "phbRowsFor", "phbRowFromCon", "phbRebuildTag", "phbUpsBuckets",
            "phbPickAsset", "phbSourceKey", "phbUpRowSay", "phbRestartOffered", "phbLastNext",
            "qNextOf"]
LANE_VARS = ["PHB", "PHB_NEVER_AUTO", "PHB_GAME_GUARD", "PHB_GOLDHEN_PORTS", "Q_NEXT_ORDER",
             "Q_NEXT_KEY"]
LANE_PRELUDE = r"""
var API="", API_ORIGIN="", PROFILE={platform:""}, state={onConsole:true,games:[]}, ANSWER=null, TASKS=[];
function t(k){ return k; } function tsub(k){ return k; } function toast(){} function esc(x){ return String(x); }
function phbPaint(){} function phbSigMoved(){} function phbCheckSoon(){} function phbAutoCheck(){}
function phbCantReach(){ return Promise.resolve(); } function allTasks(){ return TASKS; }
function apiAt(b,u){
  if(u.indexOf("assets/payloads-catalog.json")>=0) return Promise.resolve(PHB.cat);
  if(u.indexOf("/api/payloads")===0) return Promise.resolve(ANSWER);
  return Promise.resolve({});
}
"""


# ROWS WITH A `pc` BLOCK THAT THE CONSOLE'S LANE ANSWERS ALL THE SAME. Their pc block is this PC's
# copy, which the console's page does not have - but the catalogue row it reads carries the same
# `have` and `sha256`, so the PC's own_blind rule (an equal own number proves nothing on a rebuilt
# release line, nor under a note whose sha is not the release's) must give the same row there.
CON_LANE_TOO = ("rarch-cores-pc-holds-release-note-older", "rarch-cores-pc-holds-release-no-note")


def twins_are_shared(cases):
    """The two twins of a staged release live in the shared table, each with one of its two proofs
    taken away, so the PC lane and this lane run the very same rows:
      no-digest  the console names the staged copy but no digest can prove it (a direct source, an
                 older asset) - the fallback reads pending.v against the tag;
      unnamed    the console cannot name the staged copy - only the release's digest says it is that.
    Either way the row still says what is left to do, never offers the Update again. This harness
    used to build them itself, beside the table's own copies: the same ids ran twice."""
    by = dict((c.get("id"), c) for c in cases)
    base, nd, un = (by.get("pending-is-release-restart"), by.get("pending-is-release-restart-no-digest"),
                    by.get("pending-is-release-restart-unnamed"))
    ok(bool(base and nd and un), "the shared table holds pending-is-release-restart and its two twins")
    if not (base and nd and un):
        return
    ok(not any(a.get("digest") for a in nd["release"].get("assets") or []),
       "...the -no-digest twin's release states no digest", nd["release"])
    st = un["answer"]["state"]
    ok(not any(e.get("rv") or e.get("v") for e in (st.get("have") or []) + (st.get("pm") or [])),
       "...and the -unnamed twin's console names neither copy")
    ids = [c.get("id") for c in cases]
    ok(len(ids) == len(set(ids)), "...and every id of the 3.99.5 section is run once",
       sorted(i for i in set(ids) if ids.count(i) > 1))


def shared_3995(ui, src_fns):
    """cases_3995 through the console's own lane. A row that needs this PC's own copy to decide (a
    `pc` block: the eboot of the PC's folder) has no console-lane answer by design - the console's
    page has no PC copy (A7.0) - and a console that never answered has no console lane at all: its
    row is the PC's, and only how the drawer PRINTS it is checked."""
    p = os.path.join(ROOT, "tools", "fixtures", "update_rows_cases.json")
    doc = json.load(io.open(p, encoding="utf-8"))
    cases = doc.get("cases_3995") or []
    ok(len(cases) >= 20, "the table has its 3.99.5 section (CONTRACT G2.6)", "%d" % len(cases))
    twins_are_shared(cases)
    fns = []
    for f in LANE_FNS:
        s = jsfn(ui, f)
        ok(bool(s), "the page has %s() for the console lane's rows" % f)
        fns.append(s)
    vs = []
    for v in LANE_VARS:
        s = jsvar(ui, v)
        ok(bool(s), "the page declares %s" % v)
        vs.append(s)
    feed = []
    for c in cases:
        a = c.get("answer")
        if a is not None:
            a = json.loads(json.dumps(a))
            a.setdefault("items", None)        # every console reply carries it: the console's lane
            if c.get("answered") is False:
                a["answered"] = False
        feed.append({"id": c["id"], "item": c["item"], "answer": a, "apps": c.get("apps") or [],
                     "release": c["release"], "expect": c["expect"],
                     "expect_page": c.get("expect_page")})
    js = (LANE_PRELUDE + "\n".join(vs) + "\n" + "\n".join(fns) + "\nvar C=" + json.dumps(feed) + r""";
var OUT={};
(async function(){
  for(var i=0;i<C.length;i++){
    var c=C[i], r={};
    try{
      if(c.answer){
        PHB.items=[]; PHB.sig=""; PHB.sigBase=false; PHB.usig=""; PHB.open=false; PHB.onConsole=true;
        PHB.base=""; PHB.cat={items:[c.item]}; PHB.conApi=0; PHB.pcCantReach=false; PHB.pcApi=0;
        PHB.platform=c.item.platform; PROFILE.platform=c.item.platform;
        state={onConsole:true,games:c.apps.map(function(x){ return {title_id:x.title_id,installed_version:x.app_ver}; })};
        ANSWER=c.answer;
        await phbLoad(false);
        var o=PHB.items[0]||null, rels={};
        if(o){
          rels[phbSourceKey(o)||o.repo]=c.release;
          var row=phbRowsFor([o],rels)[0]||{};
          var w=phbUpsBuckets([row],o.platform);
          r.b=w.rows.length?"rows":w.probs.length?"probs":w.unsure.length?"unsure":"nowhere";
          r.have=row.have; r.have_from=row.have_from; r.why=row.why; r.app_version=row.app_version;
          r.say=phbUpRowSay(row,o);
        } else r.err="no tile was built";
      } else {
        /* the PC's own row for a console that never answered: only how the drawer prints it */
        var pr={id:c.item.id,platform:c.item.platform,have:c.expect.have,have_from:c.expect.have_from,
                tag:c.release.tag,newer:false};
        r.say=phbUpRowSay(pr,null);
      }
    }catch(e){ r.err=String(e&&e.stack||e); }
    OUT[c.id]=r;
  }
})().then(function(){ console.log(JSON.stringify(OUT)); },
          function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=120)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the 3.99.5 cases run clean through the console's lane", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads((r.stdout or "{}").strip().splitlines()[-1])
    ok(not got.get("__error"), "...and none of them throws", got.get("__error"))
    for c in feed:
        g = got.get(c["id"]) or {}
        ok(not g.get("err"), "3995 %s runs" % c["id"], g.get("err"))
        e = dict(c["expect"])
        ep = c.get("expect_page") or {}
        pc_only = c["answer"] is None or (c["id"] not in CON_LANE_TOO and
                                          any(x.get("id") == c["id"] and "pc" in x for x in cases))
        if not pc_only:
            ok(g.get("b") == e["bucket"], "3995 %s -> %s on the console's lane" % (c["id"], e["bucket"]),
               "the page gives %s (have %r, why %r)" % (g.get("b"), g.get("have"), g.get("why")))
            ok(g.get("have") == e["have"], "3995 %s: have %r" % (c["id"], e["have"]),
               "the page gives %r" % g.get("have"))
            if "app_version" in e:
                ok(g.get("app_version") == e["app_version"], "3995 %s: app_version" % c["id"],
                   "the page gives %r" % g.get("app_version"))
        say = g.get("say") or {}
        if ep.get("prints"):
            ok(say.get("prints") == ep["prints"], "3995 %s prints %s" % (c["id"], ep["prints"]),
               "the drawer prints %r" % say.get("prints"))
            if "v" in ep:
                ok(say.get("v") == ep["v"], "3995 %s prints its {v}" % c["id"], "%r" % say.get("v"))
            if "restart_button" in ep:
                ok(bool(say.get("restart_button")) == bool(ep["restart_button"]),
                   "3995 %s: Restart %s" % (c["id"], "offered" if ep["restart_button"] else "not offered"),
                   "%r" % say)
                ok(say.get("button") is False,
                   "3995 %s: no Update button where the release is already staged" % c["id"], "%r" % say)
        elif not pc_only:
            ok(not say.get("prints") and say.get("button") is True,
               "3995 %s prints the console's version and keeps its button" % c["id"], "%r" % say)


def kept_same_size(ui):
    """A LENGTH NAMES NO RELEASE OF A same_size PROJECT (CONTRACT A7.1, F2): every public XCloud4
    package is 12,713,984 bytes, so the console's lab build of that length is not this title's -
    while a title id in the path still finds the console's own copy."""
    js = (jsfn(ui, "phbKeptFor") + r"""
var kept={}; kept[12713984]="/data/pkg-mutant-shop/homebrews/XCloud4-1.1.0-beta-lab.pkg";
var kept2={}; kept2[12713984]="/data/pkg-mutant-shop/homebrews/IV0000-XCLD00003_00-XCLOUD4.pkg";
console.log(JSON.stringify({
  same:phbKeptFor({title_id:"XCLD00003",size:12713984,same_size:true},kept),
  plain:phbKeptFor({title_id:"XCLD00003",size:12713984},kept),
  byTid:phbKeptFor({title_id:"XCLD00003",size:12713984,same_size:true},kept2)}));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "phbKeptFor runs", (r.stderr or "")[:300])
    if r.returncode:
        return
    o = json.loads(r.stdout)
    ok(o.get("same") == "", "a same_size package is never found by its length alone", "%r" % o)
    ok(o.get("plain", "").endswith("lab.pkg"), "...while any other one still is", "%r" % o)
    ok(o.get("byTid", "").endswith("XCLOUD4.pkg"), "...and its title id in the path still finds it", "%r" % o)


def main():
    ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    names = ["phbFromConsole", "phbRowsFor", "phbUpsBuckets", "phbStem", "phbKeptFor",
             "phbVerSame", "phbNewer", "phbMajorMinor", "phbPickAsset", "phbSourceKey", "phbAppFolder",
             "phbRebuildTag"]
    src = []
    for f in names:
        s = jsfn(ui, f)
        ok(bool(s), "the page has %s()" % f)
        src.append(s)
    cases = []
    for lbl, it, cver, iv, r, want in CASES:
        cases.append({"it": it, "cver": cver, "iv": iv, "rel": r})
    js = ("var PHB={consoleVer:''};\n" + "\n".join(src) + "\n"
          "var C=" + json.dumps(cases) + ";\n"
          r"""
var out=C.map(function(c){
  state={games:[{title_id:c.it.title_id,installed_version:c.iv}]};
  var o=phbFromConsole(c.it,{},{},{},[String(c.it.title_id).toUpperCase()],c.cver,null);
  var rels={}; rels[c.it.repo]=c.rel;
  var row=phbRowsFor([o],rels)[0];
  var w=phbUpsBuckets([row],c.it.platform);
  var b=w.rows.length?'rows':w.probs.length?'probs':w.unsure.length?'unsure':'nowhere';
  return {b:b,row:{have:row.have,tag:row.tag,why:row.why,newer:row.newer,app_version:row.app_version}};
});
console.log(JSON.stringify(out));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write("var state;\n" + js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the update decisions run clean", (r.stderr or "")[:400])
    if r.returncode == 0:
        for (lbl, _it, _c, _iv, _r, want), got in zip(CASES, json.loads(r.stdout)):
            if want == "not-newer":
                ok(got["b"] != "rows", lbl, "offered as an update: %r" % got)
            else:
                ok(got["b"] == want, "%s -> %s" % (lbl, want), "it landed in %r: %r" % (got["b"], got["row"]))
    shared(src)
    shared_3995(ui, src)
    kept_same_size(ui)
    print("test_update_rows: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
