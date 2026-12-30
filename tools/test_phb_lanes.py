#!/usr/bin/env python3
"""Payloads & Homebrews: which server and which console the panel is talking about - run, not read.

WHY. The owner's "different versions in each window" and "a couple of refreshes" were the panel's
own plumbing (contract 3.99.5, sections C5, D4 and E2): PHB.console written once and never cleared
when the page changed server, replies applied in whatever order they landed, a check asked for
while another ran thrown away, a chain that started on the console sending its later steps to the
PC the page had just adopted, and any update list with `items` taken as this console's.

Each case below lifts the page's real functions out of web/index.html, runs them in node against a
fake network and a fake clock, and checks what they DID - which server each request went to, what
was drawn, what was dropped. Then it breaks the fix it is about (one exact edit, which must match)
and checks that the same case now fails. A case that still passes with its fix taken out is
reported as a failure of this file.

Exit 0 when every case holds; 1 otherwise.
"""
# 4.0.0 (CONTRACT D1 page half, D2 page twins) - each perturbation below also runs on every
# pass, through check(); these are the ones written for 4.0.0 and what went red when each was tried:
# PERTURBED: phbUpOne body without confirm:1/from:"updates" -> "an Update press carries confirm:1 and from:"updates""
# PERTURBED: phbUpOne arms a needs_confirm row again (phbArmRow) -> "a question an older PC still puts is said as a refusal in the row, never armed"
# PERTURBED: phbUpRefused keeps "Press again ..." -> "...and in a toast, without the 'press again'"
# PERTURBED: an ask put back into phbUpOne's console lane -> "a console-lane Update of the jailbreak layer fetches and stages on its first press"
# PERTURBED: an ask put back into phbGetOne's console lane -> "Get more does the same on its first press (AR20)"
# PERTURBED: phbUpRowSay without the restarts branch -> "a pending row whose class may restart keeps its Update button"
# PERTURBED: phbUpRowSay restarts for game-running too -> "...one a running game holds back right now says so instead"
# PERTURBED: phbUpOne without the restart branch -> "one press on a PC: POST /api/payloads/restart {id, platform, console, confirm:1}"
# PERTURBED: Update all skips every pending row again -> "Update all walks the restart-able pending row and the ordinary one"
# PERTURBED: nTake counts no pending row -> "a row whose one press restarts it is a row Update all takes (D1)"
# PERTURBED: nTake and Update all's list ask `pending_release` alone again (two edits) -> "what the console finishes by itself draws no Update all" and "...and Update all leaves it"
# PERTURBED: phbUpRowSay without its game rule, without its stage-only rule -> "a game's payload and one an Update only stages have no button in the drawer"
# PERTURBED: phbWaits without its hand-over line -> "this app's own new build waits for the console, never for a game"
# PERTURBED: phbRestartCall, confirm:1} -> confirm:1,from:"tile"} -> "the drawer's Restart asks the PC to restart it, confirmed, on its one press"
# PERTURBED: phbUpAbout calls an unknown copy that console's; phbUpsTake counts none, asks no toast, reads the console's silence only in the answer; phbUpsPaint without its upsOpen -> "a console that never answered: nothing is listed and nothing is said to match", "...and the check somebody asked for says the same", "...also when a 3.99.5 PC asked"
# PERTURBED: phbUpsTake drops the failed rows, filters a 3.99.4 PC's -> "a check that reached no project says so and why", "a PC that sends no facts of any console: each of its rows is listed"; phbUpAbout without phbConHas, without it.installed -> "what that console's last answer told of stays listed"
# PERTURBED: phbActs without phbFetchRun, phbConsoleRun fetches nothing -> "a payload the console does not hold: Run downloads it and starts it, on one press"; loads after a download that failed -> "...a download that did not work out is what is said"; calls once-per-boot an error -> "...one of a kind that is loaded in this boot"; no-slot not asked -> "one that runs from a file that is gone is downloaded, and run again"
# PERTURBED: phbRunFirst refuses what it could fetch, says the wrong reason, tries what nobody publishes, does not look in Payload Manager -> "what an item needs first is downloaded and started before it", "...and when it cannot be put there", "...also when nobody publishes it", "...and one only Payload Manager holds is started from there"; phbFetchRun without tls -> "a console that cannot download offers no Run of it"
# PERTURBED: phbActs, phbConsoleRun, phbTileLine, phbWhyNot, phbUpRowSay, qNextSaid, phbOursRun without our own shop's line -> "our own shop's new build waits: Run on its tile is the hand-over to it", "a console that cannot hand over offers no press that would do nothing", "...its tile says when the new build starts", "...and so do its Updates row and its Queue row"
# PERTURBED: phbQuestion never, or always, asks for the jailbreak layer, or for a placed file; phbSameRules always true -> "a homebrew enabler, and a PC without this page's once-in-a-boot rule: asked once, then run", "...and a PC that has it is sent the one press", "...a file that is only placed starts nothing"
# PERTURBED: (4.0.3) phbQuestion asking with the catalogue's note again (it.note for it.must) -> "a homebrew enabler, and a PC without this page's once-in-a-boot rule: asked once, then run", "...asked with the item's one thing to know, else the jailbreak layer's sentence - never the catalogue's long note"
# PERTURBED: (4.0.3) phbPaintTile, where each copy is a line of its own again (tip.concat(prov)); phbTileLine, "Through {pc}" back -> "...one line of where each copy is, as the copies differ - and no PC's name, which the footer says"
# PERTURBED: phbAct without older(), or with it for a PC of this age, for what is not stopped and started, for a file of one's own, not for a Send again -> "Run of what runs, answered 'already running' by an older PC", "...never behind a PC that runs it again by itself", "...nor for one that is not stopped and started", "Send again that left the old copy running ends the same way"
# PERTURBED: phbDo sends no force, goes on sending it, takes a double click, has no end to the two minutes, keeps it over another press, over another console -> "a placed file that is there already: the press after its answer replaces it" and its four "...never/nor" checks
# PERTURBED: phbRunAgain without one of its six rules -> "what Run does with one at work is what the PC decides"; phbTileLine, phbAgainWhy, phbUpRowSay without its word -> "one that lives in its game", "one whose new copy takes the running one's place", "...and behind a PC that does not do that", "...its Updates row says the same"
# PERTURBED: phbActSaid puts the name before a sentence that has it, forgets what was started first, says that over the server's own sentence -> "what was started first, and then the item: each is named once", "...a sentence that has the name gets no second one", "...and one that has none is said of the item"
# PERTURBED: phbRunAgain says game-item of one that stays, or of one with a process of its own, or restarts the user's own -> "what Run does with one at work is what the PC decides"; phbUpRowSay, phbReadySaid without it -> "one that goes on when its game is closed"
# PERTURBED: phbTileLine without what waits, or on a console's own page, or with no new copy there -> "a press that waits, and an Update's restart that does", "where nothing waits for this item on this console", "one that runs the new copy says nothing"
# PERTURBED: phbWaitSaid takes another console's, item's or platform's row -> "where nothing waits for this item on this console"; phbWorkTick paints never, or always -> "the tiles are painted again when a wait begins or ends"
# PERTURBED: phbRefused without the server's own key, or without why it was not started; phbRunFirst without it, or with "That did not work" behind it -> "the sentence a server sends with its key is used", "what could not be started first, and why", "one the console refused to start"
# PERTURBED: phbHasRow, phbWorks(it) : it -> "not on: one press loads it, with no row of verbs"
# PERTURBED: phbConsoleRun, if(c0 && c0.running===true && -> if(false -> "...and its press runs it again", "...and a Run of a payload that console says is running is its restart there"
# PERTURBED: phbConsoleRun, !HELD[r.why] or r.why not asked -> "...while a game, or a restart that is under way, holds it back"; load("&again=1") without its &again=1 -> "what the console does not restart itself is loaded again"
# PERTURBED: phbConsoleRun, a PS4 asked to restart one -> "a PS4 stops no payload"; phbRunsSaid without its two answers -> the same, and "...says when it can be, never only 'already running'"
# PERTURBED: phbConsoleRun starts nothing first, phbRequires reads neither place, phbFirstOf takes one that works, phbRunFirst waits for nothing or takes once-per-boot for a failure, phbActSaid names one alone -> "what a game's payload needs is started first" and the four after it, each in its turn
# PERTURBED: phbQuestion without the item's own warning, phbOpenQ names no question, phbVerb keeps none, phbPress does not take the tile's second press for the answer -> "a payload with a warning of its own", "...its second press"
# PERTURBED: phbVerb leaves the tile open after its time -> "a question nobody answers lets go of the tile"; phbPress leaves another tile open -> "one tile is open at a time"; a closed row keeps what the server asked -> "...and its question goes with it"
# PERTURBED: phbPaintTile's row with a Restart, phbActs without Send again or with it only where this PC has no file, phbAct without from:"tile" -> "what is at work: a row of exactly Run and Send again, each sent at once as the tile's own press"
# PERTURBED: phbUpsTake takes a PC folder's rows for a console, phbUpAbout forgets what runs, waits, is installed, is placed or is this app itself -> "a console's drawer lists what that console has, runs or waits for - and not what is in this PC's folder alone"; phbUpsTake filters where no console is set up -> "where no console is set up the PC's folder is the whole list, ..."
# PERTURBED: phbUpRowSay names the folder's version in a console's drawer, phbUpsPaint draws its arrow -> "...with the version of what the console has, never the one in this PC's folder"; phbUpRowSay never names it -> "where no console is set up ..."
# PERTURBED: phbQuestion asks for the jailbreak layer, phbHasRow gives it a row -> "one press starts a stopped payload of the jailbreak layer"; phbAct sends it without the yes -> the same
# PERTURBED: phbTakesOver says no; phbSlotAsk asks about a retired copy too; the tile, the row or the drawer reads it as another project's; phbRefused, phbRepoTitle without their own words -> "a retired project's copy in the slot", each in its turn (the table beside it)
# PERTURBED: phbOnceSaid: the console's `other` not read, this page's own facts not asked, a copy nobody can name called this one's; phbRefused without a PC's own words -> "a retired project's copy in the slot": "whose kstuff is loaded is said as it is", each in its turn (the table beside it)
# PERTURBED: phbConsoleFacts: this project's own record is nobody's -> "Kstuff-NG's tile: running v1.00"; another project's is not looked at -> "kstuff's tile: not running, its own v1.11 in the slot"
# PERTURBED: phbTileLine: a slot copy without its project's name, no word of what runs instead, "runs in this slot" of one that does not -> both tiles of "the slot swapped while the other one runs"
# PERTURBED: phbTileLine points from v1.11 to v1.11 -> "...and its tile points from v1.11 to no v1.11 either"
# PERTURBED: phbUpRowSay without its phbUpWorking line -> "a row whose app is being downloaded or copied has no Update"
# PERTURBED: phbUpWorking reads the page's own Sends (state.queue) -> "a row whose app is being downloaded or copied has no Update"
# PERTURBED: phbUpWorking counts a row the console took and never started (submitted) -> "...and it has one with nothing under way for it on that console"
# PERTURBED: phbUpWorking counts a held row, or one on the other console -> "...and it has one with nothing under way for it on that console"
# PERTURBED: phbUpsPaint says "published again" of a row that is being copied -> "a row that works does not say its version was published again"
# PERTURBED: phbUpWorking takes another console's own download for this one's -> "...and it has one with nothing under way for it on that console"
# PERTURBED: phbWorkTick only repaints -> "when it is over the list is asked again, once"
# PERTURBED: phbWorkTick compares how long the two lists are -> "...also when one ends as another begins"
# PERTURBED: phbWorkTick keeps nothing, or for ever; phbUpBusy without workKey -> "...and the row stays Working until that list is here"
# PERTURBED: phbHoldPaint lets a row go whose copy still runs -> "...goes on as Working when the press is over and the copy is not, and is free after it"
# PERTURBED: phbUpsPaint takes the button from a row pressed here -> "a row pressed here keeps its button, which says how far it is"
# PERTURBED: phbUpFor hands every newer row back -> "a tile that has caught up with the list shows no newer version"
# PERTURBED: phbUpsPaint draws the arrow from v1.11 to v1.11, phbRowFromCon names no running version -> "the drawer: kstuff's own row switches at the next boot"
# PERTURBED: phbRefused without its once-per-boot line, phbOnceSaid without what runs instead -> "Run of kstuff is asked of the PC or the console, which loads no second one, and says what runs"
# PERTURBED: phbRestartCall always says it is the tile's -> "one press on a PC: POST /api/payloads/restart {id, platform, console, confirm:1}"
# PERTURBED: phbRestartCall's apply unmarked (GET) -> "on the console's lane: its apply?stage=0&restart=1&explicit=1, a POST marked X-PMS-Request"
# PERTURBED: the drawer's .phbRstBtn arms first again -> "the drawer's Restart restarts on ONE press (D1)"
# PERTURBED: phbUpRowSay gives our own build the Update button -> "our own build's pending row has no Update button"
# PERTURBED: phbConsoleFacts ignores the slot's `from` -> "...the slot alone says so too, with nothing running"
# PERTURBED: phbConsoleFacts without the family guard -> "...never for a stem the catalogue gives one project"
# PERTURBED: phbConsoleFacts without the unproven branch -> "a slot copy the console cannot name is unproven"
# PERTURBED: phbConsoleFacts keeps running/run_version for another project -> "kstuff-lite's block: Kstuff-NG in its slot and running is another project"
# PERTURBED: phbTileLine without phb_kstuff_runs -> "the kstuff tile names the project that runs"
# PERTURBED: phbTileLine without phb_other_project -> "kstuff-lite's tile: 'Kstuff-NG runs in this slot'"
# PERTURBED: phbRowFromCon ranks another project's version -> "kstuff-lite's update row against Kstuff-NG's slot: nothing offered"
# PERTURBED: phbUpsPaint draws "Update to" for another project's slot -> "the drawer draws those rows with their sentence and no button"
# PERTURBED: phbLoad hands phbConsoleFacts no family -> "the console lane's load hands the con block the family"
# PERTURBED: phbFamilyOf needs three projects -> "the console lane's load hands the con block the family"
# PERTURBED: phbConsoleGet without its slot pre-check -> "a payload whose slot is another project's is refused before its release is read"
# PERTURBED: the replace fetch keeps &pm= -> "a tile's second press fetches into this app's folder only - a GET that stages nothing"
# PERTURBED: phbConsoleReplace without replace_other=1 -> "...then the console's apply puts it in the slot: a marked POST with replace_other=1"
# PERTURBED: phbConsoleReplace unmarked (GET) -> "no GET this lane makes carries replace_other, run, handover, defer or action (R14)"
# PERTURBED: phbSlotRefusal says the code -> "a console's refusal code is said in words, never by its code"
# PERTURBED: phbDo's console lane loads instead of replacing -> "...and its second press fetches without staging, then the marked apply with replace_other=1"
# PERTURBED: phbQuestion knows no other project's slot, or the question is not marked as the long one (data-long) -> "the first press names both projects, on the tile itself, and sends nothing"
# PERTURBED: phbDoBody drops replace_other -> "only the second press carries replace_other"
# PERTURBED: phbDo ignores the server's slot refusal -> "a server that refuses (the page's facts were behind) turns the tile into the same question"
# PERTURBED: phbAnyBusy counts a said row as work -> "...and while it says so nothing reads as busy"
# PERTURBED: phbHoldSweep counts a said row as a press it gave up on -> "...never as a press the panel 'gave up' on"
# PERTURBED: phbArmReplaceText leaves the lower-case start -> "a copy nobody can name is asked about as one"

# 4.0.0 (CONTRACT D1, D2): a console's download that kept the slot, a stopped jailbreak-layer tile, the retired
# ask sentences - also run on every pass (check(), check_retired()), each red on a named check:
# PERTURBED: qOutcomeLabel without phbSlotKept -> "the console's own Queue row, a PC's mirror of it and the backstop's row say the console's sentence"
# PERTURBED: qOutcomeLabel without the bare "skipped" word -> "a job that skipped its work for no stated reason is not done"
# PERTURBED: phbConsolePayloadEnd answers a kept slot as done (if(false)) -> "a console's fetch that kept another project's copy answers the press as a refusal", "the Updates drawer's press is refused, so Update all never counts it as taken"
# PERTURBED: phbConsolePayloadEnd reads only outcome "skipped" -> "...and so does the PS5's backstop, which ends 'downloaded' with the reason in why", "...and the PS4's backstop, which ends 'downloaded' with the reason in why as the PS5's does"
# PERTURBED: phbSlotKept admits a "downloaded" job only by its why (if(o!=="skipped" && !slot)) -> "the PS4's backstop row - its own Queue and a PC's mirror, 'downloaded' with no why - says its sentence", "the console's own Queue row, a PC's mirror of it and the backstop's row say the console's sentence"
# PERTURBED: phbSlotKept ignores the stage step's sentence -> "...answers the press as a refusal, in the console's sentence" and the Queue-row check
# PERTURBED: phbFamilyOther names nobody -> "the tile's verb asks the replace question, naming Kstuff-NG though the job did not"
# PERTURBED: phbSlotRefusal without the catalogue's name -> "a console's refusal that names no project is named by the catalogue"
# PERTURBED: phbDo's arm without the catalogue's name -> "...and so is a PC refusal that names none, in the verb that asks"

# PERTURBED: phb_jb_update_now put back into the English dictionary -> "...and one put back is caught" (check_retired)
# 4.0.0 (CONTRACT D3-D6, E1, E5, E7.1, E7.6, E7.12, F5) - the same, with the first check each turned red (`-v` prints them):
# PERTURBED: phbAct, phbJobWatch(r.job_id,null,t("phb_working"),say,base) -> "a PC's job is watched on the PC even after the page falls back to the console"
# PERTURBED: phbLiveQuery, i<all.length && i<48 -> "...and never more than forty-eight"
# PERTURBED: phbLiveQuery, if(bytes(n)>800) break; -> "...nor more than 800 bytes, and never half a stem"
# PERTURBED: phbAct, downgrade:(extra&&extra.downgrade)?1:0},extra))}, -> "...and only that armed press sends downgrade"
# PERTURBED: phbAct, if(extra && extra.replace_other && it.kind==="payload") -> "...and its second press fetches without staging, then the marked apply with replace_other=1"
# PERTURBED: phbConsoleOurs, if(!phbCap(pin,"handover") || -> "a console that cannot hand over (a PS4, {} or a refusal) starts it with the shop's next start - never called done"
# PERTURBED: phbPost, {method:"POST",headers:{"X-PMS-Request":"1"}} -> "our own new build is asked to take over: a marked POST that names it and its sha"
# PERTURBED: phbOursWatch, if(h && h.version && tag && phbVerSame(String(h.version),String(tag))) -> "...an old one answering for a minute and a half is not"
# PERTURBED: phbConsoleOurs, if(r && String(r.error||"")==="busy"){ -> "a console that is busy does it once it is idle, and the press says so"
# PERTURBED: phbConsoleOurs, if(String(w.handover||"")==="deferred"){ -> "a console that is busy does it once it is idle, and the press says so"
# PERTURBED: phbConsoleGet, if(it.ours) return phbConsoleOurs(it,b,s,rel,jsha); -> "our own new build is asked to take over: a marked POST that names it and its sha"
# PERTURBED: phbConsoleGet, if(opt && opt.update && String(it.on_update||"").toLowerCase()==="run- -> "Get more runs nothing, nor does a console that cannot"
# PERTURBED: phbConsoleRunOnce, if(!phbCap(pin,"run_once") || -> "Get more runs nothing, nor does a console that cannot"
# PERTURBED: phbConsoleRunOnce, if(r && String(r.error||"")==="deferred" && r.deferred===true){ -> "...a game or a busy console holds it, and the console does it later"
# PERTURBED: phbConsoleRunOnce, {stem:stem,sha:sha} -> "an installer's Update runs the copy just staged, once: a marked POST"
# PERTURBED: phbConsoleRunOnce, /^(too_many_waiting|load_refused|no_slot)$/.test( -> "...and a refusal that says itself what to do is said alone"
# PERTURBED: phbConsoleRunOnce, if(d && -> "...and a refusal that says itself what to do is said alone"
# PERTURBED: phbWaits, (why==="game-running")?"phb_upd_waits_game":"phb_upd_waits_idle" -> "...a game or a busy console holds it, and the console does it later"
# PERTURBED: phbConsoleGet, if(pmSelf) return phbConsolePldmgr(it,b,landas,rel,jsha,s); -> "Payload Manager's new version is put where it updates itself from by the console's marked apply"
# PERTURBED: phbConsoleGet, if(pmSelf && api2 && con && -> "...without downloading again what this app's folder holds"
# PERTURBED: phbConsolePldmgr, if(!pin || !pin.caps || pin.caps.pldmgr_self===undefined) -> "an older shop would put it in a slot: it is asked to be updated first"
# PERTURBED: phbConsolePldmgr, if(r && String(r.error||"")==="pldmgr-not-newer") -> "not newer than what runs: said, nothing changed and nothing failed"
# PERTURBED: phbConsolePldmgr, if(w.state==="failed" && String(w.why||"")==="pldmgr-not-newer") -> "not newer than what runs: said, nothing changed and nothing failed"
# PERTURBED: phbConsolePldmgr, if(String(r.pldmgr||"")==="kept") -> "a build that does not switch it over says so"
# PERTURBED: phbConsoleGet, if(it.pack_dir && String(a.name||"").toLowerCase().slice(-4)===".z -> "a data pack is only downloaded by the GET"
# PERTURBED: phbConsolePack, "&pack="+encodeURIComponent(phbPackSpec(it))+ -> "...and put in place by the console's marked apply, its folder named by the catalogue"
# PERTURBED: phbPackApp, return a?String(a.title||a.id):p; -> "without its app: which one is missing"
# PERTURBED: phbConsolePack, if(e==="deferred" && p.deferred===true){ -> "a game holds it back"
# PERTURBED: phbConsoleDefer, "&stage=0&restart=1&defer=1" -> "a restart a game holds back is left to the console: one marked POST with defer"
# PERTURBED: phbConsoleGet, (hw && phbCap(s,"defer")) -> "...and a console that does not take it says what is left to do, as ever"
# PERTURBED: phbConsoleCurrent, if(!hb || !phbCap(pin,"defer")) return stay; -> "a release already on the console is not downloaded again for it"
# PERTURBED: phbUpRowSay, var later=PHB.onConsole && !!it -> "the drawer's row keeps its button"
# PERTURBED: phbRestartCall, ?"&defer=1":""; -> "...and its press hands the restart to the console"
# PERTURBED: phbHeldBack, (w.why==="game-running"||w.why==="transfer-running") -> "nothing is deferred when nothing holds it, or nothing ran"
# PERTURBED: phbReadySaid, if(it.game) k= -> "a game's payload: when to send it"
# PERTURBED: phbReadySaid, if(how==="boot") -> "the jailbreak layer: at the next boot, or from its tile"
# PERTURBED: phbReadySaid, else if(on==="manual") k="phb_upd_switch_next_start"; -> "one that is never restarted switches at its next start, as does a stopped one"
# PERTURBED: phbConsolePayloadEnd, (upd && String(jj.outcome||"")==="staged")? -> "Get more says where it is, as it did"
# PERTURBED: phbConsoleGet, String(it.file_as||"")||(phbStem(a.name)+(bin?".bin":".elf")) -> "a PS4's raw payload keeps its .bin name, one for every release"
# PERTURBED: phbConsoleGet, (plat==="PS4" && _pf.toLowerCase().slice(-4)===".bin") -> "a PS4's raw payload keeps its .bin name, one for every release"
# PERTURBED: phbDeferredLoad, (!now && Date.now()-(PHB.deferredAt||0)<10000) -> "...asked at most once in ten seconds"
# PERTURBED: phbDeferredLoad, (j && j.rows instanceof Array)?j.rows:[] -> "a console without such a list has none (a PS4 answers {})"
# PERTURBED: phbUpRowSay, if(df && df.action==="restart" && !u.pending_release) df=null; -> "...a restart that waits with the copy that is there leaves a newer release its Update button"
# PERTURBED: phbUpRowSay, if(df){ out.prints= -> "what the console finishes by itself is said in the drawer, on the tile and in the Queue, with nothing to press"
# PERTURBED: phbTileLine, } else if((PHB.deferred||[]).length && PHB.onConsole && phbDeferredO -> "what the console finishes by itself is said in the drawer, on the tile and in the Queue, with nothing to press"
# PERTURBED: phbDeferredOf, .concat(phbKeysOf(it)) -> "...a data pack too, and while it is being done"
# PERTURBED: qNextSaid, if(d) return phbDeferredSaid(d); -> "what the console finishes by itself is said in the drawer, on the tile and in the Queue, with nothing to press"
# PERTURBED: phbDeferredSaid, if(d.acting) return t("phb_upd_acting"); -> "...a data pack too, and while it is being done"
# PERTURBED: phbKeySaid, a[n]=t(String(src[q])); -> "a PC's step is said by its key, in the reader's language"
# PERTURBED: qNextSaid, if(wait) return wait; -> "a PC's step is said by its key, in the reader's language"
# PERTURBED: qRowReady, if(per.hasOwnProperty(k) && per[k] && !out.ready) -> "a copy that starts in its own way says when"
# PERTURBED: qOutcomeLabel, if(o==="skipped" && !own){ -> "a row that had nothing to change says why, and is no failure"
# PERTURBED: phbStepWaits, if(s.why==="pc-busy") return -> "...and what it waits for otherwise"
# PERTURBED: phbRestartCall, if(ws) r.message=title+": "+ws; -> "a Restart that waits says so"
# PERTURBED: phbLoad, while(wt.length && (qs+"&tids="+wt.map(encodeURIComponent).join( -> "the console is asked in a request it reads whole: fewer watched titles when the stems are many, none cut short"
# PERTURBED: phbUpsPaint, var rep=(u.why==="republished" && !u.fresh); -> "the same version published again is offered without an arrow to itself, and says what it is"
# PERTURBED: phbUpsPaint, tsub(say.prints,{name:String(u.title||u.id),ver:String(say.v||"")}) -> "Payload Manager's row names what starts at the next boot, with nothing to press"
# PERTURBED: phbUpsPaint, var nu=say.button?phbUpNote(it0):""; -> "an item's own note is under its Update, whole in the tip - and only its own"; without the button's test -> "...never on a row with nothing to press"
# PERTURBED: phbUpsPaint, nx=nx?nx+" \u00b7 "+nu:nu; -> "...after what the row says itself"
# PERTURBED: phbUpsPaint, (take?phbUpNote(phbItemFor(u.id,u.platform)):"") -> "...and under 'Update to' as well"; without `take` -> "...never on a row with nothing to press"
# PERTURBED: phbUpNote, phbNeedsText({needs:it.note_update}) -> "a television is shown no path in it"
# PERTURBED: phbNotRun, phbWhyText({why:it.why_not})||t("phb_not_runnable") -> "a file that is never run says why: ..."; t(it.why_not) -> "...and one whose row names no reason, or one this page has no word for, is not recognised"
# PERTURBED: phbTileLine (both lines), phbWhyNot, gameRow: phbNotRun(it) -> t("phb_not_runnable") -> "a file that is never run says why: ..."
# ...and for one install at a time, a row that waits its turn, how a press ended and a Queue row's two lines:
# PERTURBED: phbInstallAsk, if(!ir || ir.ok || !( -> "Update all on a PS4 installs every package, one after another"
# PERTURBED: phbInstallAsk, ir.busy===true || /install is already running/i.test(why) -> "Update all on a PS5 installs every package, one after another"
# PERTURBED: phbInstallAsk, ir.busy===true || /install is already running/i.test(why) -> "...and a refusal that is not about the turn is said at once"
# PERTURBED: phbInstallAsk, return phbInstallIdle(1800000,base,say) -> "a console that went away is not waited for"
# PERTURBED: phbInstallIdle, (onWait && ++gone>20) -> "a console that went away is not waited for"
# PERTURBED: phbHoldSay, if(h && !h.arm && !h.said && h.until<till) h.until=till; -> "...for hours, and no press is let go of as one that never came back"
# PERTURBED: phbHoldSay, if(a && a!==h && key.indexOf("u:")===0 && a.until<till) a.un -> "...for hours, and no press is let go of as one that never came back"
# PERTURBED: phbConsoleGet, {tag:String(rel.tag||""), sha:dg, job:r.job_id}, onPct); -> "...and says that one waits for its turn"
# PERTURBED: phbInstallAsk, if(free && ++quick>3) return ir; -> "...and one that is free and refuses all the same is asked four times, then its own words are the answer"
# PERTURBED: phbAct, false, base, o.pin, undefined, say); -> "a tile's own Install that waits for its turn says so"
# PERTURBED: phbDo, PHB.busyAt[it._k]=Date.now(); in what a press reports with -> "...is still at work after forty minutes of it, and is installed when its turn comes"
# PERTURBED: phbConsoleWith, return phbInstallIdle(1800000,b); -> "a partner is read, fetched and installed once its front end's install is over"
# PERTURBED: phbJobWatch, var turn=(j.waiting===true); -> "a row that waits its turn for ten minutes is waited for, and says so"
# PERTURBED: phbJobWatch, if(turn) stop=moved+4*3600*1000; -> "...for hours behind two big installs"
# PERTURBED: phbJobWatch, var say=turn?t("phb_waiting_turn"): -> "a row that waits its turn for ten minutes is waited for, and says so"
# PERTURBED: phbHoldSay, if(h && !h.arm && !h.said && h.until<till) h.until=till; -> "...for hours behind two big installs"
# PERTURBED: phbEndOf, skip:String(x.outcome||"")==="skipped" -> "a console where nothing was changed: its own sentence, as a warning, and not taken"
# PERTURBED: phbEndOf, (r && r.result && typeof r.result==="object" && r.result.out -> "a console where nothing was changed: its own sentence, as a warning, and not taken"
# PERTURBED: phbEndOf, phbKeySaid(x)|| -> "...in the reader's language when the answer names its key"
# PERTURBED: phbUpOne, return phbLoad(true).then(function(){ return !end.skip; }); -> "Update all counts what was taken"
# PERTURBED: phbUpOne, return phbAfter().then(function(){ return !end.skip; } -> "a console where nothing was changed: its own sentence, as a warning, and not taken"
# PERTURBED: phbGetOne, (res.partial||end.skip)?"warn":"ok" -> "Get more says the same"
# PERTURBED: phbJobWatch, &&jr.ok!==true) -> "an older PC's failed delivery is never 'already on this PC' in red"
# PERTURBED: phbConsolePldmgr, return {ok:true,outcome:"skipped",message:phbSaid(r.detail|| -> "...and so does a console's own page"
# PERTURBED: qOutcomeLabel, if(qWhenSaid(tk)) return tsub("q_out_delivered",{console:c}) -> "a Queue row's two lines: manual, running"
# PERTURBED: qOutcomeLabel, && s.k!=="download" && !why -> "a Queue row's two lines: both were left as they were"
# PERTURBED: qOutcomeLabel, if(Q_OUT_KEY[o]) return tsub(Q_OUT_KEY[o],{console:c}); -> "a Queue row's two lines: a console's own: an installer that ran once", "...: restarted"
# PERTURBED: qOutcomeLabel, how==="boot"?"q_out_staged_boot": -> "a Queue row's two lines: a console's own: in the autoload"
# PERTURBED: qRowReady, ||phbSaid((per[k].ready||{}).msg,"") -> "a Queue row's two lines: placed, and not listed yet"
# PERTURBED: qWhenSaid, if(r.wait || r.ready) return true; -> "a Queue row's two lines: manual, stopped"
# PERTURBED: qWhenSaid, /^(idle)?$/.test( -> "a Queue row's two lines: an installer, and the console to restart"
# PERTURBED: qWhenSaid, /^(after-game|after-transfer|restart|restart-console|next-bo -> "a Queue row's two lines: a HEN that runs"
# PERTURBED: qNextSaid, (n.k==="restart-console" && rr.key==="phb_upd_switch_next_st -> "a Queue row's two lines: manual, running"
# PERTURBED: qNextSaid, (n.k==="restart-console" && rr.key==="phb_upd_switch_next_st -> "a Queue row's two lines: a HEN that runs, with the tile's word"
# PERTURBED: qRowConsole, /^(skipped|failed)$/.test(String(per[pc].outcome||"")) -> "a Queue row's two lines: two PS5s, one with an older shop"
# PERTURBED: qNextLine, b=qSkippedLine(tk) -> "a Queue row's two lines: two PS5s, one with an older shop"
# PERTURBED: qSkippedLine, ((s.args&&s.args.console)?"":(qConName(id,plat)+": ")) -> "a Queue row's two lines: two PS5s, one with an older shop"
# PERTURBED: qSkippedLine, if(!some) return ""; -> "a Queue row's two lines: both were left as they were"
# ...and a double click:
# PERTURBED: phbSoon, return d>=0 && d<(ms||700); -> "a double click on Run asks and does not answer: a warning of its own"
# PERTURBED: phbPaintTile, if(!phbSoon(PHB.choiceAt,400)) -> "...nor does a double click on the tile press the verb that came up under it"
# PERTURBED: phbYes does not look at the clock, phbOpenQ gives a question no time -> "a double click on a tile asks and does not answer: a warning of its own", "...nor what the server asked back"
# PERTURBED: phbTileFor presses a tile at work -> "...and one that runs on its first press is sent once"
# PERTURBED: phbPaintTile, if(ev.repeat) return; -> "...nor a key that is held down"
# PERTURBED: phbGetOne, (!cur.arm || phbSoon(cur.at)) -> "...nor 'download it again?' in Get more"
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import check_web  # noqa: E402  (code_only and script_blocks: strings and comments blanked)

_fails = []
_n = [0]


def ok(cond, what, why=""):
    _n[0] += 1
    if not cond:
        _fails.append(what)
        line = "  FAIL: %s%s" % (what, (" - " + str(why)[:600]) if why else "")
        # A console that cannot print a mark (✕, ✓) still gets the line, with the mark replaced.
        enc = getattr(sys.stdout, "encoding", None) or "utf-8"
        print(line.encode(enc, "replace").decode(enc, "replace"))


# =================================================================================================
# THE PAGE, AS NODE CAN RUN IT
# =================================================================================================
class Page(object):
    """The page's main script, with its functions and top-level vars findable by name."""

    def __init__(self, html):
        self.html = html
        blocks = check_web.script_blocks(html)
        self.line, self.js = max(blocks, key=lambda b: len(b[1]))
        self.code, _t = check_web.code_only(self.js)
        # Every declaration found once, so lifting a hundred functions is a hundred lookups.
        self._fns = {}
        for m in re.finditer(r"(?:^|[^\w$.])function\s+([A-Za-z_$][\w$]*)\s*\(", self.code):
            if m.group(1) not in self._fns:
                self._fns[m.group(1)] = m
        self._harness = None

    def _span(self, start_brace):
        d = 0
        for j in range(start_brace, len(self.code)):
            c = self.code[j]
            if c == "{":
                d += 1
            elif c == "}":
                d -= 1
                if d == 0:
                    return j
        return -1

    def fn_span(self, name):
        m = self._fns.get(name)
        if not m:
            return None
        at = self.code.index("function", m.start())
        b = self.code.index("{", m.end())
        e = self._span(b)
        return (at, e + 1) if e > 0 else None

    def fn(self, name):
        s = self.fn_span(name)
        return self.js[s[0]:s[1]] if s else ""

    def fn_names(self, pattern):
        rx = re.compile(r"(?:%s)$" % pattern)
        return sorted(n for n in self._fns if rx.match(n))

    def var(self, name):
        m = re.search(r"(?m)^var\s+%s\s*=" % re.escape(name), self.code)
        if not m:
            return ""
        d = 0
        for j in range(m.end(), len(self.code)):
            c = self.code[j]
            if c in "{[(":
                d += 1
            elif c in "}])":
                d -= 1
            elif c == ";" and d == 0:
                return self.js[m.start():j + 1]
        return ""

    def en(self):
        """The English dictionary, key -> sentence."""
        at = self.code.index("var I18N={")
        en_at = self.code.index("en:{", at)
        e = self._span(self.code.index("{", en_at))
        block = self.js[en_at:e + 1]
        out = {}
        for m in re.finditer(r'(?<![\w$])([A-Za-z0-9_]+):"((?:[^"\\]|\\.)*)"', block):
            if m.group(1) not in out:
                out[m.group(1)] = json.loads('"' + m.group(2) + '"')
        return out


# Not lifted: they measure the header, and the panel's tests have no header.
SKIP = {"phbShiftFor", "phbAlign", "phbAlignSoon"}
EXTRA_FNS = ["apiAt", "api", "openPHB", "companionLost", "tryUpgrade", "resolveApi", "connPillFor",
             "renderQueue", "qSummary", "qIdleLabel", "allTasks", "cancelTask", "retryTask",
             "queuedTaskFor", "consoleLabel", "consolePlat", "consoleName", "consoleIsPs4",
             "qConName", "qStepCons", "qRowConsole", "qChild", "qChildrenPlayable", "qOutcomeLabel",
             "qStepsLine", "qStepsTip", "qNextOf", "qNextLine",
             # 4.0.0 (CONTRACT F4-F6): which game an item is for and what its version is on this console, the
             # game panel's own section, and the words a PC's folder has here
             "onTv", "pcPlace", "installedVersionOn", "flatFieldIsFor", "consoleStateOf", "onConsoleFor",
             "gameItemsOf", "gameCatalogue", "gameConsoleItems", "gameItemsLoad", "gameItemsFit", "gameRow", "gameKey",
             "gameSection", "gameRefresh", "gamePaint", "gameRowPaint", "gamePress",
             "qWaitSaid", "qRowReady", "qWhenSaid", "qDeferredOf", "qSkippedLine", "qNextSaid", "sendSize",
             # 4.0.3 (CONTRACT 1.1-1.3): the console this page is about - the panel's tabs, its facts line,
             # its drawer and its presses read it (tools/test_two_consoles_page.py runs them for two PS5s)
             "curId", "conMany", "conWords", "conOn", "curCon", "consoleForThisPage", "curResolve", "curSet",
             "curChanged", "curPhb", "curDrawer", "curSend", "connPaint",
             # 4.0.3: a sentence that names its console (conSaid), and which console Stop-all stops (restCon).
             # (4.0.4: restQuickShow and restQuickOn went with the header's Stop-all shortcut)
             "conSaid", "restCon",
             # 4.0.4 (CONTRACT Q1, Q2): one row per item - the queue's units, what each row draws and says, its X and its
             # Retry over the rows of a unit (tools/test_queue_units.py runs them; renderQueue and qSummary call them)
             "qIsFetch", "qKidIds", "qUnits", "qTerminal", "qBusy", "qPctOf", "qTaskStep", "qStepState", "qTaskKind",
             "qThenList", "qArchive", "qUnitSteps", "qStepReal", "qSegFrac", "qUnitView", "qUnitName", "qUnitPc",
             "qTaskDoing", "qDoingSaid", "qFailWhy", "qEndWord", "qUnitLabel", "qTaskDest", "qUnitDest", "qUnitOutcome",
             "qUnitMid", "qUnitNext", "qUnitTip", "qWantsRetry", "qCalm", "qLabelSet", "cancelUnit", "retryUnit",
             "hubWhy",
             # (4.0.4) the catalogue entry of a download's item and the queue's own copy of the catalogue, and a
             # download cleared off the list beside the copy it handed over (qKeep)
             "qItemOf", "qCatWanted", "qKeep",
             # (4.0.4, Wi-Fi) a row whose link dropped, waiting to pick it up again: its sentence while it is the row's message
             "qRunSaid"]
VARS = ["API_TIMEOUT", "PHB_HOLD_MS", "PHB", "PHB_NEVER_AUTO", "PHB_GAME_GUARD", "PHB_SELF_REPLACING",
        "PHB_GOLDHEN_PORTS", "PHB_AUTO_MS", "PHB_ICO_GET", "PHB_ICO_AGAIN", "PHB_ICO_PAGE",
        "Q_OUT_KEY", "Q_STEP_KEY", "Q_NEXT_ORDER", "Q_NEXT_KEY", "Q_STEP_AT", "Q_DOING_KEY", "Q_SWAP_MS", "Q_CAT",
        "PHB_SECTIONS", "PHB_SEC_KEY", "PHB_DOES_KEY", "PHB_ACT_KEY", "GPL", "CUR",
        # (4.0.4) the one slug the page writes, which phbSelfCheck reads
        "PMS_REPO"]

PRELUDE = r"""
var OUT={};
var NOW=1000000, _IMM=setImmediate;
Date.now=function(){ return NOW; };
var TIMERS=[], TID=0;
setTimeout=function(f,ms){ var id=++TID; TIMERS.push({id:id,f:f,at:NOW+(ms||0)}); return id; };
clearTimeout=function(id){ TIMERS=TIMERS.filter(function(x){ return x.id!==id; }); };
setInterval=function(){ return 0; };
clearInterval=function(){};
function micro(){ return new Promise(function(r){ _IMM(r); }); }
async function settle(n){ for(var i=0;i<(n||60);i++) await micro(); }
async function advance(ms){
  var end=NOW+ms;
  for(var guard=0;guard<200000;guard++){
    await settle(4);
    TIMERS.sort(function(a,b){ return (a.at-b.at)||(a.id-b.id); });
    var x=TIMERS[0];
    if(!x || x.at>end) break;
    TIMERS.shift(); if(x.at>NOW) NOW=x.at;
    try{ x.f(); }catch(e){ OUT.timerThrow=String(e&&e.stack||e); }
  }
  NOW=end; await settle();
}
/* ---- a DOM small enough to read ---- */
function FakeEl(tag,cls){
  this.tagName=String(tag||"div").toUpperCase(); this.className=cls||""; this.attrs={};
  this.children=[]; this.style={setProperty:function(k,v){ this[k]=String(v); }};
  this._html=""; this._text=""; this.parentNode=null;
  this.firstChild=null; this.parts={}; this.disabled=false; var self=this;
  this.classList={
    add:function(c){ if((" "+self.className+" ").indexOf(" "+c+" ")<0) self.className=(self.className+" "+c).replace(/^\s+/,""); },
    remove:function(c){ self.className=(" "+self.className+" ").split(" "+c+" ").join(" ").replace(/^\s+|\s+$/g,""); },
    contains:function(c){ return (" "+self.className+" ").indexOf(" "+c+" ")>=0; }
  };
}
Object.defineProperty(FakeEl.prototype,"innerHTML",{get:function(){ return this._html; },
  set:function(v){
    this._html=String(v); this.children=[]; this.firstChild=this._html?{}:null; this.parts={};
    var re=/class="([^"]+)"/g, m;
    while((m=re.exec(this._html))){ var cs=m[1].split(/\s+/);
      for(var i=0;i<cs.length;i++) if(!this.parts[cs[i]]) this.parts[cs[i]]=new FakeEl("div",m[1]); }
    var ri=/id="([^"]+)"/g;
    while((m=ri.exec(this._html))) if(!this.parts["#"+m[1]]) this.parts["#"+m[1]]=new FakeEl("button","");
    if(/<i><\/i>/.test(this._html)) this.parts["i"]=new FakeEl("i","");
  }});
Object.defineProperty(FakeEl.prototype,"textContent",{get:function(){ return this._text; },
  set:function(v){ this._text=String(v); }});
FakeEl.prototype.setAttribute=function(k,v){ this.attrs[k]=String(v); };
FakeEl.prototype.getAttribute=function(k){ return (k in this.attrs)?this.attrs[k]:null; };
FakeEl.prototype.removeAttribute=function(k){ delete this.attrs[k]; };
FakeEl.prototype.appendChild=function(c){ this.children.push(c); c.parentNode=this; this.firstChild=this.children[0]; return c; };
FakeEl.prototype.removeChild=function(c){ var i=this.children.indexOf(c); if(i>=0) this.children.splice(i,1); c.parentNode=null; this.firstChild=this.children[0]||null; return c; };
FakeEl.prototype.insertBefore=function(c,ref){ var i=this.children.indexOf(c); if(i>=0) this.children.splice(i,1);
  var j=ref?this.children.indexOf(ref):-1; if(j<0) this.children.push(c); else this.children.splice(j,0,c);
  c.parentNode=this; this.firstChild=this.children[0]; return c; };
FakeEl.prototype.querySelector=function(sel){
  sel=String(sel);
  var m=/\[data-(id|qid)="((?:[^"\\]|\\.)*)"\]/.exec(sel);
  if(m){ var key="data-"+m[1], val=m[2].replace(/\\"/g,'"');
    for(var i=0;i<this.children.length;i++) if(this.children[i].getAttribute(key)===val) return this.children[i];
    return null; }
  var last=sel.replace(/^\s+|\s+$/g,"").split(/[\s>]+/).pop();
  if(last==="i") return this.parts["i"]||null;
  if(last.charAt(0)==="#") return this.parts[last]||null;
  if(last.charAt(0)==="."){ var k=last.slice(1); if(this.parts[k]) return this.parts[k];
    for(var j=0;j<this.children.length;j++) if(this.children[j].classList.contains(k)) return this.children[j]; }
  return null;
};
FakeEl.prototype.querySelectorAll=function(){ return []; };
var DOM={};
function $(s){ return DOM[s]||null; }
function el(tag,cls,html){ var e=new FakeEl(tag,cls); if(html!=null) e.innerHTML=html; return e; }
function tile(){ var b=new FakeEl("button","row modtile phbtile tip");
  b.innerHTML='<span class="n"></span><span class="m"></span><span class="ch" style="display:none"></span>'; return b; }
/* ---- the page's world ---- */
var API="", API_ORIGIN="", API_PINNED=false, APP_VERSION="3.99.5";
var PROFILE={ps5:false,onConsole:false,consoleApi:"",platform:""};
var state={games:[],consoles:[],consoleById:{},queue:[],serverTasks:[],onConsole:false,health:null,console:""};
var _pcMiss=0, _pcLost=false;
var TOASTS=[], POLLQ=0, PAINTS=0, FETCHES=[];
function toast(m,k){ TOASTS.push([String(m),k||""]); }
function pollQueue(){ POLLQ++; }
function t(k){ return (k in EN)?EN[k]:k; }
function tsub(k,v){ var s=t(k),p; for(p in v){ if(!v.hasOwnProperty(p)) continue; s=s.split("{"+p+"}").join(String(v[p]==null?"":v[p])); } return s; }
function esc(s){ return String(s==null?"":s); }
function gb(n){ return String(n); }
function errText(r,f){ return (r&&(r.error||r.message))||f||"x"; }
function placeMenu(){} function phbAlignSoon(){} function mobSync(){}
function driveLabelOf(d){ return "drive "+d; }
function ghostShield(){} function pushPanel(){} function _showPHB(v){ if(!v) PHB.open=false; }
function paintPcOnly(){} function setConn(){} function loadLibrary(){} function loadDevices(){}
function loadStorage(){} function loadConsoles(){} function refreshHealth(){} function onConsoleBadge(){ state.onConsole=true; }
var LS={}; var localStorage={getItem:function(k){ return (k in LS)?LS[k]:null; },
  setItem:function(k,v){ LS[k]=String(v); }, removeItem:function(k){ delete LS[k]; }};
var FJT=function(){ return Promise.reject(new Error("no")); };
function fetchJSONTimeout(u,ms){ return FJT(u,ms); }
function resolveApiFrom(done){ done(); }
/* ---- the network: NET(url, opts) answers; every request is kept in FETCHES ---- */
var NET=function(){ return {ok:true}; };
function fetch(url,opts){
  url=String(url); FETCHES.push({url:url,method:(opts&&opts.method)||"GET",body:(opts&&opts.body)||null,mark:String(((opts&&opts.headers)||{})["X-PMS-Request"]||"")});
  var r; try{ r=NET(url,opts||{}); }catch(e){ return Promise.reject(e); }
  return Promise.resolve(r).then(function(o){
    if(o && o.__reject) throw new Error(o.__reject);
    var st=(o&&o.__status)||200;
    /* {__text:"..."} is a file's own bytes - what /api/fs/read sends - rather than JSON */
    /* {__bytes:"..."} is a file's bytes, one character per byte: text() decodes them as UTF-8, the
       way a browser does, and arrayBuffer() hands them over untouched */
    function raw(){ return (o&&typeof o.__bytes==="string")?Buffer.from(o.__bytes,"latin1")
                          :Buffer.from((o&&typeof o.__text==="string")?o.__text:JSON.stringify(o),"utf8"); }
    return {ok:st<400,status:st,json:function(){ return Promise.resolve(o); },
            text:function(){ return Promise.resolve((o&&typeof o.__bytes==="string")?raw().toString("utf8")
                                                    :(o&&typeof o.__text==="string")?o.__text:JSON.stringify(o)); },
            arrayBuffer:function(){ var b=raw(); return Promise.resolve(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)); }};
  });
}
/* what a request carried, as text: a body sent as bytes is read back one character per byte */
function bodyText(b){ return (b instanceof Uint8Array)?Buffer.from(b).toString("latin1"):String(b==null?"":b); }
var PC="http://pc:8710";
/* A row every PC of this page's age sends (one that stays to the next boot): how the page knows that PC has its rules (phbSameRules). */
var AGE={id:"byepervisor-reborn",kind:"payload",platform:"PS5",title:"Byepervisor",layer:"jailbreak",stays:"boot",repo:"x/bye",asset:"bye",offer:true,_k:"bye|"};
function baseOf(u){ return u.indexOf(PC)===0?"pc":(u.indexOf("https://")===0?"web":"console"); }
function pathOf(u){ return u.indexOf(PC)===0?u.slice(PC.length):u; }
function urls(pred){ return FETCHES.filter(function(f){ return !pred||pred(f); }).map(function(f){ return f.url; }); }
function deferred(){ var d={}; d.p=new Promise(function(res,rej){ d.res=res; d.rej=rej; }); return d; }
"""


def harness(page, extra_vars=None):
    if page._harness is not None and not extra_vars:
        return page._harness
    names = [n for n in page.fn_names(r"phb\w*") if n not in SKIP] + EXTRA_FNS
    parts = []
    for n in names:
        s = page.fn(n)
        if s:
            parts.append(s)
    vs = []
    for v in VARS + list(extra_vars or []):
        s = page.var(v)
        if s:
            vs.append(s)
    en = page.en()
    out = (PRELUDE + "var EN=" + json.dumps(en) + ";\nvar I18N={en:EN};\n" + "\n".join(vs) + "\n" + "\n".join(parts) +
           "\n/* repaints are counted */\nvar _realPaint=phbPaint; phbPaint=function(){ PAINTS++; return _realPaint(); };\n")
    if not extra_vars:
        page._harness = out
    return out


def run_js(js):
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return {"__error": "it did not finish in two minutes"}
    finally:
        try:
            os.unlink(f.name)
        except OSError:
            pass
    lines = [l for l in (r.stdout or "").splitlines() if l.strip()]
    if r.returncode != 0 or not lines:
        return {"__error": ((r.stderr or "") + (r.stdout or ""))[-900:] or
                "it printed nothing - a promise it waited on never settled"}
    try:
        return json.loads(lines[-1])
    except ValueError:
        return {"__error": lines[-1][:400]}


def case(page, body):
    js = (harness(page) + "\n(async function(){\n" + body +
          "\n})().then(function(){ console.log(JSON.stringify(OUT)); },"
          "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n")
    return run_js(js)


def perturb(html, page, fn_name, old, new, count=1):
    """The page with ONE edit inside one function. The edit must match, or there is nothing to test."""
    src = page.fn(fn_name)
    n = src.count(old)
    ok(n == count, "the perturbation for %s still matches its text" % fn_name,
       "%r found %d times, expected %d" % (old[:80], n, count))
    if n != count:
        return None
    return Page(html.replace(src, src.replace(old, new), 1))


def check(name, page, html, body, judge, perturbations):
    """Run `body`; `judge(out)` returns a list of (ok, what, why). Then each perturbation must make
    at least one of them fail."""
    out = case(page, body)
    if out.get("__error"):
        ok(False, "%s runs clean" % name, out["__error"])
        return out
    for good, what, why in judge(out):
        ok(good, "%s: %s" % (name, what), why)
    for fn_name, old, new in perturbations:
        bad = perturb(html, page, fn_name, old, new)
        if bad is None:
            continue
        o2 = case(bad, body)
        if o2.get("__error"):
            ok(True, "%s: the case notices %s being broken (it crashes)" % (name, fn_name))
            continue
        broken = [w for g, w, _y in judge(o2) if not g]
        if "-v" in sys.argv:                          # what each edit turned red, for the list at the top
            print("    PERTURBED %s: %s -> %s" % (fn_name, old[:70].replace("\n", " "), "; ".join(broken)[:300]))
        ok(bool(broken), "%s: the case notices when the fix in %s is taken out" % (name, fn_name),
           "it still passed with %r -> %r" % (old[:70], new[:70]))
    return out


# =================================================================================================
# THE CASES
# =================================================================================================
LANE_RESET = r"""
PHB.console="25301f11020487ef"; PHB.cid="25301f11020487ef"; PHB.servedCid="25301f11020487ef";
PHB.ups=[{id:"x",platform:"PS5",newer:true}]; PHB.upsFor="25301f11020487ef"; PHB.sig="s1";
PHB.items=[{id:"a"}]; PHB.pcName="ASUS-LAP";
var g0=PHB.loadGen, c0=PHB.checkGen;
API=""; state.onConsole=true; PROFILE.onConsole=true; PROFILE.consoleApi="";
FJT=function(){ return Promise.resolve({ok:true,on_console:false}); };
await new Promise(function(res){ tryUpgrade([PC],0,res); });
OUT.up={api:API, base:PHB.base, console:PHB.console, ups:PHB.ups.length, upsFor:PHB.upsFor,
        served:PHB.servedCid, sig:PHB.sig, items:PHB.items.length, gen:PHB.loadGen>g0, cgen:PHB.checkGen>c0,
        name:PHB.pcName};
PHB.console="ps5"; PHB.ups=[{id:"y"}]; _pcMiss=2;
companionLost();
OUT.lost={api:API, base:PHB.base, console:PHB.console, ups:PHB.ups.length, served:PHB.servedCid};
API_PINNED=true; API="http://dead:8710"; PHB.base=API; PHB.console="ps4";
FJT=function(){ return Promise.reject(new Error("off")); };
await new Promise(function(res){ resolveApi(res); });
OUT.pin={api:API, base:PHB.base, console:PHB.console};
API=PC; PHB.base=PC; state.onConsole=false; PHB.console="keep";
FJT=function(){ return Promise.resolve({ok:true,on_console:false}); };
await new Promise(function(res){ tryUpgrade([PC],0,res); });
OUT.same={console:PHB.console};
"""


def judge_lane_reset(o):
    up, lost, pin = o.get("up", {}), o.get("lost", {}), o.get("pin", {})
    return [
        (up.get("api") == "http://pc:8710" and up.get("base") == "http://pc:8710",
         "adopting a PC moves the panel's server with the page", up),
        (up.get("console") == "" and up.get("ups") == 0 and up.get("upsFor") == ""
         and up.get("sig") == "" and up.get("items") == 0,
         "...and clears the console, the update rows and the tiles", up),
        (up.get("served") == "25301f11020487ef", "...and keeps the console that served the page", up),
        (up.get("name") == "", "...and forgets the last PC's name, which a 3.99.4 PC never replaces", up),
        (up.get("gen") and up.get("cgen"), "...and retires every load and check in flight", up),
        (lost.get("api") == "" and lost.get("base") == "" and lost.get("console") == ""
         and lost.get("ups") == 0 and lost.get("served") == "25301f11020487ef",
         "falling back to the console resets it the same way", lost),
        (pin.get("api") == "" and pin.get("base") == "" and pin.get("console") == "",
         "...and so does a pinned PC that does not answer", pin),
        (o.get("same", {}).get("console") == "keep",
         "adopting the PC the page is already on changes nothing", o.get("same")),
    ]


PINNED_CONSOLE_CHAIN = r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.platform="PS4"; PHB.tls="ok";
PHB.hbDir="/data/pkg-mutant-shop/homebrews";
var IT={id:"DCST00001",kind:"homebrew",platform:"PS4",title_id:"DCST00001",repo:"x/reso",ext:".pkg",
        _k:"DCST00001|",data_files:{"list.json":{dest:"/data/reso/list.json",create:"[]"}}};
var FETCHD=null;
NET=function(u,o){
  if(baseOf(u)==="pc") return {ok:true,platform:"PS4",console:"ps4",items:[],sig:"pc"};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",
     assets:[{name:"Resonance-v2.pkg",url:"http://gh/a",size:100,digest:"ab"}]};
  if(u.indexOf("/api/engine/fetch")===0){ FETCHD=deferred(); return FETCHD.p; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:5,state:"done",msg:"Downloaded"};
  if(u.indexOf("/api/install")===0) return {ok:true,message:"queued"};
  if(u.indexOf("/api/fs/stat")===0) return {ok:false};
  if(u.indexOf("/api/fs/write")===0) return {ok:true};
  return {ok:true};
};
var p=phbConsoleGet(IT,null,"",function(){},false);
await advance(3000);
OUT.asked=!!FETCHD;
/* the page adopts a PC while the console is still answering the fetch - so every step after it,
   the job watch first, starts after the switch */
API=PC; state.onConsole=false; phbLaneReset();
FETCHD.res({ok:true,job_id:5});
await advance(20000);
OUT.r=await p;
await advance(5000);
OUT.panelBase=PHB.base;
OUT.chain=urls(function(f){ return /\/api\/(payloads\/upstream|engine\/fetch|download\/status|install|fs\/)/.test(pathOf(f.url)); })
            .map(function(u){ return baseOf(u)+" "+pathOf(u).split("?")[0]; });
"""


def judge_pinned_console(o):
    chain = o.get("chain") or []
    kinds = set(c.split(" ", 1)[1] for c in chain)
    return [
        ((o.get("r") or {}).get("ok") is True, "the chain finishes", o.get("r")),
        (o.get("panelBase") == "http://pc:8710", "...while the panel itself moved to the PC",
         o.get("panelBase")),
        (bool(chain) and all(c.startswith("console ") for c in chain),
         "...and every step of the chain still went to the console it started on", chain),
        ({"/api/download/status", "/api/install", "/api/fs/write"} <= kinds,
         "...the job watch, the install and the data file among them", sorted(kinds)),
    ]


PINNED_PC_WATCH = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PROFILE.onConsole=true; PROFILE.consoleApi="";
var IT={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv-ps5.elf",_k:"ftpsrv|f"};
PHB.items=[IT]; var B=tile(); var SENDD=null;
NET=function(u,o){
  if(baseOf(u)==="pc"){
    var p=pathOf(u);
    if(p.indexOf("/api/payloads/send")===0){ SENDD=deferred(); return SENDD.p; }
    if(p.indexOf("/api/download/status")===0) return {ok:true,job_id:"job-7",state:"done",msg:"Sent",result:{ok:true}};
    return {ok:true,platform:"PS5",console:"ps5",items:[],sig:"a"};
  }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:0,state:"idle"};
  return {ok:true,on_console:true,items:null,platform:"PS5",console:"25301f11020487ef",state:{}};
};
phbDo(IT,B,"send",false,0);
await advance(500);
/* the PC has not answered the press yet when the page falls back to the console */
API=""; state.onConsole=true; phbLaneReset();
SENDD.res({ok:true,job_id:"job-7",lane:"fetch"});
await advance(30000);
OUT.watch=urls(function(f){ return pathOf(f.url).indexOf("/api/download/status")===0; }).map(baseOf);
OUT.toasts=TOASTS.map(function(x){ return x[0]; });
OUT.dls=phbDlCount();
"""


def judge_pinned_pc(o):
    w = o.get("watch") or []
    return [
        (bool(w) and all(b == "pc" for b in w),
         "a PC's job is watched on the PC even after the page falls back to the console", w),
        ("Sent" in (o.get("toasts") or []), "...and its answer is the press's answer", o.get("toasts")),
        (o.get("dls") == 0, "...and it leaves no Cancel behind", o.get("dls")),
    ]


OVERRIDE = r"""
PROFILE.onConsole=true; PROFILE.consoleApi=""; API=PC; PHB.base=PC; state.onConsole=false;
PHB.servedCid="25301f11020487ef"; PHB.open=true;
state.games=[{title_id:"PPSA01",installed_version:"09.99"}];          /* the PC's library */
var CAT={items:[
  {id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv-ps5.elf",asset:"ftpsrv",repo:"x/ftp",port:2121},
  {id:"PPSA01",kind:"homebrew",platform:"PS5",title_id:"PPSA01",shape:"pkg",ext:".pkg",size:5,repo:"x/app",
   param_is_tag:true},
  /* stopped - the console asked about it and it is not running - so a Run of it is sent */
  {id:"nanodns",kind:"payload",platform:"PS5",file:"nanodns.elf",asset:"nanodns",repo:"x/dns"},
  /* never asked about: unknown, which is not "stopped" (A7.1) */
  {id:"hyperhen",kind:"payload",platform:"PS5",file:"hyperhen.elf",asset:"hyperhen",repo:"x/hh"}]};
var CAN=false;
NET=function(u,o){
  if(baseOf(u)==="pc"){
    var p=pathOf(u);
    if(p.indexOf("/api/payloads?")===0) return {ok:true,api:2,platform:"PS5",console:"ps5",
      console_id:"25301f11020487ef",console_answered:CAN,pc_name:"ASUS-LAP",sig:"p"+(CAN?1:0),items:[]};
    return {ok:true,items:[]};
  }
  if(u.indexOf("assets/payloads-catalog.json")===0) return CAT;
  if(u.indexOf("/api/library")===0) return {games:[{title_id:"PPSA01",installed_version:"01.02"}]};
  if(u.indexOf("/api/health")===0) return {ok:true,on_console:true,apps_sig:"A1"};
  if(u.indexOf("/api/payloads/updates")===0) return {};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v9",assets:[{name:"ftpsrv-ps5.elf",size:5}]};
  if(u.indexOf("/api/payloads/load")===0) return {ok:true,ran:"ftpsrv.elf"};
  if(u.indexOf("/api/payloads/apply")===0) return {ok:true,restart:"started",rid:1,steps:[]};
  if(u.indexOf("/api/payloads/restarted")===0) return {ok:true,state:"done"};
  if(u.indexOf("/api/install")===0) return {ok:true};
  if(u.indexOf("/api/payloads")===0) return {ok:true,on_console:true,platform:"PS5",console:"25301f11020487ef",
      items:null,api:2,sig:"c1",usig:"u1",
      state:{have:[{n:"ftpsrv.elf",s:1},{n:"nanodns.elf",s:1},{n:"hyperhen.elf",s:1}],live:["ftpsrv.elf"],
             live_asked:["ftpsrv","nanodns"],apps:["PPSA01"],kept:[{n:"a.pkg",s:5,p:"/data/a.pkg"}]}};
  if(baseOf(u)==="web") return {__status:404};
  return {ok:true};
};
PHB.cantMiss=NOW-11000;        /* (4.0.3) the PC's second "cannot see it" in a row, ten seconds after the first, switches it */
phbLoad().then(function(){ return phbCheck(false); });
await advance(30000);
var hb=null, pay=null, dns=null, hh=null;
PHB.items.forEach(function(i){ if(i.id==="PPSA01") hb=i; if(i.id==="ftpsrv") pay=i; if(i.id==="nanodns") dns=i;
  if(i.id==="hyperhen") hh=i; });
OUT.on={cant:PHB.pcCantReach, base:PHB.base, items:PHB.items.length,
        inst:hb&&hb.inst_version, live:pay&&pay.live, dnsLive:dns&&dns.live, hhLive:hh?hh.live:"none",
        library:urls(function(f){ return pathOf(f.url).indexOf("/api/library")===0; }).map(baseOf),
        check:urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).map(baseOf),
        upstream:urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/upstream")===0; }).map(baseOf)};
FETCHES=[];
phbDo(dns,tile(),"run",false,0); phbDo(hb,tile(),"install",false,0);
await advance(5000);
OUT.press=urls(function(f){ var p=pathOf(f.url); return p.indexOf("/api/payloads/load")===0||p.indexOf("/api/install")===0; }).map(baseOf);
/* A RUN OF SOMETHING THE CONSOLE SAYS RUNS IS ITS RESTART: never a load of a second copy beside it */
FETCHES=[]; TOASTS=[];
phbDo(pay,tile(),"run",false,0);
await advance(3000);
OUT.again=urls(function(f){ return /^\/api\/payloads\/(load|apply)/.test(pathOf(f.url)); }).map(function(u){ return baseOf(u)+pathOf(u); });
OUT.againSaid=TOASTS.map(function(x){ return x[0]; });
CAN=true; NOW+=16000; phbCantReachTick(); await advance(2000);
OUT.back={cant:PHB.pcCantReach, base:PHB.base};
"""


def judge_override(o):
    on = o.get("on") or {}
    return [
        (on.get("cant") is True and on.get("base") == "",
         "a PC that cannot see the console that served the page hands the panel to that console", on),
        (on.get("library") and all(b == "console" for b in on["library"]),
         "...reads the console's own library", on.get("library")),
        (on.get("inst") == "01.02", "...and takes the installed numbers from it, not the PC's", on.get("inst")),
        (on.get("live") is True and on.get("dnsLive") is False and on.get("hhLive") is None
         and on.get("items") == 4,
         "...and draws the console's tiles, running, stopped and unknown as the console says", on),
        (on.get("check") and all(b == "console" for b in on["check"])
         and on.get("upstream") and all(b == "console" for b in on["upstream"]),
         "...and its update sweep asks the console", on),
        (o.get("press") and len(o["press"]) == 2 and all(b == "console" for b in o["press"]),
         "Run and Install reach the console in the override", o.get("press")),
        # REWRITTEN 4.0.0: it sent nothing and said "already running". A Run of what runs starts it again.
        (o.get("again") == ["console/api/payloads/apply?name=ftpsrv&stage=0&restart=1&explicit=1"]
         and any("was restarted" in s for s in (o.get("againSaid") or [])),
         "...and a Run of a payload that console says is running is its restart there, and loads no second copy", (o.get("again"), o.get("againSaid"))),
        ((o.get("back") or {}).get("cant") is False and (o.get("back") or {}).get("base") == "http://pc:8710",
         "...and the panel goes back to the PC once it can see the console again", o.get("back")),
    ]


STALE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false;
var Q=[];
NET=function(u){ if(pathOf(u).indexOf("/api/payloads")===0){ var d=deferred(); Q.push(d); return d.p; } return {ok:true}; };
/* the first request is out before the second load starts (a load that is already superseded
   before it asks does not ask at all) */
var p1=phbLoad(true); await settle();
var p2=phbLoad(false); await settle();
Q[1].res({ok:true,platform:"PS5",console:"ps5",sig:"new",items:[{id:"B",kind:"payload",platform:"PS5"}]});
await settle();
Q[0].res({ok:true,platform:"PS5",console:"ps5",sig:"old",items:[{id:"A",kind:"payload",platform:"PS5"}]});
await settle();
OUT.items=PHB.items.map(function(i){ return i.id; }); OUT.sig=PHB.sig;
var p3=phbLoad(false); await settle();
API=""; state.onConsole=false; phbLaneReset(); await settle();
Q[2].res({ok:true,platform:"PS5",console:"ps5",sig:"lane",items:[{id:"C",kind:"payload",platform:"PS5"}]});
await settle();
OUT.afterLane=PHB.items.map(function(i){ return i.id; });
"""


def judge_stale(o):
    return [
        (o.get("items") == ["B"] and o.get("sig") == "new",
         "an older answer that lands last does not overwrite the newer one", o),
        ("C" not in (o.get("afterLane") or []), "...and an answer from the lane the page left is dropped",
         o.get("afterLane")),
    ]


COALESCE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=1; PHB.open=true;
var Q=[], MODE="defer";
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
NET=function(u){
  if(pathOf(u).indexOf("/api/payloads/updates")===0){
    if(MODE==="defer"){ var d=deferred(); Q.push(d); return d.p; }
    return {ok:true,items:[]};
  }
  return {ok:true,platform:"PS5",console:"ps5",items:[],sig:"s"};
};
var c1=phbCheck(false), c2=phbCheck(false), c3=phbCheck(true);
await settle();
OUT.same=(c1===c2 && c2===c3); OUT.n1=nUpd();
Q[0].res({ok:true,items:[]}); await settle();
OUT.n2=nUpd(); OUT.forced=urls().slice(-1)[0].indexOf("force=1")>=0;
Q[1].res({ok:true,items:[]}); await settle();
OUT.n3=nUpd();
var fin=false; c1.then(function(){ fin=true; }); await settle(); OUT.fin=fin;
/* automatic checks: at most one in thirty seconds, explicit ones at once */
MODE="now"; PHB.lastAutoCheck=0; var b=nUpd();
phbAutoCheck(); await settle(); OUT.a1=nUpd()-b;
NOW+=5000; phbAutoCheck(); phbAutoCheck(); await settle(); OUT.a2=nUpd()-b; OUT.timer=!!PHB.autoT;
await advance(26000); OUT.a3=nUpd()-b;
NOW+=1000; phbCheck(false); await settle(); OUT.a4=nUpd()-b;
/* ...and when the PC's update signal moves: the poll asks at once; any other load asks for a check
   that a check chained after it takes the place of */
var answers=[];
for(var ci=1;ci<=6;ci++) answers.push({ok:true,api:2,platform:"PS5",console:"ps5",sig:"s"+ci,csig:"c"+ci,items:[]});
var ai=0;
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads")===0) return answers[Math.min(ai++,answers.length-1)];
  return {ok:true}; };
NOW+=60000; PHB.csig=""; PHB.sigBase=false; b=nUpd();
await phbLoad(true,true); await advance(10); OUT.p1=nUpd()-b;                 /* c1: the first look */
await phbLoad(true,false); await advance(10); OUT.p2=nUpd()-b;                /* c2, a refused press's reload */
NOW+=40000;
await phbLoad(true,false).then(function(){ return phbCheck(false); }); await advance(10);
OUT.p3=nUpd()-b;                                                              /* c3, with a check chained */
NOW+=40000;
await phbLoad(true,true); await advance(10); OUT.p4=nUpd()-b;                 /* c4, the poll */
await phbLoad(true,true); await advance(10); OUT.p5=nUpd()-b;                 /* c5 at once: inside the window */
await advance(31000); OUT.p6=nUpd()-b;
"""


def judge_coalesce(o):
    return [
        (o.get("same") is True and o.get("n1") == 1,
         "a check asked for while one runs gets the running check's promise", o),
        (o.get("n2") == 2 and o.get("forced") is True,
         "...and the check runs once more when it ends, forced if any ask was", o),
        (o.get("n3") == 2 and o.get("fin") is True, "...once only, and the first caller's promise ends", o),
        (o.get("a1") == 1 and o.get("a2") == 1 and o.get("timer") is True,
         "an automatic check runs at once, and a second one inside thirty seconds waits", o),
        (o.get("a3") == 2, "...and runs once when the window ends", o),
        (o.get("a4") == 3, "an explicit check is never held back by that window", o),
        (o.get("p1") == 0, "the first look at the update signal checks nothing", o),
        (o.get("p2") == 1, "a load nobody checks after still gets its check when the signal moved", o),
        (o.get("p3") == 2, "...and a load with a check chained after it gets that one only", o),
        (o.get("p4") == 3 and o.get("p5") == 3 and o.get("p6") == 4,
         "the poll asks at once, and a move inside thirty seconds waits for the window", o),
    ]


SIG = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false;
var X={id:"X",kind:"payload",platform:"PS5"}; PHB.items=[X]; PHB.sig="abc";
NET=function(u){ return {ok:true,api:2,sig:"abc",csig:"c",unchanged:true}; };
var p0=PAINTS; await phbLoad(true,true);
OUT.pc={sent:urls().slice(-1)[0].indexOf("sig=abc")>=0, same:PHB.items[0]===X, paints:PAINTS-p0};
/* the console's lane, a console that understands */
FETCHES=[]; PHB.base=""; API=""; state.onConsole=true; PHB.onConsole=true; PHB.conApi=2;
PHB.cat={items:[]}; var Y={id:"Y",kind:"payload",platform:"PS5"}; PHB.items=[Y]; PHB.sig="cs1";
NET=function(u){ return {ok:true,api:2,sig:"cs1",usig:"u",unchanged:true}; };
p0=PAINTS; await phbLoad(true,true);
OUT.con={sent:urls().slice(-1)[0].indexOf("sig=cs1")>=0, same:PHB.items[0]===Y, paints:PAINTS-p0,
         catalogue:urls(function(f){ return f.url.indexOf("payloads-catalog")>=0; }).length};
/* ...and one that does not is not sent it */
FETCHES=[]; PHB.conApi=1;
NET=function(u){ return {ok:true,platform:"PS5",console:"c",items:null,state:{live:[],kept:[],apps:[]}}; };
await phbLoad(true,true);
OUT.old={sent:urls().slice(-1)[0].indexOf("sig=")>=0};
"""


def judge_sig(o):
    pc, con, old = o.get("pc") or {}, o.get("con") or {}, o.get("old") or {}
    return [
        (pc.get("sent") and pc.get("same") and pc.get("paints") == 0,
         "the poll says what it has, and an unchanged answer leaves the tiles as they are", pc),
        (con.get("sent") and con.get("same") and con.get("paints") == 0 and con.get("catalogue") == 0,
         "...on the console's lane too, without reading the catalogue again", con),
        (old.get("sent") is False, "...and an older console is never sent a signature", old),
    ]


ACCEPT = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; DOM["#phbUps"]=new FakeEl("div",""); PHB.platform="PS5";
var ROW={id:"ftpsrv",platform:"PS5",title:"FTP",newer:true,have:"1.0",tag:"v2"};
var R=[]; NET=function(u){ R.push(u); return R.length===1?RA:RB; };
async function go(){ R=[]; FETCHES=[]; PHB.ups=[]; PHB.upsFor=""; PHB.upsPcOnly=false; await phbCheck(false); await settle(); }
/* a) a console was asked for, and the PC answered about something else */
PHB.pcApi=2; PHB.console="ps5"; PHB.cid="25301f11020487ef"; PHB.servedCid="";
var RA={ok:true,per_console:false,console:"",items:[ROW]}, RB={ok:true,per_console:false,console:"",items:[ROW]};
await go();
OUT.a={asks:R.length, second:(R[1]||"").indexOf("console=25301f11020487ef")>=0, ups:PHB.ups.length,
       html:DOM["#phbUps"]._html};
/* b) the PC answered about that console */
RA={ok:true,per_console:true,console:"ps5",console_id:"25301f11020487ef",items:[ROW]};
await go();
OUT.b={asks:R.length, ups:PHB.ups.length, upsFor:PHB.upsFor};
/* c) a fresh PC: no console anywhere */
PHB.console=""; PHB.cid=""; PHB.servedCid="";
RA={ok:true,items:[ROW]};
await go();
OUT.c={ups:PHB.ups.length, upsFor:PHB.upsFor, pcOnly:PHB.upsPcOnly, html:DOM["#phbUps"]._html};
/* d) a 3.99.4 PC */
PHB.pcApi=1; PHB.console="ps5"; PHB.cid="";
RA={ok:true,per_console:false,console:"",items:[ROW]};
await go();
OUT.d={ups:PHB.ups.length, upsFor:PHB.upsFor};
"""


def judge_accept(o, en):
    a, b, c, d = (o.get(k) or {} for k in "abcd")
    return [
        (a.get("asks") == 2 and a.get("second") and a.get("ups") == 0,
         "a list that is not about the console asked for is not taken, after one re-ask by its id", a),
        (en["phb_not_checked"] in (a.get("html") or ""), "...and the drawer says it is not checked yet",
         (a.get("html") or "")[-300:]),
        (b.get("asks") == 1 and b.get("ups") == 1 and b.get("upsFor") == "ps5",
         "a list about that console is taken, and the bold tag is for it", b),
        (c.get("ups") == 1 and c.get("upsFor") == "" and c.get("pcOnly") is True
         and en["phb_ups_pc_only"] in (c.get("html") or ""),
         "a fresh PC with no console takes its folder's list, labelled as such", c),
        (d.get("ups") == 1 and d.get("upsFor") == "ps5",
         "a 3.99.4 PC is taken by the 3.99.4 rule, and the bold tag still shows", d),
    ]


# THE UPDATES DRAWER OF A CONSOLE LISTS WHAT THAT CONSOLE HAS, OR WHAT WAITS FOR IT. A row of the copy in this PC's folder alone is
# one nobody asked for a console's sake; where no console is set up it is the whole list.
ABOUT = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span",""); PHB.platform="PS5"; PHB.pcApi=2;
function it(id,con,x){ var o={id:id,platform:"PS5",title:"T-"+id,kind:"payload",shape:"elf",here:true,con:con}; for(var k in x||{}) o[k]=x[k]; o._k=id+"|"; return o; }
function con(x){ var o={held:false,running:false,installed:null,answered:true,version:"",version_from:""}; for(var k in x||{}) o[k]=x[k]; return o; }
function row(id,x){ var o={id:id,platform:"PS5",title:"T-"+id,newer:true,have:"1.0",have_from:"folder",tag:"v2",asset:"a.elf"}; for(var k in x||{}) o[k]=x[k]; return o; }
var ITEMS=[it("gone",con()), it("held",con({held:true,version:"1.0",version_from:"payload-manager"})), it("kept",con({held:true})), it("runs",con({running:true,version_from:"running-unknown"})),
           it("named",con({held:null,running:null,version:"1.0",version_from:"running"})), it("owed",con()), it("app",con({installed:true}),{kind:"homebrew",shape:"pkg",installed:true}),
           it("noapp",con({installed:false}),{kind:"homebrew",shape:"pkg",installed:false}), it("file",con(),{place:"/data/x.zip",shape:"file"}), it("shop",con(),{ours:true})];
var UPS=ITEMS.map(function(i){ return row(i.id,i.id==="held"?{have_from:"payload-manager"}:{}); }).concat([row("new",{})]);
var ANS={ok:true,per_console:true,console:"ps5",console_id:"25301f11020487ef",items:UPS}, POSTS=[];
NET=function(u,o){ var p=pathOf(u).split("?")[0];
  if(p==="/api/payloads/updates") return ANS;
  if(p==="/api/payloads/update"){ POSTS.push(JSON.parse(o.body).id); return {ok:true,message:"x"}; }
  if(p==="/api/payloads") return {ok:true,platform:"PS5",console:"ps5",items:ITEMS,sig:"z",api:2};
  return {ok:true}; };
function seen(){ return ((DOM["#phbUps"]._html||"").match(/data-up="([^"|]+)/g)||[]).map(function(s){ return s.slice(9); }); }
PHB.console="ps5"; PHB.cid="25301f11020487ef"; PHB.items=ITEMS;
state.serverTasks=[{id:"w1",state:"held",waits:"offline",phb:{item:"owed",platform:"PS5",targets:["ps5"]}}];
await phbCheck(true); await settle(); OUT.con={rows:seen(), badge:DOM["#phbUpN"].textContent, toast:TOASTS.slice(-1), html:DOM["#phbUps"]._html, all:PHB.ups.length};
var all=DOM["#phbUps"].parts["#phbUpAll"]; all.onclick(); await advance(9000); OUT.took=POSTS.slice();
/* ...and where no console is set up, the folder is what there is */
PHB.console=PHB.cid=""; PHB.servedCid=""; ANS={ok:true,items:UPS}; TOASTS=[]; await phbCheck(true); await settle();
OUT.pc={rows:seen().length, badge:DOM["#phbUpN"].textContent, html:DOM["#phbUps"]._html};
"""


def judge_about(o, en):
    c, p = o["con"], o["pc"]
    want = ["held", "kept", "runs", "named", "owed", "app", "file", "shop", "new"]
    one = en["phb_on_pc"].replace("{v}", "1.0")
    vv = re.findall(r'data-up="([^"|]+)[^>]*>.*?<span class="vv">(.*?)<b>', c["html"], re.S)
    return [
        (sorted(c["rows"]) == sorted(want),
         "a console's drawer lists what that console has, runs or waits for - and not what is in this PC's folder alone", c["rows"]),
        (c["badge"] == str(len(want)) and c["all"] == len(want) and c["toast"] == [[en["phb_upd"].replace("{n}", str(len(want))), "ok"]],
         "...and its badge and its words count those", (c["badge"], c["toast"])),
        (o["took"] and not {"gone", "noapp"} & set(o["took"]) and {"held", "app"} <= set(o["took"]),
         "...and Update all takes none that is not in it", o["took"]),
        (sorted(k for k, v in vv if v) == ["held"] and dict(vv)["held"].startswith("1.0") and len(vv) == len(want),
         "...with the version of what the console has, never the one in this PC's folder", vv),
        (p["rows"] == len(want) + 2 and p["badge"] == str(len(want) + 2) and one in p["html"],
         "where no console is set up the PC's folder is the whole list, and each version is said to be there", (p["rows"], p["badge"])),
    ]


SERVED = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console=""; PHB.servedCid="";
phbNoteServed({ok:true,on_console:true,console_id:"d125ea52a73e6877"});
phbNoteServed({ok:true,on_console:true,console_id:"somebody-else"});
phbNoteServed({ok:true,on_console:false,console_id:"pc"});
OUT.served=PHB.servedCid;
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  return {ok:true,platform:"PS4",console:"",items:[],sig:"z"}; };
await phbLoad(false); await phbCheck(false); await settle();
OUT.load=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads?")===0; })[0]||"";
OUT.chk=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; })[0]||"";
"""


def judge_served(o):
    return [
        (o.get("served") == "d125ea52a73e6877", "the console that served the page is noted once, from its own health", o),
        ("console=d125ea52a73e6877" in (o.get("load") or "") and "console=d125ea52a73e6877" in (o.get("chk") or ""),
         "after adoption the tiles and the check ask the PC about that console", o),
    ]


CAT_FIRST = r"""
state.onConsole=true; PHB.onConsole=false; PHB.base=""; API=""; PROFILE.platform="ps5";
NET=function(u){
  if(u.indexOf("assets/payloads-catalog.json")===0) return REALCAT;
  if(u.indexOf("/api/payloads")===0) return {ok:true,on_console:true,platform:"PS5",console:"25301f11020487ef",
      items:null,state:{live:[],kept:[],apps:[],have:[]}};
  return {ok:true};
};
await phbLoad(); await phbLoad(true); await phbLoad(true,true);
OUT.urls=urls(); OUT.want=phbLiveQuery(REALCAT.items,"PS5"); OUT.items=PHB.items.length;
"""


def judge_cat_first(o):
    u = o.get("urls") or []
    cats = [x for x in u if "payloads-catalog" in x]
    first = u[1] if len(u) > 1 else ""
    want = o.get("want") or ""
    sent = ""
    m = re.search(r"[?&]stems=([^&]*)", first)
    if m:
        sent = ",".join(urllib.parse.unquote(s) for s in m.group(1).split(","))
    return [
        (bool(u) and "payloads-catalog" in u[0] and "/api/payloads" in first,
         "the console's lane reads the catalogue before its first /api/payloads", u[:3]),
        (len(cats) == 1, "...and only once for the page's life", cats),
        (bool(want) and sent == want, "...so even the first question asks about every payload",
         "sent %r, want %r" % (sent, want)),
        ("ports=" not in first, "...and a PS5, which reads no ports, is sent none", first),
        (o.get("items", 0) > 0, "...and the tiles are built from it", o.get("items")),
    ]


CAT_FIRST_PS4 = r"""
state.onConsole=true; PHB.onConsole=false; PHB.base=""; API=""; PROFILE.platform="ps4";
PHB.platform="PS5";                      /* left over from a PC's PS5 tab: the console says what it is */
NET=function(u){
  if(u.indexOf("assets/payloads-catalog.json")===0) return REALCAT;
  if(u.indexOf("/api/payloads")===0) return {ok:true,on_console:true,platform:"PS4",console:"d125ea52a73e6877",
      items:null,state:{live:[],kept:[],apps:[],have:[]}};
  return {ok:true};
};
await phbLoad();
OUT.first=urls(function(f){ return f.url.indexOf("/api/payloads")===0; })[0]||"";
OUT.want=phbLivePortsQuery(REALCAT.items);
"""


def judge_cat_first_ps4(o):
    first, want = o.get("first") or "", o.get("want") or ""
    return [
        (bool(want) and ("ports=" + want) in first,
         "a PS4's first question carries its ports, whatever tab the panel last showed", first),
        ("stems=" not in first, "...and no stems, which a PS4 does not read", first),
    ]


TAB = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cid="25301f11020487ef";
state.consoles=[{id:"ps5",platform:"PS5",name:"PS5"},{id:"ps4",platform:"PS4",name:"PS4"}];
state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]};
PHB.ups=[{id:"x",platform:"PS5",newer:true,tag:"v2"}]; PHB.upsFor="ps5";
DOM["#phbTabs"]=new FakeEl("div",""); DOM["#phbUps"]=new FakeEl("div","");
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,per_console:false,console:"",items:[{id:"q",platform:"PS4",newer:true,tag:"v1"}]};
  if(p.indexOf("/api/payloads?console=ps4")===0) return {ok:true,api:2,platform:"PS4",console:"ps4",console_id:"d125ea52a73e6877",items:[],sig:"t"};
  return {ok:true,api:2,platform:"PS5",console:"ps5",items:[],sig:"u"};
};
phbPaint();
var b4=null; DOM["#phbTabs"].children.forEach(function(b){ if(b.textContent==="PS4") b4=b; });
PHB.usig="u-of-the-other"; PHB.csig="c-of-the-other";
b4.onclick();
OUT.now={console:PHB.console, ups:PHB.ups.length, upsFor:PHB.upsFor, usig:PHB.usig, csig:PHB.csig};
await settle(); await advance(1000);
OUT.after={checks:urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length,
           html:DOM["#phbUps"]._html, ups:PHB.ups.length};
/* the console's sweep marks its rows as this console's */
FETCHES=[]; PHB.base=""; API=""; PHB.onConsole=true; PHB.platform="PS5"; PHB.console="25301f11020487ef"; PHB.upsFor="";
PHB.items=[{id:"ftpsrv",kind:"payload",platform:"PS5",repo:"x/ftp",file:"ftpsrv.elf",here:true,version:"1"}];
NET=function(u){ if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"ftpsrv-ps5.elf",size:5}]};
  return {}; };
var sw=phbConsoleSweep(false); await advance(5000); var rows=await sw;
OUT.sweep={upsFor:PHB.upsFor, rows:rows.length};
"""


def judge_tab(o, en):
    now, after, sweep = o.get("now") or {}, o.get("after") or {}, o.get("sweep") or {}
    return [
        (now.get("console") == "ps4" and now.get("ups") == 0 and now.get("upsFor") == "",
         "a tab press forgets the other console's update rows at once", now),
        (now.get("usig") == "" and now.get("csig") == "",
         "...and its update signals, so the new console's first answer is a baseline", now),
        (after.get("checks", 0) >= 1, "...and runs a check for the console it now shows", after),
        (after.get("ups") == 0 and en["phb_not_checked"] in (after.get("html") or ""),
         "...and until one about it is taken, the drawer says it is not checked yet", after),
        (sweep.get("upsFor") == "25301f11020487ef" and sweep.get("rows") == 1,
         "the console's own sweep marks its rows as that console's, so the bold tag shows", sweep),
    ]


UPONE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=1; PHB.platform="PS5"; PHB.console="ps5";
var DL=null;
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads/update")===0) return {ok:true,message:"Updated"};
  if(p.indexOf("/api/payloads")===0){ if(!DL){ DL=deferred(); return DL.p; } return {ok:true,platform:"PS5",console:"ps5",items:[],sig:"z"}; }
  return {ok:true}; };
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
var p=phbUpOne({id:"ftpsrv",platform:"PS5"},null);
await settle();
OUT.pq=POLLQ; OUT.before=nUpd();
DL.res({ok:true,platform:"PS5",console:"ps5",items:[],sig:"z"}); await settle();
OUT.after=nUpd(); OUT.res=await p;
/* Update all: each row reloads the tiles, one check at the end */
FETCHES=[]; DL={p:Promise.resolve(),res:function(){}};
PHB.ups=[{id:"a",platform:"PS5",newer:true,tag:"1"},{id:"b",platform:"PS5",newer:true,tag:"1"},{id:"c",platform:"PS5",newer:true,tag:"1"}];
PHB.upsFor="ps5"; DOM["#phbUps"]=new FakeEl("div","");
phbUpsPaint();
var all=DOM["#phbUps"].parts["#phbUpAll"];
all.onclick(); await advance(5000);
OUT.chain={posts:urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/update")===0 && pathOf(f.url).indexOf("updates")<0; }).length,
           checks:nUpd()};
"""


def judge_upone(o):
    ch = o.get("chain") or {}
    return [
        (o.get("pq", 0) >= 1, "a taken update asks the queue at once", o),
        (o.get("before") == 0 and o.get("after") == 1,
         "...and checks only once the tiles have been reloaded", o),
        (o.get("res") is True, "...and still answers that it was taken", o.get("res")),
        (ch.get("posts") == 3 and ch.get("checks") == 1, "Update all runs one check, after the whole chain", ch),
    ]


BUSY = r"""
var OFFER={id:"hyperhen",platform:"PS5",kind:"payload",_k:"hyperhen|"};
var REAL={id:"hyperhen",platform:"PS5",kind:"payload",path:"Payloads/PS5/HyperHEN.elf",_k:"hyperhen|Payloads/PS5/HyperHEN.elf"};
PHB.items=[OFFER]; phbBusySet(OFFER,"Working 42%");
PHB.items=[REAL];
var T=tile(); phbPaintTile(T,REAL);
OUT.a={of:phbBusyOf(REAL), m:T.parts.m.innerHTML};
var A={id:"nanodns",platform:"PS5",kind:"payload",_k:"nanodns|a"}, B={id:"nanodns",platform:"PS5",kind:"payload",_k:"nanodns|b"};
PHB.items=[A,B]; phbBusySet(A,1);
OUT.b={a:phbBusyOf(A), b:phbBusyOf(B)};
phbBusySet(OFFER,0); PHB.items=[REAL];
OUT.c={of:phbBusyOf(REAL)};
/* the grid rebuilds while a press runs (another item arrived): progress lands in the NEW tile */
PHB.platform="PS5"; PHB.busy={}; PHB.busyAka={};
var G=new FakeEl("div",""); DOM["#phbPay"]=G;
var F1={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",path:"Payloads/PS5/ftpsrv.elf"};
PHB.items=[F1]; phbFill(G,"payload");
var oldB=G._phbMap[F1._k];
var F2={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",path:"Payloads/PS5/ftpsrv.elf"};
var N={id:"nanodns",kind:"payload",platform:"PS5",file:"nanodns.elf",path:"Payloads/PS5/nanodns.elf"};
PHB.items=[F2,N]; phbFill(G,"payload");
var newB=G._phbMap[F2._k];
phbBusySet(F1,"Working 7%"); phbRepaintBusy(F1,oldB);
OUT.d={rebuilt:oldB!==newB, newM:newB.parts.m.innerHTML};
"""


def judge_busy(o):
    a, b, c = o.get("a") or {}, o.get("b") or {}, o.get("c") or {}
    return [
        (a.get("of") == "Working 42%" and "Working 42%" in (a.get("m") or ""),
         "progress survives an offer turning into the real row", a),
        (b.get("a") == 1 and b.get("b") == 0, "two tiles sharing an id are not both marked busy", b),
        (c.get("of") == 0, "...and the press ending clears it under both names", c),
        ((o.get("d") or {}).get("rebuilt") is True and "Working 7%" in ((o.get("d") or {}).get("newM") or ""),
         "progress is painted into the tile the grid holds now, after a rebuild", o.get("d")),
    ]


TILES = r"""
PHB.platform="PS5"; PHB.onConsole=true;
PHB.items=[
  {id:"hyperhen",kind:"payload",platform:"PS5",offer:true,have:false,path:"",here:true,repo:"x/h"},
  {id:"linux",kind:"payload",platform:"PS5",offer:true,have:false,path:"",here:false,repo:"x/l"},
  {id:"held",kind:"payload",platform:"PS5",offer:true,have:false,path:"",con:{held:true}},
  {id:"cores",kind:"homebrew",platform:"PS5",offer:true,have:false,path:"",here:true},
  {id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",path:"Payloads/PS5/ftpsrv.elf"}];
var P=new FakeEl("div",""), H=new FakeEl("div","");
phbFill(P,"payload"); phbFill(H,"homebrew");
OUT.pay=P.children.map(function(b){ return b.getAttribute("data-id").split("|")[0]; });
OUT.hb=H.children.map(function(b){ return b.getAttribute("data-id").split("|")[0]; });
"""


def judge_tiles(o):
    pay = o.get("pay") or []
    return [
        ("hyperhen" in pay, "a payload the console fetched for itself gets its tile", pay),
        ("held" in pay, "...and so does one a 3.99.5 PC says the console holds", pay),
        ("linux" not in pay, "an offer nobody holds still has none", pay),
        ("ftpsrv" in pay and "cores" in (o.get("hb") or []), "...and nothing else changed", o),
    ]


QUERIES = r"""
OUT.ps5=phbLiveQuery(REALCAT.items,"PS5").split(",");
OUT.ps4ports=phbLivePortsQuery(REALCAT.items);
OUT.stems=["x-1.7beta7.elf","x_v0.6.1b.elf","OmniPad-PS5-1.0.4.elf","omnipad-ps5.elf","OmniPad-PS5.elf",
           "x-PS4-0.7.0.elf","ftpsrv-1.16-ng-stable.elf","webkit-autoloader-installer_v0.6.1.elf"].map(phbStem);
var names=[]; REALCAT.items.forEach(function(i){ if(i.file) names.push(i.file); if(i.asset) names.push(i.asset+".elf"); });
OUT.notFix=names.filter(function(n){ return phbStem(phbStem(n)+".elf")!==phbStem(n); });
var SYN=[
  {kind:"payload",platform:"PS5",file:"a.elf"},{kind:"payload",platform:"PS5",file:"b.elf",proc:"realb"},
  {kind:"payload",platform:"PS5",file:"ours.elf",ours:true},{kind:"payload",platform:"PS5",file:"y.zip",place:"/data/y.zip",shape:"file"},
  {kind:"payload",platform:"PS4",file:"c.elf"},{kind:"payload",platform:"PS5",file:"zhelp.elf",helper_for:"X"},
  {kind:"homebrew",platform:"PS5",extras:[{asset:"PS5SXHelper",ext:".elf"},{asset:"helper",ext:".elf",stem:"xpsemu-helper",proc:"helper"},{asset:"d",ext:".dat",place:"/x"}]},
  {kind:"payload",platform:"PS5",asset:"OmniPad-PS5"},{kind:"payload",platform:"PS5",file:"OmniPad-PS5-1.0.4.elf"}];
OUT.syn=phbLiveQuery(SYN,"PS5");
var MANY=[]; for(var i=0;i<60;i++) MANY.push({kind:"payload",platform:"PS5",file:"p"+i+"x.elf"});
OUT.cap=phbLiveQuery(MANY,"PS5").split(",").length;
var LONG=[], LN={}; for(i=0;i<48;i++){ var ln="a-payload-with-a-long-name-n"+i+"x"; LN[ln]=1; LONG.push({kind:"payload",platform:"PS5",file:ln+".elf"}); }
var lq=phbLiveQuery(LONG,"PS5");
OUT.long={bytes:Buffer.byteLength(lq,"utf8"), n:lq.split(",").length, whole:lq.split(",").every(function(x){ return LN[x]===1; })};
OUT.ports=phbLivePortsQuery([{kind:"payload",platform:"PS4",port:9090},{kind:"payload",platform:"PS4",port:2121},
  {kind:"payload",platform:"PS4",port:1337},{kind:"payload",platform:"PS4",port:8770},{kind:"payload",platform:"PS4",port:8770},
  {kind:"payload",platform:"PS5",port:9020},{kind:"homebrew",platform:"PS4",port:80}]);
"""


def py_stem(name):
    """The contract's stem rule (E8), written out again here so the page is checked against it."""
    n = (name or "").lower()
    if n.endswith((".elf", ".bin")):              # 4.0.0 (E5): a raw PS4 payload's name is one too
        n = n[:-4]
    for _r in range(4):
        # (4.0.2: a pre-release tag goes with its version, and a firmware family on the end is no part of the name -
        # payloads.proc_stem, tools/fixtures/fw_cases.json)
        m = re.sub(r"[-_]v?\d+(\.\d+)*[a-z0-9]*(-pre(-[0-9a-f]{7,40})?)?$", "", re.sub(r"[-_](ps4|ps5)$", "", n))
        f = re.sub(r"[-_. ]?1[0-9]\.?xx\Z", "", m)
        if f:
            m = f
        if m == n:
            break
        n = m
    return n


def judge_queries(o, cat):
    ps5 = o.get("ps5") or []
    want = []
    for i in cat.get("items") or []:
        if i.get("platform") == "PS5" and i.get("kind") == "payload" and not i.get("ours") \
                and not i.get("place") and i.get("shape") != "file" and not i.get("helper_for"):
            if i.get("offer") and not (i.get("file_as") or i.get("file") or i.get("asset") or i.get("proc")):
                continue                          # a file only its user has, of no name yet: nothing to ask for
            want.append(py_stem(i["proc"]) if i.get("proc")
                        else py_stem(i.get("file_as") or i.get("file") or (str(i.get("asset") or "") + ".elf")))
    missing = [w for w in want if w not in ps5]
    return [
        # REWRITTEN 4.0.0: CONTRACT E1/E7 - forty-odd PS5 payloads do not fit in sixteen; the console reads 48
        # stems and 800 bytes of them, so that is what the page sends, whole stems only.
        (len(ps5) == len(set(ps5)) and len(ps5) <= 48 and len(",".join(ps5).encode("utf-8")) <= 800,
         "the PS5 query is de-duplicated and at most 48 stems in 800 bytes", ps5),
        (bool(want) and not missing and "pkg-mutant-shop" not in ps5
         and not any(s.endswith(".zip") for s in ps5),
         "...holds every PS5 payload stem, and never ours or a placed file", (ps5, missing)),
        (o.get("ps4ports") and all(p not in (o.get("ps4ports") or "").split(",") for p in ("9090", "2121", "1337")),
         "the PS4 query never asks GoldHEN's ports or its loader", o.get("ps4ports")),
        (o.get("stems") == ["x", "x", "omnipad", "omnipad", "omnipad", "x", "ftpsrv-1.16-ng-stable",
                            "webkit-autoloader-installer"],
         "the stem rule is a fixpoint: OmniPad's three names are one", o.get("stems")),
        (o.get("notFix") == [], "...for every catalogue file and asset name", o.get("notFix")),
        (o.get("syn") == "a,realb,omnipad,helper,ps5sxhelper,zhelp",
         "run stems: proc first, ours and placed files out, helpers sorted after", o.get("syn")),
        (o.get("cap") == 48, "...and never more than forty-eight", o.get("cap")),
        (o.get("long", {}).get("bytes", 999) <= 800 and o.get("long", {}).get("whole") is True
         and o.get("long", {}).get("n", 0) >= 20, "...nor more than 800 bytes, and never half a stem", o.get("long")),
        (o.get("ports") == "8770", "ports: 9090 and GoldHEN's own left out, de-duplicated", o.get("ports")),
    ]


RESTART = r"""
OUT.rows=RCASES.map(function(c){
  var u=phbRestartWanted(c["in"]), x=phbExplicitRestart(c["in"]);
  return {u:u, x:x, pw:phbPendingWhy(x,!!c.autoload)};
});
/* inputs as they may arrive, and a payload's second name (shared/pms_keep.h checks both) */
function A(r){ return r.action+"/"+r.why; }
OUT.extra={
  manual:A(phbExplicitRestart({stem:"x",plat:"PS5",running:true,on_update:" MANUAL "})),
  spaced:A(phbRestartWanted({stem:" FTPSRV ",plat:"PS5",running:true,on_update:"Restart",transfer_running:true})),
  count:A(phbRestartWanted({stem:"x",plat:"PS5",running:1,on_update:"restart"})),
  zero:A(phbRestartWanted({stem:"x",plat:"PS5",running:0,on_update:"restart"})),
  never:A(phbExplicitRestart({stem:"pldmgr-loader",proc:"pldmgr",plat:"PS5",running:true})),
  guard:A(phbRestartWanted({stem:"smp",proc:"shadowmountplus",plat:"PS5",running:true,on_update:"restart",game_running:true})),
  ftp:A(phbExplicitRestart({stem:"ftp",proc:"ftpsrv",plat:"PS5",running:true,transfer_running:true}))
};
"""

EXTRA_RESTART = {
    "manual": "refuse/manual", "spaced": "stage/transfer-running", "count": "restart/",
    "zero": "stage/not-running", "never": "refuse/never", "guard": "stage/game-running",
    "ftp": "refuse/transfer-running",
}

# The page's rule against companion/payloads.py's own, over every combination of these inputs -
# including the spellings a catalogue or a hand-written fixture may carry. The two must give the
# same answer to every one: restart_cases.json holds the C half to the same table.
RESTART_FUZZ = r"""
var ST=["shadowmountplus","ShadowMountPlus","ftpsrv"," FTPSRV","kstuff","x"], PL=["PS5","PS4","ps4"],
    RU=[true,false,null,1,0], ON=["","restart","stage","manual","bogus","MANUAL"," Restart "];
var out=[];
ST.forEach(function(st){ PL.forEach(function(pl){ RU.forEach(function(ru){ ON.forEach(function(on){
  for(var m=0;m<64;m++){
    var d={stem:st,plat:pl,running:ru,on_update:on,ours:!!(m&1),jailbreak:!!(m&2),helper:!!(m&4),
           game_guard:!!(m&8),game_running:!!(m&16),transfer_running:!!(m&32)};
    var u=phbRestartWanted(d), x=phbExplicitRestart(d);
    out.push([u.action,u.why,x.action,x.why,phbPendingWhy(x,true),phbPendingWhy(x,false)].join("/"));
  }
}); }); }); });
OUT.n=out.length; OUT.all=out.join("\n");
"""


def restart_vs_python(o):
    """Every fuzz row against payloads.restart_decision / explicit_restart_decision / pending_why."""
    import itertools
    try:
        os.environ.setdefault("PMS_CONFIG", os.path.join(tempfile.mkdtemp(prefix="pms-lanes-cfg-"),
                                                         "config.json"))
        # The companion beside this file, even when ROOT points a run at a copy of the page.
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "companion"))
        import payloads as PY  # noqa: E402
    except Exception as e:  # noqa: BLE001
        return [(False, "companion/payloads.py imports, so the two rules can be compared", e)]
    got = (o.get("all") or "").split("\n")
    st = ["shadowmountplus", "ShadowMountPlus", "ftpsrv", " FTPSRV", "kstuff", "x"]
    pl = ["PS5", "PS4", "ps4"]
    ru = [True, False, None, 1, 0]
    on = ["", "restart", "stage", "manual", "bogus", "MANUAL", " Restart "]
    i, bad = 0, []
    for s, p, r, u in itertools.product(st, pl, ru, on):
        for m in range(64):
            kw = dict(stem=s, plat=p, running=r, on_update=u, ours=bool(m & 1), jailbreak=bool(m & 2),
                      helper=bool(m & 4), game_guard=bool(m & 8), game_running=bool(m & 16),
                      transfer_running=bool(m & 32))
            a = PY.restart_decision(**kw)
            x = PY.explicit_restart_decision(**kw)
            want = "/".join([a["action"], a["why"], x["action"], x["why"],
                             PY.pending_why(x, True), PY.pending_why(x, False)])
            if i >= len(got) or got[i] != want:
                bad.append((kw, got[i] if i < len(got) else None, want))
            i += 1
    return [(i == len(got) and not bad,
             "the page and payloads.py give the same answer to all %d restart inputs" % i,
             "%d differ, first %r" % (len(bad), bad[:2]))]


def judge_restart(o, rc):
    rows = o.get("rows") or []
    out = [(len(rows) == len(rc) and len(rc) > 0, "every restart case was run", len(rows))]
    for c, g in zip(rc, rows):
        out.append((g.get("u") == c["update"], "an Update: %s" % c["name"], (g.get("u"), c["update"])))
        out.append((g.get("x") == c["explicit"], "the Restart press: %s" % c["name"],
                    (g.get("x"), c["explicit"])))
        out.append((g.get("pw") == c.get("pending_why", ""), "what it waits for: %s" % c["name"],
                    (g.get("pw"), c.get("pending_why"))))
    ex = o.get("extra") or {}
    for k, want in EXTRA_RESTART.items():
        out.append((ex.get(k) == want, "read as the other two read it: %s gives %s" % (k, want), ex.get(k)))
    return out


# ---- a console chain keeps what its console said, not only where it is (C5) ---------------------
PARTNERS_PIN = r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.platform="PS4"; PHB.tls="ok"; PHB.open=true;
PHB.hbDir="/mnt/usb0/pms"; PHB.hbRoot="/mnt/ext1/homebrew";
var FRONT={id:"rarch",kind:"homebrew",platform:"PS4",title_id:"RARC00001",repo:"x/rarch",ext:".pkg",
           _k:"rarch|","with":["RARC00002"],title:"RArch"};
var CORES={id:"rarch-cores",kind:"homebrew",platform:"PS4",title_id:"RARC00002",repo:"x/cores",ext:".pkg",
           offer:true,installed:false,title:"Cores"};
PHB.items=[FRONT,CORES];
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
var FETCHD=null, n=0, CUR=5;
NET=function(u,o){
  if(baseOf(u)==="pc"){ var p=pathOf(u);
    if(p.indexOf("/api/payloads/updates")===0) return {ok:true,per_console:true,console:"ps4",items:[]};
    return {ok:true,platform:"PS4",console:"ps4",items:[],sig:"pc"+NOW}; }
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"a.pkg",url:"http://gh/a",size:100,digest:"ab"}]};
  if(u.indexOf("/api/engine/fetch")===0){ n++; if(n===1){ FETCHD=deferred(); return FETCHD.p; } CUR=6+n; return {ok:true,job_id:CUR}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:CUR,state:"done",msg:"Downloaded"};
  if(u.indexOf("/api/install/status")===0) return {ok:true,active:false};
  if(u.indexOf("/api/install")===0) return {ok:true,message:"queued"};
  return {ok:true};
};
var p=phbConsoleGet(FRONT,null,"",function(){},false);
await advance(3000);
/* the page adopts a PC while the console is still downloading, and the PC's answer is drawn:
   no hb_dir, no hb_root, none of the console's rows */
API=PC; state.onConsole=false; phbLaneReset();
await advance(3000);
OUT.panel={hbDir:PHB.hbDir, items:PHB.items.length};
var u0=nUpd();
FETCHD.res({ok:true,job_id:5});
await advance(60000);
OUT.r=await p;
OUT.installs=FETCHES.filter(function(f){ return pathOf(f.url)==="/api/install"; })
  .map(function(f){ return baseOf(f.url)+" "+JSON.parse(f.body).install_key; });
OUT.fetches=urls(function(f){ return pathOf(f.url).indexOf("/api/engine/fetch")===0; })
  .map(function(u){ return baseOf(u)+" "+decodeURIComponent((u.split("dest=")[1]||"").split("&")[0]); });
OUT.after=nUpd()-u0;
/* a folder app: its root is read once the release is known, after the switch */
PHB.base=""; API=""; state.onConsole=true; PHB.onConsole=true; PHB.platform="PS5";
PHB.hbRoot="/mnt/ext1/homebrew"; PHB.hbDir="/data/x"; PHB.open=true;
var APP={id:"PPSA99300",kind:"homebrew",platform:"PS5",title_id:"PPSA99300",repo:"x/vita",ext:".zip",
         shape:"folder",_k:"PPSA99300|"};
var UPD=null;
NET=function(u){
  if(baseOf(u)==="pc") return {ok:true,platform:"PS5",console:"ps5",items:[],sig:"pc"+NOW};
  if(u.indexOf("/api/payloads/upstream")===0){ UPD=deferred(); return UPD.p; }
  if(u.indexOf("/api/engine/fetch")===0) return {ok:true,job_id:11};
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:11,state:"done",msg:"Placed"};
  return {ok:true}; };
FETCHES=[];
var p2=phbConsoleGet(APP,null,"",function(){},false);
await advance(500);
API=PC; state.onConsole=false; phbLaneReset(); await advance(3000);
UPD.res({ok:true,tag:"v1",assets:[{name:"PPSA99300.zip",url:"http://gh/z",size:9,digest:"cd"}]});
await advance(10000);
OUT.r2=await p2;
var fx=urls(function(f){ return pathOf(f.url).indexOf("/api/engine/fetch")===0; })[0]||"";
OUT.root=baseOf(fx)+" "+decodeURIComponent((fx.split("root=")[1]||"").split("&")[0]);
"""


def judge_partners_pin(o, en):
    ins = o.get("installs") or []
    fx = o.get("fetches") or []
    with_next = en["phb_with_next"].replace("{names}", "Cores")
    return [
        ((o.get("panel") or {}).get("items") == 0, "the panel itself moved to the PC's empty answer",
         o.get("panel")),
        ((o.get("r") or {}).get("ok") is True and with_next in ((o.get("r") or {}).get("message") or ""),
         "the front end's answer still says what is installed after it", o.get("r")),
        (ins == ["console local:/mnt/usb0/pms/a.pkg", "console local:/mnt/usb0/pms/a.pkg"],
         "...and the front end and its partner are both installed on the console the chain began on",
         ins),
        (len(fx) == 2 and all(f == "console /mnt/usb0/pms" for f in fx),
         "...each fetched into the folder that console named, not a default", fx),
        (o.get("after", 0) >= 1, "...and once the partners are done, everything looks again", o.get("after")),
        ((o.get("r2") or {}).get("ok") is True and o.get("root") == "console /mnt/ext1/homebrew",
         "a folder app is placed under the root its console named, read after the switch", o),
    ]


# ---- the console the override asks about, its tab, and a press made before it answers -------------
OVERRIDE_EDGES = r"""
PROFILE.onConsole=true; PROFILE.consoleApi=""; PROFILE.platform="ps5"; API=PC; PHB.base=PC; state.onConsole=false;
PHB.servedCid="cid5"; PHB.open=true; PHB.platform="PS4"; PHB.console="ps4"; PHB.onConsole=false;
state.consoles=[{id:"ps5",platform:"PS5",name:"PS5"},{id:"ps4",platform:"PS4",name:"PS4"}];
state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]};
DOM["#phbTabs"]=new FakeEl("div","");
PHB.cat={items:[{id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",repo:"x/ftp"},
                {id:"ps4mount-ps4",kind:"payload",platform:"PS4",file:"ps4mount-ps4.elf",port:8770}]};
var CD=null;
NET=function(u){
  if(baseOf(u)==="pc") return {ok:true,api:2,platform:"PS4",console:"ps4",console_id:"cid5",
                               console_answered:false,items:[],sig:"p"};
  if(u.indexOf("/api/payloads/load")===0) return {ok:true,ran:"ftpsrv.elf"};
  if(u.indexOf("/api/library")===0) return {games:[]};
  if(u.indexOf("/api/payloads")===0){ CD=CD||deferred(); return CD.p; }
  return {ok:true}; };
/* (4.0.3, CONTRACT 1.10) the PC's SECOND "cannot see it" in a row, at least ten seconds after the first, is what switches the
   panel: the first was eleven seconds ago (test_two_consoles_page.py holds the two-miss rule itself) */
PHB.cantMiss=NOW-11000;
phbLoad(true,true); await settle();
OUT.cant=PHB.pcCantReach; OUT.onCon=PHB.onConsole;
OUT.first=urls(function(f){ return baseOf(f.url)==="console" && pathOf(f.url).indexOf("/api/payloads")===0; })[0]||"";
phbPaint();
OUT.tabs=DOM["#phbTabs"].children.map(function(b){ return b.textContent; });
FETCHES=[];
phbDo({id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",_k:"ftpsrv|"},tile(),"run",false,0);
await settle();
OUT.press=urls().map(function(u){ return baseOf(u)+" "+pathOf(u).split("?")[0]; });
"""


def judge_override_edges(o):
    first = o.get("first") or ""
    return [
        (o.get("cant") is True and o.get("onCon") is True,
         "the override is on the console's lane at once, before the console has answered", o),
        ("stems=ftpsrv" in first and "ports=" not in first,
         "...and its first question is the served console's own (a PS5's stems), not the PC tab's", first),
        (o.get("tabs") == ["PS5"], "...with one tab: the console that served the page", o.get("tabs")),
        ("console /api/payloads/load" in (o.get("press") or []),
         "...and a Run pressed before the console answers is the console's own verb", o.get("press")),
    ]


# ---- the override's first check sweeps the console's list, once -----------------------------------
OVERRIDE_SWEEP = r"""
PROFILE.onConsole=true; PROFILE.consoleApi=""; PROFILE.platform="ps5"; API=PC; PHB.base=PC; state.onConsole=false;
PHB.servedCid="cid5"; PHB.open=true; PHB.platform="PS5";
var CAT={items:[{id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv-ps5.elf",asset:"ftpsrv",repo:"x/ftp"}]};
var PCITEMS=[];
for(var i=0;i<6;i++) PCITEMS.push({id:"pc"+i,kind:"payload",platform:"PS5",file:"pc"+i+".elf",repo:"x/pc"+i,
                                   here:true,path:"Payloads/PS5/pc"+i+".elf"});
PHB.items=PCITEMS.slice();                 /* the tiles an earlier open left */
var CONSOLE_UP=%(up)s;
NET=function(u,o){
  if(baseOf(u)==="pc"){
    var p=pathOf(u);
    if(p.indexOf("/api/payloads?")===0||p==="/api/payloads") return {ok:true,api:2,platform:"PS5",console:"ps5",
      console_id:"cid5",console_answered:false,pc_name:"ASUS-LAP",sig:"p",items:PCITEMS};
    return {ok:true,items:[]};
  }
  if(baseOf(u)==="web") return {__status:404};
  if(u.indexOf("assets/payloads-catalog.json")===0) return CAT;
  if(u.indexOf("/api/library")===0) return {games:[]};
  if(u.indexOf("/api/health")===0) return {ok:true,on_console:true,apps_sig:"A1"};
  if(u.indexOf("/api/payloads/updates")===0) return {};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v9",assets:[{name:"ftpsrv-ps5.elf",size:5}]};
  if(u.indexOf("/api/payloads")===0){
    if(!CONSOLE_UP) return {__reject:"the console did not answer"};
    return {ok:true,on_console:true,platform:"PS5",console:"cid5",items:null,api:2,sig:"c1",usig:"u1",
            state:{have:[{n:"ftpsrv.elf",s:1}],live:[],apps:[],kept:[]}};
  }
  return {ok:true};
};
PHB.cantMiss=NOW-11000;        /* (4.0.3) the second miss in a row, ten seconds after the first, switches it (CONTRACT 1.10) */
phbLoad().then(function(){ return phbCheck(false); });     /* exactly what openPHB does */
await advance(30000);
OUT.upstream=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/upstream")===0; })
  .map(function(u){ return baseOf(u)+" "+decodeURIComponent((u.split("repo=")[1]||"").split("&")[0]); });
OUT.checks=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).map(baseOf);
OUT.cant=PHB.pcCantReach;
"""


def judge_override_sweep(o):
    return [
        (o.get("cant") is True and o.get("upstream") == ["console x/ftp"],
         "the override's first check asks the console about the console's own list", o.get("upstream")),
        (o.get("checks") == ["console"], "...in one check, not one chained and one of its own", o.get("checks")),
    ]


def judge_override_sweep_down(o):
    return [
        (not any("x/pc" in u for u in (o.get("upstream") or [])),
         "a console that does not answer its list is never asked about the PC's tiles", o.get("upstream")),
    ]


# ---- a check answer that arrives after the panel moved on ------------------------------------------
TAB_MID_CHECK = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cid="c5";
state.consoles=[{id:"ps5",platform:"PS5",name:"PS5"},{id:"ps4",platform:"PS4",name:"PS4"}];
state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]};
DOM["#phbTabs"]=new FakeEl("div",""); DOM["#phbUps"]=new FakeEl("div","");
var D=[];
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0){ var d=deferred(); D.push({u:p,d:d}); return d.p; }
  if(p.indexOf("/api/payloads?console=ps4")===0) return {ok:true,api:2,platform:"PS4",console:"ps4",console_id:"c4",items:[],sig:"t"};
  return {ok:true,api:2,platform:"PS5",console:"ps5",console_id:"c5",items:[],sig:"u"}; };
var c1=phbCheck(false); await settle();
phbPaint();
var b4=null; DOM["#phbTabs"].children.forEach(function(b){ if(b.textContent==="PS4") b4=b; });
b4.onclick(); await settle(); await advance(500);
D[0].d.res({ok:true,per_console:true,console:"ps5",console_id:"c5",items:[{id:"OLD5",platform:"PS5",newer:true,tag:"v"}]});
await settle();
OUT.afterOld={ups:PHB.ups.map(function(x){return x.id;}), n:D.length, checking:PHB.checking};
if(D[1]) D[1].d.res({ok:true,per_console:true,console:"ps4",console_id:"c4",items:[{id:"NEW4",platform:"PS4",newer:true,tag:"v"}]});
await settle(); await advance(500);
OUT.afterNew={ups:PHB.ups.map(function(x){return x.id;}), checking:PHB.checking, upsFor:PHB.upsFor};
/* a 3.99.4 PC, whose every list is taken: only the check's number can drop the old one */
PHB.pcApi=1; PHB.console="ps5"; PHB.ups=[]; D=[];
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0){ var d=deferred(); D.push({u:p,d:d}); return d.p; }
  return {ok:true,platform:"PS4",console:"ps4",items:[],sig:"z"}; };
phbCheck(false); await settle();
PHB.console="ps4"; phbCheckReset(); phbCheck(false); await settle();
D[0].d.res({ok:true,items:[{id:"OLD5",platform:"PS5",newer:true,tag:"v"}]}); await settle();
OUT.oldPc={ups:PHB.ups.map(function(x){return x.id;})};
D[1].d.res({ok:true,items:[{id:"NEW4",platform:"PS4",newer:true,tag:"v"}]}); await settle();
OUT.oldPc2={ups:PHB.ups.map(function(x){return x.id;})};
"""


def judge_tab_mid_check(o):
    old, new = o.get("afterOld") or {}, o.get("afterNew") or {}
    return [
        ("OLD5" not in (old.get("ups") or []) and old.get("n") == 2,
         "the answer to a check the tab left behind is dropped", old),
        (old.get("checking") is True,
         "...and it does not end the tab's own check, which is still running", old),
        (new.get("ups") == ["NEW4"] and new.get("checking") is False and new.get("upsFor") == "ps4",
         "...and the tab's own answer is drawn, and the drawer does not stay at Working", new),
        ((o.get("oldPc") or {}).get("ups") == [] and (o.get("oldPc2") or {}).get("ups") == ["NEW4"],
         "...on a 3.99.4 PC too, whose lists are all taken: the old check's number drops it",
         (o.get("oldPc"), o.get("oldPc2"))),
    ]


SWEEP_STALE = r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.platform="PS5"; PHB.console="c5"; PHB.upsFor="";
PHB.items=[{id:"ftpsrv",kind:"payload",platform:"PS5",repo:"x/ftp",file:"ftpsrv.elf",here:true,version:"1"}];
DOM["#phbUps"]=new FakeEl("div","");
var D=null; NET=function(u){ if(u.indexOf("/api/payloads/upstream")===0){ D=deferred(); return D.p; } return {}; };
PHB.ups=[]; var sw=phbConsoleSweep(false); await advance(200);
phbCheckReset();                         /* a tab, or the lane, moved on */
D.res({ok:true,tag:"v2",assets:[{name:"ftpsrv-ps5.elf",size:5}]}); await advance(200);
OUT.ups=PHB.ups.length; OUT.upsFor=PHB.upsFor;
"""


def judge_sweep_stale(o):
    return [
        (o.get("ups") == 0, "a console sweep the panel left behind writes nothing into the drawer", o),
        (o.get("upsFor") == "", "...and does not mark the rows as this console's", o),
    ]


# ---- what the drawer says when the answer is not about this console, or is stale ------------------
DRAWER_WORDS = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; DOM["#phbUps"]=new FakeEl("div",""); PHB.platform="PS5";
PHB.pcApi=2; PHB.servedCid="";
var ROW={id:"a",platform:"PS5",title:"A",newer:true,have:"1",tag:"v2"};
var R; NET=function(){ return R; };
function draw(){ return DOM["#phbUps"]._html; }
/* the console asked for has an answer, and a re-ask by its id is about somebody else again */
PHB.console="ps5"; PHB.cid="c5";
PHB.ups=[{id:"ftpsrv",platform:"PS5",title:"OLDROW",newer:true,have:"1.0",tag:"v2"}]; PHB.upsFor="ps5";
R={ok:true,per_console:false,console:"",items:[{id:"q",platform:"PS5",title:"PCFOLDER",newer:true,tag:"v9"}]};
await phbCheck(false); await settle();
OUT.reask={html:draw(), ups:PHB.ups.length, mine:phbUpsMine()};
/* ...and an answer about another console outright */
PHB.ups=[{id:"ftpsrv",platform:"PS5",title:"OLDROW",newer:true,have:"1.0",tag:"v2"}]; PHB.upsFor="ps5";
R={ok:true,per_console:true,console:"ps4",console_id:"c4",items:[{id:"q",platform:"PS5",title:"PS4ROWS",newer:true,tag:"v9"}]};
await phbCheck(false); await settle();
OUT.other={html:draw(), ups:PHB.ups.length, mine:phbUpsMine()};
/* a console the PC could not reach: its last good answer, or none */
R={ok:true,per_console:true,console:"ps5",console_id:"c5",console_answered:false,console_age_s:300,items:[ROW]};
await phbCheck(false); await settle(); OUT.age=draw();
R={ok:true,per_console:true,console:"ps5",console_id:"c5",console_answered:false,items:[ROW]};
await phbCheck(false); await settle(); OUT.none=draw();
R={ok:true,per_console:true,console:"ps5",console_id:"c5",console_answered:true,items:[ROW]};
await phbCheck(false); await settle(); OUT.fine=draw();
"""


def judge_drawer_words(o, en):
    re_, ot = o.get("reask") or {}, o.get("other") or {}
    age = en["phb_as_of"].replace("{age}", en["phb_age_min"].replace("{n}", "5"))
    return [
        (re_.get("ups") == 0 and "OLDROW" not in (re_.get("html") or "") and "PCFOLDER" not in (re_.get("html") or "")
         and en["phb_not_checked"] in (re_.get("html") or "") and re_.get("mine") is False,
         "when even the re-ask is not about this console, the old rows go and the drawer says so", re_),
        (ot.get("ups") == 0 and "OLDROW" not in (ot.get("html") or "") and en["phb_not_checked"] in (ot.get("html") or "")
         and ot.get("mine") is False,
         "...and the same for an answer about another console outright", ot),
        (age in (o.get("age") or ""), "a console that stopped answering is shown as of its last answer",
         (o.get("age") or "")[-300:]),
        (en["phb_not_answering"] in (o.get("none") or ""), "...or as not answering, when there never was one",
         (o.get("none") or "")[-300:]),
        (age not in (o.get("fine") or "") and en["phb_not_answering"] not in (o.get("fine") or ""),
         "...and a console that answers says neither", (o.get("fine") or "")[-300:]),
    ]


# ---- after a press that worked, everything looks again (D4) ---------------------------------------
AFTER_PRESS = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.pcApi=1; PHB.platform="PS5";
PHB.console="ps5"; PHB.open=true;
var IT={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv-ps5.elf",_k:"ftpsrv|f",have:true};
PHB.items=[IT];
var ANS={ok:true,message:"Started"};
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads/run")===0) return ANS;
  if(p.indexOf("/api/payloads/get")===0) return {ok:true,message:"Got it"};
  return {ok:true,platform:"PS5",console:"ps5",items:[IT],sig:"s"+NOW}; };
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
function nLoad(){ return urls(function(f){ return /^\/api\/payloads(\?|$)/.test(pathOf(f.url)); }).length; }
var q0=POLLQ; phbDo(IT,tile(),"run",false,0); await advance(2000);
OUT.ok={pq:POLLQ-q0, checks:nUpd(), loads:nLoad()};
FETCHES=[]; ANS={ok:false,error:"no"}; q0=POLLQ;
phbDo(IT,tile(),"run",false,0); await advance(2000);
OUT.refused={pq:POLLQ-q0, checks:nUpd(), loads:nLoad()};
FETCHES=[]; q0=POLLQ;
var g=phbGetOne("ftpsrv|PS5", true, null); await advance(2000);
OUT.get={res:await g, pq:POLLQ-q0, checks:nUpd(), loads:nLoad()};
"""


def judge_after_press(o):
    k, r, g = o.get("ok") or {}, o.get("refused") or {}, o.get("get") or {}
    return [
        (k.get("pq", 0) >= 1 and k.get("loads", 0) >= 1 and k.get("checks") == 1,
         "a press that worked asks the queue, reloads the tiles and checks the updates", k),
        (r.get("checks") == 0 and r.get("loads", 0) >= 1,
         "...a refused one only reloads the tiles", r),
        (g.get("res") is True and g.get("pq", 0) >= 1 and g.get("checks") == 1,
         "...and a download from the Get drawer looks again the same way", g),
    ]


# ---- the panel's own three-second poll -------------------------------------------------------------
POLL = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.open=false; PHB.timer=0;
var IV=null; setInterval=function(f){ IV=f; return 7; };
var D=[]; NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads")===0){ var d=deferred(); D.push(d); return d.p; }
  return {ok:true}; };
openPHB(); await settle();
var n0=D.length;
IV(); IV(); await settle();
OUT.inflight=D.length-n0;
D[0].res({ok:true,platform:"PS5",console:"ps5",items:[],sig:"a"}); await settle();
IV(); await settle(); OUT.next=D.length-n0;
PHB.busy={"x|y":"Working 3%"}; var q0=POLLQ; IV(); await settle(); OUT.pq=POLLQ-q0;
PHB.busy={}; PHB.hold={}; q0=POLLQ; IV(); await settle(); OUT.pq0=POLLQ-q0;
"""


def judge_poll(o):
    return [
        (o.get("inflight") == 0 and o.get("next") == 1,
         "the poll waits for a load in flight rather than retiring it, then asks again", o),
        (o.get("pq") == 1 and o.get("pq0") == 0, "...and asks the queue too while a press is at work", o),
    ]


# ---- the console's own update signal (usig) --------------------------------------------------------
USIG = r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.conApi=2; PHB.open=true; PROFILE.platform="ps5";
PHB.cat={items:[{id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",repo:"x/ftp"}]};
var U=["u1","u2","","u3"], S=["c1","c2","c3","c4"], ai=0;
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
NET=function(u){
  if(u.indexOf("/api/payloads/updates")===0) return {};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v1",assets:[{name:"ftpsrv-ps5.elf",size:5}]};
  if(u.indexOf("/api/payloads")===0){ var i=Math.min(ai++,U.length-1);
    return {ok:true,on_console:true,platform:"PS5",console:"cid5",items:null,api:2,sig:S[i],usig:U[i],
            state:{have:[{n:"ftpsrv.elf",s:5}],live:[],apps:[],kept:[]}}; }
  return {ok:true}; };
NOW+=100000;
await phbLoad(true,true); await advance(3000); OUT.a=nUpd();
await phbLoad(true,true); await advance(3000); OUT.b=nUpd();
NOW+=40000;
await phbLoad(true,true); await advance(3000); OUT.c=nUpd();
NOW+=40000;
await phbLoad(true,true); await advance(3000); OUT.d=nUpd();
"""


def judge_usig(o):
    return [
        (o.get("a") == 0, "the console's first update signal is a baseline", o),
        (o.get("b") == 1, "...a move of it sets off a check on the console's lane", o),
        (o.get("c") == 1, "...an empty one (still naming its files after a boot) sets off nothing", o),
        (o.get("d") == 2, "...and the next real move does", o),
    ]


# ---- the bold tag and the version from the update rows, only for their own console ---------------
BOLD = r"""
PHB.platform="PS5"; PHB.console="ps5"; PHB.onConsole=false;
var IT={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",path:"Payloads/PS5/ftpsrv.elf",_k:"ftpsrv|P",live:false};
PHB.items=[IT];
PHB.ups=[{id:"ftpsrv",platform:"PS5",newer:true,tag:"v9",have:"v1.2"}];
PHB.upsFor="ps5"; var A=tile(); phbPaintTile(A,IT); OUT.mine=A.parts.m.innerHTML;
PHB.upsFor="ps4"; var B=tile(); phbPaintTile(B,IT); OUT.other=B.parts.m.innerHTML;
PHB.upsFor=null; var C=tile(); phbPaintTile(C,IT); OUT.none=C.parts.m.innerHTML;
"""


def judge_bold(o):
    return [
        ("<b>v9</b>" in (o.get("mine") or "") and "v1.2" in (o.get("mine") or ""),
         "the tile carries its update tag and version when the rows are about its console", o.get("mine")),
        ("<b>" not in (o.get("other") or "") and "v1.2" not in (o.get("other") or ""),
         "...and neither when they are about another console", o.get("other")),
        ("<b>" not in (o.get("none") or ""), "...or about none", o.get("none")),
    ]


# ---- a console's own page asks the PC for the whole answer now and then ---------------------------
SIG_FULL = r"""
PROFILE.onConsole=true; PROFILE.consoleApi=""; PROFILE.platform="ps5"; API=PC; PHB.base=PC;
state.onConsole=false; PHB.onConsole=false; PHB.servedCid="cid5"; PHB.open=true; PHB.pcApi=2;
PHB.items=[{id:"a",kind:"payload",platform:"PS5"}]; PHB.sig="S"; PHB.fullAt=NOW;
var ANS=true;
NET=function(u){ var p=pathOf(u);
  if(baseOf(u)!=="pc") return {ok:true,on_console:true,items:null,platform:"PS5",console:"cid5",state:{}};
  if(p.indexOf("sig=S")>=0) return {ok:true,api:2,sig:"S",csig:"c",unchanged:true};
  return {ok:true,api:2,platform:"PS5",console:"ps5",console_id:"cid5",console_answered:ANS,sig:"S",csig:"c",
          items:[{id:"a",kind:"payload",platform:"PS5"}]}; };
function pcAsk(){ return urls(function(f){ return baseOf(f.url)==="pc" && pathOf(f.url).indexOf("/api/payloads")===0; }).slice(-1)[0]||""; }
await phbLoad(true,true); await settle();
OUT.a={sent:pcAsk().indexOf("sig=S")>=0, cant:PHB.pcCantReach};
ANS=false; NOW+=16000; await phbLoad(true,true); await advance(100);
OUT.b1={sent:pcAsk().indexOf("sig=")>=0, cant:PHB.pcCantReach};
NOW+=16000; await phbLoad(true,true); await advance(100);
OUT.b={sent:pcAsk().indexOf("sig=")>=0, cant:PHB.pcCantReach};
"""


def judge_sig_full(o):
    a, b, b1 = o.get("a") or {}, o.get("b") or {}, o.get("b1") or {}
    return [
        (a.get("sent") is True and a.get("cant") is False, "a console's own page asks 'still the same?' between", a),
        # 4.0.3 (CONTRACT 1.10): one such whole answer is not enough any more - two in a row, ten seconds apart, are
        (b1.get("sent") is False and b1.get("cant") is False,
         "...and every fifteen seconds the whole answer: one that says the PC cannot see the console is drawn as it is", b1),
        (b.get("sent") is False and b.get("cant") is True,
         "...and the next whole one saying it again is noticed: the panel asks the console itself", b),
    ]


# ---- a toast only when it is news ------------------------------------------------------------------
TOASTS_CASE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cid="c5"; PHB.upsSeen={};
var N=2;
function rows(n){ var a=[]; for(var i=0;i<n;i++) a.push({id:"r"+i,platform:"PS5",newer:true,tag:"v2",have:"v1"}); return a; }
NET=function(u){ return {ok:true,per_console:true,console:"ps5",console_id:"c5",items:rows(N)}; };
TOASTS=[];
await phbCheck(false); await settle(); OUT.first=TOASTS.length;
await phbCheck(false); await settle(); OUT.same=TOASTS.length;
N=3; await phbCheck(false); await settle(); OUT.up=TOASTS.length;
N=2; await phbCheck(false); await settle(); OUT.down=TOASTS.length;
await phbCheck(true); await settle(); OUT.forced=TOASTS.length;
"""


def judge_toasts(o):
    return [
        (o.get("first") == 1, "the first answer with updates in it says so", o),
        (o.get("same") == 1, "...the same answer again says nothing", o),
        (o.get("up") == 2 and o.get("down") == 2, "...a new one says so, one fewer does not", o),
        (o.get("forced") == 3, "...and a Check somebody pressed always answers", o),
    ]


def scan_wiring(page):
    """Calls that live in functions too tied to the document to run here: each must be where it is."""
    miss = []
    rh = page.fn("refreshHealth")
    if "phbNoteServed(h)" not in rh:
        miss.append("refreshHealth notes the console that served the page")
    ra = page.fn("resolveApiFrom")
    if "phbNoteServed(h)" not in ra:
        miss.append("resolveApiFrom notes the console that served the page")
    up = ra.split("var upgraded=function(){", 1)[1].split("};", 1)[0] if "var upgraded=function(){" in ra else ""
    if "pollQueue()" not in up:
        miss.append("upgraded() asks the queue after adopting a PC")
    rc = page.fn("retryCompanion")
    cb = rc.split("tryUpgrade(cands,0,function(){", 1)[1] if "tryUpgrade(cands,0,function(){" in rc else ""
    if "pollQueue()" not in cb:
        miss.append("retryCompanion asks the queue after adopting a PC")
    return miss


# =================================================================================================
# WAVE 3 (page-2): what a press sends, what it arms, and what the console's own lane does
# =================================================================================================
def _qs(url):
    """The query of one request URL as a dict (one value per key)."""
    return dict(urllib.parse.parse_qsl(url.split("?", 1)[1] if "?" in url else ""))


C1_BODIES = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5";
var IT={id:"PPSA99810",kind:"homebrew",platform:"PS5",title:"PSBox",have:true,path:"x",
        con:{api:2,answered:true,held:true}};
PHB.items=[IT];
var BODIES=[];
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/update")===0||p.indexOf("/api/payloads/get")===0){
    BODIES.push({p:p.split("?")[0],b:JSON.parse(o.body)}); return {ok:true,job_id:"job-1",lane:"fetch"}; }
  if(p.indexOf("/api/download/status")===0) return {ok:true,job_id:"job-1",state:"done",msg:"ok"};
  if(p.indexOf("/api/queue")===0) return {ok:true,tasks:[]};
  return {ok:true,items:[IT],platform:"PS5",console:"ps5",sig:"s",api:2};
};
await phbUpOne({id:"PPSA99810",platform:"PS5",tag:"v1.5.4",newer:true});
await advance(10000);
/* Get more for a console that lacks it while this PC holds it: delivered at once, nothing forced */
IT.con={api:2,answered:true,held:false}; PHB.items=[IT];
phbGetOne("PPSA99810|PS5",false,null); await advance(10000);
/* ...and once the console holds it, "download again" is asked, and only that press forces */
IT.con={api:2,answered:true,held:true}; PHB.items=[IT];
phbGetOne("PPSA99810|PS5",false,null); await advance(800);
OUT.armed=!!(PHB.hold["g:PPSA99810|PS5"]&&PHB.hold["g:PPSA99810|PS5"].arm);
phbGetOne("PPSA99810|PS5",false,null); await advance(10000);
/* a console that is not answering - never answered, or last seen holding it: delivered from this
   PC's copy when it can be, never "download it again" */
IT.con={api:2,answered:false,held:null}; PHB.items=[IT];
phbGetOne("PPSA99810|PS5",false,null); await advance(100);
OUT.offArmed=!!(PHB.hold["g:PPSA99810|PS5"]&&PHB.hold["g:PPSA99810|PS5"].arm); await advance(10000);
IT.con={api:2,answered:false,held:true}; PHB.items=[IT];
phbGetOne("PPSA99810|PS5",false,null); await advance(10000);
OUT.bodies=BODIES;
"""


def judge_c1_bodies(o):
    b = o.get("bodies") or []
    up = b[0]["b"] if len(b) > 0 else {}
    g1 = b[1]["b"] if len(b) > 1 else {}
    g2 = b[2]["b"] if len(b) > 2 else {}
    g3 = b[3]["b"] if len(b) > 3 else {}
    g4 = b[4]["b"] if len(b) > 4 else {}
    return [
        (len(b) == 5, "five presses that each send, five requests", b),
        (o.get("offArmed") is False and g3.get("force") is False and g3.get("deliver") == 1
         and g4.get("force") is False,
         "a console that is not answering is never asked 'download again', and nothing is forced",
         (o.get("offArmed"), g3, g4)),
        (b and b[0]["p"] == "/api/payloads/update" and up.get("deliver") == 1
         and up.get("console") == "ps5" and not up.get("force"),
         "Update delivers to this tab's console, and forces nothing (C1)", up),
        (len(b) > 1 and b[1]["p"] == "/api/payloads/get" and g1.get("deliver") == 1
         and g1.get("console") == "ps5" and g1.get("force") is False,
         "Get more delivers too, at once when only this PC holds it", g1),
        (o.get("armed") is True, "...and asks before downloading again what the console has", o),
        (len(b) > 2 and g2.get("force") is True and g2.get("deliver") == 1,
         "...and only that second press forces a fresh download", g2),
    ]


# REWRITTEN 4.0.0: CONTRACT D1 - an Update press never arms its row. This case pinned the arm ("a
# jailbreak-layer Update arms its row", "the third press carries both"); it now pins the opposite:
# the press carries confirm:1 and from:"updates", and a question an older PC still puts (a downgrade)
# is said as a refusal - no arm, no "press again", no yes on the next press.
UPD_NO_ASK = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5"; PHB.items=[];
var BODIES=[], N=0;
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/update")===0){
    var b=JSON.parse(o.body); BODIES.push(b); N++;
    /* a PC older than 4.0.0: it asks about the jailbreak layer unless the press says yes */
    if(!b.confirm) return {ok:false,needs_confirm:true,
      message:"OnionHEN changes the jailbreak layer. It is not started now. Press again to update it."};
    return {ok:true,job_id:"job-"+N,lane:"fetch"};
  }
  if(p.indexOf("/api/download/status")===0) return {ok:true,job_id:"job-"+N,state:"error",msg:"Not done"};
  /* ...and its delivery stops to ask about a downgrade */
  if(p.indexOf("/api/queue")===0) return {ok:true,tasks:[{id:"job-"+N,lane:"fetch",phb:{steps:[
      {k:"download",state:"done"},
      {k:"deliver",console:"ps5",state:"error",why:"downgrade",next:"confirm",
       msg:"The PS5 has v0.9.1 and this PC has v0.9.0. Press again to put the older one on it."}]}}]};
  return {ok:true,items:[],platform:"PS5",console:"ps5",sig:"s",api:2};
};
var U={id:"onionhen",platform:"PS5",tag:"v0.9.0",newer:true};
var HK="u:onionhen|PS5";
OUT.r1=await phbUpOne(U); await advance(500);
var h1=PHB.hold[HK]||{};
OUT.first={arm:!!h1.arm, said:!!h1.said, txt:h1.txt||""};
/* words on a row are not work: nothing reads as busy, so the panel's poll is not held up by them */
OUT.busy={any:phbAnyBusy(), holding:phbHolding("u:")};
OUT.toasts=TOASTS.map(function(x){ return x[0]+"|"+x[1]; });
OUT.r2=await phbUpOne(U); await advance(10000);
OUT.later=PHB.hold[HK]||null;
OUT.toastsAll=TOASTS.map(function(x){ return x[0]; });
OUT.bodies=BODIES;
"""


def judge_upd_no_ask(o, en):
    b = o.get("bodies") or []
    f = o.get("first") or {}
    said = "The PS5 has v0.9.1 and this PC has v0.9.0."
    return [
        (len(b) == 2 and all(x.get("confirm") == 1 and x.get("from") == "updates" for x in b),
         "an Update press carries confirm:1 and from:\"updates\" - the press is the decision (D1)", b),
        (all(not x.get("downgrade") and not x.get("replace_other") for x in b),
         "...and never a yes it was not given: no downgrade, no replace_other, on any press", b),
        (o.get("r1") is False and f.get("arm") is False and f.get("said") is True and f.get("txt") == said,
         "a question an older PC still puts is said as a refusal in the row, never armed", (o.get("r1"), f)),
        ((said + "|warn") in (o.get("toasts") or []) and
         not any("Press again" in x for x in o.get("toasts") or []),
         "...and in a toast, without the 'press again' a second press could not honour", o.get("toasts")),
        (o.get("later") is None and en["phb_gave_up"] not in (o.get("toastsAll") or []),
         "...and the row goes back to rest by itself, never as a press the panel 'gave up' on",
         (o.get("later"), o.get("toastsAll"))),
        (o.get("busy") == {"any": False, "holding": False},
         "...and while it says so nothing reads as busy", o.get("busy")),
    ]


TILE_DOWN = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps4"; PHB.pcApi=2;
PHB.platform="PS4";
var IT={id:"DLPH00010",kind:"homebrew",platform:"PS4",title:"DolphinPS4",title_id:"DLPH00010",shape:"pkg",
        here:true,installed:true,_k:"DLPH00010|x",con:{api:2,answered:true,held:true,installed:true}};
PHB.items=[IT];
var BODIES=[];
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/install")===0){
    var b=JSON.parse(o.body); BODIES.push(b);
    if(!b.downgrade) return {ok:false,needs_confirm:true,downgrade:true,
      message:"The PS4 has v04.17 and this PC has 04.16. Press again to put the older one on it."};
    return {ok:true,ids:["job-3"]};
  }
  return {ok:true,items:[IT],platform:"PS4",console:"ps4",sig:"s",api:2};
};
var B=tile();
phbDo(IT,B,"install",true,0); await advance(3000);
OUT.choice=PHB.choice; OUT.armDown=PHB.armDown;
phbPaintTile(B,IT);
OUT.btns=B.parts.ch.children.map(function(x){ return x.textContent+"|"+x.className; });
var x=B.parts.ch.children.filter(function(x){ return x.className==="b arm"; })[0];
if(x) x.onclick({preventDefault:function(){},stopPropagation:function(){}});
await advance(3000);
OUT.bodies=BODIES;
"""


def judge_tile_down(o, en):
    b = o.get("bodies") or []
    return [
        (o.get("choice") == "DLPH00010|x" and (o.get("armDown") or {}).get("act") == "install",
         "a Send again that would put an older copy on the console asks first (C1)", o),
        (any(x.startswith(en["phb_arm_downgrade"] + "|") for x in o.get("btns") or []),
         "...on the verb that asked: Press again to put the older one on it", o.get("btns")),
        (len(b) == 2 and not b[0].get("downgrade") and b[1].get("downgrade") == 1 and b[1].get("force") == 1,
         "...and only that armed press sends downgrade", b),
    ]


RESTART_CASE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
function con(x){ var c={api:2,answered:true,held:true,running:true,version:"1",version_from:"running"};
  for(var k in x) c[k]=x[k]; return c; }
var SMP={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",title:"ShadowMountPlus",
         on_update:"restart",game_guard:true,live:true,here:true,_k:"smp|x",con:con({})};
var HEN={id:"onionhen",kind:"payload",platform:"PS5",file:"OnionHEN.elf",layer:"jailbreak",live:true,_k:"hen|x",con:con({})};
var P4={id:"ftpsrv-ps4",kind:"payload",platform:"PS4",file:"ftpsrv-ps4.elf",live:true,_k:"f4|x",con:con({})};
var OMNI={id:"omnipad-ps5",kind:"payload",platform:"PS5",file:"OmniPad-PS5.elf",on_update:"manual",live:true,_k:"om|x",con:con({})};
var OURS={id:"pkg-mutant-shop",kind:"payload",platform:"PS5",file:"PKG-MUTANT-SHOP.elf",ours:true,live:true,_k:"o|x",con:con({})};
OUT.offer={smp:phbRestartOffered(SMP), hen:phbRestartOffered(HEN), ps4:phbRestartOffered(P4),
           omni:phbRestartOffered(OMNI), ours:phbRestartOffered(OURS)};
OURS.con.pending={sha:"a",v:"3.99.6",why:"restart"}; OUT.oursWaiting=phbRestartOffered(OURS);
PHB.conGame="PPSA01234"; OUT.offerGame=phbRestartOffered(SMP); PHB.conGame="";
SMP.con.api=2; PHB.pcApi=1; OUT.oldPc=phbRestartOffered(SMP); PHB.pcApi=2;
var BODIES=[], HDRS=[], RS=0;
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/restarted")===0){ RS++; return RS<2?{ok:true,state:"doing"}:{ok:true,state:"done"}; }
  if(p.indexOf("/api/payloads/restart")===0){ BODIES.push(JSON.parse(o.body));
    return {ok:true,message:"ShadowMountPlus was restarted.",outcome:"running"}; }
  if(p.indexOf("/api/payloads/apply")===0){ HDRS.push((o.headers||{})["X-PMS-Request"]||""); BODIES.push({apply:p});
    return {ok:true,restart:"started",rid:3,steps:[]}; }
  if(p.indexOf("/api/payloads/restarted")===0){ RS++; return RS<2?{ok:true,state:"doing"}:{ok:true,state:"done"}; }
  return {ok:true,items:[SMP],platform:"PS5",console:"ps5",sig:"s",api:2};
};
PHB.items=[SMP]; phbRestartPress(SMP);
await advance(3000);
OUT.pc=BODIES.slice(); BODIES=[];
OUT.pcToast=TOASTS.map(function(x){ return x[0]; });
/* ...and on the console's own lane, the console's apply restarts it on a worker */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; TOASTS=[];
phbRestartPress(SMP); await advance(20000);
OUT.con=BODIES.slice(); OUT.hdrs=HDRS; OUT.polled=RS;
OUT.conToast=TOASTS.map(function(x){ return x[0]; });
"""


def judge_restart_case(o, en):
    off = o.get("offer") or {}
    pc = o.get("pc") or []
    cn = o.get("con") or []
    q = _qs(cn[0]["apply"]) if cn and cn[0].get("apply") else {}
    return [
        (off.get("smp") is True and not off.get("hen") and not off.get("ps4") and not off.get("omni")
         and not off.get("ours") and o.get("oursWaiting") is True,
         "Restart is offered for an ordinary running payload, never for a HEN, a PS4 payload or "
         "OmniPad, and for ours only when a newer build of it waits (C3.2, A8)", o),
        (o.get("offerGame") is False and o.get("oldPc") is False,
         "...not while a game runs, and not through a PC that cannot restart anything", o),
        # REWRITTEN 4.0.0: a tile has no Restart - its Run starts again what runs (test "Run of one that is at work"). What is
        # left is the drawer's, one press, and it never says that it came from a tile.
        (len(pc) == 1 and pc[0].get("confirm") == 1 and pc[0].get("console") == "ps5"
         and pc[0].get("id") == "shadowmountplus" and "from" not in pc[0],
         "the drawer's Restart asks the PC to restart it, confirmed, on its one press (C5)", pc),
        (any("restarted" in x for x in o.get("pcToast") or []), "...and says what happened", o.get("pcToast")),
        (len(cn) == 1 and q.get("name") == "shadowmountplus" and q.get("stage") == "0"
         and q.get("restart") == "1" and q.get("explicit") == "1" and (o.get("hdrs") or [""])[0] == "1",
         "on the console's lane the console's apply is asked, marked as a press (C4)", (cn, o.get("hdrs"))),
        ((o.get("polled") or 0) >= 2 and any(en["phb_restarted"].split("{title}")[1].strip() in x
                                              for x in o.get("conToast") or []),
         "...and its worker is followed until the payload is back", o),
    ]


CON_FETCH = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok";
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.cat={items:[]};
var D="b".repeat(64);
function smp(running){ return {id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",
  title:"ShadowMountPlus",repo:"x/smp",asset:"shadowmount",on_update:"restart",game_guard:true,_k:"smp|",
  con:{api:2,answered:true,held:true,running:running,version:"1.7beta6-fix2",version_from:running?"running":"payload-manager",
       pb:{sha:"a".repeat(64),v:"x"},pm:{sha:"a".repeat(64),v:"x"}}}; }
var Q=[], RS=0;
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"1.7beta7",
     assets:[{name:"shadowmountplus.elf",url:"http://gh/a",size:10,digest:D}]};
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); return {ok:true,job_id:7}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:7,state:"done",msg:"Downloaded",
     restart:Q.length===1?"started":"",rid:4,outcome:"staged",staged_how:"idle",next:"",steps:[]};
  if(u.indexOf("/api/payloads/restarted")===0){ RS++; return {ok:true,state:"done"}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.r1=await phbConsoleGet(smp(true),null,"",null,false,"");
OUT.r2=await phbConsoleGet(smp(false),null,"",null,false,"");
OUT.q=Q; OUT.polled=RS;
"""


def judge_con_fetch(o, en):
    qs = [_qs(u) for u in (o.get("q") or [])]
    q1 = qs[0] if qs else {}
    q2 = qs[1] if len(qs) > 1 else {}
    return [
        (q1.get("item") == "shadowmountplus" and q1.get("platform") == "PS5"
         and q1.get("title") == "ShadowMountPlus",
         "the console lane's fetch names its item and title, so every window's Queue names the row (C4)", q1),
        (q1.get("apply") == "1" and q1.get("pm") == "shadowmountplus.elf",
         "...and the console records and stages the payload itself (apply)", q1),
        (q1.get("restart") == "1" and q2.get("restart") == "0",
         "...with a restart asked only when it was running (C3.1)", (q1.get("restart"), q2.get("restart"))),
        ((o.get("polled") or 0) >= 1 and (o.get("r1") or {}).get("message", "").startswith(
            en["q_out_running"].replace("{console}", "PS5")),
         "...and the restart the console started is followed to its end", o.get("r1")),
        ((o.get("r2") or {}).get("message", "").startswith(en["q_out_staged_idle"].replace("{console}", "PS5")),
         "a stopped one is on the console, to start from its tile", o.get("r2")),
    ]


CON_CURRENT = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok";
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.cat={items:[]};
var D="d".repeat(64);
var IT={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",title:"ShadowMountPlus",
        repo:"x/smp",asset:"shadowmount",on_update:"restart",game_guard:true,_k:"smp|",
        con:{api:2,answered:true,held:true,running:true,version:"1.7beta6-fix2",version_from:"running",
             pb:{sha:D,v:""},pm:{sha:D,v:""},pending:{sha:D,v:"",why:"restart"}}};
PHB.conRaw={state:{have:[{n:"shadowmountplus.elf",ns:""}]}};
var CALLS=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"1.7beta7",
     assets:[{name:"shadowmountplus.elf",url:"http://gh/a",size:10,digest:D}]};
  if(u.indexOf("/api/engine/fetch")===0||u.indexOf("/api/payloads/record")===0||u.indexOf("/api/payloads/apply")===0)
    CALLS.push(u);
  if(u.indexOf("/api/payloads/apply")===0) return {ok:true,restart:"started",rid:5};
  if(u.indexOf("/api/payloads/restarted")===0) return {ok:true,state:"done"};
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.r=await phbConsoleGet(IT,null,"",null,false,"");
await advance(5000);
OUT.calls=CALLS;
"""


def judge_con_current(o, en):
    calls = o.get("calls") or []
    rec = [_qs(c) for c in calls if c.startswith("/api/payloads/record")]
    app = [_qs(c) for c in calls if c.startswith("/api/payloads/apply")]
    return [
        (not any(c.startswith("/api/engine/fetch") for c in calls),
         "a payload whose copies already ARE the release is not downloaded again (C5)", calls),
        (rec and rec[0].get("tag") == "1.7beta7" and rec[0].get("by") == "console"
         and rec[0].get("name") == "shadowmountplus.elf",
         "...its bytes are recorded under the release when the console had no record of them", rec),
        (app and app[0].get("stage") == "0" and app[0].get("restart") == "1" and "explicit" not in app[0],
         "...and the restart is all that was left: asked of the console, which decides it (C3.1)", app),
        ((o.get("r") or {}).get("message") == en["q_out_running"].replace("{console}", "PS5"),
         "...and it says it runs the new copy now", o.get("r")),
    ]


CON_AROUND = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok";
PHB.platform="PS5"; PHB.hbRoot="/mnt/ext1/homebrew"; PHB.cat={items:[]};
PHB.conRaw={state:{pm:[{n:"ps5sxhelper",f:"PS5SXHelper-1.elf",primary:true,slot:"ps5sxhelper"}]}};
var XPS={id:"PPSA97358",kind:"homebrew",platform:"PS5",title:"XPSemu",title_id:"PPSA97358",shape:"folder",ext:".zip",
         repo:"x/xps",asset:"PPSA97358",extras:[{asset:"helper",ext:".elf",stem:"xpsemu-helper"}],_k:"x|"};
var SX2={id:"PPSA99203",kind:"homebrew",platform:"PS5",title:"PS5SX2",title_id:"PPSA99203",shape:"folder",ext:".zip",
         repo:"x/sx2",asset:"PPSA99203",extras:[{asset:"PS5SXHelper",ext:".elf"}],_k:"s|"};
var V3K={id:"vita3k",kind:"homebrew",platform:"PS5",title:"Vita3K",title_id:"PPSA99300",shape:"zip",ext:".zip",
         repo:"x/v3k",asset:"PPSA99300",console_lines:{"/data/whitelist.txt":["PPSA99300"]},_k:"v|"};
var Q=[], STEPS=[], WRITES=[], JOB=0, FILE=null;
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0){
    var r=decodeURIComponent((/repo=([^&]+)/.exec(u)||[])[1]||"");
    if(r==="x/xps") return {ok:true,tag:"Alpha-2.1",assets:[{name:"PPSA97358.zip",url:"http://gh/z",size:9,digest:""},
                                                         {name:"helper.elf",url:"http://gh/h",size:3,digest:""}]};
    if(r==="x/sx2") return {ok:true,tag:"vk-285-177",assets:[{name:"PPSA99203.zip",url:"http://gh/z2",size:9},
                                                          {name:"PS5SXHelper.elf",url:"http://gh/h2",size:3}]};
    return {ok:true,tag:"alpha",assets:[{name:"PPSA99300.zip",url:"http://gh/z3",size:9}]};
  }
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); JOB++; return {ok:true,job_id:JOB}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:JOB,state:"done",msg:"Placed",restart:"",steps:[]};
  if(u.indexOf("/api/payloads/step")===0){ STEPS.push(u); return {ok:true}; }
  if(u.indexOf("/api/fs/stat")===0) return FILE===null?{ok:true,exists:false}:{ok:true,exists:true,size:FILE.length};
  if(u.indexOf("/api/fs/read")===0) return {__text:FILE||""};
  if(u.indexOf("/api/fs/write")===0){ var w=bodyText(o.body); WRITES.push(w); FILE=w; return {ok:true}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.xps=await phbConsoleGet(XPS,null,"",null,false,"");
OUT.sx2=await phbConsoleGet(SX2,null,"",null,false,"");
OUT.v1=await phbConsoleGet(V3K,null,"",null,false,"");
FILE="PPSA11111"; WRITES=[];
OUT.v2=await phbConsoleGet(V3K,null,"",null,false,""); OUT.w2=WRITES.slice();
WRITES=[];
OUT.v3=await phbConsoleGet(V3K,null,"",null,false,""); OUT.w3=WRITES.slice();
OUT.q=Q; OUT.steps=STEPS;
"""


def judge_con_around(o, en):
    qs = [_qs(u) for u in (o.get("q") or [])]
    helpers = [q for q in qs if q.get("dest") == "/data/pkg-mutant-shop/payloads"]
    hx = helpers[0] if helpers else {}
    hs = helpers[1] if len(helpers) > 1 else {}
    steps = [_qs(u) for u in (o.get("steps") or [])]
    return [
        (hx.get("name") == "xpsemu-helper.elf" and hx.get("pm") == "xpsemu-helper.elf"
         and hx.get("apply") == "1" and hx.get("restart") == "0" and "item" not in hx,
         "a folder app's helper is delivered under its own name, into its own slot, never started (C5, F2)", hx),
        (hx.get("title") == "XPSemu", "...its download named by the app it is for (0.6 item 2)", hx),
        (hs.get("name") == "ps5sxhelper.elf" and hs.get("pm") == "PS5SXHelper-1.elf",
         "...into the slot the console already has for it, when it has one (0.6.3)", hs),
        (any(s.get("k") == "helpers" and s.get("state") == "done" and s.get("job") == "1" for s in steps),
         "...reported as a step of the app's own row", steps),
        ("xpsemu-helper.elf" in ((o.get("xps") or {}).get("message") or ""),
         "...and the owner is told to start it before the app", o.get("xps")),
        (o.get("w2") == ["PPSA11111\nPPSA99300\n"],
         "a missing allowlist line is added after what is there, with LF endings (C5 console_lines)",
         o.get("w2")),
        (o.get("w3") == [], "...and a line already there is not written again", o.get("w3")),
        (any(s.get("k") == "lines" and s.get("state") == "done" for s in steps)
         and any(s.get("k") == "lines" and s.get("state") == "skipped" for s in steps),
         "...each reported as a step: done, or skipped when nothing was missing", steps),
    ]


PROOF = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.platform="PS5"; PHB.cat={items:[]};
var IT={id:"PPSA99810",kind:"homebrew",platform:"PS5",title:"PSBox",title_id:"PPSA99810",shape:"pkg",_k:"p|"};
var MODE="ok", CALLS=[], READS=0, HDR=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads?tids=")===0){
    READS++;
    var st={apps:[],apps_st:[]};
    if(MODE==="ok" && READS>1) st={apps:["PPSA99810"],apps_st:[{t:"PPSA99810",k:"pkg",s:9,m:9}]};
    if(MODE==="same") st={apps:["PPSA99810"],apps_st:[{t:"PPSA99810",k:"pkg",s:5,m:7}]};
    if(MODE==="ps4") st={apps:["PPSA99810"],apps_st:[],taken:READS>1?[{t:"PPSA99810",v:"v1.5.4"}]:[]};
    if(MODE==="ps4same") st={apps:["PPSA99810"],apps_st:[],taken:[{t:"ppsa99810",v:"v1.5.4",m:50}]};
    if(MODE==="ps4again") st={apps:["PPSA99810"],apps_st:[],taken:[{t:"ppsa99810",v:"v1.5.4",m:READS>1?90:50}]};
    return {ok:true,items:null,api:2,state:st};
  }
  if(u.indexOf("/api/install")===0){ CALLS.push("install@"+READS); return {ok:true}; }
  if(u.indexOf("/api/queue")===0) return {ok:true,tasks:[{id:"console-local",state:MODE==="err"?"error":"transferring",msg:"Refused"}]};
  if(u.indexOf("/api/payloads/taken")===0){ CALLS.push(u); HDR.push((o.headers||{})["X-PMS-Request"]||""); return {ok:true}; }
  if(u.indexOf("/api/payloads/step")===0){ CALLS.push(u); return {ok:true}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
var R={tag:"v1.5.4",sha:"e".repeat(64),job:9};
await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(20000);
OUT.ok=CALLS.slice(); OUT.hdr=HDR.slice(); CALLS=[]; READS=0;
MODE="same"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(31*60*1000);
OUT.same=CALLS.slice(); OUT.sameSaid=TOASTS.map(function(x){ return x[0]; }); CALLS=[]; READS=0; TOASTS=[];
MODE="err"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(31*60*1000);
OUT.err=CALLS.slice(); OUT.errSaid=TOASTS.map(function(x){ return x[0]; }); CALLS=[]; READS=0; TOASTS=[];
MODE="ok"; PHB.conApi=0; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(20000);
OUT.old=CALLS.slice(); OUT.oldReads=READS; CALLS=[]; READS=0; PHB.conApi=2;
MODE="ps4"; IT.platform="PS4"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(20000);
OUT.ps4=CALLS.slice(); CALLS=[]; READS=0; TOASTS=[];
/* the same release sent again: its note was already there, so nothing is proven until it is written again */
MODE="ps4same"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(60000);
OUT.ps4sameSoon=TOASTS.map(function(x){ return x[0]; }); await advance(31*60*1000);
OUT.ps4same=CALLS.slice(); CALLS=[]; READS=0; TOASTS=[];
MODE="ps4again"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(20000);
OUT.ps4again=CALLS.slice(); OUT.ps4againSaid=TOASTS.map(function(x){ return x[0]; });
"""


def judge_proof(o, en):
    ok_calls = o.get("ok") or []
    taken = [_qs(c) for c in ok_calls if c.startswith("/api/payloads/taken")]
    steps = [_qs(c) for c in ok_calls if c.startswith("/api/payloads/step")]
    unproven = en["q_out_unproven"].replace("{console}", "PS5")
    installed = en["q_out_installed"].replace("{console}", "PS4")
    return [
        (ok_calls and ok_calls[0] == "install@1",
         "the title's app.pkg is looked at BEFORE the install is asked for (C5)", ok_calls),
        (taken and taken[0].get("tid") == "PPSA99810" and taken[0].get("tag") == "v1.5.4"
         and taken[0].get("sha") == "e" * 64 and taken[0].get("by") == "console"
         and (o.get("hdr") or [""])[0] == "1",
         "...and the version is recorded once the console shows a NEW app.pkg installed", taken),
        (any(s.get("k") == "install" and s.get("state") == "done" and s.get("job") == "9" for s in steps)
         and any(s.get("k") == "note" and s.get("state") == "done" for s in steps),
         "...with the install and the record as steps of the row", steps),
        (not any(c.startswith("/api/payloads/taken") for c in o.get("same") or [])
         and unproven in (o.get("sameSaid") or []),
         "the same app.pkg as before proves nothing: half an hour later it says so and writes nothing",
         (o.get("same"), o.get("sameSaid"))),
        (not any(c.startswith("/api/payloads/taken") for c in o.get("err") or [])
         and unproven not in (o.get("errSaid") or []),
         "an install the console refused ends the watch at once, with nothing written", o.get("err")),
        (not any(c.startswith("/api/payloads/taken") for c in o.get("old") or []) and o.get("oldReads") == 0,
         "an older console is handed the install exactly as before - no watch, no record", o),
        (not any(c.startswith("/api/payloads/taken") for c in o.get("ps4") or [])
         and any("k=note" in c and "state=done" in c for c in o.get("ps4") or []),
         "a PS4 records its own install; the page only watches for it and reports the step", o.get("ps4")),
        (any("k=install" in c and "state=skipped" in c for c in o.get("same") or []),
         "...and the install step of one never seen installed ends, rather than reading '...' for ever",
         o.get("same")),
        (installed not in (o.get("ps4sameSoon") or [])
         and not any("k=note" in c and "state=done" in c for c in o.get("ps4same") or []),
         "the same release sent again to a PS4 is not 'installed' because its old note says that tag",
         (o.get("ps4sameSoon"), o.get("ps4same"))),
        (installed in (o.get("ps4againSaid") or [])
         and any("k=note" in c and "state=done" in c for c in o.get("ps4again") or []),
         "...it is once the PS4 writes the note again at its verdict", (o.get("ps4againSaid"), o.get("ps4again"))),
    ]


PS4_ARCHIVE = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS4";
PHB.hbDir="/data/pkg-mutant-shop/homebrews"; PHB.hbRoot=""; PHB.cat={items:[]};
var IT={id:"CUSA00001",kind:"homebrew",platform:"PS4",title:"Zipped",title_id:"CUSA00001",ext:".zip",
        repo:"x/z",asset:"Zipped",_k:"z|"};
var Q=[], INST=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"Zipped-v2.zip",url:"http://gh/z",size:9}]};
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); return {ok:true,job_id:3}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:3,state:"done",
      path:"/data/pkg-mutant-shop/homebrews/IV0000-CUSA00001_00-ZIPPED0000000000.pkg",restart:"",steps:[]};
  if(u.indexOf("/api/install")===0){ INST.push(JSON.parse(o.body)); return {ok:true}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.acts=phbActs(IT).map(function(a){ return a.k; });
OUT.r=await phbConsoleGet(IT,null,"",null,false,"");
OUT.q=Q; OUT.inst=INST;
"""


def judge_ps4_archive(o):
    q = _qs((o.get("q") or [""])[0])
    inst = o.get("inst") or []
    return [
        (o.get("acts") == ["install"], "a PS4 archive that carries a package can be installed on the console", o),
        (q.get("archive") == "1" and q.get("root") == "/data/pkg-mutant-shop/homebrews",
         "...fetched as an archive, opened into the folder its packages live in", q),
        (inst and inst[0].get("install_key") ==
         "local:/data/pkg-mutant-shop/homebrews/IV0000-CUSA00001_00-ZIPPED0000000000.pkg",
         "...and the package that came out of it is installed like any other (C5)", inst),
    ]


PLACED = r"""
PHB.onConsole=true; PHB.platform="PS5"; function offered(){ return phbGetList("").map(function(i){ return i.title; }).join(", "); }
PHB.items=[{id:"y2jb",kind:"payload",platform:"PS5",place:"/data/y2jb_update.zip",shape:"file",repo:"x/y",title:"Y2JB"},
           {id:"hyperhen",kind:"payload",platform:"PS5",repo:"x/h",title:"HyperHEN"}];
OUT.con=offered();
PHB.onConsole=false; OUT.pc=offered();
"""


def judge_placed(o):
    return [
        ("Y2JB" not in (o.get("con") or "") and "HyperHEN" in (o.get("con") or ""),
         "a file a PC places is not offered on the console's own lane (C5)", o.get("con")),
        ("Y2JB" in (o.get("pc") or ""), "...and still is on a PC's", o.get("pc")),
    ]


TILE_NOTE = r"""
DOM["#phbNote"]=new FakeEl("div","");
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcName="ASUS-LAP"; PHB.platform="PS5"; PHB.console="ps5";
var IT={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",version:"9.9",
        title:"ShadowMountPlus",here:true,live:true,_k:"smp|x",
        con:{api:2,answered:true,held:true,running:true,version:"1.7beta6-fix2",version_from:"running",
             run_version:"1.7beta6-fix2",pending:{sha:"a",v:"1.7beta7",why:"restart"},pm:{v:"1.7beta7",sha:"a"}}};
PHB.items=[IT]; var B=tile(); phbPaintTile(B,IT);
var fx=B.children.filter(function(x){ return x.classList.contains("fx"); })[0];
OUT.m=B.parts.m.innerHTML; OUT.fx=fx?fx.textContent:null; OUT.fxShown=fx?fx.style.display:null;
OUT.tip=B.getAttribute("data-tip");
IT.con.pending=null; phbPaintTile(B,IT); OUT.fxGone=fx?fx.style.display:null;
phbPaint(); OUT.pcNote=DOM["#phbNote"].textContent;
PHB.onConsole=true; phbPaint(); OUT.conNote=DOM["#phbNote"].textContent;
PHB.pcCantReach=true; phbPaint(); OUT.cantNote=DOM["#phbNote"].textContent; PHB.pcCantReach=false;
"""


def judge_tile_note(o, en):
    return [
        ((o.get("m") or "").startswith(en["phb_running"] + " · 1.7beta6-fix2") and "9.9" not in (o.get("m") or ""),
         "the tile prints the version the console RUNS, never the catalogue's (A0.3, A8)", o.get("m")),
        (o.get("fx") == en["phb_pending_restart"] and o.get("fxShown") == "",
         "...and what is left to do on a second line of its own", o),
        (en["phb_pending_restart"] in (o.get("tip") or "") and "1.7beta7" in (o.get("tip") or ""),
         "...whole in the tooltip, with where each version came from", o.get("tip")),
        # 4.0.3: ...ON ONE LINE, the two copies there are (they differ) - and never "Through" the PC the footer names already
        ((o.get("tip") or "").endswith(" \u2014 " + en["phb_tip_running"].replace("{v}", "1.7beta6-fix2") + " \u00b7 "
                                       + en["phb_tip_pm"].replace("{v}", "1.7beta7"))
         and "ASUS-LAP" not in (o.get("tip") or ""),
         "...one line of where each copy is, as the copies differ - and no PC's name, which the footer says", o.get("tip")),
        (o.get("fxGone") == "none", "...and the line goes when nothing is left to do", o.get("fxGone")),
        (o.get("pcNote") == en["phb_facts_via"].replace("{console}", "PS5").replace("{pc}", "ASUS-LAP"),
         "the footer says whose facts these are, and through which PC (A8)", o.get("pcNote")),
        (o.get("conNote") == en["phb_facts_alone"].replace("{console}", "PS5"),
         "...or that no PC is answering", o.get("conNote")),
        ((o.get("cantNote") or "").endswith(en["phb_pc_cannot_reach"].replace("{pc}", "ASUS-LAP")),
         "...or that the PC cannot reach this console", o.get("cantNote")),
    ]


# ---- more cases of the same lanes ----------------------------------------------------------------
# THE FRONT END'S ROW, NOT ITS PARTNER'S: the chain's pin is shared, and a partner that needed a
# fetch of its own overwrote the job id the front end's "Installed with it" step was posted to.
PARTNERS_JOB = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=%(api)d; PHB.tls="ok"; PHB.platform="PS4";
PHB.hbDir="/data/pkg-mutant-shop/homebrews"; PHB.cat={items:[]};
var FRONT={id:"BGEN00070",kind:"homebrew",platform:"PS4",title:"RArch",title_id:"BGEN00070",shape:"pkg",ext:".pkg",
           repo:"x/ra",asset:"RArch","with":["BGEN00071"],_k:"ra|"};
var CORES={id:"BGEN00071",kind:"homebrew",platform:"PS4",title:"RArch cores",title_id:"BGEN00071",shape:"pkg",ext:".pkg",
           repo:"x/ra",asset:"cores",offer:true,_k:"rc|"};
PHB.items=[FRONT,CORES];
var JOB=0, STEPS=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"rarch-v1.22.2-15",
     assets:[{name:"RArch.pkg",url:"http://gh/a",size:9},{name:"cores.pkg",url:"http://gh/b",size:9}]};
  if(u.indexOf("/api/engine/fetch")===0){ JOB++; return {ok:true,job_id:JOB}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:JOB,state:"done",msg:"ok",restart:"",steps:[]};
  if(u.indexOf("/api/install/status")===0) return {ok:true,active:false};
  if(u.indexOf("/api/install")===0) return {ok:true};
  if(u.indexOf("/api/payloads/step")===0){ STEPS.push(u); return {ok:true}; }
  if(u.indexOf("/api/queue")===0) return {ok:true,tasks:[]};
  return {ok:true,items:null,api:2,sig:"x",state:{apps:[],apps_st:[]}};
};
OUT.r=await phbConsoleGet(FRONT,null,"",null,false,"");
await advance(60000);
OUT.steps=STEPS;
"""


def judge_partners_job(o):
    st = [_qs(u) for u in o.get("steps") or []]
    part = [s for s in st if s.get("k") == "partners"]
    return [
        (len(part) == 1 and part[0].get("job") == "1" and part[0].get("msg") == "RArch cores",
         "the partner's result is a step of the FRONT END's row, whatever job the partner started", st),
    ]


def judge_partners_job_old(o):
    return [(not (o.get("steps") or []), "a 3.99.4 console is sent no step reports at all (C5: api:2 only)",
             o.get("steps"))]


# REWRITTEN 4.0.0: CONTRACT D1, AR20 - the console's own lane asked about the jailbreak layer before an
# Update or a Get (phbJbAsk). An Update and a Get only download and stage; the case now pins that both
# fetch on the FIRST press, stage (apply=1) and restart nothing.
JB_CONSOLE = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.cat={items:[]};
function hen(auto){ return {id:"onionhen",kind:"payload",platform:"PS5",title:"OnionHEN",file:"OnionHEN.elf",
  layer:"jailbreak",repo:"x/hen",asset:"OnionHEN",_k:"hen|",con:{api:2,answered:true,held:true,running:true,
  autoload:auto,pm:{sha:"a".repeat(64),v:"v0.0.12"},pb:{sha:"b".repeat(64),v:"v0.9.0"}}}; }
var Q=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v0.9.1",
     assets:[{name:"OnionHEN.elf",url:"http://gh/a",size:9,digest:"c".repeat(64)}]};
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); return {ok:true,job_id:1}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:1,state:"done",msg:"ok",restart:"",outcome:"staged",steps:[]};
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
var U={id:"onionhen",platform:"PS5",tag:"v0.9.1",newer:true}, HK="u:onionhen|PS5", GK="g:onionhen|PS5";
PHB.items=[hen(false)];
await phbUpOne(U); await advance(20000);
OUT.up={fetches:Q.length, q:Q[0]||"", arm:!!(PHB.hold[HK]&&PHB.hold[HK].arm)};
Q=[]; PHB.hold={}; PHB.items=[hen(true)];
await phbGetOne("onionhen|PS5",false,null); await advance(20000);
OUT.get={fetches:Q.length, q:Q[0]||"", arm:!!(PHB.hold[GK]&&PHB.hold[GK].arm)};
OUT.say=TOASTS.map(function(x){ return x[0]; });
"""


def judge_jb_console(o, en):
    u, g = o.get("up") or {}, o.get("get") or {}
    qu, qg = _qs(u.get("q") or ""), _qs(g.get("q") or "")
    return [
        (u.get("fetches") == 1 and u.get("arm") is False and qu.get("apply") == "1",
         "a console-lane Update of the jailbreak layer fetches and stages on its first press - nothing asked (D1)", u),
        (qu.get("restart") == "0", "...and restarts nothing, though it was running: the jailbreak layer is staged", qu),
        (g.get("fetches") == 1 and g.get("arm") is False and qg.get("apply") == "1" and qg.get("restart") == "0",
         "Get more does the same on its first press (AR20)", g),
        (not any("Press again" in x for x in o.get("say") or []), "...and no sentence asks for another press",
         o.get("say")),
    ]


# A PS5 PAYLOAD IN THIS APP'S FOLDER ONLY IS NOT CURRENT: Payload Manager starts another copy, or none.
PB_ONLY = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.cat={items:[]};
var D="d".repeat(64);
var IT={id:"hyperhen",kind:"payload",platform:"PS5",file:"HyperHEN.elf",title:"HyperHEN",repo:"x/h",asset:"HyperHEN",
        _k:"h|",con:{api:2,answered:true,held:true,running:false,pb:{sha:D,v:""},pm:null}};
PHB.conRaw={state:{have:[{n:"hyperhen.elf",ns:D}]}};
var Q=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"HyperHEN.elf",url:"http://gh/a",size:9,digest:D}]};
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); return {ok:true,job_id:1}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:1,state:"done",msg:"ok",restart:"",steps:[]};
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.r=await phbConsoleGet(IT,null,"",null,false,"");
OUT.q=Q.slice(); Q=[];
IT.con.pm={sha:D,v:"",f:"HyperHEN.elf",primary:true};
OUT.r2=await phbConsoleGet(IT,null,"",null,false,"");
OUT.q2=Q.slice();
"""


def judge_pb_only(o, en):
    return [
        (len(o.get("q") or []) == 1 and _qs((o.get("q") or [""])[0]).get("pm") == "HyperHEN.elf",
         "a PS5 payload held in this app's folder only is fetched and staged into Payload Manager (C5)", o.get("q")),
        (not (o.get("q2") or []) and (o.get("r2") or {}).get("message") == en["q_out_current"].replace("{console}", "PS5"),
         "...and once Payload Manager's copy is the release too, nothing is downloaded", o),
    ]


# A TILE THAT ASKS SURVIVES A REPAINT, is at rest again after twenty seconds, and asks from the start once it closed. And what
# is at work has a row of exactly two verbs, each of which acts at once: the PC decides what a Run of it is.
TILE_ARM = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.open=true;
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
var SMP={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",title:"ShadowMountPlus",
         on_update:"restart",game_guard:true,live:true,here:true,_k:"smp|x",
         con:{api:2,answered:true,held:true,running:true,version:"1",version_from:"running"}};
var LIN={id:"ps5-linux-loader",kind:"payload",platform:"PS5",file:"ps5-linux-loader.elf",title:"PS5 Linux loader",
         confirm_note:"The console leaves its own system.",live:false,here:true,_k:"lin|x",
         con:{api:2,answered:true,held:true,running:false,version:"v1",version_from:"payload-manager"}};
var DO=[], ANS={ok:true};
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/")===0 && o && o.method==="POST"){ DO.push([p.split("?")[0],JSON.parse(o.body||"{}")]); return ANS; }
  return {ok:true,items:[SMP,LIN],platform:"PS5",console:"ps5",sig:"s",api:2}; };
var EV={preventDefault:function(){},stopPropagation:function(){}};
function words(B){ return B.parts.ch.children.map(function(x){ return x.textContent+(x.className==="b arm"?"!":""); }); }
PHB.items=[SMP,LIN]; DOM["#phbPay"]=new FakeEl("div",""); DOM["#phbHb"]=new FakeEl("div",""); phbFill(DOM["#phbPay"],"payload");
var L=DOM["#phbPay"]._phbMap[LIN._k], B=DOM["#phbPay"]._phbMap[SMP._k];
phbPress(LIN,L); OUT.ask=words(L); OUT.cls=/ open$/.test(L.className);
phbPaintTile(L,LIN);                     /* a poll repaints the tile between the two presses */
OUT.askAgain=words(L); OUT.sent0=DO.length;
await advance(800); L.parts.ch.children[0].onclick(EV); await advance(3000);
OUT.yes=DO.slice(); DO=[];
/* ...and the tile's own second press is the same answer */
phbPress(LIN,L); await advance(800); phbPress(LIN,L); await advance(3000); OUT.yes2=DO.length; DO=[];
/* nobody answers: the tile is at rest again, and its next press asks from the start (the tiles as the panel has them now) */
L=DOM["#phbPay"]._phbMap[LIN._k]; B=DOM["#phbPay"]._phbMap[SMP._k]; phbPress(LIN,L); await advance(20500); OUT.rest=[PHB.choice,words(L).length,/ open$/.test(L.className)];
phbPress(LIN,L); OUT.again=[words(L),DO.length];
/* another tile's press closes it */
phbPress(SMP,B); OUT.other=[PHB.choice,words(L).length,/ open$/.test(L.className),words(B)]; OUT.openNow=DO.length;
/* the row of one that is at work: each verb acts at once */
await advance(500); B.parts.ch.children[0].onclick(EV); await advance(3000); OUT.run=DO.slice(); DO=[];
phbPress(SMP,B); await advance(500); B.parts.ch.children[1].onclick(EV); await advance(3000); OUT.send=DO.slice(); DO=[];
/* what the server asked back is gone with the row it stood in: opened again, that tile has its two verbs */
ANS={ok:false,needs_confirm:true,downgrade:true,message:"The PS5 has a newer one."};
phbPress(SMP,B); await advance(500); B.parts.ch.children[1].onclick(EV); await advance(1000); OUT.back=words(B);
phbPress(LIN,L); phbPress(SMP,B); OUT.backOver=words(B);
"""


def judge_tile_arm(o, en):
    ask = [en["phb_arm_jb"] + "!"]
    two = [en["phb_run"], en["phb_reinstall"]]

    def one(x, path, confirm):
        b = x[0][1] if len(x or []) == 1 else {}
        return len(x or []) == 1 and x[0][0] == path and b.get("from") == "tile" and b.get("confirm") == confirm and b.get("async") == 1 \
            and b.get("id") and b.get("console") == "ps5" and not b.get("downgrade") and not b.get("replace_other")
    # REWRITTEN 4.0.0: the case pinned an armed Restart, and the jailbreak layer's own question. A tile has no Restart, and the
    # only payloads that ask are the ones whose start costs something.
    return [
        (o.get("ask") == ask and o.get("cls") is True and o.get("sent0") == 0,
         "a payload with a warning of its own: the first press asks on the tile itself, one button, and sends nothing", o),
        (o.get("askAgain") == ask, "...and still asks after a repaint", o.get("askAgain")),
        (one(o.get("yes"), "/api/payloads/run", 1) and o.get("yes2") == 1,
         "...its second press - on the button or on the tile - runs it, with the yes", (o.get("yes"), o.get("yes2"))),
        (o.get("rest") == ["", 0, False] and o.get("again") == [ask, 0],
         "a question nobody answers lets go of the tile, whose next press asks from the start", (o.get("rest"), o.get("again"))),
        (o.get("other") == ["shadowmountplus|shadowmountplus.elf", 0, False, two] and o.get("openNow") == 0,
         "one tile is open at a time: another one's press closes it, at once", (o.get("other"), o.get("openNow"))),
        (o.get("back") == [en["phb_arm_downgrade"] + "!"] and o.get("backOver") == two,
         "...and its question goes with it, the server's own too", (o.get("back"), o.get("backOver"))),
        (one(o.get("run"), "/api/payloads/run", 1) and one(o.get("send"), "/api/payloads/send", 1),
         "what is at work: a row of exactly Run and Send again, each sent at once as the tile's own press", (o.get("run"), o.get("send"))),
    ]


# ONE PRESS RUNS WHAT IS NOT ON, AND RUN OF WHAT IS ON RUNS IT AGAIN - on a page the console serves itself, where this page is
# all there is to decide it. The console's marked explicit apply is asked first; what it cannot restart by itself is loaded
# again (again=1), and a game or a transfer that holds it back is said. What an item needs is started before it.
CON_RUN = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5"; PHB.cat={items:[]};
var REQ=[], APPLY={}, LOAD={ok:true,ran:"x.elf"}, STATE={};
NET=function(u,o){ var m=(o&&o.method)||"GET", p=u.split("?")[0], h=((o&&o.headers)||{})["X-PMS-Request"]||"";
  if(/\/(apply|load|restarted|run|restart)$/.test(p)) REQ.push(m+(h?"!":"")+" "+u.slice(14));
  if(p==="/api/payloads/apply") return APPLY;
  if(p==="/api/payloads/load") return (typeof LOAD==="function")?LOAD(u):LOAD;
  if(p==="/api/payloads/restarted") return {ok:true,state:"done"};
  if(p==="/api/payloads") return STATE;
  return {ok:true,items:null,api:2,sig:"x",state:{}}; };
function pl(id,running,o){ var x={id:id,kind:"payload",platform:"PS5",file:id+".elf",title:id.toUpperCase(),here:true,_k:id+"|",
  con:{api:2,answered:true,held:true,running:running,version:"1",version_from:"payload-manager"}}; for(var k in (o||{})) x[k]=o[k]; return x; }
async function run(it,all){ REQ=[]; TOASTS=[]; PHB.items=all||[it]; PHB.choice=""; PHB.armTile=PHB.armRep=PHB.armDown=null; PHB.busy={}; PHB.busyAt={};
  var T=tile(); phbPress(it,T); await advance(500); var w=T.parts.ch.children.map(function(x){ return x.textContent; });
  if(w.length) T.parts.ch.children[0].onclick({preventDefault:function(){},stopPropagation:function(){}});
  await advance(40000); return {row:w, sent:REQ.slice(), said:TOASTS.map(function(x){ return x[0]+"|"+x[1]; })}; }
OUT.off=await run(pl("ftpsrv",false));
APPLY={ok:true,restart:"started",rid:3,steps:[]}; OUT.on=await run(pl("ftpsrv",true));
APPLY={ok:true,restart:"skipped",why:"manual"}; OUT.self=await run(pl("omnipad",true,{on_update:"manual"}));
APPLY={ok:true,restart:"skipped",why:"no-process"}; LOAD={ok:true,already_running:true}; OUT.noproc=await run(pl("leonida",true,{on_update:"manual",game:{key:"g",name:"GTA"}}));
OUT.stays=await run(pl("lpz",true,{on_update:"manual",game:{key:"g",name:"GTA",resident:true}}));
OUT.panel=await run(pl("pldmgr",true,{on_update:"manual"}));
APPLY={ok:true,restart:"skipped",why:"game-running"}; LOAD={ok:true,ran:"x.elf"}; OUT.held=await run(pl("ftpsrv",true));
APPLY={ok:true,restart:"busy"}; OUT.busy=await run(pl("ftpsrv",true));
/* (a PS4 stops nothing: its console is asked, and answers that it runs) */
PHB.platform="PS4"; LOAD={ok:true,already_running:true}; OUT.ps4=await run(pl("ftp4",true,{platform:"PS4"})); PHB.platform="PS5";
/* what it needs is started first, and has to come up */
var DBG=pl("dbg",false), LEO=pl("leo",false,{game:{key:"g",name:"GTA",requires:["dbg"]}}), ON=pl("hen",false,{requires:["dbg"]});
function facts(up){ return {ok:true,items:null,api:2,console:"c1",shop_version:"4.0.0",boot:9,game:"",busy:0,sig:"s",tls:"ok",
  state:{pm:[],have:[{n:"dbg.elf",s:10,m:1,sha:Array(65).join("a"),rv:"v1",vf:"known"}],live:up?["dbg.elf"]:[],live_asked:["dbg"],live_x:up?[{n:"dbg",pid:4}]:[],ran:[]}}; }
LOAD=function(u){ if(/name=dbg/.test(u)) setTimeout(function(){ STATE=facts(true); },2500); return {ok:true,ran:"x.elf"}; };
STATE=facts(false); OUT.first=await run(LEO,[DBG,LEO]);
STATE=facts(false); OUT.top=await run(ON,[DBG,ON]);
LOAD={ok:true,ran:"x.elf"}; STATE=facts(false); OUT.never=await run(LEO,[DBG,LEO]);
LOAD={ok:false,error:"load-refused",detail:"Payload Manager is not answering."}; STATE=facts(false); OUT.refused=await run(LEO,[DBG,LEO]);
LOAD={ok:false}; STATE=facts(false); OUT.dumb=await run(LEO,[DBG,LEO]);
LOAD=function(u){ return /name=dbg/.test(u)?{ok:false,error:"once-per-boot"}:{ok:true,ran:"x.elf"}; }; OUT.met=await run(LEO,[DBG,LEO]);
LOAD={ok:true,ran:"x.elf"}; OUT.works=await run(LEO,[pl("dbg",true),LEO]);
"""


def judge_con_run(o, en):
    def s(k):
        return (o.get(k) or {}).get("sent")

    def said(k, text, how):
        return (text + "|" + how) in ((o.get(k) or {}).get("said") or [])
    ap = "POST! apply?name=%s&stage=0&restart=1&explicit=1"

    def two(name):
        return en["phb_started_first"].replace("{first}", "DBG").replace("{name}", name)
    rows = {k: (o.get(k) or {}).get("row") for k in o}
    return [
        (s("off") == ["GET load?name=ftpsrv.elf"] and rows.get("off") == [], "not on: one press loads it, with no row of verbs", o.get("off")),
        (rows.get("on") == [en["phb_run"]], "on, with no PC: Run alone - nothing is sent from there", rows.get("on")),
        (s("on") == [ap % "ftpsrv", "GET restarted?id=3"] and said("on", "FTPSRV was restarted", "ok"),
         "...and its press runs it again: the console's marked explicit apply, followed until it is back", o.get("on")),
        (s("self") == [ap % "omnipad", "POST! load?name=omnipad.elf&again=1"],
         "what the console does not restart itself - one that takes its own place - is loaded again, by a marked POST", o.get("self")),
        (s("noproc") == [ap % "leonida", "POST! load?name=leonida.elf&again=1"]
         and said("noproc", en["phb_run_game"].replace("{name}", "LEONIDA"), "ok"),
         "...and one the console will not start beside itself says when it can be, never only 'already running'", o.get("noproc")),
        (said("stays", en["phb_run_stays"].replace("{name}", "LPZ"), "ok"),
         "...with the console's next start, when it goes on after its game is closed", o.get("stays")),
        (said("panel", en["phb_run_panel"].replace("{name}", "PLDMGR"), "ok"),
         "...one with a page of its own: that it is stopped and started there", o.get("panel")),
        (s("held") == [ap % "ftpsrv"] and said("held", en["q_next_after_game"], "err")
         and s("busy") == [ap % "ftpsrv"] and said("busy", en["phb_restart_busy"].replace("{title}", "FTPSRV"), "err"),
         "...while a game, or a restart that is under way, holds it back: said, and nothing is loaded beside it", (o.get("held"), o.get("busy"))),
        (s("ps4") == ["GET load?name=ftp4.elf"] and said("ps4", en["phb_run_ps4"].replace("{name}", "FTP4"), "ok"),
         "a PS4 stops no payload: its console is asked, and the answer is what to do", o.get("ps4")),
        (s("first") == ["GET load?name=dbg.elf", "GET load?name=leo.elf"] and said("first", two("LEO"), "ok"),
         "what a game's payload needs is started first, and both are named", o.get("first")),
        (s("top") == ["GET load?name=dbg.elf", "GET load?name=hen.elf"] and said("top", two("HEN"), "ok"),
         "...also where the entry itself says what it needs", o.get("top")),
        (s("never") == ["GET load?name=dbg.elf"] and said("never", en["phb_first_not_up"].replace("{first}", "DBG").replace("{name}", "LEO"), "err"),
         "...and when that one never comes up, nothing is started on top of it, and one sentence says why", o.get("never")),
        (s("refused") == ["GET load?name=dbg.elf"] and said("refused", en["phb_first_not_up"].replace("{first}", "DBG").replace("{name}", "LEO")
                                                           + " Payload Manager is not answering.", "err")
         and said("dumb", en["phb_first_not_up"].replace("{first}", "DBG").replace("{name}", "LEO"), "err"),
         "...and one the console refused to start: with what it said of it, where the thing to do is", (o.get("refused"), o.get("dumb"))),
        (s("met") == ["GET load?name=dbg.elf", "GET load?name=leo.elf"] and not any(two("LEO") in x for x in (o.get("met") or {}).get("said") or [])
         and s("works") == ["GET load?name=leo.elf"],
         "...one that works already, or that the console says is loaded in this boot, is what was needed", (o.get("met"), o.get("works"))),
    ]


# ANOTHER COPY: named where the page can name it, never "cannot name" where it cannot see the copy.
COPIES = r"""
var A="a".repeat(64), Bs="b".repeat(64);
var pc={api:2,answered:true,held:true,running:false,version:"0.6.0",version_from:"payload-manager",
  pm:{f:"pldmgr_v0.6.0.elf",sha:A,v:"0.6.0",primary:true},pb:{sha:A,v:"0.6.0"},copies_differ:true};
var it={id:"pldmgr",kind:"payload",platform:"PS5",file:"pldmgr.elf"};
var x=JSON.parse(JSON.stringify(it)); x.con=pc; OUT.pc=phbTileLine(x);
/* a PC that sends the block's `other` (payloads.console_facts): its window names the copy too */
var pc2=JSON.parse(JSON.stringify(pc)); pc2.other={v:"0.6.3",where:"pm"};
var x2=JSON.parse(JSON.stringify(it)); x2.con=pc2; OUT.pcNamed=phbTileLine(x2);
function raw(rv){ return {api:2,console:"c",shop_version:"3.99.5",boot:100,state:{
  have:[{n:"pldmgr.elf",s:1,sha:A,rv:"0.6.0",vf:"known"}],
  pm:[{n:"pldmgr",f:"pldmgr_v0.6.0.elf",slot:"pldmgr",layout:2,primary:true,s:1,m:1,sha:A,rv:"0.6.0",vf:"known"},
      {n:"pldmgr",f:"pldmgr_v0.6.3.elf",slot:"pldmgr",layout:1,primary:false,s:1,m:1,sha:Bs,rv:rv,vf:"known"}],
  live:[],live_asked:["pldmgr"],live_x:[]}}; }
var y=JSON.parse(JSON.stringify(it)); y.con=phbConsoleFacts(it,raw("0.6.3"),[],false); OUT.con=phbTileLine(y);
OUT.conOther=JSON.parse(JSON.stringify(y.con)).other;
var z=JSON.parse(JSON.stringify(it)); z.con=phbConsoleFacts(it,raw(""),[],false); OUT.unnamed=phbTileLine(z);
"""


def judge_copies(o, en):
    pc, con, un = o.get("pc") or {}, o.get("con") or {}, o.get("unnamed") or {}
    return [
        (pc.get("sub_v") == "@phb_other_build"
         and pc.get("sub") == en["phb_two_copies"].replace("{v}", en["phb_other_build"]),
         "on a PC's block, a differing copy the page cannot see is 'a different build', never 'cannot name'", pc),
        (con.get("sub_v") == "0.6.3", "...while the console's own window names it", con),
        (o.get("conOther") == {"v": "0.6.3", "where": "pm"},
         "...as a field of the block, so the PC's window can name it too", o.get("conOther")),
        ((o.get("pcNamed") or {}).get("sub_v") == "0.6.3"
         and (o.get("pcNamed") or {}).get("sub") == en["phb_two_copies"].replace("{v}", "0.6.3"),
         "...and a PC's block that carries it is printed by its name", o.get("pcNamed")),
        (un.get("sub_v") == "@phb_unnamed_build", "...and a copy the console itself cannot name says so", un),
    ]


# UPDATE ALL COUNTS WHAT IT WOULD TAKE, and says nothing false when every row asked or waits.
# REWRITTEN 4.0.0: CONTRACT D1 - a row whose release waits for a restart used to be skipped by Update all
# whatever its class ("rows that only wait for a restart draw no Update all"). A row whose one press
# restarts it is taken now; only a row whose new copy starts at the next boot is left.
UPD_ALL = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.platform="PS5";
PHB.upsFor="ps5"; PHB.checking=false; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
function con(w){ return {api:2,answered:true,held:true,running:true,version:"1",version_from:"running",
  pending:w?{sha:"a",v:"2",why:w}:null}; }
function item(id,extra){ var x={id:id,kind:"payload",platform:"PS5",file:id+".elf",title:id.toUpperCase(),live:true,
  _k:id+"|x",con:con(extra.why)}; for(var k in extra) if(k!=="why") x[k]=extra[k]; return x; }
PHB.items=[item("a",{why:"restart",on_update:"restart"}),item("b",{why:"next-boot",layer:"jailbreak"}),
           item("e",{why:"next-boot",layer:"jailbreak"}),item("c",{}),item("d",{})];
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
function row(id,pend){ var r={id:id,platform:"PS5",title:id.toUpperCase(),have:"1",tag:"2",newer:true};
  if(pend){ r.pending_release=true; r.pending={why:pend,v:"2"}; } return r; }
function drawn(){ return DOM["#phbUps"].__html.indexOf('id="phbUpAll"')>=0; }
PHB.ups=[row("b","next-boot"),row("e","next-boot")]; phbUpsPaint(); OUT.bootOnly=drawn(); OUT.badge=DOM["#phbUpN"].textContent;
PHB.ups=[row("b","next-boot"),row("c",0)]; phbUpsPaint(); OUT.oneTake=drawn();
PHB.ups=[row("a","restart"),row("c",0)]; phbUpsPaint(); OUT.restartTakes=drawn();
PHB.ups=[row("b","next-boot"),row("c",0),row("d",0)]; phbUpsPaint(); OUT.twoTake=drawn();
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/update")===0) return {ok:false,needs_confirm:true,message:"asks"};
  return {ok:true,items:[],platform:"PS5",console:"ps5",sig:"s",api:2}; };
var all=DOM["#phbUps"].parts["#phbUpAll"];
OUT.hasBtn=!!(all&&all.onclick);
if(all&&all.onclick){ all.onclick(); await advance(5000); }
OUT.toasts=TOASTS.map(function(x){ return x[0]; });
/* ---- rows with no button of their own (4.0.0, CONTRACT D3, D6) ---- */
var TAKEN=[]; phbUpOne=function(u){ TAKEN.push(u.id); return Promise.resolve(true); };
async function press(rows){ PHB.items=ALLI; PHB.hold={}; TAKEN=[]; PHB.upsFor=PHB.console; PHB.ups=rows; DOM["#phbUps"]=new FakeEl("div",""); phbUpsPaint();
  var h=DOM["#phbUps"].__html, b=DOM["#phbUps"].parts["#phbUpAll"], r={all:drawn(), go:(h.match(/data-go="[^"|]*/g)||[]).map(function(x){ return x.slice(9); }),
    rst:h.indexOf("data-rst=")>=0, before:h.indexOf(EN.phb_upd_game_before)>=0, next:h.indexOf(EN.phb_upd_switch_next_start)>=0};
  if(b&&b.onclick){ b.onclick(); await advance(5000); } r.taken=TAKEN; return r; }
var ALLI=[item("g",{why:"restart",on_update:"stage",game_guard:true,game:{when:"before",title_ids:["PPSA1"]}}),
          item("k",{why:"restart",on_update:"stage",game_guard:true}),item("a",{why:"restart",on_update:"restart"}),item("c",{}),item("d",{}),
          {id:"pk",kind:"homebrew",platform:"PS5",title:"PK",_k:"pk|x",con:con(0)},
          {id:"pkg-mutant-shop",kind:"payload",platform:"PS5",file:"PKG-MUTANT-SHOP.elf",ours:true,_k:"o|x",con:con(0)}];
OUT.staged=await press([row("g","restart"),row("k","restart"),row("a","restart"),row("c",0)]);
PHB.conGame="PPSA1"; ALLI[0].con.pending.why=ALLI[1].con.pending.why="game-running";
OUT.stagedGame=await press([row("g","game-running"),row("k","game-running"),row("c",0),row("d",0)]);
/* the console's own window: a data pack and this app's own new build wait there */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.caps={defer:1}; PHB.conApi=2;
PHB.deferred=[{stem:"pk",action:"pack"},{stem:"pkg-mutant-shop",action:"handover"}];
OUT.waits=await press([row("pk",0),row("pkg-mutant-shop",0)]);
OUT.waitsToo=await press([row("pk",0),row("pkg-mutant-shop",0),row("c",0),row("d",0)]);
"""


def judge_upd_all(o, en):
    return [
        (o.get("bootOnly") is False and o.get("badge") == "2",
         "rows whose new copy only starts at the next boot draw no Update all (they still count)", o),
        (o.get("oneTake") is False and o.get("twoTake") is True and o.get("hasBtn") is True,
         "...it is drawn for two rows it would actually take", o),
        (o.get("restartTakes") is True,
         "a row whose one press restarts it is a row Update all takes (D1)", o.get("restartTakes")),
        (en["phb_upd_none"] not in (o.get("toasts") or []) and (o.get("toasts") or []).count("asks") == 2,
         "Update all over rows an older PC still asked about says each refusal, and nothing false after them",
         o.get("toasts")),
        ((o.get("staged") or {}).get("go") == ["a", "c"] and o["staged"]["taken"] == ["a", "c"] and o["staged"]["rst"] is False
         and o["staged"]["before"] is True and o["staged"]["next"] is True
         and (o.get("stagedGame") or {}).get("go") == ["c", "d"] and o["stagedGame"]["taken"] == ["c", "d"],
         "a game's payload and one an Update only stages have no button in the drawer, with a game running or not, and Update "
         "all leaves them", (o.get("staged"), o.get("stagedGame"))),
        ((o.get("waits") or {}).get("all") is False and o["waits"]["go"] == [],
         "what the console finishes by itself draws no Update all", o.get("waits")),
        ((o.get("waitsToo") or {}).get("all") is True and o["waitsToo"]["taken"] == ["c", "d"],
         "...and Update all leaves it", o.get("waitsToo")),
    ]


# ANOTHER PROGRAM'S FILE GOES BACK BYTE FOR BYTE: a byte that is not UTF-8 is not replaced.
LINES_BYTES = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2;
var V3K={id:"vita3k",kind:"homebrew",platform:"PS5",title:"Vita3K",console_lines:{"/data/whitelist.txt":["PPSA99300"]}};
var BYTES="PPSA11111 # caf\u00e9 \u00ff\n", WR=[];
NET=function(u,o){
  if(u.indexOf("/api/fs/stat")===0) return {ok:true,exists:true,size:BYTES.length};
  if(u.indexOf("/api/fs/read")===0) return {__bytes:BYTES};
  if(u.indexOf("/api/fs/write")===0){ WR.push(o.body); return {ok:true}; }
  return {ok:true};
};
OUT.r=await phbConsoleLines(V3K,"");
OUT.w=WR.map(function(b){ return (b instanceof Uint8Array)?Array.prototype.slice.call(b):String(b); });
OUT.want=Array.prototype.slice.call(Buffer.from(BYTES+"PPSA99300\n","latin1"));
"""


def judge_lines_bytes(o):
    w = o.get("w") or []
    return [
        (len(w) == 1 and w[0] == o.get("want") and (o.get("r") or {}).get("added") == 1,
         "a line is added to another program's file and every byte that was there stays as it was", w),
    ]


# THE FILES A FOLDER APP READS BESIDE ITSELF ARE A STEP OF ITS ROW ON THE CONSOLE'S LANE (C5).
DATA_STEP = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.hbRoot="/mnt/ext1/homebrew"; PHB.cat={items:[]};
var APP={id:"PPSA99301",kind:"homebrew",platform:"PS5",title:"Lister",title_id:"PPSA99301",shape:"folder",ext:".zip",
         repo:"x/l",asset:"PPSA99301",data_files:{"list":{dest:"/data/lister/list.json",create:"[]"}},_k:"l|"};
var STEPS=[], WR=[], HAVE=false;
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v1",assets:[{name:"PPSA99301.zip",url:"http://gh/z",size:9}]};
  if(u.indexOf("/api/engine/fetch")===0) return {ok:true,job_id:4};
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:4,state:"done",msg:"Placed",restart:"",steps:[]};
  if(u.indexOf("/api/payloads/step")===0){ STEPS.push(u); return {ok:true}; }
  if(u.indexOf("/api/fs/stat")===0) return HAVE?{ok:true,exists:true,size:2}:{ok:true,exists:false};
  if(u.indexOf("/api/fs/write")===0){ WR.push(u); return {ok:true}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.r1=await phbConsoleGet(APP,null,"",null,false,""); OUT.s1=STEPS.slice(); OUT.w1=WR.slice(); STEPS=[]; WR=[]; HAVE=true;
OUT.r2=await phbConsoleGet(APP,null,"",null,false,""); OUT.s2=STEPS.slice(); OUT.w2=WR.slice();
"""


def judge_data_step(o):
    s1 = [_qs(u) for u in o.get("s1") or []]
    s2 = [_qs(u) for u in o.get("s2") or []]
    return [
        (len(o.get("w1") or []) == 1 and any(s.get("k") == "data" and s.get("state") == "done" and s.get("job") == "4"
                                            for s in s1),
         "a folder app's data file is written on the console's lane and reported as its row's data step", (o.get("w1"), s1)),
        (not (o.get("w2") or []) and any(s.get("k") == "data" and s.get("state") == "skipped" for s in s2),
         "...never over one that is there, and then the step reads skipped", (o.get("w2"), s2)),
    ]


# THE TILE'S WORD SAYS WHAT THE CONSOLE'S JOB IS DOING.
BUSY_WORD = r"""
var it={id:"psbox",kind:"homebrew",platform:"PS5",title_id:"PPSA99810",title:"PSBox",
        con:{api:2,answered:true,held:true,installed:true,job:{state:"downloading",pct:42}}};
OUT.dl=phbTileLine(it).word; it.con.job.state="installing"; OUT.inst=phbTileLine(it).word;
"""


def judge_busy_word(o, en):
    return [
        (o.get("dl") == en["phb_busy_on"].replace("{console}", "PS5").replace("{pct}", "42"),
         "a console's download reads as one", o.get("dl")),
        (o.get("inst") == en["phb_busy_install_on"].replace("{console}", "PS5").replace("{pct}", "42"),
         "...and the same job placing the file reads as installing, not as a download", o.get("inst")),
    ]


def pass2(page, html, en):
    check("a partner's step lands on the front end's row", page, html, PARTNERS_JOB % {"api": 2},
          judge_partners_job, [
        ("phbInstallLocal", "phbConsoleWith(mates,b,s,job);", "phbConsoleWith(mates,b,s);"),
        ("phbConsoleWith", 'if(mainJob) phbConsoleStep(b,mainJob,"partners",', 'if(mainJob) phbConsoleStep(b,mainJob+1,"partners",'),
    ])
    check("a 3.99.4 console gets no step reports", page, html, PARTNERS_JOB % {"api": 1},
          judge_partners_job_old, [
        ("phbConsoleWith", "var mainJob=(pin && Number(pin.api)>=2) ? (job||0) : 0;", "var mainJob=job||0;"),
    ])
    # REWRITTEN 4.0.0: CONTRACT D1, AR20 - the perturbations put an ask BACK into each lane.
    check("the jailbreak layer on the console's lane", page, html, JB_CONSOLE, lambda o: judge_jb_console(o, en), [
        ("phbUpOne", '      return phbConsoleGet(it,null,"",function(say){ phbHoldSay(hk,say); },false,base,undefined,{update:1});\n',
         '      if(it.layer==="jailbreak") return {ok:false,needs_confirm:true,message:"x"};\n'
         '      return phbConsoleGet(it,null,"",function(say){ phbHoldSay(hk,say); },false,base,undefined,{update:1});\n'),
        ("phbGetOne", '      return phbConsoleGet(it,null,"",function(say){ phbHoldSay(hk,say); },false,base);\n',
         '      if(it.layer==="jailbreak") return {ok:false,needs_confirm:true,_extra:{confirm:1},message:"x"};\n'
         '      return phbConsoleGet(it,null,"",function(say){ phbHoldSay(hk,say); },false,base);\n'),
        ("phbConsoleGet", 'phbRestartWanted(phbRestartIn(it,con)).action==="restart"', "true"),
    ])
    check("a payload in this app's folder only", page, html, PB_ONLY, lambda o: judge_pb_only(o, en), [
        ("phbConsoleGet", '(plat!=="PS5" || (!!con.pm && con.pm.sha===dg))', '(plat!=="PS5" || !con.pm || con.pm.sha===dg)'),
    ])
    check("a tile that asks, and one with a row", page, html, TILE_ARM, lambda o: judge_tile_arm(o, en), [
        ("phbQuestion", "  return (op || now || note)?", "  return (op || now)?"),
        ("phbOpenQ", "  if(!a) return null;\n", "  return null;\n"),
        ("phbVerb", "  PHB.armTile={k:k, act:act, op:q.op, at:Date.now(), until:Date.now()+20000};", "  PHB.armTile=null;"),
        ("phbVerb", "phbRepaintBusy(phbNow(k)||it,b);", ";"),
        ("phbPress", "  if(q){ phbYes(it,b,q); return; }\n", ""),
        ("phbPress", '  if(was && was!==it._k){ PHB.choice="";', '  if(false){ PHB.choice="";'),
        ("phbPaintTile", '      ["armTile","armRep","armDown"].forEach(function(x){ if(PHB[x] && PHB[x].k===it._k) PHB[x]=null; });\n', ""),
        ("phbPaintTile", "(q?[{k:q.act, w:q.w}]:phbActs(it))", "(q?[{k:q.act, w:q.w}]:phbActs(it).concat([{k:\"restart\",w:t(\"phb_restart\")}]))"),
        ("phbActs", "    if(it.here || phbWorks(it)) out.push", "    if(false) out.push"),
        ("phbActs", "    if(it.here || phbWorks(it)) out.push", "    if(phbWorks(it) && !it.here) out.push"),
        ("phbAct", 'from:"tile",', ""),
    ])
    check("another copy on the console", page, html, COPIES, lambda o: judge_copies(o, en), [
        ("phbTileLine", "    if(ov===null){", "    if(false){"),
        ("phbTileLine", '    else if(con.other && typeof con.other==="object") ov=String(con.other.v||"");\n', ""),
        ("phbConsoleFacts", "      con.other=hit2?{v:hit2.v,where:hit2.where}:null;\n", ""),
    ])
    check("Update all", page, html, UPD_ALL, lambda o: judge_upd_all(o, en), [
        ("phbUpsPaint", "(nTake>1?'<button", "(rows.length>1?'<button"),
        ("phbUpsPaint", "    return !(u.self && !PHB.onConsole) && phbUpRowSay(u,phbItemFor(u.id,u.platform)).button;\n",
         "    return !(u.self && !PHB.onConsole) && !u.pending_release;\n"),
        ("phbUpsPaint", "    return !(u.self && !PHB.onConsole) && phbUpRowSay(u,phbItemFor(u.id,u.platform)).button;\n",
         "    return !(u.self && !PHB.onConsole) && (!u.pending_release || phbUpRowSay(u,phbItemFor(u.id,u.platform)).restarts);\n"),
        ("phbUpsPaint", "      return phbUpRowSay(u,phbItemFor(u.id,u.platform)).button;\n",
         "      return !u.pending_release || phbUpRowSay(u,phbItemFor(u.id,u.platform)).restarts;\n"),
        ("phbUpRowSay", "  if(pend && it && it.game && phbRunAgain(it,it.con)!==\"stays\"){\n", "  if(false){\n"),
        ("phbUpRowSay", 'if(phbRestartWanted(upd).why==="stage-only"){', "if(false){"),
        ("phbUpsPaint", '        if(_took) toast(tsub("phb_upd_took",{n:_took}),"ok");\n'
                        '        else if(!list.length) toast(t(_left),"warn");',
         '        toast(_took?tsub("phb_upd_took",{n:_took}):t("phb_upd_none"), _took?"ok":"warn");'),
    ])
    check("another program's file, byte for byte", page, html, LINES_BYTES, judge_lines_bytes, [
        ("phbFsText", 'if(typeof r.arrayBuffer!=="function" || typeof Uint8Array==="undefined")', "if(true)"),
    ])
    check("a folder app's data files on the console's lane", page, html, DATA_STEP, judge_data_step, [
        ("phbConsoleAround", '      if(api2) phbConsoleStep(base,jobId,"data",n?"done":"skipped","");\n', ""),
        ("phbDataFiles", "      if(st && st.ok!==false && (st.size!=null || st.exists)) return 0;",
         "      if(false) return 0;"),
    ])
    check("the tile's word for a console's job", page, html, BUSY_WORD, lambda o: judge_busy_word(o, en), [
        ("phbTileLine", 'String(job.state||"")==="downloading"?"phb_busy_on":"phb_busy_install_on"', '"phb_busy_on"'),
    ])


# A CONSOLE'S CODE IS NEVER A TOAST (3.99.5 item 8): every console-lane sentence a restart worker, a
# restart step or an apply answer hands over goes through phbSaid, so "did-not-come-back" is never
# shown as words - the page's own sentence is - while a real sentence is kept as it came.
SAID = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok";
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false; PHB.cat={items:[]};
var SENT="It is not in Payload Manager's list, so it was not restarted - start it from its tile";
function smp(){ return {id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",
  title:"ShadowMountPlus",on_update:"restart",game_guard:true,live:true,here:true,_k:"smp|x",
  con:{api:2,answered:true,held:true,running:true,version:"1",version_from:"running",
       pending:{sha:"d".repeat(64),v:"",why:"restart"}}}; }
var MODE="";
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/restarted")===0)
    return {ok:true,state:"failed",why:"did-not-come-back",msg:MODE==="said"?SENT:"did-not-come-back"};
  if(p.indexOf("/api/payloads/apply")===0){
    if(MODE==="applyfail") return {ok:true,restart:"failed",why:"did-not-come-back",message:"did-not-come-back",steps:[]};
    if(MODE==="applyerr") return {ok:false,error:"game-running"};
    return {ok:true,restart:"started",rid:3,steps:[]};
  }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.direct=[phbSaid("did-not-come-back","F"),phbSaid("  It did not come back  ","F"),phbSaid("","F"),
            phbSaid(null),phbSaid("Game-running","F"),phbSaid("busy",""),phbSaid("\u00a0game-running\u00a0","F")];
async function press(mode){ MODE=mode; TOASTS=[]; await phbRestartPress(smp(),null); await advance(1000);
  return TOASTS.map(function(x){ return x[0]; }); }
OUT.pressCode=await press("code"); OUT.pressSaid=await press("said");
OUT.pressApply=await press("applyfail"); OUT.pressErr=await press("applyerr");
MODE="code";
OUT.endWatch=(await phbConsolePayloadEnd(smp(),{job:{restart:"started",rid:3,outcome:"staged",steps:[]}},"",true)).message;
OUT.endStep=(await phbConsolePayloadEnd(smp(),{job:{restart:"failed",outcome:"staged",
  steps:[{k:"restart",state:"error",msg:"did-not-come-back"}]}},"",true)).message;
OUT.endStepSaid=(await phbConsolePayloadEnd(smp(),{job:{restart:"failed",outcome:"staged",
  steps:[{k:"restart",state:"error",msg:SENT}]}},"",true)).message;
OUT.endMsg=(await phbConsolePayloadEnd(smp(),{job:{},message:"busy"},"",false)).message;
PHB.conRaw={state:{have:[{n:"shadowmountplus.elf",ns:"d".repeat(64)}]}};
var REL={tag:"1.7beta7"};
async function cur(mode){ MODE=mode; return (await phbConsoleCurrent(smp(),"",null,REL,"d".repeat(64),"shadowmountplus.elf")).message; }
OUT.curWatch=await cur("code"); OUT.curSaid=await cur("said"); OUT.curApply=await cur("applyfail");
OUT.say=tsub("q_out_current",{console:"PS5"}); OUT.nx=phbPendingNext("restart");
"""


def judge_said(o, en):
    code = "did-not-come-back"
    rf = en["phb_restart_failed"]
    d = o.get("direct") or []
    say = o.get("say") or ""

    def clean(xs):
        return all(code not in str(x) for x in xs)
    return [
        (d == ["F", "It did not come back", "F", "", "Game-running", "", "F"],
         "phbSaid keeps a sentence, trimmed, and gives the fallback for nothing or a reason's code", d),
        (rf in (o.get("pressCode") or []) and clean(o.get("pressCode") or []),
         "a Restart whose worker answered only a code says the page's sentence", o.get("pressCode")),
        (any(x.startswith("It is not in Payload Manager's list") for x in o.get("pressSaid") or []),
         "...and the console's own sentence when it sent one", o.get("pressSaid")),
        (rf in (o.get("pressApply") or []) and clean(o.get("pressApply") or []),
         "...an apply that failed with only a code says it too", o.get("pressApply")),
        (rf in (o.get("pressErr") or []) and all("game-running" not in x for x in o.get("pressErr") or []),
         "...and so does an apply refused with only a code", o.get("pressErr")),
        (str(o.get("endWatch") or "").endswith(" - " + rf) and clean([o.get("endWatch")]),
         "the console's own download: a restart worker's code is not said", o.get("endWatch")),
        (str(o.get("endStep") or "").endswith(" - " + rf) and clean([o.get("endStep")]),
         "...nor a restart step's code", o.get("endStep")),
        (str(o.get("endStepSaid") or "").endswith(" - It is not in Payload Manager's list, so it was not "
                                                  "restarted - start it from its tile"),
         "...while a restart step's sentence is", o.get("endStepSaid")),
        (o.get("endMsg") == en["phb_get_done"], "...and a download answer's code is not either", o.get("endMsg")),
        (o.get("curWatch") == say + " - " + rf, "a payload already current: a worker's code is not said",
         o.get("curWatch")),
        (str(o.get("curSaid") or "").startswith(say + " - It is not in Payload Manager's list"),
         "...its sentence is", o.get("curSaid")),
        (o.get("curApply") == say + ((" - " + o.get("nx")) if o.get("nx") else "") and clean([o.get("curApply")]),
         "...and an apply's code leaves what is left to do instead", o.get("curApply")),
    ]


def check_errtext(page, html):
    """errText, run: a refusal that carries a sentence is said by the sentence (the PS4's place
    refusal, `wrong_console`), and a file that is not the project is said by the item's name (F3)."""
    def run(pg):
        js = ("var EN=" + json.dumps(pg.en()) + ";\n"
              "function t(k){ return (k in EN)?EN[k]:k; }\n"
              "function tsub(k,v){ var s=t(k),p; for(p in v){ s=s.split('{'+p+'}').join(String(v[p])); } return s; }\n"
              + pg.var("ERR_KEY") + "\n" + pg.var("ERR_CODE_KEY") + "\n" + pg.fn("errText") + "\n"
              "console.log(JSON.stringify({wc:errText({ok:false,error:'wrong_console',detail:'That is the PS5 build.'},'f'),"
              "bn:errText({ok:false,error:'bad_name'},'f'),"
              "np:errText({error_code:'not-the-project',title:'PS5 Linux loader',message:'That download is not it.'},'f'),"
              "np0:errText({error_code:'not-the-project',message:'That download is not it.'},'f')}));\n")
        return run_js(js)
    o = run(page)
    en = page.en()
    good = [
        (o.get("wc") == "That is the PS5 build.", "a refusal's own sentence is said, not its code", o),
        (o.get("bn") == "Bad name", "...and a bare code still reads as words", o),
        (o.get("np") == en["msg_err_not_the_project"].replace("{title}", "PS5 Linux loader"),
         "a file that is not the project says which item (F3)", o),
        (o.get("np0") == "That download is not it.", "...and with no name, the server's own sentence", o),
    ]
    for g, w, y in good:
        ok(g, "errText: %s" % w, y)
    bad = perturb(html, page, "errText", "?r.detail:(r.error||r.detail))||null;", "?(r.error||r.detail):(r.error||r.detail))||null;")
    if bad is not None:
        o2 = run(bad)
        ok(o2.get("wc") != "That is the PS5 build.", "errText: the case notices the sentence being dropped", o2)


# THE CON BLOCK ON ITS EDGE CASES, against payloads.console_facts itself: a PS4 that reports one of
# GoldHEN's own ports answering (never proof of a payload of ours), a same_size project's package
# found only by its length (never this title's) and an ordinary one that is, a console's own
# download job shown for 15 minutes after it ends and then no more, a copy listed under a root with
# a trailing slash, and a second copy of a folder app whose bytes are the same (said, never
# "differing"). They are tools/fixtures/console_facts_cases.json's own rows, read here by id: this
# file used to build copies of them, and the same cases then ran twice. Each one's `expect` is what
# the page must give, and payloads.console_facts must give the page's whole block.
FACTS_EXTRA_IDS = ("ps4-ftpsrv-goldhen-port-answering", "xcloud4-same-size-not-kept-by-length",
                   "xcloud4-kept-by-length-not-same-size",
                   "ps5sx2-job-done-shown-two-roots-same-bytes", "ps5sx2-job-done-aged-out")
_NOW_RX = re.compile(r"^@now-(\d+)$")


def _resolve_now(o, now):
    """An "@now-<n>" in a table answer is this run's clock minus n seconds (the table's reading)."""
    if isinstance(o, dict):
        return dict((k, _resolve_now(v, now)) for k, v in o.items())
    if isinstance(o, list):
        return [_resolve_now(v, now) for v in o]
    m = _NOW_RX.match(o) if isinstance(o, str) else None
    return int(now) - int(m.group(1)) if m else o


def facts_extra_in():
    import time
    now = int(time.time())
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "console_facts_cases.json"),
                            encoding="utf-8"))
    by = dict((c.get("id"), c) for c in doc.get("cases") or [])
    out = []
    for cid in FACTS_EXTRA_IDS:
        c = by.get(cid)
        ok(c is not None and c.get("answered", True) is not False and c.get("answer"),
           "the shared table still has %s, answered" % cid)
        if c is None or not c.get("answer"):
            continue
        out.append({"id": cid, "it": c["it"], "answer": _resolve_now(c["answer"], now),
                    "apps": c.get("apps") or [], "pc_busy": bool(c.get("pc_busy")),
                    "want": c.get("expect") or {}})
    return out, now


FACTS_EXTRA = r"""
NOW=%(now)d*1000;
var IN=%(cases)s;
OUT.cons=IN.map(function(c){ return phbConsoleFacts(c.it,c.answer,c.apps||[],!!c.pc_busy); });
"""


def judge_facts_extra(o, cases):
    try:
        os.environ.setdefault("PMS_CONFIG", os.path.join(tempfile.mkdtemp(prefix="pms-lanes-cfg-"),
                                                         "config.json"))
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "companion"))
        import payloads as PY  # noqa: E402
    except Exception as e:  # noqa: BLE001
        return [(False, "companion/payloads.py imports, so the two con blocks can be compared", e)]
    skip = ("pc_ahead", "pc_behind", "answered", "age_s", "console")
    out = [(len(cases) == len(FACTS_EXTRA_IDS), "every edge case of the shared table is run",
            [c["id"] for c in cases])]
    got = o.get("cons") or []
    for i, c in enumerate(cases):
        g = got[i] if i < len(got) else {}
        py = json.loads(json.dumps(PY.console_facts(c["it"], PY.parse_console_doc(c["answer"]),
                                                    c["apps"], pc_busy=c["pc_busy"])))
        a = dict((k, v) for k, v in py.items() if k not in skip)
        b = dict((k, v) for k, v in (g or {}).items() if k not in skip)
        out.append((a == b, "%s: the page and payloads.console_facts agree" % c["id"],
                    sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))))
        for k, v in c["want"].items():
            out.append(((g or {}).get(k) == v, "%s: %s is %r" % (c["id"], k, v), (g or {}).get(k)))
    return out


def narrow_css_faults(text):
    """What is wrong with the rules that keep a tile and a drawer row inside a phone's width."""
    faults = []
    m = re.search(r"@media \(max-width:620px\)\{\s*#phb \.phbgrid\{grid-template-columns:([^}]*)\}", text)
    col = m.group(1).strip() if m else ""
    # A bare 1fr is at least as wide as the widest unwrapped line in it: 738px in a 354px panel.
    if not col.startswith("minmax(0,"):
        faults.append("the phone's tile column is %r, not minmax(0,...)" % (col or "missing"))
    # The name on a line of its own, so the button sits in the same place on every row.
    if "html.pmob .phbups .ur .nm{flex:1 1 100%}" not in text:
        faults.append("a phone drawer row's name does not take a line of its own")
    return faults


def title_attr_count(text):
    """ready_check's guard, read the same way: the page carries no title=" at all, because the PS5's
    browser never shows a native tooltip (the hover tip is data-tip). A URL key written as
    "&title=" counts too - the guard cannot tell the two apart, and it turned ready_check red."""
    return text.count('title="')


def check_no_title_attr(html):
    ok(title_attr_count(html) == 0, "the page carries no title=\" (ready_check's tooltip guard)",
       title_attr_count(html))
    back = html.replace("'&title='+encodeURIComponent(", '"&title="+encodeURIComponent(', 1)
    ok(back != html and title_attr_count(back) > 0, "...and a console-lane fetch written with \"&title=\" is caught")


def check_narrow_css(html):
    f = narrow_css_faults(html)
    ok(not f, "a narrow panel's tiles and drawer rows stay inside its width", f)
    # The check can fail: the 3.99.4 column, and the row rule taken out.
    old = html.replace("#phb .phbgrid{grid-template-columns:minmax(0,1fr)}", "#phb .phbgrid{grid-template-columns:1fr}")
    ok(old != html and narrow_css_faults(old), "a bare 1fr phone column is caught")
    gone = html.replace("html.pmob .phbups .ur .nm{flex:1 1 100%}\n", "")
    ok(gone != html and narrow_css_faults(gone), "a phone drawer row without its own name line is caught")


def wave3(page, html, en):
    _fx, _now = facts_extra_in()
    check("the con block on the shared table's edge cases", page, html,
          FACTS_EXTRA % {"now": _now, "cases": json.dumps(_fx)}, lambda o: judge_facts_extra(o, _fx), [
        ("phbConsoleFacts", "pok=port>0 && port!==9090 && PHB_GOLDHEN_PORTS.indexOf(port)<0;", "pok=port>0;"),
        ("phbConsoleFacts", "if(!k && sz && !it.same_size) for(", "if(!k && sz) for("),
        ("phbConsoleFacts", 'root:S(e.root).replace(/\\/+$/,"")});', 'root:S(e.root)});'),
        ("phbConsoleFacts", "      if(!other && others.length) other=others[0];\n", ""),
        ("phbConsoleFacts", "Date.now()/1000-jb2.ended>=900", "Date.now()/1000-jb2.ended>=9e12"),
    ])
    check("Update and Get more deliver", page, html, C1_BODIES, judge_c1_bodies, [
        # (4.0.3: the console is fixed at the press - `pc0`, Update all's own when it walks its rows)
        ("phbUpOne", "var body={id:u.id,platform:u.platform,async:1,deliver:1,console:pc0,",
         "var body={id:u.id,platform:u.platform,async:1,"),
        ("phbGetOne", "var body={id:parts[0],platform:parts[1],force:!!force,async:1,deliver:1,console:phbPressConsole()};",
         "var body={id:parts[0],platform:parts[1],force:!!force,async:1};"),
        ("phbGetOne", "if(armed){ delete PHB.hold[hk]; if(!extra) force=true; }", "if(armed){ delete PHB.hold[hk]; }"),
        ("phbGetOne", "var conLacks=!!(it && it.con && (it.con.answered===false || it.con.held!==true));",
         "var conLacks=false;"),
        ("phbGetOne", "var conLacks=!!(it && it.con && (it.con.answered===false || it.con.held!==true));",
         "var conLacks=!!(it && it.con && it.con.answered!==false && it.con.held===false);"),
    ])
    # REWRITTEN 4.0.0: CONTRACT D1 - the case pinned the arm; it pins the press that never asks.
    check("an Update press never asks twice", page, html, UPD_NO_ASK, lambda o: judge_upd_no_ask(o, en), [
        ("phbUpOne", '              confirm:1,from:"updates"};', "              };"),
        ("phbUpOne", "    if(r && r.needs_confirm){ phbUpRefused(hk,r,u); return false; }\n",
         "    if(r && r.needs_confirm){ phbArmRow(hk,r,null); return false; }\n"),
        ("phbUpRefused", '.replace(/\\s*Press again\\b[^.]*\\.?\\s*$/,"")', ""),
        ("phbUpOne", ".then(function(res){ return phbAskAgain(base,r.job_id,res); });", ";"),
        ("phbAnyBusy", "!h[k].arm && !h[k].said) return true;", "!h[k].arm) return true;"),
        ("phbHoldSweep", "if(PHB.hold[k].arm || PHB.hold[k].said) quiet++; else hit++;",
         "if(PHB.hold[k].arm) quiet++; else hit++;"),
    ])
    check("a tile asked about a downgrade", page, html, TILE_DOWN, lambda o: judge_tile_down(o, en), [
        ("phbDo", "PHB.armDown=r.downgrade?arm:null;", "PHB.armDown=null;"),
        ("phbAct", "downgrade:(extra&&extra.downgrade)?1:0},extra))},", "downgrade:0},extra))},"),
    ])
    check("the Restart press", page, html, RESTART_CASE, lambda o: judge_restart_case(o, en), [
        ("phbRestartOffered", '  if(x.action==="restart") return true;\n', "  return true;\n"),
        ("phbRestartCall", '"&stage=0&restart=1&explicit=1"', '"&stage=0&restart=1"'),
        ("phbRestartWatch", '        if(st==="done"||st==="failed") return done(r);\n', ""),
        ("phbRestartCall", "phbPressConsole():cid,confirm:1}", "phbPressConsole():cid,confirm:1,from:\"tile\"}"),
    ])
    check("Run on a console's own page", page, html, CON_RUN, lambda o: judge_con_run(o, en), [
        ("phbHasRow", 'phbWorks(it) : it', 'true : it'),
        ("phbConsoleRun", "  if(c0 && c0.running===true && Number(c0.api)>=2", "  if(false"),
        ("phbConsoleRun", "!HELD[r.why])", "true)"),
        ("phbConsoleRun", "(r && !r.ok && r.why && ", "(r && !r.ok && "),
        ("phbConsoleRun", 'load("&again=1"):r;', "load(\"\"):r;"),
        ("phbConsoleRun", '&& String(it.platform||"").toUpperCase()!=="PS4")', ")"),
        ("phbConsoleRun", "  if(first.length) return", "  if(false) return"),
        ("phbConsoleRun", "r.started_first=x.names;", ";"),
        ("phbRunsSaid", 'k="phb_run_game"', ""),
        ("phbRunsSaid", 'k="phb_run_stays"', ""),
        ("phbRunFirst", '(r && (r.message || r.detail || r.error || r.why))?phbRefused(x,r,o.items):""', '""'),
        ("phbRunFirst", '(r && (r.message || r.detail || r.error || r.why))?', "r?"),
        ("phbRunsSaid", 'k="phb_run_ps4"', ""),
        ("phbRunsSaid", 'k="phb_run_panel"', ""),
        ("phbRequires", "(a instanceof Array)?a:[]", "[]"),
        ("phbRequires", "(g instanceof Array)?g:[]", "[]"),
        ("phbFirstOf", "!!x && !phbWorks(x)", "!!x"),
        ("phbRunFirst", "        if(!up) return fail(x);\n", ""),
        ("phbRunFirst", '===\"once-per-boot\") return next();', '===\"x\") return next();'),
        ("phbActSaid", "  if(r.started_first instanceof Array && r.started_first.length", "  if(false"),
    ])
    check("the console lane's fetch", page, html, CON_FETCH, lambda o: judge_con_fetch(o, en), [
        ("phbConsoleGet", "'&title='+encodeURIComponent(String(it.title||it.id||\"\"))+", ""),
        ("phbConsoleGet", '((isPayload && !rep)?("&apply=1&restart="+(wantRestart?1:0)):"")+',
         '((isPayload && !rep)?"&apply=1&restart=0":"")+'),
        ("phbConsolePayloadEnd", 'if(jj.restart==="started" && jj.rid){', "if(false){"),
    ])
    check("a console's code is never a toast", page, html, SAID, lambda o: judge_said(o, en), [
        ("phbSaid", "(!s || /^[a-z0-9]+(-[a-z0-9]+)*$/.test(s))", "(!s)"),
        ("phbRestartCall", 'message:phbSaid(w.msg,t("phb_restart_failed"))',
         'message:String(w.msg||"")||t("phb_restart_failed")'),
        ("phbRestartCall", 'message:phbSaid(r.message,t("phb_restart_failed"))',
         'message:String(r.message||"")||t("phb_restart_failed")'),
        ("phbRestartCall", 'message:phbSaid(errText(r,t("phb_restart_failed")),t("phb_restart_failed"))',
         'message:errText(r,t("phb_restart_failed"))'),
        ("phbConsolePayloadEnd", '" - "+phbSaid(w.msg,t("phb_restart_failed"))',
         '" - "+(String(w.msg||"")||t("phb_restart_failed"))'),
        ("phbConsolePayloadEnd", "rm=phbSaid(x.msg,rm);", "rm=String(x.msg||rm);"),
        ("phbConsolePayloadEnd", 'message:phbSaid(res.message,t("phb_get_done"))+',
         'message:(String(res.message||"")||t("phb_get_done"))+'),
        ("phbConsoleCurrent", '" - "+phbSaid(x.msg,t("phb_restart_failed"))',
         '" - "+(String(x.msg||"")||t("phb_restart_failed"))'),
        ("phbConsoleCurrent", 'phbSaid(r.message,""):""', 'String(r.message||""):""'),
    ])
    check("a payload already current on the console", page, html, CON_CURRENT,
          lambda o: judge_con_current(o, en), [
        ("phbConsoleGet", "      return phbConsoleCurrent(it,b,s,rel,dg,landas);\n", "      ;\n"),
        ("phbConsoleCurrent", "  var rec=(ns!==dg && rel.tag)", "  var rec=(false)"),
    ])
    check("what a folder app needs around it", page, html, CON_AROUND, lambda o: judge_con_around(o, en), [
        ("phbConsoleHelpers", 'if(!pmf) pmf=x.stem?(String(x.stem)+".elf"):String(a.name||"");',
         'if(!pmf) pmf=String(a.name||"");'),
        ("phbConsoleHelpers", "if(es===stem && e.primary===true && e.f) pmf=String(e.f);", ""),
        ("phbConsoleHelpers", "'&title='+encodeURIComponent(String(it.title||it.id||\"\"))+", ""),
        ("phbConsoleLines", '        var body=cur; if(body && body.charAt(body.length-1)!=="\\n") body+="\\n";\n',
         "        var body=cur;\n"),
        ("phbConsoleAround", '      if(api2) phbConsoleStep(base,jobId,"helpers",', '      if(false) phbConsoleStep(base,jobId,"helpers",'),
        # CONTRACT 0.7: the Vita3K and PS5SX2 catalogue notes say installing does these steps, so
        # phbConsoleAround stays - with its lines step, and called after a folder app's unpack
        ("phbConsoleAround", '      if(api2) phbConsoleStep(base,jobId,"lines",l.failed?"error":"done",l.said.join(" "));\n', ""),
        ("phbConsoleGet", "          return phbConsoleAround(it,rel,b,s,r.job_id).then(function(more){",
         '          return Promise.resolve("").then(function(more){'),
    ])
    check("an install recorded only on proof", page, html, PROOF, lambda o: judge_proof(o, en), [
        ("phbInstallLocal", "watch=Number(s.api)>=2 && !!tid;", "watch=!!tid;"),
        ("phbProofWatch", "(!pre || Number(pre.s)!==Number(e.s) || Number(pre.m)!==Number(e.m))", "true"),
        ("phbProofWatch", 'if(row && (row.state==="error" || row.state==="canceled")){', "if(false){"),
        ("phbProofWatch", 'if(plat==="PS4" || (!tag && !sha)){', "if(!tag && !sha){"),
        ("phbProofWatch", "if(fresh || !preT || !phbVerSame(preT.v,tag) || (Number(x.m)||0)!==preT.m) noted=true;",
         "noted=true;"),
        ("phbProofWatch", 'phbConsoleStep(base,jobId,"install","skipped",', 'phbConsoleStep(base,jobId,"install","queued",'),
        ("phbProofPre", "if(e && String(e.t||\"\").toUpperCase()===tid) tk={v:String(e.v||\"\"),m:Number(e.m)||0};", ""),
    ])
    check("a PS4 archive that carries a package", page, html, PS4_ARCHIVE, judge_ps4_archive, [
        ("phbConsoleGet", 'if(plat==="PS4" && /\\.pkg$/i.test(jp)){', "if(false){"),
        ("phbConsoleGet", '(plat==="PS4"?dest:"")', '""'),
    ])
    check("placed files on the console's lane", page, html, PLACED, judge_placed, [
        ("phbGetList", '    if(PHB.onConsole && (i.place || String(i.shape||"")==="file")) return false;\n', ""),
    ])
    check("the tile line and the footer", page, html, TILE_NOTE, lambda o: judge_tile_note(o, en), [
        ("phbPaintTile", ':esc(L.word)+(L.ver?(" · "+esc(L.ver)):"")+(L.build?',
         ':esc(L.word)+(it.version?(" · "+esc(it.version)):"")+(L.build?'),
        ("phbPaintTile", "  if(L.sub) tip.unshift(L.sub);\n", ""),
        ("phbPaint", '    else if(PHB.onConsole) nt=tsub("phb_facts_alone",{console:cn});\n', '    else if(false) nt="";\n'),
        # (4.0.3) a line a copy again, and the PC's name after them
        ("phbPaintTile", '  if(prov.length) tip.push(prov.join(" \\u00b7 "));\n', "  tip=tip.concat(prov);\n"),
        ("phbTileLine", '  out.mixed=vs.some(', '  if(PHB.pcName) out.tip.push(tsub("phb_tip_via",{pc:PHB.pcName}));\n  out.mixed=vs.some('),
    ])
    check_errtext(page, html)
    check_narrow_css(html)
    check_no_title_attr(html)
    pass2(page, html, en)


# =================================================================================================
# 4.0.0 (CONTRACT D1 page half, D2 page twins): one press finishes an update, and a slot two
# catalogue projects share (kstuff-lite and Kstuff-NG are both kstuff.elf) is never crossed by one.
# =================================================================================================
# A ROW WHOSE RELEASE ALREADY WAITS ON THE CONSOLE (D1): a class that may be restarted keeps its Update
# button and the one press restarts it - on a PC through /api/payloads/restart, confirmed, on the
# console's lane through its apply, marked; Update all walks it; a class that never restarts (a HEN
# in the autoload) prints when its new copy starts and is never walked.
PENDING = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5"; PHB.upsFor="ps5"; PHB.checking=false; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
function con(x){ var c={api:2,answered:true,held:true,running:true,version:"1.7beta6-fix2",version_from:"running"};
  for(var k in x) c[k]=x[k]; return c; }
var SMP={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",title:"ShadowMountPlus",
         on_update:"restart",game_guard:true,live:true,here:true,_k:"smp|x",
         con:con({pending:{sha:"a",v:"1.7beta7",why:"restart"}})};
var HEN={id:"onionhen",kind:"payload",platform:"PS5",file:"OnionHEN.elf",title:"OnionHEN",layer:"jailbreak",
         live:true,here:true,_k:"hen|x",con:con({autoload:true,pending:{sha:"b",v:"v0.9.1",why:"next-boot"}})};
var FTP={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",title:"ftpsrv",live:true,here:true,_k:"ftp|x",
         con:con({})};
function row(it,why){ var r={id:it.id,platform:"PS5",title:it.title,have:"1",tag:"2",newer:true};
  if(why){ r.pending_release=true; r.pending={why:why,v:"2"}; } return r; }
var RS=row(SMP,"restart"), RG=row(SMP,"game-running"), RH=row(HEN,"next-boot"), RF=row(FTP,"");
PHB.items=[SMP,HEN,FTP];
OUT.say={rs:phbUpRowSay(RS,SMP), rg:phbUpRowSay(RG,SMP), rh:phbUpRowSay(RH,HEN), rf:phbUpRowSay(RF,FTP)};
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
PHB.ups=[RS,RH]; phbUpsPaint();
var H=DOM["#phbUps"].__html;
OUT.html={smpUpdate:H.indexOf('data-go="shadowmountplus|PS5"')>=0, smpRst:H.indexOf('data-rst="shadowmountplus|PS5"')>=0,
          henUpdate:H.indexOf('data-go="onionhen|PS5"')>=0, henBoot:H.indexOf(EN.q_next_boot)>=0};
var CALLS=[];
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/restarted")===0) return {ok:true,state:"done"};
  if(p.indexOf("/api/payloads/restart")===0){ CALLS.push({p:"restart",b:JSON.parse(o.body)});
    return {ok:true,message:"ShadowMountPlus was restarted.",outcome:"running"}; }
  if(p.indexOf("/api/payloads/apply")===0){ CALLS.push({p:p,h:(o.headers||{})["X-PMS-Request"]||"",m:o.method||"GET"});
    return {ok:true,restart:"started",rid:7,steps:[]}; }
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads/update")===0){ CALLS.push({p:"update",b:JSON.parse(o.body)}); return {ok:true,message:"Updated"}; }
  return {ok:true,items:[SMP,HEN,FTP],platform:"PS5",console:"ps5",sig:"s",api:2}; };
OUT.one=await phbUpOne(RS); await advance(3000);
OUT.pc=CALLS.slice(); CALLS=[];
/* Update all over the three: the restart-able pending row and the ordinary one, never the HEN */
PHB.items=[SMP,HEN,FTP]; PHB.ups=[RS,RH,RF]; PHB.upsFor="ps5"; PHB.checking=false; PHB.hold={};
DOM["#phbUps"]=new FakeEl("div",""); phbUpsPaint();
var all=DOM["#phbUps"].parts["#phbUpAll"]; OUT.hasAll=!!(all&&all.onclick);
if(all&&all.onclick){ all.onclick(); await advance(20000); }
OUT.chain=CALLS.map(function(c){ return c.p==="restart"?("restart:"+c.b.id):c.p==="update"?("update:"+c.b.id):c.p; });
CALLS=[];
/* the console's own lane: its apply, a marked POST, restarts it on a worker */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.items=[SMP,HEN,FTP];
OUT.con1=await phbUpOne(RS); await advance(5000);
OUT.con=CALLS.slice();
OUT.gets=FETCHES.filter(function(f){ return f.method==="GET"; }).map(function(f){ return f.url; });
"""


def judge_pending(o, en):
    sy = o.get("say") or {}
    rs, rg, rh, rf = sy.get("rs") or {}, sy.get("rg") or {}, sy.get("rh") or {}, sy.get("rf") or {}
    h = o.get("html") or {}
    pc = o.get("pc") or []
    cn = o.get("con") or []
    q = _qs(cn[0]["p"]) if cn else {}
    return [
        (rs.get("button") is True and rs.get("restarts") is True and not rs.get("prints")
         and rs.get("restart_button") is False,
         "a pending row whose class may restart keeps its Update button, which restarts it (D1)", rs),
        (rg.get("button") is False and rg.get("restarts") is False and rg.get("prints") == "q_next_after_game",
         "...one a running game holds back right now says so instead - a press could only be refused", rg),
        (rh.get("button") is False and rh.get("prints") == "q_next_boot" and rh.get("restarts") is False,
         "a pending row whose class never restarts says when its new copy starts, with no button", rh),
        (rf.get("restarts") is False and rf.get("button") is True, "...and an ordinary row is an ordinary row", rf),
        (h.get("smpUpdate") is True and h.get("smpRst") is False and h.get("henUpdate") is False
         and h.get("henBoot") is True,
         "the drawer draws it that way: Update on the first, the next-boot sentence on the second", h),
        (o.get("one") is True and len(pc) == 1 and pc[0].get("p") == "restart"
         and pc[0].get("b") == {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "confirm": 1},
         "one press on a PC: POST /api/payloads/restart {id, platform, console, confirm:1}, nothing else", pc),
        (o.get("hasAll") is True and sorted(o.get("chain") or []) == ["restart:shadowmountplus", "update:ftpsrv"],
         "Update all walks the restart-able pending row and the ordinary one, never the next-boot one",
         o.get("chain")),
        (o.get("con1") is True and len(cn) == 1 and q.get("name") == "shadowmountplus" and q.get("stage") == "0"
         and q.get("restart") == "1" and q.get("explicit") == "1" and cn[0].get("m") == "POST"
         and cn[0].get("h") == "1",
         "on the console's lane: its apply?stage=0&restart=1&explicit=1, a POST marked X-PMS-Request", cn),
        (not [u for u in o.get("gets") or [] if "/api/payloads/apply" in u or
              set(_qs(u)) & {"restart", "explicit", "replace_other", "run", "handover", "defer", "action"}],
         "...and no GET it makes carries a parameter that changes state (R14)", o.get("gets")),
    ]


# THE DRAWER'S RESTART IS ONE PRESS (D1). Drawn now only where the row's Update
# button is not - our own build on a PC, whose explicit Restart is the hand-over the owner presses.
RST_ONE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5"; PHB.upsFor="ps5"; PHB.checking=false; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
var OURS={id:"pkg-mutant-shop",kind:"payload",platform:"PS5",file:"PKG-MUTANT-SHOP.elf",title:"PKG MUTANT SHOP",
          ours:true,live:true,_k:"o|x",con:{api:2,answered:true,held:true,running:true,version:"3.99.5",
          version_from:"shop",pending:{sha:"a",v:"4.0.0",why:"restart"}}};
PHB.items=[OURS];
var R={id:OURS.id,platform:"PS5",title:OURS.title,have:"3.99.5",tag:"v4.0.0",newer:true,pending_release:true,
       pending:{why:"restart",v:"4.0.0"}};
OUT.say=phbUpRowSay(R,OURS);
var BOX=new FakeEl("div",""), RB=null;
function parseBtns(h,cls){ var out=[], re=/<button\b([^>]*)>([^<]*)</g, m;
  while((m=re.exec(h))){ var a=m[1], c=(/class="([^"]*)"/.exec(a)||[])[1]||"";
    if((" "+c+" ").indexOf(" "+cls+" ")<0) continue;
    var e=new FakeEl("button",c), ra=/(data-[\w-]+)="([^"]*)"/g, n;
    while((n=ra.exec(a))) e.setAttribute(n[1],n[2]); e.textContent=m[2]; out.push(e); }
  return out; }
BOX.querySelectorAll=function(sel){ if(sel!==".phbRstBtn") return []; if(!RB) RB=parseBtns(BOX._html,"phbRstBtn"); return RB; };
DOM["#phbUps"]=BOX; DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
var SENT=[];
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/restart")===0){ SENT.push(JSON.parse(o.body)); return {ok:true,message:"Restarted"}; }
  return {ok:true,items:[OURS],platform:"PS5",console:"ps5",sig:"s",api:2}; };
PHB.ups=[R]; phbUpsPaint();
OUT.btns=(RB||[]).length;
if(RB && RB[0] && RB[0].onclick){ RB[0].onclick(); OUT.txt=RB[0].textContent; OUT.dis=RB[0].disabled; }
await advance(3000);
OUT.sent=SENT;
"""


def judge_rst_one(o, en):
    sy = o.get("say") or {}
    sent = o.get("sent") or []
    return [
        (sy.get("button") is False and sy.get("restart_button") is True and sy.get("restarts") is False,
         "our own build's pending row has no Update button (no hand-over in it) - only the explicit Restart",
         sy),
        (o.get("btns") == 1 and len(sent) == 1 and sent[0].get("confirm") == 1 and sent[0].get("id") == "pkg-mutant-shop"
         and "from" not in sent[0],
         "the drawer's Restart restarts on ONE press (D1)", (o.get("btns"), sent)),
        (o.get("txt") == en["phb_app_restarting"] and o.get("dis") is True,
         "...and says so at once, never 'Press again to restart it'", (o.get("txt"), o.get("dis"))),
    ]


# TWO PROJECTS IN ONE SLOT (D2): the con block, the tile line and the update row, on the console's own
# lane, from a 4.0.0 console that names each copy's project (`from`).
FAMILY = r"""
var LITE={id:"kstuff",kind:"payload",platform:"PS5",file:"kstuff.elf",asset:"kstuff",title:"kstuff",layer:"jailbreak",
          repo:"EchoStretch/kstuff-lite",marker:"Kstuff Lite",version:"1.11"};
var NG={id:"kstuff-ng",kind:"payload",platform:"PS5",asset:"kstuff",title:"Kstuff-NG",layer:"jailbreak",
        repo:"EchoStretch/kstuff-ng",marker:"Welcome To Kstuff NG",offer:true};
var FAM=[{repo:LITE.repo,title:"kstuff"},{repo:NG.repo,title:"Kstuff-NG"}];
var A="a".repeat(64), B="b".repeat(64);
/* null leaves `from` out of a row (an older console), a string is what the console said */
function F(row,v){ if(v!==null) row.from=v; return row; }
function ans(slotFrom,ranFrom,running){ var st={
  have:[F({n:"kstuff.elf",s:1,m:1,sha:A,rv:"1.11",vf:"embedded"},"EchoStretch/kstuff-lite")],
  pm:[F({n:"kstuff",f:"kstuff.elf",slot:"kstuff",layout:2,primary:true,s:2,m:50,sha:B,rv:"v1.00",vf:"known"},slotFrom)],
  live:running?["kstuff.elf"]:[],live_asked:["kstuff"],live_x:running?[{n:"kstuff",pid:87}]:[],autoload:["kstuff"],
  ran:running?[F({n:"kstuff",sha:B,rv:"v1.00",now:true},ranFrom)]:[]};
  return {api:2,console:"c",shop_version:"4.0.0",boot:100,game:"",busy:0,state:st}; }
var NGR="EchoStretch/kstuff-ng";
OUT.liteNg=phbConsoleFacts(LITE,ans(NGR,NGR,true),[],false,FAM);
OUT.liteNgIdle=phbConsoleFacts(LITE,ans(NGR,null,false),[],false,FAM);
OUT.ngNg=phbConsoleFacts(NG,ans(NGR,NGR,true),[],false,FAM);
OUT.liteUnproven=phbConsoleFacts(LITE,ans("",null,false),[],false,FAM);
OUT.liteNotFam=phbConsoleFacts(LITE,ans(NGR,NGR,true),[],false,null);
OUT.liteNoCat=phbConsoleFacts(LITE,ans(NGR,NGR,true),[],false);
OUT.liteNoCatUnproven=phbConsoleFacts(LITE,ans("",null,false),[],false);
OUT.liteOld=phbConsoleFacts(LITE,ans(null,null,true),[],false,FAM);
/* the tiles, with both rows in the panel */
var li=JSON.parse(JSON.stringify(LITE)); li.con=OUT.liteNg; li._k="l|";
var ng=JSON.parse(JSON.stringify(NG)); ng.con=OUT.ngNg; ng._k="n|";
var lu=JSON.parse(JSON.stringify(LITE)); lu.con=OUT.liteUnproven; lu._k="u|";
PHB.items=[li,ng]; PHB.platform="PS5";
OUT.tileLite=phbTileLine(li); OUT.tileNg=phbTileLine(ng); OUT.tileUnproven=phbTileLine(lu);
/* the update rows: no Update for another project's slot, an ordinary one for the project that is there */
var rels={}; rels[LITE.repo]={tag:"1.12",assets:[{name:"kstuff.elf",url:"u",size:9,digest:"sha256:"+"c".repeat(64)}]};
rels[NG.repo]={tag:"v1.02",assets:[{name:"kstuff.elf",url:"u",size:9,digest:"sha256:"+"d".repeat(64)}]};
OUT.rowLite=phbRowsFor([li],rels)[0]; OUT.rowNg=phbRowsFor([ng],rels)[0]; OUT.rowUnproven=phbRowsFor([lu],rels)[0];
OUT.bLite=phbUpsBuckets([OUT.rowLite],"PS5"); OUT.bNg=phbUpsBuckets([OUT.rowNg],"PS5");
PHB.upsFor=""; PHB.console=""; PHB.checking=false; PHB.onConsole=true;
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
PHB.ups=[OUT.rowLite,OUT.rowUnproven]; phbUpsPaint(); OUT.drawer=DOM["#phbUps"].__html;
/* the console lane's load reads the family off the catalogue it has in hand */
API=""; PHB.base=""; state.onConsole=true; PROFILE.platform="PS5"; PHB.items=[]; PHB.sig="";
PHB.cat={items:[LITE,NG],curated:{payloads:{
  kstuff:{title:"kstuff",platform:"PS5",repo:LITE.repo,asset:"kstuff",layer:"jailbreak",marker:"Kstuff Lite"},
  "kstuff-ng":{title:"Kstuff-NG",platform:"PS5",repo:NG.repo,asset:"kstuff",layer:"jailbreak",marker:"Welcome To Kstuff NG"},
  ftpsrv:{title:"ftpsrv",repo:"drakmor/ftpsrv",asset:"ftpsrv"}}}};
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads")===0){ var a=ans(NGR,NGR,true); a.ok=true; a.items=null; a.sig="s1"; return a; }
  return {ok:true}; };
await phbLoad(false); await settle();
OUT.loaded=PHB.items.map(function(x){ return {id:x.id, op:(x.con&&x.con.other_project)||null}; });
"""


def judge_family(o, en):
    ng_op = {"from": "EchoStretch/kstuff-ng", "title": "Kstuff-NG"}
    ln, li_, nn = o.get("liteNg") or {}, o.get("liteNgIdle") or {}, o.get("ngNg") or {}
    lu, nf = o.get("liteUnproven") or {}, o.get("liteNotFam") or {}
    rl, rn, ru = o.get("rowLite") or {}, o.get("rowNg") or {}, o.get("rowUnproven") or {}
    dr = o.get("drawer") or ""
    other_said = en["phb_upd_other_project"].replace("{other}", "Kstuff-NG").replace("{stem}", "kstuff") \
        .replace("{name}", "kstuff")
    unproven_said = en["phb_upd_slot_unproven"].replace("{stem}", "kstuff")
    loaded = dict((x.get("id"), x.get("op")) for x in o.get("loaded") or [])
    return [
        (ln.get("other_project") == ng_op and ln.get("running") is False and ln.get("run_version") == ""
         and ln.get("version") == "" and ln.get("pending") is None,
         "kstuff-lite's block: Kstuff-NG in its slot and running is another project - not its version, "
         "not running it (D2)", ln),
        (li_.get("other_project") == ng_op,
         "...the slot alone says so too, with nothing running", li_.get("other_project")),
        (nn.get("other_project") is None and nn.get("running") is True and nn.get("run_version") == "v1.00",
         "Kstuff-NG's own block is its own: running v1.00", nn),
        (lu.get("other_project") == {"from": "", "title": ""} and lu.get("running") is None,
         "a slot copy the console cannot name is unproven, for a stem the catalogue says is shared", lu),
        (nf.get("other_project") is None and (o.get("liteNoCatUnproven") or {}).get("other_project") is None,
         "...never for a stem the catalogue gives one project, and never unproven without the catalogue",
         (nf.get("other_project"), (o.get("liteNoCatUnproven") or {}).get("other_project"))),
        (((o.get("liteNoCat") or {}).get("other_project") or {}).get("from") == "EchoStretch/kstuff-ng",
         "with no catalogue to ask, the console's own word that the copy is another project's is believed",
         (o.get("liteNoCat") or {}).get("other_project")),
        # REWRITTEN 4.0.0: "a console that names no project claims nothing" left both kstuff tiles running one copy.
        ((o.get("liteOld") or {}).get("other_project") == {"from": "", "title": ""},
         "a console that names no project at all leaves a shared slot unproven", (o.get("liteOld") or {}).get("other_project")),
        ((o.get("tileLite") or {}).get("sub") == en["phb_other_project"].replace("{other}", "Kstuff-NG"),
         "kstuff-lite's tile: 'Kstuff-NG runs in this slot'", (o.get("tileLite") or {}).get("sub")),
        ((o.get("tileNg") or {}).get("sub") == en["phb_kstuff_runs"].replace("{name}", "Kstuff-NG")
         .replace("{ver}", "v1.00"),
         "the kstuff tile names the project that runs: 'Kstuff-NG v1.00 is running'", (o.get("tileNg") or {}).get("sub")),
        ((o.get("tileUnproven") or {}).get("sub") == unproven_said,
         "...and a copy nobody can name is said to be one", (o.get("tileUnproven") or {}).get("sub")),
        (rl.get("newer") is False and rl.get("why") == "other-project" and rl.get("other_project") == ng_op
         and rl.get("pending_release") is False,
         "kstuff-lite's update row against Kstuff-NG's slot: nothing offered, the reason other-project", rl),
        (ru.get("newer") is False and ru.get("why") == "slot-unproven", "...and slot-unproven for a copy nobody can name",
         ru),
        (rn.get("newer") is True and (o.get("bNg") or {}).get("rows"),
         "Kstuff-NG's own row is an ordinary update (v1.00 -> v1.02)", rn),
        ("phbTakeBtn" not in dr and 'data-go="kstuff|PS5"' not in dr and other_said in dr and unproven_said in dr,
         "the drawer draws those rows with their sentence and no button in any bucket", dr[-900:]),
        (loaded.get("kstuff") == ng_op and loaded.get("kstuff-ng") is None,
         "the console lane's load hands the con block the family from the catalogue in hand", loaded),
    ]


# A RETIRED PROJECT (4.0.0): kstuff-lite's copy under Kstuff-NG, whose place it took. The tile says what the console runs,
# the drawer's row is an ordinary update that names what it goes over, and a press asks nothing about it.
RETIRED = FAMILY.split("OUT.liteNg=")[0] + r"""
FAM=[{repo:LITE.repo,title:"kstuff-lite",retired:true},{repo:NG.repo,title:"Kstuff-NG"}];
function old(running,ran){ var a=ans(LITE.repo,ran?LITE.repo:null,running); a.state.pm[0].rv="v1.11"; a.state.ran=ran?[{n:"kstuff",sha:B,rv:"v1.11",now:true,from:LITE.repo}]:[];
  a.state.have=[{n:"kstuff.elf",s:9,m:1,sha:"e".repeat(64),rv:"v1.03",vf:"bundle",from:NG.repo}]; return a; }
function item(a){ var n=JSON.parse(JSON.stringify(NG)); n.con=phbConsoleFacts(NG,a,[],false,FAM); n._k="n|"; n.live=n.con.running; n.here=true; return n; }
var run1=item(old(true,true)), idle=item(old(false,false));
PHB.items=[run1]; PHB.platform="PS5"; PHB.onConsole=true; state.onConsole=true;
OUT.tiles=[run1,idle].map(function(x){ var l=phbTileLine(x); return [l.word,l.ver,l.sub]; });
var rels={}; rels[NG.repo]={tag:"v1.03",assets:[{name:"kstuff.elf",url:"u",size:9,digest:"sha256:"+"e".repeat(64)}]};
PHB.upsFor=""; PHB.console=""; PHB.checking=false;
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
PHB.ups=[phbRowsFor([run1],rels)[0]]; phbUpsPaint(); OUT.row=PHB.ups[0]; OUT.badge=DOM["#phbUpN"].textContent;
OUT.drawer=String(DOM["#phbUps"].__html||"").replace(/<[^>]*>/g," ").replace(/\s+/g," "); OUT.go=/data-go="kstuff-ng\|PS5"/.test(DOM["#phbUps"].__html);
/* the presses: an entry outside the layer goes at once, as one with nothing in its slot does */
var DO=[], ANS={ok:true,message:"Sent"};
NET=function(u,o){ var p=pathOf(u); if(p.indexOf("/api/payloads/run")===0){ DO.push(JSON.parse(o.body)); return ANS; }
  return {ok:true,items:PHB.items,platform:"PS5",console:"ps5",sig:"s",api:2}; };
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false;
var pl=item(old(true,true)); pl.layer=""; pl._k="p|"; PHB.items=[pl]; PHB.choice=""; TOASTS.length=0;
phbPress(pl,tile()); await advance(3000);
OUT.press={sent:DO.slice(), choice:PHB.choice, said:TOASTS.map(function(y){ return y[0]; })};
OUT.refused=[{ok:false,error:"once-per-boot",detail:"It is already loaded."},{ok:false,error_code:"once-per-boot",why:"phb_once_per_boot",args:{name:"Kstuff-NG"}}]
  .map(function(r){ return phbRefused(NG,r); });
/* WHOSE IS LOADED: a console's refusal names whose copy it started, "" when it cannot; and this page has facts of its own */
function bare(sl,auto){ var a=ans(LITE.repo,null,true); a.state.ran=[]; a.state.pm=sl?[a.state.pm[0]]:[]; a.state.autoload=auto?["kstuff"]:[];
  if(sl){ a.state.pm[0].rv=(sl===LITE.repo)?"v1.11":"v1.03"; a.state.pm[0].from=sl; }
  a.state.have=[{n:"kstuff.elf",s:9,m:1,sha:"e".repeat(64),rv:"v1.03",vf:"bundle",from:NG.repo}]; return a; }
function w409(o){ var r={ok:false,error:"once-per-boot",detail:"One is already loaded in this boot."}; if(o!==undefined) r.other=o; return r; }
function swapped(){ var a=bare(NG.repo,true); a.state.pm[0].m=a.boot+500; a.state.ran=[{n:"kstuff",sha:B,rv:"v1.11",now:true,from:LITE.repo}]; return a; }
var other=item(bare("",false)), mineRuns=item(bare(NG.repo,true)), liteRuns=item(bare(LITE.repo,true)), sw=item(swapped());
OUT.whose=[[other,""],[other,LITE.repo],[other,NG.repo.toUpperCase()],[mineRuns,""],[liteRuns,""],[liteRuns,LITE.repo],[sw,LITE.repo],[sw,""],[liteRuns,undefined]]
  .map(function(x){ return phbRefused(x[0],w409(x[1])); });
OUT.whoseFacts=[other.con.running,mineRuns.con.running,(liteRuns.con.other_runs||{}).from];
OUT.whosePc=phbRefused(liteRuns,{ok:false,error_code:"once-per-boot",why:"phb_once_per_boot",args:{name:"Kstuff-NG"},message:"x"});
OUT.repo=[phbRepoTitle(LITE.repo),phbRepoTitle(NG.repo),phbRepoTitle("")];
"""


def judge_retired(o, en):
    t, row, pr = o.get("tiles") or [[], []], o.get("row") or {}, o.get("press") or {}
    once = en["phb_once_per_boot"].replace("{name}", "Kstuff-NG")
    return [
        (t[0] == [en["phb_stopped"], "", "kstuff-lite v1.11 is running"] and t[1] == [en["phb_stopped"], "", "kstuff-lite v1.11 starts at the next boot"],
         "Kstuff-NG's tile over kstuff-lite's copy: what runs, or what starts at the next boot - and never a version of its own", t),
        (row.get("newer") is True and row.get("why") == "" and row.get("have_from") == "replaces" and o.get("badge") == "1" and o.get("go") is True
         and "Kstuff-NG kstuff-lite v1.11 \u2192 v1.03" in (o.get("drawer") or ""),
         "its Updates row is counted, has its Update button and names what it goes over", (row, o.get("badge"), o.get("drawer"))),
        (len(pr.get("sent") or []) == 1 and not (pr["sent"][0].get("replace_other")) and pr.get("choice") == "",
         "a press of it asks nothing about the slot and sends no replace_other: the PC knows whose place it takes", pr),
        (o.get("refused") == [once, once], "a kstuff that is loaded already is said as that, from the console's code and from the PC's key", o.get("refused")),
        (o.get("whoseFacts") == [None, True, "EchoStretch/kstuff-lite"] and o.get("whose") == [
            "A build this app cannot name runs in this slot", "kstuff-lite runs in this slot", once, once, "kstuff-lite v1.11 is running",
            "kstuff-lite v1.11 is running", "kstuff-lite v1.11 is running - Kstuff-NG v1.03 starts at the next boot",
            "kstuff-lite v1.11 is running - Kstuff-NG v1.03 starts at the next boot", "kstuff-lite v1.11 is running"] and o.get("whosePc") == once,
         "whose kstuff is loaded is said as it is: 'already loaded' of this one alone, by the console's word, else by what this page knows",
         (o.get("whoseFacts"), o.get("whose"), o.get("whosePc"))),
        (o.get("repo") == ["kstuff-lite", "Kstuff-NG", ""], "a project no row lists is called by its repository's name", o.get("repo")),
    ]


# ...AND THE SLOT SWAPPED WHILE THE OTHER ONE RUNS (D2): kstuff-lite v1.11 put there this boot, Kstuff-NG v1.00 running
# until the next. Whose the slot is and what runs are two questions: the tiles, the rows and the presses say both.
SWAPPED = FAMILY.split("OUT.liteNg=")[0] + r"""
function swap(){ var a=ans(null,NGR,true); a.state.pm[0]={n:"kstuff",f:"kstuff.elf",slot:"kstuff",layout:2,primary:true,s:1,m:500,sha:A,
  rv:"v1.11",vf:"known",from:LITE.repo}; return a; }
var li=JSON.parse(JSON.stringify(LITE)); li.con=phbConsoleFacts(LITE,swap(),[],false,FAM); li._k="l|"; li.live=li.con.running; li.here=true;
var ng=JSON.parse(JSON.stringify(NG)); ng.con=phbConsoleFacts(NG,swap(),[],false,FAM); ng._k="n|"; ng.live=ng.con.running; ng.here=true;
PHB.items=[li,ng]; PHB.platform="PS5"; PHB.onConsole=true; state.onConsole=true;
OUT.tiles=[li,ng].map(function(x){ var l=phbTileLine(x); return [l.word,l.ver,l.sub,l.tip.join("; ")]; });
var rels={}; rels[LITE.repo]={tag:"v1.11",assets:[{name:"kstuff.elf",url:"u",size:1,digest:"sha256:"+A}]};
rels[NG.repo]={tag:"v1.02",assets:[{name:"kstuff.elf",url:"u",size:9,digest:"sha256:"+"d".repeat(64)}]};
PHB.upsFor=""; PHB.console=""; PHB.checking=false;
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
PHB.ups=[phbRowsFor([li],rels)[0],phbRowsFor([ng],rels)[0]]; phbUpsPaint(); OUT.tag=phbTileLine(li).tag; OUT.up=!!phbUpFor(li);
OUT.drawer=(DOM["#phbUps"].__html.match(/<div class="ur[^]*?<\/div>/g)||[]).map(function(x){ return x.replace(/<[^>]*>/g," ").replace(/\s+/g," ").replace(/^ | $/g,""); });
OUT.go=/data-go=/.test(DOM["#phbUps"].__html);
/* the presses, on a PC's lane and on the console's own */
var DO=[];
/* (both answer a kstuff that cannot be loaded now with their code; the yes to whose copy the slot holds is done) */
NET=function(u,o){ var p=pathOf(u); if(p.indexOf("/api/payloads/run")===0 || p.indexOf("/api/payloads/load")===0){ var ro=o&&o.body?JSON.parse(o.body).replace_other||0:0; DO.push([p.split("?")[0],ro]); return ro?{ok:true,message:"Sent"}:{ok:false,error:"once-per-boot"}; }
  return {ok:true,items:PHB.items,platform:"PS5",console:"ps5",sig:"s",api:2}; };
async function run(x,base,extra){ API=base; PHB.base=base; PHB.onConsole=!base; state.onConsole=!base; PHB.items=[li,ng]; TOASTS.length=0; DO=[];
  phbDo(x,tile(),"run",true,1,extra); await advance(3000); return {said:TOASTS.map(function(y){ return y[0]; }), sent:DO}; }
OUT.runLite=await run(li,PC); OUT.runLiteCon=await run(li,""); OUT.runNg=await run(ng,PC); OUT.backNg=await run(ng,PC,{replace_other:1});
"""


def judge_swapped(o, en):
    t = o.get("tiles") or [[], []]
    dr = o.get("drawer") or []
    runs = "Kstuff-NG v1.00 is running"
    lite = next((x for x in dr if x.startswith("kstuff ")), "")
    ng = next((x for x in dr if x.startswith("Kstuff-NG ")), "")
    said = [runs + " - kstuff v1.11 starts at the next boot"]
    return [
        # REWRITTEN 4.0.0: ...and what starts at the next boot, which is what the press that put it there has done.
        (t[0] == [en["phb_stopped"], "v1.11", said[0], "In Payload Manager: v1.11; In this app's payload folder: 1.11"],
         "kstuff's tile: not running, its own v1.11 in the slot, what runs instead and what starts next", t[0]),
        (t[1] == [en["phb_running"], "v1.00", "kstuff v1.11 starts at the next boot", "Running: v1.00; In Payload Manager: kstuff v1.11"],
         "Kstuff-NG's tile: running v1.00, and what starts at the next boot - no version of kstuff's said as its own", t[1]),
        (lite == "kstuff v1.11 " + en["q_next_boot"] and ng.startswith("Kstuff-NG v1.00 \u2192 v1.02 ")
         and "kstuff is in this console's kstuff slot - Kstuff-NG is not put over it" in ng and o.get("go") is False,
         "the drawer: kstuff's own row switches at the next boot, with no arrow to itself; Kstuff-NG's is another project's slot", dr),
        (o.get("tag") == "" and o.get("up") is True, "...and its tile points from v1.11 to no v1.11 either", (o.get("tag"), o.get("up"))),
        # REWRITTEN 4.0.0: the page refused both by itself. Whether it can run is the PC's and the console's to say - they ask the
        # console at the moment of the press - and the page words their answer with what runs.
        ((o.get("runLite") or {}) == {"said": said, "sent": [["/api/payloads/run", 0]]}
         and o.get("runLiteCon") == {"said": said, "sent": [["/api/payloads/load", 0]]},
         "Run of kstuff is asked of the PC or the console, which loads no second one, and says what runs", (o.get("runLite"), o.get("runLiteCon"))),
        ((o.get("runNg") or {}).get("sent") == [["/api/payloads/run", 0]]
         and (o.get("runNg") or {}).get("said") == [en["phb_once_per_boot"].replace("{name}", "Kstuff-NG")],
         "Run of Kstuff-NG, which runs: asked too, and what to do about it is said", o.get("runNg")),
        ((o.get("backNg") or {}).get("sent") == [["/api/payloads/run", 1]],
         "...and the yes to putting it back in the slot is sent, though it runs", o.get("backNg")),
    ]


# THE CONSOLE'S OWN LANE ASKS BEFORE IT FETCHES (D2): an Update or a Get of a payload whose slot is
# another project's is refused before the release is read; a tile's second press fetches it into
# this app's folder only (a GET that stages nothing) and stages it with the console's marked apply,
# replace_other=1. No GET the page makes carries replace_other, run, handover, defer or action (R14).
CON_SLOT = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.cat={items:[]};
var D="c".repeat(64);
var LITE={id:"kstuff",kind:"payload",platform:"PS5",file:"kstuff.elf",asset:"kstuff",title:"kstuff",layer:"jailbreak",
          repo:"EchoStretch/kstuff-lite",_k:"k|",here:true,
          con:{api:2,answered:true,held:true,running:false,autoload:true,pm:{sha:"b".repeat(64),v:"v1.00",primary:true},
               pb:{sha:"a".repeat(64),v:"1.11"},other_project:{from:"EchoStretch/kstuff-ng",title:"Kstuff-NG"}}};
PHB.items=[LITE,{id:"kstuff-ng",kind:"payload",platform:"PS5",title:"Kstuff-NG",repo:"EchoStretch/kstuff-ng",
                 asset:"kstuff",offer:true,_k:"n|"}];
var REQ=[];
NET=function(u,o){ REQ.push({u:u,m:(o&&o.method)||"GET",h:(o&&o.headers&&o.headers["X-PMS-Request"])||""});
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"1.12",assets:[{name:"kstuff.elf",url:"http://gh/k",size:9,digest:D}]};
  if(u.indexOf("/api/engine/fetch")===0) return {ok:true,job_id:5};
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:5,state:"done",msg:"Downloaded",steps:[]};
  if(u.indexOf("/api/payloads/apply")===0) return {ok:true,staged:"/data/pldmgr/payloads/local/kstuff/kstuff.elf",restart:"skipped",steps:[]};
  return {ok:true,items:null,api:2,sig:"x",state:{}}; };
OUT.plain=await phbConsoleGet(LITE,null,"",null,false,"");
OUT.plainReq=REQ.slice(); REQ=[];
/* the Updates drawer's own press is refused the same way, before anything is read */
PHB.hold={}; OUT.up=await phbUpOne({id:"kstuff",platform:"PS5",tag:"1.12",newer:true}); await advance(1000);
OUT.upReq=REQ.slice(); REQ=[];
OUT.rep=await phbConsoleGet(LITE,null,"",null,false,"",undefined,{replace_other:1});
OUT.repReq=REQ.slice(); REQ=[];
/* a console that refuses with a code is said in words, never by its code */
OUT.code=phbSlotRefusal(LITE,{ok:false,error:"slot-other-project",other:"EchoStretch/kstuff-ng"});
OUT.code2=phbSlotRefusal(LITE,{ok:false,error:"slot-unproven"});
OUT.code3=phbSlotRefusal(LITE,{ok:false,error:"no_such_file"});
/* ...and the tile itself on this lane: Run asks, names both projects, and its second press takes the
   same two steps - never the GET load */
REQ=[]; PHB.choice=""; PHB.armTile=null; PHB.items=[LITE];
var EV={preventDefault:function(){},stopPropagation:function(){}};
var T=tile(); phbPress(LITE,T); await advance(800);
var t1=T.parts.ch.children[0];
OUT.tileArm=t1?t1.textContent:null; OUT.tileSent0=REQ.length;
phbPaintTile(T,LITE); var t2=T.parts.ch.children[0]; if(t2) t2.onclick(EV); await advance(20000);
OUT.tileReq=REQ.map(function(x){ return x.m+" "+x.u; });
OUT.gets=FETCHES.filter(function(f){ return f.method==="GET"; }).map(function(f){ return f.url; });
OUT.toasts=TOASTS.map(function(x){ return x[0]; });
"""


def judge_con_slot(o, en):
    said = en["phb_upd_other_project"].replace("{other}", "Kstuff-NG").replace("{stem}", "kstuff") \
        .replace("{name}", "kstuff")
    pl = o.get("plain") or {}
    rq = o.get("repReq") or []
    fetch = [_qs(x["u"]) for x in rq if x["u"].startswith("/api/engine/fetch")]
    apply_ = [x for x in rq if x["u"].startswith("/api/payloads/apply")]
    aq = _qs(apply_[0]["u"]) if apply_ else {}
    bad_get = [u for u in o.get("gets") or []
               if set(_qs(u)) & {"replace_other", "run", "handover", "defer", "action"}]
    return [
        (pl.get("ok") is False and pl.get("error") == said and not (o.get("plainReq") or []),
         "a payload whose slot is another project's is refused before its release is read or fetched (D2)",
         (pl, o.get("plainReq"))),
        (o.get("up") is False and not (o.get("upReq") or []) and said in (o.get("toasts") or []),
         "...an Update from the drawer too, in the same words", (o.get("upReq"), o.get("toasts"))),
        (len(fetch) == 1 and "apply" not in fetch[0] and "pm" not in fetch[0] and "replace_other" not in fetch[0],
         "a tile's second press fetches into this app's folder only - a GET that stages nothing", fetch),
        (len(apply_) == 1 and apply_[0]["m"] == "POST" and apply_[0]["h"] == "1" and aq.get("replace_other") == "1"
         and aq.get("stage") == "1" and aq.get("restart") == "0" and aq.get("sha") == "c" * 64
         and aq.get("name") == "kstuff.elf",
         "...then the console's apply puts it in the slot: a marked POST with replace_other=1, nothing restarted",
         apply_),
        ((o.get("rep") or {}).get("ok") is True and (o.get("rep") or {}).get("message") ==
         en["q_out_staged_boot"].replace("{console}", "PS5"),
         "...and says it starts at the next boot", o.get("rep")),
        (o.get("code") == said and o.get("code2") == en["phb_upd_slot_unproven"].replace("{stem}", "kstuff")
         and o.get("code3") == "",
         "a console's refusal code is said in words, never by its code", (o.get("code"), o.get("code2"))),
        (not bad_get, "no GET this lane makes carries replace_other, run, handover, defer or action (R14)", bad_get),
        (o.get("tileArm") == en["phb_arm_replace_other"].replace("{other}", "Kstuff-NG").replace("{stem}", "kstuff")
         .replace("{name}", "kstuff") and o.get("tileSent0") == 0,
         "the console lane's tile Run asks first, naming both projects, and sends nothing", o.get("tileArm")),
        (not any("/api/payloads/load" in x for x in o.get("tileReq") or [])
         and any(x.startswith("GET /api/engine/fetch") and "apply=" not in x for x in o.get("tileReq") or [])
         and any(x.startswith("POST /api/payloads/apply") and "replace_other=1" in x for x in o.get("tileReq") or []),
         "...and its second press fetches without staging, then the marked apply with replace_other=1",
         o.get("tileReq")),
    ]


# A PRESS OF kstuff-lite's TILE WHILE Kstuff-NG IS IN THE SLOT (D2): it names both projects and sends nothing; only the second
# carries replace_other. A server that refuses because the page's facts were behind makes the tile ask the same.
TILE_REP = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.platform="PS5";
PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
function lite(op){ return {id:"kstuff",kind:"payload",platform:"PS5",file:"kstuff.elf",title:"kstuff",layer:"jailbreak",
  repo:"EchoStretch/kstuff-lite",live:false,here:true,_k:"k|x",con:{api:2,answered:true,held:true,running:false,
  version:"",version_from:op?"other-project":"payload-manager",other_project:op||null}}; }
var NGOP={from:"EchoStretch/kstuff-ng",title:"Kstuff-NG"};
var DO=[], REFUSE=false;
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/")===0 && o && o.method==="POST"){ var b=JSON.parse(o.body||"{}"); DO.push({p:p.split("?")[0],b:b});
    if(REFUSE && !b.replace_other) return {ok:false,error_code:"slot-other-project",other:"EchoStretch/kstuff-ng",
      message:"Kstuff-NG is in Payload Manager's kstuff slot - kstuff was not put there."};
    return {ok:true,message:"Sent"}; }
  return {ok:true,items:PHB.items,platform:"PS5",console:"ps5",sig:"s",api:2}; };
var EV={preventDefault:function(){},stopPropagation:function(){}};
function verb(T){ return T.parts.ch.children[0]; }
var L=lite(NGOP); PHB.items=[L];
var T=tile(); phbPress(L,T); await advance(800);
OUT.words=T.parts.ch.children.map(function(x){ return x.className+"|"+(x.attrs["data-long"]||""); });
var s1=verb(T); OUT.armed=s1?s1.textContent:null; OUT.sent0=DO.length;
phbPaintTile(T,L); var s2=verb(T); OUT.afterRepaint=s2?s2.textContent:null;
if(s2) s2.onclick(EV); await advance(3000);
OUT.first=DO.slice(); DO=[];
/* the page's facts were behind: the PC refuses, and the verb asks */
REFUSE=true; var L2=lite(null);
var NGI={id:"kstuff-ng",kind:"payload",platform:"PS5",title:"Kstuff-NG",repo:"EchoStretch/kstuff-ng",asset:"kstuff",
         offer:true,_k:"n|x"};
PHB.items=[L2,NGI,AGE]; PHB.choice=""; PHB.armTile=null; PHB.armRep=null;
var C=tile(); phbPress(L2,C); await advance(3000);
OUT.refused=DO.slice(); DO=[];
phbPaintTile(C,phbNow(L2._k)||L2); var c3=verb(C); OUT.askText=c3?c3.textContent:null;
if(c3) c3.onclick(EV); await advance(3000);
OUT.second=DO.slice(); DO=[];
OUT.toasts=TOASTS.map(function(x){ return x[0]; });
/* a copy nobody can name: the question says so, starting with a capital */
OUT.unnamed=phbArmReplaceText({file:"kstuff.elf",title:"kstuff"},{from:"",title:""});
/* a payload outside the jailbreak layer asks too when its slot is another project's */
REFUSE=false; var L3=lite(NGOP); L3.layer=""; L3._k="k3|x"; PHB.items=[L3]; PHB.choice=""; PHB.armTile=null;
var E=tile(); phbPress(L3,E); await advance(1000);
OUT.plainAsks={choice:PHB.choice, sent:DO.length};
"""


def judge_tile_rep(o, en):
    arm = en["phb_arm_replace_other"].replace("{other}", "Kstuff-NG").replace("{stem}", "kstuff") \
        .replace("{name}", "kstuff")
    f = o.get("first") or []
    rf = o.get("refused") or []
    sc = o.get("second") or []
    return [
        # REWRITTEN 4.0.0: the question was a verb's, in a row that opened first. The tile asks it itself.
        (o.get("words") == ["b arm|1"] and o.get("armed") == arm and o.get("sent0") == 0,
         "the first press names both projects, on the tile itself, and sends nothing (D2 phb_arm_replace_other)", (o.get("words"), o.get("armed"))),
        (o.get("afterRepaint") == arm, "...and still reads so after a repaint", o.get("afterRepaint")),
        (len(f) == 1 and f[0]["b"].get("replace_other") == 1 and f[0]["b"].get("confirm") == 1,
         "only the second press carries replace_other", f),
        (len(rf) == 1 and not rf[0]["b"].get("replace_other") and o.get("askText") == arm,
         "a server that refuses (the page's facts were behind) turns the tile into the same question", (rf, o.get("askText"))),
        (len(sc) == 1 and sc[0]["b"].get("replace_other") == 1,
         "...and only its next press carries replace_other", sc),
        (o.get("unnamed") == "A build this app cannot name is in this console's kstuff slot. Press again to put "
                             "kstuff there instead.",
         "a copy nobody can name is asked about as one, the sentence starting with a capital", o.get("unnamed")),
        ((o.get("plainAsks") or {}).get("choice") == "k3|x" and (o.get("plainAsks") or {}).get("sent") == 0,
         "a payload outside the jailbreak layer asks too when its slot is another project's",
         o.get("plainAsks")),
    ]


# A CONSOLE'S OWN DOWNLOAD THAT KEPT ANOTHER PROJECT'S COPY IN THE SLOT (4.0.0, CONTRACT D2). The page's
# facts were behind, so nothing refused before the fetch; the console's job did. On both consoles a
# refusal before the download ends "skipped", and the choke point's refusal after it (the backstop) ends
# "downloaded" with the reason in the job's `why` - each with its sentence on the stage step. A Queue row
# carries no `why` on either console, so the backstop's row is known by that step alone. Every reader
# says that sentence (never "Downloaded on the console"), the press is a refusal (never counted as taken
# by Update all) and the tile's verb asks the replace question, naming the project the job did not.
SKIPPED = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false; PHB.cat={items:[]};
state.consoleById={ps5:{id:"ps5",name:"PS5",platform:"PS5"}};
var D="c".repeat(64);
var SAID="kstuff-ng is in Payload Manager's kstuff slot - kstuff-lite was not put there.";
var P4SAID="The payload menu's kstuff could not be named, so it was kept. Send the one you want from its tile.";
function lite(){ return {id:"kstuff",kind:"payload",platform:"PS5",file:"kstuff.elf",asset:"kstuff",title:"kstuff",
  layer:"jailbreak",repo:"EchoStretch/kstuff-lite",_k:"k|",here:false,
  con:{api:2,answered:true,held:true,running:false,autoload:true,pm:{sha:"b".repeat(64),v:"1.11",primary:true},
       pb:{sha:"a".repeat(64),v:"1.11"},other_project:null}}; }
var NG={id:"kstuff-ng",kind:"payload",platform:"PS5",title:"Kstuff-NG",repo:"EchoStretch/kstuff-ng",asset:"kstuff",
        offer:true,_k:"n|"};
var JOB=null, PCREF=null;
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"1.12",assets:[{name:"kstuff.elf",url:"http://gh/k",size:9,digest:D}]};
  if(p.indexOf("/api/engine/fetch")===0) return {ok:true,job_id:5};
  if(p.indexOf("/api/download/status")===0) return JOB;
  if(PCREF && p.indexOf("/api/payloads/send")===0) return PCREF;
  return {ok:true,items:null,api:2,sig:"x",state:{}}; };
function job(outcome,why,msg,steps){ return {ok:true,job_id:5,state:"done",msg:msg,outcome:outcome,why:why,restart:"",
  rid:0,staged:"",next:"",staged_how:"",steps:steps}; }
var PRE=[{k:"download",state:"skipped"},{k:"stage",state:"skipped",msg:SAID}];
var BACK=[{k:"download",state:"done"},{k:"stage",state:"skipped",msg:SAID}];
PHB.items=[lite(),NG];
/* the PS5 asked before a byte moved: skipped */
JOB=job("skipped","slot-other-project",SAID,PRE);
OUT.pre=await phbConsoleGet(lite(),null,"",null,false,"");
/* ...the PS5's backstop, known only from the bytes: downloaded, the reason in why */
JOB=job("downloaded","slot-other-project","Downloaded",BACK);
OUT.back=await phbConsoleGet(lite(),null,"",null,false,"");
/* ...a PS4 that could not name the copy: skipped, in its own sentence */
JOB=job("skipped","slot-unproven",P4SAID,[{k:"download",state:"skipped"},{k:"stage",state:"skipped",msg:P4SAID}]);
OUT.p4=await phbConsoleGet(lite(),null,"",null,false,"");
/* ...the PS4's backstop ends as the PS5's does: downloaded, the reason in why, its sentence on the
   stage step - a PS4 payload pressed on a PS4 */
var P4BACK=[{k:"download",state:"done"},{k:"stage",state:"skipped",msg:P4SAID}];
function k4(){ return {id:"kstuff",kind:"payload",platform:"PS4",file:"kstuff.elf",asset:"kstuff",title:"kstuff",
  repo:"x/kstuff-ps4",_k:"k4|",here:false,
  con:{api:2,answered:true,held:true,running:false,pb:{sha:"a".repeat(64),v:"1.11"},other_project:null}}; }
PHB.platform="PS4"; PHB.items=[k4()];
JOB=job("downloaded","slot-unproven","Downloaded",P4BACK);
OUT.p4back=await phbConsoleGet(k4(),null,"",null,false,"");
PHB.platform="PS5"; PHB.items=[lite(),NG];
/* ...a console that sent only the reason's code: the page's own words, never the code */
JOB=job("skipped","slot-unproven","slot-unproven",[{k:"stage",state:"skipped",msg:"slot-unproven"}]);
OUT.code=await phbConsoleGet(lite(),null,"",null,false,"");
/* an ordinary staged job is still a download that finished */
JOB=job("staged","","Downloaded",[{k:"download",state:"done"},{k:"stage",state:"done"}]); JOB.staged_how="boot";
OUT.staged=await phbConsoleGet(lite(),null,"",null,false,"");
/* the Updates drawer's press: refused, so Update all never counts it as taken */
JOB=job("skipped","slot-other-project",SAID,PRE); TOASTS=[]; PHB.hold={};
OUT.up=await phbUpOne({id:"kstuff",platform:"PS5",tag:"1.12",newer:true}); await advance(1000);
OUT.upToasts=TOASTS.map(function(x){ return x[0]+"|"+x[1]; });
/* the tile's press: its verb asks the replace question, naming the project the job did not */
TOASTS=[]; PHB.armRep=null; PHB.choice="";
var T=tile(); phbDo(lite(),T,"install",true,1); await advance(20000);
OUT.armRep=PHB.armRep; OUT.tileToasts=TOASTS.map(function(x){ return x[0]+"|"+x[1]; });
OUT.armText=PHB.armRep?phbArmReplaceText(lite(),PHB.armRep.op):null;
/* the Queue: the console's own row, a PC's mirror of it, the backstop's row, a bare skip */
OUT.own=qOutcomeLabel({lane:"console-fetch",id:"console-dl-7",platform:"PS5",state:"playable",
  phb:{item:"kstuff",platform:"PS5",outcome:"skipped",steps:PRE}});
OUT.mirror=qOutcomeLabel({lane:"console-fetch",id:"ps5-dl-7",console:"ps5",state:"playable",
  phb:{platform:"PS5",outcome:"skipped",steps:PRE}});
OUT.ownBack=qOutcomeLabel({lane:"console-fetch",id:"console-dl-8",platform:"PS5",state:"playable",
  phb:{item:"kstuff",platform:"PS5",outcome:"downloaded",steps:BACK}});
/* ...the PS4's backstop row on its own Queue and a PC's mirror of it: downloaded, no why on either */
OUT.p4Own=qOutcomeLabel({lane:"console-fetch",id:"console-dl-11",platform:"PS4",state:"playable",
  phb:{item:"kstuff",platform:"PS4",outcome:"downloaded",steps:P4BACK}});
OUT.p4Mirror=qOutcomeLabel({lane:"console-fetch",id:"ps4-dl-11",console:"ps4",state:"playable",
  phb:{item:"kstuff",platform:"PS4",outcome:"downloaded",steps:P4BACK}});
OUT.skipBare=qOutcomeLabel({lane:"console-fetch",id:"console-dl-9",platform:"PS5",state:"playable",
  phb:{platform:"PS5",outcome:"skipped",steps:[]}});
OUT.dlPlain=qOutcomeLabel({lane:"console-fetch",id:"console-dl-10",platform:"PS5",state:"playable",
  phb:{platform:"PS5",outcome:"downloaded",steps:[{k:"download",state:"done"}]}});
OUT.fetchPc=qOutcomeLabel({lane:"fetch",state:"playable",phb:{outcome:"downloaded",platform:"PS5",
  steps:[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"skipped",why:"slot-other-project",msg:SAID}]}});
/* a refusal that names no project is named by the catalogue: in words, and in the PC lane's arm
   (the panel's rows again: the refused press above reloaded them from an empty catalogue) */
PHB.items=[lite(),NG];
OUT.noOther=phbSlotRefusal(lite(),{ok:false,error:"slot-other-project"});
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PCREF={ok:false,error_code:"slot-other-project",message:SAID}; PHB.armRep=null; PHB.choice="";
var T2=tile(); phbDo(lite(),T2,"send",true,1); await advance(3000);
OUT.pcArm=PHB.armRep;
"""


def judge_skipped(o, en):
    said = "kstuff-ng is in Payload Manager's kstuff slot - kstuff-lite was not put there."
    p4said = "The payload menu's kstuff could not be named, so it was kept. Send the one you want from its tile."
    ng_said = en["phb_upd_other_project"].replace("{other}", "Kstuff-NG").replace("{stem}", "kstuff") \
        .replace("{name}", "kstuff")
    pre, back, p4, code = (o.get("pre") or {}), (o.get("back") or {}), (o.get("p4") or {}), (o.get("code") or {})
    p4b = o.get("p4back") or {}
    ar = o.get("armRep") or {}
    pa = o.get("pcArm") or {}
    arm = en["phb_arm_replace_other"].replace("{other}", "Kstuff-NG").replace("{stem}", "kstuff") \
        .replace("{name}", "kstuff")
    dl = en["q_out_console_dl"]
    return [
        (pre.get("ok") is False and pre.get("error_code") == "slot-other-project" and pre.get("error") == said
         and pre.get("other") == "EchoStretch/kstuff-ng",
         "a console's fetch that kept another project's copy answers the press as a refusal, in the console's "
         "sentence, naming the project (D2)", pre),
        (back.get("ok") is False and back.get("error_code") == "slot-other-project" and back.get("error") == said,
         "...and so does the PS5's backstop, which ends 'downloaded' with the reason in why", back),
        (p4.get("ok") is False and p4.get("error_code") == "slot-unproven" and p4.get("error") == p4said,
         "...and the PS4's 'skipped' for a copy nobody can name, in its own sentence", p4),
        (p4b.get("ok") is False and p4b.get("error_code") == "slot-unproven" and p4b.get("error") == p4said,
         "...and the PS4's backstop, which ends 'downloaded' with the reason in why as the PS5's does", p4b),
        (o.get("p4Own") == p4said and o.get("p4Mirror") == p4said,
         "the PS4's backstop row - its own Queue and a PC's mirror, 'downloaded' with no why - says its sentence",
         (o.get("p4Own"), o.get("p4Mirror"))),
        (code.get("ok") is False and code.get("error") == en["phb_upd_slot_unproven"].replace("{stem}", "kstuff"),
         "...and a console that sent only the reason's code is said in the page's words", code),
        ((o.get("staged") or {}).get("ok") is True and str((o.get("staged") or {}).get("message") or "").startswith(
            en["q_out_staged_boot"].replace("{console}", "PS5")),
         "an ordinary staged job still reads as done", o.get("staged")),
        (o.get("up") is False and any(x.startswith(said + "|") for x in o.get("upToasts") or [])
         and not any(x.startswith(dl) or x.startswith("Downloaded") for x in o.get("upToasts") or []),
         "the Updates drawer's press is refused, so Update all never counts it as taken", (o.get("up"), o.get("upToasts"))),
        (ar.get("act") == "install" and (ar.get("op") or {}).get("from") == "EchoStretch/kstuff-ng"
         and o.get("armText") == arm and any(x == said + "|warn" for x in o.get("tileToasts") or []),
         "the tile's verb asks the replace question, naming Kstuff-NG though the job did not",
         (ar, o.get("armText"), o.get("tileToasts"))),
        (o.get("own") == said and o.get("mirror") == said and o.get("ownBack") == said,
         "the console's own Queue row, a PC's mirror of it and the backstop's row say the console's sentence, "
         "never 'Downloaded on the console'", (o.get("own"), o.get("mirror"), o.get("ownBack"))),
        (o.get("skipBare") == en["q_out_failed"], "a job that skipped its work for no stated reason is not done",
         o.get("skipBare")),
        (o.get("dlPlain") == dl and o.get("fetchPc") == en["q_out_downloaded"],
         "a console's ordinary download and a PC's own row read as they did", (o.get("dlPlain"), o.get("fetchPc"))),
        (o.get("noOther") == ng_said, "a console's refusal that names no project is named by the catalogue",
         o.get("noOther")),
        ((pa.get("op") or {}).get("from") == "EchoStretch/kstuff-ng" and (pa.get("op") or {}).get("title") == "Kstuff-NG",
         "...and so is a PC refusal that names none, in the verb that asks", pa),
    ]


# A STOPPED PAYLOAD RUNS ON ONE PRESS, WHATEVER ITS LAYER, ON BOTH LANES: no row opens and nothing is asked - the PC's run with
# the yes (confirm:1) and the mark of a tile's own press, or the console's load. One that runs already is the row's (TILE_ARM).
JB_PRESS = r"""
PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false; PHB.platform="PS5"; PHB.cat={items:[]};
function hen(){ return {id:"onionhen",kind:"payload",platform:"PS5",file:"OnionHEN.elf",title:"OnionHEN",layer:"jailbreak",
  repo:"x/hen",live:false,here:true,_k:"hen|x",con:{api:2,answered:true,held:true,running:false,version:"v0.9.0",
  version_from:"payload-manager"}}; }
var STARTS=[];
NET=function(u,o){ var p=pathOf(u), m=(o&&o.method)||"GET";
  if(/^\/api\/payloads\/(load|run|send|install)(\?|$)/.test(p)){
    STARTS.push(m+" "+p.split("?")[0]+((o&&o.body)?(" confirm="+(JSON.parse(o.body).confirm||0)+" from="+JSON.parse(o.body).from):""));
    return p.indexOf("/api/payloads/load")===0?{ok:true,ran:"OnionHEN.elf"}:{ok:true,message:"Sent"}; }
  return {ok:true,items:PHB.items,platform:"PS5",console:"ps5",sig:"s",api:2,state:{}}; };
var EV={preventDefault:function(){},stopPropagation:function(){}};
async function lane(onCon){
  STARTS=[]; PHB.choice=""; PHB.armTile=null; PHB.armRep=null; PHB.armDown=null; PHB.busy={}; PHB.busyAt={};
  if(onCon){ API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; }
  else { API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; }
  var H=hen(); PHB.items=[H,AGE];
  var T=tile();
  phbPress(H,T); var o={row:T.parts.ch.children.length, choice:PHB.choice};
  await advance(3000);
  o.starts=STARTS.slice();
  return o;
}
OUT.pc=await lane(false);
OUT.con=await lane(true);
"""


def judge_jb_press(o, en):
    # REWRITTEN 4.0.0: three presses were pinned - the row, the verb, the same verb again.
    return [(o.get(lane) == {"row": 0, "choice": "", "starts": want},
             "%s lane: one press starts a stopped payload of the jailbreak layer, once, with nothing asked" % lane, o.get(lane))
            for lane, want in (("pc", ["POST /api/payloads/run confirm=1 from=tile"]), ("con", ["GET /api/payloads/load"]))]


# THE TWO SENTENCES OF THE CONSOLE LANE'S JAILBREAK ASK GO WITH IT (4.0.0, CONTRACT D1).
# phbJbAsk was removed by CONTRACT D1; its sentences, both ending "Press again to update it", were left
# defined in English with nothing using them. Read through i18n_report's own parsers.
RETIRED_D1 = ("phb_jb_update_boot", "phb_jb_update_now")


def retired_keys(text):
    import i18n_report as IR
    en_keys = IR.all_languages(text, IR.dict_block(text)).get("en") or set()
    used = IR.used_keys(text)
    return sorted(k for k in RETIRED_D1 if k in en_keys or k in used)


def check_retired(html):
    left = retired_keys(html)
    ok(not left, "the console lane's jailbreak-ask sentences are gone with phbJbAsk (D1)", left)
    at = html.find("      phb_upd_pending_left:")
    back = html[:at] + '      phb_jb_update_now:"{title} x. Press again to update it.",\n' + html[at:] if at > 0 else html
    ok(at > 0 and retired_keys(back) == ["phb_jb_update_now"], "...and one put back is caught", retired_keys(back))


def w0_400(page, html, en):
    """4.0.0 (CONTRACT D1 page half, D2 page twins)."""
    check("a pending row is finished by one press", page, html, PENDING, lambda o: judge_pending(o, en), [
        ("phbUpRowSay", '        out.restarts=true; out.prints=""; out.v="";\n',
         '        out.prints=Q_NEXT_KEY[n]; out.v=""; out.button=false;\n'),
        ("phbUpOne", "    if(restarts) return it0 ? phbRestartCall(it0,base,onCon,undefined,pc0) : {ok:false};\n", ""),
        ("phbUpsPaint", "      return phbUpRowSay(u,phbItemFor(u.id,u.platform)).button;\n", "      return !u.pending_release;\n"),
        ("phbRestartCall", "confirm:1};", "confirm:1,from:\"tile\"};"),
        ("phbRestartCall", '{method:"POST",headers:{"X-PMS-Request":"1"}},20000)', "{},20000)"),
        ("phbUpRowSay", 'if((n==="restart" || later) && !!it && !it.ours && !u.self){', "if(!!it && !it.ours && !u.self){"),
    ])
    check("the drawer's Restart", page, html, RST_ONE, lambda o: judge_rst_one(o, en), [
        ("phbUpsPaint", '      rb.disabled=true; rb.textContent=t("phb_app_restarting");\n      phbRestartPress(it1);\n',
         '      if(!rb._arm){ rb._arm=1; rb.textContent="Press again"; return; }\n'
         '      rb.disabled=true; rb.textContent=t("phb_app_restarting");\n      phbRestartPress(it1);\n'),
        ("phbUpRowSay", "&& !!it && !it.ours && !u.self){", "&& !!it && !u.self){"),
    ])
    check("two projects in one slot", page, html, FAMILY, lambda o: judge_family(o, en), [
        ("phbConsoleFacts", "        if(prim && isOther(prim.from)){\n", "        if(false){\n"),
        ("phbConsoleFacts", "      if(mineR && (isFam || !famK)){", "      if(mineR){"),
        ("phbConsoleFacts", '        else if(isFam && prim && prim.sha && !prim.from) op={from:"", title:""};\n', ""),
        ("phbConsoleFacts", "        con.running=op.from?false:null; con.run_sha=\"\"; con.run_version=\"\"; con.pending=null; con.ran_boot=false;\n", ""),
        ("phbTileLine", "  } else if(famRun){\n", "  } else if(false){\n"),
        ("phbTileLine", "  } else if(con.other_project && typeof con.other_project===\"object\"){\n",
         "  } else if(false){\n"),
        ("phbRowFromCon", '  if(pay && c.other_project && typeof c.other_project==="object"){', "  if(false){"),
        ("phbUpsPaint", '((u.asset && !u.self && u.why!=="needs-pc" && !slotSay)', '((u.asset && !u.self && u.why!=="needs-pc")'),
        ("phbLoad", "          c=phbConsoleFacts(it,rr,fApps,false,fam);", "          c=phbConsoleFacts(it,rr,fApps,false,null);"),
        ("phbFamilyOf", "  if(order.length<2) return null;", "  if(order.length<3) return null;"),
    ])
    check("the slot swapped while the other one runs", page, html, SWAPPED, lambda o: judge_swapped(o, en), [
        ("phbConsoleFacts", "          runs=(con.running===true);\n", ""),
        ("phbConsoleFacts", "        else if(runF){\n", "        else if(false){\n"),
        ("phbTileLine", "      c1[sl].v=on+(slotV?\" \"+slotV:\"\"); con=c1;\n", ""),
        ("phbTileLine", "  } else if(con.other_runs && typeof con.other_runs===\"object\"){\n", "  } else if(false){\n"),
        ("phbTileLine", "    else if(opn && con.other_runs) say(", "    else if(opn) say("),
        ("phbUpsPaint", "    if(u.pending_release && nx && u.have && phbVerSame(u.have,u.tag)) rep=true;\n", ""),
        ("phbRowFromCon", 'app_version:String(c.version||"")', 'app_version:""'),
        ("phbTileLine", '  if(out.tag && up.pending_release && con.other_runs && phbVerSame(out.tag,out.ver)) out.tag="";', ""),
        ("phbRefused", '  if(e==="once-per-boot") return', '  if(false) return'),
        ("phbOnceSaid", "  else if(o) s=phbOtherRunsSaid(con);\n", ""),
    ])
    check("a retired project's copy in the slot", page, html, RETIRED, lambda o: judge_retired(o, en), [
        ("phbTakesOver", "  return gone[\"r:\"+old]===1 && gone[\"r:\"+mine]!==1;", "  return false;"),
        ("phbSlotAsk", 'op.old!==true)?op:null', 'true)?op:null'),
        ("phbTileLine", "    if(con.other_project.old===true){\n", "    if(false){\n"),
        ("phbRowFromCon", "newer:over && !!a", "newer:false"),
        ("phbUpsPaint", ':ov?(String(ov.title||ov.from||"")+(ov.v?" "+String(ov.v):""))', ''),
        ("phbRefused", '  if(e==="once-per-boot") return', '  if(false) return'),
        ("phbRefused", "return phbWhyText(r)||phbOnceSaid(it,r);", "return phbOnceSaid(it,r);"),
        ("phbOnceSaid", "  if(fr){\n", "  if(false){\n"),
        ("phbOnceSaid", "  else if(o) s=phbOtherRunsSaid(con);\n", ""),
        ("phbOnceSaid", '  else if(fr==="" && con.running!==true){\n', "  else if(false){\n"),
        ("phbOnceSaid", '  else if(fr==="" && con.running!==true){\n', '  else if(fr===""){\n'),
        ("phbRepoTitle", '  return nm||String(fr).split("/").pop();', "  return nm;"),
    ])
    check("the console lane asks before it fetches", page, html, CON_SLOT, lambda o: judge_con_slot(o, en), [
        ("phbConsoleGet", "  if(slotOp && !rep){\n", "  if(false){\n"),
        ("phbConsoleGet", '((pmname && !rep)?("&pm="', '((pmname)?("&pm="'),
        ("phbConsoleReplace", '"&by=console&stage=1&restart=0&replace_other=1"', '"&by=console&stage=1&restart=0"'),
        ("phbConsoleReplace", '{method:"POST",headers:{"X-PMS-Request":"1"}},30000)', "{},30000)"),
        ("phbSlotRefusal", "  if(d && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(d)) return d;\n  if(e===\"slot-unproven\")",
         "  if(e) return e;\n  if(e===\"slot-unproven\")"),
        ("phbAct", "    if(extra && extra.replace_other && it.kind===\"payload\")\n", "    if(false)\n"),
    ])
    check("a tile's press over another project's copy", page, html, TILE_REP, lambda o: judge_tile_rep(o, en), [
        ("phbQuestion", "var op=pay?phbSlotAsk(it.con):null,", "var op=null,"),
        ("phbPaintTile", '        if(q && q.op) x.setAttribute("data-long","1");', "       "),
        ("phbOpenQ", "extra:a.op?{replace_other:1}:undefined", "extra:undefined"),
        ("phbDoBody", "  if(extra && extra.replace_other) o.replace_other=1;\n", ""),
        ("phbDo", "    if(slotSaid){", "    if(false){"),
        ("phbArmReplaceText", "  return other?s:(s.charAt(0).toUpperCase()+s.slice(1));", "  return s;"),
    ])
    # ---- a console's download that kept the slot (D2), a stopped jailbreak-layer tile (D1), retired sentences
    check("a console's download that kept the slot", page, html, SKIPPED, lambda o: judge_skipped(o, en), [
        ("qOutcomeLabel", "    var kept=phbSlotKept(tk);\n    if(kept) return kept;\n", ""),
        ("qOutcomeLabel", '    if(o==="skipped") return t("q_out_failed");\n', ""),
        ("phbConsolePayloadEnd", '  if(kslot || String(jj.outcome||"")==="skipped"){', "  if(false){"),
        ("phbConsolePayloadEnd", '  if(kslot || String(jj.outcome||"")==="skipped"){',
         '  if(String(jj.outcome||"")==="skipped"){'),
        ("phbSlotKept", '    if(st[i] && st[i].k==="stage" && st[i].state==="skipped") said=phbSaid(st[i].msg,said);\n', ""),
        ("phbSlotKept", '  if(o!=="skipped" && !slot && !(o==="downloaded" && said && tk && tk.lane==="console-fetch")) return "";',
         '  if(o!=="skipped" && !slot) return "";'),
        ("phbFamilyOther", '  return out.length===1?out[0]:"";', '  return "";'),
        ("phbSlotRefusal", '  var fr=String((r&&r.other)||"")||phbFamilyOther(it);', '  var fr=String((r&&r.other)||"");'),
        ("phbDo", '(String((r&&r.other)||"")||phbFamilyOther(it))', 'String((r&&r.other)||"")'),
    ])
    check("one press starts a stopped payload of any layer", page, html, JB_PRESS, lambda o: judge_jb_press(o, en), [
        ("phbQuestion", 'String(it.confirm_note||""):"";', 'String(it.confirm_note||"")||(it.layer==="jailbreak"?"x":""):"";'),
        ("phbHasRow", "phbWorks(it) : it", '(phbWorks(it) || it.layer==="jailbreak") : it'),
        ("phbAct", 'from:"tile",', ""),
        ("phbAct", "confirm:(it.confirm_note && !o.armed)?0:1,", "confirm:0,"),
    ])
    check_retired(html)


# =================================================================================================
# 4.0.0: WHAT FINISHES AN UPDATE ON THE CONSOLE'S OWN LANE (CONTRACT D3-D6, E5, E7.12)
# =================================================================================================
CHAIN_PRE = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.conGame=""; PHB.conBusy=0; PHB.cat={items:[]}; PHB.conRaw={state:{}}; PHB.items=[];
var D=Array(65).join("d"), E=Array(65).join("e"), POSTS=[], ANS={}, JOB={}, REL={tag:"v2"}, GETS=[];
NET=function(u,o){
  var m=(o&&o.method)||"GET", h=(o&&o.headers)||{}, p=u.split("?")[0], a=ANS[p];
  if(m==="POST") POSTS.push({u:u, mark:h["X-PMS-Request"]||"", b:o.body||"", ct:h["Content-Type"]||""}); else GETS.push(u);
  if(a!==undefined) return (typeof a==="function")?a(u,o):a;
  if(p==="/api/payloads/upstream") return {ok:true,tag:REL.tag,assets:[{name:REL.name,url:"http://gh/a",size:10,digest:D}]};
  if(p==="/api/engine/fetch") return {ok:true,job_id:7};
  if(p==="/api/download/status"){ var j={ok:true,job_id:JOB.id||7,state:"done",msg:"Downloaded",outcome:"staged",staged_how:"idle",next:"",steps:[],restart:"",sha:D}; for(var k in JOB) j[k]=JOB[k]; return j; }
  if(p==="/api/payloads") return {ok:true,items:null,api:2,sig:"x",state:{}};
  return {};
};
function it(id,o){ var x={id:id,kind:"payload",platform:"PS5",title:id,file:id+".elf",asset:id,ext:".elf",repo:"x/"+id,_k:id+"|",
  con:{api:2,answered:true,held:true,running:false,version:"v1",version_from:"payload-manager",pb:{sha:E,v:"v1"},pm:{sha:E,v:"v1"}}}; for(var k in (o||{})) x[k]=o[k]; return x; }
/* one press of Update on this item (or of Get more), to its end */
async function press(x,o,get){
  POSTS=[]; GETS=[]; FETCHES=[]; REL.name=REL.name0||(x.asset+x.ext);
  var r=null, p=phbConsoleGet(x,null,"",null,false,"",undefined,get?undefined:{update:1}).then(function(v){ r=v; });
  await advance((o&&o.ms)||20000); await settle();
  return {r:r, posts:POSTS.slice(), gets:GETS.slice(), bad:GETS.filter(function(u){ return /[?&](run|handover|replace_other|defer|action)=/.test(u); })};
}
"""

OURS = CHAIN_PRE + r"""
var US=it("pkg-mutant-shop",{title:"PKG MUTANT SHOP",file:"PKG-MUTANT-SHOP.elf",ours:true}); REL={tag:"v4.0.1",name0:"PKG-MUTANT-SHOP.elf"};
var HV="4.0.0", RT={ok:true,state:"doing"};
ANS["/api/health"]=function(){ return {ok:true,version:HV}; }; ANS["/api/payloads/restarted"]=function(){ return RT; };
PHB.caps={handover:1};
ANS["/api/payloads/handover"]={ok:true,rid:5,handover:"pending"};
setTimeout(function(){ HV="4.0.1"; },9000); OUT.done=await press(US);
HV="4.0.0"; OUT.never=await press(US,{ms:120000});
RT={ok:true,state:"failed",why:"busy",handover:"deferred",msg:"x"}; OUT.late=await press(US);
RT={ok:true,state:"failed",why:"same-build",handover:"",msg:"This console already runs that build."}; OUT.same=await press(US);
ANS["/api/payloads/handover"]={ok:false,error:"busy",deferred:true,why:"busy",detail:"x"}; OUT.busy=await press(US);
ANS["/api/payloads/handover"]={ok:false,error:"busy",deferred:false,why:"not-awake",detail:"x"}; OUT.full=await press(US);
ANS["/api/payloads/handover"]={}; OUT.unknown=await press(US);
ANS["/api/payloads/handover"]={ok:false,error:"not supported"}; OUT.ps4=await press(US);
PHB.caps={}; OUT.nocap=await press(US);
"""


def judge_ours(o, en):
    def m(k):
        return (o[k]["r"] or {}).get("message")
    h = o["done"]["posts"]
    return [
        (len(h) == 1 and h[0]["u"] == "/api/payloads/handover" and h[0]["mark"] == "1" and h[0]["ct"] == "application/json"
         and json.loads(h[0]["b"]) == {"name": "PKG-MUTANT-SHOP.elf", "sha": "d" * 64},
         "our own new build is asked to take over: a marked POST that names it and its sha", h),
        (m("done") == en["phb_restarted"].replace("{title}", "PKG MUTANT SHOP"), "...and only the release's own version answering is done", m("done")),
        (m("never") == en["phb_restart_slow"], "...an old one answering for a minute and a half is not", m("never")),
        (m("busy") == en["phb_upd_ours_idle"] and m("late") == en["phb_upd_ours_idle"],
         "a console that is busy does it once it is idle, and the press says so", (m("busy"), m("late"))),
        (m("same") == "This console already runs that build.", "...its own reason is said", m("same")),
        (all(m(k) == en["phb_upd_ours_next"] for k in ("full", "unknown", "ps4", "nocap")) and o["nocap"]["posts"] == [],
         "a console that cannot hand over (a PS4, {} or a refusal) starts it with the shop's next start - never called done",
         [m(k) for k in ("full", "unknown", "ps4", "nocap")]),
        (not any(o[k]["bad"] for k in o if isinstance(o[k], dict)), "no GET carries run, handover, defer or action (R14)", None),
    ]


RUN_ONCE = CHAIN_PRE + r"""
var W=it("webkit",{title:"WebKit autoloader installer",on_update:"run-once"}); PHB.caps={run_once:1};
ANS["/api/payloads/run-once"]={ok:true,ran:true}; OUT.ran=await press(W);
ANS["/api/payloads/run-once"]={ok:true,ran:false,already_running:true}; OUT.already=await press(W);
ANS["/api/payloads/run-once"]={ok:false,error:"deferred",deferred:true,why:"game-running",detail:"x"}; OUT.game=await press(W);
ANS["/api/payloads/run-once"]={ok:false,error:"deferred",deferred:true,why:"busy",detail:"x"}; OUT.busy=await press(W);
ANS["/api/payloads/run-once"]={ok:false,error:"sha_mismatch",detail:"The copy changed under it."}; OUT.sha=await press(W);
OUT.full=await (ANS["/api/payloads/run-once"]={ok:false,error:"too_many_waiting",detail:"Too many wait. Start it from its tile."},press(W));
OUT.refused=await (ANS["/api/payloads/run-once"]={ok:false,error:"load_refused",detail:"Payload Manager did not start it - start it from its tile."},press(W));
OUT.gone=await (ANS["/api/payloads/run-once"]={ok:false,error:"no_slot",detail:"Payload Manager has no copy of it - send it again."},press(W));
OUT.mute=await (ANS["/api/payloads/run-once"]={ok:false,error:"too_many_waiting"},press(W));
ANS["/api/payloads/run-once"]={}; OUT.unknown=await press(W);
ANS["/api/payloads/run-once"]={ok:true,ran:true}; OUT.get=await press(W,null,true);
PHB.caps={}; OUT.nocap=await press(W);
"""


def judge_run_once(o, en):
    def m(k):
        return (o[k]["r"] or {}).get("message") or ""
    p = o["ran"]["posts"]
    until = en["phb_upd_until_reboot"]
    return [
        (len(p) == 1 and p[0]["u"] == "/api/payloads/run-once" and p[0]["mark"] == "1"
         and json.loads(p[0]["b"]) == {"stem": "webkit", "sha": "d" * 64} and m("ran") == en["phb_upd_ran_once"],
         "an installer's Update runs the copy just staged, once: a marked POST", (p, m("ran"))),
        (m("game") == "Waits for the game to close, then runs the installer once " + until and
         m("busy") == "Waits until the console is idle, then runs the installer once " + until,
         "...a game or a busy console holds it, and the console does it later", (m("game"), m("busy"))),
        (m("already") == en["phb_already_running"].replace("{title}", "WebKit autoloader installer"), "...never a second copy", m("already")),
        (m("sha") == "The copy changed under it. " + en["phb_upd_ready_tile"] and m("unknown") == en["phb_upd_ready_tile"],
         "...and one that was not run is on the console for its tile", (m("sha"), m("unknown"))),
        (m("full") == "Too many wait. Start it from its tile." and m("refused") == "Payload Manager did not start it - start it from its tile."
         and m("gone") == "Payload Manager has no copy of it - send it again." and m("mute") == en["phb_upd_ready_tile"],
         "...and a refusal that says itself what to do is said alone", (m("full"), m("refused"), m("gone"), m("mute"))),
        (o["get"]["posts"] == [] and o["nocap"]["posts"] == [] and m("nocap") == en["phb_upd_ready_tile"],
         "Get more runs nothing, nor does a console that cannot", (o["get"]["posts"], m("nocap"))),
    ]


PM_SELF = CHAIN_PRE + r"""
var P=it("pldmgr",{title:"Payload Manager",on_update:"self-update"}); REL={tag:"0.6.5",name0:"pldmgr_v0.6.5.elf"};
PHB.caps={pldmgr_self:1}; JOB={outcome:"downloaded",why:"pldmgr-self",steps:[{k:"stage",state:"skipped",why:"pldmgr-self",msg:"x"}]};
var RT={ok:true,state:"done",handover:"next-boot"}; ANS["/api/payloads/restarted"]=function(){ return RT; };
ANS["/api/payloads/apply"]={ok:true,placed:true,rid:9,handover:"next-boot",pldmgr_ver:"0.6.5",running_was:"0.6.3"}; OUT.boot=await press(P);
RT={ok:true,state:"done",handover:"done"}; OUT.now=await press(P);
RT={ok:true,state:"failed",why:"pldmgr-not-newer",msg:"Payload Manager already runs 0.6.6."}; OUT.newer=await press(P);
RT={ok:true,state:"failed",why:"pldmgr-not-newer",msg:""}; OUT.newer3=await press(P);
ANS["/api/payloads/apply"]={ok:false,error:"pldmgr-not-newer",detail:"Payload Manager already runs this version or a newer one."}; OUT.newer2=await press(P);
ANS["/api/payloads/apply"]={ok:false,error:"pldmgr-name-taken",detail:"Another file has that name."}; OUT.taken=await press(P);
ANS["/api/payloads/apply"]={ok:true,placed:false,pldmgr:"kept",pldmgr_ver:"0.6.5"}; OUT.kept=await press(P);
/* its bytes are in this app's folder already: nothing is downloaded, it is only put where it belongs */
P.con.pb.sha=D; ANS["/api/payloads/apply"]={ok:true,placed:true,rid:9,pldmgr_ver:"0.6.5"}; RT={ok:true,state:"done",handover:"next-boot"}; OUT.here=await press(P); P.con.pb.sha=E;
PHB.caps={}; OUT.old=await press(P);
"""


def judge_pm_self(o, en):
    def m(k):
        r = o[k]["r"] or {}
        return [r.get("ok"), r.get("message") or r.get("error")]
    p = o["boot"]["posts"]
    q = _qs(p[0]["u"]) if p else {}
    boot = en["phb_upd_next_boot"].replace("{name}", "Payload Manager").replace("{ver}", "0.6.5")
    return [
        (len(p) == 1 and p[0]["u"].startswith("/api/payloads/apply?") and p[0]["mark"] == "1" and q.get("name") == "pldmgr.elf"
         and q.get("sha") == "d" * 64 and q.get("tag") == "0.6.5" and q.get("restart") == "0",
         "Payload Manager's new version is put where it updates itself from by the console's marked apply", p),
        (m("boot") == [True, boot] and m("here") == [True, boot], "...and says it starts at the next boot", (m("boot"), m("here"))),
        (not any("/api/engine/fetch" in u for u in o["here"]["gets"]) and any("/api/engine/fetch" in u for u in o["boot"]["gets"]),
         "...without downloading again what this app's folder holds", o["here"]["gets"]),
        (m("now") == [True, en["q_out_running"].replace("{console}", "PS5")], "...or runs already, where it may hand over", m("now")),
        (m("newer") == [True, "Payload Manager already runs 0.6.6."]
         and m("newer2") == [True, "Payload Manager already runs this version or a newer one."]
         and m("newer3") == [True, en["phb_get_kept"]],
         "not newer than what runs: said, nothing changed and nothing failed", (m("newer"), m("newer2"), m("newer3"))),
        (m("taken") == [False, "Another file has that name."], "a refusal is said", m("taken")),
        (m("kept") == [True, en["phb_upd_pldmgr_kept"].replace("{ver}", "0.6.5")], "a build that does not switch it over says so", m("kept")),
        (m("old") == [False, en["phb_upd_need_shop_update"].replace("{console}", "PS5")] and o["old"]["posts"] == [],
         "an older shop would put it in a slot: it is asked to be updated first", m("old")),
    ]


PACK = CHAIN_PRE + r"""
var K=it("switchlauncher",{kind:"homebrew",title:"SwitchLauncher",asset:"SwitchLauncher-1",ext:".zip",file:"",shape:"folder",pack_dir:{"switch-ui":"/data/prosperoeden/launchers/switch-ui"}});
PHB.items=[K,{id:"prosperoeden",kind:"homebrew",platform:"PS5",title:"ProsperoEden"}]; REL={tag:"v1.005.000",name0:"SwitchLauncher-1.005.000.zip"}; PHB.caps={defer:1};
var ids=[7,8]; ANS["/api/download/status"]=function(){ var j=ids.length>1&&POSTS.length?8:7; return {ok:true,job_id:j,state:"done",msg:j===8?"SwitchLauncher 1.005.000 is in place.":"Downloaded",outcome:j===8?"delivered":"downloaded",sha:D}; };
ANS["/api/payloads/apply"]={ok:true,started:true,job_id:8}; OUT.ok=await press(K);
ANS["/api/payloads/apply"]={ok:false,error:"no-app",detail:"x"}; OUT.noapp=await press(K);
ANS["/api/payloads/apply"]={ok:false,error:"deferred",deferred:true,why:"game-running",detail:"x"}; OUT.game=await press(K);
ANS["/api/payloads/apply"]={ok:false,error:"bad_pack",detail:"The pack names a file outside its folder."}; OUT.bad=await press(K);
"""


def judge_pack(o, en):
    def m(k):
        r = o[k]["r"] or {}
        return [r.get("ok"), r.get("message") or r.get("error")]
    f = next((_qs(u) for u in o["ok"]["gets"] if "/api/engine/fetch" in u), {})
    p = o["ok"]["posts"]
    q = _qs(p[0]["u"]) if p else {}
    return [
        (f.get("dest") == "/data/pkg-mutant-shop/payloads/packs" and f.get("purpose") == "file" and f.get("digest") == "d" * 64
         and not any(k in f for k in ("apply", "pm", "archive", "restart")), "a data pack is only downloaded by the GET", f),
        (len(p) == 1 and p[0]["mark"] == "1" and q == {"action": "pack", "name": "SwitchLauncher-1.005.000.zip", "sha": "d" * 64,
                                                       "pack": "switch-ui:/data/prosperoeden/launchers/switch-ui", "item": "switchlauncher"},
         "...and put in place by the console's marked apply, its folder named by the catalogue", p),
        (m("ok") == [True, "SwitchLauncher 1.005.000 is in place."], "...followed to its end", m("ok")),
        (m("noapp") == [False, en["phb_pack_no_app"].replace("{app}", "ProsperoEden")], "without its app: which one is missing", m("noapp")),
        (m("game") == [True, "Waits for the game to close, then puts it in place " + en["phb_upd_until_reboot"]], "a game holds it back", m("game")),
        (m("bad") == [False, "The pack names a file outside its folder."], "a refusal is said", m("bad")),
    ]


DEFER = CHAIN_PRE + r"""
function smp(o){ var x=it("shadowmountplus",{title:"ShadowMountPlus",on_update:"restart",game_guard:true}); x.con.running=true; for(var k in (o||{})) x.con[k]=o[k]; return x; }
PHB.conGame="PPSA00001"; PHB.caps={defer:1}; JOB={restart:"skipped",why:"game-running",next:"after-game"};
ANS["/api/payloads/apply"]={ok:true,restart:"deferred",deferred:true,why:"game-running"}; OUT.held=await press(smp());
/* ...the game closed in the meantime: the console did it at once */
ANS["/api/payloads/apply"]={ok:true,restart:"started",rid:4}; ANS["/api/payloads/restarted"]={ok:true,state:"done"}; OUT.now=await press(smp());
/* ...one that was not running has nothing to restart */
JOB={}; OUT.stopped=await press(smp({running:false})); JOB={restart:"skipped",why:"game-running",next:"after-game"};
/* ...its table is full, or an older console: the words it always had */
ANS["/api/payloads/apply"]={ok:true,restart:"skipped",why:"game-running"}; OUT.no=await press(smp());
PHB.caps={}; OUT.nocap=await press(smp());
/* the release is on the console already and waits for the restart: no download, one marked POST */
PHB.caps={defer:1}; ANS["/api/payloads/apply"]={ok:true,restart:"deferred",deferred:true,why:"game-running"};
var P2=smp({pb:{sha:D,v:"v2"},pm:{sha:D,v:"v2"},pending:{sha:D,v:"v2",why:"game-running"}}); OUT.staged=await press(P2);
/* the same from the drawer: the row keeps its button, and its press hands the restart over */
var U={id:"shadowmountplus",platform:"PS5",title:"ShadowMountPlus",tag:"v2",have:"v1",newer:true,asset:"a",pending_release:true,pending:{sha:D,v:"v2",why:"game-running"}};
PHB.items=[P2]; OUT.row=phbUpRowSay(U,P2); POSTS=[]; GETS=[]; TOASTS=[]; var done=false; phbUpOne(U).then(function(){ done=true; }); await advance(20000);
OUT.drawer={posts:POSTS.slice(), toast:TOASTS.slice(), done:done};
/* no game: the Update rule restarts, and nothing is deferred */
PHB.conGame=""; JOB={restart:"started",rid:3}; OUT.free=await press(smp());
"""


# THE ROW OF AN APP THAT IS STILL BEING COPIED (4.0.0): its download row is over, its copy is a row of its own.
WORKING = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5"; PHB.upsFor="ps5"; PHB.checking=false; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false; PHB.open=true;
var BOX1={id:"PPSA99810",kind:"homebrew",platform:"PS5",title:"PSBox",title_id:"PPSA99810",shape:"folder",_k:"b|x",
          con:{api:2,answered:true,held:true,installed:true,version:"v1.6.9",version_from:"taken"}};
var FTPI={id:"ftpsrv",kind:"payload",platform:"PS5",title:"FTP server",file:"ftpsrv.elf",_k:"f|x",
          con:{api:2,answered:true,held:true,running:true,version:"v2",version_from:"running"}};
PHB.items=[BOX1,FTPI];
var UB={id:"PPSA99810",platform:"PS5",title:"PSBox",have:"v1.6.9",tag:"v1.9.0",newer:true,asset:"a",url:"u"};
var UF={id:"ftpsrv",platform:"PS5",title:"FTP server",have:"v1",tag:"v2",newer:true,asset:"a",url:"u"};
function job(o){ var j={id:"j",lane:"mount",console:"ps5",title_id:"PPSA99810",state:"transferring"}; for(var k in o) j[k]=o[k]; return j; }
function fetchJob(o){ return job({lane:"fetch",console:"",title_id:"",phb:{item:"PPSA99810",platform:"PS5",targets:["ps5"]},state:(o&&o.state)||"transferring"}); }
var W={};
/* THE ROWS COME IN THE WAY THEY DO ON A REAL PAGE: pollQueue asks /api/queue (state.queue holds the page's own Sends). */
renderQueue=function(){};
__POLL__
async function poll(q){ api=function(u){ return Promise.resolve(u==="/api/queue"?{tasks:q}:{}); }; pollQueue(); for(var i=0;i<6;i++) await Promise.resolve(); }
async function ask(name,q){ await poll(q); W[name]=phbUpRowSay(UB,BOX1); }
await ask("none",[]); await ask("fetching",[fetchJob()]); await ask("copying",[fetchJob({state:"playable"}),job({})]);
await ask("over",[fetchJob({state:"playable"}),job({state:"playable"})]); await ask("failed",[job({state:"error"})]); await ask("held",[job({state:"held"})]);
await ask("submitted",[job({state:"submitted"})]);
await ask("other_consoles_own",[job({lane:"console-fetch",console:"ps5-b",title_id:"",phb:{item:"PPSA99810",platform:"PS5"}})]);
await ask("other_console",[job({console:"ps4"})]); await ask("other_item",[job({title_id:"PPSA00009"})]); await ask("pc_copy",[job({lane:"pc-copy"})]);
OUT.say=W;
var BOX=new FakeEl("div",""); DOM["#phbUps"]=BOX; DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
BOX.querySelectorAll=function(){ return []; };
var CHECKS=0, CK=null; phbCheck=function(){ CHECKS++; CK=deferred(); return CK.p; };
PHB.ups=[UB]; await poll([job({})]); phbWorkTick(); OUT.html=BOX._html||""; OUT.first=CHECKS;
phbWorkTick(); OUT.still=CHECKS; await poll([job({state:"playable"})]); OUT.gap=[phbUpRowSay(UB,BOX1).working]; phbWorkTick(); OUT.after=CHECKS;
OUT.gap.push(phbUpRowSay(UB,BOX1).working); phbWorkTick(); OUT.once=CHECKS; OUT.gap.push(phbUpRowSay(UB,BOX1).working);
CK.res(); await settle(); OUT.gap.push(phbUpRowSay(UB,BOX1).working===true);
/* ...one ends as one with a longer name begins, between two ticks */
var UL={id:"a-payload-with-a-long-name",platform:"PS5",title:"L",have:"v1",tag:"v2",newer:true,asset:"a",url:"u"};
PHB.ups=[UB,UL]; CHECKS=0; await poll([job({})]); phbWorkTick();
await poll([job({state:"playable"}),job({title_id:"",phb:{item:UL.id,platform:"PS5",targets:["ps5"]}})]); phbWorkTick(); OUT.swapped=CHECKS;
await advance(30000); OUT.gap.push(phbUpRowSay(UB,BOX1).working===true); CK.res(); await settle(); PHB.workKey="";
/* ...the row this page pressed itself keeps its button, and phbHoldPaint writes how far it is on it; its press over, the same
   button goes on as Working until the queue is done */
PHB.ups=[UB]; await poll([job({})]); PHB.hold={}; PHB.hold["u:PPSA99810|PS5"]={txt:"Working... 35%",until:Date.now()+60000};
phbUpsPaint(); OUT.own=BOX._html||""; PHB.hold={}; UB.why="republished"; phbUpsPaint(); OUT.rep_working=BOX._html||""; UB.why="";
PHB.hold["u:PPSA99810|PS5"]={txt:"Working... 35%",until:Date.now()+60000};
function goBtn(){ var b=new FakeEl("button",""); b.textContent="Update"; b.setAttribute("data-go","PPSA99810|PS5"); b.disabled=false; return b; }
var GB=goBtn(); BOX.querySelectorAll=function(){ return [GB]; };
phbHoldPaint(); OUT.held={txt:GB.textContent,dis:GB.disabled}; PHB.hold={}; phbHoldPaint(); OUT.let_go={txt:GB.textContent,dis:GB.disabled};
await poll([job({state:"playable"})]); phbHoldPaint(); OUT.free={txt:GB.textContent,dis:GB.disabled}; BOX.querySelectorAll=function(){ return []; };
/* ...and the tile of one that has caught up with the list: no newer version beside the one it runs */
PHB.ups=[UF]; OUT.caught=phbUpFor(FTPI); FTPI.con.version="v1"; OUT.behind=!!phbUpFor(FTPI); FTPI.con.version="v2";
UF.why="republished"; OUT.rep=!!phbUpFor(FTPI); UF.why=""; UF.pending_release=true; OUT.pend=!!phbUpFor(FTPI);
"""


def judge_working(o, en):
    w = o.get("say") or {}
    return [
        (all((w.get(k) or {}).get("working") is True and (w.get(k) or {}).get("button") is False for k in ("fetching", "copying")),
         "a row whose app is being downloaded or copied has no Update", {k: w.get(k) for k in ("fetching", "copying")}),
        (all((w.get(k) or {}).get("button") is True and not (w.get(k) or {}).get("working")
             for k in ("none", "over", "failed", "held", "submitted", "other_consoles_own", "other_console", "other_item", "pc_copy")),
         "...and it has one with nothing under way for it on that console", w),
        (en["phb_working"] in o.get("html", "") and "data-go" not in o.get("html", ""), "...the drawer says Working", o.get("html", "")[-400:]),
        (o.get("first") == 0 and o.get("still") == 0 and o.get("after") == 1 and o.get("once") == 1,
         "when it is over the list is asked again, once", (o.get("first"), o.get("still"), o.get("after"), o.get("once"))),
        ("data-up" in o.get("rep_working", "") and en["phb_upd_republished"] not in o.get("rep_working", ""),
         "a row that works does not say its version was published again", o.get("rep_working", "")[-300:]),
        (o.get("gap") == [True, True, True, False, False], "...and the row stays Working until that list is here, or half a minute", o.get("gap")),
        (o.get("swapped") == 1, "...also when one ends as another begins", o.get("swapped")),
        ('data-go="PPSA99810|PS5"' in o.get("own", "") and o.get("held") == {"txt": "Working... 35%", "dis": True},
         "a row pressed here keeps its button, which says how far it is", (o.get("held"), o.get("own", "")[-300:])),
        (o.get("let_go") == {"txt": en["phb_working"], "dis": True} and o.get("free") == {"txt": "Update", "dis": False},
         "...goes on as Working when the press is over and the copy is not, and is free after it", (o.get("let_go"), o.get("free"))),
        (o.get("caught") is None and o.get("behind") and o.get("rep") and o.get("pend"),
         "a tile that has caught up with the list shows no newer version", (o.get("caught"), o.get("behind"), o.get("rep"), o.get("pend"))),
    ]


def judge_defer(o, en):
    def m(k):
        return (o[k]["r"] or {}).get("message") or ""
    waits = "Waits for the game to close, then restarts the payload " + en["phb_upd_until_reboot"]
    p, d = o["held"]["posts"], o["drawer"]["posts"]
    q = _qs(p[0]["u"]) if p else {}
    return [
        (len(p) == 1 and p[0]["mark"] == "1" and q == {"name": "shadowmountplus", "stage": "0", "restart": "1", "defer": "1"}
         and m("held") == "On the PS5 - " + waits, "a restart a game holds back is left to the console: one marked POST with defer", (p, m("held"))),
        (m("now") == en["q_out_running"].replace("{console}", "PS5"), "...done at once when the game has closed", m("now")),
        ("Waits" not in m("no") and o["nocap"]["posts"] == [] and "Waits" not in m("nocap"),
         "...and a console that does not take it says what is left to do, as ever", (m("no"), m("nocap"))),
        (m("staged").endswith(" - " + waits) and not any("/api/engine/fetch" in u for u in o["staged"]["gets"]),
         "a release already on the console is not downloaded again for it", (m("staged"), o["staged"]["gets"])),
        (o["row"]["restarts"] is True and o["row"]["button"] is True and o["row"]["prints"] == "", "the drawer's row keeps its button", o["row"]),
        (len(d) == 1 and d[0]["mark"] == "1" and _qs(d[0]["u"]).get("defer") == "1" and _qs(d[0]["u"]).get("explicit") == "1"
         and o["drawer"]["toast"] and o["drawer"]["toast"][-1][0].endswith(waits), "...and its press hands the restart to the console", o["drawer"]),
        (o["free"]["posts"] == [] and o["stopped"]["posts"] == [], "nothing is deferred when nothing holds it, or nothing ran",
         (o["free"]["posts"], o["stopped"]["posts"])),
        (not any(o[k].get("bad") for k in ("held", "now", "no", "staged", "free")), "no GET carries defer (R14)", None),
    ]


READY = CHAIN_PRE + r"""
PHB.caps={};
async function say(x,j){ JOB=j||{}; return (await press(x)).r.message; }
OUT.before=await say(it("vi-patch",{game:{when:"before"},on_update:"stage"}));
OUT.running=await say(it("leo",{game:{when:"running"},on_update:"stage"}));
/* ...and one that cannot be stopped and goes on when its game is closed: off, it is sent before its game like the others; at work, only the
   console's next start takes the new copy */
var LZ={game:{when:"before",resident:true},on_update:"manual"}, LON=it("lpz",LZ), LB=it("lpz",LZ); LON.con.running=LB.con.running=true;
OUT.stays=[await say(it("lpz",LZ)), await say(LON), await say(LB,{staged_how:"boot"})];
OUT.jbBoot=await say(it("kstuff",{title:"kstuff",layer:"jailbreak",on_update:"stage"}),{staged_how:"boot"});
OUT.jb=await say(it("hen",{title:"HEN",layer:"jailbreak",on_update:"stage"}));
OUT.manual=await say(it("omnipad",{on_update:"manual"}));
OUT.stopped=await say(it("ftpsrv",{on_update:"restart"}));
OUT.get=(await press(it("ftpsrv",{on_update:"restart"}),null,true)).r.message;
/* a PS4's raw payload keeps its one name, in this app's folder and in GoldHEN's */
PHB.platform="PS4"; REL={tag:"v1.2.5",name0:"ps4debug-ng-1.2.5.bin"};
var B=it("ps4debug-ng",{platform:"PS4",file:"",file_as:"ps4debug-ng.bin",ext:".bin",asset:"ps4debug-ng",layer:"jailbreak"});
var b=await press(B); OUT.bin={f:b.gets.filter(function(u){ return u.indexOf("/api/engine/fetch")===0; })[0], m:b.r.message};
REL={tag:"v2",name0:"tool-ps4.elf"}; OUT.ps4=(await press(it("tool",{platform:"PS4"}))).r.message;
"""


def judge_ready(o, en):
    f = _qs(o["bin"]["f"] or "")
    return [
        (o["before"] == en["phb_upd_game_before"] and o["running"] == en["phb_upd_game_running"], "a game's payload: when to send it", (o["before"], o["running"])),
        (o["stays"] == [en["phb_upd_game_before"], en["phb_pending_console"], en["phb_upd_next_boot"].replace("{name}", "lpz").replace("{ver}", "v2")],
         "...and one that goes on when its game is closed, and cannot be stopped: when the console starts again", o["stays"]),
        (o["jbBoot"] == en["phb_upd_next_boot"].replace("{name}", "kstuff").replace("{ver}", "v2") and o["jb"] == en["phb_upd_ready_tile"],
         "the jailbreak layer: at the next boot, or from its tile", (o["jbBoot"], o["jb"])),
        (o["manual"] == en["phb_upd_switch_next_start"] and o["stopped"] == en["phb_upd_ready_next_start"],
         "one that is never restarted switches at its next start, as does a stopped one", (o["manual"], o["stopped"])),
        (o["get"].startswith(en["q_out_staged_idle"].replace("{console}", "PS5")), "Get more says where it is, as it did", o["get"]),
        (f.get("name") == "ps4debug-ng.bin" and f.get("pm") == "ps4debug-ng.bin", "a PS4's raw payload keeps its .bin name, one for every release", f),
        (o["ps4"] == en["phb_upd_ready_run"], "a PS4 payload starts when it is run", o["ps4"]),
    ]


WAITS = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.platform="PS5"; PHB.open=true; PHB.conGame="PPSA1";
var ROWS=[], ASKED=0, T=NOW; NET=function(u){ if(u.indexOf("/api/payloads/deferred")===0){ ASKED++; return ROWS===null?{}:{ok:true,until_reboot:true,rows:ROWS}; } return {ok:true,tasks:TQ}; };
var TQ=[]; var SMP={id:"shadowmountplus",kind:"payload",platform:"PS5",title:"ShadowMountPlus",file:"shadowmountplus.elf",con:{answered:true,held:true,running:true,version:"v1",pending:{sha:"",v:"v2",why:"game-running"}}};
var PK={id:"switchlauncher",kind:"homebrew",platform:"PS5",title:"SwitchLauncher",con:{answered:true,installed:true}}; PHB.items=[SMP,PK];
var U={id:"shadowmountplus",platform:"PS5",title:"ShadowMountPlus",tag:"v2",have:"v1",newer:true,asset:"a",pending_release:true,pending:{why:"game-running",v:"v2"}};
ROWS=[{stem:"shadowmountplus",action:"restart",acting:false},{stem:"switchlauncher",action:"pack",acting:false}];
await phbDeferredLoad("",true); await settle();
OUT.row=phbUpRowSay(U,SMP); OUT.tile=phbTileLine(SMP).sub; OUT.pack=phbTileLine(PK).sub;
OUT.mere=phbUpRowSay({id:"shadowmountplus",platform:"PS5",title:"ShadowMountPlus",tag:"v3",have:"v2",newer:true,asset:"a"},SMP);
OUT.q=qNextLine({lane:"console-fetch",platform:"PS5",phb:{item:"shadowmountplus",platform:"PS5",next:"after-game",steps:[]}});
await phbDeferredLoad(""); await phbDeferredLoad(""); OUT.asked=ASKED; NOW+=10001; await phbDeferredLoad(""); OUT.asked2=ASKED;
PHB.conGame=""; ROWS[0].acting=true; await phbDeferredLoad("",true); OUT.acting=phbTileLine(SMP).sub; OUT.idle=phbTileLine(PK).sub;
ROWS=null; await phbDeferredLoad("",true); OUT.gone=[PHB.deferred.length,phbUpRowSay(U,SMP).prints]; PHB.conGame="PPSA1"; OUT.gone2=phbUpRowSay(U,SMP).prints;
/* ---- a PC's row: its steps carry the sentence's key (G3) ---- */
PHB.onConsole=false; PHB.deferred=[]; state.onConsole=false;
function q(steps,per,next,o){ var tk={lane:"fetch",platform:"PS5",phb:{platform:"PS5",outcome:o||"staged",next:next||"",steps:steps,per:per||{}}}; return {n:qNextLine(tk), tip:qStepsTip(tk), out:qOutcomeLabel(tk), line:qStepsLine(tk)}; }
var LANG0=EN.phb_upd_waits_game; EN.phb_upd_waits_game="WARTET: {action}"; EN.phb_act_restarts="startet neu";
OUT.pcGame=q([{k:"deliver",state:"done"},{k:"restart",state:"queued",why:"game-running",say:"phb_upd_waits_game",args:{action:"restarts the payload",action_key:"phb_act_restarts"},msg:"Waits for the game to close, then restarts the payload (...)"}],{},"after-game");
EN.phb_upd_waits_game=LANG0; EN.phb_act_restarts="restarts the payload";
OUT.pcBusy=q([{k:"run",state:"queued",why:"busy",msg:"Waits for the console to finish what it is doing, then runs the installer once (...)"}]);
OUT.pcHere=q([{k:"restart",state:"queued",why:"pc-busy",msg:"Waits for the transfer to finish, then restarts the payload"}]);
OUT.pcOurs=q([{k:"restart",state:"queued",why:"busy",say:"phb_upd_ours_idle",args:{},msg:"x"}]);
OUT.pcReady=q([{k:"deliver",state:"done"}],{ps5:{ready:{say:"phb_upd_game_before",args:{},msg:"x"}}});
OUT.pcBoot=q([],{ps5:{ready:{say:"phb_upd_next_boot",args:{name:"Payload Manager",ver:"0.6.5"},msg:"x"}}},"next-boot");
OUT.pcNewer=q([{k:"deliver",state:"skipped",why:"pldmgr-not-newer",msg:"Payload Manager already runs this version or a newer one."}],{},"","skipped").out;
OUT.pcOld=q([{k:"deliver",state:"skipped",why:"need-shop-update",say:"phb_upd_need_shop_update",args:{console:"PS5"},msg:"x"}],{},"","skipped").out;
OUT.pcBare=q([{k:"deliver",state:"skipped",why:"x"}],{},"","skipped").out;
OUT.pcRun=q([{k:"run",state:"done"}]).line;
/* ---- a PC's restart press that waits ---- */
API=PC; PHB.base=PC; NET=function(){ return {ok:true,deferred:true,why:"game-running",say:"phb_upd_waits_game",args:{action:"restarts the payload",action_key:"phb_act_restarts"},message:"x"}; };
OUT.press=(await phbRestartCall(SMP,PC,false)).message;
/* ---- this app's own new build ---- */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.deferred=[{stem:"pkg-mutant-shop",action:"handover",acting:false}];
var OU={id:"pkg-mutant-shop",kind:"payload",platform:"PS5",file:"PKG-MUTANT-SHOP.elf",ours:true,con:{answered:true,held:true,running:true,version:"4.0.0"}};
OUT.hand=["PPSA1",""].map(function(g){ PHB.conGame=g; return [phbUpRowSay({id:OU.id,platform:"PS5",tag:"v4.0.1",have:"4.0.0",newer:true},OU).text,phbTileLine(OU).sub]; });
"""


def judge_waits(o, en):
    until = en["phb_upd_until_reboot"]
    g = "Waits for the game to close, then restarts the payload " + until
    return [
        (o["row"]["button"] is False and o["row"].get("text") == g and o["tile"] == g and o["q"] == g,
         "what the console finishes by itself is said in the drawer, on the tile and in the Queue, with nothing to press", (o["row"], o["tile"], o["q"])),
        (o["mere"]["button"] is True and o["mere"]["prints"] == "",
         "...a restart that waits with the copy that is there leaves a newer release its Update button", o["mere"]),
        (o["pack"] == "Waits for the game to close, then puts it in place " + until
         and o["idle"] == "Waits until the console is idle, then puts it in place " + until and o["acting"] == en["phb_upd_acting"],
         "...a data pack too, and while it is being done", (o["pack"], o["idle"], o["acting"])),
        (o["asked"] == 1 and o["asked2"] == 2, "...asked at most once in ten seconds", (o["asked"], o["asked2"])),
        (o["gone"] == [0, "q_next_after_game"] and o["gone2"] == "q_next_after_game", "a console without such a list has none (a PS4 answers {})", (o["gone"], o["gone2"])),
        (o["pcGame"]["n"] == "WARTET: startet neu " + until and "WARTET" in o["pcGame"]["tip"],
         "a PC's step is said by its key, in the reader's language", o["pcGame"]),
        (o["pcBusy"]["n"] == "Waits until the console is idle, then runs the installer once " + until
         and o["pcHere"]["n"] == "Waits until the console is idle, then restarts the payload" and o["pcOurs"]["n"] == en["phb_upd_ours_idle"],
         "...and what it waits for otherwise", (o["pcBusy"]["n"], o["pcHere"]["n"], o["pcOurs"]["n"])),
        (o["pcReady"]["n"] == en["phb_upd_game_before"] and o["pcBoot"]["n"] == "Payload Manager 0.6.5 starts at the next boot",
         "a copy that starts in its own way says when", (o["pcReady"]["n"], o["pcBoot"]["n"])),
        (o["pcNewer"] == "Payload Manager already runs this version or a newer one."
         and o["pcOld"] == en["phb_upd_need_shop_update"].replace("{console}", "PS5") and o["pcBare"] == en["q_out_failed"],
         "a row that had nothing to change says why, and is no failure", (o["pcNewer"], o["pcOld"], o["pcBare"])),
        (o["pcRun"].startswith("Run "), "its run is a step with a word", o["pcRun"]),
        (o["press"] == "ShadowMountPlus: " + g, "a Restart that waits says so", o["press"]),
        (o["hand"] == [[en["phb_upd_ours_idle"]] * 2] * 2,
         "this app's own new build waits for the console, never for a game - in the drawer and on the tile", o["hand"]),
    ]


REPUB = r"""
PHB.platform="PS4"; PHB.upsFor="c"; PHB.console="c"; PHB.onConsole=false; PHB.upsAnswered=true; PHB.conGame="";
DOM["#phbUps"]=new FakeEl("div","phbups"); DOM["#phbUpN"]=new FakeEl("span",""); DOM["#phbUpdrop"]=new FakeEl("div","");
PHB.items=[{id:"nanodns",platform:"PS4",kind:"payload",title:"nanoDNS",repo:"d/n"},{id:"pldmgr",platform:"PS4",kind:"payload",title:"Payload Manager",repo:"p/l",on_update:"self-update"}];
PHB.ups=[{id:"nanodns",platform:"PS4",title:"nanoDNS",tag:"0.4",have:"0.4",have_from:"bytes",newer:true,why:"republished",asset:"nanodns-ps4.elf"},
         {id:"pldmgr",platform:"PS4",title:"Payload Manager",tag:"0.6.5",have:"0.6.3",have_from:"pm-self",newer:true,why:"",asset:"p.elf",pending_release:true,pending:{v:"0.6.5",why:"next-boot"}}];
phbUpsPaint(); OUT.h=DOM["#phbUps"].innerHTML;
"""


# WHAT AN UPDATE OF AN ITEM CHANGES, in the catalogue's words (note_update): on the row's second line, whole in its tip.
UP_NOTE = r"""
PHB.platform="PS5"; PHB.upsFor="c"; PHB.console="c"; PHB.onConsole=false; PHB.upsAnswered=true; PHB.conGame="";
DOM["#phbUps"]=new FakeEl("div","phbups"); DOM["#phbUpN"]=new FakeEl("span",""); DOM["#phbUpdrop"]=new FakeEl("div","");
var N="restart the console once after an Update: it reads /data/x/y.elf, and starts it.";
function I(id,o){ var x={id:id,platform:"PS5",kind:"payload",title:id.toUpperCase(),repo:"a/"+id,note_update:N}; for(var k in (o||{})) x[k]=o[k]; return x; }
function U(id,o){ var x={id:id,platform:"PS5",title:id.toUpperCase(),tag:"2",have:"1",newer:true,why:"",asset:id+".elf",url:"u"}; for(var k in (o||{})) x[k]=o[k]; return x; }
PHB.items=[I("wk"),I("bare",{note_update:""}),I("again"),I("boot",{on_update:"self-update"}),I("cmp"),I("page")];
PHB.ups=[U("wk"),U("bare"),U("again",{tag:"1",why:"republished"}),U("boot",{pending_release:true,pending:{v:"2",why:"next-boot"}}),
         U("cmp",{newer:false,why:"cannot-compare"}),U("page",{newer:false,why:"cannot-compare",asset:""}),U("lost")];
function rows(){ var o={}; phbUpsPaint(); DOM["#phbUps"].innerHTML.split('<div class="ur').slice(1).forEach(function(h){ var n=/<span class="nm">([^<]*)</.exec(h), x=/<span class="nx" data-tip="([^"]*)">([^<]*)</.exec(h);
  if(n) o[n[1].toLowerCase()]=[x?x[2]:"",!!x && x[1]===x[2],/data-go=/.test(h)]; }); return o; }
OUT.pc=rows(); PROFILE.ps5=true; PHB.onConsole=true; OUT.tv=rows(); OUT.onTv=onTv();
"""


def judge_up_note(o, en):
    n = "Restart the console once after an Update: it reads /data/x/y.elf, and starts it."
    p = o["pc"]
    return [
        (p["wk"] == [n, True, True] and p["bare"] == ["", False, True] and p["lost"] == ["", False, True],
         "an item's own note is under its Update, whole in the tip - and only its own", p),
        (p["again"] == [en["phb_upd_republished"] + " \u00b7 " + n, True, True], "...after what the row says itself", p["again"]),
        (p["boot"][2] is False and "Restart the console once" not in p["boot"][0] and p["page"] == ["", False, False],
         "...never on a row with nothing to press", (p["boot"], p["page"])),
        (p["cmp"] == [n, True, True], "...and under 'Update to' as well", p["cmp"]),
        (o["onTv"] is True and o["tv"]["wk"][0] == "Restart the console once after an Update: it reads y.elf, and starts it.",
         "a television is shown no path in it", (o["onTv"], o["tv"]["wk"])),
    ]


# A FILE THE SCAN LISTS AND NO CONSOLE CAN START says what it is, in every place that says why there is nothing to press.
NOT_RUN = r"""
PHB.platform="PS4"; PHB.onConsole=false; PHB.console="c";
function R(w,c){ return {id:"x",kind:"payload",platform:"PS4",title:"x",file:"x.elf",here:true,have:true,runnable:false,why_not:w,con:c}; }
var CON={api:2,answered:true,held:true,running:false,version:""}, D={onCon:false,all:[],pin:null};
KEYS.concat([undefined,"","phb_of_a_newer_pc"]).forEach(function(w){
  OUT[String(w)]=[phbTileLine(R(w)).sub,phbTileLine(R(w,CON)).sub,phbWhyNot(R(w)),gameRow(R(w),D,"").more.join("|"),phbActs(R(w)).length];
});
"""


def pc_why_nots():
    """Every reason a PC's scan gives for a row it never runs, and its own English for it."""
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "companion"))
    import payloads as PY  # noqa: E402
    out = dict(PY.ELF_FAULTS.values())
    out.update({"phb_add_%s_payload" % a.lower(): "This is a %s payload - a %s cannot run it." % (a, b) for a, b in (("PS4", "PS5"), ("PS5", "PS4"))})
    return out


def judge_not_run(o, en, whys):
    plain = en["phb_not_runnable"]
    return [
        (len(whys) == 5 and all(en.get(k) == v for k, v in whys.items()), "the page has every reason a PC's scan gives, in the same words",
         [(k, en.get(k), v) for k, v in whys.items() if en.get(k) != v])] + [
        (o[k] == [v, v, v, v, 0], "a file that is never run says why: %s" % k, o[k]) for k, v in whys.items()] + [
        (all(o[k] == [plain] * 4 + [0] for k in ("undefined", "", "phb_of_a_newer_pc")),
         "...and one whose row names no reason, or one this page has no word for, is not recognised", [o[k] for k in ("undefined", "", "phb_of_a_newer_pc")]),
    ]


def judge_repub(o, en):
    h = o["h"]
    rows = {m.group(1): m.group(0) for m in re.finditer(r'<div class="ur[^"]*"[^>]*>(?:(?!<div class="ur).)*?<span class="nm"[^>]*>([^<]*)</span>(?:(?!<div class="ur).)*', h, re.S)}
    n, p = rows.get("nanoDNS", ""), rows.get("Payload Manager", "")
    return [
        ("→" not in n and en["phb_upd_republished"] in n and "data-go=" in n,
         "the same version published again is offered without an arrow to itself, and says what it is", n),
        ("Payload Manager 0.6.5 starts at the next boot" in p and "data-go=" not in p and "{" not in p,
         "Payload Manager's row names what starts at the next boot, with nothing to press", p),
    ]


LOAD_Q = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.platform="PS5"; PROFILE.platform="PS5"; PHB.conApi=2;
var MANY=[]; for(var i=0;i<60;i++) MANY.push({id:"p"+i,kind:"payload",platform:"PS5",file:"a-long-payload-name-p"+i+"x.elf"});
PHB.cat={items:MANY}; PHB.watchTids={}; for(i=0;i<16;i++) PHB.watchTids["PPSA"+(10000+i)]=1;
NET=function(){ return {ok:true,items:null,api:2,sig:"s",state:{}}; };
await phbLoad(false); OUT.full=urls()[0];
PHB.cat={items:MANY.slice(0,5)}; FETCHES=[]; await phbLoad(false); OUT.few=urls()[0];
"""


def judge_load_q(o):
    f, w = o["full"], o["few"]
    ft = f.split("tids=")[1].split("&")[0].split(",") if "tids=" in f else []
    return [
        (len(f) <= 1000 and "stems=" in f and all(re.match(r"^PPSA\d{5}$", x) for x in ft) and len(ft) < 16,
         "the console is asked in a request it reads whole: fewer watched titles when the stems are many, none cut short", (len(f), f[-120:])),
        (len(w.split("tids=")[1].split("&")[0].split(",")) == 16, "...and all of them when there is room", w),
    ]


def w4_400(page, html, en):
    """CONTRACT D3-D6, E5, E7.6, E7.12: what finishes an update on the console's own lane, and what a row says."""
    check("our own new build takes over", page, html, OURS, lambda o: judge_ours(o, en), [
        ("phbConsoleOurs", 'if(!phbCap(pin,"handover") ||', "if("),
        ("phbPost", '{method:"POST",headers:{"X-PMS-Request":"1"}}', '{method:"POST",headers:{}}'),
        ("phbOursWatch", "if(h && h.version && tag && phbVerSame(String(h.version),String(tag)))", "if(h && h.version)"),
        ("phbConsoleOurs", '    if(r && String(r.error||"")==="busy"){', "    if(false){"),
        ("phbConsoleOurs", '      if(String(w.handover||"")==="deferred"){', "      if(false){"),
        ("phbConsoleGet", "        if(it.ours) return phbConsoleOurs(it,b,s,rel,jsha);\n",
         '        if(it.ours) return {ok:true,message:t("phb_ours_downloaded"),tag:rel.tag};\n'),
    ])
    check("an installer's update is one run", page, html, RUN_ONCE, lambda o: judge_run_once(o, en), [
        ("phbConsoleGet", 'if(opt && opt.update && String(it.on_update||"").toLowerCase()==="run-once")', 'if(String(it.on_update||"").toLowerCase()==="run-once")'),
        ("phbConsoleRunOnce", 'if(!phbCap(pin,"run_once") ||', "if("),
        ("phbConsoleRunOnce", '    if(r && String(r.error||"")==="deferred" && r.deferred===true){', "    if(false){"),
        ("phbConsoleRunOnce", "{stem:stem,sha:sha}", "{stem:stem}"),
        ("phbConsoleRunOnce", "/^(too_many_waiting|load_refused|no_slot)$/.test(", "/^$/.test("),
        ("phbConsoleRunOnce", "    if(d && /^(too", "    if(/^(too"),
        ("phbWaits", '(why==="game-running")?"phb_upd_waits_game":"phb_upd_waits_idle"', '"phb_upd_waits_game"'),
    ])
    check("Payload Manager's own update", page, html, PM_SELF, lambda o: judge_pm_self(o, en), [
        ("phbConsoleGet", "        if(pmSelf) return phbConsolePldmgr(it,b,landas,rel,jsha,s);\n", ""),
        ("phbConsoleGet", "    if(pmSelf && api2 && con &&", "    if(false && api2 && con &&"),
        ("phbConsolePldmgr", "  if(!pin || !pin.caps || pin.caps.pldmgr_self===undefined)", "  if(false)"),
        ("phbConsolePldmgr", '    if(r && String(r.error||"")==="pldmgr-not-newer")', "    if(false)"),
        ("phbConsolePldmgr", '      if(w.state==="failed" && String(w.why||"")==="pldmgr-not-newer")', "      if(false)"),
        ("phbConsolePldmgr", '      if(String(r.pldmgr||"")==="kept")', "      if(false)"),
    ])
    check("a data pack", page, html, PACK, lambda o: judge_pack(o, en), [
        ("phbConsoleGet", '    if(it.pack_dir && String(a.name||"").toLowerCase().slice(-4)===".zip")\n      return phbConsolePack(it,a,rel,b,s,btn,label,onPct);\n', ""),
        ("phbConsolePack", '"&pack="+encodeURIComponent(phbPackSpec(it))+', ""),
        ("phbPackApp", "  return a?String(a.title||a.id):p;", "  return p;"),
        ("phbConsolePack", '        if(e==="deferred" && p.deferred===true){', "        if(false){"),
    ])
    check("a row that is being worked on", page, html, WORKING.replace("__POLL__", page.fn("pollQueue")), lambda o: judge_working(o, en), [
        ("phbUpRowSay", "  if(phbUpBusy(u,it)){ out.working=true; out.button=false; return out; }\n", ""),
        ("phbUpWorking", ' || tk.state==="held"', ""),
        ("phbUpWorking", "var q=allTasks()", "var q=state.queue||[]"),
        ("phbUpWorking", ' ||\n       tk.state==="submitted"', ""),
        ("phbUpWorking", "String(tk.console||\"\")===c && String(tk.title_id", "String(tk.title_id"),
        ("phbWorkTick", "  if(!ended.length) return phbUpsPaint();\n", "  return phbUpsPaint();\n"),
        ("phbWorkTick", "  if(!ended.length) return", "  if(k.length>=was.length) return"),
        ("phbWorkTick", '  PHB.endKeys=(PHB.endKeys||";")+ended.join(";")+";";\n', ""),
        ("phbWorkTick", "  setTimeout(seen,30000);", ""),
        ("phbWorkTick", "  phbCheck(false).then(seen,seen);", "  phbCheck(false);"),
        ("phbUpBusy", 'String(PHB.workKey||"").indexOf(k)>=0 || ', ""),
        ("phbHoldPaint", "    if(on) dis=true;\n", ""),
        ("phbUpsPaint", "if(rep && !nx && !say.working)", "if(rep && !nx)"),
        ("phbUpWorking", "(tk.console ? String(tk.console)===c : (!(p.targets&&p.targets.length) || p.targets.indexOf(c)>=0))",
         '(String(tk.console||"")===c || !(p.targets&&p.targets.length) || p.targets.indexOf(c)>=0)'),
        ("phbUpsPaint", 'say.working && !phbHolding("u:"+u.id+"|"+u.platform)', "say.working"),
        ("phbUpFor", "&& !phbVerSame(String(u.have||\"\"),String(u.tag))) ? null : u;", "&& false) ? null : u;"),
    ])
    check("a restart a game holds back", page, html, DEFER, lambda o: judge_defer(o, en), [
        ("phbConsoleDefer", '"&stage=0&restart=1&defer=1"', '"&stage=0&restart=1"'),
        ("phbConsoleGet", '(hw && phbCap(s,"defer"))', "(hw)"),
        ("phbConsoleGet", '(hw && phbCap(s,"defer"))', "(false)"),
        ("phbConsoleCurrent", '      if(!hb || !phbCap(pin,"defer")) return stay;', "      return stay;"),
        ("phbUpRowSay", "var later=PHB.onConsole && !!it", "var later=false && !!it"),
        ("phbRestartCall", '?"&defer=1":"";', '?"":"";'),
        ("phbHeldBack", '(w.why==="game-running"||w.why==="transfer-running")', "true"),
    ])
    check("where the new copy starts from next", page, html, READY, lambda o: judge_ready(o, en), [
        ("phbReadySaid", '  if(it.game && !stays) k=', '  if(false) k='),
        ("phbReadySaid", 'phbRunAgain(it,con)==="stays"', "false"),
        ("phbReadySaid", 'k=stays?"phb_pending_console":', "k="),
        ("phbReadySaid", '    if(how==="boot")', "    if(false)"),
        ("phbReadySaid", '  else if(on==="manual") k="phb_upd_switch_next_start";\n', ""),
        ("phbConsolePayloadEnd", '(upd && String(jj.outcome||"")==="staged")?', "(true)?"),
        ("phbConsoleGet", 'String(it.file_as||"")||(phbStem(a.name)+(bin?".bin":".elf"))', 'phbStem(a.name)+".elf"'),
        ("phbConsoleGet", '(plat==="PS4" && _pf.toLowerCase().slice(-4)===".bin")', "false"),
    ])
    check("what waits, said everywhere", page, html, WAITS, lambda o: judge_waits(o, en), [
        ("phbDeferredLoad", "(!now && Date.now()-(PHB.deferredAt||0)<10000)", "false"),
        ("phbDeferredLoad", "(j && j.rows instanceof Array)?j.rows:[]", "(j && j.rows)||PHB.deferred"),
        ("phbUpRowSay", "    if(df){ out.prints=", "    if(false){ out.prints="),
        ("phbUpRowSay", 'df.action==="restart" && !u.pending_release', "false"),
        ("phbTileLine", "  } else if((PHB.deferred||[]).length && PHB.onConsole && phbDeferredOf(it)){", "  } else if(false){"),
        ("phbDeferredOf", ".concat(phbKeysOf(it))", ""),
        ("qNextSaid", "    if(d) return phbDeferredSaid(d);\n", ""),
        ("phbDeferredSaid", '  if(d.acting) return t("phb_upd_acting");\n', ""),
        ("phbKeySaid", "a[n]=t(String(src[q]));", ""),
        ("qNextSaid", "  if(wait) return wait;\n", ""),
        ("qRowReady", "if(per.hasOwnProperty(k) && per[k] && !out.ready)", "if(false)"),
        ("qOutcomeLabel", '    if(o==="skipped" && !own){', "    if(false){"),
        ("phbStepWaits", '  if(s.why==="pc-busy") return', "  if(false) return"),
        ("phbRestartCall", '        if(ws) r.message=title+": "+ws;\n', ""),
        ("phbWaits", '  if(action==="handover") return t("phb_upd_ours_idle");\n', ""),
    ])
    check("the question a load asks", page, html, LOAD_Q, judge_load_q, [
        ("phbLoad", '      while(wt.length && (qs+"&tids="+wt.map(encodeURIComponent).join(",")).length>900) wt.pop();\n', ""),
    ])
    check("the same version again, and Payload Manager's row", page, html, REPUB, lambda o: judge_repub(o, en), [
        ("phbUpsPaint", '    var rep=(u.why==="republished" && !u.fresh);\n', "    var rep=false;\n"),
        ("phbUpsPaint", 'tsub(say.prints,{name:String(u.title||u.id),ver:String(say.v||"")})', "t(say.prints)"),
    ])
    check("what an Update of this one changes", page, html, UP_NOTE, lambda o: judge_up_note(o, en), [
        ("phbUpsPaint", 'var nu=say.button?phbUpNote(it0):"";', 'var nu="";'),
        ("phbUpsPaint", 'var nu=say.button?phbUpNote(it0):"";', "var nu=phbUpNote(it0);"),
        ("phbUpsPaint", 'nx=nx?nx+" \\u00b7 "+nu:nu;', "nx=nu;"),
        ("phbUpsPaint", '(take?phbUpNote(phbItemFor(u.id,u.platform)):"")', '""'),
        ("phbUpsPaint", '(take?phbUpNote(phbItemFor(u.id,u.platform)):"")', "phbUpNote(phbItemFor(u.id,u.platform))"),
        ("phbUpNote", "phbNeedsText({needs:it.note_update})", "it.note_update"),
    ])
    try:
        whys = pc_why_nots()
    except Exception as e:  # noqa: BLE001
        return ok(False, "companion/payloads.py imports, for the reasons a scan gives", repr(e))
    check("a file no console can start", page, html, "var KEYS=" + json.dumps(sorted(whys)) + ";\n" + NOT_RUN, lambda o: judge_not_run(o, en, whys), [
        ("phbNotRun", 'phbWhyText({why:it.why_not})||t("phb_not_runnable")', 't("phb_not_runnable")'),
        ("phbNotRun", 'phbWhyText({why:it.why_not})||t("phb_not_runnable")', 't(it.why_not)'),
        ("phbTileLine", "    if(it.runnable===false) out.sub=phbNotRun(it);\n", '    if(it.runnable===false) say("phb_not_runnable");\n'),
        ("phbTileLine", "why. */\n    out.sub=phbNotRun(it);\n", 'why. */\n    say("phb_not_runnable");\n'),
        ("phbWhyNot", "return phbNotRun(it);", 'return t("phb_not_runnable");'),
        ("gameRow", "out.more.push(phbNotRun(it));", 'out.more.push(t("phb_not_runnable"));'),
    ])


# =================================================================================================
# 4.0.0: A CONSOLE INSTALLS ONE THING AT A TIME, A PC WORKS ON TWO, AND A PRESS SAYS HOW IT ENDED
# =================================================================================================
# "Update all" on a console's own page, the page's real code against a stand-in with the two servers' rules: one download at
# a time, one install at a time - the next is refused outright - and an accepted install goes on for minutes.
UPD_ALL_CON = r"""
async function run(plat,busy,ms,o){
  o=o||{};
  API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.platform=plat; PHB.console="c"; PHB.upsFor="c"; PHB.open=true; PHB.conApi=1;
  PHB.caps={}; PHB.tls="ok"; PHB.hbDir="/data/pkg-mutant-shop/homebrews"; PHB.hold={}; PHB.gh={}; TOASTS=[]; FETCHES=[];
  var D=Array(65).join("d"), JOB={id:0,state:"idle"}, INST=null, REFUSED=0, DONE=[], SAW={}, ORDER=[];
  function tick(){ if(JOB.state==="downloading" && NOW>=JOB.end) JOB.state="done"; if(INST && NOW>=INST.end){ DONE.push(INST.name); INST=null; } }
  function q(u,n){ var m=new RegExp("[?&]"+n+"=([^&]*)").exec(u); return m?decodeURIComponent(m[1]):""; }
  NET=function(u,op){ var p=u.split("?")[0]; tick();
    if(p==="/api/payloads/upstream"){ var it=PHB.items.filter(function(x){ return x.repo===q(u,"repo"); })[0]; ORDER.push("read "+it.id); return {ok:true,tag:"v2",assets:[{name:it.asset+it.ext,url:"http://gh/"+it.id,size:10,digest:D}]}; }
    if(p==="/api/engine/fetch"){ if(JOB.state==="downloading") return {ok:false,error:"a download is already running - let it finish first"};
      JOB={id:JOB.id+1,state:"downloading",end:NOW+8000,name:q(u,"name")}; return {ok:true,job_id:JOB.id}; }
    if(p==="/api/download/status") return {ok:true,job_id:JOB.id,state:JOB.state,pct:50,total:10,done:NOW,msg:"Downloaded",outcome:/elf$/.test(JOB.name)?"staged":"downloaded",sha:D};
    if(p==="/api/install" && op.method==="POST"){ var b=JSON.parse(op.body); if(o.refuse && b.name===o.refuse){ ORDER.push("refused"); return {ok:false,error:"Close the app first."}; }
      if(INST){ REFUSED++; return busy; } INST={name:b.name,end:NOW+ms}; ORDER.push("install "+b.name); return {ok:true,message:"Installing"}; }
    if(p==="/api/install/status") return {ok:true,active:!!INST};
    if(p==="/api/payloads") return {ok:true,items:null,api:1,sig:"x"+NOW,state:{}};
    return {}; };
  function it(id,kind){ return {id:id,kind:kind,platform:plat,title:id,asset:id,ext:kind==="payload"?".elf":".pkg",repo:"x/"+id,_k:id+"|",here:false,title_id:kind==="payload"?"":"ABCD0000"+id.length,con:null}; }
  PHB.items=[it("ftpsrv","payload"),it("First","homebrew"),it("Second1","homebrew"),it("Third22","homebrew")];
  PHB.ups=PHB.items.map(function(x){ return {id:x.id,platform:plat,title:x.title,have:"v1",tag:"v2",newer:true,asset:"a"}; });
  DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
  phbCheck=function(){ return Promise.resolve(); }; phbLoad=function(){ return Promise.resolve(); };
  phbUpsPaint(); DOM["#phbUps"].querySelector("#phbUpAll").onclick();
  /* the panel's own poll, with its watchdog over what is held */
  for(var i=0;i<(o.min||30)*2;i++){ await advance(30000); tick(); phbHoldSweep(); var h=PHB.hold||{}; for(var k in h) SAW[h[k].txt]=1; if(!Object.keys(h).length && !INST) break; }
  return {done:DONE, refused:REFUSED, toasts:TOASTS.map(function(x){ return x[0]; }), saw:Object.keys(SAW), held:Object.keys(PHB.hold||{}), order:ORDER};
}
OUT.ps4=await run("PS4",{ok:false,busy:true,error:"An install is already running on this PS4"},60000);
OUT.ps5=await run("PS5",{ok:false,error:"an install is already running"},60000);
/* ...each takes seventy minutes: nothing is let go of as a press that never came back */
OUT.slow=await run("PS4",{ok:false,busy:true,error:"An install is already running on this PS4"},70*60000,{min:500});
/* ...and any other refusal is the answer, at once */
OUT.other=await run("PS4",{ok:false,busy:true,error:"An install is already running on this PS4"},60000,{refuse:"Second1"});
/* ---- a console that went away while a press waited for its turn is said so in minutes, not in hours ---- */
var N=0, FREE=null; NET=function(u,op){ if(op.method==="POST") return {ok:false,busy:true,error:"x"}; N++; return {__reject:"timed out"}; };
var T0=NOW, GONE=null; phbInstallAsk("",{},function(){}).then(function(r){ GONE=[(NOW-T0)/60000,r]; },function(){ GONE=[(NOW-T0)/60000,"rejected"]; });
NET=(function(n){ var first=true; return function(u,op){ if(op.method==="POST"){ if(first){ first=false; return {ok:false,busy:true,error:"x"}; } return {__reject:"timed out"}; } return n(u,op); }; })(NET);
await advance(20*60000); OUT.gone=GONE;
/* ---- one that says it is free and refuses all the same is asked four times, and its own words are the answer ---- */
var ASKED=0, HELD=null; NET=function(u,op){ if(op.method==="POST"){ ASKED++; return {ok:false,busy:true,error:"Another app holds the installer"}; } return {ok:true,active:false}; };
T0=NOW; phbInstallAsk("",{},function(){}).then(function(r){ HELD=[ASKED,r.error,(NOW-T0)/60000]; }); await advance(10*60000); OUT.holds=HELD||[ASKED,"still asking",10];
/* ---- a tile's own Install: the words while it waits, and it is still at work when a press that never came back is let go of ---- */
var P={id:"app",kind:"homebrew",platform:"PS4",shape:"pkg",title:"App",title_id:"ABCD00010",file:"app.pkg",here:true,installed:false,_k:"app|",con:null}, B=tile(), FREE_AT=NOW+50*60000, TOOK=0;
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.platform="PS4"; PHB.conApi=1; PHB.items=[P]; PHB.busy={}; PHB.busyAt={}; PHB.hold={}; TOASTS=[];
NET=function(u,op){ if(u==="/api/install" && op.method==="POST"){ if(NOW<FREE_AT) return {ok:false,busy:true,error:"An install is already running on this PS4"}; TOOK++; return {ok:true,message:"Installing App"}; }
  if(u==="/api/install/status") return {ok:true,active:NOW<FREE_AT}; return {ok:true,unchanged:true}; };
phbDo(P,B,"install",false); for(var m=0;m<41;m++){ await advance(60000); phbHoldSweep(); if(m===5) OUT.tileSays=[phbBusyOf(P),B.parts.m.innerHTML]; }
OUT.tileWait=[phbBusyOf(P),TOASTS.slice(),TOOK]; await advance(12*60000); OUT.tileEnd=[phbBusyOf(P),TOASTS.slice(),TOOK];
"""


def judge_upd_all_con(o, en):
    three = ["First", "Second1", "Third22"]
    turn = en["phb_waiting_turn"]
    out = []
    for k in ("ps4", "ps5"):
        r = o[k]
        out.append((r["done"] == three and r["toasts"][-1] == "4 taken" and not any("already running" in t for t in r["toasts"]),
                    "Update all on a %s installs every package, one after another" % k.upper(), r))
        out.append((turn in r["saw"] and r["held"] == [], "...and says that one waits for its turn", r["saw"]))
    out += [
        (o["slow"]["done"] == three and o["slow"]["toasts"][-1] == "4 taken" and en["phb_gave_up"] not in o["slow"]["toasts"],
         "...for hours, and no press is let go of as one that never came back", o["slow"]),
        (o["other"]["done"] == ["First", "Third22"] and o["other"]["order"].count("refused") == 1 and "Close the app first." in o["other"]["toasts"] and o["other"]["toasts"][-1] == "3 taken",
         "...and a refusal that is not about the turn is said at once", o["other"]),
        (o["gone"] is not None and o["gone"][0] < 10, "a console that went away is not waited for", o["gone"]),
        (o["holds"][:2] == [4, "Another app holds the installer"] and o["holds"][2] < 1,
         "...and one that is free and refuses all the same is asked four times, then its own words are the answer", o["holds"]),
        (o["tileSays"] == [turn, turn], "a tile's own Install that waits for its turn says so", o["tileSays"]),
        (o["tileWait"] == [turn, [], 0] and o["tileEnd"] == [0, [["Installing App", "ok"]], 1],
         "...is still at work after forty minutes of it, and is installed when its turn comes", (o["tileWait"], o["tileEnd"])),
    ]
    return out


# What an app is installed with waits for the app's own install: it is not even read before that is over.
PARTNER_WAIT = CHAIN_PRE + r"""
var M=it("rarch-cores",{kind:"homebrew",title:"RArch cores",asset:"cores",ext:".pkg",title_id:"BGEN00071",con:null}), LEFT=NOW+120000, SEEN=[];
REL.name="cores.pkg"; ANS["/api/install/status"]=function(){ return {ok:true,active:NOW<LEFT}; };
ANS["/api/payloads/upstream"]=function(){ SEEN.push(["read",NOW>=LEFT]); return {ok:true,tag:"v2",assets:[{name:"cores.pkg",url:"http://gh/a",size:10,digest:D}]}; };
ANS["/api/install"]=function(){ SEEN.push(["install",NOW>=LEFT]); return {ok:true}; };
phbLoad=function(){ return Promise.resolve(); }; phbCheck=function(){ return Promise.resolve(); };
phbConsoleWith([M],"",{hbDir:"/d",api:1,caps:{},tls:"ok",onConsole:true},0); await advance(100000); OUT.before=SEEN.slice(); await advance(120000); OUT.after=SEEN.slice(); OUT.toast=TOASTS.slice();
"""


def judge_partner_wait(o, en):
    return [(o["before"] == [] and o["after"] == [["read", True], ["install", True]] and o["toast"] == [[en["phb_with_ok"].replace("{name}", "RArch cores"), "ok"]],
             "a partner is read, fetched and installed once its front end's install is over", o)]


# A row of the PC's queue that waits its turn - the PC works on as many things at once as its user set - answers the same
# thing for as long as it waits, and says so.
TURN = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.platform="PS5"; PHB.open=true;
var ST={}, T0=0; NET=function(u,o){ if(u.indexOf("/api/payloads/update")>0 && (o.method==="POST")) return {ok:true,job_id:"job-7",lane:"fetch"};
  if(u.indexOf("/api/download/status")>0) return Object.assign({ok:true,job_id:"job-7"},ST); return {ok:true,items:[],tasks:[]}; };
phbCheck=function(){ return Promise.resolve(); }; phbLoad=function(){ return Promise.resolve(); };
async function go(min,wait){
  ST={state:"downloading",pct:0,done:0,total:0,msg:"Queued",waiting:wait}; PHB.hold={}; TOASTS=[]; var r="pending", says={}; T0=NOW;
  phbUpOne({id:"smp",platform:"PS5",title:"ShadowMountPlus"}).then(function(v){ r=[v,Math.round((NOW-T0)/60000)]; });
  for(var i=0;i<min && r==="pending";i++){ await advance(60000); phbHoldSweep(); var h=(PHB.hold||{})["u:smp|PS5"]; if(h) says[h.txt]=1; }
  var mid=r; ST={state:"done",pct:100,msg:"ShadowMountPlus is running on the PS5.",result:{ok:true,outcome:"running",message:"ShadowMountPlus is running on the PS5."}}; await advance(5000);
  return {mid:mid, r:r, says:Object.keys(says), toasts:TOASTS.slice()};
}
OUT.ten=await go(10,true); OUT.long=await go(290,true); OUT.stuck=await go(10,undefined);
"""


def judge_turn(o, en):
    done = [["ShadowMountPlus is running on the PS5.", "ok"]]
    return [
        (o["ten"]["mid"] == "pending" and o["ten"]["r"][0] is True and o["ten"]["toasts"] == done and o["ten"]["says"] == [en["phb_waiting_turn"]],
         "a row that waits its turn for ten minutes is waited for, and says so", o["ten"]),
        (o["long"]["mid"] == "pending" and o["long"]["r"][0] is True and o["long"]["toasts"] == done, "...for hours behind two big installs", o["long"]),
        (o["stuck"]["r"][0] is False and o["stuck"]["mid"][1] <= 3 and o["stuck"]["toasts"] == [[en["phb_stalled"], "err"]],
         "...and one that is at work and does not move is still said to be stuck", o["stuck"]),
    ]


# HOW A PRESS ENDED is the row's final answer - {ok, outcome, message, error_code, per} - and not the download's.
FINAL = CHAIN_PRE + r"""
var ST={}, GNET=NET; phbCheck=function(){ return Promise.resolve(); }; phbLoad=function(){ return Promise.resolve(); };
function pc(){ API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.platform="PS5"; PHB.upsFor="ps5"; PHB.hold={}; TOASTS=[];
  NET=function(u,o){ if(/\/api\/payloads\/(update|get)$/.test(u) && o.method==="POST"){ var id=JSON.parse(o.body).id; return {ok:true,job_id:"job-"+id,lane:"fetch"}; }
    var m=/job=job-(\w+)/.exec(u); if(m) return Object.assign({ok:true,job_id:"job-"+m[1],name:m[1]},ST[m[1]]||ST.x); return {ok:true,items:[],tasks:[]}; }; }
async function up(st){ pc(); ST={x:st}; var r="pending"; phbUpOne({id:"x",platform:"PS5",title:"X"}).then(function(v){ r=v; }); await advance(5000); return [r,TOASTS.slice()]; }
var OLDSHOP={ok:true,outcome:"skipped",error_code:"need-shop-update",message:"Update PKG MUTANT SHOP on the PS5 first - the one there cannot place Payload Manager.",per:{}};
OUT.skip=await up({state:"done",msg:OLDSHOP.message,result:OLDSHOP});
EN.phb_upd_need_shop_update="ZUERST {console}"; OUT.skipKey=await up({state:"done",msg:"x",result:{ok:true,outcome:"skipped",say:"phb_upd_need_shop_update",args:{console:"PS5"},message:"english"}});
OUT.pack=await up({state:"error",msg:"ProsperoEden is not installed on this PS5.",result:{ok:false,outcome:"failed",error_code:"no-app",message:"ProsperoEden is not installed on this PS5."}});
OUT.copy=await up({state:"error",msg:"m",result:{ok:false,outcome:"failed",message:"The payload could not be copied into Payload Manager's folder. Check the console has free space and send it again."}});
OUT.wait=await up({state:"done",msg:"Downloaded and delivered.",result:{ok:true,outcome:"delivered",message:"Waits for the game to close, then restarts it"}});
/* a PC before 4.0.0: its result is the download's own answer */
OUT.older=await up({state:"error",msg:"Downloaded, but it could not be delivered - see the steps.",result:{ok:true,message:"X is already on this PC."}});
OUT.olderOk=await up({state:"done",msg:"Downloaded and delivered.",result:{ok:true,message:"X is already on this PC."}});
/* Update all counts what was taken */
pc(); ST={a:{state:"done",msg:"m",result:{ok:true,outcome:"staged",message:"A is there"}}, b:{state:"done",msg:"m",result:OLDSHOP}, c:{state:"error",msg:"m",result:{ok:false,message:"C failed"}}};
PHB.items=[]; PHB.ups=["a","b","c"].map(function(i){ return {id:i,platform:"PS5",title:i,have:"1",tag:"2",newer:true,asset:"a"}; });
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span",""); phbUpsPaint(); DOM["#phbUps"].querySelector("#phbUpAll").onclick(); await advance(20000); OUT.all=TOASTS.slice();
/* Get more reads the same answer */
pc(); ST={x:{state:"done",msg:"m",result:OLDSHOP}}; phbGetOne("x|PS5"); await advance(5000); OUT.get=TOASTS.slice();
/* ...and a console's own lane: what Payload Manager already runs was not taken either */
NET=GNET; API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.caps={pldmgr_self:1}; PHB.hold={}; TOASTS=[]; REL={tag:"0.6.5",name:"pldmgr_v0.6.5.elf"};
JOB={outcome:"downloaded",why:"pldmgr-self"}; ANS["/api/payloads/apply"]={ok:false,error:"pldmgr-not-newer",detail:"Payload Manager already runs this version or a newer one."};
PHB.items=[it("pldmgr",{title:"Payload Manager",on_update:"self-update"})]; var cr="pending"; phbUpOne({id:"pldmgr",platform:"PS5",title:"Payload Manager",tag:"0.6.5"}).then(function(v){ cr=v; }); await advance(20000); OUT.con=[cr,TOASTS.slice()];
"""


def judge_final(o, en):
    old = "Update PKG MUTANT SHOP on the PS5 first - the one there cannot place Payload Manager."
    return [
        (o["skip"] == [False, [[old, "warn"]]], "a console where nothing was changed: its own sentence, as a warning, and not taken", o["skip"]),
        (o["skipKey"] == [False, [["ZUERST PS5", "warn"]]], "...in the reader's language when the answer names its key", o["skipKey"]),
        (o["pack"] == [False, [["ProsperoEden is not installed on this PS5.", "err"]]] and o["copy"][0] is False and "Check the console has free space" in o["copy"][1][0][0],
         "a delivery that failed says why it did", (o["pack"], o["copy"])),
        (o["wait"] == [True, [["Waits for the game to close, then restarts it", "ok"]]], "one that waits says what for, not 'delivered'", o["wait"]),
        (o["older"] == [False, [["Downloaded, but it could not be delivered - see the steps.", "err"]]] and o["olderOk"] == [True, [["Downloaded and delivered.", "ok"]]],
         "an older PC's failed delivery is never 'already on this PC' in red", (o["older"], o["olderOk"])),
        (["1 taken", "ok"] in o["all"] and [old, "warn"] in o["all"] and ["C failed", "err"] in o["all"], "Update all counts what was taken", o["all"]),
        (o["get"] == [[old, "warn"]], "Get more says the same", o["get"]),
        (o["con"] == [False, [["Payload Manager already runs this version or a newer one.", "warn"]]], "...and so does a console's own page", o["con"]),
    ]


# THE TWO LINES OF A QUEUE ROW, for each kind of payload. The rows are the PC's own (companion/server.py _run_fetch over
# _payloads_deliver), with what a row does not need left out: where it is on the first line, how it starts on the second.
def _qrow(how, nxt="", ready=None, steps=(), outcome="staged", per=None, targets=("ps5",), **kw):
    one = {"outcome": outcome, "next": nxt, "staged_how": how, "helper": ""}
    if ready:
        one["ready"] = {"say": ready[0], "args": ready[1] if len(ready) > 1 else {}, "msg": ready[2] if len(ready) > 2 else "english"}
    return {"lane": "fetch", "state": "playable",
            "phb": dict({"platform": "PS5", "targets": list(targets), "outcome": outcome, "staged_how": how, "next": nxt, "per": per or {"ps5": one},
                         "steps": [{"k": "download", "state": "skipped", "msg": "Already on this PC"}, {"k": "deliver", "state": "done", "console": "ps5"}] + list(steps)}, **kw)}


def _crow(outcome, how, steps, mirror=False):
    """A console's own finished download, as both consoles' /api/queue sends it - and as a PC's mirror of it."""
    return dict({"lane": "console-fetch", "id": "ps5-dl-7" if mirror else "console-dl-7", "platform": "PS5", "state": "playable",
                 "phb": {"item": "x", "platform": "PS5", "tag": "v2", "outcome": outcome, "staged_how": how, "next": "",
                         "steps": [{"k": "download", "state": "done"}] + [{"k": k, "state": "done"} for k in steps]}},
                **({"console": "ps5"} if mirror else {}))


_NOT_LISTED = "The new copy is in its folder, but Payload Manager does not list it yet."
_NEED = {"k": "deliver", "state": "skipped", "why": "need-shop-update", "console": "ps5b", "say": "phb_upd_need_shop_update", "args": {"console": "Living room"}, "msg": "x"}
_NEWER = {"k": "deliver", "state": "skipped", "why": "pldmgr-not-newer", "console": "ps5b", "msg": "Payload Manager already runs this version or a newer one."}
_PM = {"outcome": "staged", "next": "", "staged_how": "boot", "helper": "", "ready": {"say": "phb_upd_next_boot", "args": {"name": "Payload Manager", "ver": "v0.6.5"}, "msg": "x"}}
_SKIP = {"outcome": "skipped", "next": "", "staged_how": "", "helper": ""}
QROWS = {
    "manual, running": (_qrow("idle", "restart-console", ["phb_upd_switch_next_start"], [{"k": "restart", "state": "skipped", "why": "manual", "console": "ps5"}]),
                        "On the PS5", "Ready - it switches the next time it is started"),
    "manual, stopped": (_qrow("idle", "", ["phb_upd_switch_next_start"]), "On the PS5", "Ready - it switches the next time it is started"),
    "our shop, the console at work": (_qrow("idle", "", None, [{"k": "restart", "state": "queued", "why": "busy", "say": "phb_upd_ours_idle", "args": {}, "console": "ps5"}]),
                                      "On the PS5", "The new build is ready - it takes over when the console is idle"),
    "stopped": (_qrow("idle", "", ["phb_upd_ready_next_start"]), "On the PS5", "Ready - it starts the next time it is started"),
    "a HEN that runs": (_qrow("idle", "restart-console", None, [{"k": "restart", "state": "skipped", "why": "never", "console": "ps5"}]),
                        "On the PS5", "Restart the console, then start it"),
    "a HEN that runs, with the tile's word": (_qrow("idle", "restart-console", ["phb_upd_ready_tile"]), "On the PS5", "Restart the console, then start it"),
    "a HEN in the autoload": (_qrow("boot", "next-boot", ["phb_upd_next_boot", {"name": "OnionHEN", "ver": "v2"}]), "On the PS5", "OnionHEN v2 starts at the next boot"),
    "a HEN that does not run": (_qrow("idle", "", ["phb_upd_ready_tile"]), "On the PS5", "Ready - start it from its tile when you want it"),
    "a game holds it, an older console": (_qrow("idle", "after-game", None, [{"k": "restart", "state": "skipped", "why": "game-running", "msg": "A game is running", "console": "ps5"}]),
                                          "On the PS5", "Close the game, then press Run on the payload's tile"),
    "a restart that did not come back": (_qrow("idle", "", None, [{"k": "restart", "state": "error", "why": "did-not-come-back", "console": "ps5"}]),
                                         "On the PS5 - start it from its tile", ""),
    "an installer nobody ran": (_qrow("installer", "", None, [{"k": "run", "state": "error", "why": "load_refused", "console": "ps5"}]),
                                "On the PS5 - run it once, then restart the console", ""),
    "an installer, and the console to restart": (_qrow("installer", "restart-console"), "On the PS5 - run it once, then restart the console", "Restart the console, then start it"),
    "two PS5s, one with an older shop": (_qrow("boot", "", None, [_NEED], per={"ps5": _PM, "ps5b": _SKIP}, targets=("ps5", "ps5b")),
                                         "On the PS5", "Payload Manager v0.6.5 starts at the next boot · Update PKG MUTANT SHOP on the Living room first - the one there cannot do this"),
    "two PS5s, one that runs it already": (_qrow("boot", "", None, [_NEWER], per={"ps5": _PM, "ps5b": _SKIP}, targets=("ps5", "ps5b")),
                                           "On the PS5", "Payload Manager v0.6.5 starts at the next boot · Living room: Payload Manager already runs this version or a newer one."),
    "two PS5s, both": (_qrow("boot", "", None, (), per={"ps5": _PM, "ps5b": _PM}, targets=("ps5", "ps5b")),
                       "On the PS5, Living room", "Payload Manager v0.6.5 starts at the next boot"),
    "placed, and not listed yet": (_qrow("", "", ["", {}, _NOT_LISTED], [{"k": "restart", "state": "error", "why": "not-pending", "console": "ps5", "msg": _NOT_LISTED}], "delivered"),
                                   "On the PS5", _NOT_LISTED),
    "a word this page has no key for": (_qrow("idle", "", ["phb_of_a_newer_pc", {}, "It starts at noon"]), "On the PS5", "It starts at noon"),
    "a console's own: an installer that ran once": (_crow("delivered", "", ["stage", "run"]), "On the PS5", ""),
    "a console's own: restarted": (_crow("running", "", ["stage", "restart"]), "Running on the PS5", ""),
    "a console's own: in the autoload": (_crow("staged", "boot", ["stage"]), "On the PS5 - it starts at the next boot", ""),
    "a PC's mirror: an installer that ran once": (_crow("delivered", "", ["stage", "run"], True), "On the PS5", ""),
    "a PC's mirror: restarted": (_crow("running", "", ["stage", "restart"], True), "Running on the PS5", ""),
    "a PC's mirror: in the autoload": (_crow("staged", "boot", ["stage"], True), "On the PS5 - it starts at the next boot", ""),
    "both were left as they were": (_qrow("", "", None, [_NEED], "skipped", {"ps5": _SKIP, "ps5b": _SKIP}, ("ps5", "ps5b")),
                                    "Update PKG MUTANT SHOP on the Living room first - the one there cannot do this", ""),
}
QLINES = r"""
state.consoleById={ps5:{id:"ps5",name:"PS5",platform:"ps5"},ps5b:{id:"ps5b",name:"Living room",platform:"ps5"}}; PHB.deferred=[];
Object.keys(ROWS).forEach(function(k){ OUT[k]=[qOutcomeLabel(ROWS[k]),qNextLine(ROWS[k])]; });
"""


def judge_qlines(o):
    return [(o.get(k) == [a, b], "a Queue row's two lines: %s" % k, o.get(k)) for k, (_r, a, b) in QROWS.items()]


# A DOUBLE CLICK IS ONE PRESS. Whatever asks stands where the pointer is: a press 0.1 s later is the same one, a press a second
# later is the answer. Each question there is, with both.
TWICE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.platform="PS5"; PHB.open=true;
var EV={preventDefault:function(){},stopPropagation:function(){}}, SENT=[], ANS={ok:true,message:"Sent"};
NET=function(u,o){ var p=pathOf(u); if(/^\/api\/payloads\/(run|send|install|restart|get)\b/.test(p) && o.method==="POST"){ SENT.push(p.split("?")[0].slice(14)+" "+o.body); return (typeof ANS==="function")?ANS(JSON.parse(o.body)):ANS; } return {ok:true,unchanged:true}; };
function item(o){ var x={id:"x",title:"X",kind:"payload",platform:"PS5",file:"x.elf",here:true,have:true,live:false,_k:"x|x",con:{api:2,answered:true,held:true,running:false,version:"1",version_from:"payload-manager"}}; for(var k in (o||{})) x[k]=o[k]; if(x.live && !o.con) x.con.running=true; return x; }
/* the first press, again after a tenth of a second, again after a second: how many requests there were after each */
async function burst(press){ var o=[]; press(); await settle(); o.push(SENT.length); await advance(100); press(); await settle(); o.push(SENT.length); await advance(900); press(); await settle(); await advance(50); o.push(SENT.length); return o; }
function open(i,n){ SENT=[]; TOASTS=[]; PHB.items=[i]; PHB.choice=""; PHB.choiceAt=0; PHB.armTile=PHB.armDown=PHB.armRep=null; PHB.busy={}; PHB.busyAt={}; PHB.busyAka={}; var b=tile(); phbPress(i,b); return function(){ var c=b.parts.ch.children, x=c[n||0]||c[0]; if(x) x.onclick(EV); }; }
var p=open(item({confirm_note:"It can erase everything."})); OUT.note=await burst(p); OUT.said=TOASTS.filter(function(x){ return /erase/.test(x[0]); }).length;
/* one press runs: the second click of a double click finds it at work */
SENT=[]; PHB.items=[item({layer:"jailbreak"}),AGE]; PHB.choice=""; PHB.armTile=PHB.armDown=PHB.armRep=null; PHB.busy={}; PHB.busyAt={}; PHB.busyAka={};
ANS=function(){ return new Promise(function(r){ setTimeout(function(){ r({ok:true,message:"Sent"}); },5000); }); };
var D2=phbTileFor(PHB.items[0]); phbPaintTile(D2,PHB.items[0]); D2.onclick({target:D2}); await settle(); await advance(100); D2.onclick({target:D2}); await settle(); OUT.jb=[SENT.length]; await advance(6000); OUT.jb.push(SENT.length); ANS={ok:true,message:"Sent"};
/* what the server asks back, answered at once: the same verb, armed under the pointer */
ANS=function(b){ return b.downgrade?{ok:true,message:"Sent"}:{ok:false,needs_confirm:true,downgrade:true,message:"The PS5 has a newer one."}; };
p=open(item({live:true}),1); await advance(900); OUT.down=await burst(p); OUT.downYes=/"downgrade":1/.test(SENT[SENT.length-1]);
ANS=function(b){ return b.replace_other?{ok:true,message:"Sent"}:{ok:false,error_code:"slot-other-project",other:"a/b",message:"B is there."}; };
p=open(item({live:true}),1); await advance(900); OUT.rep=await burst(p); OUT.repYes=/"replace_other":1/.test(SENT[SENT.length-1]); ANS={ok:true,message:"Sent"};
/* the verbs come up where the tile was pressed: its own double click starts nothing either */
p=open(item({live:true}),1); await advance(100); p(); await settle(); OUT.row=[SENT.length,PHB.choice]; await advance(500); p(); await settle(); OUT.row.push(SENT.length);
/* a key held down is one press */
p=open(item({confirm_note:"It can erase everything."})); await advance(900); var HB=null; (function(){ var b=tile(); phbPaintTile(b,PHB.items[0]); HB=b.parts.ch.children[0]; })();
for(var i=0;i<60;i++){ await advance(33); HB.onkeydown({key:"Enter",repeat:true,preventDefault:EV.preventDefault,stopPropagation:EV.stopPropagation}); } OUT.held=[HB.textContent,SENT.length];
HB.onkeydown({key:"Enter",preventDefault:EV.preventDefault,stopPropagation:EV.stopPropagation}); await settle(); OUT.held.push(SENT.length);
/* Get more: "download it again?" */
SENT=[]; PHB.hold={}; PHB.items=[item({repo:"a/b"})]; OUT.get=await burst(function(){ phbGetOne("x|PS5"); });
"""


def judge_twice(o, en):
    one = [0, 0, 1]
    return [
        (o["note"] == one and o["said"] == 1, "a double click on a tile asks and does not answer: a warning of its own", (o["note"], o["said"])),
        # REWRITTEN 4.0.0: neither asks any more. One press runs a payload of the jailbreak layer - once, however often it is clicked.
        (o["jb"] == [1, 1], "...and one that runs on its first press is sent once", o["jb"]),
        (o["down"] == [1, 1, 2] and o["downYes"] is True and o["rep"] == [1, 1, 2] and o["repYes"] is True,
         "...nor what the server asked back: an older copy, another project's slot", (o["down"], o["downYes"], o["rep"], o["repYes"])),
        (o["row"] == [0, "x|x", 1], "...nor does a double click on the tile press the verb that came up under it", o["row"]),
        (o["held"] == [en["phb_arm_jb"], 0, 1], "...nor a key that is held down", o["held"]),
        (o["get"] == one, "...nor 'download it again?' in Get more", o["get"]),
    ]


def pressed_twice_400(page, html, en):
    check("a double click is one press", page, html, TWICE, lambda o: judge_twice(o, en), [
        ("phbSoon", "  return d>=0 && d<(ms||700);", "  return false;"),
        ("phbPaintTile", "if(!phbSoon(PHB.choiceAt,400)) ", ""),
        ("phbYes", "  if(phbSoon(q.at)) return;\n", ""),
        ("phbOpenQ", "return {act:a.act,at:a.at,w:t(\"phb_arm_downgrade\")", "return {act:a.act,at:0,w:t(\"phb_arm_downgrade\")"),
        ("phbOpenQ", "  return {act:a.act,at:a.at,w:a.op", "  return {act:a.act,at:0,w:a.op"),
        ("phbTileFor", "    if(phbBusyOf(now)) return; ", "    "),
        ("phbPaintTile", "          if(ev.repeat) return; ", "          "),
        ("phbGetOne", "(!cur.arm || phbSoon(cur.at))", "!cur.arm"),
    ])


def one_at_a_time_400(page, html, en):
    """One install at a time, a row that waits its turn, how a press ended, and what its row says then."""
    check("Update all on a console's own page", page, html, UPD_ALL_CON, lambda o: judge_upd_all_con(o, en), [
        ("phbInstallAsk", "      if(!ir || ir.ok || !(", "      if(true || !("),
        ("phbInstallAsk", "ir.busy===true || /install is already running/i.test(why)", "ir.busy===true"),
        ("phbInstallAsk", "ir.busy===true || /install is already running/i.test(why)", "ir.ok!==true"),
        ("phbInstallAsk", "return phbInstallIdle(1800000,base,say)", "return phbInstallIdle(1800000,base)"),
        ("phbInstallIdle", "(onWait && ++gone>20)", "false"),
        ("phbHoldSay", "  if(h && !h.arm && !h.said && h.until<till) h.until=till;\n", ""),
        ("phbHoldSay", '  if(a && a!==h && key.indexOf("u:")===0 && a.until<till) a.until=till;\n', ""),
        ("phbConsoleGet", "{tag:String(rel.tag||\"\"), sha:dg, job:r.job_id}, onPct);", "{tag:String(rel.tag||\"\"), sha:dg, job:r.job_id});"),
        ("phbInstallAsk", "        if(free && ++quick>3) return ir;\n", ""),
        ("phbAct", "false, base, o.pin, undefined, say);", "false, base, o.pin);"),
        ("phbDo", "      PHB.busyAt[it._k]=Date.now();            /* a press", "      /* a press"),
    ])
    check("what an app is installed with waits for it", page, html, PARTNER_WAIT, lambda o: judge_partner_wait(o, en), [
        ("phbConsoleWith", "return phbInstallIdle(1800000,b);", "return true;"),
    ])
    check("a row that waits its turn", page, html, TURN, lambda o: judge_turn(o, en), [
        ("phbJobWatch", "          var turn=(j.waiting===true);", "          var turn=false;"),
        ("phbJobWatch", "if(turn) stop=moved+4*3600*1000; ", ""),
        ("phbJobWatch", 'var say=turn?t("phb_waiting_turn"):', "var say="),
        ("phbHoldSay", "  if(h && !h.arm && !h.said && h.until<till) h.until=till;\n", ""),
    ])
    check("how a press ended", page, html, FINAL, lambda o: judge_final(o, en), [
        ("phbEndOf", 'skip:String(x.outcome||"")==="skipped"', "skip:false"),
        ("phbEndOf", '(r && r.result && typeof r.result==="object" && r.result.outcome)?r.result:(r||{})', "(r||{})"),
        ("phbEndOf", "phbKeySaid(x)||", ""),
        ("phbUpOne", "return phbLoad(true).then(function(){ return !end.skip; });", "return phbLoad(true).then(function(){ return true; });"),
        ("phbUpOne", "return phbAfter().then(function(){ return !end.skip; }", "return phbAfter().then(function(){ return true; }"),
        ("phbGetOne", '(res.partial||end.skip)?"warn":"ok"', 'res.partial?"warn":"ok"'),
        ("phbJobWatch", "&&jr.ok!==true)", ")"),
        ("phbConsolePldmgr", 'return {ok:true,outcome:"skipped",message:phbSaid(r.detail||r.message,next("")),tag:rel.tag};', 'return {ok:true,message:phbSaid(r.detail||r.message,next("")),tag:rel.tag};'),
    ])
    check("a Queue row's two lines", page, html, "var ROWS=" + json.dumps({k: v[0] for k, v in QROWS.items()}) + ";\n" + QLINES, judge_qlines, [
        ("qOutcomeLabel", '      if(qWhenSaid(tk)) return tsub("q_out_delivered",{console:c});\n', ""),
        ("qOutcomeLabel", ' && s.k!=="download" && !why', ' && !why'),
        ("qOutcomeLabel", "    if(Q_OUT_KEY[o]) return tsub(Q_OUT_KEY[o],{console:c});\n", ""),
        ("qOutcomeLabel", 'how==="boot"?"q_out_staged_boot":', ""),
        ("qRowReady", '||phbSaid((per[k].ready||{}).msg,"")', ""),
        ("qWhenSaid", "  if(r.wait || r.ready) return true;\n", ""),
        ("qWhenSaid", "/^(idle)?$/.test(", "/./.test("),
        ("qWhenSaid", "/^(after-game|after-transfer|restart|restart-console|next-boot)$/", "/^(after-transfer)$/"),
        ("qNextSaid", '(n.k==="restart-console" && rr.key==="phb_upd_switch_next_start")', "false"),
        ("qNextSaid", '(n.k==="restart-console" && rr.key==="phb_upd_switch_next_start")', '(n.k==="restart-console")'),
        ("qRowConsole", "/^(skipped|failed)$/.test(String(per[pc].outcome||\"\"))", "false"),
        ("qNextLine", 'b=qSkippedLine(tk)', 'b=""'),
        ("qSkippedLine", '((s.args&&s.args.console)?"":(qConName(id,plat)+": "))', '(qConName(id,plat)+": ")'),
        ("qSkippedLine", '  if(!some) return "";\n', ""),
    ])


def scan_api(page):
    """No Payloads & Homebrews function calls api() directly (C5)."""
    bad = []
    for name in page.fn_names(r"(?:phb\w*|openPHB)"):
        s = page.fn_span(name)
        if not s:
            continue
        body = page.code[s[0]:s[1]]
        for m in re.finditer(r"(?<![\w.$])api\(", body):
            bad.append("%s:%d" % (name, page.line + page.code.count("\n", 0, s[0] + m.start())))
    return bad


# =================================================================================================
# 4.0.0: ONE PRESS, WHOEVER TAKES IT - a console that has nothing of it yet, its own shop, an older PC
# =================================================================================================

# A CONSOLE THAT NEVER ANSWERED HAS NO LIST OF WHAT MATCHES. Its rows are the copies in this PC's folder, so none is listed - and the
# drawer says it was not checked, in its text and in the toast of a check somebody asked for, never "everything matches". What is
# known of it from its last answer stays. A check that reached no project says why. A PC before 3.99.5 sends no facts of
# any console: its rows are all there is, and all are listed.
DARK = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span",""); PHB.platform="PS5";
PHB.console="ps5"; PHB.cid="25301f11020487ef"; state.serverTasks=[];
var NO={answered:false,held:null,running:null,installed:null,version:"",version_from:""};
function con(x){ var o={}, k; for(k in NO) o[k]=NO[k]; for(k in x||{}) o[k]=x[k]; return o; }
function it(id,c,x){ var o={id:id,platform:"PS5",title:"T-"+id,kind:"payload",shape:"elf",here:true,con:c,_k:id+"|"}; for(var k in x||{}) o[k]=x[k]; return o; }
function row(id,x){ var o={id:id,platform:"PS5",title:"T-"+id,newer:true,have:"1.0",have_from:"folder",tag:"v2",asset:"a.elf"}; for(var k in x||{}) o[k]=x[k]; return o; }
var ANS={};
NET=function(u){ var p=pathOf(u).split("?")[0];
  if(p==="/api/payloads/updates") return ANS;
  if(p==="/api/payloads") return {ok:true,platform:"PS5",console:"ps5",items:PHB.items,sig:"z",api:PHB.pcApi};
  return {ok:true}; };
async function look(api,items,ups,x,force){
  PHB.pcApi=api; PHB.items=items; PHB.ups=[]; PHB.upsOpen=0; PHB.upsSeen={}; PHB.upsAnswered=null; TOASTS=[];
  ANS={ok:true,console:"ps5",items:ups}; if(api>=2){ ANS.per_console=true; ANS.console_id="25301f11020487ef"; } for(var k in x||{}) ANS[k]=x[k];
  await phbCheck(force!==false); await settle();
  var h=DOM["#phbUps"]._html||"";
  return {rows:(h.match(/data-up="([^"|]+)/g)||[]).map(function(s){ return s.slice(9); }), badge:DOM["#phbUpN"].textContent, toast:TOASTS.slice(),
          none:h.indexOf(EN.phb_upd_none)>=0, unchecked:h.indexOf(EN.phb_not_checked)>=0, cant:h.indexOf(EN.phb_upd_cantcheck)>=0, silent:h.indexOf(EN.phb_not_answering)>=0};
}
var A=[it("a",con()),it("b",con()),it("app",con(),{kind:"homebrew",shape:"pkg",installed:null})], R=A.map(function(i){ return row(i.id); });
OUT.never=await look(2,A,R,{console_answered:false});
/* (a 3.99.5 PC says here that such a console answered; its tiles say that it did not) */
OUT.old5=await look(2,A,R,{console_answered:true});
OUT.poll=await look(2,A,R,{console_answered:false},false);
/* what its last answer told stays, with that PC's word that it is not answering now */
OUT.last=await look(2,A.concat([it("kept",con({held:true})),it("inst",con(),{kind:"homebrew",shape:"pkg",installed:true})]),R.concat([row("kept"),row("inst")]),{console_answered:false});
/* not one project could be asked, and nothing of it is on that console either */
var ER=[it("a",con({answered:true,held:false,running:false})),it("b",con({answered:true,held:false,running:false}))];
OUT.failed=await look(2,ER,ER.map(function(i){ return row(i.id,{newer:false,error:"x",error_text:"GitHub did not answer."}); }));
/* a PC of 3.99.4: no facts, every row */
OUT.old4=await look(1,[{id:"a",platform:"PS5",kind:"payload",title:"A",_k:"a|"},{id:"b",platform:"PS5",kind:"homebrew",shape:"pkg",installed:false,title:"B",_k:"b|"}],[row("a"),row("b")]);
"""


def judge_dark(o, en):
    dark = [[en["phb_not_answering"], "warn"]]
    nv = o["never"]
    return [
        (nv["rows"] == [] and nv["badge"] == "0" and nv["none"] is False and nv["unchecked"] is True and nv["silent"] is True,
         "a console that never answered: nothing is listed and nothing is said to match - it was not checked", nv),
        (nv["toast"] == dark, "...and the check somebody asked for says the same", nv["toast"]),
        ({k: o["old5"][k] for k in ("rows", "none", "unchecked", "silent", "toast")}
         == {"rows": [], "none": False, "unchecked": True, "silent": True, "toast": dark},
         "...also when a 3.99.5 PC asked, whose answer says that it answered", o["old5"]),
        (o["poll"]["toast"] == [] and o["poll"]["none"] is False, "...and a check nobody asked for is quiet", o["poll"]),
        (sorted(o["last"]["rows"]) == ["inst", "kept"] and o["last"]["toast"] == [[en["phb_upd"].replace("{n}", "2"), "ok"]],
         "what that console's last answer told of stays listed", o["last"]),
        (o["failed"]["none"] is False and o["failed"]["cant"] is True and o["failed"]["toast"] == [["GitHub did not answer.", "err"]],
         "a check that reached no project says so and why, whatever its rows were about", o["failed"]),
        (o["old4"]["rows"] == ["a", "b"] and o["old4"]["badge"] == "2" and o["old4"]["toast"] == [[en["phb_upd"].replace("{n}", "2"), "ok"]],
         "a PC that sends no facts of any console: each of its rows is listed", o["old4"]),
    ]


# RUN OF WHAT THE CONSOLE DOES NOT HOLD YET, on its own page: it downloads it and starts it, on the one press - the same press as beside
# a PC, which fetches what it does not hold. Also what an item needs first, and one that runs from a file that is gone.
GET_RUN = CHAIN_PRE + r"""
var LOAD={ok:true,ran:"x.elf"};
ANS["/api/payloads/load"]=function(u){ return (typeof LOAD==="function")?LOAD(u):LOAD; };
/* (the slot is empty until the download has filled it) */
ANS["/api/payloads/apply"]=function(){ return GETS.some(function(u){ return /engine\/fetch/.test(u); })?{ok:true,restart:"started",rid:3,steps:[]}:{ok:true,restart:"skipped",why:"no-slot"}; };
ANS["/api/payloads/restarted"]={ok:true,state:"done"};
var OFF={api:2,answered:true,held:false,running:false,version:"",version_from:""};
function path(u){ return u.split("?")[0].replace("/api/",""); }
async function run(x,all){
  POSTS=[]; GETS=[]; FETCHES=[]; TOASTS=[]; REL.name=(x.need||x).asset+".elf"; PHB.items=all||[x]; PHB.choice=""; PHB.armTile=PHB.armRep=PHB.armDown=null; PHB.busy={}; PHB.busyAt={};
  var b=tile(); phbPaintTile(b,x); var o={tile:b.parts.m.innerHTML, acts:phbActs(x).map(function(a){ return a.w; })};
  phbPress(x,b); await settle(); await advance(500); var c=b.parts.ch.children; if(c.length && PHB.choice===x._k) c[0].onclick({preventDefault:function(){},stopPropagation:function(){}});
  await advance(60000);
  o.did=FETCHES.map(function(f){ return path(f.url)+(/[?&]name=([^&]*)/.test(f.url)?" "+RegExp.$1:"")+(f.method==="POST"?(f.mark?" POST!":" POST"):""); }).filter(function(p){ return /^(payloads\/(upstream|load|apply)|engine\/fetch)/.test(p); });
  o.said=TOASTS.map(function(q){ return q[0]+"|"+q[1]; });
  return o;
}
OUT.ps5=await run(it("ftpsrv",{here:false,con:OFF}));
PHB.platform="PS4"; OUT.ps4=await run(it("ftp4",{platform:"PS4",here:false,con:OFF})); PHB.platform="PS5";
/* the download did not work out: that is what is said, and nothing is loaded */
JOB={state:"error",msg:"The file does not match.",error:"The file does not match."}; OUT.bad=await run(it("ftpsrv",{here:false,con:OFF})); JOB={};
/* one of its kind is loaded already: the copy is there for the next start, and the press is not an error */
LOAD={ok:false,error:"once-per-boot"}; OUT.once=await run(it("onionhen",{here:false,layer:"jailbreak",con:OFF})); LOAD={ok:true,ran:"x.elf"};
/* running, and the file it ran from is gone */
var RUNS={api:2,answered:true,held:false,running:true,version:"",version_from:"running-unknown"};
OUT.gone=await run(it("websrv",{here:false,con:RUNS}));
/* what it needs first is not on the console either */
var ST={ok:true,items:null,api:2,console:"c1",boot:9,game:"",busy:0,sig:"s",tls:"ok",state:{pm:[],have:[{n:"dbg.elf",s:10,m:1,sha:D,rv:"v2",vf:"known"}],live:["dbg.elf"],live_asked:["dbg"],live_x:[{n:"dbg",pid:4}],ran:[]}};
ANS["/api/payloads"]=function(){ return FETCHES.some(function(f){ return /load\?name=dbg/.test(f.url); })?ST:{ok:true,items:null,api:2,sig:"x",state:{}}; };
var DBG=it("dbg",{title:"DBG",here:false,con:OFF}), LEO=it("leo",{title:"LEO",here:true,game:{key:"g",name:"GTA",requires:["dbg"]},con:{api:2,answered:true,held:true,running:false,version:"1",version_from:"payload-manager"}});
LEO.need=DBG; OUT.first=await run(LEO,[DBG,LEO]);
JOB={state:"error",msg:"the file does not match.",error:"the file does not match."}; OUT.absent=await run(LEO,[DBG,LEO]); JOB={};
DBG.repo=""; DBG.source_index=""; OUT.nowhere=await run(LEO,[DBG,LEO]);
/* (Payload Manager alone has it, on a console whose load starts that copy) */
PHB.caps={load_slot:1}; DBG.con={api:2,answered:true,held:true,running:false,version:"1",version_from:"payload-manager"}; OUT.slot=await run(LEO,[DBG,LEO]); PHB.caps={}; DBG.repo="x/dbg";
/* a console that cannot download offers no Run of what it does not have */
PHB.tls="failed"; OUT.tls=await run(it("ftpsrv",{here:false,con:OFF})); PHB.tls="ok";
"""


def judge_get_run(o, en):
    def f(k):
        return [x.split(" ")[0].split("/")[1] + (" " + x.split(" ", 1)[1] if x.startswith("payloads/load") or x.startswith("payloads/apply") else "")
                for x in (o.get(k) or {}).get("did") or []]

    def said(k):
        return (o.get(k) or {}).get("said") or []
    run = [en["phb_run"]]
    absent = en["phb_first_absent"].replace("{first}", "DBG").replace("{name}", "LEO").replace("{console}", "PS5")
    return [
        (o["ps5"]["acts"] == run and f("ps5") == ["upstream", "fetch", "load ftpsrv.elf"] and len(said("ps5")) == 1 and said("ps5")[0].endswith("|ok"),
         "a payload the console does not hold: Run downloads it and starts it, on one press", o["ps5"]),
        (o["ps4"]["acts"] == run and f("ps4") == ["upstream", "fetch", "load ftp4.elf"], "...on a PS4 too", o["ps4"]),
        (f("bad") == ["upstream", "fetch"] and len(said("bad")) == 1 and said("bad")[0].endswith("|err") and "does not match" in said("bad")[0],
         "...a download that did not work out is what is said, and nothing is loaded", o["bad"]),
        (f("once") == ["upstream", "fetch", "load onionhen.elf"] and len(said("once")) == 1 and said("once")[0].endswith("|ok"),
         "...one of a kind that is loaded in this boot is put in its place for the next", o["once"]),
        (f("gone") == ["apply websrv POST!", "upstream", "fetch", "apply websrv POST!"]
         and said("gone") == [en["phb_restarted"].replace("{title}", "websrv") + "|ok"],
         "one that runs from a file that is gone is downloaded, and run again", o["gone"]),
        (f("first") == ["upstream", "fetch", "load dbg.elf", "load leo.elf"]
         and said("first") == [en["phb_started_first"].replace("{first}", "DBG").replace("{name}", "LEO") + "|ok"],
         "what an item needs first is downloaded and started before it", o["first"]),
        (f("absent") == ["upstream", "fetch"] and len(said("absent")) == 1 and said("absent")[0].startswith(absent + " ")
         and " The file does not match" in said("absent")[0],
         "...and when it cannot be put there, one sentence says so and why, and nothing is started", o["absent"]),
        (f("nowhere") == [] and said("nowhere") == [absent + "|err"], "...also when nobody publishes it", o["nowhere"]),
        (f("slot") == ["load dbg.elf POST!", "load leo.elf"], "...and one only Payload Manager holds is started from there", o["slot"]),
        (o["tls"]["acts"] == [] and f("tls") == [], "a console that cannot download offers no Run of it", o["tls"]),
    ]


# OUR OWN SHOP ON A PAGE THE CONSOLE SERVES: the program that answers the page is never started beside itself. Where its new build waits
# and the console can hand over, Run is that; where it cannot (a PS4), nothing is offered, and the tile, its answer to a press, its
# Updates row and its Queue row say the one true thing: it starts by itself at the shop's next start.
OURS_RUN = CHAIN_PRE + r"""
var HV="4.0.0"; ANS["/api/health"]=function(){ return {ok:true,version:HV}; }; ANS["/api/payloads/restarted"]={ok:true,state:"doing"};
ANS["/api/payloads/handover"]={ok:true,rid:5,handover:"pending"};
function us(plat,wait){ return it("pkg-mutant-shop",{title:"PKG MUTANT SHOP",file:"PKG-MUTANT-SHOP.elf",platform:plat,ours:true,here:false,
  con:{api:2,answered:true,held:true,running:true,version:"4.0.0",run_version:"4.0.0",version_from:"shop",pb:{sha:D,v:"4.0.1"},pm:{sha:D,v:"4.0.1"},pending:wait?{why:"restart",v:"4.0.1",sha:D}:null}}); }
async function look(plat,caps,wait){
  PHB.platform=plat; PHB.console=plat.toLowerCase(); PHB.caps=caps; var x=us(plat,wait); PHB.items=[x]; PHB.ups=[]; PHB.upsFor=PHB.console; PHB.choice=""; PHB.busy={}; PHB.busyAt={}; PHB.armTile=null;
  POSTS=[]; GETS=[]; FETCHES=[]; TOASTS=[]; HV="4.0.0";
  var b=tile(); phbPaintTile(b,x); var o={acts:phbActs(x).map(function(a){ return a.k+":"+a.w; }), line:phbTileLine(x).sub||b.parts.m.innerHTML};
  var fx=b.children.filter(function(q){ return q.className==="fx"||/\bfx\b/.test(q.className); })[0]; o.line=b.parts.m.innerHTML+" "+(fx?fx.textContent:"");
  var say=phbUpRowSay({id:x.id,platform:plat,title:x.title,have:"4.0.0",tag:"v4.0.1",newer:true,pending:x.con.pending,pending_release:true,have_from:"shop"},x);
  o.row=[say.prints,say.button,!!say.restarts];
  o.queue=qNextSaid({platform:plat,phb:{item:"pkg-mutant-shop",platform:plat,outcome:"staged",next:"restart",targets:[PHB.console]}},{k:"restart"});
  o.why=phbWhyNot(x);
  setTimeout(function(){ HV="4.0.1"; },9000);
  phbPress(x,b); await settle(); await advance(500); var c=b.parts.ch.children; if(PHB.choice===x._k && c.length) c[0].onclick({preventDefault:function(){},stopPropagation:function(){}});
  await advance(40000); o.posts=POSTS.map(function(p){ return [p.u,p.mark,p.b?JSON.parse(p.b):null]; }); o.loads=GETS.filter(function(u){ return /payloads\/(load|apply)/.test(u); }); o.said=TOASTS.slice();
  return o;
}
OUT.can=await look("PS5",{handover:1},true);
OUT.ps4=await look("PS4",{},true);
OUT.same=await look("PS5",{handover:1},false);
"""


def judge_ours_run(o, en):
    can, p4, same = o["can"], o["ps4"], o["same"]
    nxt = en["phb_upd_ours_next"]
    sha = "d" * 64
    return [
        (can["acts"] == ["run:" + en["phb_run"]] and can["posts"] == [["/api/payloads/handover", "1", {"name": "PKG-MUTANT-SHOP.elf", "sha": sha}]]
         and can["loads"] == [] and can["said"] == [[en["phb_restarted"].replace("{title}", "PKG MUTANT SHOP"), "ok"]],
         "our own shop's new build waits: Run on its tile is the hand-over to it, and it is never loaded beside itself", can),
        (p4["acts"] == [] and p4["posts"] == [] and p4["loads"] == [],
         "a console that cannot hand over offers no press that would do nothing", p4),
        (nxt in p4["line"] and p4["why"] == nxt and p4["said"] and p4["said"][0][0] == nxt and en["phb_pending_restart"] not in p4["line"],
         "...its tile says when the new build starts, also to a press", p4),
        (p4["row"] == ["phb_upd_ours_next", False, False] and p4["queue"] == nxt, "...and so do its Updates row and its Queue row", (p4["row"], p4["queue"])),
        (can["queue"] != nxt and nxt not in can["line"], "...none of which is said where it can", (can["queue"], can["line"])),
        (same["acts"] == [] and same["posts"] == [] and same["loads"] == [], "with nothing newer waiting there is nothing to press", same),
    ]


# A PAGE NEWER THAN ITS PC. A console's page goes to whichever PC answers, and that can be a 3.99.5: it loads a homebrew enabler a second
# time when it is asked to, and answers a Run of what runs with "already running", naming a Restart this page has no more. So the
# first is asked once, and the second is carried to its end: that PC's own restart, for the same console.
OLDER = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.platform="PS5"; PHB.open=true; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
var EV={preventDefault:function(){},stopPropagation:function(){}}, SENT=[], ANS={}, JOBR=null;
NET=function(u,o){ var p=pathOf(u).split("?")[0], m=/^\/api\/payloads\/(run|send|restart|install)$/.exec(p);
  if(m && o && o.method==="POST"){ var b=JSON.parse(o.body); SENT.push(m[1]+" "+b.id+" "+b.console+(b.confirm?" yes":"")+(b.from?" "+b.from:"")); var a=ANS[m[1]]; return a||{ok:true,message:"Sent"}; }
  if(/\/(jobs?|download)\b/.test(p) && JOBR) return JOBR;
  return {ok:true,unchanged:true}; };
function item(id,run,o){ var x={id:id,title:id.toUpperCase(),kind:"payload",platform:"PS5",file:id+".elf",here:true,live:run,_k:id+"|",con:{api:2,answered:true,held:true,running:run,version:"1",version_from:"payload-manager"}}; for(var k in (o||{})) x[k]=o[k]; return x; }
async function press(x,verb,same){
  SENT=[]; TOASTS=[]; PHB.items=same?[x,AGE]:[x]; PHB.choice=""; PHB.choiceAt=0; PHB.armTile=PHB.armDown=PHB.armRep=null; PHB.busy={}; PHB.busyAt={};
  var b=tile(); phbPress(x,b); await settle(); await advance(900); var o={asks:PHB.choice===x._k?b.parts.ch.children.map(function(q){ return q.textContent; }):[], sent0:SENT.length, note:TOASTS.slice()};
  var c=b.parts.ch.children[verb||0]; if(PHB.choice===x._k && c) c.onclick(EV);
  await advance(30000); o.sent=SENT.slice(); o.said=TOASTS.slice(o.note.length); return o;
}
/* (4.0.3: the question says the item's one thing to know - `must` - and never the catalogue's long note) */
var HEN={layer:"jailbreak",must:"A homebrew enabler.",note:"The maintainer's long setup note, which nobody is asked with."};
OUT.hen=await press(item("onionhen",false,HEN));
OUT.henNote=await press(item("onionhen",false,{layer:"jailbreak",note:"The maintainer's long setup note, which nobody is asked with."}));
OUT.henNew=await press(item("onionhen",false,HEN),0,true);
OUT.place=await press(item("y2jb",false,{layer:"jailbreak",place:"/data/y2jb_update.zip",shape:"file"}));
ANS={run:{ok:true,already_running:true,message:"FTPSRV is already running."},restart:{ok:true,message:"FTPSRV was restarted."}};
OUT.run=await press(item("ftpsrv",true));
OUT.runNew=await press(item("ftpsrv",true),0,true);
OUT.omni=await press(item("omnipad",true,{on_update:"manual"}));
OUT.mine=await press(item("my-tool",true,{curated:false}));
ANS={send:{ok:true,message:"Sent.",next:"restart",outcome:"staged"},restart:{ok:true,message:"FTPSRV was restarted."}};
OUT.send=await press(item("ftpsrv",true),1);
OUT.sendNew=await press(item("ftpsrv",true),1,true);
ANS={send:{ok:true,message:"Sent.",next:"",outcome:"running"}}; OUT.sendDone=await press(item("ftpsrv",true),1);
"""


def judge_older(o, en):
    again = ["run ftpsrv ps5 yes tile", "restart ftpsrv ps5 yes"]
    return [
        (o["hen"]["asks"] == [en["phb_arm_jb"]] and o["hen"]["sent0"] == 0 and o["hen"]["note"][0][0] == "A homebrew enabler."
         and o["hen"]["sent"] == ["run onionhen ps5 yes tile"],
         "a homebrew enabler, and a PC without this page's once-in-a-boot rule: asked once, then run", o["hen"]),
        # REWRITTEN 4.0.3: the question was asked with the catalogue's whole `note` (1,400 characters for some). It says the item's
        # one thing to know (`must`) now, else the jailbreak layer's own sentence.
        (o["henNote"]["asks"] == [en["phb_arm_jb"]] and o["henNote"]["note"] and o["henNote"]["note"][0][0] == en["phb_jb"],
         "...asked with the item's one thing to know, else the jailbreak layer's sentence - never the catalogue's long note", o["henNote"]),
        (o["henNew"]["asks"] == [] and o["henNew"]["sent"] == ["run onionhen ps5 yes tile"],
         "...and a PC that has it is sent the one press", o["henNew"]),
        (o["place"]["asks"] == [] and len(o["place"]["sent"]) == 1, "...a file that is only placed starts nothing, so it is not asked", o["place"]),
        (o["run"]["sent"] == again and o["run"]["said"] == [["FTPSRV was restarted.", "ok"]],
         "Run of what runs, answered 'already running' by an older PC: its restart follows, for the same console", o["run"]),
        (o["runNew"]["sent"] == again[:1], "...never behind a PC that runs it again by itself", o["runNew"]),
        (o["omni"]["sent"] == ["run omnipad ps5 yes tile"] and o["mine"]["sent"] == ["run my-tool ps5 yes tile"],
         "...nor for one that is not stopped and started, nor for a file of one's own", (o["omni"], o["mine"])),
        (o["send"]["sent"] == ["send ftpsrv ps5 yes tile", "restart ftpsrv ps5 yes"] and o["send"]["said"] == [["FTPSRV was restarted.", "ok"]]
         and o["sendNew"]["sent"] == ["send ftpsrv ps5 yes tile"] and o["sendDone"]["sent"] == ["send ftpsrv ps5 yes tile"],
         "Send again that left the old copy running ends the same way, and one that is done is left", (o["send"], o["sendNew"], o["sendDone"])),
    ]


# A FILE THAT IS ONLY PLACED, AND IS THERE ALREADY. The PC leaves it and says to send it again to replace it. The tile has one verb and no
# row, so its next press is that: with force, within two minutes, for the same tile - and never the second half of a double click.
PLACED_TWICE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.platform="PS5"; PHB.open=true;
var F=[];
NET=function(u,o){ var p=pathOf(u).split("?")[0]; if(p==="/api/payloads/send"){ F.push(JSON.parse(o.body).force); return {ok:true,message:"It is on the console already - send it again to replace it."}; }
  if(p==="/api/payloads/run"){ return {ok:true,message:"Sent"}; } return {ok:true,unchanged:true}; };
var Y={id:"y2jb",title:"Y2JB",kind:"payload",platform:"PS5",file:"y2jb_update.zip",place:"/data/y2jb_update.zip",shape:"file",here:true,_k:"y|",con:{api:2,answered:true,held:null,running:null,version:"",version_from:""}};
var X={id:"x",title:"X",kind:"payload",platform:"PS5",file:"x.elf",here:true,_k:"x|",con:{api:2,answered:true,held:true,running:false,version:"1",version_from:"payload-manager"}};
PHB.items=[Y,X,AGE]; var b=tile(), c=tile();
async function p(it,el,wait){ phbPress(it,el); await settle(); await advance(wait); }
async function seq(f){ F=[]; PHB.placed=null; PHB.busy={}; PHB.busyAt={}; PHB.choice=""; await f(); return F.slice(); }
OUT.twice=await seq(async function(){ await p(Y,b,1500); await p(Y,b,1500); await p(Y,b,1500); });
OUT.dbl=await seq(async function(){ await p(Y,b,100); await p(Y,b,1500); await p(Y,b,1500); });
OUT.late=await seq(async function(){ await p(Y,b,121000); await p(Y,b,1500); });
OUT.other=await seq(async function(){ await p(Y,b,1500); await p(X,c,1500); await p(Y,b,1500); });
OUT.con2=await seq(async function(){ await p(Y,b,1500); PHB.console="ps5-2"; await p(Y,b,1500); PHB.console="ps5"; });
"""


def judge_placed_twice(o):
    return [
        (o["twice"] == [0, 1, 0], "a placed file that is there already: the press after its answer replaces it, and the one after that asks again", o["twice"]),
        (o["dbl"] == [0, 1], "...never the second half of a double click", o["dbl"]),
        (o["late"] == [0, 0], "...nor one two minutes later", o["late"]),
        (o["other"] == [0, 0] and o["con2"] == [0, 0], "...nor one after another tile's press, nor for another console", (o["other"], o["con2"])),
    ]


# WHAT RUN DOES WITH ONE THAT IS AT WORK, AS THE PC DECIDES IT (payloads.run_again), AND WHAT ITS TILE SAYS OF IT. The two are read
# together: a line that promises what the press does not do is the fault.
AGAIN_TABLE = [
    ("PS5/ftpsrv", {"running": False}, {}, "load"),
    ("PS5/ftpsrv", {"running": True}, {}, "restart"),
    ("PS5/ftpsrv", {"running": True}, {"transfer": 1}, "wait"),
    ("PS5/shadowmountplus", {"running": True}, {"game": 1}, "wait"),
    ("PS5/ps4mount", {"running": True}, {}, "no"),
    # (REWRITTEN 4.0.0: "game-item" stood here for VI-Patch, as one without a process of its own. It names itself vi-patch.elf and
    #  stays when the game is closed, so nothing would have come with the game's next start - and it is stopped like any other.)
    ("PS5/vi-patch", {"running": True}, {}, "restart"),
    ("PS5/vi-patch", {"running": True}, {"game": 1}, "wait"),
    ("PS5/leonidaloader", {"running": True}, {}, "game-item"),
    ("PS5/lpz-framegen", {"running": True}, {}, "stays"),
    ("PS5/lpz-framegen", {"running": False, "ran_boot": True}, {}, "load"),
    ({"id": "my-mod", "kind": "payload", "platform": "PS5", "file": "my-mod.elf", "curated": False, "game": {"name": "X"}}, {"running": True}, {}, "game-item"),
    ("PS5/gtavi-unlockfps", {"running": True}, {}, "restart"),
    # (REWRITTEN 4.0.3: the FPS Unlocker 1.x patched once and ended - its start counted while its game ran; ViceTuner 2.x stays
    #  running with the game, so a start whose process is gone is no copy at work. A patch that ends is the fixture's own row,
    #  patch-worked-in-this-game, read in below.)
    ("PS5/gtavi-unlockfps", {"running": False, "ran_boot": True, "game_now": "PPSA38500"}, {"game": 1}, "load"),
    ("PS5/gtavi-unlockfps", {"running": False, "ran_boot": True, "game_now": ""}, {}, "load"),
    ("PS5/omnipad-ps5", {"running": True}, {"game": 1}, "load"),
    ("PS5/kraken-mount", {"running": True}, {"game": 1}, "wait"),
    ("PS5/ps-patch-system", {"running": True}, {}, "load"),
    ("PS5/ps-patch-system", {"running": True}, {"game": 1}, "wait"),
    ("PS5/kstuff-ng", {"running": True}, {}, "no"),
    ("PS5/hyperhen", {"running": False, "ran_boot": True}, {}, "no"),
    ("PS5/pkg-mutant-shop", {"running": True}, {}, "handover"),
    ("PS4/ps4mount-ps4", {"running": True}, {}, "no"),
    ({"id": "omnipad", "kind": "payload", "platform": "PS4", "file": "omnipad.elf"}, {"running": True}, {}, "no"),
]


def again_cases():
    """(name, item key, con, what runs, the one word): the table above, and the PC's own where this tree has it."""
    rows = [("%s %s %s" % (k if isinstance(k, str) else k["id"], json.dumps(c, sort_keys=True), "+".join(sorted(x))), k, c, x, w) for k, c, x, w in AGAIN_TABLE]
    f = os.path.join(ROOT, "tools", "fixtures", "run_again_cases.json")
    if os.path.isfile(f):
        for c in json.load(open(f, encoding="utf-8"))["cases"]:
            if c.get("loaded"):
                continue                 # (who else is loaded is phbOnceSaid's question, not this one)
            w = c["want"]["action"]
            rows.append((c["id"], c["item"], c.get("con") or {}, {k: 1 for k in ("game", "transfer") if c.get(k)},
                         {"game-item": "game-item", "resident": "stays"}.get(c["want"]["why"], w)))
    return rows


AGAIN = r"""
PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.ups=[];
function by(key){ if(typeof key==="object") return key; var p=key.split("/"); return CAT.filter(function(i){ return i.platform===p[0] && (i.id===p[1] || i.curated_key===p[1]); })[0]; }
function cp(o){ return JSON.parse(JSON.stringify(o)); }
OUT.words=CASES.map(function(c){
  var i=by(c[1]); if(!i) return "no such item";
  PHB.items=[AGE]; PHB.platform=i.platform; PHB.conGame=c[3].game?"PPSA00001":""; PHB.conBusy=c[3].transfer?1:0; PHB.pcBusy=false;
  var con={api:2,answered:true,held:true,version:"1",version_from:"running"}; for(var k in c[2]) con[k]=c[2][k];
  i=cp(i); i._k="k|"; i.con=con; return phbRunAgain(i,con);
});
/* ...and the tile's line of one whose old copy runs while a new one waits: what the press will do */
function line(key,con,busy,same,onCon){
  var i=cp(by(key)), c={api:2,answered:true,held:true,running:true,version:"1.0",run_version:"1.0",version_from:"running",pm:{v:"1.1",sha:"b",primary:true}}, k;
  for(k in con) c[k]=con[k]; i._k="k|"; i.con=c; PHB.platform=i.platform; PHB.conGame=busy?"PPSA00001":""; PHB.conBusy=0; PHB.onConsole=!!onCon;
  PHB.items=same===false?[i]:[i,AGE]; var o=phbTileLine(i).sub; PHB.onConsole=false; return o;
}
function p(w){ return {pending:{why:w,v:"1.1",sha:"b"}}; }
var UNK={version:"",run_version:"",version_from:"running-unknown"};
OUT.leo=line("PS5/leonidaloader",p("restart-console")); OUT.leoUnk=line("PS5/leonidaloader",UNK);
OUT.lpz=line("PS5/lpz-framegen",p("restart-console")); OUT.lpzUnk=line("PS5/lpz-framegen",UNK);
OUT.vi=line("PS5/vi-patch",p("restart")); OUT.viUnk=line("PS5/vi-patch",UNK);
function upRow(id,why){ var i=cp(by("PS5/"+id)); i._k="k|"; i.con={api:2,answered:true,held:true,running:true,version:"1.0",version_from:"running",pending:{why:why,v:"1.1",sha:"b"}};
  PHB.items=[i,AGE]; PHB.platform="PS5"; PHB.conGame=""; var s=phbUpRowSay({id:i.id,platform:"PS5",title:"O",have:"1.0",tag:"1.1",newer:true,pending:{why:why,v:"1.1"},pending_release:true,have_from:"running"},i); return [s.prints,s.button]; }
OUT.lpzRow=upRow("lpz-framegen","restart-console"); OUT.leoRow=upRow("leonidaloader","restart-console");
OUT.omni=line("PS5/omnipad-ps5",p("restart-console")); OUT.omniUnk=line("PS5/omnipad-ps5",{version:"",run_version:"",version_from:"running-unknown"});
OUT.omniOld=line("PS5/omnipad-ps5",p("restart-console"),false,false); OUT.omniCon=line("PS5/omnipad-ps5",p("restart-console"),false,false,true);
OUT.pps=line("PS5/ps-patch-system",p("restart-console")); OUT.ppsGame=line("PS5/ps-patch-system",p("restart-console"),true);
OUT.ftp=line("PS5/ftpsrv",p("restart")); OUT.ps4=line("PS4/ps4mount-ps4",p("restart-console"));
var u={id:"omnipad-ps5",platform:"PS5",title:"O",have:"1.0",tag:"1.1",newer:true,pending:{why:"restart-console",v:"1.1"},pending_release:true,have_from:"running"};
var om=cp(by("PS5/omnipad-ps5")); om._k="k|"; om.con={api:2,answered:true,held:true,running:true,version:"1.0",version_from:"running",pending:{why:"restart-console",v:"1.1",sha:"b"}}; PHB.items=[om,AGE]; PHB.platform="PS5"; PHB.conGame=""; var s=phbUpRowSay(u,om); OUT.row=[s.prints,s.button];
"""


def judge_again(o, cases, en):
    off = [(c[0], w, c[4]) for c, w in zip(cases, o["words"]) if w != c[4]]
    return [
        (not off and len(cases) >= len(AGAIN_TABLE), "what Run does with one at work is what the PC decides, on each of the shipped payloads", off),
        (o["leo"] == en["phb_pending_next_game"] and o["leoUnk"] == en["phb_run_unknown_game"] and o["leoRow"] == ["phb_upd_game_before", False],
         "one that lives in its game: the new copy starts with the game's next start, not the console's", (o["leo"], o["leoUnk"], o["leoRow"])),
        (o["lpz"] == en["phb_pending_console"] and o["lpzUnk"] == en["phb_run_unknown_console"] and o["lpzRow"] == ["q_next_restart_console", False],
         "...one that goes on when its game is closed: the console's, and not the game's", (o["lpz"], o["lpzUnk"], o["lpzRow"])),
        (o["vi"] == en["phb_pending_restart"] and o["viUnk"] == en["phb_run_unknown"],
         "...and one that has a process of its own is run again like any other", (o["vi"], o["viUnk"])),
        (o["omni"] == en["phb_pending_restart"] and o["omniUnk"] == en["phb_run_unknown"] and o["pps"] == en["phb_pending_restart"]
         and o["omniCon"] == en["phb_pending_restart"],
         "one whose new copy takes the running one's place: a press of its tile runs it, no restart of the console", (o["omni"], o["omniUnk"], o["pps"])),
        (o["ppsGame"] == en["phb_pending_game"], "...once the game is closed, where a game holds that back", o["ppsGame"]),
        (o["omniOld"] == en["phb_pending_console"], "...and behind a PC that does not do that, what that PC does", o["omniOld"]),
        (o["ftp"] == en["phb_pending_restart"] and o["ps4"] == en["phb_pending_console"],
         "...and every other line is what it was", (o["ftp"], o["ps4"])),
        (o["row"] == ["q_next_restart", False], "...its Updates row says the same, without a button that would stage it again", o["row"]),
    ]


# ONE SENTENCE NAMES A THING ONCE. The PC's answer to a Run that started something first has both its key and the names.
SAID_ONCE = r"""
var I={id:"leo",title:"LEO",kind:"payload",platform:"PS5"};
OUT.first=phbActSaid(I,"run",{ok:true,started_first:["DBG"],say:"phb_started_first",args:{first:"DBG",name:"LEO"},message:"x"});
OUT.plain=phbActSaid(I,"run",{ok:true,started_first:["DBG"],message:"x"});
OUT.game=phbActSaid(I,"run",{ok:true,say:"phb_run_game",args:{name:"LEO"},message:"x"});
OUT.bare=phbActSaid(I,"run",{ok:true,say:"q_next_after_game",message:"x"});
OUT.both=phbActSaid(I,"run",{ok:true,started_first:["DBG"],say:"q_next_after_game",message:"x"});
"""


def judge_said_once(o, en):
    two = en["phb_started_first"].replace("{first}", "DBG").replace("{name}", "LEO")
    return [
        (o["first"] == two and o["plain"] == two, "what was started first, and then the item: each is named once", (o["first"], o["plain"])),
        (o["game"] == en["phb_run_game"].replace("{name}", "LEO"), "...a sentence that has the name gets no second one", o["game"]),
        (o["bare"] == "LEO: " + en["q_next_after_game"] and o["both"] == o["bare"], "...and one that has none is said of the item", (o["bare"], o["both"])),
    ]


# A NEW COPY THAT THE PC STARTS BY ITSELF ONCE THE GAME OR THE TRANSFER HAS ENDED: the tile says what the Queue says, and not "close the
# game, then press Run" - who did that started it twice. The Queue knows of it first, so its tick repaints the tiles.
WAIT_TILE = r"""
PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.ups=[]; PHB.conGame="PPSA1"; state.queue=[];
var KR={id:"kraken-mount",kind:"payload",platform:"PS5",title:"Kraken Mount",file:"kraken-mount.elf",on_update:"stage",game_guard:true,_k:"kr|",
  con:{api:2,answered:true,held:true,running:true,version:"1.0",run_version:"1.0",version_from:"running",pending:{why:"game-running",v:"2.0",sha:"b"}}};
PHB.items=[KR,AGE];
function step(c,o){ var s={k:"restart",state:"queued",why:"game-running",console:c,say:"phb_upd_waits_game",args:{action:"x",action_key:"phb_act_restarts"}}; for(var k in (o||{})) s[k]=o[k]; return s; }
function row(steps,o){ var r={id:"r",lane:"fetch",state:"held",waits:"game-running",phb:{item:"kraken-mount",platform:"PS5",targets:["ps5"],steps:steps}}; for(var k in (o||{})) r[k]=o[k]; return r; }
function line(rows){ state.serverTasks=rows; return phbTileLine(KR).sub; }
OUT.none=line([]);
OUT.held=line([row([step("ps5")])]);
OUT.done=line([row([{k:"download",state:"done"},step("ps5")],{state:"playable",waits:""})]);       /* (an Update's own row, which is finished) */
OUT.over=line([row([step("ps5",{state:"done"})],{state:"playable",waits:""})]);
OUT.other=line([row([step("ps5b")])]);
OUT.item=line([{id:"r",lane:"fetch",state:"held",phb:{item:"nanodns",platform:"PS5",steps:[step("ps5")]}}]);
OUT.plat=line([{id:"r",lane:"fetch",state:"held",phb:{item:"kraken-mount",platform:"PS4",steps:[step("ps5")]}}]);
PHB.onConsole=true; OUT.con=line([row([step("ps5")])]); PHB.onConsole=false;
var P0=KR.con.pending; KR.con.pending=null; KR.con.version="2.0"; OUT.caught=line([row([step("ps5")])]); KR.con.pending=P0; KR.con.version="1.0";
var US={id:"pkg-mutant-shop",kind:"payload",platform:"PS5",title:"PKG MUTANT SHOP",file:"PKG-MUTANT-SHOP.elf",ours:true,_k:"us|",
  con:{api:2,answered:true,held:true,running:true,version:"4.0.0",version_from:"running",pending:{why:"restart",v:"4.0.1",sha:"b"}}};
state.serverTasks=[{id:"r",lane:"fetch",state:"held",waits:"busy",phb:{item:"pkg-mutant-shop",platform:"PS5",steps:[{k:"restart",state:"queued",why:"busy",console:"ps5",say:"phb_upd_ours_idle",args:{}}]}}];
OUT.ours=phbTileLine(US).sub;
var N=0; phbPaint=function(){ N++; }; phbUpsPaint=function(){}; PHB.waitKey="";
state.serverTasks=[]; phbWorkTick(); N=0; phbWorkTick(); var a=N;
state.serverTasks=[row([step("ps5")])]; phbWorkTick(); var b=N; phbWorkTick(); var c=N;
state.serverTasks=[]; phbWorkTick(); OUT.paints=[a,b,c,N];
"""


def judge_wait_tile(o, en):
    waits = en["phb_upd_waits_game"].replace("{action}", en["phb_act_restarts"]) + " " + en["phb_upd_until_reboot"]
    press = en["phb_pending_game"]
    return [
        (o["held"] == waits and o["done"] == waits, "a press that waits, and an Update's restart that does: the tile says so, as the Queue does", (o["held"], o["done"])),
        (o["ours"] == en["phb_upd_ours_idle"], "...and our own shop's new build, for an idle console", o["ours"]),
        ([o[k] for k in ("none", "over", "other", "item", "plat", "con")] == [press] * 6,
         "where nothing waits for this item on this console, Run is what is left to do, and is said", {k: o[k] for k in ("none", "over", "other", "item", "plat", "con")}),
        (o["caught"] not in (waits, press), "...and one that runs the new copy says nothing of it any more", o["caught"]),
        (o["paints"] == [0, 1, 1, 2], "the tiles are painted again when a wait begins or ends, and not on every tick", o["paints"]),
    ]


# A REFUSAL IS SAID IN THE READER'S LANGUAGE, ALSO WHERE ITS `why` IS ONLY A WORD - and with what was said of the payload that has to
# work first, which is where the thing to do is.
REFUSED = r"""
var I={id:"oni",title:"OnionHEN",kind:"payload",platform:"PS5"}, W={ok:false,error_code:"first-not-up",why:"phb_first_not_up",args:{first:"KNG",name:"OnionHEN"},message:"english"};
function w(b){ var x={}; for(var k in W) x[k]=W[k]; if(b) x.because=b; return phbRefused(I,x); }
OUT.because=w("Payload Manager is not answering."); OUT.bare=w("");
EN.phb_upd_need_shop_update="AKTUALISIEREN: {console}";
OUT.say=phbRefused(I,{ok:false,why:"need-shop-update",say:"phb_upd_need_shop_update",args:{console:"PS5"},message:"english"});
OUT.words=phbRefused(I,{ok:false,why:"no-words",message:"It was not sent."});
"""


def judge_refused(o, en):
    up = en["phb_first_not_up"].replace("{first}", "KNG").replace("{name}", "OnionHEN")
    return [
        (o["because"] == up + " Payload Manager is not answering." and o["bare"] == up, "what could not be started first, and why", (o["because"], o["bare"])),
        (o["say"] == "AKTUALISIEREN: PS5" and o["words"] == "It was not sent.", "...the sentence a server sends with its key is used, and its English only where there is none", (o["say"], o["words"])),
    ]


def whoever_takes_it_400(page, html, en):
    check("a console that never answered", page, html, DARK, lambda o: judge_dark(o, en), [
        ("phbUpAbout", "(c.answered===false)?null:true;", "true;"),
        ("phbUpAbout", "phbConHas(c) || ", ""),
        ("phbUpAbout", " || it.installed===true", ""),
        ("phbUpsTake", "PHB.upsOpen=open;", "PHB.upsOpen=0;"),
        ("phbUpsTake", "  else if(!n && open){ if(force) toast(t(\"phb_not_answering\"),\"warn\"); }\n", ""),
        ("phbUpsTake", "(r.console_answered===false || open)?", "(r.console_answered===false)?"),
        ("phbUpsTake", "if(force) toast(t(\"phb_not_answering\"),\"warn\");", "toast(t(\"phb_not_answering\"),\"warn\");"),
        ("phbUpsTake", "kept=kept.concat(b0.probs);", ";"),
        ("phbUpsTake", "  if(!pcOnly && Number(PHB.pcApi)>=2){", "  if(!pcOnly){"),
        ("phbUpsPaint", "(notFor||PHB.upsOpen)?", "notFor?"),
    ])
    check("Run of what the console does not hold", page, html, GET_RUN, lambda o: judge_get_run(o, en), [
        ("phbActs", " || phbFetchRun(it))", ")"),
        ("phbConsoleRun", "  if(!o.got && !(c0 && c0.running===true) && it.here!==true", "  if(false"),
        ("phbConsoleRun", "return (g && g.ok)?then(g):g;", "return then(g);"),
        ("phbConsoleRun", '==="once-per-boot")?g:r;', '==="x")?g:r;'),
        ("phbConsoleRun", 'r.why==="no-slot" && !o.got', "false"),
        ("phbRunFirst", "!phbSlotRun(x,o.pin) && !phbFetchRun(x,o.pin)", "!phbSlotRun(x,o.pin)"),
        ("phbRunFirst", "      if(r && !r.ok && r.absent) return absent(x,phbRefused(x,r,o.items));\n", ""),
        ("phbRunFirst", "why.charAt(0).toUpperCase()+why.slice(1)", "why"),
        ("phbRunFirst", "!phbSlotRun(x,o.pin) && !phbFetchRun(x,o.pin)", "false"),
        ("phbRunFirst", "!phbSlotRun(x,o.pin) && !phbFetchRun(x,o.pin)", "!phbFetchRun(x,o.pin)"),
        ("phbFetchRun", ' && String((pin||PHB).tls||"")!=="failed"', ""),
    ])
    check("our own shop on its own page", page, html, OURS_RUN, lambda o: judge_ours_run(o, en), [
        ("phbActs", "    if(phbOursRun(it)) out.push", "    if(false) out.push"),
        ("phbActs", "    if(phbOursRun(it)) out.push", "    if(it.con.pending) out.push"),
        ("phbConsoleRun", "  if(it.ours) return phbConsoleOurs(", "  if(false) return phbConsoleOurs("),
        ("phbTileLine", '    else if(it.ours && PHB.onConsole && !phbOursRun(it)) say("phb_upd_ours_next");\n', ""),
        ("phbWhyNot", '  if(it.ours && PHB.onConsole && it.con && it.con.pending) return t("phb_upd_ours_next");\n', ""),
        ("phbUpRowSay", "  if(pend && it && it.ours && PHB.onConsole && !phbOursRun(it)){", "  if(false){"),
        ("qNextSaid", 'if(n.k==="restart" && String(p.item||"")==="pkg-mutant-shop" && PHB.onConsole', "if(false"),
        ("phbOursRun", ' && phbCap(null,"handover")', ""),
    ])
    check("a page newer than its PC", page, html, OLDER, lambda o: judge_older(o, en), [
        ("phbQuestion", 'note=String(it.must||"")||t("phb_jb");', 'note=String(it.note||"")||t("phb_jb");'),
        ("phbQuestion", "!phbSameRules(ctx&&ctx.items,ctx&&ctx.onCon))", "false)"),
        ("phbQuestion", "!phbSameRules(ctx&&ctx.items,ctx&&ctx.onCon))", "true)"),
        ("phbQuestion", ' && !it.place && String(it.shape||"")!=="file"', ""),
        ("phbAct", "      return older(r);\n", "      return r;\n"),
        ("phbAct", "!r.say && !phbSameRules(o.items,false) &&", "!r.say &&"),
        ("phbAct", 'phbRunAgain(it,{running:true})==="restart");', "true);"),
        ("phbAct", " && it.curated!==false", ""),
        ("phbAct", ' || (act==="send" && r.next==="restart")', ""),
        ("phbSameRules", "!!(onCon===undefined?PHB.onConsole:onCon) || ", "true || "),
    ])
    check("a placed file, pressed again", page, html, PLACED_TWICE, judge_placed_twice, [
        ("phbDo", "    confirmed=true; placed=\"\";\n", ""),
        ("phbDo", "    confirmed=true; placed=\"\";\n", "    confirmed=true;\n"),
        ("phbDo", "    if(phbSoon(pl0.at)){ PHB.placed=pl0; return; }\n", ""),
        ("phbDo", "pl0.until>Date.now()", "true"),
        ("phbDo", "  PHB.placed=null;\n", ""),
        ("phbDo", 'it._k+"|"+phbPressConsole():""', 'it._k+"|":""'),
    ])
    cases = again_cases()
    cat = json.load(open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))
    head = "var CAT=" + json.dumps(cat["items"] + (cat.get("offers") or [])) + ", CASES=" + json.dumps(cases) + ";\n"
    check("what Run does with one at work", page, html, head + AGAIN, lambda o: judge_again(o, cases, en), [
        ("phbRunAgain", "  if(among(PHB_SELF_REPLACING)) return ", "  if(false) return "),
        ("phbRunAgain", "(d.game_guard || among(PHB_GAME_GUARD))", "false"),
        ("phbRunAgain", "(it.game.resident===true)?\"stays\":\"game-item\"", "\"game-item\""),
        ("phbRunAgain", "String(it.on_update||\"\")===\"manual\" || it.curated===false", "!it.proc"),
        ("phbRunAgain", " || it.curated===false))", "))"),
        ("phbUpRowSay", ' && phbRunAgain(it,it.con)!=="stays"', ""),
        ("phbRunAgain", '  if(d.plat==="PS4") return "no";\n', ""),
        ("phbRunAgain", '  if(d.ours) return "handover";\n', ""),
        ("phbRunAgain", " && !phbStaysOn(it,con))) return", ")) return"),
        ("phbTileLine", "    if(again1) say(PK[again1]);\n    else ", "    "),
        ("phbTileLine", '    if(again1==="game-item") say("phb_run_unknown_game");\n    else ', "    "),
        ("phbAgainWhy", " || !phbSameRules()) return", ") return"),
        ("phbAgainWhy", 'return a==="load"?"restart":"game-running";', 'return "restart";'),
        ("phbUpRowSay", 'phbAgainWhy(it,it.con)==="restart"', "false"),
    ])
    check("what waits by itself, on its tile", page, html, WAIT_TILE, lambda o: judge_wait_tile(o, en), [
        ("phbTileLine", "  } else if(waits1){\n    out.sub=waits1;\n", ""),
        ("phbTileLine", "(con.pending && !PHB.onConsole)?", "con.pending?"),
        ("phbTileLine", "(con.pending && !PHB.onConsole)?", "!PHB.onConsole?"),
        ("phbWaitSaid", " || String(l[j].console)===c))", " || true))"),
        ("phbWaitSaid", '!p || String(p.item||"")!==String(it.id) ||', "!p ||"),
        ("phbWaitSaid", ' || String(p.platform||"").toUpperCase()!==String(it.platform||"").toUpperCase()', ""),
        ("phbWorkTick", '  if(w!==(PHB.waitKey||"")){ PHB.waitKey=w; phbPaint(); }\n', ""),
        ("phbWorkTick", '  if(w!==(PHB.waitKey||"")){ PHB.waitKey=w; phbPaint(); }\n', "  phbPaint();\n"),
    ])
    check("a refusal in words", page, html, REFUSED, lambda o: judge_refused(o, en), [
        ("phbRefused", "phbWhyText(r)||phbKeySaid(r);", "phbWhyText(r);"),
        ("phbRefused", 'return w+(r.because?" "+String(r.because):"");', "return w;"),
    ])
    check("a thing is named once", page, html, SAID_ONCE, lambda o: judge_said_once(o, en), [
        ("phbActSaid", "  if(ws) return na?ws:nm+\": \"+ws;", "  if(ws) return nm+\": \"+ws;"),
        ("phbActSaid", "r.started_first.length && !ws)", "r.started_first.length)"),
        ("phbActSaid", "  if(r.started_first instanceof Array && r.started_first.length && !ws)", "  if(false)"),
    ])


# =================================================================================================
# 4.0.2: WHICH BUILD FITS WHICH CONSOLE'S FIRMWARE, ON THE PANEL - the tiles, their verbs, Get more, the
# console's own downloads and the tabs. Each check below runs on every pass with its perturbations (check()):
# PERTURBED: phbActs without its firmware line -> "fw, another firmware: kstuff.elf on a 14.42 PS5 offers nothing to press"
# PERTURBED: phbFwFit never "other" -> the same, and every sentence of the case
# PERTURBED: phbTileLine without the sentence; phbPaintTile not saying it in the state's place, or not on one line -> "...and says why in the place of its state, on one line", "OnionHEN ... says why on its line"
# PERTURBED: phbPaintTile's colour without it -> "...and is drawn out of reach"
# PERTURBED: phbDo without its own refusal -> "a press of it sends nothing, and says why"
# PERTURBED: phbWhyNot without the sentence -> "...and a press of the tile says the same"
# PERTURBED: phbPaint does not read the catalogue's fw_known on a PC's page -> "a PC's own Payload Manager 0.6.5 ... known by its bytes"
# PERTURBED: phbFwFit takes 13.60 for "not said", or names 4.0.1's own build -> "fw, 13.60 and below: every tile, verb and Get more tile of the catalogue is 4.0.1's"
# PERTURBED: phbFwFit's unknown firmware refuses nothing, refuses ranged items too, or with no console -> "fw, not said yet: ..." each
# PERTURBED: phbFwWantName, phbTileLine's build, phbPaintTile not naming it, phbFwFit's "none" -> "fw, a build for each firmware: ..." each
# PERTURBED: phbFetchRun, phbSlotRun without their firmware question -> "...the console's own download and Payload Manager's copy are not pressed either"
# PERTURBED: phbConsoleRun without its re-check; phbRunFirst without it; phbFwOf ignoring a game's panel's console; phbFirstOf without the build of this firmware -> "fw, Run on the console: ..." each
# PERTURBED: phbConsoleGet without its question before the release; phbPickAsset not handed the firmware; phbFwSays without the release's bytes; phbChainPin without fw; phbGetOne, phbPaintGet, phbGetsPaint without theirs -> "fw, Get more and the console's own downloads: ..." each
# PERTURBED: phbConsoles one tab per platform; phbPaint's active tab by its words; phbTabWords without the firmware; phbConsoles' order left to the browser's sort -> "fw, two consoles of a platform: ..." each
# PERTURBED: phbFwRangeText without the open low end, or the open high end -> "fw, a range as it is read"
# (also 4.0.2:)
# PERTURBED: phbFwFit without its line for a copy no fact names, or with it for a Get too, or on 13.60 too; phbFwBuild calling a copy with
#   no fact "none", or not counting one that is here with no console facts -> "fw, a copy no fact names: ..." each
# PERTURBED: phbFwFit's unknown firmware without the build-per-firmware half, or without the system-level half -> "fw, not said yet: ...an
#   entry with a build for each firmware that is not system-level", "...and so does OnionHEN"
# PERTURBED: phbFwSays without its "none" -> "...a release read on 14.42 that has no file for its build is said to have none"
# PERTURBED: phbFirstOf taking an offer of what is needed -> "fw, Run on the console: ...never an offer of it, wherever that is listed"
# PERTURBED: phbPaintTile's tooltip not leading with the build -> "...whole in the tooltip, which leads with it"; phbPaintGet's tooltip not
#   leading with the sentence -> "...whole in its tooltip, which leads with it"; the build after a copy's state again, or not with the press ->
#   "...never after that copy's state", "...Kstuff-NG is offered, naming the build a Get takes"
# PERTURBED: phbTileLine keeping a line that names a press (all of them, phb_run_unknown, phb_upd_slot_unproven); phbPaintTile without the
#   word of one that runs -> "fw, what a tile with nothing to press says: ..." each
# 4.0.3 (CONTRACT 1.1-1.3, 1.10 - part cur; tools/test_two_consoles_page.py holds the two-PS5 page itself). DELIBERATE EDITS here:
#   FW_PILL's "served" case now expects PS5 2 on PS5 2's own page (4.0.2 asserted the first PS5 there - the bug it fixes); the
#   cannot-reach cases (OVERRIDE, OVERRIDE_EDGES, OVERRIDE_SWEEP, SIG_FULL) start from an earlier miss, because the panel
#   switches only at the second miss ten seconds after the first; the tab's own body is phbTabTo's now. Each red when tried:
# PERTURBED: connPillFor, the picked console read on a PC's page only (arguments[2]) -> "...and on a console's own page it is that console too"
# PERTURBED: connPillFor without health's own entry for it, or without chk -> "...read from health's own entry ...", "...is 'checking', never offline"
# PERTURBED: phbLoad switches at the first miss again -> (SIG_FULL) "...one that says the PC cannot see the console is drawn as it is"
FW_COMMON = r"""
function C(id,plat){ return JSON.parse(JSON.stringify(REALCAT.items.filter(function(i){ return i.id===id && (!plat || i.platform===plat); })[0])); }
var SHA13="6dc551d67cbdf35fcaa5bf7f6f23c69e41b0304ebad8f32c5c5a19f1563663e3", SHA14="4774ca67f714d2ea2e26b7cd24f59ea949ecf51ecd3545908e84b903046df002";
function prep(x,k){ x.here=true; x.have=true; x._k=k||(x.id+"|"+(x.file||"")); return x; }
function look(x){ var b=tile(), L, fx; phbPaintTile(b,x); L=phbTileLine(x); fx=b.querySelector(".fx");
  return {acts:phbActs(x).map(function(a){ return a.k; }), why:phbWhyNot(x), sub:L.sub, fw:L.fw, build:L.build, m:b.querySelector(".m")._html,
          one:b.querySelector(".m").classList.contains("one"), cls:b.className, tip:b.getAttribute("data-tip"),
          fx:(fx && fx.style.display!=="none")?fx.textContent:null}; }
var UNK="abababababababababababababababababababababababababababababababab";
"""

FW_OTHER = FW_COMMON + r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cat=null; PHB.open=true;
var K=prep(C("kstuff-ng")), ON=prep(C("onionhen")), FT=prep(C("ftpsrv","PS5")), PM=prep(C("pldmgr")), NU=prep(C("noupdate"));
/* (this PC's own Payload Manager is 0.6.5, whose bytes the catalogue's fw_known says stop at 14.23 - the catalogue's own entry is a
   newer build since 4.0.4, v0.6.7, rebuilt by its makers for 14.42) */
PM.sha256="f1ae270dd4dfafba1a8f186f8437d0c0821fa4eaf9a91ddd25846a9da498102d"; PM.version="0.6.5"; PM.file="pldmgr_v0.6.5.elf"; PM._k="pldmgr|pldmgr_v0.6.5.elf";
var PLAIN={id:"plain",kind:"payload",platform:"PS5",title:"Plain",file:"plain.elf",repo:"x/plain",here:true,version:"1.0",_k:"plain|"};
K.con={held:false,answered:true,running:false,pb:null,pm:null,gh:null};
PHB.items=[K,ON,FT,PM,NU,PLAIN];
NET=function(u){ if(u.indexOf("payloads-catalog.json")>=0) return REALCAT; return {ok:true}; };
/* the catalogue's word on which bytes are which build, read on a PC's page once the console has said its firmware */
PHB.fw=""; phbPaint(); await settle(); PHB.fw="13.60"; phbPaint(); await settle();
OUT.catBefore=urls(function(f){ return f.url.indexOf("payloads-catalog.json")>=0; }).length;
/* a catalogue that does not come is asked again, at most once a minute - not on every paint */
var CATNO=true; var NET0=NET; NET=function(u){ if(CATNO && u.indexOf("payloads-catalog.json")>=0) return {__reject:"no"}; return NET0(u); };
PHB.fw="14.42"; phbPaint(); await settle(); phbPaint(); await settle(); await advance(30000); phbPaint(); await settle();
OUT.catMiss=urls(function(f){ return f.url.indexOf("payloads-catalog.json")>=0; }).length;
CATNO=false; await advance(31000); phbPaint(); await settle(); await advance(100);
OUT.catAfter=urls(function(f){ return f.url.indexOf("payloads-catalog.json")>=0; }).length;
OUT.k=look(K); OUT.on=look(ON); OUT.ft=look(FT); OUT.pm=look(PM); OUT.nu=look(NU); OUT.plain=look(PLAIN);
FETCHES=[]; TOASTS=[];
phbPress(K,tile()); phbDo(ON,tile(),"run",false,1); await settle(); await advance(500);
OUT.press={posts:urls(function(f){ return f.method==="POST"; }), toasts:TOASTS.map(function(x){ return x[0]; })};
"""


def judge_fw_other(o, en):
    k, on, ft, pm, nu, plain, pr = (o.get(x) or {} for x in ("k", "on", "ft", "pm", "nu", "plain", "press"))
    other = en["phb_fw_other"]

    def said(name, rng):
        return other.replace("{name}", name).replace("{range}", rng).replace("{console}", "PS5").replace("{fw}", "14.42")
    ks, ons, pms, nus = said("kstuff.elf", "1.00-13.60"), said("OnionHEN", "4.03-13.60"), said("Payload Manager", "1.00-14.23"), said("NoUpdate", "6.00-13.60")
    return [
        (k.get("acts") == [], "fw, another firmware: kstuff.elf on a 14.42 PS5 offers nothing to press", k),
        (k.get("fw") == ks and k.get("m") == ks and k.get("one") is True,
         "...and says why in the place of its state, on one line, naming its own build and its range", k),
        (" na" in (k.get("cls") or ""), "...and is drawn out of reach", k),
        (k.get("why") == ks, "...and a press of the tile says the same", k),
        (on.get("acts") == [] and on.get("fw") == ons and on.get("m") == ons and on.get("why") == ons,
         "OnionHEN (4.03-13.60) on 14.42 is the same, and says why on its line (no console facts)", on),
        (nu.get("acts") == [] and nu.get("fw") == nus, "an item with a range that is not system-level is refused the same, by its range", nu),
        (o.get("catBefore") == 0 and o.get("catMiss") == 1 and o.get("catAfter") == 2 and pm.get("acts") == [] and pm.get("fw") == pms,
         "a PC's own Payload Manager 0.6.5 is known by its bytes (the catalogue's fw_known, read once the console said it is above 13.60 - on 13.60 nothing new is asked, and one that did not come is asked again once a minute)",
         [o.get("catBefore"), o.get("catMiss"), o.get("catAfter"), pm]),
        (ft.get("acts") == ["run", "send"] and plain.get("acts") == ["run", "send"] and ft.get("fw") == "" and ft.get("one") is False,
         "ftpsrv 1.16.2-ng (made for 14.42) and an item with no range are pressed as ever", [ft, plain]),
        (pr.get("posts") == [] and ks in pr.get("toasts", []) and ons in pr.get("toasts", []),
         "a press of it sends nothing, and says why", pr),
    ]


FW_SAME = FW_COMMON + r"""
PHB.cat=REALCAT; PHB.caps={load_slot:1}; PHB.tls="ok"; PHB.conApi=2; PHB.open=true;
var REAL=phbFwFit, NONE=function(){ return null; }, diffs=[], n=0;
DOM["#phbGetN"]=new FakeEl("span","");
function sig(x,onCon){
  PHB.onConsole=onCon; PHB.base=onCon?"":PC; PHB.console=onCon?"25301f11020487ef":(String(x.platform).toUpperCase()==="PS4"?"ps4":"ps5");
  var b=tile(), L=phbTileLine(x), g=phbGetTile(x), gm;
  phbPaintTile(b,x); phbPaintGet(g,x); PHB.items=[x]; phbGetsPaint(); gm=g.querySelector(".m");
  return JSON.stringify([phbActs(x).map(function(a){ return a.k+":"+a.w; }), phbWhyNot(x), L.word, L.ver, L.tag, L.sub, L.tip,
                         b.className, b.getAttribute("data-tip"), g.className, gm?gm.textContent:"", g.getAttribute("data-tip"),
                         phbSlotRun(x), phbFetchRun(x), DOM["#phbGetN"].textContent, phbFirstOf(x,[x]).length,
                         /* (4.0.3: and whether its tile and its Get more row are drawn at all - phbFwHidden) */
                         phbFwHidden(x), phbFwHidden(x,null,true)]);
}
function states(it){
  var out=[], bs=JSON.parse(JSON.stringify(it)), a, b, c, d;
  bs._k=bs.id+"|"+(bs.file||"");
  a=JSON.parse(JSON.stringify(bs)); a.here=true; out.push([a,false]);                                    /* this PC holds it */
  b=JSON.parse(JSON.stringify(bs)); b.here=false; b.have=false; out.push([b,false]);                    /* nobody does */
  c=JSON.parse(JSON.stringify(bs)); c.here=true;                                                        /* the console holds the shipped build */
  c.con={held:true,answered:true,running:false,pb:{f:bs.file_as||bs.file||"",sha:bs.sha256||"",v:bs.version||""},pm:null,gh:null}; out.push([c,true]);
  d=JSON.parse(JSON.stringify(bs)); d.here=false;                                                       /* ...and only in its slot */
  d.con={held:true,answered:true,running:false,pb:null,pm:{f:bs.file||"",sha:bs.sha256||"",v:bs.version||"",primary:true},gh:null}; out.push([d,true]);
  return out;
}
function pass(fws,pick){
  REALCAT.items.forEach(function(it){
    if(!pick(it)) return;
    var plat=String(it.platform||"PS5").toUpperCase();
    states(it).forEach(function(s){
      (fws[plat]||[]).forEach(function(fw){
        PHB.platform=plat; PHB.fw=fw;
        phbFwFit=REAL; var s1=sig(s[0],s[1]);
        phbFwFit=NONE; var s0=sig(s[0],s[1]);
        phbFwFit=REAL; n++;
        if(s1!==s0) diffs.push(fw+" "+plat+" "+it.id+" "+(s[1]?"console":"pc")+": "+s1+" | 4.0.1: "+s0);
      });
    });
  });
}
function said(it){ return !!(phbFwVariants(it).length || it.fw_layer===true || it.fw_range!=null || it.fw_since ||
                             (it.sha256 && REALCAT.fw_known[String(it.sha256).toLowerCase()])); }
/* 13.60 and below: every item of the catalogue - but a build made for newer firmware alone (4.0.3: the El Nino installer is offered),
   which 4.0.1 never listed: on 13.60 it is refused and not drawn (fw403, 13.60 hides nothing 4.0.1 showed) */
function newerOnly(it){ var p=String(it.platform||"PS5").toUpperCase(), r=phbFwRangeFor(it,p,it.version,it.sha256,it.file), sp=phbFwSpans(r), i;
  if(!sp) return false;
  for(i=0;i<sp.length;i++) if(sp[i][0]<=1360) return false;          /* (the literal: phbFw401 is what a perturbation changes) */
  return true; }
pass({PS5:["13.60","12.70","10.01","4.03"],PS4:["13.52","11.00","9.00","5.05"]},function(it){ return !newerOnly(it); });
OUT.low={n:n,diffs:diffs.slice(0,6),count:diffs.length}; diffs=[]; n=0;
/* a firmware this app knows nothing about for them: what says nothing of firmware */
pass({PS5:["14.42","14.00","15.00"],PS4:["14.04","15.00"]},function(it){ return !said(it); });
OUT.silent={n:n,diffs:diffs.slice(0,6),count:diffs.length}; diffs=[]; n=0;
/* a firmware not said yet: what has no range of its own, and what has one but is not system-level */
pass({PS5:[""],PS4:[""]},function(it){ return !phbFwVariants(it).length && it.fw_layer!==true; });
OUT.unsaid={n:n,diffs:diffs.slice(0,6),count:diffs.length};
"""


def judge_fw_same(o, en):
    low, sil, un = o.get("low") or {}, o.get("silent") or {}, o.get("unsaid") or {}
    return [
        (low.get("n", 0) > 400 and low.get("count") == 0,
         "fw, 13.60 and below: every tile, verb and Get more tile of the catalogue is 4.0.1's", low),
        (sil.get("n", 0) > 200 and sil.get("count") == 0,
         "...and on 14.xx, every item that says nothing of firmware is 4.0.1's", sil),
        (un.get("n", 0) > 50 and un.get("count") == 0,
         "...and while a console has not said its firmware, every item that is neither system-level nor built per firmware is 4.0.1's", un),
    ]


FW_UNKNOWN = FW_COMMON + r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cat=REALCAT; PHB.fw="";
var K=prep(C("kstuff-ng")), ON=prep(C("onionhen")), NU=prep(C("noupdate"));
var PLAIN={id:"plain",kind:"payload",platform:"PS5",title:"Plain",file:"plain.elf",repo:"x/plain",here:true,version:"1.0",_k:"plain|"};
/* a build for each firmware, NOT system-level: it never guesses its build either */
var VEE={id:"vee",kind:"payload",platform:"PS5",title:"Vee",file:"v.elf",file_as:"v.elf",repo:"x/vee",asset:"v",here:true,version:"2",_k:"vee|",
  variants:[{asset_name:"v.elf",file_as:"v.elf",fw_range:"1.00-13.60","default":true},{asset_name:"v-14xx.elf",file_as:"v-14xx.elf",fw_range:"14.00-14.42"}]};
PHB.items=[K,ON,NU,PLAIN,VEE];
OUT.k=look(K); OUT.on=look(ON); OUT.nu=look(NU); OUT.plain=look(PLAIN); OUT.vee=look(VEE);
/* no console to aim at (a PC that has found none): nothing to ask a firmware of */
PHB.console=""; PHB.servedCid=""; OUT.none=look(K); PHB.console="ps5";
"""


def judge_fw_unknown(o, en):
    k, on, nu, plain, none, vee = (o.get(x) or {} for x in ("k", "on", "nu", "plain", "none", "vee"))
    un = en["phb_fw_unknown"].replace("{console}", "PS5")
    return [
        (k.get("acts") == [] and k.get("fw") == un.replace("{name}", "Kstuff-NG") and k.get("why") == un.replace("{name}", "Kstuff-NG"),
         "fw, not said yet: Kstuff-NG (a build per firmware, system-level) waits for it, in its sentence, with nothing to press", k),
        (on.get("acts") == [] and on.get("fw") == un.replace("{name}", "OnionHEN"), "...and so does OnionHEN, system-level", on),
        (vee.get("acts") == [] and vee.get("fw") == un.replace("{name}", "Vee"),
         "...and so does an entry with a build for each firmware that is not system-level: its build is never guessed", vee),
        (nu.get("acts") == ["run", "send"] and nu.get("fw") == "", "...while NoUpdate, which has a range but is not system-level, is pressed as in 4.0.1", nu),
        (plain.get("acts") == ["run", "send"], "...and so is an item with no range", plain),
        (none.get("acts") == ["run", "send"] and none.get("sub") == en["phb_on_pc"].replace("{v}", "1.06") and none.get("fw") == "",
         "...and with no console to aim at there is no firmware to wait for: the tile says what it always said", none),
    ]


FW_VARIANT = FW_COMMON + r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.platform="PS5"; PHB.console="25301f11020487ef"; PHB.cat=REALCAT;
PHB.tls="ok"; PHB.caps={load_slot:1}; PHB.conApi=2;
function K(sha){ var x=C("kstuff-ng"); x._k="kstuff-ng|"; x.here=!!sha;
  x.con={held:!!sha,answered:true,running:false,pb:sha?{f:"kstuff.elf",sha:sha,v:"1.06"}:null,pm:null,gh:null}; return x; }
var K14=K(SHA14), K13=K(SHA13), K0=K("");
var ONS=C("onionhen"); ONS._k="onionhen|"; ONS.here=false; ONS.con={held:true,answered:true,running:false,pb:null,pm:{f:"OnionHEN.elf",sha:ONS.sha256,v:"x",primary:true},gh:null};
PHB.fw="14.42"; OUT.k14=look(K14); OUT.k13=look(K13); OUT.k0=look(K0); OUT.slot14=phbSlotRun(ONS);
var TS=tile(); phbPaintTile(TS,ONS); OUT.slot14tip=TS.getAttribute("data-tip");
PHB.fw="13.60"; OUT.k13low=look(K13); OUT.k0low=look(K0); OUT.slot13=phbSlotRun(ONS);
PHB.fw="15.00"; OUT.k0none=look(K0); OUT.fetch15=phbFetchRun(K0);
/* 13.60 and below are what they were in 4.0.1: an entry whose builds name no firmware this low takes the one 4.0.1 takes */
var LOW={id:"lowv",kind:"payload",platform:"PS5",title:"LowV",file_as:"a.elf",repo:"x/lowv",asset:"a",fw_layer:true,_k:"lowv|",here:false,
  variants:[{asset_name:"a.elf",file_as:"a.elf",fw_range:"5.00-13.60","default":true},{asset_name:"b.elf",file_as:"b.elf",fw_range:"14.00-14.42"}],
  con:{held:false,answered:true,running:false,pb:null,pm:null,gh:null}};
PHB.fw="4.03"; OUT.low403=look(LOW); PHB.fw="15.00"; OUT.low15=look(LOW);
"""


def judge_fw_variant(o, en):
    k14, k13, k0, k13l, k0l, k0n = (o.get(x) or {} for x in ("k14", "k13", "k0", "k13low", "k0low", "k0none"))
    other = en["phb_fw_other"].replace("{console}", "PS5")
    return [
        (k14.get("acts") == ["run"] and k14.get("build") == "kstuff-14xx.elf" and "kstuff-14xx.elf" in (k14.get("m") or "") and k14.get("one") is True
         and " na" not in (k14.get("cls") or ""),
         "fw, a build for each firmware: the 14.42 PS5's own kstuff-14xx.elf (by its bytes) runs, and its tile names that build", k14),
        ((k14.get("tip") or "").startswith("kstuff-14xx.elf \u2014 "),
         "...whole in the tooltip, which leads with it (the line cuts it short)", k14.get("tip")),
        (k13.get("acts") == [] and k13.get("fw") == other.replace("{name}", "kstuff.elf").replace("{range}", "1.00-13.60").replace("{fw}", "14.42"),
         "...the 13.60 build that lies there under the same name is refused, by its bytes", k13),
        (k0.get("acts") == ["run"] and k0.get("build") == "kstuff-14xx.elf",
         "...with nothing there, Run downloads the build for 14.42, which the tile names", k0),
        (k13l.get("acts") == ["run"] and k13l.get("build") == "" and k13l.get("fw") == "" and k0l.get("build") == "" and k13l.get("one") is False,
         "...and on 13.60 it is the build 4.0.1 takes, named nowhere", [k13l, k0l]),
        (k0n.get("acts") == [] and k0n.get("fw") == en["phb_fw_none"].replace("{name}", "Kstuff-NG").replace("{fw}", "15.00"),
         "...and on a firmware it has no build for, there is none - said, with nothing to press", k0n),
        (o.get("fetch15") is False and o.get("slot14") is False and o.get("slot13") is True,
         "...the console's own download and Payload Manager's copy are not pressed either", [o.get("fetch15"), o.get("slot14"), o.get("slot13")]),
        (en["phb_held_pm"] not in (o.get("slot14tip") or "") and (o.get("slot14tip") or "").startswith(
            en["phb_fw_other"].replace("{name}", "OnionHEN").replace("{range}", "4.03-13.60").replace("{console}", "PS5").replace("{fw}", "14.42")),
         "...and the tip of a copy Payload Manager holds, for another firmware, starts with why - never with 'start it there'", o.get("slot14tip")),
        ((o.get("low403") or {}).get("acts") == ["run"] and (o.get("low403") or {}).get("fw") == "" and (o.get("low15") or {}).get("acts") == [],
         "...and on 13.60 and below an entry whose builds name no firmware that low is pressed as in 4.0.1 (above 13.60 it is not)", [o.get("low403"), o.get("low15")]),
    ]


FW_RUN = FW_COMMON + r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.platform="PS5"; PHB.console="25301f11020487ef"; PHB.cat=REALCAT;
PHB.tls="ok"; PHB.caps={load_slot:1}; PHB.conApi=2; PHB.conRaw=null;
function K(sha,k){ var x=C("kstuff-ng"); x._k=k||"kstuff-ng|"; x.here=true;
  x.con={held:true,answered:true,running:false,pb:{f:"kstuff.elf",sha:sha,v:"1.06"},pm:null,gh:null}; return x; }
var K13=K(SHA13), K14=K(SHA14);
var REQ={id:"req",kind:"payload",platform:"PS5",title:"Req",file:"req.elf",repo:"x/req",here:true,requires:["kstuff-ng"],_k:"req|",
         con:{held:true,answered:true,running:false,pb:{f:"req.elf",sha:"",v:"1"},pm:null,gh:null}};
NET=function(u){ if(u.indexOf("/api/payloads/load")===0) return {ok:true,ran:"x.elf"}; return {ok:true}; };
/* a build for another firmware: refused before anything is asked */
PHB.fw="14.42"; FETCHES=[]; OUT.r1=await phbConsoleRun(K13,{},"");
OUT.f1=urls(function(f){ return /\/api\/(payloads\/(load|apply|restart)|engine\/fetch)/.test(f.url); });
/* what it needs is asked for the build of this firmware: on 13.60 the 14xx build that lies there is no Kstuff-NG for it */
PHB.fw="13.60"; FETCHES=[]; OUT.r2=await phbConsoleRun(REQ,{items:[REQ,K14]},"");
OUT.f2=urls(function(f){ return /\/api\/(payloads\/(load|apply|restart)|engine\/fetch)/.test(f.url); });
/* a game's panel's console is its own: its pinned answer's firmware counts, not this panel's */
PHB.fw="13.60"; FETCHES=[]; OUT.r3=await phbConsoleRun(K13,{pin:{raw:{fw:"14.42"},caps:{load_slot:1},tls:"ok"}},"");
OUT.f3=urls(function(f){ return /\/api\/payloads\/load/.test(f.url); });
/* two files answer one key on a PC's page: the one this firmware takes is what is started first */
PHB.onConsole=false; PHB.console="ps5"; PHB.fw="14.42";
var P13=C("kstuff-ng"); prep(P13,"kstuff-ng|a"); var P14=C("kstuff-ng"); prep(P14,"kstuff-ng|b"); P14.file="kstuff-14xx.elf"; P14.sha256=SHA14;
OUT.first=phbFirstOf(REQ,[REQ,P13,P14]).map(function(x){ return x.file; });
/* ...never an offer of it (nothing is there yet), wherever it is listed */
var OFR=C("kstuff-ng"); OFR._k="kstuff-ng|o"; OFR.offer=true; OFR.here=false; OFR.have=false; OFR.file="kstuff-offer.elf";
OUT.firstOffer=phbFirstOf(REQ,[REQ,P13,OFR,P14]).map(function(x){ return x.file; });
"""


def judge_fw_run(o, en):
    r1, r2, r3 = o.get("r1") or {}, o.get("r2") or {}, o.get("r3") or {}
    other = en["phb_fw_other"].replace("{console}", "PS5")
    absent = en["phb_first_absent"].replace("{first}", "Kstuff-NG").replace("{name}", "Req").replace("{console}", "PS5")
    w14 = other.replace("{name}", "kstuff-14xx.elf").replace("{range}", "14.00-14.42").replace("{fw}", "13.60")
    return [
        (r1.get("ok") is False and r1.get("why") == "phb_fw_other" and o.get("f1") == [],
         "fw, Run on the console: a build for another firmware is refused before it is loaded, restarted or downloaded", [r1, o.get("f1")]),
        (r2.get("ok") is False and r2.get("message") == absent + " " + w14[0].upper() + w14[1:] and o.get("f2") == [],
         "...what an item needs is asked for the build of this firmware, and one for another is started by nobody", [r2, o.get("f2")]),
        (r3.get("ok") is False and r3.get("why") == "phb_fw_other" and o.get("f3") == [],
         "...a game's panel's console goes by its own answer's firmware", [r3, o.get("f3")]),
        (o.get("first") == ["kstuff-14xx.elf"], "...and of two files of what it needs, the one this firmware takes is started first", o.get("first")),
        (o.get("firstOffer") == ["kstuff-14xx.elf"], "...never an offer of it, wherever that is listed", o.get("firstOffer")),
    ]


FW_GET = FW_COMMON + r"""
/* ---- a PC's page */
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cat=REALCAT; PHB.fw="14.42";
var K=prep(C("kstuff-ng")), ON=C("onionhen"), FT=prep(C("ftpsrv","PS5"));
ON.here=false; ON.have=false; ON.installed=false; ON._k="onionhen|";
PHB.items=[K,ON,FT]; DOM["#phbGetN"]=new FakeEl("span","");
function gt(x){ var g=phbGetTile(x); phbPaintGet(g,x); return {cls:g.className, m:g.querySelector(".m").textContent, tip:g.getAttribute("data-tip")}; }
OUT.list=phbGetList("").map(function(i){ return i.id; });
OUT.gon=gt(ON); OUT.gk=gt(K); phbGetsPaint(); OUT.count=DOM["#phbGetN"].textContent;
/* (4.0.3: on 14.42 OnionHEN is not listed at all; while the console has not said, it is listed - and refused, so not counted) */
PHB.fw=""; phbGetsPaint(); OUT.countUnsaid=DOM["#phbGetN"].textContent; OUT.listUnsaid=phbGetList("").map(function(i){ return i.id; }); PHB.fw="14.42";
/* ...and one that is not there yet: its line is the build a Get takes */
var KO=C("kstuff-ng"); KO.here=false; KO.have=false; KO._k="kstuff-ng|o"; OUT.gko=gt(KO);
NET=function(u){ return {ok:true}; }; FETCHES=[]; TOASTS=[];
OUT.got=await phbGetOne("onionhen|PS5",false,null);
OUT.gposts=urls(function(f){ return f.url.indexOf("/api/payloads/get")>=0; }); OUT.gtoasts=TOASTS.map(function(x){ return x[0]; });
/* ---- the console's own lane: only the build of its firmware is fetched */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.console="25301f11020487ef"; PHB.tls="ok"; PHB.caps={}; PHB.conApi=2; PHB.conRaw=null;
var KC=C("kstuff-ng"); KC._k="kstuff-ng|"; KC.here=false; KC.con={held:false,answered:true,running:false,pb:null,pm:null,gh:null};
var PMC=C("pldmgr"); PMC._k="pldmgr|"; PMC.here=false; PMC.con={held:false,answered:true,running:false,pb:null,pm:null,gh:null};
PHB.items=[KC,PMC];
NET=function(u){
  if(u.indexOf("/api/payloads/upstream")===0 && u.indexOf("payload-manager")>=0)
    return {ok:true,tag:"v0.6.6",assets:[{name:"pldmgr_v0.6.6.elf",url:"https://gh/pldmgr_v0.6.6.elf",size:9,digest:"sha256:43817f3d8bc7ab7fde0d38b042b16bd5593999ffca00cbcceef0d9efde087e43"}]};
  if(u.indexOf("/api/payloads/upstream")===0 && u.indexOf("x%2Flowv")>=0)
    return {ok:true,tag:"v2",assets:[{name:"lowv.elf",url:"https://gh/lowv.elf",size:9,digest:""},{name:"lowv-old.elf",url:"https://gh/lowv-old.elf",size:9,digest:""}]};
  if(u.indexOf("/api/payloads/upstream")===0 && u.indexOf("x%2Fk14")>=0)
    return {ok:true,tag:"v1",assets:[{name:"k14.elf",url:"https://gh/k14.elf",size:9,digest:"sha256:"+SHA14}]};
  /* a release like Kstuff-NG v1.05: kstuff.elf alone, no file for 14.xx */
  if(u.indexOf("/api/payloads/upstream")===0 && u.indexOf("x%2Fk105")>=0)
    return {ok:true,tag:"v1.05",assets:[{name:"kstuff.elf",url:"https://gh/k105/kstuff.elf",size:9,digest:""}]};
  if(u.indexOf("/api/payloads/upstream")===0)
    return {ok:true,tag:"v1.06",assets:[{name:"kstuff.elf",url:"https://gh/kstuff.elf",size:2094664,digest:"sha256:"+SHA13},
                                         {name:"kstuff-14xx.elf",url:"https://gh/kstuff-14xx.elf",size:2173752,digest:"sha256:"+SHA14}]};
  if(u.indexOf("/api/engine/fetch")===0) return {ok:false,error:"stop here"};
  return {ok:true};
};
function fetched(){ return urls(function(f){ return f.url.indexOf("/api/engine/fetch")===0; }).map(function(u){ return decodeURIComponent(u); }); }
function read(){ return urls(function(f){ return f.url.indexOf("/api/payloads/upstream")===0; }).length; }
async function get(x,fw){ PHB.fw=fw; FETCHES=[]; var p=phbConsoleGet(x,null,"",function(){},false); await advance(3000); var r=await p; return {r:r, fetched:fetched(), read:read()}; }
OUT.c14=await get(KC,"14.42"); OUT.c13=await get(KC,"13.60"); OUT.c15=await get(KC,"15.00"); OUT.cun=await get(KC,"");
/* a release read on 14.42 that has no file for its build: there is none for it - said once the release is read */
var K105=C("kstuff-ng"); K105._k="kstuff-ng|105"; K105.repo="x/k105"; K105.here=false; K105.con={held:false,answered:true,running:false,pb:null,pm:null,gh:null};
OUT.c105=await get(K105,"14.42"); OUT.c105low=await get(K105,"13.60");
OUT.cpm=await get(PMC,"14.42"); OUT.cpm13=await get(PMC,"13.60");
/* 13.60 and below: the file 4.0.1 takes, even where an entry names a build for that firmware (hypothetical) - and a file made
   for newer firmware only, known by its bytes, is not fetched there either */
var LV={id:"lowv",kind:"payload",platform:"PS5",title:"LowV",file_as:"lowv.elf",repo:"x/lowv",asset:"lowv",_k:"lowv|",here:false,
  variants:[{asset_name:"lowv.elf",file_as:"lowv.elf",fw_range:"5.00-13.60","default":true},{asset_name:"lowv-old.elf",file_as:"lowv-old.elf",fw_range:"1.00-4.99"}],
  con:{held:false,answered:true,running:false,pb:null,pm:null,gh:null}};
var K14O={id:"k14only",kind:"payload",platform:"PS5",title:"K14",file_as:"k14.elf",repo:"x/k14",asset:"k14",_k:"k14|",here:false,
  con:{held:false,answered:true,running:false,pb:null,pm:null,gh:null}};
PHB.items=[KC,PMC,LV,K14O];
OUT.lv=await get(LV,"4.03"); OUT.k14o=await get(K14O,"13.60");
PHB.fw="14.42"; OUT.pin=phbChainPin(KC).fw;
"""


def judge_fw_get(o, en):
    gon, gk, gko = o.get("gon") or {}, o.get("gk") or {}, o.get("gko") or {}
    c14, c13, c15, cun, cpm, cpm13 = (o.get(x) or {} for x in ("c14", "c13", "c15", "cun", "cpm", "cpm13"))
    c105, c105l = o.get("c105") or {}, o.get("c105low") or {}
    ons = en["phb_fw_other"].replace("{name}", "OnionHEN").replace("{range}", "4.03-13.60").replace("{console}", "PS5").replace("{fw}", "14.42")
    f14 = (c14.get("fetched") or [""])[0]
    f13 = (c13.get("fetched") or [""])[0]
    return [
        # (REWRITTEN 4.0.3, CONTRACT 2.1/2.5: a Get of a build KNOWN not to fit this firmware is not listed at all - phbFwHidden; its
        # tile, painted directly, still says why)
        ("onionhen" not in (o.get("list") or []) and "kstuff-ng" in (o.get("list") or []) and " nofit" in (gon.get("cls") or "")
         and gon.get("m") == ons,
         "fw, Get more and the console's own downloads: OnionHEN is not listed on a 14.42 PS5 (Kstuff-NG is - a Get brings its 14xx "
         "build); its tile, drawn, is dimmed with its sentence", [o.get("list"), gon]),
        ((gon.get("tip") or "").startswith(ons + " \u2014 ") and not (gon.get("tip") or "").endswith(" \u2014 " + en["phb_get_btn"]),
         "...whole in its tooltip, which leads with it and offers no Get", gon.get("tip")),
        (o.get("count") == "0" and o.get("countUnsaid") == "0" and "onionhen" in (o.get("listUnsaid") or []),
         "...and offered to nobody: Get more's count leaves it out - also while the console has not said its firmware, when it is "
         "listed and waits for it", [o.get("count"), o.get("countUnsaid"), o.get("listUnsaid")]),
        (o.get("got") is False and o.get("gposts") == [] and ons in (o.get("gtoasts") or []),
         "...and its press downloads and delivers nothing, and says why", [o.get("gposts"), o.get("gtoasts")]),
        (" nofit" not in (gko.get("cls") or "") and gko.get("m") == "kstuff-14xx.elf"
         and (gko.get("tip") or "").endswith(en["phb_get_btn"] + " \u00b7 kstuff-14xx.elf"),
         "...Kstuff-NG is offered, naming the build a Get takes for 14.42", gko),
        (" nofit" not in (gk.get("cls") or "") and "kstuff-14xx.elf" not in (gk.get("m") or "")
         and (gk.get("tip") or "").endswith(en["phb_get_again"] + " \u00b7 kstuff-14xx.elf"),
         "...and where a copy is there, never after that copy's state (it is not the build that runs): with the press, in the tooltip", gk),
        (c105.get("read") == 1 and c105.get("fetched") == [] and (c105.get("r") or {}).get("why") == "phb_fw_none"
         and (c105.get("r") or {}).get("error") == en["phb_fw_none"].replace("{name}", "Kstuff-NG").replace("{fw}", "14.42")
         and len(c105l.get("fetched") or []) == 1,
         "...a release read on 14.42 that has no file for its build is said to have none, and nothing is fetched (on 13.60 its kstuff.elf is)", [c105, c105l]),
        ("url=https://gh/kstuff-14xx.elf" in f14 and "name=kstuff.elf" in f14,
         "...the console's own download takes kstuff-14xx.elf for 14.42, kept under the item's one name", f14),
        ("url=https://gh/kstuff.elf" in f13, "...and kstuff.elf for 13.60 - the file 4.0.1 takes", f13),
        (c15.get("read") == 0 and (c15.get("r") or {}).get("why") == "phb_fw_none" and cun.get("read") == 0 and (cun.get("r") or {}).get("why") == "phb_fw_unknown",
         "...nothing is read or fetched where there is no build for the firmware, or the console has not said it", [c15, cun]),
        (cpm.get("read") == 1 and cpm.get("fetched") == [] and (cpm.get("r") or {}).get("why") == "phb_fw_other" and len(cpm13.get("fetched") or []) == 1,
         "...and a release whose file is known by its bytes to be for another firmware is not fetched (Payload Manager 0.6.6 on 14.42; on 13.60 it is)", [cpm, cpm13]),
        (o.get("pin") == "14.42", "...a chain pins the firmware with the console's other facts", o.get("pin")),
        ("url=https://gh/lowv.elf" in ((o.get("lv") or {}).get("fetched") or [""])[0],
         "...on 13.60 and below the file 4.0.1 takes is fetched, whatever an entry's builds say of that firmware", o.get("lv")),
        ((o.get("k14o") or {}).get("fetched") == [] and ((o.get("k14o") or {}).get("r") or {}).get("why") == "phb_fw_other",
         "...and a file known by its bytes to be made for newer firmware only is not fetched on 13.60", o.get("k14o")),
    ]


FW_NAMELESS = FW_COMMON + r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.platform="PS5"; PHB.console="25301f11020487ef"; PHB.cat=REALCAT;
PHB.tls="ok"; PHB.caps={load_slot:1}; PHB.conApi=2; PHB.conRaw=null; PHB.open=true;
function K(pb,pm,here){ var x=C("kstuff-ng"); x._k="kstuff-ng|"; x.here=here;
  x.con={held:!!(pb||pm),answered:true,running:false,pb:pb,pm:pm,gh:null}; return x; }
/* the console's own page, 14.42: a Kstuff-NG copy whose bytes no fact names - in this app's folder, only in Payload Manager's
   slot, with no fact at all, or with no console facts at all */
PHB.fw="14.42";
var KP=K({f:"kstuff.elf",sha:UNK,v:"1.03"},null,true), KS=K(null,{f:"kstuff.elf",sha:UNK,v:"1.03",primary:true},false);
var KN=K({f:"kstuff.elf",sha:"",v:""},null,true), KX=C("kstuff-ng"); KX._k="kstuff-ng|x"; KX.here=true; delete KX.con;
OUT.kp=look(KP); OUT.ks=look(KS); OUT.kn=look(KN); OUT.kx=look(KX); OUT.slot=phbSlotRun(KS); OUT.fetch=phbFetchRun(KS);
NET=function(u){ if(u.indexOf("/api/payloads/load")===0) return {ok:true,ran:"kstuff.elf"}; return {ok:true}; };
FETCHES=[]; OUT.run=await phbConsoleRun(KP,{},"");
OUT.runUrls=urls(function(f){ return /\/api\/(payloads\/(load|apply|restart)|engine\/fetch)/.test(f.url); });
/* ...a Get, which takes this firmware's own build, stays the way to the right one */
DOM["#phbGetN"]=new FakeEl("span","");
var g=phbGetTile(KP); phbPaintGet(g,KP); OUT.get={cls:g.className, tip:g.getAttribute("data-tip"), no:phbFwNo(KP,null,true)};
/* on 13.60 that copy is pressed as in 4.0.1 - and so is one of an entry whose builds are all newer than 13.60 but one */
PHB.fw="13.60"; OUT.kp13=look(KP);
var HV={id:"hv",kind:"payload",platform:"PS5",title:"Hv",file_as:"h.elf",file:"h.elf",repo:"x/hv",asset:"h",_k:"hv|",here:true,
  variants:[{asset_name:"h.elf",file_as:"h.elf",fw_range:"14.00-14.42","default":true},{asset_name:"h-old.elf",file_as:"h-old.elf",fw_range:"1.00-13.60"}],
  con:{held:true,answered:true,running:false,pb:{f:"h.elf",sha:UNK,v:"1"},pm:null,gh:null}};
OUT.hv13=look(HV);
/* a PC's page: the PC's own file under a name no build has, bytes nobody named - and one under the 14xx build's own name */
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.pcApi=2; PHB.console="ps5"; PHB.fw="14.42";
var P=C("kstuff-ng"); prep(P,"kstuff-ng|p"); P.file="kstuff-v1.03.elf"; P.sha256=UNK; P.version="1.03";
P.con={held:false,answered:true,running:false,pb:null,pm:null,gh:null};
var P14=C("kstuff-ng"); prep(P14,"kstuff-ng|q"); P14.file="kstuff-14xx.elf"; P14.sha256=UNK;
P14.con={held:false,answered:true,running:false,pb:null,pm:null,gh:null};
/* ...and none on this PC, where Run would start the console's own copy, of which the console said nothing */
var PN=C("kstuff-ng"); PN._k="kstuff-ng|n"; PN.here=false; PN.have=false;
PN.con={held:true,answered:true,running:false,pb:{f:"kstuff.elf",sha:"",v:""},pm:null,gh:null};
OUT.p=look(P); OUT.p14=look(P14); OUT.pn=look(PN);
FETCHES=[]; TOASTS=[]; phbDo(P,tile(),"run",false,1); await settle(); await advance(500);
OUT.press={posts:urls(function(f){ return f.method==="POST"; }), toasts:TOASTS.map(function(x){ return x[0]; })};
"""


def judge_fw_nameless(o, en):
    kp, ks, kn, kx, kp13, hv13, p, p14, pn = (o.get(x) or {} for x in ("kp", "ks", "kn", "kx", "kp13", "hv13", "p", "p14", "pn"))
    run, get, pr = o.get("run") or {}, o.get("get") or {}, o.get("press") or {}
    ks13 = en["phb_fw_other"].replace("{name}", "kstuff.elf").replace("{range}", "1.00-13.60").replace("{console}", "PS5").replace("{fw}", "14.42")
    return [
        (kp.get("acts") == [] and kp.get("fw") == ks13 and kp.get("build") == "" and "kstuff-14xx" not in (kp.get("m") or "")
         and (kp.get("tip") or "").startswith(ks13 + " \u2014 "),
         "fw, a copy no fact names: Kstuff-NG in a 14.42 PS5's folder, bytes nobody named, is never taken for the 14xx build - it is the build"
         " whose name it lies under, refused, with nothing to press", kp),
        (ks.get("acts") == [] and ks.get("fw") == ks13 and o.get("slot") is False and o.get("fetch") is False,
         "...and so is one only Payload Manager holds: neither its slot nor a download is pressed", [ks, o.get("slot"), o.get("fetch")]),
        (kn.get("acts") == [] and kn.get("fw") == ks13, "...and one with no fact about it at all", kn),
        (kx.get("acts") == [] and kx.get("fw") == ks13, "...and one that is there with no console facts at all", kx),
        (run.get("ok") is False and run.get("why") == "phb_fw_other" and o.get("runUrls") == [],
         "...and Run asks the console for nothing", [run, o.get("runUrls")]),
        (get.get("no") is False and " nofit" not in (get.get("cls") or "") and (get.get("tip") or "").endswith(" \u00b7 kstuff-14xx.elf"),
         "...while Get more offers the build of this firmware, by its name", get),
        (kp13.get("acts") == ["run"] and kp13.get("fw") == "" and kp13.get("build") == "" and hv13.get("acts") == ["run"] and hv13.get("fw") == "",
         "...and on 13.60 such a copy is pressed as in 4.0.1", [kp13, hv13]),
        (p.get("acts") == [] and p.get("fw") == ks13 and pr.get("posts") == [] and ks13 in (pr.get("toasts") or []),
         "...a PC's own file under a name no build has, bytes nobody named, is refused the same, and a press sends nothing", [p, pr]),
        (p14.get("acts") == ["run", "send"] and p14.get("build") == "kstuff-14xx.elf" and p14.get("fw") == "",
         "...while one under the 14xx build's own name is that build", p14),
        (pn.get("acts") == [] and pn.get("fw") == ks13,
         "...and with none on this PC, the console's own copy that Run would start - of which it said nothing - is refused too", pn),
    ]


FW_SAYS = FW_COMMON + r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cat=REALCAT; PHB.open=true;
/* running the old copy, a new one waiting for Run; running with nobody knowing which copy; a slot copy nobody can name - each
   on a firmware its build is not made for, and again on one it is */
var F=prep(C("ftpsrv","PS5"),"ftpsrv|f");
F.con={held:true,answered:true,running:true,pending:{why:"restart",v:"1.16.2-ng"},pb:{f:"ftpsrv.elf",sha:F.sha256,v:F.version},pm:null,gh:null};
var R=prep(C("ftpsrv","PS5"),"ftpsrv|r");
R.con={held:true,answered:true,running:true,version_from:"running-unknown",pb:{f:"ftpsrv.elf",sha:R.sha256,v:R.version},pm:null,gh:null};
var S=prep(C("omnipad-ps5"),"omnipad-ps5|s"); S.here=false; S.have=false;
S.con={held:true,answered:true,running:false,other_project:{},pb:null,pm:{f:"OmniPad-PS5.elf",sha:UNK,v:"",primary:true},gh:null};
PHB.items=[F,R,S];
PHB.fw="15.00"; OUT.f=look(F); OUT.r=look(R); PHB.fw="14.42"; OUT.s=look(S);
PHB.fw="14.42"; OUT.f42=look(F); OUT.r42=look(R); PHB.fw="13.60"; OUT.s13=look(S);
/* (4.0.2) THE CONSOLE RUNS ANOTHER VERSION THAN THIS PC'S FILE - Payload Manager 0.6.6 on 14.42, this PC's 0.6.5 made for 1.00-14.23:
   the sentence names this PC's file, not the item that runs; one running this PC's own version keeps the item's name */
var M=prep(C("pldmgr","PS5"),"pldmgr|m"); M.file="pldmgr_v0.6.5.elf"; M.version="0.6.5"; M.live=true; M.fw_range="1.00-14.23";
M.sha256="f1ae270dd4dfafba1a8f186f8437d0c0821fa4eaf9a91ddd25846a9da498102d";                       /* (this PC's 0.6.5 by its bytes: the catalogue's own entry is v0.6.7 since 4.0.4) */
M.con={held:false,answered:true,running:true,version:"0.6.6",version_from:"pm-self",run_version:"0.6.6",pb:null,pm:null,gh:null};
var N=prep(C("pldmgr","PS5"),"pldmgr|n"); N.file="pldmgr_v0.6.5.elf"; N.version="0.6.5"; N.live=true; N.fw_range="1.00-14.23";
N.sha256="f1ae270dd4dfafba1a8f186f8437d0c0821fa4eaf9a91ddd25846a9da498102d";
N.con={held:false,answered:true,running:true,version:"0.6.5",version_from:"pm-self",run_version:"v0.6.5",pb:null,pm:null,gh:null};
PHB.items=[M]; PHB.fw="14.42"; OUT.m=look(M); PHB.items=[N]; OUT.n=look(N);
"""


def judge_fw_says(o, en):
    f, r, s, f42, r42, s13 = (o.get(x) or {} for x in ("f", "r", "s", "f42", "r42", "s13"))
    fts = en["phb_fw_other"].replace("{name}", "FTP server").replace("{range}", "1.00-14.42").replace("{console}", "PS5").replace("{fw}", "15.00")
    oms = en["phb_fw_other"].replace("{name}", "OmniPad PS5").replace("{range}", "7.00-13.60").replace("{console}", "PS5").replace("{fw}", "14.42")
    press = [en[k] for k in ("phb_pending_restart", "phb_run_unknown")]
    unproven = en["phb_upd_slot_unproven"].split("{stem}")[0]
    return [
        (f.get("acts") == [] and f.get("m") == en["phb_running"] + " \u00b7 " + fts and f.get("fw") == fts,
         "fw, a tile with nothing to press: one that runs keeps its word first - 'Running \u00b7 ...' - so the sentence is about the copy a press would deliver", f),
        (f.get("sub") is None and f.get("fx") is None and r.get("sub") is None and r.get("fx") is None and r.get("acts") == []
         and not any(x in (f.get("tip") or "") + (r.get("tip") or "") for x in press),
         "...and never says 'press Run' - on its second line or in its tooltip", [f, r]),
        (s.get("acts") == [] and s.get("fw") == oms and s.get("sub") is None and unproven not in (s.get("tip") or ""),
         "...nor 'send the one you want from its tile'", s),
        (f42.get("sub") == en["phb_pending_restart"] and f42.get("fx") == en["phb_pending_restart"] and r42.get("sub") == en["phb_run_unknown"]
         and (s13.get("sub") or "").startswith(unproven),
         "...where its build fits, what is left to do is said as ever", [f42.get("sub"), r42.get("sub"), s13.get("sub")]),
        ((o.get("m") or {}).get("fw") == en["phb_fw_other"].replace("{name}", "pldmgr_v0.6.5.elf").replace("{range}", "1.00-14.23")
         .replace("{console}", "PS5").replace("{fw}", "14.42")
         and (o.get("n") or {}).get("fw") == en["phb_fw_other"].replace("{name}", "Payload Manager").replace("{range}", "1.00-14.23")
         .replace("{console}", "PS5").replace("{fw}", "14.42"),
         "...the console runs another version than this PC's file (Payload Manager 0.6.6 over this PC's 0.6.5): the sentence names "
         "this PC's file - and the item, where the copy that runs is this PC's version", [o.get("m"), o.get("n")]),
    ]


FW_PILL = r"""
/* (4.0.2) THE HEADER'S PILL WITH TWO PS5s: the first at .80 switched off, a second at .102 answering as PS5 2 */
state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",ip:"10.0.0.80",online:false},{id:"ps4",platform:"ps4",name:"PS4",ip:"10.0.0.91",online:false},
                {id:"ps5-1",platform:"ps5",name:"PS5 2",ip:"10.0.0.102",online:true}];
var H={ps5_ip:"10.0.0.80",connected:false,engine_ready:false,ps4_ip:"10.0.0.91",ps4_online:false,ps4_engine_ready:false};
state.console="ps5-1"; OUT.two=connPillFor(H,"ps5",true);
state.console="ps5"; OUT.one=connPillFor(H,"ps5",true);
state.console="ps4"; OUT.p4=connPillFor(H,"ps4",true);
state.console="all"; OUT.all=connPillFor(H,"ps5",true);
state.console="ps5-1"; OUT.served=connPillFor(H,"ps5",false);
var H2={ps5_ip:"10.0.0.80",connected:true,engine_ready:true}; state.console="ps5"; OUT.first=connPillFor(H2,"ps5",true);
/* (4.0.3) a PC that sends each console's facts in health (console_list): PS5 2's own entry, its engine not ready yet; and a
   console whose look did not finish (online null), never "offline" */
var H3={ps5_ip:"10.0.0.80",connected:false,engine_ready:false,console_list:[{id:"ps5-1",online:true,engine_ready:false}]};
state.console="ps5-1"; state.consoles[2].online=false; OUT.list=connPillFor(H3,"ps5",true); state.consoles[2].online=true;
state.consoles[2].online=null; OUT.chk=connPillFor(H,"ps5",true); state.consoles[2].online=true;
"""


def judge_fw_pill(o):
    want = lambda nm, ip, on: {"nm": nm, "ip": ip, "on": on, "rdy": on}
    return [
        (o.get("two") == want("PS5 2 ", "10.0.0.102", True),
         "fw, the header's pill: PS5 2 picked is PS5 2 - its own address and that it answers, not the first PS5's", o.get("two")),
        (o.get("one") == want("PS5 ", "10.0.0.80", False) and o.get("p4") == want("PS4 ", "10.0.0.91", False)
         and o.get("all") == want("PS5 ", "10.0.0.80", False) and o.get("first") == want("PS5 ", "10.0.0.80", True),
         "...the first console of each kind, and All, are read as in 4.0.1", [o.get("one"), o.get("p4"), o.get("all"), o.get("first")]),
        # 4.0.3 (CONTRACT 1.10): DELIBERATELY FLIPPED. 4.0.2 asserted that on a console's own page the pill named the first
        # PS5 (10.0.0.80) - on PS5 2's own TV. The pill is about the console the page is about on every lane now.
        (o.get("served") == want("PS5 2 ", "10.0.0.102", True),
         "...and on a console's own page it is that console too (4.0.3: PS5 2's own TV names PS5 2, not the first PS5)",
         o.get("served")),
        (o.get("list") == {"nm": "PS5 2 ", "ip": "10.0.0.102", "on": True, "rdy": False},
         "...read from health's own entry for it when the PC sends one: answering, its engine not ready", o.get("list")),
        (o.get("chk") == {"nm": "PS5 2 ", "ip": "10.0.0.102", "on": False, "rdy": False, "chk": True},
         "...and a console nobody could hear either way is 'checking', never offline", o.get("chk")),
    ]


FW_TABS = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5-1"; PHB.items=[]; PHB.fw="";
state.consoles=[{id:"ps4",platform:"ps4",name:"PS4",fw:"13.52"},{id:"ps5",platform:"ps5",name:"PS5",fw:"13.60"},{id:"ps5-1",platform:"ps5",name:"PS5 2",fw:"14.42"}];
/* a browser whose sort does not keep equals in their order (an ES5 one need not) */
var _sort=Array.prototype.sort;
Array.prototype.sort=function(cmp){ var a=this.slice(), out=[], i, j, k;
  for(i=a.length-1;i>=0;i--){ j=0; while(j<out.length && cmp(out[j],a[i])<=0) j++; out.splice(j,0,a[i]); }
  for(k=0;k<out.length;k++) this[k]=out[k]; return this; };
OUT.cs=phbConsoles().map(function(c){ return [c.id,c.plat,phbTabWords(c)]; });
Array.prototype.sort=_sort;
DOM["#phbTabs"]=new FakeEl("div","");
NET=function(u){ return {ok:true,api:2,platform:"PS5",console:"ps5",items:[],sig:"z"}; };
phbPaint();
OUT.btn=DOM["#phbTabs"].children.map(function(b){ return [b.textContent, b.classList.contains("active")]; });
FETCHES=[]; DOM["#phbTabs"].children[0].onclick(); await settle(); await advance(500);
OUT.asked=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads?console=")===0; }).map(pathOf);
/* one console of a platform: the tab it always was */
state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",fw:"13.60"},{id:"ps4",platform:"ps4",name:"PS4"}];
PHB.console="ps5"; PHB.platform="PS5"; DOM["#phbTabs"]=new FakeEl("div",""); phbPaint();
OUT.one=phbConsoles(); OUT.onebtn=DOM["#phbTabs"].children.map(function(b){ return [b.textContent, b.classList.contains("active"), b.getAttribute("data-cid")]; });
"""


def judge_fw_tabs(o, en):
    return [
        (o.get("cs") == [["ps5", "PS5", "PS5 \u00b7 13.60"], ["ps5-1", "PS5", "PS5 2 \u00b7 14.42"], ["ps4", "PS4", "PS4"]],
         "fw, two consoles of a platform: a tab each - its own id, name and firmware - PS5 first and in the fleet's order on any browser", o.get("cs")),
        (o.get("btn") == [["PS5 \u00b7 13.60", False], ["PS5 2 \u00b7 14.42", True], ["PS4", False]],
         "...drawn so, and the one shown is the console the panel is about, by its id", o.get("btn")),
        ((o.get("asked") or [""])[0].startswith("/api/payloads?console=ps5") and "ps5-1" not in (o.get("asked") or [""])[0],
         "...and a press of the other PS5's tab asks for that console", o.get("asked")),
        (o.get("one") == [{"id": "ps5", "plat": "PS5", "name": "PS5"}, {"id": "ps4", "plat": "PS4", "name": "PS4"}]
         and o.get("onebtn") == [["PS5", True, None], ["PS4", False, None]],
         "...and one console of a platform is the tab it always was", [o.get("one"), o.get("onebtn")]),
    ]


FW_TEXT = r"""
OUT.t=[phbFwRangeText("-14.23"),phbFwRangeText("14.00-"),phbFwRangeText("1.00-13.60,14.00-14.42"),phbFwRangeText("13.60"),phbFwRangeText("x")];
"""


def fw_402(page, html, en):
    for k in ("phb_fw_other", "phb_fw_unknown", "phb_fw_none", "phb_first_absent"):
        ok(k in en, "the English dictionary has %s" % k)
    check("fw, another firmware", page, html, FW_OTHER, lambda o: judge_fw_other(o, en), [
        ("phbActs", "  if(phbFwNo(it)) return out;\n", ""),
        ("phbFwFit", "  if(ok===false && (fw>phbFw401() || phbFwAbove(r)))\n", "  if(false)\n"),
        ("phbTileLine", "  if(fit && fit.no) out.fw=fit.say;\n", ""),
        ("phbPaintTile", 'm.innerHTML=L.fw?((on?esc(L.word)+" · ":"")+esc(L.fw)):', "m.innerHTML="),
        ("phbPaintTile", "if(L.fw || L.build) m.classList.add(\"one\");", "if(false) m.classList.add(\"one\");"),
        ("phbPaintTile", "var absent=phbFwNo(it) || (", "var absent=("),
        ("phbDo", "  if(fwNo && fwNo.no){", "  if(false){"),
        ("phbWhyNot", "  if(fit && fit.no) return fit.say;\n", ""),
        ("phbPaint", "  if(!PHB.onConsole && !PHB.cat && !PHB.catP && phbFwNum(PHB.fw)>phbFw401() && Date.now()-(PHB.fwCatAt||0)>=60000){", "  if(false){"),
        ("phbPaint", " && Date.now()-(PHB.fwCatAt||0)>=60000){", "){"),
    ])
    check("fw, 13.60 and below", page, html, FW_SAME, lambda o: judge_fw_same(o, en), [
        ("phbFwFit", "  if(ok===false && (fw>phbFw401() || phbFwAbove(r)))\n", "  if(ok===false)\n"),
        ("phbFwFit", "  if(fw===null) return (vs.length", "  if(fw===null || fw<=1360) return (vs.length"),
        ("phbFw401", "return 1360;", "return 400;"),
    ])
    check("fw, not said yet", page, html, FW_UNKNOWN, lambda o: judge_fw_unknown(o, en), [
        ("phbFwFit", "if(fw===null) return (vs.length || it.fw_layer===true)?", "if(fw===null) return false?"),
        ("phbFwFit", "if(fw===null) return (vs.length || it.fw_layer===true)?", "if(fw===null) return true?"),
        ("phbFwFit", '  if(pin && typeof pin==="object" ? !(pin.console || pin.fw || pin.raw) : !phbPressConsole()) return null;\n', ""),
        ("phbFwFit", "if(fw===null) return (vs.length || it.fw_layer===true)?", "if(fw===null) return (it.fw_layer===true)?"),
        ("phbFwFit", "if(fw===null) return (vs.length || it.fw_layer===true)?", "if(fw===null) return (vs.length)?"),
    ])
    check("fw, a build for each firmware", page, html, FW_VARIANT, lambda o: judge_fw_variant(o, en), [
        ("phbFwWantName", "return (f && !f.no && f.want)?", "return false?"),
        ("phbTileLine", "  out.build=phbFwWantName(fit);\n", ""),
        ("phbPaintTile", '(L.build?(" · "+esc(L.build)):"")', '""'),
        ("phbFwFit", 'return ok===true?null:no("none"', 'return true?null:no("none"'),
        ("phbFetchRun", " && !phbFwNo(it,pin);", ";"),
        ("phbSlotRun", "  if(phbFwNo(it,pin)) return false;\n", ""),
        ("phbPaintTile", "!L.fw && !phbSlotRun(it)", "!phbSlotRun(it)"),
        ("phbFwFit", "  if(!vs.length || fw<=phbFw401()) return null;\n", "  if(!vs.length) return null;\n"),
        ("phbPaintTile", "  else if(L.build) tip.unshift(L.build);\n", ""),
    ])
    check("fw, Run on the console", page, html, FW_RUN, lambda o: judge_fw_run(o, en), [
        ("phbConsoleRun", "  if(fit && fit.no) return Promise.resolve(", "  if(false) return Promise.resolve("),
        ("phbRunFirst", "    if(xf && xf.no) return Promise.resolve(absent(x,xf.say));\n", ""),
        ("phbFwOf", 'return String(pin.fw||(pin.raw && typeof pin.raw.fw==="string" && pin.raw.fw)||"");', 'return String(PHB.fw||"");'),
        ("phbFirstOf", "    if(x && phbFwNo(x)) (items", "    if(false) (items"),
        ("phbFirstOf", " && !y.offer && ", " && "),
    ])
    check("fw, Get more and the console's own downloads", page, html, FW_GET, lambda o: judge_fw_get(o, en), [
        ("phbConsoleGet", "  if(gfit && gfit.no) return Promise.resolve(", "  if(false) return Promise.resolve("),
        ("phbConsoleGet", "var a=phbPickAsset(rel,it,(phbFwNum(fwv)>phbFw401())?fwv:undefined)", "var a=phbPickAsset(rel,it)"),
        ("phbFwSays", "    if(phbFwIn(r,fw)!==false || (fw<=phbFw401() && !phbFwAbove(r))) return null;\n", "    return null;\n"),
        ("phbChainPin", ' fw:String(PHB.fw||""),', ""),
        ("phbGetOne", "  if(gfit && gfit.no){", "  if(false){"),
        ("phbPaintGet", "nofit=!!(gf && gf.no && !h)", "nofit=false"),
        ("phbGetsPaint", " && !(gf && gf.no)", ""),
        ("phbConsoleGet", "(phbFwNum(fwv)>phbFw401())?fwv:undefined", "(phbFwNum(fwv)!==null)?fwv:undefined"),
        ("phbFwSays", " || (fw<=phbFw401() && !phbFwAbove(r))) return null;", ") return null;"),
        ("phbFwSays", " || (fw<=phbFw401() && !phbFwAbove(r))) return null;", " || (fw<=phbFw401())) return null;"),
        ("phbFwSays", '    k="phb_fw_none"; args={name:String(it.title||it.id||""),fw:phbFwStr(fw)};\n', "    return null;\n"),
        ("phbPaintGet", "if(nofit) tip.unshift(gf.say); else", "if(nofit); else"),
        ("phbPaintGet", 'L?(L.ver?L.ver+" \\u00b7 ":"")+L.word:wn', 'L?(L.ver?L.ver+" \\u00b7 ":"")+L.word+(wn?" \\u00b7 "+wn:""):wn'),
        ("phbPaintGet", 'tip.push(act+(wn?" \\u00b7 "+wn:""));', "tip.push(act);"),
    ])
    check("fw, a copy no fact names", page, html, FW_NAMELESS, lambda o: judge_fw_nameless(o, en), [
        ("phbFwFit", "  if(r===null && b && !get && vs.length && fw>phbFw401()){", "  if(false){"),
        ("phbFwFit", "  if(r===null && b && !get && vs.length && fw>phbFw401()){", "  if(r===null && b && vs.length && fw>phbFw401()){"),
        ("phbFwFit", "  if(r===null && b && !get && vs.length && fw>phbFw401()){", "  if(r===null && b && !get && vs.length){"),
        ("phbFwBuild", '  if(k && typeof k==="object") return', '  if(k && typeof k==="object" && (k.sha || k.v)) return'),
        ("phbFwBuild", '  if(PHB.onConsole && it.here===true) return {ver:"", sha:"", asset:""};\n', ""),
    ])
    check("fw, what a tile with nothing to press says", page, html, FW_SAYS, lambda o: judge_fw_says(o, en), [
        ("phbTileLine", "  if(out.fw && {phb_pending_restart:1,", "  if(false && {phb_pending_restart:1,"),
        ("phbTileLine", "phb_run_unknown:1,", ""),
        ("phbTileLine", ",phb_upd_slot_unproven:1", ""),
        ("phbPaintTile", '(on?esc(L.word)+" · ":"")+', ""),
        ("phbFwFit", "phbFwBuildName(it,b,r,plat)||phbFwFileName(it,b)||name", "phbFwBuildName(it,b,r,plat)||name"),
        ("phbFwFileName", "  if(!rv || !mv || rv===mv) return \"\";\n", ""),
    ])
    check("fw, two consoles of a platform", page, html, FW_TABS, lambda o: judge_fw_tabs(o, en), [
        ("phbConsoles", "    if(n[p]>1){", "    if(false){"),
        ("phbPaint", 'on=(cid!==null)?(cid===String(PHB.console||"")):(b.textContent===PHB.platform);', "on=(b.textContent===PHB.platform);"),
        ("phbTabWords", '(c.fw?" \\u00b7 "+c.fw:"")', '""'),
        ("phbConsoles", "|| (a-b); });", "|| 0; });"),
    ])
    check("fw, the header's pill", page, html, FW_PILL, judge_fw_pill, [
        ("connPillFor", "  if(!c || !c.ip || String(c.ip)===out.ip", "  if(true || !c || !c.ip || String(c.ip)===out.ip"),
        # (4.0.3) the 4.0.2 rule - the picker decides only on a PC's page (`picked`, the third argument) - put back
        ("connPillFor", "  if(id && id!==\"all\")\n", "  if(arguments[2] && id && id!==\"all\")\n"),
        ("connPillFor", "  v=(e && (e.online===true || e.online===false))?e.online:c.online;", "  v=c.online;"),
        ("connPillFor", "  if(v!==true && v!==false) out.chk=true;", ""),
    ])
    check("fw, a range as it is read", page, html, FW_TEXT,
          lambda o: [(o.get("t") == ["1.00-14.23", "14.00+", "1.00-13.60, 14.00-14.42", "13.60", "x"], "fw, a range as it is read", o.get("t"))], [
        ("phbFwRangeText", "lo=sp[i][0]||100;", "lo=sp[i][0];"),
        ("phbFwRangeText", "hi>=9999?", "false?"),
    ])


# =================================================================================================
# 4.0.3 (CONTRACT 2, U4 sections 6-7): EACH CONSOLE SHOWS WHAT ITS FIRMWARE TAKES, AND WHAT IT HIDES COMES BACK BY ITSELF
# =================================================================================================
# The core of what is known not to fit a PS5 on 14.42 - the system layer, each with a range its makers stop at 13.60 or below
# (R2): no data change of 4.0.3 makes any of these fit 14.42, so the case holds whatever else the catalogue says.
# 4.0.3 - fw_403 runs each of these on every pass (check()); what each turned red when it was watched:
# PERTURBED: phbFill without its phbFwHidden pass; phbGetList without its own -> "fw403, hidden on 14.42: fw, 14.42 hides what is known not to fit..."
# PERTURBED: phbFwHidden without its held / running / waiting exemption, or without phbWorks -> "...what runs there, a copy held there for
#   other firmware and one waiting to start keep their tiles", "...Get more keeps the one that runs"
# PERTURBED: phbFwHidden without Payload Manager's exemption, or judging a build per firmware by its copy -> "...Kstuff-NG (a Get brings its
#   14xx build), Payload Manager, this app and what is made for 14.42 stay"
# PERTURBED: phbFwFit without B1 (a press with nothing held judged by the entry alone) -> "...and the same on the console's own page" and
#   "fw403, B1: ... nothing offers a Run whose download would then be refused", "...a game's own panel on that console offers no Run of it"
# PERTURBED: phbFwHidden without the fold, or hiding a build per firmware at 13.60 -> "fw403, 13.60 hides nothing 4.0.1 showed: fw, 13.60
#   hides only builds made for newer firmware alone", "...on 4.03 an entry whose builds name no firmware that low ... never hidden"
# PERTURBED: phbFwSeen without the last firmware said; phbLoad without console_fw_seen, without the fleet's, without fw_known; phbFwFit
#   reading only the catalogue's fw_known -> "fw403, the last firmware said: ..." each its own check
# PERTURBED: phbFwFold without the build of the firmware said; phbFwHidden folding nothing a console holds -> "fw403, one tile per entry
#   with a build per firmware: ..." each
# PERTURBED: gameItemsFit filtering nothing, or by no last firmware said; gamePaint drawing a panel all of whose items are hidden ->
#   "fw403, a game's own panel: ..." each
# PERTURBED: phbUpsPaint's nTake or Update all taking a fw-now row; phbFwGetFit reading no row; phbUpRowSay taking its Get; phbUpFwSay
#   saying nothing; the unsure loop drawing a hidden item's other-firmware row; phbConsoleSweep asking nothing hidden, or on every Check;
#   phbRowsFor building an ordinary row of it, or one of a release no newer; phbUpOne's console lane running an installer for it ->
#   "fw403, back by itself: ..." each its own check
# PERTURBED: (fw_402, rewritten) FW_SAME's 13.60 pass picking builds by phbFwAbove (which phbFw401 moves) -> it let "return 400" through;
#   it uses the literal now. FW_GET's count is asked while the console has not said too: OnionHEN is no longer listed on 14.42.
# 4.0.3, more of them, the same way:
# PERTURBED: phbFwHidden without phbBusyOf; without phbOwedRow -> "fw403, hidden on 14.42: ...and so do one being pressed and
#   one a PC owes that console"
# PERTURBED: phbSecItems without its phbFwHidden filter; phbSecList without its own -> "fw403, hidden on 14.42: ...a file only
#   its user has is neither drawn in its section nor counted on the strip"
# PERTURBED: phbFwGetFit without its 13.60 rule -> "fw403, 13.60 hides nothing 4.0.1 showed: ...and by the newest release it
#   lists one made for 1.00-13.50"
# PERTURBED: phbLoad without the PC's table; laying it over nothing; keeping it on the console's own lane -> "fw403, the last firmware
#   said: ...laid over the catalogue's own table", "...and a console's own lane judges by its own catalogue"
# PERTURBED: phbOwedRow reading the Payloads panel's console first; phbFwGetFit without its other-console guard -> "fw403, a game's own
#   panel: ...a delivery a PC owes that very console", "...and an Updates row about the Payloads panel's console"
# PERTURBED: phbConsoleSweep keeping nothing a forced Check found; keeping it for any console and firmware; keeping it once the item is
#   held; forcing a project asked only for what is hidden -> "fw403, back by itself: ...yet keeps the row", "...for that
#   console and firmware alone", "...only while the item is still away", "...asks about it without forcing it", each

FW403_CORE = ("hyperhen", "onionhen", "ps5-linux-loader", "y2jb-autoloader", "pswloader", "ps5-bazzite-deck",
              "webkit-autoloader-installer")
FW403_KEEP = ("kstuff-ng", "pldmgr", "pkg-mutant-shop", "ftpsrv", "nanodns", "shadowmountplus", "ps5debug-ng")
FW403_COMMON = FW_COMMON + r"""
function NOC(){ return {held:false,answered:true,running:false,pending:null,pb:null,pm:null,gh:null}; }
function ids(l){ return l.map(function(i){ return i.id; }); }
function PS5(here,key){ return REALCAT.items.filter(function(i){ return String(i.platform||"").toUpperCase()==="PS5" && !i.superseded; }).map(function(i){
  var x=JSON.parse(JSON.stringify(i)); x._k=x.id+"|"+key; if(here && x.have!==false) x.here=true; else x.here=false; x.con=NOC(); return x; }); }
function said(x){ return !!(phbFwVariants(x).length || x.fw_layer===true || x.fw_range!=null || x.fw_since ||
                            (x.sha256 && (REALCAT.fw_known||{})[String(x.sha256).toLowerCase()])); }
function judged(x){ var f=phbFwFit(x); return f&&f.no?f.v:(f?"fits":"-"); }
function secIds(){ var out=[]; phbSecList().forEach(function(s){ if(s.k!=="all") phbSecItems(s.k).forEach(function(i){ out.push(i.id); }); }); return out; }
function pcLane(fw,seen){ API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5";
  PHB.cat=REALCAT; PHB.ups=[]; PHB.upsFor=""; PHB.fw=fw; PHB.fwSeen=seen; PHB.getv=false; }
"""

FW_HIDE = FW403_COMMON + r"""
/* ---- a PC's page, a console on 14.42 that holds none of it: the catalogue's PS5 tab */
pcLane("","");
var all=PS5(true,"p"); PHB.items=all;
/* (a PC whose Payload Manager is the published 0.6.6, made for up to 14.23: only the self-update exemption keeps its tile on 14.42 -
   the catalogue's own build is v0.6.7 since 4.0.4, rebuilt by its makers for 14.42, which fits there anyway) */
all.forEach(function(x){ if(x.id==="pldmgr"){ x.sha256="43817f3d8bc7ab7fde0d38b042b16bd5593999ffca00cbcceef0d9efde087e43"; x.version="0.6.6"; x.file="pldmgr_v0.6.6.elf"; } });
OUT.base={shown:ids(phbFill(null,"")), gets:ids(phbGetList(""))};
PHB.fw=PHB.fwSeen="14.42";
OUT.pc={shown:ids(phbFill(null,"")), gets:ids(phbGetList("")), secs:secIds(),
        verdict:all.map(function(x){ return [x.id, x.kind, judged(x), phbFwHidden(x), said(x)]; })};
/* ...one known not to fit that runs there, one held there for other firmware, one waiting to start: each is a fact about that
   console, and keeps its tile */
function one(id){ return all.filter(function(i){ return i.id===id; })[0]; }
var HY=one("hyperhen"), ON=one("onionhen"), YJ=one("y2jb-autoloader");
HY.con.running=true; HY.live=true; ON.con.held=true; ON.con.pb={f:"OnionHEN.elf",sha:ON.sha256,v:ON.version}; YJ.con.pending={why:"restart",v:"x"};
OUT.kept=ids(phbFill(null,""));
/* ...and Get more still leaves out what a Get would bring for another firmware, held or not - but never what runs */
OUT.keptGets=ids(phbGetList(""));
HY.con.running=false; HY.live=false; ON.con.held=false; ON.con.pb=null; YJ.con.pending=null;
/* ...one being pressed, and one a PC owes that console (a held row of the queue), keep theirs too - and a row owed to
   another console keeps nothing on this one */
var PW=one("pswloader"), BZ=one("ps5-bazzite-deck"), LL=one("ps5-linux-loader");
PHB.busy={}; PHB.busy[PW._k]="Sending";
state.serverTasks=[{id:"o1",state:"held",waits:"offline",phb:{item:"ps5-bazzite-deck",platform:"PS5",act:"send",targets:["ps5"]}},
                   {id:"o2",state:"held",waits:"offline",phb:{item:"ps5-linux-loader",platform:"PS5",act:"send",targets:["ps5-1"]}}];
OUT.busyOwed=ids(phbFill(null,""));
PHB.busy={}; state.serverTasks=[];
/* ...and a file only its user has, not here yet (local_only: a dimmed tile of its section, which All does not show), is
   not drawn there either, nor counted on the strip - on 13.60, where it fits, it is */
var LO={id:"lonly",kind:"payload",platform:"PS5",title:"LOnly",file:"lonly.elf",asset:"lonly",local_only:true,here:false,have:false,
        section:"tools",fw_range:"-13.60",version:"1.0",_k:"lonly|",con:NOC()};
function secN(k){ var l=phbSecList(), i; for(i=0;i<l.length;i++) if(l[i].k===k) return l[i].n; return 0; }
PHB.items=all; var LN0=secN("tools");
PHB.items=all.concat([LO]); OUT.lsec={sec:ids(phbSecItems("tools")), n:secN("tools"), n0:LN0};
PHB.fw=PHB.fwSeen="13.60"; OUT.lsec13={sec:ids(phbSecItems("tools")), n:secN("tools")};
PHB.fw=PHB.fwSeen="14.42"; PHB.items=all;
/* ---- the console's own page, 14.42, holding none of them: a press would fetch each, and is judged as that Get */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.console="25301f11020487ef"; PHB.tls="ok"; PHB.caps={load_slot:1}; PHB.conApi=2;
PHB.items=PS5(false,"c"); PHB.fw=PHB.fwSeen="";
OUT.cbase={shown:ids(phbFill(null,"")), gets:ids(phbGetList(""))};
PHB.fw=PHB.fwSeen="14.42";
OUT.con={shown:ids(phbFill(null,"")), gets:ids(phbGetList(""))};
"""


def judge_fw_hide(o, en):
    pc, con, base, cbase = (o.get(k) or {} for k in ("pc", "con", "base", "cbase"))
    shown, gets, secs = set(pc.get("shown") or []), set(pc.get("gets") or []), set(pc.get("secs") or [])
    drawn = set(base.get("shown") or [])                   # (what the grid draws with no firmware said: 4.0.2's tab)
    verdict = pc.get("verdict") or []
    hidden = [v for v in verdict if v[3] and v[0] in drawn]
    keep = [k for k in FW403_KEEP if k in drawn]
    silent = [v[0] for v in verdict if not v[4] and v[0] in drawn]
    # (4.0.3: a homebrew whose makers say it stops at 13.60 - PC5, PS5SX2, Playtendoh, written by the catalogue - is
    # hidden like any build known not to fit; the rule this check guards is "unknown is never hidden")
    hb = [v[0] for v in verdict if v[1] == "homebrew" and not v[4] and v[0] in drawn]
    core = set(FW403_CORE) & drawn & set(base.get("gets") or [])
    return [
        (len(core) >= 6 and not (core & shown) and not (core & gets) and not (core & secs),
         "fw, 14.42 hides what is known not to fit: the system layer made for 13.60 and below is in no grid, no section and not in "
         "Get more, on a PC's page", [sorted(core & shown), sorted(core & gets), sorted(core & secs)]),
        (all(v[2] in ("other", "none") for v in hidden) and len(hidden) >= len(core) and drawn - shown == set(v[0] for v in hidden),
         "...and only that: every tile hidden is one the firmware rule calls made for other firmware, or with no build for it",
         [v for v in hidden if v[2] not in ("other", "none")] or sorted(drawn - shown)),
        (len(keep) >= 6 and all(k in shown for k in keep),
         "...Kstuff-NG (a Get brings its 14xx build), Payload Manager, this app and what is made for 14.42 stay", [k for k in keep if k not in shown]),
        # (4.0.3: the catalogue now writes the makers' firmware words for many more entries, so fewer say nothing - the
        # floors keep the check from passing over an empty list)
        (len(hb) >= 8 and all(h in shown for h in hb) and len(silent) >= 10 and all(s in shown for s in silent),
         "...and so does every homebrew and every item that says nothing of firmware - unknown is never hidden",
         [len(hb), len(silent)] + [x for x in hb + silent if x not in shown][:6]),
        (all(x in (o.get("kept") or []) for x in ("hyperhen", "onionhen", "y2jb-autoloader")),
         "...what runs there, a copy held there for other firmware and one waiting to start keep their tiles", o.get("kept")),
        (all(x in (o.get("busyOwed") or []) for x in ("pswloader", "ps5-bazzite-deck"))
         and "ps5-linux-loader" not in (o.get("busyOwed") or []),
         "...and so do one being pressed and one a PC owes that console - a delivery owed to another console keeps nothing "
         "here", o.get("busyOwed")),
        ("lonly" not in ((o.get("lsec") or {}).get("sec") or []) and (o.get("lsec") or {}).get("n") == (o.get("lsec") or {}).get("n0")
         and "lonly" in ((o.get("lsec13") or {}).get("sec") or []) and (o.get("lsec13") or {}).get("n", 0) >= 1,
         "...a file only its user has is neither drawn in its section nor counted on the strip - on 13.60 it is",
         [o.get("lsec"), o.get("lsec13")]),
        ("hyperhen" in (o.get("keptGets") or []) and "onionhen" not in (o.get("keptGets") or []),
         "...Get more keeps the one that runs and leaves out the held copy's Get, which is for other firmware", o.get("keptGets")),
        (core <= set(cbase.get("shown") or []) and not (core & set(con.get("shown") or [])) and not (core & set(con.get("gets") or []))
         and "kstuff-ng" in (con.get("shown") or []) and "pldmgr" in (con.get("shown") or []),
         "...and the same on the console's own page, where nothing is held: a press would fetch it, judged as that Get (B1)",
         [sorted(core & set(con.get("shown") or [])), sorted(core & set(con.get("gets") or []))]),
    ]


FW_HIDE_LOW = FW403_COMMON + r"""
/* ---- 13.60: what 4.0.1 never listed - a build made for newer firmware alone (an El Nino installer, kstuff-14xx.elf) - and
   nothing else */
pcLane("13.60","13.60");
var all=PS5(true,"p");
var EL={id:"elnino-like",kind:"payload",platform:"PS5",title:"El Nino",file:"eymenhuda-elninoautoloader.elf",repo:"x/el",asset:"el",
        fw_range:"14.00-14.42",fw_layer:true,on_update:"run-once",here:true,have:true,_k:"el|",con:NOC(),version:"1.0.7"};
var K14=prep(C("kstuff-ng"),"kstuff-ng|14"); K14.file="kstuff-14xx.elf"; K14.sha256=SHA14; K14.con=NOC();
PHB.items=all.concat([EL,K14]);
OUT.low={shown:ids(phbFill(null,"")), gets:ids(phbGetList("")),
         hid:PHB.items.filter(function(x){ return phbFwHidden(x); }).map(function(x){ return x.id+"|"+(x.file||""); }).sort(),
         ghid:PHB.items.filter(function(x){ return phbFwHidden(x,null,true); }).map(function(x){ return x.id; }).sort(),
         newerOnly:PHB.items.filter(function(x){ return phbFwHidden(x) || phbFwHidden(x,null,true); }).map(function(x){
           var r=phbFwRangeFor(x,"PS5",x.version,x.sha256,x.file); return [x.id+"|"+(x.file||""), r, !!r && phbFwAbove(r)]; })};
/* ...and on 4.03 an entry whose builds name no firmware that low is the build 4.0.1 takes - never hidden (FW_VARIANT's LOW) */
var LOW={id:"lowv",kind:"payload",platform:"PS5",title:"LowV",file_as:"a.elf",file:"a.elf",repo:"x/lowv",asset:"a",fw_layer:true,_k:"lowv|",
  here:true,have:true,curated_key:"lowv",con:NOC(),
  variants:[{asset_name:"a.elf",file_as:"a.elf",fw_range:"5.00-13.60","default":true},{asset_name:"b.elf",file_as:"b.elf",fw_range:"14.00-14.42"}]};
PHB.items=[LOW]; PHB.fw=PHB.fwSeen="4.03"; OUT.low403=[phbFwHidden(LOW), phbFwHidden(LOW,null,true)];
PHB.fw=PHB.fwSeen="15.00"; OUT.low15=[phbFwHidden(LOW), phbFwHidden(LOW,null,true)];
/* ...and Get more by the newest release the Updates list read: on 13.60 one made for 1.00-13.50 is listed, as 4.0.1
   listed it (only a build for newer firmware alone is hidden there) - and one made for 14.xx alone is not */
var OM={id:"omx",kind:"payload",platform:"PS5",title:"OmX",file:"omx.elf",repo:"x/omx",asset:"omx",fw_range:"7.00-13.60",version:"1.0",
        here:false,have:false,_k:"omx|",con:NOC()};
PHB.items=[OM]; PHB.fw=PHB.fwSeen="13.60"; PHB.upsFor=PHB.console;
PHB.ups=[{id:"omx",platform:"PS5",title:"OmX",have:"",tag:"2.0",newer:true,why:"",asset:"omx-2.0.elf",fw_range:"1.00-13.50"}];
OUT.get1350=phbFwHidden(OM,null,true);
PHB.ups[0].fw_range="14.00-14.42"; OUT.get14=phbFwHidden(OM,null,true);
PHB.ups=[]; PHB.upsFor="";
"""


def judge_fw_hide_low(o, en):
    low = o.get("low") or {}
    return [
        ({"elnino-like|eymenhuda-elninoautoloader.elf", "kstuff-ng|kstuff-14xx.elf"} <= set(low.get("hid") or [])
         and all(x[2] for x in low.get("newerOnly") or [[None, None, False]]),
         "fw, 13.60 hides only builds made for newer firmware alone: an El Nino installer, and the 14xx build of an entry this PC "
         "holds both builds of - nothing 4.0.1 showed", low.get("hid")),
        (o.get("low403") == [False, False] and o.get("low15") == [True, True],
         "...on 4.03 an entry whose builds name no firmware that low is the build 4.0.1 takes, never hidden (above 13.60 it is)",
         [o.get("low403"), o.get("low15")]),
        ("elnino-like" in (low.get("ghid") or []) and "elnino-like" not in (low.get("gets") or []) and "kstuff-ng" in (low.get("gets") or []),
         "...and Get more leaves out only the installer made for 14.xx", low.get("ghid")),
        (o.get("get1350") is False and o.get("get14") is True,
         "...and by the newest release it lists one made for 1.00-13.50, as 4.0.1 did, and leaves out one for 14.xx alone",
         [o.get("get1350"), o.get("get14")]),
    ]


FW_HIDE_STICKY = FW403_COMMON + r"""
/* ---- a console that has not said its firmware in this answer, which said 14.42 before: the same tab, and every press waits */
pcLane("","14.42");
var all=PS5(true,"p"); PHB.items=all;
var K=all.filter(function(i){ return i.id==="kstuff-ng"; })[0];
OUT.sticky={shown:ids(phbFill(null,"")), gets:ids(phbGetList("")), kacts:phbActs(K).map(function(a){ return a.k; }), kwhy:phbWhyNot(K)};
PHB.fwSeen=""; OUT.none={shown:ids(phbFill(null,"")), gets:ids(phbGetList(""))};
/* ---- phbLoad: the PC's console_fw_seen, the fleet's firmware when the PC sends none, and the PC's own fw_known */
PHB.items=[]; PHB.sig=""; PHB.fwKnown=null;
var FK={}; FK[UNK]={fw_range:"1.00-14.42"};
NET=function(u){ if(pathOf(u).indexOf("/api/payloads")===0)
  return {ok:true,api:2,platform:"PS5",console:"ps5",console_id:"ps5",console_answered:true,console_fw:"",console_fw_seen:"14.42",
          fw_known:FK,items:[],sig:"z1"}; return {ok:true}; };
await phbLoad(false); OUT.load={fw:PHB.fw, seen:PHB.fwSeen, fk:!!(PHB.fwKnown && PHB.fwKnown[UNK]),
                                cat:!!(PHB.fwKnown && PHB.fwKnown[SHA14] && (REALCAT.fw_known||{})[SHA14])};
state.consoleById={ps5:{id:"ps5",platform:"ps5",fw:"13.60"}}; PHB.sig="";
NET=function(u){ if(pathOf(u).indexOf("/api/payloads")===0)
  return {ok:true,api:2,platform:"PS5",console:"ps5",console_id:"ps5",console_answered:true,console_fw:"",items:[],sig:"z2"}; return {ok:true}; };
await phbLoad(false); OUT.fleet={fw:PHB.fw, seen:PHB.fwSeen};
/* ...and the console's own lane judges by its own catalogue again, not by the table of a PC it no longer asks */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.console="25301f11020487ef"; PHB.cat=REALCAT; PHB.sig=""; PHB.conApi=2;
PHB.fwKnown={}; PHB.fwKnown[UNK]={fw_range:"-13.60"};
NET=function(u){ if(pathOf(u).indexOf("/api/payloads")===0)
  return {ok:true,api:2,items:null,console:"25301f11020487ef",fw:"14.42",platform:"PS5",
          state:{live:[],have:[],pm:[],kept:[],taken:[],apps:[]}};
  if(u.indexOf("payloads-catalog.json")>=0) return REALCAT; return {ok:true}; };
await phbLoad(false); OUT.conKnown=PHB.fwKnown;
state.onConsole=false; state.consoleById={};
/* ...and the PC's fw_known outranks the catalogue's: a PC copy whose bytes only the PC has learned a range of */
pcLane("14.42","14.42"); PHB.fwKnown={}; PHB.fwKnown[UNK]={fw_range:"-13.60"};
var Z={id:"zz",kind:"payload",platform:"PS5",title:"Zz",file:"zz.elf",repo:"x/zz",asset:"zz",here:true,have:true,sha256:UNK,version:"1",_k:"zz|",con:NOC()};
PHB.items=[Z]; OUT.learned=ids(phbFill(null,""));
"""


def judge_fw_hide_sticky(o, en):
    st, none = o.get("sticky") or {}, o.get("none") or {}
    core = set(FW403_CORE)
    un = en["phb_fw_unknown"].replace("{name}", "Kstuff-NG").replace("{console}", "PS5")
    return [
        (not (core & set(st.get("shown") or [])) and not (core & set(st.get("gets") or [])) and "kstuff-ng" in (st.get("shown") or []),
         "fw, a console that said 14.42 before and says nothing now: its tab keeps 14.42's shape (the last firmware it said)",
         sorted(core & set(st.get("shown") or []))),
        (st.get("kacts") == [] and st.get("kwhy") == un,
         "...and nothing is pressed on it: a press still waits for the firmware said now", [st.get("kacts"), st.get("kwhy")]),
        (core <= set(none.get("shown") or []) and core <= set(none.get("gets") or []),
         "...a console that has never said one hides nothing", sorted(core - set(none.get("shown") or []))),
        ((o.get("load") or {}).get("fw") == "" and (o.get("load") or {}).get("seen") == "14.42" and (o.get("load") or {}).get("fk") is True,
         "...the panel's answer gives the firmware the tab is drawn for (console_fw_seen) apart from the one a press reads, and "
         "the PC's own table of build ranges (fw_known)", o.get("load")),
        ((o.get("load") or {}).get("cat") is True,
         "...laid over the catalogue's own table, never in its place: a carried build only the catalogue names keeps its range",
         o.get("load")),
        (o.get("conKnown") is None,
         "...and a console's own lane judges by its own catalogue again, not by the PC table of an earlier answer",
         o.get("conKnown")),
        (o.get("fleet") == {"fw": "", "seen": "13.60"}, "...and where the PC sends none, the fleet's firmware for that console",
         o.get("fleet")),
        (o.get("learned") == [], "...a range only the PC knows of a build's bytes hides it as the catalogue's would", o.get("learned")),
    ]


FW_FOLD = FW403_COMMON + r"""
/* ---- this PC holds both builds of Kstuff-NG: one tile for the console's firmware */
pcLane("14.42","14.42");
var K13=prep(C("kstuff-ng"),"kstuff-ng|13"); K13.file="kstuff.elf"; K13.sha256=SHA13; K13.con=NOC();
var K14=prep(C("kstuff-ng"),"kstuff-ng|14"); K14.file="kstuff-14xx.elf"; K14.sha256=SHA14; K14.con=NOC();
var FT=prep(C("ftpsrv","PS5")); FT.con=NOC();
PHB.items=[K13,K14,FT];
function ks(){ return phbFill(null,"").filter(function(i){ return i.id==="kstuff-ng"; }).map(function(i){ return i.file; }); }
OUT.f42=ks(); PHB.fw=PHB.fwSeen="13.60"; OUT.f13=ks(); PHB.fw=PHB.fwSeen=""; OUT.fnone=ks();
/* ...also where the console holds the entry: the PC's other build is not another program there */
K13.con.held=true; K14.con.held=true; PHB.fw=PHB.fwSeen="14.42"; OUT.held=ks();
OUT.direct=phbFwFold([K13,K14,FT],"14.42").map(function(i){ return i===K14?"k14":i===K13?"k13":i===FT?"ft":"?"; });
"""


def judge_fw_fold(o, en):
    return [
        (o.get("f42") == ["kstuff-14xx.elf"] and o.get("f13") == ["kstuff.elf"],
         "fw, both builds of an entry on this PC: one tile - kstuff-14xx.elf for 14.42, kstuff.elf for 13.60", [o.get("f42"), o.get("f13")]),
        (sorted(o.get("fnone") or []) == ["kstuff-14xx.elf", "kstuff.elf"],
         "...while the console has never said its firmware, both, as in 4.0.2", o.get("fnone")),
        (o.get("held") == ["kstuff-14xx.elf"], "...and where the console holds the entry, the same one tile", o.get("held")),
        (o.get("direct") == ["k14", "ft"], "...phbFwFold, phbRowsFor's own rule, keeps everything else as it is",
         o.get("direct")),
    ]


FW_B1 = FW403_COMMON + r"""
/* ---- the console's own page: two items whose range lives in fw_since, held by nobody - a press would fetch the release */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.platform="PS5"; PHB.console="25301f11020487ef"; PHB.cat=REALCAT;
PHB.tls="ok"; PHB.caps={load_slot:1}; PHB.conApi=2; PHB.ups=[]; PHB.upsFor="";
function nh(id,plat){ var x=C(id,plat); x._k=id+"|n"; x.here=false; x.con=NOC(); return x; }
var WK=nh("webkit-autoloader-installer"), PP=nh("ps-patch-system"), FT=nh("ftpsrv","PS5");
PHB.items=[WK,PP,FT];
function acts(x){ return phbActs(x).map(function(a){ return a.k; }); }
PHB.fw=PHB.fwSeen="14.42";
OUT.f42={wk:acts(WK), pp:acts(PP), ft:acts(FT), wkf:phbFetchRun(WK), ppf:phbFetchRun(PP), ppw:phbWhyNot(PP)};
var d={onCon:true, all:[PP,WK], items:[PP,WK], cid:"25301f11020487ef",
       pin:{tls:"ok",caps:{load_slot:1},raw:{fw:"14.42"},fw:"14.42",console:"25301f11020487ef",onConsole:true,api:2}};
OUT.g42=gameRow(PP,d,"").acts.map(function(a){ return a.k; });
PHB.fw=PHB.fwSeen="13.60";
OUT.f13={pp:acts(PP), ppf:phbFetchRun(PP)};
"""


def judge_fw_b1(o, en):
    f42, f13 = o.get("f42") or {}, o.get("f13") or {}
    return [
        (f42.get("wk") == [] and f42.get("pp") == [] and f42.get("wkf") is False and f42.get("ppf") is False,
         "fw, B1: on a 14.42 console's own page nothing offers a Run whose download would then be refused - the press is judged "
         "as the Get it is (PS Patch System, the WebKit installer: their range lives in fw_since)", f42),
        ("13.60" in (f42.get("ppw") or "") and "14.42" in (f42.get("ppw") or ""),
         "...and the tile says why, as its download would", f42.get("ppw")),
        (f42.get("ft") == ["run"] and f13.get("pp") == ["run"] and f13.get("ppf") is True,
         "...while what fits 14.42 runs, and on 13.60 it runs as in 4.0.1", [f42.get("ft"), f13]),
        (o.get("g42") == [], "...a game's own panel on that console offers no Run of it either", o.get("g42")),
    ]


FW_GAME = FW403_COMMON + r"""
/* ---- a game's own panel, about the PS5 on 14.42 (the picker's), on a PC's page: what its firmware is known not to take is not
   listed, a copy held there is, and the section goes when nothing is left */
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.platform="PS5"; PHB.console="ps5"; PHB.fw="13.60"; PHB.fwSeen="13.60";
state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",fw:"13.60"},{id:"ps5-1",platform:"ps5",name:"PS5 2",fw:"14.42"}];
state.consoleById={ps5:state.consoles[0],"ps5-1":state.consoles[1]};
function gi(id,extra){ var x={id:id,kind:"payload",platform:"PS5",title:id.toUpperCase(),file:id+".elf",repo:"x/"+id,asset:id,version:"1.0",
  here:true,have:true,path:"Game Mods/PS5/GTA 6/"+id+".elf",game:{title_ids:["PPSA38500"],name:"Grand Theft Auto VI",folder:"GTA 6"},con:NOC()};
  for(var k in extra) x[k]=extra[k]; return x; }
var G=gi("gfix",{fw_range:"-13.60"}), H=gi("gplain",{}), K=gi("gheld",{fw_range:"-13.60"}); K.con.held=true;
PHB.cat={items:[G,H,K]};
var FW="14.42", SEEN="14.42", LIST=[G,H,K];
NET=function(u){ if(pathOf(u).indexOf("/api/payloads?console=")===0)
  return {ok:true,api:2,platform:"PS5",console:"ps5-1",console_fw:FW,console_fw_seen:SEEN,items:JSON.parse(JSON.stringify(LIST))};
  return {ok:true}; };
async function pc(){ var d=await gameItemsLoad({title_id:"PPSA38500"},"ps5-1"); return d?{items:d.items.map(function(i){ return i.id; }),hid:d.hid}:null; }
OUT.p42=await pc(); FW="13.60"; SEEN="13.60"; OUT.p13=await pc(); FW=""; SEEN="14.42"; OUT.pseen=await pc(); FW=""; SEEN=""; OUT.pnone=await pc();
/* ...a delivery a PC owes THAT console keeps its row there, one owed to the Payloads panel's console does not */
FW="14.42"; SEEN="14.42";
state.serverTasks=[{id:"o1",state:"held",waits:"offline",phb:{item:"gfix",platform:"PS5",act:"send",targets:["ps5"]}}]; OUT.owedOther=await pc();
state.serverTasks=[{id:"o2",state:"held",waits:"offline",phb:{item:"gfix",platform:"PS5",act:"send",targets:["ps5-1"]}}]; OUT.owedThere=await pc();
state.serverTasks=[];
/* ...and the Updates list's row of an item - about the Payloads panel's console - says nothing of a Get on another: an item nobody
   holds, made for 13.60 and below, stays hidden on the 14.42 console's panel whatever that row says */
var N=gi("gnew",{fw_range:"-13.60",here:false}); LIST=[G,H,K,N];
PHB.upsFor="ps5"; PHB.ups=[{id:"gnew",platform:"PS5",title:"GNEW",have:"",tag:"2.0",newer:true,why:"",asset:"gnew-2.0.elf",fw_range:"1.00-14.42"}];
OUT.otherRow=await pc(); PHB.ups=[]; PHB.upsFor=""; LIST=[G,H,K];
/* ...the console's own page, 14.42 */
API=""; PHB.base=""; state.onConsole=true; PHB.onConsole=true; PROFILE.platform="PS5";
NET=function(u){ if(pathOf(u).indexOf("/api/payloads")===0)
  return {ok:true,api:2,items:null,console:"25301f11020487ef",fw:"14.42",platform:"PS5",
          state:{live:[],have:[{n:"gheld.elf",s:9,v:"1.0",sha:""}],pm:[],kept:[],taken:[],apps:[]}};
  return {ok:true}; };
var dc=await gameItemsLoad({title_id:"PPSA38500"},""); OUT.c42=dc?{items:dc.items.map(function(i){ return i.id; }),hid:dc.hid}:null;
/* ...and a panel every item of which its firmware hides is not drawn */
GPL.sec=new FakeEl("div",""); GPL.g={title_id:"PPSA38500"}; GPL.cid="ps5-1"; GPL.d={items:[],all:[G],hid:1,onCon:false,cid:"ps5-1"};
GPL.sec.style.display=""; gamePaint(); OUT.gone=GPL.sec.style.display;
"""


def judge_fw_game(o, en):
    return [
        ((o.get("p42") or {}).get("items") == ["gheld", "gplain"] and (o.get("p42") or {}).get("hid") == 1,
         "fw, a game's own panel about a 14.42 console: the item made for 13.60 and below is not listed, a copy held there and one "
         "that says nothing of firmware are (B8)", o.get("p42")),
        ((o.get("p13") or {}).get("items") == ["gfix", "gheld", "gplain"],
         "...about 13.60, everything, as in 4.0.1", o.get("p13")),
        ((o.get("pseen") or {}).get("items") == ["gheld", "gplain"] and (o.get("pnone") or {}).get("items") == ["gfix", "gheld", "gplain"],
         "...by the last firmware that console said while it says none now, and nothing hidden where it never said one",
         [o.get("pseen"), o.get("pnone")]),
        ((o.get("c42") or {}).get("items") == ["gheld", "gplain"],
         "...and the same on the console's own page, by its own answer's firmware", o.get("c42")),
        ((o.get("owedOther") or {}).get("items") == ["gheld", "gplain"] and (o.get("owedThere") or {}).get("items") == ["gfix", "gheld", "gplain"],
         "...a delivery a PC owes that very console keeps its row on that console's panel - one owed to another console does not",
         [o.get("owedOther"), o.get("owedThere")]),
        ("gnew" not in ((o.get("otherRow") or {}).get("items") or []),
         "...and an Updates row about the Payloads panel's console says nothing of a Get on another one", o.get("otherRow")),
        (o.get("gone") == "none", "...a panel all of whose items are hidden is not drawn", o.get("gone")),
    ]


FW_NOW = FW403_COMMON + r"""
/* ---- a PC's page, 14.42: HyperHEN is hidden, and the Updates list finds a release of it made for 14.42 (a fw-now row) */
pcLane("14.42","14.42"); PHB.upsFor="ps5";
var realAfter=phbAfter; phbAfter=function(){ return Promise.resolve(); };
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span",""); DOM["#phbGetN"]=new FakeEl("span","");
var HY=C("hyperhen"); HY._k="hyperhen|"; HY.here=false; HY.have=false; HY.con=NOC();
function con(){ return {api:2,answered:true,held:true,running:true,version:"1",version_from:"running",pending:null}; }
function item(id){ return {id:id,kind:"payload",platform:"PS5",file:id+".elf",title:id.toUpperCase(),live:true,_k:id+"|x",con:con()}; }
PHB.items=[HY,item("c"),item("d")];
OUT.before=ids(phbGetList(""));
var NOW={id:"hyperhen",platform:"PS5",title:"HyperHEN",have:"",tag:"1.0.0",have_from:"",newer:true,fresh:1,fw_now:true,why:"",
         asset:"HyperHEN-v1.0.0.elf",fw_range:"1.00-14.42",variant:"",url:"https://x/h"};
function row(id){ return {id:id,platform:"PS5",title:id.toUpperCase(),have:"1",tag:"2",newer:true,why:""}; }
PHB.ups=[NOW];
OUT.after=ids(phbGetList("")); phbGetsPaint(); OUT.getN=DOM["#phbGetN"].textContent;
OUT.say=phbUpRowSay(NOW,HY);
/* the drawer: its own Get, said why; the badge counts it; Update all never takes it */
PHB.ups=[NOW,row("c")]; phbUpsPaint(); var h=DOM["#phbUps"].__html;
OUT.drawer={all:h.indexOf('id="phbUpAll"')>=0, go:h.indexOf('data-go="hyperhen|PS5"')>=0, badge:DOM["#phbUpN"].textContent,
            words:h.indexOf(EN.phb_fw_now.replace("{range}",EN.phb_fwr_span.replace("{from}","1.00").replace("{to}","14.42")))>=0};
var TAKEN=[]; var realUp=phbUpOne; phbUpOne=function(u){ TAKEN.push(u.id); return Promise.resolve(true); };
PHB.ups=[NOW,row("c"),row("d")]; DOM["#phbUps"]=new FakeEl("div",""); phbUpsPaint();
var b=DOM["#phbUps"].parts["#phbUpAll"]; OUT.allBtn=!!(b&&b.onclick); if(b&&b.onclick){ b.onclick(); await advance(5000); } OUT.taken=TAKEN;
phbUpOne=realUp;
/* ...its press, and Get more's: one Get that delivers to this console */
PHB.ups=[NOW]; PHB.hold={}; FETCHES=[]; TOASTS=[];
NET=function(u){ var p=pathOf(u); if(p.indexOf("/api/payloads/get")===0) return {ok:true,message:"x"};
  return {ok:true,items:[],platform:"PS5",console:"ps5",sig:"s",api:2}; };
await phbGetOne("hyperhen|PS5",false,null); await advance(500);
OUT.gets=FETCHES.filter(function(f){ return pathOf(f.url).indexOf("/api/payloads/get")===0; }).map(function(f){ var j=JSON.parse(f.body); return [j.id,j.deliver,j.console]; });
PHB.hold={}; FETCHES=[];
await realUp(NOW,null); await advance(500);
OUT.upGets=FETCHES.filter(function(f){ return f.method==="POST"; }).map(function(f){ return pathOf(f.url); });
/* a row made for other firmware, of an item whose tile is hidden: not drawn - of one held there, drawn */
var ONX=C("onionhen"); ONX._k="onionhen|"; ONX.here=true; ONX.con=NOC(); PHB.items=[ONX]; PHB.hold={};
PHB.ups=[{id:"onionhen",platform:"PS5",title:"OnionHEN",have:"v1.0.0-beta2",tag:"v1.0.0-beta10",newer:false,why:"other-firmware",
          asset:"",fw_range:"4.03-13.60",fw:"14.42",url:"https://x/o"}];
DOM["#phbUps"]=new FakeEl("div",""); phbUpsPaint(); OUT.unsureHidden=DOM["#phbUps"].__html.indexOf("OnionHEN")>=0;
ONX.con.held=true; DOM["#phbUps"]=new FakeEl("div",""); phbUpsPaint(); OUT.unsureHeld=DOM["#phbUps"].__html.indexOf("OnionHEN")>=0;
/* ---- the console's own page: only a Check somebody asked for asks about what is hidden, and its row is a fw-now row or none */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.console="25301f11020487ef"; PHB.platform="PS5"; PHB.cat=REALCAT;
PHB.tls="ok"; PHB.caps={}; PHB.conApi=2; PHB.fw=PHB.fwSeen="14.42"; PHB.checkGen=7; PHB.ups=[]; PHB.upsFor="";
var NEW="12ab12ab12ab12ab12ab12ab12ab12ab12ab12ab12ab12ab12ab12ab12ab12ab"; PHB.fwKnown={}; PHB.fwKnown[NEW]={fw_range:"1.00-14.42"};
var HYC=C("hyperhen"); HYC._k="hyc|"; HYC.here=false; HYC.con={held:false,answered:true,running:false,api:2,pending:null,pb:null,pm:null,gh:null};
var FTC=C("ftpsrv","PS5"); FTC._k="ftc|"; FTC.here=true;
FTC.con={held:true,answered:true,running:false,api:2,version:FTC.version,version_from:"known",pending:null,pb:{f:"ftpsrv.elf",sha:FTC.sha256,v:FTC.version},pm:null,gh:null};
PHB.items=[HYC,FTC];
var TAG="1.0.0";
NET=function(u){
  if(u.indexOf("/api/payloads/upstream")===0 && u.indexOf("HYPERHEN")>=0)
    return {ok:true,tag:TAG,assets:[{name:"HyperHEN-v"+TAG+".elf",url:"https://gh/h.elf",size:9,digest:"sha256:"+NEW}]};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:FTC.version,assets:[{name:"ftpsrv-ps5.elf",url:"https://gh/f.elf",size:9,digest:""}]};
  return {ok:true}; };
var ASKED=[];
async function sweep(force){ PHB.checkGen++; FETCHES=[]; var p=phbConsoleSweep(force); await advance(4000); var r=await p;
  ASKED=FETCHES.filter(function(f){ return f.url.indexOf("/api/payloads/upstream")===0; }).map(function(f){ return f.url; });
  return r.map(function(x){ return [x.id,!!x.fw_now,!!x.newer,x.fresh||0,x.fw_range||"",x.asset||""]; }); }
function asked(word){ return ASKED.filter(function(u){ return u.indexOf(word)>=0; }).map(function(u){ return u.indexOf("force=1")>=0?"forced":"asked"; }); }
OUT.forced=await sweep(true); OUT.forcedAsk={hy:asked("HYPERHEN"), ft:asked("ftpsrv")};
OUT.plain=await sweep(false); OUT.plainAsk={hy:asked("HYPERHEN"), ft:asked("ftpsrv")};
/* ...what that Check brought back stays through the checks that do not ask - for this console and firmware alone, and
   while the item is still one a forced Check asks about */
var C0=PHB.console; PHB.console="ps5-other"; OUT.otherCon=await sweep(false); PHB.console=C0;
PHB.fw="14.40"; OUT.otherFw=await sweep(false); PHB.fw="14.42";
HYC.here=true; HYC.con.held=true; OUT.heldNow=await sweep(false); HYC.here=false; HYC.con.held=false;
OUT.again=await sweep(false);
TAG="0.9.5"; OUT.same=await sweep(true); OUT.sameAfter=await sweep(false);
TAG="1.0.0"; delete PHB.fwKnown[NEW]; OUT.unproven=await sweep(true);
/* ...its press takes it as a Get - never with the Update's run of an installer */
var GOT=[], realCG=phbConsoleGet;
phbConsoleGet=function(it,b,l,f,n,base,pin,opt){ GOT.push([it.id, opt===undefined?null:opt]); return Promise.resolve({ok:true}); };
PHB.hold={}; await phbUpOne({id:"hyperhen",platform:"PS5",fw_now:true,fresh:1,newer:true,tag:"1.0.0",have:""},null); await advance(500);
PHB.hold={}; await phbUpOne({id:"ftpsrv",platform:"PS5",newer:true,tag:"9.9",have:"1.0",why:""},null); await advance(500);
phbConsoleGet=realCG; phbAfter=realAfter; OUT.cg=GOT;
"""


def judge_fw_now(o, en):
    dr, say = o.get("drawer") or {}, o.get("say") or {}
    hy = ["hyperhen", True, True, 1, "1.00-14.42", "HyperHEN-v1.0.0.elf"]
    return [
        ("hyperhen" not in (o.get("before") or []) and "hyperhen" in (o.get("after") or []) and o.get("getN") == "1",
         "fw, back by itself: HyperHEN, hidden on 14.42, is in Get more (and counted) once the Updates list has a release of it "
         "made for 14.42", [o.get("before"), o.get("after"), o.get("getN")]),
        (say.get("button") is True and say.get("prints") == "phb_fw_now" and dr.get("go") is True and dr.get("words") is True,
         "...its row in the drawer has its own Get and says which firmware that release is made for", [say, dr]),
        (dr.get("badge") == "2" and dr.get("all") is False,
         "...the badge counts it, and with one other row Update all is not drawn: it is never one of Update all's", dr),
        (o.get("allBtn") is True and o.get("taken") == ["c", "d"], "...Update all takes the others and leaves it", o.get("taken")),
        (o.get("gets") == [["hyperhen", 1, "ps5"]] and o.get("upGets") == ["/api/payloads/get"],
         "...Get more's press and the row's own are one Get that delivers to this console", [o.get("gets"), o.get("upGets")]),
        (o.get("unsureHidden") is False and o.get("unsureHeld") is True,
         "...and a row made for other firmware of an item whose tile is hidden is not drawn (of one held there, it is)",
         [o.get("unsureHidden"), o.get("unsureHeld")]),
        (hy in (o.get("forced") or []) and not [r for r in o.get("forced") or [] if r[0] == "ftpsrv" and r[1]],
         "...on the console's own page a Check somebody asked for gives the hidden item a fw-now row - the release by its bytes' range", o.get("forced")),
        ((o.get("forcedAsk") or {}).get("hy") == ["asked"] and (o.get("forcedAsk") or {}).get("ft") == ["forced"],
         "...and asks about it without forcing it - only what this console holds is forced", o.get("forcedAsk")),
        ((o.get("plainAsk") or {}).get("hy") == [] and (o.get("plainAsk") or {}).get("ft") == ["asked"],
         "...a Check nobody asked for does not ask about it", o.get("plainAsk")),
        (hy in (o.get("plain") or []) and hy in (o.get("again") or []),
         "...yet keeps the row the forced Check found - the item stays back in Get more, no flicker", [o.get("plain"), o.get("again")]),
        (not [r for r in (o.get("otherCon") or []) + (o.get("otherFw") or []) if r[0] == "hyperhen"],
         "...for that console and firmware alone", [o.get("otherCon"), o.get("otherFw")]),
        (not [r for r in o.get("heldNow") or [] if r[0] == "hyperhen" and r[1]],
         "...and only while the item is still away from that console", o.get("heldNow")),
        (not [r for r in (o.get("same") or []) + (o.get("sameAfter") or []) + (o.get("unproven") or []) if r[0] == "hyperhen"],
         "...nor is a row made of a release no newer than the catalogue's copy, or a system-layer build nobody proved - and a "
         "forced Check that finds none keeps none", [o.get("same"), o.get("sameAfter"), o.get("unproven")]),
        (o.get("cg") == [["hyperhen", None], ["ftpsrv", {"update": 1}]],
         "...and its press there is a Get: never the Update's run of an installer", o.get("cg")),
    ]


def fw_403(page, html, en):
    ok("phb_fw_now" in en, "the English dictionary has phb_fw_now")
    check("fw403, hidden on 14.42", page, html, FW_HIDE, lambda o: judge_fw_hide(o, en), [
        ("phbFill", "  if(!wrap && !get) mine=mine.filter(function(i){ return !phbFwHidden(i); });\n", ""),
        ("phbGetList", "    if(phbFwHidden(i,null,true)) return false;\n", ""),
        ("phbFwHidden", "  if(phbWorks(it) || (!get && ((c && (c.held===true || c.pending)) || it.installed===true))) return false;\n", ""),
        ("phbFwHidden", "  if(phbWorks(it) || (!get && ", "  if((!get && "),
        ("phbFwHidden", ' || String(it.on_update||"")==="self-update") return false;', ") return false;"),
        ("phbFwHidden", '  if(vs.length){ w=phbFwVariant(it,n,plat); return n>phbFw401() && !(w && typeof w==="object"); }\n', ""),
        ("phbFwFit", "  if(!get && b===null && !vs.length) return phbFwGetFit(it,pin);\n", ""),
        # (4.0.3) what is pressed, or owed to that console, keeps its tile; a section and the strip hide what All hides
        ("phbFwHidden", "  if(n===null || phbBusyOf(it) || phbOwedRow(", "  if(n===null || phbOwedRow("),
        ("phbFwHidden", " || phbOwedRow(it.id,it.platform,false,(pin && typeof pin===\"object\" && pin.console)||\"\")) return false;",
         ") return false;"),
        ("phbSecItems", "  }).filter(function(i){ return !phbFwHidden(i); });", "  });"),
        ("phbSecList", "      if(!phbFwHidden(i)) seen.push(i);", "      seen.push(i);"),
    ])
    check("fw403, 13.60 hides nothing 4.0.1 showed", page, html, FW_HIDE_LOW, lambda o: judge_fw_hide_low(o, en), [
        ("phbFwHidden", "if(mates.length>1 && mates.indexOf(it)>=0 && phbFwFold(mates,phbFwStr(n)).indexOf(it)<0) return true;", ""),
        ("phbFwHidden", "return n>phbFw401() && !(w && typeof w===\"object\");", "return !(w && typeof w===\"object\");"),
        ("phbFwGetFit", "  if(r && phbFwIn(r,fw)===false && (fw>phbFw401() || phbFwAbove(r))){", "  if(r && phbFwIn(r,fw)===false){"),
    ])
    check("fw403, the last firmware said", page, html, FW_HIDE_STICKY, lambda o: judge_fw_hide_sticky(o, en), [
        ("phbFwSeen", '  return String((typeof PHB==="object" && PHB && PHB.fwSeen)||"");', '  return "";'),
        ("phbLoad", 'PHB.fwSeen=String(PHB.fw||(typeof r.console_fw_seen==="string"&&r.console_fw_seen)||(_cb&&_cb.fw)||"");',
         'PHB.fwSeen=String(PHB.fw||(_cb&&_cb.fw)||"");'),
        ("phbLoad", 'PHB.fwSeen=String(PHB.fw||(typeof r.console_fw_seen==="string"&&r.console_fw_seen)||(_cb&&_cb.fw)||"");',
         'PHB.fwSeen=String(PHB.fw||(typeof r.console_fw_seen==="string"&&r.console_fw_seen)||"");'),
        ("phbLoad", "      PHB.fwKnown=_fk;\n", ""),
        # (4.0.3) laid over the catalogue's, and dropped on the console's own lane
        ("phbLoad", "      for(_fx in _fc) if(Object.prototype.hasOwnProperty.call(_fc,_fx)) _fk[_fx]=_fc[_fx];\n", ""),
        ("phbLoad", "    if(onCon) PHB.fwKnown=null;\n    else if(r.fw_known", "    if(r.fw_known"),
        ("phbFwFit", "kv=PHB.fwKnown||(PHB.cat && PHB.cat.fw_known)||{};", "kv=(PHB.cat && PHB.cat.fw_known)||{};"),
    ])
    check("fw403, one tile per entry with a build per firmware", page, html, FW_FOLD, lambda o: judge_fw_fold(o, en), [
        ("phbFwHidden", "if(mates.length>1 && mates.indexOf(it)>=0 && phbFwFold(mates,phbFwStr(n)).indexOf(it)<0) return true;", ""),
        ("phbFwFold", "    for(i=0;i<its.length && !keep;i++) if(va && build(its[i],vs)===va) keep=its[i];\n", ""),
        ("phbFwHidden", "  if(vs.length && !get && it.curated_key){", "  if(vs.length && !get && it.curated_key && !(c && c.held===true)){"),
    ])
    check("fw403, B1: a press with nothing held is the Get", page, html, FW_B1, lambda o: judge_fw_b1(o, en), [
        ("phbFwFit", "  if(!get && b===null && !vs.length) return phbFwGetFit(it,pin);\n", ""),
    ])
    check("fw403, a game's own panel", page, html, FW_GAME, lambda o: judge_fw_game(o, en), [
        ("gameItemsFit", "  d.items=all.filter(function(it){ return !!(GPL.busy && GPL.busy[gameKey(it)]) || !phbFwHidden(it,pin); });",
         "  d.items=all;"),
        ("gameItemsFit", "fw_seen:d.fwSeen", 'fw_seen:""'),
        ("gamePaint", "  if(!d || (!d.items.length && d.hid>0)){", "  if(!d){"),
        # (4.0.3) the console a delivery is owed to, and the console an Updates row is about
        ("phbOwedRow", 'c=String(con||PHB.console||"")', 'c=String(PHB.console||con||"")'),
        ("phbFwGetFit", ' || (pin && typeof pin==="object" && pin.console && String(pin.console)!==String(PHB.console||""))) return f;', ") return f;"),
    ])
    check("fw403, back by itself", page, html, FW_NOW, lambda o: judge_fw_now(o, en), [
        ("phbUpsPaint", "    if(u.fw_now) return false;             /* 4.0.3 fw:", "    /* 4.0.3 fw:"),
        ("phbUpsPaint", "      if(u.fw_now) return false;\n      /* ...AND A ROW WITHOUT A BUTTON", "      /* ...AND A ROW WITHOUT A BUTTON"),
        ("phbFwGetFit", '  if(!u || fw===null || !(u.asset || u.why==="other-firmware")) return f;', "  return f;"),
        ("phbUpRowSay", 'if(fws.prints!=="phb_fw_moved" && fws.prints!=="phb_fw_now") out.button=false;',
         'if(fws.prints!=="phb_fw_moved") out.button=false;'),
        ("phbUpFwSay", "  if(u.fw_now && u.newer && u.fw_range) return", "  if(false) return"),
        ("phbUpsPaint", '      if(/^(other-firmware|no-build)$/.test(String(u.why||"")) && phbFwHidden(phbItemFor(u.id,u.platform))) return;\n', ""),
        ("phbConsoleSweep", "  var now=force?(PHB.items||[]).filter(function(it){ return mine.indexOf(it)<0 && phbFwNowAsk(it); }):[];",
         "  var now=[];"),
        ("phbConsoleSweep", "  var now=force?", "  var now=true?"),
        # (4.0.3) the rows a forced Check found stay, for that console and firmware, while the item is still away
        ("phbConsoleSweep", "    if(force){ PHB.fwNowKept={key:fwKey, rows:list.filter(function(u){ return !!(u && u.fw_now); })}; return list; }",
         "    if(force) return list;"),
        ("phbConsoleSweep", "    if(!k || k.key!==fwKey || !(k.rows && k.rows.length)) return list;",
         "    if(!k || !(k.rows && k.rows.length)) return list;"),
        ("phbConsoleSweep", " if(it && phbFwNowAsk(it)) out.push(u);", " if(it) out.push(u);"),
        ("phbConsoleSweep", "        var _f=force && !(_it && now.indexOf(_it)>=0);\n", "        var _f=force;\n"),
        ("phbRowsFor", "    if(now && now.indexOf(it)>=0) return fwNow(it,rel,a);\n", ""),
        ("phbRowsFor", " || (own && !phbNewer(tag,own))", ""),
        ("phbUpOne", '      if(u.fw_now) return phbConsoleGet(it,null,"",function(say){ phbHoldSay(hk,say); },false,base,undefined,undefined);\n', ""),
    ])


def main():
    html = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    page = Page(html)
    en = page.en()
    for k in ("phb_not_checked", "phb_ups_pc_only", "q_out_downloaded"):
        ok(k in en, "the English dictionary has %s" % k)
    cat = json.load(io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))
    rcp = os.path.join(HERE, "fixtures", "restart_cases.json")
    rc = json.load(io.open(rcp, encoding="utf-8")).get("cases") or [] if os.path.exists(rcp) else []
    ok(bool(rc), "tools/fixtures/restart_cases.json has its cases")
    global PRELUDE
    PRELUDE = PRELUDE + "\nvar REALCAT=" + json.dumps(cat) + ";\nvar RCASES=" + json.dumps(rc) + ";\n"

    # ---- no PHB function calls api() directly, and the scan bites
    bad = scan_api(page)
    ok(not bad, "no Payloads & Homebrews function calls api() directly", bad)
    p2 = perturb(html, page, "phbUpstream", 'return apiAt(b,"/api/payloads/upstream?repo="',
                 'return api("/api/payloads/upstream?repo="')
    if p2:
        ok(bool(scan_api(p2)), "...and the scan finds one put back")

    check("lane reset", page, html, LANE_RESET, judge_lane_reset, [
        ("tryUpgrade", "if(API!==_wasApi||_wasOn!==false){ try{ phbLaneReset(); }catch(e){} }", ""),
        ("companionLost", "if(API!==_wasApi||_wasOn!==true){ try{ phbLaneReset(); }catch(e){} }", ""),
        ("phbLaneReset", 'PHB.console=""; PHB.cid="";', 'PHB.cid="";'),
        ("phbLaneReset", 'PHB.pcName=""; PHB.fullAt=0;', "PHB.fullAt=0;"),
    ])
    check("a console chain keeps what its console said", page, html, PARTNERS_PIN,
          lambda o: judge_partners_pin(o, en), [
        ("phbConsoleGet", 'return phbInstallLocal(it, dest+"/"+landas, nested, b, s, {tag:',
         'return phbInstallLocal(it, dest+"/"+landas, nested, b, undefined, {tag:'),
        ("phbConsoleGet", "var dest=phbConsoleDest(it,s);", "var dest=phbConsoleDest(it);"),
        ("phbConsoleGet", "phbConsoleRoot(it,s)", "phbConsoleRoot(it)"),
        ("phbConsoleWith", "  return chain.then(function(){ try{ phbAfter(); }catch(e){} });",
         "  return chain.then(function(){});"),
    ])
    check("pinned console chain", page, html, PINNED_CONSOLE_CHAIN, judge_pinned_console, [
        ("phbConsoleGet", "return phbJobWatch(r.job_id,btn,label,onPct,b).then(",
         "return phbJobWatch(r.job_id,btn,label,onPct).then("),
        ("phbInstallLocal", "Promise.resolve(phbDataFiles(it,b))", "Promise.resolve(phbDataFiles(it))"),
    ])
    check("pinned PC job watch", page, html, PINNED_PC_WATCH, judge_pinned_pc, [
        ("phbAct", 'phbJobWatch(r.job_id,null,t("phb_working"),say,base)', 'phbJobWatch(r.job_id,null,t("phb_working"),say)'),
    ])
    check("the override", page, html, OVERRIDE, judge_override, [
        ("phbCantReach", "PHB.base=on?API_ORIGIN:API;", "PHB.base=API;"),
        ("phbFromConsole", "var _gs=(typeof PHB===\"object\"&&PHB&&PHB.pcCantReach&&PHB.conGames)||",
         "var _gs="),
        ("phbCantReachTick", "r.console_answered===true) phbCantReach(false);", "r.console_answered===true) {}"),
        ("phbConsoleRun", "  if(c0 && c0.running===true && Number(c0.api)>=2", "  if(false"),
        ("phbLoad", 'if(c){ if(it.kind==="payload") o.live=c.running;', 'if(false){ if(it.kind==="payload") o.live=c.running;'),
    ])
    check("the override's lane, tab and first question", page, html, OVERRIDE_EDGES, judge_override_edges, [
        ("phbCantReach", "  PHB.onConsole=on;\n", ""),
        ("phbConsoles", "  if(PHB.pcCantReach){", "  if(false){"),
        ("phbLoad", 'var plat=String((typeof PROFILE==="object"&&PROFILE&&PROFILE.platform)||PHB.platform||"").toUpperCase();',
         'var plat=String(PHB.platform||(typeof PROFILE==="object"&&PROFILE&&PROFILE.platform)||"").toUpperCase();'),
    ])
    check("the override's first check", page, html, OVERRIDE_SWEEP % {"up": "true"}, judge_override_sweep, [
        ("phbLoad", "      return phbCantReach(true);", "      phbCantReach(true); return;"),
        ("phbCheckSoon", "if(!PHB.open || !PHB.autoWant) return;", "if(!PHB.open) return;"),
    ])
    check("the override with a console that does not answer", page, html, OVERRIDE_SWEEP % {"up": "false"},
          judge_override_sweep_down, [
        ("phbCantReach", "  PHB.items=[];\n", ""),
    ])
    check("stale answers", page, html, STALE, judge_stale, [
        ("phbLoad", "function mine(){ return g===PHB.loadGen && base===PHB.base; }",
         "function mine(){ return true; }"),
    ])
    check("a check the panel left behind", page, html, TAB_MID_CHECK, judge_tab_mid_check, [
        ("phbCheck", "function live(){ return g===PHB.checkGen; }", "function live(){ return true; }"),
    ])
    check("a sweep the panel left behind", page, html, SWEEP_STALE, judge_sweep_stale, [
        ("phbConsoleSweep", "    if(g!==PHB.checkGen) return;\n    rows=phbRowsFor(mine,rels,now);",
         "    rows=phbRowsFor(mine,rels,now);"),
        ("phbConsoleSweep", "if(g===PHB.checkGen) PHB.upsFor=PHB.console;", "PHB.upsFor=PHB.console;"),
    ])
    check("check coalescing and the automatic limit", page, html, COALESCE, judge_coalesce, [
        ("phbCheck", "    PHB.checkAgain={force:!!((PHB.checkAgain&&PHB.checkAgain.force)||force)};\n", ""),
        ("phbAutoCheck", "var wait=(PHB.lastAutoCheck||0)+PHB_AUTO_MS-Date.now();", "var wait=0;"),
        ("phbLoad", "if(r.csig){ if(PHB.sigBase && String(r.csig)!==PHB.csig) autoPc=true;",
         "if(r.csig){ if(false) autoPc=true;"),
        ("phbLoad", "      if(autoPc) phbSigMoved(poll);", "      if(autoPc && poll) phbSigMoved(poll);"),
    ])
    check("the console's update signal", page, html, USIG, judge_usig, [
        ("phbLoad", "if(us && us!==PHB.usig){ if(PHB.sigBase) autoCon=true; PHB.usig=us; }",
         "if(us && us!==PHB.usig){ PHB.usig=us; }"),
        ("phbLoad", "if(us && us!==PHB.usig){", "if(us!==PHB.usig){"),
    ])
    check("?sig=", page, html, SIG, judge_sig, [
        ("phbLoad", '      add("sig="+encodeURIComponent(PHB.sig));', '      qs+="";'),
        ("phbLoad", '(!conLane || Number(PHB.conApi)>=2)', "true"),
    ])
    check("?sig= on a console's own page", page, html, SIG_FULL, judge_sig_full, [
        ("phbLoad", "var full=!conLane && !!PHB.servedCid && Date.now()-(PHB.fullAt||0)>=15000;", "var full=false;"),
        # (4.0.3, CONTRACT 1.10) the switch at the first miss put back
        ("phbLoad", "      if(!PHB.cantMiss) PHB.cantMiss=Date.now()||1;\n      else if(Date.now()-PHB.cantMiss>=10000){",
         "      if(false) PHB.cantMiss=Date.now()||1;\n      else if(true){"),
    ])
    check("the accept rule", page, html, ACCEPT, lambda o: judge_accept(o, en), [
        ("phbUpsVerdict", 'if(!(Number(PHB.pcApi)>=2)) return "take";', 'return "take";'),
        ("phbUpsPaint", "  if(PHB.upsPcOnly)\n", "  if(false)\n"),
    ])
    check("the rows of a console's own drawer", page, html, ABOUT, lambda o: judge_about(o, en), [
        ("phbUpsTake", "  if(!pcOnly && Number(PHB.pcApi)>=2){", "  if(false){"),
        ("phbUpsTake", "  if(!pcOnly && Number(PHB.pcApi)>=2){", "  if(Number(PHB.pcApi)>=2){"),
        ("phbUpAbout", " || c.running===true", ""),
        ("phbUpAbout", " || phbOwedRow(u.id,u.platform)", ""),
        ("phbUpAbout", "!it || it.ours || it.place", "!it || it.place"),
        ("phbUpAbout", "it.place || String(it.shape||\"\")===\"file\"", "false"),

        ("phbUpRowSay", 'if(u.have_from==="folder" && PHB.upsPcOnly)', 'if(u.have_from==="folder")'),
        ("phbUpRowSay", 'if(u.have_from==="folder" && PHB.upsPcOnly)', "if(false)"),
        ("phbUpsPaint", '    if(u.have_from==="folder" && say.prints!=="phb_on_pc") rep=true;', "    "),
    ])
    check("what the drawer says about whose rows they are", page, html, DRAWER_WORDS,
          lambda o: judge_drawer_words(o, en), [
        ("phbCheck", "        else phbUpsNotChecked();\n", ""),
        ("phbCheck", "      phbUpsNotChecked();\n      return;", "      return;"),
        ("phbUpsPaint", "  if(PHB.upsAnswered===false && !notFor)\n", "  if(false)\n"),
    ])
    check("a toast only when it is news", page, html, TOASTS_CASE, judge_toasts, [
        ("phbUpsNews", "  return !!force || n>was;", "  return !!force || n>0;"),
    ])
    check("the bold tag is its own console's", page, html, BOLD, judge_bold, [
        # the tile's line is worded by phbTileLine now (CONTRACT A8), the bold tag with it
        ("phbTileLine", "  var up=phbUpsMine()?phbUpFor(it):null;", "  var up=phbUpFor(it);"),
        ("phbUpsMine", "return PHB.upsFor===PHB.console;", "return true;"),
    ])
    check("the served console", page, html, SERVED, judge_served, [
        ("phbLoad", 'var asked=PHB.console||(PHB.servedCid?"":_pcCur)||PHB.servedCid||"";', 'var asked=PHB.console||(PHB.servedCid?"":_pcCur)||"";'),
        ("phbNoteServed", "&& !PHB.servedCid)", ")"),
    ])
    check("the catalogue first", page, html, CAT_FIRST, judge_cat_first, [
        ("phbLoad", "if(PHB.cat) return Promise.resolve(PHB.cat);", ""),
        ("phbLoad", 'state.onConsole===true));', 'false));'),
        ("phbLoad", 'var pq=(plat==="PS5")?"":phbLivePortsQuery(cat.items);', "var pq=phbLivePortsQuery(cat.items);"),
    ])
    check("the catalogue first, on a PS4", page, html, CAT_FIRST_PS4, judge_cat_first_ps4, [
        ("phbLoad", 'var sq=(plat==="PS4")?"":phbLiveQuery(cat.items,"PS5");', 'var sq=phbLiveQuery(cat.items,"PS5");'),
        ("phbLoad", 'var plat=String((typeof PROFILE==="object"&&PROFILE&&PROFILE.platform)||PHB.platform||"").toUpperCase();',
         'var plat=String(PHB.platform||(typeof PROFILE==="object"&&PROFILE&&PROFILE.platform)||"").toUpperCase();'),
    ])
    check("the tab", page, html, TAB, lambda o: judge_tab(o, en), [
        ("phbTabTo", "  return phbLoad().then(function(){ return phbCheck(false); });\n", "  return phbLoad();\n"),
        ("phbUpsPaint", '(notFor||PHB.upsOpen)?t("phb_not_checked"):', ""),
        ("phbConsoleSweep", "if(g===PHB.checkGen) PHB.upsFor=PHB.console;", ""),
        ("phbTabTo", 'PHB.csig=""; PHB.usig=""; PHB.sigBase=false;', 'PHB.sigBase=false;'),
    ])
    check("Update chains its check", page, html, UPONE, judge_upone, [
        ("phbAfter", "return phbLoad(true).then(function(){ return phbCheck(false); });",
         "phbLoad(true); return phbCheck(false);"),
        ("phbUpsPaint", "phbUpOne(list[k],null,true,", "phbUpOne(list[k],null,false,"),
    ])
    check("a press that worked looks again", page, html, AFTER_PRESS, judge_after_press, [
        ("phbDo", "    if(okAns) phbAfter();\n", "    if(false) phbAfter();\n"),
        ("phbGetOne", "      phbAfter();\n      return true;", "      return true;"),
    ])
    check("the panel's poll", page, html, POLL, judge_poll, [
        ("openPHB", "    if(!PHB.loadP) phbLoad(true,true);", "    phbLoad(true,true);"),
        ("openPHB", "    try{ if(phbAnyBusy() || PHB.workKey || PHB.qTick%3===1) pollQueue(); }catch(e){}", ""),
    ])

    # ---- calls in functions too tied to the document to run here: they must stay where they are
    miss = scan_wiring(page)
    ok(not miss, "the console that served the page, and the queue after an adoption, are wired in", miss)
    for fn_name, old, new in [
            ("refreshHealth", "      try{ phbNoteServed(h); }catch(e){}\n", ""),
            ("resolveApiFrom", "      try{ phbNoteServed(h); }catch(e){}", ""),
            ("resolveApiFrom", "refreshHealth();pollQueue(); }", "refreshHealth(); }"),
            ("retryCompanion", "        try{ pollQueue(); }catch(e){}\n", "")]:
        bad = perturb(html, page, fn_name, old, new)
        if bad is not None:
            ok(bool(scan_wiring(bad)), "...and the scan notices %s losing it" % fn_name)
    check("busy keys", page, html, BUSY, judge_busy, [
        ("phbBusyOf", "if(a && a.v && a.k!==it._k && !phbNow(a.k)) return a.v;", "if(a && a.v) return a.v;"),
        ("phbBusySet", "PHB.busyAka[a]={k:it._k,v:v}; return;", "return;"),
        ("phbRepaintBusy", "if(x && (k===it._k || (!cur && phbAka(x)===phbAka(it))))",
         "if(false)"),
    ])
    check("tile existence", page, html, TILES, judge_tiles, [
        ("phbFill", "i.here!==true && !(i.con && i.con.held===true)) return false;",
         '!(i.kind==="homebrew" && i.here===true)) return false;'),
    ])
    check("the live queries and the stem rule", page, html, QUERIES, lambda o: judge_queries(o, cat), [
        ("phbStem", "for(var i=0;i<4;i++){", "for(var i=0;i<1;i++){"),
        ("phbLivePortsQuery", "PHB_GOLDHEN_PORTS.indexOf(p)>=0", "false"),
        ("phbLiveQuery", 'if(it.kind!=="payload" || it.helper_for || it.ours ||', 'if(it.kind!=="payload" || it.helper_for ||'),
        ("phbLiveQuery", "  help.sort();\n", ""),
        ("phbLiveQuery", "i<all.length && i<48", "i<all.length && i<99"),
        ("phbLiveQuery", "    if(bytes(n)>800) break;\n", ""),
    ])

    # ---- the page's half of the restart decisions (CONTRACT C3, G2.3)
    check("the restart decisions", page, html, RESTART, lambda o: judge_restart(o, rc), [
        ("phbRestartRule", "if(String(d.plat||\"\").toUpperCase()===\"PS4\") return r(no,\"ps4-cannot-stop\");", ""),
        ("phbRestartRule", "(d.game_guard || inSet(PHB_GAME_GUARD))", "d.game_guard"),
        ("phbRestartRule", "if(!explicit && on!==\"\" && on!==\"restart\")", "if(on!==\"\" && on!==\"restart\")"),
        ("phbPendingWhy", "return autoload?\"next-boot\":\"restart-console\";", "return \"next-boot\";"),
        ("phbRestartRule", r'function nm(x){ return String(x==null?"":x).replace(/^\s+|\s+$/g,"").toLowerCase(); }',
         r'function nm(x){ return String(x==null?"":x); }'),
        ("phbRestartRule", "(!!proc && list.indexOf(proc)>=0)", "false"),
        ("phbRestartRule", '(typeof d.running==="number" && d.running>0)', "false"),
    ])
    check("the restart rule against payloads.py", page, html, RESTART_FUZZ, restart_vs_python, [
        ("phbRestartRule", r'function nm(x){ return String(x==null?"":x).replace(/^\s+|\s+$/g,"").toLowerCase(); }',
         r'function nm(x){ return String(x==null?"":x); }'),
        ("phbRestartRule", '(typeof d.running==="number" && d.running>0)', "false"),
    ])

    # ---- wave 3 (page-2): presses, arming, Restart and the console's own lane
    wave3(page, html, en)

    # ---- 4.0.0: one press finishes an update; two projects never cross one slot
    w0_400(page, html, en)
    w4_400(page, html, en)
    one_at_a_time_400(page, html, en)
    pressed_twice_400(page, html, en)
    whoever_takes_it_400(page, html, en)

    # ---- 4.0.2: which build fits which console's firmware, on the panel
    fw_402(page, html, en)

    # ---- 4.0.3: each console shows what its firmware takes, and what it hides comes back by itself
    fw_403(page, html, en)

    print("test_phb_lanes: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
