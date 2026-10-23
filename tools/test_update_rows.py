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


def main():
    ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    names = ["phbFromConsole", "phbRowsFor", "phbUpsBuckets", "phbStem", "phbKeptFor",
             "phbVerSame", "phbNewer", "phbMajorMinor", "phbPickAsset", "phbSourceKey", "phbAppFolder"]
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
    print("test_update_rows: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
