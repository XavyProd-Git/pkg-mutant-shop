#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: Send from this device reads a file the way the companion does.

A phone's files cannot be read by a page - but the person holding it can PICK them, and then the
page reads what it was handed. Until 4.0.0 it read a PS5 package by its NAME: no id in the name and
it was a PS4 package, a PPSA id and it was an add-on - so a PS5 game named NAME-PPSA30552.pkg was
refused "the game this belongs to is not installed". Now the page has the companion's own
classifier (ftFromHead, the twin of companion/filetypes.py) and reads a package's header the way
companion/pkg_meta.py does (sendPkgRanges), and these checks RUN the page's real functions in node
over synthetic files (tools/fixtures/pkg_builder.py and the spec's own cases - no commercial bytes):

  A8   a PS5 package (\\x7FFIH) and a PS5 update (\\x7FLIH) are read from their header: title id,
       content id, title, version, game / update / add-on - and every package case of the spec gets
       the companion's WHOLE verdict through sendAnalyze; the one extra read [0x1000, 0x10560) is
       made only for a mount-image candidate; a package cut short is refused, never sent; the entry
       table is read for at most 4096 entries and a param file for at most 1 MiB
  B3   the page's mount list is the four real image formats; an image too small or all zero is
       refused before a byte moves (sendAll makes no upload for it, and does for a real one); an
       image whose format's magic is not proven goes as before, its warning kept in its verdict;
       .ffpfsc IS proven (43 of 43 measured on a real PS5 start with a PFS superblock): the spec's
       measured heads, at their real sizes, read with no magic warning and are planned into the
       watch folder (PFSC at 0 and another PFS version too), a zero head and a head one byte late
       are refused with the B3 sentence, and sendAll uploads the measured head and not the late one
  B4   the ELF gate: an x86-64 payload is a payload, an SCE module is a plugin, an ARM program is not
       for a PlayStation
  B6   a file of 4 GiB or more is refused for a FAT32 drive before it is sent, one byte less is not -
       in the plan, in the package's staging drive and in the drive picker, which says FAT32 and
       never picks it for a bigger backup
  B7   a game image goes where the catalogue's rom_homes says its emulator reads it; SEND_ROMS stays
       the fallback; a disc set is planned as ONE - every file of it (nested sets too, a file picked
       later too) in one folder of one installed emulator, chosen for the whole set; a file the page
       refuses, or has not read yet, never joins a set; a choice lasts until the console is known not
       to have that home; no emulator installed is said - never while a console's titles are
       unknown, nor for a BIOS with no BIOS home; a file the classifier named (image bytes under an
       .iso name) is never routed to an emulator by its name; the catalogue never holds up a plan,
       and re-plans for the console chosen when it arrives
  B8   an archive is never sent - unpack it on a PC first - and a multi-volume set is one row
  A3.11/C3  the library's line for game files in the main folder itself - none when the PC does not
       send them - and (4.0.4) no line for an archive in the games folders, however many the PC lists,
       beside that line or alone: loadLibrary keeps the list and nothing draws it
  and: sendLabel names a PS5 game / update / add-on; a picked folder is classified by its markers
  as companion/filetypes.py's classify_folder does; every `why` the classifier can give has its
  English sentence.
  A8 place / A8 retry (the Send lane, against a fake console)
       a payload a PS4 placed in its payload menu and then did not start (409 unknown-raw-payload,
       placed:true) ARRIVED: its row is done and says it was not started, with phb_not_runnable's
       sentence - never "did not arrive", never counted as a failure; a refusal that did not place
       it (placed:false) still is one. A send whose connection dropped asks /api/fs/check before
       every retry (with the part's offset): a refusal there - an image the console set aside - ends
       it at once with the console's sentence (one write, not four), and so does a newer send of the
       same file that took over (superseded); an offset_mismatch goes on from the size the check
       measured (the stat before it can be stale; -1 starts again); an image refusal read from the
       write itself is said in the page's words too; an older console is asked nothing new.

    python tools/test_send_analyze.py [--page <index.html>]
"""
# PERTURBED: ftWrapper reads a FIH's CNT pointer from 0x30 -> A8: a PS5 game package is read from its header (FIH base); A8: every package case of the spec gets the companion's whole verdict
# PERTURBED: FT.dlcTypes without 0x21 -> A8: a PS5 add-on (0x21) is an add-on
# PERTURBED: sendPkgRanges reads no param file -> A8: a PS5 game package is read from its header (FIH base); A8: every package case of the spec gets the companion's whole verdict
# PERTURBED: sendAnalyze probes every file -> A8: the extra read [0x1000, 0x10560) is made only for a mount-image candidate
# PERTURBED: ftMountImage without the zero / size check -> B3: a 4 KiB and a 1 MiB all-zero image of every format are refused; B3: sendAll uploads the real image and nothing for a refused one
# PERTURBED: MOUNT_FMTS gains iso again -> B3: the page's mount lists are the four real image formats
# PERTURBED: ftElfKind ignores e_machine -> B4: the ELF gate
# PERTURBED: sendPlan's FAT32 check ignores the size -> B6: a file of 4 GiB or more is refused for a FAT32 drive, 4 GiB - 1 byte is not
# PERTURBED: driveChoices without the FAT32 note -> B6: the drive picker says FAT32, marks it too small from 4 GiB on and never picks it for such a backup
# PERTURBED: sendCatRoms ignores the catalogue -> B7: the catalogue's rom_homes decide where a game image goes
# PERTURBED: sendSets keeps a track out of its set's folder -> B7: a disc set is planned as one; B7: a .cue and every track of it; B7: sets nest
# PERTURBED: sendVerdict never marks a package cut (m.cut=false) -> A8: a package cut short ... is refused before a byte moves
# PERTURBED: sendPkgRanges reads the whole entry table (n=count) -> A8: a package's entry table is read for at most 4096 entries
# PERTURBED: sendPkgRanges reads a whole param entry (no 1 MiB cap) -> A8: a param file is read for at most 1 MiB
# PERTURBED: driveChoices' pick without the FAT32 exclusion -> B6: the drive picker says FAT32, marks it too small from 4 GiB on and never picks it for such a backup
# PERTURBED: driveChoices' pick lets 4 GiB onto FAT32 (> 4294967296) -> B6: the drive picker says FAT32, marks it too small ...
# PERTURBED: driveChoices' tight flag lets 4 GiB onto FAT32 (> 4294967296) -> B6: the drive picker says FAT32, marks it too small ...
# PERTURBED: sendPlan's FAT32 limit at 4 GiB + 1 (> 4294967296) -> B6: a file of 4 GiB or more is refused for a FAT32 drive, 4 GiB - 1 byte is not
# PERTURBED: the package staging drive lets 4 GiB onto FAT32 (> 4294967296) -> B6: a package staged off a full internal drive goes to a drive that holds it
# PERTURBED: sendSets leaves a member the classifier left 'file' a file -> B7: a .cue and every track of it
# PERTURBED: sendSets ignores a track the classifier tied to its sheet by name -> B7: a .cue and every track of it
# PERTURBED: each file of a set picks its own home (no sendSetHomes) -> B7: a disc set is planned as one; B7: a .cue and every track of it
# PERTURBED: sendSetHomes reads only the row's own file type -> B7: a disc set is planned as one
# PERTURBED: sendSets stops at the nearest sheet (no walk to the top) -> B7: sets nest
# PERTURBED: sendSetHome changes only the row it was chosen on -> B7: a home chosen on one row of a set is the whole set's
# PERTURBED: sendPlan never uses a choice - every plan takes the automatic home ('Other folder' undone on the next plan) -> B7: a home chosen on one row of a set is the whole set's; B7: a home chosen on one console, then another console
# PERTURBED: a BIOS with no BIOS home gets send_no_emulator -> B7: a BIOS with no BIOS home takes the folder the person picks
# PERTURBED: every ask verdict goes to an emulator by its extension -> B1 ask: what the classifier named ... goes to the folder the person picks
# PERTURBED: a package whose header cannot be read goes to an emulator -> B1 ask: what the classifier named ...
# PERTURBED: text named .bin goes to an emulator -> B1 ask: what the classifier named ...
# PERTURBED: sendInfo waits for the catalogue in its Promise.all -> B7: the catalogue never holds up a plan
# PERTURBED: the catalogue's arrival does not re-plan -> B7: the catalogue never holds up a plan
# PERTURBED: a catalogue that arrives first re-plans before the console answered -> B7: a catalogue that arrives before the console has answered plans nothing on its own
# PERTURBED: ftMountImage refuses an unproven format's mismatch -> B3: an image whose format's magic is not proven goes to the watch folder as before
# PERTURBED: sendGroupVolumes groups nothing -> B8: an archive is refused and a multi-volume set is one row
# REWRITTEN 4.0.4 (CONTRACT C3): the archive line is gone ("unpack them on a PC first" asked for a job the app is there to
#   spare people); the misplaced-file line is as it was. The case below was "A3.11/B8: the library's archive and misplaced-file lines".
# PERTURBED: libNotesHtml drops the misplaced line -> A3.11: the library's misplaced-file line; C3: no line for an archive (one line, not none)
# PERTURBED: libNotesHtml with 4.0.3's archive span back -> C3: no line for an archive - not beside the misplaced line and not alone
# PERTURBED: loadLibrary's empty-library line with state.libArchives.length|| back -> C3: loadLibrary keeps both lists, the source bar draws the misplaced line
# PERTURBED: loadLibrary without state.libArchives -> C3: loadLibrary keeps both lists, the source bar draws the misplaced line
# PERTURBED: sendLabel names a PS5 package with the PS4 words -> sendLabel: a PS5 game / update / add-on by name
# PERTURBED: sendFolderKind ignores param.sfo -> folders: a picked folder is classified by its markers as classify_folder does
# PERTURBED: sendPlan sends a PS4 dump to a PS4 as a plain folder -> folders: a PS4 game dump is refused for a PS4, mounted on a PS5
# PERTURBED: the en dictionary loses send_sidecar_kept -> i18n: every why the classifier can give has its sentence
# PERTURBED: sendSetHomes offers emulators that are not installed -> B7: a disc set whose emulator is not installed is offered no home
# PERTURBED: sendSetHomes ranks by catalogue order only (not by how many of the set's types) -> B7: a .cue and every track of it; B7: sets nest
# PERTURBED: sendPlan keeps a chosen home the console is known not to have -> B7: a home chosen on one console, then another console
# PERTURBED: sendPlan drops a choice to an empty home, not to the automatic one (homeOwn kept) -> B7: a home chosen on one console, then another console
# PERTURBED: sendPlan drops a choice while the console's titles are unknown -> B7: a home chosen on one console, then another console
# PERTURBED: sendPlan drops 'Other folder' because no home has its name -> B7: a home chosen on one row of a set is the whole set's; B7: a home chosen on one console, then another console
# PERTURBED: sendPlan keeps an automatic home while it is still offered (not worked out again) -> B7: a track planned on its own, then its sheet picked; B7: a home chosen on one console, then another console
# PERTURBED: send_no_emulator said while the console's titles are unknown -> B7: a console chosen that has not answered yet; B7: a home chosen on one console, then another console
# PERTURBED: sendSetHomes does not adopt a home chosen on another row of the set -> B7: a file of the set picked after the set's home was chosen; B7: two discs given different homes
# PERTURBED: sendSetHomes adopts only for a row without a choice of its own -> B7: two discs given different homes
# PERTURBED: sendSets ties a file the page refuses into a set -> B7: a file the page refuses never joins a set; B7: a set formed while picked files are still being read
# PERTURBED: sendSets ties a file whose bytes are not read yet -> B7: a set formed while picked files are still being read
# PERTURBED: sendSets lets a later sheet re-tie a track already tied -> B7: a sheet that lists a track beats the sheet the track's name resembles
# PERTURBED: the catalogue re-plans for the console whose request asked for it, not the one chosen -> B7: the catalogue re-plans for the console chosen when it arrives
# PERTURBED: the catalogue re-plans only when the console that asked is the one chosen -> B7: the catalogue re-plans for the console chosen when it arrives
# The Send lane's place answer and upload retry, and the needs twin, each on a copy of the page:
# PERTURBED: ftPkgNeeds keeps a version with a space in it -> A8: every package case of the spec gets the companion's whole verdict
# PERTURBED: ftPkgNeeds names any title id again -> A8: every package case of the spec gets the companion's whole verdict
# PERTURBED: ftPkgNeeds leaves out only a version with a space (a tab or a line end kept) -> A8: every package case of the spec gets the companion's whole verdict
# PERTURBED: the place answer's placed:true read as a failure again -> A8 place: a payload the PS4 placed and did not start; A8 place: placed and not started with a reason this page has no sentence for
# PERTURBED: the placed line ignores the page's sentence for the console's key -> A8 place: a payload the PS4 placed and did not start
# PERTURBED: the placed line says a key the page lacks by its name -> A8 place: placed and not started with a reason this page has no sentence for
# PERTURBED: the en dictionary loses phb_not_runnable -> A8 place: a payload the PS4 placed and did not start
# PERTURBED: sendUpload retries without asking /api/fs/check -> A8 retry: an image the console refused while it arrived; A8 retry: the same refusal without the page's key; A8 retry: a drive that filled while the try broke; A8 retry: a check that finds nothing wrong; A8 retry: a newer send of the same file took over
# PERTURBED: a retry stops at any refusal of the check (offset_mismatch too) -> A8 retry: a check that measured the part; A8 retry: a check that finds no part
# PERTURBED: the retry's check is asked without the part's offset -> A8 retry: a check that finds nothing wrong
# PERTURBED: sendPreCheck forgets the offset it is handed -> A8 retry: a check that finds nothing wrong
# PERTURBED: sendWhy says the console's English detail for an image it refused -> A8 retry: an image the console refused while it arrived; A8 retry: an image the console refused and this browser read from the write itself
# PERTURBED: sendPreCheck drops the console's key and format -> A8 retry: an image the console refused while it arrived
# PERTURBED: a superseded check answer is retried like any busy one -> A8 retry: a newer send of the same file took over
# PERTURBED: sendUploadOnce drops the console's key and format -> A8 retry: an image the console refused and this browser read from the write itself
# PERTURBED: the retry goes on from the stale stat after the check's offset_mismatch -> A8 retry: a check that measured the part; A8 retry: a check that finds no part
# PERTURBED: sendPreCheck drops the size the check measured -> A8 retry: a check that measured the part; A8 retry: a check that finds no part
# PERTURBED: the part the check measured is taken whatever its size (none, or the whole file) -> A8 retry: a check that finds no part
# .ffpfsc is proven (43 of 43 measured on a real PS5 start with a PFS superblock), each on a copy of the page:
# PERTURBED: FT.magicProven loses .ffpfsc -> B3: a .ffpfsc as big as a real one whose head is zero, or whose PFS magic is one byte late, is refused with the B3 sentence; B3: sendAll uploads the measured .ffpfsc head and nothing for the same head one byte late
# PERTURBED: ftPfscOk reads the PFS magic at 0, not 8 -> B3: a .ffpfsc head measured on a real PS5 reads as PROVEN on the page; B3: sendAll uploads the measured .ffpfsc head and nothing for the same head one byte late
# PERTURBED: ftPfscOk no longer takes PFSC at 0 -> B3: a .ffpfsc head measured on a real PS5 reads as PROVEN on the page
# PERTURBED: ftImageMagicOk reads 4 bytes of a .ffpfsc again -> B3: a .ffpfsc head measured on a real PS5 reads as PROVEN on the page; B3: sendAll uploads the measured .ffpfsc head and nothing for the same head one byte late
# The page's classifier is also run by tools/test_filetypes.py over every spec case tagged "js"
# (192 file cases); these went red THERE (its js lane), each on a copy of the page:
# PERTURBED: [test_filetypes js lane] ftElfKind ignores e_machine -> js: elf-arm64
# PERTURBED: [test_filetypes js lane] ftMountImage without the zero / size check -> js: zero-4k-ffpfsc-unproven; js: zero-1m-exfat; js: small-ffpkg (REWRITTEN 4.0.0: H32 measured 43/43 PFS superblocks - re-run: zero-4k-ffpfsc is refused by .ffpfsc's proven magic too)
# PERTURBED: [test_filetypes js lane] ftLooksText calls a character cut at the end not text -> js: bin-text-cut-char; js: html-cut-char-as-ffpkg
# PERTURBED: [test_filetypes js lane] ftUtf8Bad takes any bad byte for a cut character -> js: bin-high-bytes
# PERTURBED: [test_filetypes js lane] ftIsCheatJson reads one byte less -> js: cheat-json-bom-key-at-4k
# PERTURBED: [test_filetypes js lane] ftSplitPart without the _sc sibling -> js: split-no-sc
# PERTURBED: [test_filetypes js lane] ftTxtOther gives a .cfg the notes sentence -> js: txt-cfg
# PERTURBED: [test_filetypes js lane] a FIH header past the slices is always retail -> js: fih-base; js: fih-truncated
# PERTURBED: [test_filetypes js lane] a CNT package's truncation is not read -> js: cnt-truncated
# PERTURBED: [test_filetypes js lane] PFS version 1 is called a PS5 image -> js: pfs-ps4
# PERTURBED: [test_filetypes js lane] the set names beat the bytes -> js: elf-bin-beside-cue; js: elf-named-sdimg
# PERTURBED: [test_filetypes js lane] the text sniff takes [section] for a JSON array -> js: smp-config-v2; js: ini-other
import io
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))
sys.path.insert(0, os.path.join(HERE, "fixtures"))
sys.path.insert(0, HERE)

import filetypes  # noqa: E402
import pkg_builder as PB  # noqa: E402
import i18n_report  # noqa: E402

PAGE = os.path.join(ROOT, "web", "index.html")
CASES = os.path.join(ROOT, "tools", "fixtures", "filetype_cases.json")

_fails = []
_n = [0]


def ok(cond, what, why=""):
    _n[0] += 1
    if not cond:
        _fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:900]) if why else ""))
    return bool(cond)


# --------------------------------------------------------------------------------------------- #
# The page's definitions                                                                          #
# --------------------------------------------------------------------------------------------- #
def _match_close(src, j):
    d = 0
    for k in range(j, len(src)):
        ch = src[k]
        if ch in "{[":
            d += 1
        elif ch in "}]":
            d -= 1
            if d == 0:
                return k
    return -1


def page_defs(src):
    """{name: (position, text)} for every top-level `function name(` and `var name=` of the page."""
    defs = {}
    for m in re.finditer(r"(?m)^function\s+([A-Za-z_$][\w$]*)\s*\(", src):
        j = src.find("{", m.end())
        k = _match_close(src, j) if j >= 0 else -1
        if k > 0:
            defs.setdefault(m.group(1), (m.start(), src[m.start():k + 1]))
    for m in re.finditer(r"(?m)^var\s+([A-Za-z_$][\w$]*)\s*=\s*", src):
        j = m.end()
        if j < len(src) and src[j] in "{[":
            k = _match_close(src, j)
            if k > 0:
                end = src.find(";", k)
                text = src[m.start():(end + 1 if 0 <= end <= k + 2 else k + 1)]
                defs.setdefault(m.group(1), (m.start(), text if text.endswith(";") else text + ";"))
        else:
            end = src.find(";\n", j)
            if end > 0:
                defs.setdefault(m.group(1), (m.start(), src[m.start():end + 1]))
    return defs


# Everything these checks run, from the page itself.
ENTRIES = ["ftFromHead", "sendAnalyze", "sendPlan", "sendPlanAll", "sendLabel", "sendSets",
           "sendGroupVolumes", "sendFolderKind", "sendFolderFacts", "sendCatRoms", "sendAll",
           "sendPending", "libNotesHtml", "driveChoices", "ps5Destinations", "MOUNT_FMTS",
           "SEND_BACKUP", "SEND_ROMS", "SEND_ROMS_EXT", "FT", "ftSfo", "ftParamJson", "sendInfo",
           "sendSetHome", "sendUpload", "sendWhy", "sendCon"]
# ...and what they reach that is stubbed below instead (the DOM, the network, the translations).
STUBS = {"t", "tsub", "sendPaint", "sendSet", "renderQueue", "pollQueue", "toast", "api", "apiAt",
         "errText", "el", "$", "ico", "sendWake", "state", "SEND", "PHB", "API", "I18N", "pmsLang",
         "backupDriveOf", "installedDriveOn", "consolePlat", "consoleDevices", "gb", "PS5_DESTS",
         "PS4_DESTS", "updOnly", "driveIdOf", "phbStem"}


def closure(src, entries, stubs, cap=260):
    defs = page_defs(src)
    missing = [e for e in entries if e not in defs]
    if missing:
        return None, "the page has no %s" % ", ".join(missing)
    want, todo = set(entries), list(entries)
    while todo:
        name = todo.pop()
        for tok in set(re.findall(r"[A-Za-z_$][\w$]*", defs[name][1])):
            if tok in defs and tok not in want and tok not in stubs:
                want.add(tok)
                todo.append(tok)
        if len(want) > cap:
            return None, "the Send functions reach more than %d definitions" % cap
    return "\n".join(defs[n][1] for n in sorted(want, key=lambda n: defs[n][0])), ""


def english(src):
    block = i18n_report.dict_block(src)
    return i18n_report._values(block[block.find("en:{"):])


HARNESS = r"""
var I18N_EN = __EN__;
function t(k){ return Object.prototype.hasOwnProperty.call(I18N_EN,k) ? I18N_EN[k] : k; }
function tsub(k,v){ var s=t(k),p; for(p in v){ if(v.hasOwnProperty(p)) s=s.split("{"+p+"}").join(String(v[p]==null?"":v[p])); } return s; }
function gb(n){ return (Number(n)/1e9).toFixed(1)+" GB"; }
function sendPaint(){} function sendSet(it,st,pct,msg){ it.st=st; if(msg!=null) it.msg=msg; }
function renderQueue(){} function pollQueue(){} function toast(){} function sendWake(){}
function errText(r,d){ return (r&&(r.error||r.message))||d; }
function el(){ return {}; } function $(){ return null; } function ico(n){ return "<i:"+n+">"; }
function backupDriveOf(){ return ""; } function installedDriveOn(){ return ""; } function consolePlat(c){ return c==="ps4"?"ps4":"ps5"; }
function consoleDevices(cid){ return (state.devices&&state.devices[cid])||[]; }
function updOnly(){ return false; } function driveIdOf(){ return "internal"; } function phbStem(n){ return String(n).toLowerCase(); }
var PS5_DESTS=[{id:"internal",label:"Internal"},{id:"ext1",label:"Extended"},{id:"usb0",label:"USB0"}];
var PS4_DESTS=[{id:"internal",label:"Internal"},{id:"usb0",label:"USB0"}];
var API="", PHB, CATALOGUE=null, NET=[];
function apiAt(base,path){ return CATALOGUE ? Promise.resolve({items:CATALOGUE}) : Promise.reject(new Error("none")); }
function api(){ return Promise.resolve({ok:true}); }
var state={consoles:[{id:"ps5",ip:"10.9.9.5",platform:"PS5"},{id:"ps4",ip:"10.9.9.4",platform:"PS4"}],
           queue:[],onConsole:false,devices:{}};
var SEND={files:[],cid:"ps5",drive:"",folder:"/data/pkg-mutant-shop/uploads",info:{},seq:0,run:false};

/* A picked file, backed by sparse runs - a 5 GiB package costs nothing. Every read is logged. */
var READS=[];
function hexb(h){ var a=[],i; for(i=0;i<h.length;i+=2) a.push(parseInt(h.substr(i,2),16)); return a; }
function FakeFile(name,size,runs){ this.name=name; this.size=size;
  this.runs=(runs||[]).map(function(r){ return [r[0],hexb(r[1])]; }); }
FakeFile.prototype.slice=function(a,b){ return {file:this,a:a,b:Math.min(b,this.size)}; };
function bytesOf(file,a,b){ var n=Math.max(0,b-a), out=new Uint8Array(n), i, j;
  for(i=0;i<file.runs.length;i++){ var o=file.runs[i][0], h=file.runs[i][1];
    for(j=Math.max(0,a-o);j<h.length&&o+j<b;j++) out[o+j-a]=h[j]; }
  return out; }
var window={FileReader:function(){ var self=this;
  this.readAsArrayBuffer=function(blob){ READS.push([blob.file.name,blob.a,blob.b-blob.a]);
    var u=bytesOf(blob.file,blob.a,blob.b); self.result=u.buffer;
    Promise.resolve().then(function(){ self.onload(); }); }; }};
var navigator={};

/* The network, recorded: every request a check makes. */
function XMLHttpRequest(){ this.upload={}; this.status=200; this.responseText="{}"; }
XMLHttpRequest.prototype.open=function(m,u){ this.m=m; this.u=u; NET.push(m+" "+u); };
XMLHttpRequest.prototype.setRequestHeader=function(){};
XMLHttpRequest.prototype.abort=function(){};
XMLHttpRequest.prototype.send=function(){ var x=this;
  if(/\/api\/installed/.test(x.u)) x.responseText=JSON.stringify({installed:["PPSA90001"]});
  else x.responseText=JSON.stringify({ok:true});
  Promise.resolve().then(function(){ if(x.onload) x.onload(); }); };

function pick(name,size,runs,siblings){
  var it={id:++SEND.seq,f:new FakeFile(name,size,runs),name:name,rel:"",size:size,kind:"file",act:"",st:"",pct:0,msg:"",meta:{}};
  (siblings||[]).forEach(function(s){ SEND.files.push({id:++SEND.seq,f:null,name:s,rel:"",size:0,kind:"file",meta:{},read:true}); });
  SEND.files.push(it);
  return it;
}
function view(it){ return {kind:it.kind,meta:it.meta,why:it.why||"",ft:it.ft||null,err:it.err||"",note:it.note||"",
                           dest:it.dest||"",go:it.go||"",homes:(it.homes||[]).map(function(h){ return h.dir; })}; }
function info(cid,o){ SEND.info[cid]=o; }
__BODY__
var OUT={};
function done(){ process.stdout.write(JSON.stringify(OUT)); }
__SCRIPT__
"""


def run_node(body, english_d, script):
    js = (HARNESS.replace("__EN__", json.dumps(english_d))
          .replace("__BODY__", body).replace("__SCRIPT__", script))
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    try:
        f.write(js)
        f.close()
        r = subprocess.run(["node", f.name], capture_output=True, encoding="utf-8", errors="replace",
                           timeout=180)
    finally:
        os.unlink(f.name)
    if r.returncode != 0:
        return None, "node failed: %s" % (r.stderr or "")[:1500]
    try:
        return json.loads(r.stdout), ""
    except ValueError:
        return None, "node printed no answer: %s" % (r.stdout or "")[:400]


# --------------------------------------------------------------------------------------------- #
# Files                                                                                           #
# --------------------------------------------------------------------------------------------- #
def runs_of(data):
    return PB.to_runs(bytes(data))


class Sparse(object):
    def __init__(self, size, runs):
        self.size = size
        self.runs = sorted((int(o), bytes.fromhex(h)) for o, h in runs)

    def read(self, off, n):
        if off < 0 or n <= 0 or off >= self.size:
            return b""
        n = min(n, self.size - off)
        buf = bytearray(n)
        for ro, rb in self.runs:
            a, b = max(off, ro), min(off + n, ro + len(rb))
            if a < b:
                buf[a - off:b - off] = rb[a - ro:b - ro]
        return bytes(buf)


def py_verdict(name, size, runs, siblings=(), **kw):
    return filetypes.classify(name, size, Sparse(size, runs).read, list(siblings), **kw)


def elf(e_type, machine=0x3E, cls=2):
    h = bytearray(0x40)
    h[0:4] = b"\x7fELF"
    h[4] = cls
    h[5] = 1
    h[0x10:0x12] = e_type.to_bytes(2, "little")
    h[0x12:0x14] = machine.to_bytes(2, "little")
    return bytes(h) + bytes(0x1000)


VERDICT_KEYS = ("kind", "platform", "action", "dest", "facts", "needs", "warns", "confidence", "why")


def same_verdict(js, py):
    bad = []
    if not isinstance(js, dict):
        return ["no verdict"]
    for k in VERDICT_KEYS:
        a, b = js.get(k), py.get(k)
        if k in ("needs", "warns"):
            a, b = sorted(a or []), sorted(b or [])
        if a != b:
            bad.append("%s %r, the companion %r" % (k, a, b))
    return bad


# --------------------------------------------------------------------------------------------- #
# A8: the Send lane's place answer and its upload retry, against a fake console                   #
# --------------------------------------------------------------------------------------------- #
# The PS4's answer when it placed a raw payload in its payload menu and did not start it
# (server_ps4.c p4_send_run_refused, P4_RUN_CTX_PLACED) - its own words kept apart from the page's.
PS4_PLACED_NOT_RUN = {"ok": False, "error": "unknown-raw-payload", "why": "phb_not_runnable", "placed": True,
                      "detail": "CONSOLE: in the payload menu, not started", "message": "CONSOLE: in the payload menu, not started"}
# The PS5's answer for an image it refused while the body was still arriving - from /api/fs/check, or
# from /api/fs/write itself when the browser could read it (server.c upload_image_refusal_json).
PS5_IMAGE_REFUSED = {"ok": False, "error": "image_bad_magic", "why": "send_image_bad_magic", "format": ".ffpfsc",
                     "quarantined": True, "detail": "CONSOLE: This file is not a .ffpfsc image"}

SCRIPT_LANE = r"""
var RAW=__RAW__, PLACED=__PLACED__, REFUSED=__REFUSED__;
/* the waits between tries are cut to nothing: what is measured is the order of the requests */
var _st=setTimeout; setTimeout=function(f,ms){ return _st(f,(ms>=1000)?0:ms); };
/* a fake console: route(method, url) -> {status, body} | {net:true} | null ({ok:true}) */
function routeXhr(route){ XMLHttpRequest.prototype.send=function(){ var x=this, r=route(x.m,x.u)||{status:200,body:{ok:true}};
  Promise.resolve().then(function(){
    if(r.net){ if(x.onerror) x.onerror(); return; }
    x.status=r.status||200; x.responseText=JSON.stringify(r.body); if(x.onload) x.onload(); }); }; }
function only(re){ return NET.filter(function(n){ return re.test(n); }); }
var ch=Promise.resolve();
/* (a) a raw .bin sent to a PS4 to be placed and started */
OUT.place={};
function placeRun(answer){
  SEND.files=[]; NET=[]; SEND.cid="ps4"; SEND.run=true; SEND.stop=false;
  info("ps4",{ok:true,ver:"4.0.0",hb:"/data/h",hbRoot:"",devs:[{id:"internal",free:9e11}],lib:{},drop:"",at:Date.now()});
  var it=pick("mystery.bin",RAW.size,RAW.runs), toasts=[], keepToast=toast;
  return sendAnalyze(it).then(function(){
    it.read=true;
    routeXhr(function(m,u){ return /\/api\/payloads\/place/.test(u)?answer:null; });
    toast=function(m,k){ toasts.push([m,k]); };
    return new Promise(function(ok){ sendAll(); var n=0; (function wait(){ if(!SEND.busy||n++>400) ok(); else _st(wait,5); })(); });
  }).then(function(){ toast=keepToast;
    return {st:it.st,msg:it.msg,kind:it.kind,dest:it.dest,toasts:toasts,place:only(/\/api\/payloads\/place/).length}; });
}
ch=ch.then(function(){ return placeRun({status:409,body:PLACED}).then(function(r){ OUT.place.notRun=r; }); });
ch=ch.then(function(){ var p=JSON.parse(JSON.stringify(PLACED)); p.why="no_such_key_in_this_page";
  return placeRun({status:409,body:p}).then(function(r){ OUT.place.noKey=r; }); });
ch=ch.then(function(){ return placeRun({status:200,body:{ok:true,ran:true,path:"/data/payloads/mystery.bin"}}).then(function(r){ OUT.place.ran=r; }); });
ch=ch.then(function(){ return placeRun({status:400,body:{ok:false,error:"elf_not_payload",why:"send_elf_not_payload",placed:false,
  detail:"CONSOLE: not put in the payload menu",message:"CONSOLE: not put in the payload menu"}}).then(function(r){ OUT.place.refused=r; }); });
/* (b) an upload whose connection dropped, retried */
OUT.up={};
function upRun(ver,route){
  SEND.files=[]; NET=[]; SEND.cid="ps5"; SEND.stop=false;
  info("ps5",{ok:true,ver:ver,hb:"/data/h",hbRoot:"/mnt/ext1/homebrew",devs:[{id:"ext1",free:9e11}],lib:{},drop:"",at:Date.now()});
  var size=67108864, it={id:++SEND.seq,f:new FakeFile("big.ffpfsc",size,[[0,"50465343"]]),name:"big.ffpfsc",size:size,kind:"backup",meta:{},pct:0};
  routeXhr(route);
  return sendUpload(sendCon(),"/mnt/ext1/homebrew/big.ffpfsc",it).then(function(r){
    return {ok:!!r.ok,code:r.code||"",why:sendWhy(r),writes:only(/\/api\/fs\/write/),checks:only(/\/api\/fs\/check/),net:NET.slice()}; });
}
function counter(){ var n=0; return function(){ return ++n; }; }
/* the console refused the image while it arrived: the browser saw only a dropped connection */
ch=ch.then(function(){ return upRun("4.0.0",function(m,u){
    if(/\/api\/fs\/write/.test(u)) return {net:true};
    if(/\/api\/fs\/stat/.test(u)) return {status:200,body:{ok:true,exists:false}};
    if(/\/api\/fs\/check/.test(u)) return {status:422,body:REFUSED};
    return null; }).then(function(r){ OUT.up.refused=r; }); });
/* ...and its answer without the page's key: the console's own sentence */
ch=ch.then(function(){ var b=JSON.parse(JSON.stringify(REFUSED)); delete b.why;
  return upRun("4.0.0",function(m,u){
    if(/\/api\/fs\/write/.test(u)) return {net:true};
    if(/\/api\/fs\/check/.test(u)) return {status:422,body:b};
    return null; }).then(function(r){ OUT.up.noKey=r; }); });
/* a drive that filled while the try broke: a refusal no retry outlasts */
ch=ch.then(function(){ return upRun("4.0.0",function(m,u){
    if(/\/api\/fs\/write/.test(u)) return {net:true};
    if(/\/api\/fs\/check/.test(u)) return {status:507,body:{ok:false,error:"no_space",detail:"CONSOLE: full"}};
    return null; }).then(function(r){ OUT.up.full=r; }); });
/* the check finds nothing wrong: the retries go on from the part's end, each asked first */
ch=ch.then(function(){ var w=counter(); return upRun("4.0.0",function(m,u){
    if(/\/api\/fs\/write/.test(u)) return w()<3?{net:true}:{status:200,body:{ok:true}};
    if(/\/api\/fs\/stat/.test(u)) return {status:200,body:{ok:true,exists:true,size:1048576}};
    return null; }).then(function(r){ OUT.up.resumed=r; }); });
/* A CONSOLE AS IT IS: the stale try's last write lands after the stat, so the part is longer than
   the stat said. The marked check measures it (409 offset_mismatch with the true size), and a write
   from any other offset is refused before its body, as the console's own write refuses it. */
/* part: where a write may go on from (-1: none, so only from the start); told: the size the check
   reports, when that is not `part` (a part as long as the whole file, which only a fresh write from
   the start replaces) */
function partAt(part,told){ var w=counter(); if(told===undefined) told=part; return function(m,u){
  var off=+((/[?&]offset=(\d+)/.exec(u)||[])[1]||0);
  if(/\/api\/fs\/write/.test(u)){ if(w()===1) return {net:true};
    return off===(part>0?part:0)?{status:200,body:{ok:true}}:{status:409,body:{ok:false,error:"offset_mismatch",have:told}}; }
  if(/\/api\/fs\/stat/.test(u)) return {status:200,body:{ok:true,exists:true,size:2097152}};
  if(/\/api\/fs\/check/.test(u)) return off===part?{status:200,body:{ok:true}}:{status:409,body:{ok:false,error:"offset_mismatch",have:told}};
  return null; }; }
ch=ch.then(function(){ return upRun("4.0.0",partAt(3145728)).then(function(r){ OUT.up.measured=r; }); });
/* ...and the part gone meanwhile (have -1): the next write starts again, from the first byte */
ch=ch.then(function(){ return upRun("4.0.0",partAt(-1)).then(function(r){ OUT.up.noPart=r; }); });
/* ...or a part as long as the whole file: sent again from the start, never from its end */
ch=ch.then(function(){ return upRun("4.0.0",partAt(0,67108864)).then(function(r){ OUT.up.wholePart=r; }); });
/* a newer send of this same file took over while this one was down: busy, superseded - it is final */
ch=ch.then(function(){ return upRun("4.0.0",function(m,u){
    if(/\/api\/fs\/write/.test(u)) return {net:true};
    if(/\/api\/fs\/check/.test(u)) return {status:409,body:{ok:false,error:"busy",superseded:true,have:0,
      detail:"CONSOLE: a newer send took over"}};
    return null; }).then(function(r){ OUT.up.superseded=r; }); });
/* the console refused the image and this browser READ that answer from the write itself (the
   console drained the body): no check is asked again, and the console's key says it */
ch=ch.then(function(){ return upRun("4.0.0",function(m,u){
    if(/\/api\/fs\/write/.test(u)) return {status:422,body:REFUSED};
    return null; }).then(function(r){ OUT.up.writeRefused=r; }); });
/* an older console: no check, four tries, as before */
ch=ch.then(function(){ return upRun("3.99.3",function(m,u){
    return /\/api\/fs\/write/.test(u)?{net:true}:null; }).then(function(r){ OUT.up.older=r; }); });
ch.then(done,function(e){ OUT.error=String(e&&e.stack||e); done(); });
"""


def check_send_lane(src, en):
    """A8 place / A8 retry: the place answer and the upload retry, run in node against a fake console -
    with the page's own errText and its two tables (the sentence a console's answer becomes), declared
    after the stub so they replace it."""
    body, why = closure(src, ENTRIES, STUBS)
    defs = page_defs(src)
    own = [n for n in ("ERR_CODE_KEY", "ERR_KEY", "errText") if n in defs]
    if not ok(body is not None and len(own) == 3, "A8 Send: the page has the Send lane and errText", why or own):
        return
    body = body + "\n" + "\n".join(defs[n][1] for n in own)
    raw = bytes.fromhex("8fe3a1b2000102ff") * 512           # a raw .bin under 8 MiB: bin_payload / place
    script = (SCRIPT_LANE.replace("__RAW__", json.dumps({"size": len(raw), "runs": runs_of(raw)}))
              .replace("__PLACED__", json.dumps(PS4_PLACED_NOT_RUN))
              .replace("__REFUSED__", json.dumps(PS5_IMAGE_REFUSED)))
    out, why = run_node(body, en, script)
    if not ok(out is not None and "error" not in out, "A8 Send: the Send lane runs against a fake console in node",
              why or (out or {}).get("error")):
        return
    pl = out["place"]
    nr = pl.get("notRun") or {}
    said = en.get("snd_done_not_run", "?").replace("{why}", en.get("phb_not_runnable", "?"))
    all_sent = en.get("snd_all_done", "?")
    ok(nr.get("kind") == "payload" and nr.get("dest") == "/data/payloads/mystery.bin" and nr.get("place") == 1
       and nr.get("st") == "done" and nr.get("msg") == said and "phb_not_runnable" in en
       and nr.get("toasts") == [[all_sent, "ok"]],
       "A8 place: a payload the PS4 placed and did not start (409 unknown-raw-payload, placed:true) arrived - "
       "its row is done and says it was not started, with phb_not_runnable's sentence; nothing failed", repr(nr))
    nk = pl.get("noKey") or {}
    ok(nk.get("st") == "done" and nk.get("msg") == en.get("snd_done_not_run", "?").replace(
        "{why}", PS4_PLACED_NOT_RUN["message"]),
       "A8 place: placed and not started with a reason this page has no sentence for - the console's own words",
       repr(nk))
    rn, rf = pl.get("ran") or {}, pl.get("refused") or {}
    failed = en.get("snd_failed", "?")
    ok(rn.get("st") == "done" and rn.get("msg") == en.get("snd_done_ran")
       and rf.get("st") == "err" and rf.get("msg") == failed.replace("{why}", "CONSOLE: not put in the payload menu")
       and rf.get("toasts") == [[en.get("snd_some_failed", "?").replace("{n}", "1"), "err"]],
       "A8 place: a payload placed and started says so; one the console did not place (placed:false) did not "
       "arrive and is counted", "%r | %r" % (rn, rf))
    up = out["up"]
    r1 = up.get("refused") or {}
    image = en.get("send_image_bad_magic", "?").replace("{fmt}", ".ffpfsc")
    ok(not r1.get("ok") and r1.get("code") == "image_bad_magic" and r1.get("why") == image
       and len(r1.get("writes") or []) == 1 and len(r1.get("checks") or []) == 1
       and (r1.get("net") or [""])[-1].startswith("GET ") and "/api/fs/check" in (r1.get("net") or [""])[-1],
       "A8 retry: an image the console refused while it arrived (the browser saw a dropped connection) - the "
       "check asked before the retry ends the send with the console's sentence: one write, not four",
       repr(r1))
    r2 = up.get("noKey") or {}
    ok(r2.get("why") == PS5_IMAGE_REFUSED["detail"] and len(r2.get("writes") or []) == 1,
       "A8 retry: the same refusal without the page's key - the console's own sentence", repr(r2))
    r3 = up.get("full") or {}
    ok(r3.get("why") == en.get("snd_err_no_room") and len(r3.get("writes") or []) == 1,
       "A8 retry: a drive that filled while the try broke - stopped at the check, with the page's sentence",
       repr(r3))
    r4 = up.get("resumed") or {}
    w4, c4 = r4.get("writes") or [], r4.get("checks") or []
    ok(r4.get("ok") and len(w4) == 3 and len(c4) == 2 and all("offset=1048576" in x for x in c4)
       and all("offset=1048576" in x for x in w4[1:]) and "offset=" not in w4[0],
       "A8 retry: a check that finds nothing wrong - every retry is asked first, from the part's end, and "
       "goes on", repr(r4))
    r5 = up.get("measured") or {}
    w5, c5 = r5.get("writes") or [], r5.get("checks") or []
    ok(r5.get("ok") and len(w5) == 2 and len(c5) == 1 and "offset=2097152" in c5[0]
       and "offset=3145728" in w5[1],
       "A8 retry: a check that measured the part longer than the stat said (offset_mismatch, have) - the next "
       "write goes on from the size the check reports, and a console that refuses any other offset takes it",
       repr(r5))
    r6 = up.get("noPart") or {}
    r6b = up.get("wholePart") or {}
    w6, w6b = r6.get("writes") or [], r6b.get("writes") or []
    ok(r6.get("ok") and len(w6) == 2 and "offset=" not in w6[1]
       and r6b.get("ok") and len(w6b) == 2 and "offset=" not in w6b[1],
       "A8 retry: a check that finds no part (have -1), or one as long as the whole file - the next write "
       "starts again from the first byte", "%r | %r" % (r6, r6b))
    r7 = up.get("superseded") or {}
    ok(not r7.get("ok") and r7.get("why") == en.get("snd_superseded") and len(r7.get("writes") or []) == 1
       and len(r7.get("checks") or []) == 1,
       "A8 retry: a newer send of the same file took over while this one was down (busy, superseded) - "
       "ended at once with its sentence: one write, not four", repr(r7))
    r8 = up.get("writeRefused") or {}
    ok(not r8.get("ok") and r8.get("code") == "image_bad_magic" and r8.get("why") == image
       and len(r8.get("writes") or []) == 1 and not r8.get("checks"),
       "A8 retry: an image the console refused and this browser read from the write itself (422) - the "
       "page's sentence with the console's format, not its English, and no retry", repr(r8))
    r9 = up.get("older") or {}
    ok(not r9.get("ok") and len(r9.get("writes") or []) == 4 and not r9.get("checks")
       and r9.get("why") == en.get("snd_no_answer"),
       "A8 retry: an older console is asked nothing new - four tries, as before", repr(r9))

def main():
    args = sys.argv[1:]
    page_path = args[args.index("--page") + 1] if "--page" in args else PAGE
    print("test_send_analyze (%s)" % os.path.relpath(page_path, ROOT).replace("\\", "/"))
    src = io.open(page_path, encoding="utf-8").read()
    body, why = closure(src, ENTRIES, STUBS)
    if not ok(body is not None, "the page has the Send functions and the classifier", why):
        return 1
    en = english(src)
    doc = json.load(io.open(CASES, encoding="utf-8"))

    # ---- the files ---------------------------------------------------------------------------
    std = PB.standard()
    pk = {
        "fih_base": ("SYNTHETIC_GAME.pkg", PB.fih(title_id="PPSA30552", title="A Game About Digging")),
        "fih_named": ("DIGGING-GAME-PPSA30552.pkg", PB.fih(title_id="PPSA30552", title="A Game About Digging")),
        "fih_dlc": ("Addon.pkg", std["ps5_dlc.pkg"]),
        "fih_patch": ("Patch_flag.pkg", std["ps5_patch_flag.pkg"]),
        "lih": ("Update.pkg", std["ps5_update.pkg"]),
        "ps4_base": ("ps4_base.pkg", std["ps4_base.pkg"]),
        "ps4_update": ("ps4_update.pkg", std["ps4_update.pkg"]),
        "ps4_dlc": ("ps4_dlc.pkg", std["ps4_dlc.pkg"]),
    }
    pkg_cases = [c for c in doc["cases"] if "folder" not in c and c["expect"]["kind"].startswith("pkg_ps")
                 and c["expect"]["kind"] != "pkg_ps3"]
    image_ok = bytearray(0x20000)
    image_ok[0x1055C:0x10560] = (0x19540119).to_bytes(4, "little")
    image_ok[0x2000:0x2010] = b"\x01" * 16
    # A8: packages cut short (a PS5 game that stopped 0x100 bytes before its body's end - the shape of
    # pkg_builder.standard_set's ps5_base_truncated - and the spec's cut PS4 and PS5 cases), and the
    # whole game as the control.
    whole = std["ps5_base.pkg"]
    cut = PB.truncated(whole, whole.layout["body_end"] - 0x100)
    spec_by_id = dict((c["id"], c) for c in pkg_cases)
    cut_feeds = [["fih_cut", "Cut.pkg", len(cut), runs_of(cut)], ["fih_whole", "Whole.pkg", len(whole), runs_of(whole)]]
    for sid in ("cnt-truncated", "fih-truncated"):
        c = spec_by_id.get(sid) or {"name": sid + ".pkg", "size": 0}
        cut_feeds.append([sid, c["name"], c["size"], c.get("runs") or []])
    # A8's caps: a table that lists more than 4096 entries (all real rows, the package's own last).
    long_tab = PB.fih(title_id="PPSA30553", title="Long Table", extra_entries=[(0x3000 + i, b"x") for i in range(4200)])

    feeds = {
        "cut": cut_feeds,
        "cap": ["Long.pkg", len(long_tab), runs_of(long_tab)],
        "pk": dict((k, [n, len(d), runs_of(d)]) for k, (n, d) in pk.items()),
        "spec": [[c["id"], c["name"], c["size"], c.get("runs") or [], c.get("siblings") or [], c.get("opts") or {}]
                 for c in pkg_cases],
        "probe": [
            ["big.pkg", 0x200000, runs_of(std["ps5_base.pkg"][:0x60])],
            ["big.zip", 0x200000, [[0, "504b0304"]]],
            ["small.iso", 0x800, []],
            ["tool.elf", 0x200000, runs_of(elf(3)[:0x40])],
            ["game.ffpkg", 0x200000, [[0x1055C, "19015419"]]],
            ["disc.iso", 0x200000, [[0x8001, "4344303031"]]],
            ["data.bin", 0x200000, [[0, "01"]]],
            ["blob.dat", 0x200000, [[0, "01"]]],
        ],
        "image_ok": runs_of(image_ok),
        "elf": [["pay.elf", runs_of(elf(3))], ["plug.elf", runs_of(elf(0xFE18))], ["arm.elf", runs_of(elf(3, 0xB7))]],
    }
    # B3, .ffpfsc measured on a real PS5: the spec's measured heads (their 16 bytes, at their real sizes)
    # and its .ffpfsc negatives, through sendAnalyze + sendPlan; then sendAll over a measured head and the
    # same head one byte late, each in a 128 KiB file.
    by_id = dict((c["id"], c) for c in doc["cases"])
    pf_ids = [c["id"] for c in doc["cases"] if c.get("measured")] + ["ffpfsc-zero-head", "ffpfsc-magic-at-9",
                                                                     "ffpfsc-pfsc-at-0", "ffpfsc-pfs-version-1"]
    feeds["pfsc"] = [[i, by_id[i]["name"], by_id[i]["size"], by_id[i].get("runs") or []] for i in pf_ids if i in by_id]
    m1 = next((c for c in doc["cases"] if c.get("measured")), {"runs": []})
    feeds["pfscAll"] = [["Real.ffpfsc", 0x20000, m1.get("runs") or []],
                        ["Late.ffpfsc", 0x20000, [[1, r[1]] for r in (m1.get("runs") or [])]]]
    py_pk = dict((k, filetypes.classify(n, len(d), (lambda dd: (lambda o, m: dd[o:o + m]))(d),
                                          lih_installable=True))   # (as Send passes it)
                 for k, (n, d) in pk.items())
    py_spec = dict((c["id"], py_verdict(c["name"], c["size"], c.get("runs") or [], c.get("siblings") or [],
                                        magic_proven=(c.get("opts") or {}).get("magic_proven"),
                                        lih_installable=True))
                   for c in pkg_cases)

    script = r"""
var F=__FEEDS__;
function analyze(name,size,runs,siblings){ var it=pick(name,size,runs,siblings); return sendAnalyze(it).then(function(){ return it; }); }
function reset(){ SEND.files=[]; READS=[]; }
var ch=Promise.resolve();
OUT.pk={};
Object.keys(F.pk).forEach(function(k){ ch=ch.then(function(){ reset(); var p=F.pk[k];
  return analyze(p[0],p[1],p[2]).then(function(it){ OUT.pk[k]=view(it); }); }); });
OUT.spec={};
F.spec.forEach(function(c){ ch=ch.then(function(){ reset();
  var it=pick(c[1],c[2],c[3],c[4]);
  /* the spec's opts: the switch the companion would pass */
  return sendAnalyze(it).then(function(){
    OUT.spec[c[0]]={ft:it.ft,opts:c[5],reads:READS.map(function(r){ return [r[1],r[2]]; })};
    if(c[5]&&c[5].magic_proven) OUT.spec[c[0]].skip=true; }); }); });
/* A8: a package cut short is refused before a byte moves; the whole one is sent */
OUT.cut={};
F.cut.forEach(function(p){ ch=ch.then(function(){ reset();
  return analyze(p[1],p[2],p[3]).then(function(it){ it.read=true; SEND.cid="ps5";
    info("ps5",{ok:true,ver:"4.0.0",hb:"/data/h",hbRoot:"/mnt/ext1/homebrew",devs:[{id:"internal",free:9e11}],lib:{},drop:"",at:Date.now()});
    sendPlan(it); OUT.cut[p[0]]=view(it); }); }); });
/* A8: what is read of a package whose table lists more than 4096 entries */
ch=ch.then(function(){ reset(); return analyze(F.cap[0],F.cap[1],F.cap[2]).then(function(){
  OUT.capReads=READS.map(function(r){ return [r[1],r[2]]; }); }); });
OUT.probe={};
F.probe.forEach(function(p){ ch=ch.then(function(){ reset();
  return analyze(p[0],p[1],p[2]).then(function(it){
    OUT.probe[p[0]]=READS.filter(function(r){ return r[1]===0x1000; }).map(function(r){ return r[2]; }); }); }); });
/* B3: every mount format, a 4 KiB zero file and a 1 MiB zero file; and a real image */
OUT.zero={};
[".ffpfsc",".ffpfs",".ffpkg",".exfat"].forEach(function(e){ [4096,1048576].forEach(function(sz){
  ch=ch.then(function(){ reset(); return analyze("z"+sz+e,sz,[]).then(function(it){
    SEND.cid="ps5"; info("ps5",{ok:true,ver:"4.0.0",hb:"/data/h",hbRoot:"/mnt/ext1/homebrew",devs:[{id:"ext1",free:9e11}],lib:{},drop:""});
    sendPlan(it); OUT.zero[e+sz]=view(it); }); }); }); });
ch=ch.then(function(){ reset(); NET=[];
  info("ps5",{ok:true,ver:"4.0.0",hb:"/data/h",hbRoot:"/mnt/ext1/homebrew",devs:[{id:"ext1",free:9e11}],lib:{},drop:""});
  SEND.info.ps5.at=Date.now();
  var a=pick("real.ffpkg",0x20000,F.image_ok), b=pick("zero.ffpkg",0x20000,[]), c=pick("tiny.exfat",4096,[]);
  return sendAnalyze(a).then(function(){ return sendAnalyze(b); }).then(function(){ return sendAnalyze(c); }).then(function(){
    a.read=b.read=c.read=true; SEND.cid="ps5"; sendPlanAll();
    OUT.pendingIds=sendPending().map(function(z){ return z.name; });
    return new Promise(function(ok){ sendAll(); var n=0; (function wait(){ if(!SEND.busy||n++>200) ok(); else setTimeout(wait,5); })(); });
  }).then(function(){ OUT.net=NET.slice(); OUT.allState=[a.st,b.st,c.st]; });
});
/* B3, .ffpfsc measured on a real PS5: a measured head reads as proven (no magic warning) and is planned
   into the watch folder; a zero head and a head one byte late are refused with the B3 sentence */
OUT.pfsc={};
F.pfsc.forEach(function(p){ ch=ch.then(function(){ reset(); SEND.drive="";
  return analyze(p[1],p[2],p[3]).then(function(it){
    SEND.cid="ps5"; info("ps5",{ok:true,ver:"4.0.0",hb:"/data/h",hbRoot:"/mnt/ext1/homebrew",devs:[{id:"ext1",free:9e11}],lib:{},drop:""});
    sendPlan(it); OUT.pfsc[p[0]]=view(it); }); }); });
ch=ch.then(function(){ reset(); NET=[]; SEND.drive="";
  info("ps5",{ok:true,ver:"4.0.0",hb:"/data/h",hbRoot:"/mnt/ext1/homebrew",devs:[{id:"ext1",free:9e11}],lib:{},drop:""});
  SEND.info.ps5.at=Date.now();
  var a=pick(F.pfscAll[0][0],F.pfscAll[0][1],F.pfscAll[0][2]), b=pick(F.pfscAll[1][0],F.pfscAll[1][1],F.pfscAll[1][2]);
  return sendAnalyze(a).then(function(){ return sendAnalyze(b); }).then(function(){
    a.read=b.read=true; SEND.cid="ps5"; sendPlanAll();
    OUT.pfscPending=sendPending().map(function(z){ return z.name; });
    return new Promise(function(ok){ sendAll(); var n=0; (function wait(){ if(!SEND.busy||n++>200) ok(); else setTimeout(wait,5); })(); });
  }).then(function(){ OUT.pfscNet=NET.slice(); OUT.pfscState=[a.st,b.st]; });
});
OUT.elf={};
F.elf.forEach(function(p){ ch=ch.then(function(){ reset(); return analyze(p[0],0x1040,p[1]).then(function(it){
  SEND.cid="ps5"; info("ps5",{ok:true,ver:"4.0.0",hb:"/data/h",hbRoot:"",devs:[],lib:{},drop:""}); sendPlan(it); OUT.elf[p[0]]=view(it); }); }); });
ch.then(done,function(e){ OUT.error=String(e&&e.stack||e); done(); });
""".replace("__FEEDS__", json.dumps(feeds))
    out, why = run_node(body, en, script)
    if not ok(out is not None, "Send's file reading runs in node", why):
        return 1
    if not ok("error" not in out, "Send's file reading runs to the end", out.get("error")):
        return 1

    # ---- A8 -------------------------------------------------------------------------------------
    def pkv(k):
        return out["pk"].get(k) or {}
    v = pkv("fih_base")
    m = v.get("meta") or {}
    ok(v.get("kind") == "pkg" and m.get("plat") == "ps5" and m.get("cat") == "base" and
       m.get("tid") == "PPSA30552" and m.get("title") == "A Game About Digging" and
       m.get("ver") == pk["fih_base"][1].facts["version"] and m.get("cid") == pk["fih_base"][1].facts["content_id"]
       and not v.get("why") and not same_verdict(v.get("ft"), py_pk["fih_base"]),
       "A8: a PS5 game package is read from its header (FIH base)",
       "%r / %r" % (v, same_verdict(v.get("ft"), py_pk["fih_base"])))
    v = pkv("fih_named")
    ok((v.get("meta") or {}).get("cat") == "base" and (v.get("meta") or {}).get("tid") == "PPSA30552",
       "A8: a PS5 game named NAME-ID.pkg is a game, never an add-on (DIGGING-GAME-PPSA30552)",
       repr(v.get("meta")))
    v = pkv("fih_dlc")
    ok((v.get("meta") or {}).get("cat") == "dlc" and not same_verdict(v.get("ft"), py_pk["fih_dlc"]),
       "A8: a PS5 add-on (0x21) is an add-on", repr(v.get("meta")))
    v = pkv("fih_patch")
    ok((v.get("meta") or {}).get("cat") == "update" and not same_verdict(v.get("ft"), py_pk["fih_patch"]),
       "A8: a PS5 package with the patch flag is an update", repr(v.get("meta")))
    # REWRITTEN 4.0.0 (the final review, UPD-4): a PS5 installs its own update package (measured, CONTRACT H4), the
    # library offers it - and Send still kept the very same file on the PC.
    v = pkv("lih")
    ok((v.get("meta") or {}).get("cat") == "update" and (v.get("meta") or {}).get("plat") == "ps5" and
       not v.get("why") and (v.get("ft") or {}).get("action") == "install_pkg" and not same_verdict(v.get("ft"), py_pk["lih"]),
       "A8: a PS5 update (\\x7FLIH) is read from its header and installs like any other",
       repr(v))
    srv_src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    ok(re.search(r"^PS5_LIH_INSTALLABLE = True\b", srv_src, re.M) and "opts={lih_installable:true};" in src and
       "filetypes.classify(name, clen, rd, lih_installable=PS5_LIH_INSTALLABLE)" in srv_src,
       "A8: ...in the library, in Send and in Add a file alike: one switch, read by all three")
    ok([(pkv(k).get("meta") or {}).get("cat") for k in ("ps4_base", "ps4_update", "ps4_dlc")] ==
       ["base", "update", "dlc"] and all(not same_verdict(pkv(k).get("ft"), py_pk[k])
                                         for k in ("ps4_base", "ps4_update", "ps4_dlc")) and
       (pkv("ps4_base").get("meta") or {}).get("plat") == "ps4",
       "A8: a PS4 package is read from its param.sfo as before",
       repr([pkv(k).get("meta") for k in ("ps4_base", "ps4_update", "ps4_dlc")]))
    bad = []
    for c in pkg_cases:
        got = out["spec"].get(c["id"]) or {}
        if got.get("skip"):
            continue
        py = py_spec[c["id"]]
        if py["action"] == "refuse":
            # A package under an image's name is refused from its first bytes - nothing deeper is read.
            js = got.get("ft") or {}
            diff = ["%s %r, the companion %r" % (k, js.get(k), py[k]) for k in ("kind", "action", "why", "platform")
                    if js.get(k) != py[k]]
        else:
            diff = same_verdict(got.get("ft"), py)
        if diff:
            bad.append("%s: %s" % (c["id"], "; ".join(diff)))
    n_cmp = sum(1 for c in pkg_cases if not (out["spec"].get(c["id"]) or {}).get("skip"))
    ok(not bad and n_cmp >= 20, "A8: every package case of the spec gets the companion's whole verdict "
       "(%d cases through sendAnalyze)" % n_cmp, " | ".join(bad))
    pr = out["probe"]
    want = {"big.pkg": [], "big.zip": [], "small.iso": [], "tool.elf": [],
            "game.ffpkg": [0x10560 - 0x1000], "disc.iso": [0x10560 - 0x1000], "data.bin": [0x10560 - 0x1000],
            "blob.dat": [0x10560 - 0x1000]}
    ok(pr == want, "A8: the extra read [0x1000, 0x10560) is made only for a mount-image candidate "
       "(an image, .iso, .img or .bin name, or a head that says unknown)", repr(pr))
    cv = out.get("cut") or {}
    cut_sentence = en.get("snd_err_cut", "?")
    bad = ["%s: %r" % (k, cv.get(k)) for k in ("fih_cut", "cnt-truncated", "fih-truncated")
           if not ((cv.get(k) or {}).get("err") == cut_sentence and (cv.get(k) or {}).get("kind") == "pkg"
                   and ((cv.get(k) or {}).get("meta") or {}).get("cut") is True)]
    w = cv.get("fih_whole") or {}
    ok(not bad and len(cv) == 4 and not w.get("err") and w.get("dest") == "/data/h/Whole.pkg"
       and not (w.get("meta") or {}).get("cut"),
       "A8: a package cut short (a PS5 game that stopped before its body's end, the spec's cut PS4 and PS5 "
       "packages) is refused before a byte moves - the whole game is sent", " | ".join(bad) or repr(w))
    lt = long_tab.layout
    count = struct.unpack(">I", bytes(long_tab[lt["cnt_base"] + 0x10:lt["cnt_base"] + 0x14]))[0]
    tab = [n for o, n in out.get("capReads") or [] if o == lt["cnt_base"] + lt["table_off"]]
    ok(4096 < count <= 100000 and tab == [4096 * 32],
       "A8: a package's entry table is read for at most 4096 entries (%d listed)" % count,
       repr(out.get("capReads")))
    # fih-param-json-huge-entry: its param.json row says more than 1 MiB - the read stops at 1 MiB.
    hc = spec_by_id.get("fih-param-json-huge-entry") or {"size": 0, "runs": []}
    sp = Sparse(hc["size"], hc.get("runs") or [])
    pj = []
    if hc["size"] > 0x1000:
        cb = struct.unpack("<Q", sp.read(0x58, 8))[0]
        n_rows, toff = struct.unpack(">I", sp.read(cb + 0x10, 4))[0], struct.unpack(">I", sp.read(cb + 0x18, 4))[0]
        rows = sp.read(cb + toff, min(n_rows, 4096) * 32)
        pj = [(cb + struct.unpack(">I", rows[i + 16:i + 20])[0], struct.unpack(">I", rows[i + 20:i + 24])[0])
              for i in range(0, len(rows) - 31, 32) if struct.unpack(">I", rows[i:i + 4])[0] == 0x2000]
    hr = (out["spec"].get("fih-param-json-huge-entry") or {}).get("reads") or []
    ok(pj and pj[0][1] > 1048576 and [pj[0][0], 1048576] in hr and max(n for o, n in hr) <= 1048576,
       "A8: a param file is read for at most 1 MiB (the spec's fih-param-json-huge-entry)", "%r %r" % (pj, hr))

    # ---- B3 -------------------------------------------------------------------------------------
    zb = []
    for e in (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat"):
        for sz in (4096, 1048576):
            z = out["zero"].get(e + str(sz)) or {}
            sentence = en.get("send_image_bad_magic", "?").replace("{fmt}", e)
            if not (z.get("why") == "send_image_bad_magic" and z.get("err") == sentence and z.get("kind") == "file"):
                zb.append("%s %d: %r" % (e, sz, z))
    ok(not zb, "B3: a 4 KiB and a 1 MiB all-zero image of every format are refused, with the sentence",
       " | ".join(zb))
    writes = [unquote(n) for n in out.get("net") or [] if "/api/fs/write" in n]
    ok(out.get("pendingIds") == ["real.ffpkg"] and len(writes) == 1 and "real.ffpkg" in writes[0]
       and "/mnt/ext1/homebrew/" in writes[0],
       "B3: sendAll uploads the real image and nothing for a refused one",
       "%r %r" % (out.get("pendingIds"), out.get("net")))
    # .ffpfsc, measured on a real PS5 (43 of 43 a PFS superblock): proven on the page too
    pv = out.get("pfsc") or {}
    meas = [c for c in doc["cases"] if c.get("measured")]
    badm = []
    for c in meas + [by_id.get("ffpfsc-pfsc-at-0") or {"id": "ffpfsc-pfsc-at-0", "name": "?"},
                     by_id.get("ffpfsc-pfs-version-1") or {"id": "ffpfsc-pfs-version-1", "name": "?"}]:
        v = pv.get(c["id"]) or {}
        ft = v.get("ft") or {}
        if not (v.get("kind") == "backup" and not v.get("err") and not v.get("why") and not v.get("note")
                and ft.get("kind") == "image_pfsc" and ft.get("action") == "mount_image"
                and isinstance(ft.get("warns"), list) and "image_magic_unverified" not in ft["warns"]
                and v.get("dest") == "/mnt/ext1/homebrew/" + c["name"]):
            badm.append("%s: %r" % (c["id"], v))
    ok(len(meas) >= 3 and not badm,
       "B3: a .ffpfsc head measured on a real PS5 reads as PROVEN on the page - no magic warning, planned into the "
       "watch folder (and PFSC at 0, and a PFS superblock of another version, too)", " | ".join(badm))
    sentence = en.get("send_image_bad_magic", "?").replace("{fmt}", ".ffpfsc")
    badr = ["%s: %r" % (i, pv.get(i)) for i in ("ffpfsc-zero-head", "ffpfsc-magic-at-9")
            if not ((pv.get(i) or {}).get("why") == "send_image_bad_magic" and (pv.get(i) or {}).get("err") == sentence
                    and (pv.get(i) or {}).get("kind") == "file" and not (pv.get(i) or {}).get("dest"))]
    ok(not badr, "B3: a .ffpfsc as big as a real one whose head is zero, or whose PFS magic is one byte late, is "
       "refused with the B3 sentence", " | ".join(badr))
    pw = [unquote(n) for n in out.get("pfscNet") or [] if "/api/fs/write" in n]
    ok(out.get("pfscPending") == ["Real.ffpfsc"] and len(pw) == 1 and "/mnt/ext1/homebrew/Real.ffpfsc" in pw[0],
       "B3: sendAll uploads the measured .ffpfsc head and nothing for the same head one byte late",
       "%r %r" % (out.get("pfscPending"), out.get("pfscNet")))

    # ---- B4 -------------------------------------------------------------------------------------
    e1, e2, e3 = (out["elf"].get(n) or {} for n in ("pay.elf", "plug.elf", "arm.elf"))
    ok(e1.get("kind") == "payload" and not e1.get("err") and
       e2.get("why") == "send_elf_not_payload" and e2.get("err") == en.get("send_elf_not_payload") and
       e3.get("why") == "send_elf_wrong_arch" and e3.get("err") == en.get("send_elf_wrong_arch"),
       "B4: the ELF gate (x86-64 payload sent; SCE module a plugin; AArch64 not for a PlayStation)",
       "%r | %r | %r" % (e1, e2, e3))

    # ---- B6, B7, B8, the library lines, labels, folders - one more node run ---------------------
    folder_cases = [c for c in doc["cases"] if "folder" in c]
    fc = [[c["id"], c["name"], sorted((c["name"] + "/" + p.rstrip("/")) for p in c["folder"])]
          for c in folder_cases]
    sfo_sd = PB.sfo([("CATEGORY", "sd"), ("TITLE_ID", "CUSA90004")])
    sfo_gd = PB.sfo([("CATEGORY", "gd"), ("TITLE_ID", "CUSA90007")])
    # PS5 image bytes (PFS v2) under an .iso name, and PFSC bytes under a .ffpkg name.
    pfs_iso = bytearray(0x20000)
    struct.pack_into("<Q", pfs_iso, 0, 2)
    struct.pack_into("<Q", pfs_iso, 8, 20130315)
    pfsc_ffpkg = bytearray(0x20000)
    pfsc_ffpkg[0:4] = b"PFSC"
    pfsc_ffpkg[0x2000:0x2010] = b"\x01" * 16
    # An AArch64 program under a disc track's name (refused: send_elf_wrong_arch).
    arm_elf = elf(3, 0xB7)
    script2 = r"""
var FC=__FC__, SD=__SD__, GD=__GD__, IMG=__IMG__, PFS=__PFS__, PFSC=__PFSC__, ARM=__ARM__;
function sinfo(cid,devs,lib){ info(cid,{ok:true,ver:"4.0.0",hb:"/data/h",hbRoot:"/mnt/ext1/homebrew",devs:devs,lib:lib||{},drop:"",at:Date.now()}); }
function plan(cid,it){ SEND.cid=cid; sendPlan(it); return view(it); }
function hexOf(s){ var hx="", i, h; for(i=0;i<s.length;i++){ h=s.charCodeAt(i).toString(16); hx+=(h.length<2?"0":"")+h; } return hx; }
function readAll(list){ var p=Promise.resolve(); list.forEach(function(x){ p=p.then(function(){ return sendAnalyze(x); }); }); return p; }
var ch=Promise.resolve();
/* B6 - at the edge: 4 GiB - 1 fits a FAT32 drive, 4 GiB does not */
OUT.fat={};
var D5=[{id:"internal",free:1e9},{id:"usb0",label:"USB stick",free:9e11,fs:"msdosfs"},{id:"ext1",label:"Extended",free:9e11,fs:"exfatfs"}];
sinfo("ps5",D5,{});
function bk(name,size,drive){ var it={id:++SEND.seq,name:name,size:size,kind:"backup",meta:{},read:true}; SEND.drive=drive; return plan("ps5",it); }
OUT.fat.big_fat=bk("g.ffpkg",5368709120,"usb0");
OUT.fat.edge_fat=bk("g.ffpkg",4294967296,"usb0");
OUT.fat.big_exfat=bk("g.ffpkg",5368709120,"ext1");
OUT.fat.max_fat=bk("g.ffpkg",4294967295,"usb0");
/* a package staged off a full internal drive, where the FAT32 drive has the most room */
sinfo("ps5",[{id:"internal",free:1e9},{id:"usb0",label:"USB stick",free:9.5e11,fs:"msdosfs"},{id:"ext1",label:"Extended",free:9e11,fs:"exfatfs"}],{});
function pk5(size){ return plan("ps5",{id:++SEND.seq,name:"g.pkg",size:size,kind:"pkg",meta:{plat:"ps5",cat:"base",tid:"PPSA90001"},read:true}); }
OUT.fat.pkg_big=pk5(5368709120); OUT.fat.pkg_edge=pk5(4294967296); OUT.fat.pkg_max=pk5(4294967295);
/* the panel's picker: a FAT32 drive listed before an exFAT one, the internal drive full */
var KEEP_DESTS=PS5_DESTS;
PS5_DESTS=[{id:"internal",label:"Internal"},{id:"usb0",label:"USB0"},{id:"ext1",label:"Extended"}];
state.devices={ps5:[{id:"internal",free:1e9},{id:"usb0",label:"USB0",free:9e11,fs:"msdosfs"},{id:"ext1",label:"Extended",free:9e11,fs:"exfatfs"}]};
function dch(size){ var d=driveChoices({size:size,title_id:"PPSA90001"},"none","ps5","",true);
  return {pick:d.pick,opts:d.options.map(function(o){ return [o.id,o.text,o.tight]; })}; }
OUT.fat.dc={big:dch(5368709120),edge:dch(4294967296),max:dch(4294967295)};
PS5_DESTS=KEEP_DESTS;
/* B7 - the homes B7 writes into the catalogue for PS5SX2, and a home outside /data */
OUT.rom={};
var CAT5=[{title_id:"PPSA99203",platform:"PS5",title:"PS5SX2",rom_homes:{"iso chd cso zso":"/data/PCSX2/games","bios":"/data/PCSX2/bios"}},
          {title_id:"PPSA77777",platform:"PS5",title:"Bad",rom_homes:{"iso":"/data/../etc"}}];
SEND.catRoms=sendCatRoms(CAT5);
sinfo("ps5",[{id:"internal",free:9e11}],{PPSA99203:{v:"1"},PPSA99764:{v:"1"}});
function rom(name,meta){ return plan("ps5",{id:++SEND.seq,name:name,size:1000,kind:"rom",meta:meta||{},read:true}); }
OUT.rom.iso=rom("game.iso");
OUT.rom.bios=rom("SCPH-70012.bin",{system:"bios"});
OUT.rom.rvz=rom("game.rvz");
OUT.rom.catRoms=SEND.catRoms.ps5.map(function(r){ return r.tid+" "+r.exts+" "+r.dir; });
SEND.catRoms=sendCatRoms([{title_id:"PPSA99203",platform:"PS5",title:"no homes"}]);
OUT.rom.oldCat=rom("game.rvz");
/* a BIOS while PS5SX2 IS installed but no installed emulator names a BIOS home */
OUT.rom.biosNoHome=rom("SCPH-70012.bin",{system:"bios"});
SEND.catRoms=null;
sinfo("ps5",[{id:"internal",free:9e11}],{});
OUT.rom.none=rom("game.iso");
/* A DISC SET IS PLANNED AS ONE. An .m3u and its two .chd discs to a PS5 with PS5SX2 - B7's own homes,
   which name no .m3u: the list goes where its discs go. */
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=sendCatRoms(CAT5);
  sinfo("ps5",[{id:"internal",free:9e11}],{PPSA99203:{v:"1"}});
  var m3u="Multi (Disc 1).chd\nMulti (Disc 2).chd\n";
  var c=pick("Multi.m3u",m3u.length,[[0,hexOf(m3u)]]), d1=pick("Multi (Disc 1).chd",1048576,[[0,"4d436f6d70724844"]]),
      d2=pick("Multi (Disc 2).chd",1048576,[[0,"4d436f6d70724844"]]);
  return readAll([c,d1,d2]).then(function(){
    sendSets(); [c,d1,d2].forEach(function(x){ x.read=true; }); SEND.cid="ps5"; sendPlanAll();
    OUT.rom.m3u=[view(c),view(d1),view(d2)];
    /* "Other folder" on one disc's row: the whole set goes to the typed folder - and stays there */
    sendSetHome(d1,""); sendPlanAll(); sendPlanAll();
    OUT.rom.m3uOther=[view(c),view(d1),view(d2)];
    sendSetHome(c,"/data/PCSX2/games"); sendPlanAll();
    OUT.rom.m3uBack=[view(c),view(d1),view(d2)];
    SEND.catRoms=null; });
});
/* A .cue to a PS4 with PS4SX2 and Resonance (the built-in SEND_ROMS - no catalogue homes): its listed
   track, an audio track the classifier leaves a plain file, and a track named like the sheet but not
   listed in it. */
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=null;
  sinfo("ps4",[{id:"internal",free:9e11}],{PCSX20007:{v:"1"},DCST00001:{v:"1"}});
  var cue='FILE "Game (Track 1).bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'+
          'FILE "Game (Track 2).wav" WAVE\n  TRACK 02 AUDIO\n    INDEX 01 00:00:00\n';
  var a=pick("Game.cue",cue.length,[[0,hexOf(cue)]]), b=pick("Game (Track 1).bin",31457280,[[0,"00ffffffffffffffffffff00"]]),
      w=pick("Game (Track 2).wav",1048576,[[0,"5249464600000000574156452066"]]),
      x=pick("Game (Track 3).bin",31457280,[[0,"00ffffffffffffffffffff00"]]);
  return readAll([a,b,w,x]).then(function(){
    OUT.rom.trackFt=[w.ft&&w.ft.kind,w.kind,x.ft&&x.ft.kind];
    sendSets(); [a,b,w,x].forEach(function(z){ z.read=true; }); SEND.cid="ps4"; sendPlanAll();
    OUT.rom.cue=[view(a),view(b),view(w),view(x)]; });
});
/* Sets nest: an .m3u of two .cue sheets, each with its track - each track picked before its sheet,
   the sheets before the list */
ch=ch.then(function(){ SEND.files=[];
  sinfo("ps4",[{id:"internal",free:9e11}],{PCSX20007:{v:"1"},DCST00001:{v:"1"}});
  var m3u="Saga (Disc 1).cue\nSaga (Disc 2).cue\n";
  var c1='FILE "Saga (Disc 1).bin" BINARY\n  TRACK 01 MODE2/2352\n', c2='FILE "Saga (Disc 2).bin" BINARY\n  TRACK 01 MODE2/2352\n';
  var b1=pick("Saga (Disc 1).bin",31457280,[[0,"00ffffffffffffffffffff00"]]), k1=pick("Saga (Disc 1).cue",c1.length,[[0,hexOf(c1)]]),
      b2=pick("Saga (Disc 2).bin",31457280,[[0,"00ffffffffffffffffffff00"]]), k2=pick("Saga (Disc 2).cue",c2.length,[[0,hexOf(c2)]]),
      s=pick("Saga.m3u",m3u.length,[[0,hexOf(m3u)]]);
  return readAll([b1,k1,b2,k2,s]).then(function(){
    sendSets(); [k1,b1,s,k2,b2].forEach(function(z){ z.read=true; }); SEND.cid="ps4"; sendPlanAll();
    OUT.rom.saga=[view(s),view(k1),view(k2),view(b1),view(b2)]; });
});
function multi(){ var m3u="Multi (Disc 1).chd\nMulti (Disc 2).chd\n";
  return [pick("Multi.m3u",m3u.length,[[0,hexOf(m3u)]]), pick("Multi (Disc 1).chd",1048576,[[0,"4d436f6d70724844"]]),
          pick("Multi (Disc 2).chd",1048576,[[0,"4d436f6d70724844"]])]; }
/* A set whose emulator is not installed: PS5SX2 is in the catalogue but not on this console, and the
   one emulator that is (Porpoise) reads none of the set's types - no home is offered, every file of
   the set says so, and the set goes to the chosen folder, together. */
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=sendCatRoms(CAT5);
  sinfo("ps5",[{id:"internal",free:9e11}],{PPSA99764:{v:"1"}});
  var s=multi();
  return readAll(s).then(function(){
    sendSets(); s.forEach(function(x){ x.read=true; }); SEND.cid="ps5"; sendPlanAll();
    OUT.rom.noEmu=s.map(view); SEND.catRoms=null; });
});
/* A home chosen on one console, then another console. Until that console has answered, its installed
   titles are unknown: the choice is kept and nothing is claimed. Once it has answered without that
   emulator, the set and a single file take THAT console's own first home; the folder the person
   typed ("Other folder") stays theirs. */
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=sendCatRoms(CAT5);
  sinfo("ps5",[{id:"internal",free:9e11}],{PPSA99203:{v:"1"}});
  var s=multi(), solo=pick("Solo.iso",1048576,[[0x8001,"4344303031"]]), typed=pick("Typed.iso",1048576,[[0x8001,"4344303031"]]);
  var all=s.concat([solo,typed]);
  return readAll(all).then(function(){
    sendSets(); all.forEach(function(x){ x.read=true; }); SEND.cid="ps5"; sendPlanAll();
    sendSetHome(s[2],"/data/PCSX2/games"); sendSetHome(solo,"/data/PCSX2/games"); sendSetHome(typed,""); sendPlanAll();
    OUT.rom.sw={kinds:all.map(function(x){ return x.ft&&x.ft.kind; }),ps5:all.map(view)};
    SEND.cid="ps4"; info("ps4",{at:Date.now(),ok:null,hb:"",hbRoot:"",ver:"",devs:[],lib:{},drop:""});
    sendPlanAll(); OUT.rom.sw.unknown=all.map(view);
    sinfo("ps4",[{id:"internal",free:9e11}],{PCSX20007:{v:"1"},DCST00001:{v:"1"}});
    sendPlanAll(); OUT.rom.sw.ps4=all.map(view); OUT.rom.sw.own=all.map(function(x){ return !!x.homeOwn; });
    SEND.catRoms=null; });
});
/* A track planned on its own, then its sheet picked: the track goes where the set goes - its first,
   automatic home (PS4SX2 reads .bin) is not a choice. */
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=null;
  sinfo("ps4",[{id:"internal",free:9e11}],{PCSX20007:{v:"1"},DCST00001:{v:"1"}});
  var b=pick("Game (Track 1).bin",31457280,[[0,"00ffffffffffffffffffff00"]]);
  return readAll([b]).then(function(){
    sendSets(); b.read=true; SEND.cid="ps4"; sendPlanAll(); OUT.rom.alone=view(b).dest;
    var cue='FILE "Game (Track 1).bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n', a=pick("Game.cue",cue.length,[[0,hexOf(cue)]]);
    return sendAnalyze(a).then(function(){ sendSets(); a.read=true; sendPlanAll(); OUT.rom.joined=[view(b),view(a)]; });
  });
});
/* A file of the set picked AFTER its home was chosen ("Other folder" on a disc's row) goes there too. */
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=sendCatRoms(CAT5);
  sinfo("ps5",[{id:"internal",free:9e11}],{PPSA99203:{v:"1"}});
  var m3u="Multi (Disc 1).chd\nMulti (Disc 2).chd\n";
  var c=pick("Multi.m3u",m3u.length,[[0,hexOf(m3u)]]), d1=pick("Multi (Disc 1).chd",1048576,[[0,"4d436f6d70724844"]]);
  return readAll([c,d1]).then(function(){
    sendSets(); c.read=d1.read=true; SEND.cid="ps5"; sendPlanAll();
    sendSetHome(d1,""); sendPlanAll();
    var d2=pick("Multi (Disc 2).chd",1048576,[[0,"4d436f6d70724844"]]);
    return sendAnalyze(d2).then(function(){ sendSets(); d2.read=true; sendPlanAll(); OUT.rom.late=[view(c),view(d1),view(d2)]; });
  }).then(function(){ SEND.catRoms=null; });
});
/* Two discs given DIFFERENT homes while each was a file of its own, then their .m3u picked: the set
   takes one home. */
ch=ch.then(function(){ SEND.files=[];
  SEND.catRoms=sendCatRoms(CAT5.concat([{title_id:"PPSA99888",platform:"PS5",title:"Second",rom_homes:{"chd":"/data/Second/games"}}]));
  sinfo("ps5",[{id:"internal",free:9e11}],{PPSA99203:{v:"1"},PPSA99888:{v:"1"}});
  var d1=pick("Multi (Disc 1).chd",1048576,[[0,"4d436f6d70724844"]]), d2=pick("Multi (Disc 2).chd",1048576,[[0,"4d436f6d70724844"]]);
  return readAll([d1,d2]).then(function(){
    sendSets(); d1.read=d2.read=true; SEND.cid="ps5"; sendPlanAll();
    sendSetHome(d1,"/data/Second/games"); sendSetHome(d2,""); sendPlanAll();
    OUT.rom.apart=[view(d1).dest,view(d2).dest,!!d1.meta.set];
    var m3u="Multi (Disc 1).chd\nMulti (Disc 2).chd\n", c=pick("Multi.m3u",m3u.length,[[0,hexOf(m3u)]]);
    return sendAnalyze(c).then(function(){ sendSets(); c.read=true; sendPlanAll(); sendPlanAll();
      OUT.rom.converge=[view(c),view(d1),view(d2)]; });
  }).then(function(){ SEND.catRoms=null; });
});
/* A file the page refuses never joins a set, though the sheet names it: Game.cue lists a track and an
   .iso whose bytes are an AArch64 program. Counted, its .iso would tip the set to PS4SX2 (iso + bin)
   over Resonance (cue + bin) - the one that reads the sheet. Once read before the set is formed, and
   once still being read when an earlier pick's sendSets forms it (a second pick while the first is
   being read). */
function gameSet(){
  var cue='FILE "Game (Track 1).bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'+
          'FILE "Game (Track 2).iso" BINARY\n  TRACK 02 MODE2/2352\n    INDEX 01 00:00:00\n';
  return pick("Game.cue",cue.length,[[0,hexOf(cue)]]); }
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=null;
  sinfo("ps4",[{id:"internal",free:9e11}],{PCSX20007:{v:"1"},DCST00001:{v:"1"}});
  var a=gameSet(), b=pick("Game (Track 1).bin",31457280,[[0,"00ffffffffffffffffffff00"]]), x=pick("Game (Track 2).iso",ARM.size,ARM.runs);
  return readAll([a,b,x]).then(function(){
    sendSets(); [a,b,x].forEach(function(z){ z.read=true; }); SEND.cid="ps4"; sendPlanAll();
    OUT.rom.refused=[view(a),view(b),view(x)]; });
});
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=null;
  sinfo("ps4",[{id:"internal",free:9e11}],{PCSX20007:{v:"1"},DCST00001:{v:"1"}});
  var a=gameSet();
  return readAll([a]).then(function(){
    a.read=true;
    var b=pick("Game (Track 1).bin",31457280,[[0,"00ffffffffffffffffffff00"]]), x=pick("Game (Track 2).iso",ARM.size,ARM.runs);
    var p=Promise.all([sendAnalyze(b),sendAnalyze(x)]);
    sendSets();                                   /* the first pick's sendSets, while both are being read */
    OUT.rom.raceEarly=[!!b.meta.set,!!x.meta.set];
    return p.then(function(){ sendSets(); b.read=x.read=true; SEND.cid="ps4"; sendPlanAll();
      OUT.rom.race=[view(a),view(b),view(x)]; });
  });
});
/* A sheet that LISTS a track beats the sheet the track's name resembles: Collection.cue lists
   "Game (Track 1).bin", whose name ties it to Game.cue. */
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=null;
  sinfo("ps4",[{id:"internal",free:9e11}],{PCSX20007:{v:"1"},DCST00001:{v:"1"}});
  var cc='FILE "Game (Track 1).bin" BINARY\n  TRACK 01 MODE2/2352\n', gc='FILE "Game (Track 2).bin" BINARY\n  TRACK 01 MODE2/2352\n';
  var k=pick("Collection.cue",cc.length,[[0,hexOf(cc)]]), g=pick("Game.cue",gc.length,[[0,hexOf(gc)]]),
      t1=pick("Game (Track 1).bin",31457280,[[0,"00ffffffffffffffffffff00"]]), t2=pick("Game (Track 2).bin",31457280,[[0,"00ffffffffffffffffffff00"]]);
  return readAll([k,g,t1,t2]).then(function(){
    sendSets(); [k,g,t1,t2].forEach(function(z){ z.read=true; }); SEND.cid="ps4"; sendPlanAll();
    OUT.rom.listed=[view(k),view(g),view(t1),view(t2)]; });
});
/* B1 ask: the generic lane. Bytes the classifier named never go to an emulator by their name. */
ch=ch.then(function(){ SEND.files=[]; SEND.catRoms=null;
  var pfs=pick("PS5 Game PPSA30552.iso",0x20000,PFS), big=pick("track.bin",31457280,[[0,"01"]]),
      txt=pick("error.bin",19,[[0,hexOf("<html>error</html>\n")]]), bad=pick("broken.pkg",0x200000,[[0,"0102030405"]]);
  return readAll([pfs,big,txt,bad]).then(function(){
    [pfs,big,txt,bad].forEach(function(z){ z.read=true; });
    sinfo("ps5",[{id:"internal",free:9e11}],{PPSA97358:{v:"1"}});
    OUT.ask={pfs5:plan("ps5",pfs)};
    sinfo("ps4",[{id:"internal",free:9e11}],{PCSX20007:{v:"1"},RPCS30010:{v:"1"}});
    OUT.ask.big=plan("ps4",big); OUT.ask.txt=plan("ps4",txt); OUT.ask.pkg=plan("ps4",bad); });
});
/* B3: an image whose format's magic is not proven - PFSC bytes under a .ffpkg name - goes as before */
ch=ch.then(function(){ SEND.files=[]; var u=pick("game.ffpkg",0x20000,PFSC);
  return sendAnalyze(u).then(function(){ u.read=true; SEND.drive="";
    sinfo("ps5",[{id:"ext1",free:9e11}],{}); OUT.unverified=plan("ps5",u); }); });
/* B8 */
ch=ch.then(function(){ SEND.files=[];
  var a=pick("set.rar",52428800,[[0,"526172211a0700"]],["set.r00","set.r01"]);
  var r0=SEND.files[0], r1=SEND.files[1];
  r0.f=new FakeFile("set.r00",52428800,[[0,"00"]]); r1.f=new FakeFile("set.r01",52428800,[[0,"00"]]);
  var z=pick("Release.7z",1048576,[[0,"377abcaf271c"]]);
  return sendAnalyze(a).then(function(){ return sendAnalyze(r0); }).then(function(){ return sendAnalyze(r1); })
    .then(function(){ return sendAnalyze(z); }).then(function(){
      sendGroupVolumes(); SEND.cid="ps5"; [a,r0,r1,z].forEach(function(x){ x.read=true; sendPlan(x); });
      OUT.arc={rar:view(a),r0:view(r0),grouped:[r0.inGroup,r1.inGroup,a.inGroup],label:sendLabel(a),seven:view(z),
               pending:sendPending().length}; });
});
/* A3.11 / C3 (REWRITTEN 4.0.4): the PC lists two archives - 4.0.3 drew a line for them - and two misplaced files */
ch=ch.then(function(){
  state.libArchives=[{name:"Game.part1.rar",root:"C:\\X",size:1,parts:3,title_id:""},"Other.7z"];
  state.libMisplaced=["Lost.pkg","Lost2.ffpkg"]; state.libMainRoot="C:\\Mutant Shop";
  OUT.lib={both:libNotesHtml(["C:\\Mutant Shop\\Games"])};
  state.libMainRoot=""; OUT.lib.derived=libNotesHtml(["D:\\Mutant Shop\\Games"]);
  state.libMisplaced=[]; OUT.lib.arcOnly=libNotesHtml(["C:\\Mutant Shop\\Games"]);
  state.libArchives=[]; OUT.lib.none=libNotesHtml(["C:\\Mutant Shop\\Games"]);
});
/* labels - by their KEYS (in English "PS5 game" also reads as "PS5" + "game"; a translation does not) */
var KEEP={b:I18N_EN.send_kind_ps5_base,u:I18N_EN.send_kind_ps5_update,d:I18N_EN.send_kind_ps5_dlc};
I18N_EN.send_kind_ps5_base="<ps5 base>"; I18N_EN.send_kind_ps5_update="<ps5 update>"; I18N_EN.send_kind_ps5_dlc="<ps5 dlc>";
OUT.label=[sendLabel({kind:"pkg",meta:{plat:"ps5",cat:"base",title:"T",tid:"PPSA1"}}),
           sendLabel({kind:"pkg",meta:{plat:"ps5",cat:"update",tid:"PPSA1",ver:"01.1"}}),
           sendLabel({kind:"pkg",meta:{plat:"ps5",cat:"dlc"}}),
           sendLabel({kind:"pkg",meta:{plat:"ps4",cat:"base",tid:"CUSA1"}})];
I18N_EN.send_kind_ps5_base=KEEP.b; I18N_EN.send_kind_ps5_update=KEEP.u; I18N_EN.send_kind_ps5_dlc=KEEP.d;
/* folders */
OUT.folder={};
FC.forEach(function(f){ OUT.folder[f[0]]=sendFolderKind(f[1],f[2]).kind; });
ch=ch.then(function(){
  function fitems(top,sfo){ var x={id:++SEND.seq,name:"param.sfo",rel:top+"/sce_sys/param.sfo",size:sfo.length/2,
    f:new FakeFile("param.sfo",sfo.length/2,[[0,sfo]]),kind:"appdir",meta:{dump:true},read:true};
    var y={id:++SEND.seq,name:"eboot.bin",rel:top+"/eboot.bin",size:10,kind:"appdir",meta:{dump:true},read:true};
    return [x,y]; }
  var sd=fitems("CUSA90004_SAVE",SD), gd=fitems("Some Dump",GD);
  return sendFolderFacts("CUSA90004_SAVE",sd).then(function(){ return sendFolderFacts("Some Dump",gd); }).then(function(){
    OUT.folderFacts={sd:[sd[0].kind,sd[0].why,sd[0].meta.tid],gd:[gd[0].kind,gd[0].why||"",gd[0].meta.tid]};
    sinfo("ps4",[{id:"internal",free:9e11}],{}); sinfo("ps5",[{id:"internal",free:9e11}],{});
    OUT.dumpPs4=plan("ps4",gd[1]); OUT.dumpPs5=plan("ps5",gd[1]);
  });
});
/* B7: the catalogue never holds up a plan. Its request is left hanging; the console's answer plans
   with SEND_ROMS, and the catalogue re-plans when it arrives. */
ch=ch.then(function(){
  SEND.files=[]; SEND.catRoms=null; SEND.catP=null; SEND.info={}; SEND.cid="ps5";
  var release=null, keepApi=apiAt;
  apiAt=function(){ return new Promise(function(ok){ release=ok; }); };
  var it={id:++SEND.seq,name:"x.iso",size:1000,kind:"rom",meta:{},read:true,st:""}; SEND.files.push(it);
  var timer=new Promise(function(ok){ setTimeout(function(){ ok("waited"); },1500); });
  return Promise.race([sendInfo(true),timer]).then(function(r){
    OUT.info={answered:r!=="waited"&&!!(r&&r.ok),asked:!!release,before:view(it)};
    if(release) release({items:[{title_id:"PPSA90001",platform:"PS5",title:"Catalogued",rom_homes:{"iso":"/data/Catalogued/games"}}]});
    return new Promise(function(ok){ setTimeout(ok,50); });
  }).then(function(){ OUT.info.after=view(it); apiAt=keepApi; });
});
/* ...and a catalogue that arrives BEFORE the console has answered plans nothing on its own: the
   console's answer plans with it (no "no emulator installed" while the installed list is unknown). */
ch=ch.then(function(){
  SEND.files=[]; SEND.catRoms=null; SEND.catP=null; SEND.info={}; SEND.cid="ps5";
  var keepApi=apiAt, keepSend=XMLHttpRequest.prototype.send;
  apiAt=function(){ return Promise.resolve({items:[{title_id:"PPSA90001",platform:"PS5",title:"Catalogued",rom_homes:{"iso":"/data/Catalogued/games"}}]}); };
  XMLHttpRequest.prototype.send=function(){ var x=this; setTimeout(function(){ keepSend.call(x); },60); };
  var it={id:++SEND.seq,name:"x.iso",size:1000,kind:"rom",meta:{},read:true,st:""}; SEND.files.push(it);
  var p=sendInfo(true);
  return new Promise(function(ok){ setTimeout(ok,15); }).then(function(){
    OUT.info2={early:view(it),cat:!!SEND.catRoms};
    return p;
  }).then(function(){ OUT.info2.after=view(it); apiAt=keepApi; XMLHttpRequest.prototype.send=keepSend; });
});
/* ...and the catalogue re-plans for the console chosen WHEN IT ARRIVES, once that console has answered -
   not for the one whose sendInfo asked for it. Each console answers with its own installed list, or not
   at all (held). */
function consoleAnswers(lists,held){ return function(){ var x=this, cid=x.u.indexOf("10.9.9.4")>=0?"ps4":"ps5";
  if(held[cid]) return;
  x.responseText=/\/api\/installed/.test(x.u)?JSON.stringify({installed:lists[cid]||[]}):JSON.stringify({ok:true});
  Promise.resolve().then(function(){ if(x.onload) x.onload(); }); }; }
function tick(ms){ return new Promise(function(ok){ setTimeout(ok,ms||20); }); }
/* (1) the PS5 answered and asked for the catalogue; the person switched to the PS4 (the console chip:
   SEND.cid, sendInfo(), sendPlanAll()), which has not answered yet: its installed list is unknown, so
   no plan says "no emulator installed" - not at the switch, not when the catalogue arrives */
ch=ch.then(function(){
  SEND.files=[]; SEND.catRoms=null; SEND.catP=null; SEND.info={}; SEND.cid="ps5";
  var release=null, keepApi=apiAt, keepSend=XMLHttpRequest.prototype.send;
  apiAt=function(){ return new Promise(function(ok){ release=ok; }); };
  XMLHttpRequest.prototype.send=consoleAnswers({ps5:["PPSA97358"]},{ps4:true});
  var it={id:++SEND.seq,name:"x.iso",size:1000,kind:"rom",meta:{},read:true,st:""}; SEND.files.push(it);
  OUT.cb={};
  /* raced with a timer: a sendInfo that waited for the catalogue would hold this run up, not end it */
  return Promise.race([sendInfo(true),tick(1500)]).then(function(){
    OUT.cb.ps5=view(it);
    SEND.cid="ps4"; sendInfo(); sendPlanAll(); OUT.cb.switched=view(it);
    if(release) release({items:[{title_id:"PPSA97358",platform:"PS5",title:"XPSemu",rom_homes:{"iso":"/data/xemu"}}]});
    return tick();
  }).then(function(){ OUT.cb.unanswered=view(it); OUT.cb.asked=!!release; apiAt=keepApi; XMLHttpRequest.prototype.send=keepSend; });
});
/* (2) the PS4 answered a moment ago; the person switched to the PS5, which does not answer, and back:
   the catalogue the PS5's sendInfo asked for re-plans for the PS4 */
ch=ch.then(function(){
  SEND.files=[]; SEND.catRoms=null; SEND.catP=null; SEND.info={};
  var release=null, keepApi=apiAt, keepSend=XMLHttpRequest.prototype.send;
  apiAt=function(){ return new Promise(function(ok){ release=ok; }); };
  XMLHttpRequest.prototype.send=consoleAnswers({},{ps5:true});
  sinfo("ps4",[{id:"internal",free:9e11}],{CATA00004:{v:"1"}});
  var it={id:++SEND.seq,name:"x.iso",size:1000,kind:"rom",meta:{},read:true,st:""}; SEND.files.push(it);
  SEND.cid="ps5"; sendInfo(true);
  SEND.cid="ps4"; sendInfo(); sendPlanAll();
  OUT.cb.back=view(it);
  if(release) release({items:[{title_id:"CATA00004",platform:"PS4",title:"Catalogued4",rom_homes:{"iso":"/data/Catalogued4/games"}}]});
  OUT.cb.asked2=!!release;
  return tick().then(function(){ OUT.cb.answered=view(it); apiAt=keepApi; XMLHttpRequest.prototype.send=keepSend; });
});
ch.then(done,function(e){ OUT.error=String(e&&e.stack||e); done(); });
""".replace("__FC__", json.dumps(fc)).replace("__SD__", json.dumps(sfo_sd.hex())) \
        .replace("__GD__", json.dumps(sfo_gd.hex())).replace("__IMG__", json.dumps(runs_of(image_ok))) \
        .replace("__PFS__", json.dumps(runs_of(pfs_iso))).replace("__PFSC__", json.dumps(runs_of(pfsc_ffpkg))) \
        .replace("__ARM__", json.dumps({"size": len(arm_elf), "runs": runs_of(arm_elf)}))
    out2, why = run_node(body, en, script2)
    if not ok(out2 is not None and "error" not in out2, "Send's plans run in node",
              why or (out2 or {}).get("error")):
        return 1

    # B6
    fat = out2["fat"]
    fat_sentence = en.get("send_fat32_4gb", "?").replace("{drive}", "USB stick")
    ok(fat["big_fat"]["err"] == fat_sentence and fat["edge_fat"]["err"] == fat_sentence
       and not fat["big_exfat"]["err"] and not fat["max_fat"]["err"]
       and fat["max_fat"]["dest"] == "/mnt/usb0/homebrew/g.ffpkg",
       "B6: a file of 4 GiB or more is refused for a FAT32 drive, 4 GiB - 1 byte is not",
       repr({k: (fat[k]["err"], fat[k]["dest"]) for k in ("big_fat", "edge_fat", "big_exfat", "max_fat")}))
    pkd = [(fat[k]["err"], fat[k]["dest"]) for k in ("pkg_big", "pkg_edge", "pkg_max")]
    ok(pkd == [("", "/mnt/ext1/pkg-mutant-shop/g.pkg"), ("", "/mnt/ext1/pkg-mutant-shop/g.pkg"),
               ("", "/mnt/usb0/pkg-mutant-shop/g.pkg")],
       "B6: a package staged off a full internal drive goes to a drive that holds it - never FAT32 from 4 GiB on, "
       "FAT32 when it has the most room for 4 GiB - 1", repr(pkd))
    dc = fat["dc"]

    def usb_opt(d):
        o = [x for x in d["opts"] if x[0] == "usb0"]
        return o[0] if o else ["", "", None]
    note = en.get("drive_fat32_note", "?")
    ok([dc[k]["pick"] for k in ("big", "edge", "max")] == ["ext1", "ext1", "usb0"]
       and note in usb_opt(dc["edge"])[1] and note in usb_opt(dc["max"])[1]
       and usb_opt(dc["big"])[2] is True and usb_opt(dc["edge"])[2] is True and usb_opt(dc["max"])[2] is False,
       "B6: the drive picker says FAT32, marks it too small from 4 GiB on and never picks it for such a "
       "backup (a FAT32 drive listed first, the internal drive full) - 4 GiB - 1 it picks", repr(dc))

    # B7
    rom = out2["rom"]
    up = "/data/pkg-mutant-shop/uploads"
    ok(rom["iso"]["dest"] == "/data/PCSX2/games/game.iso" and rom["bios"]["dest"] == "/data/PCSX2/bios/SCPH-70012.bin"
       and not any("/data/../etc" in x for x in rom["catRoms"]) and rom["rvz"]["dest"] == "/data/porpoise/game.rvz"
       and rom["oldCat"]["dest"] == "/data/porpoise/game.rvz",
       "B7: the catalogue's rom_homes decide where a game image goes (SEND_ROMS the fallback; only /data homes)",
       repr(rom))
    none_note = en.get("send_no_emulator", "?").replace("{console}", "PS5")
    ok(rom["none"]["note"] == none_note and rom["none"]["dest"] == up + "/game.iso",
       "B7: with no emulator installed it says so and the file goes to the chosen folder", repr(rom["none"]))
    bn = rom["biosNoHome"]
    ok(bn["note"] == "" and bn["dest"] == up + "/SCPH-70012.bin" and not bn["err"],
       "B7: a BIOS with no BIOS home takes the folder the person picks - and nothing claims no emulator is "
       "installed (PS5SX2 is)", repr(bn))

    def dests(xs):
        return [x.get("dest") for x in xs]

    def notes(xs):
        return [x.get("note") for x in xs]
    m3 = rom.get("m3u") or []
    mm = "/data/PCSX2/games/Multi/"
    ok(dests(m3) == [mm + "Multi.m3u", mm + "Multi (Disc 1).chd", mm + "Multi (Disc 2).chd"] and notes(m3) == ["", "", ""],
       "B7: a disc set is planned as one - an .m3u goes where its discs go (B7's PS5SX2 homes name no .m3u), "
       "one folder, no false note", repr(m3))
    cue = rom.get("cue") or []
    gg = "/data/Resonance/games/Game/"
    ok(rom.get("trackFt") == ["unknown", "file", "retro_track"] and
       dests(cue) == [gg + "Game.cue", gg + "Game (Track 1).bin", gg + "Game (Track 2).wav", gg + "Game (Track 3).bin"]
       and notes(cue) == [""] * 4 and all(x.get("kind") == "rom" for x in cue),
       "B7: a .cue and every track of it - an audio track the classifier leaves a plain file, a track named "
       "like the sheet but not listed in it - go to the ONE emulator that reads both (SEND_ROMS: Resonance, "
       "not PS4SX2)", "%r %r" % (rom.get("trackFt"), cue))
    sg = rom.get("saga") or []
    ss = "/data/Resonance/games/Saga/"
    ok(dests(sg) == [ss + "Saga.m3u", ss + "Saga (Disc 1).cue", ss + "Saga (Disc 2).cue", ss + "Saga (Disc 1).bin",
                     ss + "Saga (Disc 2).bin"],
       "B7: sets nest - an .m3u of .cue sheets and their tracks is one folder named after the .m3u, "
       "whatever order they were picked in", repr(dests(sg)))
    mo, mb = rom.get("m3uOther") or [], rom.get("m3uBack") or []
    ok(dests(mo) == [up + "/Multi/Multi.m3u", up + "/Multi/Multi (Disc 1).chd", up + "/Multi/Multi (Disc 2).chd"]
       and dests(mb) == dests(m3),
       "B7: a home chosen on one row of a set is the whole set's - 'Other folder' too, and it stays chosen",
       "%r %r" % (dests(mo), dests(mb)))
    mu = up + "/Multi/"
    multi_names = ["Multi.m3u", "Multi (Disc 1).chd", "Multi (Disc 2).chd"]
    ne = rom.get("noEmu") or []
    ok(dests(ne) == [mu + n for n in multi_names] and notes(ne) == [none_note] * 3
       and all(not x.get("homes") for x in ne),
       "B7: a disc set whose emulator is not installed is offered no home - every file of it says so, and "
       "the set goes to the chosen folder together (PS5SX2 only in the catalogue, Porpoise installed)", repr(ne))
    sw = rom.get("sw") or {}
    pc, s4 = "/data/PCSX2/games/", "/data/PS4SX2/roms/"
    want_p5 = [pc + "Multi/" + n for n in multi_names] + [pc + "Solo.iso", up + "/Typed.iso"]
    none4 = en.get("send_no_emulator", "?").replace("{console}", "PS4")
    ok(sw.get("kinds") == ["retro_set", "retro_disc", "retro_disc", "disc_iso", "disc_iso"]
       and dests(sw.get("ps5") or []) == want_p5 and notes(sw.get("ps5") or []) == [""] * 5
       and dests(sw.get("unknown") or []) == want_p5 and notes(sw.get("unknown") or []) == [""] * 5
       and dests(sw.get("ps4") or []) == [s4 + "Multi/" + n for n in multi_names] + [s4 + "Solo.iso", up + "/Typed.iso"]
       and notes(sw.get("ps4") or []) == [""] * 5 and sw.get("own") == [False, False, False, False, True]
       and none4 not in notes(sw.get("unknown") or []),
       "B7: a home chosen on one console, then another console: kept while that console's installed titles "
       "are unknown (no 'no emulator' claim); once it has answered without that emulator the set and a "
       "single file take its own first home - the folder the person typed stays theirs",
       "%r" % dict((k, dests(v) if isinstance(v, list) and v and isinstance(v[0], dict) else v) for k, v in sw.items()))
    jn = rom.get("joined") or []
    rs = "/data/Resonance/games/Game/"
    ok(rom.get("alone") == s4 + "Game (Track 1).bin" and dests(jn) == [rs + "Game (Track 1).bin", rs + "Game.cue"],
       "B7: a track planned on its own, then its sheet picked - the track leaves its first automatic home "
       "(PS4SX2) and goes where the set goes (Resonance reads both)", "%r %r" % (rom.get("alone"), dests(jn)))
    lt = rom.get("late") or []
    ok(dests(lt) == [mu + n for n in multi_names],
       "B7: a file of the set picked after the set's home was chosen ('Other folder') goes there too",
       repr(dests(lt)))
    ap, cv = rom.get("apart") or [], rom.get("converge") or []
    cdirs = set(d.rsplit("/", 1)[0] for d in dests(cv))
    ok(ap == ["/data/Second/games/Multi (Disc 1).chd", up + "/Multi (Disc 2).chd", False]
       and len(cv) == 3 and len(cdirs) == 1 and cdirs <= {"/data/Second/games/Multi", up + "/Multi"},
       "B7: two discs given different homes on their own rows, then their .m3u picked - the set takes ONE "
       "home", "%r %r" % (ap, dests(cv)))
    rf = rom.get("refused") or []
    wrong_arch = en.get("send_elf_wrong_arch", "?")

    def refused_out(x):
        return ((x.get("ft") or {}).get("why") == "send_elf_wrong_arch" and x.get("why") == "send_elf_wrong_arch"
                and x.get("err") == wrong_arch and x.get("kind") == "file" and "set" not in (x.get("meta") or {}))
    ok(len(rf) == 3 and dests(rf[:2]) == [rs + "Game.cue", rs + "Game (Track 1).bin"] and notes(rf[:2]) == ["", ""]
       and refused_out(rf[2]),
       "B7: a file the page refuses never joins a set, though the sheet names it - an AArch64 program named "
       "like a track keeps its sentence, and its .iso does not tip the set from Resonance to PS4SX2", repr(rf))
    rc = rom.get("race") or []
    ok(rom.get("raceEarly") == [False, False] and len(rc) == 3
       and dests(rc[:2]) == [rs + "Game.cue", rs + "Game (Track 1).bin"] and refused_out(rc[2]),
       "B7: a set formed while picked files are still being read takes them only once their own bytes are "
       "read - the track joins, the refused program never does", "%r %r" % (rom.get("raceEarly"), rc))
    ls = rom.get("listed") or []
    rr = "/data/Resonance/games/"
    ok(len(ls) == 4 and ((ls[2].get("ft") or {}).get("facts") or {}).get("set") == "Game.cue"
       and dests(ls) == [rr + "Collection/Collection.cue", rr + "Game/Game.cue", rr + "Collection/Game (Track 1).bin",
                         rr + "Game/Game (Track 2).bin"],
       "B7: a sheet that lists a track beats the sheet the track's name resembles (Collection.cue lists "
       "'Game (Track 1).bin')", repr(dests(ls)))
    ask = out2["ask"]
    pf, pk_ = ask["pfs5"], ask["pkg"]
    ok((pf.get("ft") or {}).get("kind") == "image_pfs" and (pf.get("ft") or {}).get("action") == "ask"
       and pf["kind"] == "file" and pf["dest"] == up + "/PS5 Game PPSA30552.iso" and not pf["note"]
       and ask["txt"]["kind"] == "file" and ask["txt"]["dest"] == up + "/error.bin"
       and "header_unreadable" in ((pk_.get("ft") or {}).get("warns") or [])
       and pk_["kind"] == "file" and pk_["dest"] == up + "/broken.pkg"
       and ask["big"]["kind"] == "rom" and ask["big"]["dest"] == "/data/PS4SX2/roms/track.bin",
       "B1 ask: what the classifier named - image bytes under an .iso name, text named .bin, a package it "
       "cannot read - goes to the folder the person picks; only a nameless disc-shaped file keeps its "
       "emulator", repr(ask))
    inf = out2.get("info") or {}
    ok(inf.get("answered") and inf.get("asked") and (inf.get("before") or {}).get("dest") == up + "/x.iso"
       and (inf.get("before") or {}).get("note") == none_note
       and (inf.get("after") or {}).get("dest") == "/data/Catalogued/games/x.iso" and not (inf.get("after") or {}).get("note"),
       "B7: the catalogue never holds up a plan - the console's answer plans with SEND_ROMS, and the "
       "catalogue re-plans when it arrives", repr(inf))
    i2 = out2.get("info2") or {}
    ok(i2.get("cat") and (i2.get("early") or {}).get("dest") == "" and (i2.get("early") or {}).get("note") == ""
       and (i2.get("after") or {}).get("dest") == "/data/Catalogued/games/x.iso" and not (i2.get("after") or {}).get("note"),
       "B7: a catalogue that arrives before the console has answered plans nothing on its own - no "
       "'no emulator installed' while the installed list is unknown; the console's answer plans with it", repr(i2))
    cb = out2.get("cb") or {}
    ok(cb.get("asked") and (cb.get("ps5") or {}).get("dest") == "/data/xemu/x.iso"
       and (cb.get("switched") or {}).get("dest") == up + "/x.iso" and (cb.get("switched") or {}).get("note") == ""
       and (cb.get("unanswered") or {}).get("dest") == up + "/x.iso" and (cb.get("unanswered") or {}).get("note") == "",
       "B7: a console chosen that has not answered yet - no 'no emulator installed' at the switch, nor when "
       "the catalogue the other console asked for arrives", repr(cb))
    ok(cb.get("asked2") and (cb.get("back") or {}).get("note") == none4 and (cb.get("back") or {}).get("dest") == up + "/x.iso"
       and (cb.get("answered") or {}).get("dest") == "/data/Catalogued4/games/x.iso" and not (cb.get("answered") or {}).get("note"),
       "B7: the catalogue re-plans for the console chosen when it arrives (the PS4, answered) - not only for "
       "the one whose request asked for it (the PS5, silent)", repr(cb))
    u = out2.get("unverified") or {}
    ok(u.get("kind") == "backup" and not u.get("err") and not u.get("note")
       and u.get("dest") == "/mnt/ext1/homebrew/game.ffpkg"
       and "image_magic_unverified" in ((u.get("ft") or {}).get("warns") or [])
       and "unverified" not in (u.get("meta") or {}),
       "B3: an image whose format's magic is not proven goes to the watch folder as before - the warning "
       "kept in its verdict, no refusal, no note", repr(u))

    # B8
    arc = out2["arc"]
    unpack = en.get("send_archive_unpack", "?")
    ok(arc["rar"]["err"] == unpack and arc["seven"]["err"] == unpack and arc["grouped"] == [True, True, False]
       and arc["pending"] == 0 and en.get("gp_parts_count", "?").replace("{n}", "3") in arc["label"],
       "B8: an archive is refused and a multi-volume set is one row", repr(arc))

    # A3.11 / C3 (REWRITTEN 4.0.4: the archive line is gone - this pinned it drawn; the misplaced half is as it was)
    lib = out2["lib"]
    a_line = en.get("lib_archives_note", "?").replace("{n}", "2")
    m_line = en.get("lib_misplaced_note", "?").replace("{n}", "2").replace("{root}", "C:\\Mutant Shop")
    d_line = en.get("lib_misplaced_note", "?").replace("{n}", "2").replace("{root}", "D:\\Mutant Shop")
    ok(m_line in lib["both"] and "Lost.pkg, Lost2.ffpkg" in lib["both"] and d_line in lib["derived"] and lib["none"] == "",
       "A3.11: the library's misplaced-file line (and none when the PC sends none)", repr(lib))
    arc = [w for w in (a_line, "Game.part1.rar", "Other.7z", "archive", "unpack") if w in lib["both"] + lib["derived"]]
    ok(not arc and lib["arcOnly"] == "" and lib["both"].count('class="libnote') == 1,
       "C3: no line for an archive - not beside the misplaced line and not alone - though the PC lists two", repr((arc, lib)))
    pins = ["state.libArchives=(r.archives instanceof Array)?r.archives:[];",
            "state.libMisplaced=(r.misplaced instanceof Array)?r.misplaced:[];",
            "libNotesHtml(s.local_paths||[]);",
            "if(state.libMisplaced.length) updateSrcBar();"]
    ok(all(p in src for p in pins) and "state.libArchives.length" not in src,
       "C3: loadLibrary keeps both lists, the source bar draws the misplaced line (an empty library too) - and an "
       "archive alone shows no summary", [p for p in pins if p not in src] + (["state.libArchives.length"] if
                                                                              "state.libArchives.length" in src else []))

    # labels
    lab = out2["label"]
    ok(lab[0].startswith("<ps5 base>") and lab[1].startswith("<ps5 update>") and lab[2].startswith("<ps5 dlc>")
       and lab[3].startswith("PS4 " + en.get("snd_cat_game", "?")),
       "sendLabel: a PS5 game / update / add-on by name", repr(lab))

    # folders
    want_f = {}
    for c in folder_cases:
        k = c["expect"]["kind"]
        want_f[c["id"]] = "folder_dump_ps4" if k == "savedata" else k     # needs the param.sfo: below
    ok(out2["folder"] == want_f, "folders: a picked folder is classified by its markers as classify_folder does",
       "%r, want %r" % (out2["folder"], want_f))
    ff = out2["folderFacts"]
    ok(ff["sd"] == ["file", "send_savedata", "CUSA90004"] and ff["gd"] == ["appdir", "", "CUSA90007"],
       "folders: a dump's param.sfo gives its title id, and save data is kept with its reason", repr(ff))
    ok(out2["dumpPs4"]["err"] == en.get("send_folder_on_ps4") and not out2["dumpPs5"]["err"]
       and out2["dumpPs5"]["dest"] == "/mnt/ext1/homebrew/Some Dump/eboot.bin",
       "folders: a PS4 game dump is refused for a PS4, mounted on a PS5",
       "%r %r" % (out2["dumpPs4"], out2["dumpPs5"]))

    # ---- B3 lists, i18n -------------------------------------------------------------------------
    voc = doc["_vocabulary"]
    mf = re.search(r"^var MOUNT_FMTS=\{([^}]*)\};", src, re.M)
    keys = sorted("." + k.split(":")[0] for k in mf.group(1).split(",")) if mf else []
    sb = re.search(r"^var SEND_BACKUP=/\\\.\(([^)]*)\)\$/i;", src, re.M)
    sbx = sorted("." + x for x in sb.group(1).split("|")) if sb else []
    ok(keys == sorted(voc["mount_exts"]) and sbx == sorted(voc["mount_exts"]),
       "B3: the page's mount lists are the four real image formats (no .iso, .img, .fpkg, .ffpfsx)",
       "%r %r" % (keys, sbx))
    # (4.0.4, C3: lib_archives_note left this list - nothing says it any more)
    whys = set(voc["why_keys"]) | {"send_fat32_4gb", "drive_fat32_note", "send_folder_on_ps4", "send_no_emulator",
                                   "send_kind_ps5_base", "send_kind_ps5_update", "send_kind_ps5_dlc",
                                   "lib_misplaced_note"}
    ok(all(k in en for k in whys), "i18n: every why the classifier can give has its sentence",
       sorted(k for k in whys if k not in en))
    ok(en.get("send_sidecar_kept") == "This file goes with a game or an app and is not sent on its own. "
       "It stays on this PC.", "i18n: send_sidecar_kept says why a file that goes with a game stays",
       repr(en.get("send_sidecar_kept")))

    check_send_lane(src, en)

    print("test_send_analyze: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
