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
# 4.0.0 (CONTRACT D1, D2) - each tried once on the page in memory, nothing on disk changed:
# PERTURBED: phbFamilyOf drops `retired` -> "3995 d2-ret-ng-row-lite-slot -> rows on the console's lane" + "the page and payloads.family_of name the same family"
# PERTURBED: over a retired project's copy a release with no file for it is newer, or gives no reason (index.html; server.py's `replaces and bool(asset)` the same, red in tools/test_payloads.py) -> "3995 ret-ng-row-no-asset", "3995 ret-ng-row-no-files"
# PERTURBED: a Run over a retired project's copy asks the console's load alone -> "d2-ret-lite-slot-runs: a Run puts the shop's own copy in the slot"; its once-per-boot answer ends the press -> "...and where that says one was loaded in this boot"
# PERTURBED: an Update whose release the shop's copy is fetches it again -> "d2-ret-lite-slot-runs: an Update whose release the shop's copy is downloads nothing"
# PERTURBED: phbUpRowSay keeps 3.99.5's rule (no Update on a pending row) -> "3995 pending-is-release-restart: button is True"
# PERTURBED: phbConsoleFacts reads the slot's version and nothing pending where only the record of its start says that a payload is at work (phbStaysOn) -> "3995 started-this-boot-release-staged: have 'v0.9.2'" + "3995 started-this-boot-release-staged prints q_next_restart_console"
# PERTURBED: phbConHas, or payloads._console_have_v2, wants a process for one whose file is gone -> "3995 started-this-boot-without-its-file -> rows on the console's lane"; on the PC tools/test_payloads.py goes red
# PERTURBED: phbUpRowSay names a folder's version in a console's drawer too -> "3995 folder-row-printed-on-pc: a console's own drawer names no version of this PC's folder"; in none -> "3995 folder-row-printed-on-pc prints phb_on_pc"
# PERTURBED: phbUpRowSay forgets another project's slot -> "3995 d2-lite-row-ng-slot-by-sha prints phb_upd_other_project"
# PERTURBED: phbRowFromCon ranks another project's version -> "3995 d2-lite-row-ng-slot-by-sha prints phb_upd_other_project" and "family lite-row-ng-slot -> unsure"
# PERTURBED: phbFamilyOf needs three projects -> "3995 d2-lite-row-ng-slot-by-sha -> unsure on the console's lane"
# PERTURBED: phbConsoleFacts calls an unproven copy nothing -> "3995 d2-lite-row-unproven-slot prints phb_upd_slot_unproven", "family lite-row-unproven-slot -> unsure, why 'slot-unproven'"
# PERTURBED: phbFamilyOf's serves() ignores a curated platform -> "the page and payloads.family_of name the same family for all 21 stems"
# PERTURBED: phbFamilyOf counts a row with no curated entry -> "the page and payloads.family_of name the same family for all 21 stems"
# PERTURBED: phbFamilyOf counts one repo twice -> "the page and payloads.family_of name the same family for all 21 stems"
# 4.0.0 (CONTRACT D2, D3), the rows of the real fleet - each tried once on a copy of the page with that one edit:
# PERTURBED: phbUpRowSay without the game rule -> "3995 d3-game-patch-pending-no-game prints phb_upd_game_before", "... in a PC's window", and the two others
# PERTURBED: phbUpRowSay without the stage-only rule -> "3995 d3-stage-only-pending prints phb_upd_switch_next_start", "... in a PC's window"
# PERTURBED: phbConsoleSweep keeps only `here`, `installed` and ours -> "3995 slot-only-payload: the console's own check has its row"
# PERTURBED: phbConsoleFacts calls a copy with no `from` this item's -> "3995 d2-3995-lite-row-ng-slot -> unsure", "family lite-row-console-names-nothing"
# 4.0.0 (CONTRACT D2) - the D2 rows' why / newer / have_from on the page lane; each was GREEN before these were
# compared and is RED now (table copied to a temp root, page edited in memory):
# PERTURBED: table d2-lite-row-ng-slot-by-sha expect.why "other-project" -> "" -> "3995 d2-lite-row-ng-slot-by-sha: why is ''"
# PERTURBED: table d2-lite-row-unproven-slot expect.newer False -> True -> "3995 d2-lite-row-unproven-slot: newer is True"
# PERTURBED: table d2-ng-row-lite-slot expect.have_from "other-project" -> "" -> "3995 d2-ng-row-lite-slot: have_from is ''"
# PERTURBED: phbRowFromCon gives a D2 row have_from "" -> "3995 d2-lite-row-ng-slot-by-sha: have_from is 'other-project'" (and the other two D2 rows)
# 4.0.0 (CONTRACT D4.3, E1 stable_only, E3, E7.4, E7.6, F6) - each tried once on a copy of the tree with one edit:
# PERTURBED: phbGhRelease takes a pre-release for a "stable:" key -> "shared pswloader-stable-only-console -> nowhere (v1.3.1)", "_release_picks bazzite-stable-only-contract"
# PERTURBED: phbGhRelease asks for three releases -> "_release_picks pswloader-stable-only -> v1.3.1, PSWloader.elf"
# PERTURBED: phbRowsFor looks a stable_only item's release up by its repo -> "shared bazzite-stable-only-pc -> nowhere (v3.2.2)", "a 4.0.0 console's own facts: pswloader-stable-only-console"
# PERTURBED: phbRowsFor keeps a local_only item's row -> "shared local-only-no-row: no row at all, in any bucket"
# PERTURBED: phbPickAsset knows ps4/ps5 but not orbis/prospero -> "_picks pps-never-orbis-for-ps5 -> patch-bundle-loader-prospero.elf"
# PERTURBED: phbRowFromCon offers a tag without a digit over a numbered copy -> "a 4.0.0 console's own facts: gtavi-latest-tag-never-over-v130-console"
# PERTURBED: phbRowFromCon keeps the checksum of an outranked note -> 3995 wineps4-api2-newer-by-hand
# PERTURBED: ...and drops the checksum of every note -> 3995 rarch-api2-note-without-a-name
# PERTURBED: phbIsThatRelease without its pre-release rule -> shared playden-patch-beta-then-final
# PERTURBED: ...without its same-release rule -> 3995 playden-api2-republished
# PERTURBED: phbRowFromCon keeps an older note's checksum -> 3995 playden-api2-updated-itself-to-patch-unhashed
# PERTURBED: phbGhRelease keeps no days -> shared onionhen-undated-nightly-no-downgrade
# PERTURBED: phbDayRank always answers 1 -> shared onionhen-nightly-no-downgrade
# PERTURBED: phbDayRank asks for a digit anywhere in the tag -> shared onionhen-nightly-then-hash-tag + "a held test build is placed by its day alike on both lanes"
# PERTURBED: phbRowFromCon never says republished -> "a 4.0.0 console's own facts: republished-nanodns-ps4-console -> rows (republished)"
# PERTURBED: phbConsoleFacts ignores pm_self -> "3995 d43-pldmgr-pm-self-pending: have '0.6.3'"
# PERTURBED: phbUpRowSay gives Payload Manager's pending row its button -> "3995 d43-pldmgr-pm-self-pending prints phb_upd_next_boot"
# 4.0.0, the build that is held - each tried once on the page with one edit, nothing on disk changed:
# PERTURBED: phbPickAsset never asks for the held build -> "an Update replaces the build that is held: the build that is held"
# PERTURBED: ...takes a file that tags no console where one tags this one -> "an Update replaces the build that is held: a PS4 and a file that names no console, beside its own"
# PERTURBED: ...counts the other console's files -> "an Update replaces the build that is held: the other console's file is none of this one's"
# PERTURBED: ...takes the first of two files of that build -> "an Update replaces the build that is held: two files of that build: the entry's own"
# PERTURBED: ...knows the very name only -> "an Update replaces the build that is held: ...of a release that names its version"
# PERTURBED: ...does not ask for the very name first -> "an Update replaces the build that is held: its very name before one that only differs in its version"
# PERTURBED: ...compares another type of file -> "an Update replaces the build that is held: another type of file: the entry's own"
# PERTURBED: ...whoever named the file -> "an Update replaces the build that is held: a file only its folder names: the entry's own"
# PERTURBED: ...without a marker -> "an Update replaces the build that is held: an entry that names no marker: the entry's own"
# PERTURBED: ...for a console that holds none -> "an Update replaces the build that is held: a console that holds no copy takes the entry's own"
# PERTURBED: ...only for what this app's own folder holds -> "an Update replaces the build that is held: one whose copy is Payload Manager's alone keeps its build"
# PERTURBED: its build() keeps " (1)", or -rc1 -> "an Update replaces the build that is held: ...and held as a test build of another one"
# PERTURBED: its build() keeps the date -> "...because a name is one build on both"
# 4.0.0 (CONTRACT E1 stable_only, E7.5, D6) - each tried once on a copy of the tree with one edit:
# PERTURBED: phbGhRelease says "no stable release" after ten pre-releases -> "_release_picks pswloader-ten-betas-newer -> v1.3.1, PSWloader.elf"
# PERTURBED: phbGhRelease asks for the latest full release every time -> "_release_picks pswloader-stable-only: GitHub is asked once"
# PERTURBED: phbUpRowSay has no button for a held-back restart in a PC's window -> "PC window pending-is-release-game-defer: its button, and one press"
# PERTURBED: phbUpRowSay gives that button whatever the console can wait for -> "PC window pending-is-release-game: q_next_after_game" + "PC window pending-is-release-game-defer-off: q_next_after_game"
# PERTURBED: payloads.console_facts does not say a console can wait -> "PC window pending-is-release-game-defer: its button, and one press"
# PERTURBED: the shipped catalogue takes a pkg-zone length for proof -> "every pkg-zone row of the table is the shipped catalogue's entry"
# PERTURBED: the table's pkg-zone rows take a length for proof -> "shared xplorer-console-newer-same-length -> rows (02.08)" + "shared itemz-ps4-pkgzone-newer-same-length -> rows (01.08)"
# 4.0.0 (CONTRACT D2, E7.3, E7.9, D6) - each tried once on a copy of the tree with one edit:
# PERTURBED: phbConsoleFacts gives the folder copy of a shared stem to whoever asks -> "d2-folder-lite-ng: a press of its tile downloads it, and never starts the other project's kstuff.elf" + "the console's own check does not ask about: d2-folder-lite-ng"
# PERTURBED: phbFromConsole goes by the file's name whatever the con block says, or phbLoad gives it no con block -> "d2-folder-lite-ng: the folder copy is not the tile's" + "d2-folder-lite-beside-the-slot: a press of its tile downloads it"
# PERTURBED: phbConsoleSweep asks only about files -> "the console's own check asks about: vfile-app-without-its-installer" + "...: runs-without-its-file"
# PERTURBED: phbConHas is a copy of the file alone, or leaves out what runs from a file since gone -> "3995 runs-without-its-file -> rows on the console's lane" + "the console's own check asks about: runs-without-its-file"
# PERTURBED: phbRowsFor builds the older row for a program without its file -> "3995 vfile-app-without-its-installer -> rows on the console's lane"
# PERTURBED: phbRowFromCon does not hold the sha of what runs against the release -> "3995 runs-without-its-file-republished -> rows on the console's lane"
# PERTURBED: phbRowFromCon calls a version file's word a copy's -> "3995 vfile-app-without-its-installer: have_from is 'version-file'"
# PERTURBED: phbUpRowSay keeps the button for a game alone, not for a transfer -> "PC window pending-is-release-transfer-defer: its button, and one press"
# PERTURBED: phbConsoleRun loads without fetching first, or after a download that failed -> "d2-folder-lite-ng: a press of its tile downloads it, and never starts the other project's kstuff.elf"
import io
import json
import os
import re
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
        print("  FAIL: %s%s" % (what, (" - %s" % (why,)) if why else ""))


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


# THE RELEASE A CASE NAMES, AS THIS LANE WOULD HAVE READ IT (4.0.0, CONTRACT E1). A case whose release carries
# `older` gives GitHub's raw listing, and the page's own pick (phbGhRelease) runs over it - asked with
# "stable:<repo>" for a stable_only project, which is the key phbRowsFor looks its answer up by too.
PICK_FNS = ["phbGhRelease", "phbGhTags", "phbLinkedIn"]
PICK_JS = r"""
var LISTS={}, ASKS=[];
function fetch(u){
  ASKS.push(u);
  /* /releases/latest is GitHub's own "newest that is neither a pre-release nor a draft", 404 when there is none */
  var lm=/\/repos\/([^\/]+\/[^\/]+)\/releases\/latest$/.exec(u), top=null;
  if(lm){
    (LISTS[lm[1]]||[]).forEach(function(x){ if(!x.prerelease && !x.draft && (!top || x.published_at>top.published_at)) top=x; });
    return Promise.resolve({ok:!!top,status:top?200:404,json:function(){ return Promise.resolve(top); }});
  }
  var m=/\/repos\/([^\/]+\/[^\/]+)\/(releases|tags)\?per_page=(\d+)/.exec(u), l=(m&&m[2]==="releases")?(LISTS[m[1]]||[]):[];
  l=l.slice(0,m?Number(m[3]):0);
  return Promise.resolve({ok:true,status:200,json:function(){ return Promise.resolve(l); }});
}
function rawList(rel){
  return [rel].concat(rel.older||[]).map(function(x){
    return {tag_name:x.tag, prerelease:!!x.prerelease, draft:!!x.draft, published_at:x.published_at||"", html_url:"", body:"",
            assets:(x.assets||[]).map(function(a){ return {name:a.name,url:a.url||"",size:a.size||0,
              digest:a.digest?("sha256:"+String(a.digest).replace(/^sha256:/,"")):""}; })};
  });
}
function upk(it){ return phbSourceKey(it)||((it.stable_only?"stable:":"")+String(it.repo||"")); }
function releaseFor(it,rel){
  if(!rel || !rel.older) return Promise.resolve(rel);
  LISTS={}; LISTS[String(it.repo)]=rawList(rel); PHB.gh={}; PHB.ghLimited=0;
  return phbGhRelease((it.stable_only?"stable:":"")+String(it.repo),true);
}
"""


# WHERE A VERSION CAME FROM, AS BOTH LANES SAY IT. A row whose slot holds another project's copy, or
# one nobody can name (4.0.0, CONTRACT D2), is "other-project" / "slot-unproven" on every lane.
D2_FROM = ("other-project", "slot-unproven")


def page_names(c, e, legacy):
    """The keys of `expect` (expect_page merged in) the page's row must give as they are, beyond the
    bucket and `have`: `why` and `newer` wherever the case names them, as the PC lane compares them;
    `have_from` where the page and the PC use one word for it - a D2 row's, a row of an api:2
    console (its con block is payloads.console_facts' twin), or wherever expect_page names it.
    Not on a row the page reads WITHOUT a con block (`legacy`: the main table, run through
    phbFromConsole with its facts mapped, and a 3.99.4 console's answer): the console's page has no
    PC folder (A7.0), so the PC's "folder" is "" or "release" there, and phbFromConsole names a
    param_is_tag number "param" where the PC says "installed" - measured, 45 rows of the main table
    and 5 legacy rows of cases_3995 word it differently with the same bucket and `have`."""
    ep = c.get("expect_page") or {}
    out = [k for k in ("why", "newer") if k in e]
    if "have_from" in e and ("have_from" in ep or e["have_from"] in D2_FROM or not legacy):
        out.append("have_from")
    return out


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
    js = ("var state; var PHB={consoleVer:''};\nfunction t(k){ return k; }\n" + "\n".join(src) + PICK_JS +
          "\nvar C=" + json.dumps(cases) +
          r""";
function one(c,rel){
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
  var rels={}; rels[upk(it)]=rel;
  /* ...AND THE WHOLE RELEASE'S NAME WITHOUT THE KEY, the pre-release a stable_only item must not take */
  if(it.stable_only) rels[String(it.repo)]=c.release;
  var row=phbRowsFor([o],rels)[0]||null;
  if(!row) return {none:true,b:'nowhere',have:null};
  var w=phbUpsBuckets([row],it.platform);
  var b=w.rows.length?'rows':w.probs.length?'probs':w.unsure.length?'unsure':'nowhere';
  return {b:b,have:row.have,why:row.why,newer:row.newer,have_from:row.have_from,tag:row.tag};
}
(async function(){
  var out=[];
  for(var i=0;i<C.length;i++) out.push(one(C[i],await releaseFor(C[i].item,C[i].release)));
  console.log(JSON.stringify(out));
  process.exit(0);                                         /* the pick's own eight-second limit is still running */
})();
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
        # expect_400 IS PART OF WHAT A CASE EXPECTS (4.0.0): `row` false is an item with no row at all - a
        # file only its user has (F6) - and `why` / `newer` are compared below like the rest.
        e = dict(c["expect"], **(c.get("expect_400") or {}))
        e.update(c.get("expect_page") or {})
        want_row = e.pop("row", True)
        ok(bool(g.get("none")) != bool(want_row), "shared %s: %s" % (c["id"], "it has a row" if want_row else
                                                                    "no row at all, in any bucket"), "%r" % g)
        if not want_row:
            continue
        good = g["b"] == e["bucket"]
        if good and "why" not in (c.get("expect_page") or {}):
            good = g["have"] == e["have"]
        ok(good, "shared %s -> %s (%s)" % (c["id"], e["bucket"], e.get("have")),
           "the page gives %s, have %r, why %r" % (g["b"], g["have"], g["why"]))
        # THE REST OF WHAT A CASE NAMES, as the PC lane compares it (4.0.0, CONTRACT D2): a row's
        # reason and whether it is newer were read only through the bucket - a D2 row whose `why`
        # went blank stayed green here while the PC lane went red. See page_names() for have_from.
        for k in page_names(c, e, legacy=True):
            ok(g.get(k) == e[k], "shared %s: %s is %r" % (c["id"], k, e[k]),
               "the page gives %r" % g.get(k))
    # A pkg-zone ROW IS THE SHIPPED ENTRY'S (4.0.0, CONTRACT E7.5). Its catalogue states a size and no checksum, and
    # its packages repeat a length, so what keeps an update from being hidden is the entry's own same_size: a
    # row that carried it while the catalogue did not would be green beside a console that is never updated.
    zone = [c for c in cases if (c["item"] or {}).get("source_api") == "pkg-zone"]
    keys = ("source_api", "source_index", "source_match", "same_size", "own_numbers", "asset", "ext", "repo")
    cat = dict(((i.get("title_id"), i.get("platform")), i) for i in _catalogue() if i.get("source_api") == "pkg-zone")
    bad = [c["id"] for c in zone
           if [(cat.get((c["item"]["title_id"], c["item"]["platform"])) or {}).get(k) for k in keys]
           != [c["item"].get(k) for k in keys]]
    ok(len(zone) >= 5 and not bad, "every pkg-zone row of the table is the shipped catalogue's entry", bad or len(zone))
    ok(any(a["size"] == c["item"]["size"] and not a["digest"] and c["expect"]["bucket"] == "rows"
           for c in zone for a in c["release"]["assets"]),
       "...and one is an update as long as the copy it replaces, with no checksum")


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
            "phbSameBoot", "phbStaysOn", "phbConsoleFacts", "phbFamilyOf", "phbTakesOver", "phbSlotAsk", "phbExplicitRestart", "phbRestartWanted", "phbRestartRule",
            "phbPendingWhy", "phbRestartIn", "phbRunAgain", "phbAgainWhy", "phbSameRules", "phbOursRun", "phbConHas", "phbRowsFor", "phbRowFromCon", "phbRebuildTag", "phbIsThatRelease", "phbHeldDay", "phbDayRank", "phbRelNewer", "phbUpsBuckets",
            "phbPickAsset", "phbSourceKey", "phbUpRowSay", "phbUpWorking", "phbUpBusy", "phbOwedRow", "phbWaitSaid", "phbRestartOffered", "phbLastNext",
            "qNextOf", "phbHasUpstream", "phbCap", "phbHeldBack", "phbKeysOf", "phbDeferredLoad",
            "phbDeferredOf", "phbDeferredSaid", "phbWaits", "phbConsoleSweep"] + PICK_FNS
LANE_VARS = ["PHB", "PHB_NEVER_AUTO", "PHB_GAME_GUARD", "PHB_SELF_REPLACING", "PHB_GOLDHEN_PORTS", "Q_NEXT_ORDER",
             "Q_NEXT_KEY"]
LANE_PRELUDE = r"""
var API="", API_ORIGIN="", PROFILE={platform:""}, state={onConsole:true,games:[]}, ANSWER=null, TASKS=[];
function t(k){ return k; } function tsub(k){ return k; } function toast(){} function esc(x){ return String(x); }
function phbPaint(){} function phbSigMoved(){} function phbCheckSoon(){} function phbAutoCheck(){}
function phbCantReach(){ return Promise.resolve(); } function allTasks(){ return TASKS; }
var SWEPT=null; function phbUpsPaint(){} function phbUpstreamFor(){ return Promise.resolve(SWEPT); }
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
                     "expect_page": c.get("expect_page"), "curated": c.get("curated")})
    js = (LANE_PRELUDE + "\n".join(vs) + "\n" + "\n".join(fns) + PICK_JS + "\nvar C=" + json.dumps(feed) + r""";
var OUT={};
(async function(){
  for(var i=0;i<C.length;i++){
    var c=C[i], r={};
    try{
      if(c.answer){
        PHB.items=[]; PHB.sig=""; PHB.sigBase=false; PHB.usig=""; PHB.open=false; PHB.onConsole=true;
        /* ...WITH THE CASE'S CURATED TABLE when it names one (4.0.0, CONTRACT D2): the family of a
           stem (kstuff-lite / Kstuff-NG) is read out of it, as the shipped catalogue carries it */
        PHB.base=""; PHB.cat={items:[c.item]}; if(c.curated) PHB.cat.curated=c.curated;
        PHB.conApi=0; PHB.pcCantReach=false; PHB.pcApi=0;
        PHB.platform=c.item.platform; PROFILE.platform=c.item.platform;
        state={onConsole:true,games:c.apps.map(function(x){ return {title_id:x.title_id,installed_version:x.app_ver}; })};
        ANSWER=c.answer;
        await phbLoad(false);
        var o=null, rels={};
        PHB.items.forEach(function(x){ if(!o && x.id===c.item.id && x.platform===c.item.platform) o=x; });
        if(o){
          rels[upk(o)]=await releaseFor(o,c.release);
          var row=phbRowsFor([o],rels)[0]||{};
          var w=phbUpsBuckets([row],o.platform);
          r.b=w.rows.length?"rows":w.probs.length?"probs":w.unsure.length?"unsure":"nowhere";
          r.have=row.have; r.have_from=row.have_from; r.why=row.why; r.app_version=row.app_version;
          r.newer=row.newer;
          r.say=phbUpRowSay(row,o);
          /* ...AND THE CONSOLE'S OWN CHECK, which chooses the items it asks about (4.0.0) */
          SWEPT=rels[upk(o)]; r.held=!!(o.con&&o.con.held===true);
          r.swept=(await phbConsoleSweep(false)).some(function(x){ return x.id===o.id; });
          /* ...and what the same row says in a window a PC serves */
          PHB.onConsole=false; state.onConsole=false; PHB.pcApi=2;
          r.pc=phbUpRowSay(row,o);
        } else r.err="no tile was built";
      } else {
        /* the PC's own row for a console that never answered: only how the drawer prints it */
        var pr={id:c.item.id,platform:c.item.platform,have:c.expect.have,have_from:c.expect.have_from,
                tag:c.release.tag,newer:false};
        PHB.upsPcOnly=true; r.say=phbUpRowSay(pr,null); PHB.upsPcOnly=false; r.con=phbUpRowSay(pr,null);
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
        # WHERE THE PAGE'S ROW DIFFERS BY DESIGN: it has no known-versions table (4.0.0, CONTRACT D2).
        e.update((k, ep[k]) for k in ("bucket", "have", "have_from", "why", "newer") if k in ep)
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
            # ...AND THE REASON, WHETHER IT IS NEWER, AND WHERE ITS VERSION CAME FROM, wherever the case
            # names them (4.0.0, CONTRACT D2: a D2 row whose `why` went blank was caught by the PC lane
            # alone). have_from on every api:2 row: the page's con block is
            # payloads.console_facts' twin there (tools/test_console_facts.py).
            for k in page_names(c, e, legacy=not (c["answer"] or {}).get("api")):
                ok(g.get(k) == e[k], "3995 %s: %s is %r" % (c["id"], k, e[k]),
                   "the page gives %r" % g.get(k))
        # A ROW FOR WHATEVER THE CONSOLE HOLDS, a copy in Payload Manager alone included (4.0.0).
        if not pc_only and g.get("held"):
            ok(g.get("swept") is True, "3995 %s: the console's own check has its row" % c["id"], "%r" % g)
        pw = next((x.get("expect_pc_window") for x in cases if x["id"] == c["id"]), None) or {}
        ok(all((g.get("pc") or {}).get(k) == v for k, v in pw.items()),
           "3995 %s in a PC's window: %s" % (c["id"], pw.get("prints") or pw), "%r" % g.get("pc"))
        say = g.get("say") or {}
        if ep.get("prints"):
            ok(say.get("prints") == ep["prints"], "3995 %s prints %s" % (c["id"], ep["prints"]),
               "the drawer prints %r" % say.get("prints"))
            if "v" in ep:
                ok(say.get("v") == ep["v"], "3995 %s prints its {v}" % c["id"], "%r" % say.get("v"))
            if g.get("con"):
                ok(not g["con"].get("prints") and not g["con"].get("v"),
                   "3995 %s: a console's own drawer names no version of this PC's folder" % c["id"], "%r" % g["con"])
            if "restart_button" in ep:
                ok(bool(say.get("restart_button")) == bool(ep["restart_button"]),
                   "3995 %s: Restart %s" % (c["id"], "offered" if ep["restart_button"] else "not offered"),
                   "%r" % say)
            # REWRITTEN 4.0.0: CONTRACT D1. This asked "no Update button where the release is already
            # staged" of every pending row. Only a row that PRINTS what is left in place of the button
            # (q_next_*, or another project's slot - D2) has none now; a pending row of a class that may
            # restart keeps its Update button and the one press restarts it - it prints nothing (the
            # branch below), and the table says which by `button`.
            if str(ep["prints"]).startswith(("q_next_", "phb_upd_")):
                ok(say.get("button") is False and not say.get("restarts"),
                   "3995 %s: what is left is printed in place of the Update button" % c["id"], "%r" % say)
        elif not pc_only:
            ok(not say.get("prints") and say.get("button") is True,
               "3995 %s prints the console's version and keeps its button" % c["id"], "%r" % say)
        for k in ("button", "restarts"):
            if k in ep:
                ok(bool(say.get(k)) == bool(ep[k]), "3995 %s: %s is %r" % (c["id"], k, ep[k]), "%r" % say)
        if "restart_button" in ep and not ep.get("prints"):
            ok(bool(say.get("restart_button")) == bool(ep["restart_button"]),
               "3995 %s: restart_button is %r" % (c["id"], ep["restart_button"]), "%r" % say)


# THE SAME ROW IN A WINDOW A PC SERVES (4.0.0, CONTRACT D6): its con block is the PC's own - payloads.console_facts over
# the console's answer, through JSON as /api/payloads sends it - and the page decides the row's button on it. A
# console that keeps a held-back restart (caps.defer) has its button in every window; one that does not, in none.
PC_FNS = ["phbUpRowSay", "phbRunAgain", "phbAgainWhy", "phbSameRules", "phbOursRun", "phbStaysOn", "phbUpWorking", "phbUpBusy", "phbOwedRow", "phbWaitSaid", "phbRestartOffered", "phbRestartCall", "phbPressConsole", "phbKeySaid", "phbLastNext", "qNextOf",
          "phbExplicitRestart", "phbRestartWanted", "phbRestartRule", "phbRestartIn", "phbHeldBack", "phbCap", "phbStem",
          "phbDeferredOf", "phbDeferredSaid", "phbKeysOf", "phbRunStem", "phbWaits"]


def _companion():
    os.environ.setdefault("PMS_TEST_MODE", "1")
    os.environ.setdefault("PMS_CONFIG", os.path.join(tempfile.mkdtemp(prefix="pms-rows-cfg-"), "config.json"))
    if os.path.join(ROOT, "companion") not in sys.path:
        sys.path.insert(0, os.path.join(ROOT, "companion"))
    import payloads as PY  # noqa: E402
    return PY


def pc_window(ui):
    doc = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "update_rows_cases.json"), encoding="utf-8"))
    cases = [c for c in doc["cases_3995"] if c.get("expect_pc_window")]
    ok({bool(c["expect_pc_window"].get("button")) for c in cases} == {True, False} and len(cases) >= 6
       and {c["expect_pc_window"].get("prints") for c in cases} >= {"q_next_after_game", "q_next_after_transfer"},
       "the table has rows for a window a PC serves, with a button and without: a game holds one back, a transfer another",
       len(cases))
    try:
        PY = _companion()
    except Exception as e:  # noqa: BLE001
        ok(False, "companion/payloads.py imports, for the PC's own con block", repr(e))
        return
    feed = []
    for c in cases:
        con = PY.console_facts(c["item"], PY.parse_console_doc(json.loads(json.dumps(c["answer"]))), c.get("apps") or [])
        feed.append({"id": c["id"], "it": dict(c["item"], con=json.loads(json.dumps(con))), "game": c["answer"].get("game") or "",
                     "busy": c["answer"].get("busy") or 0, "tag": c["release"]["tag"], "have": c["expect"]["have"]})
    fns = [jsfn(ui, f) for f in PC_FNS]
    for f, s in zip(PC_FNS, fns):
        ok(bool(s), "the page has %s() for a PC's window" % f)
    js = (LANE_PRELUDE + "\n".join(jsvar(ui, v) for v in LANE_VARS + ["PHB_ACT_KEY"]) + "\n" + "\n".join(fns) +
          "\nvar C=" + json.dumps(feed) + r""";
var I18N={en:{phb_upd_waits_game:1,phb_upd_waits_idle:1,phb_act_restarts:1}}, SENT=[];
/* what that PC answers to the press: it handed the restart to the console, and says so with its key */
function apiAt(b,u,o){ SENT.push([u,o&&o.method,JSON.parse((o&&o.body)||"null")]);
  return Promise.resolve({ok:true,deferred:true,outcome:"staged",why:PHB.conGame?"game-running":"transfer-running",
                          say:PHB.conGame?"phb_upd_waits_game":"phb_upd_waits_idle",
                          args:{action:"restarts it",action_key:"phb_act_restarts"},message:"-"}); }
function t(k){ return k; } function tsub(k,o){ return k+((o&&o.action)?"{"+o.action+"}":""); }
(async function(){
  var OUT={};
  for(var i=0;i<C.length;i++){
    var c=C[i], r={};
    PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.platform=c.it.platform; PHB.pcApi=2; PHB.caps={};
    PHB.conGame=c.game; PHB.conBusy=c.busy; PHB.pcBusy=false; PHB.deferred=[]; SENT=[];
    try{
      r.say=phbUpRowSay({id:c.it.id,platform:c.it.platform,title:c.it.title,have:c.have,tag:c.tag,newer:true,
                         pending_release:true,pending:c.it.con.pending},c.it);
      if(r.say.restarts){ r.r=await phbRestartCall(c.it,"",false); r.sent=SENT; }
    }catch(e){ r.err=String(e&&e.stack||e); }
    OUT[c.id]=r;
  }
  console.log(JSON.stringify(OUT));
})();
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the rows of a PC's window run clean", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads(r.stdout)
    for c in cases:
        g, want = got.get(c["id"]) or {}, c["expect_pc_window"]
        ok(not g.get("err"), "PC window %s runs" % c["id"], g.get("err"))
        s = g.get("say") or {}
        ok(all((bool(s.get(k)) if isinstance(v, bool) else s.get(k)) == v for k, v in want.items())
           and ("prints" in want or not s.get("prints")),
           "PC window %s: %s" % (c["id"], "its button, and one press" if want.get("button") else want.get("prints")), "%r" % s)
        if want.get("restarts"):
            ok(g.get("sent") == [["/api/payloads/restart", "POST", {"id": c["item"]["id"], "platform": "PS5",
                                                                    "console": "ps5", "confirm": 1}]]
               and (g.get("r") or {}).get("ok") is True
               and "phb_upd_waits_%s{phb_act_restarts}" % ("game" if c["answer"].get("game") else "idle")
               in str((g.get("r") or {}).get("message")),
               "PC window %s: the press is one confirmed restart, and says what it waits for" % c["id"], "%r" % g)


# THE CONSOLE'S OWN CHECK CHOOSES WHAT IT ASKS ABOUT (4.0.0): the page's real phbConsoleSweep over the list its real
# phbLoad drew. A row the table expects is of no use when the check never asks for it: a program the console has
# with no copy of its file had its update in the PC's window and no row in the console's own.
def console_sweep(ui):
    doc = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "update_rows_cases.json"), encoding="utf-8"))
    facts = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "console_facts_cases.json"), encoding="utf-8"))
    feed = [{"id": c["id"], "cat": {"items": [c["item"]], "curated": c.get("curated")}, "answer": c["answer"],
             "apps": c.get("apps") or [], "release": c["release"], "item": c["item"]["id"], "want": True}
            for c in doc["cases_3995"] if (c.get("answer") or {}).get("api") == 2 and c["expect"]["bucket"] != "nowhere"
            and "pc" not in c and c["expect"].get("have_from") != "folder"]
    gone = {"vfile-app-without-its-installer", "runs-without-its-file", "runs-without-its-file-republished"}
    ok(len(feed) >= 15 and gone <= {f["id"] for f in feed},
       "the console's own check is asked about the table's rows, a program without its file among them", len(feed))
    # ...and not about a stem's other project, whose copy is not this one's (D2)
    for c in facts["cases"]:
        if "expect_shared" in c and c["answer"].get("caps"):
            e = c["expect_shared"]
            feed.append({"id": c["id"], "cat": {"items": [c["it"]], "curated": c["curated"]}, "answer": c["answer"], "apps": [],
                         "release": {"tag": "v9.9", "lane": "github", "assets": [{"name": "kstuff.elf", "size": 0, "digest": ""}]},
                         "item": c["it"]["id"], "want": bool(e["held"] or e["version_from"] == "running")})
    ok(sum(not f["want"] for f in feed) >= 5, "...and about copies that are another project's", len(feed))
    for f in feed:
        f["answer"] = dict(f["answer"], items=None)
    fns = [jsfn(ui, f) for f in LANE_FNS + ["phbConsoleSweep"]]
    ok(bool(fns[-1]), "the page has phbConsoleSweep()")
    js = (LANE_PRELUDE + "\n".join(jsvar(ui, v) for v in LANE_VARS) + "\n" + "\n".join(fns) + PICK_JS +
          "\nvar C=" + json.dumps(feed) + r""";
var REL=null; function phbUpstreamFor(){ return Promise.resolve(REL); } function phbUpsPaint(){}
(async function(){
  var OUT={};
  for(var i=0;i<C.length;i++){
    var c=C[i];
    PHB.items=[]; PHB.sig=""; PHB.sigBase=false; PHB.usig=""; PHB.open=false; PHB.onConsole=true; PHB.base=""; PHB.cat=c.cat;
    PHB.conApi=0; PHB.pcCantReach=false; PHB.platform=PROFILE.platform=c.cat.items[0].platform; PHB.deferred=[]; PHB.caps={};
    state={onConsole:true,games:c.apps.map(function(x){ return {title_id:x.title_id,installed_version:x.app_ver}; })};
    ANSWER=c.answer;
    try{
      await phbLoad(false);
      REL=PHB.items.length?await releaseFor(PHB.items[0],c.release):null;
      OUT[c.id]=(await phbConsoleSweep(false)).map(function(r){ return r.id; });
    }catch(e){ OUT[c.id]=String(e&&e.stack||e); }
  }
  console.log(JSON.stringify(OUT)); process.exit(0);
})();
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=120)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the console's own check runs clean", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads(r.stdout)
    for c in feed:
        ok(got.get(c["id"]) == ([c["item"]] if c["want"] else []),
           "the console's own check %s: %s" % ("asks about" if c["want"] else "does not ask about", c["id"]), got.get(c["id"]))


# A RUN STARTS THE PROJECT THAT WAS PRESSED (4.0.0, CONTRACT D2). GET /api/payloads/load?name=kstuff.elf starts the
# kstuff.elf of this app's own folder; while that is kstuff-lite's, no press of Kstuff-NG's tile may send it. The page's
# real phbLoad, phbActs and phbAct over the catalogue's pair (_pair_doc) and the table's d2-folder answers.
def folder_press(ui):
    facts = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "console_facts_cases.json"), encoding="utf-8"))
    cases = [c for c in facts["cases"] if "expect_shared" in c and c["answer"].get("caps")]
    # (a console that can start a copy only Payload Manager holds: its route refuses a stem two projects share)
    feed = [{"id": c["id"], "item": c["it"]["id"],
             "answer": dict(c["answer"], items=None, caps=dict(c["answer"]["caps"], load_slot=1))} for c in cases]
    fns = [jsfn(ui, f) for f in LANE_FNS + ["phbActs", "phbAct", "phbConsoleRun", "phbRunFirst", "phbFirstOf", "phbRequires", "phbCameUp", "phbDoBody", "phbPressConsole", "phbConsoleRoot", "phbConsoleCanFetch",
                                            "phbFamilyOther", "phbSlotRun", "phbFetchRun", "phbRestartCall", "phbPost", "phbSaid"]]
    js = (LANE_PRELUDE + "\n".join(jsvar(ui, v) for v in LANE_VARS) + "\n" + "\n".join(fns) +
          "\nvar CAT=" + json.dumps(_pair_doc()) + ", C=" + json.dumps(feed) + r""";
var SENT=[], real=apiAt, GOT=true;
function errText(r,d){ return d; }
function phbConsoleGet(it){ SENT.push("download "+it.id); return Promise.resolve({ok:GOT}); }
function phbInstallLocal(it){ SENT.push("install "+it.id); return Promise.resolve({ok:true}); }
(async function(){
  var OUT={};
  for(var i=0;i<C.length;i++){
    var c=C[i], it=null, r={};
    PHB.items=[]; PHB.sig=""; PHB.sigBase=false; PHB.usig=""; PHB.open=false; PHB.onConsole=true; PHB.base=""; PHB.cat=CAT;
    PHB.conApi=0; PHB.pcCantReach=false; PHB.platform=PROFILE.platform="PS5"; PHB.deferred=[]; PHB.caps={}; ANSWER=c.answer;
    try{
      apiAt=real; await phbLoad(false);
      PHB.items.forEach(function(x){ if(x.id===c.item && x.platform==="PS5") it=x; });
      r.here=it.here; r.size=it.console_size; r.runs=it.con.running===true; SENT=[];
      apiAt=function(b,u,o){ SENT.push(((o&&o.method)||"GET")+" "+u); return Promise.resolve({ok:true}); };
      r.acts=phbActs(it).map(function(a){ return a.k; });
      for(var j=0;j<r.acts.length;j++) await phbAct(it,r.acts[j],{confirmed:true,armed:true});
      r.sent=SENT; SENT=[]; GOT=false;
      for(j=0;j<r.acts.length;j++) await phbAct(it,r.acts[j],{confirmed:true,armed:true});
      r.failed=SENT; GOT=true;
    }catch(e){ r.err=String(e&&e.stack||e); }
    OUT[c.id]=r;
  }
  console.log(JSON.stringify(OUT)); process.exit(0);
})();
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=120)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the presses of a shared stem's tiles run clean", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads(r.stdout)
    for c in cases:
        g, iid = got.get(c["id"]) or {}, c["it"]["id"]
        ok(not g.get("err") and g.get("here") is c["here"] and bool(g.get("size")) is c["here"],
           "%s: the folder copy %s the tile's" % (c["id"], "is" if c["here"] else "is not"), g)
        # (the one file there is started by its stem: only its own project's tile may ask for it)
        # REWRITTEN 4.0.0: Run fetches first what the console does not hold, so the load follows the download that put this
        # project's file there - and nothing is loaded when that did not work out. One that runs is asked of the console as
        # a restart, which it refuses for a kstuff: nothing is fetched for it, nor started by that name.
        load = ["GET /api/payloads/load?name=kstuff.elf"]
        again = ["POST /api/payloads/apply?name=kstuff&stage=0&restart=1&explicit=1"]
        ok(g.get("acts") == ["run"]
           and g.get("sent") == (again if g.get("runs") else load if c["here"] else ["download " + iid] + load)
           and g.get("failed") == (again if g.get("runs") else load if c["here"] else ["download " + iid]),
           "%s: a press of its tile %s" % (c["id"], "runs it again" if g.get("runs") else "starts it" if c["here"] else
                                           "downloads it, and never starts the other project's kstuff.elf"), g)


# ...AND OVER THE COPY OF A PROJECT IT TAKES THE PLACE OF, ITS ONE PRESS IS ENOUGH (4.0.0): on a console with no PC, from the
# copy the shop itself keeps - put in the slot by a marked apply while a kstuff runs, started by the console's own load
# when none does - and an Update or a download whose release that copy IS fetches nothing.
def retired_press(ui):
    facts = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "console_facts_cases.json"), encoding="utf-8"))
    by = dict((c["id"], c) for c in facts["cases"])
    sha = next(h["sha"] for h in by["d2-ret-lite-slot-runs"]["answer"]["state"]["have"])
    run = [(i, dict(by[i]["answer"], items=None), dig) for i, dig in (
        ("d2-ret-lite-slot-runs", sha), ("d2-ret-lite-slot-not-in-the-list", sha), ("d2-ret-lite-slot-nothing-runs", sha),
        ("d2-ret-unnamed-slot", sha))] + [("newer", dict(by["d2-ret-lite-slot-runs"]["answer"], items=None), "c" * 64),
                                          ("once", dict(by["d2-ret-lite-slot-nothing-runs"]["answer"], items=None), sha)]
    fns = [jsfn(ui, f) for f in LANE_FNS + ["phbActs", "phbAct", "phbConsoleRun", "phbRunFirst", "phbFirstOf", "phbRequires", "phbCameUp", "phbDoBody", "phbPressConsole", "phbConsoleRoot", "phbConsoleCanFetch",
                                            "phbFamilyOther", "phbSlotRun", "phbFetchRun", "phbConsoleReplace", "phbConsoleGet", "phbChainPin",
                                            "phbConsoleDest", "phbSlotSaid", "phbSlotRefusal", "phbRepoTitle", "phbPartnersOf", "phbChainState"]]
    js = (LANE_PRELUDE + "\n".join(jsvar(ui, v) for v in LANE_VARS) + "\n" + "\n".join(x for x in fns if x) +
          "\nvar CAT=" + json.dumps(_catalogue_doc()) + ", C=" + json.dumps(run) + r""";
var SENT=[], real=apiAt, DIG="";
function phbUpstreamFor(){ return Promise.resolve({ok:true,tag:"v1.03",lane:"github",assets:[{name:"kstuff.elf",size:2020776,digest:"sha256:"+DIG,url:"https://x/kstuff.elf"}]}); }
function phbJobWatch(){ SENT.push("watch"); return Promise.resolve({ok:false,error:"stop"}); }
(async function(){
  var OUT={};
  for(var i=0;i<C.length;i++){
    var id=C[i][0], it=null, r={};
    PHB.items=[]; PHB.sig=""; PHB.sigBase=false; PHB.usig=""; PHB.open=false; PHB.onConsole=true; PHB.base=""; PHB.cat=CAT;
    PHB.conApi=0; PHB.pcCantReach=false; PHB.platform=PROFILE.platform="PS5"; PHB.deferred=[]; PHB.caps={}; ANSWER=C[i][1]; DIG=C[i][2];
    try{
      apiAt=real; await phbLoad(false);
      PHB.items.forEach(function(x){ if(x.id==="kstuff-ng" && x.platform==="PS5") it=x; });
      r.lite=PHB.items.some(function(x){ return x.id==="kstuff"; });
      r.ask=!!phbSlotAsk(it.con);
      apiAt=function(b,u,o){
        var mk=!!(o&&o.headers&&o.headers["X-PMS-Request"]==="1");
        SENT.push(((o&&o.method)||"GET")+(mk?" marked ":" ")+u);
        if(id==="once" && u.indexOf("/load")>0) return Promise.resolve({ok:false,error:"once-per-boot"});
        return Promise.resolve({ok:true,job_id:u.indexOf("/fetch")>0?7:0});
      };
      SENT=[]; r.run=await phbAct(it,"run",{confirmed:true,armed:true}); r.sentRun=SENT;
      SENT=[]; r.upd=await phbConsoleGet(it,null,"",null,false,"",undefined,{update:true}); r.sentUpd=SENT;
    }catch(e){ r.err=String(e&&e.stack||e); }
    OUT[id]=r;
  }
  console.log(JSON.stringify(OUT)); process.exit(0);
})();
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=120)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the presses over a retired project's copy run clean", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads(r.stdout)
    ok(all(not g.get("err") and g.get("lite") is False for g in got.values()), "...and kstuff-lite is no item of the panel",
       dict((k, g.get("err")) for k, g in got.items()))
    put = ("POST marked /api/payloads/apply?name=kstuff.elf&pm=kstuff.elf&tag=v1.03&sha=%s&by=console&stage=1&restart=0&replace_other=1" % sha)
    load = "GET /api/payloads/load?name=kstuff.elf"

    def sent(i, k):
        return (got.get(i) or {}).get(k)
    for i in ("d2-ret-lite-slot-runs", "d2-ret-lite-slot-not-in-the-list"):
        ok(sent(i, "ask") is False and sent(i, "sentRun") == [put], "%s: a Run puts the shop's own copy in the slot and starts nothing" % i,
           got.get(i))
    ok(sent("d2-ret-lite-slot-nothing-runs", "sentRun") == [load], "...with nothing running the console's own load does both",
       got.get("d2-ret-lite-slot-nothing-runs"))
    ok(sent("once", "sentRun") == [load, put], "...and where that says one was loaded in this boot, the copy is put there for the next", got.get("once"))
    for i in ("d2-ret-lite-slot-runs", "d2-ret-lite-slot-nothing-runs"):
        ok(sent(i, "sentUpd") == [put] and (sent(i, "upd") or {}).get("ok") is True,
           "%s: an Update whose release the shop's copy is downloads nothing" % i, got.get(i))
    n = sent("newer", "sentUpd") or []
    ok(len(n) == 2 and n[0].startswith("GET /api/engine/fetch?") and "&pm=kstuff.elf" in n[0] and "&apply=1&restart=0" in n[0]
       and "replace_other" not in n[0] and n[1] == "watch", "...and a newer release is fetched and put there by the console, as any update is", n)
    u = got.get("d2-ret-unnamed-slot") or {}
    ok(u.get("ask") is True and u.get("sentUpd") == [] and (u.get("upd") or {}).get("error_code") == "slot-unproven",
       "...while a copy nobody can name is asked about, and no Update goes over it", u)


CATALOGUE = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
_CAT = []


def _catalogue_doc():
    if not _CAT:
        _CAT.append(json.load(io.open(CATALOGUE, encoding="utf-8")))
    return _CAT[0]


def _catalogue():
    return _catalogue_doc().get("items") or []


def _pair_doc():
    """The shipped catalogue with kstuff-lite as a project of its own beside Kstuff-NG: listed, and nobody's
    predecessor. THE RULE FOR TWO PROJECTS THAT SHARE A SLOT is held on this pair - the shipped one's old
    member is retired, and no other stem has two."""
    doc = json.loads(json.dumps(_catalogue_doc()))
    c = doc["curated"]["payloads"]["kstuff"]
    c.pop("retired", None)
    c["title"] = "kstuff"
    row = dict((k, c[k]) for k in ("title", "platform", "section", "port", "autostart", "layer", "repo", "asset", "marker"))
    row.update(id="kstuff", curated_key="kstuff", curated=True, kind="payload", shape="elf", have=True, ours=False,
               file="kstuff.elf", path="Payloads/PS5/kstuff/kstuff.elf", size=1737080, version="1.11", version_from="file",
               identified_by="content", sha256="ab9a6cb4d3b1daf139d4d646e402b1cf569071acd64599c936d7a3a6164dc779")
    doc["items"].append(row)
    return doc


def py_stem(name):
    """The page's phbStem, the same fixpoint: lowercase, no .elf, no -ps4/-ps5, no _v1.2.3."""
    n = str(name or "").lower()
    if n.endswith((".elf", ".bin")):
        n = n[:-4]
    for _ in range(4):
        m = re.sub(r"[-_](ps4|ps5)$", "", n)
        m = re.sub(r"[-_]v?\d+(\.\d+)*[a-z0-9]*$", "", m)
        if m == n:
            break
        n = m
    return n


def _item_stem(it):
    return py_stem(it.get("file_as") or it.get("file")
                   or ((str(it.get("asset")) + ".elf") if it.get("asset") else ""))


def family_siblings(item):
    """THE CATALOGUE'S OTHER PROJECTS OF THIS PAYLOAD'S STEM (4.0.0, CONTRACT D2): the rows of the real
    web/assets/payloads-catalog.json on the item's platform whose stem is the item's and whose repo is
    another one - kstuff-lite's sibling is Kstuff-NG. The console lane's page reads a family off the
    whole catalogue, so a case run with its own row alone would never see one."""
    if (item or {}).get("kind") != "payload" or not item.get("repo"):
        return []
    plat = str(item.get("platform") or "").upper()
    stem, repo = _item_stem(item), str(item.get("repo")).lower()
    return [x for x in _catalogue()
            if x.get("kind") == "payload" and x.get("repo") and str(x.get("platform") or "").upper() == plat
            and str(x["repo"]).lower() != repo and _item_stem(x) == stem
            and not (x.get("id") == item.get("id"))]


# TWO PROJECTS IN ONE SLOT, THROUGH THE CONSOLE'S WHOLE LANE (4.0.0, CONTRACT D2 Tests 4): the pair
# of _pair_doc - and, `ret-`, the shipped catalogue, where one took the other's place - a 4.0.0 console that names each copy's project (`from`),
# and the page's own phbLoad / phbRowsFor / phbUpsBuckets. An other project's slot is never an update
# (no button in any bucket) - lite row vs NG slot, NG row vs lite slot - nor is a copy nobody can name;
# the project that IS in its slot is updated as ever.
# REWRITTEN 4.0.0: a copy of a shared stem whose project the console does not say at all (no `from`, 3.99.5's shape) was
# read as the row's own - and a press on it could only be refused. It is unproven, as one it cannot name is.
FAMILY_FNS = LANE_FNS + ["phbUpSlotSay", "phbSlotSaid"]
_A, _B, _C, _D = "a" * 64, "b" * 64, "c" * 64, "d" * 64


def _fam_answer(slot_from, slot_rv, ran_from):
    def f(row, v):
        if v is not None:
            row["from"] = v
        return row
    st = {"have": [f({"n": "kstuff.elf", "s": 1737080, "m": 1, "sha": _A, "rv": "1.11", "vf": "embedded"},
                     "EchoStretch/kstuff-lite" if slot_from is not None else None)],
          "pm": [f({"n": "kstuff", "f": "kstuff.elf", "slot": "kstuff", "layout": 2, "primary": True, "s": 2,
                    "m": 50, "sha": _B, "rv": slot_rv, "vf": "known"}, slot_from)],
          "live": ["kstuff.elf"], "live_asked": ["kstuff"], "live_x": [{"n": "kstuff", "pid": 87}],
          "autoload": ["kstuff"],
          "ran": [f({"n": "kstuff", "sha": _B, "rv": slot_rv, "now": True}, ran_from)]}
    return {"ok": True, "items": None, "api": 2, "console": "c", "shop_version": "4.0.0", "boot": 100,
            "game": "", "busy": 0, "sig": "s", "state": st}


FAMILY_CASES = (
    # id, item id, slot from, slot rv, ran from, want: bucket / why / newer / other title / slot words
    ("lite-row-ng-slot", "kstuff", "EchoStretch/kstuff-ng", "v1.00", "EchoStretch/kstuff-ng",
     {"bucket": "unsure", "why": "other-project", "newer": False, "other": "Kstuff-NG",
      "say": "phb_upd_other_project"}),
    ("ng-row-lite-slot", "kstuff-ng", "EchoStretch/kstuff-lite", "1.11", "EchoStretch/kstuff-lite",
     {"bucket": "unsure", "why": "other-project", "newer": False, "other": "kstuff",
      "say": "phb_upd_other_project"}),
    ("lite-row-unproven-slot", "kstuff", "", "", None,
     {"bucket": "unsure", "why": "slot-unproven", "newer": False, "other": "", "say": "phb_upd_slot_unproven"}),
    ("ng-row-own-slot", "kstuff-ng", "EchoStretch/kstuff-ng", "v1.00", "EchoStretch/kstuff-ng",
     {"bucket": "rows", "why": "", "newer": True, "other": None, "say": ""}),
    ("lite-row-console-names-nothing", "kstuff", None, "1.11", None,
     {"bucket": "unsure", "why": "slot-unproven", "newer": False, "other": "", "say": "phb_upd_slot_unproven"}),
    ("ret-ng-row-lite-slot", "kstuff-ng", "EchoStretch/kstuff-lite", "1.11", "EchoStretch/kstuff-lite",
     {"bucket": "rows", "why": "", "newer": True, "other": "kstuff-lite", "say": "",
      "over": {"from": "EchoStretch/kstuff-lite", "title": "kstuff-lite", "old": True, "v": "1.11"}}),
    ("ret-ng-row-own-slot", "kstuff-ng", "EchoStretch/kstuff-ng", "v1.00", "EchoStretch/kstuff-ng",
     {"bucket": "rows", "why": "", "newer": True, "other": None, "say": ""}),
    ("ret-ng-row-unproven-slot", "kstuff-ng", "", "", None,
     {"bucket": "unsure", "why": "slot-unproven", "newer": False, "other": "", "say": "phb_upd_slot_unproven"}),
)
_FAM_REL = {"EchoStretch/kstuff-lite": {"tag": "1.12", "lane": "github", "assets": [
                {"name": "kstuff.elf", "size": 1737100, "digest": "sha256:" + _C}]},
            "EchoStretch/kstuff-ng": {"tag": "v1.02", "lane": "github", "assets": [
                {"name": "kstuff.elf", "size": 2020776, "digest": "sha256:" + _D}]}}


def family_lane(ui):
    # REWRITTEN 4.0.0: kstuff-lite is no row of the catalogue any more - Kstuff-NG took its place, and its entry is
    # there to name those bytes. The rule for two standing projects is held on the pair of _pair_doc.
    pair = _pair_doc()
    by = dict(((x.get("id"), str(x.get("platform") or "").upper()), x) for x in pair["items"])
    lite, ng = by.get(("kstuff", "PS5")), by.get(("kstuff-ng", "PS5"))
    gone = ((_catalogue_doc().get("curated") or {}).get("payloads") or {}).get("kstuff") or {}
    ok(bool(lite and ng and lite.get("repo") != ng.get("repo") and gone.get("retired") == "kstuff-ng" and gone.get("repo") == lite["repo"]
            and gone.get("marker")) and not any(x.get("id") == "kstuff" or x.get("repo") == lite["repo"] for x in _catalogue()),
       "the real catalogue lists Kstuff-NG alone, and still names kstuff-lite's bytes (CONTRACT D2)")
    if not (lite and ng):
        return
    ok(family_siblings(ng) == [], "...which has no other row of its stem beside it", family_siblings(ng))
    fns = []
    for f in FAMILY_FNS:
        s = jsfn(ui, f)
        ok(bool(s), "the page has %s() for the family rows" % f)
        fns.append(s)
    vs = [jsvar(ui, v) for v in LANE_VARS]
    feed = []
    for cid, iid, sfrom, srv, rfrom, want in FAMILY_CASES:
        it, ret = lite if iid == "kstuff" else ng, cid.startswith("ret-")
        feed.append({"id": cid, "item": it, "cat": [ng] if ret else [lite, ng],
                     "curated": (_catalogue_doc() if ret else pair).get("curated"),
                     "answer": _fam_answer(sfrom, srv, rfrom), "release": _FAM_REL[it["repo"]]})
    js = (LANE_PRELUDE + "\n".join(vs) + "\n" + "\n".join(fns) + "\nvar C=" + json.dumps(feed) + r""";
var OUT={};
(async function(){
  for(var i=0;i<C.length;i++){
    var c=C[i], r={};
    try{
      PHB.items=[]; PHB.sig=""; PHB.sigBase=false; PHB.usig=""; PHB.open=false; PHB.onConsole=true;
      PHB.base=""; PHB.cat={items:c.cat, curated:c.curated}; PHB.conApi=0; PHB.pcCantReach=false; PHB.pcApi=0;
      PHB.platform="PS5"; PROFILE.platform="PS5"; state={onConsole:true,games:[]};
      ANSWER=c.answer;
      await phbLoad(false);
      var o=null; PHB.items.forEach(function(x){ if(!o && x.id===c.item.id) o=x; });
      var rels={}; rels[phbSourceKey(o)||o.repo]=c.release;
      var row=phbRowsFor([o],rels)[0]||{};
      var w=phbUpsBuckets([row],"PS5");
      r.b=w.rows.length?"rows":w.probs.length?"probs":w.unsure.length?"unsure":"nowhere";
      r.why=row.why; r.newer=row.newer; r.op=row.other_project||null; r.say=phbUpSlotSay(row,o);
      r.conOp=(o.con&&o.con.other_project)||null;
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
    ok(r.returncode == 0, "the family cases run clean through the console's lane", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads((r.stdout or "{}").strip().splitlines()[-1])
    ok(not got.get("__error"), "...and none of them throws", got.get("__error"))
    for cid, _iid, _sf, _sv, _rf, want in FAMILY_CASES:
        g = got.get(cid) or {}
        ok(not g.get("err"), "family %s runs" % cid, g.get("err"))
        ok(g.get("b") == want["bucket"] and g.get("why") == want["why"] and g.get("newer") is want["newer"],
           "family %s -> %s, why %r" % (cid, want["bucket"], want["why"]),
           "the page gives %s, why %r, newer %r" % (g.get("b"), g.get("why"), g.get("newer")))
        op = g.get("op")
        if want["other"] is None:
            ok(op is None and g.get("conOp") is None, "family %s: no other project" % cid, "%r" % op)
        else:
            ok(isinstance(op, dict) and op.get("title") == want["other"] and op == g.get("conOp"),
               "family %s: the row names the other project %r" % (cid, want["other"]), "%r / %r" % (op, g.get("conOp")))
            ok(op == want.get("over", op) and ("over" in want) == ("old" in (op or {})),
               "family %s: %s" % (cid, "it is one this row takes the place of, with its version" if "over" in want
                                  else "nobody's place is taken"), "%r" % op)
        ok(g.get("say") == want["say"], "family %s: the drawer says %r" % (cid, want["say"] or "nothing"),
           "%r" % g.get("say"))


def family_twins(ui):
    """phbFamilyOf IS payloads.family_of (4.0.0, CONTRACT D2): for every payload stem of the real
    catalogue, on each console, the page and the companion name the same family - or none - from the
    same {curated, items}. Two readings of one catalogue is how the two windows would come to
    disagree about whose copy a slot holds."""
    try:
        PY = _companion()
    except Exception as e:  # noqa: BLE001
        ok(False, "companion/payloads.py imports, so the two family readings can be compared", repr(e))
        return
    fo = getattr(PY, "family_of", None)
    ok(callable(fo), "payloads.family_of exists (CONTRACT D2)")
    if not callable(fo):
        return
    doc = _catalogue_doc()
    asks = sorted(set((str(x.get("platform") or "").upper(), _item_stem(x)) for x in _catalogue()
                      if x.get("kind") == "payload" and _item_stem(x)))
    # ...and three made-up catalogues for the rules the real one does not exercise: a row with no
    # curated entry never counts; one repo is one project however many entries name it; an entry
    # that names a platform counts only there.
    synth = [
        ("row-without-entry", {"curated": {"payloads": {"a": {"repo": "x/a", "asset": "foo"}}},
                               "items": [{"kind": "payload", "id": "b", "repo": "x/b", "asset": "foo",
                                          "platform": "PS5"}]}, "PS5", "foo"),
        ("one-repo-two-entries", {"curated": {"payloads": {"a": {"repo": "x/a", "asset": "foo"},
                                                           "a2": {"repo": "X/A", "asset": "foo"},
                                                           "c": {"repo": "x/c", "asset": "foo-ps5"}}},
                                  "items": []}, "PS5", "foo"),
        ("platform-named", {"curated": {"payloads": {"a": {"repo": "x/a", "asset": "foo", "platform": "PS4"},
                                                     "c": {"repo": "x/c", "asset": "foo"}}},
                            "items": []}, "PS5", "foo"),
    ]
    want = {}

    def said(f):
        return [dict({"repo": m["repo"], "title": m["title"]}, **({"retired": True} if m.get("retired") else {}))
                for m in f] if f else None
    for plat, stem in asks:
        f = fo(stem, plat, doc.get("curated"), doc.get("items"))
        want["%s|%s" % (plat, stem)] = said(f)
    for name, cat, plat, stem in synth:
        f = fo(stem, plat, cat.get("curated"), cat.get("items"))
        want["synth|" + name] = said(f)
    js = (jsfn(ui, "phbStem") + "\n" + jsfn(ui, "phbFamilyOf") + "\nvar CAT=" + json.dumps(doc) +
          ";\nvar A=" + json.dumps(asks) + ";\nvar SY=" + json.dumps(synth) + ";\nvar out={};\n"
          "A.forEach(function(a){ out[a[0]+'|'+a[1]]=phbFamilyOf(a[1],a[0],CAT); });\n"
          "SY.forEach(function(s){ out['synth|'+s[0]]=phbFamilyOf(s[3],s[2],s[1]); });\n"
          "console.log(JSON.stringify(out));\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "phbFamilyOf runs over the real catalogue", (r.stderr or "")[:300])
    if r.returncode:
        return
    got = json.loads(r.stdout)
    diff = sorted(k for k in want if want[k] != got.get(k))
    ok(not diff, "the page and payloads.family_of name the same family for all %d stems" % len(want),
       "; ".join("%s: page %r, PC %r" % (k, got.get(k), want[k]) for k in diff[:4]))
    fams = sorted(k for k in want if want[k] and not k.startswith("synth|"))
    ok(fams == ["PS5|kstuff"] and [(m["title"], bool(m.get("retired"))) for m in want["PS5|kstuff"]] ==
       [("kstuff-lite", True), ("Kstuff-NG", False)],
       "...and the one family in the catalogue is the PS5's kstuff: Kstuff-NG and the one it took the place of", want.get("PS5|kstuff"))
    ok(want.get("synth|row-without-entry") is None and want.get("synth|platform-named") is None
       and [m["repo"].lower() for m in want.get("synth|one-repo-two-entries") or []] == ["x/a", "x/c"],
       "...and the made-up catalogues each say what their rule says", want)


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


# THE SAME RULES ON A 4.0.0 CONSOLE'S LANE, WHERE THE ROW IS BUILT FROM THE CONSOLE'S OWN FACTS (phbRowFromCon):
# the table's `cases` rows reach phbRowsFor's other half only. Each is the table's own row, with the
# console holding the catalogue's copy and hashing it (api 2).
CON_TWINS = ("republished-nanodns-ps4-console", "gtavi-latest-tag-never-over-v130-console",
             "pswloader-stable-only-console")


def con_twins(ui):
    doc = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "update_rows_cases.json"), encoding="utf-8"))
    by = dict((c["id"], c) for c in doc["cases"])
    feed = []
    for cid in CON_TWINS:
        c = by.get(cid)
        ok(bool(c), "the shared table holds %s" % cid)
        if not c:
            continue
        it = c["item"]
        feed.append({"id": cid, "item": it, "release": c["release"], "answer": {
            "ok": True, "items": None, "api": 2, "console": "c", "shop_version": "4.0.0", "boot": 100, "game": "",
            "busy": 0, "sig": "s", "state": {"have": [{"n": it["file"], "s": it["size"], "m": 1, "sha": it["sha256"],
                                                      "rv": it["version"], "vf": "known"}]}}})
    fns = [jsfn(ui, f) for f in LANE_FNS]
    js = (LANE_PRELUDE + "\n".join(jsvar(ui, v) for v in LANE_VARS) + "\n" + "\n".join(fns) + PICK_JS +
          "\nvar C=" + json.dumps(feed) + r""";
var OUT={};
(async function(){
  for(var i=0;i<C.length;i++){
    var c=C[i], r={};
    try{
      PHB.items=[]; PHB.sig=""; PHB.sigBase=false; PHB.usig=""; PHB.open=false; PHB.onConsole=true;
      PHB.base=""; PHB.cat={items:[c.item]}; PHB.conApi=0; PHB.pcCantReach=false; PHB.pcApi=0;
      PHB.platform=c.item.platform; PROFILE.platform=c.item.platform; state={onConsole:true,games:[]};
      ANSWER=c.answer;
      await phbLoad(false);
      var o=PHB.items[0], rels={}; rels[upk(o)]=await releaseFor(o,c.release);
      var row=phbRowsFor([o],rels)[0]||{}, w=phbUpsBuckets([row],o.platform);
      r={b:w.rows.length?"rows":w.probs.length?"probs":w.unsure.length?"unsure":"nowhere",
         have:row.have, why:row.why, newer:row.newer, con:!!(o.con&&o.con.held===true)};
    }catch(e){ r.err=String(e&&e.stack||e); }
    OUT[c.id]=r;
  }
  console.log(JSON.stringify(OUT));
  process.exit(0);
})();
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the 4.0.0 console's twins run clean", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads(r.stdout)
    for c in feed:
        g, e = got.get(c["id"]) or {}, dict(by[c["id"]]["expect"], **(by[c["id"]].get("expect_400") or {}))
        ok(g.get("con") is True and g.get("b") == e["bucket"] and g.get("have") == e["have"]
           and all(g.get(k) == e[k] for k in ("why", "newer") if k in e),
           "a 4.0.0 console's own facts: %s -> %s%s" % (c["id"], e["bucket"], " (%s)" % e["why"] if e.get("why") else ""),
           "%r" % g)


def pick_list(p, lists):
    """A _release_picks row's listing, newest first, as its repo's releases.json _README builds it."""
    ls = sorted([x for x in lists.get(p["repo"]) or []
                 if not p.get("before") or str(x.get("published_at") or "") <= p["before"]],
                key=lambda x: str(x.get("published_at") or ""), reverse=True)
    if p.get("only_betas"):
        ls = [x for x in ls if x.get("prerelease")]
    beta = next((x for x in ls if x.get("prerelease")), None)
    for k in range(1, int(p.get("newer_betas") or 0) + 1):
        ls.insert(0, dict(beta, tag="%s.%d" % (beta["tag"], k), published_at="%sT23:59:%02dZ" % (beta["published_at"][:10], k)))
    return ls


def release_picks(ui):
    """WHICH FILE OF A RELEASE, AND WHICH RELEASE (4.0.0, CONTRACT Tests E 3): the owner's items' real releases
    (tools/fixtures/releases.json), through the page's own phbPickAsset and phbGhRelease - the rows
    tools/test_payloads.py runs through pick_asset / upstream_lanes, so the two lanes take one file.
      _picks          the file of one release (E7.4: orbis = PS4, prospero = PS5; never the shorter name)
      _release_picks  the release too: stable_only takes the newest that is not a pre-release, eight betas
                      deep (PSWloader), and only "page" rows are this lane's (the PC walks back, F3)."""
    doc = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "releases.json"), encoding="utf-8"))
    lists, picks = doc.get("_lists") or {}, doc.get("_picks") or []
    rels = [p for p in doc.get("_release_picks") or [] if "page" in (p.get("lanes") or [])]
    ok(len(picks) >= 30 and len(rels) >= 9, "the release tables have their rows", "%d / %d" % (len(picks), len(rels)))
    ok(any(p["item"].get("stable_only") for p in rels) and any(not p["item"].get("stable_only") for p in rels),
       "...stable_only ones and their controls")
    feed = []
    for p in picks:
        r = doc.get(p["repo"]) if p["release"] == "newest" else next(
            (x for x in lists.get(p["repo"]) or [] if x.get("tag") == p["release"]), None)
        ok(bool(r), "_picks %s: its release is in the fixture" % p["id"])
        feed.append({"item": p["item"], "rel": r or {}})
    rfeed = [{"item": dict(p["item"], repo=p["repo"]), "list": pick_list(p, lists)} for p in rels]
    ok(any(not any(not x["prerelease"] for x in f["list"][:10]) and p["want_tag"] for p, f in zip(rels, rfeed)),
       "...and one whose ten newest are all test builds while a full release exists")
    fns = [jsfn(ui, f) for f in ["phbPickAsset", "phbSourceKey"] + PICK_FNS]
    js = ("var PHB={};\nfunction t(k){ return k; }\n" + "\n".join(fns) + PICK_JS + "\nvar A=" + json.dumps(feed) +
          ", B=" + json.dumps(rfeed) + r""";
(async function(){
  var out={p:A.map(function(x){ var a=phbPickAsset(x.rel,x.item); return a?a.name:null; }), r:[]};
  for(var i=0;i<B.length;i++){
    var it=B[i].item;
    LISTS={}; LISTS[it.repo]=B[i].list.map(function(x){ return rawList(x)[0]; }); PHB.gh={}; PHB.ghLimited=0; ASKS=[];
    var rel=await phbGhRelease((it.stable_only?"stable:":"")+it.repo,true), a=(rel&&rel.ok)?phbPickAsset(rel,it):null;
    out.r.push({tag:(rel&&rel.tag)||"", asset:a?a.name:"", pre:!!(rel&&rel.prerelease), err:String((rel&&rel.error)||""),
                asks:ASKS.length, kept:!!PHB.gh[(it.stable_only?"stable:":"")+it.repo]});
  }
  console.log(JSON.stringify(out));
  process.exit(0);
})();
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the release tables run clean", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads(r.stdout)
    for p, g in zip(picks, got["p"]):
        ok(g == p["want"], "_picks %s -> %s" % (p["id"], p["want"]), "the page takes %r" % g)
    for p, f, g in zip(rels, rfeed, got["r"]):
        ok(g["tag"] == p["want_tag"] and g["asset"] == p["want_asset"],
           "_release_picks %s -> %s, %s" % (p["id"], p["want_tag"], p["want_asset"]), "the page takes %r" % g)
        # ONE QUESTION MORE, AND ONLY WHEN THE TEN HOLD NO FULL RELEASE (E1): GitHub's allowance is sixty an hour
        more = bool(p["item"].get("stable_only")) and not any(not x["prerelease"] for x in f["list"][:10])
        ok(g["asks"] == (2 if more else 1) and g["err"] == ("" if p["want_tag"] else "no stable release")
           and g["kept"] is bool(p["want_tag"]),
           "_release_picks %s: GitHub is asked %s" % (p["id"], "once more for the latest full release" if more else "once"),
           "%r" % g)


# THE BUILD THAT IS HELD (4.0.0): the cases tools/test_payloads.py puts through payloads.pick_asset, through both lanes -
# (what, the release's files, the row, the file that replaces it). The entry's own needle is auto-mv120 and dnsd.
_MV = {"kind": "payload", "platform": "PS5", "asset": "auto-mv120", "marker": "TST-MV-MARK", "identified_by": "content", "have": True, "file": "auto-std.elf"}
_DN = {"kind": "payload", "platform": "PS4", "asset": "dnsd", "marker": "TST-DNSD-MARK", "identified_by": "content", "have": True, "file": "dnsd.elf"}
_REL = ("auto-mv120.elf", "auto-std.elf", "auto-std-ps4.elf", "probe.elf")
_VER = ("auto-mv120_v0.8.elf", "auto-std_v0.8.elf")
_BOTH = ("dnsd.elf", "dnsd-ps4.elf")
_BIN = {"asset": "dbg-ng", "ext": ".bin", "platform": "PS4", "file": "dbg-ng_v1.3.4_release_2026-11-05.bin"}
SAME_BUILD = [
    ("the build that is held", _REL, _MV, "auto-std.elf"),
    ("...of a release that names its version", _VER, _MV, "auto-std_v0.8.elf"),
    ("...and held as a test build of another one", _VER, dict(_MV, file="auto-std_v0.8-rc1 (2).elf"), "auto-std_v0.8.elf"),
    ("...by a date", ("dbg-ng-mini_v1.3.5_release_2026-12-01.bin", "dbg-ng_v1.3.5_release_2026-12-01.bin"), dict(_MV, **_BIN),
     "dbg-ng_v1.3.5_release_2026-12-01.bin"),
    ("its very name before one that only differs in its version", ("auto-std_v0.8.elf", "auto-std.elf"), _MV, "auto-std.elf"),
    ("two files of that build: the entry's own", ("auto-mv120.elf", "auto-std_v0.8.elf", "auto-std_v0.9.elf"), _MV, "auto-mv120.elf"),
    ("a copy under a name of the user's: the entry's own", _REL, dict(_MV, file="my frames.elf"), "auto-mv120.elf"),
    ("a first download: the entry's own", _REL, dict(_MV, offer=True, have=False, file="", identified_by=""), "auto-mv120.elf"),
    ("a file only its folder names: the entry's own", _REL, dict(_MV, identified_by="folder"), "auto-mv120.elf"),
    ("an entry that names no marker: the entry's own", _REL, dict(_MV, marker=""), "auto-mv120.elf"),
    ("another type of file: the entry's own", _REL, dict(_MV, file="auto-std.bin"), "auto-mv120.elf"),
    ("the other console's file is none of this one's", ("auto-mv120.elf", "auto-std-ps4.elf"), dict(_MV, file="auto-std-ps4.elf"), "auto-mv120.elf"),
    ("a PS4 and a file that names no console, beside its own", _BOTH, _DN, "dnsd-ps4.elf"),
    ("...a second copy of it", _BOTH, dict(_DN, file="dnsd (1).elf"), "dnsd-ps4.elf"),
    ("...and its own", _BOTH, dict(_DN, file="dnsd-ps4.elf"), "dnsd-ps4.elf"),
    ("a PS5 holds the one that names none", _BOTH, dict(_DN, platform="PS5"), "dnsd.elf"),
]
# ...and what only the page has to tell apart: its catalogue row is the machine's it was built on.
SAME_BUILD_PAGE = [
    ("a console that holds no copy takes the entry's own", _REL, dict(_MV, have=False, con={"held": False}), "auto-mv120.elf"),
    ("one whose copy is Payload Manager's alone keeps its build", _REL, dict(_MV, have=False, con={"held": True}), "auto-std.elf"),
]


def same_build(ui):
    """An Update replaces the build that is held, by one rule on both lanes: the page's phbPickAsset and
    payloads.pick_asset on SAME_BUILD, then on every file of every payload release in the fixture held as each of its
    entries, and the two lanes' "which build is this name" on every name there is."""
    try:
        PY = _companion()
    except Exception as e:  # noqa: BLE001
        ok(False, "companion/payloads.py imports, for the build that is held", repr(e))
        return
    doc = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "releases.json"), encoding="utf-8"))
    cur = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "curated.json"), encoding="utf-8"))["payloads"]
    mv = [a["name"] for a in doc["Swordpdf/ps5-mvfg"]["assets"]]
    ok("auto-baseps5.elf" in mv and "auto-mvfg120.elf" in mv, "ps5-mvfg publishes a build per console model", mv)
    rows = SAME_BUILD + [("ps5-mvfg: the standard PS5's build stays it", mv, dict(_MV, asset="auto-mvfg120", file="auto-baseps5.elf"), "auto-baseps5.elf"),
                         ("ps5-mvfg: the Pro's stays the Pro's", mv, dict(_MV, asset="auto-mvfg120", file="auto-mvfg120.elf"), "auto-mvfg120.elf")]
    sweep, names = [], set()
    for repo, rel in sorted(doc.items()):
        if not isinstance(rel, dict) or not rel.get("assets"):
            continue
        fn = [a["name"] for a in rel["assets"]]
        names.update(fn)
        for c in cur.values():
            if str(c.get("repo") or "") == repo:
                for plat in ([c["platform"]] if c.get("platform") else ["PS4", "PS5"]):
                    sweep += [("%s held as %s" % (n, repo), fn, {"kind": "payload", "platform": plat, "asset": c.get("asset") or "", "ext": c.get("ext") or "",
                                                                "marker": "m", "identified_by": "content", "have": True, "file": n}) for n in fn]
    ok(len(sweep) > 60, "every file of every payload release is held once", len(sweep))
    names |= set("%s%s%s" % (a, b, c) for a in ("Mgr", "auto-baseps5", "x.y", "v2") for c in (".elf", ".BIN", "")
                 for b in ("", " (1)", " - Copy", " - copy (2)", "_v1.2", "-1.2.3-beta2", "_v3-RC1", " 2026-11-05", "_20261105", "-fix1", "_v1.2_release_2026.11.05", "-v", "120"))
    names = sorted(names)
    pick, kv = jsfn(ui, "phbPickAsset"), PY.known_versions
    js = (pick + "\n" + jsfn(pick, "build") + "\nvar A=" + json.dumps([{"f": fn, "it": it} for _w, fn, it, *_r in rows + SAME_BUILD_PAGE + sweep]) + ", N=" + json.dumps(names) + """;
console.log(JSON.stringify({p:A.map(function(x){ var a=phbPickAsset({assets:x.f.map(function(n){ return {name:n}; })},x.it); return a?a.name:null; }),
                            n:N.map(function(n){ return build(n); })}));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the builds run clean", (r.stderr or "")[:400])
    if r.returncode:
        return
    got = json.loads(r.stdout)
    PY.known_versions = lambda root=None: {}                    # the page has no such record of the name a project published
    try:
        pc = [(PY.pick_asset({"assets": [{"name": n} for n in fn]}, it) or {}).get("name") for _w, fn, it, *_r in rows + sweep]
        pcn = [PY._build_stem(n) for n in names]
    finally:
        PY.known_versions = kv
    page = got["p"][:len(rows)] + got["p"][len(rows) + len(SAME_BUILD_PAGE):]
    for (what, _f, _i, want), a, b in zip(rows, pc, page):
        ok(a == want and b == want, "an Update replaces the build that is held: %s" % what, "the PC takes %r, the page %r" % (a, b))
    for (what, _f, _i, want), b in zip(SAME_BUILD_PAGE, got["p"][len(rows):]):
        ok(b == want, "an Update replaces the build that is held: %s" % what, "the page takes %r" % b)
    off = [(w, a, b) for (w, _f, _i), a, b in zip(sweep, pc[len(rows):], page[len(rows):]) if a != b]
    ok(not off, "...and the two lanes take one file for each of %d held copies" % len(sweep), off[:4])
    ok(got["n"] == pcn, "...because a name is one build on both", [x for x in zip(names, pcn, got["n"]) if x[1] != x[2]][:4])


def day_rule(ui):
    """A HELD TEST BUILD AND A RELEASE, PLACED BY THEIR DAYS: phbDayRank and payloads.day_rank on every held name by every
    tag - a commit hash on a tag's end is no number of it on either lane."""
    try:
        PY = _companion()
    except Exception as e:  # noqa: BLE001
        ok(False, "companion/payloads.py imports, for the day of a test build", repr(e))
        return
    held = ["nightly-2026-12-02", "Dev_2026-01-31", "nightly", "latest", "v1.2", "nightly2026-12-02", "nightly-2026-12-02-abcdef1", ""]
    tags = ["v0.10.0", "latest", "nightly-2026-12-05", "beta-2", "build-abcdef1", "v-ABCDEF12", "v1.2.0-abcdef1", "build-1234567", "build-abcdef",
            "build-abcdef1-x", "vk-285-163", ""]
    rows = [[{"tag": t, "published": p, "pre": pre}, h] for h in held for t in tags for p in ("2026-12-20T01:00:00Z", "2026-01-30", "")
            for pre in ({}, {"nightly": "2026-11-12", "latest": "2026-12-21"})]
    js = (jsfn(ui, "phbHeldDay") + "\n" + jsfn(ui, "phbDayRank") + "\nconsole.log(JSON.stringify(" + json.dumps(rows) +
          ".map(function(x){ return phbDayRank(x[0],x[1]); })));")
    r = subprocess.run(["node", "-"], input=js, capture_output=True, text=True, encoding="utf-8", timeout=60)
    got = json.loads(r.stdout) if r.returncode == 0 else []
    pc = [PY.day_rank(rel, h) for rel, h in rows]
    ok(len(got) == len(pc) and {1, -1, None} <= set(pc), "the days run clean, and every answer is among them", (r.stderr or "")[:300])
    off = [(h, rel["tag"], a, b) for (rel, h), a, b in zip(rows, pc, got) if a != b]
    ok(not off, "a held test build is placed by its day alike on both lanes (%d pairs)" % len(rows), off[:4])


def main():
    ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    names = ["phbFromConsole", "phbRowsFor", "phbUpsBuckets", "phbStem", "phbKeptFor",
             "phbVerSame", "phbNewer", "phbMajorMinor", "phbPickAsset", "phbSourceKey", "phbAppFolder",
             "phbRebuildTag", "phbIsThatRelease", "phbHeldDay", "phbDayRank", "phbRelNewer"] + PICK_FNS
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
    family_lane(ui)
    family_twins(ui)
    kept_same_size(ui)
    con_twins(ui)
    pc_window(ui)
    console_sweep(ui)
    folder_press(ui)
    retired_press(ui)
    release_picks(ui)
    same_build(ui)
    day_rule(ui)
    print("test_update_rows: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
