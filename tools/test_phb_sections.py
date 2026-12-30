#!/usr/bin/env python3
"""The Payloads & Homebrews panel by section, the Games, a game's own payloads, and the PC's own files -
run, not read (4.0.0, CONTRACT F1-F7, B4, C3, C4.7).

The page's real functions, lifted out of web/index.html and run in node the way tools/test_phb_lanes.py
runs them (its fake DOM, clock and network), against:

  * tools/fixtures/sections_cases.json - which section a row is in, the strip of each console's tab, the one
    name key and the one sort, the library grid's order, the Games' groups - and the companion's own
    section_of / name_key over the same rows and the whole shipped catalogue, so the two lanes agree;
  * the library's Sort: Format and Sort: Size (4.0.4, lib_sorts_page) - the kind of file of every row the PC, a
    PS5 and a PS4 send, the card's chip, the game panel's Format pill, the grid's memo, and the sort remembered
    on this device; sorted by format the grid's byfmt, which draws every card's chip;
  * what the panel does: the section remembered per console on this device, one tile per item in a section
    and in All, Get more as a view of the panel, a file only its user has, the asks of a game's item, files of one's
    own chosen or dropped on the panel, and the Updates folder in the list of updates;
  * what a game's own panel shows and presses - one Run, which starts what that payload needs before it;
  * three sentences routed here: why a folder was not moved, the files that are not cheats, the drive a
    library file is on.

Each case is then run again with its fix taken out (one exact edit), and must go red.

    python tools/test_phb_sections.py              # every check
    python tools/test_phb_sections.py --audit-lib  # headless Chrome (4.0.4): Sort: Format on the library's real cards -
                                                   # every kind of file under every badge, 25 languages, phones, PCs, a
                                                   # PS5 and a PS4: no chip under its badge or cut short, the card as high
                                                   # sorted either way, the sort select no wider with Format than without;
                                                   # sorted by format every chip drawn with no cursor on its card, sorted
                                                   # by name not; the game panel's Format pill whole, with room to spare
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
                                                   # asked and answered by two taps at one place - and on every kind
                                                   # of screen the key a D-pad presses Get more with lands on the
                                                   # view's first tile, ringed, and Escape and Back bring it back - and on a
                                                   # phone's screen or in a PC's window that is narrow or low, whose scrollbar
                                                   # takes room, the header is the same in the main view, a short section of
                                                   # Get more and its All, Back in the first row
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
# REWRITTEN 4.0.4 (part C, CONTRACT C1-C2): visibleGames' return gives the Size and Format sorts their groups too; these two
#   edits are made on its new text.
# PERTURBED: visibleGames, its return as localeCompare -> "the library grid: library-by-name" (and every other grid case)
# PERTURBED: visibleGames, :state.sort==="platform"?function(g){ return g.platform; } -> "the library grid: library-by-platform"
# 4.0.4, Sort: Format, the size sort's tie-break and the sort remembered, over tools/fixtures/sections_cases.json lib_sorts_page:
# PERTURBED: visibleGames, LIB_FMT_RANK not read (libFmtKey(g)||"9"), or the format group not given -> "the library grid:
#   library-by-format-pc", "...-ps5", "...-ps4"
# PERTURBED: libFmtKey, g.format not lower-cased -> "the library grid: library-by-format-ps5" (a backup named in capitals, an .ffpkg
#   whose magic says FFPFS); an add-on alone not a package -> "...library-by-format-pc"; a row's own file not read -> "...-pc",
#   "...-ps4"; libFileExt not lower-casing -> "...-ps4"; the images not taken from the title's format -> "...-pc", "...-ps5";
#   what is installed not an app -> all three; the first file's format and the .fpkg name both ignored -> "...-pc"
# PERTURBED: visibleGames, the size group not given, or 4.0.3's b.size-a.size back; libSizeKey, the size itself -> "the library
#   grid: library-by-size"
# PERTURBED: buildCard, the chip never the format's word, always it, "Installed app" for an app, or g.platform again -> "Sort:
#   Format: sorted by format, a card's chip is its format's word...", "...and sorted by anything else, its platform"; the chip
#   and the badge each on their own again (no .ctop) -> "...and shares one row with its badge, which keeps the two apart"
# PERTURBED: openDrawer, 4.0.3's Format pill back -> "Sort: Format: the game panel's Format pill says the same word..."
# PERTURBED: libFmtWord, Folder or Installed app not in words -> the chip's and the pill's checks
# PERTURBED: gridSignature without libFmtKey -> "Sort: Format: sorted by format, the grid's memo changes when a title's kind of file
#   does"; with it for every sort -> "...and no other sort asks for it on every poll"
# PERTURBED: libSortOk without format -> "...the page starts with it", "a choice in the select is kept on this device...",
#   "what storage holds that the select does not offer is Name...", "the select offers Name, Size, Platform and Format..."
# PERTURBED: libSortLoad or libSortSave without its try -> the case crashes on storage that refuses; libSortSave storing what it
#   is handed -> "what storage holds that the select does not offer is Name - and is never stored"
# PERTURBED: page, $("#sort").value=state.sort; gone -> "...and the select shows it"; the select's change not checked, or not kept
#   -> "a choice in the select is kept on this device...", "...and a value the select does not offer is Name"; the state literal's
#   sort "name" again -> "the sort is what this device chose last: the page starts with it"; the Format option gone -> "the select
#   offers Name, Size, Platform and Format..."; #plat's All without ui_plat_all -> "the platform row's All is in the reader's language"
# PERTURBED: (the widths check itself) a language's Sort: Format longer than its longest sort, or missing -> "...and the check
#   notices one that is longer, or missing" (it counts characters: Hungarian's "Rendezés: formátum" is as long as
#   "Rendezés: platform" and 7px wider - --audit-lib measures, and the word is "típus")
# --audit-lib (4.0.4), each on a copy of web/ (--page), languages en, cs, hu, ja, ar:
# PERTURBED: the top row's chips placed by themselves again (.ctop's position:static gone) -> "--audit-lib: phone en 375x812 (sorted by
#   format): a chip is drawn under its badge" (76 lines; 4.0.3's page itself: 100 of 325 screens)
# PERTURBED: the chip gives way too (flex:0 1 auto), or at most 20% of the row -> "...: a chip is cut short"
# PERTURBED: the badge's margin gone -> "...: a chip is drawn under its badge" (0px apart)
# PERTURBED: hu Sort: Format back to "Rendezés: formátum" -> "--audit-lib: phone hu 375x812: the sort select is 7.0px wider with
#   Format than without it" (13 lines, every screen)
# PERTURBED: the top row in the card's flow and the chip let wrap -> "--audit-lib: phone vi 375x812: sorted by format a card is
#   another height, or its chips are elsewhere"
# 4.0.4, THE KINDS FROM THE PAGE ITSELF, EVERY CHIP DRAWN SORTED BY FORMAT, THE FORMAT PILL WHOLE:
# PERTURBED: libFmtKey, what is installed called a package -> "Sort: Format: ...over every kind of file and none, as the page's own
#   libFmtKey tells them" (it read the fixture's own lists before, and stayed green under this edit)
# PERTURBED: libFmtGrid, byfmt never set, or never taken off -> "Sort: Format: sorted by format the grid carries byfmt (once), and
#   sorted by anything else it does not"; the #grid.byfmt rule gone -> "...and the style sheet draws every card's chip while it does,
#   in a rule of its own"; renderGrid, libFmtGrid(grid) gone -> "...and renderGrid sets it on every call, before its memo can return"
# PERTURBED: (--audit-lib) 08dfaf0's page -> "ps5 en 1280x720 (sorted by format): 0 of 40 chips drawn - every card says its format"
#   (both consoles, every size), and "ps5 ru 1280x720: the game panel's Format pill cuts 'Установленное приложение' short, or fills
#   more than three quarters of its box (159px of 145.5px)" (39 lines in en, ru, el, ja)
# PERTURBED: (--audit-lib) the Format pill's wide class gone, Russian's shorter word kept -> "...: the game panel's Format pill cuts
#   'Εγκατεστημένη εφαρμογή' short, or fills more than three quarters of its box (144px of 145.5px)" (26 lines, el and ja)
# PERTURBED: (--audit-lib) byfmt put on the grid for every sort -> "ps5 en 1280x720 (sorted by name): 40 of 40 chips drawn with no
#   cursor or focus on their card" (both consoles, every size)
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
# PERTURBED: phbGameShort, out.push(tsub("phb_game_menu",{menu:String(g.menu)})); -> "the buttons that open its menu are said to be that, on its game's one line"
# PERTURBED: phbTileLine, var again=!!(up && up.why==="republished"); -> "the same version published again is said in words, and its number is not there twice"
# PERTURBED: phbTileLine, } else if(again){ say("phb_upd_republished"); -> "the same version published again is said in words, and its number is not there twice"
# PERTURBED: phbTileLine, else if(again && !out.sub) say("phb_upd_republished"); -> "the same version published again is said in words, and its number is not there twice"
# PERTURBED: phbActs, if(it.local_only && !it.here && !(it.con && it.con.held=== -> "...a press says the same and asks nobody"
# REWRITTEN 4.0.3: the tip of a game's item said when to send it, what not to send it with and its settings file (but not on a television);
#   the press asks the first two, and a place is in no tip. Its version, model and menu are one line of it (phbGameShort).
# PERTURBED: phbTileTip, if(g) tip.push(g); gone; phbGameShort, its facts joined as lines of their own, its settings file or when to send it back
#   -> "...and its tip what it is, the one thing to know and the version it is made for - never when to send it, what not to send it with or its settings file"
# REWRITTEN 4.0.3: that check forbade the words "Send it before" anywhere in the tip, and VI-Patch's own `must` says "Send it
#   before the game starts..." - it reads whole parts now: the last are exactly blurb, must and the game's line; no part ahead of them is
#   the app's own when-to-send sentence or starts as its not-together-with one.
# PERTURBED: phbTileTip, when to send it, or what not to send it with, unshifted as a part of its own ahead of what it is -> the same check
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
# 4.0.3, "the tooltips' words" - every catalogue entry on both consoles and one made here for each way a tip's parts are found:
# PERTURBED: phbTileTip, the note, the firmware prose, the project, the file, the whole need or the jailbreak sentence beside a must back in it
#   -> "...never the catalogue's note, its firmware prose, its project or its file - on a tile or in Get more" / "a tile's tooltip is what it is, the one thing to know..."
# PERTURBED: phbTipMust without its must, its requires, its jailbreak sentence, its 90 characters, its place or its port test (the word, or
#   a port after a colon, zz-colon), or a need of any kind
#   -> "...the one thing to know: its must; else what Run starts first, the jailbreak layer's sentence, or a short need..."
# PERTURBED: phbPaintGet, what it emulates spliced in again -> "Get more's tooltip is the same words with the press - what it emulates is its own line, not said again"
# PERTURBED: phbPaintTile, prov=L.tip; phbTileLine, the v- not taken off, mixed for any two copies; a line a copy; "Through {pc}" back
#   -> "where each copy is: nothing while every copy is one version however it is written ('v0.6', '0.6'), one line where they differ..."
# PERTURBED: phbOpenGame, _panelSwap=mine; -> "a game opened from its heading costs no Back press more"
# PERTURBED: phbOpenGame, _panelSwap=mine; -> "...and takes over no entry but the panel's own"
# PERTURBED: phbOpenGame, finally{ _panelSwap=false; } -> "...once"
# PERTURBED: pushPanel, if(_panelSwap) history.replaceState({pms:name},""); else -> "a game opened from its heading costs no Back press more"
# REWRITTEN 4.0.1: Get more is a view of the panel, and files of one's own are chosen or dropped anywhere on it.
# PERTURBED: phbFill, the list of what is there drawn in Get more too -> "the same two columns, of what a press would fetch..."
# PERTURBED: phbFill, var want=(get?"get:":"")+ -> "...and a section with the same tiles in both is drawn anew in each"
# PERTURBED: phbFill, get?"phb_get_none":"phb_empty" -> "an empty list says so"
# PERTURBED: phbGetList, if(!phbHasUpstream(i) || i.ours) return false; -> "the badge counts what is not there yet, and the panel shows its own tiles"
# PERTURBED: phbGetList, kind?all.filter(...):all -> "the same two columns, of what a press would fetch: no file nobody publishes, and not this app itself"
# PERTURBED: phbGetsPaint, !phbGot(i) && / && !i.source_only -> "the badge counts what is not there yet, and the panel shows its own tiles"
# PERTURBED: phbGetsPaint, the button's aria-pressed, the title's words -> "...the button is lit, the title says which list it is, and the badge keeps its number"
# PERTURBED: phbGetOpen, if(!!v===!!PHB.getv) return; -> "a press shows it in the panel, as a page of it, and asks no server for anything"
# PERTURBED: phbGetShow, PHB.choice=""; / if(sh) sh.scrollTop=0; -> "a press shows it in the panel, as a page of it, and asks no server for anything"
# PERTURBED: phbFillGames, && !PHB.getv -> "Games by game, whose headings lead nowhere else from here"
# PERTURBED: phbSecList / phbSecItems, if(!PHB.getv) -> "the strip counts what can be got, and each section holds exactly that"
# PERTURBED: phbGetTile, it.source_only?"a":"button" -> "a project that publishes no build is a way to its page, and no button"
# PERTURBED: phbPaintGet, (got && !h)?phbTileLine(it):null -> "one that is there says so in the console's own words, with its version"
# PERTURBED: phbPaintGet, the version after the console's word -> "...the version first, so a long word never cuts it off"
# PERTURBED: phbPaintGet, it.game?phbGameLine(it):String(it.emulates||it.blurb||"") -> "...what it emulates, else what it is"
# PERTURBED: phbPaintGet, h?String(h.txt||""): -> "...how far it is stands on the tile"
# PERTURBED: phbPaintGet, (h&&h.arm?" arm":"") / var busy=!!(h && !h.arm) -> "one that is there is asked about once, on the tile"
# PERTURBED: phbHoldPaint, phbGetHold(); / phbGetHold, m[k].getAttribute("data-get") -> "...how far it is stands on the tile"
# PERTURBED: phbRepaintBusy, if(PHB.getv) phbPaintGet(m[k],x); else -> "what its own tile is at is said here too, in this tile's look"
# PERTURBED: phbGetOpen, pushPanel("phbget"); -> "a second press of Get more is the main view again, and leaves no entry behind"
# PERTURBED: closeTopPanel, phbGetShow(false); / _focusBack("phbget"); / its PHB.closeAll -> "...so are Back and Escape", "...and a D-pad is on Get more again", "Close, or a press beside the panel, leaves the panel from there"
# PERTURBED: phbClose, PHB.closeAll=!!PHB.getv; -> "...and is one step from the main view"
# PERTURBED: phbCanDrop, each of its three tests; phbLoad, PHB.canDrop=(r.can_drop===true); -> "the button is there where a PC takes files - not from an older one, on a console's own page or on a television"
# PERTURBED: phbDropPut, its X-PMS-Request, encodeURIComponent(x.p), q.send(x.f) -> "a raw marked POST to the PC, the file itself its body"
# PERTURBED: phbDropPut, its stall clock -> "...one that stands still for a minute and a half is one"
# PERTURBED: phbDropSend, say(sent+b); / Math.min(100,...) -> "...the button says how far all of it is, and no more than that"
# PERTURBED: phbDropSend, n++ -> "...then the PC is told that this is all, for which console"
# PERTURBED: phbDropSend, a file that is refused ends everything -> "a file that is refused is said, and the others go on"; a folder's goes on -> "...but a folder without one of its files goes nowhere"
# PERTURBED: phbDropSend, every outcome "ok" -> "...and each thing in it is said in one line, in words"; phbAfter(); -> "...and the panel looks again"
# PERTURBED: phbDropText, .replace(/ {2,}/g," ") -> "...and each thing in it is said in one line, in words"
# PERTURBED: phbDropAdd, (PHB.dropP||Promise.resolve()) -> "files that come meanwhile wait for their turn"; (e && e.why)?e:null -> "...no raw words"
# PERTURBED: phbDropAdd, PHB.base read late -> "the console is the one that was shown when it was dropped"
# PERTURBED: phbDropRead, readEntries read once -> "a folder is read to its end"; PHB_DROP_MAX -> "a folder of more files than anything to update has is not sent at all"
# PERTURBED: phbDrag, if(!PHB.open) / if(!has) / e.preventDefault() / relatedTarget / the Updates list -> "with the panel closed the page's own drags are left alone", "a plain text that is dragged is nothing to it", "beside the panel a drop does nothing, and does not open the file in the page's place", "...over the Updates list too"
# REWRITTEN 4.0.1: "a text or a link that is dragged is nothing to it" - a link let through was opened by the browser in the app's place.
# PERTURBED: phbDrag, the link refused (its preventDefault, dropEffect "none", text/uri-list read, dragleave left alone) -> "a link dragged while the panel is open is refused, and never opened in the app's place"; every non-file drag refused -> "a plain text that is dragged is nothing to it"
# PERTURBED: phbDropSend, phbDropWorking(x.p) / PHB_DROP_WORKING, one ending or the ~$ start taken out / every part of the path -> "an unfinished download or a backup is left out before anything goes, said once, with what it was left out of"
# PERTURBED: phbDropSend, a part the PC skipped counted as sent (n++) or left unsaid -> "...and one the PC leaves out itself is not one of the files it is told of"
# PERTURBED: phbDropSend, the drop's own names (files.tops, phbDropRead's out.tops) / the none note -> "a folder that holds nothing says so, by its name - also beside other files"
# PERTURBED: phbDropSend, phbDropNamed(r,first) / phbDropNamed, a.file===en, the message's words -> "a refusal of the whole drop names what was dropped, not in the PC's English"
# PERTURBED: phbDropSend, the none note given to what was all left out (&& !left[k]) -> "...and one alone is said once, not again as an error; a folder beside it that holds nothing still is"
# PERTURBED: phbDropSend, PHB.dropRows[...] / phbUpsNewer, if(mine[k]) / delete mine[k] (made {}) / phbUpsTake, phbUpsNewer(PHB.ups) -> "what a drop started is no news", "...and once it is gone, the same thing again is"
# REWRITTEN 4.0.1: phbUpsNewer left the Updates folder's rows out of the count while a drop's answer was coming (busy && u.local) - the
#   lower count was kept, and the first check after the drop called the rows that had been there all along news again.
# PERTURBED: phbUpsTake, the drop's hold that keeps a check meanwhile from being news / && !force -> "...nor while its answer is still coming",
#   "...nor, after it, a file that lay in the Updates folder before - whether the drop started nothing or an update", "...and a check somebody asks for meanwhile says what it found"
# PERTURBED: phbDropSend, phbDropFollow(base,x) taken out, or for Get's rows alone -> "a drop whose row changes nothing on the console says why, in the reader's words, once",
#   "...and one whose delivery failed says so, as an error"; phbDropFollow, e[0]!==was -> "...and what the drop said already is not said again"; a skipped row
#   said as an error, a failed one as a warning -> the first two; end.skip?end.said:"" -> "one that ends well, or waits for the console, says nothing more"; f[j] ->
#   "two things of one drop in one row: followed once, said once"; delete f[j] -> "a row of the same name after it is a new row, and followed";
#   (jr && phbKeySaid(jr)) -> "...in the reader's words where the row names its sentence"
# PERTURBED: phbDropSend, the refused one of PHB_DROP_WARN said as an error / PHB_DROP_WARN emptied -> "a drop the PC did not press because the shop there is too old is a warning in those words, with nothing to follow"
# PERTURBED: phb_drop_kept, its English of 4.0.1 back -> "...one line each..., of this console and of none" (FOLDER); a language's wording of 4.0.1 back -> "phb_drop_kept reads right for any number, in every language"
# REWRITTEN 4.0.1: the FOLDER note of a kept file read "{n} files in it were not used" - "1 files" on the first test; it is one wording for any number now.
# PERTURBED: (--audit) the sheet's gutter not kept (scrollbar-gutter:stable taken out) -> "narrow en 390x844 (narrow): the header, or a control in it, moves when Get more's All fills the sheet",
#   and the same at de 740x900 and on every PC's window of the audit;
#   the header of 4.0.1's first test back (Back order 1, the title's basis auto) -> the same, "...Back is not in the first row, beside Close", "...the header takes 3 rows";
#   the title's basis auto alone -> the same three
# PERTURBED: (--audit) the gutter kept on a phone's screen alone (html.pmob, as at 4.0.1's second test) -> "narrow en 700x900 (narrow): the header, or a control
#   in it, moves when Get more's All fills the sheet", the same at de 740x900, en 1000x800 and en 1280x600; kept up to 760px alone -> the same at en 1000x800
#   and en 1280x600; kept below 1280 wide alone -> the same at en 1280x600
# REWRITTEN 4.0.1: the gutter was kept on a phone's screen alone, and a PC's window 641 to 1279 wide, or lower than 720, still moved Close and Updates
#   by the scrollbar's 10px between a short section and All - in German at 740 the header went from two rows to one and back, and the panel with it.
# PERTURBED: phbGetOpen, phbFocusOn(phbGetFirst()); / phbGetFirst, the payloads' column first -> "Get more: a D-pad lands on its first tile"; (--audit) the same -> "...(focus): a D-pad does not land on the first tile of Get more"
# PERTURBED: phbGetOpen, if(!_openers.phbget) _openers.phbget=... -> "...and is back on Get more where a click gave the button no focus"
# PERTURBED: phbDropOver, its timer -> "...and a drag nothing is heard of any more is over"
# PERTURBED: phbUpMarks, (u.local? -> "a row out of the Updates folder is an ordinary one, with a small mark that names the file in its tooltip"
# PERTURBED: phbUpsPaint, u.fresh -> "one the console does not have yet is new, and is downloaded"; phbUpOne, u.fresh?"/api/payloads/get" -> "...by the press of Get more"
# PERTURBED: phbUpsTake, PHB.drops=...; phbUpsPaint, notes.slice(0,4), phbOnTab(d), the name before the sentence -> "what lies there and gave no row is one line each under them", "...at most four, and how many more"
# PERTURBED: phbUpsPaint, !notes.length && PHB.updDir && phbCanDrop() -> "with nothing at all it says where else an update may come from - on a PC alone"
# PERTURBED: phbLoad, if(dnew) phbCheckSoon(false); -> "a change in the folder asks for the list again, also when no tile moved"; phbCheck in its place -> "...once, with a check that comes anyway"
# PERTURBED: phbUpsNotChecked / phbLaneReset, PHB.drops=[]; -> "what was said of one PC's folder goes with it"
# PERTURBED: phbUpsPaint, a note's words not escaped; phbUpMarks, the file's name not escaped -> "the Updates folder: a file's name, the PC's words and the folder's own place make none"
# PERTURBED: (--audit) the files' button beside Get more on a phone (order 3) -> "phone en 390x844 (phone): Get more is not one column..." / three rows of header
# PERTURBED: (--audit) #phb .phbtile.get.conf .em shown -> "...(files): a tile of Get more that asks or works is taller than it was"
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
# REWRITTEN 4.0.3: a game row had the whole tile's tip, which stood over the row's own Run; it is what it is and the one thing to know.
# PERTURBED: gameRowPaint, its tip without the must, without the blurb, or the tile's whole tip again -> "...and the row's tooltip is what it is and its one thing to know - the row says the rest"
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
# PERTURBED: phbPaintTile, if(hw && prov.indexOf(hw)<0) tip.unshift(hw); -> "...never one of two projects that share a name: that one is downloaded, or its tile says where it is"
# PERTURBED: phbPaintTile, prov.indexOf(hw)<0 -> "a tooltip says once where a payload is - alone, or in the one line of where each copy is"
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
# 4.0.2, --audit on a copy of the page (--page), each red on its own new check:
# PERTURBED: the tabs' row cut at 96px (#phb .phbhead > .seg{max-width:96px;overflow:hidden}) -> "--audit: ps5 en 1920x1080 (tabs): two consoles of a platform - the header is not one row with a tab each, whole, ...", and "narrow ... (narrow): two consoles of a platform: not a tab each, whole, ..." on all twelve narrow screens
# PERTURBED: the one-line rule of a firmware's sentence taken out (#phb .phbtile .m.one) -> "--audit: ps5 en 1920x1080 (fw): a console on firmware 14.42 - the panel is taller than on 13.60 ...", "... not said yet ..."
# (the tree before these 4.0.2 rules itself already fails 24 checks on 1280x720 - its 49-tile tab is 24px over a
#  720-line screen since the two identity-only entries joined audit_items; this tree fails exactly those, and no other)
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
# 4.0.3, --audit on a copy of the page (--page):
# PERTURBED: phbFill without its phbFwHidden pass -> "--audit: ... (fw): a console on firmware 14.42 that holds none of it - the tiles do
#   not fall by exactly what that firmware is known not to take, ..." (49 tiles, 9 hidden) and the same on 13.60, on every screen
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
# (4.0.3) VI-Patch's tile tip: what it is, its one thing to know - the catalogue's `must`; its `needs` names a port, so nothing
# stands in for a `must` it has not - and its game's one line. Its last parts, each whole: the catalogue's own words may say what
# the app's own sentences said ("Send it before the game starts..."), so the check names the parts, not words inside them.
VI_PARTS = [x for x in (CUR["payloads"]["vi-patch"].get("blurb", ""), CUR["payloads"]["vi-patch"].get("must", ""),
                        "Made for 01.002.001, 01.002.002") if x]
# ...and ps5-mvfg's one thing to know in a game's own panel: the catalogue's, or one given here where it has none yet
MVFG_MUST = CUR["payloads"]["ps5-mvfg"].get("must") or "Needs your own Lossless.dll beside it, or it does nothing."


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
/* (4.0.4, C1-C2) the sorts only the page has: by format each row's kind of file with its name, by size the names */
OUT.libp=FX.lib_sorts_page.map(function(s){
  state.games=s["in"]; state.sort=s.by; state.filter="all"; state.plat="all"; state.search="";
  return visibleGames().map(function(g){ return s.by==="format"?[libFmtKey(g),g.name]:g.name; });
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
    for s, g in zip(fx["lib_sorts_page"], o["libp"]):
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
# SORT: FORMAT ON THE CARDS AND IN THE GAME'S PANEL; THE SORT REMEMBERED (4.0.4, CONTRACT C1-C2)
# =================================================================================================
# The rows are the fixture's lib_sorts_page documents - each server's own, row for row. buildCard draws the chip; the
# game panel's Format pill is its own line of openDrawer, run as it stands in the page (pillOf); the state literal
# (pageState) and the select's two lines (its value at start, its change) are the page's own text too.
LIBFMT = r"""
state.installed=new Set(); state.running=""; state.consoles=[]; state.filter="all"; state.plat="all"; state.search="";
state.onConsole=false;
/* what the page started with: storage said "platform" (see LIBFMT_PRE) */
OUT.boot={sel:DOM["#sort"].value, literal:pageState().sort};
LS={}; OUT.boot.empty=pageState().sort;
LS={"pms.lib.sort":"format"}; OUT.boot.fmt=pageState().sort;
/* ---- the cards: sorted by format the chip is the format's word; an app, or nothing known, keeps the platform ---- */
function chipOf(g){ var m=/<span class="plat">([^<]*)<\/span>/.exec(buildCard(g).innerHTML); return m?m[1]:null; }
OUT.cards=FX.lib_sorts_page.filter(function(s){ return s.by==="format"; }).map(function(s){
  var o={};
  state.sort="format"; o.fmt=s["in"].map(chipOf);
  state.sort="name"; o.name=s["in"].map(chipOf);
  state.sort="size"; o.size=s["in"].map(chipOf);
  o.pill=s["in"].map(pillOf);
  /* the chip and its badge (an add-on alone has none) share one row, which keeps them apart (--audit-lib measures it) */
  state.sort="format";
  o.row=s["in"].map(function(g){ return /<span class="ctop"><span class="plat">[^<]*<\/span>(<span class="badge[^"]*"[^>]*>[^<]*<\/span>)?<\/span>/.test(buildCard(g).innerHTML); });
  /* (4.0.4) the kind of file of each row as the page's own libFmtKey says it - not as the fixture expects */
  o.key=s["in"].map(libFmtKey);
  return o;
});
/* ---- (4.0.4) sorted by format the grid carries byfmt, which draws every card's chip; any other sort not ---- */
var GRID=new FakeEl("div","grid"), byfmt=[];
["format","format","name","size","platform","format"].forEach(function(s){ state.sort=s; libFmtGrid(GRID); byfmt.push(GRID.className); });
OUT.byfmt=byfmt; OUT.cssf=CSSF;
/* ---- the grid's memo sees a title's kind of file change while sorted by it - and no other sort pays for asking ---- */
var keyOf=libFmtKey, KN=0; libFmtKey=function(g){ KN++; return keyOf(g); };
state.sort="format";
var one=[{title_id:"PPSA05001",name:"Changes",platform:"PS5",lane:"install",
          base:[{install_key:"k",file:"Changes.pkg",kind:"base",format:"pkg"}],updates:[],dlc:[]}];
var s1=gridSignature(one), s1b=gridSignature(one);
one[0].format="folder"; one[0].lane="mount";
one[0].base=[{install_key:"k",file:"Changes [PPSA05001]",kind:"backup",format:"folder",is_dir:true}];
OUT.sig={same:s1===s1b, moved:s1!==gridSignature(one), asked:KN};
KN=0; ["name","size","platform"].forEach(function(s){ state.sort=s; gridSignature(FX.lib_sorts_page[0]["in"]); });
OUT.sig.others=KN; libFmtKey=keyOf;
/* ---- the select: a choice is kept on this device, and only what the select offers ---- */
var sel=DOM["#sort"]; LS={}; RG=0;
sel.value="format"; sel.onchange.call(sel); OUT.pick={state:state.sort, ls:LS["pms.lib.sort"], painted:RG};
sel.value="nonsense"; sel.onchange.call(sel); OUT.pickBad={state:state.sort, ls:LS["pms.lib.sort"]};
OUT.load=["name","size","platform","format","","bogus","constructor","__proto__","toString","Format"," name","name "].map(function(v){
  LS={"pms.lib.sort":v}; return [v,libSortLoad()]; });
LS={}; libSortSave("evil"); OUT.savedBad=LS["pms.lib.sort"];
var g0=localStorage.getItem, s0=localStorage.setItem;
localStorage.getItem=function(){ throw new Error("blocked"); }; localStorage.setItem=function(){ throw new Error("blocked"); };
OUT.blocked={load:libSortLoad(), state:pageState().sort}; libSortSave("size"); OUT.blocked.saved=true;
localStorage.getItem=g0; localStorage.setItem=s0;
/* the select offers exactly what is kept; the platform row's All is translated */
OUT.opts=HTMLF.opts.map(function(o){ return [o.v, libSortOk(o.v), o.k, t(o.k)]; });
OUT.platAll=HTMLF.platAll;
"""
LIBFMT_PRE = (
    'LS["pms.lib.sort"]="platform"; state.sort=libSortLoad();\n'
    'DOM["#sort"]=new FakeEl("select","sort"); var RG=0; function renderGrid(){ RG++; }\n'
    "function hasArt(){ return false; } function coverBody(){ return \"\"; } function coverStyle(){ return \"\"; }\n"
    "function initials(){ return \"\"; } function ico(){ return \"\"; } function whereIs(){ return \"\"; }\n"
    "function isBackupTitle(){ return false; } function gridStateOf(){ return 'inst'; } function isRemovable(){ return false; }\n")
LIBFMT_FNS = ["buildCard", "gridSignature", "libFmtKey", "libFileExt", "libFmtWord", "libSortOk", "libSortLoad",
              "libSortSave", "updOnly", "libFmtGrid"]


def libfmt_css(page):
    """(4.0.4) What the style sheet and renderGrid say of byfmt, as the page has them: the rule that draws
    every card's chip while the grid carries it (a rule of its own - one selector a browser does not know drops a whole
    list), and renderGrid calling libFmtGrid ahead of its memo's return (the class is about the sort, not the titles)."""
    css = re.sub(r"/\*.*?\*/", "", "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", page.html, re.S)), flags=re.S)
    rg = page.fn("renderGrid")
    at, memo = rg.find("\n  libFmtGrid(grid);\n"), rg.find("if(!force && sig===_gridSig) return;")
    return "var CSSF=%s;" % json.dumps({"rule": bool(re.search(r"(?m)^#grid\.byfmt \.cover \.plat\{opacity:1\}$", css)),
                                        "early": 0 <= at < memo})


def libfmt_pill(page):
    """The game panel's Format pill: its own statement in openDrawer, run per row with what it can read there."""
    m = re.search(r"\n[ \t]*(var fmtTxt=.*?;)\n", page.fn("openDrawer"), re.S)
    return ("function pillOf(g){ var baseItem0=(g.base&&g.base[0])||null, isMountG=false, _onHere=!!g.on_console;\n" +
            (m.group(1) if m else 'var fmtTxt="(openDrawer has no Format pill)";') + "\n  return fmtTxt; }")


def libfmt_state(page):
    """The page's own `var state = {...};`, built afresh on each call (it reads the sort from storage)."""
    return "function pageState(){\n" + (page.var("state") or "var state={};") + "\n  return state; }"


def libfmt_wiring(page):
    """The select's two lines at the top level: it shows the sort the page started with, and a change is kept."""
    a = re.search(r'(?m)^\$\("#sort"\)\.value=state\.sort;\n', page.js)
    b = re.search(r'(?m)^\$\("#sort"\)\.onchange=function\(\)\{[^\n]*\};\n', page.js)
    return (a.group(0) if a else "") + (b.group(0) if b else "")


def libfmt_html(page):
    """The select's options and the platform row's All, as the markup has them."""
    sel = re.search(r'<select class="sort" id="sort">(.*?)</select>', page.html, re.S)
    opts = re.findall(r'<option value="([^"]*)"[^>]*\bdata-i18n="([^"]*)"', sel.group(1)) if sel else []
    plat = re.search(r'<div class="seg" id="plat">(.*?)</div>', page.html, re.S)
    allb = re.search(r'<button data-p="all"[^>]*>', plat.group(1)) if plat else None
    return "var HTMLF=%s;" % json.dumps({"opts": [{"v": v, "k": k} for v, k in opts],
                                         "platAll": bool(allb) and 'data-i18n="ui_plat_all"' in allb.group(0)})


def libfmt_word(en, k):
    """C1's word for a kind of file: PKG and the images as written, Folder and Installed app in words, nothing for ""."""
    return en.get("lib_fmt_folder", "?") if k == "folder" else en.get("gp_format_installed_app", "?") if k == "app" else k.upper()


def judge_libfmt(o, fx, en):
    out = []
    cases = [c for c in fx["lib_sorts_page"] if c["by"] == "format"]
    seen = set()
    for c, got in zip(cases, o["cards"]):
        key = dict((n, k) for k, n in c["want"])
        # (4.0.4) what the page's own libFmtKey answered for these rows - this was the fixture's own list,
        # which held every kind whatever the code said
        seen |= set(got["key"])
        rows = c["in"]
        plat = [r.get("platform") for r in rows]
        chip = [libfmt_word(en, key[r["name"]]) if key[r["name"]] not in ("app", "") else r.get("platform") for r in rows]
        out.append((got["fmt"] == chip, "sorted by format, a card's chip is its format's word - an app's, or one nothing "
                    "names, its platform: %s" % c["id"], [(a, b) for a, b in zip(got["fmt"], chip) if a != b][:6]))
        out.append((got["name"] == plat and got["size"] == plat, "...and sorted by anything else, its platform: %s" % c["id"],
                    [(a, b) for a, b in zip(got["name"], plat) if a != b][:6]))
        out.append((all(got["row"]) and len(got["row"]) == len(rows), "...and shares one row with its badge, which keeps "
                    "the two apart: %s" % c["id"], [r["name"] for r, x in zip(rows, got["row"]) if not x][:6]))
        pill = [libfmt_word(en, key[r["name"]]) for r in rows]
        out.append((got["pill"] == pill, "the game panel's Format pill says the same word, in the reader's language - "
                    "never \"PS5 app\", and PKG for an .fpkg: %s" % c["id"],
                    [(r["name"], a, b) for r, a, b in zip(rows, got["pill"], pill) if a != b][:6]))
    out.append((seen == {"pkg", "ffpfsc", "ffpfs", "ffpkg", "exfat", "folder", "app", ""},
                "...over every kind of file and none, as the page's own libFmtKey tells them", sorted(seen)))
    # (4.0.4) sorted by format every card says its format: the grid carries byfmt, which draws every chip
    out.append((o.get("byfmt") == ["grid byfmt", "grid byfmt", "grid", "grid", "grid", "grid byfmt"],
                "sorted by format the grid carries byfmt (once), and sorted by anything else it does not", o.get("byfmt")))
    out.append(((o.get("cssf") or {}).get("rule") is True,
                "...and the style sheet draws every card's chip while it does, in a rule of its own "
                "(#grid.byfmt .cover .plat{opacity:1}; --audit-lib reads each chip's opacity)", o.get("cssf")))
    out.append(((o.get("cssf") or {}).get("early") is True,
                "...and renderGrid sets it on every call, before its memo can return", o.get("cssf")))
    out.append((o["sig"]["same"] and o["sig"]["moved"] and o["sig"]["asked"] == 3,
                "sorted by format, the grid's memo changes when a title's kind of file does", o["sig"]))
    out.append((o["sig"]["others"] == 0, "...and no other sort asks for it on every poll", o["sig"]))
    b = o["boot"]
    out.append((b.get("literal") == "platform" and b.get("empty") == "name" and b.get("fmt") == "format",
                "the sort is what this device chose last: the page starts with it", b))
    out.append((b.get("sel") == "platform", "...and the select shows it", b))
    out.append((o["pick"] == {"state": "format", "ls": "format", "painted": 1}, "a choice in the select is kept on this "
                "device, and the grid is drawn once", o["pick"]))
    out.append((o["pickBad"] == {"state": "name", "ls": "name"}, "...and a value the select does not offer is Name", o["pickBad"]))
    want_load = [[v, v if v in ("name", "size", "platform", "format") else "name"] for v, _g in o["load"]]
    out.append((o["load"] == want_load and len(o["load"]) == 12 and o["savedBad"] == "name",
                "what storage holds that the select does not offer is Name - and is never stored", (o["load"], o["savedBad"])))
    out.append((o["blocked"] == {"load": "name", "state": "name", "saved": True},
                "storage that refuses is Name, and no error", o["blocked"]))
    opts = o["opts"]
    out.append(([x[0] for x in opts] == ["name", "size", "platform", "format"]
                and all(x[1] == x[0] and x[2] == "sort_" + x[0] and x[3] == en.get(x[2]) and x[3] != x[2] for x in opts),
                "the select offers Name, Size, Platform and Format, each in words and each kept as it is", opts))
    out.append((o["platAll"] is True, "the platform row's All is in the reader's language (ui_plat_all)", o["platAll"]))
    return out


def sort_widths(lang_dir, en):
    """code -> (Sort: Format's length, the longest sort the select offered before it) - the select is as wide as its
    longest option, and on a phone the row it is in is one line."""
    out = {"en": (len(en.get("sort_format", "")), max(len(en.get(k, "")) for k in ("sort_name", "sort_size", "sort_platform")))}
    for f in sorted(os.listdir(lang_dir)):
        if f.endswith(".js"):
            src = io.open(os.path.join(lang_dir, f), encoding="utf-8").read()

            def val(k):
                m = re.search(r'(?m)^  %s:"((?:[^"\\\n]|\\.)*)"' % k, src)
                return json.loads('"' + m.group(1) + '"') if m else ""
            out[f[:-3]] = (len(val("sort_format")), max(len(val(k)) for k in ("sort_name", "sort_size", "sort_platform")))
    return out


def sort_too_wide(widths):
    return sorted("%s: %d > %d" % (c, a, b) for c, (a, b) in widths.items() if not a or a > b)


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


def judge_strip(o, fx, n_items, en):
    out = []
    for s, g in zip(fx["strips"], o["strips"]):
        out.append((g == s["want"], "the strip: %s" % s["id"], g))
    w = o["words"]
    out.append((bool(w) and w[0] == "All" and all(re.match(r".+ \d+$", x) for x in w[1:])
                and any(x.startswith("Jailbreak & loaders ") for x in w),
                "the strip's words: All without a count, every section with its own", w))
    allids = sorted(o["all"]["ids"])
    inall = sorted(i for s in o["secs"].values() for i in s["ids"] if i != "leonidaloader")
    # (4.0.3) VI-Patch's tip in parts: the lines of its state the tile cut short (none here), then exactly what it is, the one thing
    # to know and its game's one line - and none of the app's own sentences of when to send it or what not to send it with, as a
    # part of their own. Whole parts: its catalogue `must` says "Send it before the game starts..." in its own words.
    vt = str(o["game"]["tip"])
    vp = vt.split(" \u2014 ")
    vlead = vp[:-len(VI_PARTS)] if len(vp) > len(VI_PARTS) else []
    vown = (en["phb_game_when_before"], en["phb_game_when_running"])
    vnot = en["phb_game_conflicts"].split("{")[0]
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
        # REWRITTEN 4.0.3: a line of its own in a tip of ten; one line of its game's facts now, after what it is
        ("Made for 01.002.001 \u00b7 Its menu: R3 + Right" in o["menu"], "the buttons that open its menu are said to be that, on its game's one line",
         o["menu"]),
        (o["rep"] == ["Not running", "v1.2", "", "Re-published under the same version"] and o["repPend"].startswith("Running the old copy")
         and o["newer"] == ["Not running", "v1.2", "v1.3", None] and o["repOld"][2:] == ["", "Re-published under the same version"],
         "the same version published again is said in words, and its number is not there twice", (o["rep"], o["repPend"], o["newer"], o["repOld"])),
        (o["game"].get("em") == "GTA 6 · FPS, fix, graphics, mod", "a game's tile says which game and what it does", o["game"].get("em")),
        # REWRITTEN 4.0.3: its tip said the version, when to send it, what not to send it with and its settings file, each a line of
        # its own beside the catalogue's whole note. When and what-not are asked by the press; a file's place is no tip's business.
        (vp[-len(VI_PARTS):] == VI_PARTS and all(vp) and "/data/" not in vt
         and not any(p in vown or p.startswith(vnot) for p in vlead),
         "...and its tip what it is, the one thing to know and the version it is made for - never when to send it, what not to send "
         "it with or its settings file", o["game"]["tip"]),
        (o["game"]["tvTip"] == o["game"]["tip"], "...the same on a television (R10: there is no place in it to take out)", o["game"]["tvTip"]),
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
        # (4.0.3: seven - FGNG and Leonida Enhanced Edition are GTA VI's too)
        ([x[1] for x in k] == ["phbgh", "phbgrid", "phbgh", "phbgrid"] and k[1][3] == 1 and k[3][3] == 7,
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
# GET MORE, A VIEW OF THE PANEL
# =================================================================================================
GETS = r"""
function box(){ return new FakeEl("div",""); }
["#phbSecs","#phbAll","#phbSecBox","#phbPay","#phbHb","#phbGetN","#phbGetdrop","#phbGetHead","#phbTitle","#phb .sheet","#phbUps"].forEach(function(k){ DOM[k]=box(); });
function tiles(b){ var out=[]; (function w(n){ (n.children||[]).forEach(function(c){ if(c.classList&&c.classList.contains("phbtile")) out.push(c); else w(c); }); })(b); return out; }
function gets(k){ return tiles(DOM[k]).map(function(b){ return String(b.getAttribute("data-get")||"").split("|")[0]; }); }
function names(k){ return tiles(DOM[k]).map(function(b){ return b.querySelector(".n").textContent; }); }
function strip(){ return DOM["#phbSecs"].children.map(function(b){ return b.textContent; }); }
function tile1(id){ var hit=null; ["#phbPay","#phbHb","#phbSecBox"].forEach(function(k){ tiles(DOM[k]).forEach(function(b){ if(!hit && String(b.getAttribute("data-get")||"").indexOf(id+"|")===0) hit=b; }); }); return hit; }
function said(b){ return {cls:b.className, n:b.querySelector(".n").textContent, m:b.querySelector(".m").textContent, em:b.querySelector(".em").textContent, ic:b.querySelector(".ic").getAttribute("aria-label"),
  svg:b.querySelector(".ic").innerHTML, tag:b.tagName, aria:b.getAttribute("aria-disabled"), tip:b.getAttribute("data-tip"), href:b.getAttribute("href"), press:!!b.onclick}; }
/* the panel's stack: a page of it, and the way back */
var PUSH=[], DIS=0; pushPanel=function(n){ PUSH.push(n); }; dismissPanel=function(){ DIS++; phbGetShow(false); };
PHB.items=ITEMS; PHB.platform="PS5"; PHB.console="ps5"; PHB.secs={PS5:"all"}; state.games=[LIB]; PHB.open=true; API=PC; PHB.base=PC;
phbPaint();
OUT.main={n:DOM["#phbGetN"].textContent, has:DOM["#phbGetdrop"].className, strip:strip(), ids:gets("#phbPay").filter(function(x){ return !!x; }).length, title:DOM["#phbTitle"].textContent, on:DOM["#phbGetHead"].getAttribute("aria-pressed")};
var n0=tiles(DOM["#phbPay"]).length, f0=FETCHES.length;
globalThis.document={activeElement:null,body:{}}; FakeEl.prototype.focus=function(){ document.activeElement=this; }; var HEAD=DOM["#phbGetHead"]; globalThis._openers={};
globalThis._focusInto=function(n,s){ var o=document.activeElement; if(o) _openers[n]=o; if($(s)) $(s).focus(); };
PHB.choice="x|y"; DOM["#phb .sheet"].scrollTop=77; phbGetOpen(true); phbGetOpen(true);
OUT.focus=[document.activeElement===tiles(DOM["#phbPay"])[0], !!document.activeElement && String(document.activeElement.getAttribute("data-get")||"").length>0, _openers.phbget===HEAD];
OUT.opened={push:PUSH.slice(), fetched:FETCHES.length-f0, choice:PHB.choice, top:DOM["#phb .sheet"].scrollTop, title:DOM["#phbTitle"].textContent, on:DOM["#phbGetHead"].getAttribute("aria-pressed"),
            n:DOM["#phbGetN"].textContent, sheet:DOM["#phb .sheet"].className, all:DOM["#phbAll"].hidden, one:DOM["#phbSecBox"].hidden};
OUT.all={pay:gets("#phbPay"), hb:gets("#phbHb"), payN:names("#phbPay"), strip:strip()};
/* what each kind of tile says */
OUT.fresh=said(tile1(FRESH)); OUT.emu=said(tile1(EMU)); OUT.there=said(tile1(THERE)); OUT.plain=said(tile1("ftpsrv")); OUT.page=said(tile1("byepervisor-reborn"));
/* the sections: the strip counts what is under it, Games by game without a way out of the view */
OUT.secs={}; phbSecList().slice(1).forEach(function(x){ phbSecPick(x.k); OUT.secs[x.k]={n:x.n, ids:gets("#phbSecBox")}; });
phbSecPick("games"); OUT.heads=DOM["#phbSecBox"].children.filter(function(c){ return c.className==="phbgh"; }).map(function(c){ return [c.tagName,c.textContent,!!c.onclick]; });
/* the same badge in every section, and a repaint keeps the tiles that are there */
phbSecPick("mounts"); OUT.badge=DOM["#phbGetN"].textContent; var t0=tiles(DOM["#phbSecBox"])[0]; phbPaint(); OUT.kept=tiles(DOM["#phbSecBox"])[0]===t0;
/* back: the tiles of the main view, in the section that was shown */
phbGetOpen(false); phbGetOpen(false);
OUT.back={dis:DIS, sec:phbSecNow(), get:gets("#phbSecBox").filter(function(x){ return !!x; }).length, ids:tiles(DOM["#phbSecBox"]).map(function(b){ return String(b.getAttribute("data-id")).split("|")[0]; }), title:DOM["#phbTitle"].textContent,
          on:DOM["#phbGetHead"].getAttribute("aria-pressed"), sheet:DOM["#phb .sheet"].className};
phbSecPick("all"); OUT.back.n=tiles(DOM["#phbPay"]).length===n0;
/* a section nothing can be got in is All here, and itself again in the main view */
PHB.items=ITEMS.filter(function(i){ return phbSectionOf(i)!=="os" || i.ours; }).concat([{id:"own-os",title:"Own",kind:"payload",platform:"PS5",section:"os",have:true,here:true,path:"x",con:ITEMS[0].con}]);
phbPaint(); phbSecPick("os"); phbGetOpen(true); OUT.gone=[phbSecNow()]; phbGetOpen(false); OUT.gone.push(phbSecNow()); PHB.items=ITEMS; phbSecPick("all");
/* a section whose tiles are the same ones in both views is drawn anew in each */
PHB.items=ITEMS.filter(function(i){ return i.id===THERE; }); phbSecPick(phbSectionOf(PHB.items[0])); OUT.same=[gets("#phbSecBox")]; phbGetOpen(true); OUT.same.push(gets("#phbSecBox")); phbGetOpen(false); OUT.same.push(gets("#phbSecBox")); PHB.items=ITEMS; phbSecPick("all");
/* nothing at all for this console */
phbGetOpen(true); PHB.items=[]; phbPaint(); OUT.none=DOM["#phbPay"].innerHTML; PHB.items=ITEMS; phbPaint();
/* ---- a press ---- */
var POSTS=[], JOB={ok:true,state:"downloading",pct:35,done:35,total:100};
NET=function(u,o){ var p=pathOf(u);
  if(o.method==="POST"){ POSTS.push([p,JSON.parse(o.body)]); return {ok:true,job_id:"job-9",lane:"fetch"}; }
  if(p.indexOf("/api/download/status")===0){ JOB.job_id="job-9"; return JOB; }
  return {ok:true,items:PHB.items,platform:"PS5",console:"ps5",console_answered:true,api:2,sig:"s"+(NOW++)}; };
tile1(FRESH).onclick(); await advance(2500);
OUT.work={post:POSTS.slice(), t:said(tile1(FRESH)), same:tile1(FRESH)}; OUT.work.same=tile1(FRESH)===OUT.work.same;
tile1(FRESH).onclick(); await advance(500); OUT.work.twice=POSTS.length;
JOB={ok:true,state:"done",msg:"It is on the PS5 now.",result:{ok:true,message:"It is on the PS5 now."}}; TOASTS=[]; await advance(9000); OUT.after={t:said(tile1(FRESH)), toast:TOASTS[0]};
/* one that is there is asked about once, on the tile; a double click is no answer, and the question goes by itself */
POSTS=[]; tile1(THERE).onclick(); await settle(); OUT.ask={t:said(tile1(THERE)), n:POSTS.length}; tile1(THERE).onclick(); await settle(); OUT.ask.dbl=POSTS.length;
await advance(8400); OUT.ask.off=said(tile1(THERE)).cls; tile1(THERE).onclick(); await advance(900); tile1(THERE).onclick(); await settle(); OUT.ask.yes=POSTS.slice(); await advance(9000);
/* what its own tile is at is said here too, in this tile's look */
var it=ITEMS.filter(function(i){ return i.id===THERE; })[0]; PHB.busy[it._k]="Sending 12%"; phbRepaintBusy(it,null); OUT.busy=said(tile1(THERE)); PHB.busy={};
"""


def judge_gets(o, want_missing, fresh, emu):
    m, p, a = o["main"], o["opened"], o["all"]
    f, t, pl, pg, w = o["fresh"], o["there"], o["plain"], o["page"], o["work"]
    every = a["pay"] + a["hb"]
    return [
        (m["n"] == str(want_missing) and "has" in m["has"] and m["ids"] == 0 and m["on"] == "false", "the badge counts what is not there yet, and the panel shows its own tiles", m),
        (p["push"] == ["phbget"] and p["fetched"] == 0 and p["choice"] == "" and p["top"] == 0, "a press shows it in the panel, as a page of it, and asks no server for anything", p),
        (p["on"] == "true" and p["title"] == "Available to download" and "get" in p["sheet"] and p["n"] == m["n"] and p["all"] is False and p["one"] is True,
         "...the button is lit, the title says which list it is, and the badge keeps its number", p),
        (o["focus"] == [True, True, True], "a D-pad lands on its first tile, and is back on Get more where a click gave the button no focus", o["focus"]),
        (a["pay"] and a["hb"] and len(set(every)) == len(every) and set(GTA[:4]) <= set(a["pay"]) and "leonidaloader" not in every and "pkg-mutant-shop" not in every,
         "the same two columns, of what a press would fetch: no file nobody publishes, and not this app itself", a),
        (a["payN"] == sorted(a["payN"], key=lambda n: re.sub(r"^[^a-z0-9]+", "", n.lower())), "...by name, whether it is there or not", a["payN"]),
        (f["cls"].split()[:5] == ["row", "modtile", "phbtile", "tip", "get"] and "got" not in f["cls"] and f["n"] == fresh["title"] and f["m"] == "" and f["em"].startswith("GTA 6 · ")
         and f["ic"] == "Download" and f["tip"].endswith(" — Download") and f["tag"] == "BUTTON" and f["press"], "a tile: the name, one line of what it does, and what a press does", f),
        (o["emu"]["em"] == emu and o["plain"]["em"].startswith("Serves the console"), "...what it emulates, else what it is", (o["emu"], pl["em"])),
        (" got" in t["cls"] and t["m"] == t["m"].split(" · ")[0] + " · Installed" and t["m"].startswith("v") and len(t["m"].split(" · ")) == 2
         and t["ic"] == "Download again",
         "one that is there says so in the console's own words, with its version", t),
        (" got" in t["cls"] and t["m"].startswith("v"), "...the version first, so a long word never cuts it off", t),
        (pg["tag"] == "A" and (pg["href"] or "").startswith("https://") and pg["press"] is False and pg["ic"] == "open its page", "a project that publishes no build is a way to its page, and no button", pg),
        (set(o["secs"]) and all(v["n"] == len(v["ids"]) for v in o["secs"].values()) and sorted(sum([v["ids"] for v in o["secs"].values()], [])) == sorted(every)
         and a["strip"][0] == "All" and all(re.search(r" \d+$", x) for x in a["strip"][1:]), "the strip counts what can be got, and each section holds exactly that", (a["strip"], o["secs"])),
        (o["heads"] and o["heads"][0] == ["DIV", "Every game", False] and [h[1].split(" · ")[0] for h in o["heads"]] == ["Every game", "Grand Theft Auto VI"] and not any(h[2] for h in o["heads"]),
         "Games by game, whose headings lead nowhere else from here", o["heads"]),
        (o["badge"] == m["n"] and o["kept"] is True, "...the badge is the same in every section, and a repaint keeps the tiles", (o["badge"], o["kept"])),
        (o["back"]["dis"] == 1 and o["back"]["sec"] == "mounts" and o["back"]["get"] == 0 and o["back"]["ids"] and o["back"]["title"] == "PAYLOADS & HOMEBREWS" and o["back"]["on"] == "false"
         and "get" not in o["back"]["sheet"].split() and o["back"]["n"] is True, "back is the main view, in the same section", o["back"]),
        (o["gone"] == ["all", "os"], "a section nothing can be got in is All here, and is kept", o["gone"]),
        (o["same"] == [[""], [fresh["there"]], [""]], "...and a section with the same tiles in both is drawn anew in each", o["same"]),
        ("Nothing else for this console" in o["none"], "an empty list says so", o["none"]),
        (len(w["post"]) == 1 and w["post"][0][0] == "/api/payloads/get" and w["post"][0][1]["id"] == fresh["id"] and w["post"][0][1]["deliver"] == 1 and w["twice"] == 1,
         "a press downloads it and puts it on the console, once", w["post"]),
        (" conf" in w["t"]["cls"] and " busy" in w["t"]["cls"] and w["t"]["aria"] == "true" and "35%" in w["t"]["m"] and w["same"] is True and "M20 11a8 8 0 1 0" in w["t"]["svg"], "...how far it is stands on the tile", w["t"]),
        (o["after"]["t"]["m"] == "" and "busy" not in o["after"]["t"]["cls"] and o["after"]["t"]["aria"] == "false" and o["after"]["toast"] == ["It is on the PS5 now.", "ok"], "...until it is done", o["after"]),
        (o["ask"]["n"] == 0 and o["ask"]["t"]["m"] == "Press again to download it again" and " arm" in o["ask"]["t"]["cls"] and o["ask"]["t"]["aria"] == "false" and o["ask"]["dbl"] == 0
         and " arm" not in o["ask"]["off"] and len(o["ask"]["yes"]) == 1 and o["ask"]["yes"][0][1]["force"] is True, "one that is there is asked about once, on the tile", o["ask"]),
        (o["busy"]["m"].endswith("Sending 12%") and " get" in o["busy"]["cls"], "what its own tile is at is said here too, in this tile's look", o["busy"]),
    ]


# How many Back presses Get more costs, over the page's own functions and a browser's history; and that Close leaves both.
GETHIST = r"""
var H=[], AT=0, FB=[]; globalThis.history={get state(){ return AT<0?null:H[AT]; }, pushState:function(x){ H=H.slice(0,AT+1); H.push(x); AT++; }, replaceState:function(x){ H[AT]=x; }, back:function(){ AT--; if(AT>=0) POP(); }};
_showPHB=function(v){ PHB.open=v; }; _focusInto=function(n,s){ FB.push("+"+n+s); }; _focusBack=function(n){ FB.push("-"+n); };
var LOOK=[]; ["phbGetHead","phbDropBtn","closePHB","backPHB","openPHB","phb"].forEach(function(k){ DOM["#"+k]=new FakeEl("div",""); });
function start(){ H=[null]; AT=0; _rootArmed=false; state.panelStack=[]; armRootHistory(); pushPanel("phb"); PHB.open=true; }
function now(){ return [state.panelStack.join(),PHB.getv,PHB.open,AT]; }
HANDLERS();
start(); DOM["#phbGetHead"].onclick(); OUT.on=now(); DOM["#phbGetHead"].onclick(); OUT.off=now();
DOM["#phbGetHead"].onclick(); DOM["#backPHB"].onclick(); OUT.back=now();
DOM["#phbGetHead"].onclick(); dismissPanel(); OUT.esc=now(); OUT.focus=FB.slice(0,2);
DOM["#phbGetHead"].onclick(); DOM["#closePHB"].onclick(); await advance(10); OUT.close=now();
start(); DOM["#phbGetHead"].onclick(); DOM["#phb"].onclick({target:DOM["#phb"]}); await advance(10); OUT.beside=now();
start(); DOM["#closePHB"].onclick(); await advance(10); OUT.plain=now(); OUT.left=PHB.closeAll;
"""


def judge_gethist(o):
    return [
        (o["on"] == ["phb,phbget", True, True, 3] and o["off"] == ["phb", False, True, 2], "a second press of Get more is the main view again, and leaves no entry behind", (o["on"], o["off"])),
        (o["back"] == ["phb", False, True, 2] and o["esc"] == ["phb", False, True, 2], "...so are Back and Escape", (o["back"], o["esc"])),
        (o["focus"] == ["+phbget#phbGetHead", "-phbget"], "...and a D-pad is on Get more again", o["focus"]),
        (o["close"] == ["", False, False, 1] and o["beside"] == ["", False, False, 1], "Close, or a press beside the panel, leaves the panel from there", (o["close"], o["beside"])),
        (o["plain"] == ["", False, False, 1] and o["left"] is False, "...and is one step from the main view", (o["plain"], o["left"])),
    ]


def panel_handlers(page):
    """The panel's own buttons, as the page binds them."""
    m = re.search(r'(?m)^\$\("#openPHB"\)\.onclick=openPHB;\n(?:.*\n)*?\$\("#phbDropBtn"\)\.onclick=phbDropPick;\n', page.js)
    return "function HANDLERS(){\n%s}" % (m.group(0) if m else "throw new Error('the panel has no buttons');")


# =================================================================================================
# FILES OF ONE'S OWN: CHOSEN, OR DROPPED ON THE PANEL
# =================================================================================================
DROP_PRE = r"""
var XS=[], EVERY=[];
function XMLHttpRequest(){ this.h={}; this.upload={}; XS.push(this); }
XMLHttpRequest.prototype.open=function(m,u,a){ this.m=m; this.u=u; this.a=a; };
XMLHttpRequest.prototype.setRequestHeader=function(k,v){ this.h[k]=v; };
XMLHttpRequest.prototype.send=function(b){ this.b=b; };
XMLHttpRequest.prototype.abort=function(){ this.gone=true; if(this.onabort) this.onabort(); };
setInterval=function(f,ms){ EVERY.push([f,ms]); return EVERY.length; }; clearInterval=function(i){ if(EVERY[i-1]) EVERY[i-1]=null; };
var window={innerHeight:900,innerWidth:1600};
"""
DROP = r"""
API=PC; PHB.base=PC; PHB.platform="PS5"; PHB.console="ps5"; PHB.open=true; PHB.items=[]; PHB.canDrop=true;
var inp=new FakeEl("input",""); inp.files=[]; inp.click=function(){ this.clicked=(this.clicked||0)+1; }; DOM["#phbDropFile"]=inp;
var btn=new FakeEl("button","uphead tip"); btn.innerHTML='<span class="lbl">Add files</span>'; btn.style.display="none"; DOM["#phbDropBtn"]=btn;
function lbl(){ return btn.querySelector(".lbl").textContent; }
var DONE=[], ANS={ok:true,results:[]}, CAN={can_drop:true,updates_dir:"C:\\Mutant Shop\\Updates"}, LOADS=0;
NET=function(u,o){ var p=pathOf(u);
  if(p==="/api/payloads/drop/done"){ DONE.push([JSON.parse(o.body),(o.headers||{})["X-PMS-Request"]]); if(ANS instanceof Error) throw ANS; return ANS; }
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads")===0){ LOADS++; var r={ok:true,items:[],platform:"PS5",console:"ps5",console_id:"x",console_answered:true,api:2,sig:"s"+LOADS}, k; for(k in CAN) r[k]=CAN[k]; return r; }
  return {}; };
async function last(){ await settle(); return XS[XS.length-1]; }
async function ends(x,a){ x.responseText=(typeof a==="string")?a:JSON.stringify(a); x.onload(); await settle(); }
/* ---- where the button is ---- */
async function shown(can,con,tv){ CAN=can; await phbLoad(true); await settle(); PHB.onConsole=!!con; PROFILE.ps5=!!tv; phbDropPaint(); var r=btn.style.display===""; phbDropPick(); PHB.onConsole=false; PROFILE.ps5=false; return [r,inp.clicked||0]; }
OUT.where=[await shown({},0,0),await shown({can_drop:true},1,0),await shown({can_drop:true},0,1),await shown({can_drop:true,updates_dir:"C:\\Mutant Shop\\Updates"},0,0)];
OUT.dir=PHB.updDir;
/* ---- two files, chosen ---- */
var A={name:"Kstuff #1 & 2.elf",size:1000}, B={name:"Porpoise.rar",size:3000};
inp.files=[A,B]; inp.onchange(); var x=await last(), x1=x;
OUT.req={n:XS.length, m:x.m, u:x.u.replace(PC,""), h:x.h, raw:x.b===A, lbl:lbl(), busy:btn.className};
x.upload.onprogress({lengthComputable:true,loaded:500,total:1000}); OUT.pct=[lbl()];
await ends(x,{ok:true}); x=await last(); OUT.pct.push(lbl()); OUT.second={n:XS.length, u:x.u.replace(PC,""), raw:x.b===B, done:DONE.length};
x.upload.onprogress({loaded:9000}); OUT.pct.push(lbl());
/* more files while those go: their turn comes after them */
inp.files=[{name:"later.elf",size:7}]; inp.onchange(); await settle(); OUT.wait=[XS.length];
TOASTS=[]; var l0=LOADS;
ANS={ok:true,results:[{outcome:"update",why:"phb_drop_goes",args:{name:"Kstuff-NG",ver:"v1.05",console:"PS5"},job_id:"job-1"},{outcome:"refused",why:"phb_drop_unpack",args:{file:"Porpoise.rar"}},
  {outcome:"older",why:"phb_drop_older",args:{file:"a.elf",name:"A",ver:"v1",have:"v2",console:"PS5"}},{outcome:"same",why:"phb_drop_same",args:{console:"PS5",name:"B",ver:""}},{outcome:"stored",why:"no_such_key",message:"The PC's own words"}]};
await ends(x,{ok:true}); OUT.done=DONE.slice(); OUT.toasts=TOASTS.slice(); OUT.looks=LOADS>l0; OUT.wait.push(XS.length);
x=await last(); OUT.later=[x.u.indexOf("later.elf")>0, x.u.split("batch=")[1].split("&")[0]!==x1.u.split("batch=")[1].split("&")[0], lbl()];
ANS={ok:true,results:[]}; TOASTS=[]; await ends(x,{ok:true}); OUT.none=TOASTS.slice(); OUT.rest=[lbl(),btn.className];
/* ---- what goes wrong ---- */
async function go(files){ DONE=[]; TOASTS=[]; var n=XS.length; phbDropAdd(Promise.resolve(files)); await settle(); return n; }
ANS={ok:true,results:[{outcome:"stored",why:"phb_drop_stored",args:{name:"ok"}}]};
/* a file that is refused stands for itself */
var n=await go([{p:"bad.elf",f:{size:1}},{p:"ok.elf",f:{size:1}}]); await ends(XS[n],{ok:false,why:"phb_drop_big",args:{file:"bad.elf"}}); await ends(XS[n+1],{ok:true}); OUT.refused={toasts:TOASTS.slice(),files:(DONE[0]||[{}])[0].files};
/* a folder without one of its files is not that folder */
n=await go([{p:"F/a",f:{size:1}},{p:"F/b",f:{size:1}},{p:"F/c",f:{size:1}}]); await ends(XS[n],{ok:true}); await ends(XS[n+1],{ok:false,why:"phb_drop_big",args:{file:"F"}}); OUT.folder={toasts:TOASTS.slice(),sent:XS.length-n,done:DONE.length};
/* no answer at all, and an answer that is none */
n=await go([{p:"cut.elf",f:{size:1}},{p:"ok.elf",f:{size:1}}]); XS[n].onerror(); await settle(); OUT.cut={toasts:TOASTS.slice(),sent:XS.length-n,done:DONE.length};
n=await go([{p:"page.elf",f:{size:1}}]); await ends(XS[n],"<html>"); OUT.junk=TOASTS.slice();
/* nothing moving for a minute and a half */
n=await go([{p:"still.elf",f:{size:9}}]); var tick=EVERY.filter(function(e){ return e && e[1]===5000; }).pop()[0]; NOW+=80000; XS[n].upload.onprogress({loaded:3}); NOW+=80000; tick(); OUT.stall=[!!XS[n].gone]; NOW+=11000; tick(); await settle(); OUT.stall.push(!!XS[n].gone,TOASTS.slice()[0]);
/* the PC that took them does not answer what became of them: said plainly, and the panel looks */
ANS=new Error("HTTP 500 at line 3"); n=await go([{p:"x.elf",f:{size:1}}]); l0=LOADS; await ends(XS[n],{ok:true}); OUT.err=[TOASTS.slice(),LOADS>l0]; OUT.free=lbl();
/* the panel's PC and console are those of the moment it was dropped */
ANS={ok:true,results:[{outcome:"stored",message:"m"}]}; DONE=[]; n=XS.length; var late=deferred(); phbDropAdd(late.p); PHB.base="http://other"; PHB.platform="PS4"; PHB.console="ps4"; await settle(); late.res([{p:"x.elf",f:{size:0}}]); await settle(); await ends(XS[n],{ok:true}); OUT.pin=[DONE[0]&&DONE[0][0],XS[n].u.indexOf(PC)===0]; PHB.base=PC; PHB.platform="PS5"; PHB.console="ps5";
/* ---- folders, as a browser hands them over ---- */
function FI(path,size,bad){ return {isFile:true,isDirectory:false,fullPath:path,name:path.split("/").pop(),file:function(ok,no){ if(bad) no("x"); else ok({size:size,name:this.name}); }}; }
function DI(path,kids){ return {isFile:false,isDirectory:true,fullPath:path,name:path.split("/").pop(),createReader:function(){ var at=0; return {readEntries:function(ok){ var l=kids.slice(at,at+100); at+=100; ok(l); }}; }}; }
function DT(list){ return {items:list.map(function(e){ return {kind:"file",webkitGetAsEntry:function(){ return e; }}; }).concat([{kind:"string"}]),files:[]}; }
var many=[], i; for(i=0;i<230;i++) many.push(FI("/M/public/f"+i,1));
var dt=DT([DI("/M",[FI("/M/a.elf",5),DI("/M/public",many),DI("/M/empty",[])]),FI("/b.zip",2)]), pr=phbDropRead(dt); dt.items=[]; var got=await pr;
OUT.tree={n:got.length, first:got.slice(0,2).map(function(g){ return g.p; }), last:got[got.length-1].p, f:got[0].f.size, uniq:Object.keys(got.reduce(function(o,g){ o[g.p]=1; return o; },{})).length};
OUT.old=(await phbDropRead({files:[A,B]})).map(function(g){ return g.p; });
var big=[]; for(i=0;i<20005;i++) big.push(FI("/Big/"+i,1)); n=XS.length; TOASTS=[]; await phbDropAdd(phbDropRead(DT([DI("/Big",big)]))); OUT.big=[TOASTS.slice(),XS.length-n,lbl()];
TOASTS=[]; await phbDropAdd(phbDropRead(DT([DI("/Locked",[FI("/Locked/x",1,true)])]))); OUT.locked=[TOASTS.slice(),XS.length-n];
/* ---- what is still arriving, or a copy kept aside, is left out before anything goes; said once, with what it was left out of ---- */
async function answer(n0,f){ var paths=[]; for(var g=0;g<60;g++){ await settle(); if(XS.length<=n0+paths.length) break; var q=XS[n0+paths.length], p=decodeURIComponent(q.u.split("&path=")[1]); paths.push(p); await ends(q,f?f(p):{ok:true}); } return paths; }
ANS={ok:true,results:[{outcome:"stored",why:"phb_drop_stored",args:{name:"Mod"}}]}; DONE=[]; TOASTS=[]; n=XS.length;
var w=phbDropAdd(phbDropRead(DT([DI("/Mod",[FI("/Mod/mod.elf",4),FI("/Mod/settings.ini.BAK",1),DI("/Mod/cache",[FI("/Mod/cache/x.tmp",1),FI("/Mod/cache/keep.txt",1)]),FI("/Mod/~$notes.docx",1),FI("/Mod/v.part.from",1),
  DI("/Mod/old.download",[FI("/Mod/old.download/a.elf",1)]),FI("/Mod/r.partial",1),FI("/Mod/s.opdownload",1),FI("/Mod/t.part",1),FI("/Mod/u.zip.unpacked",1),FI("/Mod/readme.parted.txt",1)]),FI("/k.elf.crdownload",9)])));
var sent=await answer(n); await w; OUT.left={sent:sent, toasts:TOASTS.slice(), files:DONE.length?DONE[0][0].files:-1};
/* ...and one the PC leaves out itself */
DONE=[]; TOASTS=[]; n=XS.length; w=phbDropAdd(Promise.resolve([{p:"F/a.elf",f:{size:1}},{p:"F/odd",f:{size:1}},{p:"F/b.txt",f:{size:1}}]));
sent=await answer(n,function(p){ return p==="F/odd"?{ok:true,skipped:true}:{ok:true}; }); await w; OUT.skip={sent:sent, toasts:TOASTS.slice(), files:DONE.length?DONE[0][0].files:-1};
/* ---- a folder that holds nothing, alone and beside a file ---- */
DONE=[]; TOASTS=[]; n=XS.length; await phbDropAdd(phbDropRead(DT([DI("/Empty",[DI("/Empty/sub",[])])]))); OUT.empty=[TOASTS.slice(),XS.length-n,DONE.length];
DONE=[]; TOASTS=[]; n=XS.length; w=phbDropAdd(phbDropRead(DT([DI("/Empty",[]),FI("/x.elf",1)]))); sent=await answer(n); await w; OUT.empty.push(sent,TOASTS.slice());
/* ---- an unfinished download alone: said once, not again as an error; a folder beside it that holds nothing still is ---- */
DONE=[]; TOASTS=[]; n=XS.length; await phbDropAdd(phbDropRead(DT([FI("/k.elf.crdownload",9)]))); OUT.alone=[TOASTS.slice(),XS.length-n,DONE.length];
DONE=[]; TOASTS=[]; n=XS.length; await phbDropAdd(phbDropRead(DT([FI("/k.elf.crdownload",9),DI("/Empty",[])]))); OUT.alone.push(TOASTS.slice(),XS.length-n,DONE.length);
/* ---- the PC refuses the whole drop, and has no name for it ---- */
async function whole(a){ ANS=a; TOASTS=[]; var m=XS.length, p=phbDropAdd(Promise.resolve([{p:"Rel/a.elf",f:{size:1}},{p:"Rel/b.txt",f:{size:1}}])); await answer(m); await p; return TOASTS.slice(); }
OUT.whole=[await whole({ok:false,why:"phb_drop_broken",args:{file:"What was dropped"},message:"What was dropped did not arrive whole - drop it again"}),
           await whole({ok:false,why:"phb_drop_broken"}), await whole({ok:false,why:"no_such_key",message:"What was dropped could not be read"}),
           await whole({ok:false,why:"phb_drop_big",args:{file:"Rel"}})];
"""


def judge_drop(o):
    q, d = o["req"], o["done"]
    return [
        (o["where"] == [[False, 0], [False, 0], [False, 0], [True, 1]] and o["dir"] == "C:\\Mutant Shop\\Updates",
         "the button is there where a PC takes files - not from an older one, on a console's own page or on a television", (o["where"], o["dir"])),
        (q["n"] == 1 and q["m"] == "POST" and re.match(r"/api/payloads/drop\?batch=[A-Za-z0-9_-]{8,40}&path=Kstuff%20%231%20%26%202\.elf$", q["u"]) is not None
         and q["h"] == {"X-PMS-Request": "1", "Content-Type": "application/octet-stream"} and q["raw"] is True, "a raw marked POST to the PC, the file itself its body", q),
        (o["second"]["n"] == 2 and o["second"]["raw"] is True and o["second"]["done"] == 0 and o["second"]["u"].split("&")[0] == q["u"].split("&")[0], "...one after the other, under one name for all of them", o["second"]),
        (q["lbl"] == "Adding 0%" and "busy" in q["busy"] and o["pct"] == ["Adding 12%", "Adding 25%", "Adding 100%"] and o["rest"] == ["Add files", "uphead tip"], "...the button says how far all of it is, and no more than that", (q, o["pct"], o["rest"])),
        (len(d) == 1 and dict(d[0][0], batch="") == {"batch": "", "platform": "PS5", "console": "ps5", "files": 2, "again": 0} and d[0][0]["batch"] == q["u"].split("batch=")[1].split("&")[0] and d[0][1] == "1",
         "...then the PC is told that this is all, for which console", d),
        (o["toasts"] == [["Kstuff-NG v1.05 is on its way to the PS5", "ok"], ["Unpack Porpoise.rar first - only .zip files are opened", "err"],
                         ["a.elf is A v1 - older than the v2 on the PS5, so nothing was changed", "warn"], ["The PS5 has B already", "ok"], ["The PC's own words", "ok"]],
         "...and each thing in it is said in one line, in words", o["toasts"]),
        (o["looks"] is True, "...and the panel looks again", o["looks"]),
        (o["wait"] == [2, 3] and o["later"] == [True, True, "Adding 0%"], "files that come meanwhile wait for their turn", (o["wait"], o["later"])),
        (o["none"] == [["There was nothing to use in later.elf", "err"]], "nothing to use in it is said", o["none"]),
        (o["refused"] == {"toasts": [["Not enough room on this PC for bad.elf", "err"], ["ok is new here and has a tile now", "ok"]], "files": 1}, "a file that is refused is said, and the others go on", o["refused"]),
        (o["folder"] == {"toasts": [["Not enough room on this PC for F", "err"]], "sent": 2, "done": 0}, "...but a folder without one of its files goes nowhere", o["folder"]),
        (o["cut"] == {"toasts": [["cut.elf did not arrive whole - drop it again", "err"]], "sent": 1, "done": 0} and o["junk"] == [["page.elf did not arrive whole - drop it again", "err"]],
         "a transfer that broke is said, and nothing half is used", (o["cut"], o["junk"])),
        (o["stall"] == [False, True, ["still.elf did not arrive whole - drop it again", "err"]], "...one that stands still for a minute and a half is one", o["stall"]),
        (o["err"] == [[["That did not work", "err"]], True] and o["free"] == "Add files", "a PC that does not say what became of them: no raw words, the button is free, and the panel looks", (o["err"], o["free"])),
        (o["pin"][0] and o["pin"][0]["platform"] == "PS5" and o["pin"][0]["console"] == "ps5" and o["pin"][1] is True, "the console is the one that was shown when it was dropped", o["pin"]),
        (o["tree"] == {"n": 232, "first": ["M/a.elf", "M/public/f0"], "last": "b.zip", "f": 5, "uniq": 232}, "a folder is read to its end, with everything in it under its own path", o["tree"]),
        (o["old"] == ["Kstuff #1 & 2.elf", "Porpoise.rar"], "...and a browser without folders gives its files", o["old"]),
        (o["big"] == [[["Big holds too many files - drop only the update in it", "err"]], 0, "Add files"], "a folder of more files than anything to update has is not sent at all", o["big"]),
        (o["locked"] == [[["Locked did not arrive whole - drop it again", "err"]], 0], "...nor one with a file that cannot be read", o["locked"]),
        (o["left"] == {"sent": ["Mod/mod.elf", "Mod/cache/keep.txt", "Mod/readme.parted.txt"], "files": 3,
                       "toasts": [["Mod, k.elf.crdownload: 10 left out - unfinished downloads and backups are not used", "warn"],
                                  ["Mod is new here and has a tile now", "ok"]]},
         "an unfinished download or a backup is left out before anything goes, said once, with what it was left out of", o["left"]),
        (o["alone"] == [[["k.elf.crdownload: 1 left out - unfinished downloads and backups are not used", "warn"]], 0, 0,
                        [["k.elf.crdownload: 1 left out - unfinished downloads and backups are not used", "warn"], ["There was nothing to use in Empty", "err"]], 0, 0],
         "...and one alone is said once, not again as an error; a folder beside it that holds nothing still is", o["alone"]),
        (o["skip"] == {"sent": ["F/a.elf", "F/odd", "F/b.txt"], "files": 2,
                       "toasts": [["F: 1 left out - unfinished downloads and backups are not used", "warn"], ["Mod is new here and has a tile now", "ok"]]},
         "...and one the PC leaves out itself is not one of the files it is told of", o["skip"]),
        (o["empty"] == [[["There was nothing to use in Empty", "err"]], 0, 0, ["x.elf"],
                        [["There was nothing to use in Empty", "err"], ["Mod is new here and has a tile now", "ok"]]],
         "a folder that holds nothing says so, by its name - also beside other files", o["empty"]),
        (o["whole"] == [[["Rel did not arrive whole - drop it again", "err"]], [["Rel did not arrive whole - drop it again", "err"]],
                        [["Rel could not be read", "err"]], [["Not enough room on this PC for Rel", "err"]]],
         "a refusal of the whole drop names what was dropped, not in the PC's English", o["whole"]),
    ]


# What a drop started is no news to the list of updates: its rows stay listed while they go.
DROPNEWS = r"""
API=PC; PHB.base=PC; PHB.platform="PS5"; PHB.console="ps5"; PHB.open=true; PHB.items=[]; PHB.canDrop=true; PHB.pcApi=2;
DOM["#phbUps"]=new FakeEl("div","phbups"); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
function R(id,tag,local){ var r={id:id,platform:"PS5",title:id,have:"v1",tag:tag,newer:true}; if(local) r.local={name:id+".elf"}; return r; }
function goes(id,o){ return {outcome:o||"update",id:id,platform:"PS5",why:"phb_drop_goes",args:{name:id,ver:"v2",console:"PS5"}}; }
var ROWS=[R("ftp","v2")], ANS={ok:true,results:[]}, GATE=null, N=0;
NET=function(u,o){ var p=pathOf(u);
  if(p==="/api/payloads/drop/done") return GATE?GATE.p:ANS;
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:ROWS,per_console:true,console:"ps5"};
  if(p.indexOf("/api/payloads")===0) return {ok:true,items:[],platform:"PS5",console:"ps5",console_answered:true,api:2,can_drop:true,sig:"s"+(N++)};
  return {}; };
function ups(){ return TOASTS.filter(function(x){ return /newer release/.test(x[0]); }).map(function(x){ return x[0]; }); }
async function drop(names){ var m=XS.length, p=phbDropAdd(Promise.resolve(names.map(function(x){ return {p:x,f:{size:1}}; })));
  for(var g=0;g<40;g++){ await settle(); if(XS.length>m){ var q=XS[m++]; q.responseText='{"ok":true}'; q.onload(); } } return p; }
await phbCheck(false); await advance(50); OUT.first=ups(); TOASTS=[];
/* a drop: two rows of the Updates folder it pressed, listed newer while they go */
ANS={ok:true,results:[goes("kstuff"),goes("leo","get")]}; ROWS=[R("ftp","v2"),R("kstuff","v2",1),R("leo","v2",1)];
await drop(["kstuff.elf","Leo/leo.elf"]); await advance(3000); await phbCheck(false); await advance(50); OUT.after=[TOASTS.slice(),Object.keys(PHB.dropRows).sort()];
/* one the PC pressed while the drop's answer is still coming: a check meanwhile lists it */
TOASTS=[]; GATE=deferred(); ROWS=ROWS.concat([R("hen","v3",1)]); var d=drop(["hen.elf"]); await settle(80);
await phbCheck(false); await advance(50); var mid=ups(); GATE.res({ok:true,results:[goes("hen")]}); await d; await advance(3000); GATE=null; OUT.race=[mid,ups()];
/* gone once they are on the console - and the same thing again later is news */
TOASTS=[]; ROWS=[R("ftp","v2")]; await phbCheck(false); await advance(50); OUT.gone=[ups(),Object.keys(PHB.dropRows).length];
ROWS=[R("ftp","v2"),R("kstuff","v3")]; await phbCheck(false); await advance(50); OUT.again=ups();
/* A FILE PUT INTO THE UPDATES FOLDER BY HAND, listed and counted before a drop: a check while the drop's answer is still coming
   leaves the count as it was, so the check after it is no news - after a drop that started nothing, and after one that started
   an update. A check somebody asks for meanwhile still says what it found. */
ROWS=[R("ftp","v2"),R("hand","v2",1)]; await phbCheck(false); await advance(50); TOASTS=[]; PHB.dropRows={};
GATE=deferred(); d=drop(["mytool.elf"]); await settle(80); await phbCheck(false); await advance(50); mid=ups();
GATE.res({ok:true,results:[{outcome:"stored",why:"phb_drop_stored",args:{name:"mytool"}}]}); await d; await advance(3000); GATE=null; OUT.hand=[mid,TOASTS.slice()];
TOASTS=[]; GATE=deferred(); ROWS=ROWS.concat([R("hen","v3",1)]); d=drop(["hen.elf"]); await settle(80);
await phbCheck(false); await advance(50); mid=ups(); await phbCheck(true); await advance(50); var asked=ups(); TOASTS=[];
GATE.res({ok:true,results:[goes("hen")]}); await d; await advance(3000); GATE=null; OUT.hand.push(mid,asked,TOASTS.slice());
"""


def judge_dropnews(o):
    return [
        (o["first"] == ["1 have a newer release upstream"], "(a check says what is news)", o["first"]),
        (o["after"][0] == [["kstuff v2 is on its way to the PS5", "ok"], ["leo v2 is on its way to the PS5", "ok"]] and o["after"][1] == ["kstuff|PS5", "leo|PS5"],
         "what a drop started is no news", o["after"]),
        (o["race"] == [[], []], "...nor while its answer is still coming", o["race"]),
        (o["gone"] == [[], 0] and o["again"] == ["2 have a newer release upstream"], "...and once it is gone, the same thing again is", (o["gone"], o["again"])),
        (o["hand"][0] == [] and o["hand"][1] == [["mytool is new here and has a tile now", "ok"]] and o["hand"][2] == []
         and o["hand"][4] == [["hen v2 is on its way to the PS5", "ok"]],
         "...nor, after it, a file that lay in the Updates folder before - whether the drop started nothing or an update", o["hand"]),
        (o["hand"][3] == ["3 have a newer release upstream"], "...and a check somebody asks for meanwhile says what it found", o["hand"]),
    ]


# What a drop started is followed to its end, as an Update's press follows its row: "on its way" was said when it began, and a
# row that then changes nothing on the console (a shop there that is too old for it) or fails says so - once.
DROPEND = r"""
API=PC; PHB.base=PC; PHB.platform="PS5"; PHB.console="ps5"; PHB.open=true; PHB.items=[]; PHB.canDrop=true; PHB.pcApi=2;
var JOBS={}, ASKED={}, ANS={ok:true,results:[]};
NET=function(u,o){ var p=pathOf(u);
  if(p==="/api/payloads/drop/done") return ANS;
  if(p.indexOf("/api/download/status")===0){ var j=decodeURIComponent(p.split("job=")[1]||""); ASKED[j]=(ASKED[j]||0)+1; return JOBS[j]||{ok:true,job_id:0,state:"idle"}; }
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads")===0) return {ok:true,items:[],platform:"PS5",console:"ps5",console_answered:true,api:2,can_drop:true,sig:"s"};
  return {}; };
function going(id){ JOBS[id]={ok:true,job_id:id,state:"downloading",pct:40,done:40,total:100,name:"x",msg:""}; }
function ends(id,state,result,msg){ JOBS[id]={ok:true,job_id:id,state:state,pct:100,done:100,total:100,name:"x",msg:msg||"",result:result}; }
function goes(name,job,ver,why,args){ return {outcome:"update",id:name,platform:"PS5",job_id:job,why:why||"phb_drop_goes",args:args||{name:name,ver:ver||"0.6",console:"PS5"}}; }
var SKIP={ok:true,outcome:"skipped",message:"The PC's own words.",error_code:"need-shop-update",say:"phb_upd_need_shop_update",args:{console:"PS5"},per:{ps5:{outcome:"skipped"}}};
async function drop(names,results){ ANS={ok:true,results:results}; TOASTS=[]; var m=XS.length, p=phbDropAdd(Promise.resolve(names.map(function(x){ return {p:x,f:{size:1}}; })));
  for(var g=0;g<40;g++){ await settle(); if(XS.length>m){ var q=XS[m++]; q.responseText='{"ok":true}'; q.onload(); } } await p; return p; }
/* the shop on the console is too old for it: the row ends with nothing changed there */
going("job-1"); await drop(["LeonidaMenu_v0.6"],[goes("Leonida Menu","job-1")]); OUT.free=[!(PHB.hold||{})["drop:*"],TOASTS.slice()];
await advance(3000); ends("job-1","done",SKIP); await advance(3000); OUT.skip=TOASTS.slice(); await advance(20000); OUT.skipOnce=[TOASTS.length,Object.keys(PHB.dropJobs||{}).length];
/* a delivery that failed: the row's own sentence, as an error - and in the reader's words where the row names its key */
going("job-2"); await drop(["kstuff.elf"],[goes("Kstuff-NG","job-2","1.05")]); await advance(1500);
ends("job-2","error",{ok:false,outcome:"failed",message:"The console could not put it where it starts from. It is tried again by itself.",error_code:"stage_failed"},"Downloaded, but it could not be delivered"); await advance(3000); OUT.fail=TOASTS.slice();
going("job-3"); await drop(["pack.zip"],[goes("Pack","job-3","2")]); await advance(1500);
ends("job-3","error",{ok:false,outcome:"failed",message:"English words only.",say:"phb_pack_no_app",args:{app:"RetroArch"}}); await advance(3000); OUT.failKey=TOASTS.slice();
/* one that ends well says nothing more */
going("job-4"); await drop(["ftpsrv.elf"],[goes("FTP","job-4","1.16")]); await advance(1500);
ends("job-4","done",{ok:true,outcome:"delivered",message:"FTP is on the PS5."}); await advance(3000); OUT.good=TOASTS.slice();
/* ...nor one that waits for the console to be on: that was said at the start */
going("job-5"); await drop(["hen.elf"],[goes("HEN","job-5","2")]); await advance(1500);
ends("job-5","done",{ok:true,outcome:"waits",message:"HEN goes to the PS5 by itself when it is on."}); await advance(3000); OUT.waits=TOASTS.slice();
/* two things of one drop in one row: followed once, said once */
going("job-6"); await drop(["Two"],[goes("A","job-6","1"),goes("B","job-6","1")]); var asked=ASKED["job-6"]||0; await advance(1500); OUT.pair=[(ASKED["job-6"]||0)-asked];
ends("job-6","done",SKIP); await advance(3000); OUT.pair.push(TOASTS.slice());
/* a row whose end is the sentence the drop said already is not said again */
going("job-7"); await drop(["Leo2"],[goes("Leo","job-7","",'phb_upd_need_shop_update',{console:"PS5"})]); await advance(1500);
ends("job-7","done",SKIP); await advance(3000); OUT.same=TOASTS.slice();
/* a PC that was started again numbers its rows again: the same name is a new row, and followed */
going("job-1"); await drop(["LeonidaMenu_v0.6"],[goes("Leonida Menu","job-1")]); await advance(1500); ends("job-1","done",SKIP); await advance(3000); OUT.again=TOASTS.slice();
/* the PC answers that it was not pressed at all - the shop there has to be updated first: a warning, and nothing to follow */
var before=Object.keys(ASKED).length; await drop(["LeonidaMenu_v0.6"],[{outcome:"refused",id:"leonidaloader",platform:"PS5",job_id:"",why:"phb_upd_need_shop_update",args:{console:"PS5"},message:"Update PKG MUTANT SHOP on the PS5 first."}]);
await advance(3000); OUT.refused=[TOASTS.slice(),Object.keys(ASKED).length-before];
"""


def judge_dropend(o):
    on = lambda n, v="0.6": [n + " " + v + " is on its way to the PS5", "ok"]
    shop = ["Update PKG MUTANT SHOP on the PS5 first - the one there cannot do this", "warn"]
    return [
        (o["free"] == [True, [on("Leonida Menu")]], "a drop's row is followed without holding the next drop up", o["free"]),
        (o["skip"] == [on("Leonida Menu"), shop] and o["skipOnce"] == [2, 0],
         "a drop whose row changes nothing on the console says why, in the reader's words, once", (o["skip"], o["skipOnce"])),
        (o["fail"] == [on("Kstuff-NG", "1.05"), ["The console could not put it where it starts from. It is tried again by itself.", "err"]],
         "...and one whose delivery failed says so, as an error", o["fail"]),
        (o["failKey"] == [on("Pack", "2"), ["RetroArch is not installed on this PS5.", "err"]], "...in the reader's words where the row names its sentence", o["failKey"]),
        (o["good"] == [on("FTP", "1.16")] and o["waits"] == [on("HEN", "2")], "one that ends well, or waits for the console, says nothing more", (o["good"], o["waits"])),
        (o["pair"] == [1, [on("A", "1"), on("B", "1"), shop]], "two things of one drop in one row: followed once, said once", o["pair"]),
        (o["same"] == [["Update PKG MUTANT SHOP on the PS5 first - the one there cannot do this", "ok"]], "...and what the drop said already is not said again", o["same"]),
        (o["again"] == [on("Leonida Menu"), shop], "a row of the same name after it is a new row, and followed", o["again"]),
        (o["refused"] == [[shop], 0], "a drop the PC did not press because the shop there is too old is a warning in those words, with nothing to follow", o["refused"]),
    ]


OVER = r"""
var sh=new FakeEl("div","sheet"), hd=new FakeEl("header",""), ov=new FakeEl("div",""), ups=new FakeEl("div","phbups"), OUTSIDE=new FakeEl("div",""), KID=new FakeEl("div",""), UKID=new FakeEl("div","");
sh.contains=function(n){ return n===sh || n===KID; }; ups.contains=function(n){ return n===UKID; }; sh.querySelector=function(){ return hd; };
sh.getBoundingClientRect=function(){ return {left:200,right:1400,top:20,bottom:700,width:1200}; }; hd.getBoundingClientRect=function(){ return {bottom:60}; };
DOM["#phb .sheet"]=sh; DOM["#phbDropOver"]=ov; DOM["#phbUps"]=ups; API=PC; PHB.base=PC; PHB.canDrop=true; PHB.platform="PS5";
var ADDED=0; phbDropAdd=function(){ ADDED++; }; phbDropRead=function(){ return 1; };
function ev(type,target,types,rel){ return {type:type,target:target,relatedTarget:rel,pd:0,preventDefault:function(){ this.pd++; },dataTransfer:{types:types||["text/plain","Files"],dropEffect:"move"}}; }
function fire(type,target,types,rel){ var e=ev(type,target,types,rel); phbDrag(e); return [e.pd,e.dataTransfer.dropEffect,ov.classList.contains("show")]; }
PHB.open=false; OUT.shut=[fire("dragover",KID),fire("drop",KID),fire("dragover",KID,["text/uri-list"]),ADDED]; PHB.open=true;
OUT.text=[fire("dragover",KID,["text/plain"]),fire("drop",KID,["text/plain"]),ADDED];
var LINK=["text/uri-list","text/plain"]; OUT.link=[fire("dragenter",KID,LINK),fire("dragover",OUTSIDE,LINK),fire("drop",KID,LINK),fire("dragleave",KID,LINK,null),ADDED];
OUT.over=fire("dragenter",KID); OUT.at=[ov.style.left,ov.style.top,ov.style.width,ov.style.height];
OUT.leave=[fire("dragleave",KID,null,KID)[2],fire("dragleave",KID,null,null)[2]];
OUT.ups=fire("dragover",UKID); await advance(400); fire("dragover",UKID); await advance(500); OUT.stays=ov.classList.contains("show"); await advance(300); OUT.goes=ov.classList.contains("show");
fire("dragover",KID); OUT.beside=fire("dragover",OUTSIDE); OUT.besideDrop=[fire("drop",OUTSIDE),ADDED];
fire("dragover",KID); OUT.drop=[fire("drop",KID),ADDED]; OUT.upsDrop=[fire("drop",UKID)[0],ADDED];
PHB.onConsole=true; OUT.con=[fire("dragover",KID),fire("drop",KID),ADDED]; PHB.onConsole=false; PHB.canDrop=false; OUT.old=[fire("dragover",KID),fire("drop",KID),ADDED];
"""


def judge_over(o):
    return [
        (o["shut"] == [[0, "move", False], [0, "move", False], [0, "move", False], 0], "with the panel closed the page's own drags are left alone", o["shut"]),
        (o["text"] == [[0, "move", False], [0, "move", False], 0], "a plain text that is dragged is nothing to it", o["text"]),
        # REWRITTEN 4.0.1: a link was nothing to it too, and the browser then opened the dropped link in the app's place.
        (o["link"] == [[1, "none", False], [1, "none", False], [1, "none", False], [0, "move", False], 0],
         "a link dragged while the panel is open is refused, and never opened in the app's place", o["link"]),
        (o["over"] == [1, "copy", True] and o["at"] == ["206px", "65px", "1188px", "629px"], "files over the panel: its body says what a drop does", (o["over"], o["at"])),
        (o["leave"] == [True, False], "...until they leave the window, not from one thing in it to the next", o["leave"]),
        (o["ups"] == [1, "copy", True] and o["stays"] is True and o["goes"] is False, "...over the Updates list too, which hangs beside it - and a drag nothing is heard of any more is over", (o["ups"], o["stays"], o["goes"])),
        (o["beside"] == [1, "none", False] and o["besideDrop"] == [[1, "move", False], 0], "beside the panel a drop does nothing, and does not open the file in the page's place", (o["beside"], o["besideDrop"])),
        (o["drop"] == [[1, "move", False], 1] and o["upsDrop"] == [1, 2], "a drop on it takes the files", (o["drop"], o["upsDrop"])),
        (o["con"] == [[1, "none", False], [1, "move", False], 2] and o["old"] == [[1, "none", False], [1, "move", False], 2], "nothing is taken where no PC takes files", (o["con"], o["old"])),
    ]


# =================================================================================================
# THE UPDATES FOLDER IN THE LIST OF UPDATES
# =================================================================================================
FOLDER = r"""
API=PC; PHB.base=PC; PHB.platform="PS5"; PHB.console="ps5"; PHB.open=true; PHB.pcApi=2;
var BOX=new FakeEl("div","phbups"); DOM["#phbUps"]=BOX; DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
PHB.items=[{id:"leo",title:"Leonida Menu",kind:"payload",platform:"PS5",con:{answered:true,held:true,version:"0.5b"}},{id:"hy",title:"HyperHEN",kind:"payload",platform:"PS5",con:{answered:true,held:false}},
           {id:"fo",title:"Folder only",kind:"payload",platform:"PS5",con:{answered:true,held:false}}];
var LOC={id:"leo",platform:"PS5",title:"Leonida Menu",have:"0.5b",tag:"v0.6",newer:true,local:{name:"LeonidaMenu_v0.6"}}, NEW={id:"hy",platform:"PS5",title:"HyperHEN",have:"",have_from:"folder",tag:"v0.9.6",newer:true,fresh:1,why:"republished",local:{name:'H"1.zip'},prerelease:true};
var FO={id:"fo",platform:"PS5",title:"Folder only",have:"v1",have_from:"folder",tag:"v2",newer:true}, GH={id:"leo",platform:"PS5",title:"Leonida Menu",have:"0.5b",tag:"v0.6",newer:true,asset:"a.elf"};
var ROWS=[LOC,NEW,FO], DROPS=[], SIG={}, CHECKS=0, POSTS=[], N=0;
NET=function(u,o){ var p=pathOf(u), k, r;
  if(o.method==="POST"){ POSTS.push([p,JSON.parse(o.body)]); return {ok:true,message:"Done here"}; }
  if(p.indexOf("/api/payloads/updates")===0){ CHECKS++; return {ok:true,items:ROWS,per_console:true,console:"ps5",drops:DROPS}; }
  r={ok:true,items:PHB.items,platform:"PS5",console:"ps5",console_answered:true,api:2,can_drop:true,updates_dir:"C:\\Mutant Shop\\Updates",sig:"s"+(N++)}; for(k in SIG) r[k]=SIG[k]; return r; };
function row(id){ var m=new RegExp('<div class="ur" data-up="'+id+'\\|PS5">(.*?)</div>').exec(BOX._html||""); return m?m[1]:""; }
function plain(h){ return String(h).replace(/<[^>]*>/g," ").replace(/\s+/g," ").replace(/^ | $/g,""); }
function notes(){ var m=/<div class="ur drops">(.*?)<\/div>/.exec(BOX._html||""); return m?m[1].split("</span>").slice(0,-1).map(plain):[]; }
await phbLoad(true); await phbCheck(false); await settle();
OUT.rows=[plain(row("leo")),plain(row("hy")),plain(row("fo"))]; OUT.n=DOM["#phbUpN"].textContent; OUT.tip=/class="loc tip" data-tip="LeonidaMenu_v0\.6"/.test(row("leo")); OUT.noNotes=notes();
/* the press of a row: the one the console lacks is got, the other updated */
await phbUpOne(NEW,null); await phbUpOne(LOC,null); OUT.posts=POSTS.map(function(p){ return [p[0],p[1].id,p[1].deliver]; });
ROWS=[GH]; await phbCheck(false); await settle(); OUT.gh=plain(row("leo"));
/* ---- what gave no row ---- */
function D(name,why,args,plat,msg){ return {name:name,platform:plat||"",why:why,args:args||{},message:msg||""}; }
DROPS=[D("setup.exe","phb_drop_unknown",{file:"setup.exe"}),D("Other.elf","phb_drop_other",{file:"Other.elf",platform:"PS5"},"PS4"),D("M","phb_drop_kept",{file:"M",n:1},"PS5"),D("odd","no_such_key",{},"","The PC's own words"),D("bare","","","","")];
await phbCheck(false); await settle(); OUT.notes=notes();
DROPS=DROPS.concat([D("e","phb_drop_reading",{file:"e"}),D("f","phb_drop_reading",{file:"f"})]); await phbCheck(false); await settle(); OUT.more=notes();
PHB.upsFor="ps4"; phbUpsPaint(); OUT.other=notes(); PHB.upsFor="ps5";
PHB.onConsole=true; phbUpsPaint(); OUT.con=notes(); PHB.onConsole=false;
/* ---- nothing at all: where else one may come from ---- */
function hint(){ var m=/<span class="msg" data-tip="([^"]*)">Files you put in the Updates folder show up here too<\/span>/.exec(BOX._html||""); return m?m[1]:""; }
OUT.hint=[hint()]; ROWS=[]; await phbCheck(false); await settle(); OUT.hint.push(hint()); DROPS=[]; await phbCheck(false); await settle(); OUT.hint.push(hint());
PROFILE.ps5=true; phbUpsPaint(); OUT.hint.push(hint()); PROFILE.ps5=false; PHB.onConsole=true; phbUpsPaint(); OUT.hint.push(hint()); PHB.onConsole=false; PHB.updDir=""; phbUpsPaint(); OUT.hint.push(hint());
/* ---- the folder changed: asked again, once, also when nothing else moved ---- */
async function look(sig){ var c=CHECKS; SIG=sig; await phbLoad(true,true); await advance(20); return CHECKS-c; }
PHB.dsig=undefined; OUT.sig=[await look({}),await look({drops_sig:"a"}),await look({drops_sig:"a"}),await look({drops_sig:"b"}),await look({drops_sig:"b"}),await look({drops_sig:"c",unchanged:true}),await look({drops_sig:""})];
/* ...and with a check chained after that load, once */
SIG={drops_sig:"z"}; var c1=CHECKS; await phbLoad(true).then(function(){ return phbCheck(false); }); await advance(20); OUT.chained=CHECKS-c1;
/* another console's tab, or another server, has nothing of this one's */
DROPS=[D("x","phb_drop_unknown",{file:"x"})]; await phbCheck(false); await settle(); OUT.kept=PHB.drops.length; phbUpsNotChecked(); OUT.cleared=[PHB.drops.length]; PHB.drops=[1]; phbLaneReset(); OUT.cleared.push(PHB.drops.length,PHB.canDrop,PHB.updDir,PHB.dsig===undefined);
"""


def judge_folder(o):
    return [
        (o["rows"][0] == "Leonida Menu 0.5b → v0.6 Updates folder Update" and o["tip"] is True, "a row out of the Updates folder is an ordinary one, with a small mark that names the file in its tooltip", o["rows"]),
        (o["gh"] == "Leonida Menu 0.5b → v0.6 Update", "...and no other row has it", o["gh"]),
        (o["rows"][1] == "HyperHEN new → v0.9.6 pre-release Updates folder Download" and o["n"] == "2" and o["rows"][2] == "", "one the console does not have yet is new, and is downloaded", (o["rows"], o["n"])),
        (o["posts"] == [["/api/payloads/get", "hy", 1], ["/api/payloads/update", "leo", 1]], "...by the press of Get more, the other by an Update's", o["posts"]),
        (o["noNotes"] == [] and o["notes"] == ["setup.exe is nothing this app knows", "M stays in the Updates folder - files in it that were not used: 1", "odd: The PC's own words", "bare"],
         "what lies there and gave no row is one line each under them, of this console and of none", o["notes"]),
        (o["more"][4:] == ["and 2 more"] and len(o["more"]) == 5, "...at most four, and how many more", o["more"]),
        (o["other"] == [] and o["con"] == [], "...and nothing while the list is about no console, or a console's own", (o["other"], o["con"])),
        (o["hint"] == ["", "", "C:\\Mutant Shop\\Updates", "", "", ""], "with nothing at all it says where else an update may come from - on a PC alone", o["hint"]),
        (o["sig"] == [0, 0, 0, 1, 0, 1, 1], "a change in the folder asks for the list again, also when no tile moved", o["sig"]),
        (o["chained"] == 1, "...once, with a check that comes anyway", o["chained"]),
        (o["kept"] == 1 and o["cleared"] == [0, 0, False, "", True], "what was said of one PC's folder goes with it", (o["kept"], o["cleared"])),
    ]


# phb_drop_kept as each language had it at the first test of 4.0.1. Many put the number before a noun that has one form for it -
# "1 files", "1 Dateien" - and all of them were written again from the one wording that reads right for any number.
KEPT_OLD = {
    "ar": "بقي {file} في مجلد Updates - لم يُستخدم {n} من ملفاته",
    "cs": "{file} zůstal ve složce Updates – nepoužité soubory: {n}",
    "de": "{file} ist im Ordner „Updates“ geblieben - {n} Dateien darin wurden nicht gebraucht",
    "el": "Το {file} έμεινε στον φάκελο Updates - {n} αρχεία του δεν χρησιμοποιήθηκαν",
    "es": "{file} se quedó en la carpeta Updates - {n} archivos suyos no se usaron",
    "fr": "{file} est resté dans le dossier Updates - {n} de ses fichiers n'ont pas servi",
    "hi": "{file} Updates फ़ोल्डर में ही रही - इसकी {n} फ़ाइलें काम में नहीं आईं",
    "hu": "A(z) {file} az Updates mappában maradt – {n} fájlja nem kellett",
    "id": "{file} tetap di folder Updates - {n} file di dalamnya tidak dipakai",
    "it": "{file} è rimasto nella cartella Updates - {n} dei suoi file non sono serviti",
    "ja": "{file}はUpdatesフォルダーに残っています - {n}個のファイルは使われませんでした",
    "ko": "{file}이(가) Updates 폴더에 남아 있습니다 - 그 안의 파일 {n}개는 쓰이지 않았습니다",
    "nl": "{file} is in de map Updates gebleven - {n} bestanden erin zijn niet gebruikt",
    "pl": "{file} został w folderze Updates - nieużyte pliki: {n}",
    "pt": "{file} ficou na pasta Updates - {n} ficheiros lá dentro não foram usados",
    "ro": "{file} a rămas în dosarul Updates – fișiere nefolosite: {n}",
    "ru": "{file} остался в папке Updates — неиспользованных файлов: {n}",
    "sv": "{file} blev kvar i mappen Updates - {n} filer i den användes inte",
    "th": "{file} ยังอยู่ในโฟลเดอร์ Updates - มี {n} ไฟล์ในนั้นที่ไม่ได้ใช้",
    "tr": "{file} Updates klasöründe kaldı — içindeki {n} dosya kullanılmadı",
    "uk": "{file} залишився в папці Updates — невикористаних файлів: {n}",
    "vi": "{file} vẫn nằm trong thư mục Updates - {n} tệp trong đó không được dùng",
    "zh": "{file} 留在 Updates 文件夹 — 其中 {n} 个文件没有用到",
    "zh-Hant": "{file} 留在 Updates 資料夾 — 其中 {n} 個檔案沒有用到",
}


def kept_texts(lang_dir):
    """phb_drop_kept of every language file: code -> its sentence (None where the file has none)."""
    out = {}
    for f in sorted(os.listdir(lang_dir)):
        if f.endswith(".js"):
            m = re.search(r'(?m)^  phb_drop_kept:"((?:[^"\\\n]|\\.)*)"', io.open(os.path.join(lang_dir, f), encoding="utf-8").read())
            out[f[:-3]] = json.loads('"' + m.group(1) + '"') if m else None
    return out


def kept_faults(texts):
    """What does not read right for any number: a placeholder gone or added, or the wording that counted "{n} files"."""
    out = []
    for code, s in sorted(texts.items()):
        if s is None:
            out.append("%s has no phb_drop_kept" % code)
        elif sorted(re.findall(r"\{\w+\}", s)) != ["{file}", "{n}"]:
            out.append("%s: %r does not carry {file} and {n} once each" % (code, s))
        elif s == KEPT_OLD.get(code):
            out.append("%s: %r is the wording that said \"1 files\"" % (code, s))
    return out


# =================================================================================================
# A NAME THAT IS HTML
# =================================================================================================
# A game's name is a package's own text, a folder under Game Mods is what somebody called it, a drive has a label: every
# one of them is drawn here by the page's real functions, with its real esc(), and none of them makes a tag.
EVIL = r"""
var X='"><img src=x onerror=alert(1)>', SAFE="&lt;img src=x";
function tags(h){ return {bad:(String(h).match(/<img/g)||[]).length, shown:(String(h).match(/&lt;img src=x/g)||[]).length}; }
PHB.platform="PS5"; PHB.secs={PS5:"games"}; ["#phbSecs","#phbSecBox","#phbPay","#phbHb"].forEach(function(k){ DOM[k]=new FakeEl("div",""); });
function marks(n,a){ a.push(n._html||""); (n.children||[]).forEach(function(c){ marks(c,a); }); return a; }
state.games=[{title_id:"PPSA1",name:"Game "+X}];
PHB.items=[{id:"a"+X,title:"Payload "+X,blurb:"blurb "+X,kind:"payload",platform:"PS5",repo:"x/a",have:false,here:false,offer:true,game:{name:"N",title_ids:["PPSA1"]}},
           {id:"b",title:"B",kind:"payload",platform:"PS5",repo:"x/b",have:true,here:true,path:"Game Mods/PS5/Folder "+X+"/b.elf"}];
/* (a tile and a heading are written as text: what markup there is holds no name) */
PHB.getv=true; phbPaint(); OUT.gets=tags(marks(DOM["#phbSecBox"],[]).join("\n")); OUT.heads=DOM["#phbSecBox"].children.filter(function(c){ return c.className==="phbgh"; }).map(function(c){ return c.textContent; }); PHB.getv=false;
/* a note of the Updates folder, and where a row's file lies */
PHB.drops=[{name:X,platform:"",why:"phb_drop_unknown",args:{file:X}},{name:"n",message:X}]; PHB.console="ps5"; PHB.upsFor="ps5"; PHB.canDrop=true; DOM["#phbUps"]=new FakeEl("div","phbups");
PHB.ups=[{id:"u",platform:"PS5",title:"U",have:"1",tag:"2",newer:true,local:{name:X}}]; phbUpsPaint(); OUT.notes=tags(DOM["#phbUps"].innerHTML); PHB.drops=[]; PHB.ups=[]; PHB.updDir=X; phbUpsPaint(); OUT.dir=tags(DOM["#phbUps"].innerHTML); PHB.updDir="";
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
EVIL_FNS = ["esc", "drawerRow", "partLabel", "openDrawer", "whereIs", "driveWords", "copyDrives", "hostNames", "isOnPC",
            # (4.0.4) the Format pill is libFmtWord(libFmtKey(g)), the word Sort: Format groups by (MOUNT_FMTS, LIB_FMT_RANK)
            "libFmtKey", "libFileExt", "libFmtWord", "updOnly"]
EVIL_VS = ["_ESC_TEST", "MOUNT_FMTS", "LIB_FMT_RANK"]
EVIL_PRE = ("var _drawerColT=null; function coverStyle(){ return ''; } function hasArt(){ return false; } function initials(){ return 'X'; }\n"
            "function fillConsoleSel(){} function panelConsole(){ return 'ps5'; } function modsConsole(){ return 'ps5'; } function stateOfOn(){ return 'none'; }\n"
            "function installsAsBackup(){ return false; } function installedSizeOn(){ return 0; } function installedDriveOn(){ return ''; } function ico(){ return ''; }\n")


def judge_evil(o):
    return [
        (o["gets"] == {"bad": 0, "shown": 0} and len(o["heads"]) == 2 and all("<img" in h for h in o["heads"]),
         "Get more: a game's name, a folder's and an item's make no tag", (o["gets"], o["heads"])),
        (o["notes"]["bad"] == 0 and o["notes"]["shown"] >= 5 and o["dir"] == {"bad": 0, "shown": 1}, "the Updates folder: a file's name, the PC's words and the folder's own place make none", (o["notes"], o["dir"])),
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
/* (its patch is in the running game - and once that game is closed, a start this boot is no conflict)
   (REWRITTEN 4.0.3: no shipped entry says stays "game" since ViceTuner 2.x, a daemon, took the FPS Unlocker's place - so the patch
   that worked in the running game and ended is that row with the 1.x builds' `stays`; and the daemon is asked by its process) */
var GI=it("gtavi-unlockfps"), GU=GI.con; GI.stays="game"; GU.ran_boot=true; GU.game_now="PPSA38500"; OUT.conflict=await press("lpz-framegen");
GU.game_now=""; OUT.conflictOver=await press("lpz-framegen"); GU.ran_boot=false; delete GI.stays;
GU.running=true; OUT.conflictRuns=await press("lpz-framegen"); GU.running=false;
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
        (asks(o["conflict"], "ViceTuner is running and changes the same things. Press again to send it anyway."),
         "beside one that changes the same things is asked", o["conflict"]),
        (asks(o["conflictRuns"], "ViceTuner is running and changes the same things. Press again to send it anyway."),
         "...and beside one whose process runs (ViceTuner 2.x, 4.0.3)", o["conflictRuns"]),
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
        # (4.0.3: the FPS Unlocker is ViceTuner now, so it sorts after VI-Patch)
        (g["rows"] == [k + "|PS5" for k in ("leonidaloader", "lpz-framegen", "ps5-mvfg", "vi-patch", "gtavi-unlockfps")],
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
        # REWRITTEN 4.0.3: the row had the whole tile's tip - its menu, what not to send it with, the catalogue's note - which stood over
        # the row's own Run. The row prints those on lines of its own; its tip is what it is and the one thing to know.
        (g["tip"] == CUR["payloads"]["ps5-mvfg"]["blurb"] + " \u2014 " + MVFG_MUST,
         "...and the row's tooltip is what it is and its one thing to know - the row says the rest", g["tip"]),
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
  if(u.indexOf("/api/payloads/upstream")>=0) return {ok:true,tag:"v9",assets:[{name:"ViceTuner_v9.elf",url:"http://gh/a",size:9},{name:"kstuff.elf",url:"http://gh/b",size:9}]};   /* (4.0.3: ViceTuner's name) */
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
/* (4.0.3) ...and beside another copy of another version, where the one line of where each copy is names it already */
OUT.ps4tip2=tipOf({kind:"payload",platform:"PS4",title:"X",con:{answered:true,held:true,running:false,gh:{v:"1.2"},pb:{v:"1.1"}}});
"""


def judge_panel_con(o):
    q = o["q"][0] if o["q"] else ""
    stems = q.split("stems=")[-1].split("&")[0].split(",") if "stems=" in q else []
    return [
        (len(o["q"]) == 1 and {"vi-patch", "lpz_framegen", "auto-ps5-mvfg", "vicetuner", "ps5debug-ng"} <= set(stems)   # (4.0.3: ViceTuner.elf)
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
        (o["ps4tip"].count("In the PS4's payload folder: 1.2") == 1 and o["ps4tip2"].count("In the PS4's payload folder: 1.2") == 1
         and o["ps4tip2"].endswith("In the PS4's payload folder: 1.2 \u00b7 In this app's payload folder: 1.1"),
         "a tooltip says once where a payload is - alone, or in the one line of where each copy is", (o["ps4tip"], o["ps4tip2"])),
        (o["never"] == [0, 0, 1], "...never our own program, nor Payload Manager itself", o["never"]),
        (o["ps4"] == "In the PS4's payload folder: 1.2", "a PS4's copy is said to be in its own folder", o["ps4"]),
    ]


# =================================================================================================
# THE TOOLTIPS' WORDS (4.0.3, CONTRACT 3.1): what it is, the one thing to know, its game's one line - nothing else
# =================================================================================================
TIPS = r"""
/* EVERY ENTRY OF THE CATALOGUE, ON BOTH CONSOLES (and a few made here, one for each way the one thing to know is found): the
   tooltip of its tile and of its Get more tile, on a PC's page - which names its PC - and on a television */
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcName="LIVING-ROOM-PC"; PHB.console="ps5"; PHB.open=true;
var ALL=CAT.concat(MADE).map(function(it){ var x=JSON.parse(JSON.stringify(it)); x._k=x.id+"|"+x.platform; return x; });
OUT.rows=ALL.map(function(x){
  PHB.platform=String(x.platform).toUpperCase(); PHB.items=ALL.filter(function(y){ return String(y.platform).toUpperCase()===PHB.platform; });
  var b=tile(), g=phbGetTile(x); phbPaintTile(b,x); phbPaintGet(g,x);
  var o={id:x.id, plat:x.platform, st:phbTileTip(x), game:phbGameShort(x), tile:b.getAttribute("data-tip"), get:g.getAttribute("data-tip"),
         act:g.querySelector(".ic").getAttribute("aria-label"), nofit:/ nofit/.test(g.className)};
  PROFILE.ps5=true; var b2=tile(); phbPaintTile(b2,x); o.tv=b2.getAttribute("data-tip"); o.tvSt=phbTileTip(x); PROFILE.ps5=false;
  return o;
});
/* (in a language whose word for the model is not the catalogue's, the English word in what it is still names it) */
OUT.otherLang=(function(){ var t0=t, x=ALL.filter(function(y){ return y.id==="zz-pro-named"; })[0];
  t=function(k){ return k==="phb_model_pro"?"PS5 Pro (in another language)":t0(k); }; try{ return phbGameShort(x); }finally{ t=t0; } })();
/* WHERE EACH COPY IS: nothing while every copy is one version however it is written, one line where they differ (a PC's page, which
   knows its PC's name and never puts it in a tile) */
PHB.onConsole=false; PHB.platform="PS5";
function prov(con){ var x={id:"p",kind:"payload",platform:"PS5",title:"P",here:true,_k:"p|",con:con}; PHB.items=[x]; var b=tile(); phbPaintTile(b,x); return b.getAttribute("data-tip"); }
var C0={answered:true,held:true,running:true,version:"0.6",version_from:"running",run_version:"0.6",pm:{v:"v0.6",sha:"a"},pb:{v:"0.6",sha:"a"}};
OUT.prov={same:prov(C0)}; C0.pm={v:"0.7",sha:"b"}; OUT.prov.differ=prov(C0); C0.pm={v:"",sha:"c"}; OUT.prov.unnamed=prov(C0);
"""

# One of each way the one thing to know is found, whatever the catalogue holds that day: its own `must`; what Run starts first; the
# jailbreak layer's sentence; what it needs where that is short and names no place, port or page - and nothing for a long one, or one
# with a place in it; and an emulator whose Get more tile says what it emulates on its own line, not again in its tip.
TIP_MADE = [
    {"id": "zz-must", "kind": "payload", "platform": "PS5", "title": "Zz must", "blurb": "A test of the one thing to know.",
     "must": "Back up your save first.", "needs": "needs " + "a great deal of setting up " * 6, "repo": "zz/must", "file": "zz-must.elf",
     "note": "The maintainer's long note, which no tooltip shows any more.", "fw": "Tested on firmware 13.60 by its makers, and on nothing newer."},
    {"id": "zz-req", "kind": "payload", "platform": "PS5", "title": "Zz requires", "blurb": "A test of what Run starts first.",
     "requires": ["ftpsrv"], "needs": "needs the FTP server running first"},
    {"id": "zz-jb", "kind": "payload", "platform": "PS5", "title": "Zz layer", "blurb": "A test of the jailbreak layer.", "layer": "jailbreak",
     "needs": "needs kstuff running first"},
    {"id": "zz-short", "kind": "homebrew", "platform": "PS5", "title": "Zz short", "blurb": "A test of a short need.", "needs": "needs kstuff running first"},
    {"id": "zz-long", "kind": "homebrew", "platform": "PS5", "title": "Zz long", "blurb": "A test of a long need.",
     "needs": "needs " + "a great deal of setting up " * 5},
    {"id": "zz-place", "kind": "payload", "platform": "PS5", "title": "Zz place", "blurb": "A test of a need with a place in it.",
     "needs": "needs its file at /data/zz/zz.txt"},
    {"id": "zz-port", "kind": "payload", "platform": "PS5", "title": "Zz port", "blurb": "A test of a need with a port in it.",
     "needs": "needs the ELF loader on port 9021"},
    # (4.0.3: ...and a port written after a colon, with no word "port" - the stand-in's other test)
    {"id": "zz-colon", "kind": "payload", "platform": "PS5", "title": "Zz colon", "blurb": "A test of a need with a port after a colon.",
     "needs": "needs the server answering at :9090"},
    {"id": "zz-emu", "kind": "homebrew", "platform": "PS5", "title": "Zz emulator", "blurb": "A test of what an emulator plays.",
     "emulates": "PlayStation 2", "repo": "zz/emu"},
    # (a game's item: its model on its game's line - unless what it is names that model already)
    {"id": "zz-pro", "kind": "payload", "platform": "PS5", "title": "Zz pro", "blurb": "A test of a game's line.",
     "game": {"name": "A Game", "title_ids": ["PPSA00077"], "versions": ["01.002.001"], "models": ["pro"], "menu": "L1 + R1", "config": "/data/zz/zz.txt",
              "when": "before", "conflicts": ["zz-pro-named"]}},
    {"id": "zz-pro-named", "kind": "payload", "platform": "PS5", "title": "Zz pro named", "blurb": "A test of a line made for the PS5 Pro.",
     "game": {"name": "A Game", "title_ids": ["PPSA00077"], "versions": ["01.002.001"], "models": ["pro"]}},
]


def judge_tips(o, en):
    out, cur = [], {}
    for kind in ("payloads", "homebrews"):
        for k, v in CUR[kind].items():
            if isinstance(v, dict):
                cur[k] = v
    made = dict((m["id"], m) for m in TIP_MADE)
    req = re.compile("^" + re.escape(en["phb_game_requires"]).replace(re.escape("{name}"), ".+") + "$")
    many, wrong, leak, pcs, tv, gets, rows = [], [], [], [], [], [], o["rows"]
    for r in rows:
        e = made.get(r["id"]) or cur.get(r["id"]) or {}
        st, j = r["st"], " \u2014 ".join(r["st"])
        if len(st) > 3:
            many.append((r["id"], st))
        rest = list(st)
        if e.get("blurb"):
            if not rest or rest[0] != e["blurb"]:
                wrong.append((r["id"], "not its blurb first", st))
            rest = rest[1:]
        if r["game"]:
            if not rest or rest[-1] != r["game"] or len(r["game"]) > 90:
                wrong.append((r["id"], "not its game's one line last", st))
            rest = rest[:-1]
        if e.get("must"):
            if rest != [e["must"]]:
                wrong.append((r["id"], "not its own must", st))
        elif rest:
            m = rest[0]
            fine = (len(rest) == 1 and len(m) <= 90 and (m == en["phb_jb"] or req.match(m)
                    or (e.get("needs") and m.lower() == str(e["needs"]).lower() and not re.search(r"/|https?:|\bport\s*\d|:\d{2,5}\b", m, re.I))))
            if not fine:
                wrong.append((r["id"], "a stand-in for its must that is not one", st))
        for f in ("note", "fw", "repo", "file"):
            s = str(e.get(f) or "")
            if s and (len(s) >= 20 or f in ("repo", "file")) and s in r["tile"] + r["get"]:
                leak.append((r["id"], f))
        if len(str(e.get("blurb") or "")) <= 110 and len(str(e.get("must") or "")) <= 90 and len(j) > 240:
            many.append((r["id"], "%d characters, where the catalogue keeps to its own limits" % len(j)))
        if "LIVING-ROOM-PC" in r["tile"]:
            pcs.append(r["id"])
        if r["tvSt"] != st or re.search(r"/(data|user|mnt)/", r["tv"] or ""):
            tv.append((r["id"], r["tv"]))
        g = r["get"] or ""
        if r["nofit"]:
            good = (g.endswith(" \u2014 " + j) if j else True)
        else:
            good = (g.startswith(j + " \u2014 ") and g[len(j) + 3:].startswith(r["act"])) if j else g.startswith(r["act"])
        if not good or (e.get("emulates") and str(e["emulates"]) in g and str(e["emulates"]) not in j):
            gets.append((r["id"], g))
    ids = set(r["id"] for r in rows)
    want = {"zz-must": ["A test of the one thing to know.", "Back up your save first."],
            "zz-req": ["A test of what Run starts first.", en["phb_game_requires"].replace("{name}", "FTP server")],
            "zz-jb": ["A test of the jailbreak layer.", en["phb_jb"]],
            "zz-short": ["A test of a short need.", "Needs kstuff running first"],
            "zz-long": ["A test of a long need."], "zz-place": ["A test of a need with a place in it."],
            "zz-port": ["A test of a need with a port in it."], "zz-colon": ["A test of a need with a port after a colon."],
            "zz-emu": ["A test of what an emulator plays."],
            "zz-pro": ["A test of a game's line.", " \u00b7 ".join([en["phb_game_made_for"].replace("{ver}", "01.002.001"),
                                                                    en["phb_game_model"].replace("{model}", en["phb_model_pro"]),
                                                                    en["phb_game_menu"].replace("{menu}", "L1 + R1")])],
            "zz-pro-named": ["A test of a line made for the PS5 Pro.", en["phb_game_made_for"].replace("{ver}", "01.002.001")]}
    got = dict((r["id"], r["st"]) for r in rows if r["id"] in want)
    p = o["prov"]
    differ = " \u00b7 ".join([en["phb_tip_running"].replace("{v}", "0.6"), en["phb_tip_pm"].replace("{v}", "0.7"), en["phb_tip_pb"].replace("{v}", "0.6")])
    unnamed = " \u00b7 ".join([en["phb_tip_running"].replace("{v}", "0.6"), en["phb_tip_pm"].replace("{v}", en["phb_unnamed_build"]),
                               en["phb_tip_pb"].replace("{v}", "0.6")])
    out += [
        (len(cur) > 60 and ids >= set(cur) | set(made) and len(rows) > len(cur) + len(made),
         "every entry of the catalogue, on both consoles, was drawn (%d tiles)" % len(rows), sorted(set(cur) - ids)),
        (not many and not wrong, "a tile's tooltip is what it is, the one thing to know - its own, or one that stands in for it in 90 "
                                 "characters - and its game's one line: nothing else, and at most 240 characters wherever the catalogue "
                                 "keeps to its own 110 and 90", (many[:3], wrong[:3])),
        (got == want, "...the one thing to know: its must; else what Run starts first, the jailbreak layer's sentence, or a short need - "
                      "never a long one, or one with a place or a port in it; and a game's one line: its version, its model where what it "
                      "is does not name it already, its menu - never its settings file, when to send it or what not to send it with", got),
        (o["otherLang"] == en["phb_game_made_for"].replace("{ver}", "01.002.001"),
         "...whatever the reader's language: the catalogue's English names the model already", o["otherLang"]),
        (not leak, "...never the catalogue's note, its firmware prose, its project or its file - on a tile or in Get more", leak[:5]),
        (not pcs, "...never the PC it came through, which the caption under the grids says", pcs[:5]),
        (not tv, "...the same on a television, with no place in it", tv[:3]),
        (not gets, "Get more's tooltip is the same words with the press - what it emulates is its own line, not said again", gets[:3]),
        (p["same"] == "" and p["differ"] == differ and p["unnamed"].endswith(" \u2014 " + unnamed),
         "where each copy is: nothing while every copy is one version however it is written ('v0.6', '0.6'), one line where they differ - "
         "a copy nobody can name is not one with a named one", p),
    ]
    return out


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


# 4.0.2 (phbBalance): PAST NINE ROWS IN ALL, THE FULLER COLUMN TAKES FOUR TILES A ROW - the count rule, on a stand-in for the
# panel's three boxes (the headless audit measures what it draws)
BALANCE = r"""
function mk(n){ var e={className:"phbgrid", children:[]}, i; for(i=0;i<n;i++) e.children.push({className:"phbtile"+(i%5?"":" busy")});
  e.children.push({className:"phbnone"}); return e; }
function run(np, nh, getv, was){
  var all={className:"body phbbody"+(was?" "+was:"")}, p=mk(np), h=mk(nh);
  $=function(s){ return s==="#phbAll"?all:s==="#phbPay"?p:s==="#phbHb"?h:null; };
  PHB.getv=!!getv; var k=phbBalance(); PHB.getv=false; return [k, all.className];
}
OUT={r401:run(27,18), r10:run(29,18), h10:run(18,29), get:run(29,18,true), few:run(10,4), even:run(30,20),
     back:run(27,18,false,"p4"), gone:run(18,29,false,"p4"), none:run(0,0)};
"""


def judge_balance(o):
    return [
        (o["r401"] == ["", "body phbbody"] and o["few"] == ["", "body phbbody"] and o["none"] == ["", "body phbbody"],
         "nine rows or fewer in All - the fullest tab 4.0.1 could show among them - are 4.0.1's three a row",
         (o["r401"], o["few"], o["none"])),
        (o["r10"] == ["p4", "body phbbody p4"], "ten rows of payloads: the payloads take four a row and the homebrews two",
         o["r10"]),
        (o["h10"] == ["h4", "body phbbody h4"], "...and ten of homebrews the other way round", o["h10"]),
        (o["get"] == ["", "body phbbody"], "Get more is 4.0.1's, however many rows it has", o["get"]),
        (o["even"] == ["", "body phbbody"], "where neither split has fewer rows, nothing changes", o["even"]),
        (o["back"] == ["", "body phbbody"] and o["gone"] == ["h4", "body phbbody h4"],
         "a class from the last paint goes when it no longer fits, and only one of the two is ever set", (o["back"], o["gone"])),
    ]


P_BALANCE = [
    ("phbBalance", "var k=(PHB.getv||r3<=9)?", "var k=(PHB.getv||r3<=99)?"),
    ("phbBalance", "var k=(PHB.getv||r3<=9)?", "var k=(r3<=9)?"),
    ("phbBalance", "(rp<r3&&rp<=rh)?\"p4\"", "(rp<=r3)?\"p4\""),
    ("phbBalance", "all.className=all.className.replace(/(^| )(p4|h4)(?= |$)/g,\"\")+", "all.className=all.className+"),
    ("phbFillAll", "  phbBalance();\n", ""),
]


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
const [,, PAGE, PROF, OUTF, PORT, PORT2] = process.argv;
const CHROME = __CHROME__, FX = __FX__;
const proc = spawn(CHROME, ["--headless=new", "--remote-debugging-port=" + PORT, "--user-data-dir=" + PROF,
  "--allow-file-access-from-files", "--no-first-run", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getWs(port = PORT) {
  for (let i = 0; i < 150; i++) {
    try { const j = await (await fetch("http://127.0.0.1:" + port + "/json/list")).json();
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
          /* (4.0.2: the console these screens are about has said its firmware - 13.60, where every tile is 4.0.1's; "(fw)" below
             draws the panel for 14.42 and for one not said yet too) */
          if(path.indexOf("/api/payloads")===0) return Promise.resolve(JSON.parse(JSON.stringify({ok:true,items:FX.items,platform:"PS5",console:"ps5",
            console_id:"ps5",console_answered:true,api:2,can_add:true,can_drop:true,updates_dir:"C:\\\\Mutant Shop\\\\Updates",sig:"s",csig:"c",source_here:true,root:"C:\\\\Mutant Shop",pc_name:"LIVING-ROOM-PC",
            console_fw:(window.AFW==null?"13.60":window.AFW)})));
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
        phbGetShow(true); var gets=phbSecList().map(function(s){ return s.k; }); phbGetShow(false);
        return JSON.stringify({lang:pmsLang,vw:innerWidth,secs:phbSecList().map(function(s){ return s.k; }).concat(gets.map(function(k){ return "get:"+k; }))});
      })()`);
      if (!setup.v) { out.push({ ua, lang, w, h, sec: "-", v: null, err: setup.err }); continue; }
      for (const sec of setup.v.secs) {
        const r = await run(`(async function(){
          phbGetShow(${sec.startsWith("get:")}); phbSecPick("${sec.replace("get:", "")}"); await new Promise(function(r){ setTimeout(r,60); });
          var hd=document.querySelector("#phb .phbhead"), hs=[].filter.call(hd.children,function(c){ return c.offsetWidth; }).map(function(c){ return c.getBoundingClientRect(); }), lap=0, hi;
          for(hi=1;hi<hs.length;hi++) if(Math.min(hs[hi].right,hs[hi-1].right)-Math.max(hs[hi].left,hs[hi-1].left)>1) lap++;
          var sh=document.querySelector("#phb .sheet"), st=document.getElementById("phbSecs"), wide=0, cut=0;
          var box=document.getElementById("${sec.replace("get:", "") === "all" ? "phbAll" : "phbSecBox"}");
          Array.prototype.forEach.call(box.querySelectorAll(".phbtile"),function(t){ if(t.scrollWidth>t.clientWidth+1) wide++; });
          Array.prototype.forEach.call(st.children,function(b){ if(b.scrollWidth>b.clientWidth+1) cut++; });
          var act=st.querySelector(".active");
          return JSON.stringify({top:Math.round(st.getBoundingClientRect().top), stop:Math.round(sh.getBoundingClientRect().top), tiles:box.querySelectorAll(".phbtile").length, sh:sh.scrollHeight, ch:sh.clientHeight, sw:sh.scrollWidth, cw:sh.clientWidth,
            strip:st.offsetHeight, rows:Math.round(st.offsetHeight/Math.max(1,st.children[0].offsetHeight)), sover:st.scrollWidth-st.clientWidth, cut:cut, act:act?act.getAttribute("data-sec"):"", wide:wide, head:hd.offsetHeight, hover:hd.scrollWidth-hd.clientWidth, lap:lap, files:document.getElementById("phbDropBtn").offsetWidth, title:document.getElementById("phbTitle").offsetWidth,
            gets:box.querySelectorAll(".phbtile.get").length, low:Math.min.apply(null,[].map.call(box.querySelectorAll(".phbtile"),function(t){ return t.offsetHeight; })),
            actCut:act?act.scrollWidth-act.clientWidth:0, max:Math.round(parseFloat(getComputedStyle(sh).maxHeight)||innerHeight)});
        })()`);
        out.push({ ua, lang, w, h, sec, v: r.v, err: r.err });
        if (SHOTS && ua === SHOTS.ua && lang === SHOTS.lang && w === SHOTS.w && (sec === "all" || sec === "games" || sec === "get:all" || sec === "get:games")) {
          const p = await send("Page.captureScreenshot", { format: "png" });
          fs.writeFileSync(SHOTS.dir + "/phb-" + sec.replace(":", "-") + "-" + lang + "-" + w + ".png", Buffer.from(p.result.data, "base64"));
        }
      }
      /* files over the panel: what is said covers its body and nothing else; a tile of Get more that asks, or works, is no taller */
      const ov = await run(`(async function(){ phbGetShow(true); phbSecPick("all"); await new Promise(function(r){ setTimeout(r,60); }); var o=document.getElementById("phbDropOver"), sh=document.querySelector("#phb .sheet"), hd=document.querySelector("#phb .phbhead");
        phbDropOver(true); var z=o.getBoundingClientRect(), r=sh.getBoundingClientRect(), h=hd.getBoundingClientRect(), v={show:z.height, l:Math.round(z.left-r.left), rr:Math.round(r.right-z.right), t:Math.round(z.top-h.bottom), b:Math.round(Math.min(r.bottom,innerHeight)-z.bottom), cut:[].map.call(o.children,function(c){ return c.scrollWidth-c.clientWidth; }).reduce(function(a,b){ return Math.max(a,b||0); },0), off:0};
        phbDropOver(false); v.off=o.offsetHeight; v.grew=[]; var t=[].slice.call(document.querySelectorAll("#phbAll .phbtile.get"));
        ["arm","work"].forEach(function(w){ var h0=t.map(function(x){ return x.offsetHeight; }), s0=sh.scrollHeight; t.forEach(function(x){ PHB.hold["g:"+x.getAttribute("data-get")]=w==="arm"?{txt:window.t("phb_get_arm"),at:1,until:Date.now()+9e6,arm:true}:{txt:window.t("phb_working")+" 100%",until:Date.now()+9e6}; });
          phbHoldPaint(); v.grew.push(Math.max.apply(null,t.map(function(x,i){ return x.offsetHeight-h0[i]; })), sh.scrollHeight-s0); PHB.hold={}; phbHoldPaint(); });
        phbGetShow(false); return JSON.stringify(v); })()`);
      out.push({ ua, lang, w, h, sec: "(files)", v: ov.v, err: ov.err });
      /* the drawer, from the two shortest sections there are: under the button that opened it - with rows and notes of the Updates folder in it */
      const d = await run(`(async function(){ var out=[], i, p=[["phbUpdOpen","phbUps","phbUpdHead"]], secs=["tools","games"];
        PHB.ups=FX.ups; PHB.upsFor=PHB.console; PHB.upsAnswered=true; PHB.drops=FX.drops;
        for(var s=0;s<secs.length;s++) for(i=0;i<p.length;i++){
          phbSecPick(secs[s]); window[p[i][0]](true); await new Promise(function(r){ setTimeout(r,220); });
          var b=document.getElementById(p[i][1]).getBoundingClientRect(), h=document.getElementById(p[i][2]).getBoundingClientRect();
          var bx=document.getElementById(p[i][1]), one=bx.querySelector('[data-up]'), loc=bx.querySelector(".loc"), lr=loc?loc.getBoundingClientRect():null, rr=loc?loc.closest(".ur").getBoundingClientRect():null;
          out.push({what:secs[s]+" "+p[i][1], gap:Math.round(b.top-h.bottom), low:Math.round(b.bottom-innerHeight), tall:Math.round(b.height), wide:bx.scrollWidth-bx.clientWidth, notes:bx.querySelectorAll(".drops .msg").length, loc:!!loc && lr.left>=rr.left && lr.right<=rr.right && loc.scrollWidth<=loc.clientWidth+1});
          window[p[i][0]](false); await new Promise(function(r){ setTimeout(r,200); });
        }
        PHB.drops=[]; return JSON.stringify(out); })()`);
      out.push({ ua, lang, w, h, sec: "(drawers)", v: d.v, err: d.err });
      const u = await run(ONES);
      out.push({ ua, lang, w, h, sec: "(ones)", v: u.v, err: u.err });
      /* 4.0.2: two consoles of one platform, a tab each ("PS5 · 13.60", "PS5 2 · 14.42") - the header is still one row, no tab
         is cut, nothing laps and the panel is no taller for it */
      const tb = await run(`(async function(){ var was=state.consoles, sh=document.querySelector("#phb .sheet"), sh0, hd0;
        phbSecPick("all"); phbPaint(); await new Promise(function(r){ setTimeout(r,60); }); sh0=sh.scrollHeight; hd0=document.querySelector("#phb .phbhead").offsetHeight;
        state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",fw:"13.60",online:true},{id:"ps5-1",platform:"ps5",name:"PS5 2",fw:"14.42",online:true},{id:"ps4",platform:"ps4",name:"PS4",fw:"13.52",online:true}];
        phbSecPick("all"); phbPaint(); await new Promise(function(r){ setTimeout(r,60); });
        var hd=document.querySelector("#phb .phbhead"), hs=[].filter.call(hd.children,function(c){ return c.offsetWidth; }).map(function(c){ return c.getBoundingClientRect(); }), lap=0, hi;
        for(hi=1;hi<hs.length;hi++) if(Math.min(hs[hi].right,hs[hi-1].right)-Math.max(hs[hi].left,hs[hi-1].left)>1) lap++;
        var tz=document.getElementById("phbTabs"), bs=[].slice.call(tz.children), zr=tz.getBoundingClientRect();
        var o={words:bs.map(function(b){ return b.textContent; }), cut:bs.filter(function(b){ var r=b.getBoundingClientRect();
                 return b.scrollWidth>b.clientWidth+1 || r.right>zr.right+1 || r.left<zr.left-1 || tz.scrollWidth>tz.clientWidth+1; }).length,
               head:hd.offsetHeight, hover:hd.scrollWidth-hd.clientWidth, lap:lap, grew:sh.scrollHeight-sh0, hgrew:hd.offsetHeight-hd0};
        state.consoles=was; phbPaint(); await new Promise(function(r){ setTimeout(r,60); }); return JSON.stringify(o); })()`);
      out.push({ ua, lang, w, h, sec: "(tabs)", v: tb.v, err: tb.err });
      /* 4.0.2: the same panel for a console on 14.42 and for one that has not said its firmware: what does not fit says so in the
         place of its state, on one line - no tile grows, and the panel is no taller than it is on 13.60 */
      const fwm = await run(`(async function(){ var out=[], sh=document.querySelector("#phb .sheet"), fws=["14.42",""], i, tl, sh0;
        phbSecPick("all"); phbPaint(); await new Promise(function(r){ setTimeout(r,60); }); sh0=sh.scrollHeight;
        for(i=0;i<fws.length;i++){
          window.AFW=fws[i]; PHB.fw=fws[i]; phbSecPick("all"); phbPaint(); await new Promise(function(r){ setTimeout(r,120); }); phbPaint();
          tl=[].slice.call(document.querySelectorAll("#phbAll .phbtile"));
          out.push({fw:fws[i], grew:sh.scrollHeight-sh0, sw:sh.scrollWidth, cw:sh.clientWidth, said:document.querySelectorAll("#phbAll .phbtile .m.one").length,
                    wide:tl.filter(function(t){ return t.scrollWidth>t.clientWidth+1; }).length, tiles:tl.length});
        }
        /* 4.0.3: THE SAME TAB WHERE THE CONSOLE HOLDS NONE OF IT (every tile above is held there, and a held copy is never hidden):
           what 14.42 is known not to take is not drawn - fewer tiles, none wider, and the panel still does not scroll; while the
           console has not said its firmware nothing goes (phbFwHidden) */
        var keep=[];
        [FX.items, PHB.items].forEach(function(l){ l.forEach(function(x){ keep.push([x, JSON.stringify(x.con||null), x.live, x.installed]);
          if(x.con){ x.con.held=false; x.con.running=false; x.con.pending=null; x.con.ran_boot=false; } x.live=false; if(x.kind==="homebrew") x.installed=false; }); });
        /* (the base is the tab with no firmware said: nothing is hidden there - on 13.60 the installers made for 14.xx alone are) */
        window.AFW=""; PHB.fw=PHB.fwSeen=""; phbSecPick("all"); phbPaint(); await new Promise(function(r){ setTimeout(r,120); }); phbPaint();
        var base=document.querySelectorAll("#phbAll .phbtile").length, ffw=["14.42","13.60",""];
        function newer(x){ var sp=phbFwSpans(phbFwRangeFor(x,"PS5",x.version,x.sha256,x.file)), j; if(!sp) return false;
          for(j=0;j<sp.length;j++) if(sp[j][0]<=1360) return false; return true; }
        for(i=0;i<ffw.length;i++){
          window.AFW=ffw[i]; PHB.fw=PHB.fwSeen=ffw[i]; phbSecPick("all"); phbPaint(); await new Promise(function(r){ setTimeout(r,120); }); phbPaint();
          tl=[].slice.call(document.querySelectorAll("#phbAll .phbtile"));
          var hx=PHB.items.filter(function(x){ return phbFwHidden(x); });
          out.push({fw:"free "+ffw[i], base:base, tiles:tl.length, hid:hx.length, newer:hx.filter(newer).length,
                    sh:sh.scrollHeight, ch:sh.clientHeight, sw:sh.scrollWidth, cw:sh.clientWidth,
                    wide:tl.filter(function(t){ return t.scrollWidth>t.clientWidth+1; }).length});
        }
        keep.forEach(function(k){ k[0].con=JSON.parse(k[1]); k[0].live=k[2]; k[0].installed=k[3]; });
        window.AFW=null; PHB.fw="13.60"; PHB.fwSeen="13.60"; phbPaint(); await new Promise(function(r){ setTimeout(r,60); }); return JSON.stringify(out); })()`);
      out.push({ ua, lang, w, h, sec: "(fw)", v: fwm.v, err: fwm.err });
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
          out.push({what:what, start:l1?Math.round(l1.top-r.top):-99, lowest:Math.round(Math.min.apply(null,lows)*10)/10, t:b?b.textContent.length:0, last:Math.round(z.bottom-t.getBoundingClientRect().bottom), grew:t.offsetHeight-h0, open:o1, over:sh.scrollHeight-sh.clientHeight, below:Math.round(r.bottom-z.bottom), seen:!!b && (e===b || b.contains(e)), col:Math.round(t.parentNode.getBoundingClientRect().bottom-t.getBoundingClientRect().bottom), bal:/(^| )(p4|h4)( |$)/.test(document.getElementById("phbAll").className),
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
      /* a D-pad on Get more, once a console kind: the key that presses the button lands on the first tile of the view, which
         shows that it has the focus; Escape, and Back (the controller's Circle), bring it back to the button */
      if (lang === LANGS[0] && w === SIZES[0][0]) {
        const fo = [];
        const key = async (k, c, vk, text) => { await send("Input.dispatchKeyEvent", Object.assign({ type: "keyDown", key: k, code: c, windowsVirtualKeyCode: vk }, text ? { text } : {}));
                                                 await send("Input.dispatchKeyEvent", { type: "keyUp", key: k, code: c, windowsVirtualKeyCode: vk }); };
        for (const [sec, how] of [["all", "Escape"], ["emulators", "Back"], ["games", "Escape"]]) {
          const pre = await run(`(async function(){ [].forEach.call(document.querySelectorAll("#toasts .toast"),function(x){ x.remove(); }); PHB.choice=""; PHB.armTile=null; phbSecPick("${sec}");
            var h=document.getElementById("phbGetHead"); h.focus(); await new Promise(function(r){ setTimeout(r,60); }); return JSON.stringify({on:document.activeElement===h, stack:state.panelStack.join()}); })()`);
          await key("Enter", "Enter", 13, "\r"); await sleep(200);
          const mid = await run(`(function(){ var a=document.activeElement, box=document.getElementById(phbSecNow()==="all"?"phbAll":"phbSecBox"),
              f=[].filter.call(box.querySelectorAll(".phbtile.get"),function(t){ return t.offsetParent!==null; })[0], cs=a?getComputedStyle(a):null;
            return JSON.stringify({view:PHB.getv, sec:phbSecNow(), tile:!!a && a.classList.contains("phbtile") && a.classList.contains("get"), first:!!f && a===f,
              ring:cs?cs.outlineStyle+" "+cs.outlineWidth:"", tip:!!document.querySelector(".tipbox.on")}); })()`);
          if (how === "Escape") await key("Escape", "Escape", 27); else await run(`(function(){ history.back(); return "1"; })()`);
          await sleep(300);
          const end = await run(`(function(){ return JSON.stringify({back:document.activeElement===document.getElementById("phbGetHead"), view:PHB.getv, open:PHB.open, stack:state.panelStack.join()}); })()`);
          fo.push({ what: sec + ", then " + how, pre: pre.v, mid: mid.v, end: end.v });
        }
        out.push({ ua, lang, w, h, sec: "(focus)", v: fo, err: "" });
      }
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
    window.api=function(p){ p=String(p); return Promise.resolve(p.indexOf("/api/payloads/updates")===0?{ok:true,updates:[],items:[]}:p.indexOf("/api/payloads")===0?JSON.parse(JSON.stringify({ok:true,items:FX.items,platform:"PS5",console:"ps5",console_answered:true,api:2,can_drop:true,sig:"s",console_fw:"13.60"})):{}); };
    window.apiAt=function(b,p){ return window.api(p); }; state.consoles=[{id:"ps5",platform:"ps5",name:"PS5"}]; state.consoleById={ps5:state.consoles[0]}; state.games=[FX.game]; PHB.secs={}; try{ localStorage.clear(); }catch(e){}
    await new Promise(function(r){ setLang("${lang}"); setTimeout(r,500); }); openPHB(); await new Promise(function(r){ setTimeout(r,400); });
    phbSecPick("all"); await new Promise(function(r){ setTimeout(r,80); });
    phbGetOpen(true); await new Promise(function(r){ setTimeout(r,120); }); var gs=document.querySelector("#phb .sheet"), gt=document.querySelector("#phbAll .phbtile.get").getBoundingClientRect(), gb=document.getElementById("phbDropBtn"), tab=document.querySelector("#mobNav .on");
    var G={first:Math.round(gt.top), w:Math.round(gt.width), wide:gs.scrollWidth-gs.clientWidth, n:document.querySelectorAll("#phbAll .phbtile.get").length, btn:[gb.offsetWidth,gb.offsetHeight], tab:tab?tab.getAttribute("data-m"):"", head:document.querySelector("#phb .phbhead").offsetHeight}; phbGetOpen(false); await new Promise(function(r){ setTimeout(r,200); }); G.back=!PHB.getv && PHB.open;
    phbSecPick("games"); await new Promise(function(r){ setTimeout(r,200); });
    var x=document.getElementById("phbSecs"), z=x.getBoundingClientRect(), a=x.querySelector(".active").getBoundingClientRect(), hd=document.querySelector("#phbSecBox .phbgh"), rg=document.createRange(); rg.selectNodeContents(hd);
    var q=rg.getBoundingClientRect(), hb=hd.getBoundingClientRect(), tile=document.querySelector("#phb .phbbody:not([hidden]) .phbtile").getBoundingClientRect(), sh=document.querySelector("#phb .sheet");
    return JSON.stringify({get:G, pmob:document.documentElement.classList.contains("pmob"), act:x.querySelector(".active").getAttribute("data-sec"), rows:Math.round(x.offsetHeight/Math.max(1,x.children[0].offsetHeight)), inrow:a.left>=z.left-1&&a.right<=z.right+1,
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
/* a narrow window on a PC, whose scrollbar takes room - in a browser of its own, as the one above hides every scrollbar: the panel's
   header is the same in the main view, in a short section of Get more and in Get more's All, which scrolls - every control in its
   place, Back in the first row. On a phone's screen, in a narrow window (the header's two rows), and in a window narrower than
   1280 or lower than 720 (one row), where the panel can scroll. */
const NARROW = `(async function(){
  window.FX=${JSON.stringify({ items: FX.items })}; API=""; state.onConsole=false; PROFILE.onConsole=false;
  window.api=function(p){ p=String(p); return Promise.resolve(p.indexOf("/api/payloads/updates")===0?{ok:true,updates:[],items:[]}:p.indexOf("/api/payloads")===0?JSON.parse(JSON.stringify({ok:true,items:FX.items,platform:"PS5",console:"ps5",console_answered:true,api:2,can_drop:true,sig:"s",console_fw:"13.60"})):{}); };
  window.apiAt=function(b,p){ return window.api(p); }; state.consoles=[{id:"ps5",platform:"ps5",name:"PS5"},{id:"ps4",platform:"ps4",name:"PS4"}]; state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]}; state.console="ps5"; state.games=[]; PHB.secs={}; try{ localStorage.clear(); }catch(e){}
  await new Promise(function(r){ setLang("__LANG__"); var n=0; (function wait(){ if(pmsLang==="__LANG__"||n++>60) return r(); setTimeout(wait,100); })(); }); openPHB(); await new Promise(function(r){ setTimeout(r,400); });
  PHB.ups=[{id:FX.items[0].id,platform:"PS5",title:"X",have:"1",tag:"2",newer:true,asset:"a.elf"}]; PHB.upsFor=PHB.console; PHB.upsAnswered=true; phbPaint(); phbUpsPaint();
  var sh=document.querySelector("#phb .sheet"), hd=document.querySelector("#phb .phbhead");
  function m(){ var o={head:hd.offsetHeight}, ys={};
    ["backPHB","phbTabs","phbTitle","phbDropBtn","phbGetHead","phbUpdHead","closePHB"].forEach(function(k){ var e=document.getElementById(k), r; if(!e || !e.offsetWidth){ o[k]=null; return; }
      r=e.getBoundingClientRect(); o[k]=[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]; ys[Math.round((r.top+r.height/2)/8)]=1; });
    o.rows=Object.keys(ys).length; return o; }
  var views={main:m()}, bar=0, scrolls=false;
  phbGetOpen(true); await new Promise(function(r){ setTimeout(r,150); });
  /* the short section: the first that does not scroll, so that the scrollbar is there in All and not there in it */
  var secs=phbSecList().map(function(s){ return s.k; }).filter(function(k){ return k!=="all"; }), still=false;
  for(var i=0;i<secs.length && !still;i++){ phbSecPick(secs[i]); await new Promise(function(r){ setTimeout(r,80); }); still=sh.scrollHeight<=sh.clientHeight+1; if(still) views["get:"+secs[i]]=m(); }
  phbSecPick("all"); await new Promise(function(r){ setTimeout(r,80); }); views["get:all"]=m(); bar=sh.offsetWidth-sh.clientWidth; scrolls=sh.scrollHeight>sh.clientHeight+1;
  phbGetOpen(false); await new Promise(function(r){ setTimeout(r,150); }); views.back=m();
  /* 4.0.2: two consoles of one platform, a tab each - in the header's rows, whole, Back still in the first */
  var was=state.consoles; state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",fw:"13.60"},{id:"ps5-1",platform:"ps5",name:"PS5 2",fw:"14.42"},{id:"ps4",platform:"ps4",name:"PS4",fw:"13.52"}];
  phbPaint(); await new Promise(function(r){ setTimeout(r,80); });
  var three=m(), tz=document.getElementById("phbTabs"), tbs=[].slice.call(tz.children), zr=tz.getBoundingClientRect();
  three.words=tbs.map(function(b){ return b.textContent; });
  three.cut=tbs.filter(function(b){ var r=b.getBoundingClientRect(); return b.scrollWidth>b.clientWidth+1 || r.right>zr.right+1 || r.left<zr.left-1 || tz.scrollWidth>tz.clientWidth+1; }).length;
  three.wide=document.querySelector("#phb .phbhead").scrollWidth-document.querySelector("#phb .phbhead").clientWidth;
  state.consoles=was; phbPaint();
  return JSON.stringify({views:views, bar:bar, scrolls:scrolls, still:still, three:three, pmob:document.documentElement.classList.contains("pmob")}); })()`;
const proc2 = spawn(CHROME, ["--headless=new", "--remote-debugging-port=" + PORT2, "--user-data-dir=" + PROF + "-bars",
  "--allow-file-access-from-files", "--no-first-run", "--disable-gpu", "about:blank"], { stdio: "ignore" });
const ws2 = new WebSocket(await getWs(PORT2));
await new Promise((r) => (ws2.onopen = r));
let id2 = 0; const pend2 = new Map();
ws2.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend2.has(d.id)) { pend2.get(d.id)(d); pend2.delete(d.id); } };
const send2 = (method, params = {}) => new Promise((r) => { const i = ++id2; pend2.set(i, r); ws2.send(JSON.stringify({ id: i, method, params })); });
await send2("Page.enable"); await send2("Runtime.enable");
await send2("Emulation.setUserAgentOverride", { userAgent: UA.pc });
for (const [w, h, langs] of [[390, 844, ["en", "de", "ru"]], [360, 740, ["en", "de", "ru"]], [700, 900, ["en", "de"]], [740, 900, ["en", "de"]],
                              [1000, 800, ["en"]], [1280, 600, ["en"]]]) for (const lang of langs) {
  await send2("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  await send2("Page.navigate", { url }); await sleep(900);
  const r = await send2("Runtime.evaluate", { expression: NARROW.split("__LANG__").join(lang), awaitPromise: true, returnByValue: true });
  let v = null; try { v = JSON.parse(r.result.result.value); } catch (e) {}
  out.push({ ua: "narrow", lang, w, h, sec: "(narrow)", v, err: v ? "" : JSON.stringify(r.result || r).slice(0, 400) });
  if (SHOTS && lang === "en") {
    await send2("Runtime.evaluate", { expression: `(async function(){ phbGetOpen(true); await new Promise(function(r){ setTimeout(r,150); }); phbSecPick("all"); await new Promise(function(r){ setTimeout(r,80); }); return 1; })()`, awaitPromise: true });
    const p = await send2("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(SHOTS.dir + "/narrow-getall-" + lang + "-" + w + ".png", Buffer.from(p.result.data, "base64"));
  }
}
ws2.close();
const gone2 = new Promise((r) => proc2.on("exit", r));
proc2.kill();
await Promise.race([gone2, sleep(5000)]);
fs.writeFileSync(OUTF, JSON.stringify(out));
ws.close();
const gone = new Promise((r) => proc.on("exit", r));
proc.kill();
await Promise.race([gone, sleep(5000)]);
process.exit(0);
"""


# the stems the PS5's own build embeds (its bundle header), for names_only below
_EMBEDDED = set(re.findall(r'"payloads/(?:fw14/)?([A-Za-z0-9_.-]+?)\.elf(?:\.z)?"',
                           io.open(os.path.join(ROOT, "ps5-app", "onconsole", "payload_bundle.h"), encoding="utf-8").read()))


def audit_items():
    """The fullest PS5 tab there can be: every shipped entry for it, here and on the console - 45 tiles - each with
    the lines a tile can carry (a version, what is left to do, what it emulates or needs)."""
    out, n = [], 0

    def names_only(c):
        """4.0.2: an entry that only names a file (ElKerninoStuff, the El Nino installer) - never offered or carried.
        (4.0.3: nor embedded - ShadowMountPlus, Payload Manager, OnionHEN and the WebKit installer name the PS5 now, and the
        PS5's own build carries them: sync_payload_bins rows them by their bundle row.)"""
        fa = str(c.get("file_as") or "")
        built = c.get("_key") in _EMBEDDED or (fa.endswith(".elf") and fa[:-4] in _EMBEDDED)
        return bool(c.get("marker") and c.get("repo") and c.get("platform") and not built and not any(
            c.get(f) for f in ("catalog", "retired", "local_only", "ours", "place", "bundled")))
    # (those last, so that every other entry keeps the place - and the every-4th pattern - it had before them)
    order = [(k, key, c) for k in ("payloads", "homebrews") for key, c in CUR[k].items() if not names_only(dict(c, _key=key))]
    order += [(k, key, c) for k in ("payloads", "homebrews") for key, c in CUR[k].items() if names_only(dict(c, _key=key))]
    for kind, key, c in order:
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


def narrow_faults(v, lang, w):
    """What is wrong with the panel's header in a narrow window whose scrollbar takes room: it is the same in the main view, in a
    short section of Get more and in Get more's All (which scrolls), Back is in the first row, and in a language whose words fit,
    two rows hold it all. A screen 640px wide or less is a phone's (pmob), a wider one a PC's window."""
    if v["pmob"] != (w <= 640) or v["bar"] < 8 or not v["scrolls"] or not v.get("still"):
        return ["Get more's All does not scroll beside a scrollbar that takes room, or its short section does too - nothing was measured %r" % v]
    out, vs = [], v["views"]
    main = vs["main"]
    moved = dict((k, [c for c in sorted(main) if r.get(c) != main[c]]) for k, r in vs.items() if r != main)
    if moved:
        out.append("the header, or a control in it, moves when Get more's All fills the sheet %r" % {"moved": moved, "main": main, "all": vs.get("get:all")})
    b, c = main.get("backPHB"), main.get("closePHB")
    if not b or not c or abs((b[1] + b[3] / 2.0) - (c[1] + c[3] / 2.0)) > 2:
        out.append("Back is not in the first row, beside Close %r" % main)
    if lang != "ru" and main["rows"] > 2:
        out.append("the header takes %d rows %r" % (main["rows"], main))
    # 4.0.2: two consoles of one platform, a tab each - whole, Back still beside Close, in the header's two rows in a PC's window
    # (a phone's, whose page scrolls, may take a third for the third tab)
    t3 = v.get("three") or {}
    b3, c3 = t3.get("backPHB"), t3.get("closePHB")
    if (t3.get("words") != ["PS5 \u00b7 13.60", "PS5 2 \u00b7 14.42", "PS4"] or t3.get("cut") or t3.get("wide", 1) > 0
            or (lang != "ru" and t3.get("rows", 9) > (3 if v["pmob"] else 2)) or not b3 or not c3
            or abs((b3[1] + b3[3] / 2.0) - (c3[1] + c3[3] / 2.0)) > 2):
        out.append("two consoles of a platform: not a tab each, whole, in the header's rows with Back beside Close %r" % t3)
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
    ups[0].update(have="v1.004.003", tag="v1.004.004", prerelease=True, local={"name": "LeonidaMenu_v0.6"})
    drops = [{"name": "a-long-file-name-of-a-release_v1.004.003.zip", "platform": "PS5", "why": "phb_drop_older",
              "args": {"file": "a-long-file-name-of-a-release_v1.004.003.zip", "name": "A Payload With A Name", "ver": "v1.004.003", "have": "v1.004.004", "console": "PS5"}}] * 6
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
    src = (AUDIT_JS.replace("__CHROME__", json.dumps(chrome)).replace("__FX__", json.dumps({"items": items, "game": game, "game2": game2, "ups": ups, "ones": ones(items), "again": again, "note": note, "drops": drops}))
           .replace("__SIZES__", json.dumps([[int(n) for n in z.split("x")] for z in _opt("--sizes").split(",")]) if _opt("--sizes")
                    else "[[1280,720],[1440,810]]" if quick else "[[1280,720],[1366,768],[1440,810],[1920,945],[1920,1080]]")
           .replace("__LANGS__", json.dumps(_opt("--langs").split(",")) if _opt("--langs")
                    else '["en","ru"]' if quick else '["en","de","el","ru","ja"]')
           .replace("__UAS__", '["ps5"]' if quick else '["ps5","ps4","pc"]')
           .replace("__SHOTS__", json.dumps({"ua": "ps5", "lang": "en", "w": 1280, "dir": shots.replace("\\", "/")} if shots else None)))
    io.open(js, "w", encoding="utf-8").write(src)
    import socket
    ports = []
    for _ in range(2):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        ports.append(s.getsockname()[1])
        s.close()
    t0 = time.time()
    r = subprocess.run(["node", js, page_path, os.path.join(tmp, "prof"), outf, str(ports[0]), str(ports[1])],
                       capture_output=True, encoding="utf-8", errors="replace", timeout=2400)
    if r.returncode != 0 or not os.path.isfile(outf):
        print("test_phb_sections --audit: the audit did not run - %s" % (r.stderr or r.stdout)[:800])
        return 1
    rows = json.load(io.open(outf, encoding="utf-8"))
    bad, tight, seen, tops, grew, nones, nrows, nfocus, nnarrow, ntabs, nfw = [], [], {}, {}, [0], 0, 0, set(), set(), 0, 0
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
                if d["wide"] > 0 or d["notes"] != 5 or not d["loc"]:
                    bad.append("%s: %s - the Updates folder's rows and notes run wide, or are not there %r" % (at, d["what"], d))
            continue
        if x["sec"] == "(files)":
            if v["show"] < 100 or v["off"] or not all(0 <= v[k] <= 12 for k in ("l", "rr", "t", "b")) or v["cut"] > 1:
                bad.append("%s: what is said over the panel does not cover its body, or is cut %r" % (at, v))
            if max(v["grew"]) > 0:
                bad.append("%s: a tile of Get more that asks or works is taller than it was %r" % (at, v))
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
                # (4.0.2) IN THE LAST ROW: of the panel - or, where phbBalance gave the fuller column four tiles a row and the other
                # column now ends lower, of its own column (the lowest a payload's tile is drawn)
                lastrow = d["last"] <= 60 or (d.get("bal") and d.get("col", 99) <= 2)
                if not d["seen"] or not d["toast"] or (not lastrow and not d["what"].startswith(("plain", "corner"))):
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
        if x["sec"] == "(focus)":
            nfocus.add(x["ua"])
            for d in v:
                p, m, e = d["pre"] or {}, d["mid"] or {}, d["end"] or {}
                if not p.get("on") or not m.get("view") or not m.get("tile") or not m.get("first") or str(m.get("ring", "none")).startswith("none"):
                    bad.append("%s: %s - a D-pad does not land on the first tile of Get more, or it does not show %r" % (at, d["what"], d))
                if not e.get("back") or e.get("view") or not e.get("open") or e.get("stack") != p.get("stack"):
                    bad.append("%s: %s - it does not come back to Get more in the main view %r" % (at, d["what"], d))
            if len(v) != 3:
                bad.append("%s: not the three ways into Get more and out asked for %r" % (at, v))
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
        if x["sec"] == "(fw)":
            nfw += 1
            for d in v:
                if str(d["fw"]).startswith("free "):
                    # (4.0.3) nothing held there: 14.42 takes away what it is known not to take, and only that; 13.60 only what is made
                    # for newer firmware alone; not said, nothing - the base is that tab
                    f = d["fw"][5:]
                    if (d["tiles"] != d["base"] - d["hid"] or (f == "14.42" and d["hid"] < 5) or (f == "13.60" and d["hid"] != d["newer"])
                            or (not f and d["hid"]) or d["sh"] > d["ch"] + 1 or d["sw"] > d["cw"] + 1 or d["wide"]):
                        bad.append("%s: a console on firmware %s that holds none of it - the tiles do not fall by exactly what that firmware "
                                   "is known not to take, or the panel scrolls or runs wide %r" % (at, f or "not said yet", d))
                    continue
                if d["grew"] > 1 or d["sw"] > d["cw"] + 1 or d["wide"] or d["said"] < 5:
                    bad.append("%s: a console on firmware %s - the panel is taller than on 13.60, runs wide, or says nothing of what does not fit %r" % (at, d["fw"] or "not said yet", d))
            if len([d for d in v if str(d["fw"]).startswith("free ")]) != 3:
                bad.append("%s: the tab that holds none of it was not measured on 14.42, 13.60 and not said %r" % (at, v))
            continue
        if x["sec"] == "(tabs)":
            ntabs += 1
            if (v["words"] != ["PS5 \u00b7 13.60", "PS5 2 \u00b7 14.42", "PS4"] or v["cut"] or v["hover"] > 0 or v["lap"] or v["head"] > 60
                    or v["grew"] > 1 or v["hgrew"] > 1):
                bad.append("%s: two consoles of a platform - the header is not one row with a tab each, whole, or the panel is taller for it %r" % (at, v))
            continue
        if x["sec"] == "(narrow)":
            nnarrow.add((x["w"], x["h"], x["lang"]))
            bad += ["%s: %s" % (at, f) for f in narrow_faults(v, x["lang"], x["w"])]
            continue
        if x["sec"] == "(phone)":
            if not v["pmob"] or v["act"] != "games" or v["rows"] != 1 or not v["inrow"] or not v["fade"] or v["wide"] > 1:
                bad.append("%s: the sections are not one row with the one shown in it %r" % (at, v))
            if abs(v["head"]) > 1:
                bad.append("%s: a game's heading does not start where the language does %r" % (at, v))
            g = v["get"]
            if g["n"] < 30 or g["wide"] > 1 or g["first"] > (0.46 if v["vh"] < 500 else 0.32) * v["vh"] or min(g["btn"]) < 30 or g["tab"] != "phb" or not g["back"] or (x["w"] < 500 and g["w"] < x["w"] - 60):
                bad.append("%s: Get more is not one column of the same tiles, or not a page of its tab %r" % (at, g))
            if v["first"] > (0.46 if v["vh"] < 500 else 0.32) * v["vh"]:
                bad.append("%s: the first tile is %dpx down a screen of %d" % (at, v["first"], v["vh"]))
            continue
        tops.setdefault((x["ua"], x["lang"], x["w"]), {})[x["sec"]] = (v["stop"], v["top"])
        seen.setdefault((x["ua"], x["lang"], x["w"]), {})[x["sec"]] = v["tiles"]
        if v["act"] != x["sec"].replace("get:", "") or (v["gets"] > 0) != x["sec"].startswith("get:") or (v["gets"] and v["gets"] != v["tiles"]):
            bad.append("%s: not the section asked for %r" % (at, v))
        if v["sh"] > v["ch"] + 1:
            bad.append("%s: the panel scrolls by %dpx" % (at, v["sh"] - v["ch"]))
        if v["sw"] > v["cw"] + 1 or v["sover"] > 1 or v["wide"]:
            bad.append("%s: it runs wide %r" % (at, v))
        if v["hover"] > 0 or v["lap"] or (x["ua"] == "pc") != bool(v["files"]) or v["title"] < 60 or v["head"] > 60:
            bad.append("%s: the header is not one row with a title and its buttons - the one for files at a PC alone %r" % (at, v))
        if v["low"] < 44:
            bad.append("%s: a tile of %dpx" % (at, v["low"]))
        if v["rows"] != 1 or v["actCut"] > 1:
            bad.append("%s: the strip is not one row with the whole name of the section shown %r" % (at, v))
        tight.append((v["max"] - v["sh"], at, v["tiles"], v["cut"]))
    if nones < 9 + len(seen):
        bad.append("the one-line rows were drawn on %d screens, not on every one" % nones)
    if nrows < 6 + len(seen):
        bad.append("an open tile was measured on %d screens, not on every one" % nrows)
    if ntabs < len(seen):
        bad.append("two consoles of a platform were measured on %d screens, not on every one" % ntabs)
    if nfw < len(seen):
        bad.append("a console on 14.42, and one that has not said its firmware, were measured on %d screens, not on every one" % nfw)
    if len(nnarrow) < 12 or len([n for n in nnarrow if n[0] > 640]) < 6:
        bad.append("a narrow window with a scrollbar was measured on %r, not on its twelve screens - six of them a PC's window" % sorted(nnarrow))
    if nfocus != set(x["ua"] for x in rows if x["ua"] not in ("phone", "narrow")):
        bad.append("a D-pad on Get more was tried on %s, not on every kind of screen" % sorted(nfocus))
    for k, secs in seen.items():
        for pre, least in (("", 45), ("get:", 38)):
            part = {s: n for s, n in secs.items() if s.startswith("get:") == bool(pre)}
            if part.get(pre + "all", 0) < least or sum(n for s, n in part.items() if s != pre + "all") != part.get(pre + "all"):
                bad.append("%s: the tiles do not add up %r" % (k, part))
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
# --audit-lib: SORT: FORMAT ON SCREEN (4.0.4, CONTRACT C1) - headless Chrome over the page's own cards and select
# =================================================================================================
# Every kind of file under every badge a card can carry (installed, update, get, a stick's drive, another PC's name), drawn
# by renderGrid sorted by format and by name, in the 25 languages, on a phone's screens (a touch screen shows the chips
# all the time), a PC's windows from 620 to 1920, a PS5 and a PS4: no chip under its badge, no chip cut short, nothing
# outside its cover, and a card as high, its chips where they are, sorted either way; the sort select no wider with
# Format than without it, and on the platform buttons' row. And sorted by format every card's chip
# drawn with no cursor or focus on it, sorted by name none where the touch rule does not show them all; the game
# panel's Format pill, as openDrawer draws it for an installed app and a folder, whole and filling at most three quarters
# of its box - the consoles' fonts are not the Chrome measured here.
AUDIT_LIB_JS = r"""
import { spawn } from "node:child_process";
import fs from "node:fs";
const [,, PAGE, PROF, OUTF, PORT, CHROME] = process.argv;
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
             ps4: "Mozilla/5.0 (PlayStation 4 13.52) AppleWebKit/605.1.15 (KHTML, like Gecko)",
             phone: "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Mobile Safari/537.36" };
const url = "file:///" + PAGE.replace(/\\/g, "/").replace(/ /g, "%20");
const RUNS = __RUNS__;
const LANGS = __LANGS__;
const out = [];
await send("Page.enable");
await send("Runtime.enable");
for (const [ua, w, h, mobile] of RUNS) {
  await send("Emulation.setUserAgentOverride", { userAgent: UA[ua] });
  await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile });
  await send("Emulation.setTouchEmulationEnabled", { enabled: !!mobile, maxTouchPoints: mobile ? 5 : 0 });
  await send("Page.navigate", { url });
  await sleep(1200);
  for (const lang of LANGS) {
    const expr = `(async function(){
      await new Promise(function(r){ setLang(${JSON.stringify(lang)}); var n=0;
        (function wait(){ if(pmsLang===${JSON.stringify(lang)}||n++>80) return r(); setTimeout(wait,100); })(); });
      var kinds=[["pkg",{base:[{file:"G.pkg",format:"pkg",kind:"base",install_key:"k"}]}],
                 ["ffpfsc",{format:"ffpfsc",lane:"mount",base:[{file:"G.ffpfsc",format:"ffpfsc",kind:"backup",install_key:"k"}]}],
                 ["ffpfs",{format:"ffpfs",lane:"mount",base:[{file:"G.ffpfs",format:"ffpfs",kind:"backup",install_key:"k"}]}],
                 ["ffpkg",{format:"ffpkg",lane:"mount",base:[{file:"G.ffpkg",format:"ffpkg",kind:"backup",install_key:"k"}]}],
                 ["exfat",{format:"exfat",lane:"mount",base:[{file:"G.exfat",format:"exfat",kind:"backup",install_key:"k"}]}],
                 ["folder",{format:"folder",lane:"mount",base:[{file:"G",format:"folder",kind:"backup",is_dir:true,install_key:"k"}]}],
                 ["app",{format:"PS5 app",lane:"installed",base:[]}],
                 ["plat",{base:[{file:"G.pkg",format:"pkg",kind:"base",install_key:"k"}],platform:"BACKUP"}]];
      var badges=[["inst",{on_console:true,installed_version:"01.00"}],
                  ["upd",{on_console:true,installed_version:"01.00",updates:[{file:"U-A0200.pkg",kind:"update",version:"02.00",install_key:"u"}]}],
                  ["get",{}], ["usb",{removable:true,source_label:"USB0",runs_in_place:true}],
                  ["peer",{remote:true,source_pc:"LIVING-ROOM"}]];
      var games=[], n=0;
      kinds.forEach(function(k){ badges.forEach(function(b){
        var g={title_id:"PPSA0"+(1000+n),name:"Game "+(n++),platform:"PS5",size:1e9,updates:[],dlc:[],cheats:[]}, p;
        for(p in k[1]) g[p]=JSON.parse(JSON.stringify(k[1][p])); for(p in b[1]) g[p]=JSON.parse(JSON.stringify(b[1][p]));
        g._k=k[0]; g._b=b[0]; games.push(g); }); });
      state.onConsole=false; state.consoles=[]; state.installed=new Set(); state.running="";
      state.games=games; state.filter="all"; state.plat="all"; state.search="";
      VIRT.min=100000;
      function measure(sortBy){
        state.sort=sortBy; renderGrid(true);
        var rtl=document.documentElement.dir==="rtl", cards=document.querySelectorAll("#grid .card"), all=[], tops={}, hs={};
        /* (4.0.4) the chips drawn with no cursor and no focus on any card: their computed opacity */
        var chips=0, drawn=0;
        if(document.activeElement && document.activeElement.blur) document.activeElement.blur();
        for(var i=0;i<cards.length;i++){
          var c=cards[i], g=c._g, pl=c.querySelector(".plat"), bd=c.querySelector(".badge"), cr=c.getBoundingClientRect();
          var vr=c.querySelector(".cover").getBoundingClientRect(); hs[Math.round(cr.height*10)/10]=1;
          if(pl){ chips++; if(parseFloat(getComputedStyle(pl).opacity)>=0.99) drawn++; }
          if(!pl||!bd) continue;
          var a=pl.getBoundingClientRect(), b=bd.getBoundingClientRect();
          tops[Math.round((a.top-vr.top)*10)/10+"/"+Math.round((b.top-vr.top)*10)/10]=1;
          all.push({k:g._k,b:g._b,gap:Math.round((rtl?(a.left-b.right):(b.left-a.right))*10)/10,chip:pl.textContent,badge:bd.textContent,
                    pw:Math.round(a.width),bw:Math.round(b.width),cw:Math.round(cr.width),cut:pl.scrollWidth>pl.clientWidth+1,
                    inside:(a.left>=vr.left-0.5&&a.right<=vr.right+0.5&&b.left>=vr.left-0.5&&b.right<=vr.right+0.5)});
        }
        all.sort(function(x,y){ return x.gap-y.gap; });
        return {n:all.length, min:all.length?all[0].gap:null, worst:all.slice(0,2),
                cut:all.filter(function(x){ return x.cut; }).slice(0,2), outside:all.filter(function(x){ return !x.inside; }).slice(0,2),
                tops:Object.keys(tops).sort(), heights:Object.keys(hs).sort(), chips:chips, drawn:drawn,
                touch:!!(window.matchMedia && matchMedia("(pointer:coarse)").matches) &&
                      !document.documentElement.classList.contains("ps5")};
      }
      var fmt=measure("format"), nm=measure("name");
      var sel=document.getElementById("sort"), plat=document.getElementById("plat"), selW=sel.getBoundingClientRect().width;
      var opt=sel.querySelector('option[value="format"]'), keep=sel.value, selW0=selW;
      if(opt){ sel.value="name"; opt.parentNode.removeChild(opt); selW0=sel.getBoundingClientRect().width; sel.appendChild(opt); sel.value=keep; }
      var row=sel.parentNode, sr=sel.getBoundingClientRect(), pr=plat.getBoundingClientRect();
      /* (4.0.4) THE GAME PANEL'S FORMAT PILL, as openDrawer draws it for an installed app and a folder - the
         two words the reader's language says: its word whole, and the box it may take (max-width) not filled */
      var pills=[];
      [["app",{format:"PS5 app",lane:"installed",base:[],on_console:true,installed_version:"01.00"}],
       ["folder",{format:"folder",lane:"mount",base:[{file:"G",format:"folder",kind:"backup",is_dir:true,install_key:"k"}]}]
      ].forEach(function(k){
        var g={title_id:"PPSA0"+(2000+pills.length),name:"Pill "+k[0],platform:"PS5",size:1e9,updates:[],dlc:[],cheats:[]}, p, i, hit=null;
        for(p in k[1]) g[p]=JSON.parse(JSON.stringify(k[1][p]));
        state.games=games.concat([g]);
        try{ openDrawer(g); }catch(e){ pills.push({k:k[0],err:"openDrawer threw "+String(e&&e.message||e)}); return; }
        var ps=document.querySelectorAll("#dchips .dpill");
        for(i=0;i<ps.length;i++){ var b=ps[i].querySelector("b"); if(b && b.textContent===t("gp_pill_format")) hit=ps[i]; }
        if(!hit){ pills.push({k:k[0],err:"no Format pill"}); return; }
        var it=hit.querySelector("i");
        pills.push({k:k[0],word:it.textContent,sw:it.scrollWidth,cw:it.clientWidth,
                    max:Math.round((parseFloat(getComputedStyle(it).maxWidth)||0)*10)/10,cut:it.scrollWidth>it.clientWidth+1});
      });
      try{ closeTopPanel(); }catch(e){}
      state.games=games;
      return JSON.stringify({lang:pmsLang, pmob:document.documentElement.classList.contains("pmob"), fmt:fmt, name:nm,
        sel:{w:Math.round(selW*10)/10, w0:Math.round(selW0*10)/10, format:!!opt, sameLine:Math.abs(sr.top-pr.top)<4,
             overflow:row.scrollWidth>row.clientWidth+1}, pills:pills});
    })()`;
    const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    const v = r.result && r.result.result && r.result.result.value;
    let parsed = null;
    try { parsed = (typeof v === "string") ? JSON.parse(v) : null; } catch (e) { parsed = null; }
    out.push({ ua, w, h, lang, v: parsed, err: parsed ? "" : JSON.stringify(r.result || r).slice(0, 400) });
  }
}
fs.writeFileSync(OUTF, JSON.stringify(out));
ws.close();
const gone = new Promise((r) => proc.on("exit", r));
proc.kill();
await Promise.race([gone, sleep(5000)]);
process.exit(0);
"""
LIB_AUDIT_RUNS = [["phone", 375, 812, True], ["phone", 390, 844, True], ["phone", 600, 960, True], ["phone", 768, 1024, True],
                  ["pc", 620, 900, False], ["pc", 900, 800, False], ["pc", 1280, 720, False], ["pc", 1366, 768, False],
                  ["pc", 1920, 1080, False], ["ps5", 1280, 720, False], ["ps5", 1920, 1080, False],
                  ["ps4", 1280, 720, False], ["ps4", 1920, 1080, False]]


def lib_audit_faults(rows):
    """What --audit-lib finds wrong, one line each."""
    bad = []
    for x in rows:
        v, at = x["v"], "%s %s %dx%d" % (x["ua"], x["lang"], x["w"], x["h"])
        if not v:
            bad.append("%s: no answer %s" % (at, x["err"]))
            continue
        if v["lang"] != x["lang"] or not v["sel"]["format"] or not v["fmt"]["n"]:
            bad.append("%s: not the page asked for (language %s, the Format option %s, %d chips)" % (at, v["lang"], v["sel"]["format"], v["fmt"]["n"]))
            continue
        s = v["sel"]
        if s["w"] > s["w0"] + 0.5:
            bad.append("%s: the sort select is %.1fpx wider with Format than without it (%.1f -> %.1f)" % (at, s["w"] - s["w0"], s["w0"], s["w"]))
        if not s["sameLine"] or (s["overflow"] and not v["pmob"]):
            bad.append("%s: the sort select is not on the platform buttons' row %r" % (at, s))
        for k, words in (("fmt", "sorted by format"), ("name", "sorted by name")):
            m = v[k]
            if m["min"] is not None and m["min"] < 4:
                bad.append("%s (%s): a chip is drawn under its badge - %r" % (at, words, m["worst"][0]))
            if m["cut"]:
                bad.append("%s (%s): a chip is cut short - %r" % (at, words, m["cut"][0]))
            if m["outside"]:
                bad.append("%s (%s): a chip or a badge is outside its cover - %r" % (at, words, m["outside"][0]))
        if v["fmt"]["heights"] != v["name"]["heights"] or v["fmt"]["tops"] != v["name"]["tops"]:
            bad.append("%s: sorted by format a card is another height, or its chips are elsewhere %r" % (
                at, (v["fmt"]["heights"], v["name"]["heights"], v["fmt"]["tops"], v["name"]["tops"])))
        # (4.0.4) sorted by format every card says its format, with no cursor or focus on it; sorted by name a
        # chip waits for the cursor or the focus as before - but where the touch rule shows them all (`touch`: a coarse
        # pointer, and not a console's profile). This Chrome reports a coarse pointer on every screen once a phone's touch
        # was emulated, the PCs' included: there the consoles' screens are the ones that show the difference.
        f, n_ = v["fmt"], v["name"]
        if not f.get("chips") or f.get("drawn") != f.get("chips"):
            bad.append("%s (sorted by format): %s of %s chips drawn - every card says its format" % (
                at, f.get("drawn"), f.get("chips")))
        if not n_.get("touch") and n_.get("drawn"):
            bad.append("%s (sorted by name): %d of %d chips drawn with no cursor or focus on their card" % (
                at, n_.get("drawn"), n_.get("chips")))
        # (4.0.4) the game panel's Format pill: whole, and with a quarter of its box to spare - the consoles
        # draw with fonts of their own, and Chrome's are what is measured here
        for p in v.get("pills") or [{"k": "?", "err": "nothing measured"}]:
            if p.get("err"):
                bad.append("%s: the game panel's Format pill (%s): %s" % (at, p["k"], p["err"]))
            elif p["cut"] or not p["max"] or p["sw"] > 0.75 * p["max"]:
                bad.append("%s: the game panel's Format pill cuts %r short, or fills more than three quarters of its box "
                           "(%dpx of %.1fpx)" % (at, p["word"], p["sw"], p["max"]))
    return bad


def audit_lib(page_path):
    chrome = next((c for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                               r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                               r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.isfile(c)), None)
    if not chrome:
        print("test_phb_sections --audit-lib: no Chrome or Edge on this PC - nothing measured")
        return 2
    langs = _opt("--langs").split(",") if _opt("--langs") else (
        ["en"] + sorted(f[:-3] for f in os.listdir(os.path.join(os.path.dirname(page_path), "lang")) if f.endswith(".js")))
    tmp = tempfile.mkdtemp(prefix="pms-lib-audit-")
    js, outf = os.path.join(tmp, "audit_lib.mjs"), os.path.join(tmp, "out.json")
    io.open(js, "w", encoding="utf-8").write(AUDIT_LIB_JS.replace("__RUNS__", json.dumps(LIB_AUDIT_RUNS))
                                             .replace("__LANGS__", json.dumps(langs)))
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))                   # a free port of this run's own for Chrome's debugger
    port = s.getsockname()[1]
    s.close()
    t0 = time.time()
    r = subprocess.run(["node", js, page_path, os.path.join(tmp, "prof"), outf, str(port), chrome],
                       capture_output=True, encoding="utf-8", errors="replace", timeout=1800)
    if r.returncode != 0 or not os.path.isfile(outf):
        print("test_phb_sections --audit-lib: the audit did not run - %s" % (r.stderr or r.stdout)[:800])
        return 1
    rows = json.load(io.open(outf, encoding="utf-8"))
    bad = lib_audit_faults(rows)
    good = [x for x in rows if x["v"] and x["v"]["fmt"]["min"] is not None]
    tight = min(good, key=lambda x: x["v"]["fmt"]["min"]) if good else None
    print("test_phb_sections --audit-lib: %d screens (%d languages) measured in %.0f s%s" % (
        len(rows), len(langs), time.time() - t0,
        ("; the tightest chip and badge (%s %s %dx%d, %r beside %r) are %.1fpx apart" % (
            tight["ua"], tight["lang"], tight["w"], tight["h"], tight["v"]["fmt"]["worst"][0]["chip"],
            tight["v"]["fmt"]["worst"][0]["badge"], tight["v"]["fmt"]["min"])) if tight else ""))
    for b in bad[:40]:
        print("  FAIL: " + b)
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print("test_phb_sections --audit-lib: %s" % ("FAIL (%d)" % len(bad) if bad else
                                                  "OK - every chip whole and beside its badge, the select as wide as before; "
                                                  "sorted by format every chip drawn; the Format pill whole, with room"))
    return 1 if bad else 0


# =================================================================================================
def main():
    args = sys.argv[1:]
    path = os.path.abspath(args[args.index("--page") + 1]) if "--page" in args else PAGE
    if "--audit-lib" in args:
        return audit_lib(path)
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
        # (4.0.2: the console these cases are about has said its firmware, 13.60 - where every tile is 4.0.1's)
        return 'PHB.fw="13.60";\n' + "".join("var %s=%s;\n" % (k, json.dumps(v)) for k, v in kw.items())

    stubs = "function isOrphanAddon(){ return false; } function gridStateOf(){ return 'inst'; } function isOnPC(){ return true; } function isRemovable(){ return false; }\n"
    # (4.0.4, C1-C2: the library's Format and Size sorts read libFmtKey and libSizeKey, which the page keeps beside them)
    check("sections, the name key and the one sort", page, html, J(FX=fx, CAT=cat, NAMES=names) + TABLES,
          lambda o: judge_tables(o, fx, py, cat, names), P_TABLES,
          fns=["visibleGames", "libFmtKey", "libFileExt", "libSizeKey", "updOnly"], vs=["MOUNT_FMTS", "LIB_FMT_RANK"], pre=stubs)
    # (4.0.4, C1-C2) Sort: Format on the cards and in the game's panel, the memo, the sort remembered on this device
    check("Sort: Format", page, html, J(FX=fx) + LIBFMT, lambda o: judge_libfmt(o, fx, en), P_LIBFMT,
          fns=LIBFMT_FNS, vs=["MOUNT_FMTS", "LIB_FMT_RANK"], raw=[libfmt_pill, libfmt_state, libfmt_wiring, libfmt_html,
                                                                  libfmt_css],
          pre=LIBFMT_PRE)
    widths = sort_widths(os.path.join(ROOT, "web", "lang"), en)
    # (4.0.4) CHARACTERS, and it says so: it claimed the select does not widen, which only pixels can tell -
    # Arabic sits exactly at the limit, and Hungarian's equal counts were 7px wider. --audit-lib measures the select.
    ok(len(widths) == 25 and not sort_too_wide(widths), "Sort: Format: in every language no more characters than the "
       "longest sort the select already offered (characters, not pixels - --audit-lib measures the select's width)",
       sort_too_wide(widths))
    ok(sort_too_wide(dict(widths, de=(widths["de"][1] + 1, widths["de"][1]))) != [] and
       sort_too_wide(dict(widths, ja=(0, widths["ja"][1]))) != [],
       "...and the check notices one that is longer, or missing")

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
          lambda o: judge_strip(o, fx, len(items), en), P_STRIP)
    games = [i for i in items if i.get("game")]
    check("the Games", page, html, J(FX=fx, ITEMS=games, LIB=GTA_LIB) + GAMES, lambda o: judge_games(o, fx), P_GAMES,
          pre="var openDrawer, closeTopPanel;\n")
    check("a game opened from its heading", page, html, HIST, judge_hist, P_HIST, fns=["pushPanel", "closeTopPanel", "armRootHistory"],
          vs=["_panelSwap", "_panelSkip", "_rootArmed"], raw=[popstate],
          pre="var openDrawer; function virtOnScroll(){} function _showDrawer(){} function cmIsOpen(){ return false; } function cmClose(){}\n")

    # What Get more offers: every entry, some of them in the folder already.
    offers = []
    for n, i in enumerate(audit_items()):
        # (4.0.3: ShadowMountPlus stays here wherever the list puts it - the way back is asked in its section, mounts, which needs a
        # tile of the main view; the entries 4.0.3 adds moved every place after them)
        if (n % 4 or i.get("source_only")) and i["id"] != "shadowmountplus":
            for k in ("path", "con", "version"):
                i.pop(k, None)
            i.update(have=False, here=False, offer=True, live=None, installed=None)
        offers.append(only_its_user(i) if i["id"] == "leonidaloader" else i)
    # (4.0.2: on the 13.60 these cases are about, an entry made for newer firmware only - ElKerninoStuff and the El Nino
    # installer, 14.00-14.42 - is listed dimmed and offered to nobody, so the badge does not count it)
    def newer_only(i):
        r = i.get("fw_range")
        r = r.get("PS5") if isinstance(r, dict) else r
        lows = [x.split("-")[0].strip() for x in str(r or "").split(",") if x.strip()]
        return bool(lows) and all(lo and float(lo) > 13.60 for lo in lows)
    missing = [i for i in offers if not i["have"] and i.get("repo") and not i.get("ours") and not i.get("local_only") and not i.get("source_only")
               and not newer_only(i)]
    there = next(i for i in offers if i["have"] and i["kind"] == "homebrew" and i["con"]["installed"] and i.get("repo"))["id"]
    emu = next(i for i in offers if not i["have"] and i.get("emulates") and i.get("repo"))
    fresh = next(i for i in missing if i["id"] in GTA)
    check("Get more", page, html, J(ITEMS=offers, LIB=GTA_LIB, THERE=there, EMU=emu["id"], FRESH=fresh["id"]) + GETS,
          lambda o: judge_gets(o, len(missing), dict(fresh, there=there), emu["emulates"]), P_GETS, pre="var dismissPanel;\n")
    check("the way into Get more and back", page, html, GETHIST, judge_gethist, P_GETHIST, fns=["closeTopPanel", "armRootHistory", "dismissPanel", "phbClose"],
          vs=["_panelSwap", "_panelSkip", "_rootArmed"], raw=[popstate, panel_handlers, lambda p: "pushPanel=" + p.fn("pushPanel") + ";"],
          pre="var _focusInto, _focusBack; function virtOnScroll(){} function _showDrawer(){} function cmIsOpen(){ return false; } function cmClose(){}\n")
    check("files of one's own", page, html, DROP, judge_drop, P_DROP, vs=["PHB_DROP_MAX", "PHB_DROP_WORKING", "PHB_DROP_WARN"], pre=DROP_PRE)
    check("a drop's own rows", page, html, DROPNEWS, judge_dropnews, P_DROPNEWS, vs=["PHB_DROP_MAX", "PHB_DROP_WORKING", "PHB_DROP_WARN"], pre=DROP_PRE)
    check("a drop's rows to their end", page, html, DROPEND, judge_dropend, P_DROPEND, vs=["PHB_DROP_MAX", "PHB_DROP_WORKING", "PHB_DROP_WARN"], pre=DROP_PRE)
    check("files held over the panel", page, html, OVER, judge_over, P_OVER, pre="var window={innerHeight:900,innerWidth:1600};\n")
    check("the Updates folder", page, html, FOLDER, judge_folder, P_FOLDER)
    kept = kept_texts(os.path.join(ROOT, "web", "lang"))
    ok(len(kept) == 24 and not kept_faults(kept), "phb_drop_kept reads right for any number, in every language", kept_faults(kept))
    for code in ("de", "ru", "ja"):                          # (a language's wording of the first test back)
        ok(kept_faults(dict(kept, **{code: KEPT_OLD[code]})) != [], "...and the check notices %s's old wording back" % code)
    ok(kept_faults(dict(kept, de=kept["de"].replace("{n}", "{count}"))) != [], "...and a placeholder that is gone")
    check("a name that is HTML", page, html, EVIL, judge_evil, P_EVIL, fns=EVIL_FNS, vs=EVIL_VS, pre=EVIL_PRE)
    check("the asks", page, html, J(ITEMS=audit_items(), LIB=GTA_LIB) + ASKS, judge_asks, P_ASKS)
    check("the balance of All", page, html, BALANCE, judge_balance, P_BALANCE[:4], fns=["phbBalance"])
    _fa = page.fn("phbFillAll") or ""
    ok("phbBalance();" in _fa and _fa.index("phbBalance();") > _fa.index('phbFill($("#phbHb")'),
       "the balance of All: phbFillAll sets it once both columns are filled", _fa[:300])
    _fa2 = (L.perturb(html, page, *P_BALANCE[4]) or page).fn("phbFillAll") or ""
    ok("phbBalance();" not in _fa2, "the balance of All: the case notices when phbFillAll no longer sets it", _fa2[:300])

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
    by["ps5-mvfg"]["must"] = MVFG_MUST                     # (4.0.3: its row's tooltip is what it is and this)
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
    # (4.0.4: the shipped ps5-mvfg is source_only - its repository publishes FGNG now - and this case is about a mod the
    # console CAN download, so its row here keeps the lane it had; tools/test_payloads.py holds the shipped entry to source_only)
    shipped = [dict((k, v) for k, v in i.items() if k != "source_only") if i["id"] == "ps5-mvfg" else i for i in shipped]
    check("a game's own panel, on the console's page", page, html,
          J(LIB=GTA_LIB, CAT=shipped, BRINGS=entry("leonidaloader"), NG=entry("kstuff-ng"), FAM={k: CUR["payloads"][k] for k in ("kstuff", "kstuff-ng")}) + PANEL_CON,
          judge_panel_con, P_PANEL_CON, pre="function cmScrollTo(){} function modsConsole(){ return ''; }\n")
    # (4.0.3) THE TOOLTIPS' WORDS: every entry of the catalogue, on both consoles, and one of each way a tip's parts are found
    tcat = [entry(k, p) for kind in ("payloads", "homebrews") for k, c in CUR[kind].items() if isinstance(c, dict)
            for p in (c.get("platforms") or ([c["platform"]] if c.get("platform") else ["PS4", "PS5"]))]
    check("the tooltips' words", page, html, J(CAT=tcat, MADE=TIP_MADE) + TIPS, lambda o: judge_tips(o, en), P_TIPS)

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
    ("the sign of a tile of Get more is at its other end there", "[dir=rtl] #phb .phbtile.get .ic", r"right:auto;left:8px"),
    ("a tile of Get more: its words are one line each", "#phb .phbtile.get .m", r"white-space:nowrap;overflow:hidden;text-overflow:ellipsis"),
    ("...two while it works or asks, in place of the other", "#phb .phbtile.get.conf .em", r"display:none"),
    ("what is new to get is coloured", "#phb .phbtile.get .n", r"color:var\(--accent\)"),
    ("...and a name that is there is as bright as any: it is never greyed", "#phb .phbtile.get.got .n", r"color:inherit"),
    ("Get more is lit while the panel shows it", "#phb .updrop .uphead[aria-pressed=true]", r"background:var\(--accent-soft\)"),
    ("what is said over the panel takes no part in the drag", "#phbDropOver", r"pointer-events:none"),
    ("...and stands over the Updates list", "#phbDropOver", r"z-index:9999"),
    ("on a phone the files' button is as big as Close", "#phb .phbhead > .uphead", r"height:44px;min-width:44px"),
    ("in a narrow header Back comes first", "#phb .phbhead > .backbtn", r"order:-3"),
    ("...and the title asks for the same room whatever it says, and gives way", "#phb .phbhead > h2", r"order:-2;flex:1 1 0;min-width:120px"),
    ("the panel is as wide whether what it shows scrolls or not, wherever a mouse's scrollbar can come and go", "#phb .sheet", r"^scrollbar-gutter:stable$"),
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
       and 'id="phbSecBox" hidden' in html and re.search(r'<input type="file" id="phbDropFile" multiple[^>]*style="display:none"', html) is not None,
       "the strip sits between the header and the body, with the section's own box and the file input")
    head = html.split('<header class="sethead phbhead">', 1)[-1].split("</header>", 1)[0]
    ok(0 < head.find('id="phbDropBtn"') < head.find('id="phbGetHead"') < head.find('id="phbUpdHead"') and head.count('class="chev"') == 1
       and re.search(r'<button type="button" class="uphead tip" id="phbDropBtn" style="display:none" data-tip="[^"]+" data-i18n-tip="phb_drop_tip">', head) is not None,
       "one button for files of one's own, right before Get more and Updates; only Updates opens a list")
    ok('["dragenter","dragover","dragleave","drop"].forEach(function(n){ document.addEventListener(n,phbDrag); });' in html and html.find('id="phbDropOver"') > html.find('id="phbDropFile"')
       and "phbDropOver(false)" in page.fn("_showPHB"), "a drag is heard on the whole page, what it says stands beside the panel and goes with it")
    ok('"focusin",function(ev){ if(_focusQuiet) return;' in html and "_focusQuiet=true;" in page.fn("phbFocusOn"),
       "a focus this page puts back itself shows no tooltip")
    od = page.fn("openDrawer")
    ok(0 < od.find("colR.appendChild(gameSection(g))") < od.find("colR.appendChild(cheatSection(g))"),
       "the game's payloads come before its cheats in the right column")
    for f in [n for n in page.fn_names(r"game\w+")] + ["phbSecsPaint", "phbSecPick", "phbDeferredLoad", "phbGetList", "phbGetTile", "phbPaintGet"] + page.fn_names(r"phbDr\w+"):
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
    # REWRITTEN 4.0.4 (C1-C2): visibleGames' return names the Size and Format groups too - the same two edits on it
    ("visibleGames", "  return phbSort(out,function(g){ return g.name; },\n                 state.sort===\"size\"?libSizeKey\n"
                     "                 :state.sort===\"platform\"?function(g){ return g.platform; }\n"
                     "                 :state.sort===\"format\"?function(g){ return LIB_FMT_RANK[libFmtKey(g)]||\"9\"; }:null);",
     "  out.sort(function(a,b){ return a.name.localeCompare(b.name); }); return out;"),
    ("visibleGames", ':state.sort==="platform"?function(g){ return g.platform; }', ':state.sort==="platform"?null'),
    # (4.0.4, C1) Sort: Format - its rank not read, its group not given, a console's capitals, an add-on alone, a stick's file
    ("visibleGames", 'return LIB_FMT_RANK[libFmtKey(g)]||"9";', 'return libFmtKey(g)||"9";'),
    ("visibleGames", '\n                 :state.sort==="format"?function(g){ return LIB_FMT_RANK[libFmtKey(g)]||"9"; }:null);', ":null);"),
    ("libFmtKey", 'var f=String(g.format||"").toLowerCase()', 'var f=String(g.format||"")'),
    ("libFmtKey", '  else if(updOnly(g)) return "pkg";\n', ""),
    ("libFmtKey", "  else f=libFileExt(g.file);\n", ""),
    ("libFileExt", "m[1].toLowerCase()", "m[1]"),
    ("libFmtKey", 'if(MOUNT_FMTS[f]===1||f==="pkg"||f==="folder") return f;', 'if(f==="pkg"||f==="folder") return f;'),
    ("libFmtKey", 'return g.on_console?"app":"";', 'return "";'),
    ("libFmtKey", 'if(b) f=String(b.format||"").toLowerCase()||libFileExt(b.file);\n  else if(updOnly(g)) return "pkg";\n'
                  '  else f=libFileExt(g.file);\n  if(MOUNT_FMTS[f]===1||f==="folder") return f;\n  if(f==="pkg"||f==="fpkg") return "pkg";',
     'if(b) f=libFileExt(b.file);\n  else if(updOnly(g)) return "pkg";\n'
     '  else f=libFileExt(g.file);\n  if(MOUNT_FMTS[f]===1||f==="folder") return f;\n  if(f==="pkg") return "pkg";'),
    # (4.0.4, C2) the size sort - its group not given, 4.0.3's comparison back, its key in the wrong direction
    ("visibleGames", 'state.sort==="size"?libSizeKey\n                 :', ""),
    ("visibleGames", "  return phbSort(out,function(g){ return g.name; },\n",
     '  if(state.sort==="size"){ out.sort(function(a,b){ return b.size-a.size; }); return out; }\n'
     "  return phbSort(out,function(g){ return g.name; },\n"),
    ("libSizeKey", "return String(2e15-n);", "return String(n);"),
]
# (4.0.4, C1-C2) - None: top-level text of the page, matched once
P_LIBFMT = [
    ("buildCard", '    if(fk && fk!=="app") chip=libFmtWord(fk);\n', ""),
    ("buildCard", 'fk=(state.sort==="format")?libFmtKey(g):""', "fk=libFmtKey(g)"),
    ("buildCard", 'if(fk && fk!=="app")', "if(fk)"),
    ("buildCard", "esc(chip)", "esc(g.platform)"),
    ("buildCard", "'<span class=\"ctop\"><span class=\"plat\">'+esc(chip)+'</span>'+badge+'</span>'+",
     "'<span class=\"plat\">'+esc(chip)+'</span>'+badge+"),
    ("openDrawer", "var fmtTxt=esc(libFmtWord(libFmtKey(g)));",
     'var fmtTxt=g.format?esc(/\\s/.test(g.format)?g.format:g.format.toUpperCase())\n            :((baseItem0&&/\\.pkg$/i.test('
     'baseItem0.file||""))?"PKG":(isMountG?"FFPFSC":(_onHere?t("gp_format_installed_app"):"")));'),
    ("libFmtWord", '  if(k==="folder") return t("lib_fmt_folder");\n', ""),
    ("libFmtWord", '  if(k==="app") return t("gp_format_installed_app");\n', ""),
    ("gridSignature", '(byFmt?":"+libFmtKey(g):"")', '""'),
    ("gridSignature", 'var byFmt=(state.sort==="format");', "var byFmt=true;"),
    ("libSortOk", "name|size|platform|format", "name|size|platform"),
    ("libSortLoad", 'var v=""; try{ v=localStorage.getItem("pms.lib.sort")||""; }catch(e){}',
     'var v=localStorage.getItem("pms.lib.sort")||"";'),
    ("libSortSave", 'localStorage.setItem("pms.lib.sort",libSortOk(v))', 'localStorage.setItem("pms.lib.sort",v)'),
    ("libSortSave", 'try{ localStorage.setItem("pms.lib.sort",libSortOk(v)); }catch(e){}', 'localStorage.setItem("pms.lib.sort",libSortOk(v));'),
    (None, '$("#sort").value=state.sort;\n', ""),
    (None, "state.sort=libSortOk(this.value);libSortSave(state.sort);", "state.sort=this.value;"),
    (None, "libSortSave(state.sort);renderGrid();", "renderGrid();"),
    (None, 'plat: "all", sort: libSortLoad(), search:', 'plat: "all", sort: "name", search:'),
    (None, '        <option value="format" data-i18n="sort_format">Sort: Format</option>\n', ""),
    (None, ' class="active" data-i18n="ui_plat_all">All</button>', ' class="active">All</button>'),
    # (4.0.4) the kind of file read from the page's own libFmtKey: what is installed called a package
    ("libFmtKey", '  return g.on_console?"app":"";', '  return g.on_console?"pkg":"";'),
    # (4.0.4) sorted by format every card's chip drawn: byfmt never set, or never taken off; the rule gone;
    # renderGrid not setting it
    ("libFmtGrid", '  if(state.sort==="format") grid.classList.add("byfmt"); else grid.classList.remove("byfmt");\n',
     '  grid.classList.remove("byfmt");\n'),
    ("libFmtGrid", ' else grid.classList.remove("byfmt");', ""),
    (None, "#grid.byfmt .cover .plat{opacity:1}\n", ""),
    ("renderGrid", "  libFmtGrid(grid);\n", ""),
]
P_STRIP = [
    ("phbSecItems", "!(i.con && i.con.held===true) && phbOnTab(i);", "!(i.con && i.con.held===true) && false;"),
    ("phbSecList", '  var out=[{k:"all",n:0}], n={};', '  var out=[{k:"all",n:phbFill(null,"").length}], n={};'),
    ("phbSecList", "  PHB_SECTIONS.forEach(function(s){ if(n[s]) out.push({k:s,n:n[s]}); });", "  PHB_SECTIONS.forEach(function(s){ out.push({k:s,n:n[s]||0}); });"),
    ("phbOnTab", "return !p || p===", "return true || p==="),
    ("phbFill", "    if(i.superseded) return false;\n", ""),
    ("phbTileTip", "  if(m) tip.push(m);\n", "  if(it.have) tip.push(\"On this PC\");\n  if(m) tip.push(m);\n"),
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
    ("phbGameShort", 'out.push(tsub("phb_game_menu",{menu:String(g.menu)}));', "out.push(String(g.menu));"),
    ("phbTileLine", '  var again=!!(up && up.why==="republished");', "  var again=false;"),
    ("phbTileLine", '  } else if(again){\n    say("phb_upd_republished");\n', "  } else if(false){\n"),
    ("phbTileLine", '    else if(again && !out.sub) say("phb_upd_republished");\n', ""),
    ("phbActs", "  if(it.local_only && !it.here && !(it.con && it.con.held===true)) return out;\n", ""),
    # (4.0.3) the game's line gone from the tip, its facts not one line, its settings file back in it, and when to send it
    ("phbTileTip", "  if(g) tip.push(g);\n", ""),
    ("phbGameShort", 'return out.join(" \\u00b7 ");', 'return out.join(" \\u2014 ");'),
    ("phbGameShort", "  return out.join(", '  if(g.config) out.push(String(g.config));\n  return out.join('),
    ("phbGameShort", "  return out.join(", '  if(g.when==="before") out.push(t("phb_game_when_before"));\n  return out.join('),
    # (4.0.3) ...or when to send it, or what not to send it with, a part of its own ahead of what it is - where the
    # check reads whole parts, never words a catalogue's own `must` may say too
    ("phbTileTip", "  if(g) tip.push(g);\n",
     '  if(g) tip.push(g);\n  if(it.game && it.game.when) tip.unshift(t(it.game.when==="before"?"phb_game_when_before":"phb_game_when_running"));\n'),
    ("phbTileTip", "  if(g) tip.push(g);\n",
     '  if(g) tip.push(g);\n  if(it.game && it.game.conflicts) tip.unshift(tsub("phb_game_conflicts",{names:it.game.conflicts.join(", ")}));\n'),
    ("phbGameLine", "  else if(f && f.length<n.length) n=f;\n", ""),
    ("phbPaintTile", "  var under=it.game?phbGameLine(it):", "  var under="),
    ("phbTileLine", "  if(!out.tag && !again && con.pc_ahead===true)", "  if(false)"),
    ("phbTileLine", "!again && con.pc_ahead===true)", "!again)"),
    ("phbTileLine", "    else if(con.held===false && !con.pm_repo) pw=\"\";\n", ""),
    ("phbPaintTile", " && !(it.con && it.con.held===true) &&", " &&"),
    ("phbPaintTile", "var absent=phbFwNo(it) || (!it.here && !phbCanFetchFor(it)", "var absent=phbFwNo(it) || (!it.here"),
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
    ("phbUpsPaint", "h+='<span class=\"msg\" data-tip=\"'+esc(say)+'\">'+esc(say)+'</span>';", "h+='<span class=\"msg\">'+say+'</span>';"),
    ("phbUpMarks", "esc(u.local.name||\"\")", "(u.local.name||\"\")"),
    ("phbUpsPaint", "data-tip=\"'+esc(PHB.updDir)+'\"", "data-tip=\"'+PHB.updDir+'\""),
    ("drawerRow", """'</div><div class="s">'+esc(sub)+""", """'</div><div class="s">'+sub+"""),
    ("drawerRow", """data-tip="'+esc(sub)+'">""", """data-tip="'+sub+'">"""),
    ("openDrawer", 'dpill(t("gp_pill_also_on"),esc(_also.join(", ")),', 'dpill(t("gp_pill_also_on"),_also.join(", "),'),
    ("openDrawer", 'dpill(instTxt?t("gp_pill_installed_to"):t("gp_pill_located_on"),esc(instTxt||whereTxt),', 'dpill(instTxt?t("gp_pill_installed_to"):t("gp_pill_located_on"),instTxt||whereTxt,'),
    ("openDrawer", 'var whereTip=(whereTxt.length>22)?whereTxt:"";', 'var whereTip="";'),
    ("openDrawer", 'esc(instTxt||whereTxt),"",instTxt?"":whereTip);', 'esc(instTxt||whereTxt));'),
    ("gamePaint", "d.items.length+'</span>'));", "d.items.length+'</span>'+String(g.name||\"\")));"),
]
P_GETS = [
    ("phbFill", "wrap?[]:get?phbGetList(kind):", "wrap?[]:"),
    ("phbFill", "if(b && get) phbPaintGet(b,it);\n    else if(b)", "if(b)"),
    ("phbFill", 'var want=(get?"get:":"")+', "var want="),
    ("phbFill", 'get?"phb_get_none":"phb_empty"', '"phb_empty"'),
    ("phbGetList", "  if(!phbHasUpstream(i) || i.ours) return false;\n".replace("  if", "    if"), ""),
    ("phbGetList", "kind?all.filter(function(i){ return i.kind===kind; }):all", "all"),
    ("phbGetsPaint", "!phbGot(i) && ", ""),
    ("phbGetsPaint", " && !i.source_only", ""),
    ("phbGetsPaint", '  if(hd) hd.setAttribute("aria-pressed",PHB.getv?"true":"false");\n', ""),
    ("phbGetsPaint", 'ti.textContent=t(k);', ""),
    ("phbGetOpen", "  if(!!v===!!PHB.getv) return;\n", ""),
    ("phbGetShow", 'PHB.choice="";', ""),
    ("phbGetShow", "  if(sh) sh.scrollTop=0;\n", ""),
    ("phbGetShow", "  phbPaint();\n", ""),
    ("phbFillGames", " && !PHB.getv", ""),
    ("phbSecList", "  if(!PHB.getv) (PHB.items", "  (PHB.items"),
    ("phbSecItems", "  if(!PHB.getv) drop.forEach", "  drop.forEach"),
    ("phbGetTile", 'it.source_only?"a":"button"', '"button"'),
    ("phbGetTile", "b.onclick=function(){ phbGetOne(go,false,b); };", ""),
    ("phbPaintGet", "(got && !h)?phbTileLine(it):null", "null"),
    ("phbPaintGet", "(got && !h)?phbTileLine(it):null", "(!h)?phbTileLine(it):null"),
    ("phbPaintGet", "it.game?phbGameLine(it):String(it.emulates||it.blurb||\"\")", 'String(it.blurb||"")'),
    ("phbPaintGet", "h?String(h.txt||\"\"):", ""),
    ("phbPaintGet", '(h&&h.arm?" arm":"")', '""'),
    ("phbPaintGet", "var busy=!!(h && !h.arm)", "var busy=!!h"),
    ("phbPaintGet", "(got || busy)?PHB_ICO_AGAIN", "got?PHB_ICO_AGAIN"),
    ("phbPaintGet", ' else tip.push(act+(wn?" \\u00b7 "+wn:""));\n', "\n"),
    ("phbHoldPaint", "  phbGetHold();\n", ""),
    ("phbGetHold", 'm[k].getAttribute("data-get") && ', "false && "),
    ("phbRepaintBusy", "if(PHB.getv) phbPaintGet(m[k],x); else ", ""),
    ("phbHasUpstream", "it && !it.local_only && (", "it && (it.local_only || "),
]
P_GETS += [
    ("phbGetOpen", "  phbFocusOn(phbGetFirst());\n", ""),
    ("phbGetFirst", '["#phbPay","#phbHb"]', '["#phbHb","#phbPay"]'),
    ("phbGetOpen", " if(!_openers.phbget) _openers.phbget=$(\"#phbGetHead\");", ""),
    ("phbPaintGet", 'L?(L.ver?L.ver+" \\u00b7 ":"")+L.word:wn', 'L?L.word+(L.ver?" \\u00b7 "+L.ver:""):wn'),
]
P_GETHIST = [
    ("phbGetOpen", 'pushPanel("phbget"); ', ""),
    ("phbGetOpen", '  try{ _focusInto("phbget","#phbGetHead");', "  try{"),
    ("closeTopPanel", ' _focusBack("phbget");', ""),
    ("closeTopPanel", "phbGetShow(false);", ""),
    ("closeTopPanel", "if(PHB.closeAll){ PHB.closeAll=false; setTimeout(dismissPanel,0); }", ""),
    ("phbClose", "PHB.closeAll=!!PHB.getv;", "PHB.closeAll=true;"),
    ("", '$("#phbGetHead").onclick=function(){ phbGetOpen(!PHB.getv); };', '$("#phbGetHead").onclick=function(){ phbGetOpen(true); };'),
]
P_DROP = [
    ("phbCanDrop", "PHB.canDrop===true && ", ""),
    ("phbCanDrop", "!PHB.onConsole && ", ""),
    ("phbCanDrop", " && !onTv()", ""),
    ("phbLoad", "PHB.canDrop=(r.can_drop===true);", "PHB.canDrop=true;"),
    ("phbDropPick", "  if(!f || !phbCanDrop()) return;\n", "  if(!f) return;\n"),
    ("phbDropPut", '    q.setRequestHeader("X-PMS-Request","1");\n', ""),
    ("phbDropPut", "encodeURIComponent(x.p)", "x.p"),
    ("phbDropPut", "    q.send(x.f);", "    q.send(JSON.stringify(x.f));"),
    ("phbDropPut", "Date.now()-last>PHB_DROP_STALL", "false"),
    ("phbDropPut", "last=Date.now(); if(e) moved", "if(e) moved"),
    ("phbDropSend", "say(sent+b);", ""),
    ("phbDropSend", "Math.min(100,Math.floor(100*b/Math.max(1,total)))", "Math.floor(100*b/Math.max(1,total))"),
    ("phbDropSend", "else { n++; got[top(x)]=1; }", "else { got[top(x)]=1; }"),
    ("phbDropSend", 'if(r.why!=="phb_drop_broken" && x.p.indexOf("/")<0) return next(k+1);', ""),
    ("phbDropSend", 'r.why!=="phb_drop_broken" && x.p.indexOf("/")<0', "true"),
    ("phbDropSend", 'warn?"warn":o==="refused"?"err":"ok"', '"ok"'),
    ("phbDropSend", "      phbAfter();  ", "      "),
    ("phbDropSend", '{why:"phb_drop_none",args:{file:first}}', "null"),
    ("phbDropText", '.replace(/ {2,}/g," ")', ""),
    ("phbDropAdd", "(PHB.dropP||Promise.resolve()).then(", "Promise.resolve().then("),
    ("phbDropAdd", "(e && e.why)?e:null", "e"),
    ("phbDropAdd", '"err"); phbAfter(); }', '"err"); }'),
    ("phbDropAdd", "phbDropSend(l,base,plat,con)", "phbDropSend(l,PHB.base,PHB.platform,PHB.console)"),
    ("phbDropRead", "if(!l.length) return res(got); got=got.concat([].slice.call(l)); more();", "res([].slice.call(l));"),
    ("phbDropRead", '.replace(/^\\/+/,"")', ""),
    ("phbDropRead", "    if(out.length>PHB_DROP_MAX) throw", "    if(false) throw"),
    ("phbDropRead", "  if(!ents.length){\n", "  if(false){\n"),
    ("phbDropPaint", 'if(h) b.classList.add("busy"); else ', ""),
    ("phbDropSend", "if(phbDropWorking(x.p)) out(x); else ", ""),
    ("", r"(\.part|\.part\.from|\.bak|", r"(\.part|\.part\.from|"),
    ("", r"|\.tmp|\.crdownload|", r"|\.crdownload|"),
    ("", r"|\.crdownload|\.download|", r"|\.download|"),
    ("", r"|\.download|\.partial|", r"|\.partial|"),
    ("", r"|\.partial|\.opdownload|", r"|\.opdownload|"),
    ("", r"|\.opdownload|\.unpacked)$", r"|\.unpacked)$"),
    ("", r"|\.unpacked)$|^~\$/i;", r"|\.unpacked)$/i;"),
    ("", r"(\.part|\.part\.from|", r"(\.part|"),
    ("", r"(\.part|\.part\.from|\.bak|\.tmp|", r"(\.part\.from|\.bak|\.tmp|"),
    ("", r"\.unpacked)$|^~\$/i;", r"\.unpacked)|^~\$/i;"),
    ("phbDropWorking", "for(i=0;i<l.length;i++)", "for(i=l.length-1;i<l.length;i++)"),
    ("", r"|^~\$/i;", r"|^~\$/;"),
    ("phbDropSend", "if(r.skipped===true) out(x); else { n++; got[top(x)]=1; }", "{ n++; got[top(x)]=1; }"),
    ("phbDropSend", "if(r.skipped===true) out(x); else", "if(r.skipped===true){} else"),
    ("phbDropSend", "if(l.length) phbDropSaid(", "if(false) phbDropSaid("),
    ("phbDropSend", "if(none.length) phbDropSaid(", "if(false) phbDropSaid("),
    ("phbDropSend", "(files.tops||[]).concat(files.map(top))", "files.map(top)"),
    ("phbDropRead", "  out.tops=ents.map(function(x){ return path(x).split(\"/\")[0]; });\n", ""),
    ("phbDropSend", "return !got[k] && !said[k] && !left[k];", "return !got[k] && !left[k];"),
    ("phbDropSend", "return !got[k] && !said[k] && !left[k];", "return !got[k] && !said[k];"),
    ("phbDropSend", "phbDropNamed(r,first)", "r"),
    ("phbDropNamed", "if(name && (!a.file || a.file===en)) a.file=name;", "if(name && !a.file) a.file=name;"),
    ("phbDropNamed", "if(name && (!a.file || a.file===en)) a.file=name;", "if(name && a.file===en) a.file=name;"),
    ("phbDropNamed", 'String(r.message||"").split(en).join(name||en)', 'String(r.message||"")'),
]
P_DROPNEWS = [
    ("phbDropSend", "        if((o===\"update\" || o===\"get\") && x.id) (PHB.dropRows", "        if(false) (PHB.dropRows"),
    ("phbDropSend", '(o==="update" || o==="get") && x.id)', 'o==="update" && x.id)'),
    ("phbUpsNewer", "if(mine[k]){ mine[k].seen=true; on[k]=1; }", "if(false){}"),
    ("phbUpsNewer", "delete mine[k];", "{}"),
    ("phbUpsNewer", "(m.seen || Date.now()-m.at>120000)", "Date.now()-m.at>120000"),
    ("phbUpsTake", "mine=phbUpsNewer(PHB.ups);", "mine=n;"),
    ("phbUpsTake", '((PHB.hold||{})["drop:*"] && !force)?false:phbUpsNews(force,mine)', "phbUpsNews(force,mine)"),
    ("phbUpsTake", '((PHB.hold||{})["drop:*"] && !force)?false:', '((PHB.hold||{})["drop:*"])?false:'),
    # the rule it replaces: while the answer is coming, the Updates folder's rows left out of a count that is kept
    ("phbUpsTake", '((PHB.hold||{})["drop:*"] && !force)?false:phbUpsNews(force,mine)',
     'phbUpsNews(force,((PHB.hold||{})["drop:*"])?PHB.ups.filter(function(u){ return u.newer && !u.local; }).length:mine)'),
]
P_DROPEND = [
    ("phbDropSend", '        if((o==="update" || o==="get") && x.job_id) phbDropFollow(base,x);\n', ""),
    ("phbDropSend", '(o==="update" || o==="get") && x.job_id)', 'o==="get" && x.job_id)'),
    ("phbDropFollow", "if(e[0] && e[0]!==was) toast(", "if(e[0]) toast("),
    ("phbDropFollow", '[end.skip?end.said:"","warn"]', '[end.skip?end.said:"","err"]'),
    ("phbDropFollow", 'errText(r,t("phb_failed")),"err"];\n    },function(){', 'errText(r,t("phb_failed")),"warn"];\n    },function(){'),
    ("phbDropFollow", 'end.skip?end.said:""', "end.said"),
    ("phbDropFollow", "if(!j || f[j]) return Promise.resolve(false);", "if(!j) return Promise.resolve(false);"),
    ("phbDropFollow", "    delete f[j];\n", ""),
    ("phbDropFollow", "(jr && phbKeySaid(jr))||", ""),
    ("phbDropSend", 'warn=o==="older" || (o==="refused" && PHB_DROP_WARN.hasOwnProperty(String(x.why||"")))', 'warn=o==="older"'),
    ("", "var PHB_DROP_WARN={phb_upd_need_shop_update:1};", "var PHB_DROP_WARN={};"),
]
P_OVER = [
    ("phbDrag", "  if(!PHB.open) return;\n", ""),
    ("phbDrag", "  if(!has){\n", "  if(false){\n"),
    ("phbDrag", "if(!e.relatedTarget) phbDropOver(false);", "phbDropOver(false);"),
    ("phbDrag", "phbCanDrop() && ", ""),
    ("phbDrag", " || (ups && ups.contains(e.target))", ""),
    ("phbDrag", "(sh && sh.contains(e.target))", "true"),
    ("phbDrag", "  e.preventDefault();\n", ""),
    ("phbDrag", "if(mine) phbDropAdd(phbDropRead(dt));", ""),
    ("phbDrag", "phbDropOver(false); if(mine)", "if(mine)"),
    ("phbDropOver", "  PHB.overT=setTimeout(function(){ phbDropOver(false); },700);\n", ""),
    ("phbDropOver", "  if(PHB.overT){ clearTimeout(PHB.overT); PHB.overT=0; }\n", ""),
    ("phbDrag", "    if(link && e.type!==\"dragleave\"){ e.preventDefault(); try{ dt.dropEffect=\"none\"; }catch(x){} }\n", ""),
    ("phbDrag", " if(ty[i]===\"text/uri-list\") link=true;", ""),
    ("phbDrag", 'try{ dt.dropEffect="none"; }catch(x){} }', "}"),
    ("phbDrag", 'if(link && e.type!=="dragleave"){', 'if(link){'),
    ("phbDrag", 'if(link && e.type!=="dragleave"){', 'if(e.type!=="dragleave"){'),
]
P_FOLDER = [
    ("phbUpMarks", "(u.local?", "(false?"),
    ("phbUpMarks", "(u.local?", "(true?"),
    ("phbUpMarks", "(u.prerelease?", "(false?"),
    ("phbUpsPaint", '    if(u.fresh){ hv=t("phb_up_fresh"); rep=false; }\n', ""),
    ("phbUpsPaint", 'u.fresh?"phb_get_btn":"phb_update"', '"phb_update"'),
    ("phbUpOne", 'u.fresh?"/api/payloads/get":"/api/payloads/update"', '"/api/payloads/update"'),
    ("phbUpAbout", "u.local || ", ""),
    ("phbUpsTake", "PHB.drops=(r.drops instanceof Array)?r.drops:[];", ""),
    ("phbUpsPaint", "return !!d && phbOnTab(d);", "return !!d;"),
    ("phbUpsPaint", "notes.slice(0,4)", "notes"),
    ("phbUpsPaint", "  if(notes.length>4) h+=".replace("  if", "    if"), "    if(false) h+="),
    ("phbUpsPaint", 'if(nm && say.indexOf(nm)<0) say=nm+(say?": "+say:"");', ""),
    ("phbUpsPaint", "(notFor || PHB.onConsole)?[]:", ""),
    ("phbUpsPaint", "!notes.length && PHB.updDir && phbCanDrop()", "PHB.updDir && phbCanDrop()"),
    ("phbUpsPaint", "PHB.updDir && phbCanDrop()", "PHB.updDir"),
    ("phbLoad", "      if(dnew) phbCheckSoon(false);\n", ""),
    ("phbLoad", "var dnew=(PHB.dsig!==undefined);", "var dnew=true;"),
    ("phbLoad", "      if(dnew) phbCheckSoon(false);\n", "      if(dnew) phbCheck(false);\n"),
    ("phbUpsNotChecked", " PHB.drops=[];", ""),
    ("phbLaneReset", " PHB.drops=[];", ""),
    ("", 'phb_drop_kept:"{file} stays in the Updates folder - files in it that were not used: {n}"', 'phb_drop_kept:"{file} was left in the Updates folder - {n} files in it were not used"'),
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
    # (4.0.3) the row's tip without the one thing to know, without what it is, and as the tile's whole tip again
    ("gameRowPaint", 'var tip=[String(it.blurb||""),String(it.must||"")]', 'var tip=[String(it.blurb||"")]'),
    ("gameRowPaint", 'var tip=[String(it.blurb||""),String(it.must||"")]', 'var tip=[String(it.must||"")]'),
    ("gameRowPaint", 'var tip=[String(it.blurb||""),String(it.must||"")]', 'var tip=phbTileTip(it,d.all)'),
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
    ("phbPaintTile", "  if(hw && prov.indexOf(hw)<0) tip.unshift(hw);\n", ""),
    ("phbPaintTile", "  if(hw && prov.indexOf(hw)<0)", "  if(hw)"),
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
P_TIPS = [
    # each of the things the tooltip of 4.0.2 stacked, back in it
    ("phbTileTip", "  if(g) tip.push(g);\n", "  if(g) tip.push(g);\n  if(it.note) tip.push(it.note);\n"),
    ("phbTileTip", "  if(g) tip.push(g);\n", "  if(g) tip.push(g);\n  if(it.fw) tip.push(it.fw);\n"),
    ("phbTileTip", "  if(g) tip.push(g);\n", "  if(g) tip.push(g);\n  if(it.repo) tip.push(it.repo);\n"),
    ("phbTileTip", "  if(g) tip.push(g);\n", "  if(g) tip.push(g);\n  if(it.file) tip.push(it.file);\n"),
    ("phbTileTip", "  if(m) tip.push(m);\n", "  if(m) tip.push(m);\n  if(it.needs) tip.push(it.needs);\n"),
    ("phbTileTip", "  if(m) tip.push(m);\n", '  if(m) tip.push(m);\n  if(it.layer==="jailbreak") tip.push(t("phb_jb"));\n'),
    # the stand-ins for a must: none of them, each out of its order, a need of any length or with a place in it
    ("phbTipMust", "  if(m) return m;\n", ""),
    ("phbTipMust", '  if(r.length) return tsub("phb_game_requires",{name:r.join(", ")});\n', ""),
    ("phbTipMust", '  if(it.layer==="jailbreak") return t("phb_jb");\n', ""),
    ("phbTipMust", "(n && n.length<=90 && !/\\/|https?:|\\bport\\s*\\d|:\\d{2,5}\\b/i.test(n))?phbNeedsText(it):\"\"", "phbNeedsText(it)"),
    ("phbTipMust", "n.length<=90 && ", ""),
    ("phbTipMust", "\\/|https?:|", "https?:|"),
    ("phbTipMust", "|\\bport\\s*\\d", ""),
    ("phbTipMust", "|:\\d{2,5}\\b", ""),
    # a game's one line: the model said where what it is names it already; the line's facts as lines of their own
    ("phbGameShort", "if(k && !named(I18N.en[k]) && !named(t(k)))", "if(k)"),
    ("phbGameShort", "if(k && !named(I18N.en[k]) && !named(t(k)))", "if(k && !named(t(k)))"),
    # Get more's tip: what it emulates spliced in again; the press not last
    ("phbPaintGet", "  /* (4.0.3: what it emulates is the tile's own second line, and is not said again here) */\n",
     "  if(it.emulates) tip.splice(it.blurb?1:0,0,String(it.emulates));\n"),
    # where each copy is: on every tile; one version written two ways taken for two; a line a copy; "Through {pc}" back
    ("phbPaintTile", "prov=L.mixed?L.tip:[]", "prov=L.tip"),
    ("phbTileLine", '.replace(/^v(?=\\d)/,"")', ""),
    ("phbTileLine", "  out.mixed=vs.some(function(v){ return one(v)!==one(vs[0]); });", "  out.mixed=vs.length>1;"),
    ("phbPaintTile", '  if(prov.length) tip.push(prov.join(" \\u00b7 "));\n', "  tip=tip.concat(prov);\n"),
    ("phbTileLine", "  out.mixed=vs.some(", '  if(!PHB.onConsole && PHB.pcName) out.tip.push(tsub("phb_tip_via",{pc:PHB.pcName}));\n  out.mixed=vs.some('),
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
