#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the Updates folder (companion/updates.py) and what is dropped on the panel.

A file somebody downloaded themselves is a RELEASE WHOSE ONE FILE IS HERE ALREADY. Everything here goes through the real lanes - the
catalogue of a PC's own folder, the Updates list, the Update and Get presses, the Queue's download row, the delivery, what a press
owes a console that is off - with a stand-in PS5 and PS4 whose facts follow what reaches them, GitHub answered from a table, and no
network: a request nothing stands in for is an error.

  read      what each file is, by its bytes: payload, package, app folder, archive, a project's whole release as a .zip; which
            console; which version, and who says so; what is still arriving, cut off, not opened or nothing this app knows
  release   newer than the project's, the project's own file, the same version, an older one, one nobody can rank
  list      the rows (`local`, `fresh`), the notes, and what makes the page ask again
  press     one press on a row: into the item's own folder with what was published beside it, onto the console, and the folder is
            empty - and what may stop it: a console that is off, the app closed at any point, a newer copy anywhere, a failure
  drop      the two routes, over a connection: what is refused before a byte is stored, and the outcome of everything that can be
            dropped - update, get, same, older, stored, refused
  clean     nothing goes that is not proven to lie in its item's folder, the user's own files are never written over, and nothing
            outside the Updates folder is ever touched

    python tools/test_updates_folder.py              the checks (under a minute; no network, no console)
    python tools/test_updates_folder.py --perturb    each PERTURBED line below, in a process of its own
"""
# PERTURBED: Updates not in the main tree -> read: the folder is made with the rest of the main Mutant Shop, and no library walk enters it
# PERTURBED: a file that has just changed is read -> read: what still arrives is being read, and waits
# PERTURBED: an archive in the download's own name is a drop -> read: ...and a browser's unfinished file is none
# PERTURBED: a project's whole release is not opened -> read: a project's release as a .zip is what is in it
# PERTURBED: the console's name on a folder counts more than the bytes -> read: the bytes say which console, whatever the folder is called
# PERTURBED: a folder's name does not say the console -> read: ...and where they do not, the folder PS4 or PS5 says it
# PERTURBED: a day is taken for a version -> read: a day in a name is no version
# PERTURBED: a test build read as the release it comes before -> read: ...and a test build is not the release it comes before
# PERTURBED: a retired project's file is its successor's update -> read: a retired project's file is no update of its successor
# PERTURBED: the drop beats any release -> release: the project's is the one when it is newer, or the same version
# PERTURBED: the project's own file is downloaded all the same -> release: the project's own file is its release, with nothing to download
# PERTURBED: a file nobody can rank is an update by itself -> release: one nobody can rank is no update by itself
# PERTURBED: a length alone proves it although the versions differ -> release: a length proves nothing about another version
# PERTURBED: an item nobody publishes has no row -> list: an item nobody publishes is an ordinary row with a newer file in the folder
# PERTURBED: a console that never had it has no row -> list: ...and for a console that never had it, it is new there
# PERTURBED: the page is not told that the folder changed -> list: what lies in the folder changes the panel's signature
# PERTURBED: the documents stay where they are -> press: what was published beside it is in the item's own folder on this PC
# PERTURBED: a document of the user's is written over -> clean: a document with a line of the user's own is kept, and the new one stays in the Updates folder
# PERTURBED: a file this lane put there itself is taken for the user's -> clean: ...and the next version's documents replace the ones this lane put there
# PERTURBED: what the user filled in is written over -> press: what was filled in on this PC is kept, with the new version's texts
# PERTURBED: a drop is recorded as its project's release -> press: no project's name is written down for bytes nobody knows it to have published (kstuff)
# PERTURBED: an archive this app made states its checksum -> press: an app folder goes the same way, and no checksum of this app's archive is written down
# PERTURBED: the drop stays after its press -> press: one press, and the Updates folder is empty
# PERTURBED: a failed press empties the folder -> press: a delivery that failed leaves everything where it is
# PERTURBED: a console that is off keeps the drop -> press: for a console that is off it is owed, and the folder is empty all the same
# PERTURBED: what is owed forgets a file nobody publishes -> press: ...and goes there by itself from the item's own folder
# PERTURBED: a file beside it is removed unproven -> clean: what was not used stays, and is said
# PERTURBED: a drop goes while a console is still behind -> clean: nothing goes while a console of its platform is behind it
# PERTURBED: what a closed app left is never looked at -> press: the app closed right after the copy: the next start empties the folder
# PERTURBED: a drop for both consoles stays for the one that never had it -> press: one press finishes a release for both consoles
# PERTURBED: the drop route without the mark -> drop: an unmarked request, another site's and a page without an address store nothing
# PERTURBED: a path may climb out of its batch -> drop: a path that is none, a batch that is none and a missing length store nothing
# PERTURBED: files missing is not noticed -> drop: a drop that did not arrive whole is said by the name of what was dropped, nothing is pressed and nothing of it is kept
# PERTURBED: an older file dropped on the panel goes -> drop: an older file changes nothing, and is taken away again
# PERTURBED: the very bytes are sent again -> drop: what the console has already is not sent again (by its bytes alone)
# PERTURBED: a payload nobody knows gets no tile -> drop: a payload nobody knows gets its tile
# PERTURBED: a dropped file with no version waits for a better one -> drop: one that says no version goes, because a person put it there
# PERTURBED: the files of one release are drops of their own -> drop: the files of one release are one drop
# PERTURBED: a file an item places is opened as an archive -> read: a file an item places as it is is that item's, an archive too
# PERTURBED: what an archive was opened into is trusted when it is gone -> read: what an archive held is read again when what it was opened into is gone
# PERTURBED: a drop on the panel is its project's release for ever -> release: a drop on the panel that stayed is a file like any other - the project's newer release is the one, listed and pressed
# PERTURBED: a file with no version beats what a console has -> release: one that says no version is no release for a console that has the item
# PERTURBED: the archive made of an app folder is kept -> press: the archive this app made of an app folder is not kept beside the app
# PERTURBED: an install row of a drop's press is not its end -> press: an app's archive that says no version leaves the folder once the app is on the console
# PERTURBED: an app opened from a file with no version is not proven -> press: an app's archive that says no version leaves the folder once the app is on the console
# PERTURBED: a file for a console nobody has keeps the drop -> press: with one console set up, a release with a file for each console leaves the folder
# PERTURBED: a press reads every file in the folder -> press: a press waits for no other file, and opens none it was not shown
# PERTURBED: a drop on the panel reads every file in the folder -> press: ...nor does a drop on the panel
# PERTURBED: a refused drop is named in English -> drop: a drop that did not arrive whole is said by the name of what was dropped, nothing is pressed and nothing of it is kept
# PERTURBED: a refused drop is kept for a day -> drop: a drop that did not arrive whole is said by the name of what was dropped, nothing is pressed and nothing of it is kept
# PERTURBED: a backup in a dropped folder is refused -> drop: a file being written or a backup in what is dropped is left out, and the rest goes
# PERTURBED: a file still being written in a batch refuses it -> drop: ...and so is one that something else is still writing there
# PERTURBED: loose files go with a drop on the panel -> drop: what lay in the Updates folder before is never part of a drop on the panel
# PERTURBED: a stored payload is named after the Updates folder -> drop: a payload nobody knows keeps the name it was dropped with
# PERTURBED: two things that can be used are one drop -> drop: two things that can be used, picked at once with a document, are each a drop of their own - neither is lost
# PERTURBED: a dotted name is put in as it is -> drop: a file whose name begins with a dot is read like any other, and does not stay
# PERTURBED: a system file that is dropped is kept -> drop: a system file alone is nothing to use, and nothing of it stays
# PERTURBED: an item's helper dropped with it is a drop of its own -> drop: a file an item does not work without, dropped with it, is that item's - never a tile of its own
# PERTURBED: an item's helper gets a tile -> drop: ...and dropped alone it is no tile either
# PERTURBED: a waiting drop says no name -> drop: for a console that is off it goes there by itself
# PERTURBED: everything opened of an archive goes -> clean: an archive with a file in it that was not used stays, and is said
# PERTURBED: a pressed file is never looked at again -> clean: the same file put back later is looked at again
# PERTURBED: a drop nothing was taken of is counted -> clean: a drop nothing could be taken of is no news
# PERTURBED: a drop nothing was taken of is written down -> clean: a drop nothing could be taken of is no news
# PERTURBED: a link in a drop is followed -> clean: a link in a drop is not followed, and no folder outside the Updates folder goes
# PERTURBED: a press right after the start reads every file -> press: ...also right after the app has started: a press, a drop on the panel and its own row read no other file
# PERTURBED: a row the last run left reads no drop -> press: ...and the next start finishes the press
# PERTURBED: a drop's word counts for any row -> release: ...and so it is for a download to this PC alone, made after it
# PERTURBED: the list asks only its own console whether one has the item -> release: ...for the list of every console of its platform, as for the press that puts it on each one that has it
# PERTURBED: a drop with nothing stored is refused by no name -> drop: a drop that did not arrive whole is said by the name of what was dropped, nothing is pressed and nothing of it is kept
# PERTURBED: a drop the tidy copied is judged by what it was read with -> clean: a drop the tidy put into its item's folder itself leaves the Updates folder in that same look
# PERTURBED: a row the last run left reads every file -> press: ...and started again by the next run it reads the drop its press was made on, and waits for no other file
# PERTURBED: a press does not write down which drop it was made on -> press: ...and the next start finishes the press
# PERTURBED: a file nobody can rank for a console nobody has keeps the drop -> press: ...also when the file for the console nobody has set up says no version, and this PC has that item already
# PERTURBED: what is left of a used drop for a console nobody has is said as that console's -> clean: what is left of a drop that was used, for a console nobody has set up and older than this PC's, is said as left
# PERTURBED: what is left of a used drop older than this PC's is not said -> clean: ...and so is what is left that is older than this PC's, for a console that is set up
# PERTURBED: (4.0.3) a press that names a console reaches another that has the item -> drop: ...and one with a newer version goes to the console it was dropped for alone - the other keeps its own
# PERTURBED: (4.0.3) a drop on one console's panel pressed for every console of its platform -> drop: one that says no version goes to the console it was dropped for, and to no other that has the item
# PERTURBED: a helper put in by hand beside its item is a drop of its own -> press: a file an item does not work without, put in by hand beside it, goes with it and leaves the folder with it
# PERTURBED: a press does not read the helper beside its drop -> press: ...also when the next start finishes its press
# PERTURBED: another item's helper dropped with one is not said -> drop: ...and dropped with another item it is said as its own item's
# PERTURBED: a helper dropped with a payload of the person's own is not said -> drop: ...and dropped with a payload of the person's own it is said as its own item's too
# PERTURBED: a helper dropped alone is said twice -> drop: ...and dropped alone it is no tile either
# PERTURBED: a drop with only a helper says something more -> drop: ...and dropped alone it is no tile either
# PERTURBED: a helper beside an archive is not looked for -> press: ...also beside an archive that holds the item, with more in it
# PERTURBED: a dropped payload goes by its person's name, not by its project's for these bytes -> real: ...and called otherwise, it goes by the name its maker gives it, in place of the older one
# PERTURBED: a dropped payload goes by its person's name, not by its entry's one name -> drop: a payload called otherwise than its project calls it replaces the older copy on this PC in place, as an update from its page does
# PERTURBED: an archive made of an app folder outlives its row -> drop: an app folder dropped on the panel leaves nothing of itself in the Updates folder, whatever else lies there
# PERTURBED: a made archive stays while anything lies in the folder -> clean: ...and so does an archive made of an app folder that no row is copying, whatever else lies in the folder
# PERTURBED: a made archive is taken away while its row copies it -> clean: ...but one a row is copying stays until that row has ended
# PERTURBED: only the very file pressed ends with its press -> drop: a file that says no version, put in by hand and then dropped on the panel as its note says, leaves the folder with the drop
# PERTURBED: a press the console's shop refuses says it is on its way -> real: ...dropped on the panel of a console whose shop is too old for it, it is refused at once, and stays for when the shop is new
# PERTURBED: a row made of what a drop owes forgets the person's word -> press: one that says no version, dropped on the panel of a console that is off, is what goes there when it is on - and the folder is empty
# PERTURBED: what a drop owes a console is written down without the person's word -> press: one that says no version, dropped on the panel of a console that is off, is what goes there when it is on - and the folder is empty
# PERTURBED: the person's word outlives a failed delivery -> release: ...and so it is for what its press still owes that console, once the delivery failed there
# PERTURBED: a helper that is no payload is nothing this app knows -> list: ...also one that is no payload
# PERTURBED: a helper put in by hand goes with a drop on the panel -> drop: ...and one put in by hand stays where it is when its item is dropped on the panel
# PERTURBED: a file an item places is that item's by its name alone -> read: ...but one by its name alone, without what proves it that item's, is not offered
# PERTURBED: a copy of a payload of the person's own is never taken away -> drop: ...and so does a payload of the person's own, once the same file dropped on the panel has its tile
# PERTURBED: a payload of the person's own is not looked for by its bytes -> drop: ...and so does a payload of the person's own, once the same file dropped on the panel has its tile
# PERTURBED: a copy of a payload of the person's own is not proven -> drop: ...and so does a payload of the person's own, once the same file dropped on the panel has its tile
# PERTURBED: the kept note counts files -> clean: what was not used stays, and is said
# PERTURBED: a row that sends what was dropped takes a press for another console -> drop: ...and a press of the list for another console, made just after it or just before, is a row of its own
# PERTURBED: a drop's press joins a row that is no drop's -> drop: ...and a press of the list for another console, made just after it or just before, is a row of its own
# PERTURBED: every press is the person's word -> drop: ...while two presses of the list, for two consoles, are one row as ever
# PERTURBED: a press with no word that joined a drop's row leaves it the drop's -> drop: ...but a press of the list for that same console, made after it, is the newest
# PERTURBED: any entry's word counts for any row -> drop: two that say no version, each dropped on the panel of a PS5 of its own, go each where it was dropped
# PERTURBED: a console that did not answer is judged by its last answer -> real: ...and dropped while that console is off, it goes there by itself when it is on
# PERTURBED: a unit with no checksum ends others of its size -> drop: ...and an app folder of the same size put in by hand for another app stays, with its row
# PERTURBED: the tidy never lets go of the archive it made -> clean: ...and so does an app folder - with nothing it made of it left behind
# PERTURBED: a row never says whose archive it makes -> drop: ...and what is made of it stays while its row copies it, whoever looks at the folder then
# PERTURBED: any project's name for these bytes is the item's -> real: ...and one nobody knows yet goes by the name this PC's copy goes by
# PERTURBED: a payload nobody names goes by the person's name -> real: ...and one nobody knows yet goes by the name this PC's copy goes by
# PERTURBED: a payload's own version does not take the place of the one in its name -> read: a payload's own version takes the place of the one in the name it goes by
# PERTURBED: a version is written with a v whatever the name does -> read: a payload's own version takes the place of the one in the name it goes by
# PERTURBED: a payload that says no version keeps a v in its name -> read: a payload's own version takes the place of the one in the name it goes by
# PERTURBED: a payload that says no version keeps the one in its name -> read: a payload's own version takes the place of the one in the name it goes by
# PERTURBED: a payload's type is the name's, not the file's -> read: a payload's own version takes the place of the one in the name it goes by
# PERTURBED: a press for a console that is off joins a drop's row -> drop: ...and so is a press of the list for another console that is off: the drop goes where it was dropped, and that console is owed its own
# PERTURBED: an app folder put in by hand never ends with the same one dropped on the panel -> drop: ...and so does an app folder that says no version, put in by hand and then dropped on the panel - but not one with a file more
# PERTURBED: the end of one press ends every file of the folder -> drop: ...but the end of one press ends no other file of the folder
# PERTURBED: another build of a project takes the name of the one this PC holds -> drop: a payload of another build of its project never takes the name of the build this PC holds, and keeps the one it has
# PERTURBED: only the dropped file's name says a build its project publishes -> drop: a payload of another build of its project never takes the name of the build this PC holds, and keeps the one it has
# PERTURBED: only this PC's copy's name says a build its project publishes -> drop: a payload of another build of its project never takes the name of the build this PC holds, and keeps the one it has
# PERTURBED: known-versions does not say which builds a project publishes -> drop: a payload of another build of its project never takes the name of the build this PC holds, and keeps the one it has
# PERTURBED: the entry's asset does not say which build it publishes -> drop: a payload of another build of its project never takes the name of the build this PC holds, and keeps the one it has
# PERTURBED: a PS4 .bin goes by the person's name -> drop: a payload called otherwise than its project calls it replaces the older copy on this PC in place, as an update from its page does
# PERTURBED: a helper's bytes are looked for among the person's own -> list: ...also one whose very bytes are a payload of the person's own on this PC: it stays, and is said as its item's
# PERTURBED: a row's words count also when anything else is its -> release: ...and so it is for what its press still owes that console, once the delivery failed there
# PERTURBED: a refusal on one console of two stops the drop for both -> drop: ...and one for two consoles of its platform, where the shop on one is too old for it, goes to the other
# PERTURBED: a dropped build is told by the name it was given -> firmware: a build nobody can tell is used nowhere, and the list says why
# PERTURBED: a build nobody can tell is taken for the entry's first -> firmware: a build nobody can tell is used nowhere, and the list says why
# PERTURBED: a console's list takes a drop of other firmware -> firmware: ...the 13.60 console's never, and says why
# PERTURBED: no note says a drop is of other firmware -> firmware: ...the 13.60 console's never, and says why
# PERTURBED: a list press puts a drop on a console it is not made for -> firmware: a press of the 14.42 console's row puts it on that console alone
# PERTURBED: a drop on the panel goes to a console it is not made for -> firmware: dropped on the 13.60 console's panel it is refused
# PERTURBED: a drop on the panel names no console it may not reach -> firmware: ...dropped on the 14.42 console's, it goes there alone
# PERTURBED: a drop stays for a console it is not made for -> firmware: a drop that is on every console it is made for leaves the Updates folder
# PERTURBED: the newest drop of an item, whatever its firmware -> firmware: with both builds in the folder, each console's list offers the one made for it
# PERTURBED: a build of several lands under the entry's one name here -> firmware: a drop that is on every console it is made for leaves the Updates folder, into its item's own folder here
# PERTURBED: one build of several is looked for in the item's one file here -> firmware: one build of several is found in its own file here, also before the next look
# PERTURBED: the tidy copies the newest drop of an item, whichever it was asked about -> firmware: ...and so do both builds of one release, each in a file of its own here
# PERTURBED: a console that has not said gets a drop of a build per firmware -> firmware: a console that has not said its firmware gets no drop of a build per firmware
# PERTURBED: a press takes the newest drop, whatever console it is for -> firmware: a press of the 13.60 console's row, the 14.xx build lying there, fetches the project's kstuff.elf for it
# PERTURBED: a press is barred by the newest drop of its item -> firmware: both builds in the Updates folder - a press of the 13.60 console's row puts its own build on it alone
# PERTURBED: a drop on the panel is barred by another drop of its item -> firmware: kstuff-14xx.elf dropped on the panel for both 14.42 consoles goes to both
# PERTURBED: a Queue row takes a drop made for one of its consoles -> firmware: two presses for a 13.60 and a 14.42 console that join one Queue row never put one console's build on the other
# PERTURBED: a press bars no console that has not said for a build per firmware -> firmware: a console that has not said its firmware gets no drop of a build per firmware from a press of another's row
# PERTURBED: a press bars no other console that has not said for a file with a range -> firmware: a file with a range goes to a console that has not said its firmware by a press of its own only
# PERTURBED: a drop on the panel bars no other console that has not said for a file with a range -> firmware: a file with a range dropped on the panel of a console that has not said goes there alone
# PERTURBED: a file with a range goes to every console that has not said -> firmware: a file with a range goes to a console that has not said its firmware by a press of its own only
# PERTURBED: a range is said as it is written in the panel's answer -> firmware: dropped on the 13.60 console's panel it is refused
# PERTURBED: a range is said as it is written in the list's note -> firmware: ...with the range in words
# PERTURBED: a range is said as it is written in a press's step -> firmware: both builds in the Updates folder - a press of the 13.60 console's row puts its own build on it alone
# PERTURBED: a drop of one build is the entry's first item's, also where this PC holds that build's own -> firmware: both builds here - each console's list has one Kstuff-NG row
# PERTURBED: one build of several lands here under the entry's one name -> firmware: ...its press puts it on the 14.42 console alone, and here it lands as kstuff-14xx.elf
# PERTURBED: a drop newer than fw_upto is judged by the range it outlived -> fw403: a drop newer than the release its entry's range was read from is offered to a 14.42 console, as in 4.0.1
# PERTURBED: a system-layer drop past fw_upto is unknown too -> fw403: ...but a system-layer drop past it is not: its last proven range holds, and the list says why
# PERTURBED: fw_upto lifts the range of the release it was read from -> fw403: ...one of the release the range was read from is not offered, and the list says why
# PERTURBED: a dropped payload carries no firmware range (4.0.3) -> elnino: the El Nino autoloader installer put into the Updates folder is its entry's, v1.0.6, made for 14.00 to 14.42 (4.0.3)
# PERTURBED: a 13.60 console's list takes the El Nino installer (4.0.3) -> elnino: ...offered as new on the 14.42 console's list alone, and the 13.60 one's says for which firmware it is made (4.0.3)
# PERTURBED: the El Nino installer stays in the Updates folder after its press (4.0.3) -> elnino: ...its press puts it on the 14.42 console alone, and it leaves the Updates folder for its item's own folder here (4.0.3)
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
os.environ["PMS_TEST_MODE"] = "1"
for _k in ("PMS_PAYLOAD_SRC", "PMS_ALLOW_MIGRATION"):
    os.environ.pop(_k, None)
WORK = tempfile.mkdtemp(prefix="pms-updates-")
os.environ["PMS_SYSTEM_DRIVE"] = os.path.join(WORK, "drive")
os.makedirs(os.environ["PMS_SYSTEM_DRIVE"])
sys.path.insert(0, COMPANION)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "fixtures"))

# (the label, as in the PERTURBED line; the module; its text; what stands there instead)
PERTURB = [
    ("Updates not in the main tree", "pcfolders", "for p in PLAT_DIRS]) + (UPDATES_DIR,)\n", "for p in PLAT_DIRS])\n"),
    ("a file that has just changed is read", "updates", "                        x[\"still\"] = True\n", "                        pass\n"),
    ("an archive in the download's own name is a drop", "updates",
     "                if n.startswith(\".\") or _arriving(n) or _junk(n)", "                if n.startswith(\".\") or _junk(n)"),
    ("a project's whole release is not opened", "updates", "        return self._open(cfg, path)\n", "        return {\"kind\": \"other\"}\n"),
    ("the console's name on a folder counts more than the bytes", "updates",
     "        p = u.get(\"con\") or (list(found)[0]", "        p = x[\"hint\"] or u.get(\"con\") or (list(found)[0]"),
    ("a folder's name does not say the console", "updates", "or P.named_console(name) or x[\"hint\"]\n", "or P.named_console(name)\n"),
    ("a day is taken for a version", "updates", "    return \"\" if re.match(r\"20\\d\\d(?!\\d)\", v) else v", "    return v"),
    ("a test build read as the release it comes before", "updates",
     "(?:[-._](?:alpha|beta|rc|pre|preview|dev|test|fix|hotfix)[-._]?\\d*)*)\"\n", ")\"\n"),
    ("a retired project's file is its successor's update", "updates", "            if old:\n                new = pays", "            if False:\n                new = pays"),
    ("the drop beats any release", "updates", "        if c == 0 or (tag and c != 1 and not word):\n", "        if False:\n"),
    ("the project's own file is downloaded all the same", "updates",
     "                mine = dict(a, here=u[\"path\"], here_sha=u[\"sha\"], drop=True)\n", "                mine = dict(a)\n"),
    ("a file nobody can rank is an update by itself", "updates",
     "        if not v and not word and (it.get(\"have\") is not False or held):\n            return rel ", "        if False:\n            return rel "),
    ("a length alone proves it although the versions differ", "updates", "(a.get(\"digest\") or c in (0, None)) and ", ""),
    ("an item nobody publishes has no row", "server",
     "not payload_engine.carried_here(it) and id(it) not in dropped:\n                continue", "not payload_engine.carried_here(it):\n                continue"),
    ("a console that never had it has no row", "server",
     "            if not _wanted(it) and id(it) not in dropped:\n", "            if not _wanted(it):\n"),
    ("the page is not told that the folder changed", "server",
     "        state_sig += (\"|\" + drops_sig) if drops_sig else \"\"\n", ""),
    ("the documents stay where they are", "updates", "        if not u.get(\"beside\"):\n            return 0\n", "        return 0\n"),
    ("a document of the user's is written over", "updates",
     "                    if body is None and os.path.exists(dest) and not (\n", "                    if False and not (\n"),
    ("a file this lane put there itself is taken for the user's", "updates",
     "                            note.get(rel) == P.sha256_cached(dest) or P._published(dest, rel, kv)\n",
     "                            P._published(dest, rel, kv)\n"),
    ("what the user filled in is written over", "updates", "        if not P._merges(it, name):\n            return dest, None\n", "        return dest, None\n"),
    ("a drop is recorded as its project's release", "server",
     "        if rel.get(\"unproven\"):                                 #", "        if False:                                 #"),
    ("an archive this app made states its checksum", "updates",
     "size=os.path.getsize(out), digest=\"\")\n", "size=os.path.getsize(out), digest=\"sha256:\" + P.sha256(out))\n"),
    ("the drop stays after its press", "server", "            if d.clean(srv.cfg, x):\n", "            if False:\n"),
    ("a failed press empties the folder", "server",
     "            sure = not owed.get(\"fails\") and owed.get(\"why\") != \"again\" and (not",
     "            sure = (not"),
    ("a console that is off keeps the drop", "server", "            return \"there\" if sure else \"open\"\n", "            return \"open\"\n"),
    ("what is owed forgets a file nobody publishes", "server",
     "        if (body.get(\"_job\") and body.get(\"deliver\") and not drop and not self._pl_published(it)\n", "        if (False\n"),
    ("a file beside it is removed unproven", "updates",
     "            if same and (arc is not None or self._proven(cfg, x, p, rel)) and self._gone(cfg, p):\n",
     "            if same and self._gone(cfg, p):\n"),
    ("a drop goes while a console is still behind", "server", "        if \"open\" in words:\n            return \"open\"\n", ""),
    ("what a closed app left is never looked at", "server", "    srv.__dict__[\"_pl_drops_at\"] = now\n    threading.Thread(",
     "    srv.__dict__[\"_pl_drops_at\"] = now\n    return True\n    threading.Thread("),
    ("a drop for both consoles stays for the one that never had it", "server",
     "            if quick or not self._pl_drop_file(u):\n", "            if True:\n"),
    ("the drop route without the mark", "server", "        gate = self._drop_gate()\n        if gate:\n            return self._add_say(403, gate, drain)\n", ""),
    ("a path may climb out of its batch", "server", "        parts = [add_safe_name(x) for x in path.split(\"/\")]\n", "        parts = path.split(\"/\")\n"),
    ("files missing is not noticed", "updates", " or (files is not None and len(rows) != files):\n", ":\n"),
    ("an older file dropped on the panel goes", "server",
     "            return \"older\", newer\n", "            return \"update\", newer\n"),
    ("the very bytes are sent again", "server",
     "        if u[\"sha\"] and str(held.get(\"sha\") or \"\").lower() == u[\"sha\"]:\n            return \"same\", there or v\n", ""),
    ("a payload nobody knows gets no tile", "server", "        for o in own:\n", "        for o in ():\n"),
    ("a dropped file with no version waits for a better one", "updates",
     "                rows.append(x)\n        with self.lock:\n            here = set()\n",
     "                x[\"word\"] = False\n                rows.append(x)\n        with self.lock:\n            here = set()\n"),
    ("the files of one release are drops of their own", "updates",
     "            if bears and len([t for t in bears if t not in helps]) <= 1 and (len(bears) < len(tops) or (helps and len(helps) < len(bears))):\n",
     "            if False:\n"),
    ('a file an item places is opened as an archive', 'updates',
     "        if key:\n            return {\"kind\": \"file\"",
     "        if key and not kind.startswith(\"archive_\"):\n            return {\"kind\": \"file\""),
    ('what an archive was opened into is trusted when it is gone', 'updates',
     "        return None if hit[1].get(\"kind\") == \"arc\" and not os.path.isdir(hit[1].get(\"at\") or \"\") else hit[1]\n",
     "        return hit[1]\n"),
    ("a drop on the panel is its project's release for ever", 'updates',
     "        word = bool(u[\"word\"] and u.get(\"own\"))\n",
     "        word = bool(u[\"word\"])\n"),
    ('a file with no version beats what a console has', 'updates',
     "(it.get(\"have\") is not False or held):\n",
     "it.get(\"have\") is not False:\n"),
    ('the archive made of an app folder is kept', 'payloads',
     "        if not on_other_drive and packed:\n",
     "        if False:\n"),
    ("an install row of a drop's press is not its end", 'server',
     "                    d.kids[c] = (t[\"_drop\"], kids)\n",
     "                    pass\n"),
    ('an app opened from a file with no version is not proven', 'updates',
     " or self._opened_beside(lp, u))\n",
     ")\n"),
    ('a file for a console nobody has keeps the drop', 'server',
     "in_folder(srv.cfg, u) else \"fresh\"\n",
     "in_folder(srv.cfg, u) else \"open\"\n"),
    ('a press reads every file in the folder', 'server',
     "        self._pl_drop_scan(None if names else 0, names or (), False)\n",
     "        self._pl_drop_scan(None if job else 2.0)\n"),
    ('a drop on the panel reads every file in the folder', 'server',
     "self._pl_drop_scan(None, names)",
     "self._pl_drop_scan(None)"),
    ('a refused drop is named in English', 'server',
     "add_answer(\"phb_drop_broken\", {\"file\": first}, ok=False",
     "add_answer(\"phb_drop_broken\", {\"file\": \"What was dropped\"}, ok=False"),
    ('a refused drop is kept for a day', 'updates',
     "            self.forget_batch(cfg, batch)\n            return None\n",
     "            return None\n"),
    ('a backup in a dropped folder is refused', 'server',
     "        if skip:\n            return self._add_say(200, {\"ok\": True, \"skipped\": True}, drain)\n",
     ""),
    ('a file still being written in a batch refuses it', 'updates',
     "        rows = [r for r in rows if not working(r[1])]\n",
     ""),
    ('loose files go with a drop on the panel', 'updates',
     "            rest = [n for n in files if n not in main and not word(n)] if len(main) == 1 and not word(main[0]) else []\n",
     "            rest = [n for n in files if n not in main] if len(main) == 1 else []\n"),
    ('a stored payload is named after the Updates folder', 'server',
     "            name = x[\"named\"] if x.get(\"named\") and o[\"path\"] == x[\"tops\"][0] else o[\"name\"]\n",
     "            name = o[\"name\"]\n"),
    ("two things that can be used are one drop", "updates", "len([t for t in bears if t not in helps]) <= 1 and ", ""),
    ("a dotted name is put in as it is", "updates", "os.path.join(root, t.lstrip(\".\"))", "os.path.join(root, t)"),
    ("a system file that is dropped is kept", "updates",
     "        gone = [r for r in rows if _junk(r[1].split(\"/\", 1)[0]) or not r[1].split(\"/\", 1)[0].strip(\".\")]\n",
     "        gone = []\n"),
    ("an item's helper dropped with it is a drop of its own", 'updates',
     "(helps and len(helps) < len(bears))",
     "False"),
    ("an item's helper gets a tile", 'updates',
     "        if whose:\n            row.update(why=\"phb_drop_helper\"",
     "        if False:\n            row.update(why=\"phb_drop_helper\""),
    ('a waiting drop says no name', 'server',
     "            why = {\"q_owed_off\": \"phb_drop_waits\", \"q_owed_no_console\": \"phb_drop_waits_setup\"}.get((later or {}).get(\"say\"))\n",
     "            why = None\n"),
    ('everything opened of an archive goes', 'updates',
     "            bad = [q for q, r, _s in arc[2] if not self._proven(cfg, x, q, r)] if arc else []\n",
     "            bad = []\n"),
    ('a pressed file is never looked at again', 'updates',
     "                self.ended.discard(self.key(u))\n",
     "                pass\n"),
    ('a drop nothing was taken of is counted', 'server',
     "            if d.clean(srv.cfg, x):\n                n += 1\n",
     "            d.clean(srv.cfg, x)\n            n += 1\n"),
    ('a drop nothing was taken of is written down', 'updates',
     "        if gone:\n            self._say(",
     "        if True:\n            self._say("),
    ('a link in a drop is followed', 'updates',
     "            dn[:] = [d for d in dn if not _linked(os.path.join(dp, d))]",
     "            pass"),
    ('a press right after the start reads every file', 'server',
     "        self._pl_drop_scan(None if names else 0, names or (), False)\n",
     "        self._pl_drop_scan(None, None, False) if not d._facts else self._pl_drop_scan(None if names else 0, names or (), False)\n"),
    ('a row the last run left reads no drop', 'server',
     "            names = pl_owed_drops(srv, it)",
     "            names = set()"),
    ("a drop's word counts for any row", 'server',
     '            mine = said | set(k for k, j in d.going.items() if alone and j in ("", str(job))) if job else set()\n',
     '            mine = said | set(k for k in d.going if alone) if job else set()\n'),
    ('the list asks only its own console whether one has the item', 'server',
     "held=bool((_ch.get(id(it)) or {}).get(\"held\")) or bool(",
     "held=bool((_ch.get(id(it)) or {}).get(\"held\")) or False and bool("),
    ('a drop with nothing stored is refused by no name', 'server',
     "        if names == [] or (not names and not first):\n",
     "        if names == [] or (not names and files == 0 and not first):\n"),
    ('a drop the tidy copied is judged by what it was read with', 'server',
     "            if x.get(\"copied\"):\n",
     "            if False:\n"),
    ('a row the last run left reads every file', 'server',
     "            names = pl_owed_drops(srv, it)",
     "            self._pl_drop_scan(None); names = pl_owed_drops(srv, it)"),
    ('a press does not write down which drop it was made on', 'server',
     "    drop = pl_drops_pressed(srv, it)",
     "    drop = {}"),
    ("a file nobody can rank for a console nobody has keeps the drop", 'server',
     "            if w == \"fresh\" and u[\"plat\"] not in mine and not d.release(",
     "            if False and u[\"plat\"] not in mine and not d.release("),
    ("what is left of a used drop for a console nobody has is said as that console's", 'server',
     "(x[\"kept\"] and all(unused(u) for u in x[\"units\"]))",
     "(x[\"kept\"] and not x[\"units\"])"),
    ("what is left of a used drop older than this PC's is not said", 'server',
     "    return u[\"plat\"] not in mine or self._pl_newer_here(",
     "    return u[\"plat\"] not in mine or False and self._pl_newer_here("),
    ("(4.0.3) a press that names a console reaches another that has the item", 'server',
     "            if not (everyone or fid == named_fid or fid in also):\n                continue\n",
     "            if False:\n                continue\n"),
    ("(4.0.3) a drop on one console's panel pressed for every console of its platform", 'server',
     "            cons = [fid] if fid in here and p == plat else [",
     "            cons = [fid] if False else ["),
    ("a helper put in by hand beside its item is a drop of its own", 'updates',
     "        self._join(rows)\n",
     ""),
    ("a press does not read the helper beside its drop", 'updates',
     "set([u[\"drop\"]] + list(u.get(\"with\") or []))",
     "set([u[\"drop\"]])"),
    ("another item's helper dropped with one is not said", 'server',
     "        for o in helpers:\n",
     "        for o in ():\n"),
    ("a helper dropped with a payload of the person's own is not said", 'server',
     "        helpers = d.stray_helpers(x)\n",
     "        helpers = d.stray_helpers(x) if x[\"units\"] else []\n"),
    ("a helper dropped alone is said twice", 'server',
     "o.get(\"why\") and not (helped and o.get(\"helper\"))",
     "o.get(\"why\")"),
    ("a drop with only a helper says something more", 'server',
     "            if o is None and not helped:\n",
     "            if o is None:\n"),
    ("a helper beside an archive is not looked for", 'updates',
     "files = ((u[\"inner\"][1] if u.get(\"inner\") else []) + [f for f in x[\"files\"] if all(f[0] != a[0] for a in x[\"arcs\"])]) if x else []",
     "files = (u[\"inner\"][1] if u.get(\"inner\") else x[\"files\"]) if x else []"),
    ("a dropped payload goes by its person's name, not by its project's for these bytes", 'updates',
     "            if rec.get(\"asset\") and str(rec.get(\"from\") or \"\")",
     "            if False and rec.get(\"asset\") and str(rec.get(\"from\") or \"\")"),
    ("a dropped payload goes by its person's name, not by its entry's one name", 'updates',
     "            if it.get(\"file_as\"):\n                return os.path.basename(",
     "            if False:\n                return os.path.basename("),
    ("an archive made of an app folder outlives its row", 'server',
     "    d.done_with(srv.cfg, str(t.get(\"id\") or \"\"))         # (the archive made of an app folder for it)\n",
     ""),
    ("a made archive stays while anything lies in the folder", 'updates',
     "(old and now - os.stat(p).st_mtime < old):\n",
     "(old and now - os.stat(p).st_mtime < old) or (not old and rows and n.lower().endswith(\".zip\")):\n"),
    ("a made archive is taken away while its row copies it", 'updates',
     "            used.update(os.path.normcase(p + e) for p in self.made for e in (\"\", \".part\"))\n",
     "            pass\n"),
    ("only the very file pressed ends with its press", 'updates',
     '        same = [self.key(u) for u in rows if self._ident(u["path"]) == mine]\n',
     '        same = []\n'),
    ("a press the console's shop refuses says it is on its way", 'server',
     "            if todo and all(stop):\n",
     "            if False:\n"),
    ("a row made of what a drop owes forgets the person's word", 'server',
     "        said, alone = pl_owed_words(srv, job) if job else (set(), True)\n",
     "        said, alone = set(), True\n"),
    ("what a drop owes a console is written down without the person's word", 'server',
     "    return dict({\"drop\": names}, **({\"word\": word} if word else {}))\n",
     "    return {\"drop\": names}\n"),
    ("the person's word outlives a failed delivery", 'server',
     "    return bool(e.get(\"word\")) and not e.get(\"fails\")\n",
     "    return bool(e.get(\"word\"))\n"),
    ("a helper that is no payload is nothing this app knows", 'updates',
     "            if f[\"kind\"] == \"other\" and not f.get(\"why\"):\n                self._helper(row, curated)\n",
     ""),
    ("a helper put in by hand goes with a drop on the panel", 'updates',
     "                if x is y or x[\"word\"] or x[\"reading\"]",
     "                if x is y or x[\"reading\"]"),
    ("a file an item places is that item's by its name alone", 'updates',
     "        key = key if key and P._marker_in(path, str((pays.get(key) or {}).get(\"marker\") or \"\")) else \"\"\n",
     ""),
    ("a copy of a payload of the person's own is never taken away", 'server',
     "            if not (d.copies(x) or (x[\"units\"]",
     "            if not ((x[\"units\"]"),
    ("a payload of the person's own is not looked for by its bytes", 'updates',
     "                u[\"same\"] = next((i for i in rows",
     "                u[\"same\"] = None and next((i for i in rows"),
    ("a copy of a payload of the person's own is not proven", 'updates',
     "        if same is not None:\n            return _same_file(",
     "        if False:\n            return _same_file("),
    ("the kept note counts files", 'server',
     "\"{file} stays in the Updates folder - files in it that were not used: {n}\"",
     "\"{file} was left in the Updates folder - {n} files in it were not used\""),
    ('a row that sends what was dropped takes a press for another console', 'server',
     '                and (cons <= set(t["_word"]) if t.get("_word") else not word))\n',
     '                and (not word if t.get("_word") else not word))\n'),
    ("a drop's press joins a row that is no drop's", 'server',
     '(cons <= set(t["_word"]) if t.get("_word") else not word))',
     '(cons <= set(t["_word"]) if t.get("_word") else True))'),
    ("every press is the person's word", 'server',
     ' if all(_pl_said(e) for e in es) else ()\n',
     ' if True else ()\n'),
    ("a press with no word that joined a drop's row leaves it the drop's", 'server',
     'd.going.items() if alone and j in ("", str(job)))',
     'd.going.items() if j in ("", str(job)))'),
    ("any entry's word counts for any row", 'server',
     '        es = [e for e in pl_owed(srv).values() if e.get("press") in marks]\n',
     '        es = [e for e in pl_owed(srv).values() if e.get("press") in marks or e.get("word")]\n'),
    ('a console that did not answer is judged by its last answer', 'server',
     'if ctx is None or ctx[2] is None or ctx[2].get("answered", True) is False:',
     'if ctx is None or ctx[2] is None:'),
    ('a unit with no checksum ends others of its size', 'updates',
     '                out.append((rel, P.sha256_cached(p)))\n',
     '                out.append((rel, ""))\n'),
    ('the tidy never lets go of the archive it made', 'server',
     '            d.done_with(srv.cfg, job)                    # (the archive made of an app folder for this copy)\n',
     '            pass\n'),
    ('a row never says whose archive it makes', 'server',
     '        self._drop_job = str(job or "")',
     '        self._drop_job = ""'),
    ("any project's name for these bytes is the item's", 'updates',
     '            if rec.get("asset") and str(rec.get("from") or "").strip().lower() == str(it.get("repo") or "").strip().lower():\n',
     '            if rec.get("asset"):\n'),
    ("a payload nobody names goes by the person's name", 'updates',
     '            if it.get("file") and (P._build_stem(it["file"])',
     '            if False and (P._build_stem(it["file"])'),
    ("a payload's own version does not take the place of the one in its name", 'updates',
     '    if m is not None:\n        new = ',
     '    if False:\n        new = '),
    ('a version is written with a v whatever the name does', 'updates',
     '("v" if m.group(0)[:1] in "vV" else "")',
     '("v")'),
    ('a payload that says no version keeps a v in its name', 'updates',
     '+ str(ver).lstrip("vV")) if ver else ""\n',
     '+ str(ver).lstrip("vV")) if True else ""\n'),
    ('a payload that says no version keeps the one in its name', 'updates',
     ' if new else stem[:m.start()].rstrip(" ._-") + stem[m.end():]\n',
     ' if new else stem\n'),
    ("a payload's type is the name's, not the file's", 'updates',
     '    return stem + (ext.lower() or own)\n',
     '    return stem + own\n'),
    ("a press for a console that is off joins a drop's row", 'server',
     '    cons |= set(str(o.get("fid") or "") for o in owes or [])      # (a console that is off is the press\'s as well)\n',
     ''),
    ('an app folder put in by hand never ends with the same one dropped on the panel', 'updates',
     '                out.append((rel, P.sha256_cached(p)))\n',
     '                out.append((rel, p))\n'),
    ("the end of one press ends every file of the folder", 'updates',
     ' if self.key(u).partition("|")[2] == tail]\n',
     ']\n'),
    ('another build of a project takes the name of the one this PC holds', 'updates',
     'or not Drops._published(it, (it["file"], u["name"]))):',
     'or True):'),
    ("only the dropped file's name says a build its project publishes", 'updates',
     'Drops._published(it, (it["file"], u["name"]))',
     'Drops._published(it, (u["name"],))'),
    ("only this PC's copy's name says a build its project publishes", 'updates',
     'Drops._published(it, (it["file"], u["name"]))',
     'Drops._published(it, (it["file"],))'),
    ('known-versions does not say which builds a project publishes', 'updates',
     'or bool(repo and any(\n',
     'or bool(False and any(\n'),
    ("the entry's asset does not say which build it publishes", 'updates',
     'any(needle and needle in P.plain_name(n).lower() for n in names)',
     'any(False for n in names)'),
    ("a PS4 .bin goes by the person's name", 'updates',
     '        if u["kind"] in ("elf", "bin"):\n            rec = ',
     '        if u["kind"] in ("elf",):\n            rec = '),
    ("a helper's bytes are looked for among the person's own", 'updates',
     '            if kind in ("elf", "bin") and not u.get("helper"):\n',
     '            if kind in ("elf", "bin"):\n'),
    ("a row's words count also when anything else is its", 'server',
     '    return (set(str(e["word"]) for e in es) if alone else set()), alone\n',
     '    return set(str(e["word"]) for e in es if e.get("word")), alone\n'),
    ('a refusal on one console of two stops the drop for both', 'server',
     '            if todo and all(stop):\n',
     '            if todo and any(stop):\n'),
    # 4.0.2 - the console's firmware (t_firmware)
    ("a dropped build is told by the name it was given", 'updates',
     'if named and P._fw_asset_is(v.get("asset_name"), named)',
     'if P._fw_asset_is(v.get("asset_name"), named or u["name"])'),
    ("a build nobody can tell is taken for the entry's first", 'updates',
     'P._fw_asset_is(v.get("asset_name"), named)), None)',
     'P._fw_asset_is(v.get("asset_name"), named)), vs[0])'),
    ("a console's list takes a drop of other firmware", 'server',
     '        _drop_here = (lambda u: pl_drop_fw(u, cfw) in ("", "manual")) if ctx else None\n',
     '        _drop_here = None\n'),
    ("no note says a drop is of other firmware", 'server',
     '                if fwv == "other":\n                    say(x, "phb_fw_other"',
     '                if False:\n                    say(x, "phb_fw_other"'),
    ("a list press puts a drop on a console it is not made for", 'server',
     '            if not (w in ("other", "unknown") or (w == "manual" and fid != named_fid)):\n                return False\n',
     '            return False\n'),
    ("a drop on the panel goes to a console it is not made for", 'server',
     '            barred = [f for f, w in fws.items() if w in ("other", "unknown") or (w == "manual" and f != fid)]\n',
     '            barred = []\n'),
    ("a drop on the panel names no console it may not reach", 'server',
     '            if barred:\n                press["not_to"] = sorted(barred)\n',
     ''),
    ("a drop stays for a console it is not made for", 'server',
     '        if self._pl_drop_fw(u, fid) == "other":\n            return "older"\n',
     ''),
    ("the newest drop of an item, whatever its firmware", 'updates',
     '            if ok is not None and not ok(u):\n                continue\n',
     ''),
    ("a build of several lands under the entry's one name here", 'server',
     '        as_it = dict(it, file_as=vf) if vf else it\n',
     '        as_it = it\n'),
    ("one build of several is looked for in the item's one file here", 'updates',
     '        if self.variant_file(u["row"], u):\n            lp = ',
     '        if False:\n            lp = '),
    ("the tidy copies the newest drop of an item, whichever it was asked about", 'server',
     '        rel = d.release(srv.cfg, it, {}, u)              # (4.0.2',
     '        rel = d.release(srv.cfg, it, {})              # (4.0.2'),
    ("a console that has not said gets a drop of a build per firmware", 'server',
     '        if it.get("fw_layer") is True or (isinstance(it.get("variants"), list) and it.get("variants")):\n            return "unknown"\n',
     ''),
    # 4.0.2 (t_fw_press, and the words in t_firmware)
    ("a press takes the newest drop, whatever console it is for", 'server',
     '        ok = self._pl_drop_ok(it, self._pl_drop_named(it, body, job), job) if d.unit(it) is not None else None\n',
     '        ok = None\n'),
    ("a press is barred by the newest drop of its item", 'server',
     '            u = d.unit(it, ok=self._pl_drop_ok(it, named_fid))\n',
     '            u = d.unit(it)\n'),
    ("a drop on the panel is barred by another drop of its item", 'server',
     '        u = d.unit(it, (k,), ok=lambda x: d.key(x) == k) if k else None\n',
     '        u = None\n'),
    ("a Queue row takes a drop made for one of its consoles", 'server',
     '            fids.update(str((e.get("body") or {}).get("console") or "") for e in thn if e.get("what") == "deliver")\n',
     '            pass\n'),
    ("a press bars no console that has not said for a build per firmware", 'server',
     '            if not (w in ("other", "unknown") or (w == "manual" and fid != named_fid)):\n',
     '            if not (w in ("other",) or (w == "manual" and fid != named_fid)):\n'),
    ("a press bars no other console that has not said for a file with a range", 'server',
     '            if not (w in ("other", "unknown") or (w == "manual" and fid != named_fid)):\n',
     '            if not (w in ("other", "unknown")):\n'),
    ("a drop on the panel bars no other console that has not said for a file with a range", 'server',
     '            barred = [f for f, w in fws.items() if w in ("other", "unknown") or (w == "manual" and f != fid)]\n',
     '            barred = [f for f, w in fws.items() if w in ("other", "unknown")]\n'),
    ("a file with a range goes to every console that has not said", 'server',
     '        return "manual" if rng else ""\n',
     '        return ""\n'),
    ("a range is said as it is written in the panel's answer", 'server',
     'said("refused", "phb_fw_other", u, cname=f0, name=u["name"], range=pl_fw_words(u.get("fw_range") or ""), console=p,',
     'said("refused", "phb_fw_other", u, cname=f0, name=u["name"], range=u.get("fw_range") or "", console=p,'),
    ("a range is said as it is written in the list's note", 'server',
     'say(x, "phb_fw_other", p, name=u["name"], range=pl_fw_words(u.get("fw_range") or ""), console=p, fw=cfw)',
     'say(x, "phb_fw_other", p, name=u["name"], range=u.get("fw_range") or "", console=p, fw=cfw)'),
    ("a range is said as it is written in a press's step", 'server',
     'say = (pl_say("phb_fw_other", name=u["name"], range=pl_fw_words(u.get("fw_range") or ""), console=plat,',
     'say = (pl_say("phb_fw_other", name=u["name"], range=u.get("fw_range") or "", console=plat,'),
    ("a drop of one build is the entry's first item's, also where this PC holds that build's own", 'updates',
     '            if twin is not None:\n                u["row"], u["id"] = twin, twin.get("id")\n',
     '            if False:\n                u["row"], u["id"] = twin, twin.get("id")\n'),
    ("one build of several lands here under the entry's one name", 'server',
     '        if not (asset or {}).get("drop") or not getattr(self, "_drop_used", ""):\n            return it\n',
     '        return it\n'),
    # 4.0.3: a range is about the releases it was read from (fw_upto)
    ("a drop newer than fw_upto is judged by the range it outlived", 'payloads',
     '    if not layer and fw_upto_passed(it, ver):\n        return None\n', ''),
    ("a system-layer drop past fw_upto is unknown too", 'payloads',
     '    if not layer and fw_upto_passed(it, ver):', '    if fw_upto_passed(it, ver):'),
    ("fw_upto lifts the range of the release it was read from", 'payloads',
     '    return version_cmp(ver, up.strip(_FW_WS)) == 1', '    return version_cmp(ver, up.strip(_FW_WS)) in (0, 1)'),
    # 4.0.3 (t_elnino: the El Nino autoloader installer, offered for PS5 14.00 to 14.42)
    ("a dropped payload carries no firmware range (4.0.3)", 'updates',
     '        u["fw_range"] = P.fw_range_for(it, p, version=u["version"] or None, sha=u["sha"] or None,\n',
     '        u["fw_range"] = "" and P.fw_range_for(it, p, version=u["version"] or None, sha=u["sha"] or None,\n'),
    ("a 13.60 console's list takes the El Nino installer (4.0.3)", 'server',
     '        _drop_here = (lambda u: pl_drop_fw(u, cfw) in ("", "manual")) if ctx else None\n',
     '        _drop_here = None\n'),
    ("the El Nino installer stays in the Updates folder after its press (4.0.3)", 'server',
     '            if d.clean(srv.cfg, x):\n', '            if False:\n'),
]


def edited(name, old, new):
    """companion/<name>.py with one edit, in memory, as the module every later import gets."""
    path = os.path.join(COMPANION, name + ".py")
    with io.open(path, encoding="utf-8") as f:
        src = f.read()
    if src.count(old) != 1:
        raise SystemExit("PERTURB-MISS: the text occurs %d times in %s.py, not once" % (src.count(old), name))
    m = types.ModuleType(name)
    m.__file__ = path
    sys.modules[name] = m
    exec(compile(src.replace(old, new), path, "exec"), m.__dict__)


_one = os.environ.get("PMS_UPDATES_PERTURB", "")
if _one:
    edited(*PERTURB[int(_one)][1:])
import pkg_builder as PB                                              # noqa: E402
import test_pl_deliver as D                                           # noqa: E402 - its stand-ins: a server, a fleet, no network
import updates as U                                                   # noqa: E402
S, P, PF = D.S, D.P, D.S.pcfolders
WEB = os.path.join(ROOT, "web")
CUR = P.catalog(WEB)["curated"]
RESULTS = []
LEO, KNG, FTP = (CUR["payloads"][k] for k in ("leonidaloader", "kstuff-ng", "ftpsrv"))
LEO_HOME = "Game Mods/PS5/GTA 6/Leonida Menu"
_REAL_RUN = S.Queue._run


def ok(cond, what, why=""):
    RESULTS.append((what, bool(cond)))
    if not cond:
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:1500]) if why != "" else ""))


def sha(b):
    return P.hashlib.sha256(b).hexdigest()


def elf(*parts):
    return D.ELF_HEAD + b"\x01" * 200 + b"\0".join(p if isinstance(p, bytes) else p.encode("utf-8") for p in parts) + b"\0"


def leonida(ver, built="Dec  3 2026 02:17:46"):
    return elf(LEO["marker"] + "1.9, menu " + ver + ", built " + built, "==== Leonida menu v" + ver + " boot %d")


# 4.0.2: KSTUFF-NG PUBLISHES A BUILD PER FIRMWARE, which one a dropped file is is told by its bytes alone (updates.Drops._firmware) - so
# the builds this suite makes up are, to the PC, what its project published as kstuff.elf (13.60 and below): known-versions has them,
# as it has the real ones. A build nobody knows is the firmware suite's (t_firmware).
KSTUFF_KV = {}


def kstuff(ver):
    b = elf("Welcome To Kstuff NG %s" % ver)
    KSTUFF_KV[sha(b)] = {"version": "v" + ver, "from": KNG["repo"], "asset": "kstuff.elf"}
    return b


def ftpsrv(plat, more=b""):
    return elf(FTP["marker"], more, P.SDK_LINES[plat].strip(b"\0"))


def words(**kv):
    return json.dumps(kv, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"


_clock = [1700000000]


def put(path, data, age=None):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, "wb") as f:
        f.write(data)
    _clock[0] += 10                                                   # (a time of its own for every file)
    t = _clock[0] if age is None else time.time() - age
    os.utime(path, (t, t))
    return path


def get(path):
    try:
        with io.open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


def zipped(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for n, body in files.items():
            z.writestr(n, body)
    return b.getvalue()


def app(tid, ver, more=b"", name="App"):
    """An app folder's files."""
    return {"%s/eboot.bin" % tid: b"EBOOT " + ver.encode() + more, "%s/assets/a.bin" % tid: b"A" + ver.encode(),
            "%s/sce_sys/param.json" % tid: json.dumps({"titleId": tid, "contentVersion": ver, "localizedParameters": {
                "defaultLanguage": "en-US", "en-US": {"titleName": name}}}).encode("utf-8")}


class Closed(BaseException):
    """The app is closed at this very point."""


class House(object):
    """A PC with its folder, a PS5 and a PS4, and the projects' pages. What reaches a console is what it says it has."""
    n = 0

    def __init__(self, consoles=("ps5", "ps4"), carried=None):
        House.n += 1
        self.at = os.path.join(WORK, "h%d" % House.n)
        self.root = os.path.join(self.at, "Mutant Shop")
        self.up = os.path.join(self.root, "Updates")
        for d in ("Updates", "Payloads/PS5", "Payloads/PS4", "Homebrews/PS5", "Homebrews/PS4"):
            os.makedirs(os.path.join(self.root, *d.split("/")))
        self.cfg = dict(D.CFG, payloads={"root": self.root}, library={"main_root": self.root},
                        consoles=[c for c in D.CFG["consoles"] if c["id"] in consoles])
        self.on = {"ps5": True, "ps4": True}
        self.slots = {}                                               # (console, stem) -> (sha, version)
        self.titles = {}                                              # (console, title id) -> (sha, release, its own number)
        self.git = {}                                                 # repo -> its release
        self.asked, self.learned, self.applied, self.installs, self.net, self.fail = [], [], [], [], [], ""
        self.carried = carried
        self.shop = "4.0.1"                                           # the build of our shop each console runs
        self.kv = {}                                                  # what this PC knows of versions, beside what it ships
        # (4.0.2) THE FIRMWARE EACH CONSOLE SAYS IT IS ON - 13.60 and below are answered as 4.0.1 answered them; "" says none
        self.fw = {"ps5": "13.60", "ps4": "13.52"}
        self.closed_at = ""
        self.srv = None
        self.start()

    # ---- the PC ----
    def start(self):
        """Start the app (again)."""
        # (4.0.2) A STARTED APP HAS HEARD NO CONSOLE'S /api/health YET: server.py keeps the firmware each one said there
        # (_HEALTH_FW, by address) for the life of the process, and one house's console at 10.250.0.5 said 13.60 to the
        # next house's console at that address that says nothing - "a console that has not said its firmware" was 13.60.
        with S._HEALTH_FW_LOCK:
            S._HEALTH_FW.clear()
        old, srv = self.srv, D.make_server()
        srv.cfg = self.cfg
        srv.fleet = S.Fleet(self.cfg)
        srv.fleet.server, srv.queue.fleet = srv, srv.fleet
        srv._pl_persist = True
        h = self

        class Bridge(D.FakeBridge2):
            def console_apps(self, force=False):
                return [{"title_id": t, "app_ver": v[2], "install_status": 0} for (c, t), v in h.titles.items() if c == self.c["id"]]

            def title_is_mounted(self, tid):
                return (self.c["id"], tid) in h.titles

            def fs_mkdir(self, path, timeout=0):
                return True

            def fs_read(self, path, timeout=0):
                return h.files.get((self.c["id"], path))

            def fs_list(self, path, timeout=0):
                return [{"name": p.rpartition("/")[2], "size": len(b)} for (c, p), b in h.files.items()
                        if c == self.c["id"] and p.rpartition("/")[0] == path]

            def fs_write(self, path, data, timeout=0, size=None):
                if not h.on[self.c["id"]] or h.fail == "write":
                    return False
                h.files[(self.c["id"], path)] = data if isinstance(data, bytes) else data.read()
                return True
        self.files = getattr(self, "files", {})
        srv.fleet.bridges = dict((c["id"], Bridge(c, c["platform"].upper())) for c in srv.fleet.consoles)
        self.srv = srv
        if old is not None:
            self.run(lambda: S.pl_owed_load(srv))
        return srv

    def file(self, rel):
        return os.path.join(self.root, *rel.split("/"))

    def drop(self, files, at=""):
        """Put files into the Updates folder by hand."""
        for rel, body in files.items():
            put(os.path.join(self.up, *(at + rel).split("/")), body)

    def left(self):
        """What lies in the Updates folder."""
        out = []
        for dp, _dn, fn in os.walk(self.up):
            out += [os.path.relpath(os.path.join(dp, f), self.up).replace("\\", "/") for f in fn]
            if not fn and not _dn and dp != self.up:
                out.append(os.path.relpath(dp, self.up).replace("\\", "/") + "/")
        return sorted(out)

    def tree(self, top=""):
        base, out = self.file(top) if top else self.root, []
        for dp, _dn, fn in os.walk(base):
            out += [os.path.relpath(os.path.join(dp, f), base).replace("\\", "/") for f in fn]
        return sorted(p for p in out if not p.startswith("Updates/"))

    # ---- the consoles ----
    def answer(self, fid):
        if not self.on.get(fid):
            return None
        plat, st = ("PS5", {"have": [], "pm": []}) if fid.startswith("ps5") else ("PS4", {"have": [], "gh": []})
        for (c, stem), (s, v) in self.slots.items():
            if c != fid:
                continue
            st["have"].append({"n": stem + ".elf", "s": 1, "m": 1, "v": v, "sha": s, "rv": v, "vf": "release" if v else ""})
            row = {"n": stem, "slot": stem, "f": stem + ".elf", "layout": 2, "primary": True, "s": 1, "m": 1, "sha": s, "rv": v,
                   "vf": "release" if v else ""}
            st["pm" if plat == "PS5" else "gh"].append(row if plat == "PS5" else {k: row[k] for k in ("n", "f", "s", "m", "sha", "rv", "vf")})
        st["apps"] = [t for c, t in self.titles if c == fid]
        st["taken"] = [{"t": t, "v": v[1], "ns": v[0], "by": "pc"} for (c, t), v in self.titles.items() if c == fid and (v[0] or v[1])]
        if plat == "PS5":
            st["live_asked"] = ["leonidaloader", "ps5debug-ng"]
        for r in st["have"] + st.get("pm", []) + st.get("gh", []):
            r["from"] = KNG["repo"] if r["n"].startswith("kstuff") else ""
        a = D.api2_answer(plat, {"ps5": "cid5", "ps4": "cid4"}.get(fid, "cid6"), st)   # (cid6: a second PS5 - t_firmware)
        a.update(caps=dict(D.CAPS), shop_version=self.shop)    # (4.0.1: the menu goes to such a shop alone - test_carried)
        # (every console of test_pl_deliver's answers says 13.60 unless told otherwise: "" here is one that says nothing)
        a["fw"] = self.fw.get(fid) or ""
        return a

    def fid_of(self, ip):
        return next((c["id"] for c in D.CFG["consoles"] if c["ip"] == ip), "")

    def apply(self, ip, name, **k):
        fid = self.fid_of(ip)
        self.applied.append((fid, k.get("sha"), k.get("tag")))
        if self.fail == "apply":
            return 200, {"ok": False, "error": "stage_failed", "detail": "The console could not put it where it starts from."}
        self.slots[(fid, P.proc_stem(str(name) + ".elf") if not str(name).lower().endswith(".elf") else P.proc_stem(name))] = (
            k.get("sha"), str(k.get("tag") or ""))
        return 200, {"ok": True, "staged": "/data/x", "restart": "skipped", "steps": [{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}]}

    def json_(self, ip, path, post=False, timeout=8):
        fid = self.fid_of(ip)
        if not self.on.get(fid):
            return 0, None
        if path.startswith("/api/health"):
            return 200, {"on_console": True, "version": "4.0.0", "built": "b", "receiving": 0, "moving": False}
        return (200, {"ok": True, "rows": []}) if path.startswith("/api/payloads/deferred") else (404, None)

    def install(self, body):
        """_install's last step: a copy or an install of its own in the Queue."""
        if self.fail == "install":
            return {"ok": False, "message": "There is not enough room on the console."}, 507
        tid = str(body.get("title_id") or "")
        self.installs.append(dict(body))
        job = self.srv.queue.add({"name": tid, "title_id": tid, "console": body["console"], "lane": "mount", "kind": "backup",
                                  "taken_tag": body.get("taken_tag") or ""})
        return {"ok": True, "ids": [job]}

    def lane(self, q, t):
        if t.get("lane") == "fetch":
            return q._run_fetch(t)
        if self.closed_at == "install":
            raise Closed()
        facts = (getattr(self.srv, "_pl_child_facts", None) or {}).get(t["id"]) or {}
        self.titles[(t["console"], t["title_id"])] = (facts.get("sha") or "", facts.get("tag") or t.get("taken_tag") or "", "01.00")
        q._set(t, state="playable", pct=100, msg="Mounted")
        q._finished_installing(t)

    # ---- doing things ----
    def run(self, fn):
        h = self
        D.ANSWERS.clear()
        D.stub(P, "console_state", lambda ip, timeout=6.0, **k: (
            lambda a: P.parse_console_doc(json.loads(json.dumps(a))) if a else None)(h.answer(h.fid_of(ip))))
        D.stub(P, "console_json", h.json_)
        D.stub(P, "console_apply", h.apply)
        D.stub(P, "console_record", lambda *a, **k: True)
        D.stub(P, "note_taken_on_console", lambda *a, **k: True)
        D.stub(P, "send_data_files", lambda b, cfg, it, **k: (True, "", 0))
        D.stub(P, "github_latest", lambda repo, **k: h.asked.append(repo) or h.git.get(
            repo, {"error": "unreachable", "error_code": "unreachable"}))
        D.stub(P, "direct_latest", lambda it, **k: h.asked.append(it.get("id")) or {"error": "unreachable", "error_code": "unreachable"})
        D.stub(P, "release_known", lambda it: h.git.get(str((it or {}).get("repo") or "")))
        D.stub(P, "fetch_file", lambda url, part, **k: h.net.append(url) or (False, 0, {"code": "unreachable", "sentence": "no network"}))
        D.stub(P, "remember_version", lambda it, tag, repo, name, root=None: h.learned.append((it.get("sha256"), tag, repo)) or True)
        if self.carried is not None:
            D.stub(P, "carried_path", lambda rel: self.carried.get(str(rel or "")))
        D.stub(P, "known_versions", lambda root=None, real=P.known_versions: dict(real(root), **dict(KSTUFF_KV, **h.kv)))
        D.stub(P, "ask_peer", lambda peer, action, body, timeout=900: D._doc(
            S._DetachedHandler(h.srv)._payloads_act(action, json.loads(json.dumps(body)))))
        D.stub(S, "console_probe", lambda ip, timeout=1.5: {"on_console": True, "console_id": h.answer(h.fid_of(ip))["console"]}
               if h.on.get(h.fid_of(ip)) else None)
        D.stub(S.Handler, "_install", lambda s, body: h.install(body))
        D.stub(S.Queue, "_run", lambda q, t: h.lane(q, t))
        D.stub(S.Queue, "_pl_taken_route", lambda q, b, tid, f, cst=None: True)
        D.stub(S, "pl_owed_kept", lambda srv: True)
        before = set(threading.enumerate())
        try:
            return fn()
        finally:
            for th in set(threading.enumerate()) - before:
                if th.name.startswith("updates-"):                    # (what tidies the folder after a row: its end is checked)
                    th.join(20)
            D.unstub()

    def h(self):
        return S._DetachedHandler(self.srv)

    def updates(self, con="ps5"):
        self.srv.__dict__["_pl_state_cache"] = {}                     # (what a console said four seconds ago is asked again here)
        return self.run(lambda: D._doc(self.h()._payloads_updates({"console": [con]} if con else {})))

    def row(self, ident, con="ps5"):
        return next((r for r in self.updates(con)["items"] if r["id"] == ident), {})

    def notes(self, con="ps5"):
        return [(d["name"], d["why"], d["platform"]) for d in self.updates(con)["drops"]]

    def panel(self, con="ps5", **q):
        def go():
            h = self.h()
            h.path = "/api/payloads"
            return D._doc(h._payloads_list(dict({"console": [con], "platform": [con.upper()]}, **q)))
        return self.run(go)

    def press(self, ident, mode="update", plat="PS5", con="ps5", work=True, listed=True, **more):
        """One press on a row of the Updates list - which the list showed first: a press uses the drops as the list read them."""
        if listed:
            self.updates(con)
        b = dict({"id": ident, "platform": plat, "async": 1, "deliver": 1, "console": con, "from": "updates"}, **more)
        r = self.run(lambda: D._doc(getattr(self.h(), "_payloads_" + mode)(b)))
        if work:
            self.work()
        return r

    def work(self):
        """The Queue's own worker loop, until there is nothing left to claim."""
        q = self.srv.queue

        class Off(Exception):
            pass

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

    def tick(self):
        self.srv.__dict__.update(_pl_drops_at=0, _pl_state_cache={})
        if "drops" in vars(self.srv):
            self.srv.drops._look = (0.0, "", None)                    # (the watch's next look is half a minute later)
        return self.run(lambda: S.pl_drops_tick(self.srv))

    def queue(self):
        return [(t.get("lane"), t.get("state"), (t.get("phb") or {}).get("outcome"), t.get("msg")) for t in self.srv.queue.snapshot()]

    def owed(self):
        return [(e.get("item"), e.get("fid"), e.get("why")) for e in S.pl_owed(self.srv).values()]

    def scan(self, wait=None):
        """{drop: what is in it} as the folder is now, with everything read (`wait` None) or what was by then."""
        rows = self.run(lambda: self.h()._pl_drop_scan(wait))
        return dict((x["name"], x) for x in rows)

    def says(self, name="", scan=None):
        """What a drop's units are, for a check: [(item, console, version, who says it)], or why it has none."""
        x = (scan or self.scan())[name] if name else list((scan or self.scan()).values())[0]
        return [(u["id"], u["plat"], u["version"], u["from"]) for u in x["units"]] or [o.get("why") or "-" for o in x["odd"]]

    # ---- the routes, over a connection ----
    def http(self, reqs):
        """Each (path, headers, body) through the real Handler: [(status, its JSON)]."""
        from http.server import ThreadingHTTPServer
        srv, out = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler), []
        srv.daemon_threads = True
        for k, v in vars(self.srv).items():
            if k not in vars(srv):
                setattr(srv, k, v)
        S.pl_drops(self.srv)
        srv.drops = self.srv.drops
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            for path, heads, body in reqs:
                heads = dict({"Host": "127.0.0.1", "Connection": "close", "Content-Length": str(len(body)), "X-PMS-Request": "1"}, **heads)
                with socket.create_connection(srv.server_address, 60) as c:
                    c.sendall(("POST %s HTTP/1.1\r\n%s\r\n" % (path, "".join("%s: %s\r\n" % h for h in heads.items() if h[1] is not None))
                               ).encode("latin-1") + body)
                    c.settimeout(60)
                    try:
                        c.shutdown(socket.SHUT_WR)
                    except OSError:
                        pass
                    got = b"".join(iter(lambda: c.recv(65536), b""))
                head, _s, doc = got.partition(b"\r\n\r\n")
                out.append((int((re.match(rb"HTTP/1\.[01] (\d{3})", head) or [0, 0])[1]), json.loads(doc.decode("utf-8") or "{}")))
        finally:
            srv.shutdown()
            srv.server_close()
            for k in ("owed", "pending_actions"):
                if k in vars(srv) and k not in vars(self.srv):
                    setattr(self.srv, k, vars(srv)[k])
        return out

    def panel_drop(self, files, plat="PS5", con="ps5", work=True, batch="batch-00001", count=None, again=0):
        """Drop files on the panel: the answer of /api/payloads/drop/done."""
        from urllib.parse import quote
        reqs = [("/api/payloads/drop?batch=%s&path=%s" % (batch, quote(n)), {"Content-Type": "application/octet-stream"}, b)
                for n, b in files.items()]
        reqs.append(("/api/payloads/drop/done", {"Content-Type": "application/json"}, json.dumps(
            {"batch": batch, "platform": plat, "console": con, "files": len(files) if count is None else count, "again": again}).encode()))
        self.srv.__dict__["_pl_state_cache"] = {}
        got = self.run(lambda: self.http(reqs))
        self.sent = got[:-1]
        if work:
            self.work()
        return got[-1][1]


def old_pc(h, ver="0.5", there="0.5"):
    """The menu as an earlier version, on this PC and on the PS5."""
    put(h.file(LEO_HOME + "/LeonidaLoader_v%s.elf" % ver), leonida(ver))
    if there:
        h.slots[("ps5", "leonidaloader")] = (sha(leonida(there)), "v" + there)


MENU = {"LeonidaMenu_v0.6/LeonidaLoader_v0.6.elf": leonida("0.6"), "LeonidaMenu_v0.6/README.txt": b"read me, 0.6",
        "LeonidaMenu_v0.6/CHANGELOG.txt": b"0.6: multiplayer", "LeonidaMenu_v0.6/LeonidaWebServer/server.mjs": b"web 0.6",
        "LeonidaMenu_v0.6/LeonidaWebServer/README.txt": b"node", "LeonidaMenu_v0.6/language.json": words(**{"God mode": "", "Fly": "", "Two": ""})}


DATA0 = b"\x00DATA" * 50                                             # (Y2JB Autoloader's first install: the YouTube app's data image)
DATA0_SAID = "download0.dat is part of Y2JB Autoloader - add it together with Y2JB Autoloader"


def rel_of(tag, *files, **kw):
    """A project's release: files as (name, bytes), with their digests."""
    return {"tag": tag, "url": "https://example/" + tag, "assets": [
        {"name": n, "size": len(b), "url": "https://example/" + n, "digest": "" if kw.get("bare") else "sha256:" + sha(b)} for n, b in files]}


# =================================================================================================
def t_read():
    drive = os.path.join(WORK, "tree")
    os.makedirs(drive)
    made = PF.ensure_main_tree({"library": {"main_root": os.path.join(drive, "Mutant Shop")}})
    top = os.path.join(drive, "Mutant Shop")
    there = os.path.isdir(os.path.join(top, "Updates"))
    put(os.path.join(top, "Updates", "game.pkg"), b"x")
    seen = [f for _d, _n, fs in PF.walk_root(top) for f in fs]
    ok(made.get("ok") and there and not seen and "Updates" not in P.SOURCE_LAYOUT
       and P.folder_sig(top) == (os.remove(os.path.join(top, "Updates", "game.pkg")) or P.folder_sig(top)),
       "read: the folder is made with the rest of the main Mutant Shop, and no library walk enters it", (made, seen))

    h = House(carried={})
    ok(h.scan() == {} and h.run(lambda: S.pl_drops(h.srv).sig(h.cfg)) == "", "read: an empty folder is nothing")
    h.drop(MENU)
    ok(h.says("LeonidaMenu_v0.6") == [("leonidaloader", "PS5", "0.6", "file")], "read: a folder is one drop, and is the payload in it", h.says())
    h.drop({"LeonidaMenu_v0.6.zip": zipped(dict((k.split("/", 1)[1], v) for k, v in MENU.items()))})
    got = h.scan()
    x = got["LeonidaMenu_v0.6.zip"]
    ok(h.says("LeonidaMenu_v0.6.zip", got) == [("leonidaloader", "PS5", "0.6", "file")]
       and sorted(r for _p, r in x["units"][0]["beside"]) == ["CHANGELOG.txt", "LeonidaWebServer/README.txt", "LeonidaWebServer/server.mjs",
                                                             "README.txt", "language.json"],
       "read: a project's release as a .zip is what is in it, with what was published beside it", (h.says("LeonidaMenu_v0.6.zip", got), x["units"] and x["units"][0]["beside"]))

    h = House()
    h.drop({"kstuff (1).elf": kstuff("1.04")})
    h.drop({"tool.elf": elf("a tool of my own"), "x.rar": b"Rar!\x1a\x07\x01\x00" + b"x" * 600, "cut.elf": leonida("0.7")[:40],
            "notes.txt": b"hello"})
    short = bytearray(kstuff("1.05"))
    short[0x20:0x28], short[0x36:0x38], short[0x38:0x3A] = (64).to_bytes(8, "little"), (56).to_bytes(2, "little"), (1).to_bytes(2, "little")
    short[0x34:0x36] = (64).to_bytes(2, "little")
    ph = b"\x01\0\0\0" + b"\0" * 4 + (0).to_bytes(8, "little") + b"\0" * 16 + (1 << 20).to_bytes(8, "little") + b"\0" * 16
    h.drop({"half.elf": bytes(short[:64]) + ph + bytes(short[120:]), "half.zip": zipped({"a.elf": os.urandom(5000)})[:3000]})
    got = h.scan()
    ok(h.says("kstuff (1).elf", got) == [("kstuff-ng", "PS5", "1.04", "file")], "read: a payload is known by its marker, whatever it is called", h.says("kstuff (1).elf", got))
    ok((h.says("tool.elf", got), h.says("x.rar", got), h.says("half.elf", got), h.says("half.zip", got)) ==
       (["phb_drop_unknown"], ["phb_drop_unpack"], ["phb_elf_cut"], ["phb_drop_broken"]),
       "read: what nobody knows, what is not opened and what is cut off are said as that",
       [h.says(n, got) for n in ("tool.elf", "x.rar", "half.elf", "half.zip")])

    h = House()
    put(os.path.join(h.up, "kstuff.elf"), kstuff("1.04"), age=0)
    put(os.path.join(h.up, "kstuff-ng.zip.crdownload"), kstuff("1.09"))
    first = h.scan(0)
    ok(list(first) == ["kstuff.elf"] and first["kstuff.elf"]["reading"] and not first["kstuff.elf"]["units"] and not h.row("kstuff-ng").get("local"),
       "read: what still arrives is being read, and waits", first)
    put(os.path.join(h.up, "kstuff.elf"), kstuff("1.04"))
    h.run(lambda: None)
    ok(not [r for x in h.scan().values() for _p, r, _s in x["files"] if "crdownload" in r], "read: ...and a browser's unfinished file is none", h.scan())

    h = House()
    h.drop({"ftpsrv.elf": ftpsrv("PS4")}, at="PS5/")
    h.drop({"PPSA99170.zip": zipped(app("PPSA99170", "01.000.000"))})
    h.drop({"Resonance v9.1.pkg": PB.cnt(title="Resonance", title_id="DCST00001", app_ver="09.10"),
            "Itemzflow 1.15.pkg": PB.cnt(title="Itemzflow", title_id="ITEM00001", app_ver="01.15")}, at="some/")
    h.drop({"Itemzflow.pkg": PB.cnt(title="Itemzflow", title_id="ITEM00001", app_ver="01.16")}, at="PS4/")
    got = h.scan()
    ok(h.says("ftpsrv.elf", got) == [("ftpsrv", "PS4", "", "")], "read: the bytes say which console, whatever the folder is called", h.says("ftpsrv.elf", got))
    ok([u[:2] for u in h.says("Itemzflow.pkg", got)] == [("ITEM00001", "PS4")] and got["some"]["odd"][0]["why"] == "phb_drop_which",
       "read: ...and where they do not, the folder PS4 or PS5 says it - else it is asked for", (h.says("Itemzflow.pkg", got), got["some"]["odd"]))
    ok(h.says("some", got) == [("DCST00001", "PS4", "09.10", "number")], "read: a package is known by its title, and goes by its number", h.says("some", got))
    ok([u[1] for u in h.says("PPSA99170.zip", got)] == ["PS5"] and h.says("PPSA99170.zip", got)[0][2] == "", "read: an app's archive is the app", h.says("PPSA99170.zip", got))
    ok(U.name_version("kstuff 2026.12.04") == "" and U.name_version("LeonidaMenu_v0.6") == "0.6" and U.name_version("MihawkOS_v10") == "10"
       and U.name_version("auto-mvfg120") == "" and U.name_version("x (1)") == "", "read: a day in a name is no version", U.name_version("kstuff 2026.12.04"))
    ok(U.name_version("ProsperoEden_v0.3-alpha") == "0.3-alpha" and P.version_cmp(U.name_version("a-1.2-beta3"), "1.2") == -1,
       "read: ...and a test build is not the release it comes before", U.name_version("ProsperoEden_v0.3-alpha"))
    named = [U._versioned(*a) for a in (("LeonidaLoader_v0.6.elf", "0.7", ".elf"), ("OmniPad-PS5-1.0.4.elf", "1.0.5", ".ELF"),
                                         ("LeonidaLoader_v0.5b.elf", "", ".elf"), ("kstuff.elf", "1.04", ""), ("a_v1.2.elf", "v1.3", ".bin"))]
    ok(named == ["LeonidaLoader_v0.7.elf", "OmniPad-PS5-1.0.5.elf", "LeonidaLoader.elf", "kstuff.elf", "a_v1.3.bin"],
       "read: a payload's own version takes the place of the one in the name it goes by, written as that name writes it", named)

    h = House()
    y2jb = {"update-info.txt": b"y2jb autoloader 1.2", "autoload/autoload.txt": b"kstuff.elf\n", "autoload/main.js": b"// y2jb"}
    h.drop({"y2jb_update.zip": zipped(y2jb)})
    ok([u[:2] for u in h.says("y2jb_update.zip")] == [("y2jb-autoloader", "PS5")] and "phb_drop_none" not in [n[1] for n in h.notes()],
       "read: a file an item places as it is is that item's, an archive too", (h.says("y2jb_update.zip"), h.notes()))
    h = House()
    h.drop({"y2jb_update.zip": zipped(dict((k, v) for k, v in y2jb.items() if k != "update-info.txt"))})
    r = h.row("y2jb-autoloader")
    ok(h.says("y2jb_update.zip") == ["phb_drop_none"] and not r.get("local") and not r.get("fresh") and [n[1] for n in h.notes()] == ["phb_drop_none"],
       "read: ...but one by its name alone, without what proves it that item's, is not offered", (h.says("y2jb_update.zip"), r, h.notes()))

    h = House(carried={})
    old_pc(h)
    before = h.scan()                                                 # (a tidy's look, from before the archive came)
    h.drop({"LeonidaMenu_v0.6.zip": zipped(dict((k.split("/", 1)[1], v) for k, v in MENU.items()))})
    was = h.says("LeonidaMenu_v0.6.zip")                             # (the panel's look opens it)
    h.run(lambda: S.pl_drops(h.srv).sweep(h.cfg, list(before.values())))
    ok(was == [("leonidaloader", "PS5", "0.6", "file")] and h.says("LeonidaMenu_v0.6.zip") == was and h.row("leonidaloader").get("local"),
       "read: what an archive held is read again when what it was opened into is gone", (was, h.says("LeonidaMenu_v0.6.zip"), h.notes()))

    lite = CUR["payloads"]["kstuff"]
    h = House()
    h.drop({"kstuff.elf": elf(lite["marker"] + " 1.12")})
    ok(h.says() == ["phb_add_retired"] and h.notes() == [("kstuff.elf", "phb_add_retired", "PS5")], "read: a retired project's file is no update of its successor", (h.says(), h.notes()))

    h = House()
    h.drop({"LeonidaLoader_v0.6.elf": leonida("0.6"), "README.txt": b"r", "language.json": words(a="")})
    x = h.scan()
    ok(list(x) == ["LeonidaLoader_v0.6.elf"] and len(x["LeonidaLoader_v0.6.elf"]["units"][0]["beside"]) == 2,
       "read: a release opened straight into the folder is one drop as well", x)
    if hasattr(os, "symlink"):
        out = put(os.path.join(h.at, "outside", "secret.elf"), kstuff("9.9"))
        try:
            import _winapi
            _winapi.CreateJunction(os.path.dirname(out), os.path.join(h.up, "link"))
            ok("link" not in h.scan(), "read: a link is not followed", list(h.scan()))
        except (ImportError, OSError):
            pass


def t_release():
    h = House()
    old, new = kstuff("1.03"), kstuff("1.04")
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.03")
    put(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf"), old)
    h.drop({"kstuff.elf": new})
    keys = ("tag", "newer", "have", "why", "local")
    said = lambda r: dict((k, r.get(k)) for k in keys)                 # noqa: E731
    r = h.row("kstuff-ng")
    ok(r.get("tag") == "v1.04" and r.get("newer") is True and r.get("have") == "v1.03" and r.get("local") == {"name": "kstuff.elf"} and not r.get("error"),
       "release: a project that cannot be asked: the file in the folder is the release", said(r))
    u = House()
    u.slots[("ps5", "kstuff")] = (sha(old), "v1.03")
    u.drop({"kstuff.elf": new})
    u.press("kstuff-ng")
    ok(u.slots[("ps5", "kstuff")] == (sha(new), "v1.04") and not [x for x in u.learned if x[2]] and u.left() == [],
       "press: no project's name is written down for bytes nobody knows it to have published (kstuff)", (u.slots, u.learned, u.left(), u.queue()))
    h.git[KNG["repo"]] = rel_of("v1.03", ("kstuff.elf", old))
    r = h.row("kstuff-ng")
    ok(r.get("tag") == "v1.04" and r.get("newer") is True and r.get("local"), "release: one newer than the project's is the release", said(r))
    h.git[KNG["repo"]] = rel_of("v1.05", ("kstuff.elf", kstuff("1.05")))
    r = h.row("kstuff-ng")
    h.git[KNG["repo"]] = rel_of("v1.04", ("kstuff.elf", kstuff("1.04") + b"again"))
    q = h.row("kstuff-ng")
    ok(r.get("tag") == "v1.05" and r.get("newer") and not r.get("local") and q.get("tag") == "v1.04" and q.get("newer") and not q.get("local"),
       "release: the project's is the one when it is newer, or the same version", (said(r), said(q)))
    ok([n[1] for n in h.notes()] == ["phb_drop_offered"], "release: ...and the file is a note", h.notes())

    h.git[KNG["repo"]] = rel_of("v1.04", ("kstuff.elf", new))
    r = h.row("kstuff-ng")
    d = h.press("kstuff-ng")
    ok(r.get("local") == {"name": "kstuff.elf"} and r.get("newer") and d.get("ok") and not h.net and h.slots[("ps5", "kstuff")] == (sha(new), "v1.04")
       and (sha(new), "v1.04", KNG["repo"]) in h.learned and h.left() == [],
       "release: the project's own file is its release, with nothing to download", (said(r), d, h.net, h.slots, h.learned, h.left(), h.queue()))

    h = House()
    a, b = ftpsrv("PS5", b"one"), ftpsrv("PS5", b"two!")
    h.slots[("ps5", "ftpsrv")] = (sha(a), "v1.0")
    put(h.file("Payloads/PS5/FTP server/ftpsrv.elf"), a)
    h.drop({"ftpsrv.elf": b})
    r = h.row("ftpsrv")
    ok(not r.get("local") and not r.get("newer") and [n[1] for n in h.notes()] == ["phb_drop_nover"], "release: one nobody can rank is no update by itself", (said(r), h.notes()))
    h.git[FTP["repo"]] = rel_of("v1.1", ("ftpsrv-ps5.elf", b))
    r = h.row("ftpsrv")
    ok(r.get("tag") == "v1.1" and r.get("newer") and r.get("local"), "release: ...but it is when it is the project's very file", said(r))
    h.git[FTP["repo"]] = rel_of("v1.2", ("ftpsrv-ps5.elf", b"z" * len(b)), bare=True)
    os.rename(os.path.join(h.up, "ftpsrv.elf"), os.path.join(h.up, "ftpsrv v1.1.elf"))
    r = h.row("ftpsrv")
    ok(not r.get("local"), "release: a length proves nothing about another version", said(r))

    # ---- a drop on the panel whose delivery failed, and stayed
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.03")
    h.git[KNG["repo"]] = rel_of("v1.03", ("kstuff.elf", old))
    h.fail = "apply"
    h.panel_drop({"kstuff.elf": new})
    h.fail = ""
    stays = h.left()
    h.git[KNG["repo"]] = rel_of("v1.05", ("kstuff.elf", kstuff("1.05")))
    r = h.row("kstuff-ng")
    h.press("kstuff-ng")
    ok("kstuff.elf" in stays and r.get("tag") == "v1.05" and r.get("newer") and not r.get("local") and h.net == ["https://example/kstuff.elf"],
       "release: a drop on the panel that stayed is a file like any other - the project's newer release is the one, listed and pressed",
       (stays, said(r), h.net))
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.03")
    h.git[KNG["repo"]] = rel_of("v1.03", ("kstuff.elf", old))
    h.fail = "apply"
    h.panel_drop({"kstuff.elf": new})
    h.fail = ""
    h.git[KNG["repo"]] = rel_of("v1.05", ("kstuff.elf", kstuff("1.05")))
    e = list(S.pl_owed(h.srv).values())
    h.run(lambda: [h.h()._pl_owed_go(x, h.h()._pl_find(x["item"], "PS5"), "ps5") for x in e])
    h.work()
    ok([(x.get("word") is not None, x.get("fails")) for x in e] == [(True, 1)] and h.net == ["https://example/kstuff.elf"]
       and h.slots[("ps5", "kstuff")][1] != "v1.04",
       "release: ...and so it is for what its press still owes that console, once the delivery failed there", (e, h.net, h.slots, h.queue()))
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.03")
    h.git[KNG["repo"]] = rel_of("v1.03", ("kstuff.elf", old))
    d = h.panel_drop({"kstuff.elf": new}, work=False)
    stopped = h.srv.queue.cancel(first(d).get("job_id"))
    h.tick()
    stays = h.left()
    h.git[KNG["repo"]] = rel_of("v1.05", ("kstuff.elf", kstuff("1.05")))
    r = h.row("kstuff-ng")
    del h.net[:]
    h.press("kstuff-ng")
    ok(stopped and "kstuff.elf" in stays and r.get("tag") == "v1.05" and r.get("newer") and not r.get("local") and h.net == ["https://example/kstuff.elf"]
       and h.slots[("ps5", "kstuff")][1] != "v1.04",
       "release: ...also when its own row was stopped before it began - the word was for that row alone", (stopped, stays, said(r), h.net, h.slots, h.queue()))
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.03")
    h.git[KNG["repo"]] = rel_of("v1.03", ("kstuff.elf", old))
    d = h.panel_drop({"kstuff.elf": new}, work=False)
    stopped = h.srv.queue.cancel(first(d).get("job_id"))
    h.git[KNG["repo"]] = rel_of("v1.05", ("kstuff.elf", kstuff("1.05")))
    del h.net[:]
    r = h.press("kstuff-ng", deliver=0)                               # (a download to this PC, for no console)
    ok(stopped and r.get("ok") and h.net == ["https://example/kstuff.elf"] and get(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf")) != new,
       "release: ...and so it is for a download to this PC alone, made after it", (stopped, r, h.net, h.tree("Payloads/PS5"), h.queue()))
    h = House()
    tid = "PPSA99170"
    h.titles[("ps5", tid)] = ("", "v6", "01.00")
    h.drop({"MihawkOS.zip": zipped(app(tid, "01.000.000", b"which?"))})
    r = h.row(tid)
    ok(not r.get("local") and [n[1] for n in h.notes()] == ["phb_drop_nover"], "release: one that says no version is no release for a console that has the item",
       (said(r), h.notes()))
    two = dict(D.CFG["consoles"][0], id="ps5-2", name="PS5 Pro", ip="10.250.0.6", console_id="cid6")
    h.cfg["consoles"] = h.cfg["consoles"] + [two]
    D.CFG["consoles"].append(two)
    try:
        h.on["ps5-2"] = True
        h.start()
        was = h.answer
        h.answer = lambda fid: dict(was("ps5"), console="cid6", state=_of(h, "ps5-2")) if fid == "ps5-2" else was(fid)
        q, n = h.row(tid, "ps5-2"), h.notes("ps5-2")
        del h.titles[("ps5", tid)]                                    # (and when no console has it)
        f = h.row(tid, "ps5-2")
        d = h.press(tid, "get", con="ps5-2")
        ok(not q.get("local") and [x[1] for x in n] == ["phb_drop_nover"] and f.get("local") == {"name": "MihawkOS.zip"} and f.get("fresh") == 1
           and d.get("ok") and not h.net and ("ps5-2", tid) in h.titles and ("ps5", tid) not in h.titles,
           "release: ...for the list of every console of its platform, as for the press that puts it on each one that has it",
           (said(q), n, said(f), d, h.net, h.titles, h.queue()))
    finally:
        D.CFG["consoles"].remove(two)


def t_list():
    h = House(carried={})
    old_pc(h)
    ok(not h.row("leonidaloader") and not h.updates()["drops"], "list: (nobody publishes it, and the folder is empty)")
    before = h.panel()
    h.drop(MENU)
    h.srv.drops.look(h.cfg, fresh=True)
    doc, now = h.updates(), h.panel(sig=[before["sig"]])
    r = next((x for x in doc["items"] if x["id"] == "leonidaloader"), {})
    ok(r.get("newer") is True and r.get("tag") == "v0.6" and r.get("have") == "v0.5" and r.get("local") == {"name": "LeonidaMenu_v0.6"}
       and not r.get("fresh") and not r.get("error") and doc["count"] == 1 and not doc["drops"],
       "list: an item nobody publishes is an ordinary row with a newer file in the folder", (r, doc["drops"]))
    ok(before["can_drop"] is True and before["updates_dir"] == h.up and before["drops_sig"] == "" and now.get("drops_sig") and not now.get("unchanged"),
       "list: what lies in the folder changes the panel's signature", (before["drops_sig"], now))
    ok(h.panel(sig=[now["sig"]]).get("unchanged") is True, "list: ...once", h.panel(sig=[now["sig"]]).get("drops_sig"))

    h = House(carried={})
    h.drop(MENU)
    r, pc = h.row("leonidaloader"), h.row("leonidaloader", "")
    ok(r.get("fresh") == 1 and r.get("newer") is True and r.get("have") == "" and r.get("tag") == "v0.6" and not r.get("why") and pc.get("fresh") == 1,
       "list: ...and for a console that never had it, it is new there", (r, pc))
    h = House()
    h.drop({"Resonance.pkg": PB.cnt(title="Resonance", title_id="DCST00001", app_ver="09.10"), "my.elf": elf("mine")}, at="PS4/")
    h.drop({"x.rar": b"Rar!\x1a\x07\x01\x00" + b"x" * 600, "readme.txt": b"1", "photo.jpg": b"\xff\xd8\xff" + b"2" * 90})
    ok(h.row("DCST00001", "ps4").get("fresh") == 1 and not h.row("DCST00001") and [n for n in h.notes() if n[0] in ("Resonance.pkg", "my.elf")] == []
       and ("my.elf", "phb_drop_unknown", "PS4") in h.notes("ps4") and ("x.rar", "phb_drop_unpack", "") in h.notes() and ("x.rar", "phb_drop_unpack", "") in h.notes("ps4"),
       "list: each console's list has its own drops, and what is for neither stands in both", (h.notes(), h.notes("ps4")))
    h = House(consoles=("ps5",))
    h.drop({"Resonance.pkg": PB.cnt(title="Resonance", title_id="DCST00001", app_ver="09.10")})
    d = h.updates()["drops"]
    ok(len(d) == 1 and d[0]["why"] == "phb_drop_other" and d[0]["message"] == "Resonance.pkg is for the PS4", "list: one for a console nobody has set up is said", d)
    h = House()
    h.drop({"PS5SXHelper.elf": elf("the PS5SX2 helper")})
    d = h.updates()["drops"]
    ok([(n["name"], n["why"], n["message"]) for n in d] == [("PS5SXHelper.elf", "phb_drop_helper", "PS5SXHelper.elf is part of PS5SX2 - add it together with PS5SX2")],
       "list: a file an item does not work without, put in alone, is said as that item's", d)
    h = House()
    h.drop({"download0.dat": DATA0})
    d = h.updates()["drops"]
    ok([(n["name"], n["why"], n["message"]) for n in d] == [("download0.dat", "phb_drop_helper", DATA0_SAID)],
       "list: ...also one that is no payload", d)
    h = House()
    body = elf("the PS5SX2 helper, a payload of the person's own on this PC")
    put(h.file("Payloads/PS5/PS5SXHelper/PS5SXHelper.elf"), body)
    h.drop({"PS5SXHelper.elf": body})
    h.tick()
    d = h.updates()["drops"]
    ok([(n["name"], n["why"]) for n in d] == [("PS5SXHelper.elf", "phb_drop_helper")] and h.left() == ["PS5SXHelper.elf"],
       "list: ...also one whose very bytes are a payload of the person's own on this PC: it stays, and is said as its item's", (d, h.left()))
    ok(all(k in S.SENTENCE_EN for k in re.findall(r'"(phb_(?:drop|elf|add)_[a-z0-9]+)"', io.open(os.path.join(COMPANION, "updates.py"), encoding="utf-8").read())),
       "list: every reason a drop can have has its sentence")


def t_press():
    # ---- the menu, as it was handed out
    for what in ("folder", "zip"):
        h = House(carried={})
        old_pc(h)
        put(h.file(LEO_HOME + "/language.json"), words(**{"God mode": "Modo dios", "Fly": ""}))
        h.drop(MENU if what == "folder" else {"LeonidaMenu_v0.6.zip": zipped(dict((k.split("/", 1)[1], v) for k, v in MENU.items()))})
        d = h.press("leonidaloader")
        want = ["CHANGELOG.txt", "LeonidaLoader_v0.6.elf", "LeonidaWebServer/README.txt", "LeonidaWebServer/server.mjs", "README.txt", "language.json",
                U.BESIDE_NOTE]
        ok(d.get("ok") and h.slots.get(("ps5", "leonidaloader")) == (sha(leonida("0.6")), "v0.6") and not h.net and h.queue()[0][1:3] == ("playable", "staged")
           or h.queue()[0][1:3] == ("playable", "delivered"), "press: one press puts it on the console (%s)" % what, (d, h.slots, h.queue()))
        ok(h.tree(LEO_HOME) == sorted(want), "press: what was published beside it is in the item's own folder on this PC (%s)" % what, h.tree(LEO_HOME))
        ok(P._json_object(get(h.file(LEO_HOME + "/language.json"))) == {"God mode": "Modo dios", "Fly": "", "Two": ""},
           "press: what was filled in on this PC is kept, with the new version's texts (%s)" % what, get(h.file(LEO_HOME + "/language.json")))
        ok(h.left() == [] and os.path.isdir(h.up) and not h.updates()["drops"] and not h.row("leonidaloader").get("newer"),
           "press: one press, and the Updates folder is empty (%s)" % what, (h.left(), h.updates()["drops"], h.row("leonidaloader")))
        ok(not [x for x in h.learned if x[2]], "press: no project's name is written down for bytes nobody knows it to have published (%s)" % what, h.learned)

    # ---- an app, as a folder and as its archive; a project that is on GitHub with an older one
    for what in ("folder", "zip"):
        h = House()
        tid, repo = "PPSA99170", CUR["homebrews"]["PPSA99170"]["repo"]
        h.titles[("ps5", tid)] = ("", "v6", "01.00")
        files = app(tid, "01.000.000", b"ten")
        if what == "folder":
            h.drop(dict(("MihawkOS_v10/" + k, v) for k, v in files.items()))
            h.drop({"MihawkOS_v10/README.md": b"read"})
        else:
            h.drop({"MihawkOS_v10.zip": zipped(files)})
        h.git[repo] = rel_of("v9", ("PS5_MihawkOS_v9.zip", b"nine"))
        r = h.row(tid)
        d = h.press(tid)
        home = next((i for i in h.run(lambda: h.h()._pl_items()) if i["id"] == tid), {})
        lp = os.path.dirname(h.file(home.get("path") or "x"))
        ok(r.get("tag") == "v10" and r.get("newer") and r.get("have") == "v6" and d.get("ok") and not h.net and h.titles[("ps5", tid)][1] == "v10"
           and get(os.path.join(lp, tid, "eboot.bin")) == files[tid + "/eboot.bin"] and h.left() == [],
           "press: an app goes the same way (%s)" % what, (r.get("tag"), r.get("have"), d, h.net, h.titles, h.queue(), h.left()))
        note = P.read_release_doc(os.path.join(lp, tid))
        if what == "folder":
            ok(note.get("tag") == "v10" and not note.get("sha256") and not note.get("repo") and h.titles[("ps5", tid)][0] == "" and os.path.isfile(os.path.join(lp, "README.md")),
               "press: an app folder goes the same way, and no checksum of this app's archive is written down", (note, h.titles, os.listdir(lp)))
            ok(not [n for n in os.listdir(lp) if n.lower().endswith((".zip", P.UNPACKED_SUFFIX))],
               "press: the archive this app made of an app folder is not kept beside the app", os.listdir(lp))

    # ---- an app's archive that says no version, for a console that never had it
    h = House()
    tid = "PPSA99170"
    h.drop({"MihawkOS.zip": zipped(app(tid, "01.000.000", b"ten"))})
    r = h.row(tid)
    h.press(tid, "get")
    h.tick()
    ok(r.get("fresh") == 1 and ("ps5", tid) in h.titles and h.left() == [] and not h.notes(),
       "press: an app's archive that says no version leaves the folder once the app is on the console", (r, h.titles, h.left(), h.notes(), h.queue()))

    # ---- one console set up, and a release with a file for each
    h = House(consoles=("ps5",))
    a5, b5, b4 = ftpsrv("PS5", b"one"), ftpsrv("PS5", b"two"), ftpsrv("PS4", b"two")
    h.slots[("ps5", "ftpsrv")] = (sha(a5), "v1.0")
    put(h.file("Payloads/PS5/FTP server/ftpsrv.elf"), a5)
    h.drop({"ftpsrv-v1.1.zip": zipped({"ftpsrv-ps5.elf": b5, "ftpsrv-ps4.elf": b4, "LICENSE": b"gpl"})})
    r = h.row("ftpsrv")
    h.press("ftpsrv")
    h.tick()
    ok(r.get("local") and h.slots[("ps5", "ftpsrv")] == (sha(b5), "v1.1") and h.left() == [] and get(h.file("Payloads/PS4/ftpsrv/ftpsrv-ps4.elf")) == b4,
       "press: with one console set up, a release with a file for each console leaves the folder", (r, h.slots, h.left(), h.tree("Payloads")))
    seen = []
    for how in ("panel", "hand"):
        h = House(consoles=("ps5",))
        a5, b5, b4, c4 = ftpsrv("PS5", b"one"), ftpsrv("PS5", b"two"), ftpsrv("PS4", b"two"), ftpsrv("PS4", b"one")
        put(h.file("Payloads/PS4/FTP server/ftpsrv-ps4.elf"), c4)        # (this PC has the PS4's already, of a version nobody knows)
        both = zipped({"ftpsrv-ps5.elf": b5, "ftpsrv-ps4.elf": b4, "LICENSE": b"gpl"})
        if how == "panel":
            h.slots[("ps5", "ftpsrv")] = (sha(a5), "v1.0")
            put(h.file("Payloads/PS5/FTP server/ftpsrv.elf"), a5)
            r = first(h.panel_drop({"ftpsrv.zip": both})).get("outcome")
        else:
            h.drop({"ftpsrv.zip": both})
            r = h.row("ftpsrv").get("fresh")
            h.press("ftpsrv", "get")
        h.tick()
        seen.append((r, h.slots.get(("ps5", "ftpsrv"), ("",))[0] == sha(b5), get(h.file("Payloads/PS4/FTP server/ftpsrv-ps4.elf")) == c4,
                     [p.rsplit("/", 1)[-1] if p.startswith(U.OPENED + "/") else p for p in h.left()], h.notes()))
    ok(seen == [("update", True, True, [], []),
                (1, True, True, [U.STATE_NAME, "LICENSE", "ftpsrv-ps4.elf", "ftpsrv.zip"], [("ftpsrv.zip", "phb_drop_kept", "")])],
       "press: ...also when the file for the console nobody has set up says no version, and this PC has that item already", seen)

    # ---- a file an item does not work without, put in by hand beside it
    tid = "PPSA99203"
    for again in (False, True):
        h = House()
        h.drop({"PS5SX2-vk-285-177.zip": zipped(app(tid, "01.000.000", b"sx2")), "PS5SXHelper.elf": elf("the PS5SX2 helper")})
        r = h.row(tid)
        h.press(tid, "get", work=not again)
        if again:                                                     # (the app was closed before its row began)
            h.start()
            e = list(S.pl_owed(h.srv).values())
            h.run(lambda: [h.h()._pl_owed_go(x, h.h()._pl_find(x["item"], "PS5"), "ps5") for x in e])
            h.work()
        h.tick()
        ok(r.get("fresh") == 1 and r.get("local") == {"name": "PS5SX2-vk-285-177.zip"} and ("ps5", tid) in h.titles
           and get(h.file("Homebrews/PS5/PS5SX2/PS5SXHelper.elf")) == elf("the PS5SX2 helper") and h.left() == [] and not h.notes(),
           "press: ...also when the next start finishes its press" if again else
           "press: a file an item does not work without, put in by hand beside it, goes with it and leaves the folder with it",
           (r, h.titles, h.tree("Homebrews/PS5"), h.left(), h.notes(), h.queue()))
    h = House()
    h.drop({"PS5SX2-bundle.zip": zipped({"PS5SX2-vk-285-177.zip": zipped(app(tid, "01.000.000", b"sx2")), "README.md": b"how to"}),
            "PS5SXHelper.elf": elf("the PS5SX2 helper")})                # (an archive that is opened, the helper beside it)
    r = h.row(tid)
    h.press(tid, "get")
    h.tick()
    ok(r.get("fresh") == 1 and r.get("local") == {"name": "PS5SX2-bundle.zip"} and ("ps5", tid) in h.titles
       and get(h.file("Homebrews/PS5/PS5SX2/PS5SXHelper.elf")) == elf("the PS5SX2 helper") and h.left() == [] and not h.notes(),
       "press: ...also beside an archive that holds the item, with more in it", (r, h.titles, h.tree("Homebrews/PS5"), h.left(), h.notes(), h.queue()))

    # ---- what a press reads: what was read already, and nothing it would have to wait for
    h = House()
    h.drop({"kstuff.elf": kstuff("1.04")})
    h.tick()                                                          # (what was there has been read)
    late = put(os.path.join(h.up, "PS5SX2-vk-1.zip"), zipped(app("PPSA99203", "01.000.000", b"late")))
    put(os.path.join(h.up, "some game.pkg"), b"\0" * 5000, age=0)      # (still arriving)
    it = next(i for i in h.run(lambda: h.h()._pl_items()) if i["id"] == "ftpsrv" and i["platform"] == "PS5")
    t0 = time.time()
    got = h.run(lambda: h.h()._pl_drop(it, True))
    took, d = time.time() - t0, S.pl_drops(h.srv)
    ok(got is None and took < 2.5 and d._known(late, U._sig_of(os.stat(late))) is None,
       "press: a press waits for no other file, and opens none it was not shown", (got, took))
    r = first(h.panel_drop({"my tool.elf": elf("a tool of my own")}))
    ok(r.get("outcome") == "stored" and d._known(late, U._sig_of(os.stat(late))) is None, "press: ...nor does a drop on the panel", r)
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.03")), "v1.03")
    big = put(os.path.join(h.up, "some game.elf"), elf("a big thing nobody knows"), age=600)
    put(os.path.join(h.up, "otherproj-v2.zip"), zipped({"other-ps5.elf": elf("other"), "README.md": b"x"}), age=600)
    d = S.pl_drops(h.srv)
    alone = lambda: d._known(big, U._sig_of(os.stat(big))) is None and not os.path.isdir(os.path.join(h.up, U.OPENED))      # noqa: E731
    it = next(i for i in h.run(lambda: h.h()._pl_items()) if i["id"] == "ftpsrv" and i["platform"] == "PS5")
    got = [h.run(lambda: h.h()._pl_drop(it)), h.run(lambda: h.h()._pl_drop(it, "job-1"))]
    was = alone()
    r = first(h.panel_drop({"kstuff.elf": kstuff("1.04")}, work=False))
    was = [was, alone()]
    seen, real = [], S.Handler._pl_drop

    def spy(self, it, job=None, body=None):
        u = real(self, it, job, body)
        seen.append(alone())
        return u
    S.Handler._pl_drop = spy
    try:
        h.work()
    finally:
        S.Handler._pl_drop = real
    ok(got == [None, None] and was == [True, True] and r.get("outcome") == "update" and seen and all(seen) and h.slots[("ps5", "kstuff")][1] == "v1.04",
       "press: ...also right after the app has started: a press, a drop on the panel and its own row read no other file", (got, was, r, seen, h.slots))

    # ---- a package nobody had, for the PS4
    h = House()
    pkg = PB.cnt(title="Resonance", title_id="DCST00001", app_ver="09.10")
    h.drop({"Resonance v9.10.pkg": bytes(pkg)})
    d = h.press("DCST00001", "get", "PS4", "ps4")
    ok(d.get("ok") and ("ps4", "DCST00001") in h.titles and h.left() == [] and h.tree("Homebrews/PS4") == ["Resonance/Resonance v9.10.pkg"],
       "press: what a console never had is got", (d, h.titles, h.left(), h.tree("Homebrews/PS4"), h.queue()))

    # ---- one release for both consoles
    h = House()
    a5, b5, b4 = ftpsrv("PS5", b"one"), ftpsrv("PS5", b"two"), ftpsrv("PS4", b"two")
    h.slots[("ps5", "ftpsrv")] = (sha(a5), "v1.0")
    h.drop({"ftpsrv-v1.1.zip": zipped({"ftpsrv-ps5.elf": b5, "ftpsrv-ps4.elf": b4, "LICENSE": b"gpl"})})
    ok(h.row("ftpsrv").get("newer") and h.row("ftpsrv", "ps4").get("fresh") == 1, "press: (a release with a file for each console)", (h.row("ftpsrv"), h.row("ftpsrv", "ps4")))
    h.press("ftpsrv")
    ok(h.slots[("ps5", "ftpsrv")] == (sha(b5), "v1.1") and h.left() == [] and get(h.file("Payloads/PS4/ftpsrv/ftpsrv-ps4.elf")) == b4 and "ftpsrv/LICENSE" in h.tree("Payloads/PS4")
       and ("ps4", "ftpsrv") not in h.slots, "press: one press finishes a release for both consoles", (h.slots, h.left(), h.tree("Payloads")))

    # ---- what stops it
    h = House(carried={})
    old_pc(h)
    h.drop(MENU)
    h.fail = "apply"
    h.press("leonidaloader")
    ok(h.queue()[0][1] == "error" and h.left() == sorted(MENU) and h.row("leonidaloader").get("newer"), "press: a delivery that failed leaves everything where it is",
       (h.queue(), h.left(), h.row("leonidaloader")))
    h.fail = ""
    h.press("leonidaloader")
    ok(h.left() == [] and h.slots[("ps5", "leonidaloader")][1] == "v0.6", "press: ...and the next press finishes it", (h.left(), h.slots, h.queue()))

    h = House(carried={})
    old_pc(h)
    h.drop(MENU)
    h.updates()
    h.on["ps5"] = False
    h.press("leonidaloader")
    ok([o[0] for o in h.owed()] == ["leonidaloader"] and h.left() == [] and h.slots[("ps5", "leonidaloader")][1] == "v0.5",
       "press: for a console that is off it is owed, and the folder is empty all the same", (h.owed(), h.left(), h.queue()))
    h.start()
    h.on["ps5"] = True
    e = list(S.pl_owed(h.srv).values())
    h.run(lambda: [h.h()._pl_owed_go(x, h.h()._pl_find(x["item"], "PS5"), "ps5") for x in e])
    h.work()
    ok(h.slots[("ps5", "leonidaloader")][0] == sha(leonida("0.6")) and not h.owed() and not h.net, "press: ...and goes there by itself from the item's own folder", (h.slots, h.owed(), h.queue()))

    # ---- one that says no version, dropped on the panel of a console that is off; the project has another one by then
    tid = "PPSA99170"
    mine = app(tid, "01.000.000", b"mine, no version")
    twin = dict(D.CFG["consoles"][0], id="ps5-2", name="PS5 Pro", ip="10.250.0.6", console_id="cid6")
    D.CFG["consoles"].append(twin)
    seen = []
    try:
        for off in ("ps5", "ps5-2"):
            h = House(consoles=("ps5", off))
            if off == "ps5-2":                                        # (a second PS5, which has v6 of it, stays on)
                h.on[off] = True
                was = h.answer
                h.answer = lambda fid, was=was, h=h: ((dict(was("ps5"), console="cid6", state=_of(h, "ps5-2")) if h.on.get("ps5-2") else None)
                                                      if fid == "ps5-2" else was(fid))
                h.titles[("ps5", tid)] = ("", "v6", "01.00")
            h.git[CUR["homebrews"][tid]["repo"]] = rel_of("v12", ("PS5_MihawkOS_v12.zip", zipped(app(tid, "01.000.000", b"twelve"))))
            h.on[off] = False
            d = first(h.panel_drop({"MihawkOS.zip": zipped(mine)}, con=off))
            h.start()
            h.on[off] = True
            del h.asked[:], h.net[:]
            e = list(S.pl_owed(h.srv).values())
            h.run(lambda: [h.h()._pl_owed_go(x, h.h()._pl_find(x["item"], "PS5"), x["fid"]) for x in e])
            h.work()
            h.tick()
            home = next((i for i in h.run(lambda: h.h()._pl_items()) if i["id"] == tid), {})
            lp = os.path.dirname(h.file(home.get("path") or "x"))
            seen.append((d.get("why"), [(x["fid"], x.get("word") is not None) for x in e], (off, tid) in h.titles, h.titles.get(("ps5", tid)) if off != "ps5" else "",
                         get(os.path.join(lp, tid, "eboot.bin")) == mine[tid + "/eboot.bin"], h.asked, h.net, h.left()))
    finally:
        D.CFG["consoles"].remove(twin)
    ok(seen == [("phb_drop_waits", [(off, True)], True, "" if off == "ps5" else ("", "v6", "01.00"), True, [], [], []) for off in ("ps5", "ps5-2")],
       "press: one that says no version, dropped on the panel of a console that is off, is what goes there when it is on - and the folder is empty", seen)

    # ---- the app is closed: before the copy, and right after it
    h = House(carried={})
    old_pc(h)
    h.drop(MENU)
    h.press("leonidaloader", work=False)
    h.start()
    e = list(S.pl_owed(h.srv).values())
    ok([x["item"] for x in e] == ["leonidaloader"] and h.left() == sorted(MENU), "press: the app closed before the copy: it is still owed, and the file is still there", (h.owed(), h.left()))
    h.run(lambda: [h.h()._pl_owed_go(x, h.h()._pl_find(x["item"], "PS5"), "ps5") for x in e])
    h.work()
    ok(h.slots[("ps5", "leonidaloader")][1] == "v0.6" and h.left() == [], "press: ...and the next start finishes the press", (h.slots, h.left(), h.queue()))
    h = House(carried={})
    old_pc(h)
    h.drop(MENU)
    h.press("leonidaloader", work=False)
    h.start()
    big, stop, hashed, real_sha = os.path.join(h.up, "some game.elf"), [], [], P.sha256_cached

    def grow():                                                       # (somebody copies a big file into the folder just then)
        with io.open(big, "wb") as f:
            f.write(elf("a big thing nobody knows"))
            t0 = time.time()
            while time.time() - t0 < 6 and not stop:
                f.write(b"\0" * 4096)
                f.flush()
                time.sleep(0.2)
    th = threading.Thread(target=grow, daemon=True)
    th.start()
    time.sleep(0.5)
    e = list(S.pl_owed(h.srv).values())
    h.run(lambda: [h.h()._pl_owed_go(x, h.h()._pl_find(x["item"], "PS5"), "ps5") for x in e])
    seen, real = [], S.Handler._pl_drop

    def spy(self, it, job=None, body=None):
        t0, n = time.time(), len(hashed)
        u = real(self, it, job, body)
        seen.append(((u or {}).get("drop"), round(time.time() - t0, 1), len(hashed) - n))
        return u
    S.Handler._pl_drop = spy
    P.sha256_cached = lambda p: (hashed.append(p) if p == big else None) or real_sha(p)
    try:
        h.work()
    finally:
        S.Handler._pl_drop, P.sha256_cached = real, real_sha
        stop.append(1)
        th.join()
    ok([x.get("drop") for x in e] == [["LeonidaMenu_v0.6"]] and len(seen) == 1 and seen[0][0] == "LeonidaMenu_v0.6" and seen[0][1] < 2.5
       and seen[0][2] == 0 and h.slots[("ps5", "leonidaloader")][1] == "v0.6" and h.left() == ["some game.elf"],
       "press: ...and started again by the next run it reads the drop its press was made on, and waits for no other file",
       ([x.get("drop") for x in e], seen, h.slots, h.left(), h.queue()))
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.03")), "v1.03")
    h.git[KNG["repo"]] = rel_of("v1.04", ("kstuff.elf", kstuff("1.04")))
    h.press("kstuff-ng", work=False)
    h.start()
    h.tick()                                                          # (the first look of this run: the folder is empty)
    big = put(os.path.join(h.up, "some game.elf"), elf("a big thing nobody knows"), age=600)
    h.srv.drops._look = (0.0, "", None)                               # (it came later than that look)
    e = list(S.pl_owed(h.srv).values())
    h.run(lambda: [h.h()._pl_owed_go(x, h.h()._pl_find(x["item"], "PS5"), "ps5") for x in e])
    seen, real = [], S.Handler._pl_drop

    def spy(self, it, job=None, body=None):
        u = real(self, it, job, body)
        seen.append(S.pl_drops(h.srv)._known(big, U._sig_of(os.stat(big))) is None)
        return u
    S.Handler._pl_drop = spy
    try:
        h.work()
    finally:
        S.Handler._pl_drop = real
    ok([x["item"] for x in e] == ["kstuff-ng"] and seen == [True] and h.net == ["https://example/kstuff.elf"],
       "press: ...and one the last run left waits for no file that came after the start", (e, seen, h.net, h.queue()))
    h = House(carried={})
    old_pc(h)
    h.drop(MENU)
    copy(h, "leonidaloader")
    h.tick()
    ok(h.left() == sorted(MENU), "press: (copied, the console still behind it: nothing is taken away)", h.left())
    h.slots[("ps5", "leonidaloader")] = (sha(leonida("0.6")), "v0.6")     # (another PC was faster, or it arrived just before)
    h.start()
    h.tick()
    ok(h.left() == [], "press: the app closed right after the copy: the next start empties the folder", h.left())

    # ---- a newer one is here, or there
    h = House(carried={})
    old_pc(h, "0.7", "0.5")
    h.drop(MENU)
    h.press("leonidaloader")
    ok(h.slots[("ps5", "leonidaloader")][0] in (sha(leonida("0.7")), sha(leonida("0.5"))) and not any(a[1] == sha(leonida("0.6")) for a in h.applied)
       and h.left() == sorted(MENU), "press: a newer copy on this PC is never replaced by the drop", (h.slots, h.applied, h.left()))
    h = House(carried={})
    old_pc(h, "0.5", "0.7")
    h.drop(MENU)
    ok(not h.row("leonidaloader").get("newer") and h.notes() == [("LeonidaMenu_v0.6", "phb_drop_older", "PS5")], "press: ...and an older one than the console's is a note", (h.row("leonidaloader"), h.notes()))
    d = h.press("leonidaloader")
    ok(h.slots[("ps5", "leonidaloader")][1] == "v0.7" and not h.applied, "press: never a downgrade, whoever presses", (d, h.slots, h.applied))

    # ---- what the app carries
    box = os.path.join(h.at, "app")
    for n in ("language.json", "CHANGELOG.txt"):
        put(os.path.join(box, "leonida", n), words(**{"God mode": ""}) if n.endswith("json") else b"0.6 of the app")
    carried = {"carried/PS5/leonidaloader.elf": put(os.path.join(box, "leonidaloader.elf"), leonida("0.6")), "carried/PS5/leonida": os.path.join(box, "leonida")}
    h = House(carried=carried)
    old_pc(h, "0.6", "0.6")
    h.drop(dict((k.replace("0.6", "0.7"), leonida("0.7") if k.endswith(".elf") else v) for k, v in MENU.items()))
    r = h.row("leonidaloader")
    h.press("leonidaloader")
    ok(r.get("tag") == "v0.7" and r.get("local") and h.slots[("ps5", "leonidaloader")] == (sha(leonida("0.7")), "v0.7") and h.left() == []
       and h.tree(LEO_HOME).count("LeonidaLoader_v0.7.elf") == 1 and "LeonidaLoader_v0.6.elf" not in h.tree(LEO_HOME),
       "press: a newer one than the app's own goes the same way", (r, h.slots, h.left(), h.tree(LEO_HOME), h.queue()))


def copy(h, ident, plat="PS5"):
    """A press's own Queue row, as far as its copy into the item's folder on this PC: the press is made on the row the list
    showed, then its row runs - and the app is closed before that row delivers anything."""
    h.updates()
    it = h.run(lambda: h.h()._pl_find(ident, plat))
    h.run(lambda: h.h()._pl_drop(it))
    return h.run(lambda: D._doc(h.h()._payloads_update({"id": ident, "platform": plat, "_job": "job-copy", "deliver": 1})))


def first(d):
    return dict((d.get("results") or [{}])[0], all=d)


def t_drop():
    h = House(carried={})
    old_pc(h)
    body = leonida("0.6")
    at = "/api/payloads/drop?batch=batch-00001&path="
    raw = {"Content-Type": "application/octet-stream"}
    got = h.run(lambda: h.http([
        (at + "a.elf", dict(raw, **{"X-PMS-Request": None}), body), (at + "a.elf", dict(raw, Origin="https://evil.example"), body),
        (at + "a.elf", dict(raw, Origin="null"), body)]))
    ok([g[0] for g in got] == [403] * 3 and h.left() == [], "drop: an unmarked request, another site's and a page without an address store nothing", (got, h.left()))
    got = h.run(lambda: h.http([
        (at + "../../a.elf", raw, body), (at + "x/..%2F..%2Fa.elf", raw, body), (at + "C:/a.elf", raw, body), (at + "", raw, body),
        (at + "/".join("d%d" % i for i in range(13)), raw, body), ("/api/payloads/drop?batch=../..&path=a.elf", raw, body),
        (at + "a.elf", dict(raw, **{"Content-Length": None}), b""), (at + "a.elf", dict(raw, **{"Content-Length": str(1 << 40)}), b"")]))
    ok([g[0] for g in got] == [400] * 6 + [411, 413] and h.tree() == [LEO_HOME + "/LeonidaLoader_v0.5.elf"] and h.left() == [] and not os.path.exists(os.path.join(h.at, "a.elf"))
       and got[-1][1]["why"] == "phb_drop_big", "drop: a path that is none, a batch that is none and a missing length store nothing", (got, h.left()))
    got = h.run(lambda: h.http([(at + "a.elf", dict(raw, **{"Content-Length": str(len(body) + 9)}), body)]))
    ok(got[0][0] == 400 and got[0][1]["why"] == "phb_drop_broken" and [x for x in h.left() if not x.endswith("/")] == [], "drop: a body that stops short is said, and not kept", (got, h.left()))

    # ---- the release, as it was handed out: a folder
    h = House(carried={})
    old_pc(h)
    h.srv.fleet.consoles[0]["name"] = "PS5"
    d = h.panel_drop(MENU, work=False)
    res = d.get("results") or [{}]
    r = res[0]
    ok(all(s == (200, {"ok": True}) for s in h.sent) and d.get("ok") and len(res) == 1 and r.get("outcome") == "update" and r.get("job_id")
       and r.get("message") == "Leonida Menu 0.6 is on its way to the PS5"
       and (r.get("id"), r.get("platform"), r.get("version"), r.get("console")) == ("leonidaloader", "PS5", "0.6", "ps5"),
       "drop: a newer one is on its way at once", (h.sent, d))
    h.work()
    ok(h.slots[("ps5", "leonidaloader")] == (sha(body), "v0.6") and h.left() == [] and "LeonidaWebServer/server.mjs" in h.tree(LEO_HOME) and not h.asked,
       "drop: ...and is there, with its files on this PC, the folder empty and nobody asked", (h.slots, h.left(), h.tree(LEO_HOME), h.asked, h.queue()))
    n = len(h.applied)
    d = h.panel_drop(MENU)
    ok(first(d).get("outcome") == "same" and first(d).get("message") == "The PS5 has Leonida Menu v0.6 already" and len(h.applied) == n and h.left() == [],
       "drop: what the console has already is not sent again", (d, h.applied, h.left()))
    d = h.panel_drop({"LeonidaLoader_v0.4.elf": leonida("0.4")})
    ok(first(d).get("outcome") == "older" and first(d).get("args", {}).get("have") == "v0.6" and len(h.applied) == n and h.left() == [] and h.tree(LEO_HOME).count("LeonidaLoader_v0.4.elf") == 0,
       "drop: an older file changes nothing, and is taken away again", (d, h.applied, h.left()))

    # ---- its files one by one; not all of them
    h = House(carried={})
    old_pc(h)
    loose = dict((k.split("/", 1)[1], v) for k, v in MENU.items())
    d = h.panel_drop(loose, count=len(loose) + 1)
    ok(d.get("ok") is False and d.get("why") == "phb_drop_broken" and d.get("args") == {"file": "CHANGELOG.txt"}
       and d.get("message") == "CHANGELOG.txt did not arrive whole - drop it again" and d.get("results") == [] and not h.queue()
       and not os.path.exists(os.path.join(h.up, U.INCOMING)),
       "drop: a drop that did not arrive whole is said by the name of what was dropped, nothing is pressed and nothing of it is kept",
       (d, h.queue(), h.left()))
    d = h.panel_drop({"Mod/cache.tmp": b"x", "Mod/settings.ini.bak": b"y"}, batch="batch-00003")    # (counted by a page that counts them)
    ok(d == {"ok": True, "results": []} and not h.queue() and not os.path.exists(os.path.join(h.up, U.INCOMING)),
       "drop: a drop that did not arrive whole is said by the name of what was dropped, nothing is pressed and nothing of it is kept",
       ("nothing of it was stored - nothing to name", d, h.queue(), h.left()))
    d = h.panel_drop(loose, batch="batch-00002")
    ok([r.get("outcome") for r in d.get("results") or []] == ["update"] and "LeonidaWebServer/server.mjs" in h.tree(LEO_HOME) and h.left() == [],
       "drop: the files of one release are one drop", (d, h.left(), h.tree(LEO_HOME)))

    # ---- what is being written, or a program's backup, in what is dropped
    h = House(carried={})
    old_pc(h)
    files = dict(MENU, **{"LeonidaMenu_v0.6/LeonidaWebServer/cache.tmp": b"node left this", "LeonidaMenu_v0.6/language.json.bak": b"{}",
                          "LeonidaMenu_v0.6/~$notes.docx": b"a lock"})
    d = h.panel_drop(files, count=len(MENU))                          # (the page counts what was stored)
    ok([s for s in h.sent if s[1].get("skipped")] == [(200, {"ok": True, "skipped": True})] * 3 and all(s[0] == 200 for s in h.sent)
       and first(d).get("outcome") == "update" and h.slots[("ps5", "leonidaloader")][1] == "v0.6" and h.left() == []
       and not [p for p in h.tree() if p.endswith((".tmp", ".bak", ".docx"))],
       "drop: a file being written or a backup in what is dropped is left out, and the rest goes", (h.sent, d, h.left(), h.tree(LEO_HOME)))
    put(os.path.join(h.up, U.INCOMING, "batch-00009", "kstuff", "kstuff.elf"), kstuff("1.04"))
    put(os.path.join(h.up, U.INCOMING, "batch-00009", "kstuff", "kstuff.elf.crdownload"), b"half of it")
    names = h.run(lambda: S.pl_drops(h.srv).take(h.cfg, "batch-00009", "PS5", 1))
    ok(names == ["kstuff"] and h.left() == [U.STATE_NAME, "kstuff/kstuff.elf"], "drop: ...and so is one that something else is still writing there",
       (names, h.left()))

    # ---- what lay in the Updates folder before
    seen = []
    for kind in ("same", "update", "refused"):
        h = House()
        mine = put(os.path.join(h.up, "my notes.txt"), b"my own notes")
        h.slots[("ps5", "kstuff")] = (sha(kstuff("1.04" if kind == "same" else "1.03")), "v1.04" if kind == "same" else "v1.03")
        d = h.panel_drop({"photo.elf": b"\x7fELF" + b"\0" * 10} if kind == "refused" else {"kstuff.elf": kstuff("1.04")})
        seen.append((first(d).get("outcome"), get(mine), [p for p in h.tree() if "notes" in p], h.left()))
    ok(seen == [(k, b"my own notes", [], ["my notes.txt"]) for k in ("same", "update", "refused")],
       "drop: what lay in the Updates folder before is never part of a drop on the panel", seen)

    # ---- a name the Updates folder has already
    h = House()
    put(os.path.join(h.up, "mytool.elf"), elf("a tool put here by hand"))
    d = first(h.panel_drop({"mytool.elf": elf("a tool of my own")}))
    ok(d.get("outcome") == "stored" and d.get("message") == "mytool is new here and has a tile now" and d.get("name") == "mytool.elf"
       and h.tree("Payloads/PS5") == ["mytool/mytool.elf"]
       and h.left() == ["mytool.elf"], "drop: a payload nobody knows keeps the name it was dropped with", (d, h.tree("Payloads/PS5"), h.left()))

    # ---- two things that can be used, picked at once with a document: each is a drop of its own, and neither is lost
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.03")), "v1.03")
    d = h.panel_drop({"kstuff.elf": kstuff("1.04"), "newtool6.elf": elf("a tool nobody knows"), "README.md": b"# notes"})
    outs = sorted(r.get("outcome") for r in d.get("results") or [])
    ok(outs == ["refused", "stored", "update"] and h.slots[("ps5", "kstuff")][1] == "v1.04" and "newtool6/newtool6.elf" in h.tree("Payloads/PS5")
       and h.left() == [],
       "drop: two things that can be used, picked at once with a document, are each a drop of their own - neither is lost",
       (d, h.tree("Payloads/PS5"), h.left()))

    # ---- a name the Updates folder never reads
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.03")), "v1.03")
    d = h.panel_drop({".kstuff.elf": kstuff("1.04")})
    ok(first(d).get("outcome") == "update" and h.slots[("ps5", "kstuff")][1] == "v1.04" and not [p for p in h.left() if "kstuff" in p],
       "drop: a file whose name begins with a dot is read like any other, and does not stay", (d, h.left()))
    h = House()
    d = h.panel_drop({"Thumbs.db": b"thumbs of the folder"})
    ok(d == {"ok": True, "results": []} and not [p for p in h.left() if "Thumbs" in p],
       "drop: a system file alone is nothing to use, and nothing of it stays", (d, h.left()))

    # ---- an item's helper, dropped with it and alone
    h = House()
    tid = "PPSA99203"
    d = h.panel_drop({"PS5SX2-vk-285-177.zip": zipped(app(tid, "01.000.000", b"sx2")), "PS5SXHelper.elf": elf("the PS5SX2 helper")})
    h.tick()
    ok([(r.get("outcome"), r.get("id")) for r in d.get("results") or []] == [("get", tid)] and h.tree("Payloads/PS5") == []
       and "PS5SX2/PS5SXHelper.elf" in h.tree("Homebrews/PS5") and h.left() == [],
       "drop: a file an item does not work without, dropped with it, is that item's - never a tile of its own", (d, h.tree(), h.left()))
    lone = first(h.panel_drop({"PS5SXHelper.elf": elf("the PS5SX2 helper, again")}, batch="batch-00002"))
    ok(lone.get("outcome") == "refused" and lone.get("why") == "phb_drop_helper" and lone.get("message") == "PS5SXHelper.elf is part of PS5SX2 - add it together with PS5SX2"
       and len(lone["all"].get("results") or []) == 1 and h.tree("Payloads/PS5") == [] and h.left() == [],
       "drop: ...and dropped alone it is no tile either", (lone, h.tree()))
    h = House()
    d = h.panel_drop({"PS5SXHelper.elf": elf("the PS5SX2 helper"), "mytool.elf": elf("my very own tool")})
    ok(sorted((r.get("outcome"), r.get("why"), r.get("message")) for r in d.get("results") or []) == [
        ("refused", "phb_drop_helper", "PS5SXHelper.elf is part of PS5SX2 - add it together with PS5SX2"),
        ("stored", "phb_drop_stored", "mytool is new here and has a tile now")]
       and h.tree("Payloads/PS5") == ["mytool/mytool.elf"] and h.tree("Homebrews/PS5") == [] and h.left() == [],
       "drop: ...and dropped with a payload of the person's own it is said as its own item's too", (d, h.tree(), h.left()))
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.03")), "v1.03")
    d = h.panel_drop({"PS5SXHelper.elf": elf("the PS5SX2 helper"), "kstuff.elf": kstuff("1.04")})
    ok(sorted((r.get("outcome"), r.get("why"), r.get("message")) for r in d.get("results") or []) == [
        ("refused", "phb_drop_helper", "PS5SXHelper.elf is part of PS5SX2 - add it together with PS5SX2"),
        ("update", "phb_drop_goes", "Kstuff-NG 1.04 is on its way to the PS5")]
       and h.slots[("ps5", "kstuff")][1] == "v1.04" and h.tree("Payloads/PS5") == ["Kstuff-NG/kstuff.elf"] and h.left() == [],
       "drop: ...and dropped with another item it is said as its own item's", (d, h.slots, h.tree(), h.left()))
    h = House()
    lone = first(h.panel_drop({"download0.dat": DATA0}))
    ok((lone.get("outcome"), lone.get("why"), lone.get("message")) == ("refused", "phb_drop_helper", DATA0_SAID) and len(lone["all"].get("results") or []) == 1
       and h.tree("Payloads/PS5") == [] and h.left() == [], "drop: ...also one that is no payload", (lone, h.tree(), h.left()))
    h = House()
    h.drop({"PS5SXHelper.elf": elf("the PS5SX2 helper, put here by hand")})
    before = h.notes()
    d = h.panel_drop({"PS5SX2-vk-285-177.zip": zipped(app(tid, "01.000.000", b"sx2"))})
    h.tick()
    ok([n[1] for n in before] == ["phb_drop_helper"] and first(d).get("outcome") == "get" and ("ps5", tid) in h.titles
       and h.left() == ["PS5SXHelper.elf"] and "PS5SX2/PS5SXHelper.elf" not in h.tree("Homebrews/PS5"),
       "drop: ...and one put in by hand stays where it is when its item is dropped on the panel", (before, d, h.left(), h.tree("Homebrews/PS5")))

    # ---- a copy of a file put in by hand, dropped on the panel because its note says so
    h = House()
    h.titles[("ps5", tid)] = ("", "", "01.00")                        # (the PS5 has PS5SX2, and names no version for it)
    sx2 = zipped(app(tid, "01.000.000", b"182"))
    h.drop({"PS5SX2-vk-285-182.zip": sx2})
    before = h.notes()
    d = first(h.panel_drop({"PS5SX2-vk-285-182.zip": sx2}))
    h.tick()
    ok(before == [("PS5SX2-vk-285-182.zip", "phb_drop_nover", "PS5")] and d.get("outcome") == "update" and ("ps5", tid) in h.titles
       and h.left() == [] and not h.notes(),
       "drop: a file that says no version, put in by hand and then dropped on the panel as its note says, leaves the folder with the drop",
       (before, d, h.left(), h.notes(), h.queue()))
    h = House()
    tool = elf("another tool of my own")
    h.drop({"othertool.elf": tool})
    before = h.notes()
    d = first(h.panel_drop({"othertool.elf": tool}))
    h.tick()
    ok([n[1] for n in before] == ["phb_drop_unknown"] and d.get("outcome") == "stored" and h.tree("Payloads/PS5") == ["othertool/othertool.elf"]
       and h.left() == [] and not h.notes(),
       "drop: ...and so does a payload of the person's own, once the same file dropped on the panel has its tile", (before, d, h.tree(), h.left(), h.notes()))
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.03")), "v1.03")
    h.drop({"ftpsrv_v9.elf": ftpsrv("PS5", b"put here by hand")})     # (another item's, which the PS5 does not have)
    fresh = h.row("ftpsrv").get("fresh")
    d = first(h.panel_drop({"kstuff.elf": kstuff("1.04")}))
    h.tick()
    ok(fresh == 1 and d.get("outcome") == "update" and h.slots[("ps5", "kstuff")][1] == "v1.04" and h.left() == ["ftpsrv_v9.elf"]
       and h.tree("Payloads/PS5") == ["Kstuff-NG/kstuff.elf"] and h.row("ftpsrv").get("fresh") == 1,
       "drop: ...but the end of one press ends no other file of the folder", (fresh, d, h.slots, h.left(), h.tree("Payloads/PS5")))

    # ---- an app folder, with a note of the person's own in the folder
    h = House()
    tid9 = "PPSA99170"
    put(os.path.join(h.up, "my notes.txt"), b"my own notes")
    d = first(h.panel_drop(dict(("MihawkOS_v10/" + k, v) for k, v in app(tid9, "01.000.000", b"ten").items())))
    h.tick()
    ok(d.get("outcome") == "get" and ("ps5", tid9) in h.titles and h.left() == ["my notes.txt"],
       "drop: an app folder dropped on the panel leaves nothing of itself in the Updates folder, whatever else lies there", (d, h.left(), h.queue()))
    h, real, seen = House(), P.download_asset, []

    def looked(cfg, it, asset, **k):
        if not seen and U.OPENED in str(asset.get("here") or ""):
            seen.append(S.pl_drops_tidy(h.srv))                       # (the folder is looked at while the row copies what it made)
            seen.append(os.path.isfile(asset["here"]))
        return real(cfg, it, asset, **k)
    P.download_asset = looked
    try:
        d = first(h.panel_drop(dict(("MihawkOS_v10/" + k, v) for k, v in app(tid9, "01.000.000", b"ten").items())))
    finally:
        P.download_asset = real
    ok(seen[1:] == [True] and d.get("outcome") == "get" and ("ps5", tid9) in h.titles and h.left() == [],
       "drop: ...and what is made of it stays while its row copies it, whoever looks at the folder then", (seen, d, h.left(), h.queue()))
    h = House()
    h.drop(dict(("RetroArch/" + k, v) for k, v in app("PPSA99169", "01.000.000", b"one").items()))     # (another app, of the same size)
    d = first(h.panel_drop(dict(("MihawkOS_v10/" + k, v) for k, v in app(tid9, "01.000.000", b"ten").items())))
    h.tick()
    left = sorted(set(p.split("/")[0] for p in h.left()))
    ok(d.get("outcome") == "get" and ("ps5", tid9) in h.titles and ("ps5", "PPSA99169") not in h.titles and left == ["RetroArch"]
       and h.row("PPSA99169").get("local") == {"name": "RetroArch"},
       "drop: ...and an app folder of the same size put in by hand for another app stays, with its row", (d, left, h.titles, h.row("PPSA99169")))
    seen = []
    for more in ({}, {"MihawkOS/%s/empty.txt" % tid9: b""}):           # (the second: one file more, of the same size in all)
        h = House()
        h.titles[("ps5", tid9)] = ("", "", "01.00")                   # (the PS5 has it, and names no version for it)
        files = dict(("MihawkOS/" + k, v) for k, v in app(tid9, "01.000.000", b"mine").items())
        h.drop(dict(files, **more))
        before = h.notes()
        d = first(h.panel_drop(files))
        h.tick()
        seen.append((before, d.get("outcome"), [i.get("console") for i in h.installs], sorted(set(p.split("/")[0] for p in h.left())), h.notes()))
    nover = [("MihawkOS", "phb_drop_nover", "PS5")]
    ok(seen == [(nover, "update", ["ps5"], [], []), (nover, "update", ["ps5"], ["MihawkOS"], nover)],
       "drop: ...and so does an app folder that says no version, put in by hand and then dropped on the panel - but not one with a file more", seen)

    # ---- two consoles of one platform: what nobody can rank goes where it was dropped, and no further
    tid = "PPSA99170"
    two = dict(D.CFG["consoles"][0], id="ps5-2", name="PS5 Pro", ip="10.250.0.6", console_id="cid6")

    def pro(there):
        """A PC with a PS5 that has the app (`there`: what it says of it) and a PS5 Pro."""
        h = House()
        h.cfg["consoles"] = h.cfg["consoles"] + [two]
        h.on["ps5-2"] = True
        h.start()
        was = h.answer
        h.answer = lambda fid: dict(was("ps5"), console="cid6", state=_of(h, "ps5-2")) if fid == "ps5-2" else was(fid)
        if there:
            h.titles[("ps5", tid)] = there
        return h
    D.CFG["consoles"].append(two)
    try:
        h = pro(("", "v6", "01.00"))
        d = first(h.panel_drop({"MihawkOS.zip": zipped(app(tid, "01.000.000", b"which?"))}, con="ps5-2"))
        ok((d.get("outcome"), d.get("console")) == ("get", "ps5-2") and h.titles[("ps5", tid)] == ("", "v6", "01.00") and ("ps5-2", tid) in h.titles
           and [i.get("console") for i in h.installs] == ["ps5-2"],
           "drop: one that says no version goes to the console it was dropped for, and to no other that has the item", (d, h.titles, h.installs, h.queue()))
        d = first(h.panel_drop({"MihawkOS_v10.zip": zipped(app(tid, "01.000.000", b"ten"))}, con="ps5-2", batch="batch-00002"))
        ok(d.get("outcome") in ("update", "get") and h.titles[("ps5", tid)][1] == "v6" and h.titles[("ps5-2", tid)][1] == "v10",
           "drop: ...and one with a newer version goes to the console it was dropped for alone - the other keeps its own", (
               d, h.titles, h.installs, h.queue()))
        seen = []
        for name in ("MihawkOS_v0.9.zip", "MihawkOS_v10.zip"):
            h = pro(("", "", "01.00"))                                # (the PS5 has it, and names no version for it)
            d = first(h.panel_drop({name: zipped(app(tid, "01.000.000", name.encode()))}, con="ps5-2"))
            h.tick()
            seen.append((d.get("outcome"), d.get("console"), [i.get("console") for i in h.installs], h.titles[("ps5", tid)],
                         h.titles.get(("ps5-2", tid), ("", ""))[1], h.left()))
        ok(seen == [("get", "ps5-2", ["ps5-2"], ("", "", "01.00"), v, []) for v in ("v0.9", "v10")],
           "drop: ...and so does one that says a version, where another console that has the item names none for it", seen)

        # ---- ...and the presses of the list around it, while its row waits for its turn; the project has v12 by then
        v12 = rel_of("v12", ("PS5_MihawkOS_v12.zip", zipped(app(tid, "01.000.000", b"twelve"))))
        mine = app(tid, "01.000.000", b"mine, no version")

        def eboot(h):
            home = next((i for i in h.run(lambda: h.h()._pl_items()) if i["id"] == tid), {})
            return get(os.path.join(os.path.dirname(h.file(home.get("path") or "x")), tid, "eboot.bin"))
        seen = []
        for order in (("drop", "list"), ("list", "drop")):
            h = pro(("", "v6", "01.00"))
            h.git[CUR["homebrews"][tid]["repo"]] = v12
            for p in order:
                if p == "drop":
                    d = first(h.panel_drop({"MihawkOS.zip": zipped(mine)}, con="ps5-2", work=False))
                else:
                    h.press(tid, mode="update", con="ps5", work=False)
            rows = len(h.srv.queue.snapshot())
            h.work()
            # (4.0.3: the drop's row can finish while the other console's row of the same item is still in the queue - two
            # workers - and its tidy then waits for the app's next pass, as every other case here lets it run: h.tick())
            h.tick()
            seen.append((d.get("outcome"), rows, h.titles[("ps5", tid)], [i.get("console") for i in h.installs], eboot(h) == mine[tid + "/eboot.bin"],
                         h.net, h.left()))
        ok(seen == [("get", 2, ("", "v6", "01.00"), ["ps5-2"], True, ["https://example/PS5_MihawkOS_v12.zip"], [])] * 2,
           "drop: ...and a press of the list for another console, made just after it or just before, is a row of its own: it takes nothing of the drop, nor the drop of it",
           seen)
        h = pro(("", "v6", "01.00"))
        h.git[CUR["homebrews"][tid]["repo"]] = v12
        h.press(tid, mode="update", con="ps5", work=False)
        h.press(tid, mode="get", con="ps5-2", work=False)
        ok(len(h.srv.queue.snapshot()) == 1, "drop: ...while two presses of the list, for two consoles, are one row as ever", h.queue())
        h = House()
        h.titles[("ps5", tid)] = ("", "v6", "01.00")
        h.git[CUR["homebrews"][tid]["repo"]] = v12
        d = first(h.panel_drop({"MihawkOS.zip": zipped(mine)}, work=False))
        h.press(tid, mode="update", work=False)
        rows = len(h.srv.queue.snapshot())
        h.work()
        ok(d.get("outcome") == "update" and rows == 1 and h.titles[("ps5", tid)] == ("", "v6", "01.00") and not h.installs
           and h.net == ["https://example/PS5_MihawkOS_v12.zip"] and "MihawkOS.zip" in h.left(),
           "drop: ...but a press of the list for that same console, made after it, is the newest: its row is an ordinary one from then on",
           (d, rows, h.titles, h.installs, h.net, h.left(), h.queue()))
        h = pro(None)                                                 # (neither PS5 has it)
        was = h.answer
        h.answer = lambda fid, was=was, h=h: None if fid == "ps5-2" and not h.on["ps5-2"] else was(fid)
        h.git[CUR["homebrews"][tid]["repo"]] = v12
        h.updates("ps5-2")
        h.on["ps5-2"] = False
        d = first(h.panel_drop({"MihawkOS.zip": zipped(mine)}, work=False))
        h.press(tid, mode="get", con="ps5-2", work=False)
        rows = len(h.srv.queue.snapshot())
        h.work()
        h.tick()                                                      # (4.0.3: the watch's next pass, as above - two workers)
        ok(d.get("outcome") == "get" and rows == 2 and [i.get("console") for i in h.installs] == ["ps5"] and ("ps5", tid) in h.titles and eboot(h) == mine[tid + "/eboot.bin"]
           and [(e.get("fid"), e.get("why"), e.get("word")) for e in S.pl_owed(h.srv).values()] == [("ps5-2", "console-off", None)] and h.left() == [],
           "drop: ...and so is a press of the list for another console that is off: the drop goes where it was dropped, and that console is owed its own",
           (d, rows, h.installs, h.titles, eboot(h) == mine[tid + "/eboot.bin"], h.owed(), h.net, h.left(), h.queue()))

        # ---- two of them, each dropped on the panel of a PS5 of its own; one of the two is off
        h = pro(("", "v6", "01.00"))
        was = h.answer
        h.answer = lambda fid, was=was, h=h: None if fid == "ps5-2" and not h.on["ps5-2"] else was(fid)
        h.on["ps5-2"] = False
        a, b = app(tid, "01.000.000", b"for the Pro"), app(tid, "01.000.000", b"for the PS5")
        da = first(h.panel_drop({"MihawkOS-a.zip": zipped(a)}, con="ps5-2"))
        db = first(h.panel_drop({"MihawkOS-b.zip": zipped(b)}, con="ps5", batch="batch-00002"))
        ok((da.get("why"), db.get("outcome")) == ("phb_drop_waits", "update") and [i.get("console") for i in h.installs] == ["ps5"]
           and eboot(h) == b[tid + "/eboot.bin"] and [x for x in h.left() if x != U.STATE_NAME] == ["MihawkOS-a.zip"] and [x.get("word") is not None for x in S.pl_owed(h.srv).values()] == [True],
           "drop: two that say no version, each dropped on the panel of a PS5 of its own, go each where it was dropped",
           (da.get("why"), db.get("outcome"), [i.get("console") for i in h.installs], eboot(h) == b[tid + "/eboot.bin"], h.left(), h.owed(), h.queue()))

        # ---- the menu for both PS5s, dropped on the PS4's panel, while the shop on one of them is too old for it
        h = pro(None)
        h.carried = {}
        was = h.answer
        h.answer = lambda fid, was=was: dict(was(fid), shop_version="4.0.0") if fid == "ps5-2" else was(fid)
        old_pc(h)
        h.slots[("ps5-2", "leonidaloader")] = h.slots[("ps5", "leonidaloader")]
        d = first(h.panel_drop(dict(MENU), plat="PS4", con="ps4"))
        ok((d.get("outcome"), d.get("platform")) == ("update", "PS5") and h.slots[("ps5", "leonidaloader")] == (sha(leonida("0.6")), "v0.6")
           and h.slots[("ps5-2", "leonidaloader")][1] == "v0.5" and [a[0] for a in h.applied] == ["ps5"],
           "drop: ...and one for two consoles of its platform, where the shop on one is too old for it, goes to the other", (d, h.slots, h.applied, h.queue()))
    finally:
        D.CFG["consoles"].remove(two)

    # ---- a payload of the person's own, and what is none
    h = House()
    d = h.panel_drop({"my tool.elf": elf("a tool of my own")})
    ok(first(d).get("outcome") == "stored" and first(d).get("message") == "my tool is new here and has a tile now" and h.tree("Payloads/PS5") == ["my tool/my tool.elf"] and h.left() == [],
       "drop: a payload nobody knows gets its tile", (d, h.tree(), h.left()))
    said = [first(h.panel_drop({n: b})) for n, b in (
        ("x.rar", b"Rar!\x1a\x07\x01\x00" + b"x" * 600), ("photo.jpg", b"\xff\xd8\xff" + b"2" * 90), ("game.pkg", bytes(PB.cnt(title="A Game", title_id="CUSA00001"))),
        ("a.zip", zipped({"readme.txt": b"1"})), ("empty.txt", b""))]
    ok([(r.get("outcome"), r.get("why")) for r in said] == [("refused", w) for w in ("phb_drop_unpack", "phb_drop_unknown", "phb_drop_unknown", "phb_drop_none", "phb_drop_unknown")]
       and h.left() == [] and all(r["message"] and "{" not in r["message"] for r in said), "drop: what is none is said, and taken away again",
       ([(r.get("outcome"), r.get("why"), r.get("message")) for r in said], h.left()))

    # ---- KSTUFF, from a project's page that has an older one by now; and a file with no version
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.03")), "v1.03")
    h.git[KNG["repo"]] = rel_of("v1.03", ("kstuff.elf", kstuff("1.03")))
    d = h.panel_drop({"kstuff (2).elf": kstuff("1.04")})
    ok(first(d).get("outcome") == "update" and h.slots[("ps5", "kstuff")] == (sha(kstuff("1.04")), "v1.04") and not h.asked and h.left() == []
       and h.tree("Payloads/PS5") == ["Kstuff-NG/kstuff.elf"], "drop: the newest KSTUFF is there with one drop", (d, h.slots, h.asked, h.left(), h.tree()))
    b = ftpsrv("PS5", b"mine")
    h.slots[("ps5", "ftpsrv")] = (sha(ftpsrv("PS5", b"one")), "v1.0")
    h.git[FTP["repo"]] = rel_of("v1.1", ("ftpsrv-ps5.elf", ftpsrv("PS5", b"two")))
    d = h.panel_drop({"ftpsrv.elf": b})
    ok(first(d).get("outcome") == "update" and h.slots[("ps5", "ftpsrv")][0] == sha(b) and not h.net and h.left() == [],
       "drop: one that says no version goes, because a person put it there", (d, h.slots, h.left(), h.queue()))
    n = len(h.applied)
    d = h.panel_drop({"ftpsrv (1).elf": b})
    ok(first(d).get("outcome") == "same" and len(h.applied) == n and h.left() == [], "drop: what the console has already is not sent again (by its bytes alone)", (d, h.applied))

    # ---- KSTUFF under another name than its project's, over this PC's older copy that is known to be the project's
    shipped = get(os.path.join(ROOT, "ps5-app", "onconsole", "payloads", "kstuff-ng.elf"))     # (1.04, which known-versions names)
    seen = []
    for how, name, body, was in (("panel", "kstuff-ng.elf", shipped, "kstuff.elf"), ("hand", "kstuff-ng.elf", shipped, "kstuff.elf"),
                                 ("panel", "Kstuff NG 1.04 (1).elf", shipped, "kstuff.elf"), ("panel", "kstuff-ng.elf", kstuff("1.05"), "kstuff.elf"),
                                 ("panel", "kstuff-ng.elf", kstuff("1.05"), "kstuff-ng.elf")):     # (this PC's copy under a name of its own)
        h = House()
        h.kv = {sha(kstuff("1.03")): {"version": "v1.03", "from": KNG["repo"], "asset": "kstuff.elf"}}
        put(h.file("Payloads/PS5/Kstuff-NG/" + was), kstuff("1.03"))
        h.slots[("ps5", "kstuff")] = (sha(kstuff("1.03")), "v1.03")
        if how == "panel":
            r = first(h.panel_drop({name: body})).get("outcome")
        else:
            h.drop({name: body})
            r = h.press("kstuff-ng").get("ok")
        rows = [i.get("path") for i in h.panel()["items"] if i.get("id") == "kstuff-ng"]
        seen.append((r, h.tree("Payloads/PS5"), get(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf")) == body, rows, h.slots[("ps5", "kstuff")][0] == sha(body), h.left()))
    # (...and a PS4 payload that is a .bin: ps4debug-NG's, known as ps4debug-ng.bin, dropped as ps4debug.bin)
    dbg = CUR["payloads"]["ps4debug-ng"]

    def debug(ver):
        return bytes(range(1, 9)) * 32 + dbg["marker"].encode() + b"\0" + b"ps4debug-NG by Pharaoh2k v" + ver.encode() + bytes(64)
    seen4 = []
    for how in ("panel", "hand"):
        h = House()
        h.kv = {sha(debug("1.2")): {"version": "v1.2", "from": dbg["repo"], "asset": "ps4debug-ng.bin"}}
        put(h.file("Payloads/PS4/ps4debug-NG/ps4debug-ng.bin"), debug("1.2"))
        h.slots[("ps4", "ps4debug-ng")] = (sha(debug("1.2")), "v1.2")
        if how == "panel":
            r = first(h.panel_drop({"ps4debug.bin": debug("1.3")}, plat="PS4", con="ps4")).get("outcome")
        else:
            h.drop({"ps4debug.bin": debug("1.3")})
            r = h.press("ps4debug-ng", plat="PS4", con="ps4").get("ok")
        rows = [i.get("path") for i in h.panel(con="ps4")["items"] if i.get("id") == "ps4debug-ng"]
        seen4.append((r, h.tree("Payloads/PS4"), get(h.file("Payloads/PS4/ps4debug-NG/ps4debug-ng.bin")) == debug("1.3"), rows,
                      h.files.get(("ps4", "/data/payloads/ps4debug-ng.bin")) == debug("1.3"), h.left()))
    ok(seen == [(r, ["Kstuff-NG/kstuff.elf"], True, ["Payloads/PS5/Kstuff-NG/kstuff.elf"], True, []) for r in ("update", True, "update", "update", "update")]
       and seen4 == [(r, ["ps4debug-NG/ps4debug-ng.bin"], True, ["Payloads/PS4/ps4debug-NG/ps4debug-ng.bin"], True, []) for r in ("update", True)],
       "drop: a payload called otherwise than its project calls it replaces the older copy on this PC in place, as an update from its page does",
       (seen, seen4))

    # ---- a project that publishes a build for each console model: what is dropped of the other build keeps its own name
    mv = CUR["payloads"]["ps5-mvfg"]
    home = "Game Mods/PS5/GTA 6/ps5-mvfg/"

    def mvfg(ver, build):
        return elf(mv["marker"], "PS5-MVFG V" + ver, build + " build")
    pro08, real_kv, seen = mvfg("0.8", "mvfg120"), P.known_versions, []
    for held, name, body, kv in (
            ("auto-mvfg120.elf", "auto-baseps5.elf", mvfg("0.9", "baseps5"), "auto-mvfg120.elf"),   # (this PC holds the Pro's)
            ("my mvfg.elf", "auto-mvfg120.elf", mvfg("0.9", "mvfg120"), "auto-mvfg120.elf"),        # (...under a name of its own)
            ("mvfg120.elf", "auto-baseps5.elf", mvfg("0.9", "baseps5"), "mvfg120.elf"),             # (another build the project has)
            ("auto-mvfg120.elf", "auto-baseps5.elf", mvfg("0.9", "baseps5"), "")):                  # (known-versions knows none)
        h = House()
        if kv:
            h.kv = {sha(pro08): {"version": "v0.8", "from": mv["repo"], "asset": kv}}
        else:
            P.known_versions = lambda root=None: dict((k, v) for k, v in real_kv(root).items() if v.get("from") != mv["repo"])
        try:
            put(h.file(home + held), pro08)
            h.slots[("ps5", P.proc_stem(held))] = (sha(pro08), "v0.8")
            r = first(h.panel_drop({name: body})).get("outcome")
            pc = dict((n, "new" if get(h.file(home + n)) == body else "held" if get(h.file(home + n)) == pro08 else "?") for n in h.tree(home))
            seen.append((r, pc, h.slots[("ps5", P.proc_stem(held))] == (sha(pro08), "v0.8"), h.left()))
        finally:
            P.known_versions = real_kv
    ok(seen == [("update", {"auto-baseps5.elf": "new", "auto-mvfg120.elf": "held"}, True, []), ("update", {"auto-mvfg120.elf": "new"}, True, []),
                ("update", {"auto-baseps5.elf": "new", "mvfg120.elf": "held"}, True, []), ("update", {"auto-baseps5.elf": "new"}, True, [])],
       "drop: a payload of another build of its project never takes the name of the build this PC holds, and keeps the one it has", seen)

    # ---- for the other console, for one nobody has, for one that is off
    h = House()
    d = h.panel_drop({"ftpsrv-ps4.elf": ftpsrv("PS4", b"two")})
    ok((first(d).get("outcome"), first(d).get("platform"), first(d).get("console")) == ("get", "PS4", "ps4") and h.slots.get(("ps4", "ftpsrv")), "drop: a file for the other console goes to that one", (d, h.slots, h.queue()))
    h = House(consoles=("ps5",))
    d = h.panel_drop({"ftpsrv-ps4.elf": ftpsrv("PS4", b"two")})
    ok(first(d).get("outcome") == "get" and first(d).get("why") == "phb_drop_waits_setup"
       and first(d).get("message") == "FTP server goes to the PS4 by itself once one is set up" and h.owed() and h.tree("Payloads/PS4"),
       "drop: ...and waits for the first one when there is none", (d, h.owed(), h.tree()))
    h = House(carried={})
    old_pc(h)
    h.updates()
    h.on["ps5"] = False
    d = h.panel_drop(MENU)
    ok(first(d).get("outcome") in ("update", "get") and first(d).get("why") == "phb_drop_waits"
       and first(d).get("message") == "Leonida Menu 0.6 goes to the PS5 by itself when it is on" and h.owed() and h.left() == [],
       "drop: for a console that is off it goes there by itself", (d, h.owed(), h.left(), h.queue()))
    h = House(carried={})
    old_pc(h)
    h.fail = "apply"
    h.panel_drop(MENU)
    ok(h.queue()[0][1] == "error" and [x for x in h.left() if x.endswith(".elf")] and h.row("leonidaloader").get("local"), "drop: one that failed stays, and is a row", (h.queue(), h.left()))


def t_clean():
    h = House(carried={})
    old_pc(h)
    put(h.file(LEO_HOME + "/README.txt"), b"read me, 0.5 - and my own notes")
    h.drop(MENU)
    h.drop({"LeonidaMenu_v0.6/other.elf": elf("somebody else's")})
    h.press("leonidaloader")
    ok(get(h.file(LEO_HOME + "/README.txt")) == b"read me, 0.5 - and my own notes" and "LeonidaMenu_v0.6/README.txt" in h.left(),
       "clean: a document with a line of the user's own is kept, and the new one stays in the Updates folder", (get(h.file(LEO_HOME + "/README.txt")), h.left()))
    d = h.updates()["drops"]
    ok([x for x in h.left() if x != U.STATE_NAME] == ["LeonidaMenu_v0.6/README.txt", "LeonidaMenu_v0.6/other.elf"] and len(d) == 1 and d[0]["why"] == "phb_drop_kept"
       and d[0]["message"] == "LeonidaMenu_v0.6 stays in the Updates folder - files in it that were not used: 2", "clean: what was not used stays, and is said", (h.left(), d))
    h.tick()
    ok("LeonidaMenu_v0.6/other.elf" in h.left(), "clean: ...also the next time the folder is looked at", h.left())

    h = House(carried={})
    old_pc(h)
    h.drop(MENU)
    h.press("leonidaloader")
    h.drop(dict((k.replace("0.6", "0.7"), leonida("0.7") if k.endswith(".elf") else v if k.endswith("json") else v + b" 0.7") for k, v in MENU.items()))
    h.updates()                                                       # (a press is made on the row the list shows)
    h.press("leonidaloader")
    ok(get(h.file(LEO_HOME + "/README.txt")) == b"read me, 0.6 0.7" and get(h.file(LEO_HOME + "/LeonidaWebServer/server.mjs")) == b"web 0.6 0.7" and h.left() == [],
       "clean: ...and the next version's documents replace the ones this lane put there", (h.tree(LEO_HOME), h.left()))

    # ---- the same release as a .zip, with a file of somebody else's in it
    h = House(carried={})
    old_pc(h)
    put(h.file(LEO_HOME + "/README.txt"), b"read me, 0.5 - and my own notes")
    h.drop({"LeonidaMenu_v0.6.zip": zipped(dict([(k.split("/", 1)[1], v) for k, v in MENU.items()] + [("other.elf", elf("somebody else's"))]))})
    h.updates()
    h.press("leonidaloader")
    h.tick()
    left, d = h.left(), h.updates()["drops"]
    ok(h.slots[("ps5", "leonidaloader")][1] == "v0.6" and "LeonidaMenu_v0.6.zip" in left
       and sorted(p.rsplit("/", 1)[-1] for p in left if p.startswith(U.OPENED + "/")) == ["README.txt", "other.elf"]
       and [(n["name"], n["why"], n["message"]) for n in d] == [("LeonidaMenu_v0.6.zip", "phb_drop_kept", "LeonidaMenu_v0.6.zip stays in the Updates folder - files in it that were not used: 2")]
       and get(h.file(LEO_HOME + "/README.txt")) == b"read me, 0.5 - and my own notes",
       "clean: an archive with a file in it that was not used stays, and is said", (left, d))

    # ---- what is left of a release for both consoles that was used: a file this PC has a newer one of
    seen = []
    for cons in (("ps5",), ("ps5", "ps4")):
        h = House(consoles=cons)
        a5, b5, b4, c4 = ftpsrv("PS5", b"one"), ftpsrv("PS5", b"two"), ftpsrv("PS4", b"two"), ftpsrv("PS4", b"three - newer")
        h.slots[("ps5", "ftpsrv")] = (sha(a5), "v1.0")
        put(h.file("Payloads/PS5/FTP server/ftpsrv.elf"), a5)
        put(h.file("Payloads/PS4/FTP server/ftpsrv-ps4_v1.2.elf"), c4)
        h.drop({"ftpsrv-v1.1.zip": zipped({"ftpsrv-ps5.elf": b5, "ftpsrv-ps4.elf": b4, "LICENSE": b"gpl"})})
        h.press("ftpsrv")
        h.tick()
        seen.append((h.slots[("ps5", "ftpsrv")][1], get(h.file("Payloads/PS4/FTP server/ftpsrv-ps4_v1.2.elf")) == c4, "ftpsrv-v1.1.zip" in h.left(),
                     [(n["name"], n["why"], n["message"]) for n in h.updates()["drops"]]))
    said = ("ftpsrv-v1.1.zip", "phb_drop_kept", "ftpsrv-v1.1.zip stays in the Updates folder - files in it that were not used: 2")
    ok(seen[0] == ("v1.1", True, True, [said]),
       "clean: what is left of a drop that was used, for a console nobody has set up and older than this PC's, is said as left", seen[0])
    ok(seen[1] == ("v1.1", True, True, [said]), "clean: ...and so is what is left that is older than this PC's, for a console that is set up", seen[1])

    # ---- the same file put back
    h = House()
    k5 = kstuff("1.05")
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.04")), "v1.04")
    h.drop({"kstuff.elf": k5})
    h.updates()
    h.press("kstuff-ng")
    gone = h.left()
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.04")), "v1.04")       # (the console went back)
    h.drop({"kstuff.elf": k5})
    h.tick()
    r = h.row("kstuff-ng")
    ok(gone == [] and h.left() == ["kstuff.elf"] and r.get("local") == {"name": "kstuff.elf"} and r.get("newer"),
       "clean: the same file put back later is looked at again", (gone, h.left(), r))

    # ---- one the tidy puts into its item's folder itself: another PC was faster with the console
    h = House(carried={})
    old_pc(h, "0.5", "0.6")
    h.drop(MENU)
    h.tick()
    ok(h.left() == [] and "LeonidaLoader_v0.6.elf" in h.tree(LEO_HOME), "clean: a drop the tidy put into its item's folder itself leaves the Updates folder in that same look",
       (h.left(), h.tree(LEO_HOME)))
    h = House()
    h.titles[("ps5", "PPSA99170")] = ("", "v10", "01.00")
    put(os.path.join(h.up, "my notes.txt"), b"mine")
    h.drop(dict(("MihawkOS_v10/" + k, v) for k, v in app("PPSA99170", "01.000.000", b"ten").items()))
    h.tick()
    ok(h.left() == ["my notes.txt"] and "MihawkOS/PPSA99170/eboot.bin" in h.tree("Homebrews/PS5"),
       "clean: ...and so does an app folder - with nothing it made of it left behind", (h.left(), h.tree("Homebrews/PS5")))

    # ---- one that nothing can be taken of
    h = House()
    put(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf"), kstuff("1.04"))
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.04")), "v1.04")
    h.drop({"kstuff old.elf": kstuff("1.03")})
    d = S.pl_drops(h.srv)
    d.ended.add(d.key(h.scan()["kstuff old.elf"]["units"][0]))      # (its press - a Download again - came to its end)
    gen = getattr(h.srv, "pl_gen", 0)
    h.tick()
    h.tick()
    ok(h.left() == ["kstuff old.elf"] and getattr(h.srv, "pl_gen", 0) == gen, "clean: a drop nothing could be taken of is no news",
       (h.left(), gen, getattr(h.srv, "pl_gen", 0)))

    # ---- a link inside a drop
    h = House()
    outside = os.path.join(h.at, "outside", "empty-a", "empty-b")
    os.makedirs(outside)
    os.makedirs(os.path.join(h.up, "MyDrop"))
    try:
        import _winapi
        _winapi.CreateJunction(os.path.join(h.at, "outside"), os.path.join(h.up, "MyDrop", "link"))
        S.pl_drops(h.srv)._empty(h.cfg, {"arcs": [], "tops": [os.path.join(h.up, "MyDrop")]})
        ok(os.path.isdir(outside), "clean: a link in a drop is not followed, and no folder outside the Updates folder goes", os.listdir(h.at))
    except (ImportError, OSError):
        pass

    # ---- two consoles, one of them behind
    h = House()
    two = dict(D.CFG["consoles"][0], id="ps5-2", name="PS5 Pro", ip="10.250.0.6", console_id="cid6")
    h.cfg["consoles"] = h.cfg["consoles"] + [two]
    D.CFG["consoles"].append(two)
    try:
        h.on["ps5-2"] = True
        h.start()
        was = h.answer
        h.answer = lambda fid: dict(was("ps5"), console="cid6", state=_of(h, "ps5-2")) if fid == "ps5-2" else was(fid)
        h.slots.update({("ps5", "kstuff"): (sha(kstuff("1.03")), "v1.03"), ("ps5-2", "kstuff"): (sha(kstuff("1.03")), "v1.03")})
        h.drop({"kstuff.elf": kstuff("1.04")})
        copy(h, "kstuff-ng")
        h.slots[("ps5", "kstuff")] = (sha(kstuff("1.04")), "v1.04")
        h.tick()
        a = h.left()
        h.slots[("ps5-2", "kstuff")] = (sha(kstuff("1.04")), "v1.04")
        h.tick()
        ok(a == ["kstuff.elf"] and h.left() == [], "clean: nothing goes while a console of its platform is behind it", (a, h.left()))
    finally:
        D.CFG["consoles"].remove(two)

    # ---- what this app made itself, and nothing else
    h = House()
    out = put(os.path.join(h.at, "outside.txt"), b"mine")
    old = put(os.path.join(h.up, ".incoming", "batch-old1", "x.elf"), b"x")
    os.utime(os.path.dirname(old), (1, 1))
    put(os.path.join(h.up, ".incoming", "batch-new1", "y.elf"), b"y")
    put(os.path.join(h.up, ".opened", "abc-gone", "z.elf"), b"z")
    h.tick()
    gone = h.left()
    put(os.path.join(h.up, "my notes.txt"), b"mine")
    h.tick()
    ok(gone == [".incoming/batch-new1/y.elf"] and h.left() == [".incoming/batch-new1/y.elf", "my notes.txt"] and get(out) == b"mine", "clean: an upload that stopped a day ago and an archive nobody has any more go, and nothing else", h.left())
    h = House()
    put(os.path.join(h.up, U.OPENED, "PPSA99170.zip"), zipped(app("PPSA99170", "01.000.000")))   # (made of an app folder by a closed app)
    put(os.path.join(h.up, "my notes.txt"), b"mine")
    h.tick()
    ok(h.left() == ["my notes.txt"], "clean: ...and so does an archive made of an app folder that no row is copying, whatever else lies in the folder", h.left())
    h = House()
    for k, v in app("PPSA99170", "01.000.000").items():
        put(os.path.join(h.at, "an app", *k.split("/")), v)
    put(os.path.join(h.up, "my notes.txt"), b"mine")
    d = S.pl_drops(h.srv)
    made = h.run(lambda: d.ready(h.cfg, {}, {"drop": True, "here": os.path.join(h.at, "an app", "PPSA99170"), "name": "PPSA99170.zip"}, "job-x"))["here"]
    h.tick()
    kept = os.path.isfile(made)
    h.run(lambda: d.done_with(h.cfg, "job-x"))
    ok(kept and h.left() == ["my notes.txt"], "clean: ...but one a row is copying stays until that row has ended", (kept, made, h.left()))


def _of(h, fid):
    """The facts of a second PS5."""
    rows = [(s, v) for (c, s), v in h.slots.items() if c == fid]
    return {"live": [], "live_asked": [], "kept": [], "taken": [], "apps": [],
            "have": [{"n": s + ".elf", "s": 1, "m": 1, "v": v[1], "sha": v[0], "rv": v[1], "vf": "release"} for s, v in rows],
            "pm": [{"n": s, "slot": s, "f": s + ".elf", "layout": 2, "primary": True, "s": 1, "m": 1, "sha": v[0], "rv": v[1], "vf": "release"} for s, v in rows]}


def t_real():
    """The files the repository carries, dropped as their makers hand them out: the same release, by its own bytes."""
    h = House()
    src, box = P.carried_path("carried/PS5/leonidaloader.elf"), P.carried_path("carried/PS5/leonida")
    ver = P.build_facts(src, LEO["ver_re"])[0]
    h.slots[("ps5", "leonidaloader")] = (sha(leonida("0.1")), "v0.1")
    at = os.path.join(h.up, "Leonida")
    shutil.copytree(box, at)
    shutil.copyfile(src, os.path.join(at, "LeonidaLoader_v%s.elf" % ver))
    for dp, _d, fn in os.walk(at):
        for f in fn:
            os.utime(os.path.join(dp, f), (1700000000, 1700000000))
    r = h.row("leonidaloader")
    h.press("leonidaloader")
    ok(r.get("newer") and r.get("local") == {"name": "Leonida"} and h.slots[("ps5", "leonidaloader")][0] == sha(get(src)) and h.left() == [] and not h.net,
       "real: the release this app carries, dropped by hand, is the one it carries", (r, h.slots, h.left(), h.tree(), h.queue()))

    # ---- the same, dropped on the panel of a PS5 whose shop does not know yet where the menu's translation went
    h = House()
    h.shop = "4.0.0"
    h.srv.fleet.consoles[0]["name"] = "PS5"
    h.slots[("ps5", "leonidaloader")] = (sha(leonida("0.1")), "v0.1")
    files = {"Leonida/LeonidaLoader_v%s.elf" % ver: get(src)}
    for dp, _d, fn in os.walk(box):
        files.update(("Leonida/" + os.path.relpath(os.path.join(dp, f), box).replace("\\", "/"), get(os.path.join(dp, f))) for f in fn)
    d = h.panel_drop(files)
    r, then = first(d), (list(h.applied), h.queue(), len(h.left()))
    h.shop = "4.0.1"                                                  # (the shop was updated)
    row = h.row("leonidaloader")
    h.press("leonidaloader")
    ok((r.get("outcome"), r.get("why"), r.get("message"), r.get("job_id"), r.get("console")) == (
        "refused", "phb_upd_need_shop_update", "Update PKG MUTANT SHOP on the PS5 first - the one there cannot do this", "", "ps5")
       and len(d.get("results") or []) == 1 and then[:2] == ([], []) and then[2] == len(files) + 1 and row.get("local") == {"name": "Leonida"}
       and h.slots[("ps5", "leonidaloader")][0] == sha(get(src)) and h.left() == [],
       "real: ...dropped on the panel of a console whose shop is too old for it, it is refused at once, and stays for when the shop is new",
       (r, then, row, h.slots, h.left()))
    h = House(carried={})
    h.shop = "4.0.0"
    old_pc(h)
    h.updates()                                                       # (what it said last: that shop)
    h.on["ps5"] = False
    r = first(h.panel_drop(dict(MENU)))
    ok((r.get("outcome"), r.get("why")) == ("update", "phb_drop_waits") and h.owed() == [("leonidaloader", "ps5", "console-off")] and not h.applied,
       "real: ...and dropped while that console is off, it goes there by itself when it is on, as any press does", (r, h.owed(), h.applied, h.left()))

    # ---- the menu under a name of somebody's own, over this PC's older one - under a name of the person's own too
    h = House(carried={})
    h.kv = {sha(leonida("0.5")): {"version": "v0.5", "from": "", "asset": "LeonidaLoader_v0.5.elf"}}
    put(h.file(LEO_HOME + "/LeonidaLoader.elf"), leonida("0.5"))
    h.slots[("ps5", "leonidaloader")] = (sha(leonida("0.5")), "v0.5")
    r = first(h.panel_drop({"Leonida Menu (1).elf": get(src)}))
    ok(r.get("outcome") == "update" and h.tree(LEO_HOME) == ["LeonidaLoader_v%s.elf" % ver] and get(h.file(LEO_HOME + "/LeonidaLoader_v%s.elf" % ver)) == get(src)
       and h.slots[("ps5", "leonidaloader")][0] == sha(get(src)) and h.left() == [],
       "real: ...and called otherwise, it goes by the name its maker gives it, in place of the older one", (r, h.tree(LEO_HOME), h.left()))

    # ---- a newer menu nobody knows yet, called otherwise; once with a name another project gives those bytes
    seen, new = [], leonida("0.7")
    for how, name, kv, was in (("panel", "Leonida Menu (1).elf", {}, "LeonidaLoader_v0.6.elf"), ("hand", "Leonida Menu (1).elf", {}, "LeonidaLoader_v0.6.elf"),
                               ("panel", "LeonidaLoader_v0.7 (1).elf", {}, "LeonidaLoader_v0.6 (1).elf"),
                               ("panel", "Leonida Menu (1).elf", {sha(new): {"version": "v0.7", "from": "someone/leonida-fork", "asset": "LeonidaFork_v0.7.elf"}},
                                "LeonidaLoader_v0.6.elf")):
        h = House(carried={})
        h.kv = kv
        put(h.file(LEO_HOME + "/" + was), leonida("0.6"))
        h.slots[("ps5", "leonidaloader")] = (sha(leonida("0.6")), "v0.6")
        if how == "panel":
            r = first(h.panel_drop({name: new})).get("outcome")
        else:
            h.drop({name: new})
            r = h.press("leonidaloader").get("ok")
        seen.append((r, h.tree(LEO_HOME), get(h.file(LEO_HOME + "/LeonidaLoader_v0.7.elf")) == new, sorted(k[1] for k in h.slots),
                     h.slots[("ps5", "leonidaloader")][0] == sha(new), [i.get("path") for i in h.panel()["items"] if i.get("id") == "leonidaloader"], h.left()))
    ok(seen == [(r, ["LeonidaLoader_v0.7.elf"], True, ["leonidaloader"], True, [LEO_HOME + "/LeonidaLoader_v0.7.elf"], []) for r in ("update", True, "update", "update")],
       "real: ...and one nobody knows yet goes by the name this PC's copy goes by, with its own version: one file here, one payload on the console", seen)
    h = House()
    body = get(os.path.join(ROOT, "ps5-app", "onconsole", "payloads", "kstuff-ng.elf"))
    h.slots[("ps5", "kstuff")] = (sha(kstuff("1.00")), "v1.00")
    h.drop({"kstuff.elf": body})
    x = h.scan()["kstuff.elf"]["units"][0]
    ok((x["id"], x["plat"], x["from"]) == ("kstuff-ng", "PS5", "file") and first(h.panel_drop({"kstuff.elf": body})).get("outcome") == "update"
       and h.slots[("ps5", "kstuff")][0] == sha(body), "real: the Kstuff-NG this app ships is known by its bytes", (x, h.slots, h.queue()))


def _two_ps5(h, fw2="14.42"):
    """A second PS5 beside the House's own (ps5-2, on `fw2`), holding what the first holds of Kstuff-NG."""
    two = dict(D.CFG["consoles"][0], id="ps5-2", name="PS5 Pro", ip="10.250.0.6", console_id="cid6")
    h.cfg["consoles"] = h.cfg["consoles"] + [two]
    D.CFG["consoles"].append(two)
    h.on["ps5-2"] = True
    h.fw["ps5-2"] = fw2
    h.start()
    S.pl_owed(h.srv).clear()                                          # (what earlier Houses of this run owed is not this one's)
    return two


def t_firmware():
    """4.0.2: WHICH BUILD A DROPPED PAYLOAD IS, BY ITS BYTES, AND THE CONSOLES IT GOES TO, BY THEIR FIRMWARE (updates.Drops._firmware,
    server.py pl_drop_fw). Kstuff-NG v1.06 publishes kstuff.elf (13.60 and below) and kstuff-14xx.elf (14.00 to 14.42) with one marker and
    one version, and neither checks the firmware it is on: a kstuff-14xx.elf never reaches a 13.60 console, nor kstuff.elf a 14.xx one."""
    old = kstuff("1.04")
    k13 = kstuff("1.06")                                              # (known: kstuff.elf, 13.60 and below - KSTUFF_KV)
    k14 = elf("Welcome To Kstuff NG 1.06", "built for 14.xx")
    kv14 = {sha(k14): {"version": "v1.06", "from": KNG["repo"], "asset": "kstuff-14xx.elf", "fw_range": "14.00-14.42"}}
    nobody = elf("Welcome To Kstuff NG 1.07")                         # (a build nobody knows which it is)

    # ---- a build nobody can tell: named in the list, used nowhere - put in by hand, or dropped on the panel
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.04")
    h.drop({"kstuff.elf": nobody})
    r = h.row("kstuff-ng")
    n = h.notes()
    ok(h.says("kstuff.elf") == ["phb_drop_fw_unknown"] and not r.get("local") and n == [("kstuff.elf", "phb_drop_fw_unknown", "PS5")],
       "firmware: a build nobody can tell is used nowhere, and the list says why", (h.says("kstuff.elf"), r.get("local"), n))
    h.press("kstuff-ng")
    ok(h.slots[("ps5", "kstuff")] == (sha(old), "v1.04") and "kstuff.elf" in h.left(),
       "firmware: ...a press of its row does not put it on the console, and it stays in the Updates folder", (h.slots, h.left()))
    h = House()
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.04")
    r = first(h.panel_drop({"kstuff.elf": nobody}))
    ok((r.get("outcome"), r.get("why")) == ("refused", "phb_drop_fw_unknown") and "which firmware" in str(r.get("message"))
       and not h.applied and h.slots[("ps5", "kstuff")] == (sha(old), "v1.04") and h.left() == [],
       "firmware: ...and dropped on the panel it is refused with that sentence, and nothing of it stays", (r, h.applied, h.left()))

    # ---- two PS5s, on 13.60 and on 14.42: the 14.xx build is the 14.42 one's, and goes to it alone
    h = House()
    h.kv = dict(kv14)
    h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04")
    _two_ps5(h)
    try:
        h.drop({"kstuff-14xx.elf": k14})
        u = h.scan()["kstuff-14xx.elf"]["units"][0]
        r2, r1 = h.row("kstuff-ng", "ps5-2"), h.row("kstuff-ng", "ps5")
        n1 = h.notes("ps5")
        ok((u.get("variant"), u.get("fw_range")) == ("kstuff-14xx.elf", "14.00-14.42"),
           "firmware: a dropped build is the one its project published these very bytes as", (u.get("variant"), u.get("fw_range")))
        ok(r2.get("local") == {"name": "kstuff-14xx.elf"} and r2.get("newer") and r2.get("variant") == "kstuff-14xx.elf"
           and r2.get("asset") == "kstuff-14xx.elf",
           "firmware: the 14.42 console's list offers the 14.xx build out of the Updates folder", r2)
        said = [d for d in h.updates("ps5")["drops"] if d.get("why") == "phb_fw_other"]
        ok(not r1.get("local") and r1.get("asset") != "kstuff-14xx.elf" and ("kstuff-14xx.elf", "phb_fw_other", "PS5") in n1,
           "firmware: ...the 13.60 console's never, and says why", (r1, n1))
        ok([(d.get("args") or {}).get("range") for d in said] == ["14.00 to 14.42"],
           "firmware: ...with the range in words", said)
        h.press("kstuff-ng", con="ps5-2")
        ok(h.slots[("ps5-2", "kstuff")][0] == sha(k14) and h.slots[("ps5", "kstuff")] == (sha(old), "v1.04"),
           "firmware: a press of the 14.42 console's row puts it on that console alone - never on the 13.60 one that has Kstuff-NG too",
           (h.slots, h.queue()))

        # ---- the same build dropped on the panel of each
        h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04")
        r = first(h.panel_drop({"kstuff-14xx.elf": k14}, con="ps5"))
        ok((r.get("outcome"), r.get("why")) == ("refused", "phb_fw_other") and "made for firmware 14.00 to 14.42 -" in str(r.get("message"))
           and h.slots[("ps5", "kstuff")] == (sha(old), "v1.04") and h.slots[("ps5-2", "kstuff")] == (sha(old), "v1.04"),
           "firmware: dropped on the 13.60 console's panel it is refused, saying for which firmware it is made, and goes nowhere",
           (r, h.slots))
        h.git[KNG["repo"]] = rel_of("v1.07", ("kstuff.elf", kstuff("1.07")))      # (the person's word beats a newer release)
        r = first(h.panel_drop({"kstuff-14xx.elf": k14}, con="ps5-2", batch="batch-00002"))
        ok(r.get("outcome") == "update" and h.slots[("ps5-2", "kstuff")][0] == sha(k14) and h.slots[("ps5", "kstuff")] == (sha(old), "v1.04"),
           "firmware: ...dropped on the 14.42 console's, it goes there alone, never on to the other that has the item", (r, h.slots))
        del h.git[KNG["repo"]]

        # ---- both builds in the folder at once: each console's list takes its own
        h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04")
        h.drop({"kstuff-14xx.elf": k14, "kstuff.elf": k13})
        r1, r2 = h.row("kstuff-ng", "ps5"), h.row("kstuff-ng", "ps5-2")
        ok(r1.get("local") == {"name": "kstuff.elf"} and r2.get("local") == {"name": "kstuff-14xx.elf"},
           "firmware: with both builds in the folder, each console's list offers the one made for it", (r1.get("local"), r2.get("local")))
    finally:
        D.CFG["consoles"].remove(next(c for c in D.CFG["consoles"] if c["id"] == "ps5-2"))

    # ---- one the 14.42 console has already, put in by hand: nothing is left it could do, so it leaves the Updates folder
    h = House()
    h.kv = dict(kv14)
    h.slots[("ps5", "kstuff")], h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04"), (sha(k14), "v1.06")
    _two_ps5(h)
    try:
        h.drop({"kstuff-14xx.elf": k14})
        h.tick()
        ok(h.left() == [] and h.slots[("ps5", "kstuff")] == (sha(old), "v1.04") and "Kstuff-NG/kstuff-14xx.elf" in h.tree("Payloads/PS5"),
           "firmware: a drop that is on every console it is made for leaves the Updates folder, into its item's own folder here",
           (h.left(), h.slots, h.tree("Payloads/PS5"), h.queue()))
    finally:
        D.CFG["consoles"].remove(next(c for c in D.CFG["consoles"] if c["id"] == "ps5-2"))
    h = House()
    h.kv = dict(kv14)
    h.slots[("ps5", "kstuff")], h.slots[("ps5-2", "kstuff")] = (sha(k13), "v1.06"), (sha(k14), "v1.06")
    _two_ps5(h)
    try:
        h.drop({"Kstuff-NG v1.06/kstuff-14xx.elf": k14, "Kstuff-NG v1.06/kstuff.elf": k13})
        h.tick()
        ok(h.left() == [] and get(h.file("Payloads/PS5/Kstuff-NG/kstuff-14xx.elf")) == k14 and get(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf")) == k13,
           "firmware: ...and so do both builds of one release, each in a file of its own here", (h.left(), h.tree("Payloads/PS5")))
    finally:
        D.CFG["consoles"].remove(next(c for c in D.CFG["consoles"] if c["id"] == "ps5-2"))

    # ---- a console that has not said its firmware: Kstuff-NG goes there by no drop
    h = House()
    h.fw["ps5"] = ""
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.04")
    h.drop({"kstuff.elf": k13})
    n = h.notes()
    r = first(h.panel_drop({"kstuff.elf": k13}))
    ok(("kstuff.elf", "phb_fw_unknown", "PS5") in n and (r.get("outcome"), r.get("why")) == ("refused", "phb_fw_unknown")
       and h.slots[("ps5", "kstuff")] == (sha(old), "v1.04"),
       "firmware: a console that has not said its firmware gets no drop of a build per firmware, and both the list and the panel say why",
       (n, r, h.slots))


def t_fw_press():
    """4.0.2: A PRESS TAKES THE DROP MADE FOR THE CONSOLE IT IS FOR (server.py _pl_drop_ok), and its Queue row no drop made for none of
    the consoles it delivers to - the list showed that console the drop that fits it, or none and the project's own file. A file with
    a range goes to a console that has not said its firmware only by a press of its own; the system layer and a build per firmware
    not at all. A range is said in words. One build of several lands here under its own name (_pl_drop_as)."""
    old = kstuff("1.04")
    k13 = kstuff("1.06")                                              # (known: kstuff.elf, 13.60 and below - KSTUFF_KV)
    k14 = elf("Welcome To Kstuff NG 1.06", "built for 14.xx")
    k14o = elf("Welcome To Kstuff NG 1.05", "built for 14.xx")
    kv14 = {sha(k14): {"version": "v1.06", "from": KNG["repo"], "asset": "kstuff-14xx.elf", "fw_range": "14.00-14.42"},
            sha(k14o): {"version": "v1.05", "from": KNG["repo"], "asset": "kstuff-14xx.elf", "fw_range": "14.00-14.42"}}

    def gone():
        D.CFG["consoles"].remove(next(c for c in D.CFG["consoles"] if c["id"] == "ps5-2"))

    def steps(h):
        """The steps the press's Queue row says, of every console: (console, why, sentence, its range)."""
        rows = [t for t in h.srv.queue.snapshot() if t.get("lane") == "fetch"]
        return [(s.get("console"), s.get("why"), s.get("say"), (s.get("args") or {}).get("range"))
                for t in rows[-1:] for s in (t.get("phb") or {}).get("steps") or []]

    # ---- (1) the 14.xx build lies in the Updates folder: kstuff.elf dropped on the 13.60 console's panel goes there all the same
    h = House()
    h.kv = dict(kv14)
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.04")
    h.drop({"kstuff-14xx.elf": k14})
    h.scan()                                                          # (read, as the list reads it)
    r = first(h.panel_drop({"kstuff.elf": k13}, con="ps5"))
    ok(r.get("outcome") == "update" and h.slots[("ps5", "kstuff")][0] == sha(k13) and "kstuff-14xx.elf" in h.left(),
       "firmware: with the 14.xx build lying in the Updates folder, kstuff.elf dropped on the 13.60 console's panel goes there - "
       "the other file is no reason against it", (r, h.slots, h.queue(), h.left()))

    # ---- (2) ...and the 13.60 console's row, whose project publishes both: its press takes the project's kstuff.elf, never the 14.xx
    # file - which never lands here as kstuff.elf, nor beside it under another name of that one
    h = House()
    h.kv = dict(kv14)
    h.slots[("ps5", "kstuff")] = (sha(old), "v1.04")
    h.git[KNG["repo"]] = rel_of("v1.06", ("kstuff.elf", k13), ("kstuff-14xx.elf", k14))
    put(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf"), old)
    h.drop({"kstuff-14xx.elf": k14})
    row = h.row("kstuff-ng")
    r = h.press("kstuff-ng", con="ps5")
    wrong = [p for p in h.tree("Payloads/PS5") if get(h.file("Payloads/PS5/" + p)) == k14 and not p.endswith("/kstuff-14xx.elf")]
    ok(row.get("asset") == "kstuff.elf" and not row.get("local") and D.tids(r) == ["ps5"]
       and "https://example/kstuff.elf" in h.net and not any("14xx" in u for u in h.net) and not wrong
       and h.slots[("ps5", "kstuff")] == (sha(old), "v1.04"),
       "firmware: a press of the 13.60 console's row, the 14.xx build lying there, fetches the project's kstuff.elf for it - and "
       "the 14.xx file is never this PC's kstuff.elf", (row, r.get("targets"), h.net, wrong, h.queue()))

    # ---- (3) both builds in the Updates folder, a 13.60 and a 14.42 PS5 with Kstuff-NG: each console's press puts its own build on
    # it alone, and says why not on the other - in words
    for con, other, mine, rng in (("ps5", "ps5-2", k13, "1.00 to 13.60"), ("ps5-2", "ps5", k14, "14.00 to 14.42")):
        h = House()
        h.kv = dict(kv14)
        h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04")
        _two_ps5(h)
        try:
            h.drop({"kstuff-14xx.elf": k14, "kstuff.elf": k13})
            # (4.0.3, CONTRACT 1.3: a press is for the console it names - the other is reached by `also`, its firmware bar intact)
            r = h.press("kstuff-ng", con=con, also=[other])
            ok(D.tids(r) == [con] and h.slots[(con, "kstuff")][0] == sha(mine) and h.slots[(other, "kstuff")] == (sha(old), "v1.04")
               and (other, "other-firmware", "phb_fw_other", rng) in steps(h),
               "firmware: both builds in the Updates folder - a press of the %s console's row puts its own build on it alone, and "
               "says for which firmware it is made on the other" % ("13.60" if con == "ps5" else "14.42"), (r.get("targets"), steps(h), h.slots))
        finally:
            gone()
        h = House()
        h.kv = dict(kv14)
        h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04")
        _two_ps5(h)
        try:
            h.drop({"kstuff-14xx.elf": k14, "kstuff.elf": k13})
            r = h.press("kstuff-ng", con=con)
            ok(D.tids(r) == [con] and h.slots[(con, "kstuff")][0] == sha(mine) and h.slots[(other, "kstuff")] == (sha(old), "v1.04")
               and not any(x[0] == other for x in steps(h)),
               "firmware: (4.0.3) a press of the %s console's row alone says nothing of the other console - it is not the press's"
               % ("13.60" if con == "ps5" else "14.42"), (r.get("targets"), steps(h), h.slots))
        finally:
            gone()

    # ---- (4) two presses, for a 13.60 and a 14.42 console, that join one Queue row: no build goes to a console it is not made for
    h = House()
    h.kv = dict(kv14)
    h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04")
    _two_ps5(h)
    try:
        h.drop({"kstuff-14xx.elf": k14, "kstuff.elf": k13})
        h.updates("ps5-2")
        h.press("kstuff-ng", con="ps5", work=False)
        h.press("kstuff-ng", con="ps5-2", work=False, listed=False)
        rows = [t for t in h.srv.queue.snapshot() if t.get("lane") == "fetch"]
        h.work()
        ok(len(rows) == 1 and h.slots[("ps5-2", "kstuff")][0] != sha(k13) and h.slots[("ps5", "kstuff")][0] != sha(k14),
           "firmware: two presses for a 13.60 and a 14.42 console that join one Queue row never put one console's build on the other",
           (len(rows), h.slots, h.queue()))
    finally:
        gone()

    # ---- (5) a console that has not said its firmware beside one that has: a press of the 13.60 console's row puts the drop of a
    # build per firmware there alone, and says why not on the other
    h = House()
    h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04")
    _two_ps5(h, fw2="")
    try:
        h.drop({"kstuff.elf": k13})
        r = h.press("kstuff-ng", con="ps5", also=["ps5-2"])         # (4.0.3: the other console added to the press)
        ok(D.tids(r) == ["ps5"] and h.slots[("ps5", "kstuff")][0] == sha(k13) and h.slots[("ps5-2", "kstuff")] == (sha(old), "v1.04")
           and ("ps5-2", "unknown-firmware", "phb_fw_unknown", None) in steps(h),
           "firmware: a console that has not said its firmware gets no drop of a build per firmware from a press of another's row",
           (r.get("targets"), steps(h), h.slots))
    finally:
        gone()

    # ---- (6) ...nor a file with a range (ftpsrv 1.16.2-ng: 1.00 to 14.42), from a press of another console's row
    fv, fo = ftpsrv("PS5", b"1.16.2-ng"), ftpsrv("PS5", b"one")
    kvf = {sha(fv): {"version": "1.16.2-ng", "from": FTP["repo"], "asset": "ftpsrv-ps5.elf"}}
    h = House()
    h.kv = dict(kvf)
    h.slots[("ps5", "ftpsrv")] = h.slots[("ps5-2", "ftpsrv")] = (sha(fo), "v1.0")
    _two_ps5(h, fw2="")
    try:
        h.drop({"ftpsrv-ps5.elf": fv})
        u = (h.scan()["ftpsrv-ps5.elf"]["units"] or [{}])[0]
        r = h.press("ftpsrv", con="ps5", also=["ps5-2"])            # (4.0.3: the other console added to the press)
        ok(u.get("fw_range") == "1.00-14.42" and D.tids(r) == ["ps5"] and h.slots[("ps5", "ftpsrv")][0] == sha(fv)
           and h.slots[("ps5-2", "ftpsrv")] == (sha(fo), "v1.0") and ("ps5-2", "unknown-firmware", "phb_fw_unknown", None) in steps(h),
           "firmware: a file with a range goes to a console that has not said its firmware by a press of its own only - not by "
           "another console's", (u.get("fw_range"), r.get("targets"), steps(h), h.slots, h.queue()))
    finally:
        gone()

    # ---- (7) ...dropped on the panel of a console that has not said, a second such console beside it: there alone - the person's
    # word is for that one, also where the project has published a newer release since
    h = House()
    h.kv = dict(kvf)
    h.fw["ps5"] = ""
    h.slots[("ps5", "ftpsrv")] = h.slots[("ps5-2", "ftpsrv")] = (sha(fo), "v1.0")
    h.git[FTP["repo"]] = rel_of("1.17-ng", ("ftpsrv-ps5.elf", ftpsrv("PS5", b"1.17-ng")))
    _two_ps5(h, fw2="")
    try:
        r = first(h.panel_drop({"ftpsrv-ps5.elf": fv}, con="ps5"))
        ok(r.get("outcome") == "update" and h.slots[("ps5", "ftpsrv")][0] == sha(fv) and h.slots[("ps5-2", "ftpsrv")] == (sha(fo), "v1.0"),
           "firmware: a file with a range dropped on the panel of a console that has not said goes there alone, never on to another "
           "that has not said either", (r, h.slots, h.queue()))
    finally:
        gone()

    # ---- (8) kstuff-14xx.elf dropped on the panel for every console - two on 14.42 -, a newer kstuff.elf (13.60 and below) lying in the
    # Updates folder: the press goes by the file dropped, never by the newest of the item
    h = House()
    h.kv = dict(kv14)
    h.fw["ps5"] = "14.42"
    h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04")
    _two_ps5(h)
    try:
        h.drop({"kstuff.elf": kstuff("1.07")})
        h.scan()                                                      # (read, as the list reads it)
        r = first(h.panel_drop({"kstuff-14xx.elf": k14}, con="all"))
        ok(r.get("outcome") == "update" and h.slots[("ps5", "kstuff")][0] == sha(k14) and h.slots[("ps5-2", "kstuff")][0] == sha(k14),
           "firmware: kstuff-14xx.elf dropped on the panel for both 14.42 consoles goes to both, whatever newer build lies in the "
           "Updates folder", (r, h.slots, h.queue()))
    finally:
        gone()

    # ---- (8b) one build of several is in its own file here: kstuff-14xx.elf beside this PC's kstuff.elf, before any new look
    h = House()
    h.kv = dict(kv14)
    put(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf"), k13)
    h.drop({"kstuff-14xx.elf": k14})
    u = (h.scan()["kstuff-14xx.elf"]["units"] or [{}])[0]
    put(h.file("Payloads/PS5/Kstuff-NG/kstuff-14xx.elf"), k14)
    ok(u.get("id") == "kstuff-ng" and S.pl_drops(h.srv).in_folder(h.cfg, u),
       "firmware: one build of several is found in its own file here, also before the next look", u.get("id"))

    # ---- (9) THIS PC HOLDS BOTH BUILDS - two items of Kstuff-NG: a kstuff-14xx.elf drop is the 14.xx item's, the one row of the 14.42
    # console's list; its press puts it on that console alone, and it lands here as kstuff-14xx.elf, over the older one
    h = House()
    h.kv = dict(kv14)
    h.slots[("ps5", "kstuff")], h.slots[("ps5-2", "kstuff")] = (sha(old), "v1.04"), (sha(k14o), "v1.05")
    put(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf"), old)
    put(h.file("Payloads/PS5/Kstuff-NG/kstuff-14xx.elf"), k14o)
    _two_ps5(h)
    try:
        h.drop({"kstuff-14xx.elf": k14})
        r2 = [r for r in h.updates("ps5-2")["items"] if str(r.get("id")).startswith("kstuff-ng")]
        r1 = [r for r in h.updates("ps5")["items"] if str(r.get("id")).startswith("kstuff-ng")]
        ok([(r.get("id"), (r.get("local") or {}).get("name")) for r in r2] == [("kstuff-ng-kstuff-14xx", "kstuff-14xx.elf")]
           and [(r.get("id"), r.get("local")) for r in r1] == [("kstuff-ng", None)],
           "firmware: both builds here - each console's list has one Kstuff-NG row, and the 14.xx drop is the 14.42 one's", (r2, r1))
        r = h.press("kstuff-ng-kstuff-14xx", con="ps5-2")
        ok(D.tids(r) == ["ps5-2"] and h.slots[("ps5-2", "kstuff")][0] == sha(k14) and h.slots[("ps5", "kstuff")] == (sha(old), "v1.04")
           and get(h.file("Payloads/PS5/Kstuff-NG/kstuff-14xx.elf")) == k14 and get(h.file("Payloads/PS5/Kstuff-NG/kstuff.elf")) == old
           and h.tree("Payloads/PS5").count("Kstuff-NG/kstuff (2).elf") == 0,
           "firmware: ...its press puts it on the 14.42 console alone, and here it lands as kstuff-14xx.elf, over the older one",
           (r.get("targets"), h.slots, h.tree("Payloads/PS5"), h.queue()))
    finally:
        gone()


def t_fw403_drop():
    """4.0.3: A RANGE IS ABOUT THE RELEASES IT WAS READ FROM (fw_upto): a dropped payload newer than that release is unknown by the
    entry's range - its bytes judged as ever (updates.Drops._firmware), offered to a console on 14.42 as in 4.0.1 (server.py
    pl_drop_fw) - but for the system layer, whose last proven range holds; and one of that very release is refused as in 4.0.2.
    (Two catalogue entries are given the fields 4.0.3's data writes, on the catalogue in memory: ps5debug-NG a range read from
    1.3.4 that stops at 13.60, HyperHEN its 0.9.5.)"""
    cat = P.catalog(WEB)
    rows = [i for i in cat.get("items") or [] if i.get("platform") == "PS5" and i.get("id") in ("ps5debug-ng", "hyperhen")]
    ents = [CUR["payloads"]["ps5debug-ng"], CUR["payloads"]["hyperhen"]]
    saved = [(d, json.loads(json.dumps(d))) for d in rows + ents]
    dbg5 = CUR["payloads"]["ps5debug-ng"]

    def debug5(ver):
        return elf(dbg5["marker"], "ps5debug-NG v" + ver, "built for this suite")

    def hen(more):
        return elf("HyperHEN", more)
    try:
        for d in rows + ents:
            if d.get("id", "") == "ps5debug-ng" or d is ents[0]:
                d.update(fw_range="3.00-13.60", fw_upto="1.3.4")
                d.pop("fw_since", None)
            else:
                d["fw_upto"] = "0.9.5"
        h = House()
        h.fw["ps5"] = "14.42"
        h.drop({"ps5debug-NG_v1.3.6.elf": debug5("1.3.6")})
        u = (h.scan().get("ps5debug-NG_v1.3.6.elf") or {"units": [{}]})["units"][0]
        r = h.row("ps5debug-ng")
        ok(u.get("version") == "1.3.6" and u.get("fw_range") == "" and r.get("local") == {"name": "ps5debug-NG_v1.3.6.elf"}
           and r.get("newer") and r.get("fresh"),
           "fw403: a drop newer than the release its entry's range was read from is offered to a 14.42 console, as in 4.0.1",
           (u.get("version"), u.get("fw_range"), r))
        h = House()
        h.fw["ps5"] = "14.42"
        h.drop({"ps5debug-NG_v1.3.4.elf": debug5("1.3.4")})
        r, n = h.row("ps5debug-ng"), h.notes()
        ok(not r.get("local") and ("ps5debug-NG_v1.3.4.elf", "phb_fw_other", "PS5") in n,
           "fw403: ...one of the release the range was read from is not offered, and the list says why", (r, n))
        h = House()
        h.fw["ps5"] = "14.42"
        h.drop({"HyperHEN-v1.0.0.elf": hen("v1.0.0 built for this suite")})
        r, n = h.row("hyperhen"), h.notes()
        ok(not r.get("local") and ("HyperHEN-v1.0.0.elf", "phb_fw_other", "PS5") in n,
           "fw403: ...but a system-layer drop past it is not: its last proven range holds, and the list says why", (r, n))
    finally:
        for d, was in saved:
            d.clear()
            d.update(was)


def t_elnino():
    """4.0.3 (CONTRACT 4.1): THE EL NINO AUTOLOADER INSTALLER IS OFFERED FOR PS5 14.00 TO 14.42, so a copy put into the Updates
    folder is its entry's, by its marker and its version - no longer "nothing this app knows" - and it goes by the firmware
    rule: offered on the 14.42 console's list alone, and the 13.60 one's says for which firmware it is made."""
    EL = CUR["payloads"]["elnino-autoloader"]
    blob = elf(EL["marker"] + " v1.0.6", "build 2026-12-26")       # (the release's file, as an Updates folder copy is)
    name, stem = "eymenhuda-elninoautoloader.elf", "eymenhuda-elninoautoloader"
    h = House()
    _two_ps5(h)                                                       # (ps5 on 13.60, ps5-2 on 14.42; neither has it)
    try:
        h.drop({name: blob})
        x = h.scan()[name]
        ok([(u["id"], u["plat"], u["version"], u.get("fw_range")) for u in x["units"]]
           == [("elnino-autoloader", "PS5", "1.0.6", "14.00-14.42")] and not x["odd"],
           "elnino: the El Nino autoloader installer put into the Updates folder is its entry's, v1.0.6, made for 14.00 to "
           "14.42 (4.0.3)", (x["units"], x["odd"]))
        r1, r2, n1 = h.row("elnino-autoloader", "ps5"), h.row("elnino-autoloader", "ps5-2"), h.notes("ps5")
        ok(r2.get("local") == {"name": name} and r2.get("fresh") == 1 and r2.get("tag") == "v1.0.6" and not r1
           and n1 == [(name, "phb_fw_other", "PS5")] and not h.notes("ps5-2"),
           "elnino: ...offered as new on the 14.42 console's list alone, and the 13.60 one's says for which firmware it is "
           "made (4.0.3)", (r1, r2, n1, h.notes("ps5-2")))
        h.press("elnino-autoloader", mode="get", con="ps5-2")
        ok(list(h.slots) == [("ps5-2", stem)] and h.slots[("ps5-2", stem)][0] == sha(blob) and h.left() == []
           and h.tree("Payloads/PS5") == ["El Nino autoloader installer/" + name],
           "elnino: ...its press puts it on the 14.42 console alone, and it leaves the Updates folder for its item's own "
           "folder here (4.0.3)", (h.slots, h.left(), h.tree("Payloads/PS5"), h.queue()))
    finally:
        D.CFG["consoles"].remove(next(c for c in D.CFG["consoles"] if c["id"] == "ps5-2"))


TESTS = (t_read, t_release, t_list, t_press, t_drop, t_clean, t_real, t_firmware, t_fw_press, t_fw403_drop, t_elnino)


def run():
    only = [a for a in sys.argv[1:] if a.startswith("t_")]
    for fn in [f for f in TESTS if not only or f.__name__ in only]:
        try:
            fn()
        except Exception as e:                                        # noqa: BLE001
            import traceback
            traceback.print_exc()
            ok(False, "%s ran to its end" % fn.__name__, repr(e))
        finally:
            D.unstub()
    bad = [w for w, good in RESULTS if not good]
    print("test_updates_folder: %s (%d checks)" % ("FAIL" if bad else "OK", len(RESULTS)))
    return 1 if bad else 0


def perturb():
    with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
        heads = [ln[len("# PERTURBED: "):].rstrip("\n").split(" -> ", 1) for ln in f if ln.startswith("# PERTURBED: ")]
    bad = [] if [h[0] for h in heads] == [p[0] for p in PERTURB] else ["the PERTURBED lines are not the table's"]
    from concurrent.futures import ThreadPoolExecutor

    def one(i):
        env = dict(os.environ, PMS_UPDATES_PERTURB=str(i), PYTHONIOENCODING="utf-8")
        env.pop("PMS_CONFIG", None)                                   # (each its own: what is owed is written down there)
        r = subprocess.run([sys.executable, "-B", os.path.abspath(__file__)], capture_output=True, timeout=900, env=env)
        return (r.stdout + r.stderr).decode("utf-8", "replace").replace("\r", "")
    with ThreadPoolExecutor(4) as ex:
        for i, out in enumerate(ex.map(one, range(len(PERTURB)))):
            red = "  FAIL: " + heads[i][1] in out
            print("[%s] %s" % ("red " if red else "MISS", PERTURB[i][0]))
            if not red:
                bad.append("%s: %s" % (PERTURB[i][0], "\n".join([ln for ln in out.split("\n") if "FAIL" in ln or "Error" in ln or "MISS" in ln][-6:]) or out[-500:]))
    for b in bad:
        print("FAIL %s" % b)
    print("test_updates_folder --perturb: %s (%d)" % ("FAIL" if bad else "OK", len(PERTURB)))
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(perturb() if "--perturb" in sys.argv else run())
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
