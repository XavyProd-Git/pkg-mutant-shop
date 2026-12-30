# -*- coding: utf-8 -*-
"""Gate: which console tabs the Mods & Patches section offers, per game.

WHY THIS IS A GATE AND NOT A LOOK. The rule "a PS5 game has no PS4 tab" is one line inside
modsTabConsoles(), and getting it wrong is invisible on the machine you are testing from - it only
shows up as a tab offering a console the game can never be installed on, on somebody else's fleet,
for one class of title. It is also exactly the kind of thing a later edit to eligibleConsoles()
would silently change, because modsTabConsoles() deliberately defers to it rather than repeating
the rule.

So the functions are pulled out of the page and RUN, against a fake fleet, with the answers
asserted. Not a grep for the source text - a grep cannot tell you that PPSA gets one tab.

4.0.2: TWO CONSOLES OF ONE PLATFORM ARE A TAB EACH - a PS5 on 13.60 and one on 14.42 are two machines - each with its
own id, name and firmware (modsTabSays words it, and says which one is shown, by its id); one console of a platform is
the tab it always was. Each fix is taken out once on every pass (one exact edit) and must turn a case red.
"""
# PERTURBED: modsTabConsoles, if(n[p]>1){ -> if(false){ -> "two_ps5_both", "two_ps5_ps5_game"
# PERTURBED: modsTabConsoles, two of a platform left to the browser's sort -> "two_ps5_both" (under a sort that does not keep equals)
# PERTURBED: modsTabSays, a tab of two shown by its platform -> "says_two"
# PERTURBED: modsTabSays, without the firmware -> "says_two"
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(os.path.dirname(HERE), "web", "index.html")

# Everything modsTabConsoles() reaches, transitively. Named rather than sliced by line number so
# the gate survives the page growing.
WANT = ["gamePlat", "isBackupTitle", "installsAsBackup", "eligibleConsoles", "modsTabConsoles", "modsTabSays"]

# 4.0.2: one exact edit each, inside one function; every one must turn a case red.
PERTURB = [
    ("modsTabConsoles", "    if(n[p]>1){", "    if(false){"),
    ("modsTabConsoles", "|| (a-b); });", "|| 0; });"),
    ("modsTabSays", 'on:String(tb.id||"")===String(curId||"")};', "on:tb.plat===curPlat};"),
    ("modsTabSays", '(tb.fw?" \\u00b7 "+tb.fw:"")', '""'),
]


def grab(src, name):
    """The text of one top-level `function name(...)  { ... }`, matched by brace depth."""
    m = re.search(r"^function %s\(" % re.escape(name), src, re.M)
    if not m:
        raise SystemExit("test_mods_tabs: %s() is gone from the page" % name)
    i = src.index("{", m.start())
    depth, j = 0, i
    while j < len(src):
        c = src[j]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[m.start():j + 1]
        j += 1
    raise SystemExit("test_mods_tabs: %s() never closes" % name)


JS = r"""
var state={consoles:[]};
function run(consoles,game){ state.consoles=consoles;
  return modsTabConsoles(game).map(function(x){return x.plat;}); }
/* 4.0.2: each tab as [platform, id, words], the one shown marked "*" - the panel about `cur` */
function tabs(consoles,game,cur){ state.consoles=consoles; var curPlat=String(cur||"").indexOf("ps4")===0?"ps4":"ps5";
  return modsTabConsoles(game).map(function(x){ var s=modsTabSays(x,curPlat,cur); return [x.plat,x.id,s.w+(s.on?"*":"")]; }); }
var BOTH=[{id:"ps5",name:"PS5",platform:"ps5"},{id:"ps4",name:"PS4",platform:"ps4"}];
var ONLY5=[{id:"ps5",name:"PS5",platform:"ps5"}];
var ONLY4=[{id:"ps4",name:"PS4",platform:"ps4"}];
var TWO5=[{id:"ps4",name:"PS4",platform:"ps4",fw:"13.52"},{id:"ps5",name:"PS5",platform:"ps5",fw:"13.60"},{id:"ps5-1",name:"PS5 2",platform:"ps5",fw:"14.42"}];
/* a browser whose sort does not keep equals in their order (an ES5 one need not) */
var _sort=Array.prototype.sort;
function unstable(){ Array.prototype.sort=function(cmp){ var a=this.slice(), o=[], i, j, k;
  for(i=a.length-1;i>=0;i--){ j=0; while(j<o.length && cmp(o[j],a[i])<=0) j++; o.splice(j,0,a[i]); }
  for(k=0;k<o.length;k++) this[k]=o[k]; return this; }; }
var out={
  ps4_game_both:   run(BOTH,{title_id:"CUSA58072",name:"Bluey"}),
  ps5_game_both:   run(BOTH,{title_id:"PPSA01234",name:"A PS5 game"}),
  backup_both:     run(BOTH,{title_id:"CUSA11111",name:"A backup",source:"backup"}),
  unknown_both:    run(BOTH,{title_id:"",name:"No title id"}),
  ps4_game_one5:   run(ONLY5,{title_id:"CUSA58072",name:"Bluey"}),
  ps4_game_one4:   run(ONLY4,{title_id:"CUSA58072",name:"Bluey"})
};
unstable();
out.two_ps5_both=tabs(TWO5,{title_id:"CUSA58072",name:"Bluey"},"ps5-1");
Array.prototype.sort=_sort;
out.two_ps5_ps5_game=tabs(TWO5,{title_id:"PPSA01234",name:"A PS5 game"},"ps5");
out.one_each=tabs(BOTH,{title_id:"CUSA58072",name:"Bluey"},"ps4");
out.says_two=[modsTabSays({plat:"ps5",id:"ps5-1",name:"PS5 2",fw:"14.42",many:1},"ps5","ps5"),
              modsTabSays({plat:"ps5",id:"ps5-1",name:"PS5 2",fw:"14.42",many:1},"ps5","ps5-1")];
console.log(JSON.stringify(out));
"""


def run(src):
    """The cases on one page source: {case: answer}, or None when the tab logic threw."""
    mf = re.search(r"^var MOUNT_FMTS=\{[^}]*\};", src, re.M)
    if not mf:
        raise SystemExit("test_mods_tabs: MOUNT_FMTS is gone")
    parts = [mf.group(0)] + [grab(src, n) for n in WANT]
    p = subprocess.run([os.environ.get("NODE", "node"), "-e", "\n".join(parts) + JS],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        return None, (p.stderr or "")[:2000]
    return json.loads(p.stdout.strip()), ""


def main():
    src = io.open(WEB, encoding="utf-8").read()
    got, err = run(src)
    if got is None:
        raise SystemExit("test_mods_tabs: the tab logic threw\n" + err)

    want = {
        # A PS4 game with both consoles connected: a real choice, PS5 first (it has the engine).
        "ps4_game_both": ["ps5", "ps4"],
        # THE ONE THE OWNER REPORTED. A PPSA title cannot be on a PS4, so no PS4 tab - and with
        # one tab left the strip is not drawn at all and the section looks as it always did.
        "ps5_game_both": ["ps5"],
        # A mounted backup is a PS5 arrangement whatever its title id says.
        "backup_both": ["ps5"],
        # No title id is the permissive case everywhere else in this app; it stays permissive.
        "unknown_both": ["ps5", "ps4"],
        # One console is never a choice, so there is never a strip.
        "ps4_game_one5": ["ps5"],
        "ps4_game_one4": ["ps4"],
        # 4.0.2: two PS5s - a tab each, PS5 first, in the fleet's order on any browser, named with the firmware each
        # last said, and the one the panel is about shown by its id; the lone PS4 keeps its plain tab.
        "two_ps5_both": [["ps5", "ps5", "PS5 \u00b7 13.60"], ["ps5", "ps5-1", "PS5 2 \u00b7 14.42*"], ["ps4", "ps4", "PS4"]],
        # ...a PS5 game offers both PS5s and no PS4
        "two_ps5_ps5_game": [["ps5", "ps5", "PS5 \u00b7 13.60*"], ["ps5", "ps5-1", "PS5 2 \u00b7 14.42"]],
        # ...and one console of a platform is the tab it always was
        "one_each": [["ps5", "ps5", "PS5"], ["ps4", "ps4", "PS4*"]],
        "says_two": [{"w": "PS5 2 \u00b7 14.42", "on": False}, {"w": "PS5 2 \u00b7 14.42", "on": True}],
    }

    bad = []
    for k in sorted(want):
        if got.get(k) != want[k]:
            bad.append("  %-16s got %-16s want %s" % (k, got.get(k), want[k]))
    # 4.0.2: each fix taken out must turn a case red (a check that cannot fail is not a check)
    for fn, old, new in PERTURB:
        whole = grab(src, fn)
        if whole.count(old) != 1:
            bad.append("  the perturbation for %s no longer matches its text: %r" % (fn, old))
            continue
        g2, _e = run(src.replace(whole, whole.replace(old, new), 1))
        if g2 is not None and all(g2.get(k) == want[k] for k in want):
            bad.append("  %s with %r -> %r still passes every case" % (fn, old, new))
    if bad:
        print("test_mods_tabs: FAIL")
        print("\n".join(bad))
        return 1

    print("test_mods_tabs: OK (%d cases, %d perturbations; a PS5 game offers no PS4 tab, two PS5s a tab each)" % (len(want), len(PERTURB)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
