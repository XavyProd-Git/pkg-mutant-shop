#!/usr/bin/env python3
"""The Payloads & Homebrews panel by section, the Games, a game's own payloads, and the PC's own files -
run, not read (4.0.0, CONTRACT F1-F7, B4, C3, C4.7).

The page's real functions, lifted out of web/index.html and run in node the way tools/test_phb_lanes.py
runs them (its fake DOM, clock and network), against:

  * tools/fixtures/sections_cases.json - which section a row is in, the strip of each console's tab, the one
    name key and the one sort, the library grid's order, the Games' groups - and the companion's own
    section_of / name_key over the same rows and the whole shipped catalogue, so the two lanes agree;
  * what the panel does: the section remembered per console on this device, one tile per item in a section
    and in All, Get more following the strip, a file only its user has, the asks of a game's item, "Add a
    file from this device";
  * what a game's own panel shows and presses - one Run, which starts what that payload needs before it;
  * three sentences routed here: why a folder was not moved, the files that are not cheats, the drive a
    library file is on.

Each case is then run again with its fix taken out (one exact edit), and must go red.

    python tools/test_phb_sections.py              # every check
    python tools/test_phb_sections.py --audit      # headless Chrome: the panel never scrolls (45 PS5 tiles, All and
                                                   # every section, three screen sizes - on a PC a fourth, the window
                                                   # of a 900-line laptop - five languages) - not while a tile asks its
                                                   # question either, whose button is never under it and never lower
                                                   # than 24px, the two verbs of a tile at work fill it, each whole - the
                                                   # sections' row never moves, a drawer opens under its
                                                   # own button, what stands under a row of it that is one line takes nothing
                                                   # from the line, a game's panel holds its payloads without running
                                                   # wide, and on a phone, upright and on its side, the row is one line
                                                   # with the section shown in it, and a tile just above the tab bar is
                                                   # asked and answered by two taps at one place
"""
# What was broken, once each, and the first check that went red (every one of these edits is in the lists at the
# end of this file and is made again on each pass - `-v` prints them with all they turn red):
# PERTURBED: phbSectionOf, if((it.game && typeof it.game==="object") || -> "the sections table: game-before-layer is games"
# PERTURBED: phbSectionOf, /^Game Mods\//i.test( -> "the sections table: game-mods-path is games"
# PERTURBED: phbSort, if(a.k!==b.k) return a.k<b.k?-1:1; -> "the one sort: decorated-and-digit-led"
# PERTURBED: phbSort, if(!a.k!==!b.k) return a.k?-1:1; -> "the one sort: empty-keys-last"
# PERTURBED: phbSort, if(a.n!==b.n) return a.n<b.n?-1:1; -> "the one sort: case-and-accents"
# PERTURBED: phbSort, u u u u y th ss -> "the one name key: every letter of the fold stands for its plain one"
# PERTURBED: phbSort, .replace(/^[^a-z0-9]+/,"") -> "the one name key: '★Internet Browser' is 'internet browser'"
# PERTURBED: visibleGames, return phbSort(out,function(g){ return g.name; }, -> "the library grid: library-by-name"
# PERTURBED: visibleGames, state.sort==="platform"?function(g){ return g.platform; }:nu -> "the library grid: library-by-platform"
# PERTURBED: phbSecItems, !(i.con && i.con.held===true) && phbOnTab(i); -> "a section's grid holds exactly what its button counts"
# PERTURBED: phbSecList, var out=[{k:"all",n:0}], n={}; -> "the strip: ps5-tab"
# PERTURBED: phbSecList, PHB_SECTIONS.forEach(function(s){ if(n[s]) out.push({k:s,n -> "the strip: ps5-tab"
# PERTURBED: phbOnTab, return !p || p=== -> "...and the sections together hold every tile of All, once"
# PERTURBED: phbFill, if(i.superseded) return false; -> "two files of one item are one tile, and its tip names the other"
# PERTURBED: phbTileTip, a PC's other file of the item named again -> "two files of one item are one tile, and its tip says nothing of a PC's files"
# PERTURBED: phbSecNow, for(i=0;i<list.length;i++) if(list[i].k===want) return wan -> "...an empty section falls back to All, and the choice is kept"
# PERTURBED: phbSecPick, try{ localStorage.setItem("pms.phb.sec."+p,sec); }catch(e) -> "the choice is remembered per console on this device"
# PERTURBED: phbSecPick, localStorage.setItem("pms.phb.sec."+p,sec) -> "the choice is remembered per console on this device"
# PERTURBED: phbSecsPaint, box.scrollLeft+=Math.round(br.left-xr.left-24); -> "on a phone the section shown is brought into the row when it changes, never under a finger that scrolls"
# PERTURBED: phbSecsPaint, box.scrollLeft+=Math.round(br.left-xr.left-24); -> "...and in a language that runs from the right, where the row counts its scroll downwards"
# PERTURBED: phbSecsPaint, if(on && box.getAttribute("data-at")!==now){ -> "on a phone the section shown is brought into the row when it changes, never under a finger that scrolls"
# PERTURBED: phbSecsPaint, if(b.scrollWidth>b.clientWidth+1) b.setAttribute("data-tip" -> "a section's button has a tooltip only while it cuts its name short"
# PERTURBED: phbLocalDrop, folder:pcPlace(dir),parent:top -> "...and a television says which folder of the PC, in words, with no path (R10)"
# PERTURBED: phbLocalDrop, if(onTv() && pcPlace(dir)!==top) return -> "...and a television says which folder of the PC, in words, with no path (R10)"
# PERTURBED: phbGameTip, out.push(tsub("phb_game_menu",{menu:String(g.menu)})); -> "the buttons that open its menu are said to be that"
# PERTURBED: phbTileLine, var again=!!(up && up.why==="republished"); -> "the same version published again is said in words, and its number is not there twice"
# PERTURBED: phbTileLine, } else if(again){ say("phb_upd_republished"); -> "the same version published again is said in words, and its number is not there twice"
# PERTURBED: phbTileLine, else if(again && !out.sub) say("phb_upd_republished"); -> "the same version published again is said in words, and its number is not there twice"
# PERTURBED: phbActs, if(it.local_only && !it.here && !(it.con && it.con.held=== -> "...a press says the same and asks nobody"
# PERTURBED: phbGameTip, if(g.config && !onTv()) out.push(String(g.config)); -> "...without its settings file on a television (R10)"
# PERTURBED: phbGameTip, names=named(g.conflicts); -> "...and its tip the version, when to send it, what not to send with it and its settings"
# PERTURBED: phbGameLine, else if(f && f.length<n.length) n=f; -> "a game's tile says which game and what it does"
# PERTURBED: phbPaintTile, var under=it.game?phbGameLine(it): -> "a game's tile says which game and what it does"
# PERTURBED: phbTileLine, if(!out.tag && !again && con.pc_ahead===true) -> "a PC's other copy is nothing, or - when it is the newer one - its number", "...bold, beside the console's own"
# PERTURBED: phbTileLine, con.pc_ahead===true (any other copy is the newer one) -> "a PC's other copy is nothing, or - when it is the newer one - its number"
# PERTURBED: phbTileLine, else if(con.held===false && !con.pm_repo) pw=""; -> "what the console does not have says so, and is out of reach only when neither a PC nor a project nor the console has it"
# PERTURBED: phbPaintTile, absent without the console's own copy, or without what a PC can fetch -> the same
# PERTURBED: phbPaint, if(all) all.hidden=(sec!=="all"); -> "what it checks is gone: KeyError('all')"
# PERTURBED: phbGameGroups, if(x.g && x.g.name) x.name=String(x.g.name); -> "the games: groups-library-knows-gta"
# PERTURBED: phbGameGroups, return (every.items.length?[every]:[]).concat(gs); -> "the games: groups-library-knows-gta"
# PERTURBED: phbGameGroups, if(!it.game && m) nm=m[1]; else { every.items.push(it) -> "an unknown file in a game's folder is that game's"
# PERTURBED: phbGameHead, if(ver) out.push(tsub("phb_game_on_console",{ver:ver})); -> "the group's heading: the library's name, its title id, the version on this console"
# PERTURBED: phbGameHead, if(i.con && i.con.game_now) run=true; -> "...and says it runs now, with the same tiles under it"
# PERTURBED: phbOpenGame, closeTopPanel(); -> "the heading closes this panel and opens the game's"
# PERTURBED: phbFillGames, go:(x.g && x.g.title_id && -> "the group's heading: the library's name, its title id, the version on this console"
# PERTURBED: (the Updates drawer) phbUpsPaint, the note under an Update not escaped -> "the Updates drawer: an item's own note makes no tag"
# PERTURBED: .phbups .ur.one{flex-wrap:nowrap} back in the style sheet -> "a row of the Updates drawer lets what stands under it have a line of its own";
#   --audit on that page: "...(ones): what stands under a row shares its line", "...a name is cut to 31px"
# PERTURBED: (--audit) .phbups .ur.one .nm, flex:1 1 0 -> "...(ones): a name is cut to 4px"
# PERTURBED: (--audit) a phone's two lines kept from these rows -> "phone de 390x844 (ones): a button is not at the edge"
# PERTURBED: (--audit) .phbups .ur.one .vv, flex:0 0 auto -> "...(ones): the drawer runs wide"
# PERTURBED: phbDedupePrograms, if(repo) out.push("r:"+repo); -> "two items without a project, or of two projects, are never folded into one"
# PERTURBED: phbOpenGame, _panelSwap=mine; -> "a game opened from its heading costs no Back press more"
# PERTURBED: phbOpenGame, _panelSwap=mine; -> "...and takes over no entry but the panel's own"
# PERTURBED: phbOpenGame, finally{ _panelSwap=false; } -> "...once"
# PERTURBED: pushPanel, if(_panelSwap) history.replaceState({pms:name},""); else -> "a game opened from its heading costs no Back press more"
# PERTURBED: phbGetsPaint, one=(sec!=="all" && PHB.getAll!==pl), shown=all; -> "in a section it lists that section, with a way to everything"
# PERTURBED: phbGetsPaint, (nMiss?'<span class="c">'+nMiss+ -> "its heading counts what is under it, and the badge everything"
# PERTURBED: phbGetsPaint, PHB.getAll!==pl -> "Show all on one console's tab is not the other's"
# PERTURBED: phbSecPick, PHB.getAll=""; -> "...and it ends with the section, and with the tab"
# PERTURBED: phbPaint, PHB.sig=""; PHB.getAll=""; -> "its heading counts what is under it, and the badge everything"
# PERTURBED: phbGetsPaint, !(PHB.onConsole || PHB.canAdd) -> "'Add a file' is offered only where the PC says it takes one"
# PERTURBED: phbLoad, PHB.canAdd=(r.can_add===true); -> "'Add a file' is offered only where the PC says it takes one"
# PERTURBED: phbGetsWire, phbFocusOn(box.querySelector(".phbGetAll")); -> "a press of Show all leaves the D-pad on that button, though it was drawn again"
# PERTURBED: phbGetsPaint, var missing=all.filter(function(i){ return !i.have -> "its heading counts what is under it, and the badge everything"
# PERTURBED: phbGetsPaint, var add=(onTv() || -> "no Add tile on a television"
# PERTURBED: phbGetsPaint, (PHB.onConsole?' disabled data-tip= -> "...and a dead one where no PC answers"
# PERTURBED: phbGetsPaint, if(s==="games") phbGameGroups(mine) -> "...Games by game"
# PERTURBED: phbGetsWire, PHB.getAll=(PHB.getAll===pl)?"":pl; box.scrollTop=0; phb -> "its heading counts what is under it, and the badge everything"
# PERTURBED: phbHoldPaint, || (k==="add:*" && !!PHB.onConsole) -> "...and a dead one where no PC answers"
# PERTURBED: phbHasUpstream, it && !it.local_only && ( -> "the game's payloads are a row each, and a file nobody publishes is none"
# PERTURBED: phbAddSend, x.setRequestHeader("X-PMS-Request","1"); -> "a raw marked POST to the PC, the file itself its body"
# PERTURBED: phbAddSend, encodeURIComponent(String(file.name||"")) -> "a raw marked POST to the PC, the file itself its body"
# PERTURBED: phbAddSend, x.send(file); -> "a raw marked POST to the PC, the file itself its body"
# PERTURBED: phbAddSend, if(r && r.ok===true){ -> "a refusal is said in its own words"
# PERTURBED: phbAddSend, phbWhyText(r)|| -> "...it says where the file went, and the panel looks again"
# PERTURBED: phbAddSend, phbAfter(); -> "...it says where the file went, and the panel looks again"
# PERTURBED: phbAddPick, if(!f || PHB.onConsole || phbHolding("add:")) return; -> "the tile opens the file picker - never on a console's own page"
# PERTURBED: phbGetsPaint, '"><span>'+esc(bk.head)+'</span></div>' -> "Get more: a game's name, a folder's and an item's make no tag"
# PERTURBED: phbGetsPaint, '<span class="nm">'+esc(i.title||i.id)+'</span>' -> "Get more: a game's name, a folder's and an item's make no tag"
# PERTURBED: drawerRow, '</div><div class="s">'+esc(sub)+ -> "a library row: its file, its version and its drive's label make none"
# PERTURBED: drawerRow, data-tip="'+esc(sub)+'"> -> "a library row: its file, its version and its drive's label make none"
# PERTURBED: openDrawer, dpill(t("gp_pill_also_on"),esc(_also.join(", ")), -> "the game's own pills: the other PCs, the other drives and the rest make none"
# PERTURBED: openDrawer, dpill(instTxt?t("gp_pill_installed_to"):t("gp_pill_located_o -> "the game's own pills: the other PCs, the other drives and the rest make none"
# PERTURBED: openDrawer, var whereTip=(whereTxt.length>22)?whereTxt:""; -> "...and where it is, which the pill cuts short, is whole in its tooltip"
# PERTURBED: openDrawer, esc(instTxt||whereTxt),"",instTxt?"":whereTip); -> "...and where it is, which the pill cuts short, is whole in its tooltip"
# PERTURBED: gamePaint, d.items.length+'</span>')); -> "a game's payloads are written as text"
# PERTURBED: phbAskOf, if(String(g.when||"")==="before" && it.con && it.con.game_ -> "before its game, while it runs: asked once, in those words"
# PERTURBED: phbAskOf, if(ver && !phbGameFits(it,ver)){ -> "another version of the game is asked"
# PERTURBED: phbAskOf, if(c && !c.hard){ -> "beside one that changes the same things is asked"
# PERTURBED: phbDo, if(clash && clash.hard){ -> "two mounters never run together: refused before a request"
# PERTURBED: phbQuestion, (op || on)?"":phbAskOf(it,act,ctx) -> "before its game, while it runs: asked once, in those words"
# PERTURBED: phbQuestion, the jailbreak layer asked about again -> "the jailbreak layer runs on one press, with nothing asked"
# PERTURBED: phbQuestion, says:[op?phbArmReplaceText(it,op):now,note] -> "before its game, while it runs: asked once, in those words"
# PERTURBED: phbVerb, (c && c.hard)?null: -> "...and before a question of its own, which would have had no answer"
# PERTURBED: phbPaintTile, the verbs drawn beside the question -> "before its game, while it runs: asked once, in those words"
# PERTURBED: phbPaintTile, var x=el("span",q?"b arm":"b"); -> "before its game, while it runs: asked once, in those words"
# PERTURBED: phbAct, confirm:(it.confirm_note && !o.armed)?0:1, -> "...and the PC is told yes only by the press that was one"
# PERTURBED: phbAside, if(a.left<z.right && a.right>z.left && a.bottom>z.top) box.c -> "the question never stands over the button that answers it"
# PERTURBED: phbAside, if(a.left<z.right && a.right>z.left && a.bottom>z.top) -> "the question never stands over the button that answers it"
# PERTURBED: phbAside, if(PHB.askAt===at) -> "the question never stands over the button that answers it"
# PERTURBED: phbAsk, phbAside(b); -> "the question never stands over the button that answers it"
# PERTURBED: phbAsk, phbAskOver(); -> "one question at a time, and it goes with its answer or with its row"
# PERTURBED: phbPaintTile, if(PHB.askK && !(PHB.armTile && PHB.armTile.k===PHB.askK)) phbAskOver(); -> "one question at a time, and it goes with its answer or with its row"
# PERTURBED: phbRefused, if(e==="conflict" && r.other) return -> "a server's own refusal names both payloads"
# PERTURBED: phbConflictSaid, the mounters' sentence for every pair -> "two homebrew enablers never run together: the second is refused, with what makes room for it, on both lanes"; hyperhen without its `conflicts` -> the same
# PERTURBED: phbStemItem, phbKeysOf(x).indexOf(st)>=0 || -> "a server's own refusal names both payloads"
# PERTURBED: phbPaintTile, if(fa>=0) phbFocusOn(ch.children[Math.min(fa,ch.childr -> "a tile's verbs keep a D-pad's place over a repaint"
# PERTURBED: phbPaintTile, if(fa>=0) phbFocusOn(b); -> "...and the tile has it while it works, and after"
# PERTURBED: phbPaintTile, b.setAttribute("aria-disabled",busy?"true":"false"); -> "...and the tile has it while it works, and after"
# PERTURBED: phbTileFor, if(phbBusyOf(now)) return; -> "...and a press of a tile at work does nothing"
# PERTURBED: phbPress, if(q){ phbYes(it,b,q); return; } -> "what the server asks back stands where the row was, and the next press of the tile is the answer - a double click is not"
# PERTURBED: phbYes, if(phbSoon(q.at)) return; -> the same
# PERTURBED: phbTileFor, e.clientY>=b.querySelector(".ch").getBoundingClientRect().top -> "a near miss of a verb is not a press of the tile - its name is, and a key"
# PERTURBED: gameRow, out.more.push(tsub("phb_game_menu",{menu:String(gm.menu)})); -> "...the buttons that open its menu are said to be that, as on its tile"
# PERTURBED: gamePress, if(arm && phbSoon(arm.at)) return Promise.resolve(false); -> "...and a double click on its Run does not answer it"
# PERTURBED: gamePress, no second look some seconds after a press -> "after a press it is read at once and once more a few seconds later"
# PERTURBED: gamePress, the page starts what it needs itself -> "one Run of Leonida Menu is one request, and what the PC started before it is named"
# PERTURBED: gamePress, ver:String(installedVersionOn(g,GPL.cid)||g.installed_version||"") -> "...and a press for another version asks first, in the row"
# PERTURBED: phbActSaid, if(r.started_first instanceof Array && r.started_first.length -> "one Run of Leonida Menu is one request, and what the PC started before it is named"
# PERTURBED: phbActSaid, the PC's own words not read where nothing was started, or where it waits -> "...in the PC's own words where it waits, or where nothing was started"
# PERTURBED: gameRowPaint, put(".nd",R.needs); -> "what it needs beside it is a line of its row"
# PERTURBED: phbNeedsText, if(s && onTv()) s= -> "...without the place on a television (R10)"
# PERTURBED: gameRowPaint, phbTileTip(it,d.all).join(" \u2014 ") -> "...and the row has the tile's tooltip, the others named as they are called"
# PERTURBED: gameRowPaint, phbTileTip(it,d.all) -> "...and the row has the tile's tooltip, the others named as they are called"
# PERTURBED: gameRowPaint, if(fa>=0) phbFocusOn(box.children[Math.min(fa,R.acts.len -> "a D-pad keeps its place in a row whose buttons changed, or gets the panel's Back"
# PERTURBED: gameRowPaint, phbFocusOn(box.children[Math.min(fa,R.acts.length-1)]||$("#d -> "a D-pad keeps its place in a row whose buttons changed, or gets the panel's Back"
# PERTURBED: gameItemsLoad, if(!r.items.some(function(i){ return !!(i && i.game) -> "an older PC's answer is no 'nothing for this game': the section stays away"
# PERTURBED: gamePress, confirmed:!!arm,armed:true, -> "a warning of its own is asked here too, whatever the layer"
# PERTURBED: gameItemsLoad, if(!mine.length && (onCon || !gameItemsOf(PHB.items,tid, -> "a title nothing is made for costs the catalogue, once, and nothing else"
# PERTURBED: gameCatalogue, if(PHB.cat) return Promise.resolve(PHB.cat); -> "a title nothing is made for costs the catalogue, once, and nothing else"
# PERTURBED: gamePaint, var ver=String(installedVersionOn(g,GPL.cid)||g.installed_ -> "a row says what it does, where it is, that it fits, and when to send it"
# PERTURBED: gameRow, a second verb for every payload -> "a row says what it does, where it is, that it fits, and when to send it - and has one verb while it is not at work"
# PERTURBED: gameRow, if(!(x && phbWorks(x))) out.more.push( -> "at work it has the second verb, and what it needs is not said once that works"
# PERTURBED: phbPaintTile, phbWorks(it) -> it.live===true -> "green: the tile's colour is the one answer" + "...and the game's own panel gives the same"
# PERTURBED: gameRow, con && phbWorks(it) -> runs || con.ran_boot -> "green: ...and the game's own panel gives the same, for every kind of evidence"
# PERTURBED: phbWorks, a record alone counts (the stays test taken out) -> "green: the tile's colour is the one answer" + "...and one that has ended is not"
# PERTURBED: phbHasRow, phbWorks(it) -> it.live===true or the installer's app (what it was) -> "a press opens the verbs of one that works and starts one that does not at once, for every kind of evidence"
# PERTURBED: phbPaintTile, a third verb in the row -> "what runs has Run and Send again and no third verb, whoever's it is, and a Run is asked of the PC"
# PERTURBED: phbDo, a Run of what runs answered on the page -> the same
# PERTURBED: phbTileLine, a file of the user's own asked for while it runs (&& !phbWorks(it) taken out) -> "green: ...and one that runs says so though nobody holds its file"
# PERTURBED: phbConflictOf, phbWorks(x) -> x.con.running===true -> "beside one that changes the same things is asked"
# PERTURBED: phbConflictOf, phbWorks(x) -> any start this boot -> "...and one that has ended is not"
# PERTURBED: gameRowPaint, b.setAttribute("aria-disabled",busy?"true":"false"); -> "a button at work keeps a D-pad's focus, and a second press of it sends nothing"
# PERTURBED: gamePress, if(!d || GPL.busy[key]) return Promise.resolve(false); -> "a button at work keeps a D-pad's focus, and a second press of it sends nothing"
# PERTURBED: gamePaint, if(b && s.parentNode && s.parentNode.parentNode===b && b -> "a panel that had given the column away gets it back, and the quick menu lands on it"
# PERTURBED: gamePaint, if(GPL.scroll && GPL.scroll.g===g && Date.now()<GPL.scro -> "a panel that had given the column away gets it back, and the quick menu lands on it"
# PERTURBED: gamePress, phbRefused(x,r,d.all) -> "a refusal is said in words"
# PERTURBED: gameItemsLoad, phbRequires(m) -> "the console's lane: it asks about those stems alone, and the ones they name"
# PERTURBED: gameItemsLoad, (q?((plat==="PS4"?"?ports=":"?stems=")+ -> "the console's lane: it asks about those stems alone, and the ones they name"
# PERTURBED: gameRow, || phbFetchRun(it,d.pin) -> "what the console can fetch for itself is run by the same press, and is not painted as out of reach"; phbPaintTile, && !(PHB.onConsole && phbFetchRun(it)) -> the same
# PERTURBED: gameRow, else if(held && !runs) out.more.unshift(phbHeldWhere(it)); -> "what only Payload Manager holds is said to be there, on the tile and in the game's panel"
# PERTURBED: phbActs, it.con.held===true && phbSlotRun(it) -> "...and is started from there by a console whose load can (caps.load_slot)"
# PERTURBED: phbSlotRun, !phbCap(pin,"load_slot") -> "what only Payload Manager holds is said to be there, on the tile and in the game's panel"
# PERTURBED: phbSlotRun, if(it.ours || String(it.on_update||"")==="self-update") re -> "...never our own program, nor Payload Manager itself"
# PERTURBED: phbSlotRun, return !phbFamilyOf( -> "...never one of two projects that share a name: that one is downloaded, or its tile says where it is"
# PERTURBED: phbCameUp, it is up at once, or only at its first look -> "...what another one needs too, before it and by the same press"
# PERTURBED: phbConsoleRun, (more || phbSlotRun(it,o.pin))?phbPost( -> "...by a marked POST, the only request that console starts such a copy for"
# PERTURBED: phbConsoleRun, phbSlotRun(it,o.pin)? (the tile's caps for a game's panel) -> "...by a marked POST, the only request that console starts such a copy for"
# PERTURBED: phbConsoleRun, phbSlotRun(it,o.pin)? (a POST for every copy) -> "Run is the console's own load, after the ask"
# PERTURBED: phbPost, headers:{"X-PMS-Request":"1"} -> "...by a marked POST, the only request that console starts such a copy for"
# PERTURBED: phbPaintTile, if(hw && L.tip.indexOf(hw)<0) tip.unshift(hw); -> "...never one of two projects that share a name: that one is downloaded, or its tile says where it is"
# PERTURBED: phbPaintTile, L.tip.indexOf(hw)<0 -> "a tooltip says once where a payload is"
# PERTURBED: phbActs, (it.kind==="payload")?"phb_get_btn":"phb_install" -> "...but Payload Manager's own new version, which starts by itself, is downloaded"
# PERTURBED: phbWhyNot, if(PHB.onConsole && it.kind==="payload" && !it.here && it. -> "what only Payload Manager holds is said to be there, on the tile and in the game's panel"
# PERTURBED: phbHeldWhere, return g? -> "a PS4's copy is said to be in its own folder"
# PERTURBED: phbActSaid, sendSize(r.bytes) -> "...and what started is named with a size somebody can read, not 0.0 GB"
# PERTURBED: phbConsoleRun, (it.asset?String(it.asset)+(String(it.ext||"")||".elf"):"") -> "Run is the console's own load, after the ask"
# PERTURBED: phbLocalDrop, (onCon===undefined)?PHB.onConsole:onCon -> "a file no console can fetch has nothing to press there"
# PERTURBED: phbFetchRun, phbHasUpstream(it) -> "...nor what this app brings"
# PERTURBED: toastNode, (kind==="ok hold"||kind==="warn hold") -> "a question stays up twelve seconds, a plain word three"
# PERTURBED: page, error:1,refused:1,not_allowed:1,not_window -> "...by its name alone on a television"
# PERTURBED: setMoveOf, if(s.from && /^(error|refused|not_allowed|not_windows)$/ -> "a folder that was not moved says why: error"
# PERTURBED: page, if(nc) fs+=(fs?" - ":"")+tsub(nk,{n:nc}); -> "files that are not cheats are said, alone or beside what was filed"
# PERTURBED: page, Number((r.args&&r.args.n)||r.not_cheat)||0 -> "files that are not cheats are said, alone or beside what was filed"
# PERTURBED: driveWords, if(!d || onTv()) return ""; -> "...and no drive letter on a television (R10)"
# PERTURBED: driveWords, .replace(/\s*\(\s*\)/,"") -> "a library file on another drive says which - the main drive says nothing"
# PERTURBED: whereIs, return pc+(dw?" \u00b7 "+dw:""); -> "a library file on another drive says which - the main drive says nothing"
# PERTURBED: drawerRow, var dw=driveWords(item); if(dw)sub.push(dw); if(item.fil -> "...before the file's name, which the row cuts short, and whole in its tooltip"
# PERTURBED: drawerRow, data-tip="'+esc(sub)+'"> -> "...before the file's name, which the row cuts short, and whole in its tooltip"
# PERTURBED: copyDrives, if(w && out.indexOf(w)<0) out.push(w); -> "a second copy on another drive is named"
# PERTURBED: copyDrives, if(onTv()) return out; -> "...and no drive letter on a television (R10)"
# PERTURBED: cmOpenPanel, if(p && p.style.display!=="none"){ cmScrollTo(p); GPL.sc -> "the quick menu's Mods and patches goes to the game's payloads when it has any, else to its cheats"
# PERTURBED: cmOpenPanel, GPL.scroll=mods?{g:g,until:Date.now()+4000}:null; -> "the quick menu's Mods and patches goes to the game's payloads when it has any, else to its cheats"
# (More make their case crash, which is noticed too: phbTileFor without its look at where the press was, or at the open
# question; phbQuestion without the entry's own warning; gamePress without its question; gameRow without the second verb, or
# without the slot's own copy; gameConsoleItems without its facts.)
# The style sheet's own rules (CSS_RULES) are each taken out on every pass: "the style sheet: the check notices '...' being taken out".
# ...and --audit, each on a copy of the page (--page):
# PERTURBED: the short-screen rules (max-height:1049px) never apply -> "--audit: ps5 en 1280x720 all: the panel scrolls by 71px"
# PERTURBED: ...they end at 800px -> "--audit: pc en 1440x810 all: the panel scrolls by 38px", "... a tile that asks makes the panel scroll"
# PERTURBED: the strip wraps at 700px -> "--audit: ... the strip is not one row with the whole name of the section shown"
# PERTURBED: a game row and its buttons never wrap -> "--audit: ps5 en 1280x720 (game): a row runs wide"
# PERTURBED: the panel centred again -> "--audit: ... the panel's top edge and the sections' row move from section to section", "... does not open under its own button"
# PERTURBED: a tile that asks keeps its lines -> "--audit: ... (asks): plain row: its game runs - a tile that asks is ...px taller than it was"
# PERTURBED: the longest question ([data-long]) not cut at two lines on a short screen -> "--audit: ... (asks): plain row: another project's slot - a tile that asks is 7px taller than it was";
#   not cut at three on a tall one -> "--audit: ps5 de 1920x1080 (asks): another project's slot - the words on the button do not begin in it"
# PERTURBED: the toasts never move to the other corner -> "--audit: ... (asks): corner: a long warning - no button in the last row that can be pressed"
# PERTURBED: an open tile's verbs 13px high -> "--audit: ... (asks): its game runs - a button of 13.0px in the tile"
# PERTURBED: every verb a third of its tile (flex:1 1 0, max-width:33%) -> "--audit: ... (row): its verbs leave a part of the tile empty", "... a verb is broken onto a second line"
# PERTURBED: the verbs no wider than their words (flex:0 0 auto) -> "--audit: ... (row): its verbs leave a part of the tile empty"
# PERTURBED: the verbs not as high as the tile lets them -> "--audit: ... (row): its verbs leave a part of the tile empty" (beside a taller tile);
#   a verb at most 38px high -> "--audit: ps5 el 1280x720 (row): its verbs leave a part of the tile empty"
# PERTURBED: a phone's verbs without their 44px -> "--audit: phone en 390x844 (row): a verb is too low to hit"
# PERTURBED: a press under the verbs is a press of the tile -> "--audit: ... (near): a press just under a verb closed its row"
# PERTURBED: "html.pmob .toasts.away" gone -> "--audit: phone en 390x844 (tap): its game runs - two taps at one place do not ask and answer"
# PERTURBED: the sideways phone's row wraps -> "--audit: phone en 844x390 (phone): the sections are not one row with the one shown in it"
# PERTURBED: the scroll counted from the left only -> "--audit: phone ar 390x844 (phone): the sections are not one row with the one shown in it"
# PERTURBED: [dir=rtl] .phbgh gone -> "--audit: phone ar 390x844 (phone): a game's heading does not start where the language does"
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
os.environ.setdefault("PMS_CONFIG", os.path.join(tempfile.mkdtemp(prefix="pms-sections-"), "config.json"))
import test_phb_lanes as L  # noqa: E402  (the page as node runs it: Page, harness, run_js, ok)

ok = L.ok
PAGE = os.path.join(ROOT, "web", "index.html")


# =================================================================================================
# A CASE THAT MAY LIFT MORE OF THE PAGE, AND IS RUN AGAIN WITH ITS FIX TAKEN OUT
# =================================================================================================
def case(page, body, fns=(), vs=(), raw=(), pre=""):
    """`fns`/`vs`: more functions and top-level vars; `raw`: functions page -> source text; `pre`: what stands in
    for the rest of the page, at the top level."""
    more = [page.var(v) for v in vs] + [page.fn(f) for f in fns] + [pre] + [r(page) for r in raw]
    missing = [n for n, s in list(zip(vs, [page.var(v) for v in vs])) + list(zip(fns, [page.fn(f) for f in fns])) if not s]
    if missing:
        return {"__error": "the page has no %s" % ", ".join(missing)}
    return L.run_js(L.harness(page) + "\n" + "\n".join(more) + "\n(async function(){\n" + body +
                    "\n})().then(function(){ console.log(JSON.stringify(OUT)); },"
                    "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n")


def check(name, page, html, body, judge, perturbations, **kw):
    out = case(page, body, **kw)
    if out.get("__error"):
        ok(False, "%s runs clean" % name, out["__error"])
        return out
    for good, what, why in judge(out):
        ok(good, "%s: %s" % (name, what), why)
    for p in perturbations:
        fn, old, new = p[:3]
        if fn:
            bad = L.perturb(html, page, fn, old, new)
        else:                                  # top-level text: one match in the whole page
            n = html.count(old)
            ok(n == 1, "the perturbation still matches its text", "%r found %d times" % (old[:80], n))
            bad = L.Page(html.replace(old, new, 1)) if n == 1 else None
        if bad is None:
            continue
        o2 = case(bad, body, **kw)
        if o2.get("__error"):
            ok(True, "%s: the case notices %s being broken (it crashes)" % (name, fn or "the page"))
            continue
        try:
            red = [w for g, w, _y in judge(o2) if not g]
        except (KeyError, TypeError, IndexError, AttributeError) as e:
            red = ["what it checks is gone: %r" % e]        # a value the broken page never produced
        if "-v" in sys.argv:
            print("    PERTURBED %s: %s -> %s" % (fn or "page", old[:60].replace("\n", " "), "; ".join(red)[:260] or "NOTHING"))
        ok(bool(red), "%s: the case notices when the fix in %s is taken out" % (name, fn or "the page"),
           "it still passed with %r -> %r" % (old[:70], new[:70]))
    return out


# =================================================================================================
# THE SHIPPED ENTRIES, AS A PC OR A CATALOGUE CARRIES THEM
# =================================================================================================
CUR = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "curated.json"), encoding="utf-8"))


def entry(key, plat="PS5", **kw):
    kind = "payloads" if key in CUR["payloads"] else "homebrews"
    it = {k: v for k, v in CUR[kind][key].items() if not k.startswith("_") and k != "note_version"}
    it.update(id=key, curated_key=key, kind="payload" if kind == "payloads" else "homebrew", platform=plat)
    it.setdefault("shape", "elf" if kind == "payloads" else ("pkg" if it.get("ext") == ".pkg" else "folder"))
    it.update(kw)
    return it


def con(**kw):
    c = {"answered": True, "held": False, "running": False, "installed": None, "version": "", "version_from": "",
         "ran_boot": False, "game_now": "", "pending": None, "pm": None, "gh": None, "pb": None}
    c.update(kw)
    return c


def only_its_user(it):
    """REWRITTEN 4.0.0: the same row as an entry nobody publishes and this app does not bring (`local_only`). Leonida Menu was
    the one such item; it comes with the app now, and the rules for the next one stay."""
    for k in ("bundled", "bundled_with"):
        it.pop(k, None)
    it.update(local_only=True, repo=None)
    return it


HELD = dict(have=True, here=True, path="x")
GTA = ["vi-patch", "lpz-framegen", "ps5-mvfg", "gtavi-unlockfps", "leonidaloader"]
GTA_LIB = {"title_id": "PPSA38500", "name": "Grand Theft Auto VI", "platform": "PS5", "installed_version": "01.002.001",
           "on_consoles": ["ps5"], "console_state": {"ps5": {"version": "01.002.001"}}}


# =================================================================================================
# THE TABLES
# =================================================================================================
TABLES = r"""
OUT.sections=PHB_SECTIONS.slice();
OUT.labels={}; PHB_SECTIONS.concat(["all"]).forEach(function(s){ OUT.labels[s]=[PHB_SEC_KEY[s],t(PHB_SEC_KEY[s])]; });
OUT.rules=FX.rules.map(function(r){ return phbSectionOf(r.item); });
OUT.fold={}; Object.keys(FX.fold).forEach(function(k){ OUT.fold[k]=phbNameKey("a"+k+"a"); });
OUT.keys=FX.name_keys.map(function(r){ return phbNameKey(r.s); });
OUT.sorts=FX.sorts.map(function(s){ return phbSort(s["in"].map(function(x){ return {title:x}; })).map(function(x){ return x.title; }); });
OUT.back=FX.sorts.map(function(s){ return phbSort(s["in"].slice().reverse().map(function(x){ return {title:x}; })).map(function(x){ return x.title; }); });
OUT.items=FX.item_sorts.map(function(s){ return phbSort(s["in"]).map(function(x){ return x.id; }); });
OUT.lib=FX.lib_sorts.map(function(s){
  state.games=s["in"]; state.sort=s.by; state.filter="all"; state.plat="all"; state.search="";
  return visibleGames().map(function(g){ return s.want.length && s.want[0] instanceof Array?[g.platform,g.name]:g.name; });
});
OUT.cat=CAT.map(phbSectionOf);
OUT.names=NAMES.map(function(n){ return phbNameKey(n); });
OUT.namesSorted=phbSort(NAMES.map(function(n){ return {title:n}; })).map(function(x){ return x.title; });
"""


def judge_tables(o, fx, py, cat, names):
    out = [(o["sections"] == fx["sections"], "the closed set, in the strip's order", o["sections"]),
           (all(o["labels"].get(s) == [l["key"], l["en"]] for s, l in fx["labels"].items())
            and o["labels"]["all"] == ["phb_sec_all", "All"], "each section's words", o["labels"])]
    for r, g in zip(fx["rules"], o["rules"]):
        out.append((g == r["want"], "the sections table: %s is %s" % (r["id"], r["want"]), g))
    bad = {k: (v, o["fold"][k]) for k, v in fx["fold"].items() if o["fold"][k] != "a" + v + "a"}
    out.append((not bad, "the one name key: every letter of the fold stands for its plain one", bad))
    for r, g in zip(fx["name_keys"], o["keys"]):
        out.append((g == r["key"], "the one name key: %r is %r" % (r["s"], r["key"]), g))
    for s, g, b in zip(fx["sorts"], o["sorts"], o["back"]):
        out.append((g == s["want"] and b == s["want"], "the one sort: %s" % s["id"], (g, b)))
    for s, g in zip(fx["item_sorts"], o["items"]):
        out.append((g == s["want"], "the one sort, over items: %s" % s["id"], g))
    for s, g in zip(fx["lib_sorts"], o["lib"]):
        out.append((g == s["want"], "the library grid: %s" % s["id"], g))
    if py:
        want = [py.section_of(i) for i in cat]
        diff = [(cat[i].get("id"), want[i], o["cat"][i]) for i in range(len(cat)) if want[i] != o["cat"][i]]
        out.append((len(cat) > 100 and not diff, "the PC's section_of and the page's agree on every shipped entry", diff))
        wk = [py.name_key(n) for n in names]
        diff = [(names[i], wk[i], o["names"][i]) for i in range(len(names)) if wk[i] != o["names"][i]]
        out.append((len(names) > 200 and not diff, "the PC's name_key and the page's agree on every name", diff[:5]))
        out.append((o["namesSorted"] == sorted(names, key=py.name_sort_key),
                    "...and the two lanes put every shipped name in one order", ""))
    return out


# =================================================================================================
# THE STRIP, THE SECTIONS, THE TILES
# =================================================================================================
STRIP = r"""
function box(){ return new FakeEl("div",""); }
function secs(){ return DOM["#phbSecs"].children.map(function(b){ return b.textContent; }); }
function tiles(b){ var out=[]; (function w(n){ (n.children||[]).forEach(function(c){ if(c.classList&&c.classList.contains("phbtile")) out.push(c); else w(c); }); })(b); return out; }
["#phbSecs","#phbAll","#phbSecBox","#phbPay","#phbHb"].forEach(function(k){ DOM[k]=box(); });
/* ---- the fixture's strips, and the words the buttons carry ---- */
OUT.strips=FX.strips.map(function(s){
  PHB.items=s.items; PHB.platform=s.tab; PHB.secs={};
  return phbSecList().map(function(x){ return x.k+(x.n?" "+x.n:""); });
});
PHB.secs={}; PHB.items=ITEMS; PHB.platform="PS5";
phbPaint();
OUT.words=secs();
OUT.all={pay:tiles(DOM["#phbPay"]).length, hb:tiles(DOM["#phbHb"]).length, one:DOM["#phbSecBox"].hidden, all:DOM["#phbAll"].hidden,
         ids:tiles(DOM["#phbPay"]).concat(tiles(DOM["#phbHb"])).map(function(b){ return b.getAttribute("data-id").split("|")[0]; })};
/* ---- each section: its grid holds exactly what the strip counts, in order ---- */
var first=DOM["#phbSecs"].children[0], list=phbSecList(); OUT.secs={};
list.slice(1).forEach(function(s){
  phbSecPick(s.k);
  OUT.secs[s.k]={n:s.n, ids:tiles(DOM["#phbSecBox"]).map(function(b){ return b.getAttribute("data-id").split("|")[0]; }),
                 all:DOM["#phbAll"].hidden, one:DOM["#phbSecBox"].hidden,
                 on:DOM["#phbSecs"].children.filter(function(b){ return b.classList.contains("active"); }).map(function(b){ return b.getAttribute("data-sec"); })};
});
/* a repaint keeps the strip's buttons, and the tiles */
var t0=tiles(DOM["#phbSecBox"])[0]; phbPaint();
OUT.kept={btn:DOM["#phbSecs"].children[0]===first, tile:tiles(DOM["#phbSecBox"])[0]===t0};
/* on a phone the row scrolls: the section shown is brought into it when it changes, and only then */
function roll(rtl){ var s=DOM["#phbSecs"], n=s.children.length, o; phbSecPick("all"); s.scrollWidth=900; s.clientWidth=350; s.scrollLeft=0;
  s.getBoundingClientRect=function(){ return {left:12,right:362}; };
  s.children.forEach(function(b,i){ b.getBoundingClientRect=function(){ var l=(rtl?(262-i*100):(12+i*100))-s.scrollLeft; return {left:l,right:l+100}; }; });
  phbSecPick("games"); var g=s.children[n-1].getBoundingClientRect(); o=[s.scrollLeft, g.left>=12 && g.right<=362];
  s.scrollLeft=0; phbPaint(); o.push(s.scrollLeft); phbSecPick("all"); o.push(s.scrollLeft); s.scrollWidth=s.clientWidth=0; return o; }
OUT.roll=roll(false); OUT.rollR=roll(true);
/* a name its button cuts short is that button's tooltip, and no other button has one */
(function(){ var s=DOM["#phbSecs"], k=function(){ return s.children.map(function(b){ return b.getAttribute("data-tip"); }); };
  phbSecPick("all"); s.clientWidth=700; s.children.forEach(function(b,i){ b.clientWidth=80; b.scrollWidth=(i===2)?120:80; });
  phbSecPick("games"); OUT.tips=k(); s.children[2].scrollWidth=80; phbSecPick("all"); OUT.tips2=k(); s.clientWidth=0; })();
/* ---- remembered per console, on this device; an empty section falls back and is not forgotten ---- */
phbSecPick("mounts"); OUT.ls=JSON.parse(JSON.stringify(LS));
PHB.platform="PS4"; phbPaint(); OUT.ps4now=phbSecNow();
PHB.platform="PS5"; PHB.secs={}; OUT.reload=phbSecNow();
var keep=PHB.items; PHB.items=keep.filter(function(i){ return phbSectionOf(i)!=="mounts"; });
OUT.empty={now:phbSecNow(), want:PHB.secs.PS5}; PHB.items=keep; OUT.back=phbSecNow();
localStorage.getItem=function(){ throw new Error("blocked"); }; localStorage.setItem=function(){ throw new Error("blocked"); };
PHB.secs={}; OUT.noStore=phbSecNow(); phbSecPick("games"); OUT.noStorePick=phbSecNow();
/* ---- two files of one item are one tile, and which files a PC has is no tooltip's business ---- */
phbSecPick("all");
var dup=PHB.items.filter(function(i){ return i.id==="ftpsrv"; }), ft=tiles(DOM["#phbPay"]).filter(function(b){ return b.getAttribute("data-id").indexOf("ftpsrv|")===0; });
OUT.dup={rows:dup.length, tiles:ft.length, tip:ft[0]?String(ft[0].getAttribute("data-tip")):""};
/* ---- a file only its user has ---- */
phbSecPick("games");
function gt(id){ return tiles(DOM["#phbSecBox"]).filter(function(b){ return b.getAttribute("data-id").indexOf(id+"|")===0; })[0]; }
var leo=PHB.items.filter(function(i){ return i.id==="leonidaloader"; })[0], lt=gt("leonidaloader");
OUT.drop={inAll:OUT.all.ids.indexOf("leonidaloader")>=0, cls:lt?lt.className:"", m:lt?lt.querySelector(".m").innerHTML:"", acts:phbActs(leo).length};
if(lt){ TOASTS=[]; lt.onclick({}); OUT.drop.toast=TOASTS.slice(); OUT.drop.asked=urls().length; }
PROFILE.ps5=true; phbPaintTile(lt||tile(),leo); OUT.drop.tv=lt?lt.querySelector(".m").innerHTML:""; PROFILE.ps5=false;
OUT.menu=lt?String(lt.getAttribute("data-tip")):"";
/* ---- a game's tile: which game and what it does; the rest in its tip ---- */
var vi=gt("vi-patch"), tipOf=function(){ return String(vi.getAttribute("data-tip")); };
OUT.game={em:(vi.children.filter(function(c){ return c.className.indexOf("em")===0; })[0]||{}).textContent, tip:tipOf()};
PROFILE.ps5=true; phbPaintTile(vi,PHB.items.filter(function(i){ return i.id==="vi-patch"; })[0]); OUT.game.tvTip=tipOf(); PROFILE.ps5=false;
/* ---- a copy that differs from the console's: nothing, or - when the PC says that it is the newer one - its number, bold ---- */
var L2=JSON.parse(JSON.stringify(leo)); L2.have=L2.here=true; L2.path="Game Mods/PS5/GTA 6/LeonidaLoader_v0.4c.elf"; L2.version="0.4c"; L2.sha256=Array(65).join("a");
L2.pc={held:true,version:"0.4c",sha256:L2.sha256};
L2.con={answered:true,held:true,running:false,version:"0.4b",version_from:"payload-manager",pm:{sha:Array(65).join("b"),v:"0.4b"},pb:null,gh:null};
function L2L(){ var l=phbTileLine(L2); return [l.word,l.ver,l.tag,l.sub]; }
OUT.differs=[L2L()]; L2.con.pc_behind=true; OUT.differs.push(L2L()); L2.con.pc_behind=false; L2.con.pc_ahead=true; OUT.differs.push(L2L());
var t2=tile(); phbPaintTile(t2,L2); OUT.bold=t2.querySelector(".m").innerHTML;

/* ---- what the console does not have yet says so; its tile is out of reach only when nobody can bring it ---- */
var N2=JSON.parse(JSON.stringify(PHB.items.filter(function(i){ return i.id==="ftpsrv" && !i.superseded; })[0])); N2._k="n2|"; N2.con={answered:true,held:false,running:false,version:""};
function cls(){ var b=tile(); phbPaintTile(b,N2); return [b.className.split(" ").filter(function(c){ return c==="na"||c==="idle"; }).join(),phbTileLine(N2).word]; }
N2.here=true; OUT.notYet=[cls()]; N2.here=false; OUT.notYet.push(cls()); N2.repo=""; N2.bundled=null; N2.con={answered:true,held:true,running:false,version:"1.15"}; OUT.notYet.push(cls()); N2.con={answered:true,held:false,running:false,version:""}; OUT.notYet.push(cls());
/* ---- the same version published again: said in words, never as a newer number ---- */
var RP=JSON.parse(JSON.stringify(PHB.items.filter(function(i){ return i.id==="gtavi-unlockfps"; })[0]));
RP.con={answered:true,held:true,running:false,version:"v1.2",version_from:"payload-manager",pm:{sha:Array(65).join("b"),v:"v1.2"}};
PHB.console="ps5"; PHB.upsFor="ps5"; PHB.ups=[{id:"gtavi-unlockfps",platform:"PS5",have:"v1.2",tag:"v1.2",newer:true,why:"republished"}];
function TL(){ var l=phbTileLine(RP); return [l.word,l.ver,l.tag,l.sub]; }
OUT.rep=TL(); RP.con.pending={v:"v9",why:"game-running"}; OUT.repPend=TL()[3]; RP.con.pending=null; PHB.ups[0].tag="v1.3"; PHB.ups[0].why="";
OUT.newer=TL(); PHB.ups[0].tag="v1.2"; PHB.ups[0].why="republished"; RP.con=null; RP.live=false; RP.version=""; OUT.repOld=TL(); PHB.ups=[]; PHB.upsFor="";
"""


def judge_strip(o, fx, n_items):
    out = []
    for s, g in zip(fx["strips"], o["strips"]):
        out.append((g == s["want"], "the strip: %s" % s["id"], g))
    w = o["words"]
    out.append((bool(w) and w[0] == "All" and all(re.match(r".+ \d+$", x) for x in w[1:])
                and any(x.startswith("Jailbreak & loaders ") for x in w),
                "the strip's words: All without a count, every section with its own", w))
    allids = sorted(o["all"]["ids"])
    inall = sorted(i for s in o["secs"].values() for i in s["ids"] if i != "leonidaloader")
    out += [
        (o["all"]["one"] is True and o["all"]["all"] is False and o["all"]["pay"] > 10 and o["all"]["hb"] > 5,
         "All is the two columns as they were", o["all"]),
        (all(s["n"] == len(s["ids"]) and s["all"] is True and s["one"] is False and s["on"] == [k]
             for k, s in o["secs"].items()), "a section's grid holds exactly what its button counts", o["secs"]),
        (inall == allids, "...and the sections together hold every tile of All, once",
         sorted(set(inall) ^ set(allids)) or (len(inall), len(allids))),
        (o["kept"] == {"btn": True, "tile": True}, "a repaint keeps the strip's buttons and the tiles (a D-pad's place)", o["kept"]),
        (o["roll"][0] > 0 and o["roll"][1] is True and o["roll"][2:] == [0, 0],
         "on a phone the section shown is brought into the row when it changes, never under a finger that scrolls", o["roll"]),
        (o["rollR"][0] < 0 and o["rollR"][1] is True and o["rollR"][2:] == [0, 0],
         "...and in a language that runs from the right, where the row counts its scroll downwards", o["rollR"]),
        ([i for i, x in enumerate(o["tips"]) if x] == [2] and o["words"][2].startswith(o["tips"][2] + " ") and not any(o["tips2"]),
         "a section's button has a tooltip only while it cuts its name short", (o["tips"], o["tips2"])),
        (o["ls"] == {"pms.phb.sec.PS5": "mounts"} and o["reload"] == "mounts" and o["ps4now"] == "all",
         "the choice is remembered per console on this device", (o["ls"], o["reload"], o["ps4now"])),
        (o["empty"] == {"now": "all", "want": "mounts"} and o["back"] == "mounts",
         "...an empty section falls back to All, and the choice is kept", (o["empty"], o["back"])),
        (o["noStore"] == "all" and o["noStorePick"] == "games", "...and a browser without storage still works",
         (o["noStore"], o["noStorePick"])),
        # REWRITTEN 4.0.0: its tooltip named the other file, and the PC it is on. Nothing about it is anything to act on.
        (o["dup"]["rows"] == 2 and o["dup"]["tiles"] == 1 and len(o["dup"]["tip"]) > 40 and "PC" not in o["dup"]["tip"] and "ftpsrv-old" not in o["dup"]["tip"],
         "two files of one item are one tile, and its tip says nothing of a PC's files", o["dup"]),
        (o["drop"]["inAll"] is False and "na" in o["drop"]["cls"].split()
         and "Not on the PS5 yet - put LeonidaLoader*.elf in Game Mods/PS5/GTA 6" in o["drop"]["m"],
         "a file only its user has: its section shows a tile that says where it goes, and All does not", o["drop"]),
        (o["drop"]["acts"] == 0 and o["drop"].get("asked") == 0 and o["drop"].get("toast")
         and "put LeonidaLoader*.elf in" in o["drop"]["toast"][0][0], "...a press says the same and asks nobody", o["drop"]),
        ("put LeonidaLoader*.elf in the GTA 6 folder of Game Mods on the PC" in o["drop"]["tv"] and "Game Mods/" not in o["drop"]["tv"],
         "...and a television says which folder of the PC, in words, with no path (R10)", o["drop"]["tv"]),
        ("— Its menu: R3 + Right" in o["menu"], "the buttons that open its menu are said to be that", o["menu"]),
        (o["rep"] == ["Not running", "v1.2", "", "Re-published under the same version"] and o["repPend"].startswith("Running the old copy")
         and o["newer"] == ["Not running", "v1.2", "v1.3", None] and o["repOld"][2:] == ["", "Re-published under the same version"],
         "the same version published again is said in words, and its number is not there twice", (o["rep"], o["repPend"], o["newer"], o["repOld"])),
        (o["game"].get("em") == "GTA 6 · FPS, fix, graphics, mod", "a game's tile says which game and what it does", o["game"].get("em")),
        (all(x in o["game"]["tip"] for x in ("Made for 01.002.001, 01.002.002", "Send it before you start the game",
                                             "Not together with PS Patch System, ps5-mvfg, LPZ Framegen, GTA VI FPS Unlocker",
                                             " — /data/vi-patch/vipatch.txt")),
         "...and its tip the version, when to send it, what not to send with it and its settings", o["game"]["tip"]),
        (" — /data/vi-patch/vipatch.txt" not in o["game"]["tvTip"] and "Send it before" in o["game"]["tvTip"],
         "...without its settings file on a television (R10)", o["game"]["tvTip"]),
        # REWRITTEN 4.0.0: a sentence named both copies and both machines. A tile is the console's facts and, bold, what is newer.
        (o["differs"] == [["Not running", "0.4b", "", None], ["Not running", "0.4b", "", None], ["Not running", "0.4b", "0.4c", None]],
         "a PC's other copy is nothing, or - when it is the newer one - its number", o["differs"]),
        (o["bold"] == "Not running · 0.4b · <b>0.4c</b>", "...bold, beside the console's own", o["bold"]),
        (o["notYet"] == [["idle", "Not on the PS5 yet"], ["idle", "Not on the PS5 yet"], ["idle", "Not running"], ["na", "Not on the PS5 yet"]],
         "what the console does not have says so, and is out of reach only when neither a PC nor a project nor the console has it", o["notYet"]),
    ]
    return out


# =================================================================================================
# THE GAMES
# =================================================================================================
GAMES = r"""
DOM["#phbSecBox"]=new FakeEl("div","");
OUT.groups=FX.games.map(function(g){
  PHB.items=g.items; PHB.platform=g.tab; state.games=g.library; PHB.secs={PS5:"games"};
  return phbGameGroups(phbSecItems("games")).map(function(x){ return {group:x.id, name:x.id?x.name:"", items:x.items.map(function(i){ return i.id; })}; });
});
/* ---- drawn: one grid per game under its heading; the heading opens the game's panel ---- */
var OPENED=[], CLOSED=0; openDrawer=function(g){ OPENED.push([g.title_id,CLOSED]); }; closeTopPanel=function(){ CLOSED++; };
PHB.items=ITEMS; PHB.platform="PS5"; state.games=[LIB]; state.consoles=[{id:"ps5",platform:"ps5"}]; PHB.console="ps5";
phbFillGames(DOM["#phbSecBox"]);
var b=DOM["#phbSecBox"];
OUT.kids=b.children.map(function(c){ return [c.tagName,c.className,c.textContent,c.children.length]; });
var hd=b.children.filter(function(c){ return c.className==="phbgh" && c.tagName==="BUTTON"; })[0];
if(hd && hd.onclick) hd.onclick();
OUT.opened=OPENED; OUT.hd=hd?hd.textContent:"";
/* ...and running now, said by the console: the words move, the tiles stay */
var g0=b.children[b.children.length-1].children[0];
PHB.items.forEach(function(i){ if(i.con) i.con.game_now=(i.game&&(i.game.title_ids||[]).indexOf("PPSA38500")>=0)?"PPSA38500":""; });
phbFillGames(b);
OUT.run={hd:hd?hd.textContent:"", same:b.children[b.children.length-1].children[0]===g0};
/* ---- a file of nobody's known project, in its game's folder ---- */
OUT.dd=phbDedupePrograms([{id:"a",kind:"payload",platform:"PS5",repo:null},{id:"b",kind:"payload",platform:"PS5",repo:null},
  {id:"c",kind:"payload",platform:"PS5",repo:"x/c"},{id:"d",kind:"payload",platform:"PS5",repo:"x/d"}]).length;
OUT.loose=phbGameGroups([{id:"hades",title:"hades",kind:"payload",platform:"PS5",path:"Game Mods/PS5/Hades/hades.elf"}]).map(function(x){ return x.name; });
"""


def judge_games(o, fx):
    out = []
    for g, got in zip(fx["games"], o["groups"]):
        out.append((got == g["want"], "the games: %s" % g["id"], got))
    k = o["kids"]
    out += [
        ([x[1] for x in k] == ["phbgh", "phbgrid", "phbgh", "phbgrid"] and k[1][3] == 1 and k[3][3] == 5,
         "drawn as one grid per game, its five payloads five tiles", k),
        (k and k[0][2] == "Every game" and k[0][0] == "DIV", "Every game first", k[:1]),
        (o["hd"] == "Grand Theft Auto VI · PPSA38500 · 01.002.001 on this console",
         "the group's heading: the library's name, its title id, the version on this console", o["hd"]),
        (o["opened"] == [["PPSA38500", 1]], "the heading closes this panel and opens the game's", o["opened"]),
        (o["run"]["hd"].endswith(" · Running now") and o["run"]["same"], "...and says it runs now, with the same tiles under it", o["run"]),
        (o["dd"] == 4, "two items without a project, or of two projects, are never folded into one", o["dd"]),
        (o["loose"] == ["Hades"], "an unknown file in a game's folder is that game's", o["loose"]),
    ]
    return out


# How many Back presses a panel costs: the page's own three functions and its popstate handler, over a browser's history
# of entries and a place in it.
HIST = r"""
var H=[], AT=-1; globalThis.history={get state(){ return AT<0?null:H[AT]; }, pushState:function(x){ H=H.slice(0,AT+1); H.push(x); AT++; },
  replaceState:function(x){ H[AT]=x; }, back:function(){ AT--; if(AT>=0) POP(); }};
H=[null]; AT=0; state.panelStack=[]; armRootHistory();
openDrawer=function(g){ pushPanel("drawer"); };
/* how many presses of Back until this page's own entries are left */
function backs(){ var n=0, o=[]; while(AT>0 && n<9){ history.back(); n++; o.push(state.panelStack.join()||"-"); } return [n,o]; }
var G={title_id:"PPSA1"};
openDrawer(G); OUT.plain=[H.length-1,backs()];
H=[null]; AT=0; _rootArmed=false; armRootHistory(); pushPanel("phb"); var n0=H.length; phbOpenGame(G); OUT.heading=[H.length-1,H.length-n0,state.panelStack.slice(),backs()];
/* ...and with no entry of the panel's under it (it was opened some other way) nothing of somebody else's is taken over */
H=[null]; AT=0; _rootArmed=false; armRootHistory(); state.panelStack=["phb"]; phbOpenGame(G); OUT.alone=[H.map(function(x){ return x&&x.pms; }),backs()[0]];
/* ...nor one left over for the next panel, when none opened */
H=[null]; AT=0; _rootArmed=false; state.panelStack=[]; armRootHistory(); pushPanel("phb"); openDrawer=function(){}; phbOpenGame(G); OUT.off=_panelSwap;
"""


def judge_hist(o):
    return [
        (o["plain"] == [2, [2, ["-", "-"]]], "an ordinary panel: one Back closes it, the next leaves", o["plain"]),
        (o["heading"] == [2, 0, ["drawer"], [2, ["-", "-"]]], "a game opened from its heading costs no Back press more", o["heading"]),
        (o["alone"] == [[None, "__root__", "drawer"], 2], "...and takes over no entry but the panel's own", o["alone"]),
        (o["off"] is False, "...once", o["off"]),
    ]


# =================================================================================================
# GET MORE, BY SECTION
# =================================================================================================
GETS = r"""
function row(re){ var out=[], m; re.lastIndex=0; while((m=re.exec(DOM["#phbGets"].innerHTML))) out.push(m[1]); return out; }
function rows(){ return row(/data-get="([^"|]+)\|/g); }
function heads(){ return row(/<div class="uh sub"><span>([^<]*)<\/span>/g); }
function games(){ return row(/<div class="uh game"><span>([^<]*)<\/span>/g); }
DOM["#phbGets"]=new FakeEl("div","phbups"); DOM["#phbGetN"]=new FakeEl("span",""); DOM["#phbGetdrop"]=new FakeEl("div","");
PHB.items=ITEMS; PHB.platform="PS5"; PHB.secs={PS5:"all"}; state.games=[LIB]; PHB.canAdd=true;
/* the number in the drawer's own heading, and how many rows under it are not here yet */
function head(){ var m=/<div class="uh"><span>[^<]*<\/span>(?:<span class="c">(\d+)<\/span>)?/.exec(DOM["#phbGets"].innerHTML); return m?(m[1]||""):"no heading"; }
function fresh(){ return (DOM["#phbGets"].innerHTML.match(/<div class="ur" data-get=(?:(?!<div class="ur)[\s\S])*?phbGetBtn/g)||[]).length; }
var FOC=null; FakeEl.prototype.focus=function(){ FOC=this; };
phbGetsPaint();
var h=DOM["#phbGets"].innerHTML;
OUT.all={c:head(), fresh:fresh(), rows:rows(), heads:heads(), games:games(), n:DOM["#phbGetN"].textContent, add:h.indexOf("phbAdd")>0 && h.indexOf("phbAdd")<h.indexOf("data-get"),
         off:/class="ur phbAdd pconly"[^>]* disabled/.test(h), swap:h.indexOf("phbGetAll")>=0};
PHB.secs.PS5="emulators"; phbGetsPaint();
OUT.one={c:head(), fresh:fresh(), rows:rows(), heads:heads(), n:DOM["#phbGetN"].textContent, words:row(/phbGetAll">([^<]*)</g)};
var sw=DOM["#phbGets"].querySelector(".phbGetAll"); if(sw && sw.onclick) sw.onclick();
OUT.shown={rows:rows().length, words:row(/phbGetAll">([^<]*)</g), c:head()};
/* the button was made anew, and a D-pad is still on it */
OUT.focus=[FOC!==null && FOC===DOM["#phbGets"].querySelector(".phbGetAll"), FOC!==sw];
/* Show all is that console's, and ends with the section and with the tab */
var FOUR=[{id:"a4",title:"A4",kind:"payload",platform:"PS4",section:"system",repo:"x/a",have:true,here:true,path:"p"},{id:"b4",title:"B4",kind:"payload",platform:"PS4",section:"emulators",repo:"x/b",have:false,here:false,offer:true}];
PHB.items=ITEMS.concat(FOUR); PHB.platform="PS4"; PHB.secs.PS4="system"; phbGetsPaint(); OUT.ps4=[rows(),row(/phbGetAll">([^<]*)</g),head()];
PHB.platform="PS5"; phbSecPick("mounts"); OUT.ends=[row(/phbGetAll">([^<]*)</g),rows().length<OUT.shown.rows];
DOM["#phbTabs"]=new FakeEl("div",""); state.consoles=[{id:"ps5",platform:"ps5"},{id:"ps4",platform:"ps4"}]; API=PC; PHB.base=PC;
var CAN; NET=function(){ var a={ok:true,items:PHB.items,platform:"PS5",console:"ps5",sig:"s"+(NOW++)}; if(CAN!==undefined) a.can_add=CAN; return a; };
phbPaint(); PHB.getAll="PS5"; DOM["#phbTabs"].children[1].onclick(); OUT.tab=PHB.getAll; await settle();
/* a section where nothing is missing says no number, and the badge still counts the rest */
PHB.platform="PS5"; PHB.items.forEach(function(i){ if(phbSectionOf(i)==="mounts") i.have=i.here=true; }); PHB.secs.PS5="mounts"; phbGetsPaint(); OUT.full=[head(),DOM["#phbGetN"].textContent,rows().length];
/* a PC that cannot take a file is not offered one: it says so itself, with every answer */
async function can(v){ CAN=v; await phbLoad(true); await settle(); PHB.platform="PS5"; phbGetsPaint(); return [PHB.canAdd,DOM["#phbGets"].innerHTML.indexOf("phbAdd")>=0]; }
OUT.can=[await can(undefined),await can(true),await can(false)]; PHB.canAdd=true; PHB.secs.PS5="all"; PHB.items=ITEMS; PHB.onConsole=false;
/* on a television: no files to choose */
PROFILE.ps5=true; phbGetsPaint(); OUT.tv=DOM["#phbGets"].innerHTML.indexOf("phbAdd")>=0; PROFILE.ps5=false;
/* on a console's own page: it is there, dead, and stays dead when the drawer's buttons are drawn from the holds */
PHB.onConsole=true; phbGetsPaint(); OUT.con=/class="ur phbAdd pconly"[^>]* disabled/.test(DOM["#phbGets"].innerHTML);
var ab=new FakeEl("button","ur phbAdd"); ab.setAttribute("data-hold","add:*"); ab.disabled=true; ab.textContent="Add";
DOM["#phbGets"].querySelectorAll=function(){ return [ab]; }; phbHoldPaint(); OUT.conHeld=ab.disabled;
PHB.onConsole=false; phbHoldPaint(); OUT.pcHeld=ab.disabled;
"""


def judge_gets(o, want_missing):
    a = o["all"]
    return [
        (a["heads"] == ["Jailbreak & loaders", "Network & system", "Mounts", "Emulators", "Apps & streaming", "Tools & debug",
                        "Other systems", "Games"], "in All it is grouped by section, in the strip's order", a["heads"]),
        (a["games"] == ["Every game", "Grand Theft Auto VI"], "...Games by game", a["games"]),
        (len(set(a["rows"])) == len(a["rows"]) and set(GTA[:4]) <= set(a["rows"]) and "leonidaloader" not in a["rows"],
         "the game's payloads are a row each, and a file nobody publishes is none", a["rows"]),
        (a["n"] == str(want_missing), "the badge counts everything missing", (a["n"], want_missing)),
        (a["add"] is True and a["off"] is False and a["swap"] is False, "'Add a file from this device' is the first tile on a PC", a),
        (o["one"]["heads"] == [] and o["one"]["rows"] and set(o["one"]["rows"]) < set(a["rows"])
         and o["one"]["words"] == ["Show all"], "in a section it lists that section, with a way to everything", o["one"]),
        (a["c"] == a["n"] == str(a["fresh"]) and o["one"]["c"] == str(o["one"]["fresh"]) and o["one"]["c"] != a["c"] and o["shown"]["c"] == a["c"]
         and o["full"][0] == "" and int(o["full"][1]) > 0 and o["full"][2] > 0,
         "its heading counts what is under it, and the badge everything", (a["c"], a["n"], a["fresh"], o["one"]["c"], o["one"]["fresh"], o["full"])),
        (o["focus"] == [True, True], "a press of Show all leaves the D-pad on that button, though it was drawn again", o["focus"]),
        (o["ps4"] == [["a4"], ["Show all"], ""], "Show all on one console's tab is not the other's", o["ps4"]),
        (o["ends"] == [["Show all"], True] and o["tab"] == "", "...and it ends with the section, and with the tab", (o["ends"], o["tab"])),
        (o["can"] == [[False, False], [True, True], [False, False]], "'Add a file' is offered only where the PC says it takes one", o["can"]),
        (o["one"]["n"] == a["n"], "...and its badge still counts everything missing", (o["one"]["n"], a["n"])),
        (o["shown"]["rows"] == len(a["rows"]) and o["shown"]["words"] == ["Emulators"], "...Show all lists everything, and goes back", o["shown"]),
        (o["tv"] is False, "no Add tile on a television", o["tv"]),
        (o["con"] is True and o["conHeld"] is True and o["pcHeld"] is False, "...and a dead one where no PC answers",
         (o["con"], o["conHeld"], o["pcHeld"])),
    ]


# =================================================================================================
# ADD A FILE FROM THIS DEVICE
# =================================================================================================
ADD = r"""
var inp=new FakeEl("input",""); inp.files=[]; inp.click=function(){ this.clicked=(this.clicked||0)+1; }; DOM["#phbAddFile"]=inp;
API=PC; PHB.base=PC; PHB.platform="PS5"; PHB.open=true; PHB.items=[];
NET=function(u){ return u.indexOf("/api/payloads")>=0?{ok:true,items:[],platform:"PS5",console:"ps5",console_id:"x",console_answered:true,sig:"s"}:{}; };
var add=new FakeEl("button","ur phbAdd"); add.setAttribute("data-hold","add:*"); add.textContent="Add a file from this device";
DOM["#phbGets"]=new FakeEl("div","phbups"); DOM["#phbGets"].querySelectorAll=function(){ return [add]; };
phbAddPick(); OUT.clicked=inp.clicked;
var F={name:"Leonida #1 & 2.elf",size:1000}; inp.files=[F]; inp.onchange();
var x=XS[0];
OUT.req={m:x.m, u:x.u.replace(PC,""), h:x.h, raw:(x.b===F), label:add.textContent, dis:add.disabled};
x.upload.onprogress({lengthComputable:true,loaded:420,total:1000}); OUT.pct=add.textContent;
phbAddPick(); OUT.second=inp.clicked;
x.responseText=JSON.stringify({ok:true,why:"phb_add_done",args:{name:"leonida.elf",folder:"Game Mods/PS5/GTA 6"},message:"english"}); TOASTS=[]; FETCHES=[];
x.onload(); await settle();
OUT.done={toast:TOASTS.slice(), label:add.textContent, dis:add.disabled, again:urls().filter(function(u){ return /\/api\/payloads(\?|$)/.test(u); }).length};
/* refused: its own sentence, in this page's language when it has the key, else the PC's */
async function refused(a){ TOASTS=[]; inp.onchange(); var y=XS[XS.length-1]; y.responseText=a; y.onload(); await settle(); return TOASTS.slice(); }
OUT.exists=await refused(JSON.stringify({ok:false,error:"exists",why:"phb_add_exists",args:{folder:"Payloads/PS5/X"},message:"e"}));
OUT.ps4=await refused(JSON.stringify({ok:false,why:"phb_add_ps4_payload",message:"e"}));
OUT.other=await refused(JSON.stringify({ok:false,error:"too_large",message:"That file is over 512 MB."}));
OUT.junk=await refused("<html>");
TOASTS=[]; inp.onchange(); XS[XS.length-1].onerror(); await settle(); OUT.cut=TOASTS.slice();
PHB.onConsole=true; var n0=inp.clicked; phbAddPick(); OUT.conClicks=inp.clicked-n0;
"""


ADD_PRE = r"""
var XS=[];
function XMLHttpRequest(){ this.h={}; this.upload={}; XS.push(this); }
XMLHttpRequest.prototype.open=function(m,u,a){ this.m=m; this.u=u; this.a=a; };
XMLHttpRequest.prototype.setRequestHeader=function(k,v){ this.h[k]=v; };
XMLHttpRequest.prototype.send=function(b){ this.b=b; };
"""


def judge_add(o):
    q = o["req"]
    return [
        (o["clicked"] == 1 and o["conClicks"] == 0, "the tile opens the file picker - never on a console's own page", (o["clicked"], o["conClicks"])),
        (q["m"] == "POST" and q["u"] == "/api/payloads/add?name=Leonida%20%231%20%26%202.elf&platform=PS5"
         and q["h"] == {"X-PMS-Request": "1", "Content-Type": "application/octet-stream"} and q["raw"] is True,
         "a raw marked POST to the PC, the file itself its body", q),
        (q["label"] == "Adding the file... 0%" and q["dis"] is True and o["pct"] == "Adding the file... 42%" and o["second"] == 1,
         "...the tile says how far it is, and a second press waits", (q, o["pct"], o["second"])),
        (o["done"]["toast"] == [["leonida.elf is now in Game Mods/PS5/GTA 6", "ok"]] and o["done"]["dis"] is False
         and o["done"]["label"] == "Add a file from this device" and o["done"]["again"] >= 1,
         "...it says where the file went, and the panel looks again", o["done"]),
        (o["exists"] == [["Payloads/PS5/X already holds a different file with that name", "err"]]
         and o["ps4"] == [["This is a PS4 payload - a PS5 cannot run it.", "err"]]
         and o["other"] == [["That file is over 512 MB.", "err"]], "a refusal is said in its own words",
         (o["exists"], o["ps4"], o["other"])),
        (o["junk"] == [["That did not work", "err"]] and o["cut"] == [["That did not work", "err"]],
         "...and so is an upload that did not end", (o["junk"], o["cut"])),
    ]


# =================================================================================================
# A NAME THAT IS HTML
# =================================================================================================
# A game's name is a package's own text, a folder under Game Mods is what somebody called it, a drive has a label: every
# one of them is drawn here by the page's real functions, with its real esc(), and none of them makes a tag.
EVIL = r"""
var X='"><img src=x onerror=alert(1)>', SAFE="&lt;img src=x";
function tags(h){ return {bad:(String(h).match(/<img/g)||[]).length, shown:(String(h).match(/&lt;img src=x/g)||[]).length}; }
PHB.platform="PS5"; PHB.canAdd=true; PHB.secs={PS5:"all"}; DOM["#phbGets"]=new FakeEl("div","phbups");
state.games=[{title_id:"PPSA1",name:"Game "+X}];
PHB.items=[{id:"a"+X,title:"Payload "+X,blurb:"blurb "+X,kind:"payload",platform:"PS5",repo:"x/a",have:false,here:false,offer:true,game:{name:"N",title_ids:["PPSA1"]}},
           {id:"b",title:"B",kind:"payload",platform:"PS5",repo:"x/b",have:true,here:true,path:"Game Mods/PS5/Folder "+X+"/b.elf"}];
phbGetsPaint(); OUT.gets=tags(DOM["#phbGets"].innerHTML); OUT.heads=(DOM["#phbGets"].innerHTML.match(/<div class="uh game"><span>[^<]*/g)||[]);
/* the Updates drawer, with what an Update of an item changes */
PHB.items=[{id:"u",title:"U",kind:"payload",platform:"PS5",repo:"x/u",note_update:"Note "+X}]; PHB.console="ps5"; PHB.upsFor="ps5"; PHB.upsAnswered=true; DOM["#phbUps"]=new FakeEl("div","phbups");
PHB.ups=[{id:"u",platform:"PS5",title:"U",have:"1",tag:"2",newer:true,asset:"u.elf"}]; phbUpsPaint(); OUT.ups=tags(DOM["#phbUps"].innerHTML); PHB.ups=[]; PHB.items=[];
/* a library row, with the drive it is on */
OUT.row=tags(drawerRow({name:"Title "+X,version:"1"+X,size:5,file:"file"+X+".pkg",drive:"D:",drive_label:"Label "+X,install_key:"k"+X},""));
OUT.tip=/^<div class="info tip" data-tip="[^"<>]*">/.test(drawerRow({name:"T",size:5,file:"f"+X,drive:"D:",drive_label:X},""));
/* the pills of a game's own panel: the real openDrawer, as far as the pills */
DOM["#dbanner"]=new FakeEl("div",""); DOM["#dtitle"]=new FakeEl("div",""); DOM["#dchips"]=new FakeEl("div","");
var G={title_id:"PPSA1"+X,name:"Game "+X,platform:"PS5",region:"US"+X,source_pc:"PC "+X,version:"1",updates:[],dlc:[],hosts:[{pc:"one"},{pc:"Other "+X}],
       base:[{install_key:"k",file:"F"+X+".pkg",version:"1"+X,drive:"D:",drive_label:"Label "+X,copies:[{drive:"E:",label:"Copy "+X}]}]};
try{ openDrawer(G); }catch(e){ OUT.stopped=String(e&&e.message||e); }
OUT.pills=tags(DOM["#dchips"].innerHTML); OUT.also=(DOM["#dchips"].innerHTML.match(/<b>Also on<\/b><i>[^<]*/)||[""])[0];
OUT.where=(DOM["#dchips"].innerHTML.match(/data-tip="([^"]*)"><b>Located on<\/b><i>([^<]*)/)||[]).slice(1);
/* the rows of a game's payloads are written as text, never as markup */
API=PC; PHB.base=PC; PHB.items=[]; state.consoles=[{id:"ps5",platform:"ps5",name:"PS5"}];
NET=function(u){ return u.indexOf("payloads-catalog.json")>=0?{items:[{id:"m",kind:"payload",platform:"PS5",game:{title_ids:["PPSA1"]}}]}:{ok:true,console:"ps5",items:[{id:"m"+X,title:"Mod "+X,needs:"needs "+X,kind:"payload",platform:"PS5",have:true,here:true,
  con:{answered:true,held:true,version:"1"+X},game:{title_ids:["PPSA1"],versions:["2"+X],menu:X,when:"before"}}]}; };
var sec=gameSection({title_id:"PPSA1",name:X}); await advance(100); await settle();
function htmls(n,a){ a.push(n._html||""); (n.children||[]).forEach(function(c){ htmls(c,a); }); return a; }
OUT.game={bad:tags(htmls(sec,[]).join("\n")).bad, rows:Object.keys(sec._rows||{}).length, t:sec._rows?sec._rows[Object.keys(sec._rows)[0]].querySelector(".t").textContent:""};
"""
EVIL_FNS = ["esc", "drawerRow", "partLabel", "openDrawer", "whereIs", "driveWords", "copyDrives", "hostNames", "isOnPC"]
EVIL_PRE = ("var _drawerColT=null; function coverStyle(){ return ''; } function hasArt(){ return false; } function initials(){ return 'X'; }\n"
            "function fillConsoleSel(){} function panelConsole(){ return 'ps5'; } function modsConsole(){ return 'ps5'; } function stateOfOn(){ return 'none'; }\n"
            "function installsAsBackup(){ return false; } function installedSizeOn(){ return 0; } function installedDriveOn(){ return ''; } function ico(){ return ''; }\n")


def judge_evil(o):
    return [
        (o["gets"]["bad"] == 0 and o["gets"]["shown"] >= 4 and len(o["heads"]) == 2 and all("&lt;img" in h for h in o["heads"]),
         "Get more: a game's name, a folder's and an item's make no tag", (o["gets"], o["heads"])),
        (o["ups"] == {"bad": 0, "shown": 2}, "the Updates drawer: an item's own note makes no tag", o["ups"]),
        (o["row"]["bad"] == 0 and o["row"]["shown"] >= 6 and o["tip"] is True, "a library row: its file, its version and its drive's label make none", o["row"]),
        (o["pills"]["bad"] == 0 and o["pills"]["shown"] >= 5 and "&lt;img" in o["also"] and "E: (Copy" in o["also"],
         "the game's own pills: the other PCs, the other drives and the rest make none", (o["pills"], o["also"], o.get("stopped"))),
        (len(o["where"]) == 2 and len(o["where"][0]) > 22 and o["where"][0] == o["where"][1] and "On D: (Label" in o["where"][0],
         "...and where it is, which the pill cuts short, is whole in its tooltip", o["where"]),
        (o["game"]["bad"] == 0 and o["game"]["rows"] == 1 and "<img" in o["game"]["t"], "a game's payloads are written as text", o["game"]),
    ]


# =================================================================================================
# GREEN MEANS IT WORKS, IN EVERY WINDOW
# =================================================================================================
GREEN = r"""
/* the shared table's rows as items of a game: painted as a tile, and as a row of that game's own panel */
OUT.rows=WORKS.map(function(r){
  var it={id:r.id,kind:"payload",platform:"PS5",title:r.id,asset:r.id,ext:".elf",file:r.id+".elf",here:true,section:"games",game:{name:"G",title_ids:["PPSA38500"]}}, k;
  for(k in r.it) it[k]=r.it[k]; it.con=r.con; it.live=(r.con.answered===false)?null:r.con.running; it._k=r.id+"|PS5";
  PHB.items=[it]; PHB.console="ps5"; PHB.platform="PS5"; PHB.choice="";
  var b=tile(), g; phbPaintTile(b,it); g=gameRow(it,{items:[it],all:[it],onCon:false},"");
  return {id:r.id, want:r.works, cls:b.className.split(" ").filter(function(c){ return c==="on"||c==="idle"||c==="na"||c==="conf"; }).join(), word:phbTileLine(it).word, on:g.on, state:g.state};
});
/* a file of the user's own that nobody holds any more, while it runs - and once it has ended */
OUT.own=[true,false].map(function(run){ return phbTileLine({id:"o",kind:"payload",platform:"PS5",title:"O",local_only:true,here:false,con:{answered:true,held:false,running:run}}).word; });
/* WHAT A PRESS DOES ON EACH: one that works opens its verbs, one that does not is started at once, whatever its layer - the
   same rows with nothing that asks (no time to send it, no version of its game) */
var DID=[], DO=phbDo, L_AGE=AGE; phbDo=function(i,b,a){ DID.push(a); };     /* (AGE: a PC of this page's age answers) */
OUT.press=WORKS.map(function(r){
  var it={id:r.id,kind:"payload",platform:"PS5",title:r.id,asset:r.id,ext:".elf",file:r.id+".elf",here:true,section:"games"}, k;
  for(k in r.it) it[k]=r.it[k];
  if(it.game) it.game={name:"G",title_ids:["PPSA38500"]};
  it.con=r.con; it.live=(r.con.answered===false)?null:r.con.running; it._k=r.id+"|PS5";
  PHB.items=[it,L_AGE]; PHB.choice=""; DID=[]; var b=tile(); phbPaintTile(b,it); phbPress(it,b);
  return {id:r.id, want:r.works, open:PHB.choice===it._k, did:DID.join()};
});
phbDo=DO; PHB.choice="";
/* WHAT RUNS HAS TWO VERBS, RUN AND SEND AGAIN, whoever's it is - a payload of the user's own, in no catalogue (curated false),
   and one of the catalogue's - and a Run of either goes to the PC, which knows how it is started again */
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; NET=function(u){ return u.indexOf("/api/payloads/run")>0?{ok:true,message:"Sent"}:{ok:true,unchanged:true}; };
OUT.mine=[]; var MI=[false,true];
for(var mi=0;mi<MI.length;mi++){
  var my={id:"mytool",_k:"mytool|PS5",kind:"payload",platform:"PS5",title:"mytool",file:"mytool.elf",here:true,curated:MI[mi],on_update:"",con:{answered:true,api:2,held:true,running:true,ran_boot:true,version:"1"}};
  PHB.items=[my]; PHB.choice=""; FETCHES=[]; TOASTS=[]; var mb=tile(); phbPaintTile(mb,my); phbPress(my,mb);
  var vs=mb.querySelector(".ch").children.map(function(x){ return x.textContent; });
  phbDo(my,mb,"run",true); await settle();
  OUT.mine.push({verbs:vs, sent:urls().filter(function(u){ return u.indexOf("/api/payloads/run")>0; }).length, toast:TOASTS.length?TOASTS[0][0]:""});
}
"""


def judge_green(o):
    r = o["rows"]
    off = [x for x in r if (x["cls"] == "on") is not x["want"] or x["cls"] not in ("on", "idle")]
    row = [x for x in r if x["on"] is not x["want"]]
    said = [x for x in r if x["want"] and (x["word"] != x["state"] or x["word"] not in ("Running", "Started this boot", "Installed"))]
    left = [x for x in r if not x["want"] and x["word"] in ("Running", "Started this boot", "Installed")]
    return [
        (len(r) >= 15 and {x["want"] for x in r} == {True, False} and not off, "the tile's colour is the one answer, for every kind of evidence", off[:4]),
        (not row, "...and the game's own panel gives the same, for every kind of evidence", row[:4]),
        (not said and not left, "...in the same words, and a word of one that works stands under no other", (said[:3], left[:3])),
        ({x["word"] for x in r if x["want"]} == {"Running", "Started this boot", "Installed"}, "...each of the three of them somewhere (control)",
         sorted({x["word"] for x in r})),
        (o["own"][0] == "Running" and o["own"][1] not in ("Running", "Not running"),
         "...and one that runs says so though nobody holds its file, which is asked for only once it has ended", o["own"]),
        (len(o["press"]) == len(r) and all(x["open"] is x["want"] and x["did"] == ("" if x["want"] else "run") for x in o["press"]),
         "a press opens the verbs of one that works and starts one that does not at once, for every kind of evidence",
         [x for x in o["press"] if x["open"] is not x["want"] or x["did"] != ("" if x["want"] else "run")][:4]),
        # REWRITTEN 4.0.0: one of the catalogue's had a third verb, Restart, and the page answered its Run by itself.
        (all(x["verbs"] == ["Run", "Send again"] and x["sent"] == 1 and x["toast"] == "Sent" for x in o["mine"]),
         "what runs has Run and Send again and no third verb, whoever's it is, and a Run is asked of the PC", o["mine"]),
    ]


P_GREEN = [
    ("phbHasRow", 'it.kind==="payload" ? phbWorks(it) : it.installed!==false;',
     'it.kind==="payload" ? (it.live===true || !!(it.installs && it.con && it.con.installed===true)) : it.installed!==false;'),
    ("phbHasRow", 'it.kind==="payload" ? phbWorks(it) : it.installed!==false;',
     'it.kind==="payload" ? (phbWorks(it) || it.layer==="jailbreak") : it.installed!==false;'),
    ("phbPaintTile", "(q?[{k:q.act, w:q.w}]:phbActs(it))", '(q?[{k:q.act, w:q.w}]:phbActs(it).concat(it.curated===false?[]:[{k:"restart",w:t("phb_restart")}]))'),
    ("phbDo", "  var clash=(act===\"run\")?phbConflictOf(it):null;", '  if(act==="run" && it.con && it.con.running===true) return toast("x");\n  var clash=(act==="run")?phbConflictOf(it):null;'),
    ("phbPaintTile", 'it.kind==="payload" ? phbWorks(it) : it.installed===true;', 'it.kind==="payload" ? it.live===true : it.installed===true;'),
    ("gameRow", "  else if(con && phbWorks(it)){", "  else if(runs || (con && con.ran_boot)){"),
    ("phbStaysOn", 'con.ran_boot===true && (stays==="boot" || (stays==="game" && !!con.game_now))', "con.ran_boot===true"),
    ("phbStaysOn", 'con.ran_boot===true && (stays==="boot" || (stays==="game" && !!con.game_now))', "false"),
    ("phbWorks", "  if(c.answered===false) return false;\n", ""),
    ("phbTileLine", "    if(phbWorks(it)) pw=phbWorksWord(it);\n    else ", "    "),
    ("phbTileLine", "con.held!==true && !phbWorks(it)) out.word=phbLocalDrop(it);", "con.held!==true) out.word=phbLocalDrop(it);"),
]


# =================================================================================================
# THE ASKS OF A TILE
# =================================================================================================
ASKS = r"""
function it(id){ return PHB.items.filter(function(i){ return i.id===id; })[0]; }
function C(o){ var c={answered:true,held:true,running:false,ran_boot:false,game_now:"",version:"1",version_from:"payload-manager"}; for(var k in o) c[k]=o[k]; return c; }
API=PC; PHB.base=PC; PHB.platform="PS5"; PHB.console="ps5"; PHB.items=ITEMS; state.games=[LIB]; state.consoles=[{id:"ps5",platform:"ps5"}];
NET=function(u){ return u.indexOf("/api/payloads/run")>0?{ok:true,message:"Started"}:(u.indexOf("/api/payloads")>=0?{ok:true,unchanged:true}:{}); };
function runs(){ return urls().filter(function(u){ return /\/api\/payloads\/(run|send|load|update)\b/.test(u); }).length; }
function sent(){ return FETCHES.filter(function(f){ return /\/api\/payloads\/(run|send|load|update)\b/.test(f.url); }).map(function(f){ return f.body?JSON.parse(f.body):pathOf(f.url); }); }
/* one press of the tile; where it asks, the answer a second later, on the one button it has then */
async function press(id){
  var i=it(id), b=tile(), out={}; i._k=id+"|x"; PHB.choice=""; PHB.armTile=null; TOASTS=[]; FETCHES=[];
  phbPaintTile(b,i); phbPress(i,b); await settle(); out.first=runs(); out.open=(PHB.choice===i._k); await advance(800);
  var ch=b.querySelector(".ch"), v;
  if(out.open){ phbPaintTile(b,i); v=ch.children[0]; out.arm=ch.children.map(function(x){ return x.className+": "+x.textContent; });
    v.onclick({preventDefault:function(){},stopPropagation:function(){}}); await settle(); out.second=runs(); }
  out.toast=TOASTS.slice(); out.sent=sent(); out.left=ch.children.length; return out;
}
PHB.items.forEach(function(i){ i.con=C({}); i.live=false; });
OUT.plain=await press("vi-patch");
it("vi-patch").con.game_now="PPSA38500"; OUT.before=await press("vi-patch"); it("vi-patch").con.game_now="";
it("leonidaloader").con.game_now="PPSA38500"; OUT.running=await press("leonidaloader");
state.games=[{title_id:"PPSA38500",name:"Grand Theft Auto VI",on_consoles:["ps5"],console_state:{ps5:{version:"01.003.000"}}}];
OUT.version=await press("lpz-framegen"); state.games=[LIB];
/* (its patch is in the running game - and once that game is closed, a start this boot is no conflict) */
var GU=it("gtavi-unlockfps").con; GU.ran_boot=true; GU.game_now="PPSA38500"; OUT.conflict=await press("lpz-framegen");
GU.game_now=""; OUT.conflictOver=await press("lpz-framegen"); GU.ran_boot=false;
it("shadowmountplus").con.running=true; OUT.hard=await press("kraken-mount");
it("kraken-mount").confirm_note="Read this."; OUT.hard2=await press("kraken-mount"); it("kraken-mount").confirm_note=""; it("shadowmountplus").con.running=false;
/* ---- two homebrew enablers: the second is refused before a request, whichever it is, and told what makes room for it ---- */
var ON=it("onionhen"), HY=it("hyperhen"), NO1="OnionHEN is already loaded - restart the console to load HyperHEN instead.", NO2="HyperHEN is already loaded - restart the console to load OnionHEN instead.";
OUT.hens=[];
ON.con.running=true; OUT.hens.push([await press("hyperhen"),NO1]); ON.con.running=false;
HY.con.ran_boot=true; OUT.hens.push([await press("onionhen"),NO2]);
PHB.onConsole=true; ON.here=true; OUT.hens.push([await press("onionhen"),NO2]); PHB.onConsole=false; HY.con.ran_boot=false;
OUT.henFree=await press("onionhen");
OUT.henSaid=[phbRefused(HY,{ok:false,error_code:"conflict",other:"onionhen"}),phbRefused(ON,{ok:false,error:"conflict",other:"hyperhen",detail:"x"})]; OUT.henWant=[NO1,NO2];
/* ---- the jailbreak layer: nothing is asked; what would take the console away is ---- */
OUT.jb=await press("ps5debug-ng"); OUT.nup=await press("ps5-linux-loader");
/* ---- a warning of its own asks whatever the layer, on both lanes, once; an Update never does ---- */
var PM=it("ps4mount"), LAYER=PM.layer||""; PM.confirm_note="Never put the PS5 in rest mode while it runs.";
OUT.note=await press("ps4mount"); OUT.layer=LAYER;
FETCHES=[]; await phbAct(PM,"run",{armed:false,confirmed:true}); OUT.unarmed=sent();
FETCHES=[]; phbUpOne({id:"ps4mount",platform:"PS5",title:"PS4Mount",have:"1",tag:"2",newer:true}); await settle(); OUT.noteUp=sent();
PHB.hold={}; PHB.onConsole=true; PM.here=true; PM.file="ps4mount.elf"; OUT.noteCon=await press("ps4mount"); PHB.onConsole=false; PM.confirm_note="";
/* ---- the question never stands over the button that answers it ---- */
DOM["#toasts"]=new FakeEl("div","toasts"); DOM["#toasts"].getBoundingClientRect=function(){ return {left:18,right:358,top:620,bottom:702}; };
function corner(r){ var b=new FakeEl("button",""); b.getBoundingClientRect=function(){ return r; }; phbAsk(["Q"],b); return DOM["#toasts"].classList.contains("away"); }
OUT.corner=[corner({left:69,right:252,top:640,bottom:700}),corner({left:69,right:252,top:300,bottom:349}),corner({left:640,right:820,top:640,bottom:700}),corner({left:69,right:252,top:640,bottom:700})];
await advance(13000); OUT.corner.push(DOM["#toasts"].classList.contains("away"));
/* ---- one question at a time, and it goes with its answer or with its row; any other toast stays ---- */
var TB=DOM["#toasts"], REAL=toast, JB=it("ps5-linux-loader"), QB=tile(), EVQ={preventDefault:function(){},stopPropagation:function(){}}; JB._k="q|x";
TB.querySelectorAll=function(){ return TB.children.filter(function(x){ return x.getAttribute("data-ask"); }); };
Object.defineProperty(TB,"lastChild",{get:function(){ return TB.children[TB.children.length-1]; }});
toast=function(m,k){ var e=new FakeEl("div","toast "+k); e.textContent=m; TB.appendChild(e); };
function up(){ return TB.children.map(function(x){ return x.textContent; }); }
async function armQ(){ PHB.choice=""; PHB.armTile=null; phbPress(JB,QB); await advance(800); }
toast("Downloaded","ok"); phbAsk(["One"],QB); phbAsk(["Two"],QB); OUT.ask1=up(); phbAskOver();
await armQ(); OUT.askUp=up().length; phbPaintTile(QB,JB); var OB=tile(), OI=it("ftpsrv"); OI._k="o|x"; OI.con.running=true; phbPaintTile(OB,OI); OUT.askKept=up().length; phbPress(OI,OB); OUT.askClosed=up(); OI.con.running=false;
await armQ(); QB.parts.ch.children[0].onclick(EVQ); OUT.askDone=up(); await settle(); toast=REAL;
/* a server that refuses for the same reason: named, not coded */
OUT.said=phbRefused(it("kraken-mount"),{ok:false,error:"conflict",other:"shadowmountplus",detail:"x"});
"""


def judge_asks(o):
    # REWRITTEN 4.0.0: three presses were counted - the row, its verb, the verb again - and the jailbreak layer asked always.
    def asks(g, sentence):
        """The tile itself says what its next press does, and has nothing else on it; the sentence stays beside the panel."""
        return (g.get("first") == 0 and g.get("open") is True and g.get("arm") == ["b arm: Press again to send it"]
                and g.get("second") == 1 and g["toast"][0] == [sentence, "warn hold"])
    lin = CUR["payloads"]["ps5-linux-loader"].get("confirm_note") or ""
    return [
        (o["plain"]["first"] == 1 and not o["plain"]["open"], "nothing wrong: one press starts it", o["plain"]),
        (asks(o["before"], "Grand Theft Auto VI is running - this one works when it is sent before the game starts. Press again to send it now."),
         "before its game, while it runs: asked once, in those words", o["before"]),
        (o["running"]["first"] == 1, "...and one for a running game is not asked then", o["running"]),
        (asks(o["version"], "Made for 01.002.001, 01.002.002 - this game is 01.003.000, so it will most likely refuse. Press again to send it anyway."),
         "another version of the game is asked", o["version"]),
        (asks(o["conflict"], "GTA VI FPS Unlocker is running and changes the same things. Press again to send it anyway."),
         "beside one that changes the same things is asked", o["conflict"]),
        # REWRITTEN 4.0.0: a start this boot was a conflict for the rest of the boot, whatever had ended since.
        (o["conflictOver"]["first"] == 1 and o["conflictOver"]["open"] is False, "...and one that has ended is not", o["conflictOver"]),
        (o["hard"]["first"] == 0 and o["hard"]["open"] is False and o["hard"]["toast"]
         and o["hard"]["toast"][-1][0] == "ShadowMountPlus is running - stop it from its own page before starting Kraken Mount.",
         "two mounters never run together: refused before a request", o["hard"]),
        (o["hard2"]["open"] is False and o["hard2"]["left"] == 0 and o["hard2"]["sent"] == [] and len(o["hard2"]["toast"]) == 1
         and o["hard2"]["toast"][0][0].startswith("ShadowMountPlus is running"),
         "...and before a question of its own, which would have had no answer", o["hard2"]),
        (len(o["hens"]) == 3 and all(g["first"] == 0 and g["open"] is False and g["sent"] == [] and g["toast"] == [[want, "err"]] for g, want in o["hens"])
         and o["henFree"]["first"] == 1,
         "two homebrew enablers never run together: the second is refused, with what makes room for it, on both lanes", (o["hens"], o["henFree"])),
        (o["henSaid"] == o["henWant"], "...also where the server is the one that refuses", o["henSaid"]),
        (CUR["payloads"]["ps5debug-ng"]["layer"] == "jailbreak" and o["jb"]["first"] == 1 and o["jb"]["open"] is False and o["jb"]["sent"][0].get("confirm") == 1
         and o["jb"]["sent"][0].get("from") == "tile" and not any(x[1] == "warn hold" for x in o["jb"]["toast"]),
         "the jailbreak layer runs on one press, with nothing asked", o["jb"]),
        (bool(lin) and asks(o["nup"], lin), "...but what would take the console away says so first, and runs on the second", o["nup"]),
        (o["layer"] == "" and asks(o["note"], "Never put the PS5 in rest mode while it runs.") and o["note"]["sent"][0].get("confirm") == 1,
         "an item with a warning of its own asks the same, whatever its layer", (o["layer"], o["note"])),
        (asks(o["noteCon"], "Never put the PS5 in rest mode while it runs.") and o["noteCon"]["sent"] == ["/api/payloads/load?name=ps4mount.elf"],
         "...on a console's own page too, where the page is the only one that can", o["noteCon"]),
        (o["unarmed"][0].get("confirm") == 0, "...and the PC is told yes only by the press that was one", o["unarmed"]),
        (len(o["noteUp"]) == 1 and o["noteUp"][0].get("from") == "updates" and o["noteUp"][0].get("confirm") == 1, "...and an Update never asks", o["noteUp"]),
        (o["corner"] == [True, False, False, True, False], "the question never stands over the button that answers it", o["corner"]),
        (o["ask1"] == ["Downloaded", "Two"] and o["askUp"] == 2 and o["askKept"] == 2 and o["askClosed"] == ["Downloaded"] and o["askDone"] == ["Downloaded"],
         "one question at a time, and it goes with its answer or with its row", (o["ask1"], o["askUp"], o["askClosed"], o["askDone"])),
        (o["said"] == "ShadowMountPlus is running - stop it from its own page before starting Kraken Mount.",
         "a server's own refusal names both payloads", o["said"]),
    ]


# A D-PAD ON A TILE: the tile at work is not disabled (a disabled button loses the focus to the page), its verbs are made
# anew on every repaint, and it is given back what it stood on.
TILE_FOCUS = r"""
globalThis.document={activeElement:null}; FakeEl.prototype.focus=function(){ document.activeElement=this; };
var ev={preventDefault:function(){},stopPropagation:function(){}}, GATE=deferred(), SENT=0;
API=PC; PHB.base=PC; PHB.platform="PS5"; PHB.console="ps5"; PHB.open=true; DOM["#phbPay"]=new FakeEl("div",""); DOM["#phbHb"]=new FakeEl("div","");
function hen(o){ var x={id:"hen",title:"HEN",kind:"payload",platform:"PS5",layer:"jailbreak",file:"hen.elf",path:"p",have:true,here:true,live:false,con:{answered:true,held:true,running:false,version:"1"}}; for(var k in (o||{})) x[k]=o[k]; return x; }
var UP={answered:true,held:true,running:true,version:"1"}, ANS=null;
NET=function(u){ if(/\/api\/payloads\/(run|send)\b/.test(u)){ SENT++; return ANS||GATE.p; } return {ok:true,unchanged:true}; };
PHB.items=[hen({live:true,con:UP})]; phbFill(DOM["#phbPay"],"payload"); var T=DOM["#phbPay"]._phbMap[PHB.items[0]._k], ch=T.querySelector(".ch"), at=function(){ return ch.children.indexOf(document.activeElement); };
T.focus(); T.onclick({}); await advance(800); ch.children[1].focus(); phbPaint(); OUT.repaint=[ch.children.length,at()];
/* a press under or beside a verb leaves the row where it is; the name above it, and a key, are the tile's */
ch.getBoundingClientRect=function(){ return {top:100}; }; OUT.miss=[]; T.onclick({clientY:130}); OUT.miss.push(PHB.choice!==""); T.onclick({clientY:90}); OUT.miss.push(PHB.choice!==""); T.onclick({}); T.onclick({}); OUT.miss.push(PHB.choice!=="");
/* what the server asks back: the row is the question, and the tile's own press - anywhere on it, or a key - is the answer */
ANS={ok:false,needs_confirm:true,downgrade:true,message:"The PS5 has a newer one."}; T.focus(); T.onclick({}); await advance(800); ch.children[1].focus(); ch.children[1].onclick(ev); await settle();
OUT.back=[ch.children.length,ch.children[0].textContent,document.activeElement===T,SENT]; ANS={ok:true,message:"Sent"}; T.onclick({}); OUT.back.push(SENT); await advance(800); T.onclick({clientY:130}); await settle(); OUT.back.push(SENT,PHB.choice); await advance(10); ANS=null; SENT=0;
/* a tile that asks by itself keeps the D-pad where it pressed, over a repaint too, and every place on it is the answer */
PHB.items=[hen({confirm_note:"It takes the console away."})]; phbFill(DOM["#phbPay"],"payload"); T.focus(); T.onclick({}); phbPaint(); OUT.armed=[ch.children.length,ch.children[0].textContent,document.activeElement===T,SENT]; await advance(800);
T.onclick({clientY:130}); await settle(); OUT.busy=[document.activeElement===T,T.getAttribute("aria-disabled"),T.disabled,SENT];
T.onclick({}); await settle(); OUT.twice=[SENT,PHB.choice]; GATE.res({ok:true,message:"Sent"}); await settle(); await advance(10); OUT.done=[document.activeElement===T,T.getAttribute("aria-disabled")];
"""


def judge_tile_focus(o):
    return [
        (o["repaint"] == [2, 1] and o["armed"] == [1, "Press again to send it", True, 0], "a tile's verbs keep a D-pad's place over a repaint, and so does one that asks",
         (o["repaint"], o["armed"])),
        (o["busy"] == [True, "true", False, 1] and o["done"] == [True, "false"], "...and the tile has it while it works, and after", (o["busy"], o["done"])),
        (o["twice"] == [1, ""], "...and a press of a tile at work does nothing", o["twice"]),
        (o["miss"] == [True, False, False], "a near miss of a verb is not a press of the tile - its name is, and a key", o["miss"]),
        # REWRITTEN 4.0.0: "it is running already" closed a row. No press is answered that way any more; what is left to check of a
        # row that turns into a question is that the tile under the D-pad answers it.
        (o["back"] == [1, "Press again to put the older one on it", True, 1, 1, 2, ""],
         "what the server asks back stands where the row was, and the next press of the tile is the answer - a double click is not", o["back"]),
    ]


# =================================================================================================
# A GAME'S OWN PANEL
# =================================================================================================
PANEL = r"""
function row(k){ return GPL.sec._rows[k+"|PS5"]; }
function part(k,c){ var r=row(k), e=r&&r.querySelector(c); return e?e.textContent:null; }
function btns(k){ return row(k).querySelector(".gacts").children.map(function(b){ return b.textContent; }); }
function btn(k,w){ return row(k).querySelector(".gacts").children.filter(function(b){ return b.textContent===w; })[0]; }
function asked(re){ return FETCHES.filter(function(f){ return re.test(f.url+" "+f.body); }).map(function(f){ return f.method+" "+pathOf(f.url)+" "+(f.body||""); }); }
DOM["#dbody"]=new FakeEl("div","dbody two-col"); DOM["#dback"]=new FakeEl("button","");
globalThis.document={activeElement:null}; FakeEl.prototype.focus=function(){ document.activeElement=this; };
async function open(g){ GPL.sec=null; GPL.k=""; GPL.at=0; FETCHES=[]; var s=gameSection(g); DOM["#dbody"].children=[]; var col=new FakeEl("div","dcol"); DOM["#dbody"].appendChild(col); col.appendChild(s);
  await advance(100); await settle(); return s; }
API=PC; PHB.base=PC; state.consoles=[{id:"ps5",platform:"ps5",name:"PS5"},{id:"ps4",platform:"ps4",name:"PS4"}];
state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]};
var VI=JSON.parse(JSON.stringify(LIB)); VI.installed_version=""; VI.console_state={ps5:{version:"01.002.001"},ps4:{version:"09.999"}}; VI.on_consoles=["ps5"];
state.games=[VI];
var ANSWER={ok:true,items:ITEMS,platform:"PS5",console:"ps5",console_answered:true}, LOAD={ok:true,message:"Started"};
NET=function(u,o){
  if(u.indexOf("payloads-catalog.json")>=0) return {items:CAT};
  if(/\/api\/payloads\/(run|send|load)/.test(u)) return LOAD;
  if(u.indexOf("/api/payloads")>=0) return ANSWER;
  return {};
};
/* ---- a title nothing is made for: the catalogue, once, and nothing else ---- */
var none=await open({title_id:"CUSA00001",name:"Other"});
OUT.none={shown:none.style.display, urls:urls().map(pathOf)};
none=await open({title_id:"CUSA00002",name:"Other two"}); OUT.none2=urls().length;
/* ---- GTA VI ---- */
var phb0=JSON.stringify([PHB.items.length,PHB.platform,PHB.sig]);
var s=await open(VI);
OUT.gta={shown:s.style.display, urls:urls().map(pathOf), rows:Object.keys(s._rows), phb:JSON.stringify([PHB.items.length,PHB.platform,PHB.sig])===phb0,
         t:part("vi-patch",".t"), st:part("vi-patch",".st"), ft:part("vi-patch",".ft"), mo:part("vi-patch",".mo"), b:btns("vi-patch"),
         lpz:{st:part("lpz-framegen",".st"), b:btns("lpz-framegen"), mo:part("lpz-framegen",".mo")},
         menu:part("ps5-mvfg",".mo"), nd:["ps5-mvfg","lpz-framegen","gtavi-unlockfps"].map(function(k){ return part(k,".nd"); }), tip:row("ps5-mvfg").getAttribute("data-tip"),
         unl:{st:part("gtavi-unlockfps",".st"), b:btns("gtavi-unlockfps")},
         leo:{st:part("leonidaloader",".st"), mo:part("leonidaloader",".mo"), b:btns("leonidaloader")}};
/* ---- another version on THIS console ---- */
VI.console_state.ps5.version="01.003.000"; gamePaint(); OUT.mis=part("lpz-framegen",".ft"); OUT.misFit=part("vi-patch",".ft");
/* ...and its press asks, with that version, before anything is sent (one that is not at work: what works ran on this version) */
var LZ=ITEMS.filter(function(i){ return i.id==="lpz-framegen"; })[0]; LZ.con.ran_boot=false; await gameRefresh(true);
FETCHES=[]; btn("lpz-framegen","Run").onclick(); await settle(); OUT.misAsk={req:asked(/\/run/).length, say:part("lpz-framegen",".as"), b:btns("lpz-framegen")[0]};
/* (the second half of a double click is no answer: the same button, a tenth of a second later) */
var LF=function(){ var y=btn("lpz-framegen","Press again to send it"); if(y) y.onclick(); };
await advance(100); LF(); await settle(); OUT.misAsk.dbl=asked(/\/run/).length; await advance(700); LF(); await settle(); await advance(100); OUT.misAsk.yes=asked(/\/run/).length;
VI.console_state.ps5.version="01.002.001"; LZ.con.ran_boot=true; await gameRefresh(true);
PROFILE.ps5=true; gamePaint(); OUT.ndTv=part("ps5-mvfg",".nd"); PROFILE.ps5=false; gamePaint();
/* ---- a warning of its own, whatever the layer ---- */
var MV=ITEMS.filter(function(i){ return i.id==="ps5-mvfg"; })[0]; MV.confirm_note="Read this first."; await gameRefresh(true);
FETCHES=[]; btn("ps5-mvfg","Run").onclick(); await settle(); OUT.gnote={req:asked(/\/run/).length, say:part("ps5-mvfg",".as")}; await advance(800);
btn("ps5-mvfg","Press again to send it").onclick(); await settle(); await advance(100); OUT.gnote.body=asked(/\/run/); MV.confirm_note=""; await gameRefresh(true);
/* ---- LEONIDA NEEDS PS5DEBUG-NG: its own Run is the one press, and the PC starts the other one before it ---- */
LOAD={ok:true,message:"Started",started_first:["ps5debug-NG"]}; FETCHES=[]; TOASTS=[]; btn("leonidaloader","Run").onclick(); await settle(); await advance(100);
OUT.leoRun={dbg:asked(/"id":"ps5debug/i), runs:asked(/\/api\/payloads\/(run|send)/), toast:TOASTS.slice(-1)};
/* ...one the PC does when the game closes says so; one it could not start at all says why */
LOAD={ok:true,message:"Leonida Menu starts when the game is closed.",waits:"game-running"}; TOASTS=[]; btn("leonidaloader","Run").onclick(); await settle(); await advance(100); OUT.leoWaits=TOASTS.slice(-1);
LOAD={ok:true,already_running:true,message:"Leonida Menu is running."}; TOASTS=[]; btn("leonidaloader","Run").onclick(); await settle(); await advance(100); OUT.leoRuns=TOASTS.slice(-1);
LOAD={ok:true,message:"Started"};
/* it and what it needs run now: the row says no more that it is needed, and has the second verb - a D-pad on a button that
   went is on the one that took its place */
btn("leonidaloader","Run").focus(); var LE=ITEMS.filter(function(i){ return i.id==="leonidaloader"; })[0]; ITEMS.filter(function(i){ return i.id==="ps5debug-ng"; })[0].con.running=true; LE.con.running=true; await gameRefresh(true); await settle();
var kids=row("leonidaloader").querySelector(".gacts").children; OUT.leoOn={b:btns("leonidaloader"), mo:part("leonidaloader",".mo"), focus:kids.indexOf(document.activeElement)};
kids[1].focus(); LE.con.running=false; await gameRefresh(true); await settle(); kids=row("leonidaloader").querySelector(".gacts").children; OUT.leoOff={b:btns("leonidaloader"), focus:kids.indexOf(document.activeElement)};
FETCHES=[]; LE.con.running=true; await gameRefresh(true); FETCHES=[]; btn("leonidaloader","Run").onclick(); await settle(); await advance(100); btn("leonidaloader","Send again").onclick(); await settle(); await advance(100); OUT.leoTwo=asked(/\/api\/payloads\/(run|send)/); LE.con.running=false; await gameRefresh(true);
/* ---- nothing polls this panel: a press reads it at once, and once more when the program has had time to show ---- */
await advance(6000); await settle();
var reads=function(){ return FETCHES.filter(function(f){ return f.method==="GET" && /^\/api\/payloads(\?|$)/.test(pathOf(f.url)); }).length; };
FETCHES=[]; btn("leonidaloader","Run").onclick(); await settle(); await advance(100); OUT.reads=[reads()]; await advance(5100); await settle(); OUT.reads.push(reads()); await advance(20000); await settle(); OUT.reads.push(reads());
LOAD={ok:false,message:"no"}; FETCHES=[]; btn("leonidaloader","Run").onclick(); await settle(); await advance(9000); await settle(); OUT.reads.push(reads()); LOAD={ok:true,message:"Started"};
/* ---- the asks, in the row; twenty seconds ---- */
ITEMS.filter(function(i){ return i.id==="vi-patch"; })[0].con.game_now="PPSA38500"; await gameRefresh(true);
FETCHES=[]; btn("vi-patch","Run").onclick(); await settle();
OUT.ask={req:asked(/\/run/).length, say:part("vi-patch",".as"), b:btns("vi-patch")};
await advance(20500); OUT.askOff={say:part("vi-patch",".as"), b:btns("vi-patch")};
btn("vi-patch","Run").onclick(); await settle(); await advance(800); btn("vi-patch","Press again to send it").onclick(); await settle(); OUT.askYes=asked(/\/run/).length;
/* ---- a download first: one job, its progress in the row ---- */
ITEMS.filter(function(i){ return i.id==="lpz-framegen"; })[0].con.ran_boot=false; await gameRefresh(true);
LOAD={ok:true,job_id:"job-7",lane:"fetch"}; var ST={ok:true,job_id:"job-7",state:"downloading",pct:42,total:100,done:42};
var N0=NET; NET=function(u,o){ return u.indexOf("/api/download/status")>=0?ST:N0(u,o); };
FETCHES=[]; btn("gtavi-unlockfps","Run").onclick(); await settle(); await advance(1300);
var jb0=row("gtavi-unlockfps").querySelector(".gacts").children[0]; OUT.job={say:part("gtavi-unlockfps",".as"), aria:jb0.getAttribute("aria-disabled"), dis:jb0.disabled, body:asked(/\/run/)[0]};
jb0.onclick(); await settle(); OUT.job.twice=asked(/\/run/).length;
ST={ok:true,job_id:"job-7",state:"done",msg:"GTA VI FPS Unlocker is running on the PS5.",result:{}}; TOASTS=[]; await advance(3000);
OUT.jobDone={toast:TOASTS.slice(), as:part("gtavi-unlockfps",".as")};
/* ---- a server's refusal is words ---- */
LOAD={ok:false,error:"conflict",other:"shadowmountplus"}; TOASTS=[]; ITEMS.filter(function(i){ return i.id==="vi-patch"; })[0].con.game_now=""; await gameRefresh(true);
btn("vi-patch","Run").onclick(); await settle(); OUT.refused=TOASTS.slice();
/* ---- the panel that was one column gets its second back, and the quick menu lands here ---- */
DOM["#dbody"].className="dbody"; GPL.scroll={g:VI,until:NOW+4000}; s=await open(VI); OUT.wide=DOM["#dbody"].className; OUT.scrolled=SCROLLED;
/* ---- a row with nothing left to press gives a D-pad the panel's own Back ---- */
var UN=row("gtavi-unlockfps").querySelector(".gacts").children[0]; UN.focus(); var ui=ITEMS.filter(function(i){ return i.id==="gtavi-unlockfps"; })[0];
ui.runnable=false; await gameRefresh(true); OUT.empty=[btns("gtavi-unlockfps").length, document.activeElement===DOM["#dback"]]; delete ui.runnable;
/* ---- a PC before 4.0.0 has rows with no game in them: that is no "nothing for this game" ---- */
ANSWER=JSON.parse(JSON.stringify(ANSWER)); ANSWER.items.forEach(function(i){ delete i.game; }); s=await open(VI); OUT.older=s.style.display;
ANSWER.items=ITEMS.filter(function(i){ return i.id==="ps-patch-system"||i.id==="ftpsrv"; }); s=await open(VI); OUT.newerNone=[s.style.display,(s.children[0]||{})._html];
"""


def judge_panel(o):
    g = o["gta"]
    return [
        (o["none"]["shown"] == "none" and o["none"]["urls"] == ["/assets/payloads-catalog.json"] and o["none2"] == 0,
         "a title nothing is made for costs the catalogue, once, and nothing else", (o["none"], o["none2"])),
        (g["shown"] == "" and g["urls"] == ["/api/payloads?console=ps5"] and g["phb"] is True,
         "a title with payloads asks its console's facts once, and writes nothing of the Payloads panel", g),
        (g["rows"] == [k + "|PS5" for k in ("gtavi-unlockfps", "leonidaloader", "lpz-framegen", "ps5-mvfg", "vi-patch")],
         "its payloads in the one order", g["rows"]),
        # REWRITTEN 4.0.0: every row had a second verb, for a copy nobody had to choose. Run starts what is not on; what is at work
        # has Run and Send again, as its tile has.
        (g["t"] == "VI-Patch · FPS, fix, graphics, mod" and g["st"] == "On the console v1.9.1" and g["b"] == ["Run"]
         and g["ft"] == "✓ Made for 01.002.001, 01.002.002" and g["mo"].startswith("Send it before you start the game"),
         "a row says what it does, where it is, that it fits, and when to send it - and has one verb while it is not at work", g),
        # (VI-Patch above was started this boot too and has ended: its row says where it is, not that it was started)
        (g["lpz"]["st"] == "Started this boot" and g["lpz"]["b"] == ["Run", "Send again"] and "Made for the standard PS5" in g["lpz"]["mo"],
         "...what was started this boot and works has two, and says for which console it is", g["lpz"]),
        (g["unl"]["st"] == "Not on the console" and g["unl"]["b"] == ["Run"], "...and what nobody sent yet is one press away too", g["unl"]),
        (o["mis"] == "Made for 01.002.001, 01.002.002 - this game is 01.003.000" and o["misFit"].startswith("Made for 01.002.001, 01.002.002 - this game"),
         "the version of the game on THIS console decides whether it fits", (o["mis"], o["misFit"])),
        (o["misAsk"]["dbl"] == 0, "...and a double click on its Run does not answer it", o["misAsk"]),
        (g["menu"].endswith("Its menu: L1 + R1 + touchpad"), "...the buttons that open its menu are said to be that, as on its tile", g["menu"]),
        (o["misAsk"]["req"] == 0 and o["misAsk"]["b"] == "Press again to send it" and o["misAsk"]["yes"] == 1
         and o["misAsk"]["say"] == "Made for 01.002.001, 01.002.002 - this game is 01.003.000, so it will most likely refuse. Press again to send it anyway.",
         "...and a press for another version asks first, in the row", o["misAsk"]),
        (g["nd"][0] == "Needs the ELF loader on port 9021 and your own Lossless.dll from Lossless Scaling 3.2.2.0 at /data/ps5-lsfg/Lossless.dll - without it "
                       "the payload stops and changes nothing" and g["nd"][1].startswith("Needs kstuff, the ELF loader") and g["nd"][2] == "",
         "what it needs beside it is a line of its row", g["nd"]),
        (o["ndTv"].startswith("Needs the ELF loader") and "Lossless.dll from Lossless Scaling 3.2.2.0 - without it the payload stops" in o["ndTv"] and "/" not in o["ndTv"],
         "...without the place on a television (R10)", o["ndTv"]),
        (all(x in (g["tip"] or "") for x in (CUR["payloads"]["ps5-mvfg"]["blurb"], "Its menu: L1 + R1 + touchpad", "Not together with LPZ Framegen, PS Patch System, VI-Patch",
                                             CUR["payloads"]["ps5-mvfg"]["note"])),
         "...and the row has the tile's tooltip, the others named as they are called", g["tip"]),
        (o["gnote"]["req"] == 0 and o["gnote"]["say"] == "LPZ Framegen is running and changes the same things. Press again to send it anyway. Read this first." and len(o["gnote"]["body"]) == 1 and '"confirm":1' in o["gnote"]["body"][0],
         "a warning of its own is asked here too, whatever the layer", o["gnote"]),
        # REWRITTEN 4.0.0: "Start ps5debug-NG first" was a button of its own, and Run of Leonida Menu started nothing that works.
        (g["leo"]["b"] == ["Run"] and "Needs ps5debug-NG - Run starts it first" in g["leo"]["mo"],
         "what it needs is said, and is no press of its own", g["leo"]),
        (o["leoRun"]["dbg"] == [] and len(o["leoRun"]["runs"]) == 1 and "leonidaloader" in o["leoRun"]["runs"][0] and '"from":"tile"' in o["leoRun"]["runs"][0]
         and o["leoRun"]["toast"] == [["Started ps5debug-NG, then Leonida Menu.", "ok"]],
         "one Run of Leonida Menu is one request, and what the PC started before it is named", o["leoRun"]),
        (o["leoWaits"] == [["Leonida Menu starts when the game is closed.", "ok"]] and o["leoRuns"] == [["Leonida Menu is running.", "ok"]],
         "...in the PC's own words where it waits, or where nothing was started", (o["leoWaits"], o["leoRuns"])),
        (o["leoOn"]["b"] == ["Run", "Send again"] and "Needs" not in o["leoOn"]["mo"] and o["leoOff"]["b"] == ["Run"],
         "at work it has the second verb, and what it needs is not said once that works", (o["leoOn"], o["leoOff"])),
        (len(o["leoTwo"]) == 2 and "/api/payloads/run " in o["leoTwo"][0] and "/api/payloads/send " in o["leoTwo"][1] and all('"confirm":1' in x and '"from":"tile"' in x for x in o["leoTwo"]),
         "...and each acts at once, as a tile's does", o["leoTwo"]),
        (o["reads"] == [1, 2, 2, 0], "after a press it is read at once and once more a few seconds later - and not for one that was refused", o["reads"]),
        (o["leoOn"]["focus"] == 0 and o["leoOff"]["focus"] == 0 and o["empty"] == [0, True], "a D-pad keeps its place in a row whose buttons changed, or gets the panel's Back",
         (o["leoOn"], o["leoOff"], o["empty"])),
        (o["ask"]["req"] == 0 and o["ask"]["say"].startswith("Grand Theft Auto VI is running") and o["ask"]["b"] == ["Press again to send it"],
         "the same asks as a tile's, in the row", o["ask"]),
        (o["askOff"] == {"say": "", "b": ["Run"]} and o["askYes"] == 1, "...for twenty seconds, and the second press acts",
         (o["askOff"], o["askYes"])),
        (o["job"]["aria"] == "true" and o["job"]["dis"] is False and o["job"]["twice"] == 1,
         "a button at work keeps a D-pad's focus, and a second press of it sends nothing", o["job"]),
        (o["older"] == "none" and o["newerNone"][0] == "" and "Game payloads" in (o["newerNone"][1] or ""),
         "an older PC's answer is no 'nothing for this game': the section stays away", (o["older"], o["newerNone"])),
        (o["job"]["say"] == "Working… 42%" and '"async":1' in o["job"]["body"] and '"console":"ps5"' in o["job"]["body"],
         "a payload nobody holds is downloaded and run by one press, its progress in the row", o["job"]),
        (o["jobDone"]["toast"] == [["GTA VI FPS Unlocker is running on the PS5.", "ok"]] and o["jobDone"]["as"] == "", "...to its end", o["jobDone"]),
        (o["refused"] and o["refused"][0][1] == "err" and "ShadowMountPlus is running" in o["refused"][0][0], "a refusal is said in words", o["refused"]),
        (o["wide"] == "dbody two-col" and o["scrolled"] == ["gamePl"], "a panel that had given the column away gets it back, and the quick menu lands on it",
         (o["wide"], o["scrolled"])),
    ]


PANEL_CON = r"""
function part(k,c){ var r=GPL.sec._rows[k+"|PS5"], e=r&&r.querySelector(c); return e?e.textContent:null; }
function btns(k){ return GPL.sec._rows[k+"|PS5"].querySelector(".gacts").children; }
API=""; PHB.base=""; state.onConsole=true; PROFILE.platform="PS5"; state.games=[LIB]; state.consoles=[]; state.consoleById={};
var LOADS={ok:true,ran:"vi-patch.elf",bytes:1}, CAPS={defer:1}, PMR=[], LIVE=["ps5debug-ng"], SH=function(c){ return Array(65).join(c); };
function loads(){ return FETCHES.filter(function(f){ return f.url.indexOf("/load")>0; }).map(function(f){ return f.method+" "+f.url.split("name=")[1]+" mark="+f.mark; }); }
NET=function(u){
  if(u.indexOf("payloads-catalog.json")>=0) return {items:CAT, curated:{payloads:{}}};
  if(u.indexOf("/api/payloads/load")>=0) return LOADS;
  if(u.indexOf("/api/payloads/upstream")>=0) return {ok:true,tag:"v9",assets:[{name:"GTAVI.UnlockFPS_v9.elf",url:"http://gh/a",size:9},{name:"kstuff.elf",url:"http://gh/b",size:9}]};
  if(u.indexOf("/api/engine/fetch")>=0) return {ok:true,job_id:7};
  if(u.indexOf("/api/download/status")>=0) return {ok:true,job_id:7,state:"done",msg:"Downloaded",outcome:"staged",staged_how:"idle",next:"",steps:[],restart:""};
  if(u.indexOf("/api/payloads?")>=0 || u==="/api/payloads") return {ok:true,items:null,api:2,console:"c1",shop_version:"4.0.0",boot:9,game:"PPSA38500",busy:0,sig:"s",tls:"ok",
    caps:CAPS,state:{pm:PMR,have:[{n:"vi-patch.elf",s:10,m:1,sha:Array(65).join("a"),rv:"v1.9.1",vf:"known"}],live:LIVE.map(function(n){ return n+".elf"; }),live_asked:["ps5debug-ng"],live_x:LIVE.map(function(n){ return {n:n,pid:4}; }),
    ran:[{n:"vi-patch",sha:Array(65).join("a"),rv:"v1.9.1",boot:9}]}};
  return {};
};
var s=gameSection(LIB); DOM["#dbody"]=new FakeEl("div","dbody two-col"); await advance(100); await settle();
OUT.q=urls().filter(function(u){ return u.indexOf("/api/payloads")===0; });
OUT.vi={st:part("vi-patch",".st"), b:btns("vi-patch").map(function(b){ return b.textContent; })};
OUT.leo={st:part("leonidaloader",".st"), mo:part("leonidaloader",".mo"), b:btns("leonidaloader").length};
OUT.unl={st:part("gtavi-unlockfps",".st"), b:btns("gtavi-unlockfps").map(function(b){ return b.textContent; })};
PHB.onConsole=true; PHB.platform="PS5"; PHB.tls="ok"; var UT=tile(), UI=GPL.d.all.filter(function(x){ return x.id==="gtavi-unlockfps"; })[0]; UI._k="u|"; phbPaintTile(UT,UI); OUT.unl.red=/ na\b/.test(UT.className); PHB.tls="failed"; phbPaintTile(UT,UI); OUT.unl.redNo=/ na\b/.test(UT.className); PHB.tls="ok"; PHB.onConsole=false;
/* what it does not hold is downloaded by the same press (asked first: its game runs), and started */
function steps(){ return FETCHES.map(function(f){ var m=/\/(upstream|engine\/fetch|load)\b/.exec(f.url); return !m?"":m[1]==="load"?(f.method==="POST"?"load-slot":"load"):m[1].replace("engine/",""); }).filter(function(x){ return !!x; }); }
FETCHES=[]; btns("gtavi-unlockfps")[0].onclick(); await settle(); await advance(800); btns("gtavi-unlockfps")[0].onclick(); await settle(); await advance(20000); OUT.unlRun=steps();
/* it is sent before the game, and the game runs: asked, then this console's own load - a GET that names it and nothing else */
FETCHES=[]; btns("vi-patch")[0].onclick(); await settle(); OUT.r1=urls(); await advance(800); btns("vi-patch")[0].onclick(); await settle(); OUT.r2=loads();
OUT.size=TOASTS.slice(-1)[0];
/* ---- what only Payload Manager holds: said to be there, or started from there where this console's load can ---- */
PMR=[{n:"leonidaloader",f:"LeonidaLoader_v0.4a.elf",s:5,m:1,sha:SH("1"),rv:"0.4a",vf:"known",primary:true},{n:"auto-mvfg120",f:"auto-mvfg120.elf",s:5,m:1,sha:SH("2"),rv:"v0.6.1",vf:"known",primary:true}];
function look(k){ return {st:part(k,".st"), mo:part(k,".mo"), b:btns(k).map(function(b){ return b.textContent; })}; }
/* ...and the tile of the same item, on the same facts */
function tileOf(k){ var i=GPL.d.all.filter(function(x){ return x.id===k; })[0], a; PHB.onConsole=true; PHB.platform="PS5"; PHB.caps=CAPS; PHB.hbRoot="/mnt/ext1/homebrew"; PHB.tls="ok"; a=phbActs(i);
  return {w:a.map(function(x){ return x.w; }), why:a.length?"":phbWhyNot(i)}; }
await gameRefresh(true); OUT.pm0={leo:look("leonidaloader"), mv:look("ps5-mvfg"), tl:tileOf("leonidaloader"), tm:tileOf("ps5-mvfg")};
CAPS={defer:1,load_slot:1}; await gameRefresh(true); OUT.pm1={leo:look("leonidaloader"), mv:look("ps5-mvfg"), tl:tileOf("leonidaloader"), tm:tileOf("ps5-mvfg")};
/* ...with a marked POST, and nothing less: from the game's panel (its own console's caps, not the Payloads panel's), from a tile, and what another one needs */
PHB.caps={}; FETCHES=[]; btns("leonidaloader")[0].onclick(); await settle(); OUT.pmRun=loads();
PMR.push({n:"ps5debug-ng",f:"ps5debug-NG.elf",s:5,m:1,sha:SH("3"),rv:"v1.3.1",vf:"known",primary:true}); LIVE=[]; await gameRefresh(true); OUT.pmFirst=[btns("leonidaloader").map(function(b){ return b.textContent; })];
/* (one press: the debugger, until this console says that it runs, and then the menu) */
FETCHES=[]; TOASTS=[]; btns("leonidaloader")[0].onclick(); await settle(); OUT.pmFirst.push(loads()); await advance(3500); OUT.pmFirst.push(loads().length); LIVE=["ps5debug-ng"]; await advance(3500); OUT.pmFirst.push(loads(),TOASTS.slice(-1)[0][0]);
PHB.caps=CAPS; FETCHES=[]; await phbAct(GPL.d.all.filter(function(x){ return x.id==="ps5-mvfg"; })[0],"run",{}); OUT.pmTile=loads();
/* our own program and Payload Manager itself are never started out of a slot; a PS4 says its own folder */
var H={answered:true,held:true,running:false,pm:{v:"1"}}; OUT.never=[phbActs({kind:"payload",platform:"PS5",ours:true,con:H}).length,phbActs({kind:"payload",platform:"PS5",on_update:"self-update",con:H}).length,phbActs({kind:"payload",platform:"PS5",con:H}).length];
OUT.ps4=phbWhyNot({kind:"payload",platform:"PS4",con:{answered:true,held:true,running:false,gh:{v:"1.2"}}});
/* ---- a name two projects share is never started out of a slot the press did not name: said to be there, and fetched as before ---- */
function tipOf(i){ var b=tile(); i._k="t|"; PHB.items=[i]; phbPaintTile(b,i); return b.getAttribute("data-tip"); }
NG.con=H; NG.here=false; PHB.caps={load_slot:1}; PHB.cat={items:[],curated:{payloads:FAM}};
function famOf(){ return {w:phbActs(NG).map(function(x){ return x.w; }), why:phbWhyNot(NG), tip:tipOf(NG)}; }
OUT.fam=famOf(); FETCHES=[]; phbAct(NG,"run",{}); await settle(); await advance(3000); OUT.famRun=steps(); PHB.tls="failed"; OUT.famNo=famOf(); PHB.tls="ok";
OUT.self=phbActs({id:"pldmgr",kind:"payload",platform:"PS5",repo:"a/b",on_update:"self-update",con:H}).map(function(x){ return x.w; });
PHB.cat={items:[],curated:{payloads:{"kstuff-ng":FAM["kstuff-ng"]}}}; OUT.alone={w:phbActs(NG).map(function(x){ return x.w; }), tip:tipOf(NG)};
PHB.caps={}; BRINGS.con={answered:true,held:false,running:false}; BRINGS.here=false; function wAs(r){ return r.acts.map(function(a){ return a.w; }); }
OUT.brings=[wAs(gameRow(BRINGS,{onCon:true,tls:"ok",all:[]},"")),wAs(gameRow(BRINGS,{onCon:false,all:[]},"")),gameRow(BRINGS,{onCon:true,tls:"ok",all:[]},"").state];
OUT.ps4tip=tipOf({kind:"payload",platform:"PS4",title:"X",con:{answered:true,held:true,running:false,gh:{v:"1.2"}}});
"""


def judge_panel_con(o):
    q = o["q"][0] if o["q"] else ""
    stems = q.split("stems=")[-1].split("&")[0].split(",") if "stems=" in q else []
    return [
        (len(o["q"]) == 1 and {"vi-patch", "lpz_framegen", "auto-ps5-mvfg", "gtavi_fps", "ps5debug-ng"} <= set(stems)
         and "ftpsrv" not in stems and len(q) < 900, "the console's lane: it asks about those stems alone, and the ones they name", o["q"]),
        # REWRITTEN 4.0.0: VI-Patch stays in the process list for as long as it works, so its start alone is no state.
        (o["vi"] == {"st": "On the console v1.9.1", "b": ["Run"]}, "...and reads its own facts", o["vi"]),
        (o["leo"]["b"] == 0 and "Needs" not in o["leo"]["mo"] and o["leo"]["st"] == "Not on this console",
         "a file no console can fetch has nothing to press there", o["leo"]),
        (o["brings"] == [[], ["Run"], "Not on the console"],
         "...nor what this app brings: a console has it from its own build, and a PC's window starts it from the app", o["brings"]),
        # REWRITTEN 4.0.0: it was Download, and a second press to start it. One press runs it: the console downloads it first.
        (o["unl"]["b"] == ["Run"] and o["unl"]["red"] is False and o["unl"]["redNo"] is True,
         "what the console can fetch for itself is run by the same press, and is not painted as out of reach", o["unl"]),
        (o["unlRun"] == ["upstream", "fetch", "load"], "...which downloads it and then starts it", o["unlRun"]),
        (o["r1"] == [] and o["r2"] == ["GET vi-patch.elf mark="], "Run is the console's own load, after the ask", (o["r1"], o["r2"])),
        (o["size"][0].endswith("vi-patch.elf (1 KB)"), "...and what started is named with a size somebody can read, not 0.0 GB", o["size"]),
        (o["pm0"]["leo"]["st"] == "On the console 0.4a" and o["pm0"]["leo"]["b"] == [] and o["pm0"]["leo"]["mo"].startswith("It is in Payload Manager - start it there")
         and o["pm0"]["tl"] == {"w": [], "why": "It is in Payload Manager - start it there"},
         "what only Payload Manager holds is said to be there, on the tile and in the game's panel", o["pm0"]),
        # REWRITTEN 4.0.0: ...and Download for one the console can fetch, where a tile of it has Run.
        (o["pm0"]["mv"]["b"] == ["Run"] and o["pm0"]["tm"]["w"] == ["Run"] and "start it there" not in o["pm0"]["mv"]["mo"],
         "...and one it can download is run, with one word in both", o["pm0"]),
        (o["self"] == ["Download"], "...but Payload Manager's own new version, which starts by itself, is downloaded", o["self"]),
        (o["pm1"]["leo"]["b"] == ["Run"] and o["pm1"]["mv"]["b"] == ["Run"] and o["pm1"]["tl"]["w"] == ["Run"] and o["pm1"]["tm"]["w"] == ["Run"]
         and "Payload Manager - start" not in o["pm1"]["leo"]["mo"],
         "...and is started from there by a console whose load can (caps.load_slot)", o["pm1"]),
        (o["pmRun"] == ["POST leonidaloader.elf mark=1"] and o["pmTile"] == ["POST auto-mvfg120.elf mark=1"],
         "...by a marked POST, the only request that console starts such a copy for", (o["pmRun"], o["pmTile"])),
        # REWRITTEN 4.0.0: it was a button of its own. One press starts it, waits until it is there, and starts the other.
        (o["pmFirst"] == [["Run"], ["POST ps5debug-NG.elf mark=1"], 1, ["POST ps5debug-NG.elf mark=1", "POST leonidaloader.elf mark=1"], "Started ps5debug-NG, then Leonida Menu."],
         "...what another one needs too, before it and by the same press", o["pmFirst"]),
        # REWRITTEN 4.0.0: ...with a Download. Its Run fetches that project's own file first; one nobody can fetch still says where it is.
        (o["fam"]["w"] == ["Run"] and "start it there" not in o["fam"]["tip"] and o["famRun"] == ["upstream", "fetch", "load"]
         and o["famNo"]["w"] == [] and o["famNo"]["tip"].startswith("It is in Payload Manager - start it there")
         and o["famNo"]["why"] == "It is in Payload Manager - start it there" and o["alone"]["w"] == ["Run"] and "start it there" not in o["alone"]["tip"],
         "...never one of two projects that share a name: that one is downloaded, or its tile says where it is", (o["fam"], o["famRun"], o["famNo"], o["alone"])),
        (o["ps4tip"].count("In the PS4's payload folder: 1.2") == 1, "a tooltip says once where a payload is", o["ps4tip"]),
        (o["never"] == [0, 0, 1], "...never our own program, nor Payload Manager itself", o["never"]),
        (o["ps4"] == "In the PS4's payload folder: 1.2", "a PS4's copy is said to be in its own folder", o["ps4"]),
    ]


# =================================================================================================
# THREE SENTENCES ROUTED HERE
# =================================================================================================
def cheat_handler(page):
    """The #cheatRescan handler, as the page wires it."""
    m = re.search(r'(?m)^var _cr=\$\("#cheatRescan"\);\n(?:.*\n)*?\};\n', page.js)
    return m.group(0) if m else "throw new Error('no #cheatRescan handler');"


MISC = r"""
/* ---- files that are not cheats ---- */
async function rescan(ans){ NET=function(){ return ans; }; TOASTS=[]; _cr.onclick(); await settle(); return TOASTS.slice(); }
OUT.c0=await rescan({ok:true,filed:0,not_cheat:0});
OUT.c1=await rescan({ok:true,filed:0,not_cheat:3});
OUT.c2=await rescan({ok:true,filed:2,not_cheat:1,why:"cheat_not_cheat",args:{n:1}});
OUT.c3=await rescan({ok:true,filed:1});
OUT.c4=_cr.disabled;
/* ---- why a folder was not moved ---- */
function J(state,res,why){ return {migration:{drives:{A:{main:true,state:state,why:why,steps:[{id:"games",from:"C:\\Mutant Games",to:"C:\\Mutant Shop\\Games",result:res,why:why}]}}}}; }
OUT.mv={}; ["error","refused","not_allowed","not_windows"].forEach(function(w){
  OUT.mv[w]=[setMoveLine(J("skipped","skipped",w)),setMoveLine(J("deferred","deferred",w))]; });
OUT.mvUse=setMoveLine(J("deferred","deferred","in_use"));
PROFILE.ps5=true; OUT.mvTv=setMoveLine(J("skipped","skipped","error")).text; PROFILE.ps5=false;
/* ---- the drive a library file is on ---- */
var g={title_id:"PPSA1",base:[{install_key:"k",drive:"D:",drive_label:"Seagate",copies:[{drive:"E:",label:"Backup",install_key:"k2"},{drive:"F:",label:"",install_key:"k3"}]}]};
OUT.d1=whereIs(g); OUT.d2=copyDrives(g);
g.base[0].drive_label=""; OUT.d3=driveWords(g.base[0]); delete g.base[0].drive; OUT.d4=whereIs(g);
g.base[0].drive="D:"; PROFILE.ps5=true; OUT.d5=[whereIs(g),driveWords(g.base[0]),copyDrives(g)]; PROFILE.ps5=false;
var LF="A long game with a long name-PPSA12345-update-v01.002.003.pkg"; OUT.dr=drawerRow({version:"01.00",size:5,file:LF,drive:"D:",drive_label:"Seagate",name:"N"},"");
/* ---- a question stays up long enough to be read (a confirm_note, 4.0.0 E1) ---- */
DOM["#toasts"]=new FakeEl("div",""); FakeEl.prototype.remove=function(){};
var tq=toastNode("warn hold"), ts=toastNode("warn"); await advance(5000); OUT.toast=[tq.style.opacity,ts.style.opacity]; await advance(8000); OUT.toast.push(tq.style.opacity);
/* ---- the quick menu: the game's payloads when it has any, else the cheats ---- */
var GO=[], S=function(id){ var e=new FakeEl("div",""); e.id=id; e.scrollIntoView=function(){ GO.push(id); }; return e; };
var p=S("gamePl"), ch=S("cheats"), h3=S("h3"), cc=S("cheatCount"); h3.parentNode=ch; cc.parentNode=h3; DOM["#gamePl"]=p; DOM["#cheatCount"]=cc;
p.style.display=""; cmOpenPanel({title_id:"A"},true); await advance(100); OUT.m1=GO.slice(); GO=[];
p.style.display="none"; cmOpenPanel({title_id:"A"},true); await advance(100); OUT.m2=GO.slice(); GO=[]; OUT.m2s=!!(GPL.scroll);
cmOpenPanel({title_id:"A"},false); await advance(100); OUT.m3=[GO.slice(),GPL.scroll];
"""
MISC_FNS = ["drawerRow", "partLabel", "setMoveLine", "setMoveOf", "setLeftOf", "whereIs", "driveWords", "copyDrives", "isOnPC", "cmOpenPanel", "cmScrollTo", "toastNode"]


def judge_misc(o, en):
    why = {w: en.get("set_why_" + w) for w in ("error", "refused", "not_allowed", "not_windows")}
    out = [
        (o["c0"] == [["No new files found", "ok"]] and o["c3"] == [["Filed 1 new cheat file", "ok"]], "the cheat folder's sort says what it said", (o["c0"], o["c3"])),
        (o["c1"] == [["3 files are not cheat files, so they were left where they are.", "warn"]]
         and o["c2"] == [["Filed 2 new cheat files - 1 file is not a cheat file, so it was left where it is.", "warn"]]
         and o["c4"] is False, "files that are not cheats are said, alone or beside what was filed", (o["c1"], o["c2"])),
        (o["mvUse"]["text"] == en.get("set_moved_deferred"), "a folder in use says that, as it did", o["mvUse"]),
        (o["mvTv"].startswith("Mutant Games was not moved: "), "...by its name alone on a television", o["mvTv"]),
        (o["d1"].endswith(" · On D: (Seagate)") and o["d3"] == "On D:" and o["d4"] == en.get("gp_where_pc_library"),
         "a library file on another drive says which - the main drive says nothing", (o["d1"], o["d3"], o["d4"])),
        (0 < o["dr"].find('class="s">v01.00  ·  5  ·  On D: (Seagate)  ·  A long game') and 'data-tip="v01.00  ·  5  ·  On D: (Seagate)  ·  A long game with a long '
         'name-PPSA12345-update-v01.002.003.pkg"' in o["dr"], "...before the file's name, which the row cuts short, and whole in its tooltip", o["dr"]),
        (o["d2"] == ["E: (Backup)", "F:"], "a second copy on another drive is named", o["d2"]),
        (o["d5"] == [en.get("gp_where_pc_library"), "", []], "...and no drive letter on a television (R10)", o["d5"]),
        (o["toast"][0] != "0" and o["toast"][1] == "0" and o["toast"][2] == "0",
         "a question stays up twelve seconds, a plain word three", o["toast"]),
        (o["m1"] == ["gamePl"] and o["m2"] == ["cheats"] and o["m2s"] is True and o["m3"] == [[], None],
         "the quick menu's Mods and patches goes to the game's payloads when it has any, else to its cheats", (o["m1"], o["m2"], o["m3"])),
    ]
    for w, (sk, df) in o["mv"].items():
        s = "C:\\Mutant Games was not moved: %s" % why[w]
        out.append((bool(why[w]) and sk["text"] == s and sk["finish"] is False and df["text"] == s and df["finish"] is True,
                    "a folder that was not moved says why: %s" % w, (sk, df)))
    return out


# =================================================================================================
# THE HEADLESS AUDIT
# =================================================================================================
AUDIT_JS = r"""
import { spawn } from "node:child_process";
import fs from "node:fs";
const [,, PAGE, PROF, OUTF, PORT] = process.argv;
const CHROME = __CHROME__, FX = __FX__;
const proc = spawn(CHROME, ["--headless=new", "--remote-debugging-port=" + PORT, "--user-data-dir=" + PROF,
  "--allow-file-access-from-files", "--no-first-run", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getWs() {
  for (let i = 0; i < 150; i++) {
    try { const j = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
          const p = j.find((t) => t.type === "page"); if (p) return p.webSocketDebuggerUrl; } catch (e) {}
    await sleep(200);
  }
  throw new Error("no chrome");
}
const ws = new WebSocket(await getWs());
await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = new Map();
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const UA = { pc: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36",
             ps5: "Mozilla/5.0 (PlayStation 5 13.60) AppleWebKit/605.1.15 (KHTML, like Gecko)",
             ps4: "Mozilla/5.0 (PlayStation 4 13.52) AppleWebKit/605.1.15 (KHTML, like Gecko)" };
const url = "file:///" + PAGE.replace(/\\/g, "/").replace(/ /g, "%20");
const SIZES = __SIZES__, LANGS = __LANGS__, UAS = __UAS__, SHOTS = __SHOTS__;
/* the rows of the Updates drawer that are one line: FX.ones, as they are drawn */
const ONES = `(async function(){ PHB.ups=FX.ones; PHB.upsFor=PHB.console; PHB.upsAnswered=true; phbUpsPaint(); phbUpdOpen(true); await new Promise(function(r){ setTimeout(r,240); });
  var box=document.getElementById("phbUps"), rtl=document.documentElement.dir==="rtl";
  var rows=[].map.call(box.querySelectorAll(".ur.one"),function(r){ var z=r.getBoundingClientRect(), n=r.querySelector(".nm"), x=r.querySelector(".nx"), b=r.querySelectorAll(".btn"), low=0, l=b[b.length-1].getBoundingClientRect();
    [].forEach.call(r.children,function(c){ if(c!==x) low=Math.max(low,c.getBoundingClientRect().bottom); });
    return {t:n.textContent, nm:Math.round(n.getBoundingClientRect().width), full:n.scrollWidth, edge:Math.round(rtl?l.left-z.left:z.right-l.right), over:r.scrollWidth-r.clientWidth,
            nx:x?{below:Math.round(x.getBoundingClientRect().top-low), w:Math.round(x.getBoundingClientRect().width), row:r.clientWidth}:null}; });
  var o={rows:rows, wide:box.scrollWidth-box.clientWidth}; phbUpdOpen(false); await new Promise(function(r){ setTimeout(r,200); }); return JSON.stringify(o); })()`;
/* the two verbs of one that works: how many lines each has, what is cut off it, and how much of the tile they are. Over the
   tile with the longest name of those at work, one with a short name, one in the last row, and one its neighbour makes tall. */
const ROW = `(async function(){ var out=[], sh=document.querySelector("#phb .sheet"), L=function(x){ return String(x.title).length; };
  var zz=PHB.items.filter(function(i){ return i.id==="zz-mod"; })[0]; zz.con.running=zz.live=true;
  PHB.choice=""; PHB.armTile=null; phbSecPick("all"); phbPaint(); await new Promise(function(r){ setTimeout(r,60); });
  var on=PHB.items.filter(function(i){ return i.kind==="payload" && i.con && i.con.running && document.querySelector('#phbAll [data-id="'+i._k+'"]'); }).sort(function(a,b){ return L(b)-L(a); });
  function bottom(i){ return document.querySelector('#phbAll [data-id="'+i._k+'"]').getBoundingClientRect().bottom; }
  var low=on.filter(function(i){ return i!==zz; }).sort(function(a,b){ return bottom(b)-bottom(a); })[0], pick=[on[0],on[on.length-1],low,zz];
  for(var n=0;n<pick.length;n++){ var i=pick[n], t=document.querySelector('#phbAll [data-id="'+i._k+'"]'), h0=t.offsetHeight; t.click(); await new Promise(function(r){ setTimeout(r,60); });
    var z=t.getBoundingClientRect(), ch=t.querySelector(".ch").getBoundingClientRect();
    out.push({t:i.title, grew:t.offsetHeight-h0, over:sh.scrollHeight-sh.clientHeight, wide:t.scrollWidth-t.clientWidth, room:Math.round(ch.width),
      b:[].map.call(t.querySelectorAll(".ch .b"),function(x){ var r=x.getBoundingClientRect(), g=document.createRange(), tops={}; g.selectNodeContents(x);
        [].forEach.call(g.getClientRects(),function(c){ tops[Math.round(c.top)]=1; });
        return {w:x.textContent, lines:Object.keys(tops).length, h:Math.round(r.height*10)/10, width:Math.round(r.width), top:Math.round(r.top), low:Math.round(z.bottom-r.bottom), cut:Math.max(x.scrollWidth-x.clientWidth,x.scrollHeight-x.clientHeight)}; })});
    t.click(); await new Promise(function(r){ setTimeout(r,30); }); }
  zz.con.running=zz.live=false; PHB.choice=""; phbPaint(); return JSON.stringify(out); })()`;
const out = [];
await send("Page.enable");
await send("Runtime.enable");
for (const ua of UAS) {
  await send("Emulation.setUserAgentOverride", { userAgent: UA[ua] });
  for (const lang of LANGS) {
    for (const [w, h] of SIZES) {
      if ((h === 810 || h === 945) && ua !== "pc" && UAS.length > 1) continue;                    /* a window, not a television */
      await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false });
      await send("Page.navigate", { url });
      await sleep(900);
      const run = async (expr) => {
        const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
        const v = r.result && r.result.result && r.result.result.value;
        try { return { v: JSON.parse(v), err: "" }; } catch (e) { return { v: null, err: JSON.stringify(r.result || r).slice(0, 400) }; }
      };
      const setup = await run(`(async function(){
        window.FX=${JSON.stringify(FX)};
        API=""; state.onConsole=false; PROFILE.onConsole=false;
        window.api=function(path){
          path=String(path);
          if(path.indexOf("payloads-catalog.json")>=0) return Promise.resolve({items:FX.items});
          if(path.indexOf("/api/payloads/updates")===0) return Promise.resolve({ok:true,updates:[],items:[]});
          if(path.indexOf("/api/payloads")===0) return Promise.resolve(JSON.parse(JSON.stringify({ok:true,items:FX.items,platform:"PS5",console:"ps5",
            console_id:"ps5",console_answered:true,api:2,can_add:true,sig:"s",csig:"c",source_here:true,root:"C:\\\\Mutant Shop",pc_name:"LIVING-ROOM-PC"})));
          if(path.indexOf("/api/mods/")===0) return Promise.resolve({reachable:true,ok:false,error:"no_local_cheat_found"});
          return Promise.resolve({});
        };
        window.apiAt=function(b,path){ return window.api(path); };
        state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",online:true},{id:"ps4",platform:"ps4",name:"PS4",online:true}];
        state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]}; state.console="ps5";
        state.games=[FX.game,FX.game2]; PHB.secs={}; try{ localStorage.clear(); }catch(e){}
        await new Promise(function(r){ setLang("${lang}"); var n=0;
          (function wait(){ if(pmsLang==="${lang}"||n++>60) return r(); setTimeout(wait,100); })(); });
        openPHB(); await new Promise(function(r){ setTimeout(r,350); });
        PHB.ups=FX.again; PHB.upsFor=PHB.console; PHB.upsAnswered=true; phbPaint();
        return JSON.stringify({lang:pmsLang,vw:innerWidth,secs:phbSecList().map(function(s){ return s.k; })});
      })()`);
      if (!setup.v) { out.push({ ua, lang, w, h, sec: "-", v: null, err: setup.err }); continue; }
      for (const sec of setup.v.secs) {
        const r = await run(`(async function(){
          phbSecPick("${sec}"); await new Promise(function(r){ setTimeout(r,60); });
          var sh=document.querySelector("#phb .sheet"), st=document.getElementById("phbSecs"), wide=0, cut=0;
          var box=document.getElementById("${sec === "all" ? "phbAll" : "phbSecBox"}");
          Array.prototype.forEach.call(box.querySelectorAll(".phbtile"),function(t){ if(t.scrollWidth>t.clientWidth+1) wide++; });
          Array.prototype.forEach.call(st.children,function(b){ if(b.scrollWidth>b.clientWidth+1) cut++; });
          var act=st.querySelector(".active");
          return JSON.stringify({top:Math.round(st.getBoundingClientRect().top), stop:Math.round(sh.getBoundingClientRect().top), tiles:box.querySelectorAll(".phbtile").length, sh:sh.scrollHeight, ch:sh.clientHeight, sw:sh.scrollWidth, cw:sh.clientWidth,
            strip:st.offsetHeight, rows:Math.round(st.offsetHeight/Math.max(1,st.children[0].offsetHeight)), sover:st.scrollWidth-st.clientWidth, cut:cut, act:act?act.getAttribute("data-sec"):"", wide:wide,
            actCut:act?act.scrollWidth-act.clientWidth:0, max:Math.round(parseFloat(getComputedStyle(sh).maxHeight)||innerHeight)});
        })()`);
        out.push({ ua, lang, w, h, sec, v: r.v, err: r.err });
        if (SHOTS && ua === SHOTS.ua && lang === SHOTS.lang && w === SHOTS.w && (sec === "all" || sec === "games")) {
          const p = await send("Page.captureScreenshot", { format: "png" });
          fs.writeFileSync(SHOTS.dir + "/phb-" + sec + "-" + lang + "-" + w + ".png", Buffer.from(p.result.data, "base64"));
        }
      }
      /* the drawers, from the two shortest sections there are: each under the button that opened it */
      const d = await run(`(async function(){ var out=[], i, p=[["phbGetOpen","phbGets","phbGetHead"],["phbUpdOpen","phbUps","phbUpdHead"]], secs=["tools","games"];
        PHB.ups=FX.ups; PHB.upsFor=PHB.console; PHB.upsAnswered=true;
        for(var s=0;s<secs.length;s++) for(i=0;i<p.length;i++){
          phbSecPick(secs[s]); window[p[i][0]](true); await new Promise(function(r){ setTimeout(r,220); });
          var b=document.getElementById(p[i][1]).getBoundingClientRect(), h=document.getElementById(p[i][2]).getBoundingClientRect();
          out.push({what:secs[s]+" "+p[i][1], gap:Math.round(b.top-h.bottom), low:Math.round(b.bottom-innerHeight), tall:Math.round(b.height)});
          window[p[i][0]](false); await new Promise(function(r){ setTimeout(r,200); });
        }
        return JSON.stringify(out); })()`);
      out.push({ ua, lang, w, h, sec: "(drawers)", v: d.v, err: d.err });
      const u = await run(ONES);
      out.push({ ua, lang, w, h, sec: "(ones)", v: u.v, err: u.err });
      /* a tile that asks, in the last row: its game runs, it is for another version, beside one that changes the same things, and
         another project's copy in its slot - one press asks, on the tile itself */
      const a = await run(`(async function(){ var out=[], g2=state.games[1], it=PHB.items.filter(function(i){ return i.id==="zz-mod"; })[0], ft=PHB.items.filter(function(i){ return i.id==="ftpsrv"; })[0];
        function tileOf(i){ return document.querySelector('#phbAll [data-id="'+i._k+'"]'); }
        async function ask(what,i){
          var was=i.con.running; i.con.running=false; i.live=false; PHB.choice=""; PHB.armTile=null; phbSecPick("all"); phbPaint(); var t=tileOf(i), sh=document.querySelector("#phb .sheet"), h0=t.offsetHeight;
          t.click(); await new Promise(function(r){ setTimeout(r,60); }); var o1=sh.scrollHeight-sh.clientHeight, lows=[];
          await new Promise(function(r){ setTimeout(r,260); });
          var b=t.querySelector(".ch .b.arm"), r=b?b.getBoundingClientRect():{left:0,right:0,top:0,bottom:0}, z=sh.getBoundingClientRect(), e=document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2);
          lows.push(r.bottom-r.top); var rg=document.createRange(), l1=null; if(b){ rg.selectNodeContents(b); l1=rg.getClientRects()[0]; }
          out.push({what:what, start:l1?Math.round(l1.top-r.top):-99, lowest:Math.round(Math.min.apply(null,lows)*10)/10, t:b?b.textContent.length:0, last:Math.round(z.bottom-t.getBoundingClientRect().bottom), grew:t.offsetHeight-h0, open:o1, over:sh.scrollHeight-sh.clientHeight, below:Math.round(r.bottom-z.bottom), seen:!!b && (e===b || b.contains(e)),
                    toast:[].map.call(document.querySelectorAll("#toasts .toast"),function(x){ return x.textContent.length; }).pop()||0});
          [].forEach.call(document.querySelectorAll("#toasts .toast"),function(x){ x.remove(); }); i.con.running=was; i.live=was;
        }
        it.con.game_now="PPSA00077"; await ask("its game runs",it); it.con.game_now="";
        g2.console_state.ps5.version="09.999.999"; await ask("another version",it); g2.console_state.ps5.version="01.002.001";
        ft.con.running=true; ft.live=true; await ask("a conflict",it);
        it.con.other_project={from:"somebody/else",title:"Another Project With A Name"}; await ask("another project's slot",it); it.con.other_project=null;
        /* ...and in a row of ordinary tiles, which a taller one would stretch */
        var vp=PHB.items.filter(function(i){ return i.id==="vi-patch"; })[0]; vp.con.game_now="PPSA38500"; await ask("plain row: its game runs",vp); vp.con.game_now="";
        vp.con.other_project={from:"somebody/else",title:"Another Project With A Name"}; await ask("plain row: another project's slot",vp); vp.con.other_project=null;
        /* ...and the tile in the corner where the toasts are, with the longest warning there is */
        phbSecPick("all"); var cor=null; [].forEach.call(document.querySelectorAll("#phbPay .phbtile"),function(x){ var r=x.getBoundingClientRect(), c=cor&&cor.getBoundingClientRect();
          if(!c || r.left<c.left-2 || (Math.abs(r.left-c.left)<=2 && r.top>c.top)) cor=x; });
        var ci=phbNow(cor.getAttribute("data-id")), cn=ci.confirm_note; ci.confirm_note=FX.note; await ask("corner: a long warning",ci); ci.confirm_note=cn;
        PHB.choice=""; PHB.armTile=null; phbPaint(); return JSON.stringify(out); })()`);
      out.push({ ua, lang, w, h, sec: "(asks)", v: a.v, err: a.err });
      const rw = await run(ROW);
      out.push({ ua, lang, w, h, sec: "(row)", v: rw.v, err: rw.err });
      if (SHOTS && ua === SHOTS.ua && lang === SHOTS.lang && w === SHOTS.w) {
        await run(`(async function(){ var it=PHB.items.filter(function(i){ return i.id==="zz-mod"; })[0]; it.con.game_now="PPSA00077"; PHB.choice=""; phbSecPick("all"); document.querySelector('#phbAll [data-id="'+it._k+'"]').click();
          await new Promise(function(r){ setTimeout(r,320); }); return "1"; })()`);
        const p = await send("Page.captureScreenshot", { format: "png" });
        fs.writeFileSync(SHOTS.dir + "/phb-asks-" + lang + "-" + w + ".png", Buffer.from(p.result.data, "base64"));
        await run(`(async function(){ PHB.items.forEach(function(i){ if(i.con) i.con.game_now=""; }); PHB.choice=""; PHB.armTile=null; phbPaint(); [].forEach.call(document.querySelectorAll("#toasts .toast"),function(x){ x.remove(); });
          document.querySelector('#phbAll .phbtile.on').click(); await new Promise(function(r){ setTimeout(r,120); }); return "1"; })()`);
        const p2 = await send("Page.captureScreenshot", { format: "png" });
        fs.writeFileSync(SHOTS.dir + "/phb-row-" + lang + "-" + w + ".png", Buffer.from(p2.result.data, "base64"));
        await run(`(async function(){ PHB.items.forEach(function(i){ if(i.con) i.con.game_now=""; }); PHB.choice=""; PHB.armTile=null; phbPaint(); return "1"; })()`);
      }
      /* a pointer that misses the verb by a pixel or three: the row stays open */
      const near = await run(`(async function(){ PHB.choice=""; phbSecPick("all"); var i=PHB.items.filter(function(x){ return x.id==="vi-patch"; })[0], t=document.querySelector('#phbAll [data-id="'+i._k+'"]'); i.con.running=i.live=true;
        PHB.choice=i._k; PHB.choiceAt=0; phbPaint(); var r=t.querySelector(".ch .b").getBoundingClientRect(), z=t.getBoundingClientRect(); return JSON.stringify({x:r.left+10,y:Math.min(r.bottom+3,z.bottom-1),b:r.bottom,k:i._k}); })()`);
      if (near.v) {
        for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x: near.v.x, y: near.v.y, button: "left", clickCount: 1 });
        await sleep(60); const st = await run(`JSON.stringify({open:PHB.choice})`); near.v.open = !!st.v && st.v.open === near.v.k;
      }
      out.push({ ua, lang, w, h, sec: "(near)", v: near.v, err: near.err });
      /* the game's own panel, with its payloads */
      const g = await run(`(async function(){
        closeTopPanel(); openDrawer(state.games[0]); await new Promise(function(r){ setTimeout(r,1200); });
        var d=document.getElementById("dbody"), s=document.getElementById("gamePl"), rows=s?s.querySelectorAll(".row.gpl"):[], wide=0;
        Array.prototype.forEach.call(rows,function(x){ if(x.scrollWidth>x.clientWidth+1) wide++;
          Array.prototype.forEach.call(x.querySelectorAll(".btn"),function(b){ if(b.scrollWidth>b.clientWidth+1||b.getBoundingClientRect().right>x.getBoundingClientRect().right+1) wide++; }); });
        return JSON.stringify({rows:rows.length, wide:wide, cls:d.className, sw:d.scrollWidth, cw:d.clientWidth, sh:d.scrollHeight, ch:d.clientHeight, secH:s?s.offsetHeight:0,
          btns:s?s.querySelectorAll(".gacts .btn").length:0});
      })()`);
      out.push({ ua, lang, w, h, sec: "(game)", v: g.v, err: g.err });
      if (SHOTS && ua === SHOTS.ua && lang === SHOTS.lang && w === SHOTS.w) {
        const p = await send("Page.captureScreenshot", { format: "png" });
        fs.writeFileSync(SHOTS.dir + "/game-" + lang + "-" + w + ".png", Buffer.from(p.result.data, "base64"));
      }
    }
  }
}
/* a phone, upright and on its side, in a language that runs from the left and one from the right */
await send("Emulation.setUserAgentOverride", { userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1" });
await send("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 5 });
for (const [w, h] of [[390, 844], [844, 390], [740, 360]]) for (const lang of ["en", "ar"]) {
  await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: true });
  await send("Page.navigate", { url }); await sleep(900);
  const r = await send("Runtime.evaluate", { awaitPromise: true, returnByValue: true, expression: `(async function(){
    window.FX=${JSON.stringify(FX)}; API=""; state.onConsole=false; PROFILE.onConsole=false;
    window.api=function(p){ p=String(p); return Promise.resolve(p.indexOf("/api/payloads/updates")===0?{ok:true,updates:[],items:[]}:p.indexOf("/api/payloads")===0?JSON.parse(JSON.stringify({ok:true,items:FX.items,platform:"PS5",console:"ps5",console_answered:true,api:2,sig:"s"})):{}); };
    window.apiAt=function(b,p){ return window.api(p); }; state.consoles=[{id:"ps5",platform:"ps5",name:"PS5"}]; state.consoleById={ps5:state.consoles[0]}; state.games=[FX.game]; PHB.secs={}; try{ localStorage.clear(); }catch(e){}
    await new Promise(function(r){ setLang("${lang}"); setTimeout(r,500); }); openPHB(); await new Promise(function(r){ setTimeout(r,400); });
    phbSecPick("all"); await new Promise(function(r){ setTimeout(r,80); }); phbSecPick("games"); await new Promise(function(r){ setTimeout(r,200); });
    var x=document.getElementById("phbSecs"), z=x.getBoundingClientRect(), a=x.querySelector(".active").getBoundingClientRect(), hd=document.querySelector("#phbSecBox .phbgh"), rg=document.createRange(); rg.selectNodeContents(hd);
    var q=rg.getBoundingClientRect(), hb=hd.getBoundingClientRect(), tile=document.querySelector("#phb .phbbody:not([hidden]) .phbtile").getBoundingClientRect(), sh=document.querySelector("#phb .sheet");
    return JSON.stringify({pmob:document.documentElement.classList.contains("pmob"), act:x.querySelector(".active").getAttribute("data-sec"), rows:Math.round(x.offsetHeight/Math.max(1,x.children[0].offsetHeight)), inrow:a.left>=z.left-1&&a.right<=z.right+1,
      head:document.documentElement.dir==="rtl"?Math.round(hb.right-q.right):Math.round(q.left-hb.left), first:Math.round(tile.top), vh:innerHeight, wide:sh.scrollWidth-sh.clientWidth, fade:getComputedStyle(x).webkitMaskImage.indexOf("gradient")>=0||x.classList.contains("atend")}); })()` });
  let v = null; try { v = JSON.parse(r.result.result.value); } catch (e) {}
  out.push({ ua: "phone", lang, w, h, sec: "(phone)", v, err: v ? "" : JSON.stringify(r.result || r).slice(0, 400) });
  if (SHOTS) { const p = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(SHOTS.dir + "/phone-" + lang + "-" + w + ".png", Buffer.from(p.result.data, "base64")); }
  const ph = async (expr) => { const q = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true }); try { return JSON.parse(q.result.result.value); } catch (e) { return null; } };
  /* ...and in a language whose "Update to" is a third longer */
  for (const l of lang === "en" ? ["en", "de"] : [lang]) {
    await ph(`(async function(){ setLang("${l}"); var n=0; while(pmsLang!=="${l}" && n++<60) await new Promise(function(r){ setTimeout(r,100); }); return "1"; })()`);
    out.push({ ua: "phone", lang: l, w, h, sec: "(ones)", v: await ph(ONES), err: "" });
  }
  if (lang === "en") await ph(`(async function(){ setLang("en"); await new Promise(function(r){ setTimeout(r,300); }); return "1"; })()`);
  out.push({ ua: "phone", lang, w, h, sec: "(row)", v: await ph(ROW), err: "" });
  /* a tile just above the tab bar: the tap that asks and the tap that answers are at one place, and the question is not on it */
  const tap = async (p) => { await send("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [{ x: p.x, y: p.y }] }); await send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] }); };
  const taps = [];
  for (const what of ["its game runs", "a long warning"]) {
    const at = await ph(`(async function(){ var long=${JSON.stringify(what)}==="a long warning", i=PHB.items.filter(function(x){ return x.id==="vi-patch"; })[0]; window.SENT=0;
      window.apiAt=function(b,p,o){ if(o&&o.method==="POST"&&/payloads\\/run/.test(p)) window.SENT++; return window.api(p); };
      [].forEach.call(document.querySelectorAll("#toasts .toast"),function(x){ x.remove(); }); PHB.busy={}; PHB.busyAka={}; i.con.game_now=long?"":"PPSA38500"; i.confirm_note=long?FX.note:""; i.con.running=i.live=false; PHB.choice=""; PHB.armTile=null; phbSecPick("all"); phbPaint(); await new Promise(function(r){ setTimeout(r,120); });
      var t=document.querySelector('#phbAll [data-id="'+i._k+'"]'), nav=document.getElementById("mobNav").getBoundingClientRect().top, p=t.parentNode, d=0;
      document.documentElement.style.scrollBehavior="auto";
      d=t.getBoundingClientRect().bottom-(nav-14); while(p){ if(p.scrollHeight>p.clientHeight+2){ var z=p.scrollTop; p.scrollTop+=d; if(p.scrollTop!==z) break; } p=p.parentNode; }
      await new Promise(function(r){ setTimeout(r,150); }); var r=t.getBoundingClientRect(); return JSON.stringify({x:r.left+r.width/2,y:r.top+r.height/2}); })()`);
    if (!at) continue;
    await tap(at); await sleep(900);
    const mid = await ph(`(function(){ var a=document.querySelector("#phbAll .ch .b.arm"), r=a?a.getBoundingClientRect():{left:0,right:0,top:0,bottom:0}, e=document.elementFromPoint(${at.x},${at.y}), q=document.querySelector("#toasts [data-ask]");
      return JSON.stringify({sent:window.SENT, seen:!!a&&!!e&&e.closest(".phbtile")===a.closest(".phbtile"), under:e?e.className:"", btn:[Math.round(r.top),Math.round(r.bottom)], toast:q?[Math.round(q.getBoundingClientRect().top),Math.round(q.getBoundingClientRect().bottom)]:null}); })()`);
    if (SHOTS) { const p = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(SHOTS.dir + "/phone-ask-" + what.split(" ").pop() + "-" + lang + "-" + w + ".png", Buffer.from(p.result.data, "base64")); }
    await tap(at); await sleep(300);
    const end = await ph(`JSON.stringify({sent:window.SENT})`);
    taps.push({ what, under: mid && mid.under, seen: !!mid && mid.seen, sent: [mid ? mid.sent : -1, end ? end.sent : -1], at: [Math.round(at.x), Math.round(at.y)], btn: mid && mid.btn, toast: mid && mid.toast });
  }
  out.push({ ua: "phone", lang, w, h, sec: "(tap)", v: taps, err: "" });
}
fs.writeFileSync(OUTF, JSON.stringify(out));
ws.close();
const gone = new Promise((r) => proc.on("exit", r));
proc.kill();
await Promise.race([gone, sleep(5000)]);
process.exit(0);
"""


def audit_items():
    """The fullest PS5 tab there can be: every shipped entry for it, here and on the console - 45 tiles - each with
    the lines a tile can carry (a version, what is left to do, what it emulates or needs)."""
    out, n = [], 0
    for kind in ("payloads", "homebrews"):
        for key, c in CUR[kind].items():
            plats = c.get("platforms") or ([c["platform"]] if c.get("platform") else ["PS4", "PS5"])
            if "PS5" not in plats:
                continue
            n += 1
            it = entry(key, "PS5", **HELD)
            it["have"] = it["here"] = True
            it["version"] = "1.16-ng-stable" if n % 5 == 0 else "v1.004.003"
            pay = kind == "payloads"
            it["con"] = con(held=True, running=(pay and n % 3 == 0), installed=(None if pay else n % 4 != 0),
                            version=it["version"], version_from="payload-manager" if pay else "installed",
                            pending={"v": "v9.9", "why": "game-running"} if pay and n % 6 == 0 else None)
            it["live"], it["installed"] = it["con"]["running"] if pay else None, it["con"]["installed"]
            out.append(it)
    return out


def ones(items):
    """The rows the Updates drawer draws in one line: "Update to" over an item with a note of its own (note_update) and over
    one without, another project's copy in the slot, the longest versions there are, and a check that failed."""
    bare = next(i for i in items if i["kind"] == "payload" and not i.get("note_update") and i["id"] != "kstuff")
    noted = next(i for i in items if i.get("note_update"))
    row = {"platform": "PS5", "title": "Payload Manager", "have": "v0.6.3", "tag": "v0.6.5", "newer": False, "why": "cannot-compare", "asset": "a.elf", "url": "https://github.com/a/b"}
    return [dict(row, id=noted["id"]), dict(row, id=bare["id"]),
            dict(row, id="kstuff", title="kstuff", have="", why="other-project", have_from="other-project", other_project={"from": "a/b", "title": "Kstuff-NG"}),
            dict(row, id=bare["id"], title="Long versions", have="nightly-of-a-fork", tag="1.16-ng-stable", prerelease=True),
            dict(row, id=bare["id"], title="Not checked", why="", error="unreachable", error_text="GitHub answered with a page this app could not read, so nothing can be said about this item until that page answers again")]


def ones_faults(v):
    """What is wrong with those rows on one screen."""
    out = []
    if [(r["t"], bool(r["nx"])) for r in v["rows"]] != [("Not checked", False), ("Payload Manager", True), ("Payload Manager", False), ("kstuff", True), ("Long versions", False)]:
        return ["not the five rows asked for %r" % v]
    _failed, noted, bare, slot, _long = v["rows"]
    for r in v["rows"]:
        if r["nm"] < min(r["full"], 60):
            out.append("a name is cut to %dpx %r" % (r["nm"], r))
        if r["nx"] and (r["nx"]["below"] < 0 or r["nx"]["w"] < r["nx"]["row"] - 30):
            out.append("what stands under a row shares its line %r" % r)
    if noted["nm"] < bare["nm"] - 1 or noted["edge"] != bare["edge"]:
        out.append("a note moves the row it stands under %r" % [noted, bare])
    if max(r["edge"] for r in (noted, bare, slot)) > 14:
        out.append("a button is not at the edge %r" % v["rows"])
    if v["wide"] > 0 or max(r["over"] for r in v["rows"]) > 0:
        out.append("the drawer runs wide %r" % v)
    return out


def row_faults(d, phone, h, lang):
    """What is wrong with the two verbs of an open tile. They are one row, whole, over the tile's width and easy to hit, and
    the tile does not grow for them."""
    out, b = [], d["b"]
    if len(b) != 2:
        return ["not the two verbs of one that works"]
    if b[0]["top"] != b[1]["top"] or b[0]["h"] != b[1]["h"]:
        out.append("its two verbs are not one row")
    if max(x["cut"] for x in b) > 2 or d["wide"] > 0:            # (the line boxes of two lines stand a pixel over a low button)
        out.append("a verb is cut short, or runs out of its tile")
    if max(x["lines"] for x in b) > (1 if phone or lang == "en" else 2):
        out.append("a verb is broken onto a second line")
    if min(x["h"] for x in b) < (44 if phone else 24):
        out.append("a verb is too low to hit")
    if sum(x["width"] for x in b) < d["room"] - 8 or max(x["low"] for x in b) > 14:
        out.append("its verbs leave a part of the tile empty")
    if d["over"] > 1 and not phone:
        out.append("an open tile makes the panel scroll")
    if not phone and h <= 1049 and d["grew"] > 6:
        out.append("an open tile is %dpx taller than it was" % d["grew"])
    return out


def _opt(name):
    """--sizes 1920x1080 --langs el,ru: the audit over a part of its screens."""
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else ""


def audit(page_path, shots=""):
    chrome = next((c for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                               r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                               r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.isfile(c)), None)
    if not chrome:
        print("test_phb_sections --audit: no Chrome or Edge on this PC - nothing measured")
        return 2
    items = audit_items()
    # ...and one file of the user's own, in a game's folder: 45 tiles
    items.append({"id": "hades-menu", "title": "Hades menu", "kind": "payload", "platform": "PS5", "shape": "elf", "have": True,
                  "here": True, "path": "Game Mods/PS5/Hades/hades-menu.elf", "file": "hades-menu.elf", "live": False,
                  "con": con(held=True, version="0.3")})
    # ...and one that sorts last, so that the tile that asks is in the last row
    items.append({"id": "zz-mod", "title": "Zz mod", "kind": "payload", "platform": "PS5", "shape": "elf", "have": True, "here": True, "repo": "somebody/zz",
                  "path": "Game Mods/PS5/Zebra/zz-mod.elf", "file": "zz-mod.elf", "live": False, "con": con(held=True, version="1.0"),
                  "game": {"name": "A Game With Quite A Long Name", "folder": "Zebra", "title_ids": ["PPSA00077"], "versions": ["01.002.001", "01.002.002"],
                           "when": "before", "does": ["mod"], "conflicts": ["ftpsrv"]}})
    game2 = {"title_id": "PPSA00077", "name": "A Game With Quite A Long Name", "platform": "PS5", "installed_version": "01.002.001", "on_consoles": ["ps5"],
             "on_console": True, "console_state": {"ps5": {"version": "01.002.001"}}, "base": [], "updates": [], "dlc": []}
    ups = [{"id": i["id"], "platform": "PS5", "title": i["title"], "have": "v1", "tag": "v2", "newer": True, "asset": "a.elf"} for i in items[:14]]
    # ...three of them with a note of the catalogue's own length under their Update
    for i in items[:3]:
        i["note_update"] = max((str(c.get("note_update") or "") for c in CUR["payloads"].values()), key=len)
    note = " ".join([max((str(c.get("confirm_note") or "") for c in CUR["payloads"].values()), key=len)] * 2)
    # ...and every game's payload published again under its own number, which is one more line on its tile
    again = [{"id": i["id"], "platform": "PS5", "title": i["title"], "have": "v1.004.003", "tag": "v1.004.003", "newer": True, "why": "republished", "asset": "a.elf",
              "have_from": "bytes", "repo": i.get("repo") or ""} for i in items if i.get("game") and i["id"] != "zz-mod"]
    game = dict(GTA_LIB, on_console=True, console_state={"ps5": {"version": "01.003.000", "drive": "Internal SSD", "size": 80 << 30}},
                on_consoles=["ps5"], size=80 << 30,
                base=[{"install_key": "k", "file": "GTA VI.ffpfsc", "size": 80 << 30, "version": "01.003.000"}], updates=[], dlc=[])
    quick = "--quick" in sys.argv
    tmp = tempfile.mkdtemp(prefix="pms-phb-audit-")
    js, outf = os.path.join(tmp, "audit.mjs"), os.path.join(tmp, "out.json")
    src = (AUDIT_JS.replace("__CHROME__", json.dumps(chrome)).replace("__FX__", json.dumps({"items": items, "game": game, "game2": game2, "ups": ups, "ones": ones(items), "again": again, "note": note}))
           .replace("__SIZES__", json.dumps([[int(n) for n in z.split("x")] for z in _opt("--sizes").split(",")]) if _opt("--sizes")
                    else "[[1280,720],[1440,810]]" if quick else "[[1280,720],[1366,768],[1440,810],[1920,945],[1920,1080]]")
           .replace("__LANGS__", json.dumps(_opt("--langs").split(",")) if _opt("--langs")
                    else '["en","ru"]' if quick else '["en","de","el","ru","ja"]')
           .replace("__UAS__", '["ps5"]' if quick else '["ps5","ps4","pc"]')
           .replace("__SHOTS__", json.dumps({"ua": "ps5", "lang": "en", "w": 1280, "dir": shots.replace("\\", "/")} if shots else None)))
    io.open(js, "w", encoding="utf-8").write(src)
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    t0 = time.time()
    r = subprocess.run(["node", js, page_path, os.path.join(tmp, "prof"), outf, str(port)],
                       capture_output=True, encoding="utf-8", errors="replace", timeout=2400)
    if r.returncode != 0 or not os.path.isfile(outf):
        print("test_phb_sections --audit: the audit did not run - %s" % (r.stderr or r.stdout)[:800])
        return 1
    rows = json.load(io.open(outf, encoding="utf-8"))
    bad, tight, seen, tops, grew, nones, nrows = [], [], {}, {}, [0], 0, 0
    for x in rows:
        v, at = x["v"], "%s %s %dx%d %s" % (x["ua"], x["lang"], x["w"], x["h"], x["sec"])
        if not v:
            bad.append("%s: no answer %s" % (at, x["err"]))
            continue
        if x["sec"] == "(game)":
            if v["rows"] != 5 or v["btns"] < 5:
                bad.append("%s: not the five payloads asked for %r" % (at, v))
            if v["wide"] or v["sw"] > v["cw"] + 1:
                bad.append("%s: a row runs wide %r" % (at, v))
            if "two-col" not in v["cls"]:
                bad.append("%s: the panel gave the column away %r" % (at, v))
            continue
        if x["sec"] == "(drawers)":
            for d in v:
                if d["gap"] < 0 or d["low"] > 0 or d["tall"] < 60:
                    bad.append("%s: %s does not open under its own button, whole %r" % (at, d["what"], d))
            continue
        if x["sec"] == "(ones)":
            bad += ["%s: %s" % (at, w) for w in ones_faults(v)]
            nones += 1
            continue
        if x["sec"] == "(asks)":
            for d in v:
                grew.append(d["grew"] if x["h"] <= 1049 else 0)
                if d["start"] < -3:                              # (a tight line's own box stands a pixel over it)
                    bad.append("%s: %s - the words on the button do not begin in it %r" % (at, d["what"], d))
                if d["lowest"] < 24:
                    bad.append("%s: %s - a button of %.1fpx in the tile" % (at, d["what"], d["lowest"]))
                if x["h"] <= 1049 and d["grew"] > 6:
                    bad.append("%s: %s - a tile that asks is %dpx taller than it was" % (at, d["what"], d["grew"]))
                if not d["seen"] or not d["toast"] or (d["last"] > 60 and not d["what"].startswith(("plain", "corner"))):
                    bad.append("%s: %s - no button in the last row that can be pressed, or no question beside it %r" % (at, d["what"], d))
                if d["open"] > 1 or d["over"] > 1 or d["below"] > 0:
                    bad.append("%s: %s - a tile that asks makes the panel scroll %r" % (at, d["what"], d))
            if len(v) != 7:
                bad.append("%s: not the seven questions asked for %r" % (at, v))
            continue
        if x["sec"] == "(near)":
            if not v["open"]:
                bad.append("%s: a press just under a verb closed its row %r" % (at, v))
            continue
        if x["sec"] == "(row)":
            nrows += 1
            if len(v) != 4:
                bad.append("%s: not the four open tiles asked for %r" % (at, v))
            for d in v:
                bad += ["%s: %s %r" % (at, w, d) for w in row_faults(d, x["ua"] == "phone", x["h"], x["lang"])]
            continue
        if x["sec"] == "(tap)":
            for d in v:
                if not d["seen"] or d["sent"] != [0, 1] or not d["toast"] or d["toast"][0] < 0:
                    bad.append("%s: %s - two taps at one place do not ask and answer %r" % (at, d["what"], d))
            if len(v) != 2:
                bad.append("%s: not the two questions asked for %r" % (at, v))
            continue
        if x["sec"] == "(phone)":
            if not v["pmob"] or v["act"] != "games" or v["rows"] != 1 or not v["inrow"] or not v["fade"] or v["wide"] > 1:
                bad.append("%s: the sections are not one row with the one shown in it %r" % (at, v))
            if abs(v["head"]) > 1:
                bad.append("%s: a game's heading does not start where the language does %r" % (at, v))
            if v["first"] > (0.46 if v["vh"] < 500 else 0.32) * v["vh"]:
                bad.append("%s: the first tile is %dpx down a screen of %d" % (at, v["first"], v["vh"]))
            continue
        tops.setdefault((x["ua"], x["lang"], x["w"]), {})[x["sec"]] = (v["stop"], v["top"])
        seen.setdefault((x["ua"], x["lang"], x["w"]), {})[x["sec"]] = v["tiles"]
        if v["act"] != x["sec"]:
            bad.append("%s: not the section asked for %r" % (at, v))
        if v["sh"] > v["ch"] + 1:
            bad.append("%s: the panel scrolls by %dpx" % (at, v["sh"] - v["ch"]))
        if v["sw"] > v["cw"] + 1 or v["sover"] > 1 or v["wide"]:
            bad.append("%s: it runs wide %r" % (at, v))
        if v["rows"] != 1 or v["actCut"] > 1:
            bad.append("%s: the strip is not one row with the whole name of the section shown %r" % (at, v))
        tight.append((v["max"] - v["sh"], at, v["tiles"], v["cut"]))
    if nones < 9 + len(seen):
        bad.append("the one-line rows were drawn on %d screens, not on every one" % nones)
    if nrows < 6 + len(seen):
        bad.append("an open tile was measured on %d screens, not on every one" % nrows)
    for k, secs in seen.items():
        if secs.get("all", 0) < 45 or sum(n for s, n in secs.items() if s != "all") != secs.get("all"):
            bad.append("%s: the tiles do not add up %r" % (k, secs))
    for k, t in tops.items():
        if len(set(t.values())) != 1:
            bad.append("%s: the panel's top edge and the sections' row move from section to section %r" % (k, t))
    print("  a tile that asks is at most %dpx taller on a short screen than it was" % max(grew))
    tight.sort()
    print("test_phb_sections --audit: %d screens measured in %.0f s; the tightest: %s (%d tiles) has %dpx to spare"
          % (len(rows), time.time() - t0, tight[0][1] if tight else "-", tight[0][2] if tight else 0, tight[0][0] if tight else 0))
    cut = [t for t in tight if t[3]]
    print("  strips with a shortened name (its tooltip has it whole): %d of %d%s" % (len(cut), len(tight), (", e.g. " + cut[0][1]) if cut else ""))
    for b in bad[:40]:
        print("  FAIL: " + b)
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print("test_phb_sections --audit: %s" % ("FAIL" if bad else "OK - the panel never scrolls, and nothing in it moves"))
    return 1 if bad else 0


# =================================================================================================
def main():
    args = sys.argv[1:]
    path = os.path.abspath(args[args.index("--page") + 1]) if "--page" in args else PAGE
    if "--audit" in args:
        return audit(path, os.path.abspath(args[args.index("--shots") + 1]) if "--shots" in args else "")
    html = io.open(path, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    page, en = L.Page(html), None
    en = page.en()
    fx = json.load(io.open(os.path.join(ROOT, "tools", "fixtures", "sections_cases.json"), encoding="utf-8"))

    py = None
    sys.path.insert(0, os.path.join(ROOT, "companion"))
    try:
        import payloads as py  # noqa: E402
    except Exception as e:  # noqa: BLE001
        ok(False, "companion/payloads.py imports, so the two lanes can be compared", repr(e))
    if py and not all(callable(getattr(py, n, None)) for n in ("section_of", "name_key", "name_sort_key")):
        ok(False, "the PC has section_of, name_key and name_sort_key (CONTRACT F1, F2)")
        py = None
    cat = [entry(k, p) for kind in ("payloads", "homebrews") for k, c in CUR[kind].items()
           for p in (c.get("platforms") or ([c["platform"]] if c.get("platform") else ["PS4", "PS5"]))]
    cat += [{k: v for k, v in i.items() if k != "section"} for i in cat]
    names = sorted(set([i.get("title") or i["id"] for i in cat] + [i["id"] for i in cat] + [r["s"] for r in fx["name_keys"]] +
                       [n for s in fx["sorts"] for n in s["in"]] + ["x" + k + "y" for k in fx["fold"]]))

    def J(**kw):
        return "".join("var %s=%s;\n" % (k, json.dumps(v)) for k, v in kw.items())

    stubs = "function isOrphanAddon(){ return false; } function gridStateOf(){ return 'inst'; } function isOnPC(){ return true; } function isRemovable(){ return false; }\n"
    check("sections, the name key and the one sort", page, html, J(FX=fx, CAT=cat, NAMES=names) + TABLES,
          lambda o: judge_tables(o, fx, py, cat, names), P_TABLES, fns=["visibleGames"], pre=stubs)

    # The panel's items: every PS5 entry here and on the console, one of them twice, one file only its user has.
    items = audit_items()
    for i in items:
        if i["id"] == "leonidaloader":
            only_its_user(i).update(have=False, here=False, path="", con=con())
    items.append(dict(entry("ftpsrv", "PS5"), superseded=True, have=False, here=False, path="Payloads/PS5/FTP/ftpsrv-old.elf",
                      file="ftpsrv-old.elf", version="1.15"))
    items.append(entry("VCFG00001", "PS4", **HELD))
    items.append(dict(only_its_user(entry("leonidaloader", "PS4", have=False, here=False, con=con())), id="a-ps4-file-of-ones-own"))
    check("the strip, the sections and the tiles", page, html, J(FX=fx, ITEMS=items, LIB=GTA_LIB) + STRIP,
          lambda o: judge_strip(o, fx, len(items)), P_STRIP)
    games = [i for i in items if i.get("game")]
    check("the Games", page, html, J(FX=fx, ITEMS=games, LIB=GTA_LIB) + GAMES, lambda o: judge_games(o, fx), P_GAMES,
          pre="var openDrawer, closeTopPanel;\n")
    check("a game opened from its heading", page, html, HIST, judge_hist, P_HIST, fns=["pushPanel", "closeTopPanel", "armRootHistory"],
          vs=["_panelSwap", "_panelSkip", "_rootArmed"], raw=[popstate],
          pre="var openDrawer; function virtOnScroll(){} function _showDrawer(){} function cmIsOpen(){ return false; } function cmClose(){}\n")

    # What Get more offers: every entry, some of them in the folder already.
    offers = []
    for n, i in enumerate(audit_items()):
        if n % 4:
            for k in ("path", "con", "version"):
                i.pop(k, None)
            i.update(have=False, here=False, offer=True, live=None, installed=None)
        offers.append(only_its_user(i) if i["id"] == "leonidaloader" else i)
    missing = [i for i in offers if not i["have"] and i.get("repo") and not i.get("ours") and not i.get("local_only") and not i.get("source_only")]
    check("Get more", page, html, J(ITEMS=offers, LIB=GTA_LIB) + GETS,
          lambda o: judge_gets(o, len([i for i in missing if i["id"] in set(o["all"]["rows"])])), P_GETS)
    check("Add a file from this device", page, html, ADD, judge_add, P_ADD, pre=ADD_PRE)
    check("a name that is HTML", page, html, EVIL, judge_evil, P_EVIL, fns=EVIL_FNS, vs=["_ESC_TEST"], pre=EVIL_PRE)
    check("the asks", page, html, J(ITEMS=audit_items(), LIB=GTA_LIB) + ASKS, judge_asks, P_ASKS)

    check("a D-pad on a tile", page, html, TILE_FOCUS, judge_tile_focus, P_TILE_FOCUS)

    # A game's own panel on a PC's lane and on a console's.
    pit = [entry(k, "PS5", **HELD) for k in GTA + ["ps5debug-ng", "ftpsrv", "ps-patch-system", "shadowmountplus"]]
    by = dict((i["id"], i) for i in pit)
    for i in pit:
        i["con"] = con(held=True, version="v1.9.1", version_from="payload-manager")
    # one whose start counts while nothing is left to look for (the catalogue's `stays`; the shipped LPZ Framegen is seen
    # by its process) - and one that was started this boot and has ended
    by["lpz-framegen"].update(stays="boot")
    by["lpz-framegen"]["con"].update(ran_boot=True)
    by["vi-patch"]["con"].update(ran_boot=True)
    by["gtavi-unlockfps"].update(have=False, here=False, path="", con=con())
    by["leonidaloader"].update(file="LeonidaLoader_v0.4b.elf", version="0.4b")
    shipped = [entry(k, "PS5") for k in by]
    next(i for i in shipped if i["id"] == "leonidaloader")["file"] = "leonidaloader.elf"           # as an offer of it names it
    with io.open(os.path.join(HERE, "fixtures", "console_facts_cases.json"), encoding="utf-8") as f:
        works = json.load(f)["works"]
    for r in works:
        r["con"] = dict(con(held=True, version="1"), **r["con"])
    check("green", page, html, J(WORKS=works) + GREEN, judge_green, P_GREEN)
    check("a game's own panel", page, html, J(ITEMS=pit, LIB=GTA_LIB, CAT=shipped) + PANEL, judge_panel, P_PANEL,
          pre="var SCROLLED=[]; function cmScrollTo(s){ SCROLLED.push(s&&s.id); } function modsConsole(){ return 'ps5'; }\n")
    # (REWRITTEN 4.0.0: its Leonida Menu is the item nobody publishes and nobody brings; the one this app brings is BRINGS.)
    shipped = [only_its_user(dict(i, file_as=i["file"])) if i["id"] == "leonidaloader" else i for i in shipped]
    check("a game's own panel, on the console's page", page, html,
          J(LIB=GTA_LIB, CAT=shipped, BRINGS=entry("leonidaloader"), NG=entry("kstuff-ng"), FAM={k: CUR["payloads"][k] for k in ("kstuff", "kstuff-ng")}) + PANEL_CON,
          judge_panel_con, P_PANEL_CON, pre="function cmScrollTo(){} function modsConsole(){ return ''; }\n")

    check("routed here", page, html, "await settle();\n" + MISC, lambda o: judge_misc(o, en), P_MISC,
          fns=MISC_FNS, vs=["SET_MOVE_WHY", "TOAST_MAX"],
          raw=[lambda p: "var CM={g:null,console:''}, SET={cheatCon:''}; function setConQS(){ return ''; } function openDrawer(){}\n"
                         "DOM['#cheatRescan']=new FakeEl('button','');\n" + cheat_handler(p)])
    check_wiring(html, page)
    print("test_phb_sections: %s (%d checks)" % ("FAIL" if L._fails else "OK", L._n[0]))
    return 1 if L._fails else 0


def popstate(page):
    """The page's own popstate handler, callable as POP()."""
    m = re.search(r'window\.addEventListener\("popstate",(function\(\)\{\n.*?\n\})\);', page.js, re.S)
    return "var POP=%s;" % (m.group(1) if m else "null")


# What only a style sheet says: (what, the selector as it stands in a rule's list, what its body has). One each is taken
# out of the page below and must be missed.
CSS_RULES = [
    ("the panel hangs from the top, so nothing in it moves when a section is shorter", "html:not(.pmob) #phb .sheet", r"align-self:start;margin-top:calc\("),
    ("a game's heading starts where the language starts", "[dir=rtl] #phb .phbgh", r"text-align:right"),
    ("...and so does the Add tile", "[dir=rtl] #phbGets button.ur.phbAdd", r"text-align:right"),
    ("the buttons of a game's row have margins: the PS4's browser has no gap", ".sec .row.gpl .gacts > .btn", r"margin:\d"),
    ("a long name breaks in the PS4's browser: a heading", "#phb .phbgh", r"word-break:break-word"),
    ("...a tile's name", "#phb .phbtile .n", r"word-break:break-word"),
    ("...a tile's line", "#phb .phbtile .m", r"word-break:break-word"),
    ("...a game row's name", ".sec .row.gpl .info .t", r"word-break:break-word"),
    ("...a game row's lines", ".sec .row.gpl .info .s", r"word-break:break-word"),
    ("an open tile shows its verbs where its lines were", "#phb .phbtile.open .m", r"display:none"),
    ("...with a margin between the two: the PS4's browser has no gap", "#phb .phbtile .ch .b + .b", r"margin-left:\d"),
    ("...on the side the language has it", "[dir=rtl] #phb .phbtile .ch .b + .b", r"margin-left:0;margin-right:\d"),
    ("...and 44px of height on a phone", "html.pmob #phb .phbtile .ch .b", r"min-height:44px;font-size:13px"),
    ("a button at work looks it without being disabled", ".btn[aria-disabled=true]", r"opacity:"),
    ("...a tile too", "#phb .phbtile[aria-disabled=true]", r"opacity:"),
    ("the header's search field gives way before the gear wraps", ".search", r"flex:20 1 150px;max-width:260px"),
    ("...and so does the status", "#conn", r"flex:200 1 150px;min-width:0;max-width:"),
    ("the question moves to the other corner", "html:not(.pmob) .toasts.away", r"left:auto;right:18px"),
    ("...and on a phone to the top of the screen", "html.pmob .toasts.away", r"bottom:auto;top:calc\("),
    ("a name in the Updates drawer gives way, and not to nothing", ".phbups .ur.one .nm", r"flex:1 1 60px;"),
    ("...and the versions beside it do before they run wide", ".phbups .ur.one .vv", r"flex:0 1 auto;min-width:0;overflow:hidden"),
]


def css_rules(html):
    """Every rule of the page's style sheet: (its selectors, its body)."""
    css = re.sub(r"/\*.*?\*/", "", "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)), flags=re.S)
    return [([x.strip() for x in m.group(1).split(",")], m.group(2)) for m in re.finditer(r"([^{};]+)\{([^{}]*)\}", css)]


def css_missing(html):
    """The rules of CSS_RULES the page's style sheet has not."""
    rules = css_rules(html)
    return [what for what, sel, rx in CSS_RULES if not any(sel in sels and re.search(rx, body) for sels, body in rules)]


def ur_wraps(html):
    """Does every row of the Updates drawer wrap? The line under one (.nx) is a child of it."""
    rules = [(s, b) for sels, b in css_rules(html) for s in sels if re.search(r"\.phbups \.ur[^ ]*$", s)]
    return any(s == ".phbups .ur" and "flex-wrap:wrap" in b for s, b in rules) and not any("nowrap" in b for _s, b in rules)


def check_wiring(html, page):
    """What no function can show: the markup and the two lines that join them."""
    miss = css_missing(html)
    ok(not miss, "the style sheet: %s" % "; ".join(miss or ["every rule is there"]))
    for what, sel, rx in CSS_RULES:                                            # each rule, gone from every place it stands
        gone = re.sub(r"(?m)(^|[,}{]\s*|/\s*)%s(?=\s*[,{])" % re.escape(sel), lambda m: m.group(1) + ".no-such", html)
        ok(gone != html and what in css_missing(gone), "the style sheet: the check notices '%s' being taken out" % what)
    ok(ur_wraps(html), "a row of the Updates drawer lets what stands under it have a line of its own")
    kept = html.replace("\n.phbups .ur.one .nm{", "\n.phbups .ur.one{flex-wrap:nowrap}\n.phbups .ur.one .nm{", 1)
    ok(kept != html and not ur_wraps(kept), "...and the check notices a row that is kept on one")
    ok(re.search(r'</header>\s*<div class="seg phbsecs" id="phbSecs" role="tablist"></div>\s*<div class="body phbbody" id="phbAll">', html) is not None
       and 'id="phbSecBox" hidden' in html and re.search(r'<input type="file" id="phbAddFile"[^>]*style="display:none"', html) is not None,
       "the strip sits between the header and the body, with the section's own box and the file input")
    ok('"focusin",function(ev){ if(_focusQuiet) return;' in html and "_focusQuiet=true;" in page.fn("phbFocusOn"),
       "a focus this page puts back itself shows no tooltip")
    od = page.fn("openDrawer")
    ok(0 < od.find("colR.appendChild(gameSection(g))") < od.find("colR.appendChild(cheatSection(g))"),
       "the game's payloads come before its cheats in the right column")
    for f in [n for n in page.fn_names(r"game\w+")] + ["phbSecsPaint", "phbSecPick", "phbAddSend", "phbDeferredLoad"]:
        s = page.fn(f)
        ok("title=" not in s and ":focus-visible" not in s and not re.search(r"classList\.toggle|\.includes\(|\.find\(|=>|`", re.sub(r'"[^"\n]*"', '""', s)),
           "%s stays in the consoles' browser's language" % f)


# ---- one edit each; the case it follows must go red -------------------------------------------------------------
P_TABLES = [
    ("phbSectionOf", '  if((it.game && typeof it.game==="object") ||\n', '  if(String(it.layer||"")==="jailbreak") return "jailbreak";\n  if((it.game && typeof it.game==="object") ||\n'),
    ("phbSectionOf", '/^Game Mods\\//i.test(', '/^No Such\\//i.test('),
    ("phbSort", "    if(a.k!==b.k) return a.k<b.k?-1:1;\n", "    if(a.k!==b.k) return a.n.localeCompare(b.n);\n"),
    ("phbSort", "    if(!a.k!==!b.k) return a.k?-1:1;\n", ""),
    ("phbSort", "    if(a.n!==b.n) return a.n<b.n?-1:1;\n", ""),
    ("phbSort", "u u u u y th ss ", "u u u u y th s "),
    ("phbSort", '.replace(/^[^a-z0-9]+/,"")', ""),
    ("visibleGames", "  return phbSort(out,function(g){ return g.name; },\n                 state.sort===\"platform\"?function(g){ return g.platform; }:null);",
     "  out.sort(function(a,b){ return a.name.localeCompare(b.name); }); return out;"),
    ("visibleGames", 'state.sort==="platform"?function(g){ return g.platform; }:null', "null"),
]
P_STRIP = [
    ("phbSecItems", "!(i.con && i.con.held===true) && phbOnTab(i);", "!(i.con && i.con.held===true) && false;"),
    ("phbSecList", '  var out=[{k:"all",n:0}], n={};', '  var out=[{k:"all",n:phbFill(null,"").length}], n={};'),
    ("phbSecList", "  PHB_SECTIONS.forEach(function(s){ if(n[s]) out.push({k:s,n:n[s]}); });", "  PHB_SECTIONS.forEach(function(s){ out.push({k:s,n:n[s]||0}); });"),
    ("phbOnTab", "return !p || p===", "return true || p==="),
    ("phbFill", "    if(i.superseded) return false;\n", ""),
    ("phbTileTip", "  if(it.from===\"console\") tip.push", "  if(it.have) tip.push(\"On this PC\");\n  if(it.from===\"console\") tip.push"),
    ("phbSecNow", '  for(i=0;i<list.length;i++) if(list[i].k===want) return want;\n  return "all";', "  return want;"),
    ("phbSecNow", "    want=\"all\";\n    try{ want=localStorage.getItem(\"pms.phb.sec.\"+p)||\"all\"; }catch(e){}", '    want=localStorage.getItem("pms.phb.sec."+p)||"all";'),
    ("phbSecPick", '  try{ localStorage.setItem("pms.phb.sec."+p,sec); }catch(e){}\n', ""),
    ("phbSecPick", 'localStorage.setItem("pms.phb.sec."+p,sec)', 'localStorage.setItem("pms.phb.sec",sec)'),
    ("phbSecsPaint", 'if(box.getAttribute("data-of")!==want || !box.firstChild){', "if(true){"),
    ("phbSecsPaint", "box.scrollLeft+=Math.round(br.left-xr.left-24);", ";"),
    ("phbSecsPaint", "box.scrollLeft+=Math.round(br.left-xr.left-24);", "box.scrollLeft=Math.max(0,box.scrollLeft+br.left-xr.left-24);"),
    ("phbSecsPaint", 'if(on && box.getAttribute("data-at")!==now){', "if(on){"),
    ("phbSecsPaint", 'if(b.scrollWidth>b.clientWidth+1) b.setAttribute("data-tip"', 'if(true) b.setAttribute("data-tip"'),
    ("phbSecsPaint", 'if(b.scrollWidth>b.clientWidth+1) b.setAttribute("data-tip"', 'if(false) b.setAttribute("data-tip"'),
    ("phbLocalDrop", "folder:pcPlace(dir),parent:top", "folder:dir,parent:top"),
    ("phbLocalDrop", '  if(onTv() && pcPlace(dir)!==top) return', "  if(false) return"),
    ("phbGameTip", 'out.push(tsub("phb_game_menu",{menu:String(g.menu)}));', "out.push(String(g.menu));"),
    ("phbTileLine", '  var again=!!(up && up.why==="republished");', "  var again=false;"),
    ("phbTileLine", '  } else if(again){\n    say("phb_upd_republished");\n', "  } else if(false){\n"),
    ("phbTileLine", '    else if(again && !out.sub) say("phb_upd_republished");\n', ""),
    ("phbActs", "  if(it.local_only && !it.here && !(it.con && it.con.held===true)) return out;\n", ""),
    ("phbGameTip", "  if(g.config && !onTv()) out.push(String(g.config));", "  if(g.config) out.push(String(g.config));"),
    ("phbGameTip", "  names=named(g.conflicts);", "  names=[];"),
    ("phbGameLine", "  else if(f && f.length<n.length) n=f;\n", ""),
    ("phbPaintTile", "  var under=it.game?phbGameLine(it):", "  var under="),
    ("phbTileLine", "  if(!out.tag && !again && con.pc_ahead===true)", "  if(false)"),
    ("phbTileLine", "!again && con.pc_ahead===true)", "!again)"),
    ("phbTileLine", "    else if(con.held===false && !con.pm_repo) pw=\"\";\n", ""),
    ("phbPaintTile", " && !(it.con && it.con.held===true) &&", " &&"),
    ("phbPaintTile", "var absent=(!it.here && !phbCanFetchFor(it)", "var absent=(!it.here"),
    ("phbPaint", '  if(all) all.hidden=(sec!=="all");\n', ""),
]
P_GAMES = [
    ("phbGameGroups", "    if(x.g && x.g.name) x.name=String(x.g.name);\n", ""),
    ("phbGameGroups", "  return (every.items.length?[every]:[]).concat(gs);", "  return gs.concat(every.items.length?[every]:[]);"),
    ("phbGameGroups", "      if(!it.game && m) nm=m[1]; else { every.items.push(it); return; }", "      every.items.push(it); return;"),
    ("phbGameHead", '  if(ver) out.push(tsub("phb_game_on_console",{ver:ver}));\n', ""),
    ("phbGameHead", "if(i.con && i.con.game_now) run=true;", "if(false) run=true;"),
    ("phbOpenGame", "  closeTopPanel();\n", ""),
    ("phbFillGames", "go:(x.g && x.g.title_id &&", "go:(false && x.g.title_id &&"),
    ("phbDedupePrograms", '    if(repo) out.push("r:"+repo);', '    out.push("r:"+repo);'),
]
P_HIST = [
    ("phbOpenGame", "  _panelSwap=mine;\n", ""),
    ("phbOpenGame", "  _panelSwap=mine;\n", "  _panelSwap=true;\n"),
    ("phbOpenGame", "finally{ _panelSwap=false; }", "finally{}"),
    ("pushPanel", 'if(_panelSwap) history.replaceState({pms:name},""); else ', ""),
]
P_EVIL = [
    ("phbUpsPaint", """(nx?'<span class="nx" data-tip="'+esc(nx)+'">'+esc(nx)+'</span>':'')""", """(nx?'<span class="nx" data-tip="'+nx+'">'+nx+'</span>':'')"""),
    ("phbGetsPaint", "'\"><span>'+esc(bk.head)+'</span></div>'", "'\"><span>'+bk.head+'</span></div>'"),
    ("phbGetsPaint", "'<span class=\"nm\">'+esc(i.title||i.id)+'</span>'", "'<span class=\"nm\">'+(i.title||i.id)+'</span>'"),
    ("drawerRow", """'</div><div class="s">'+esc(sub)+""", """'</div><div class="s">'+sub+"""),
    ("drawerRow", """data-tip="'+esc(sub)+'">""", """data-tip="'+sub+'">"""),
    ("openDrawer", 'dpill(t("gp_pill_also_on"),esc(_also.join(", ")),', 'dpill(t("gp_pill_also_on"),_also.join(", "),'),
    ("openDrawer", 'dpill(instTxt?t("gp_pill_installed_to"):t("gp_pill_located_on"),esc(instTxt||whereTxt),', 'dpill(instTxt?t("gp_pill_installed_to"):t("gp_pill_located_on"),instTxt||whereTxt,'),
    ("openDrawer", 'var whereTip=(whereTxt.length>22)?whereTxt:"";', 'var whereTip="";'),
    ("openDrawer", 'esc(instTxt||whereTxt),"",instTxt?"":whereTip);', 'esc(instTxt||whereTxt));'),
    ("gamePaint", "d.items.length+'</span>'));", "d.items.length+'</span>'+String(g.name||\"\")));"),
]
P_GETS = [
    ("phbGetsPaint", 'one=(sec!=="all" && PHB.getAll!==pl), shown=all;', 'one=false, shown=all;'),
    ("phbGetsPaint", "(nMiss?'<span class=\"c\">'+nMiss+", "(missing.length?'<span class=\"c\">'+missing.length+"),
    ("phbGetsPaint", "PHB.getAll!==pl", "!PHB.getAll"),
    ("phbSecPick", 'PHB.getAll=""; ', ""),
    ("phbPaint", 'PHB.sig=""; PHB.getAll="";', 'PHB.sig="";'),
    ("phbGetsPaint", "!(PHB.onConsole || PHB.canAdd)", "false"),
    ("phbLoad", "      PHB.canAdd=(r.can_add===true);", "      PHB.canAdd=true;"),
    ("phbGetsWire", '    phbFocusOn(box.querySelector(".phbGetAll"));', "    "),
    ("phbGetsPaint", '  var missing=all.filter(function(i){\n    return !i.have', '  var missing=all.filter(function(i){\n    if(phbSecNow()!=="all" && phbSectionOf(i)!==phbSecNow()) return false;\n    return !i.have'),
    ("phbGetsPaint", '  var add=(onTv() || ', '  var add=(false || '),
    ("phbGetsPaint", "'\"':'')+'>'+esc(t(\"phb_add_file\"))" if False else "(PHB.onConsole?' disabled data-tip=", "(false?' disabled data-tip="),
    ("phbGetsPaint", '    if(s==="games") phbGameGroups(mine)', '    if(false) phbGameGroups(mine)'),
    ("phbGetsWire", '    PHB.getAll=(PHB.getAll===pl)?"":pl; box.scrollTop=0; phbGetsPaint();\n', ""),
    ("phbHoldPaint", ' || (k==="add:*" && !!PHB.onConsole)', ""),
    ("phbHasUpstream", "it && !it.local_only && (", "it && (it.local_only || "),
]
P_ADD = [
    ("phbAddSend", '      x.setRequestHeader("X-PMS-Request","1");\n', ""),
    ("phbAddSend", "encodeURIComponent(String(file.name||\"\"))", 'String(file.name||"")'),
    ("phbAddSend", "      x.send(file);", "      x.send(JSON.stringify(file));"),
    ("phbAddSend", "    if(r && r.ok===true){", "    if(r){"),
    ("phbAddSend", 'phbWhyText(r)||', ""),
    ("phbAddSend", "      phbAfter();  ", "      "),
    ("phbAddSend", "phbHoldSay(hk,say(Math.floor(100*e.loaded/e.total)));", ""),
    ("phbAddPick", 'if(!f || PHB.onConsole || phbHolding("add:")) return;', "if(!f) return;"),
]
P_ASKS = [
    ("phbConflictOf", "    if(!phbWorks(x)) return;\n", "    if(!(x.con.running===true)) return;\n"),
    ("phbConflictOf", "    if(!phbWorks(x)) return;\n", "    if(!(x.con.running===true || x.con.ran_boot===true)) return;\n"),
    ("phbAskOf", '  if(String(g.when||"")==="before" && it.con && it.con.game_now){', "  if(false){"),
    ("phbAskOf", "  if(ver && !phbGameFits(it,ver)){", "  if(false){"),
    ("phbAskOf", "  if(c && !c.hard){", "  if(false){"),
    ("phbDo", "  if(clash && clash.hard){", "  if(false){"),
    ("phbQuestion", '(op || on)?"":phbAskOf(it,act,ctx)', '""'),
    ("phbQuestion", 'String(it.confirm_note||""):"";', '"":"";'),
    ("phbQuestion", 'String(it.confirm_note||""):"";', 'String(it.confirm_note||(it.layer==="jailbreak"?"Sure?":"")):"";'),
    ("phbQuestion", "says:[op?phbArmReplaceText(it,op):now,note]", "says:[note]"),
    ("phbVerb", "(c && c.hard)?null:", ""),
    ("phbPaintTile", "(q?[{k:q.act, w:q.w}]:phbActs(it))", "(q?[{k:q.act, w:q.w}].concat(phbActs(it)):phbActs(it))"),
    ("phbPaintTile", 'var x=el("span",q?"b arm":"b");', 'var x=el("span","b");'),
    ("phbAct", "confirm:(it.confirm_note && !o.armed)?0:1,", "confirm:1,"),
    ("phbAside", 'if(a.left<z.right && a.right>z.left && a.bottom>z.top) box.classList.add("away");', ""),
    ("phbAside", 'if(a.left<z.right && a.right>z.left && a.bottom>z.top)', "if(a.bottom>z.top)"),
    ("phbAside", "if(PHB.askAt===at) ", "if(false) "),
    ("phbAsk", "  phbAside(b);\n", ""),
    ("phbAsk", "  phbAskOver();\n", ""),
    ("phbPaintTile", "  if(PHB.askK && !(PHB.armTile && PHB.armTile.k===PHB.askK)) phbAskOver();\n", ""),
    ("phbPaintTile", "  if(PHB.askK && !(PHB.armTile && PHB.armTile.k===PHB.askK)) phbAskOver();\n", "  phbAskOver();\n"),
    ("phbRefused", 'if(e==="conflict" && r.other) return', "if(false) return"),
    ("phbStemItem", "phbKeysOf(x).indexOf(st)>=0 || ", ""),
    ("phbConflictSaid", 'it.layer==="jailbreak" && x && x.layer==="jailbreak"', "false"),
]
P_TILE_FOCUS = [
    ("phbPaintTile", "      if(fa>=0) phbFocusOn(ch.children[Math.min(fa,ch.children.length-1)]||b);\n", ""),
    ("phbPaintTile", "      if(fa>=0) phbFocusOn(b);\n", ""),
    ("phbPaintTile", '  b.setAttribute("aria-disabled",busy?"true":"false");', "  b.disabled=!!busy;"),
    ("phbTileFor", "    if(phbBusyOf(now)) return;", "    "),
    ("phbTileFor", "    if(e && PHB.choice===it._k", "    if(false"),
    ("phbTileFor", 'e.clientY>=b.querySelector(".ch").getBoundingClientRect().top', "true"),
    ("phbTileFor", " && !phbOpenQ(now)", ""),
    ("phbPress", "  if(q){ phbYes(it,b,q); return; }\n", ""),
    ("phbYes", "  if(phbSoon(q.at)) return;\n", ""),
]
P_PANEL = [
    ("gamePress", "  var call;\n  try{\n", "  var call;\n  (x.game&&x.game.requires||[]).forEach(function(k){ var q=phbItemByKey(k,x.platform,d.all); if(q) phbAct(q,\"run\",{base:d.base,onCon:d.onCon,cid:d.cid}); });\n  try{\n"),
    ("gamePress", "    if(q) return ask(", "    if(false) return ask("),
    ("gamePress", "    if(act!==\"install\") setTimeout(function(){ if(GPL.g===g && GPL.sec) gameRefresh(false); },5000);\n", ""),
    ("gamePress", 'ver:String(installedVersionOn(g,GPL.cid)||g.installed_version||"")}', 'ver:""}'),
    ("gameRowPaint", '  put(".nd",R.needs);\n', ""),
    ("phbNeedsText", "  if(s && onTv()) s=", "  if(false) s="),
    ("gameRowPaint", 'phbTileTip(it,d.all).join(" \\u2014 ")', '""'),
    ("gameRowPaint", "phbTileTip(it,d.all)", "phbTileTip(it)"),
    ("gameRowPaint", '    if(fa>=0) phbFocusOn(box.children[Math.min(fa,R.acts.length-1)]||$("#dback"));\n', ""),
    ("gameRowPaint", 'phbFocusOn(box.children[Math.min(fa,R.acts.length-1)]||$("#dback"));', "phbFocusOn(box.children[Math.min(fa,R.acts.length-1)]);"),
    ("gameItemsLoad", "        if(!r.items.some(function(i){ return !!(i && i.game); })) return null;\n", ""),
    ("gamePress", "confirmed:!!arm,armed:true,", "confirmed:!!arm,armed:false,"),
    ("gameRow", "    if(out.on) out.acts.push(", "    if(true) out.acts.push("),
    ("gameRow", "    if(out.on) out.acts.push(", "    if(false) out.acts.push("),
    ("phbActSaid", "  if(r.started_first instanceof Array && r.started_first.length", "  if(false"),
    ("phbActSaid", '||String(r.message||"")||tsub("phb_already_running"', '||tsub("phb_already_running"'),
    ("phbActSaid", '  if(r.waits) return String(r.message||"")||', "  if(r.waits) return "),
    ("gameItemsLoad", "    if(!mine.length && (onCon || !gameItemsOf(PHB.items,tid,plat).length)) return null;\n", ""),
    ("gameCatalogue", "  if(PHB.cat) return Promise.resolve(PHB.cat);\n", ""),
    ("gamePaint", "  var ver=String(installedVersionOn(g,GPL.cid)||g.installed_version||\"\");", '  var ver=String(g.installed_version||"");'),
    ("gameRow", '  if(gm.menu) out.more.push(tsub("phb_game_menu",{menu:String(gm.menu)}));', "  if(gm.menu) out.more.push(String(gm.menu));"),
    ("gamePress", "  if(arm && phbSoon(arm.at)) return Promise.resolve(false);\n", ""),
    ("gameRow", "    if(!(x && phbWorks(x))) out.more.push(", "    out.more.push("),
    ("gameRow", "  else if(con && phbWorks(it)){", "  else if(runs){"),
    ("gameRow", "  else if(con && phbWorks(it)){", "  else if(runs || (con && con.ran_boot)){"),
    ("gameRowPaint", "  if(arm && arm.until<Date.now()) arm=GPL.arm=null;\n", ""),
    ("gameRowPaint", '    b.setAttribute("aria-disabled",busy?"true":"false");', "    b.disabled=!!busy;"),
    ("gamePress", "  if(!d || GPL.busy[key]) return Promise.resolve(false);", "  if(!d) return Promise.resolve(false);"),
    ("gamePaint", '    if(b && s.parentNode && s.parentNode.parentNode===b && b.className==="dbody") b.className="dbody two-col";\n', ""),
    ("gamePaint", "    if(GPL.scroll && GPL.scroll.g===g && Date.now()<GPL.scroll.until){ GPL.scroll=null; cmScrollTo(s); }\n", ""),
    ("gamePress", "phbRefused(x,r,d.all)", "phbRefused(x,r)"),
]
P_PANEL_CON = [
    ("phbFetchRun", "phbHasUpstream(it) && ", ""),
    ("gameItemsLoad", "phbRequires(m)", "[]"),
    ("gameItemsLoad", '(q?((plat==="PS4"?"?ports=":"?stems=")+', '(false?((plat==="PS4"?"?ports=":"?stems=")+'),
    ("gameConsoleItems", "    o.con=c; if(c && it.kind===\"payload\") o.live=c.running;\n", ""),
    ("gameRow", " || phbFetchRun(it,d.pin))", ")"),
    ("gameRow", "it.here===true || phbSlotRun(it,d.pin) ||", "it.here===true ||"),
    ("phbCameUp", "setTimeout(look,1000)", "done(true)"),
    ("phbCameUp", "if(Date.now()>=until) done(false);", "if(true) done(false);"),
    ("phbConsoleRun", "(more || phbSlotRun(it,o.pin))", "more"),
    ("phbConsoleRun", "(more || phbSlotRun(it,o.pin))", "(more || phbSlotRun(it))"),
    ("phbConsoleRun", "(more || phbSlotRun(it,o.pin))", "true"),
    ("phbPost", 'headers:{"X-PMS-Request":"1"}', "headers:{}"),
    ("phbSlotRun", "  return !phbFamilyOf(", "  return true || phbFamilyOf("),
    ("phbPaintTile", "  if(hw && L.tip.indexOf(hw)<0) tip.unshift(hw);\n", ""),
    ("phbPaintTile", "  if(hw && L.tip.indexOf(hw)<0)", "  if(hw)"),
    ("gameRow", "    else if(held && !runs) out.more.unshift(phbHeldWhere(it));\n", ""),
    ("phbPaintTile", " && !phbFetchRun(it))?phbHeldWhere(it)", ")?phbHeldWhere(it)"),
    ("phbPaintTile", " && !(PHB.onConsole && phbFetchRun(it))", ""),
    ("phbActs", "it.con.held===true && phbSlotRun(it)", "false"),
    ("phbSlotRun", '!phbCap(pin,"load_slot")', "false"),
    ("phbSlotRun", '  if(it.ours || String(it.on_update||"")==="self-update") return false;\n', ""),
    ("phbActs", '(it.kind==="payload")?"phb_get_btn":"phb_install"', '"phb_install"'),
    ("phbWhyNot", '  if(PHB.onConsole && it.kind==="payload" && !it.here && it.con && it.con.held===true) return phbHeldWhere(it);\n', ""),
    ("phbHeldWhere", "  return g?", "  return false?"),
    ("phbActSaid", "sendSize(r.bytes)", "(r.bytes/1e9).toFixed(1)+' GB'"),
    ("phbConsoleRun", '(it.asset?String(it.asset)+(String(it.ext||"")||".elf"):"")', '""'),
    ("phbLocalDrop", "(onCon===undefined)?PHB.onConsole:onCon", "PHB.onConsole"),
]
P_MISC = [
    ("toastNode", '(kind==="ok hold"||kind==="warn hold")', '(kind==="ok hold")'),
    ("", "                  error:1,refused:1,not_allowed:1,not_windows:1};", "                  refused:1};"),
    ("setMoveOf", "    if(s.from && /^(error|refused|not_allowed|not_windows)$/.test(String(s.why||\"\")))", "    if(false)"),
    ("", "      if(nc) fs+=(fs?\" - \":\"\")+tsub(nk,{n:nc});\n", ""),
    ("", "Number((r.args&&r.args.n)||r.not_cheat)||0", "0"),
    ("driveWords", "  if(!d || onTv()) return \"\";", "  if(!d) return \"\";"),
    ("driveWords", '.replace(/\\s*\\(\\s*\\)/,"")', ""),
    ("whereIs", '    return pc+(dw?" \\u00b7 "+dw:"");', "    return pc;"),
    ("drawerRow", "  var dw=driveWords(item); if(dw)sub.push(dw);\n  if(item.file)sub.push(item.file);\n", "  if(item.file)sub.push(item.file);\n  var dw=driveWords(item); if(dw)sub.push(dw);\n"),
    ("drawerRow", """ data-tip="'+esc(sub)+'">""", """>"""),
    ("copyDrives", "    if(w && out.indexOf(w)<0) out.push(w);\n", ""),
    ("copyDrives", "  if(onTv()) return out;\n", ""),
    ("cmOpenPanel", '    if(p && p.style.display!=="none"){ cmScrollTo(p); GPL.scroll=null; return; }\n', ""),
    ("cmOpenPanel", "  GPL.scroll=mods?{g:g,until:Date.now()+4000}:null;\n", "  GPL.scroll=null;\n"),
]


if __name__ == "__main__":
    sys.exit(main())
