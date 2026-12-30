# -*- coding: utf-8 -*-
"""What a press owes a console, and how the companion delivers it later - offline, on a clock of its own.

    python tools/test_owed.py

ONE PRESS ENDS ON THE CONSOLE. A Get, an Update or an Install made while the console is off, while the project cannot
be reached, while the app there is in use or just before this app is closed is written down with the press and
finished by this PC, in an ordinary Queue row. Every case here goes the whole way: the real route makes the row, the
queue's real worker runs it, the real deliver route talks to a stand-in console whose facts change with what it is
sent, and the real look (pl_pending_tick) decides what happens next. Restarting the app is a new server that reads the
file the old one wrote.

The same file pins what is NEVER done: a package that was handed over and not confirmed is not sent again, whatever
is restarted in between; nothing goes to a machine that is not the console of the press; what another PC or another press
brought meanwhile is not sent on top of it; nothing is written or sent in test mode.
"""
# PERTURBED: no entry for a console that is off at the press -> t_off "a console that is off is owed before a byte has moved"
# PERTURBED: an entry written only when its row ends -> t_off "a console that is off is owed before a byte has moved"
# PERTURBED: sent as soon as it answers, with no minute to settle -> t_off "nothing is sent in its first minute"
# PERTURBED: one question per entry instead of one per console -> t_off "one question per look, whatever it is owed"
# PERTURBED: the entry kept after its delivery -> t_off "delivered once, and owed no more"
# PERTURBED: the entry dropped when the row is queued -> t_child_verdict "the copy under way is still owed"
# PERTURBED: row names kept in the file -> t_app_restarts "what is written down names no row of the Queue"
# PERTURBED: this PC's copy delivered without asking for the newest release -> t_app_restarts "the newest release goes, not the one of the press"
# PERTURBED: a broken file stops the start -> t_app_restarts "a file that cannot be read owes nothing, and never stops the start"
# PERTURBED: a pause from another clock kept -> t_app_restarts "a clock that was set back holds nothing for longer"
# PERTURBED: row names kept in the file -> t_pack "(28) what waits for room, for an idle console or for a transfer survives days and a start"
# PERTURBED: owed_there always false -> t_another_pc "another PC was faster: nothing is downloaded or sent"
# PERTURBED: owed_there by the tag alone -> t_there "a release published again under its name is not there because the name is"
# PERTURBED: a package held for want of a verdict released -> t_held_packages "a package that gave no verdict stays held"
# PERTURBED: rows behind one that gave no verdict released -> t_held_packages "not even what waits only for the console, behind it"
# PERTURBED: everything that is held released -> t_held_packages "they go on, in their order - but not what a person put aside"
# PERTURBED: a package handed over once held as merely offline -> t_held_packages "one that was handed over before waits for a person"
# PERTURBED: owed_child's "verdict" read as "again" -> t_no_verdict "never sent a second time"
# PERTURBED: "no-verdict" entries fired after a restart of the app -> t_no_verdict "nor after the app was restarted"
# PERTURBED: not written down that a console is being asked to take it -> t_handed_over "closed while the console was being asked - that is written down"
# PERTURBED: ...only once the download row knows of that install -> t_handed_over "also when the download row had not heard of it yet"
# PERTURBED: its yes not written down -> t_handed_over "closed after it had said yes - that is written down"
# PERTURBED: ...or not read as a package it may have -> t_handed_over "only that console can say what became of it"
# PERTURBED: another package sent beside one that is unconfirmed -> t_handed_over "while a package there is unconfirmed, no other one is sent by itself"
# PERTURBED: what stands behind one taken for handed over -> t_handed_over "what stands behind another one is still at work"
# PERTURBED: a package it did not have not counted once it is installed -> t_no_verdict "until that console shows it"
# PERTURBED: a held package not taken for work under way -> t_package_owed "that very row goes on - no second install beside it"
# PERTURBED: the console of an entry found by its fleet id alone -> t_which_console "another machine under that name gets nothing"
# PERTURBED: an entry of a console that is gone kept -> t_which_console "taken out of the settings: nothing is owed"
# PERTURBED: another PC's upload not looked at -> t_waits_its_turn "another device is sending it something"
# PERTURBED: copied over the app that runs -> t_waits_its_turn "the app itself is in use"
# PERTURBED: our own build beside the others -> t_ours_last "our own build goes last"
# PERTURBED: the console's own waiting restarts taken for work under way -> t_waits_its_turn "another game, or the console's own waiting restarts"
# PERTURBED: refusals retried -> t_final "pressing again would be told the same"
# PERTURBED: no room read as a refusal -> t_refused_there "(33) no room there"
# PERTURBED: a copy made again because the console has not added it -> t_child_verdict "(40) copied and not added yet"
# PERTURBED: a Retry that owes nothing -> t_again "a Retry is a press"
# PERTURBED: real errors tried for ever, or without growing pauses -> t_again "the pauses grow, and eight failures are the end"
# PERTURBED: "the project could not be asked" counted as an error -> t_no_release "no number of tries is too many"
# PERTURBED: this PC's newer copy not sent when the project cannot be asked -> t_no_release "this PC's newer copy goes"
# PERTURBED: ...or sent to a console it is not newer for -> t_no_release "only the console this PC's copy is newer for gets it"
# PERTURBED: an Update that puts the older release over this PC's newer copy; a Get that stops at "yours was kept" -> t_kept_newer "the newer copy here is not replaced"
# PERTURBED: a copy that did not arrive whole not sent again -> t_sent_once_more "sent once more by itself"
# PERTURBED: ...or the second time skipped because the console had named those bytes -> t_sent_once_more "sent once more by itself"
# PERTURBED: a third time in one go -> t_sent_once_more "and no third time in one go"
# PERTURBED: a shop that is too old left as a refusal -> t_shop_first "our own shop goes first"
# PERTURBED: our shop sent although it is no newer -> t_shop_first "with no newer shop here the refusal stands"
# PERTURBED: an archive that is no good not downloaded anew -> t_pack "(25) not its archive any more"
# PERTURBED: a press of another kind dropped by the row it meets -> t_joined "a tile's press joins with its own act"
# PERTURBED: one joined press that fails ends the row -> t_joined "and one that does not work out stops nothing else"
# PERTURBED: a row in its last step takes every press -> t_joined "a row in its last step takes only what it already does"
# PERTURBED: the older press kept -> t_newest_press "the newest press wins"
# PERTURBED: Cancel leaves the entry -> t_cancel "Cancel on the download"
# PERTURBED: Dismiss of a row whose copy runs ends the entry -> t_cancel "taking away a row whose copy goes on"
# PERTURBED: the waiting row named anew with every look -> t_cancel "a waiting row has one name, whatever is restarted"
# PERTURBED: a press without a console for the first one only -> t_whom "no console named"
# PERTURBED: a console's own page taken for everybody's -> t_whom "a press from a console's own page is for that console"
# PERTURBED: a console never heard from left out -> t_whom "a console nobody has heard from yet is owed by a press for every console"
# PERTURBED: (4.0.3) a named press put on every console that holds the item (4.0.2's rule) -> t_whom "and a press for the other PS5 owes it nothing and puts nothing on it"
# PERTURBED: a Get for one console put on every other that turns up -> t_whom "gets only what it has already"
# PERTURBED: no console set up: nothing owed -> t_no_console "waits for the first one that is set up"
# PERTURBED: the drawer lists what only this PC has -> t_drawer "an item that console is known not to have"
# PERTURBED: the drawer drops what waits for that console -> t_drawer "but what waits for it is"
# PERTURBED: owed.json written in test mode, or without the real server's mark -> t_silent "nothing is written"
# PERTURBED: no guard before the file is written -> t_silent "never into a folder this process may not change"
# PERTURBED: the waiting row shown beside its finished download -> t_queue_rows "and then the waiting one does, with its steps"
# PERTURBED: the row that reached another console hidden -> t_queue_rows "a press that reached one console and waits for another shows both"
# PERTURBED: ...or left saying that it waits -> t_queue_rows "and when that one has it too, no row says that it waits"
# PERTURBED: /api/queue without the waiting rows, its X left to the Queue's own tasks, or Start queue that hurries nothing -> t_routes "/api/queue shows it, Start queue hurries it, its X ends it"
# PERTURBED: an Install left as it was, or its download replaying the press -> t_install "off - the press is taken"; "one this PC has to download first is owed as well"
# PERTURBED: what waits by itself counted by Start queue [web/index.html] -> t_page "Start queue does not count it"
# PERTURBED: the waiting row's words in the narrow cell only, or cut after two lines [web/index.html] -> t_page "the waiting row says once what it waits for"
# PERTURBED: a waiting restart read as the update [web/index.html] -> t_page "a mere restart that waits is not the update"
# PERTURBED: the drawer's row of an owed item with its button [web/index.html] -> t_page "the Updates row says what it waits for"
# PERTURBED: a PS5 app's own param.json number ranked against a release, or its third number where only two follow the tag -> t_newer_here "a folder that only says 01.00 never goes in place of"; "a row that offers the release is never about a newer copy"
# PERTURBED: a file's name taken for proof by an Update, or for none by a Get -> t_newer_here "a file's name keeps it from a Get, and is no proof for an Update"
# PERTURBED: a copy without a release's name not held against the console's -> t_newer_here "it never goes over a console's newer one"
# PERTURBED: a row that was handed over before put aside as merely offline, behind another one -> t_held_packages "whatever row it stands behind"
# PERTURBED: "it starts by itself" said beside such a row -> t_held_packages "no row beside it says that it starts by itself"
# PERTURBED: the console's "I took nothing" not believed -> t_held_packages "one the console took nothing of starts by itself like any other"
# PERTURBED: held packages not written down, or not read -> t_held_over_a_start "what is held only for a console that is off is written down"; "is there again after one"
# PERTURBED: released before the file says so, or although it could not be written -> t_held_over_a_start "was being handed over when the app was closed"; "nothing is released that could not be written down"
# PERTURBED: one that was handed over, or cancelled, in the file -> t_held_over_a_start "nor is one that was handed over before"; "one that was cancelled is not there"
# PERTURBED: an owed package in the file twice -> t_package_owed "it is made again - once"
# PERTURBED: a pack no list names read as missing, or its manifest not read -> t_pack_goes_forward "the console one without a version: nothing is sent"; "a delivery of 1.005.000 over 1.006.000"
# PERTURBED: only the same pack counts as already there -> t_pack_goes_forward "does not go over the newer one another PC put there"
# PERTURBED: the X of a finished row ends what another console waits for -> t_cancel "the X of a row that is done ends nothing"
# PERTURBED: our shop was sent and the old one still answers: given up, or sent again -> t_shop_at_the_next_boot "it waits, and ours is not sent again"
# PERTURBED: an end that is no delivery leaves the row's promise -> t_which_console "its finished row says so"; t_shop_at_the_next_boot "an end that is no delivery is said as one"
# PERTURBED: an unconfirmed package holds the others for ever, or not while its download is live -> t_handed_over "one that nobody can ever confirm does not hold the others back for ever"
# PERTURBED: what it waits for said as "busy" -> t_handed_over "it says after which"
# PERTURBED: the app's number or a finished download not looked at, any number or an old one taken, a list that could not be read taken for empty -> t_no_verdict "that is proof"; "that is none"
# PERTURBED: a title that is only listed taken for installed -> t_no_verdict "a title that is only listed is not that"
# PERTURBED: Retry that does nothing, or Start queue that hands it over as well -> t_no_verdict "its Retry hands it over once more - nothing else does"
# PERTURBED: a package that was taken and installed sent again, what a PS4 says of its last one not looked at, or of any title -> t_handed_over "is neither sent again nor a failed row"
# PERTURBED: the title of a Retry, or of an item pressed under another id, not known at its hand-over -> t_handed_over "of a Retry"; "of an item that has its title id only since it was downloaded"
# PERTURBED: a row this app made not asked about at its turn, or put off counted as over -> t_two_pcs "asks again at its turn, and puts itself off"
# PERTURBED: a press put off as well, or this PC's own transfer taken for another's -> t_two_pcs "a press goes at once"; "nor is what this PC sends there itself a reason"
# PERTURBED: every PC begins at once -> t_two_pcs "each further PC begins three looks later"; "after the console's own first minute"
# PERTURBED: the tile's force left out, or a yes to an older copy left for later -> t_install "the tile of an app the console has"; "a yes to an older copy"
# PERTURBED: an older PC's row with the new promise, or this one's without it [web/index.html] -> t_page "an older PC's row does not promise what that PC never does"
# PERTURBED: no Retry on an unconfirmed package [web/index.html] -> t_page "the one waiting row with something to press"
# PERTURBED: another PC's record of an app written over, judged by the version alone, or the copied bytes forgotten with the app -> t_child_verdict "another PC's copy (3.0)"; "another PC's copy (1.9)"
# PERTURBED: a press that names a console nobody knows is for nobody -> t_whom "a name nobody here knows is the console that asks, else nobody"
# PERTURBED: (4.0.3) a name nobody knows sent to every console of the platform again -> t_whom "a name nobody here knows is the console that asks, else nobody - with two PS5s it is refused"
# PERTURBED: an Update over with this PC's copy, or its row silent about it -> t_no_release "the row says that the project could not be asked"; "the first time it answers, its newest goes"
# PERTURBED: a copied app believed by any folder the console runs it from -> t_child_verdict "one that had to move is there once the console runs it from its own folder"
# PERTURBED: the app started before its old copy could go read as a failed copy -> t_child_verdict "the app was started before its old copy could go"; "what a copy or an install comes to, as a word"
# PERTURBED: a held package that is released not asked about again, or by the list the console had before -> t_held_meanwhile "it was installed meanwhile"; "a newer one was put there meanwhile"; "an update it has by now"
# PERTURBED: the newer one of the press taken for a new one, or an add-on judged by the game's number -> t_held_meanwhile "the newer one was there at the press"; "an add-on, which the game's number says nothing about"
# PERTURBED: a yes to install again dropped, or kept whoever was there since -> t_held_meanwhile "asked for over the copy that is there"; "...which another one took the place of"
# PERTURBED: that yes released as `force` -> t_held_meanwhile "...which no yes of days ago switches off"
# PERTURBED: what the press knew not in the row, or not in the file -> t_held_meanwhile "(a press leaves in the row what that is judged by)"; "a newer one was put there meanwhile, the app closed in between"
# PERTURBED: a package that was pressed again since sent as well -> t_held_meanwhile "one package goes once, and one row says so"
# PERTURBED: what a person starts asked about as well -> t_held_meanwhile "Start queue starts what stands there, as it always did"
# PERTURBED: every part of a split release judged by itself, or the others sent behind a first one that is there -> t_held_meanwhile "its first part went before the console went off"; "somebody else installed it whole"
# PERTURBED: a homebrew package judged by its app's number and length, its download row left saying that it is on its way, or one it did not have not counted -> t_held_meanwhile "another PC brought the same release"; "...a newer one"; "it had none, and has it whole"
# PERTURBED: a held package released by its console's name alone, or the id of the machine that has that name by now written down or read back -> t_held_for_that_one "another machine under its name gets nothing"; "the file goes on naming the right one"; "also after a start of the app"
# PERTURBED: its row silent about that machine, dropped at a start, or left with the old name -> t_held_for_that_one "and the row says so"; "also after a start of the app"; "and the right one does, whatever it is called by now"
# PERTURBED: the row of a console that is gone from the settings kept, or nobody asked at its turn which machine answers -> t_held_for_that_one "the only other one does not get it"; "asked at its turn as well"
# PERTURBED: a file of another shape stops the start, is written over, or is taken by half -> t_file "t_file ran"; "one that cannot be used is put aside"
# PERTURBED: a number that is none read from it -> t_file "a number that is none is no reason either"
# PERTURBED: settings that could not be read taken for settings without consoles, or a file that could not be opened written over -> t_file "a run that could not read its settings leaves it as it is"; "one that cannot be opened just now is not written over"
# PERTURBED: the quiet minute counted from a time that has not come yet -> t_clock "the quiet minute of a console begins again"
# PERTURBED: a pause of any length believed, or none kept -> t_clock "a pause longer than any is none"; "(the real ones are kept, and grow)"
# PERTURBED: the user's own file taken for one the catalogue dropped, its absence counted as an error, or every item of a Retry taken for the user's own -> t_own_file "it waits, and says for what"; "a Retry knows whose it is"
# PERTURBED: what states no checksum downloaded again at every try -> t_downloaded_once "not downloaded a second time"; "eight tries - one download"
# PERTURBED: ...a release claimed for such bytes, or any release or any bytes taken for what was downloaded -> t_downloaded_once "no release is claimed for it"; "a newer release is downloaded"; "other bytes than those is downloaded"
# PERTURBED: this PC's copy left out when the newest file cannot be had, sent after a Cancel, or the row silent about the refused one -> t_no_release "its newest file cannot be had"; "a Get's too, and it is over with it"
# PERTURBED: a held package's sentence in English only [web/index.html] -> t_page "a held package says its sentence in the reader's language"
# PERTURBED: a yes to install again lost by a homebrew package, kept whatever is there since, or forgotten with the app -> t_held_yes "Send again"; "...and another PC put a newer one there"; "Send again, the app closed in between"
# PERTURBED: a list that was never read taken for an empty one, the yes lost with it, or the older package sent without one -> t_held_yes "its list was never read"
# PERTURBED: an add-on's yes judged by its game's number, or a Retry asked about once more -> t_held_yes "an add-on asked for again"; "a Retry asks nothing again"
# PERTURBED: the older row of a package that went kept, or still in the file while the console is asked -> t_held_twice "nothing goes a second time"; "closed while the console was asked"
# PERTURBED: a refusal, a stopped press or a busy console taken for a hand-over, or a press that broke off for none -> t_held_twice "the older one goes"; "waits beside it for a person"; "it broke off half way"
# PERTURBED: the download row or the entry of the older one not handed on to the newer, or not told of one that is over already -> t_held_twice "an Update's install"
# PERTURBED: what a refused press was about left as handed over -> t_held_twice "a press that was refused is no hand-over of what is owed"; "the newer press is taken away and the app is closed"
# PERTURBED: the machine a package went to not written down, or taken from the settings -> t_held_for_that_one "the right one still gets its own"
# PERTURBED: "another console answers" left there when it is not so any more -> t_held_for_that_one "says so no longer than that machine answers"
# PERTURBED: an unconfirmed package looked for by its console's name alone -> t_held_for_that_one "under its new name too"
# PERTURBED: that a row waits for a person not written down, not read or not said; its entry written in its place, or beside it -> t_held_over_a_start "waits for a person after it as well"; "one beside a package that is owed itself is owed as well"; "the file says so from the moment it is so"
# PERTURBED: what waits for a person released at the last moment -> t_held_packages "not even what waits only for the console, behind it"
# PERTURBED: an hour counted from a time that has not come yet -> t_clock "an hour that began in four hours is one that begins now"
# PERTURBED: the row silent about a file of that name that lies in the way -> t_no_release "its newest file cannot be had (exists)"
# PERTURBED: what a tile's Install could not do now is only said -> t_tile "the app is open there", "no room there"; no room read as a refusal -> "no room there"
# PERTURBED: the copy a tile's press has queued is not owed -> t_tile "the PS5 went to rest in the middle of it"; owed also over the same release -> "a Send again over the same release that breaks off"; a package as well -> "a package is not owed beside its own row"
# PERTURBED: another PC's request taken for a press here -> t_tile "another PC's press is told that it runs"
# PERTURBED: a Send again with no file here stops at "already the newest"; is owed when it breaks off -> t_tile "copies the same release once more"; "and one that breaks off keeps its row"
# PERTURBED: a second press at the same moment makes a second copy -> t_tile "pressed twice at the same moment"
# PERTURBED: a tile's copy goes to the external drive wherever the app is, or into its folder where a drive was named -> t_tile "is updated in the folder it is in"
# PERTURBED: the door hands back what _json gave it -> t_tile_over_http, each (and nothing else here: only a real connection gives None)
# PERTURBED: a second press, or an Update, joins the copy of whatever files; none whose files are not known -> t_tile "with another release here", "goes behind it, not into it"; "nobody can say what it brings"
# PERTURBED: a package handed over beside the older one of its title that is being installed, or taken for it -> t_tile "waits until that is over"
# PERTURBED: a package's second press makes a second install; or one that is held, or that nobody confirmed, takes the press -> t_tile "that one is meant"; "the person's yes to another one"
# PERTURBED: a console whose installer is at another one not said as such by our bridge, or said of any other answer -> t_no_time "what it was asked for while it is at another one it did not take"
# PERTURBED: ...also of the very package its installer is at: not asked which one that is, the one nobody names not remembered, forgotten with the app, or for ever -> t_no_time "nor of this very package"; "what its installer is at already is not handed over a second time"; "one it was not at goes, once"
# PERTURBED: what the console had said yes to before forgotten over a press it took nothing of -> t_no_time "what it had taken before is not sent again"
# PERTURBED: that refusal taken for a hand-over -> t_held_packages "a third one refused because the console was busy"; t_held_twice "the console was at another one"; t_no_time, each
# PERTURBED: ...also where an earlier run of the row had handed it over; or the rows beside it silent about that -> t_no_time "one that was handed over before is not sent again by itself"
# PERTURBED: a homebrew's package left to Start queue then, what this app had started left to it, or a game somebody pressed started -> t_no_time "goes when the console has (tile)"; "what this app had started waits on"; "a game waits for Start queue"
# PERTURBED: the rest of what this app had started asked for one after the other; "when the console has finished" said of one that is off -> t_no_time "what this app had started waits on, in its order"
# PERTURBED: "it goes by itself" said there beside an unconfirmed one -> t_no_time "beside an unconfirmed package it waits for a person"
# PERTURBED: a console that is on said to be not reachable: beside an unconfirmed one, after a start of the app, after a look it did not answer, or while it is busy -> t_no_time "also where that one came second"; "for as long as it waits for that"; "what this app had started waits on"; t_held_for_that_one "says so no longer than that machine answers"
# PERTURBED: a row whose reason the file does not say left as it stands -> t_held_over_a_start "one whose reason the file does not say"
# PERTURBED: ...or called busy when it is off, or free again -> t_no_time "what this app had started waits on"; t_held_for_that_one "nor is it called busy longer"
# PERTURBED: what the console had at the press not remembered then -> t_no_time "a Send again of what is there goes over it"
# PERTURBED: a homebrew no release's name is known of not looked for at its turn -> t_no_time "nothing, where it was the same"
# PERTURBED: an Update's refused install left as its row, or as an end; its press silent about that one of two consoles, or left saying so -> t_no_time "it says what it waits for"; "one of two consoles had none"; "no row says that it waits"
# PERTURBED: the installer not asked about before a package goes, or that console looked at every half minute -> t_no_time "makes no new row, and asks once a minute at most"
# PERTURBED: the refused press kept beside the older one that brings the package -> t_held_twice "one row says so"
# PERTURBED: a row that waited hands over what lies here by now as what was pressed (its size, its release, its bytes), or a row is made beside it -> t_held_twice "the newer file goes, once, as what it is"
# PERTURBED: ...another PC's file measured by this PC's -> t_held_twice "not where it is another PC's file that goes"
# PERTURBED: "it starts by itself" left in a row that was held before -> t_held_packages "one that was held before a Retry"; "Start queue" left in one that goes by itself again -> "says that it goes by itself, and does"
# PERTURBED: an older release that is held taken for nothing in the way, said as "busy", or joined as if it were this one -> t_tile "an Update that meets the older release held"
# PERTURBED: the very files in the way of themselves -> t_tile "one that brings the same files is joined"
# PERTURBED: a package nobody confirmed left to a person when the console shows it -> t_tile "a package that shows up there after all"
# PERTURBED: ...where the project is asked again after it; its press still saying "on its way" -> t_tile "nor where the project could not be asked"
# PERTURBED: a homebrew without a release's name never found at its turn, or found by its size where the bytes say no -> t_held_meanwhile "a homebrew package without a release's name"
# PERTURBED: Send again with no file here for every console that has it -> t_tile "leaves the other PS5 alone"
# PERTURBED: a press for the other console in the place of one that was for this one -> t_whom "one that waits for its own press"
# PERTURBED: the drawer silent about what an Update's own row waits for, or saying it of a newer release [web/index.html] -> t_page "a switch that the Update's own row waits for"
# PERTURBED: a held package's reason in the narrow cell, muted, or the bar taken from one put aside by hand [web/index.html] -> t_page "a held package says why on the wide line"
# PERTURBED: (4.0.2) what is owed is held against no firmware -> t_fw_owed "owed fw: made for the 13.60 build, the console is on 14.42 when it is delivered - it ends, nothing goes", "owed fw: one with a range waits while the console does not say its firmware", "owed fw: one made for 1.00-13.60 owed to a console on 14.42 ends, nothing goes"
# PERTURBED: (4.0.2) a press writes down no firmware or build -> t_fw_owed "owed fw: an entry writes down the firmware and the build its press was made for", "owed fw: made for the 13.60 build ... it ends, nothing goes"
# PERTURBED: (4.0.2) an entry that waits for the firmware said as a console that is off -> t_fw_owed "owed fw: one with a range waits while the console does not say its firmware - and says so"
# PERTURBED: (4.0.2) a waiting entry's range read for any console (ftpsrv's PS5-only range kept for a PS4) -> t_fw_owed "owed fw: a range for the PS5 alone holds nothing back for a PS4 that says no firmware"
# PERTURBED: (4.0.2) a press asks the console again for what it was made for -> t_fw_owed "owed fw: ...from what the press read - no console is asked again for it"
# PERTURBED: (4.0.2) a delivery that meets a firmware not known ends what is owed [companion/payloads.py] -> t_fw_owed "owed fw: a delivery that meets a firmware not known keeps what is owed - it waits, and is asked again", "owed fw: a build made for other firmware, or none for this one, ends it; a firmware not known waits"
# PERTURBED: (4.0.2) a waiting fw-unknown entry is asked again at no set time -> t_fw_owed "owed fw: a delivery that meets a firmware not known keeps what is owed - it waits, and is asked again"
# PERTURBED: (4.0.2) the owed lane's own range check without the 13.60 rule -> t_fw_owed "owed fw: 13.60 and below - one made for 7.00-13.60 owed to a console on 6.50 is delivered, as in 4.0.1"
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import test_pl_deliver as D  # noqa: E402  (its stand-in consoles, its config beside which the file is written)

S, P = D.S, D.P
ok, stub = D.ok, D.stub
tids = D.tids           # (4.0.3: a press answer's targets are {id, name, fw} each - CONTRACT 1.3)
_REAL_TIME = time.time
STATE = os.path.join(os.path.dirname(os.path.abspath(S.CONFIG_PATH)), "console-state", "owed.json")


# What our bridge makes of a console whose installer is at another one (t_no_time holds it against the real one).
NO_TIME = (False, {"error": "An install is already running.", "busy": True, "lane_busy": True})
BUSY_200 = (False, {"error": "An install is already running.", "busy": True, "queued": False})


class Off(Exception):
    pass


class Closed(BaseException):
    """The app is closed at this very point: nothing after it runs."""


class World(object):
    """A house: two PS5s at most and a PS4, one PC, one project with releases, and a clock.

    `item` is a payload ("elf"), a folder app ("folder") or a package ("pkg"). The console's facts follow what reaches
    it; the PC's folder follows what it downloads. `net` False: the project cannot be asked."""

    def __init__(self, shape="elf", tag="2.0", here="1.0", there="1.0", title="ShadowMountPlus", on=True):
        self.t = _REAL_TIME()
        self.shape, self.net, self.release = shape, True, tag
        self.here, self.asked, self.downloads, self.sent = here, [], [], []
        self.there = {"ps5": there}                      # console -> the version it has ("" none)
        self.on = {"ps5": on, "ps4": True}
        self.reg, self.game, self.recv, self.shop, self.noted = True, "", 0, "4.0.0", True
        self.real_lane, self.takes = False, None                     # the queue's own install lane, and what the console says
        self.notes, self.bgft, self.app_ver, self.pkg_ver, self.job, self.whole = [], None, "01.00", "", {}, True
        self.apply_says, self.rows, self.mount_says, self.peer, self.write_ok = [], [], [], None, True
        self.extra_items, self.title, self.linked = [], title, ""    # (linked: the folder the console runs it from)
        self.games, self.list_ok = {}, True              # a console's games: title -> (its version, its package's bytes)
        self.addons = []
        self.read_before = True                          # (False: this PC has not read that list since the app was started)
        self.lands = False                               # the real lane goes to its end: the console takes it, pulls it and has it
        self.real_proof, self.dl_fails = False, ""       # this PC's own "have I got that release?"; why a download fails
        self.installer, self.told, self.took = (), [], []     # the consoles whose installer is at one; the size it was told, what is written down
        self.files = {}
        self.pid = {"elf": "shadowmountplus", "folder": "PPSA99169", "pkg": "BGEN00070"}[shape]
        self.plat = "PS4" if shape == "pkg" else "PS5"
        self.con = "ps4" if shape == "pkg" else "ps5"
        if shape == "pkg":
            self.there = {"ps4": there}
        self.srv = None
        self.start()

    # ---- the PC ----
    def start(self):
        """Start the app (again): a new server, and what the old one wrote down."""
        old = self.srv
        srv = D.make_server()
        if old is not None:
            srv.fleet.consoles, srv.fleet.cfg = old.fleet.consoles, old.fleet.cfg
        srv._pl_persist = True
        w = self

        class Bridge(D.FakeBridge2):
            def engine_available(self):
                self._seen_id = (w.answer(self.c["id"]) or {}).get("console", "")
                return w.on.get(self.c["id"], False)

            def console_apps(self, force=False):
                if not w.list_ok or not (w.read_before or w.on.get(self.c["id"]) or self.__dict__.get("_games")):
                    return None
                return ([{"title_id": w.pid, "app_ver": w.app_ver, "install_status": 0}]
                        if w.shape != "elf" and w.there.get(self.c["id"]) and w.reg else []) + [
                            {"title_id": t, "app_ver": v, "name": "Some Game"} for t, (v, _n) in self.games(force).items()]

            def games(self, force=False):                # (a list once read is the answer until it is read again)
                if force or self.__dict__.get("_games") is None:
                    self._games = dict(w.games)
                return self._games

            def _name_of(self, tid):
                return "Some Game"

            def installed_app_pkg(self, tid):
                return w.games.get(tid, ("", None))[1]

            def installed_addons(self, force=False):
                return list(w.addons)

            def title_is_mounted(self, tid):
                return bool(w.reg and w.there.get(self.c["id"]))

            def mount_source(self, tid):
                return w.linked

            def installed_titles(self, force=False):
                return sorted(self.games(force)) if w.list_ok else None

            def install_job_row(self, tid):
                return w.bgft

            def already_installed(self, kind, tid, version="", content_id="", pkg_bytes=0):
                if tid != w.pid:
                    return S.Ps5Bridge.already_installed(self, kind, tid, version, content_id, pkg_bytes)
                return "installed" if (kind, tid, pkg_bytes) == ("base", w.pid, 900) and w.there.get(self.c["id"]) and w.whole else ""

            def kind_label(self):
                return self._plat

            def spawn_status(self):
                w.probes.append("installer")
                return {"ok": True, "busy": self.c["id"] in w.installer}

            def engine_job(self):
                if w.lands:
                    return {"state": "installed"}
                if w.real_lane:
                    raise Closed()                       # in the middle of the transfer
                return w.job

            def install(self, url, name, **k):
                w.sent.append((self.c["id"], "asked:%s" % [e.get("handed") for e in w.owed()]))
                w.told.append((name, (k.get("pkg") or {}).get("size")))
                if self.c["id"] in w.installer:
                    return NO_TIME
                if w.lands:
                    w.there[self.c["id"]] = w.here if w.shape == "pkg" and w.pid in url else w.there.get(self.c["id"])
                    return True, {}
                return w.takes()

            def fs_write(self, path, data, timeout=0, size=None):
                if not w.on.get(self.c["id"]):
                    return False
                w.sent.append((self.c["id"], path))
                return w.write_ok
        for c in srv.fleet.consoles:
            srv.fleet.bridges[c["id"]] = Bridge(c, str(c.get("platform") or "ps5").upper())
        w.srv = srv
        w.run(lambda: S.pl_owed_load(srv))
        return srv

    def item(self):
        ver = self.here
        base = {"id": self.pid, "title": self.title, "repo": "a/b", "have": bool(ver), "version": ver, "platform": self.plat,
                "version_from": "release" if ver else "", "asset": self.pid, "sha256": self.sha(ver) if ver else ""}
        if self.shape == "elf":
            return dict(D.SMP, **base)
        return dict(base, kind="homebrew", title_id=self.pid, shape=self.shape, file=self.pid, size=900, port=0,
                    app_version=self.pkg_ver, ext=".pkg" if self.shape == "pkg" else "", param_is_tag=False)

    def path(self, ver):
        if not ver:
            return None
        if ver not in self.files:
            if self.shape == "folder":
                d = tempfile.mkdtemp(prefix="pms-owed-app-")
                self.files[ver] = os.path.join(d, self.pid)
                os.makedirs(self.files[ver])
                with io.open(os.path.join(self.files[ver], "eboot.bin"), "wb") as f:
                    f.write(("EBOOT %s" % ver).encode("ascii"))
                P.write_release_note(self.files[ver], ver, "a/b", "x.zip")
            else:
                self.files[ver] = D._elf("owed-%s-%s.%s" % (self.shape, ver.replace(".", "_"),
                                                            "pkg" if self.shape == "pkg" else "elf"),
                                         ("v%s" % ver).encode("ascii") * 200)
        return self.files[ver]

    def sha(self, ver):
        p = self.path(ver)
        return P.sha256(p) if os.path.isfile(p) else P.sha256(os.path.join(p, "eboot.bin"))

    # ---- the consoles ----
    def answer(self, fid):
        """What that console says about itself now, or None while it is off."""
        if not self.on.get(fid):
            return None
        ver = self.there.get(fid) or ""
        cid = {"ps5": "cid5", "ps4": "cid4"}.get(fid, "cid-" + fid)
        if fid == "ps4" or self.shape != "elf":
            st = {"apps": [self.pid] if ver and self.reg else []}
            if ver and self.noted:
                st["taken"] = [{"t": self.pid, "v": ver, "ns": self.sha(ver) if self.shape == "pkg" else "", "by": "pc"}]
                if self.shape == "folder":
                    st["apps_fp"] = [{"t": self.pid, "root": "/data/homebrew", "s": 5, "m": 1, "sha": self.sha(ver), "rv": ver}]
            a = D.api2_answer("PS4" if fid == "ps4" else "PS5", cid, st, game=self.game)
            a.update(caps=dict(D.CAPS))
        elif ver:
            a = D.ps5_runs(self.pid, self.sha(ver), live=False, game=self.game)
            for k in ("pm", "have"):
                a["state"][k][0].update(rv=ver, vf="release")
        else:
            a = D.api2_answer("PS5", cid, {}, game=self.game)
            a.update(caps=dict(D.CAPS))
        a.update(console=cid, shop_version=self.shop)
        return a

    def fid_of(self, ip):
        return next((c["id"] for c in self.srv.fleet.consoles if c["ip"] == ip), "")

    def json_(self, ip, path, post=False, timeout=8):
        """The console's own routes, as far as a delivery uses them."""
        fid = self.fid_of(ip)
        if not self.on.get(fid):
            return 0, None
        if path.startswith("/api/health"):
            return 200, {"on_console": True, "version": self.shop, "built": "b-" + self.shop, "receiving": self.recv,
                         "moving": False}
        if path.startswith("/api/payloads/deferred"):
            return 200, {"ok": True, "rows": [dict(r) for r in self.rows]}
        if path.startswith("/api/payloads/apply"):
            says = self.apply_says.pop(0) if self.apply_says else {"ok": True}
            if says is None or not says.get("ok"):
                return 200, says
            for ver in list(self.files):
                if "sha=" + self.sha(ver) in path:
                    self.there[fid] = ver
            return 200, dict({"ok": True, "staged": "/data/x", "restart": "skipped", "rid": 0, "why": "", "running": False,
                              "steps": [{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}]}, **says)
        return 404, None

    # ---- doing things ----
    def run(self, fn):
        """`fn` with this house behind every door of the companion."""
        w = self
        D.ANSWERS.clear()
        stub(D.time, "time", lambda: w.t)
        stub(D.time, "sleep", lambda s: None)
        stub(P, "console_state", lambda ip, timeout=6.0, **k: (
            lambda a: P.parse_console_doc(json.loads(json.dumps(a))) if a else None)(w.answer(w.fid_of(ip))))
        stub(P, "console_json", w.json_)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "note_taken_on_console", lambda *a, **k: True)
        stub(P, "known_versions", lambda root=None: {})
        stub(P, "live_catalog", lambda cfg, web: ({"items": [w.item()] + [dict(i) for i in w.extra_items]}, "sig"))
        stub(P, "local_path", lambda cfg, it: w.path(w.here) if it.get("id") == w.pid else it.get("_path"))
        stub(P, "serve_key", lambda it: "PMS-HOMEBREW/%s" % it.get("id"))
        stub(P, "upstream_lanes", lambda it, force=False, token="", max_age=0: (
            w.asked.append(it.get("id")) or (
                {"tag": w.release if it.get("id") == w.pid else it.get("version"), "url": "", "assets": [
                    {"name": "%s.elf" % it.get("id"), "size": os.path.getsize(w.path(w.release)) if w.real_proof else 5,
                     "digest": "", "url": "u"}]}
                if w.net else {"error": "timed out", "error_code": "timeout", "host": "api.github.com"}), []))
        # (4.0.2: pick_asset takes fw=, platform= and variant= - an Update that delivers asks it for the build of each
        # console's firmware, as a Get does; this release publishes one file, so every ask gets it)
        stub(P, "pick_asset", lambda rel, it, **k: (rel.get("assets") or [None])[0])

        def download(cfg, it, asset, **k):
            if w.dl_fails:
                k["info"].update(code=w.dl_fails)
                return False, "That download is not %s, so it was not used." % w.title, ""
            w.downloads.append(w.release)
            w.here = w.release
            return True, "Downloaded.", w.release
        stub(P, "download_asset", download)
        stub(P, "ask_peer", lambda peer, action, body, timeout=900: w.route(action, body))
        stub(S, "console_probe", lambda ip, timeout=1.5: (w.probes.append(w.fid_of(ip)) or (
            {"on_console": True, "console_id": (w.answer(w.fid_of(ip)) or {}).get("console", ""), "version": w.shop}
            if w.on.get(w.fid_of(ip)) else None)))
        stub(S.pcfolders, "test_mode", lambda: False)
        H = S._DetachedHandler
        if not w.real_proof:
            stub(H, "_pl_proves_here", lambda self, it, rel, a: bool(w.here) and w.here == rel.get("tag"))
        stub(H, "_pl_reregister", lambda self: None)
        stub(H, "_install", lambda self, body: w.install(body))
        stub(S.Queue, "_run", lambda self, t: w.lane(self, t))
        if w.lands:
            stub(S.Queue, "_progress", lambda self, t: {"max": 5, "total": 5})
        stub(S.Queue, "_pl_taken_route", lambda self, b, tid, f, cst=None: (
            w.notes.append((tid, f.get("tag") or "", f.get("eboot") or "")), w.took.append((f.get("tag"), f.get("sha"))), True)[2])
        w.probes = getattr(w, "probes", [])
        before = set(threading.enumerate())
        try:
            return fn()
        finally:
            for th in set(threading.enumerate()) - before:
                th.join(5)                           # (the version an install records is written beside the queue)
            D.unstub()

    def route(self, action, body):
        if self.peer is not None:
            r = self.peer(action, body)
            if r is not Off:
                return r
        h = S._DetachedHandler(self.srv)
        r = h._payloads_act(action, json.loads(json.dumps(body)))
        return D._doc(r)

    def install(self, body):
        """_install's last step: a copy or an install of its own in the Queue."""
        says = self.mount_says[0] if self.mount_says else None
        if isinstance(says, dict) and "status" in says:
            self.mount_says.pop(0)
            return says["body"], says["status"]
        tid = self.srv.queue.add({"name": self.title, "title_id": self.pid, "console": body["console"],
                                  "lane": "mount" if self.shape == "folder" else "install", "kind": "backup",
                                  "taken_tag": body.get("taken_tag") or "", "ver": self.here, "url": self.pid, "total": 5,
                                  "reinstall": bool(body.get("reinstall")), "force": bool(body.get("force")),
                                  **({"local_progress": True, "key": P.SERVE_PREFIX + self.pid} if self.real_lane or self.lands else {})})
        return {"ok": True, "ids": [tid]}

    def lane(self, q, t):
        """The queue's lanes: the real one for a download, and for a package whose console is off; else what this house says
        a copy or an install comes to."""
        if t.get("lane") == "fetch":
            return q._run_fetch(t)
        fid = t["console"]
        if t["lane"] == "install" and (not self.on.get(fid) or self.real_lane or self.lands):
            return REAL_RUN(q, t)
        says = self.mount_says.pop(0) if self.mount_says else "ok"
        self.sent.append((fid, "lane:%s:%s" % (t["lane"], t.get("ver"))))
        if says == "ok":
            self.there[fid] = t.get("ver")
            q._set(t, state="playable", pct=100, msg="Mounted — ready to play")
            q._finished_installing(t)
            return None
        if callable(says):
            return says(q, t)
        return q._set(t, **says)

    def press(self, mode="update", **body):
        """The button: the answer to the press."""
        b = dict({"id": self.pid, "platform": self.plat, "async": 1, "deliver": 1, "console": self.con,
                  "from": "updates" if mode == "update" else ""}, **body)
        b = dict((k, v) for k, v in b.items() if v is not None)
        return self.run(lambda: D._doc(getattr(S._DetachedHandler(self.srv), "_payloads_" + mode)(b)))

    def act(self, what, **body):
        b = dict({"id": self.pid, "platform": self.plat, "async": 1, "console": self.con}, **body)
        return self.run(lambda: D._doc(S._DetachedHandler(self.srv)._payloads_act(what, b)))

    def work(self):
        """The Queue's own worker loop, until there is nothing left to claim."""
        q = self.srv.queue

        def claim():
            j = S.Queue._claim(q)
            if j is None:
                raise Off()
            return j
        q._claim = claim

        def go():
            try:
                q._worker()
            except (Off, Closed):
                pass
        self.run(go)
        del q._claim

    def look(self, secs=31.0):
        """`secs` later the library watch thread looks again."""
        self.t += secs
        self.probes = []
        return self.run(lambda: S.pl_pending_tick(self.srv, now=self.t, start=lambda fn: fn()))

    def looks(self, n=3, secs=31.0):
        for _ in range(n):
            self.look(secs)
            self.work()

    def owed(self):
        return list(S.pl_owed(self.srv).values())

    def why(self):
        return [e.get("why") for e in self.owed()]

    def queue(self):
        return self.run(lambda: S.pl_owed_rows(self.srv, S._phb_settle_notes(self.srv.queue.snapshot())))

    def rows_(self):
        """(name of the row's kind, its state, what it waits for) as /api/queue shows them."""
        return [(("waits" if r.get("waits") else r.get("lane")), r["state"], r.get("waits") or "") for r in self.queue()]


REAL_RUN = S.Queue._run
REAL_INSTALL = S.Handler._install


def disk():
    """What is written down, or None."""
    try:
        with io.open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def fresh():
    shutil.rmtree(os.path.dirname(STATE), ignore_errors=True)


# =================================================================================================
def t_off():
    """(1) Off, in rest mode or without the shop: owed at once, delivered by itself a minute after it answers again."""
    for mode in ("update", "get"):
        fresh()
        w = World(on=False)
        d = w.press(mode)
        doc = disk() or {}
        ok(d.get("ok") and d.get("job_id") and [(e["cid"], e["item"], e["platform"], e["mode"], e["why"]) for e in
                                                doc.get("owed") or []] == [("cid5", "shadowmountplus", "PS5", mode, "console-off")]
           and not w.downloads, "off: a console that is off is owed before a byte has moved (%s)" % mode, repr((d, doc))[:500])
        w.work()
        st = w.run(lambda: S.download_status(w.srv, d["job_id"]))
        ok(w.downloads == ["2.0"] and not w.sent and st["state"] == "done" and st["result"]["ok"] is True
           and st["result"]["outcome"] == "waits" and st["msg"].endswith("ShadowMountPlus goes to the PS5 by itself when it is on."),
           "off: the download is done, the press is told that it goes on by itself (%s)" % mode, repr(st)[:500])
        w.looks(4)
        ok(not w.sent and w.why() == ["console-off"], "off: nothing is sent to a console that is off (%s)" % mode, w.why())
        w.on["ps5"] = True
        w.look()
        w.look(29)
        w.work()
        ok(not w.sent, "off: nothing is sent in its first minute (%s)" % mode, w.sent)
        w.look()
        n1 = [r for r in w.queue() if r["lane"] == "fetch" and r["state"] == "queued"]
        w.work()
        ok(len(n1) == 1 and w.there["ps5"] == "2.0" and not w.owed() and (disk() or {}).get("owed") == []
           and w.downloads == ["2.0"], "off: delivered once, and owed no more (%s)" % mode, repr((n1, w.there, w.owed()))[:400])
        was = list(w.sent)
        w.looks(3)
        ok(w.sent == was and w.rows_() == [("fetch", "playable", "")], "off: ...and the Queue has one row that says it is there",
           (w.sent, w.rows_()))
    # ONE QUESTION PER CONSOLE AND LOOK.
    fresh()
    w = World(on=False)
    for i in range(5):
        other = dict(w.item(), id="other%d" % i, title="Other %d" % i)
        w.run(lambda: S.pl_owed_press(w.srv, other, "update", None, [{"fid": "ps5", "why": "console-off"}]))
    n = w.look()
    ok(n == 5 and w.probes == ["ps5"] and not w.asked, "off: one question per look, whatever it is owed", (n, w.probes))


def t_app_restarts():
    """The console was off for days, the app was closed twice in between, and the project published another release."""
    fresh()
    w = World(on=False)
    w.press()
    w.start()                                            # closed before the download had even begun
    ok(w.why() == ["console-off"] and w.rows_() == [("waits", "held", "console-off")] and not w.downloads,
       "restart: what was owed is there after a start, as a waiting row", (w.why(), w.rows_()))
    w.looks(2)
    w.t += 3 * 86400
    w.start()
    text = io.open(STATE, encoding="utf-8").read()
    ok(len(w.owed()) == 1 and not any('"%s"' % k in text for k in S._PL_OWED_RUN) and "job-" not in text,
       "restart: what is written down names no row of the Queue", text[:300])
    w.release = "3.0"
    w.on["ps5"] = True
    w.looks(4)
    ok(w.there["ps5"] == "3.0" and w.downloads == ["3.0"] and not w.owed(),
       "restart: the newest release goes, not the one of the press", (w.there, w.downloads, w.why()))
    # A FILE THAT IS NO FILE, AND ENTRIES THAT ARE NONE.
    for text, n in (("{nonsense", 0), ("[]", 0), (json.dumps({"owed": [3, {"item": "x"}, {
            "item": "y", "platform": "PS5", "mode": "get", "next_try": 9e99, "tries": "2", "fid": "ps5", "cid": "cid5"}],
            "later": [{"kind": "watch", "item": "z"}, {"kind": "handover", "item": "z", "job": "job-1", "fid": "ps5"}]}), 2)):
        with io.open(STATE, "w", encoding="utf-8") as f:
            f.write(text)
        w = World()
        got = len(w.owed()) + len(S.pl_pending(w.srv))
        ok(got == n, "restart: a file that cannot be read owes nothing, and never stops the start", (text[:40], got))
    e, a = w.owed()[0], list(S.pl_pending(w.srv).values())[0]
    ok(e["next_try"] <= w.t + S.PL_OWED_PAUSES[-1] and e["tries"] == 0 and "job" not in a and a["kind"] == "handover",
       "restart: ...a clock that was set back holds nothing for longer than the longest pause", repr((e, a)))


def t_file():
    """(34) The file and the settings beside it: what cannot be used never stops the start, and what cannot be read is not
    lost for it."""
    e = {"item": "shadowmountplus", "platform": "PS5", "mode": "update", "fid": "ps5", "cid": "cid5", "title": "S"}
    folder = os.path.dirname(STATE)
    for text in ('{"v":2,"owed":5}', '{"owed":true}', '{"later":1}', '{"owed":[%s],"held":true}' % json.dumps(e), "[]", "{nonsense", "\0\0", ""):
        fresh()
        World()
        os.makedirs(folder, exist_ok=True)
        with io.open(STATE, "w", encoding="utf-8") as f:
            f.write(text)
        w = World()
        aside = [f for f in os.listdir(folder) if f.startswith("owed.json.unreadable-")]
        kept = io.open(os.path.join(folder, aside[0]), encoding="utf-8").read() if aside else None
        ok(not w.owed() and kept == text and not os.path.exists(STATE), "file: one that cannot be used is put aside, and the app starts (%s)" % text[:30],
           (w.owed(), aside))
        w.press()
        ok(len((disk() or {}).get("owed") or []) == 1, "file: ...and what is owed from now on is written down (%s)" % text[:30], disk())
    for bad in ("NaN", "Infinity", "-Infinity"):
        with io.open(STATE, "w", encoding="utf-8") as f:
            f.write('{"owed":[%s]}' % json.dumps(dict(e, tries=1, next_try=2)).replace('"tries": 1', '"tries": ' + bad).replace('"next_try": 2', '"next_try": ' + bad))
        w = World()
        ok([(x["tries"], x["next_try"]) for x in w.owed()] == [(0, 0.0)], "file: a number that is none is no reason either (%s)" % bad, w.owed())
    # THE SETTINGS CANNOT BE READ: this run knows no console, and none has left them.
    for label, raw in (("saved with a mark before its first letter", b"\xef\xbb\xbf{}"), ("empty", b""), ("cut off", b'{"consoles": [')):
        fresh()
        w = World("pkg")
        game(w)
        w.on = {"ps5": False, "ps4": False}
        w.work()
        w.run(lambda: S.pl_owed_press(w.srv, w.item(), "update", None, [{"fid": "ps4", "why": "console-off"}]))
        w.run(lambda: S.pl_pending_add(w.srv, {"kind": "restart", "fid": "ps5", "cid": "cid5", "item": "ftpsrv", "platform": "PS5", "title": "f"}))
        was, kept = dict((k, len(disk()[k])) for k in ("owed", "later", "held")), io.open(STATE, encoding="utf-8").read()
        good = [w.srv.fleet.consoles, w.srv.fleet.cfg]
        try:
            with io.open(S.CONFIG_PATH, "wb") as f:
                f.write(raw)
            S.load_config()
            w.srv.fleet.consoles, w.srv.fleet.cfg = [], dict(D.CFG, consoles=[])
            w.start()
            w.looks(4)
            w.run(lambda: S.pl_owed_press(w.srv, w.item(), "update", None, [{"fid": "", "why": "no-console"}]))
        finally:
            os.remove(S.CONFIG_PATH)
            S.load_config()
            for f in [f for f in os.listdir(os.path.dirname(S.CONFIG_PATH)) if ".unreadable-" in f and f.startswith("config")]:
                os.remove(os.path.join(os.path.dirname(S.CONFIG_PATH), f))
        ok(was == {"owed": 1, "later": 1, "held": 1} and io.open(STATE, encoding="utf-8").read() == kept,
           "file: a run that could not read its settings leaves it as it is (%s)" % label, (was, disk()))
        w.srv.fleet.consoles, w.srv.fleet.cfg = good
        w.start()
        w.on["ps4"] = True
        w.looks(5)
        ok(w.there["ps4"] == "2.0" and ("ps4", "lane:install:None") in w.sent, "file: ...and when they are right again, everything goes (%s)" % label,
           (w.there, w.sent, w.why()))
    # THE FILE ITSELF CANNOT BE OPENED AT THE START.
    fresh()
    w = World(on=False)
    w.press()
    kept, real = io.open(STATE, encoding="utf-8").read(), io.open

    def locked(path, *a, **k):
        if str(path) == STATE:
            raise PermissionError(13, "in use", STATE)
        return real(path, *a, **k)
    start = w.run
    w.run = lambda fn: start(lambda: (stub(S.io, "open", locked), fn())[1])
    w.start()
    w.run(lambda: S.pl_owed_press(w.srv, dict(w.item(), id="other", title="Other"), "update", None, [{"fid": "ps5", "why": "console-off"}]))
    w.run = start
    ok([e["item"] for e in w.owed()] == ["other"] and io.open(STATE, encoding="utf-8").read() == kept, "file: one that cannot be opened just now is not written over",
       (w.owed(), disk()))
    w.start()
    w.on["ps5"] = True
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "file: ...and the next start finds it", (w.there, w.why()))


def t_clock():
    """The clock of this PC is set back while it waits: that holds nothing for as long as the jump was."""
    fresh()
    w = World(on=False)
    w.press()
    w.work()
    w.on["ps5"], w.t = True, w.t + 4 * 3600
    w.start()
    w.look()                                             # (seen for the first time four hours ahead)
    w.t -= 4 * 3600
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "clock: the quiet minute of a console begins again, and is a minute", (w.there, w.why()))
    fresh()
    w = World("folder")
    w.mount_says = [{"state": "error", "msg": "The upload stopped."}]
    w.press()
    w.work()
    pause = w.owed()[0]["next_try"] - w.t
    w.t -= 4 * 3600
    w.looks(4)
    ok(0 < pause <= 30 and w.there["ps5"] == "2.0" and not w.owed(), "clock: a pause longer than any is none", (pause, w.there, w.why()))
    fresh()
    w = World("folder")
    w.mount_says = [{"state": "error", "msg": "The upload stopped."}] * 3
    w.press()
    w.work()
    w.looks(8, 31.0)
    ok(w.why() == ["again"] and w.owed()[0]["tries"] == 3 and len(w.sent) == 3, "clock: (the real ones are kept, and grow)", (w.owed(), w.sent))
    n, now = [], w.t
    for tries, left in ((1, 30), (1, 299), (1, 301), (3, 600), (3, 601), (9, 21600), (9, 21601), (1, 0), (1, -5)):
        n.append(S.pl_owed_paused({"tries": tries, "next_try": now + left}, now))
    ok(n == [True, True, False, True, False, True, False, False, False] and S.pl_owed_paused({"sent": 4, "next_try": now + 3600}, now)
       and not S.pl_owed_paused({"sent": 4, "next_try": now + 3601}, now), "clock: which pause is one", n)


    # A PACKAGE NOBODY COULD CONFIRM HOLDS THE OTHERS BACK FOR AN HOUR, also when it was handed over four hours ahead.
    fresh()
    w = World("pkg", there="1.0")
    w.on["ps4"] = False
    w.press()
    w.work()
    two_ = dict(w.item(), id="OTHER00001", title_id="OTHER00001", title="Other")
    w.extra_items, w.t = [two_], w.t + 4 * 3600
    w.run(lambda: S.pl_owed_press(w.srv, two_, "get", None, [{"fid": "ps4", "why": ""}]))
    w.run(lambda: S.pl_owed_left(w.srv, w.owed()[1], "verdict"))
    w.on["ps4"], w.t = True, w.t - 4 * 3600
    w.looks(50, 60.0)
    early = w.there["ps4"]
    w.looks(20, 60.0)
    ok((early, w.there["ps4"]) == ("1.0", "2.0") and w.why() == ["no-verdict"],
       "clock: an hour that began in four hours is one that begins now", (early, w.there, w.why()))


def t_own_file():
    """An app of the user's own, which no catalogue has and only this PC holds - on a drive that is not always here."""
    for label, restarted, days in (("for a moment", False, 0), ("for days", False, 3), ("and the app was closed", True, 0)):
        fresh()
        w = World("pkg", title="My own app", tag="", here="1.0", there="", on=True)
        w.on["ps4"] = False
        real, here = w.item, [True]
        w.item = lambda: dict(real(), repo="", sha256=w.sha("1.0")) if here[0] else {
            "id": "another", "platform": "PS4", "kind": "payload", "title": "Another"}
        w.act("install")
        w.work()
        ok(w.why() == ["console-off"] and w.owed()[0]["own"] is True, "own: a press is owed like any other (%s)" % label, w.owed())
        here[0] = False
        if restarted:
            w.start()
        w.on["ps4"] = True
        w.looks(5)
        for _ in range(days * 4):
            w.looks(1, 6 * 3600.0)
        rows = [r for r in w.queue() if r.get("waits")]
        ok(not w.sent and [(r["waits"], r["msg"]) for r in rows] == [("again", "My own app is not on this PC. It is tried again by itself.")]
           and w.owed()[0]["fails"] == 0, "own: its drive is not here %s - it waits, and says for what" % label, (w.sent, w.why(), rows))
        here[0] = True
        w.looks(2)
        ok(w.there["ps4"] == "1.0" and not w.owed(), "own: ...and goes when it is back (%s)" % label, (w.there, w.why(), w.sent))
    # (A Retry of its row knows no more of the item than the row does.)
    fresh()
    w = World("pkg", there="")
    real = w.item
    for repo, own in (("a/b", False), ("", True)):
        w.item = lambda repo=repo: dict(real(), repo=repo)
        t = {"lane": "fetch", "name": "x", "fetch": {"id": w.pid, "platform": "PS4", "mode": "get", "then": [
            {"what": "deliver", "body": {"id": w.pid, "platform": "PS4", "console": "ps4", "mode": "get"}}]}}
        w.run(lambda: S.pl_owed_retried(w.srv, t))
        ok([e["own"] for e in w.owed()] == [own], "own: a Retry knows whose it is (%s)" % (repo or "nobody's"), w.owed())


def t_downloaded_once():
    """A project that states no checksum: what a press downloaded is what its console gets, however long that takes."""
    for shape in ("elf", "pkg"):
        fresh()
        w = World(shape, on=shape != "elf")
        w.real_proof, w.on = True, {"ps5": False, "ps4": False}
        w.press()
        w.work()
        w.start()
        w.on = {"ps5": True, "ps4": True}
        w.looks(5)
        got = [t["result"] for t in w.srv.queue.tasks.values() if t["lane"] == "fetch"]
        ok(w.downloads == ["2.0"] and w.there[w.con] == "2.0" and not w.owed() and [g["proven"] for g in got] == [False],
           "once: its console was off - not downloaded a second time, and no release is claimed for it (%s)" % shape,
           (w.downloads, w.there, w.why(), [g.get("proven") for g in got]))
    fresh()
    w = World("pkg")
    w.real_proof, w.mount_says = True, [{"status": 409, "body": {"ok": False, "error": "no_space", "message": "No room."}}] * 20
    w.press()
    w.work()
    for _ in range(12):
        w.looks(1, 6 * 3600.0)
    ok(w.downloads == ["2.0"] and len(w.mount_says) == 20 - S.PL_OWED_TRIES, "once: no room there, eight tries - one download",
       (w.downloads, len(w.mount_says), w.why()))
    for label, change, downloads in (
            ("a newer release", lambda w: setattr(w, "release", "3.0"), ["2.0", "3.0"]),
            ("a copy that is no good any more", lambda w: w.owed()[0].update(refetch=True), ["2.0", "2.0"]),
            ("other bytes than those", lambda w: w.owed()[0].update(sha="0" * 64), ["2.0", "2.0"])):
        fresh()
        w = World("pkg")
        w.real_proof, w.on["ps4"] = True, False
        w.press()
        w.work()
        change(w)
        w.on["ps4"] = True
        w.looks(4)
        ok(w.downloads == downloads and w.there["ps4"] == downloads[-1], "once: %s is downloaded" % label, (w.downloads, w.there, w.why()))


def t_another_pc():
    """Another PC was faster, with the same release or a newer one: judged by the console's own facts when it answers."""
    for there in ("2.0", "2.5"):
        fresh()
        w = World(on=False)
        w.press()
        w.work()
        w.path(there)
        w.there["ps5"], w.on["ps5"] = there, True
        n = len(w.downloads)
        w.looks(4)
        row = w.queue()[0]
        ok(not w.owed() and not w.sent and len(w.downloads) == n and w.there["ps5"] == there
           and row["phb"]["outcome"] == "current" and row["phb"]["next"] == "",
           "faster: another PC was faster: nothing is downloaded or sent, and the row says it is there (%s)" % there,
           repr((w.owed(), w.sent, row["phb"]))[:500])


def t_there():
    """payloads.owed_there: the bytes first, then two versions that rank - and nothing less."""
    it, sha, other = dict(D.SMP), "aa" * 32, "bb" * 32

    def pay(v="", s="", **k):
        return dict({"answered": True, "version": v, "version_from": "payload-manager" if v else "", "pm": {"sha": s}}, **k)

    def app(v="", s="", vf="taken", **k):
        return dict({"answered": True, "version": v, "version_from": vf if v else "", "taken": {"v": v, "sha": s}}, **k)
    hb = dict(it, kind="homebrew", platform="PS5")
    T = P.owed_there
    seen = [("the very bytes", T(it, pay("", sha), "2.0", sha), True),
            ("the release's name, and no bytes to hold against it", T(it, pay("2.0"), "v2.0", ""), True),
            ("a newer one", T(it, pay("2.1", other), "2.0", sha), True),
            ("an older one", T(it, pay("1.9", other), "2.0", sha), False),
            ("a release published again under its name is not there because the name is", T(it, pay("2.0", other), "2.0", sha), False),
            ("nothing known", T(it, pay(), "2.0", sha), False),
            ("an answer from before it went off", T(it, pay("2.0", sha, answered=False), "2.0", sha), False),
            ("another project's copy", T(it, pay("2.0", sha, other_project={"from": "x"}), "2.0", sha), False),
            ("the new copy waits while the old one runs", T(it, pay("2.0", sha, running=True, pending={"v": "2.0"}), "2.0", sha), False),
            ("an app by its archive", T(hb, app("", sha), "2.0", sha), True),
            ("an app by its note", T(hb, app("2.0"), "2.0", ""), True),
            ("an app's own number is not its release", T(hb, app("5.0", vf="installed"), "2.0", ""), False),
            ("a note that is out of date", T(hb, app("2.0", note_stale=True), "2.0", ""), False)]
    ok(all(a is b for _l, a, b in seen), "there: what counts as already there", [l_ for l_, a, b in seen if a is not b])


def t_went_quiet():
    """(14, 19, 15) It answered at the press and not at its turn; it took the bytes and not the ask; the delivery never
    came back, though it had worked."""
    fresh()
    w = World()
    w.peer = lambda a, b: (w.on.update(ps5=False), Off)[1]
    d = w.press()
    ok([e["why"] for e in (disk() or {})["owed"]] == [""], "quiet: a console that answers is owed as well, until it has it", disk())
    w.work()
    w.peer = None
    st = w.run(lambda: S.download_status(w.srv, d["job_id"]))
    ok(w.why() == ["console-off"] and st["result"]["outcome"] == "waits" and w.rows_() == [("waits", "held", "console-off")],
       "quiet: (14) off at its turn - it waits, and nothing failed", repr((w.why(), st["result"]))[:400])
    w.looks(2)
    w.on["ps5"] = True
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "quiet: ...and goes there when it is back", (w.there, w.why()))
    fresh()
    w = World()
    w.apply_says = [None]                                # (19) the bytes are in the app's folder, not where it starts from
    d = w.press()
    w.work()
    e = w.owed()[0]
    ok(w.there["ps5"] == "1.0" and e["why"] == "again" and e["tries"] == 1 and round(e["next_try"] - w.t) == 30
       and "tried again by itself" in w.queue()[0]["msg"], "quiet: (19) the console did not answer the ask: tried again by itself",
       repr((e, w.queue()[0]["msg"]))[:400])
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "quiet: ...and the second time it is there", (w.there, w.why()))
    fresh()
    w = World()

    def lost(action, body):
        w.route(action, body) if w.peer else None
        return None
    w.peer = lambda a, b: (setattr(w, "peer", None), w.route(a, b), None)[2]          # done, and the answer lost
    w.press()
    w.work()
    ok(w.there["ps5"] == "2.0" and w.why() == ["again"], "quiet: (15) a delivery that did not answer is owed", w.why())
    was = list(w.sent)
    w.looks(4)
    ok(not w.owed() and w.sent == was and w.downloads == ["2.0"],
       "quiet: ...until the console's own facts show that it had worked: not sent twice", (w.why(), w.sent))


def t_again():
    """(16, 18) The file is gone from this PC, or the console could not store it."""
    fresh()
    w = World()
    w.write_ok = False
    w.press()
    w.work()
    w.look()
    w.look(61)                                           # (its first minute in this run of the app)
    w.work()
    pauses, early = [30], 0
    while w.owed() and len(pauses) < 20:
        e = w.owed()[0]
        pauses.append(round(e["next_try"] - w.t))
        before = len(w.sent)
        w.look(pauses[-1] - 5)                           # not before its pause is over
        w.work()
        early += len(w.sent) - before
        w.look()
        w.work()
    ok(pauses == [30, 120, 600, 3600, 21600, 21600, 21600] and not w.owed() and not early
       and w.rows_() == [("fetch", "error", "")],
       "again: (18) the pauses grow, and eight failures are the end - the row says why, with its Retry",
       (pauses, w.why(), w.rows_(), early))
    job = w.queue()[0]["id"]
    w.write_ok = True
    r = w.run(lambda: w.srv.queue.retry(job))
    ok(r is True and len(w.owed()) == 1 and w.owed()[0]["fails"] == 0, "again: a Retry is a press: owed again", w.owed())
    w.work()
    ok(w.there["ps5"] == "2.0" and not w.owed(), "again: ...and done", (w.there, w.why()))
    fresh()
    w = World(on=False)
    w.press()
    w.work()
    w.here, w.on["ps5"] = "", True                       # (16) somebody emptied the folder meanwhile
    w.looks(4)
    ok(w.downloads == ["2.0", "2.0"] and w.there["ps5"] == "2.0" and not w.owed(),
       "again: (16) the file is gone from this PC: downloaded again, and delivered", (w.downloads, w.there, w.why()))


def t_no_release():
    """(8) The project cannot be reached."""
    fresh()
    w = World(here="1.5")                                # this PC has a newer copy than the console
    w.net = False
    d = w.press()
    w.work()
    st = w.run(lambda: S.download_status(w.srv, d["job_id"]))
    ok(w.there["ps5"] == "1.5" and not w.downloads and st["result"]["ok"] is True,
       "no release: this PC's newer copy goes, whatever the project says", repr((w.there, w.why(), st))[:500])
    # ...AND THE PRESS IS NOT OVER WITH IT: what the project has published is found out when it can be asked.
    ok(w.why() == ["later"] and w.owed()[0]["tag"] == "" and st["msg"].endswith(
        "api.github.com did not answer in time. It is tried again by itself.") and "ShadowMountPlus is on the PS5." in st["msg"]
       and w.rows_() == [("waits", "held", "later"), ("fetch", "playable", "")],
       "no release: ...the row says that the project could not be asked, and it is asked again", repr((w.owed(), st["msg"], w.rows_()))[:700])
    w.looks(3, 3600.0)
    n = len([x for x in w.sent if x[0] == "ps5"])
    ok(w.why() == ["later"] and n == 1 and len(w.srv.queue.order) <= 2, "no release: ...that copy is not sent twice", (w.sent, w.why()))
    w.net = True
    w.looks(2, 6 * 3600.0)
    ok(w.there["ps5"] == "2.0" and w.downloads == ["2.0"] and not w.owed() and not any("by itself" in r["msg"] for r in w.queue()),
       "no release: ...and the first time it answers, its newest goes", repr((w.there, w.why(), [r["msg"] for r in w.queue()]))[:500])
    fresh()
    w = World("folder", here="1.5", tag="1.5")           # what lies here is the newest: found out, and nothing is copied again
    w.net = False
    w.press()
    w.work()
    ok(w.there["ps5"] == "1.5" and w.why() == ["later"], "no release: ...a folder app's copy too, when its own row is over", (w.there, w.why()))
    w.net = True
    w.looks(4, 60.0)
    ok(not w.owed() and not w.downloads and len([x for x in w.sent if x[1].startswith("lane:")]) == 1,
       "no release: ...and it is over when that was the newest", (w.sent, w.why()))
    fresh()
    w = World()
    w.net = False
    d = w.press()
    w.work()
    st = w.run(lambda: S.download_status(w.srv, d["job_id"]))
    ok(not w.sent and w.why() == ["later"] and st["state"] == "error" and st["msg"].endswith("It is tried again by itself."),
       "no release: with nothing newer here it is asked again later", repr((w.why(), st))[:400])
    for _ in range(12):
        w.looks(2, 6 * 3600.0)
    ok(w.why() == ["later"] and w.owed()[0]["fails"] == 0 and len(w.srv.queue.order) == 1,
       "no release: no number of tries is too many, and they leave one row", (w.owed(), w.srv.queue.order))
    w.net = True
    w.looks(2, 6 * 3600.0)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "no release: ...and the first time it answers, the newest goes", (w.there, w.why()))
    fresh()
    w = World(here="1.5")
    w.net = False
    w.press("get")
    w.work()
    ok(w.there["ps5"] == "1.5" and not w.owed() and "by itself" not in w.queue()[0]["msg"],
       "no release: ...a Get has put it there, and is over", (w.there, w.why(), w.queue()[0]["msg"]))
    # TWO CONSOLES, ONE OF THEM BEHIND THIS PC'S COPY.
    fresh()
    w = World(here="1.5")
    two(w, "1.5")
    w.net = False
    d = w.press(console="all")
    w.work()
    ok(w.there == {"ps5": "1.5", "ps5b": "1.5"} and len([x for x in w.sent if x[0] == "ps5b"]) == 0
       and w.srv.queue.tasks[d["job_id"]]["phb"]["per"]["ps5b"]["outcome"] == "failed"
       and [(e["fid"], e["why"]) for e in w.owed()] == [("ps5", "later"), ("ps5b", "later")],
       "no release: only the console this PC's copy is newer for gets it; both wait for the project",
       repr((w.there, w.sent, w.owed()))[:400])
    # THE PROJECT ANSWERS, AND ITS NEWEST FILE CANNOT BE HAD: what was pressed, downloaded and promised goes all the same.
    for code, after, words in (("not-the-project", [], "That download is not ShadowMountPlus, so it was not used."),
                               ("exists", [], "That download is not ShadowMountPlus, so it was not used."),
                               ("refused-real-root", [], "That download is not ShadowMountPlus, so it was not used."),
                               ("write-failed", ["again"], "It is tried again by itself."),
                               ("timeout", ["later"], "It is tried again by itself."),
                               ("cancelled", ["again"], "")):
        fresh()
        w = World(on=False)
        w.press()
        w.work()
        w.release, w.dl_fails, w.on["ps5"] = "3.0", code, True
        w.looks(3)
        goes = code != "cancelled"
        ok(w.there["ps5"] == ("2.0" if goes else "1.0") and [x for x in w.why() if x != "done"] == (["later"] if after and goes else after)
           and (not goes or (w.queue()[-1]["msg"].startswith("ShadowMountPlus is on the PS5.") and w.queue()[-1]["msg"].endswith(words))),
           "no release: its newest file cannot be had (%s) - this PC's newer copy %s" % (code, "goes, and the row says so" if goes else "stays"),
           repr((w.there, w.why(), [r["msg"] for r in w.queue()]))[:500])
        n = len(w.sent)
        w.looks(3, 6 * 3600.0)
        ok(not goes or len(w.sent) == n, "no release: ...once (%s)" % code, w.sent[n:])
        w.dl_fails = ""
        w.looks(2, 6 * 3600.0)
        ok(not after or (w.there["ps5"] == "3.0" and not w.owed()), "no release: ...and the newest when it can (%s)" % code, (w.there, w.why()))
    fresh()
    w = World(there="", on=False)
    w.press("get")
    w.work()
    w.release, w.dl_fails, w.on["ps5"] = "3.0", "timeout", True
    w.looks(3)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "no release: ...a Get's too, and it is over with it", (w.there, w.why()))
    fresh()
    for code in ("tag-only", "no-releases", "not-visible", "not-the-project"):
        ok(P.owed_download(code) == "final", "no release: %s is an answer, not a road that is closed" % code)
    ok([P.owed_download(c) for c in ("timeout", "dns", "rate-limited", "http-503", "write-failed", "")]
       == ["later"] * 4 + ["again"] * 2, "no release: ...and these are tried again")


def t_kept_newer():
    """(9) This PC's copy is newer than the newest one published: that is what the press delivers."""
    for mode in ("get", "update"):
        fresh()
        w = World(here="2.5", tag="2.0")
        w.path("2.0")
        d = w.press(mode)
        w.work()
        st = w.run(lambda: S.download_status(w.srv, d["job_id"]))
        ok(w.there["ps5"] == "2.5" and not w.downloads and w.here == "2.5" and not w.owed()
           and st["result"]["ok"] is True, "kept: the newer copy here is not replaced, and it goes (%s)" % mode,
           repr((w.there, w.downloads, st))[:500])


def t_newer_here():
    """Which copy of this PC's is "newer than the release" - against every case the Updates rows are pinned by, and with a
    folder app somebody put here by hand: its own param.json says 01.00 for ever."""
    with io.open(os.path.join(HERE, "fixtures", "update_rows_cases.json"), encoding="utf-8") as f:
        cases = [c for c in json.load(f)["cases"] if (c.get("item") or {}).get("have") and (c.get("release") or {}).get("tag")]
    h = S._DetachedHandler(D.make_server())
    said = dict(((c["lane"], c["id"], p), h._pl_newer_here(dict(c["item"]), c["release"], proven=p)) for c in cases for p in (False, True))
    # (the row is about this PC's copy on its own lane; on a console's, its copy is what is named)
    wrong = [k for c in cases for k in [(c["lane"], c["id"], p) for p in (False, True)]
             if c["lane"] == "pc" and (c.get("expect") or {}).get("bucket") in ("rows", "unsure") and said[k]]
    ok(not wrong and len([c for c in cases if c["lane"] == "pc" and c["expect"].get("bucket") in ("rows", "unsure")]) >= 8,
       "newer here: a row that offers the release is never about a newer copy", wrong)
    want = ["psflycast-pc-unpacked-ahead", "psp5-pc-unpacked-ahead", "retroarch-pc-unpacked-ahead", "xplorer-pc", "onionhen-pc-ahead"]
    ok(all(said[("pc", i, p)] is True for i in want for p in (False, True)), "newer here: ...and a copy that is ahead is",
       [(i, said[("pc", i, True)]) for i in want])
    it = dict(D.SMP, have=True, repo="a/b")
    N = h._pl_newer_here
    seen = [N(dict(it, version="2.0", version_from="name"), {"tag": "1.9"}), N(dict(it, version="2.0", version_from="name"), {"tag": "1.9"}, proven=True),
            N(dict(it, version="01.004.001", version_from="param", param_is_tag="major.minor"), {"tag": "v1.3.1"}, proven=True),
            N(dict(it, version="01.003.079", version_from="param", param_is_tag="major.minor"), {"tag": "v1.3.0-beta"}, proven=True)]
    ok(seen == [True, False, True, False], "newer here: a file's name keeps it from a Get, and is no proof for an Update", seen)
    for mode, brings in (("update", ["2.0"]), ("get", [])):
        fresh()
        w = World(here="2.5", tag="2.0")
        w.path("2.0")
        w.item = lambda w=w, real=w.item: dict(real(), version_from="name" if w.here == "2.5" else "release")
        w.press(mode)
        w.work()
        ok(w.downloads == brings and w.there["ps5"] == (brings or ["2.5"])[0] and not w.owed(),
           "newer here: ...so that an Update brings the release it offers, and a Get leaves the file alone (%s)" % mode, (w.downloads, w.there))
    # ...AND WHAT THIS PC KEPT IS NOT NEWER THAN EVERYTHING: no release's name goes with it, its own number does.
    for shape, vf, mode in (("elf", "name", "get"), ("pkg", "", "get"), ("pkg", "", "update")):
        for there, goes in (("2.6", False), ("1.0", True)):
            fresh()
            w = World(shape, here="2.5", tag="2.0", there=there)
            w.item = lambda w=w, real=w.item, vf=vf: dict(real(), version_from=vf)
            w.press(mode)
            w.work()
            ok(w.there[w.con] == ("2.5" if goes else there) and not w.downloads and not w.owed(),
               "newer here: ...and it never goes over a console's newer one (%s, %s over %s)" % (shape, mode, there), (w.there, w.downloads, w.why()))
    for tag, there in (("0.9.9", "0.9.8"), ("1.0.0-beta.2", "1.0.0-beta.1")):
        for mode in ("update", "get"):
            fresh()
            w = World("folder", tag=tag, here="01.00", there=there, title="RetroArch")
            w.path("01.00"), w.path(there), w.path(tag)
            for f in os.listdir(w.files["01.00"]):
                if f != "eboot.bin":
                    os.remove(os.path.join(w.files["01.00"], f))
            real = w.item
            w.item = lambda w=w, real=real: dict(real(), version_from="param" if w.here == "01.00" else "release")
            w.press(mode)
            w.work()
            ok(w.downloads == [tag] and w.there["ps5"] == tag and not w.owed(),
               "newer here: a folder that only says 01.00 never goes in place of %s (%s)" % (tag, mode), (w.downloads, w.there, w.why()))


def two(w, ver="", on=True, known=True):
    """A second PS5 in the house."""
    w.srv.fleet.consoles = [c for c in w.srv.fleet.consoles] + [{"id": "ps5b", "name": "Living room", "ip": "10.250.0.6",
                                                                 "platform": "ps5", "console_id": "cid-ps5b" if known else ""}]
    w.srv.fleet.cfg = dict(D.CFG, consoles=[dict(c) for c in w.srv.fleet.consoles])
    w.there["ps5b"], w.on["ps5b"] = ver, on
    w.start()


def t_whom():
    """(2, 4) Which consoles a press is for."""
    fresh()
    w = World(there="")
    two(w, "")
    d = w.press("get", console=None)
    w.work()
    ok(sorted(tids(d)) == ["ps5", "ps5b"] and w.there == {"ps5": "2.0", "ps5b": "2.0"} and not w.owed(),
       "whom: (4) no console named - every console of the platform gets it", repr((d, w.there))[:300])
    fresh()
    w = World(there="")
    two(w, "")
    d = w.press("get")
    w.work()
    ok(tids(d) == ["ps5"] and w.there["ps5b"] == "", "whom: ...and a console that is named is the one", repr((d, w.there))[:300])
    # A PAGE THE CONSOLE ITSELF SERVES, which does not know its name here yet.
    fresh()
    w = World(there="")
    two(w, "")

    def own_page():
        h = S._DetachedHandler(w.srv)
        h.client_address = ("10.250.0.6", 50000)
        return D._doc(h._payloads_get({"id": w.pid, "platform": "PS5", "async": 1, "deliver": 1}))
    d = w.run(own_page)
    ok(tids(d) == ["ps5b"], "whom: a press from a console's own page is for that console", repr(d)[:300])
    # ...WHICH CALLS ITSELF BY ITS OWN ID, AND THIS PC HAS NOT BEEN TOLD THAT YET - or knows the old one of it.
    for act in ("get", "install"):
        for ip, known, want in (("10.250.0.6", False, ["ps5b"]), ("10.250.0.6", True, ["ps5b"]), ("10.250.0.99", True, [])):
            fresh()
            w = World("folder", there="")
            two(w, "", known=known)

            def unknown():
                h = S._DetachedHandler(w.srv)
                h.client_address = (ip, 50000)
                b = {"id": w.pid, "platform": "PS5", "async": 1, "console": "0123456789abcdef"}
                return D._doc(h._payloads_get(dict(b, deliver=1)) if act == "get" else h._payloads_act("install", b))
            d = w.run(unknown)
            w.work()
            ok(tids(d) == want and sorted(k for k, v in w.there.items() if v) == want and not w.owed()
               and (bool(want) or (d.get("error") == "console_not_set_up" and not d.get("job_id"))),
               "whom: a name nobody here knows is the console that asks, else nobody - with two PS5s it is refused (%s, %s)"
               % (act, ip), repr((d, w.there))[:400])
    # (2) A CONSOLE NOBODY HAS HEARD FROM YET.
    for has, want in (("1.0", "2.0"), ("", "")):
        fresh()
        w = World()
        two(w, has, on=False, known=False)
        w.press("update", console="all")
        ok([(e["fid"], e["cid"]) for e in w.owed() if e["fid"] == "ps5b"] == [("ps5b", "")],
           "whom: (2) a console nobody has heard from yet is owed by a press for every console", repr(w.owed())[:400])
        w.work()
        w.on["ps5b"] = True
        w.looks(5)
        ok(w.there == {"ps5": "2.0", "ps5b": want} and not w.owed(),
           "whom: ...and gets only what it has already (%s)" % (has or "nothing"), (w.there, w.why()))
        fresh()
        w = World()
        two(w, has, on=False, known=False)
        w.press("update")
        mine = [e for e in w.owed() if e["fid"] == "ps5b"]
        w.work()
        w.on["ps5b"] = True
        w.looks(5)
        ok(not mine and w.there == {"ps5": "2.0", "ps5b": has} and not w.owed(),
           "whom: (2) ...and a press for the other PS5 owes it nothing and puts nothing on it (%s)" % (has or "nothing"),
           (mine, w.there, w.why()))
    # ...AND WHAT WAS PRESSED FOR THAT VERY ONE GOES ON WAITING when the other one is pressed.
    for act in ("get", "update"):
        for on in (True, False):
            fresh()
            w = World(there="1.0" if act == "update" else "")
            two(w, "", on=False, known=False)
            w.press("get", console="ps5b")
            w.on["ps5"] = on
            w.press(act)
            mine = [(e["mode"], e["only_held"]) for e in w.owed() if e["fid"] == "ps5b"]
            w.work()
            w.on.update(ps5=True, ps5b=True)
            w.looks(5)
            ok(mine == [("get", False)] and w.there == {"ps5": "2.0", "ps5b": "2.0"} and not w.owed(),
               "whom: ...one that waits for its own press is not told to wait for the other one's (%s, the other one is %s)" % (
                   act, "on" if on else "off"), (mine, w.there, w.why()))
    fresh()
    w = World(there="", on=False)
    w.press("update", console=None)                      # never heard from, and nothing is known about it
    w.work()
    w.on["ps5"] = True
    w.looks(4)
    ok(w.there["ps5"] == "" and not w.owed(), "whom: an Update puts nothing on a console that turns out not to have it",
       (w.there, w.why()))


def t_no_console():
    """(3) No console of its platform is set up."""
    fresh()
    w = World(there="")
    cons = list(w.srv.fleet.consoles)
    w.srv.fleet.consoles = [c for c in cons if c["id"] == "ps4"]
    d = w.press("get", console="")
    w.work()
    st = w.run(lambda: S.download_status(w.srv, d["job_id"]))
    said = "No console is set up yet - it goes to the PS5 by itself when one is"
    ok(st["result"]["outcome"] == "waits" and said in st["msg"] and w.queue()[0]["msg"] == said and w.why() == ["no-console"],
       "no console: the press says so, and what it is for", repr((st, w.queue()))[:500])
    w.start()
    w.looks(3)
    ok(w.why() == ["no-console"] and not w.sent, "no console: ...and it goes on waiting", w.why())
    w.srv.fleet.consoles = cons
    w.srv.fleet.bridges["ps5"] = w.srv.fleet.bridges.get("ps5") or D.FakeBridge2(cons[0], "PS5")
    w.looks(5)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "no console: waits for the first one that is set up, and goes there",
       (w.there, w.owed()))
    fresh()
    w = World(there="")
    w.srv.fleet.consoles = []
    w.press("update", console="")
    ok(not w.owed(), "no console: an Update with none is about this PC's own copy, and owes nothing", w.owed())


def t_drawer():
    """(5) An Update's whole effect is never a file on the PC."""
    def rows(w, fid="ps5"):
        def go():
            stub(P, "sweep_upstreams", lambda items, **k: [P.upstream_lanes(i)[0] for i in items])
            return [u["id"] for u in D._doc(S._DetachedHandler(w.srv)._payloads_updates({"console": [fid]}))["items"]]
        return w.run(go)
    fresh()
    w = World(there="")
    has, lacks = World(there="1.0"), rows(w)
    ok(lacks == [] and rows(has) == [w.pid], "drawer: an item that console is known not to have is no row of its Updates",
       (lacks, rows(has)))
    w.on["ps5"] = False
    w.press("get")
    ok(rows(w) == [w.pid], "drawer: ...but what waits for it is", rows(w))
    w = World(there="", on=False)
    ok(rows(w) == [w.pid], "drawer: a console nobody has heard from is not known to lack anything", rows(w))


def t_child_verdict():
    """(38, 40) A folder app: the copy is a row of its own, and what is owed ends with that row's verdict."""
    fresh()
    w = World("folder")
    w.mount_says = [lambda q, t: q._set(t, state="transferring", pct=40)]       # closed in the middle of the copy
    w.press()
    w.work()
    ok(len((disk() or {}).get("owed") or []) == 1 and w.rows_() == [("fetch", "playable", ""), ("mount", "transferring", "")],
       "child: the copy under way is still owed, and shown once", (disk(), w.rows_()))
    w.start()
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed() and w.downloads == ["2.0"],
       "child: (38) the app was closed in the middle of the copy: it runs once more", (w.there, w.why()))
    for label, says, why in (
            ("the upload stopped", {"state": "error", "msg": "The upload stopped - timed out"}, "again"),
            ("the console was not reachable", {"state": "error", "fail_reason": "console_unreachable", "msg": "x"}, "console-off"),
            ("the app was started before its old copy could go", {
                "state": "error", "fail_reason": "app_running", "why": "app-running", "msg": "x"}, "app-running")):
        fresh()
        w = World("folder")
        w.mount_says = [says]
        w.press()
        w.work()
        ok(w.why() == [why] and w.rows_() == [("waits", "held", why)],
           "child: (38) %s - what is still owed is one row, and says that it goes on" % label, (w.why(), w.queue()))
        w.looks(4, 61.0)
        ok(w.there["ps5"] == "2.0" and not w.owed() and len([x for x in w.sent if x[1].startswith("lane:")]) == 2,
           "child: ...and the copy simply runs again", (w.there, w.sent))
    # (40) COPIED, AND NOT ADDED BY THE CONSOLE YET.
    fresh()
    w = World("folder")
    w.reg = False

    def not_added(q, t):
        w.there["ps5"] = t["ver"]
        q._set(t, state="error", pct=99, fail_reason="mount_not_registered", msg="Restart the console, then it picks it up.")
    w.mount_says = [not_added]
    w.press()
    w.work()
    w.looks(4, 7 * 3600.0)
    n = len([x for x in w.sent if x[1].startswith("lane:")])
    ok(w.why() == ["check"] and n == 1 and w.rows_()[-1] == ("mount", "error", ""),
       "child: (40) copied and not added yet: looked at, never copied again", (w.why(), n, w.rows_()))
    w.reg = True
    w.looks(1, S.PL_OWED_PROOF_S + 1)
    ok(not w.owed() and w.rows_()[-1] == ("mount", "playable", "") and w.queue()[0]["phb"]["outcome"] == "current",
       "child: ...and done when the console has added it", (w.owed(), w.rows_()))
    fresh()
    w = World("folder")
    w.reg, w.mount_says = False, [not_added]
    w.press()
    w.work()
    w.start()
    ok(w.rows_() == [("waits", "held", "check")], "child: ...which a restart of the app does not lose", w.rows_())
    w.looks(4)
    w.reg = True
    w.looks(1, S.PL_OWED_PROOF_S + 1)
    ok(not w.owed() and len([x for x in w.sent if x[1].startswith("lane:")]) == 1, "child: ...nor turn into a second copy", w.sent)
    ok(w.notes == [("PPSA99169", "2.0", w.sha("2.0"))], "child: ...and its version is recorded then, of the copy that was made", w.notes)
    # (An app that lives in one folder and had to move: the old copy is registered and linked all the while.)
    fresh()
    w = World("folder")
    w.reg, w.mount_says = False, [not_added]
    w.press()
    w.work()
    w.item, w.reg = (lambda real=w.item: dict(real(), app_root="/data/homebrew")), True
    seen = []
    for w.linked in ("/mnt/ext1/homebrew/PPSA99169", "", "/data/homebrew/PPSA99169"):
        w.looks(1, S.PL_OWED_PROOF_S + 1)
        seen.append(w.why())
    ok(seen == [["check"], ["check"], []] and len([x for x in w.sent if x[1].startswith("lane:")]) == 1,
       "child: ...and one that had to move is there once the console runs it from its own folder", (seen, w.sent))
    # ...AND ANOTHER PC BROUGHT A NEWER ONE MEANWHILE, or just another: that one's record is not written over.
    for there, words in (("3.0", "Already the newest on the PS5"), ("1.9", "The PS5 has another copy of it by now")):
        for again in (False, True):
            fresh()
            w = World("folder")
            w.reg, w.mount_says = False, [not_added]
            w.press()
            w.work()
            if again:
                w.start()
            w.looks(3, 61.0)
            w.path(there)
            w.there["ps5"], w.reg = there, True
            w.looks(2, S.PL_OWED_PROOF_S + 1)
            rows = w.queue()
            ok(not w.owed() and not w.notes and (again or (words in rows[0]["msg"] and w.rows_()[-1] == ("mount", "playable", ""))),
               "child: ...another PC's copy (%s) keeps its own record%s" % (there, ", also after a start" if again else ""),
               (w.notes, w.owed(), [r["msg"] for r in rows]))


def t_refused_there():
    """(32, 33) What the install itself says: a data tree that did not go, no room - and a refusal that would stay one."""
    fresh()
    w = World("folder")
    w.mount_says = [{"status": 502, "body": {"ok": False, "message": "The data files could not be sent."}}]
    w.press()
    w.work()
    ok(w.why() == ["again"], "install: (32) its data files could not be sent: tried again", w.why())
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "install: ...and goes the next time", w.there)
    fresh()
    w = World("folder")
    full = {"status": 409, "body": {"ok": False, "error": "no_space", "message": "No drive has that much free."}}
    w.mount_says = [full]
    d = w.press()
    w.work()
    step = [s for s in w.srv.queue.tasks[d["job_id"]]["phb"]["steps"] if s.get("k") == "deliver"][0]
    ok(w.why() == ["again"] and step.get("why") == "no-room" and "No drive has that much free. It is tried again by itself."
       == w.queue()[0]["msg"], "install: (33) no room there: it waits for some, and says so", repr((w.why(), step, w.queue()[0]["msg"])))
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "install: ...and goes when there is", w.there)
    fresh()
    w = World("folder")
    w.mount_says = [{"status": 409, "body": {"ok": False, "message": "It has to go in another folder."}}]
    w.press()
    w.work()
    w.looks(4)
    ok(not w.owed() and w.rows_() == [("fetch", "error", "")] and w.there["ps5"] == "1.0",
       "install: a refusal of this PC's own is final: pressing again would be told the same", (w.why(), w.rows_()))


def t_final():
    """What ends an entry without anything being put there, and what never does."""
    A = P.owed_after
    final = [("skipped", c) for c in ("console-newer", "slot-other-project", "slot-unproven", "not-held", "pldmgr-not-newer",
                                      "not-runnable", "")] + [("failed", c) for c in ("older-than-console", "other-root", "refused",
                                                                                    "no-app", "same-app-version", "downgrade")]
    ok(all(A(o, c) == "final" for o, c in final), "final: pressing again would be told the same",
       [(o, c, A(o, c)) for o, c in final if A(o, c) != "final"])
    rest = [(("skipped", "console-not-answering"), "off"), (("failed", "console-not-answering"), "again"),
            (("failed", "no-answer"), "again"), (("failed", "write-failed"), "again"), (("failed", "no-room"), "again"),
            (("failed", "not-on-this-pc"), "again"), (("failed", "not-a-pack"), "again"), (("failed", "app-running"), "app"),
            (("skipped", "need-shop-update"), "shop"), (("delivered", "", True), "child"), (("delivered", ""), "done"),
            (("staged", ""), "done"), (("current", ""), "done"), (("running", ""), "done")]
    ok(all(A(*a) == b for a, b in rest), "final: ...and these go on, each in its own way", [(a, A(*a), b) for a, b in rest if A(*a) != b])
    fresh()
    w = World(on=False, there="1.0", tag="2.0")
    w.press("get")
    w.work()
    w.path("9.0")
    w.there["ps5"], w.on["ps5"] = "9.0", True
    w.looks(4)
    ok(w.there["ps5"] == "9.0" and not w.owed(), "final: an older copy never goes over a newer one, however long it waited", w.there)


def t_held_packages():
    """(36) Packages: the ones held only because the console was off start again by themselves; one that was handed over
    and gave no verdict never does, and neither does what stands behind it."""
    fresh()
    w = World("pkg")
    q = w.srv.queue
    for i in range(3):
        q.add({"name": "g%d" % i, "title_id": "", "lane": "install", "console": "ps4", "url": "u", "total": 5 - i, "ver": "x"})
    q.add({"name": "tonight", "title_id": "", "lane": "install", "console": "ps4", "url": "u", "ver": "x", "hold": True})
    w.on["ps4"] = False
    w.work()
    ok([(t["state"], t.get("fail_reason")) for t in q.tasks.values()] == [("held", "console_offline")] * 3 + [("held", None)]
       and "starts by itself" in q.tasks["job-1"]["msg"], "held: a console that is off holds them all", repr(list(q.tasks.values()))[:400])
    w.looks(2)
    w.on["ps4"] = True
    w.look()
    early = [t["state"] for t in q.tasks.values()]
    w.looks(3)
    ok(early == ["held"] * 4 and [t["state"] for t in q.tasks.values()] == ["playable"] * 3 + ["held"],
       "held: ...and a minute after it is back they go on, in their order - but not what a person put aside (+ Queue)",
       (early, [t["state"] for t in q.tasks.values()]))
    for label, first in (("no verdict", "dpi_no_verdict"), ("a hand-over that was never finished", "dpi_wedged")):
        fresh()
        w = World("pkg")
        q = w.srv.queue
        q.add({"name": "a", "title_id": "", "lane": "install", "console": "ps4", "url": "u"})
        q.add({"name": "b", "title_id": "", "lane": "install", "console": "ps4", "url": "u"})

        def unsure(q_, t):
            q_._set(t, state="held", fail_reason=first, msg="No verdict.", _submitted_at=5)
            q_._pause_pending("ps4", "No verdict.", first)
        w.mount_says = [unsure]
        w.work()
        w.looks(3)
        w.on["ps4"] = False
        w.looks(2)
        w.on["ps4"] = True
        w.looks(6, 3600.0)
        st = [(t["state"], t["fail_reason"]) for t in q.tasks.values()]
        ok(st == [("held", first)] * 2 and len(w.sent) == 1,
           "held: a package that gave no verdict stays held, nor is anything behind it started (%s)" % label, (st, w.sent))
        q.tasks["job-2"]["fail_reason"] = "console_offline"
        w.looks(3)
        n = w.run(lambda: q.release_offline("ps4"))      # (asked at the last moment as well: the look takes a while)
        ok((len(w.sent), n) == (1, 0), "held: ...not even what waits only for the console, behind it", (w.sent, n))
    # STARTED AGAIN BY A PERSON WHILE THE CONSOLE IS OFF: it was handed over once, so it waits for a person again.
    fresh()
    w = World("pkg")
    q = w.srv.queue
    q.add({"name": "a", "title_id": "", "lane": "install", "console": "ps4", "url": "u", "_submitted_at": 5})
    w.on["ps4"] = False
    w.work()
    w.looks(1)
    w.on["ps4"] = True
    w.looks(5)
    ok(q.tasks["job-1"]["state"] == "held" and not w.sent and "Start queue" in q.tasks["job-1"]["msg"],
       "held: one that was handed over before waits for a person", repr(q.tasks["job-1"])[:300])
    n = q.start_held()
    ok(n == 1 and q.tasks["job-1"]["fail_reason"] is None, "held: ...and Start queue still starts it", n)
    # ...ALSO WHEN ANOTHER ROW FINDS OUT THAT THE CONSOLE IS OFF: the rows behind that one are put aside with it.
    fresh()
    w = World("pkg")
    q = w.srv.queue
    q.add({"name": "small", "title_id": "", "lane": "install", "console": "ps4", "url": "u", "total": 1})
    a = q.add({"name": "A", "title_id": "", "lane": "install", "console": "ps4", "url": "u", "total": 9})
    q.tasks[a].update(state="held", fail_reason="dpi_no_verdict", msg="No verdict.", _submitted_at=5.0)
    w.on["ps4"] = False
    q.start_held()
    w.work()
    w.looks(2)
    w.on["ps4"] = True
    w.looks(6, 3600.0)
    ok([t["state"] for t in q.tasks.values()] == ["held"] * 2 and q.tasks[a]["fail_reason"] == "dpi_no_verdict" and not w.sent,
       "held: ...whatever row it stands behind when the console is found to be off", (w.sent, repr(list(q.tasks.values()))[:400]))
    ok(all("Start queue" in t["msg"] and "by itself" not in t["msg"] for t in q.tasks.values()),
       "held: ...and no row beside it says that it starts by itself", [t["msg"] for t in q.tasks.values()])
    w.run(lambda: q.cancel(a))
    w.on["ps4"] = False
    w.look()
    said, w.on["ps4"] = q.tasks["job-1"]["msg"], True
    w.looks(4)
    ok(said == q._OFF_GOES % "PS4" and [x[1] for x in w.sent] == ["lane:install:None"] and q.tasks["job-1"]["state"] == "playable",
       "held: ...until that one is settled: then the other says that it goes by itself, and does", (said, w.sent, q.tasks["job-1"]))
    # ...NOR DOES ONE THAT WAS HELD BEFORE: it was told so, and is not started any more. (What waits for the other console is.)
    for label in ("a Retry of one that was handed over, with the PS4 off", "a press after it, and no verdict"):
        fresh()
        w = World("pkg")
        w.real_lane, w.takes, q = True, lambda: (False, {"error": "No answer yet.", "no_verdict": True}), w.srv.queue
        game(w, "g1")
        game(w, "g2", title_id="CUSA00002")
        game(w, "g5", console="ps5", title_id="PPSA00005")
        x = None
        if "Retry" in label:
            x = game(w, "g3", title_id="CUSA00003", _submitted_at=5.0)
            q.tasks[x]["state"] = "error"
        w.on.update(ps4=False, ps5=False)
        w.work()
        was = [t["msg"] for t in q.tasks.values() if t["state"] == "held"]
        if x:
            w.run(lambda: q.retry(x))
        else:
            w.on["ps4"] = True
            w.look()
            game(w, "g3", title_id="CUSA00003")
        w.work()
        n, w.on["ps4"] = len(w.sent), True
        w.looks(5)
        ok(was == [q._OFF_GOES % n_ for n_ in ("PS4", "PS4", "PS5")] and len(w.sent) == n == (0 if x else 1)
           and [t["msg"] for t in list(q.tasks.values())[:3]] == [q._OFF_ASKS % "PS4"] * 2 + [q._OFF_GOES % "PS5"],
           "held: ...and one that was held before %s says so too" % label, (n, w.sent, [t["msg"] for t in q.tasks.values()]))
    # A THIRD ONE THAT THE CONSOLE HAD NO TIME FOR was not handed over, so the two that waited go when it has.
    for closed in (False, True):
        fresh()
        w = World("pkg")
        game(w, "g1", local_progress=True)
        game(w, "g2", title_id="CUSA00002", local_progress=True)
        w.on["ps4"] = False
        w.work()
        w.looks(1)
        w.on["ps4"], w.installer, w.lands = True, ("ps4",), True
        w.look()
        game(w, "g3", title_id="CUSA00003", local_progress=True)
        w.work()
        third, n = list(w.srv.queue.tasks.values())[-1], len(w.sent)
        w.looks(3, 61.0)
        if closed:
            w.start()
        still, w.installer = len(w.sent), ()
        w.looks(6)
        ok(n == still == 1 and len(w.sent) == 3 and (third["state"], third["fail_reason"], third["msg"]) == (
            "held", "lane_busy", "An install is already running.") and [t["state"] for t in w.srv.queue.tasks.values()]
           == ["playable"] * 2 + ["held"] * (not closed), "held: a third one refused because the console was busy keeps neither of them%s" % (
               ", the app closed in between" if closed else ""), (n, still, w.sent, [(t["state"], t.get("fail_reason"), t["msg"]) for t in w.srv.queue.tasks.values()]))
    # ONE THE CONSOLE SAID NO TO WAS NEVER HANDED OVER, whatever is pressed afterwards.
    fresh()
    w = World("pkg")
    w.real_lane, w.takes = True, lambda: (False, {"error": "There is not enough space.", "queued": False, "rc": "0x80B21104"})
    q = w.srv.queue
    a = q.add({"name": "A", "title_id": "", "lane": "install", "console": "ps4", "url": "u"})
    w.work()
    no, w.on["ps4"] = q.tasks[a]["state"], False
    w.run(lambda: q.retry(a))
    w.work()
    w.looks(1)
    w.on["ps4"], w.real_lane, n = True, False, len(w.sent)
    w.looks(4)
    ok(no == "error" and q.tasks[a]["state"] == "playable" and len(w.sent) == n + 1,
       "held: one the console took nothing of starts by itself like any other", (no, w.sent, q.tasks[a]["msg"]))


def game(w, name="g1", **k):
    """One package of a game in the Queue, as _install puts it there."""
    return w.srv.queue.add(dict({"name": "Some Game", "title_id": "CUSA00001", "kind": "base", "version": "01.00", "pkg_size": 5000,
                                 "lane": "install", "console": "ps4", "url": "http://x/library/" + name, "key": name, "total": 5,
                                 "content_id": "", "relan": True, "ver": "x"}, **k))


def t_held_meanwhile():
    """(36) A package that waited for its console is asked about once more when it is its turn: it goes when nothing has
    changed since its press, and not when somebody else was faster - whoever that was."""
    there, newer = {"CUSA00001": ("01.00", 5000)}, {"CUSA00001": ("03.00", 4000)}
    kept, live, done = "The PS4 has 03.00, newer than this release - it was kept.", (1009, 4, 9, 777), (1036, 9, 9, 1)
    for restarted in (False, True):
        for label, row, before, after, bgft, sends, end, words in (
                ("nobody installed it meanwhile", {}, {}, {}, None, 1, None, ""),
                ("it was installed meanwhile", {}, {}, there, None, 0, "playable", "Some Game is already installed on PS4."),
                ("its title is there, its package is not", {}, {}, {"CUSA00001": ("01.00", 900)}, None, 1, None, ""),
                ("a newer one was put there meanwhile", {"version": "02.00"}, {"CUSA00001": ("01.00", 900)}, newer, None, 0, "error", kept),
                ("the newer one was there at the press", {"version": "02.00"}, newer, newer, None, 1, None, ""),
                ("an update it has by now", {"kind": "update", "version": "01.05"}, there, {"CUSA00001": ("01.07", 5000)}, None, 0,
                 "playable", "Some Game is already at version 01.07."),
                ("an update it has not", {"kind": "update", "version": "01.05"}, there, {"CUSA00001": ("01.02", 5000)}, None, 1, None, ""),
                ("an add-on, which the game's number says nothing about", {"kind": "dlc"}, there, newer, None, 1, None, ""),
                ("asked for over the copy that is there", {"force": True}, there, there, None, 1, None, ""),
                ("...which another one took the place of", {"force": True, "version": "03.00", "pkg_size": 4000}, there, newer, None, 0,
                 "playable", "Some Game is already installed on PS4."),
                ("...or a newer one", {"force": True, "version": "02.00"}, there, newer, None, 0, "error", kept),
                ("...where it had none, and has it by now", {"force": True}, {}, there, None, 0, "playable", "Some Game is already installed on PS4."),
                ("the console is installing it just now", {}, {}, {}, live, 0, "held", "The console is already installing this - 44% done."),
                ("...which no yes of days ago switches off", {"force": True}, there, there, live, 0, "held", "The console is already installing this"),
                ("what it installed before is no reason", {"force": True}, there, there, done, 1, None, ""),
                ("its list cannot be read", {}, {}, None, None, 1, None, "")):
            fresh()
            w = World("pkg")
            w.real_lane, w.takes = True, lambda: (False, {"error": "No.", "queued": False, "rc": "0x1"})
            w.games = dict(before)
            game(w, **row)
            w.on["ps4"] = False
            w.work()
            w.looks(2)
            if restarted:
                w.start()
            w.games, w.list_ok, w.bgft = dict(after or {}), after is not None, bgft
            w.on["ps4"] = True
            w.looks(4)
            t = list(w.srv.queue.tasks.values())[0]
            ok(len(w.sent) == sends and (end is None or (t["state"] == end and t["msg"].startswith(words))),
               "meanwhile: %s%s - %s" % (label, ", the app closed in between" if restarted else "", "it goes, once" if sends else
                                         "nothing is sent, and its row says why"), (w.sent, t["state"], t.get("fail_reason"), t["msg"]))
    # PRESSED AGAIN: the newest press wins, and one package goes once - whether that one is done, waits, or was asked for
    # over the copy that is there.
    for label, force, on in (("while it was off", False, False), ("while it was off, over the copy that is there", True, False),
                             ("when it was back", False, True), ("when it was back, over the copy that is there", True, True)):
        fresh()
        w = World("pkg")
        w.games = dict(there) if force else {}
        game(w, force=force)
        w.on["ps4"] = False
        w.work()
        w.looks(1)
        w.on["ps4"] = on
        b = game(w, force=force)
        w.work()
        w.on["ps4"], w.real_lane, w.takes = True, True, lambda: (False, {"error": "No.", "queued": False, "rc": "0x1"})
        w.looks(5)
        ok(len(w.sent) == 1 and w.srv.queue.order == [b], "meanwhile: pressed again %s - one package goes once, and one row says so" % label,
           (w.sent, [(t["id"], t["state"], t["msg"]) for t in w.srv.queue.tasks.values()]))
    fresh()
    w = World("pkg")
    game(w)
    game(w, "g2", title_id="CUSA00002")
    w.on["ps4"] = False
    w.work()
    w.run(lambda: w.srv.queue.start_held())              # (a person's word: nothing is asked again)
    w.on["ps4"], w.games = True, dict(there)
    w.real_lane, w.takes = True, lambda: (False, {"error": "No.", "queued": False, "rc": "0x1"})
    w.work()
    ok(len(w.sent) == 2, "meanwhile: Start queue starts what stands there, as it always did", w.sent)
    # A RELEASE IN PARTS: the title counts as installed once its first one is on.
    for label, first, games, sends in (("nothing of it is there", True, {}, 2), ("somebody else installed it whole", True, there, 0),
                                       ("its first part went before the console went off", False, there, 1)):
        fresh()
        w = World("pkg")
        if first:
            game(w, "p1", part_of="p1", part_next=False)
        game(w, "p2", part_of="p1", part_next=True)
        w.on["ps4"] = False
        w.work()
        w.start()
        w.on["ps4"], w.games = True, dict(games)
        w.real_lane, w.takes = True, lambda: (False, {"error": "No.", "queued": False, "rc": "0x1"})
        w.looks(5)
        ok(len(w.sent) == sends and all(t["state"] == ("error" if sends else "playable") for t in w.srv.queue.tasks.values()),
           "meanwhile: a release in parts - %s" % label, (w.sent, [(t["state"], t["msg"]) for t in w.srv.queue.tasks.values()]))
    # ...AND WHAT THE REAL PRESS GIVES SUCH A ROW.
    fresh()
    w = World("pkg")
    for n_ in ("a.pkg", "b.pkg"):
        w.srv.library.file_registry[n_], w.srv.library.file_sizes[n_] = D._elf(n_), 300
    w.srv.library.games = [{"base": [{"install_key": "a.pkg", "parts": [{"install_key": "a.pkg", "part": 1}, {"install_key": "b.pkg", "part": 2}]}]}]
    h = S._DetachedHandler(w.srv)
    w.install = lambda body: REAL_INSTALL(h, body)
    w.run(lambda: h._install({"install_key": "a.pkg", "title_id": "CUSA00009", "kind": "base", "size": 7, "name": "G", "version": "01.02",
                              "console": "ps4", "mode": "now", "reinstall": 1}))
    ok([tuple(t.get(k) for k in ("version", "reinstall", "part_of", "part_next", "force")) for t in w.srv.queue.tasks.values()]
       == [("01.02", True, "a.pkg", False, False), ("01.02", True, "a.pkg", True, False)],
       "meanwhile: (a press leaves in the row what that is judged by)", repr(list(w.srv.queue.tasks.values()))[:500])
    # A PACKAGE OF PAYLOADS & HOMEBREWS, whose console went off between its download and its turn.
    for label, had, now, ver, noted, sends in (
            ("nothing changed", "1.0", "1.0", "", True, 1), ("another PC brought the same release", "1.0", "2.0", "", True, 0),
            ("...a newer one", "1.0", "3.0", "", True, 0), ("another build under the same number is no reason", "1.0", "1.5", "", True, 1),
            ("it had none, and has it whole", "", "2.0", "", False, 0), ("its own number is the package's now", "1.0", "2.0", "02.00", False, 0)):
        fresh()
        w = World("pkg", there=had)
        w.pkg_ver = "02.00" if ver else ""
        real = w.install
        w.install = lambda body, w=w, real=real: (setattr(w, "install", real), w.on.update(ps4=False), real(body))[2]
        w.press("update" if had else "get")
        w.work()
        w.looks(2)
        w.there["ps4"], w.noted, w.app_ver = now, noted, ver or w.app_ver
        w.real_lane, w.takes, w.on["ps4"] = True, lambda: (False, {"error": "No.", "queued": False, "rc": "0x1"}), True
        n = len(w.sent)
        w.looks(4)
        rows = [(r["lane"], r["state"], (r.get("phb") or {}).get("outcome"), r["msg"]) for r in w.queue()]
        ok(len(w.sent) - n == sends and (sends or (not w.owed() and rows[0][1:] == ("playable", "current", "Already the newest on the PS4.")
                                                   and not [x for x in w.queue()[0]["phb"]["steps"] if x["state"] in ("queued", "todo")])),
           "meanwhile: a homebrew package - %s" % label, (w.sent[n:], w.why(), rows))
    # ...WHOSE RELEASE NOBODY CAN NAME, the user's own build: by the package itself, as a game - unless both sides name the bytes.
    for label, had, now, noted, closed, sends in (
            ("(one that has a name is not found by its size)", "", "0.9", False, False, 1), ("nothing changed", "", "", False, False, 1), ("it was put there another way", "", "1.0", False, False, 0),
            ("it was put there another way, the app closed in between", "", "1.0", False, True, 0),
            ("another PC brought the same", "", "1.0", True, False, 0), ("another PC brought another build of it", "", "0.9", True, False, 1),
            ("it says nothing about its homebrews just then", "", "1.0", None, False, 0),
            ("it was asked for over the copy that is there", "1.0", "1.0", False, False, 1)):
        fresh()
        w = World("pkg", here="1.0", there=had)
        w.item = lambda real=w.item: dict(real(), version="", version_from="", repo="")
        w.real_lane, w.noted = True, False
        w.act("install", force=1 if had else 0, **{"from": "tile"})
        w.srv.queue.tasks["job-1"].update(kind="base", pkg_size=900, taken_tag="1.0" if "has a name" in label else "")
        w.on["ps4"] = False                              # (between the press and its turn)
        w.work()
        w.looks(2)
        w.start() if closed else None
        w.there["ps4"], w.noted, w.on["ps4"], w.takes = now, noted, True, lambda: REFUSED
        t = w.srv.queue.tasks["job-1"]
        if noted is None:
            for _ in range(9):
                w.look() if t["state"] == "held" else None
            w.answer = lambda fid: None
            w.work()
        w.looks(4)
        ok(len(w.sent) == sends and (sends or t["state"] == "playable"),
           "meanwhile: a homebrew package without a release's name - %s" % label, (w.sent, t["state"], t["msg"]))


REFUSED = (False, {"error": "No.", "queued": False, "rc": "0x1"})


def t_held_yes():
    """(36) What was asked for over the copy that is there goes over it, also days later - as long as that is what is there."""
    # A PACKAGE OF PAYLOADS & HOMEBREWS: "Send again", and an older one after a yes. (Both releases carry the same app number.)
    for label, had, body, off, then, sends in (
            ("Send again", "2.0", {"force": 1}, False, {}, 1),
            ("an older one over a newer one, with a yes", "3.0", {"force": 1, "downgrade": 1}, False, {}, 1),
            ("...pressed while it was off", "3.0", {"force": 1, "downgrade": 1}, True, {}, 1),
            ("...and another PC put a newer one there", "2.0", {"force": 1}, False, {"3.0": 1}, 0),
            ("...and another PC put this one there", "3.0", {"force": 1, "downgrade": 1}, False, {"2.0": 1}, 0),
            ("...and the app has another number by now", "2.0", {"force": 1}, False, {"app": "03.00"}, 0)):
        for restarted in (False, True):
            fresh()
            w = World("pkg", there=had)
            w.pkg_ver, w.lands, h = "01.00", True, S._DetachedHandler(w.srv)
            w.run = lambda fn, run=w.run, w=w: run(lambda: (stub(P, "known_versions", lambda root=None: {w.sha("2.0"): {"version": "2.0"}}), fn())[1])
            w.path("2.0"), w.path("3.0")
            w.here = "2.0"
            w.install = lambda b, h=h: REAL_INSTALL(h, b)
            w.run(lambda: h._pl_cst(w.srv.fleet.bridge("ps4")))      # (the window shows that console, as it was)
            w.on["ps4"] = not off
            w.act("install", **dict(body, **{"from": "tile"}))
            w.on["ps4"] = False
            w.work()
            w.looks(2)
            if restarted:
                w.start()
            w.there["ps4"] = next((v for v in then if v != "app"), had)
            w.app_ver = then.get("app") or w.app_ver
            w.on["ps4"] = True
            w.looks(6)
            t = list(w.srv.queue.tasks.values())[0]
            kept = "The PS4 has 03.00, newer than this release - it was kept."      # (which bytes it has is not known after a start)
            ok(len(w.sent) == sends and t["msg"] == ("Ready to play" if sends else kept if then.get("app") and restarted else
                                                     "Already the newest on the PS4."),
               "yes: %s%s - %s" % (label, ", the app closed in between" if restarted else "", "it goes, once" if sends else "nothing is sent"),
               (w.sent, t["state"], t["msg"], t.get("_had"), t.get("_over")))
    # THIS PC HAS NOT READ THAT CONSOLE'S LIST SINCE IT WAS STARTED: Reinstall of a game that has its patch.
    patched = {"CUSA00001": ("01.05", 5000)}
    for label, row, sends, state in (("Reinstall", {"force": True}, 1, "error"), ("a plain Install", {"pkg_size": 90000}, 0, "error"),
                                     ("a plain Install of what is there", {}, 0, "playable")):
        fresh()
        w = World("pkg")
        w.games, w.read_before, w.real_lane, w.takes = dict(patched), False, True, lambda: REFUSED
        w.on["ps4"] = False
        game(w, **row)
        w.work()
        w.looks(2)
        w.on["ps4"] = True
        w.looks(4)
        t = w.srv.queue.tasks["job-1"]
        ok((len(w.sent), t["state"]) == (sends, state), "yes: its list was never read - %s of a patched game %s" % (
            label, "goes" if sends else "does not go over what nobody was asked about"), (w.sent, t["state"], t["msg"]))
    # ...AND A RETRY IS A PERSON'S WORD, whatever the row ended with.
    w.srv.queue.tasks["job-1"].update(state="error", msg="The PS4 has 01.05, newer than this release - it was kept.")
    w.run(lambda: w.srv.queue.retry("job-1"))
    w.work()
    ok(len(w.sent) == 1, "yes: a Retry asks nothing again", (w.sent, w.srv.queue.tasks["job-1"]["msg"]))
    # AN ADD-ON: the game's number says nothing about it, its content id does.
    for label, force, sends in (("asked for again", True, 1), ("that is there by now", False, 0)):
        fresh()
        w = World("pkg")
        w.games, w.addons, w.real_lane, w.takes = {"CUSA00001": ("01.00", 5000)}, ["ADDON"] if force else [], True, lambda: REFUSED
        game(w, kind="dlc", content_id="ADDON", force=force)
        w.on["ps4"] = False
        w.work()
        w.looks(1)
        w.on["ps4"], w.games, w.addons = True, {"CUSA00001": ("01.02", 5000)}, ["ADDON"]
        w.looks(4)
        ok(len(w.sent) == sends, "yes: an add-on %s, and its game was updated meanwhile" % label, (w.sent, w.srv.queue.tasks["job-1"]["msg"]))


def t_held_twice():
    """(36) One package, pressed while its console was off and once more when it is back: it goes once, and whoever waits for
    the older row hears of the newer one."""
    for how in ("nothing", "Clear finished", "its X", "the app is closed"):
        fresh()
        w = World("pkg")
        w.games, w.lands = {"CUSA00001": ("01.00", 5000)}, True
        game(w, force=True, local_progress=True)
        w.on["ps4"] = False
        w.work()
        w.looks(1)
        w.on["ps4"] = True
        b = game(w, force=True, local_progress=True)
        w.work()
        rows, w.recv = [(t["id"], t["state"]) for t in w.srv.queue.tasks.values()], 1
        w.looks(3, 3600.0)                               # (the console is at something else for hours)
        w.run(lambda: {"Clear finished": w.srv.queue.clear_done, "its X": lambda: w.srv.queue.dismiss(b),
                       "the app is closed": w.start}.get(how, lambda: 0)())
        w.recv = 0
        w.looks(5)
        ok(len(w.sent) == 1 and rows == [(b, "playable")] and not (disk() or {}).get("held"),
           "twice: the newest press went, then %s - nothing goes a second time" % how, (w.sent, rows, disk()))
    # WHAT THE CONSOLE DID NOT TAKE WAS NO HAND-OVER: the older one goes on waiting, and goes.
    for label, says, sent in (("the console refused it", lambda: REFUSED, 2),
                              ("it was stopped before the console was asked", lambda: (False, {"canceled": True}), 2),
                              ("the console was at another one", lambda: NO_TIME, 2),
                              ("that one is on its way there already", lambda: (False, {"error": "It was handed over a moment ago.", "busy": True}), 1),
                              ("nobody knows what became of it", lambda: (False, {"error": "No answer yet.", "no_verdict": True}), 1),
                              ("it broke off half way", lambda: {}["x"], 1)):
        fresh()
        w = World("pkg")
        a = game(w, local_progress=True)
        w.on["ps4"] = False
        w.work()
        w.looks(1)
        w.on["ps4"], w.real_lane, w.takes = True, True, says
        b = game(w, local_progress=True)
        w.work()
        held = [(h["task"]["key"], h.get("asks")) for h in disk()["held"]]
        w.lands = True
        w.looks(5)
        t, busy = w.srv.queue.tasks.get(a) or {}, "already" in label
        # (Refused because the console was at another one, the newer press waits for Start queue - until the older one brings it.)
        ok(list(w.srv.queue.tasks) == ([a] if "another" in label else [b] if not t else [a, b]), "twice: %s - one row says so" % label,
           [(x["id"], x["state"], x.get("fail_reason")) for x in w.srv.queue.tasks.values()])
        ok(held == ([("g1", None)] if sent == 2 else [("g1", True)] if busy else []) and len(w.sent) == sent
           and t.get("state") == ("playable" if sent == 2 else "held" if busy else None),
           "twice: %s - the older one %s" % (label, "goes" if sent == 2 else "waits beside it for a person" if busy else "does not go as well"),
           (held, w.sent, t.get("state"), t.get("msg"), [(x["id"], x["state"]) for x in w.srv.queue.tasks.values()]))
    # CLOSED WHILE THE CONSOLE IS ASKED TO TAKE THE NEWER ONE: the older one is not in the file any more.
    fresh()
    w = World("pkg")
    game(w)
    w.on["ps4"] = False
    w.work()
    w.looks(1)
    file_ = []

    def takes():
        file_.append(disk()["held"])
        raise Closed()
    w.on["ps4"], w.real_lane, w.takes = True, True, takes
    game(w)
    w.work()
    w.start()
    w.looks(5)
    ok(file_ == [[]] and len(w.sent) == 1 and not w.queue(), "twice: closed while the console was asked - neither of them goes again",
       (file_, w.sent, w.queue()))
    # THE OLDER ROW IS THE INSTALL OF AN UPDATE: its download row and what it owes go on with the newer one.
    for label, at_turn, takes, sent, there in (
            ("the newer press installs it", False, None, 1, "2.0"), ("the newer press is there before the older one's turn", True, None, 1, "2.0"),
            ("the console refuses the newer press", False, REFUSED, 2, "2.0"),
            ("the console refuses the newer press, and the app is closed", False, REFUSED, 2, "2.0"),
            ("it is busy with another one, the newer press is taken away and the app is closed", False, NO_TIME, 2, "2.0"),
            ("the console refuses it at the older one's turn", True, REFUSED, 1, "1.0")):
        fresh()
        w = World("pkg", there="1.0")
        w.lands, real = True, w.install
        w.install = lambda body, w=w, real=real: (setattr(w, "install", real), w.on.update(ps4=False), real(body))[2]
        w.press("update")
        w.work()
        w.looks(2)
        w.on["ps4"] = True
        w.look()
        if at_turn:
            w.look(61)                                   # (it has its turn, and the Queue has not got to it)
        if takes:
            w.lands, w.real_lane, w.takes = False, True, lambda takes=takes: takes
        d = w.act("install", force=1, **{"from": "tile"})
        w.work()
        w.lands = True
        if "taken away" in label:
            w.run(lambda: w.srv.queue.cancel(d["ids"][0]))
        if "closed" in label:
            w.start()
        w.looks(6)
        row = w.queue()[0]
        steps = [(x["k"], x["state"]) for x in row["phb"]["steps"] if x["k"] != "download"]
        ok(len(w.sent) == sent and w.there["ps4"] == there and not w.owed() and (
            (row["msg"], steps) == ("ShadowMountPlus is on the PS4.", [("install", "done"), ("note", "done")]) if there == "2.0" else
            (row["msg"], steps) == ("ShadowMountPlus did not get onto the PS4. No.", [("install", "error"), ("note", "skipped")])),
           "twice: an Update's install - %s, and its row says what became of it" % label, (d, w.sent, w.there, w.why(), row["msg"], steps))
    # ANOTHER RELEASE IS HERE BY THE TIME THE OLDER PRESS HAS ITS TURN: its file is what goes, with its own size, and is written down.
    for label, first, off, closed in (("a Send again that was held, then Update", "tile", True, False), ("Update twice", "update", True, False),
                                      ("Update twice, the app closed in between", "update", True, True),
                                      ("a Send again that stood behind another install, then Update", "tile", False, False)):
        fresh()
        w = World("pkg", tag="1.5", here="1.5", there="1.0")
        w.files["2.0"], w.lands = D._elf("owed-pkg-longer.pkg", b"v2.0" * 400), True
        w.item = lambda w=w, real=w.item: dict(real(), size=os.path.getsize(w.path(w.here)))
        w.install = lambda b, w=w: REAL_INSTALL(S._DetachedHandler(w.srv), b)
        off and setattr(w, "install", lambda b, w=w, real=w.install: (setattr(w, "install", real), w.on.update(ps4=False), real(b))[2])
        w.act("install", force=1, **{"from": "tile"}) if first == "tile" else w.press("update")
        if off:
            w.work()
            w.looks(2)
        w.release = "2.0"
        job = w.press("update")["job_id"]
        w.run(lambda: w.srv.queue._run_fetch(w.srv.queue.tasks[job]))
        waits = w.why()
        if closed:
            w.start()
        w.on["ps4"] = True
        w.work()
        w.looks(6)
        ok(w.told == [("ShadowMountPlus", os.path.getsize(w.path("2.0")))] and w.took == [("2.0", w.sha("2.0"))] and not w.owed()
           and waits == ["console-off" if off else "busy"] and all(r["state"] == "playable" for r in w.queue())
           and w.srv.queue._seq == (3 if first == "update" and not closed else 2),       # (and no row is made beside the one that brings it)
           "twice: %s - the newer file goes, once, as what it is" % label, (w.told, w.took, waits, w.why(), [(r["state"], r["msg"]) for r in w.queue()]))
    fresh()                                              # (a row that brings another PC's file under that name is that file's)
    w = World("pkg", here="2.0", there="1.0")
    w.real_lane, w.takes = True, lambda: REFUSED
    game(w, P.SERVE_PREFIX + w.pid, title_id=w.pid, pkg_size=777, taken_tag="1.5", relan=False, progress_url="http://10.250.0.9/x")
    w.work()
    ok(w.told == [("Some Game", 777)] and w.srv.queue.tasks["job-1"]["taken_tag"] == "1.5", "twice: ...but not where it is another PC's file that goes", w.told)
    # ...AND WHAT IS OWED WITHOUT A ROW OF ITS OWN is not taken for handed over by a press that was refused.
    fresh()
    w = World("pkg", there="1.0")
    w.on["ps4"] = False
    w.press()
    w.work()
    w.on["ps4"], w.real_lane, w.takes, w.t = True, True, lambda: REFUSED, w.t + 10
    w.act("install", force=1, **{"from": "tile"})
    w.work()
    w.lands = True
    w.start()
    why = w.why()
    w.looks(5)
    ok(why == ["console-off"] and len(w.sent) == 2 and w.there["ps4"] == "2.0" and not w.owed(),
       "twice: a press that was refused is no hand-over of what is owed", (why, w.sent, w.there, w.why()))
    # ...AND WITH ONE THAT IS OVER ALREADY, because the console had it.
    fresh()
    w = World("pkg", there="1.0")
    w.lands, real = True, w.install
    w.install = lambda body, w=w, real=real: (setattr(w, "install", real), w.on.update(ps4=False), real(body))[2]
    w.press("update")
    w.work()
    b = game(w, w.pid, title_id=w.pid, url="http://x/" + w.pid, key=w.srv.queue.tasks["job-2"].get("key") or w.pid)
    w.srv.queue.tasks[b].update(state="playable", msg="Already the newest on the PS4.")
    w.on["ps4"] = True
    w.looks(5)
    row = w.queue()[0]
    ok(not w.sent and not w.owed() and row["msg"] == "Already the newest on the PS4." and w.srv.queue.order == ["job-1", b],
       "twice: an Update's install - the newer press was over already", (w.sent, w.why(), row["msg"], w.srv.queue.order))


class Lane(object):
    """That console's installer as its shop answers for it, behind our own bridge (Ps5Bridge.install_spawn): one package at a time.
    `names`: a PS4, which says yes as soon as it pulls it and then names it; else a PS5 whose installer does not answer."""

    def __init__(self, w, names):
        self.w, self.names, self.at, self.took, self.lands, self.cut = w, names, "", [], False, False
        self.fit()

    def fit(self):
        b = self.w.srv.fleet.bridges["ps4"]
        b._shop, b._pkg_query, b.spawn_cleanup = self.shop, lambda pkg: "", lambda: None
        b.spawn_status, b._lane_has = lambda: S.Ps5Bridge.spawn_status(b), lambda url: S.Ps5Bridge._lane_has(b, url)
        b.install = lambda url, name, **k: S.Ps5Bridge.install_spawn(b, url, name, **k)

    def shop(self, path, timeout=0, data=None):
        if path.startswith("/api/engine/spawn-status"):
            return {"busy": bool(self.at), "has_result": False, "busy_for": 40}
        if path.startswith("/api/engine/install-spawn"):
            if self.at:
                raise S.ShopHTTPError(409, {"error": "An install is already running"}, "", path)
            self.at = path.split("uri=")[1].split("&")[0]
            self.took.append(self.at)
            if self.cut:
                raise IOError("timed out")
            return {"ok": True}
        if not path.startswith("/api/engine/spawn-result"):
            return {}
        self.w.t += 2
        if not self.at or not (self.names or self.lands):
            raise S.ShopHTTPError(404, {}, "", path)
        at, self.at = self.at, "" if self.lands else self.at
        return {"ok": True, "rc": "0x00000000", "uri": at}


def t_no_time():
    """(36) THE CONSOLE'S INSTALLER IS AT ANOTHER ONE, and takes nothing: an install from another PC or from its own page, one whose
    row was cancelled here. A press of Payloads & Homebrews waits until it is free, and goes, once."""
    # WHAT OUR BRIDGE SAYS OF IT, and of what is no such thing.
    def spawn(busy, says, at="http://10.250.0.9:8710/library/a.pkg"):
        b, asked = S.Ps5Bridge(dict(D.CFG["consoles"][1]), D.CFG), []

        def shop(path, timeout=0, data=None):
            if path.startswith("/api/engine/spawn-status"):
                return {"busy": busy, "has_result": False, "busy_for": 40}
            asked.append(path.split("?")[0])
            if path.endswith("/spawn-result") and not isinstance(at, Exception):
                return {"ok": True, "rc": "0x00000000", "state": "downloading", "uri": at}
            raise at if path.endswith("/spawn-result") else says
        b._shop, b.kind_label, b.is_ps4 = shop, lambda: "PS4", lambda: True
        if says is None:
            b._inflight = {"http://x/a.pkg": time.time()}
        stub(D.time, "sleep", lambda s: None)
        try:
            okd, res = b.install_spawn("http://x/a.pkg", "A")
        finally:
            D.unstub()
        return okd, bool(res.get("busy")), bool(res.get("lane_busy")), asked
    had, ask, which = S.ShopHTTPError(409, {"error": "An install is already running on this PS4"}, "", "u"), "/api/engine/install-spawn", "/api/engine/spawn-result"
    no = [spawn(True, IOError("x")), spawn(False, had), spawn(False, S.ShopHTTPError(500, {}, "", "u")), spawn(False, None)]
    ok(no == [(False, True, True, [which]), (False, True, True, [ask, which]), (False, True, False, [ask]), (False, True, False, [])],
       "no time: what it was asked for while it is at another one it did not take - and nothing else is said so", no)
    no = [spawn(*a) for at in ("http://x/a.pkg", IOError("x")) for a in ((True, IOError("x"), at), (False, had, at))]
    ok(no == [(False, True, False, [which]), (False, True, False, [ask, which])] * 2,
       "no time: ...nor of this very package, or where it cannot be asked which one that is", no)
    # IT IS AT THIS VERY ONE: the row that handed it over is over here, or the app was closed, and the same is pressed once more. A PS4
    # names what it is at; a PS5 is at one that has not answered, and names none.
    started = S._PROCESS_STARTED_AT
    for names in (True, False):
        for first, then in (("update", "update"), ("tile", "tile"), ("update", "tile")):
            for end in ("X", "an error", "no answer to the question itself", "the app closed"):
                fresh()
                S._LANE_LAST.clear()
                w = World("pkg", here="2.0", there="1.0" if first == "update" else "")
                w.real_lane, lane = True, Lane(w, names)
                lane.cut = end.startswith("no answer")

                def go(how):
                    w.press("update") if how == "update" else w.act("install", force=int(first == "update"), **{"from": "tile"})
                    w.work()
                    return [t for t in w.srv.queue.tasks.values() if t["lane"] == "install"][-1]
                t = go(first)
                if end == "the app closed":
                    S._LANE_LAST.clear()
                    w.start()
                    S._PROCESS_STARTED_AT = w.t
                    lane.fit()
                else:
                    w.run(lambda: w.srv.queue.cancel(t["id"]) if end == "X" else None)
                    t.update(state="canceled" if end == "X" else "error", fail_reason=None)
                    w.run(lambda: S.pl_owed_row_over(w.srv, t))
                t = go(then)
                n, was = len(lane.took), (t["state"], t["fail_reason"])
                w.looks(3)
                lane.at, w.there["ps4"], w.noted, w.lands = "", "2.0", False, True
                w.looks(6, 601.0)
                ok((n, len(lane.took)) == (1, 1) and was == ("held", "console_busy"),
                   "no time: what its installer is at already is not handed over a second time (%s, %s, %s, %s)" % (
                       "a PS4" if names else "a PS5", first, end, then), (n, lane.took, was, w.why(), t["msg"]))
        # (control) ANOTHER ONE: it goes when that is done, whatever was handed over before.
        fresh()
        S._LANE_LAST.clear()
        S._PROCESS_STARTED_AT = started - 3600
        w, was = World("pkg", here="2.0", there="1.0"), []
        w.lands, lane = True, Lane(w, names)
        S._LANE_LAST["10.250.0.4"] = ("BGEN00070", w.t - 700)      # (never answered about, and longer ago than it goes on with one)
        for _ in range(2):                               # (then one it has just answered about)
            lane.at, lane.lands = "http://10.250.0.9:8710/library/BGEN00070", False
            w.act("install", force=1, **{"from": "tile"})
            w.work()
            was.append(list(w.srv.queue.tasks.values())[-1]["fail_reason"])
            w.looks(2)
            lane.at, lane.lands = "", True
            w.looks(4)
            was.append(len(lane.took))
        ok(was == ["lane_busy", 1, "lane_busy", 2], "no time: ...and one it was not at goes, once (%s)" % ("a PS4" if names else "a PS5"), (was, lane.took))
    S._PROCESS_STARTED_AT = started
    S._LANE_LAST.clear()
    # AN UPDATE, AND A TILE'S SEND AGAIN, with and without a start of the app - and where another PC's was the same.
    said = S.SENTENCE_EN["q_owed_busy"].replace("{console}", "PS4")
    for first in ("update", "tile"):
        for says in (NO_TIME, BUSY_200):
            for closed, other in ((False, ""), (True, ""), (False, "2.0")):
                fresh()
                w = World("pkg", here="1.0" if first == "update" else "2.0", there="1.0")
                w.real_lane, w.takes = True, lambda says=says: says
                w.press("update") if first == "update" else w.act("install", force=1, **{"from": "tile"})
                w.work()
                w.installer, rows, asked = ("ps4",), [(r["lane"], r["state"], r["msg"]) for r in w.queue()], len(w.sent)
                w.start() if closed else None
                seq, n, looks = w.srv.queue._seq, [], 20
                for _ in range(looks):                       # (ten minutes)
                    w.look()
                    n += w.probes
                    w.work()
                made, w.installer, still = w.srv.queue._seq - seq, (), [r["msg"] for r in w.queue()]
                w.there["ps4"] = other or w.there["ps4"]
                w.lands = True
                w.looks(6)
                ok(rows == [("fetch" if first == "update" else "install", "held", said)] and not made and n.count("installer") <= looks // 2,
                   "no time: %s - it says what it waits for, makes no new row, and asks once a minute at most" % first, (rows, made, n.count("installer")))
                ok(still == [said], "no time: ...and says it for as long as it waits for that%s (%s)" % (", also after a start of the app" if closed else "", first), still)
                ok(len(w.sent) - asked == (0 if other else 1) and w.there["ps4"] == "2.0" and not w.owed()
                   and all(r["state"] == "playable" for r in w.queue()), "no time: ...and goes when the console has (%s%s) - %s" % (
                       first, ", the app closed in between" if closed else "", "nothing, where it was the same" if other else "once"),
                   (asked, w.sent, w.there, w.why(), [(r["state"], r["msg"]) for r in w.queue()]))
    # A SEND AGAIN OF THE RELEASE IT HAS GOES OVER THAT ONE, as it was asked for.
    fresh()
    w = World("pkg", here="2.0", there="2.0")
    w.installer, w.lands = ("ps4",), True
    w.act("install", force=1, **{"from": "tile"})
    w.work()
    w.installer = ()
    w.looks(4)
    ok(len(w.sent) == 2 and [t["msg"] for t in w.srv.queue.tasks.values()] == ["Ready to play"], "no time: a Send again of what is there goes over it, once",
       (w.sent, [t["msg"] for t in w.srv.queue.tasks.values()]))
    # BESIDE A PACKAGE IT NEVER CONFIRMED IT WAITS FOR A PERSON LIKE ANY OTHER, and does not say that it goes.
    fresh()
    w = World("pkg", here="2.0", there="1.0")
    w.real_lane, w.takes = True, lambda: (False, {"error": "No answer yet.", "no_verdict": True})
    a = game(w)
    w.work()
    w.installer, w.lands = ("ps4",), True
    w.act("install", force=1, **{"from": "tile"})
    w.work()
    w.installer, t, n = (), list(w.srv.queue.tasks.values())[-1], len(w.sent)
    w.looks(4)
    beside = (len(w.sent), t["state"], t["msg"], t.get("say") or "")
    w.run(lambda: w.srv.queue.cancel(a))
    w.looks(4)
    ok(beside == (n, "held", "An install is already running.", "") and len(w.sent) == n + 1 and t["state"] == "playable",
       "no time: beside an unconfirmed package it waits for a person, and goes when that one is settled", (n, beside, w.sent, t["state"]))
    # ...THE UNCONFIRMED ONE SECOND: what waits says what it was told, also after a start of the app - not that a console that is on
    # cannot be reached.
    fresh()
    w = World("pkg", here="2.0", there="1.0")
    w.real_lane, w.installer, w.takes = True, ("ps4",), lambda: (False, {"error": "No answer yet.", "no_verdict": True})
    w.act("install", force=1, **{"from": "tile"})
    w.work()
    w.installer, says = (), [w.srv.queue.tasks["job-1"]["msg"]]
    game(w)
    w.work()
    n, told = len(w.sent), "An install is already running."
    for closed in (False, True):
        w.start() if closed else None
        says.append(w.srv.queue.tasks["job-1"]["msg"])
        w.looks(3)
        says.append(w.srv.queue.tasks["job-1"]["msg"])
    ok(says == [said] + [told] * 4 and len(w.sent) == n, "no time: ...also where that one came second, and it says what it was told", says)
    # WHAT IT HAD SAID YES TO BEFORE IT STILL HAS: a Send again it took nothing of is no word about that.
    fresh()
    w = World("pkg", there="1.0")
    w.real_lane, w.takes = True, lambda: (True, {})
    w.press("update")
    w.work()
    w.start()
    w.installer, w.noted, w.there["ps4"] = ("ps4",), False, "2.0"          # (it is there; another PC's is under way)
    w.act("install", force=1, **{"from": "tile"})
    w.work()
    marks, n = [e.get("handed") for e in w.owed()], len(w.sent)
    w.run(lambda: w.srv.queue.cancel("job-1"))
    w.installer, w.job, w.real_lane = (), {"title_id": w.pid, "state": "installed"}, False
    w.looks(4)
    ok(marks == ["taken"] and len(w.sent) == n and not w.owed(), "no time: ...and what it had taken before is not sent again when that press is taken back",
       (marks, w.sent[n:], w.why()))
    # ONE PRESS FOR TWO CONSOLES, AND ONE OF THEM HAS NO TIME: its row says both, and no longer than that one waits.
    fresh()
    w = World("pkg", there="1.0")
    c = dict(D.CFG["consoles"][1], id="ps4b", name="Bedroom", ip="10.250.0.44", console_id="cid-ps4b")
    w.srv.fleet.consoles = list(w.srv.fleet.consoles) + [c]
    w.srv.fleet.cfg = dict(D.CFG, consoles=[dict(x) for x in w.srv.fleet.consoles])
    w.there["ps4b"], w.on["ps4b"], w.installer, w.lands = "1.0", True, ("ps4b",), True
    w.start()
    w.press("update", console="all")
    w.work()
    two_, one = [(r["state"], r["msg"]) for r in w.queue() if r["lane"] == "fetch"], said.replace("PS4", "Bedroom")
    w.installer = ()
    w.looks(4)
    rows = [r["msg"] for r in w.queue() if r["lane"] == "fetch"]
    ok(two_ == [("held", one), ("playable", "%s. ShadowMountPlus is on the PS4." % one)] or two_ == [("playable", "%s. ShadowMountPlus is on the PS4." % one), ("held", one)],
       "no time: one of two consoles had none - the press says what each does", two_)
    ok(w.there == {"ps4": "2.0", "ps4b": "2.0"} and not w.owed() and len(w.sent) == 3 and not [m for m in rows if "by itself" in m],
       "no time: ...and when that one has it too, no row says that it waits", (w.there, w.why(), w.sent, rows))
    # A GAME SOMEBODY PRESSED IS HIS TO START, as it was.
    fresh()
    w = World("pkg")
    w.installer, w.lands = ("ps4",), True
    game(w, local_progress=True)
    w.work()
    w.installer = ()
    w.looks(6)
    t = w.srv.queue.tasks["job-1"]
    ok(len(w.sent) == 1 and (t["state"], t["fail_reason"], t["msg"]) == ("held", "lane_busy", "An install is already running."),
       "no time: a game waits for Start queue", (w.sent, t["state"], t["msg"]))
    # WHAT THIS APP HAD STARTED ITSELF GOES ON WAITING, the parts of a release behind their first one: the others are not even asked about.
    fresh()
    w = World("pkg")
    w.lands = True
    for i in (1, 2, 3):
        w.srv.queue.tasks[game(w, "g%d" % i, title_id="CUSA0000%d" % i, local_progress=True)]["name"] = "G%d" % i
    w.on["ps4"] = False
    w.work()
    w.looks(1)
    w.on["ps4"] = True
    w.look()
    w.look()
    w.look()
    n, w.installer = [t["state"] for t in w.srv.queue.tasks.values()], ("ps4",)      # (another PC was faster, between the look and their turn)
    w.work()
    mid, held = [(t["state"], t["msg"]) for t in w.srv.queue.tasks.values()], len(disk()["held"])
    w.on["ps4"] = False
    w.look()
    off, w.on["ps4"] = [t["msg"] for t in w.srv.queue.tasks.values()], True
    w.look()
    back = [t["msg"] for t in w.srv.queue.tasks.values()]
    w.start()
    back += [t["msg"] for t in w.srv.queue.tasks.values()]
    w.looks(2)
    w.installer = ()
    w.looks(6)
    ok(n == ["queued"] * 3 and mid == [("held", said)] * 3 and held == 3 and off == [S.Queue._OFF_GOES % "PS4"] * 3 and back == [said] * 6
       and [x[0] for x in w.told] == ["G1", "G1", "G2", "G3"] and [t["state"] for t in w.srv.queue.tasks.values()] == ["playable"] * 3,
       "no time: what this app had started waits on, in its order, and goes", (n, mid, held, off, back, w.told, [t["state"] for t in w.srv.queue.tasks.values()]))
    # ...BUT WHAT AN EARLIER RUN OF THE ROW HAD HANDED OVER MAY BE THE VERY ONE IT IS AT: never again by itself, and the others wait beside it.
    for owed, says in ((False, NO_TIME), (True, NO_TIME), (True, BUSY_200)):
        fresh()
        w = World("pkg", there="1.0")
        w.real_lane, w.takes = True, lambda: (False, {"error": "No answer yet.", "no_verdict": True})
        w.press("update") if owed else game(w)
        w.work()
        t = w.srv.queue.tasks["job-2" if owed else "job-1"]
        t["state"] = t["state"] if owed else "error"         # (no verdict, or a red row: it may be on the console)
        game(w, "g2", title_id="CUSA00002")
        w.on["ps4"] = False
        w.work()
        w.on["ps4"], w.takes = True, lambda says=says: says
        if owed:
            t.update(state="queued", fail_reason=None)       # (Start queue, for this one)
        else:
            ok("by itself" in list(w.srv.queue.tasks.values())[-1]["msg"], "no time: (control) beside a red row a held one goes by itself")
            w.run(lambda: w.srv.queue.retry("job-1"))
        w.work()
        w.lands, n = True, len(w.sent)
        w.looks(6, 3600.0)
        g2 = next(x for x in w.srv.queue.tasks.values() if x.get("key") == "g2")
        ok(len(w.sent) == n == 2 and (t["state"], t["fail_reason"]) == ("held", "console_busy") and w.why() == ["no-verdict"] * owed
           and (g2["state"], g2["msg"]) == ("held", S.Queue._OFF_ASKS % "PS4"),
           "no time: one that was handed over before is not sent again by itself%s, and what waits beside it says so" % (", nor what is owed" if owed else ""),
           (n, w.sent, t["state"], t["fail_reason"], w.why(), g2["state"], g2["msg"]))


def t_held_for_that_one():
    """(36) A package that waits for its console is for THAT console: never for another machine that has its name by now."""
    def other(w, cid):
        real = w.answer
        w.answer = lambda fid: dict(real(fid), console=cid) if real(fid) and fid == "ps4" else real(fid)
        return real
    for owed in (False, True):
        fresh()
        w = World("pkg")
        if owed:
            real = w.install
            w.install = lambda body, w=w, real=real: (w.on.update(ps4=False), real(body))[1]
            w.press()
        else:
            game(w)
            w.on["ps4"] = False
        w.work()
        w.looks(2)
        was = other(w, "another")                        # a second PS4 at its address, or in its place in the settings
        w.on["ps4"] = True
        w.looks(5)
        t = list(w.srv.queue.tasks.values())[-1]
        said = S.SENTENCE_EN["q_held_other"].replace("{console}", "PS4")
        ok(not w.sent and (t["state"], t["fail_reason"], t["msg"], t.get("say")) == ("held", "console_offline", said, "q_held_other")
           and bool(w.owed()) is owed, "that one: another machine under its name gets nothing, and the row says so (%s)" % (
               "owed" if owed else "a game"), (w.sent, t["state"], t["msg"], w.why()))
        # (the settings name that machine by now, and everything is written down once more)
        w.srv.fleet.cfg = dict(D.CFG, consoles=[D.CFG["consoles"][0], dict(D.CFG["consoles"][1], console_id="another")])
        w.run(lambda: S.pl_owed_save(w.srv))
        if not owed:
            ok([h["cid"] for h in disk()["held"]] == ["cid4"], "that one: ...and the file goes on naming the right one", disk()["held"])
            w.start()
            w.looks(4)
            ok(not w.sent and [r["state"] for r in w.queue()] == ["held"], "that one: ...also after a start of the app", (w.sent, w.queue()))
        # THE RIGHT ONE IS SET UP UNDER ANOTHER NAME: the row goes after it.
        c = dict(D.CFG["consoles"][1], id="ps4-1", ip="10.250.0.44", name="Bedroom")
        w.srv.fleet.consoles = list(w.srv.fleet.consoles) + [c]
        w.srv.fleet.cfg = dict(w.srv.fleet.cfg, consoles=w.srv.fleet.cfg["consoles"] + [c])
        w.srv.fleet.bridges["ps4-1"] = type(w.srv.fleet.bridges["ps4"])(c, "PS4")
        w.there["ps4-1"], w.on["ps4-1"] = "1.0" if owed else "", True
        w.answer = lambda fid, w=w, was=was: dict(was(fid), console={"ps4": "another", "ps4-1": "cid4"}.get(fid, "cid5")) if was(fid) else None
        w.looks(5)
        ok([x[0] for x in w.sent] == ["ps4-1"] and not w.owed(), "that one: ...and the right one does, whatever it is called by now (%s)" % (
            "owed" if owed else "a game"), (w.sent, w.why(), [(t["console"], t["state"], t["msg"]) for t in w.srv.queue.tasks.values()]))
    # THE OTHER ONE GETS IT BY A PRESS OF ITS OWN: that is not what the right one waits for.
    for mine, cleared in (("another", True), ("another", False), ("", True)):      # (one that tells no id is the one of that name)
        fresh()
        w = World("pkg")
        game(w, local_progress=True)
        w.on["ps4"] = False
        w.work()
        w.looks(1)
        was, w.on["ps4"], w.lands = other(w, mine), True, True
        if mine:
            w.looks(3)
        else:
            w.srv.fleet.cfg = dict(D.CFG, consoles=[D.CFG["consoles"][0], dict(D.CFG["consoles"][1], console_id="")])
        b = game(w, local_progress=True)
        w.work()
        n, w.answer = len(w.sent), was
        if cleared:
            w.run(lambda: w.srv.queue.dismiss(b))
        w.looks(5)
        ok((n, len(w.sent)) == (1, 2 if mine else 1), "that one: the package was installed on %s meanwhile%s - the right one %s" % (
            (("another machine", "" if cleared else ", and its row stands there") if mine else ("one that does not say which it is", ""))
            + ("still gets its own" if mine else "is not sent a second one",)), (n, w.sent, w.queue()))
    # ITS ROW SAYS SO NO LONGER THAN THAT MACHINE ANSWERS.
    fresh()
    w = World("pkg")
    game(w)
    w.on["ps4"] = False
    w.work()
    said = []
    for who, on, recv in (("another", True, 0), ("another", False, 0), ("another", True, 0), ("cid4", True, 1), ("cid4", True, 1)):
        real = other(w, who)
        w.on["ps4"], w.recv = on, recv
        w.looks(3)
        t, w.answer = w.srv.queue.tasks["job-1"], real
        said.append((t.get("say"), t["msg"] == S.Queue._OFF_GOES % "PS4"))
    # (The right one is on, and receives a file: what is held for it waits for that, and not for it to be reachable.)
    ok(said == [("q_held_other", False), ("", True), ("q_held_other", False), ("q_owed_busy", False), ("q_owed_busy", False)] and not w.sent,
       "that one: ...and says so no longer than that machine answers", said)
    w.on["ps4"] = False
    w.looks(1)
    off, w.on["ps4"], w.recv = w.srv.queue.tasks["job-1"]["msg"], True, 0
    w.look()
    back = w.srv.queue.tasks["job-1"]["msg"]
    w.looks(3)
    ok(off == back == S.Queue._OFF_GOES % "PS4" and len(w.sent) == 1, "that one: ...nor is it called busy longer than it was found so", (off, back, w.sent))
    # BESIDE A PACKAGE IT NEVER CONFIRMED NOTHING IS STARTED THERE, whatever that machine is called by now.
    for label, key, tid in (("another package", "g2", "CUSA00002"), ("the very same", "g1", "CUSA00001"),
                            ("another one, and Start queue was pressed in between,", "g2", "CUSA00002")):
        fresh()
        w = World("pkg")
        w.real_lane, w.takes = True, lambda: (False, {"error": "No answer yet.", "no_verdict": True})
        game(w)
        w.work()
        game(w, key, title_id=tid)
        game(w, "g5", console="ps5", title_id="PPSA00005")
        w.on.update(ps4=False, ps5=False)
        w.work()
        w.looks(1)
        c = dict(D.CFG["consoles"][1], id="ps4-1", ip="10.250.0.44", name="Bedroom")
        w.srv.fleet.cfg = dict(D.CFG, consoles=[D.CFG["consoles"][0], dict(D.CFG["consoles"][1], console_id="another"), c])
        w.srv.fleet.consoles = list(w.srv.fleet.consoles) + [c]
        w.srv.fleet.bridges["ps4-1"] = type(w.srv.fleet.bridges["ps4"])(c, "PS4")
        if "Start queue" in label:                       # (that name is another machine's by now, which is off as well)
            q = w.srv.queue
            q.tasks["job-2"]["state"] = "canceled"
            w.run(q.start_held)
            w.work()
            q.tasks["job-2"].update(state="held", fail_reason="console_offline")
        was = w.answer
        w.answer = lambda fid, w=w, was=was: dict(was(fid), console={"ps4": "another", "ps4-1": "cid4"}.get(fid, "cid5")) if was(fid) else None
        w.there["ps4-1"], w.on["ps4-1"], w.takes = "", True, lambda: REFUSED
        w.looks(5)
        ok(len(w.sent) == 1, "that one: beside a package it never confirmed %s waits for a person, under its new name too" % label,
           (w.sent, [(t["console"], t["state"], t["fail_reason"]) for t in w.srv.queue.tasks.values()]))
    # TAKEN OUT OF THE SETTINGS, and the name of the one that is left means whatever is asked for.
    fresh()
    w = World("pkg")
    w.srv.fleet.cfg = dict(D.CFG, consoles=[D.CFG["consoles"][0], dict(D.CFG["consoles"][1], console_id="")])
    w.srv.fleet.consoles = [dict(c, console_id="") for c in w.srv.fleet.consoles]
    game(w)
    w.on["ps4"] = False
    w.work()
    w.looks(1)
    w.srv.fleet.consoles = w.srv.fleet.consoles[:1]
    w.srv.fleet.cfg, w.srv.fleet.bridges = dict(D.CFG, consoles=[D.CFG["consoles"][0]]), {"ps5": w.srv.fleet.bridges["ps5"]}
    w.looks(4)
    t = w.srv.queue.tasks["job-1"]
    ok(not w.sent and (t["state"], t["msg"]) == ("error", "That console is not set up on this PC any more, so nothing was sent to it.")
       and disk()["held"] == [], "that one: its console is gone from the settings - the only other one does not get it, and the row says so",
       (w.sent, t["state"], t["msg"], disk()))
    # CHANGED BETWEEN THE LOOK AND ITS TURN.
    fresh()
    w = World("pkg")
    w.real_lane, w.takes = True, lambda: (False, {"error": "No.", "queued": False, "rc": "0x1"})
    game(w)
    w.on["ps4"] = False
    w.work()
    w.looks(1)
    w.on["ps4"] = True
    w.look()
    w.look(61)
    queued, real = w.srv.queue.tasks["job-1"]["state"], other(w, "another")
    w.work()
    t = w.srv.queue.tasks["job-1"]
    ok(queued == "queued" and not w.sent and t["state"] == "held" and t.get("say") == "q_held_other",
       "that one: asked at its turn as well", (queued, w.sent, t["state"], t["msg"]))
    w.answer = real
    w.looks(3)
    ok(len(w.sent) == 1, "that one: ...and then it goes to the right one", w.sent)


def t_held_over_a_start():
    """(36) "It starts by itself when the console is on again" holds when this app was closed in between, or restarted
    itself into a new build - and a package that may have been handed over is never started by that."""
    def game(q, name, **k):                              # (nothing to judge it by: no title)
        return q.add(dict({"name": name, "title_id": "", "lane": "install", "console": "ps4", "url": "http://x/library/" + name,
                           "total": 5, "key": name, "relan": True, "ver": "x"}, **k))

    def held():
        return [(h["fid"], h["cid"], h["task"]["name"], h["task"]["key"]) for h in (disk() or {}).get("held") or []]
    fresh()
    w = World("pkg")
    q = w.srv.queue
    game(q, "g1", title_id="CUSA00001")
    game(q, "g2")
    game(q, "tonight", hold=True)
    w.on["ps4"] = False
    w.work()
    ok(held() == [("ps4", "cid4", "g1", "g1"), ("ps4", "cid4", "g2", "g2")],
       "start: what is held only for a console that is off is written down, and nothing else", disk())
    w.start()
    q = w.srv.queue
    rows = w.queue()
    ok([(r["name"], r["state"], r.get("fail_reason"), r["console"]) for r in rows]
       == [("g1", "held", "console_offline", "ps4"), ("g2", "held", "console_offline", "ps4")]
       and all("starts by itself" in r["msg"] for r in rows) and rows[0]["title_id"] == "CUSA00001",
       "start: ...and is there again after one, with the same words", repr(rows)[:500])
    w.looks(2)
    w.on["ps4"] = True
    w.looks(4)
    ok([t["state"] for t in q.tasks.values()] == ["playable"] * 2 and len(w.sent) == 2 and held() == [],
       "start: ...each goes once, in its order", (w.sent, held()))
    w.start()
    w.looks(4)
    ok(len(w.sent) == 2 and not w.queue(), "start: ...and a package that has gone is not there at the next start", (w.sent, w.queue()))
    # A FILE THAT DOES NOT SAY WHAT A ROW WAITS FOR, or says what nobody knows: its console was off.
    for why in (None, "something else"):
        fresh()
        w = World("pkg")
        game(w.srv.queue, "g1")
        w.on["ps4"] = False
        w.work()
        doc = disk()
        doc["held"][0]["task"].update(fail_reason=why)
        with io.open(STATE, "w", encoding="utf-8") as f:
            json.dump(doc, f)
        w.start()
        rows, w.on["ps4"] = [(r["state"], r["fail_reason"], "starts by itself" in r["msg"]) for r in w.queue()], True
        w.looks(5)
        ok(rows == [("held", "console_offline", True)] and len(w.sent) == 1, "start: one whose reason the file does not say goes like the others (%s)" % why,
           (rows, w.sent))
    # CLOSED IN THE MIDDLE OF ITS HAND-OVER: it may be on the console, so nothing starts it again.
    fresh()
    w = World("pkg")
    game(w.srv.queue, "g1")
    w.on["ps4"] = False
    w.work()
    w.looks(1)
    w.on["ps4"], w.real_lane, w.takes = True, True, lambda: (_ for _ in ()).throw(Closed())
    w.looks(4)
    n = len(w.sent)
    w.start()
    w.looks(4)
    ok(n == 1 and len(w.sent) == 1 and not w.queue(), "start: one that was being handed over when the app was closed is not started again",
       (w.sent, w.queue()))
    # ...AND WHERE THE FILE CANNOT BE WRITTEN, IT IS NOT RELEASED: the next start would take it for one that never went.
    fresh()
    w = World("pkg")
    game(w.srv.queue, "g1")
    w.on["ps4"] = False
    w.work()
    w.looks(1)
    w.on["ps4"] = True
    real = w.run

    def full(fn):
        def go():
            stub(S, "_atomic_write_json", lambda p, d: False)
            return fn()
        return real(go)
    w.run = full
    w.looks(4)
    stays = (w.queue()[0]["state"], list(w.sent))
    w.run = real
    w.looks(2)
    ok(stays == ("held", []) and len(w.sent) == 1, "start: nothing is released that could not be written down as gone", (stays, w.sent))
    # WHAT SOMEBODY TOOK AWAY, WHAT WAS HANDED OVER ONCE, AND A CONSOLE THAT IS GONE.
    fresh()
    w = World("pkg")
    q = w.srv.queue
    a = game(q, "g1")
    game(q, "g2")
    w.on["ps4"] = False
    w.work()
    w.run(lambda: q.cancel(a))
    ok([h[2] for h in held()] == ["g2"], "start: one that was cancelled is not there at the next start", disk())
    q.tasks["job-2"]["_submitted_at"] = 5
    w.run(lambda: S.pl_owed_save(w.srv))
    ok(held() == [], "start: nor is one that was handed over before", disk())
    q.tasks["job-2"].pop("_submitted_at")
    w.run(lambda: S.pl_owed_save(w.srv))
    w.srv.fleet.consoles = [c for c in w.srv.fleet.consoles if c["id"] != "ps4"]
    w.srv.fleet.cfg = dict(D.CFG, consoles=[D.CFG["consoles"][0]])
    w.start()
    ok(not w.queue(), "start: nor one for a console that has left the settings", w.queue())


    # BESIDE A PACKAGE THE CONSOLE NEVER CONFIRMED THEY WAIT FOR A PERSON, also after a start - and after a second one.
    for label in ("a game", "the very same package", "the install of an Update"):
        fresh()
        w = World("pkg", there="1.0")
        w.real_lane, w.takes = True, lambda: (False, {"error": "No answer yet.", "no_verdict": True})
        game(w.srv.queue, "g1")
        w.work()
        if label == "the install of an Update":
            real = w.install
            w.install = lambda body, w=w, real=real: (setattr(w, "install", real), w.on.update(ps4=False), real(body))[2]
            w.press("update")
        else:
            w.on["ps4"] = False
            game(w.srv.queue, "g1" if label == "the very same package" else "g2")
        w.work()
        w.looks(1)
        w.start()
        w.looks(1)
        w.run(lambda: S.pl_owed_save(w.srv))
        w.start()
        w.on["ps4"], w.takes = True, lambda: REFUSED
        w.looks(6)
        rows = [(r["lane"], r["state"], "Start queue" in r["msg"] and "by itself" not in r["msg"]) for r in w.queue()]
        ok(len(w.sent) == 1 and rows == [("install", "held", True)], "start: %s beside an unconfirmed one waits for a person after it as well, and says so" % label,
           (w.sent, rows, disk()))
        new = game(w.srv.queue, "g3")
        w.on["ps4"] = False
        w.work()
        w.on["ps4"] = True
        w.looks(4)
        ok(len(w.sent) == 1 and "Start queue" in w.srv.queue.tasks[new]["msg"], "start: ...and so does what is held beside it (%s)" % label,
           (w.sent, w.srv.queue.tasks[new]["msg"]))
        w.run(lambda: w.srv.queue.start_held())
        if label == "a game":                            # (it is off once more: what a person has started waits for nobody else)
            w.on["ps4"] = False
            w.work()
            ok(all("by itself" in t["msg"] for t in w.srv.queue.tasks.values()), "start: ...they go by themselves from then on",
               [t["msg"] for t in w.srv.queue.tasks.values()])
            w.looks(1)
            w.on["ps4"] = True
            w.looks(4)
        w.work()
        ok(len(w.sent) == 3, "start: ...until Start queue is pressed (%s)" % label, w.sent)
    # ...BUT WHERE THAT ONE IS OWED ITSELF, IT IS REMEMBERED, and what stands beside it needs nobody (_pl_owed_behind).
    fresh()
    w = World("pkg", there="1.0")
    w.real_lane, w.takes = True, lambda: (False, {"error": "No answer yet.", "no_verdict": True})
    w.press()
    w.work()
    w.extra_items = [dict(w.item(), id="OTHER00001", title_id="OTHER00001", title="Other", _path=w.path("1.0"))]
    w.run(lambda: S.pl_owed_press(w.srv, w.extra_items[0], "update", None, [{"fid": "ps4"}]))
    w.owed()[1].update(child=game(w.srv.queue, "o1", title_id="OTHER00001"), open=False)
    w.on["ps4"] = False
    w.work()
    n = [t["state"] for t in w.srv.queue.tasks.values()]
    w.start()
    ok(n == ["playable", "held", "held"] and w.why() == ["no-verdict", "console-off"] and not disk()["held"] and len(w.queue()) == 2,
       "start: ...one beside a package that is owed itself is owed as well, and goes after it", (n, w.why(), disk()))
    fresh()
    w = World("pkg")
    w.real_lane, w.takes = True, lambda: (False, {"error": "No answer yet.", "no_verdict": True})
    game(w.srv.queue, "g2")
    w.on["ps4"] = False
    w.work()
    w.on["ps4"] = True
    a = game(w.srv.queue, "g1")
    w.work()                                             # (that one was held before; nothing has been held since)
    asks = [h.get("asks") for h in disk()["held"]]
    w.run(lambda: w.srv.queue.cancel(a))
    ok(asks == [True] and [h.get("asks") for h in disk()["held"]] == [None],
       "start: ...the file says so from the moment it is so, and no longer", (asks, disk()))


def t_no_verdict():
    """A package a press owes: handed over, and nobody knows what became of it. Only the console's own facts end it."""
    for had in ("1.0", ""):
        fresh()
        w = World("pkg", there=had)
        w.mount_says = [{"state": "held", "fail_reason": "dpi_no_verdict", "msg": "No verdict.", "_submitted_at": 5}]
        w.press("get")
        w.work()
        w.looks(5, 7 * 3600.0)
        n = len([x for x in w.sent if x[1].startswith("lane:")])
        ok(w.why() == ["no-verdict"] and n == 1 and [r for r in w.rows_() if r[0] == "install"] == [("install", "held", "")],
           "no verdict: never sent a second time (%s)" % (had or "it had none"), (w.why(), w.sent, w.rows_()))
        w.start()
        ok(w.rows_() == [("waits", "held", "no-verdict")] and w.queue()[0]["msg"]
           == "Handed to the PS4 - it has not said yet whether it is installed", "no verdict: ...a start of the app says so",
           w.queue())
        w.looks(6, 7 * 3600.0)
        ok(w.why() == ["no-verdict"] and len([x for x in w.sent if x[1].startswith("lane:")]) == 1,
           "no verdict: ...nor after the app was restarted", (w.why(), w.sent))
        w.there["ps4"], w.noted = "2.0", bool(had)           # (no note can name it: nobody saw that install end)
        if not had:
            w.whole = False                                  # its title is listed, and its package is still coming
            w.looks(3, S.PL_OWED_PROOF_S + 1)
            ok(w.why() == ["no-verdict"], "no verdict: ...a title that is only listed is not that", w.why())
            w.whole = True
        w.looks(2, S.PL_OWED_PROOF_S + 1)
        ok(not w.owed(), "no verdict: ...until that console shows it", w.why())
    # WHAT THAT CONSOLE CAN SHOW, of an app it had already: its own number, when that moved to the package's - else a
    # finished download of it that was not in its list at the hand-over.
    for label, how, over in (
            ("its number is the package's now", lambda w: setattr(w, "app_ver", "02.00"), True),
            ("its number moved to another one", lambda w: setattr(w, "app_ver", "03.00"), False),
            ("its number did not move", lambda w: None, False),
            ("a finished download that is new in its list", lambda w: setattr(w, "bgft", (1026, 9, 9, 777)), True),
            ("a download that is under way", lambda w: setattr(w, "bgft", (1009, 4, 9, 777)), False),
            ("the one that was there before", lambda w: None, False),
            ("a finished one, where the list could not be read at the hand-over", lambda w: setattr(w, "bgft", (1036, 5, 5, 1)), False)):
        fresh()
        w = World("pkg", there="1.0")
        w.pkg_ver, w.bgft = "02.00", (None if "could not be read" in label else (1036, 5, 5, 1))
        w.real_lane, w.takes = True, lambda: (False, {"error": "No verdict.", "no_verdict": True})
        w.press("update")
        w.work()
        w.start()
        asked = len(w.sent)
        w.noted = False
        how(w)
        w.looks(6, 3600.0)
        ok(bool(w.owed()) is not over and len(w.sent) == asked == 1,
           "no verdict: %s - %s" % (label, "that is proof" if over else "that is none"), (w.owed(), w.sent))
    # A PERSON'S RETRY IS THE YES THIS APP NEVER GIVES ITSELF.
    fresh()
    w = World("pkg")
    w.mount_says = [{"state": "held", "fail_reason": "dpi_no_verdict", "msg": "No verdict.", "_submitted_at": 5}]
    w.press()
    w.work()
    w.start()
    w.looks(3, 3600.0)
    n, rid = len([x for x in w.sent if x[1].startswith("lane:")]), w.queue()[0]["id"]
    w.run(lambda: S.pl_owed_now(w.srv))                  # (Start queue is about what stands in the Queue)
    w.looks(3, 61.0)
    same = len([x for x in w.sent if x[1].startswith("lane:")])
    r = w.run(lambda: S.pl_owed_verb(w.srv, rid, "retry"))
    w.looks(3, 61.0)
    ok(n == same == 1 and r is True and len([x for x in w.sent if x[1].startswith("lane:")]) == 2 and w.there["ps4"] == "2.0"
       and not w.owed(), "no verdict: its Retry hands it over once more - nothing else does", (n, same, r, w.sent, w.why()))
    kids = [((s, r, p), P.owed_child(s, r, package=p)) for s, r, p in (
        ("held", "dpi_no_verdict", True), ("held", "console_busy", True), ("held", "dpi_wedged", True), ("submitted", "", True),
        ("held", "console_offline", True), ("error", "transfer_stalled", True), ("error", "pkg_rejected", True),
        ("error", "", True), ("canceled", "", True), ("playable", "", True), ("error", "", False),
        ("error", "console_unreachable", False), ("error", "console_refused", False), ("error", "file_unreadable", False),
        ("error", "mount_not_registered", False), ("error", "app_running", False), ("error", "need_shop_update", False),
        ("error", "console_newer", False), ("error", "old_copy_left", False))]
    ok([v for _k, v in kids] == ["verdict"] * 4 + ["off"] + ["final"] * 4 + ["done", "again", "off", "again", "final", "check",
                                                                             "app", "shop", "final", "again"],
       "no verdict: what a copy or an install comes to, as a word", kids)


def t_handed_over():
    """The queue's own install lane writes down when it asks the console to take a package and when that says yes - an
    app closed in between must know afterwards that the package may be there."""
    for label, says, handed, sends in (
            ("closed while the console was being asked", None, "asked", 1),
            ("closed after it had said yes", (True, {}), "taken", 2)):
        fresh()
        w = World("pkg")
        w.real_lane = True

        def takes(says=says):
            if says is None:
                raise Closed()                           # nobody saw the answer
            return says
        w.takes = takes
        w.press()
        w.work()
        ok(w.sent[0][1] == "asked:['asked']" and [e.get("handed") for e in (disk() or {}).get("owed") or []] == [handed],
           "handed: %s - that is written down" % label, (w.sent, disk()))
        w.start()
        ok(w.why() == (["no-verdict"] if sends == 1 else [""]),
           "handed: %s - %s" % (label, "only that console can say what became of it" if sends == 1 else "it was a plain install"),
           w.why())
        w.real_lane = False
        w.looks(6, 3600.0)
        n = len([x for x in w.sent if x[1].startswith(("asked:", "lane:"))])
        ok(n == sends and (w.there["ps4"] == "2.0") is (sends == 2),
           "handed: %s - %s" % (label, "never sent a second time on a guess" if sends == 1 else "it goes once more"), (w.sent, w.there))
    # IT SAID YES, PULLED IT AND INSTALLED IT, and this app was closed before it could see that.
    for mode, had, now, job, sends in (
            ("get", "", "02.00", {}, 0), ("get", "", "cut", {}, 1), ("update", "1.0", "02.00", {}, 0),
            # (another build under the same number: what that PS4 says of the last one it took)
            ("update", "1.0", "01.00", {"title_id": "BGEN00070", "state": "installed"}, 0),
            ("update", "1.0", "01.00", {"title_id": "BGEN00070", "state": "error"}, 1),
            ("update", "1.0", "01.00", {"title_id": "CUSA00001", "state": "installed"}, 1)):
        fresh()
        w = World("pkg", there=had)
        w.pkg_ver = "02.00"
        w.real_lane, w.takes = True, lambda: (True, {})
        w.press(mode)
        w.work()
        w.start()
        w.real_lane, w.noted, w.app_ver, w.there["ps4"], w.job, w.whole = False, False, now, "2.0", job, now != "cut"
        n = len(w.sent)
        w.looks(4, 3600.0)
        ok(len(w.sent) == n + sends and not w.owed() and (sends or not w.queue()),
           "handed: a package that did go on is neither sent again nor a failed row (%s, %s, %s)" % (mode, now, job),
           (w.sent[n:], w.why(), w.queue()))
    # THE INSTALL IS FASTER THAN THE ROW THAT QUEUED IT: that one still waits for its answer when the app is closed.
    fresh()
    w = World("pkg")
    w.real_lane, w.takes = True, lambda: (_ for _ in ()).throw(Closed())

    def slow(action, body):
        w.peer = None
        w.route(action, body)
        q = w.srv.queue
        REAL_RUN(q, q.tasks[q.order[-1]])
    w.peer = slow
    w.press()
    w.work()
    w.start()
    ok(len(w.sent) == 1 and w.why() == ["no-verdict"], "handed: ...also when the download row had not heard of it yet",
       (w.sent, w.owed()))
    # ...OF A RETRY (the row knows less of the item than the press did), AND OF AN ITEM THAT WAS PRESSED UNDER ANOTHER ID.
    for label in ("a Retry", "an item that has its title id only since it was downloaded"):
        fresh()
        w = World("pkg")
        w.real_lane, w.takes = True, lambda: (_ for _ in ()).throw(Closed())
        if label == "a Retry":
            w.peer = lambda a, b: {"ok": False, "outcome": "failed", "error_code": "refused", "message": "No.", "steps": []}
            d = w.press()
            w.work()
            gone = not w.owed()
            w.run(lambda: w.srv.queue.retry(d["job_id"]))
        else:
            w.run(lambda: S.queue_fetch(w.srv, dict(w.item(), id="offer", title_id=""), "get", {"deliver": 1}, then=[
                {"what": "deliver", "body": {"id": "offer", "platform": "PS4", "console": "ps4", "mode": "get"}}], targets=["ps4"]))
            gone, real = w.owed()[0]["tid"] == "", S.Handler._pl_find
            w.run = lambda fn, run=w.run, real=real: run(lambda: (
                stub(S._DetachedHandler, "_pl_find", lambda self, i, p: real(self, w.pid if i == "offer" else i, p)), fn())[1])
            get = S._DetachedHandler._payloads_get
            w.run = lambda fn, run=w.run, get=get: run(lambda: (
                stub(S._DetachedHandler, "_payloads_get", lambda self, b: get(self, dict(b, id=w.pid))), fn())[1])
        w.peer = slow
        w.work()
        ok(gone and len(w.sent) == 1 and [e.get("handed") for e in disk()["owed"]] == ["asked"], "handed: ...of %s" % label, (w.sent, disk()))
    # ONE THAT IS ONLY BEHIND SUCH A PACKAGE: it was never handed over, so it goes when that is settled - and not before.
    fresh()
    w = World("pkg")
    two_ = dict(w.item(), id="OTHER00001", title_id="OTHER00001", title="Other")
    w.extra_items = [two_]
    w.run(lambda: S.pl_owed_press(w.srv, two_, "get", None, [{"fid": "ps4", "why": "no-verdict"}]))
    w.press()
    w.work()                                             # (a press is a press: it goes at once)
    ok(w.there["ps4"] == "2.0", "handed: a press goes, whatever waits there", w.there)
    w.there["ps4"], w.here = "1.0", "1.0"
    w.on["ps4"] = False
    w.press()
    w.work()
    w.on["ps4"] = True
    n = len(w.sent)
    w.looks(6)
    said = [r["msg"] for r in w.queue() if r.get("waits") == "after"]
    ok(len(w.sent) == n and sorted(w.why()) == ["after", "no-verdict"] and said == ["It goes to the PS4 by itself after Other"],
       "handed: while a package there is unconfirmed, no other one is sent by itself - and it says after which", (w.sent[n:], w.why(), said))
    # ...BUT NOT FOR EVER: an hour, and then only as long as the console's own list shows that one under way.
    w.bgft = (1009, 4, 9, 1)
    w.looks(3, 3600.0)
    live = (len(w.sent) - n, sorted(w.why()))
    w.bgft = (1036, 9, 9, 1)
    w.looks(2, 61.0)
    ok(live == (0, ["after", "no-verdict"]) and w.there["ps4"] == "2.0" and w.why() == ["no-verdict"],
       "handed: ...one that nobody can ever confirm does not hold the others back for ever", (live, w.sent[n:], w.why()))
    w.there["ps4"], w.here, w.bgft = "1.0", "1.0", None
    w.on["ps4"] = False
    w.press()
    w.work()
    w.on["ps4"] = True
    x = [e for e in w.owed() if e["why"] == "no-verdict"][0]
    x["since"] = w.t
    w.looks(3)
    ok(sorted(w.why()) == ["after", "no-verdict"], "handed: (one that was handed over just now does)", w.why())
    w.run(lambda: S.pl_owed_end(w.srv, x, "test"))
    w.looks(3, 61.0)
    ok(w.there["ps4"] == "2.0" and not w.owed(), "handed: ...and then it goes", (w.there, w.why()))
    q = w.srv.queue
    kid = q.add({"name": "b", "lane": "install", "console": "ps4", "url": "u", "title_id": ""})
    e = {"press": "", "child": kid}
    states = []
    for st in (("queued", None, 0), ("held", "dpi_no_verdict", 0), ("held", "console_offline", 0), ("held", "dpi_no_verdict", 5),
               ("held", "console_busy", 0), ("submitted", None, 5), ("playable", None, 5)):
        q.tasks[kid].update(state=st[0], fail_reason=st[1], _submitted_at=st[2])
        states.append(S.pl_owed_working(w.srv, e))
    ok(states == [True, True, True, False, False, False, False]
       and P.owed_child("held", "dpi_no_verdict", package=True, handed=False) == "behind",
       "handed: what stands behind another one is still at work; what the console may have is not", states)


def t_package_owed():
    """(36) A package whose console went off at its turn: the held row itself goes on - and a restart of the app does not
    lose it."""
    fresh()
    w = World("pkg")
    w.peer = lambda a, b: Off
    real = w.install

    def install(body):
        r = real(body)
        w.on["ps4"] = False                              # between the hand-over to the queue and its turn
        return r
    w.install = install
    w.press()
    w.work()
    ok(w.rows_()[-1] == ("install", "held", "") and w.why() == ["console-off"], "package: held, and owed", (w.rows_(), w.why()))
    w.looks(2)
    w.on["ps4"] = True
    w.install = real
    w.looks(4)
    ok(w.there["ps4"] == "2.0" and not w.owed() and len([x for x in w.sent if x[1].startswith("lane:")]) == 1
       and w.srv.queue.order == ["job-1", "job-2"],
       "package: that very row goes on - no second install beside it", (w.there, w.sent, w.why(), w.srv.queue.order))
    fresh()
    w = World("pkg")
    real = w.install
    w.install = lambda body: (setattr(w, "install", real), w.on.update(ps4=False), real(body))[2]
    w.press()
    w.work()
    w.start()
    w.looks(2)
    w.on["ps4"] = True
    w.looks(5)
    ok(w.there["ps4"] == "2.0" and not w.owed() and len([x for x in w.sent if x[1].startswith("lane:")]) == 1,
       "package: ...and closed in between, it is made again - once", (w.there, w.why(), w.sent))


def t_which_console():
    """Which machine an entry is for, days later."""
    fresh()
    w = World(on=False)
    w.press()
    w.work()
    cons = w.srv.fleet.consoles
    # IT HAS ANOTHER ADDRESS, AND ANOTHER NAME IN THE SETTINGS.
    moved = dict(cons[0], id="ps5-1", ip="10.250.0.77")
    w.srv.fleet.consoles = [moved, cons[1]]
    w.srv.fleet.cfg = dict(D.CFG, consoles=[dict(c) for c in w.srv.fleet.consoles])
    w.there["ps5-1"], w.on["ps5-1"] = "1.0", True
    real = w.answer
    w.answer = lambda fid: dict(real(fid), console="cid5") if real(fid) else None
    w.start()
    w.looks(4)
    ok(w.there["ps5-1"] == "2.0" and not w.owed(), "which: it is followed by its own id, wherever it is", (w.there, w.owed()))
    # ANOTHER MACHINE ANSWERS UNDER ITS NAME.
    fresh()
    w = World(on=False)
    w.press()
    w.work()
    w.srv.fleet.cfg = dict(D.CFG, consoles=[dict(D.CFG["consoles"][0], console_id="another"), D.CFG["consoles"][1]])
    w.on["ps5"] = True
    w.looks(5)
    ok(not w.sent and len(w.owed()) == 1, "which: another machine under that name gets nothing", (w.sent, w.why()))
    w.srv.fleet.cfg = D.CFG
    real2 = w.answer
    w.answer = lambda fid: dict(real2(fid), console="another") if real2(fid) else None       # the settings do not know it yet
    w.looks(5)
    ok(not w.sent and len(w.owed()) == 1, "which: ...nor when only the machine itself says so", (w.sent, w.why()))
    w.answer = real2
    w.looks(5)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "which: ...and the right one does, when it is back", w.there)
    # TAKEN OUT OF THE SETTINGS.
    fresh()
    w = World(on=False)
    w.press()
    w.srv.fleet.consoles = [c for c in w.srv.fleet.consoles if c["id"] != "ps5"]
    w.srv.fleet.cfg = dict(D.CFG, consoles=[D.CFG["consoles"][1]])
    w.look()
    ok(not w.owed() and (disk() or {}).get("owed") == [], "which: taken out of the settings: nothing is owed", (w.owed(), disk()))
    # ...AND NO ROW GOES ON PROMISING IT, whichever end it is.
    for label, gone, words in (
            ("the console is gone", lambda w: (setattr(w.srv.fleet, "consoles", [c for c in w.srv.fleet.consoles if c["id"] != "ps5"]),
                                               setattr(w.srv.fleet, "cfg", dict(D.CFG, consoles=[D.CFG["consoles"][1]]))),
             "That console is not set up on this PC any more, so nothing was sent to it."),
            ("the item is gone", lambda w: (setattr(w, "item", lambda: {"id": "another", "platform": "PS4", "kind": "payload", "title": "Another"}), w.on.update(ps5=True)),
             "It is not in this app's catalogue any more, so nothing was sent.")):
        fresh()
        w = World(on=False)
        w.press()
        w.work()
        gone(w)
        w.looks(3, 61.0)
        rows = w.queue()
        ok(not w.owed() and len(rows) == 1 and rows[0]["msg"].endswith(". " + words) and rows[0]["phb"]["outcome"] == "skipped"
           and rows[0]["phb"]["next"] == "" and "by itself" not in json.dumps(rows), "which: ...its finished row says so - %s" % label,
           repr(rows)[:600])


def t_waits_its_turn():
    """What is owed goes only while nothing is under way there, and never over the app somebody is using."""
    for label, on, off in (
            ("another device is sending it something", lambda w: setattr(w, "recv", 1), lambda w: setattr(w, "recv", 0)),
            ("the app itself is in use", lambda w: setattr(w, "game", w.pid), lambda w: setattr(w, "game", ""))):
        fresh()
        w = World("folder", on=False)
        w.press()
        w.work()
        w.on["ps5"] = True
        on(w)
        w.looks(6)
        row = w.queue()[0]
        ok(not w.sent and w.why() in (["busy"], ["app-running"]) and row["msg"] == S.SENTENCE_EN[row["say"]].replace("{console}", "PS5")
           and w.srv.queue.order == ["job-1"], "turn: %s - it waits, and says for what; no row is made to be put off" % label,
           (w.sent, w.why(), row, w.srv.queue.order))
        off(w)
        w.looks(2)
        ok(w.there["ps5"] == "2.0" and not w.owed(), "turn: ...and then goes", (w.there, w.why()))
    fresh()
    w = World("folder", on=False)
    w.press()
    w.work()
    w.on["ps5"], w.game = True, "PPSA01234"
    w.rows = [{"stem": "other", "action": "restart"}]     # its own waiting restart is no reason
    w.looks(4)
    ok(w.there["ps5"] == "2.0", "turn: another game, or the console's own waiting restarts, hold no copy back", w.there)


def t_ours_last():
    """Our own build ends the shop that takes the others, so it goes when they are there."""
    fresh()
    w = World(on=False)
    w.press()
    elf = D._elf("owed-ours.elf", b"\x20" * 500)
    ours = dict(D.OURS5, repo="x/shop", version="4.0.1", _path=elf)
    w.extra_items = [ours]
    w.run(lambda: S.pl_owed_press(w.srv, ours, "update", None, [{"fid": "ps5", "why": "console-off"}]))
    S.pl_owed(w.srv).move_to_end(S.pl_owed_key(w.owed()[0]))                   # (pressed first, even)
    w.on["ps5"] = True
    w.look()
    w.look(61)
    first = [t["fetch"]["id"] for t in w.srv.queue.tasks.values() if t["state"] == "queued"]
    w.look()
    still = [t["fetch"]["id"] for t in w.srv.queue.tasks.values() if t["state"] == "queued"]
    ok("pkg-mutant-shop" not in first + still and w.pid in first, "ours: our own build goes last", (first, still))


def t_shop_first():
    """(23, 25) The shop there is too old for it."""
    for mine, want in (("4.0.1", ["shop-update"]), ("3.99.5", [])):
        fresh()
        w = World()
        w.shop = "3.99.5"
        elf = D._elf("owed-shop.elf", b"\x21" * 500)
        w.extra_items = [dict(D.OURS5, repo="x/shop", version=mine, _path=elf)]
        stub_ours = {"ours_source": lambda cfg, it: (elf, mine), "ours_version": lambda p: mine,
                     "ours_release": lambda cfg, it, rel: rel}
        real_run = w.run

        def run(fn, real_run=real_run, stub_ours=stub_ours):
            def go():
                for k, v in stub_ours.items():
                    stub(P, k, v)
                return fn()
            return real_run(go)
        w.run = run
        need = {"ok": True, "outcome": "skipped", "why": "need-shop-update", "message": "Update PKG MUTANT SHOP on the PS5 first.",
                "steps": [dict({"k": "deliver", "state": "skipped", "why": "need-shop-update"},
                               **S.pl_say("phb_upd_need_shop_update", console="PS5"))]}
        sent_ours = []

        def peer(action, body):
            if body["id"] == "pkg-mutant-shop":
                sent_ours.append(body.get("mode"))
                w.shop = "4.0.1"                         # it took over
                return {"ok": True, "outcome": "running", "steps": [], "message": "The PS5 runs 4.0.1 now."}
            return Off if w.shop == "4.0.1" else json.loads(json.dumps(need))
        w.peer = peer
        d = w.press()
        # (the first row only: what it leads to is looked at below)
        q = w.srv.queue
        w.run(lambda: (q._run_fetch(q.tasks[d["job_id"]]), S.pl_owed_row_over(w.srv, q.tasks[d["job_id"]])))
        why = [e["why"] for e in w.owed() if e["item"] == w.pid]
        ok(why == want, "shop: (23) %s" % ("our own shop goes first, then it" if want else "with no newer shop here the refusal stands"),
           (why, w.owed()))
        if want:
            st = w.run(lambda: S.download_status(w.srv, d["job_id"]))
            ok(st["result"]["outcome"] == "waits" and "is updated first, then it goes there by itself" in st["msg"],
               "shop: ...and the press says so", repr(st)[:400])
            w.looks(5)
            ok(sent_ours == ["update"] and w.there["ps5"] == "2.0" and not w.owed(),
               "shop: ...our build once, and after it what was pressed", (sent_ours, w.there, w.why()))
        else:
            w.looks(4)
            ok(not sent_ours and not w.owed() and w.there["ps5"] == "1.0", "shop: ...and nothing goes on", (sent_ours, w.why()))


def t_shop_at_the_next_boot():
    """(23) Our own shop was put there, and the old one goes on answering: Payload Manager did not take it, so it starts at
    the next boot - days later, perhaps."""
    fresh()
    w = World()
    w.shop = "3.99.5"
    elf = D._elf("owed-shop2.elf", b"\x23" * 500)
    w.extra_items = [dict(D.OURS5, repo="x/shop", version="4.0.1", _path=elf)]
    real, mine = w.run, ["4.0.1"]

    def run(fn):
        def go():
            for k, v in {"ours_source": lambda cfg, it: (elf, mine[0]), "ours_version": lambda p: mine[0],
                         "ours_release": lambda cfg, it, rel: rel}.items():
                stub(P, k, v)
            return fn()
        return real(go)
    w.run = run
    need = {"ok": True, "outcome": "skipped", "why": "need-shop-update", "message": "Update PKG MUTANT SHOP on the PS5 first.",
            "steps": [dict({"k": "deliver", "state": "skipped", "why": "need-shop-update"},
                           **S.pl_say("phb_upd_need_shop_update", console="PS5"))]}
    ours = []

    def peer(action, body):
        if body["id"] == "pkg-mutant-shop":
            ours.append(body.get("mode"))
            return {"ok": True, "outcome": "staged", "staged_how": "boot", "next": "restart", "message": "Payload Manager did not take it.",
                    "steps": [{"k": "deliver", "state": "done"}, {"k": "restart", "state": "error", "why": "handover", "msg": "x"}]}
        return Off if w.shop == "4.0.1" else json.loads(json.dumps(need))
    w.peer = peer
    w.press()
    w.work()
    w.looks(6)
    w.looks(3, 86400.0)
    mid = (w.why(), len(ours), [r["msg"] for r in w.queue() if r.get("waits")])
    ok(mid == (["shop-update"], 1, ["PKG MUTANT SHOP on the PS5 is updated first, then it goes there by itself"]),
       "shop: ...ours is there and not the one that answers yet: it waits, and ours is not sent again", mid)
    w.start()
    w.shop = "4.0.1"                                     # the console was restarted
    w.looks(4, 61.0)
    ok(w.there["ps5"] == "2.0" and not w.owed() and len(ours) == 1, "shop: ...and goes when the new one runs", (w.there, w.why(), ours))
    # NO NEWER ONE IS HERE ANY MORE: the refusal stands, and is what the row says.
    fresh()
    w.there["ps5"], w.here, w.shop = "1.0", "1.0", "3.99.5"
    w.start()
    w.press()
    w.work()
    mine[0] = "3.99.5"
    w.looks(4, 61.0)
    row = [r for r in w.queue() if r["phb"]["item"] == w.pid]
    ok(not w.owed() and len(row) == 1 and row[0]["msg"] == S.SENTENCE_EN["phb_upd_need_shop_update"].replace("{console}", "PS5") + "."
       and row[0]["phb"]["outcome"] == "skipped", "shop: ...an end that is no delivery is said as one", repr((w.owed(), row))[:500])


def t_two_pcs():
    """Two PCs that owe one console the same app - Update was pressed on both while it was off - and both see it come back."""
    con = {"there": {"ps5": "1.0"}, "recv": 0}
    fresh()
    a, b = World("folder", on=False), World("folder", on=False)
    b.t = a.t

    def sync(**on):
        for w in (a, b):
            w.there, w.recv = con["there"], con["recv"]
            w.on.update(on)
    sync()
    for w in (a, b):
        w.press()
        w.work()
    sync(ps5=True)
    log = []
    for w, name in ((a, "a"), (b, "b")):
        def lane(q, t, w=w, name=name, real=w.lane):
            if t["lane"] != "mount":
                return real(q, t)
            log.append((name, con["recv"]))
            con["recv"] += 1                             # the console says that it receives, and the other PC has its turn
            sync()
            if w is a:
                b.work()
                log.append(("b waits", b.why()))
            con["there"]["ps5"] = t["ver"]
            con["recv"] -= 1
            sync()
            q._set(t, state="playable", pct=100, msg="ok")
            q._finished_installing(t)
        w.lane = lane
    for _ in range(3):
        a.look(31)
        b.look(31)
    both = [len([t for t in w.srv.queue.tasks.values() if t["state"] == "queued"]) for w in (a, b)]
    a.work()
    ok(both == [1, 1] and log == [("a", 0), ("b waits", ["busy"])] and [r["msg"] for r in b.queue()]
       == ["It goes to the PS5 by itself when the console has finished what it is doing"],
       "two: a row this app made by itself asks again at its turn, and puts itself off", (both, log, b.queue()))
    b.looks(3, 61.0)
    ok(not b.owed() and not a.owed() and len(log) == 2, "two: ...and finds it there afterwards: one copy was made", (log, b.why()))
    # ...A PRESS IS NOT PUT OFF, and neither is what this PC itself is sending.
    fresh()
    w = World("folder")
    w.recv = 1
    w.press()
    w.work()
    ok(w.there["ps5"] == "2.0", "two: (a press goes at once, whatever else goes there)", w.there)
    h, it = S._DetachedHandler(w.srv), w.item()
    cst = P.parse_console_doc(json.loads(json.dumps(w.answer("ps5"))))
    br = w.srv.fleet.bridges["ps5"]
    got = w.run(lambda: [(h._pl_owed_not_now(br, it, dict(cst, **k), "ps5", mine) or {}).get("why") for k, mine in (
        ({}, False), ({}, True), ({"game": w.pid}, True), ({"game": "PPSA01234"}, True))])
    ok(got == ["console-busy", None, "app-running", None], "two: ...nor is what this PC sends there itself a reason; the app in use is", got)
    # THE FIRST OF THEM BEGINS BEFORE THE NEXT, and all of them agree which that is.
    class Peers(object):
        def __init__(self, *names):
            self.names = names

        def known(self):
            return [{"id": "id-" + n, "name": n, "online": not n.startswith("off")} for n in self.names]
    w = World()
    turns = []
    for me, others in (("ASUS", ("Casita",)), ("Casita", ("ASUS",)), ("Casita", ("ASUS", "Beta", "off-1")), ("Casita", ())):
        w.srv.cfg = dict(D.CFG, device={"id": "id-" + me, "name": me})
        w.srv.peers = Peers(*others)
        turns.append(S.pl_owed_turn(w.srv))
    ok(turns == [0.0, 90.0, 180.0, 0.0] and S.PL_OWED_TURN_S > 2 * S.PL_PENDING_EVERY_S,
       "two: each further PC begins three looks later, the only one at once", turns)
    fresh()
    w = World(on=False)
    w.srv.peers = Peers("ASUS")                          # (this PC is TEST-PC)
    w.press()
    w.work()
    w.looks(1)
    w.on["ps5"] = True
    seen = []
    for _ in range(7):
        w.looks(1)
        seen.append(w.there["ps5"])
    ok(seen == ["1.0"] * 5 + ["2.0"] * 2, "two: ...after the console's own first minute", seen)


def t_pack_goes_forward():
    """A DATA PACK IS IN NO LIST OF THE CONSOLE'S, and updates itself: what is there is what its folder's manifest says, and
    an older one never goes over a newer one - not when the project cannot be asked, not when it waited for days."""
    z = os.path.join(D._TMP, "SwitchLauncher-1.005.000.zip")
    with io.open(z, "wb") as f:
        f.write(b"PK\x03\x04" + b"\x22" * 900)
    it = dict(D.PACKIT, sha256=P.sha256(z), version_from="file")

    class Br(D.FakeBridge2):
        on = b""

        def fs_list(self, path, timeout=0):
            return {"/data": [{"name": n, "dir": True} for n in ("prosperoeden", "pkg-mutant-shop")],
                    "/data/prosperoeden/launchers": [{"name": n, "dir": True} for n in ("icons",) + (("switch-ui",) if self.on else ())],
                    }.get(path, [])

        def fs_mkdir(self, path):
            return True

        def fs_read(self, path, timeout=0):
            return self.on if path == "/data/prosperoeden/launchers/switch-ui/manifest.json" else None

        def engine_job(self):
            return {"job_id": 12, "state": "done", "msg": "The new pack (1.005.000) is in place."}
    start = {"ok": True, "started": True, "job_id": 12, "pack": "queued"}

    def house(srv, says, fn):
        D.ANSWERS.clear()
        D.ANSWERS["10.250.0.5"] = D.ps5_runs("x", "ec" * 32, caps=D.CAPS, live=False)
        stub(P, "console_state", D.fake_console_state)
        stub(P, "console_json", says)
        stub(P, "live_catalog", D.catalogue([it, D.EDEN]))
        stub(P, "local_path", lambda cfg, i: z)
        stub(P, "known_versions", lambda root=None: {})
        stub(P.time, "sleep", lambda s: None)
        stub(P, "upstream_lanes", lambda i, **k: ({"error": "timed out", "error_code": "timeout", "host": "api.github.com"}, []))
        stub(P, "ask_peer", lambda p, a, body, timeout=900: D._doc(S._DetachedHandler(srv)._payloads_act(a, dict(body))))
        stub(S.pcfolders, "test_mode", lambda: False)
        try:
            return fn()
        finally:
            D.unstub()

    def server(there):
        srv = D.make_server()
        b = srv.fleet.bridges["ps5"] = Br(srv.fleet.consoles[0], "PS5")
        b.on = {"": b"", "one without a version": b"{}"}.get(there) if not there[:1].isdigit() else json.dumps({"version": there}).encode("ascii")
        return srv, b
    for there, goes in (("1.006.000", False), ("1.005.000", False), ("1.004.000", True), ("", True), ("one without a version", False)):
        for mode in ("get", "update"):
            if mode == "update" and not there:
                continue                                 # (an Update puts nothing on a console that never had it)
            srv, b = server(there)
            says = D.Ps5Says(rows=[], pack=[dict(start)])

            def press():
                d = D._doc(getattr(S._DetachedHandler(srv), "_payloads_" + mode)(
                    {"id": "switchlauncher", "platform": "PS5", "async": 1, "deliver": 1, "console": "ps5",
                     "from": "updates" if mode == "update" else ""}))
                srv.queue._run_fetch(srv.queue.tasks[d["job_id"]])
            house(srv, says, press)
            ok(bool(b.writes) is goes and bool(says.asked("/api/payloads/apply")) is goes
               and [e["why"] for e in S.pl_owed(srv).values()] == ([] if goes and mode == "get" else ["later"]),
               "pack: the project cannot be asked, this PC has 1.005.000 and the console %s: %s (%s)" % (
                   there or "none", "it goes" if goes else "nothing is sent", mode), (b.writes, [e["why"] for e in S.pl_owed(srv).values()]))
    # AT THE DELIVERY ITSELF, and for a pack that waited for room there while another PC put a newer one in place.
    for there, outcome in (("1.006.000", "skipped"), ("1.005.000", "current"), ("1.004.000", "delivered")):
        srv, b = server(there)
        up = {"id": "switchlauncher", "platform": "PS5", "console": "ps5", "tag": "v1.005.000", "sha": it["sha256"], "mode": "update"}
        says = D.Ps5Says(rows=[], pack=[dict(start)])
        d = house(srv, says, lambda: D._doc(S._DetachedHandler(srv)._payloads_deliver(dict(up))))
        ok(d.get("outcome") == outcome and bool(b.writes) is (outcome == "delivered"),
           "pack: a delivery of 1.005.000 over %s: %s" % (there, outcome), repr((d, b.writes))[:300])
    srv, b = server("1.004.000")
    full = {"ok": False, "error": "too_many_waiting", "detail": "Too many updates already wait."}
    house(srv, D.Ps5Says(rows=[], pack=[full]), lambda: S._DetachedHandler(srv)._payloads_deliver(dict(up)))
    waits, n = [a["kind"] for a in D.pend(srv)], len(b.writes)
    b.on = b'{"version": "1.006.000"}'
    says = D.Ps5Says(rows=[], pack=[dict(start)])
    now = time.time() + 2 * 86400

    def later():
        stub(S, "console_probe", lambda ip, timeout=1.5: {"on_console": True, "console_id": "cid5", "version": "4.0.0"})
        for i in range(4):
            S.pl_pending_tick(srv, now=now + 40 * i, start=lambda fn: fn())
    house(srv, says, later)
    ok(waits == ["pack"] and n == 1 and len(b.writes) == 1 and not D.pend(srv) and not says.asked("/api/payloads/apply"),
       "pack: one that waited two days does not go over the newer one another PC put there", (waits, b.writes, D.pend(srv)))


def t_pack():
    """(25, 27, 28) A data pack: an archive that is none any more is downloaded again; one that did not get there goes
    again; what waits for room on the console survives a restart of the app."""
    fresh()
    w = World()
    answers = [{"ok": False, "outcome": "failed", "why": "not-a-pack", "error_code": "not-a-pack", "message": "It is not the pack's archive any more.",
                "steps": [{"k": "deliver", "state": "error", "why": "not-a-pack", "msg": "x"}]}]
    w.peer = lambda a, b: answers.pop(0) if answers else Off
    w.press()
    w.work()
    ok(w.owed()[0].get("refetch") is True and w.downloads == ["2.0"], "pack: (25) not its archive any more: downloaded anew", w.owed())
    w.looks(4)
    ok(w.downloads == ["2.0", "2.0"] and w.there["ps5"] == "2.0" and not w.owed(), "pack: ...and delivered", (w.downloads, w.why()))
    for code in ("write-failed", "console-not-answering", "sha_mismatch", "refused-by-console"):
        ok(P.owed_after("failed", code) == "again", "pack: (27) %s is tried again" % code)
    ok(P.owed_after("failed", "no-app") == "final" and P.owed_after("failed", "bad_pack") == "final",
       "pack: ...the app it belongs to is not there, or the console will not have it: not")
    fresh()
    w = World()
    for kind, more in (("pack", {"ask": {"name": "x.zip", "sha": "ab", "item": "p", "src": "c:\\x.zip", "tag": "1", "pack": "a:b"}}),
                       ("handover", {"sv": "4.0.1", "found": {"version": "4.0.0", "built": "b0"}}), ("restart", {"explicit": 1}),
                       ("watch", {"act": "restart", "stem": "x"})):
        w.run(lambda kind=kind, more=more: S.pl_pending_add(w.srv, dict({
            "kind": kind, "fid": "ps5", "cid": "cid5", "item": "i-" + kind, "platform": "PS5", "title": "T", "job": "job-1"}, **more)))
    w.t += 5 * 86400
    w.start()
    later = list(S.pl_pending(w.srv).values())
    ok([a["kind"] for a in later] == ["pack", "handover", "restart"] and not any(a.get("job") for a in later)
       and later[0]["ask"]["src"] == "c:\\x.zip" and later[1]["found"] == {"version": "4.0.0", "built": "b0"},
       "pack: (28) what waits for room, for an idle console or for a transfer survives days and a start", repr(later)[:500])
    said = dict((r["name"] + "|" + r["fetch"]["id"], (r["state"], r["msg"])) for r in w.queue())
    ok(said == {"T|i-pack": ("held", "Waits for the console's other waiting updates, then the new pack is put in place"),
                "T|i-handover": ("held", "The new build is ready - it takes over when the console is idle"),
                "T|i-restart": ("held", "Waits for the transfer to finish, then restarts the payload")},
       "pack: ...each with a row that says what it waits for", said)
    rid = [r["id"] for r in w.queue() if r["fetch"]["id"] == "i-restart"][0]
    ok(w.run(lambda: S.pl_owed_verb(w.srv, rid, "cancel")) is True and len(w.queue()) == 2 and len(disk()["later"]) == 2,
       "pack: ...and can be cancelled", w.queue())


def t_sent_once_more():
    """(20) A payload that did not arrive as it was sent."""
    for err in ("sha_mismatch", "no_such_file"):
        fresh()
        w = World()
        w.apply_says = [{"ok": False, "error": err}]
        # (the console's answer names the new bytes as its own already: the copy there was cut meanwhile)
        real = w.answer

        def named(fid, real=real):
            a = real(fid)
            if a and w.here == "2.0":
                a["state"]["have"][0].update(sha=w.sha("2.0"))
            return a
        w.answer = named
        w.press()
        w.work()
        ok(w.there["ps5"] == "2.0" and len(w.sent) == 1 and not w.owed(), "once more: (20) %s - sent once more by itself" % err,
           (w.there, w.sent, w.why()))
    fresh()
    w = World()
    w.apply_says = [{"ok": False, "error": "sha_mismatch"}] * 2
    w.press()
    w.work()
    ok(len(w.sent) == 2 and w.why() == ["again"] and "send it again" not in w.queue()[0]["msg"],
       "once more: ...and no third time in one go: it is owed", (w.sent, w.why(), w.queue()[0]["msg"]))


def t_joined():
    """A press that meets a running download of the same item is never dropped."""
    it = {"id": "x", "platform": "PS5", "title": "X", "kind": "payload"}
    up = {"what": "deliver", "body": {"id": "x", "console": "ps5", "mode": "update", "from": "updates"}}

    def row(bad=False, others=True):
        srv = D.make_server()
        S.queue_fetch(srv, it, "update", {"deliver": 1}, then=[dict(up)])
        r = S.queue_fetch(srv, it, "get", {}, then={"what": "run", "body": {"id": "x", "console": "ps5"}})
        r2 = S.queue_fetch(srv, it, "get", {}, then={"what": "run", "body": {"id": "x", "console": "ps5"}})
        if others:
            S.queue_fetch(srv, it, "update", {"deliver": 1}, then=[{"what": "deliver", "body": dict(up["body"], console="ps4")}])
        t, seen = srv.queue.tasks["job-1"], []

        def peer(p, a, body, timeout=900):
            seen.append((a, body["console"]))
            if a == "run":
                return {"ok": not bad, "message": "X was not started." if bad else "X was started.", "ran": "" if bad else "x.elf"}
            return {"ok": True, "outcome": "delivered", "steps": [], "message": "X is on the %s." % body["console"].upper()}
        stub(S._DetachedHandler, "_payloads_update", lambda self, body: {"ok": True, "tag": "1", "proven": True})
        stub(P, "ask_peer", peer)
        try:
            srv.queue._run_fetch(t)
        finally:
            D.unstub()
        return r, r2, t, seen, len(srv.queue.order)
    r, r2, t, seen, n = row()
    ok(n == 1 and r.get("already_running") and r.get("joined_acts") == ["run"] and "carries on" in r["message"]
       and r2.get("joined_acts") == [] and seen == [("deliver", "ps5"), ("run", "ps5"), ("deliver", "ps4")]
       and t["state"] == "playable" and "X was started." in t["msg"] and "X is on the PS4." in t["msg"],
       "joined: a tile's press joins with its own act, once - and the row's words name both", repr((r, r2, seen, t["msg"]))[:600])
    r, r2, t, seen, n = row(bad=True)
    ok(seen == [("deliver", "ps5"), ("run", "ps5"), ("deliver", "ps4")] and t["phb"]["outcome"] == "partial"
       and t["msg"].startswith("X was not started.") and t["result"]["ok"] is False,
       "joined: ...and one that does not work out stops nothing else, and is said", repr((seen, t["phb"], t["msg"]))[:600])
    # A PLAIN DOWNLOAD THAT A DELIVERING PRESS JOINS: it delivers, and shows it.
    srv = D.make_server()
    S.queue_fetch(srv, it, "get", {})
    d = S.queue_fetch(srv, it, "get", {"deliver": 1}, then=[dict(up)], targets=["ps5"])
    t = srv.queue.tasks["job-1"]
    ok(d.get("joined") == ["ps5"] and t["phb"]["targets"] == ["ps5"] and t["fetch"]["body"].get("deliver") == 1
       and len(S.pl_owed(srv)) == 1, "joined: a plain download becomes one that delivers", repr((d, t))[:400])
    # A ROW IN ITS LAST STEP.
    for act, again in ((dict(up), True), ({"what": "run", "body": {"id": "x", "console": "ps5"}}, False),
                       ({"what": "deliver", "body": dict(up["body"], console="ps5b")}, False)):
        srv = D.make_server()
        S.queue_fetch(srv, it, "update", {"deliver": 1}, then=[dict(up)])
        srv.queue.tasks["job-1"]["fetch"]["then_done"] = True
        d = S.queue_fetch(srv, it, "update", {"deliver": 1}, then=[act])
        ok(bool(d.get("already_running")) is again and len(srv.queue.order) == (1 if again else 2),
           "joined: a row in its last step takes only what it already does (%s)" % act["what"], repr(d))


def t_newest_press():
    """One entry per console and item: the newest press, whatever the older one waited for."""
    fresh()
    w = World(on=False)
    w.press("get")
    w.work()
    w.press("update")
    w.work()
    ok([(e["mode"], e["from"]) for e in w.owed()] == [("update", "updates")] and len(w.srv.queue.order) == 1
       and w.rows_() == [("waits", "held", "console-off")], "newest: the newest press wins, and there is one row", (w.owed(), w.rows_()))
    w.on["ps5"] = True
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed() and w.rows_() == [("fetch", "playable", "")], "newest: ...and it is done once",
       (w.there, w.rows_()))


def t_cancel():
    """Cancel and Dismiss are the user's: what the press owes goes with them."""
    fresh()
    w = World(on=False)
    d = w.press()
    w.run(lambda: w.srv.queue.cancel(d["job_id"]))
    ok(not w.owed() and (disk() or {})["owed"] == [], "cancel: Cancel on the download ends what it owes", w.owed())
    fresh()
    w = World(on=False)
    w.press()
    w.work()
    rid = w.queue()[0]["id"]
    ok(rid.startswith("owed-") and w.run(lambda: S.pl_owed_verb(w.srv, rid, "cancel")) is True and not w.owed()
       and w.queue() == [] and w.run(lambda: S.pl_owed_verb(w.srv, rid, "dismiss")) is True,
       "cancel: ...and so does the X of the waiting row, which takes the row away", (rid, w.owed(), w.queue()))
    w.on["ps5"] = True
    w.looks(4)
    ok(not w.sent, "cancel: ...and nothing is sent afterwards", w.sent)
    fresh()
    w = World(on=False)
    w.press()
    w.start()
    before = [r["id"] for r in w.queue()]
    w.start()
    ok(before == [r["id"] for r in w.queue()] and w.run(lambda: S.pl_owed_verb(w.srv, before[0], "cancel")) and not disk()["owed"],
       "cancel: a waiting row has one name, whatever is restarted", before)
    # THE COPY OF A FOLDER APP, STOPPED OR ONLY TAKEN AWAY.
    for verb, left in (("cancel", 0), ("dismiss", 1)):
        fresh()
        w = World("folder")
        w.mount_says = [lambda q, t: q._set(t, state="transferring", pct=40)]
        d = w.press()
        w.work()
        child = w.owed()[0]["child"]
        w.run(lambda: getattr(w.srv.queue, verb)(child if verb == "cancel" else d["job_id"]))
        ok(len(w.owed()) == left, "cancel: %s" % ("stopping the copy ends it" if verb == "cancel" else
                                                  "taking away a row whose copy goes on ends nothing"), w.owed())
    # THE X OF A FINISHED ROW, WHILE THE SAME PRESS STILL WAITS FOR ANOTHER CONSOLE - in a row with an X of its own.
    fresh()
    w = World()
    two(w, "1.0", on=False)
    d = w.press(console="all")
    w.work()
    x = w.run(lambda: (w.srv.queue.cancel(d["job_id"]), w.srv.queue.dismiss(d["job_id"])))
    left = w.rows_()
    w.on["ps5b"] = True
    w.looks(4)
    ok(x == (False, True) and left == [("waits", "held", "console-off")] and w.there == {"ps5": "2.0", "ps5b": "2.0"} and not w.owed(),
       "cancel: the X of a row that is done ends nothing another console still waits for", (x, left, w.there))
    # (The row of a copy that is not added yet is what stands for it: its X is this entry's.)
    fresh()
    w = World("folder")
    w.reg, w.mount_says = False, [{"state": "error", "fail_reason": "mount_not_registered", "msg": "Restart the console."}]
    w.press()
    w.work()
    w.run(lambda: w.srv.queue.dismiss(w.owed()[0]["child"]))
    ok(not w.owed(), "cancel: ...and the X of a copy the console has not added yet ends that one", w.owed())
    fresh()
    w = World(on=False)
    w.press()
    w.work()
    w.srv.queue.clear_done()
    ok(w.rows_() == [("waits", "held", "console-off")], "cancel: Clear finished takes away what is finished, and this is not", w.rows_())
    # NOW: Start queue, or a Retry of the row.
    e = w.owed()[0]
    e.update(next_try=w.t + 9999, why="again")
    w.run(lambda: S.pl_owed_now(w.srv))
    ok(e["next_try"] == 0 and w.srv._pl_pending_at == 0, "cancel: ...and 'now' ends every pause", e)


def t_queue_rows():
    """/api/queue: one row for one thing, in words every page knows."""
    fresh()
    w = World()
    two(w, "1.0", on=False)
    w.press(console="all")
    w.work()
    rows = w.queue()
    ok([(r["state"], r.get("waits")) for r in rows] == [("held", "console-off"), ("playable", None)]
       and rows[0]["phb"]["targets"] == ["ps5b"] and rows[0]["msg"] == "It goes to the Living room by itself when it is on"
       and rows[0]["say"] == "q_owed_off" and rows[1]["phb"]["outcome"] in ("staged", "delivered")
       and "ShadowMountPlus goes to the Living room by itself when it is on." in rows[1]["msg"],
       "rows: a press that reached one console and waits for another shows both", repr(rows)[:800])
    ok(all(not str(k).startswith("_") for r in rows for k in r) and json.dumps(rows), "rows: ...and nothing of this app's own", rows)
    w.on["ps5b"] = True
    w.looks(4)
    old = [r for r in w.queue() if r["phb"]["targets"] != ["ps5b"]][0]
    ok(w.there["ps5b"] == "2.0" and not w.owed() and old["phb"]["next"] == "" and len(w.queue()) == 2
       and old["msg"].startswith("ShadowMountPlus is on the PS5.") and "Living room" not in old["msg"],
       "rows: ...and when that one has it too, no row says that it waits", repr((w.there, old["msg"], old["phb"]))[:500])
    fresh()
    w = World(on=False)
    d = w.press()
    ok([r["id"] for r in w.queue()] == [d["job_id"]], "rows: one row for one thing: a row at work speaks for itself", w.queue())
    w.work()
    ok(len(w.queue()) == 1 and w.queue()[0]["waits"] == "console-off" and [s["k"] for s in w.queue()[0]["phb"]["steps"]]
       == ["download", "deliver"], "rows: ...and then the waiting one does, with its steps", w.queue())


def t_routes():
    """The waiting row over HTTP: in /api/queue, its X, and Start queue - as a page or a phone asks for them."""
    import http.client
    import threading
    from http.server import ThreadingHTTPServer
    fresh()
    w = World(on=False)
    w.press()
    w.work()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    for k in ("cfg", "fleet", "queue", "library", "engine", "owed", "_pl_persist"):
        setattr(srv, k, getattr(w.srv, k))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def ask(method, path):
        c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=30)
        c.request(method, path, body=b"{}" if method == "POST" else None, headers={"Content-Type": "application/json"})
        d = json.loads(c.getresponse().read().decode("utf-8"))
        c.close()
        return d

    def go():
        D.unstub()                                       # (the clock and the sleeps are the server's own here)
        stub(S.pcfolders, "test_mode", lambda: True)
        one = ask("GET", "/api/queue")["tasks"]
        e = list(S.pl_owed(srv).values())[0]
        e["next_try"] = 9e9
        S._WATCH_POKE.clear()
        st = ask("POST", "/api/queue/start")
        now = (e["next_try"], S._WATCH_POKE.is_set())
        other = ask("POST", "/api/queue/owed-000000000000/retry")
        x = ask("POST", "/api/queue/%s/cancel" % one[0]["id"])
        y = ask("POST", "/api/queue/%s/dismiss" % one[0]["id"])
        return one, st, now, other, x, y, ask("GET", "/api/queue")["tasks"]
    try:
        one, st, now, other, x, y, none = w.run(go)
    finally:
        srv.shutdown()
        srv.server_close()
    ok([(r["state"], r["waits"], r["msg"]) for r in one] == [("held", "console-off", "It goes to the PS5 by itself when it is on")]
       and st == {"ok": True, "started": 0} and now == (0.0, True) and other == {"ok": False} and x == y == {"ok": True}
       and none == [] and not S.pl_owed(srv), "routes: /api/queue shows it, Start queue hurries it, its X ends it",
       repr((one, st, now, other, x, y, none))[:600])


def t_install():
    """An Install is a press like the others."""
    for label, kw, on in (("off", {}, False), ("no console named, and more than one set up", {"console": ""}, True)):
        fresh()
        w = World("folder", there="", on=on)
        d = w.act("install", **kw)
        w.work()
        ok(d.get("ok") and d.get("lane") == "fetch" and [e["mode"] for e in w.owed()] == ([] if on else ["get"]),
           "install: %s - the press is taken" % label, repr((d, w.owed()))[:400])
        w.on["ps5"] = True
        w.looks(4)
        ok(w.there["ps5"] == "2.0" and not w.owed(), "install: ...and ends on the console (%s)" % label, (w.there, w.why()))
    fresh()
    w = World("folder", here="", there="")
    d = w.act("install")                                 # this PC does not hold it: downloaded first, then the same lane
    ok([e["what"] for e in w.srv.queue.tasks[d["job_id"]]["fetch"]["then"]] == ["deliver"] and len(w.owed()) == 1,
       "install: one this PC has to download first is owed as well", repr(d)[:300])
    w.work()
    ok(w.there["ps5"] == "2.0" and not w.owed(), "install: ...and is there", w.there)
    fresh()
    w = World("folder", there="")
    d = w.act("install")
    # REWRITTEN 4.0.0: done at once as before - and owed while its copy is under way, which a PS5 that is put to rest stops.
    was = w.why()
    w.work()
    ok(d.get("ids") == ["job-1"] and was == [""] and w.there["ps5"] == w.here and not w.owed(),
       "install: with the console on and the file here it is done at once, and owed until it is there", repr((d, was, w.owed())))
    # THE TILE OF AN APP THE CONSOLE HAS SENDS force:1 - and so does that of every app while the console is off.
    fresh()
    w = World("folder", on=False)
    d = w.act("install", force=1, confirm=1)
    w.work()
    ok(d.get("lane") == "fetch" and w.why() == ["console-off"] and w.rows_() == [("waits", "held", "console-off")],
       "install: the tile of an app the console has is owed like any other", repr((d, w.why(), w.rows_()))[:300])
    w.on["ps5"] = True
    w.looks(4)
    ok(w.there["ps5"] == "2.0" and not w.owed(), "install: ...and ends on the console", (w.there, w.why()))
    w = World("folder")
    d = w.act("install", force=1, confirm=1)
    w.work()
    ok(d.get("ids") == ["job-1"] and len(copies(w)) == 1 and not w.owed(), "install: ...with the console on it is installed again at once", repr(d)[:200])
    d = World("folder", on=False).act("install", downgrade=1)
    ok(d.get("lane") != "fetch", "install: a yes to an older copy is about what is there now, and never left for later", repr(d)[:200])


def tile(here="2.0", there="1.0", home="", shape="folder", **body):
    """(the house, every install this PC was asked for): the tile of an app the console has, as the page presses it. `home`: the
    one folder the app has to live in."""
    fresh()
    w = World(shape, here=here, there=there)
    if home:
        w.item = lambda real=w.item: dict(real(), app_root=home)
    w.asks, real = [], w.install
    w.install = lambda b: (w.asks.append(dict(b)), real(b))[1]
    w.tap = lambda **more: w.act("install", **dict({"force": 1, "confirm": 1, "from": "tile"}, **dict(body, **more)))
    return w


def copies(w):
    return [s[1] for s in w.sent if s[1].startswith("lane:")]


def t_tile():
    """INSTALL AND SEND AGAIN OF A TILE END ON THE CONSOLE, OR ARE OWED, like a press of the Updates list."""
    HB = "/data/homebrew"
    # THE APP IS OPEN THERE. "It is updated when it is closed" was all that came of it.
    for label, here, more in (("", "2.0", {}), (", pressed as a first install", "2.0", {"force": 0}), (", with no file here", "", {})):
        w = tile(here=here, home=HB)
        w.game = w.pid
        d = w.tap(**more)
        w.work()
        row = (w.queue() or [{}])[0]
        ok(d.get("ok") is True and d.get("lane") == "fetch" and w.why() == ["app-running"] and not copies(w)
           and row.get("say") == "q_owed_app" and row["msg"] == "It goes to the PS5 by itself when the app is closed there",
           "tile: the app is open there%s - it is owed, and says so" % label, repr((d, w.why(), w.sent, row))[:500])
        w.looks(3, 61.0)
        ok(not copies(w) and w.why() == ["app-running"], "tile: ...and waits for as long as it is%s" % label, (w.sent, w.why()))
        w.game = ""
        w.looks(3, 61.0)
        ok(w.there["ps5"] == "2.0" and copies(w) == ["lane:mount:2.0"] and not w.owed(), "tile: ...then it is there%s" % label, (w.there, w.sent, w.why()))
    w = tile(there="2.0", home=HB)
    w.game = w.pid
    d = w.tap()
    w.work()
    ok(not w.owed() and not w.sent and [(r.get("phb") or {}).get("outcome") for r in w.queue()] == ["current"], "tile: ...no update is promised of the version it has", repr((d, w.why(), w.sent)))
    for who, more in (("a page that cannot follow a row", {"async": None}), ("another PC's press", {"via_peer": 1}), ("a question", {"dry_run": 1})):
        w = tile(home=HB)
        w.game = w.pid
        d = w.tap(**more)
        ok(d.get("ok") is False and d.get("why") == "app-running" and not w.owed() and not w.srv.queue.order,
           "tile: %s is told that it runs, and owes nothing here" % who, repr((d, w.owed()))[:300])
    # WHAT STOPS THE COPY ITSELF, each as it ends that row.
    for label, says, why in (
            ("the app was opened in the middle of it", {"state": "error", "fail_reason": "app_running", "why": "app-running", "msg": "x"}, "app-running"),
            ("the PS5 went to rest in the middle of it", {"state": "error", "fail_reason": "console_unreachable", "msg": "x"}, "console-off"),
            ("the upload broke off", {"state": "error", "msg": "The upload stopped - timed out"}, "again")):
        for there in ("1.0", ""):
            w = tile(there=there, force=1 if there else 0)
            w.mount_says = [says]
            d = w.tap()
            w.work()
            ok(d.get("ids") == ["job-1"] and w.why() == [why] and w.rows_() == [("waits", "held", why)],
               "tile: %s - one row, and it says that it goes on (%s)" % (label, "Send again" if there else "Install"), repr((d, w.why(), w.rows_())))
            w.looks(4, 61.0)
            ok(w.there["ps5"] == "2.0" and not w.owed() and len(copies(w)) == 2 and [bool(a.get("force")) for a in w.asks] == [bool(there), False]
               and w.asks[1].get("reinstall") == 1, "tile: ...the copy runs once more, with no yes kept for it, and is there",
               repr((w.there, w.sent, [(a.get("force"), a.get("reinstall")) for a in w.asks])))
    w = tile(there="2.0")
    w.mount_says = [{"state": "error", "msg": "The upload stopped - timed out"}]
    w.tap()
    w.work()
    ok(not w.owed() and w.rows_() == [("mount", "error", "")], "tile: a Send again over the same release that breaks off keeps its row and its Retry", (w.why(), w.rows_()))
    # WHAT IS ANSWERED AT ONCE, by the rule of what a press owes.
    for label, says, why in (("no room there", {"status": 409, "body": {"ok": False, "error": "no_space", "message": "No drive has that much free."}}, ["again"]),
                             ("its data files could not be sent", {"status": 502, "body": {"ok": False, "message": "x"}}, ["again"]),
                             ("a refusal that would stay one", {"status": 409, "body": {"ok": False, "message": "It has to go in another folder."}}, [])):
        w = tile()
        w.mount_says = [says, says]
        d = w.tap()
        w.work()
        ok(w.why() == why and bool(d.get("ok")) == bool(why) and (why or d.get("message") == says["body"]["message"]),
           "tile: %s - %s" % (label, "it is tried again by itself" if why else "said as it is, and not tried again"), repr((d, w.why())))
        if why:
            w.looks(4, 130.0)
            ok(w.there["ps5"] == "2.0" and not w.owed(), "tile: ...and goes when it can (%s)" % label, (w.there, w.why()))
    # SEND AGAIN WITH NO FILE HERE, of the release the console has: downloaded, and copied over it in the same press.
    for says in (None, {"state": "error", "msg": "The upload stopped - timed out"}):
        w = tile(here="", there="2.0")
        w.mount_says = [says] if says else []
        d = w.tap()
        owed = [e["tag"] for e in w.owed()]
        w.work()
        ok(d.get("lane") == "fetch" and len(owed) == 1 and w.downloads == ["2.0"] and copies(w) == ["lane:mount:2.0"] and not w.owed()
           and ("mount", "error" if says else "playable", "") in w.rows_(),
           "tile: Send again with no file here copies the same release once more%s" % (", and one that breaks off keeps its row" if says else ""),
           repr((d, w.sent, w.why(), w.rows_())))
    w = tile(here="", there="1.0")
    w.mount_says = [{"state": "error", "fail_reason": "console_unreachable", "msg": "x"}]
    w.tap()
    w.work()
    ok(w.why() == ["console-off"], "tile: ...and one that brings a newer release is owed when it breaks off", w.why())
    # PRESSED TWICE AT ONCE: one copy.
    w = tile()
    a, b = w.tap(), w.tap(force=0)
    w.work()
    ok(a.get("ids") == b.get("ids") == ["job-1"] and b.get("already_running") is True and copies(w) == ["lane:mount:2.0"] and not w.owed(),
       "tile: pressed twice at the same moment it is copied once", repr((a, b, w.sent)))
    # ...BUT NOT THE COPY OF OTHER FILES: another release lies here by now, and it was the older one that arrived.
    w = tile(here="1.5")
    a, w.here = w.tap(), "2.0"
    b = w.tap()
    w.work()
    ok((a.get("ids"), b.get("ids")) == (["job-1"], ["job-2"]) and copies(w) == ["lane:mount:1.5", "lane:mount:2.0"] and w.there["ps5"] == "2.0"
       and not w.owed(), "tile: pressed again with another release here it ends with that one", repr((a, b, w.sent, w.why())))
    w = tile(here="1.5")
    w.tap()
    w.srv._pl_child_facts.clear()                            # (the games grid's copy of it, another PC's)
    w.here = "2.0"
    b = w.tap()
    ok(b.get("ids") == ["job-1"] and len(w.srv.queue.order) == 1, "tile: ...and a copy of which nobody can say what it brings is joined", repr(b))
    for shape, first in (("folder", "tile"), ("folder", "update"), ("pkg", "tile"), ("pkg", "update")):
        w = tile(here="1.5", there="1.0", shape=shape)
        w.release, lane = "1.5", "mount" if shape == "folder" else "install"
        if first == "tile":
            w.tap()
        else:
            w.press("update")
            w.run(lambda: w.srv.queue._run_fetch(w.srv.queue.tasks["job-1"]))
        old = next(t for t in w.srv.queue.tasks.values() if t["lane"] == lane)
        old["state"], w.release = "transferring", "2.0"      # (on its way while the Update downloads)
        job = w.press("update")["job_id"]
        w.run(lambda: w.srv.queue._run_fetch(w.srv.queue.tasks[job]))
        kids, n, row = [(e.get("tag"), e.get("why")) for e in w.owed()], [t["lane"] for t in w.srv.queue.tasks.values()].count(lane), w.queue()[-1]
        old["state"] = "queued"
        w.work()
        w.looks(0 if shape == "folder" else 3, 61.0)
        ok(kids == [("2.0", "" if shape == "folder" else "busy")] and n == (2 if shape == "folder" else 1) and copies(w) == [
            "lane:%s:1.5" % lane, "lane:%s:2.0" % lane] and w.there[w.con] == "2.0" and not w.owed(),
           "tile: ...and an Update that meets the older release on its way (%s, %s) %s" % (shape, first, "goes behind it, not into it"
                                                                                           if shape == "folder" else "waits until that is over"),
           repr((kids, n, row, w.sent, w.there, w.why()))[:600])
    # AN OLDER RELEASE OF A PACKAGE STANDS THERE AND WAITS FOR A PERSON: the Update waits for that one, and makes no row a minute.
    after = S.SENTENCE_EN["q_owed_after"].replace("{console}", "PS4").replace("{title}", "ShadowMountPlus")
    for how, end in (("dpi_no_verdict", "its X"), ("dpi_no_verdict", "Start queue"), ("console_busy", "its X"), ("submitted", "its X"),
                     ("dpi_no_verdict", "the console shows that it has it")):
        w = tile(here="1.5", there="1.0", shape="pkg")
        w.release, w.lands = "1.5", True
        w.press("update")
        w.run(lambda: w.srv.queue._run_fetch(w.srv.queue.tasks["job-1"]))
        old = w.srv.queue.tasks["job-2"]
        old.update(state="submitted" if how == "submitted" else "held", fail_reason=how, msg="No verdict.", _submitted_at=5.0)
        w.run(lambda: S.pl_owed_row_over(w.srv, old))
        w.looks(3, 1300.0)
        if end.startswith("the console"):
            w.there["ps4"] = "1.5"
            w.looks(2, 301.0)
            ok(old["state"] == "playable" and old["msg"] == "Already the newest on the PS4." and not w.owed(),
               "tile: a package that shows up there after all is not left to a person", (old["state"], old["msg"], w.why()))
        w.release = "2.0"
        w.press("update")
        w.work()
        first, seq, n = [(r["state"], r["msg"]) for r in w.queue() if r.get("waits")], w.srv.queue._seq, []
        for _ in range(10):
            w.look()
            n += w.probes
            w.work()
        rows = [(r["state"], r["msg"]) for r in w.queue() if r.get("waits")]
        if end.startswith("the console"):
            ok(w.there["ps4"] == "2.0" and len(w.sent) == 1 and not w.owed(), "tile: ...nor does the next release wait for it", (w.sent, w.why()))
            continue
        ok(first == rows == [("held", after)] and w.srv.queue._seq == seq and not w.sent and "installer" not in n,
           "tile: an Update that meets the older release held (%s) waits for that one, says so at once, and makes no row of its own" % how,
           (first, rows, w.srv.queue._seq - seq, w.sent))
        w.run(lambda: w.srv.queue.cancel("job-2") if end == "its X" else w.srv.queue.start_held())
        w.work()
        w.looks(3, 61.0)
        ok(w.told == [("ShadowMountPlus", os.path.getsize(w.path("2.0")) if end == "Start queue" else 5)] and w.took == [("2.0", w.sha("2.0"))]
           and w.there["ps4"] == "2.0" and not w.owed(), "tile: ...%s - the newer release goes, once (%s)" % (end, how), (w.told, w.took, w.there, w.why()))
    # ...ALSO WHERE IT WAS THIS PC'S COPY THAT WENT, because the project could not be asked: its newest is still owed, and goes after it.
    w = tile(here="1.5", there="1.0", shape="pkg")
    w.net, w.lands, w.real_lane, w.takes = False, False, True, lambda: (False, {"error": "No answer yet.", "no_verdict": True})
    w.press("update")
    w.work()
    was, w.there["ps4"] = [(t["state"], t["fail_reason"]) for t in w.srv.queue.tasks.values() if t["lane"] == "install"], "1.5"
    w.looks(3, 301.0)
    mid, kid = [(r["state"], r["msg"]) for r in w.queue()], w.srv.queue.tasks["job-2"]
    steps = [(x["k"], x["state"]) for x in w.srv.queue.tasks["job-1"]["phb"]["steps"]]
    w.net, w.lands = True, True
    w.looks(4, 7 * 3600.0)
    ok(was == [("held", "dpi_no_verdict")] and mid[-2:] == [("playable", "ShadowMountPlus is on the PS4."), ("playable", "Ready to play")]
       and steps[1:] == [("install", "done"), ("note", "skipped")] and kid["state"] == "playable" and w.there["ps4"] == "2.0"
       and len(w.sent) == 2 and not w.owed(), "tile: ...nor where the project could not be asked, and its next release goes after it", (was, mid, steps, w.why(), w.there, w.sent, kid["msg"]))
    w = tile(here="2.0", there="1.0", shape="pkg")                    # (the very files: its answer is the older press's)
    w.tap()
    w.srv.queue.tasks["job-1"].update(state="held", fail_reason="dpi_no_verdict", msg="No verdict.", _submitted_at=5.0)
    w.press("update")
    w.work()
    w.looks(5, 3600.0)
    ok(w.why() == ["no-verdict"] and not w.sent and [e["child"] for e in w.owed()] == ["job-1"],
       "tile: ...one that brings the same files is joined, and only looked at", (w.why(), w.sent))
    # SEND AGAIN, WITH NO FILE HERE, IS FOR THE CONSOLE WHOSE TILE WAS PRESSED - and for both when both were.
    for there, on, both in (("2.0", True, False), ("1.0", True, False), ("2.0", False, False), ("2.0", True, True)):
        w = tile(here="", there="2.0")
        two(w, there)
        w.on["ps5b"] = on
        d = w.tap()
        both and w.tap(console="ps5b")
        owed = sorted(e["fid"] for e in w.owed())
        w.work()
        w.on["ps5b"] = True
        w.looks(4, 61.0)
        ok(tids(d) == ["ps5"] and owed == ["ps5", "ps5b"][:1 + both] and sorted(x[0] for x in w.sent if x[1].startswith("lane:")) == owed
           and w.there["ps5b"] == there and not w.owed(), "tile: Send again with no file here leaves the other PS5 alone (it has %s, %s)%s" % (
               there, "on" if on else "off", ", unless that was pressed too" if both else ""), repr((d.get("targets"), owed, w.sent, w.there))[:400])
    # INTO THE FOLDER THE CONSOLE'S COPY IS IN - the tile named none, and it was made a second time on the external drive.
    w = tile()
    w.tap()
    n = tile(there="", force=0)
    n.tap()
    x = tile(drive="ext1")
    x.tap()
    ok([(q.asks[0].get("drive"), q.asks[0].get("_root")) for q in (w, n, x)] == [("internal", HB), ("", None), ("ext1", None)],
       "tile: an app the console has is updated in the folder it is in; a new one, or one whose drive was named, goes where it went",
       repr([(q.asks[0].get("drive"), q.asks[0].get("_root")) for q in (w, n, x)]))
    # CANCEL ON THE COPY is an end like any other.
    w = tile()
    w.tap()
    w.run(lambda: w.srv.queue.cancel("job-1"))
    w.looks(3, 61.0)
    ok(not w.owed() and not copies(w) and w.there["ps5"] == "1.0", "tile: its copy cancelled in the Queue, nothing is owed", (w.why(), w.sent))
    # WHICH ANSWERS LEAVE SOMETHING TO DO, a data pack's among them - which is put in place in the request and has steps of its own.
    h = S._DetachedHandler(w.srv)

    def pack(outcome, state, why):
        return {"ok": False, "outcome": outcome, "steps": [{"k": "deliver", "state": state, "why": why, "msg": "x"}]}
    got = [h._pl_goes_later(a, c) for a, c in (
        (pack("failed", "error", ""), 200), (pack("skipped", "skipped", "need-shop-update"), 200), ({"ok": False, "why": "app-running"}, 409),
        ({"ok": False, "why": "app-running"}, 200), ({"ok": False, "message": "x"}, 503),
        (pack("skipped", "skipped", "no-app"), 200), ({"ok": False, "message": "another PC's words"}, 200), ({"ok": False, "message": "x"}, 400),
        ({"ok": False, "needs_confirm": True, "downgrade": True, "message": "x"}, 200), ({"ok": True, "skipped": True}, 200))]
    ok(got == [True] * 5 + [False] * 5, "tile: what is asked, refused for good or done is said as it is", got)
    # A PACKAGE is handed over once: nothing of it is owed here, and it is held by its own rules.
    w = tile(shape="pkg")
    d = w.tap()
    ok(d.get("ids") == ["job-1"] and not w.owed(), "tile: a package is not owed beside its own row", repr((d, w.owed())))
    for st, want in (("queued", "job-1"), ("transferring", "job-1"), ("promoting", "job-1"), ("held", "job-2"), ("submitted", "job-2")):
        w.srv.queue.tasks["job-1"]["state"] = st
        d = w.tap()
        ok(d.get("ids") == [want], "tile: pressed again while its package is %s, %s" % (
            st, "that one is meant" if want == "job-1" else "the press is the person's yes to another one"), repr(d))


def t_tile_over_http():
    """ONE PRESS, ONE ANSWER, ONE ROW - as a page makes it, over a real connection. _json hands back None there, the door took that
    for "nobody's press here", and every Install and Send again was done twice, packages included."""
    HB = "/data/homebrew"

    def tap(w, **more):
        body = dict({"id": w.pid, "platform": w.plat, "console": w.con, "async": 1, "confirm": 1, "from": "tile", "force": 1}, **more)

        def go():
            stub(S.Handler, "_install", lambda self, b: w.install(b))
            stub(S.Handler, "_pl_reregister", lambda self: None)
            return D.over_http(w.srv, "/api/payloads/install", body)
        return w.run(go)
    for label, kw, more, lanes in (
            ("Install of a new folder app", {"there": ""}, {"force": 0}, ["mount"]), ("Send again of a folder app", {}, {}, ["mount"]),
            ("Send again of a package", {"shape": "pkg"}, {}, ["install"]), ("Install of a new package", {"shape": "pkg", "there": ""}, {"force": 0}, ["install"]),
            ("Send again with the console off", {"off": 1}, {}, ["fetch"]), ("Send again with the app open there", {"home": HB, "open": 1}, {}, ["fetch"]),
            ("Send again with no file here", {"here": ""}, {}, ["fetch"]), ("a refusal that would stay one", {"no": 1}, {}, [])):
        off, opened, no = (kw.pop(k, 0) for k in ("off", "open", "no"))
        w = tile(**kw)
        w.on[w.con] = not off
        w.game = w.pid if opened else ""
        w.mount_says = [{"status": 409, "body": {"ok": False, "message": "It has to go in another folder."}}] * 2 if no else []
        n, code, d = tap(w, **more)
        ok((n, code, bool(d.get("ok"))) == (1, 409 if no else 200, not no) and [t["lane"] for t in w.srv.queue.snapshot()] == lanes
           and len(w.asks) == (1 if lanes in (["mount"], ["install"], []) else 0),
           "over http: %s - one answer, and it is done once" % label, repr((n, code, d, [t["lane"] for t in w.srv.queue.snapshot()], len(w.asks)))[:400])
    w = tile()
    a, b = tap(w), tap(w)
    w.work()
    ok(a[0] == b[0] == 1 and a[2].get("ids") == b[2].get("ids") == ["job-1"] and copies(w) == ["lane:mount:2.0"] and not w.owed(),
       "over http: ...and pressed twice it is copied once, and both are told so", repr((a, b, w.sent)))


def t_tile_old_shop():
    """The app has a copy on another drive, and the shop there cannot take that one away: the shop goes first, then the app."""
    w = tile(home="/data/homebrew")
    w.shop, real_answer = "3.99.5", w.answer
    elf = D._elf("owed-shop.elf", b"\x21" * 500)
    w.extra_items = [dict(D.OURS5, repo="x/shop", version="4.0.1", _path=elf)]

    def answer(fid):
        a = real_answer(fid)
        if a and a["state"].get("apps_fp"):
            old = w.shop == "3.99.5"
            a["state"]["apps_fp"][0]["root"] = "/mnt/ext1/homebrew" if old or w.there[fid] == "1.0" else "/data/homebrew"
            a["caps"] = dict(D.CAPS) if old else dict(D.CAPS, own_copy=1)
        return a
    w.answer, real_run, sent = answer, w.run, []

    def run(fn):
        def go():
            for k, v in {"ours_source": lambda cfg, it: (elf, "4.0.1"), "ours_version": lambda p: "4.0.1", "ours_release": lambda cfg, it, rel: rel}.items():
                stub(P, k, v)
            return fn()
        return real_run(go)

    def peer(action, body):
        if body["id"] != "pkg-mutant-shop":
            return Off
        sent.append(body.get("mode"))
        w.shop = "4.0.1"
        return {"ok": True, "outcome": "running", "steps": [], "message": "The PS5 runs 4.0.1 now."}
    w.run, w.peer = run, peer
    ok("own_copy" not in D.CAPS or not D.CAPS.get("own_copy"), "tile: (control) the old shop cannot move an app")
    d = w.tap()
    first = list(w.sent)
    w.work()
    w.looks(5, 61.0)
    ok(d.get("ok") is True and not first and sent == ["update"] and w.there["ps5"] == "2.0" and not w.owed(),
       "tile: the shop there is too old to move the app - ours goes first, then the app, after one press", repr((d, sent, w.there, w.why())))


def t_silent():
    """A test companion owes nothing to anybody's console, and writes nothing beside anybody's settings."""
    fresh()
    w = World(on=False)
    for label, mode, persist in (("in test mode", True, True), ("without the real server's mark", False, False)):
        shutil.rmtree(os.path.dirname(STATE), ignore_errors=True)
        srv = w.start()
        srv._pl_persist = persist

        def go():
            stub(S.pcfolders, "test_mode", lambda: mode)
            S.pl_owed_press(srv, w.item(), "update", None, [{"fid": "ps5", "why": "console-off"}])
            return len(S.pl_owed(srv)), S.pl_owed_save(srv), S.pl_owed_load(srv)
        ok(w.run(go) == (1, False, 0) and not os.path.exists(STATE), "silent: nothing is written %s" % label, os.path.exists(STATE))
    w.on["ps5"] = True

    def tick():
        stub(S.pcfolders, "test_mode", lambda: True)
        return S.pl_pending_tick(w.srv, now=w.t + 999, start=lambda fn: fn())
    w.probes = []
    ok(w.run(tick) == 0 and not w.probes, "silent: ...and in test mode no console is asked anything", w.probes)
    # NOT INTO A FOLDER THIS PROCESS MAY NOT CHANGE.
    srv = w.start()
    asked = []

    def guarded():
        def no(path, cfg=None, what="write"):
            asked.append(path)
            raise S.pcfolders.RealRootRefused(what, path, "C:\\x")
        stub(S.pcfolders, "guard_write", no)
        S.pl_owed_press(srv, w.item(), "update", None, [{"fid": "ps5", "why": "console-off"}])
        return len(S.pl_owed(srv))
    ok(w.run(guarded) == 1 and asked == [STATE] and not os.path.exists(STATE),
       "silent: never into a folder this process may not change - what is owed stays in memory", (asked, os.path.exists(STATE)))
    ok(os.path.basename(STATE) == "owed.json" and STATE.startswith(D._CFG_DIR), "silent: (this suite writes beside its own settings)")


def t_page():
    """The waiting row and the Updates row, as the page draws them."""
    fresh()
    w = World(on=False)
    w.press()
    w.work()
    owed = json.loads(json.dumps(w.queue()[0]))
    again = dict(owed, waits="again", say="q_owed_again", args={"why": "The upload stopped."}, msg="x")
    fresh()
    w2 = World()
    w2.run(lambda: S.pl_pending_add(w2.srv, {"kind": "restart", "fid": "ps5", "cid": "cid5", "item": "ftpsrv", "platform": "PS5",
                                             "title": "ftpsrv"}))
    later = json.loads(json.dumps(w2.queue()[0]))
    fresh()
    w = World()
    two(w, "1.0", on=False)
    w.press(console="all")
    w.work()
    here = json.loads(json.dumps(w.queue()[1]))          # a 4.0.0 PC's finished row: it goes to the other one by itself
    old = {"id": "job-3", "name": "S", "kind": "fetch", "lane": "fetch", "console": "", "state": "playable", "pct": 100, "msg": "x",
           "phb": {"item": "s", "platform": "PS5", "title": "S", "mode": "update", "targets": [], "outcome": "downloaded", "next": "",
                   "steps": [{"k": "download", "state": "done"}, {"k": "deliver", "console": "ps5", "state": "skipped", "next": "console-off",
                                                                  "why": "console-not-answering", "msg": "It is on this PC, not on the PS5 yet"}]}}
    D.page_says([])                                      # (loads the page and node's harness)
    L, page = D._LANES["L"], D._LANES["page"]
    en = page.en()
    o = L.case(page, r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.platform="PS5"; PHB.pcApi=2; PHB.upsFor="ps5";
state.consoleById={ps5:{id:"ps5",name:"PS5",platform:"ps5"},ps5b:{id:"ps5b",name:"Living room",platform:"ps5"}};
DOM["#dock"]=new FakeEl("div","dock open"); DOM["#dock"].parts.lbl=new FakeEl("span","lbl"); DOM["#qring"]=new FakeEl("div","qring");
DOM["#qn"]=new FakeEl("span",""); DOM["#dockbody"]=new FakeEl("div",""); DOM["#startQueue"]=new FakeEl("button","");
var R=%s, A=%s, W=%s, OLD=%s, HERE=%s;
OUT.later=[qWaitSaid(W),qNextLine(W)];
OUT.pcs=[qNextLine(OLD),qNextLine(HERE)];
state.serverTasks=[R]; renderQueue(); var rt=function(){ return DOM["#dockbody"].querySelector('[data-qid="'+R.id+'"]').querySelector(".qretry").style.display; };
OUT.retry=[rt()]; state.serverTasks=[JSON.parse(JSON.stringify(R))]; state.serverTasks[0].waits="no-verdict"; renderQueue(); OUT.retry.push(rt());
state.serverTasks=[R]; renderQueue();
function row(id){ return DOM["#dockbody"].querySelector('[data-qid="'+id+'"]'); }
function txt(id,sel){ var e=row(id)&&row(id).querySelector(sel); return e?(e._html||e._text):null; }
OUT.said=txt(R.id,".stx"); OUT.next=row(R.id).querySelector(".qn .qnx")._text||""; OUT.cls=row(R.id).className;
OUT.start=DOM["#startQueue"].style.display; OUT.sum=qSummary(allTasks()); OUT.n=String(DOM["#qn"]._text);
state.serverTasks=[R,{id:"job-9",name:"g",lane:"install",console:"ps5",state:"held",msg:"Held"}]; renderQueue();
OUT.start2=[DOM["#startQueue"].style.display,DOM["#startQueue"]._text];
I18N.en.q_held_other="{console}: in the reader's words"; state.serverTasks=[{id:"job-9",name:"g",lane:"install",console:"ps5",state:"held",msg:"English",say:"q_held_other",args:{console:"PS5"}}];
/* (4.0.4, CONTRACT Q2: a row's word under its bar fades into its new words - read once the fade has turned) */
renderQueue(); await advance(400); OUT.other1=txt("job-9",".stx"); state.serverTasks[0].say=""; renderQueue(); await advance(400); OUT.other1+="|"+txt("job-9",".stx");
FETCHES=[]; state.serverTasks=[R]; renderQueue(); row(R.id).querySelector(".qcancel").onclick(); await advance(2000);
OUT.x=FETCHES.map(function(f){ return f.method+" "+pathOf(f.url); }).filter(function(x){ return x.indexOf("POST")===0; });
var u={id:R.phb.item,platform:"PS5",title:"S",have:"1",tag:"2",newer:true,asset:"a"}, it={id:u.id,platform:"PS5",kind:"payload"};
state.serverTasks=[]; OUT.free=phbUpRowSay(u,it);
state.serverTasks=[R]; OUT.owed=phbUpRowSay(u,it);
state.serverTasks=[A]; OUT.again=phbUpRowSay(u,it);
var M=JSON.parse(JSON.stringify(R)); M.phb.act="restart"; M.id="owed-m"; M.waits="game-running"; state.serverTasks=[M]; OUT.mere=[phbUpRowSay(u,it)];
u.pending_release=true; u.pending={v:"2",why:"restart"}; OUT.mere.push(phbUpRowSay(u,it)); delete u.pending_release; delete u.pending;
state.serverTasks=[M,R]; OUT.mere.push(phbUpRowSay(u,it));
PHB.console="ps5b"; state.serverTasks=[R]; OUT.other=phbUpRowSay(u,it); PHB.console="ps5";
var OWN={id:"job-7",name:"S",lane:"fetch",console:"",state:"playable",phb:{item:u.id,platform:"PS5",targets:["ps5"],outcome:"staged",steps:[{k:"deliver",state:"done",console:"ps5"},
  {k:"restart",state:"queued",why:"busy",say:"phb_upd_ours_idle",args:{},msg:"x",console:"ps5"}]}};
state.serverTasks=[OWN]; u.pending_release=true; u.pending={v:"2",why:"restart"}; OUT.own=[phbUpRowSay(u,it)]; PHB.console="ps5b"; OUT.own.push(phbUpRowSay(u,it)); PHB.console="ps5";
delete u.pending_release; delete u.pending; OUT.own.push(phbUpRowSay(u,it));
var G={id:"job-9",name:"g",lane:"install",console:"ps5",state:"held",msg:"The whole sentence.",fail_reason:"console_offline"}, OLDN=DOM["#dockbody"]; DOM["#dockbody"]=new FakeEl("div","");
state.serverTasks=[G,{id:"job-8",name:"h",lane:"install",console:"ps5",state:"held",msg:"Held"}]; renderQueue();
OUT.g=["job-9","job-8"].map(function(x){ return [row(x).className,row(x).querySelector(".qn .qnx")._text||"",txt(x,".stx"),row(x).querySelector(".qn .qnx").style.display]; });
G=JSON.parse(JSON.stringify(G)); G.state="transferring"; G.pct=43; G.fail_reason=null; state.serverTasks=[G]; renderQueue(); OUT.g.push([row("job-9").className,row("job-9").querySelector(".qn .qnx").style.display]);
DOM["#dockbody"]=OLDN; state.serverTasks=[R];
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
PHB.ups=[u]; PHB.items=[it]; phbUpsPaint(); OUT.html=DOM["#phbUps"].innerHTML||DOM["#phbUps"]._html;
""" % tuple(json.dumps(x) for x in (owed, again, later, old, here)))
    said = en["q_owed_off"].replace("{console}", "PS5")
    ok(o.get("pcs") == [en["q_next_console_off"].replace("{console}", "PS5"), en["q_owed_off"].replace("{console}", "Living room")],
       "page: an older PC's row does not promise what that PC never does", o.get("pcs"))
    ok(o.get("retry") == ["none", ""], "page: the one waiting row with something to press is a package nobody could confirm", o.get("retry"))
    ok(not o.get("__error") and o.get("next") == said and " held" not in o.get("cls", " held") and " qwait" in o["cls"]
       and o.get("later") == [en["phb_upd_waits_idle"].replace("{action}", en["phb_act_restarts"])] * 2
       and ".qrow.qwait .qprog{display:none}" in page.html and ".qrow.qwait .qn .qnx{display:block;overflow:visible" in page.html,
       "page: the waiting row says once what it waits for, whole, on its wide line", repr(o)[:700])
    m = [(x.get("prints"), x.get("button")) for x in o.get("mere") or []]
    ok(m == [("", True), ("q_owed_off", False), ("q_owed_off", False)],
       "page: a mere restart that waits is not the update, unless the release is there already - and hides no real debt", repr(o.get("mere"))[:500])
    own = [(x.get("text") or "", x.get("button")) for x in o.get("own") or []]
    ok(own == [(en["phb_upd_ours_idle"], False), ("", True), ("", True)],
       "page: a switch that the Update's own row waits for is said in its drawer row, with nothing to press - on that console, of the release that is there",
       repr(o.get("own"))[:500])
    ok(o.get("g") == [["qrow held qwait", "The whole sentence.", "The whole sentence.", ""], ["qrow held", "", "Held", "none"], ["qrow", "none"]]
       and ".qrow.qwait.held .qn .qnx{color:var(--warn)}" in page.html,
       "page: a held package says why on the wide line, whole; one put aside by hand keeps its bar, and so does one that goes on", repr(o.get("g")))
    ok(o.get("start") == "none" and (o.get("sum") or {}).get("label") == "1 " + en["q_for_later"] and o["sum"]["cls"] == "idle"
       and o.get("start2") == ["", en["ui_start_queue"] + " (1)"] and o.get("n") == "1",
       "page: Start queue does not count it - there is nothing to start", repr((o.get("start"), o.get("sum"), o.get("start2"))))
    ok(o.get("other1") == "PS5: in the reader's words|English", "page: a held package says its sentence in the reader's language", o.get("other1"))
    ok(o.get("x") == ["POST /api/queue/%s/cancel" % owed["id"], "POST /api/queue/%s/dismiss" % owed["id"]],
       "page: its X cancels it", o.get("x"))
    ok((o.get("free") or {}).get("button") is True and o["owed"].get("button") is False and o["owed"].get("text") == said
       and o["other"].get("button") is True and said in (o.get("html") or "") and "data-go" not in (o.get("html") or ""),
       "page: the Updates row says what it waits for, and offers nothing to press - on that console only", repr(o)[:900])
    ok(o["again"].get("button") is True and o["again"].get("text") == "The upload stopped. It is tried again by itself.",
       "page: ...but one that did not work out so far can be pressed once more", o.get("again"))
    for k in [k for k in S.SENTENCE_EN if k.startswith("q_")]:
        ok(en.get(k) == S.SENTENCE_EN[k], "page: %s reads the same on the PC and the page" % k, (en.get(k), S.SENTENCE_EN[k]))


def t_fw_owed():
    """4.0.2: WHAT A PRESS OWES IS HELD AGAINST THE CONSOLE'S FIRMWARE WHEN IT IS DELIVERED. The entry records the firmware
    and the build it was made for; a console that no longer fits ends it with the firmware's sentence instead of a
    delivery; one that has not said its firmware is waited for (an automatic lane); and on 13.60 it goes as in 4.0.1."""
    var = [{"fw_range": "1.00-13.60", "asset_name": "shadowmountplus.elf", "file_as": "shadowmountplus.elf",
            "default": True},
           {"fw_range": "14.00-14.42", "asset_name": "shadowmountplus-14xx.elf", "file_as": "shadowmountplus-14xx.elf"}]

    def house(fw, **fields):
        fresh()
        w = World()
        w.fwv = fw
        w.item = lambda: dict(World.item(w), **fields)
        w.answer = lambda fid: (lambda a: dict(a, fw=w.fwv) if a else a)(World.answer(w, fid))
        w.at_press = []

        def press():
            # (the press reads each console first, as _pl_deliver_press does - and what it owes is written from THAT read:
            # nothing asks the console a second time, a switched-off one least of all)
            S._DetachedHandler(w.srv)._pl_cst(w.srv.fleet.bridge("ps5"), plat="PS5")
            # (...whose answer is stamped when its read began: one that ran into its timeout is stale at once)
            cache = w.srv.__dict__.get("_pl_state_cache") or {}
            for k in list(cache):
                cache[k] = (cache[k][0] - 10,) + tuple(cache[k][1:])
            inner = P.console_state
            stub(P, "console_state", lambda ip, timeout=6.0, **k: (w.at_press.append(ip) or inner(ip, timeout=timeout, **k)))
            return S.pl_owed_press(w.srv, w.item(), "update", None, [{"fid": "ps5", "why": "console-off"}])
        w.run(press)
        return w
    w = house("13.60", variants=var, fw_layer=True)
    e = (w.owed() or [{}])[0]
    ok(e.get("fw") == "13.60" and e.get("variant") == "shadowmountplus.elf" and (disk() or {}).get("owed", [{}])[0].get(
        "variant") == "shadowmountplus.elf",
       "owed fw: an entry writes down the firmware and the build its press was made for", e)
    ok(w.at_press == [], "owed fw: ...from what the press read - no console is asked again for it", w.at_press)
    w.fwv = "14.42"
    w.looks(3)
    ok(not w.owed() and not w.sent and not w.downloads,
       "owed fw: made for the 13.60 build, the console is on 14.42 when it is delivered - it ends, nothing goes",
       (w.owed(), w.sent, w.downloads))
    w = house("13.60", variants=var, fw_layer=True)
    w.looks(3)
    ok(not w.owed() and w.there["ps5"] == "2.0" and w.downloads == ["2.0"],
       "owed fw: ...while on 13.60 still it is delivered, as in 4.0.1", (w.owed(), w.there, w.downloads))
    w = house("", fw_range="1.00-13.60")
    w.looks(3)
    said = w.run(lambda: S.pl_owed_said(w.srv, w.owed()[0])) if w.owed() else {}
    ok(w.why() == ["fw-unknown"] and not w.sent and not w.downloads and said.get("say") == "phb_fw_unknown",
       "owed fw: one with a range waits while the console does not say its firmware - and says so",
       (w.why(), w.sent, said))
    w.fwv = "13.60"
    w.looks(3)
    ok(not w.owed() and w.there["ps5"] == "2.0", "owed fw: ...and is delivered once it says 13.60", (w.owed(), w.there))
    w = house("14.42", fw_range="1.00-13.60")
    w.looks(3)
    ok(not w.owed() and not w.sent and not w.downloads,
       "owed fw: one made for 1.00-13.60 owed to a console on 14.42 ends, nothing goes", (w.owed(), w.sent))
    # ...LIMITED ON THAT CONSOLE: ftpsrv's fw_since speaks of the PS5 alone, so a PS4 that says no firmware is not held
    h = S._DetachedHandler(w.srv)
    since = {"1.16.2-ng": {"PS5": "1.00-14.42"}}
    e4, e5 = {"fid": "ps4", "title": "ftpsrv"}, {"fid": "ps5", "title": "ftpsrv"}
    ok(h._pl_owed_fw(e4, {"id": "ftpsrv", "platform": "PS4", "fw_since": since}, {"answered": True, "fw": ""}, "ps4", 0)
       is False and e4.get("why") is None
       and h._pl_owed_fw(e5, {"id": "ftpsrv", "platform": "PS5", "fw_since": since}, {"answered": True, "fw": ""}, "ps5", 0)
       is True and e5.get("why") == "fw-unknown",
       "owed fw: a range for the PS5 alone holds nothing back for a PS4 that says no firmware (4.0.1's), and does for a PS5",
       (e4, e5))
    # 13.60 AND BELOW ARE 4.0.1's: what is made for 7.00-13.60 is delivered to a console on 6.50 as 4.0.1 delivered it
    w = house("6.50", fw_range="7.00-13.60")
    w.looks(3)
    ok(not w.owed() and w.there["ps5"] == "2.0",
       "owed fw: 13.60 and below - one made for 7.00-13.60 owed to a console on 6.50 is delivered, as in 4.0.1",
       (w.owed(), w.there))
    # THE DELIVERY ITSELF MEETS A FIRMWARE THAT IS NOT KNOWN (the console stopped saying it between the look and the
    # delivery): what is owed waits for it, as its step says - it is not over, and it goes once the firmware is said.
    w = house("13.60", fw_range="1.00-13.60")
    real = S.Handler._payloads_deliver

    def blind(self, body):
        was, w.fwv = w.fwv, ""
        self.server.__dict__.pop("_pl_state_cache", None)
        try:
            return real(self, body)
        finally:
            w.fwv = was
    S.Handler._payloads_deliver = blind
    try:
        w.looks(3)
    finally:
        S.Handler._payloads_deliver = real
    e = (w.owed() or [{}])[0]
    ok(w.why() == ["fw-unknown"] and w.there["ps5"] == "1.0" and float(e.get("next_try") or 0) > w.t,
       "owed fw: a delivery that meets a firmware not known keeps what is owed - it waits, and is asked again",
       (w.owed(), w.there))
    w.looks(3)
    ok(not w.owed() and w.there["ps5"] == "2.0", "owed fw: ...and goes once that console says its firmware again",
       (w.owed(), w.there))
    ok(P.owed_after("skipped", "fw-unknown") == "fw-unknown" and P.owed_after("skipped", "fw-other") == "final"
       and P.owed_after("skipped", "fw-none") == "final",
       "owed fw: a build made for other firmware, or none for this one, ends it; a firmware not known waits",
       [P.owed_after("skipped", c) for c in ("fw-unknown", "fw-other", "fw-none")])


def main():
    only = [a for a in sys.argv[1:] if a.startswith("t_")]
    for fn in (t_off, t_app_restarts, t_file, t_clock, t_own_file, t_downloaded_once, t_another_pc, t_there, t_went_quiet, t_again, t_no_release, t_kept_newer, t_newer_here, t_whom, t_no_console,
               t_drawer, t_child_verdict, t_refused_there, t_final, t_held_packages, t_held_meanwhile, t_held_yes, t_held_twice, t_no_time, t_held_for_that_one, t_held_over_a_start, t_no_verdict, t_handed_over, t_package_owed,
               t_which_console,
               t_waits_its_turn, t_two_pcs, t_ours_last, t_shop_first, t_shop_at_the_next_boot, t_pack_goes_forward, t_pack, t_sent_once_more, t_joined, t_newest_press, t_cancel,
               t_queue_rows, t_routes, t_install, t_tile, t_tile_over_http, t_tile_old_shop, t_silent, t_page,
               t_fw_owed):
        if only and fn.__name__ not in only:
            continue
        try:
            fn()
        except Exception as e:                       # noqa: BLE001
            import traceback
            traceback.print_exc()
            ok(False, "%s ran" % fn.__name__, repr(e))
        finally:
            D.unstub()
    fresh()
    print("test_owed: %s (%d checks)" % ("FAIL" if D.fails else "OK", D.n[0]))
    return 1 if D.fails else 0


if __name__ == "__main__":
    sys.exit(main())
