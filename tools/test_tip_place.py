#!/usr/bin/env python3
"""A tooltip never stands over its control (4.0.3, CONTRACT 3.2) - run, not read.

The page's own HOVER TIPS block, lifted out of web/index.html and run in node with a DOM small enough to read (rectangles a case
places, a tip box as tall as a case says, a clock that moves when a case says), against:

  * every place a tile, a game row and a header button can stand on a 1280x720 and a 1920x1080 screen, under a 600px tip and a
    150px one: the tip never meets its control, stays on the screen, is cut to the room beside the control and is never a sliver -
    where there is no room for two lines there is no tip;
  * an open tile shows none, to a pointer or to a D-pad; nor a verb inside a tile, nor a game row's button;
  * it waits for the pointer (350ms, 500ms on a console's stick) or the focus (600ms) to rest; a key, a click, a scroll and a focus
    that leaves take it away, and one on its way too; from one line of a tile to another it neither goes nor comes back;
  * a line of the Updates drawer that is whole on screen has none, and a cut one's tip never covers its row's button - while an
    inline control whose words are its tip keeps it;
  * a control redrawn away or hidden while its tip waits shows none (it measures as nothing, and its tip came up in the top-left
    corner with the words of a control that was gone).

Each case is then run again with its fix taken out (one exact edit of the block), and must go red.

    python tools/test_tip_place.py             # the node checks
    python tools/test_tip_place.py --browser   # ...and the real page in headless Chrome or Edge (every http(s) request it makes is
                                               # refused before it leaves): every tile of the panel hovered with a real pointer on
                                               # four screens, with its own tip, then with a 1,800-character one under the style
                                               # sheet and with the sheet's height clamp taken off; an open tile's verb and name,
                                               # by pointer and by focus; each row of GTA VI's own panel and its buttons - and the
                                               # long tips once more on a copy of the page with the old pinned placement back,
                                               # where they must cover their tiles
"""
# What was broken, once each, and the first check that went red (each edit is in P_SWEEP and P_STATES below and is made again on
# every pass - `-v` prints what each one turns red; the style sheet's parts are each taken out on every pass too):
# PERTURBED: show, the placement of 4.0.2 back (above, else below, else pinned to the screen's bottom edge) -> "1280x720, a 600px tip: it never meets its control..."
# PERTURBED: show, if(room<Math.max(48,16+2*lh)){ hide(); return; } gone -> "...and is never a sliver" (every screen)
# PERTURBED: show, the room for two lines read as 48px whatever the line -> "1920x1080, ...and is never a sliver" (a television's 17.55px lines)
# PERTURBED: show, the open tile's return gone -> "an open tile shows no tip"
# PERTURBED: owner, if(quiet(n)) return null; gone -> "no tip for a verb or a game row's button"
# PERTURBED: ownerOuter, if(quiet(n)) return null; gone -> "no tip for a verb or a game row's button"
# PERTURBED: soon, the tip shown at once -> "it waits for the pointer to rest"
# PERTURBED: mouseover, 500ms on a console made 350ms -> "it waits for the pointer to rest"
# PERTURBED: focusin, 600ms made 350ms -> "it waits for the pointer to rest"
# PERTURBED: keydown listener gone -> "a key takes it away, and one on its way"
# PERTURBED: mouseout, the same-owner test gone -> "from one line of a tile to another it neither goes nor comes back"
# PERTURBED: show, the whole-line return gone -> "a line of the Updates drawer that is whole on screen has none"
# PERTURBED: show, anchor(t) made t -> "...and a cut one's tip never covers its row's button"
# PERTURBED: focusout hides without cancelling -> "a focus that leaves takes one on its way too"
# PERTURBED: click hides without cancelling -> "a click takes one on its way too"
# PERTURBED: show, the whole-line rule without t.clientWidth>0 -> "...while an inline control whose words are its tip keeps it"
# PERTURBED: show, if(r.right<=r.left && r.bottom<=r.top) return; gone -> "a control redrawn away or hidden while its tip waits shows none"
# PERTURBED: the style sheet without each part of the .tipbox clamp (max-height twice, overflow, -webkit-box, its orient, its ten
#   lines), without the television's 13px/340px, or without a phone's display:none -> "...and the check notices ... taken out"
# PERTURBED: (--browser) the 4.0.2 placement back in a copy of the page -> "--browser: the check notices the old pinned placement"
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault("PMS_TEST_MODE", "1")
os.environ.setdefault("PMS_CONFIG", os.path.join(tempfile.mkdtemp(prefix="pms-tips-"), "config.json"))
import test_phb_lanes as L  # noqa: E402  (ok, run_js, the page as node reads it)

ok = L.ok
PAGE = os.path.join(ROOT, "web", "index.html")
HEAD = "/* ============================ HOVER TIPS"


def tips_block(page):
    """The HOVER TIPS block: the (function(){ ... })(); after its heading, matched by braces over the code with strings and
    comments blanked. "" when it is not there."""
    at = page.js.find(HEAD)
    if at < 0:
        return ""
    s = page.js.find("(function(){", at)
    if s < 0:
        return ""
    b = page.code.index("{", s)
    e = page._span(b)
    if e < 0 or page.js[e:e + 4] != "})()":
        return ""
    return page.js[s:e + 5] if page.js[e + 4:e + 5] == ";" else page.js[s:e + 4] + ";"


# =================================================================================================
# THE WORLD THE BLOCK RUNS IN
# =================================================================================================
PRELUDE = r"""
var OUT={};
var NOW=0, TIMERS=[], TID=0;
setTimeout=function(f,ms){ var id=++TID; TIMERS.push({id:id,f:f,at:NOW+(ms||0)}); return id; };
clearTimeout=function(id){ TIMERS=TIMERS.filter(function(x){ return x.id!==id; }); };
function advance(ms){
  var end=NOW+ms;
  for(var g=0; g<10000; g++){
    TIMERS.sort(function(a,b){ return (a.at-b.at)||(a.id-b.id); });
    var x=TIMERS[0]; if(!x || x.at>end) break;
    TIMERS.shift(); if(x.at>NOW) NOW=x.at; x.f();
  }
  NOW=end;
}
var _D=Date; Date=function(){ return new _D(NOW); }; Date.now=function(){ return NOW; };
var PROFILE={ps5:false,platform:""}, _focusQuiet=false;
/* ---- elements: a class, a rectangle, a tip, words ---- */
function El(cls,rect,tip,text){
  this.attrs={}; if(cls) this.attrs["class"]=cls; if(tip!=null) this.attrs["data-tip"]=tip;
  this.parentNode=null; this.children=[]; this.rect=rect||null; this.style={}; this.textContent=text||"";
  this.clientWidth=0; this.scrollWidth=0; this.clientHeight=0; this.scrollHeight=0; this.reads=0; var s=this;
  this.classList={add:function(c){ if(!this.contains(c)) s.attrs["class"]=((s.attrs["class"]||"")+" "+c).replace(/^\s+/,""); },
    remove:function(c){ s.attrs["class"]=(" "+(s.attrs["class"]||"")+" ").split(" "+c+" ").join(" ").replace(/^\s+|\s+$/g,""); },
    contains:function(c){ return (" "+(s.attrs["class"]||"")+" ").indexOf(" "+c+" ")>=0; }};
}
El.prototype.getAttribute=function(k){ return (k in this.attrs)?this.attrs[k]:null; };
El.prototype.setAttribute=function(k,v){ this.attrs[k]=String(v); };
Object.defineProperty(El.prototype,"className",{get:function(){ return this.attrs["class"]||""; },set:function(v){ this.attrs["class"]=String(v); }});
El.prototype.appendChild=function(c){ c.parentNode=this; this.children.push(c); return c; };
El.prototype.getBoundingClientRect=function(){ this.reads++; var r=this.rect||{left:0,top:0,right:0,bottom:0};
  return {left:r.left,top:r.top,right:r.right,bottom:r.bottom,width:r.right-r.left,height:r.bottom-r.top}; };
/* ---- the tip box: as wide as the style sheet lets it be, as tall as the case says - or what its inline cut leaves of that ---- */
var TIP={w:300,h:150,lh:15.525}, BOX=null;
function TipBox(){ El.call(this,"",null,null,""); BOX=this; }
TipBox.prototype=Object.create(El.prototype);
Object.defineProperty(TipBox.prototype,"offsetWidth",{get:function(){ return TIP.w; }});
Object.defineProperty(TipBox.prototype,"offsetHeight",{get:function(){
  var h=TIP.h, m=parseFloat(this.style.maxHeight||""), n=parseInt(this.style.webkitLineClamp||"",10);
  if(n>0) h=Math.min(h,16+n*TIP.lh); if(m>0) h=Math.min(h,m); return Math.round(h); }});
var BODY=new El("body"), LIS={doc:{},win:{}};
var document={createElement:function(){ return new TipBox(); }, body:{appendChild:function(c){ return c; }},
              addEventListener:function(t,f){ (LIS.doc[t]=LIS.doc[t]||[]).push(f); }};
var window={innerWidth:1280,innerHeight:720, addEventListener:function(t,f){ (LIS.win[t]=LIS.win[t]||[]).push(f); },
            getComputedStyle:function(){ return {lineHeight:TIP.lh+"px"}; }};
function fire(t,target,related){ (LIS.doc[t]||[]).forEach(function(f){ f({type:t,target:target,relatedTarget:related||null}); }); }
function fireWin(t){ (LIS.win[t]||[]).forEach(function(f){ f({type:t}); }); }
function on(){ return !!(BOX && BOX.classList.contains("on")); }
function tipRect(){ if(!on()) return null; var l=parseFloat(BOX.style.left), t=parseFloat(BOX.style.top);
  return {left:l,top:t,right:l+BOX.offsetWidth,bottom:t+BOX.offsetHeight,h:BOX.offsetHeight,cut:!!BOX.style.maxHeight}; }
function meets(a,b){ return a.left<b.right && a.right>b.left && a.top<b.bottom && a.bottom>b.top; }
function rest(){ fire("keydown",BODY); advance(2000); }
/* a tile: its name, its line, its row of verbs with one verb; a game row: its words and its buttons */
function tile(x,y,w,h,open){
  var b=new El("row modtile phbtile tip "+(open?"conf open":"idle"),{left:x,top:y,right:x+w,bottom:y+h},"What it is \u2014 the one thing to know");
  b.n=b.appendChild(new El("n",{left:x+8,top:y+6,right:x+w-8,bottom:y+20}));
  b.m=b.appendChild(new El("m",{left:x+8,top:y+22,right:x+w-8,bottom:y+34}));
  var ch=b.appendChild(new El("ch",{left:x+8,top:y+22,right:x+w-8,bottom:y+h-4}));
  b.v=ch.appendChild(new El("b",{left:x+8,top:y+22,right:x+w/2,bottom:y+h-4},null,"Run"));
  var path=b.n.appendChild(new El(null,null,null,""));          /* (an <svg> child has no class of its own to read) */
  b.path=path; BODY.appendChild(b); return b;
}
function gameRow(x,y,w,h){
  var r=new El("row gpl tip",{left:x,top:y,right:x+w,bottom:y+h},"What it is \u2014 the one thing to know");
  var info=r.appendChild(new El("info",{left:x+8,top:y+6,right:x+w-180,bottom:y+h-6}));
  r.t=info.appendChild(new El("t",{left:x+8,top:y+6,right:x+w-180,bottom:y+24},null,"VI-Patch"));
  var acts=r.appendChild(new El("gacts",{left:x+w-170,top:y+8,right:x+w-8,bottom:y+40}));
  r.btn=acts.appendChild(new El("btn sm primary",{left:x+w-170,top:y+8,right:x+w-90,bottom:y+40},null,"Run"));
  BODY.appendChild(r); return r;
}
"""

SWEEP = r"""
/* EVERY PLACE: a tile, a game row and a header button, down the screen in 6px steps, at its left edge, middle and right edge -
   and something nearly as tall as the screen, beside which there is no room for a tip at all */
function sweep(vw,vh,H){
  /* (a television's tier: 13px at 1.35, 340px wide; else 11.5px, 300px) */
  window.innerWidth=vw; window.innerHeight=vh; TIP.h=H; TIP.w=(vw>=1600)?340:300; TIP.lh=(vw>=1600)?17.55:15.525;
  var two=Math.floor(16+2*TIP.lh), need=Math.max(48,16+2*TIP.lh);
  var o={n:0,shown:0,cut:0,below:0,above:0,meets:[],off:[],sliver:[],none:0,noneRoom:[],tall:0,tallNone:0};
  [[220,50],[600,104],[40,36],[300,vh-70]].forEach(function(s){
    var tall=(s[1]>vh/2);
    for(var y=-20; y<=vh-s[1]+20; y+=6) [8,Math.round(vw/2-s[0]/2),vw-s[0]-8].forEach(function(x){
      var b=tile(x,y,s[0],s[1],false); fire("mouseover",b.n); advance(400);
      var r=b.getBoundingClientRect(), t=tipRect(); o.n++; if(tall) o.tall++;
      if(t){
        o.shown++; if(t.cut && !tall) o.cut++; if(t.top>=r.bottom) o.below++; else o.above++;
        if(meets(t,r)) o.meets.push([x,y,s[0],s[1],t.top,t.bottom]);
        if(t.top<0 || t.bottom>vh || t.left<0 || t.right>vw) o.off.push([x,y,s[0],s[1],t.top,t.bottom]);
        if(t.h<Math.min(H,two)) o.sliver.push([x,y,s[0],s[1],t.h]);
      } else {
        o.none++; if(tall) o.tallNone++;
        if(Math.max(r.top-16,vh-r.bottom-16)>=need) o.noneRoom.push([x,y,s[0],s[1]]);
      }
      fire("mouseout",b.n,BODY); rest();
    });
  });
  o.meets=o.meets.slice(0,4); o.off=o.off.slice(0,4); o.sliver=o.sliver.slice(0,4); o.noneRoom=o.noneRoom.slice(0,4);
  return o;
}
OUT.s720_600=sweep(1280,720,600); OUT.s1080_600=sweep(1920,1080,600); OUT.s720_150=sweep(1280,720,150); OUT.s1080_150=sweep(1920,1080,150);
"""

STATES = r"""
window.innerWidth=1920; window.innerHeight=1080; TIP.h=120; TIP.w=340;
/* ---- an open tile: no tip, to a pointer or to a D-pad; the same tile closed has one ---- */
var o=tile(800,500,220,50,true), c=tile(800,700,220,50,false);
fire("mouseover",o.n); advance(800); OUT.open=[on()]; rest();
fire("focusin",o); advance(900); OUT.open.push(on()); rest();
fire("mouseover",c.n); advance(800); OUT.open.push(on()); rest();
/* ---- a verb in a tile, a game row's button: none, by pointer or focus - the row's own words have one, beside the row ---- */
var g=gameRow(400,600,900,104);
OUT.verb=[];
fire("mouseover",c.v); advance(800); OUT.verb.push(on()); rest();
fire("focusin",c.v); advance(900); OUT.verb.push(on()); rest();
fire("mouseover",g.btn); advance(800); OUT.verb.push(on()); rest();
fire("focusin",g.btn); advance(900); OUT.verb.push(on()); rest();
fire("mouseover",g.t); advance(800); var gt=tipRect(); OUT.rowTip=gt?{shown:true,meets:meets(gt,g.getBoundingClientRect())}:{shown:false}; rest();
/* (an <svg> child of a tile's name: the tile's own tip) */
fire("mouseover",c.path); advance(800); OUT.svg=on(); rest();
/* ---- it waits for the pointer, or the focus, to rest ---- */
OUT.wait=[];
PROFILE.ps5=false; fire("mouseover",c.n); advance(340); OUT.wait.push(on()); advance(20); OUT.wait.push(on()); rest();
PROFILE.ps5=true; fire("mouseover",c.n); advance(490); OUT.wait.push(on()); advance(20); OUT.wait.push(on()); rest();
PROFILE.ps5=false; fire("focusin",c); advance(590); OUT.wait.push(on()); advance(20); OUT.wait.push(on()); rest();
/* ---- a key takes it away, and one on its way; a click, a scroll and a focus that leaves the same ---- */
OUT.gone={};
function shownThen(f){ fire("mouseover",c.n); advance(400); var was=on(); f(); return [was,on()]; }
function onWayThen(f){ fire("mouseover",c.n); advance(100); f(); advance(800); return on(); }
OUT.gone.key=[shownThen(function(){ fire("keydown",BODY); }),onWayThen(function(){ fire("keydown",BODY); })]; rest();
OUT.gone.click=[shownThen(function(){ fire("click",BODY); }),onWayThen(function(){ fire("click",BODY); })]; rest();
OUT.gone.scroll=[shownThen(function(){ fireWin("scroll"); }),onWayThen(function(){ fireWin("scroll"); })]; rest();
fire("focusin",c); advance(100); fire("focusout",c); advance(900); OUT.gone.focusout=on(); rest();
OUT.gone.away=shownThen(function(){ fire("mouseover",BODY); }); rest();
/* ---- from one line of a tile to another: it neither goes nor comes back ---- */
fire("mouseover",c.n); advance(400); var r0=c.reads, s0=on();
fire("mouseout",c.n,c.m); fire("mouseover",c.m); advance(400); OUT.lines=[s0,on(),c.reads-r0];
fire("mouseout",c.m,BODY); OUT.lines.push(on()); rest();
/* ---- a line of the Updates drawer: none while it is whole; a cut one's tip never covers its row's button ---- */
TIP.h=60;
var row=new El("ur",{left:600,top:500,right:1300,bottom:560}); BODY.appendChild(row);
var up=row.appendChild(new El("btn sm",{left:1180,top:504,right:1296,bottom:532},null,"Update"));
var nx=row.appendChild(new El("nx",{left:604,top:540,right:1296,bottom:556},"Running the old copy - press Run to switch","Running the old copy - press Run to switch"));
nx.clientWidth=692; nx.scrollWidth=300; nx.clientHeight=16; nx.scrollHeight=16;
fire("mouseover",nx); advance(400); OUT.ur={whole:on()}; rest();
nx.scrollWidth=900; fire("mouseover",nx); advance(400); var ut=tipRect();
OUT.ur.cut=!!ut; OUT.ur.meetsRow=ut?meets(ut,row.getBoundingClientRect()):null; OUT.ur.meetsBtn=ut?meets(ut,up.getBoundingClientRect()):null; rest();
/* ---- an inline control - no box width of its own - whose words are its tip: it keeps its tip, cut short by a parent
   or not (the whole-line rule reads block boxes alone) ---- */
TIP.h=40;
var chip=new El("chip",{left:100,top:300,right:180,bottom:318},"Kstuff-NG","Kstuff-NG"); BODY.appendChild(chip);
fire("mouseover",chip); advance(400); OUT.inline=on(); rest();
/* ---- a control redrawn away, or hidden, while its tip waits measures as nothing: no tip, by pointer or by focus - it
   came up in the top-left corner with the words of a control no longer there; the same control in its place has one ---- */
TIP.h=120;
var gone=tile(800,300,220,50,false), G0=gone.rect, Z={left:0,top:0,right:0,bottom:0};
fire("mouseover",gone.n); advance(100); gone.rect=Z; advance(800); OUT.vanish=[on()]; rest();
gone.rect=G0; fire("focusin",gone); advance(100); gone.rect=Z; advance(900); OUT.vanish.push(on()); rest();
gone.rect=G0; fire("mouseover",gone.n); advance(400); OUT.vanish.push(on()); rest();
"""


def judge_sweep(o):
    out = []
    for key, what in (("s720_600", "1280x720, a 600px tip"), ("s1080_600", "1920x1080, a 600px tip"),
                      ("s720_150", "1280x720, a 150px tip"), ("s1080_150", "1920x1080, a 150px tip")):
        s = o[key]
        big = key.endswith("_600")
        out += [
            (s["n"] > 400 and s["shown"] > s["n"] * 0.9 and not s["meets"] and not s["off"],
             "%s: it never meets its control, and stays on the screen (%d places, %d tips)" % (what, s["n"], s["shown"]), s),
            (not s["sliver"] and not s["noneRoom"] and s["tallNone"] > 10 and s["none"] == s["tallNone"],
             "%s: ...and is never a sliver: no tip only where there is no room for two lines" % what, s),
            ((s["cut"] > 50 and s["above"] > 50 and s["below"] > 50) if big else (s["cut"] == 0 and s["above"] > 50 and s["below"] > 50),
             "%s: %s" % (what, "...cut to the room beside its control where neither side holds it, above and below" if big
                         else "...whole, above where it fits and below where it does not"), s),
        ]
    return out


def judge_states(o):
    g = o["gone"]
    return [
        (o["open"] == [False, False, True], "an open tile shows no tip, to a pointer or to a D-pad (the same tile closed has one)", o["open"]),
        (o["verb"] == [False, False, False, False] and o["rowTip"] == {"shown": True, "meets": False} and o["svg"] is True,
         "no tip for a verb or a game row's button - the row's own words have one, beside the row; an <svg> child's is its tile's",
         (o["verb"], o["rowTip"], o["svg"])),
        (o["wait"] == [False, True, False, True, False, True],
         "it waits for the pointer to rest: 350ms for a mouse, 500ms for a console's stick, 600ms for a D-pad's focus", o["wait"]),
        (g["key"] == [[True, False], False], "a key takes it away, and one on its way", g["key"]),
        (g["click"] == [[True, False], False], "a click takes it away, and one on its way too", g["click"]),
        (g["scroll"] == [[True, False], False] and g["away"] == [True, False], "a scroll, and the pointer on something else, take it away",
         (g["scroll"], g["away"])),
        (g["focusout"] is False, "a focus that leaves takes one on its way too", g["focusout"]),
        (o["lines"] == [True, True, 0, False], "from one line of a tile to another it neither goes nor comes back - and leaving the tile hides it",
         o["lines"]),
        (o["ur"]["whole"] is False, "a line of the Updates drawer that is whole on screen has none", o["ur"]),
        (o["ur"]["cut"] is True and o["ur"]["meetsRow"] is False and o["ur"]["meetsBtn"] is False,
         "...and a cut one's tip never covers its row's button", o["ur"]),
        (o["inline"] is True, "...while an inline control whose words are its tip keeps it (the whole-line rule reads block boxes alone)",
         o["inline"]),
        (o["vanish"] == [False, False, True],
         "a control redrawn away or hidden while its tip waits shows none, by pointer or by focus (in its place, one)", o["vanish"]),
    ]


def case(page, body):
    block = tips_block(page)
    if not block:
        return {"__error": "the page has no HOVER TIPS block"}
    return L.run_js(PRELUDE + block + "\n" + body + "\nconsole.log(JSON.stringify(OUT));\n")


def check(name, page, html, body, judge, perturbations):
    out = case(page, body)
    if out.get("__error"):
        ok(False, "%s runs clean" % name, out["__error"])
        return out
    for good, what, why in judge(out):
        ok(good, "%s: %s" % (name, what), why)
    block = tips_block(page)
    for what, old, new in perturbations:
        n = block.count(old)
        ok(n == 1, "the perturbation still matches its text (%s)" % what, "%r found %d times" % (old[:80], n))
        if n != 1:
            continue
        bad = L.Page(html.replace(block, block.replace(old, new), 1))
        o2 = case(bad, body)
        if o2.get("__error"):
            ok(True, "%s: the case notices %s (it crashes)" % (name, what))
            continue
        try:
            red = [w for g, w, _y in judge(o2) if not g]
        except (KeyError, TypeError, IndexError, AttributeError) as e:
            red = ["what it checks is gone: %r" % e]
        if "-v" in sys.argv:
            print("    PERTURBED %s -> %s" % (what, "; ".join(red)[:300] or "NOTHING"))
        ok(bool(red), "%s: the case notices %s" % (name, what), "it still passed with %r -> %r" % (old[:70], new[:70]))
    return out


# ---- one edit each; the case it follows must go red -------------------------------------------------------------
OLD_PLACE = """    var top=r.top-th-pad;                       // above by preference
    if(top<pad) top=r.bottom+pad;               // no room up there: go below
    if(top+th>vh-pad) top=Math.max(pad,vh-pad-th);
"""
NEW_PLACE = """    var up=r.top-2*pad, down=vh-r.bottom-2*pad, top, room, lh;
    if(th<=up) top=r.top-pad-th;                // above by preference
    else if(th<=down) top=r.bottom+pad;         // no room up there: below
    else{
      room=Math.max(up,down);
      lh=parseFloat((window.getComputedStyle && window.getComputedStyle(e).lineHeight)||"")||16;
      if(room<Math.max(48,16+2*lh)){ hide(); return; }
      e.style.webkitLineClamp=String(Math.max(2,Math.floor((room-16)/lh)));
      e.style.maxHeight=room+"px";
      th=Math.min(e.offsetHeight,room);
      top=(up>=down)?(r.top-pad-th):(r.bottom+pad);
    }
"""
P_SWEEP = [
    ("the placement of 4.0.2 back (above, else below, else pinned to the screen's bottom edge)", NEW_PLACE, OLD_PLACE),
    ("no tip without room for two lines taken out", "      if(room<Math.max(48,16+2*lh)){ hide(); return; }\n", ""),
    ("the room for two lines read as 48px whatever the line", "if(room<Math.max(48,16+2*lh))", "if(room<48)"),
]
P_STATES = [
    ("the open tile's return taken out", '    if(c.indexOf(" phbtile ")>=0 && c.indexOf(" open ")>=0) return;\n', ""),
    ("owner() without its quiet walk", '        if(quiet(n)) return null;\n        if(!hit && n.getAttribute("data-tip")) hit=n;',
     '        if(!hit && n.getAttribute("data-tip")) hit=n;'),
    ("ownerOuter() without its quiet walk", '        if(quiet(n)) return null;\n        if(n.getAttribute("data-tip")) best=n;',
     '        if(n.getAttribute("data-tip")) best=n;'),
    ("a tip shown at once", "    pendT=setTimeout(function(){ var x=pend; pend=null; pendT=0; if(x) show(x); },ms);", "    pend=null; show(t);"),
    ("a console's stick waited on as a mouse", "if(t) soon(t,PROFILE.ps5?500:350);", "if(t) soon(t,350);"),
    ("a focus waited on as a mouse", "if(t) soon(t,600); });", "if(t) soon(t,350); });"),
    ("no keydown listener", '  document.addEventListener("keydown",off,true);\n', ""),
    ("mouseout without its same-owner test", "    if(!t || (ev.relatedTarget && owner(ev.relatedTarget)===t)) return;", "    if(!t) return;"),
    ("the whole line's return taken out",
     '    if(t.clientWidth>0 && t.scrollWidth<=t.clientWidth+1 && t.scrollHeight<=t.clientHeight+1 && String(t.textContent||"")===txt) return;\n', ""),
    ("the row of the Updates drawer not its line's anchor", "    var r=anchor(t).getBoundingClientRect();", "    var r=t.getBoundingClientRect();"),
    ("focusout hiding without cancelling", '  document.addEventListener("focusout",off);', '  document.addEventListener("focusout",hide);'),
    ("a click hiding without cancelling", '  document.addEventListener("click",off,true);', '  document.addEventListener("click",hide,true);'),
    # the whole-line rule without its block-box test; a control gone while its tip waited measured anyway
    ("the whole-line rule without its block-box test", "    if(t.clientWidth>0 && t.scrollWidth<=", "    if(t.scrollWidth<="),
    ("a control gone while its tip waited measured anyway", "    if(r.right<=r.left && r.bottom<=r.top) return;\n", ""),
]


# =================================================================================================
# THE REAL PAGE, IN A HEADLESS BROWSER
# =================================================================================================
BROWSER_JS = r"""
import { spawn } from "node:child_process";
import fs from "node:fs";
const [,, PAGE, PROF, OUTF, PORT] = process.argv;
const CHROME = __CHROME__, FX = __FX__, SCREENS = __SCREENS__, ONLY = __ONLY__;
const proc = spawn(CHROME, ["--headless=new", "--remote-debugging-port=" + PORT, "--user-data-dir=" + PROF, "--allow-file-access-from-files",
  "--no-first-run", "--no-default-browser-check", "--disable-gpu", "--hide-scrollbars", "--disable-background-networking",
  "--disable-component-update", "--disable-sync", "--disable-default-apps", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getWs() {
  for (let i = 0; i < 150; i++) {
    try { const j = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
          const p = j.find((t) => t.type === "page"); if (p) return p.webSocketDebuggerUrl; } catch (e) {}
    await sleep(200);
  }
  throw new Error("no browser");
}
const ws = new WebSocket(await getWs());
await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = new Map(), blocked = [];
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
ws.onmessage = (m) => { const d = JSON.parse(m.data);
  /* EVERY http(s) REQUEST THE PAGE MAKES IS REFUSED HERE, BEFORE IT LEAVES: nothing reaches a console, a PC or the internet */
  if (d.method === "Fetch.requestPaused") { blocked.push(d.params.request.url); send("Fetch.failRequest", { requestId: d.params.requestId, errorReason: "BlockedByClient" }); return; }
  if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
await send("Fetch.enable", { patterns: [{ urlPattern: "http://*" }, { urlPattern: "https://*" }] });
await send("Page.enable"); await send("Runtime.enable");
const UA = { pc: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36",
             ps5: "Mozilla/5.0 (PlayStation 5 13.60) AppleWebKit/605.1.15 (KHTML, like Gecko)" };
const url = "file:///" + PAGE.replace(/\\/g, "/").replace(/ /g, "%20");
const run = async (expr) => { const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  const v = r.result && r.result.result && r.result.result.value; try { return JSON.parse(v); } catch (e) { return { __err: JSON.stringify(r.result || r).slice(0, 400) }; } };
const move = async (x, y) => send("Input.dispatchMouseEvent", { type: "mouseMoved", x: Math.round(x), y: Math.round(y) });
const LONG = ("A tip far longer than any the catalogue gives, to see where a tall one goes. ").repeat(23);
const out = [];
const HELP = `window.TT={
  r:function(e){ var z=e.getBoundingClientRect(); return {left:z.left,top:z.top,right:z.right,bottom:z.bottom}; },
  tip:function(){ var b=document.querySelector(".tipbox.on"); if(!b) return null; var z=b.getBoundingClientRect();
    return {left:z.left,top:z.top,right:z.right,bottom:z.bottom,h:z.height,len:b.textContent.length,cut:!!b.style.maxHeight}; },
  tiles:function(){ return [].slice.call(document.querySelectorAll("#phbAll .phbtile")).filter(function(t){ var z=t.getBoundingClientRect(); return t.offsetParent!==null && z.top>=0 && z.bottom<=innerHeight; }); }
}; "1"`;
for (const [ua, w, h] of SCREENS) {
  const wait = ua === "pc" ? 470 : 640;
  await send("Emulation.setUserAgentOverride", { userAgent: UA[ua] });
  await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url }); await sleep(900);
  const setup = await run(`(async function(){
    window.FX=${JSON.stringify(FX)}; API=""; state.onConsole=false; PROFILE.onConsole=false;
    window.api=function(path){ path=String(path);
      if(path.indexOf("payloads-catalog.json")>=0) return Promise.resolve({items:FX.items});
      if(path.indexOf("/api/payloads/updates")===0) return Promise.resolve({ok:true,updates:[],items:[]});
      if(path.indexOf("/api/payloads")===0) return Promise.resolve(JSON.parse(JSON.stringify({ok:true,items:FX.items,platform:"PS5",console:"ps5",
        console_id:"ps5",console_answered:true,api:2,can_add:true,can_drop:true,sig:"s",csig:"c",pc_name:"LIVING-ROOM-PC",console_fw:"13.60"})));
      if(path.indexOf("/api/mods/")===0) return Promise.resolve({reachable:true,ok:false,error:"no_local_cheat_found"});
      return Promise.resolve({}); };
    window.apiAt=function(b,path){ return window.api(path); };
    state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",online:true}]; state.consoleById={ps5:state.consoles[0]}; state.console="ps5";
    state.games=[FX.game]; PHB.secs={}; try{ localStorage.clear(); }catch(e){}
    openPHB(); await new Promise(function(r){ setTimeout(r,450); });
    /* (the panel's three-second poll repaints its tiles: stopped, so a tip a case writes stays written) */
    if(PHB.timer){ clearInterval(PHB.timer); PHB.timer=null; }
    phbSecPick("all"); await new Promise(function(r){ setTimeout(r,80); });
    ${HELP}; return JSON.stringify({tiles:TT.tiles().length, ps5:!!PROFILE.ps5});
  })()`);
  if (!setup || setup.__err) { out.push({ ua, w, h, what: "setup", v: setup }); continue; }
  out.push({ ua, w, h, what: "setup", v: setup });
  /* each tile, by a real pointer on its name: with its own tip; with a long one under the style sheet; with the clamp taken off */
  const hover = async (tip, sample) => {
    const n = (await run(`(function(){ return JSON.stringify(TT.tiles().length); })()`)) || 0, res = [];
    for (let i = 0; i < n; i += sample) {
      const p = await run(`(function(){ var t=TT.tiles()[${i}]; ${tip ? `t.setAttribute("data-tip",${JSON.stringify(LONG)});` : ""}
        var z=TT.r(t); return JSON.stringify({z:z, x:(z.left+z.right)/2, y:z.top+8, has:!!t.getAttribute("data-tip")}); })()`);
      await move(p.x, p.y); await sleep(wait);
      const t = await run(`JSON.stringify(TT.tip())`);
      res.push({ i, z: p.z, has: p.has, tip: t });
      await move(2, h - 2); await sleep(40);
    }
    return res;
  };
  if (!ONLY) out.push({ ua, w, h, what: "own", v: await hover("", 1) });
  if (!ONLY) out.push({ ua, w, h, what: "long", v: await hover("long", 2) });
  await run(`(function(){ var s=document.createElement("style"); s.id="tt-noclamp"; s.textContent="html body .tipbox{max-height:none;-webkit-line-clamp:none}"; document.head.appendChild(s); return "1"; })()`);
  out.push({ ua, w, h, what: "unclamped", v: await hover("long", 2) });
  await run(`(function(){ var s=document.getElementById("tt-noclamp"); if(s) s.remove(); return "1"; })()`);
  if (ONLY) continue;
  /* an open tile: its verb by the pointer and by a D-pad's focus, and its name - no tip for any of them */
  const op = await run(`(async function(){ PHB.choice=""; phbPaint(); var t=TT.tiles().filter(function(x){ return /(^| )on( |$)/.test(x.className); })[0];
    if(!t) return JSON.stringify(null); t.click(); await new Promise(function(r){ setTimeout(r,120); });
    var v=t.querySelector(".ch .b"); if(!v) return JSON.stringify({open:t.className}); var a=TT.r(v), z=TT.r(t);
    window.TTOPEN=t; return JSON.stringify({open:t.className, vx:(a.left+a.right)/2, vy:(a.top+a.bottom)/2, nx:(z.left+z.right)/2, ny:z.top+6}); })()`);
  const opened = { at: op };
  if (op && op.vx) {
    await move(op.vx, op.vy); await sleep(wait + 150); opened.verb = await run(`JSON.stringify(TT.tip())`);
    await move(2, h - 2); await sleep(40);
    await run(`(function(){ window.TTOPEN.querySelector(".ch .b").focus(); return "1"; })()`); await sleep(800); opened.focus = await run(`JSON.stringify(TT.tip())`);
    await move(op.nx, op.ny); await sleep(wait + 150); opened.name = await run(`JSON.stringify(TT.tip())`);
    opened.still = await run(`JSON.stringify(/(^| )open( |$)/.test(window.TTOPEN.className))`);
    await move(2, h - 2); await sleep(40);
  }
  out.push({ ua, w, h, what: "open", v: opened });
  /* GTA VI's own panel: each row's first button by the pointer and by focus - none; the row's name - one, beside the row */
  const rows = await run(`(async function(){ PHB.choice=""; phbPaint(); closeTopPanel(); openDrawer(state.games[0]); await new Promise(function(r){ setTimeout(r,1300); });
    var out=[]; [].forEach.call(document.querySelectorAll("#gamePl .row.gpl"),function(x,i){ var z=TT.r(x), b=x.querySelector(".gacts .btn"), t=x.querySelector(".info .t");
      if(!b || !t || z.top<0 || z.bottom>innerHeight) return; var bz=TT.r(b), tz=TT.r(t);
      out.push({i:i, z:z, bx:(bz.left+bz.right)/2, by:(bz.top+bz.bottom)/2, tx:tz.left+12, ty:(tz.top+tz.bottom)/2}); });
    return JSON.stringify(out); })()`);
  const game = [];
  for (const r of rows || []) {
    await move(r.bx, r.by); await sleep(wait + 150); const b = await run(`JSON.stringify(TT.tip())`);
    await move(2, h - 2); await sleep(40);
    await run(`(function(){ document.querySelectorAll("#gamePl .row.gpl")[${r.i}].querySelector(".gacts .btn").focus(); return "1"; })()`); await sleep(800);
    const f = await run(`JSON.stringify(TT.tip())`);
    await move(r.tx, r.ty); await sleep(wait + 150); const t = await run(`JSON.stringify(TT.tip())`);
    game.push({ z: r.z, btn: b, focus: f, name: t });
    await move(2, h - 2); await sleep(40);
  }
  out.push({ ua, w, h, what: "game", v: game });
}
out.push({ ua: "-", w: 0, h: 0, what: "blocked", v: blocked });
fs.writeFileSync(OUTF, JSON.stringify(out));
ws.close();
const gone = new Promise((r) => proc.on("exit", r));
proc.kill();
await Promise.race([gone, sleep(5000)]);
process.exit(0);
"""


def chrome():
    return next((c for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                             r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                             r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if os.path.isfile(c)), None)


def browser_fixture():
    """The panel's fullest PS5 tab - test_phb_sections' own items, every shipped entry here and on the console - and GTA VI."""
    import test_phb_sections as S
    items = S.audit_items()
    game = dict(S.GTA_LIB, on_console=True, console_state={"ps5": {"version": "01.002.001", "drive": "Internal SSD", "size": 80 << 30}},
                on_consoles=["ps5"], size=80 << 30, base=[{"install_key": "k", "file": "GTA VI.ffpfsc", "size": 80 << 30, "version": "01.002.001"}],
                updates=[], dlc=[])
    return {"items": items, "game": game}


def browser_run(page_path, screens, only_unclamped=False):
    exe = chrome()
    if not exe:
        return None
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    tmp = tempfile.mkdtemp(prefix="pms-tip-browser-")
    js, outf = os.path.join(tmp, "tips.mjs"), os.path.join(tmp, "out.json")
    src = (BROWSER_JS.replace("__CHROME__", json.dumps(exe)).replace("__FX__", json.dumps(browser_fixture()))
           .replace("__SCREENS__", json.dumps(screens)).replace("__ONLY__", "true" if only_unclamped else "false"))
    io.open(js, "w", encoding="utf-8").write(src)
    try:
        r = subprocess.run(["node", js, page_path, os.path.join(tmp, "prof"), outf, str(port)],
                           capture_output=True, encoding="utf-8", errors="replace", timeout=1800)
    except subprocess.TimeoutExpired:
        return {"__error": "the browser run did not finish in half an hour"}
    if r.returncode != 0 or not os.path.isfile(outf):
        return {"__error": (r.stderr or r.stdout or "no output")[:800]}
    rows = json.load(io.open(outf, encoding="utf-8"))
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    return rows


def meets(a, b):
    return a["left"] < b["right"] - 0.5 and a["right"] > b["left"] + 0.5 and a["top"] < b["bottom"] - 0.5 and a["bottom"] > b["top"] + 0.5


def browser_faults(rows):
    """What is wrong in a browser run's rows: [(where, what)]."""
    bad, seen = [], set()
    for x in rows:
        at, v = "%s %dx%d %s" % (x["ua"], x["w"], x["h"], x["what"]), x["v"]
        if x["what"] == "blocked":
            continue
        if v is None or (isinstance(v, dict) and v.get("__err")):
            bad.append((at, "no answer %r" % (v,)))
            continue
        if x["what"] == "setup":
            if v.get("tiles", 0) < 30:
                bad.append((at, "fewer than 30 tiles on the screen %r" % v))
            continue
        seen.add((x["ua"], x["w"], x["h"], x["what"]))
        if x["what"] in ("own", "long", "unclamped"):
            n_cut = 0
            for m in v:
                t, z = m["tip"], m["z"]
                if t is None:
                    if m["has"] and max(z["top"] - 16, x["h"] - z["bottom"] - 16) >= 48:
                        bad.append((at, "tile %d has a tip and room for it, and none was shown %r" % (m["i"], z)))
                    continue
                if t.get("cut"):
                    n_cut += 1
                if meets(t, z):
                    bad.append((at, "tile %d: the tip stands over it %r over %r" % (m["i"], t, z)))
                if t["top"] < -0.5 or t["bottom"] > x["h"] + 0.5 or t["left"] < -0.5 or t["right"] > x["w"] + 0.5:
                    bad.append((at, "tile %d: the tip runs off the screen %r" % (m["i"], t)))
                if t.get("cut") and t["h"] < 46.5:                 # (a tip that is short is short; one the page cut keeps two lines)
                    bad.append((at, "tile %d: a sliver of a tip %r" % (m["i"], t)))
                if x["what"] != "unclamped" and t["h"] > 222.5:
                    bad.append((at, "tile %d: the style sheet let a tip be %dpx tall" % (m["i"], t["h"])))
                if x["what"] != "own" and t["len"] < 1500:
                    bad.append((at, "tile %d: the long tip was not the one shown (%d characters)" % (m["i"], t["len"])))
            if x["what"] == "unclamped" and x["h"] <= 720 and n_cut < 3:
                bad.append((at, "a tip that fits on neither side was cut %d times - the cut was not tried" % n_cut))
        elif x["what"] == "open":
            shows = [k for k in ("verb", "focus", "name") if v.get(k, "never asked") is not None]
            if not v.get("at") or shows or v.get("still") is not True:
                bad.append((at, "an open tile: %s shows a tip, or the tile was not open %r" % (", ".join(shows) or "-", v)))
        elif x["what"] == "game":
            if len(v) < 3:
                bad.append((at, "fewer than three rows of GTA VI's panel on the screen %r" % v))
            for r in v:
                if r["btn"] is not None or r["focus"] is not None:
                    bad.append((at, "a game row's button shows a tip %r" % r))
                if r["name"] is None or meets(r["name"], r["z"]):
                    bad.append((at, "a game row's own tip is not there, or stands over the row %r" % r))
    return bad, seen


SCREENS = [["pc", 1280, 720], ["pc", 1920, 1080], ["ps5", 1280, 720], ["ps5", 1920, 1080]]


def browser(page_path, html, page):
    if not chrome():
        print("test_tip_place --browser: no Chrome or Edge on this PC - nothing measured")
        return 2
    t0 = time.time()
    rows = browser_run(page_path, SCREENS)
    if not isinstance(rows, list):
        print("test_tip_place --browser: the browser run did not run - %s" % (rows or {}).get("__error"))
        return 1
    bad, seen = browser_faults(rows)
    want = set((u, w, h, k) for u, w, h in SCREENS for k in ("own", "long", "unclamped", "open", "game"))
    ok(want <= seen, "--browser: every screen was measured, every way", sorted(want - seen))
    blocked = next((x["v"] for x in rows if x["what"] == "blocked"), [])
    for at, what in bad[:30]:
        print("  FAIL: %s: %s" % (at, what))
    ok(not bad, "--browser: on four screens, no tip stands over its tile, an open tile's verb or name, or a game row's buttons", len(bad))
    tips = sum(1 for x in rows if x["what"] in ("own", "long", "unclamped") for m in x["v"] if m.get("tip"))
    print("  %d tips measured over their tiles in %.0f s; %d requests the page made were refused before they left%s"
          % (tips, time.time() - t0, len(blocked), (" (e.g. %s)" % blocked[0][:80]) if blocked else ""))
    for kind in ("own", "long", "unclamped"):
        ms = [m["tip"] for x in rows if x["what"] == kind for m in x["v"] if m.get("tip")]
        if ms:
            print("  %-9s %3d tips, %3d cut to the room beside their tile, the tallest %dpx, the longest %d characters"
                  % (kind, len(ms), sum(1 for t in ms if t.get("cut")), max(t["h"] for t in ms), max(t["len"] for t in ms)))
    # ...and the same long tips on a copy of the page with the old pinned placement back: they must cover their tiles
    block = tips_block(page)
    tmp = tempfile.mkdtemp(prefix="pms-tip-old-")
    old = os.path.join(tmp, "index.html")
    n = block.count(NEW_PLACE)
    ok(n == 1, "--browser: the perturbation still matches its text (the placement of 4.0.2 back)", n)
    if n == 1:
        io.open(old, "w", encoding="utf-8", newline="").write(html.replace(block, block.replace(NEW_PLACE, OLD_PLACE), 1))
        r2 = browser_run(old, [["pc", 1280, 720], ["pc", 1920, 1080]], only_unclamped=True)
        red = browser_faults(r2)[0] if isinstance(r2, list) else [("-", "it crashed")]
        over = [b for b in red if "stands over it" in b[1]]
        ok(bool(over), "--browser: the check notices the old pinned placement (its long tips stand over their tiles)", red[:3])
        if "-v" in sys.argv:
            print("    PERTURBED (--browser) the 4.0.2 placement -> %d tips over their tiles, e.g. %s" % (len(over), over[0][1][:160] if over else "-"))
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print("test_tip_place --browser: %s (%d checks)" % ("FAIL" if L._fails else "OK", L._n[0]))
    return 1 if L._fails else 0


def main():
    args = sys.argv[1:]
    path = os.path.abspath(args[args.index("--page") + 1]) if "--page" in args else PAGE
    html = io.open(path, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    page = L.Page(html)
    ok(bool(tips_block(page)), "the page's HOVER TIPS block can be lifted")
    if "--browser" in args:
        return browser(path, html, page)
    check("every place", page, html, SWEEP, judge_sweep, P_SWEEP)
    check("what has no tip, and when one comes and goes", page, html, STATES, judge_states, P_STATES)
    # THE STYLE SHEET'S DEFENCE: ten lines, about half a screen, and a little larger on a television - each part taken out once
    good, why = css_ok(html)
    ok(good, "the style sheet cuts a tip at ten lines and about half a screen, whatever it is given, a television reads it at "
             "13px, 340px wide, and a phone never shows one", why)
    for gone in CSS_PARTS + ["font-size:13px;max-width:340px", "display:none!important"]:
        cut = re.sub(r"(\.tipbox\{[^}]*)" + re.escape(gone), lambda m: m.group(1), html, count=1)
        ok(cut != html and not css_ok(cut)[0], "...and the check notices %s taken out" % gone)
    print("test_tip_place: %s (%d checks)" % ("FAIL" if L._fails else "OK", L._n[0]))
    return 1 if L._fails else 0


CSS_PARTS = ["max-height:220px", "max-height:min(46vh,220px)", "overflow:hidden", "display:-webkit-box", "-webkit-box-orient:vertical",
             "-webkit-line-clamp:10"]


def css_ok(html):
    """(good, what was read): the .tipbox rule has every part of its clamp, the television's tier its larger tip, and a coarse
    pointer (a phone, which has no hover) none at all."""
    css = re.sub(r"/\*.*?\*/", "", "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)), flags=re.S)
    base = re.search(r"(?m)^\.tipbox\{([^}]*)\}", css)
    body = base.group(1) if base else ""
    tv = re.search(r"@media \(min-width:1600px\)\{(.*?)\n\}", css, re.S)
    big = bool(tv) and re.search(r"\.tipbox\{font-size:13px;max-width:340px\}", tv.group(1)) is not None
    none = any(re.search(r"\.tipbox\{display:none!important\}", m.group(1)) is not None
               for m in re.finditer(r"@media \(pointer:coarse\)\{(.*?)\n\}", css, re.S))
    return all(x in body for x in CSS_PARTS) and big and none, (body, big, none)


if __name__ == "__main__":
    sys.exit(main())
