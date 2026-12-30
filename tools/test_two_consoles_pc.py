# -*- coding: utf-8 -*-
# PERTURBED: (T1) the second console of a kind read as null again (4.0.2's first-of-kind list) -> T1: PS5 2 reads online True while it answers - never null for being the second PS5
# PERTURBED: (T1) the list leaves out the last console -> T1: /api/health lists every console - both PS5s and the PS4, in their order here
# PERTURBED: (T1) one failed look of a console that never answered reads off -> T1: ...and the PS4 that is off reads "checking" (None) at its first look, off at the next one - never True
# PERTURBED: (T1) what a console said of its shop version is not kept -> T1: each entry says what that console said - its own id, firmware (fresh), readiness, shop version, when
# PERTURBED: (T1) `consoles` sent as a list -> T1: the ps5_* keys still describe the first PS5, and `consoles` is still a number
# PERTURBED: (T2) the viewer found by its platform, not its address -> T2: a request from PS5 2's own address is read by PS5 2 - viewer {id, console id, name}
# PERTURBED: (T2) a PC's request read as the first console's -> T2: ...the first PS5's request by the first PS5, and a PC's by no console
# PERTURBED: (T3) a named console found by its fleet id only -> T3: a console named by its fleet id or by its own id is that console
# PERTURBED: (T3) a name that is no console here falls through to the first one -> T3: a name that is no console here is nobody - never the first PS5
# PERTURBED: (T3) "all" taken for the first console on a PC with two -> T3: "all" is no one console - nobody, for an action about one
# PERTURBED: (T3) a console's own address loses to a name nobody knows -> T3: a request from a console's own address is that console, whatever name it gives
# PERTURBED: (T3) a read refused like an action -> T3: a read that says which console it describes (strict=False) keeps 4.0.2's fall-through
# PERTURBED: (T3) the kind a request wants is not asked -> T3: a PC's request that names none is the first console of the kind it wants, as before
# PERTURBED: (T3) the routes say nothing of a console that is not set up -> T3: the routes about one console answer a console that is not set up with 404 console_not_set_up, in words
# PERTURBED: (T3) a console named by its id taken for nobody -> T3: ...and the console it names when it is one
# PERTURBED: (T4) rest-prepare guesses the first PS5 when none is named -> T4: rest-prepare from a PC that names no PS5, with two set up, is refused 409 name_the_console - nothing is asked of either
# PERTURBED: (T4) rest-prepare relays the console= of the request to the console -> T4: rest-prepare named for PS5 2 asks PS5 2 alone, without the console= of the request
# PERTURBED: (T4) a console's own page asked to name itself -> T4: ...and from PS5 2's own page it is PS5 2's
# PERTURBED: (T4) autostart guesses the first PS5 when none is named -> T4: autostart from a PC that names no PS5 is refused 409 name_the_console
# PERTURBED: (T4) autostart relays the console= of the request to the console -> T4: autostart named for PS5 2 asks PS5 2 alone, without the console= of the request
# PERTURBED: (T4) a console that is not set up answered as no console at all -> T4: a console that is not set up here gets 404 console_not_set_up, and nothing is asked
# PERTURBED: (T4) rest-prepare held by every console's work again (4.0.3) -> T4: rest-prepare for PS5 2 is not held by an install on the PS4 or on the other PS5 - only its own work holds it
# PERTURBED: (T4) the busy refusal says "the PS5" whatever console it is (4.0.3) -> T4: ...and PS5 2's own install refuses it, 409 busy, naming the install and PS5 2 - nothing is asked of the console
# PERTURBED: (T5) a press for one PS5 reaches the other that holds the item (4.0.2's held rule) -> T5: an Update pressed for PS5 2 goes to PS5 2 alone, though the other PS5 has it too
# PERTURBED: (T5) the answer's targets bare fleet ids -> T5: ...and its answer names it - {id, name, firmware}
# PERTURBED: (T5) a press for every console reaches the one it starts with only -> T5: a press for every console reaches both PS5s, in their order here
# PERTURBED: (T5) "all" pressed on PS5 2's page starts with the first PS5 -> T5: ...pressed on PS5 2's own page it starts there
# PERTURBED: (T5) a console added by its own id is not found -> T5: a press that adds the other PS5 (`also`, by its own id) reaches it after the one named
# PERTURBED: (T5) a name nobody knows sent to every PS5 -> T5: a press for a console that is not set up here is refused 404 console_not_set_up, and nothing is queued
# PERTURBED: (T5) a console's own page loses to a name nobody knows -> T5: ...from a console's own page a name it gives itself is that console
# PERTURBED: (T6) no stop between the write and the apply [payloads] -> T6: a delivery stopped during its copy is never put in place - nothing is applied, restarted or started
# PERTURBED: (T6) a stopped delivery read as a failed one -> T6: ...its step says it stopped, and the other PS5 of the press is not sent anything
# PERTURBED: (T6) the stop log line names nobody -> T6: pms.log says who stopped it and what each console got
# PERTURBED: (T7) a console whose shop port is closed is written to all the same -> T7: two consoles that are off cost nothing - not one write is tried
# PERTURBED: (T7) a failed cover write goes on to the next title -> T7: two consoles whose writes time out cost one failed write each, and the pass ends within its bound
# PERTURBED: (T7) a pass that is not bounded in time -> T7: a pass ends at its bound (about THUMB_PASS_S) however much is left to write
# PERTURBED: (T7) a failed write ends the whole pass -> T7: ...and a console that fails a write leaves the pass to the next one, which gets its covers
# PERTURBED: (T7) covers written in test mode -> T7: in test mode no cover is written to a console (C0.2)
# PERTURBED: (T7) the console tracker runs the covers pass again -> T7: one pass of the console tracker never runs the covers pass
# PERTURBED: (T7) a console that stays quiet is swept every three minutes -> T7: a console that stays quiet is looked for after 3, 6, 12, then every 30 minutes
# PERTURBED: (T7) a move to the address an entry already has is announced -> T7: a PS4 found at the address it already has is no move - nothing is said or changed
# PERTURBED: (T8) a console card's edit lands on the first entry of its kind -> T8: PS5 2's card moves PS5 2 alone - the first PS5, its id and firmware stay as they are
# PERTURBED: (T8) the old box takes another entry's address -> T8: the old PS5 box pointed at PS5 2's address is refused 409 already_set_up - nothing changes
# PERTURBED: (T8) a card takes the address another card has -> T8: ...and so is a card given the address another card has
# PERTURBED: (T8) a card for a console that is not set up passed over in silence -> T8: a card for a console that is not set up here is refused 404 console_not_set_up
# PERTURBED: (T8) a console added by hand recorded as the tracker's -> T8: another PS5 is added by hand with an id of its own, set up by the person
# PERTURBED: (T8) a card's forget does nothing -> T8: ...and forgotten by its card
# PERTURBED: (T8) an address that is not one taken as no address -> T8: an address that is not one is refused 400 bad_address
# PERTURBED: (T9) the tracker's own entry dropped when the person's entry learns its console -> T9: after a hand edit onto PS5 2's console, the console the entry had keeps an entry - nothing that answers is removed
# PERTURBED: (T9) the console kept without its firmware -> T9: ...the person's entry is the console at the address they gave, the tracker's keeps the one it had - with its firmware
# PERTURBED: (T10) a console's drives read from the wrong key -> T10: both PS5s answer - both their drives
# PERTURBED: (T10) a failed look forgets the drives it last reported -> T10: one failed look keeps PS5 2's drives, marked stale
# PERTURBED: (T10) another console's stale tiles shown as live -> T10: ...and the bar shows them so - PS5 2's tiles carry stale: true, the first PS5's do not
# PERTURBED: (T10) stale drives kept for ever -> T10: ...for a minute at most: after that a console that does not answer shows no drives
# PERTURBED: (T10) a failure remembered as an answer -> T10: a failure is never remembered as one - the next answer is used at once
# PERTURBED: (T11) an answer is not believed for LIVE_FRESH_S -> T11: one failed look right after an answer keeps the console online
# PERTURBED: (T11) two failures close together counted as two -> T11: two failures closer than LIVE_FAIL_GAP_S count as one
# PERTURBED: (T11) one failure of a console that answered reads off -> T11: one failure after the answer went stale is "checking" (None), not off
# PERTURBED: (T11) two spaced failures never read off -> T11: two failures LIVE_FAIL_GAP_S apart, with no answer for LIVE_FRESH_S, are off
# PERTURBED: (T11) an answer after off keeps the old answer's time -> T11: an answer is online at once
# PERTURBED: (T11) /api/consoles says nothing of when a console last answered -> T11: /api/consoles - PS5 2 that answered and then missed one look still reads online, with its firmware and when
# PERTURBED: (T12) an install named by a console's own id is not resolved -> T12: an install named by a console's own id goes to that console
# PERTURBED: (T12) an install's own console id not checked against the console it resolved to -> T12: an install whose console_id names another machine is refused 404 - not my console
# PERTURBED: (T12) the 409 does not say which kind -> T12: an install named for a console that is not set up, two PS5s awake, is refused 409 name_the_console
# PERTURBED: (T12) an install that names none guesses the first console with two PS5s awake -> T12: an install that names no console, two PS5s awake, is refused 409 name_the_console
# PERTURBED: (T12) a console's own page not asked first -> T12: ...pressed on PS5 2's own page it is PS5 2's
# PERTURBED: (T12) a console whose look just failed taken for one that did not say -> T12: ...and with only one of the two PS5s awake it is that one - a console whose look just failed is not one that could install now
# PERTURBED: (T13) a cover is asked of the first console only -> T13: a game only PS5 2 has gets its cover from PS5 2
# PERTURBED: (T13) a console that is off asked for a cover -> T13: ...and a console that is off is not asked
# PERTURBED: (T14) "all" with one console set up is nobody -> T14: one PS5 - every name, "all" and none mean that PS5, as in 4.0.2
# PERTURBED: (T14) a console's name in /api/health replaced by its address -> T14: one PS5 - /api/health's shipped keys read as 4.0.2's
# PERTURBED: (T14) /api/consoles never says the firmware it heard -> T14: one PS5 - /api/consoles reads as 4.0.2's
# PERTURBED: (T14) one PS5 asked to be named -> T14: one PS5 - rest-prepare with no console named goes to it, as in 4.0.2
# PERTURBED: (T14) an install for every console goes to none -> T14: one PS5 - an install with any console (none, unknown, all, its id) goes to it, as in 4.0.2
# PERTURBED: (T14) an install that names none is refused where one console of each kind is set up -> T14: a PS5 and a PS4 - an install that names none goes where 4.0.2 sent it
# PERTURBED: (T6) a delivery stopped as it is handed over is read and decided all the same -> T6: a delivery stopped as it is handed over reads, decides and sends nothing - and says so, in pms.log too
# PERTURBED: (T6) no stop before the write [payloads] -> T6: a delivery stopped just before its write writes nothing - not even the console's own folder - and applies nothing
# PERTURBED: (T6) a pending restart asked for after a stop -> T6: stopped while the console has the new copy with its restart pending, the restart is not asked for - the copy waits for its next start
# PERTURBED: (T6) an installer run once after a stop -> T6: an installer's update stopped while its copy is put in place is not run once - its tile runs it
# PERTURBED: (T6) an older console's running payload restarted after a stop -> T6: on an older console, where this PC restarts a running payload itself, a stop during the copy leaves it running as it was
# PERTURBED: (T6) what goes beside a payload written after a stop -> T6: stopped once the payload is in place, nothing more is written beside it - and its step says so
# PERTURBED: (T6) a stop ends every owe of the press (4.0.2) -> T6: a stop ends only what had not been delivered - the PS5 whose delivery had answered keeps what it is still owed, the other's owe ends
# PERTURBED: (T6) a delivery's start not in pms.log -> T6: each delivery says in pms.log where it goes as it starts - by name and firmware
# PERTURBED: (T6) a row taken off the list names nobody -> T6: a row taken off the list says who took it off
# PERTURBED: (T7) a quiet console's first wait is its second step -> T7: a console that stays quiet is looked for after 3, 6, 12, then every 30 minutes
# PERTURBED: (T11) a tick's own look counted from its answer -> T11: the shared tick looks at each console once per tick (about every LIVE_TICK_S), never every other one
# PERTURBED: (T11) one missed connect of a console that just answered is down -> T11: a console that answered within LIVE_FRESH_S and misses one connect is tried once more, a little longer, before it is called down
# PERTURBED: (T11) every missed connect is tried twice -> T11: ...and one that has not answered lately pays one connect, as before
# PERTURBED: (T12) a PS4 game's 409 names the kind there are two of -> T12: a PS4 game that names no console, beside a PS4 and two PS5s, is refused 409 "more than one console" - any of the three could take it
# PERTURBED: (T13) a console whose shop is not loaded is not asked for a cover -> T13: a console whose shop is not loaded is still asked for a cover - its FTP has it - and the console that is off is not
# PERTURBED: (T13) the icon route asks a console that is off -> T13: the full-size icon route asks the same consoles - every one anything of which answers, none that is off
# PERTURBED: (T14) "all" is the first console where one of each kind is set up -> T14: a PS5 and a PS4 - "all" and a stale id on a route about one console are refused 404 console_not_set_up, and the storage bar, a read, still answers about the first console
# PERTURBED: (T14) a row carries an empty `also` -> T14: one PS5 - no update row carries `also`, as in 4.0.2
# PERTURBED: (T15) a press for one console ends the drop for all of them (4.0.2) -> T15: a drop pressed on one PS5's list stays in the Updates folder for the other PS5, which still has an older copy - its own list offers it
# PERTURBED: (T15) a waiting drop says nothing of the console it waits for -> T15: ...and the first PS5's list says why it stays, naming the other PS5
# PERTURBED: (T15) a console a press brought the drop to is judged by its facts alone -> T15: ...and once the other PS5 has it too the folder is empty - a console a press brought it to counts as having it, whatever its facts say a moment later
# PERTURBED: (T15) a console that does not answer keeps a drop another console's press used -> T15: pressed for one PS5 while the other is off, the drop leaves the folder once that press is over
# PERTURBED: (T15) an equal version said to be passed by a newer one -> T15: a drop of the version the project offers already is said to be offered - not "the newer one is used instead"
# PERTURBED: (T15) a file of an entry that offers nothing is nothing this app knows -> T15: a dropped file the catalogue knows by an entry that offers nothing is named by that entry - never "nothing this app knows"
# PERTURBED: (T16) an update row names no other console -> T16: an update row of the first PS5's list names PS5 2, whose older copy the release also fits - {id, name, firmware}
# PERTURBED: (T16) a console that holds the release named all the same -> T16: ...not a PS5 that holds the release already
# PERTURBED: (T16) a console that has not said its firmware named all the same -> T16: ...nor one that has not said its firmware
# PERTURBED: (T16) a console that does not answer named all the same -> T16: ...nor one that does not answer now
# PERTURBED: (T16) a console the build does not fit named all the same -> T16: ...nor one the build does not fit by its firmware (made for 13.60 and below, PS5 2 is on 14.42)
# PERTURBED: (T17) a duplicate cleared on the first console for a name nobody has -> T17: clearing a duplicate on a console that is not set up here is refused 404 console_not_set_up - nothing is asked
# PERTURBED: (T17) another site's page clears a duplicate -> T17: ...and another site's page is refused - it removes copies
# PERTURBED: (T17) the copy to keep is not passed on -> T17: the console named is asked - its title and the copy to keep - and its answer is the reply; the library is read again
# PERTURBED: (T17) the library is not read again after a duplicate is cleared -> T17: the console named is asked - its title and the copy to keep - and its answer is the reply; the library is read again
# PERTURBED: (T4) a payload being delivered to a console does not hold its rest (4.0.4) -> T4: ...once it is being delivered, PS5 2's rest is refused 409 busy, naming the payload and PS5 2 - while the first PS5's delivery is in hand and while PS5 2's own is - and nothing is asked of the console
# PERTURBED: (T4) a download row holds its consoles while it downloads to this PC -> T4: a payload downloading to this PC for PS5 2 does not hold its rest - nor an archive of it being opened here
# PERTURBED: (T4) a delivery that is over still holds its console -> T4: ...and the first PS5, whose delivery is behind it, is not held by it
# PERTURBED: (T4) a payload's delivery said to be mounted on the console -> T4: ...once it is being delivered, PS5 2's rest is refused 409 busy, naming the payload and PS5 2 - while the first PS5's delivery is in hand and while PS5 2's own is - and nothing is asked of the console
"""Two consoles of one platform on the PC companion (4.0.3, CONTRACT 1.3-1.9 and 1.11; U1 section 8, T1-T14 - and T15
the Updates folder with two PS5s, T16 an update row's `also`, T17 the duplicate-clearing relay).

    python tools/test_two_consoles_pc.py                the checks
    python tools/test_two_consoles_pc.py T5 T6          only the checks whose names start so
    python tools/test_two_consoles_pc.py --perturb      each PERTURBED line in a process of its own: its check goes red
    python tools/test_two_consoles_pc.py --server P     the checks against another server.py source (T14 against 4.0.2's
                                                        proves its expectations are 4.0.2's answers)

THE REAL companion/server.py and payloads.py, in test mode (PMS_TEST_MODE=1). The consoles are stand-ins on TEST-NET-2
addresses (198.51.100.x, which nobody owns): every bridge method that would reach a console is answered in this file, and an
audit hook refuses any connect outside 127.0.0.x, any connect to port 8710 - this PC's own companion - even on loopback, any
datagram that leaves loopback and any program started. Nothing listens on 8710 and nothing is written outside a temporary
folder. Every check has a perturbation above that turns it red (--perturb proves it).
"""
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
import urllib.error
from urllib.parse import urlparse

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:                                                     # noqa: BLE001
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-two-pc-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")

# --------------------------------------------------------------------------------------------------------------------- #
# the guard: nothing leaves loopback, nothing reaches port 8710, nothing is started                                     #
# --------------------------------------------------------------------------------------------------------------------- #
VIOLATIONS = []


def _hp(addr):
    try:
        return str(addr[0]), int(addr[1])
    except Exception:                                                 # noqa: BLE001
        return "", -1


def _guard(event, args):
    if event == "socket.connect":
        sk = args[0]
        if getattr(sk, "type", None) == socket.SOCK_DGRAM:
            return                                                    # (a UDP connect sends nothing)
        host, port = _hp(args[1])
        if port == 8710:
            VIOLATIONS.append(("port 8710", host, port))
            raise ConnectionRefusedError("harness: port 8710 is this PC's own companion - never contacted")
        if not host.startswith("127."):
            VIOLATIONS.append(("not loopback", host, port))
            raise ConnectionRefusedError("harness: only 127.0.0.x is reachable from this test")
    elif event == "socket.sendto":
        host, port = _hp(args[-1])
        if not host.startswith("127."):
            VIOLATIONS.append(("a datagram out of loopback", host, port))
            raise OSError("harness: no datagram leaves loopback")
    elif event in ("webbrowser.open", "os.startfile", "subprocess.Popen", "os.system", "os.spawn", "os.exec"):
        if event == "subprocess.Popen" and PERTURBING:
            return                                                    # (--perturb runs this file's own children)
        VIOLATIONS.append(("a program", event, ""))
        raise OSError("harness: no programs")


PERTURBING = "--perturb" in sys.argv
sys.addaudithook(_guard)

# --------------------------------------------------------------------------------------------------------------------- #
# the perturbations: (label, module, the text, what it becomes) - one edit of the code under test each                  #
# --------------------------------------------------------------------------------------------------------------------- #
PERTURB = [
    ("(T1) the second console of a kind read as null again (4.0.2's first-of-kind list)", "server",
     "            on = _live_word(rec, now)\n            b = (getattr(fl, \"bridges\", None) or {}).get(c.get(\"id\"))\n",
     "            on = (_live_word(rec, now) if not [x for x in cons[:cons.index(c)] if x.get(\"platform\") == c.get(\"platform\")]\n                  else None)\n            b = (getattr(fl, \"bridges\", None) or {}).get(c.get(\"id\"))\n"),
    ("(T1) the list leaves out the last console", "server",
     "                               \"console_list\": self._console_list(srv, cons),\n",
     "                               \"console_list\": self._console_list(srv, cons[:2]),\n"),
    ("(T1) one failed look of a console that never answered reads off", "server",
     "    if int(rec.get(\"fails\") or 0) >= 2:\n        return False\n",
     "    if int(rec.get(\"fails\") or 0) >= 1:\n        return False\n"),
    ("(T1) what a console said of its shop version is not kept", "server",
     "                        rec[\"shop_version\"] = str(health.get(\"version\") or rec.get(\"shop_version\") or \"\")\n",
     "                        rec[\"shop_version\"] = \"\"\n"),
    ("(T1) `consoles` sent as a list", "server",
     "\"companion_port\": srv.cfg[\"companion\"][\"port\"], \"consoles\": len(cons),",
     "\"companion_port\": srv.cfg[\"companion\"][\"port\"], \"consoles\": [c.get(\"id\") for c in cons],"),
    ("(T2) the viewer found by its platform, not its address", "server",
     "            if str((c or {}).get(\"ip\") or \"\") == str(peer):\n                try:\n                    rec = fl.live_rec(",
     "            if _plat_of(c or {}) == viewer_platform_for(cons, peer):\n                try:\n                    rec = fl.live_rec("),
    ("(T2) a PC's request read as the first console's", "server",
     "                        \"name\": c.get(\"name\") or c.get(\"ip\") or \"\"}\n        return None\n",
     "                        \"name\": c.get(\"name\") or c.get(\"ip\") or \"\"}\n        return {\"id\": (cons or [{}])[0].get(\"id\")}\n"),
    ("(T3) a named console found by its fleet id only", "server",
     "        if named.lower() != \"all\":\n            b = fleet.bridge(named)\n",
     "        if named.lower() != \"all\":\n            b = fleet.bridges.get(named)\n"),
    ("(T3) a name that is no console here falls through to the first one", "server",
     "        if strict:\n            return None\n",
     "        if False:\n            return None\n"),
    ("(T3) \"all\" taken for the first console on a PC with two", "server",
     "    if named.lower() == \"all\" and len(ids) == 1:\n",
     "    if named.lower() == \"all\":\n"),
    ("(T3) a console's own address loses to a name nobody knows", "server",
     "        b = _asking_bridge(fleet, handler)\n        if b is not None:\n            return b\n        if strict:\n",
     "        if strict:\n"),
    ("(T3) a read refused like an action", "server",
     "        if strict:\n            return None\n",
     "        if True:\n            return None\n"),
    ("(T3) the kind a request wants is not asked", "server",
     "    if want:\n        for cid in ids:\n",
     "    if False:\n        for cid in ids:\n"),
    ("(T3) the routes say nothing of a console that is not set up", "server",
     "        if not named or not ids or (named.lower() == \"all\" and len(ids) == 1):\n            return None",
     "        if True:\n            return None"),
    ("(T3) a console named by its id taken for nobody", "server",
     "            b = fleet.bridge(named)\n            if b is not None:\n                return b\n",
     "            b = fleet.bridge(named)\n            if b is not None:\n                return None\n"),
    ("(T4) rest-prepare guesses the first PS5 when none is named", "server",
     "            _need = self._name_needed(\"ps5\")\n            if _need:\n                return self._json(*_need)\n            b = _bridge_for(srv, self, want=\"ps5\")\n            if not b:\n                return self._no_console()\n            # (?console= says which console this is for; the console itself is asked as before)\n",
     "            b = _bridge_for(srv, self, want=\"ps5\", strict=False)\n            if not b:\n                return self._no_console()\n            # (?console= says which console this is for; the console itself is asked as before)\n"),
    ("(T4) rest-prepare relays the console= of the request to the console", "server",
     "            # (?console= says which console this is for; the console itself is asked as before)\n            q = \"&\".join(p for p in urlparse(self.path).query.split(\"&\") if p and not p.startswith(\"console=\"))\n",
     "            # (?console= says which console this is for; the console itself is asked as before)\n            q = urlparse(self.path).query\n"),
    ("(T4) a console's own page asked to name itself", "server",
     "        if fl is None or _asking_bridge(fl, self) is not None:\n            return None\n",
     "        if fl is None:\n            return None\n"),
    ("(T4) autostart guesses the first PS5 when none is named", "server",
     "            if urlparse(self.path).query and not self._origin_ok():\n                return self._refuse_cross_site()\n            _need = self._name_needed(\"ps5\")\n            if _need:\n                return self._json(*_need)\n",
     "            if urlparse(self.path).query and not self._origin_ok():\n                return self._refuse_cross_site()\n"),
    ("(T4) autostart relays the console= of the request to the console", "server",
     "            q = \"&\".join(p for p in urlparse(self.path).query.split(\"&\") if p and not p.startswith(\"console=\"))\n            try:\n                # Tiny call.",
     "            q = urlparse(self.path).query\n            try:\n                # Tiny call."),
    ("(T4) a console that is not set up answered as no console at all", "server",
     "        ref = self._console_refused(body)\n        if ref:\n            return self._json(*ref)\n",
     "        ref = self._console_refused(body)\n        if False:\n            return self._json(*ref)\n"),
    ("(T4) rest-prepare held by every console's work again (4.0.3)", "server",
     "                     if _fid and (str(x.get(\"console\") or \"\") == _fid or _fid in _still_to_deliver(x))\n                     and x.get(\"state\")",
     "                     if x.get(\"state\")"),
    ("(T4) the busy refusal says \"the PS5\" whatever console it is (4.0.3)", "server",
     "                _who = con_words(srv, _fid) or \"the PS5\"\n",
     "                _who = \"the PS5\"\n"),
    ("(T5) a press for one PS5 reaches the other that holds the item (4.0.2's held rule)", "server",
     "            if not (everyone or fid == named_fid or fid in also):\n                continue\n",
     "            if not (everyone or fid == named_fid or fid in also or had.get(fid) is not False):\n                continue\n"),
    ("(T5) the answer's targets bare fleet ids", "server",
     "        qr[\"targets\"] = [self._pl_target_word(f) for f in targets]\n",
     "        qr[\"targets\"] = list(targets)\n"),
    ("(T5) a press for every console reaches the one it starts with only", "server",
     "        order = ([first] if first else []) + also + [f for f in (srv.fleet.ids() or []) if f != first and f not in also]\n",
     "        order = ([first] if first else []) + also\n"),
    ("(T5) \"all\" pressed on PS5 2's page starts with the first PS5", "server",
     "        first = named_fid or (self._pl_asking(plat) if everyone else \"\")\n",
     "        first = named_fid\n"),
    ("(T5) a console added by its own id is not found", "server",
     "            _af = (_res(str(_a)) if _res else str(_a)) or \"\"\n",
     "            _af = str(_a) if str(_a) in (srv.fleet.ids() or []) else \"\"\n"),
    ("(T5) a name nobody knows sent to every PS5", "server",
     "                if len(_mine) > 1:\n                    _ref = self._console_refused({\"console\": named})\n",
     "                if False:\n                    _ref = self._console_refused({\"console\": named})\n"),
    ("(T5) a console's own page loses to a name nobody knows", "server",
     "        if not named_fid and not everyone:\n            named_fid = self._pl_asking(plat)\n            if named and not named_fid:\n",
     "        if not named_fid and not everyone:\n            named_fid = \"\"\n            if named and not named_fid:\n"),
    ("(T6) no stop between the write and the apply [payloads]", "payloads",
     "        if _stopped():\n            say(\"[payloads] %s: stopped before it was put in place",
     "        if False:\n            say(\"[payloads] %s: stopped before it was put in place"),
    ("(T6) a stopped delivery read as a failed one", "server",
     "        if r.get(\"error_code\") == \"canceled\":\n",
     "        if False:\n"),
    ("(T6) the stop log line names nobody", "server",
     "        print(\"[queue] %s %s canceled from %s%s\" % (tid, t.get(\"name\") or \"\", who or \"this PC\",\n                                                    (\" - \" + said) if said else \"\"))\n",
     "        print(\"[queue] %s %s canceled\" % (tid, t.get(\"name\") or \"\"))\n"),
    ("(T7) a console whose shop port is closed is written to all the same", "server",
     "            if (hasattr(fleet, \"live\") and fleet.live(cid) is False) or not _bridge_up(b):\n",
     "            if hasattr(fleet, \"live\") and fleet.live(cid) is False:\n"),
    ("(T7) a failed cover write goes on to the next title", "server",
     "            if not wrote:\n                break",
     "            if not wrote:\n                continue"),
    ("(T7) a pass that is not bounded in time", "server",
     "            if sent >= budget or time.monotonic() >= deadline:\n                break\n            try:\n",
     "            if sent >= budget:\n                break\n            try:\n"),
    ("(T7) a failed write ends the whole pass", "server",
     "            if not wrote:\n                break",
     "            if not wrote:\n                return sent"),
    ("(T7) covers written in test mode", "server",
     "    say = log or (lambda m: None)\n    if PMS_TEST_MODE:\n        return 0\n    fleet = getattr(httpd, \"fleet\", None)\n",
     "    say = log or (lambda m: None)\n    fleet = getattr(httpd, \"fleet\", None)\n"),
    ("(T7) the console tracker runs the covers pass again", "server",
     "                # (The covers each console keeps for itself are left by start_thumb_seeder, on its own thread\n",
     "                seed_console_thumbs(httpd, cfg, log=lambda m: print(\"[thumbs]%s\" % m))\n                # (The covers each console keeps for itself are left by start_thumb_seeder, on its own thread\n"),
    ("(T7) a console that stays quiet is swept every three minutes", "server",
     "                may_scan = bool(due) and (now - last_scan) >= 180\n",
     "                may_scan = bool(quiet) and (now - last_scan) > 180\n"),
    ("(T7) a move to the address an entry already has is announced", "server",
     "        if new_ip == old_ip:\n            # A \"MOVE\" TO THE ADDRESS IT ALREADY HAS IS NONE",
     "        if False:\n            # A \"MOVE\" TO THE ADDRESS IT ALREADY HAS IS NONE"),
    ("(T8) a console card's edit lands on the first entry of its kind", "server",
     "        fid = p[\"id\"]\n        e = by.get(fid)\n",
     "        fid = p[\"id\"]\n        e = next((c for _f, c in fids if _plat_of(c) == _plat_of(by.get(fid) or {})), None) if by.get(fid) else None\n"),
    ("(T8) the old box takes another entry's address", "server",
     "            _held = config_address_held(srv.cfg, upd)\n",
     "            _held = None\n"),
    ("(T8) a card takes the address another card has", "server",
     "            holder = next(((f, c) for f, c in fids if c is not e and str(c.get(\"ip\") or \"\").strip() == ip), None)\n",
     "            holder = None\n"),
    ("(T8) a card for a console that is not set up passed over in silence", "server",
     "        if e is None:\n            return dict(pl_say(\"msg_err_console_not_set_up\")",
     "        if e is None:\n            continue\n            return dict(pl_say(\"msg_err_console_not_set_up\")"),
    ("(T8) a console added by hand recorded as the tracker's", "server",
     "                         \"added_by\": \"person\"})\n",
     "                         \"added_by\": \"tracker\"})\n"),
    ("(T8) a card's forget does nothing", "server",
     "        if p.get(\"forget\"):\n            cons.remove(e)\n",
     "        if p.get(\"forget\"):\n            pass\n"),
    ("(T8) an address that is not one taken as no address", "server",
     "            if not ip:\n                return None, {\"error\": \"bad_address\", \"field\": \"consoles_patch\",",
     "            if False:\n                return None, {\"error\": \"bad_address\", \"field\": \"consoles_patch\","),
    ("(T9) the tracker's own entry dropped when the person's entry learns its console", "server",
     "            if (e is not None and was.get(\"console_id\") and was.get(\"ip\") and was.get(\"to\") == e.get(\"ip\")\n",
     "            if (False and was.get(\"console_id\") and was.get(\"ip\") and was.get(\"to\") == e.get(\"ip\")\n"),
    ("(T9) the console kept without its firmware", "server",
     "                if was.get(\"fw\"):\n                    x[\"fw\"] = was[\"fw\"]\n",
     "                if False:\n                    x[\"fw\"] = was[\"fw\"]\n"),
    ("(T10) a console's drives read from the wrong key", "server",
     "                got[fid] = (b._shop(\"/api/devices\", timeout=8) or {}).get(\"ps5\")\n",
     "                got[fid] = (b._shop(\"/api/devices\", timeout=8) or {}).get(\"ps4\")\n"),
    ("(T10) a failed look forgets the drives it last reported", "server",
     "            out[fid] = (hit[1], True) if (hit and now - hit[0] < self.STORAGE_STALE_S) else (None, False)\n",
     "            out[fid] = (None, False)\n"),
    ("(T10) another console's stale tiles shown as live", "server",
     "                    if _ostale:\n                        _t[\"stale\"] = True\n",
     "                    if False:\n                        _t[\"stale\"] = True\n"),
    ("(T10) stale drives kept for ever", "server",
     "            out[fid] = (hit[1], True) if (hit and now - hit[0] < self.STORAGE_STALE_S) else (None, False)\n",
     "            out[fid] = (hit[1], True) if hit else (None, False)\n"),
    ("(T10) a failure remembered as an answer", "server",
     "            hit = memo.get(key)\n            out[fid] = (hit[1], True) if",
     "            memo[key] = (now, None)\n            hit = memo.get(key)\n            out[fid] = (hit[1], True) if"),
    ("(T11) an answer is not believed for LIVE_FRESH_S", "server",
     "    if rec.get(\"last_ok\") and now - rec[\"last_ok\"] < LIVE_FRESH_S:\n        return True\n",
     "    if rec.get(\"last_ok\") and now - rec[\"last_ok\"] < LIVE_FRESH_S and not rec.get(\"fails\"):\n        return True\n"),
    ("(T11) two failures close together counted as two", "server",
     "                elif not rec[\"fails\"] or now - rec[\"fail_at\"] >= LIVE_FAIL_GAP_S:\n",
     "                elif True:\n"),
    ("(T11) one failure of a console that answered reads off", "server",
     "    if int(rec.get(\"fails\") or 0) >= 2:\n        return False\n",
     "    if int(rec.get(\"fails\") or 0) >= 1:\n        return False\n"),
    ("(T11) two spaced failures never read off", "server",
     "    if int(rec.get(\"fails\") or 0) >= 2:\n        return False\n",
     "    if int(rec.get(\"fails\") or 0) >= 3:\n        return False\n"),
    ("(T11) an answer after off keeps the old answer's time", "server",
     "                    rec.update(last_ok=now, ok_t0=",
     "                    rec.update(last_ok=rec.get(\"last_ok\") or now, ok_t0="),
    ("(T11) /api/consoles says nothing of when a console last answered", "server",
     "            row[\"seen_s\"] = (int(max(0.0, now - rec[\"last_ok\"])) if rec.get(\"last_ok\") else None)\n",
     "            row[\"seen_s\"] = None\n"),
    ("(T12) an install named by a console's own id is not resolved", "server",
     "        _rt = srv.fleet.resolve(target) if (target and target != \"all\" and hasattr(srv.fleet, \"resolve\")) else None\n",
     "        _rt = None\n"),
    ("(T12) an install's own console id not checked against the console it resolved to", "server",
     "        if _ask_id and len(targets) == 1 and hasattr(srv.fleet, \"console_id_of\"):\n",
     "        if False and _ask_id and len(targets) == 1:\n"),
    ("(T12) the 409 does not say which kind", "server",
     "            _kw = _cand[0] if len(_cand) == 1 else \"\"\n",
     "            _kw = \"\"\n"),
    ("(T12) an install that names none guesses the first console with two PS5s awake", "server",
     "        return [] if twins else list(all_ids[:1])\n",
     "        return list(all_ids[:1])\n"),
    ("(T12) a console's own page not asked first", "server",
     "        if peer:\n            for cid in all_ids:\n                b = srv.fleet.bridge(cid)\n                if b is not None and getattr(b, \"ip\", \"\") == peer:\n                    return [cid]\n        if len(all_ids) == 1:\n            return list(all_ids[:1])\n        _ents",
     "        if False:\n            for cid in all_ids:\n                b = srv.fleet.bridge(cid)\n                if b is not None and getattr(b, \"ip\", \"\") == peer:\n                    return [cid]\n        if len(all_ids) == 1:\n            return list(all_ids[:1])\n        _ents"),
    ("(T12) a console whose look just failed taken for one that did not say", "server",
     "                      if c.get(\"online\") is None and c.get(\"id\") in cands and not _failed(c[\"id\"])]\n",
     "                      if c.get(\"online\") is None and c.get(\"id\") in cands]\n"),
    ("(T13) a cover is asked of the first console only", "server",
     "                    x for x in (_fl.bridge(c) for c in (_fl.ids() or [])) if x is not None and x is not _first]:\n",
     "                    x for x in () if x is not None and x is not _first]:\n"),
    ("(T13) a console that is off asked for a cover", "server",
     "                    if not _bridge_reachable(b):\n                        continue\n                    b.console_icon(tid)\n",
     "                    b.console_icon(tid)\n"),
    ("(T14) \"all\" with one console set up is nobody", "server",
     "    if named.lower() == \"all\" and len(ids) == 1:\n        named = \"\"",
     "    if False:\n        named = \"\""),
    ("(T14) a console's name in /api/health replaced by its address", "server",
     "            out.append({\"id\": c.get(\"id\"),\n                        \"name\": c.get(\"name\") or c.get(\"ip\") or \"\",",
     "            out.append({\"id\": c.get(\"id\"),\n                        \"name\": c.get(\"ip\") or \"\","),
    ("(T14) /api/consoles never says the firmware it heard", "server",
     "            row[\"fw\"], row[\"fw_fresh\"] = (seen, True) if seen else (str(c.get(\"fw\") or \"\"), False)\n",
     "            row[\"fw\"], row[\"fw_fresh\"] = (str(c.get(\"fw\") or \"\"), False)\n"),
    ("(T14) one PS5 asked to be named", "server",
     "        if n < 2:\n            return None\n",
     "        if n < 1:\n            return None\n"),
    ("(T14) an install for every console goes to none", "server",
     "        targets = (all_ids if target == \"all\"\n",
     "        targets = ([] if target == \"all\"\n"),
    ("(T14) an install that names none is refused where one console of each kind is set up", "server",
     "        return [] if twins else list(all_ids[:1])\n",
     "        return []\n"),
    # ---- (4.0.3) what was still unguarded, and what was wrong
    ("(T6) a delivery stopped as it is handed over is read and decided all the same", "server",
     "        if self._pl_canceled(job):\n            print(\"[payloads] %s -> %s: stopped before anything was sent\" % (title, con_words(srv, fid)))\n",
     "        if False:\n            print(\"[payloads] %s -> %s: stopped before anything was sent\" % (title, con_words(srv, fid)))\n"),
    ("(T6) no stop before the write [payloads]", "payloads",
     "    if _stopped():\n        say(\"[payloads] %s: stopped before anything was sent\" % stem)\n",
     "    if False:\n        say(\"[payloads] %s: stopped before anything was sent\" % stem)\n"),
    ("(T6) a pending restart asked for after a stop", "server",
     "            if pend and (hand or (want_restart and plat == \"PS5\")) and self._pl_canceled(job):\n",
     "            if False:\n"),
    ("(T6) an installer run once after a stop", "server",
     "            if not self._pl_canceled(job):\n                return self._pl_run_once(b, it, cst, fid, stem, fsha, job, res)\n",
     "            if True:\n                return self._pl_run_once(b, it, cst, fid, stem, fsha, job, res)\n"),
    ("(T6) an older console's running payload restarted after a stop", "server",
     "        if (here or (not api2 and plat == \"PS5\" and want_restart and con.get(\"running\") is True)) \\\n"
     "                and self._pl_canceled(job):\n",
     "        if False:\n"),
    ("(T6) what goes beside a payload written after a stop", "server",
     "            if self._pl_canceled(job):\n                # (4.0.3: stopped between the item and what goes beside it",
     "            if False:\n                # (4.0.3: stopped between the item and what goes beside it"),
    ("(T6) a stop ends every owe of the press (4.0.2)", "server",
     "               if (e.get(\"press\") in marks and e.get(\"fid\") not in done) or (tid and e.get(\"child\") == tid)]\n",
     "               if (e.get(\"press\") in marks) or (tid and e.get(\"child\") == tid)]\n"),
    ("(T6) a delivery's start not in pms.log", "server",
     "        print(\"[payloads] %s -> %s: delivering\" % (title, con_words(srv, fid)))\n",
     "        pass\n"),
    ("(T6) a row taken off the list names nobody", "server",
     "        print(\"[queue] %s %s taken off the list from %s\" % (tid, t.get(\"name\") or \"\", who or \"this PC\"))",
     "        print(\"[queue] %s %s taken off the list\" % (tid, t.get(\"name\") or \"\"))"),
    ("(T7) a quiet console's first wait is its second step", "server",
     "                       >= SWEEP_BACKOFF_S[min(backoff[k][0] - 1, len(SWEEP_BACKOFF_S) - 1)]]\n",
     "                       >= SWEEP_BACKOFF_S[min(backoff[k][0], len(SWEEP_BACKOFF_S) - 1)]]\n"),
    ("(T11) a tick's own look counted from its answer", "server",
     "            last = asked if (asked and 0.0 <= tried - asked <= float(wait) + 1.0) else max(asked, tried)\n",
     "            last = tried\n"),
    ("(T11) one missed connect of a console that just answered is down", "server",
     "        if not ok and self._answered_lately():\n            ok = _connect(max(float(budget), 1.5))\n",
     "        if False:\n            ok = _connect(max(float(budget), 1.5))\n"),
    ("(T11) every missed connect is tried twice", "server",
     "        if not ok and self._answered_lately():\n",
     "        if not ok:\n"),
    ("(T12) a PS4 game's 409 names the kind there are two of", "server",
     "            _cand = sorted(set(k for k in _ks if k != \"ps4\")) if _ps5_game else sorted(set(_ks))\n",
     "            _cand = sorted(set(k for k in _ks if _ks.count(k) > 1))\n"),
    ("(T13) a console whose shop is not loaded is not asked for a cover", "server",
     "                    if not _bridge_reachable(b):\n                        continue\n                    b.console_icon(tid)\n",
     "                    if not _bridge_up(b):\n                        continue\n                    b.console_icon(tid)\n"),
    ("(T13) the icon route asks a console that is off", "server",
     "                    if not _bridge_reachable(b):     # (4.0.3: a console that is off is skipped; one whose shop is not\n"
     "                        continue                     # loaded is still read over FTP)\n",
     ""),
    ("(T14) \"all\" is the first console where one of each kind is set up", "server",
     "    if named.lower() == \"all\" and len(ids) == 1:\n        named = \"\"",
     "    if named.lower() == \"all\" and len(set(_plat_of(c) for c in (fleet.consoles or []))) == len(ids):\n        named = \"\""),
    ("(T14) a row carries an empty `also`", "server",
     "                if _also:\n                    out[-1][\"also\"] = _also\n",
     "                if True:\n                    out[-1][\"also\"] = _also\n"),
    ("(T15) a press for one console ends the drop for all of them (4.0.2)", "server",
     "    return on or None\n",
     "    return None\n"),
    ("(T15) a waiting drop says nothing of the console it waits for", "server",
     "                    say(x, \"phb_drop_stays\", p, file=u[\"name\"], console=con_words(srv, waits[0]))\n",
     "                    pass\n"),
    ("(T15) a console a press brought the drop to is judged by its facts alone", "server",
     "            if fid in on:\n                return \"there\"\n",
     "            if False:\n                return \"there\"\n"),
    ("(T15) a console that does not answer keeps a drop another console's press used", "server",
     "                return \"open\"\n            return \"older\"\n        srv, it = self.server, u[\"row\"]\n",
     "                return \"open\"\n            return \"open\"\n        srv, it = self.server, u[\"row\"]\n"),
    ("(T15) an equal version said to be passed by a newer one", "server",
     "                    say(x, \"phb_drop_offered\", p, file=u[\"name\"], name=name, ver=v)\n",
     "                    say(x, \"phb_drop_passed\", p, file=u[\"name\"], name=name, ver=v, have=tag)\n"),
    ("(T15) a file of an entry that offers nothing is nothing this app knows", "server",
     "                    if known:\n                        say(x, \"phb_drop_not_offered\"",
     "                    if False:\n                        say(x, \"phb_drop_not_offered\""),
    ("(T16) an update row names no other console", "server",
     "            out.append(dict(console_said(srv, fid), id=fid, fw=fw))\n        return out\n",
     "            pass\n        return out\n"),
    ("(T16) a console that holds the release named all the same", "server",
     "            if not (tag and payload_engine.newer_than(tag, have)):\n                continue\n",
     "            if False:\n                continue\n"),
    ("(T16) a console that has not said its firmware named all the same", "server",
     "            if not fw or cst is None or cst.get(\"answered\", True) is False:\n                continue\n",
     "            if cst is None or cst.get(\"answered\", True) is False:\n                continue\n"),
    ("(T16) a console that does not answer named all the same", "server",
     "            if b is None or not _bridge_up(b):\n                continue\n            cst = self._pl_cst(b, plat=cplat)\n",
     "            if b is None:\n                continue\n            cst = self._pl_cst(b, plat=cplat)\n"),
    ("(T16) a console the build does not fit named all the same", "server",
     "            if fwr[\"why\"] or not fwr[\"asset\"]:\n                continue                             # (no build of this release",
     "            if False:\n                continue                             # (no build of this release"),
    ("(T17) a duplicate cleared on the first console for a name nobody has", "server",
     "            b = _bridge_for(srv, self)\n            if b is None:\n                return self._no_console()\n            tid = str((q.get(\"tid\")",
     "            b = _bridge_for(srv, self, strict=False)\n            if b is None:\n                return self._no_console()\n            tid = str((q.get(\"tid\")"),
    ("(T17) another site's page clears a duplicate", "server",
     "            if not self._origin_ok():\n                return self._refuse_cross_site()\n            b = _bridge_for(srv, self)\n            if b is None:\n                return self._no_console()\n            tid = str((q.get(\"tid\")",
     "            b = _bridge_for(srv, self)\n            if b is None:\n                return self._no_console()\n            tid = str((q.get(\"tid\")"),
    ("(T17) the copy to keep is not passed on", "server",
     "(\"&keep=\" + quote(keep, safe=\"\")) if keep else \"\"",
     "\"\""),
    ("(T17) the library is not read again after a duplicate is cleared", "server",
     "                srv.library.scan()\n            return self._json(r if isinstance(r, dict) else {\"ok\": False, \"error\": \"the console did not answer\"})\n",
     "                pass\n            return self._json(r if isinstance(r, dict) else {\"ok\": False, \"error\": \"the console did not answer\"})\n"),
    # (4.0.4) a payload's delivery holds the rest of the consoles it is still going to
    ("(T4) a payload being delivered to a console does not hold its rest (4.0.4)", "server",
     " or _fid in _still_to_deliver(x))\n", ")\n"),
    ("(T4) a download row holds its consoles while it downloads to this PC", "server",
     "                        if at > 0 else ()\n", "                        if at >= 0 else ()\n"),
    ("(T4) a delivery that is over still holds its console", "server",
     "for e in _norm_then(f.get(\"then\"))[at - 1:]]", "for e in _norm_then(f.get(\"then\"))]"),
    ("(T4) a payload's delivery said to be mounted on the console", "server",
     " if _live[0].get(\"state\") == \"promoting\" and _live[0].get(\"lane\") != \"fetch\"\n",
     " if _live[0].get(\"state\") == \"promoting\"\n"),
]


def _arg(name, default=""):
    return os.path.abspath(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def _load(name, text):
    """companion/<name>.py from `text`, as the module every later import gets - under its real path, so the folders it
    finds beside itself are the real ones."""
    path = os.path.join(COMPANION, name + ".py")
    m = types.ModuleType(name)
    m.__file__ = path
    sys.modules[name] = m
    exec(compile(text, path, "exec"), m.__dict__)
    return m


sys.path.insert(0, COMPANION)
sys.path.insert(0, HERE)
_one = os.environ.get("PMS_TWO_PERTURB", "")
if not PERTURBING:
    if _one:
        _lab, _mod, _old, _new = PERTURB[int(_one)]
        with io.open(os.path.join(COMPANION, _mod + ".py"), encoding="utf-8") as _f:
            _src = _f.read()
        if _src.count(_old) != 1:
            raise SystemExit("PERTURB-MISS: the text occurs %d times in %s.py, not once" % (_src.count(_old), _mod))
        _load(_mod, _src.replace(_old, _new))
    elif "--server" in sys.argv:
        with io.open(_arg("--server"), encoding="utf-8") as _f:
            _load("server", _f.read())
    import test_pl_deliver as D                                       # noqa: E402 - its stand-ins and its no-network rule
    S, P = D.S, D.P

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    if not cond:
        print("  FAIL: %s%s" % (name, (" - " + str(detail)[:1500]) if detail != "" else ""))
    return bool(cond)


_SAVED = []
_NONE = object()


def stub(obj, name, value):
    _SAVED.append((obj, name, getattr(obj, name, _NONE)))
    setattr(obj, name, value)


def unstub():
    while _SAVED:
        obj, name, v = _SAVED.pop()
        if v is _NONE:
            try:
                delattr(obj, name)
            except AttributeError:
                pass
        else:
            setattr(obj, name, v)


# --------------------------------------------------------------------------------------------------------------------- #
# the house: a PS5 (13.60), a PS4 and a second PS5 (14.42) the tracker added - on addresses nobody owns                  #
# --------------------------------------------------------------------------------------------------------------------- #
IP = {"ps5": "198.51.100.80", "ps4": "198.51.100.91", "ps5-1": "198.51.100.102"}
CID = {"ps5": "25301f11020487ef", "ps4": "d125ea52a73e6877", "ps5-1": "12d736d95e0a7c31"}
NAME = {"ps5": "PS5", "ps4": "PS4", "ps5-1": "PS5 2"}
FW = {"ps5": "13.60", "ps4": "", "ps5-1": "14.42"}


def entry(fid):
    c = {"id": fid, "name": NAME[fid], "ip": IP[fid], "platform": "ps4" if fid == "ps4" else "ps5",
         "console_id": CID[fid], "ftp_port": 2121}
    if FW[fid]:
        c["fw"] = FW[fid]
    if fid == "ps5-1":
        c["added_by"] = "tracker"
    return c


def cfg_of(ids=("ps5", "ps4", "ps5-1")):
    return {"queue": {"max_parallel": 1}, "companion": {"port": 8710, "host": "0.0.0.0"}, "ftp": {"port": 2121},
            "console": {"shop_port": 8710}, "library": {}, "ps5_ip": IP["ps5"] if "ps5" in ids else "",
            "ps4_ip": IP["ps4"] if "ps4" in ids else "", "consoles": [entry(f) for f in ids],
            "device": {"id": "two-consoles-test", "name": "TWO-CONSOLES-TEST"}}


def health_doc(fid, engine_ready=True):
    d = {"ok": True, "on_console": True, "version": "4.0.2", "engine_ready": engine_ready, "console_id": CID[fid],
         "fw": FW[fid]}
    if fid == "ps4":
        d["platform"] = "ps4"
    return d


class Srv(object):
    """What the handlers read off the server: the real Fleet and Queue (no workers), a library with nothing in it."""


def make_srv(cfg):
    srv = Srv()
    srv.cfg = cfg
    srv.fleet = S.Fleet(cfg)
    srv.queue = D.NoWorkQueue(srv.fleet, {}, cfg)
    srv.library = types.SimpleNamespace(file_registry={}, file_sizes={}, games=[], gen=0, last_scan_ms=0, cfg=cfg,
                                        is_empty=True, scan=lambda *a, **k: None)
    srv.engine = types.SimpleNamespace(sources=[], resolve=lambda fn: (None, None, None), set_sources=lambda s: None)
    srv.pl_gen = 0
    srv._pl_child_facts = S.collections.OrderedDict()
    srv.transfers = {}
    srv.peers = None
    srv.queue.server = srv
    srv.fleet.server = srv
    return srv


def get(srv, path, peer="127.0.0.1", headers=None):
    h = S._DetachedHandler(srv)
    h.path, h.client_address = path, (peer, 0)
    if headers:
        h.headers = dict(headers)
    r = h._do_GET()
    return r if isinstance(r, tuple) else (r, 200)


def captured(fn):
    """(what fn answered, what it printed) - pms.log is this process's stdout."""
    out, old = io.StringIO(), sys.stdout
    sys.stdout = out
    try:
        return fn(), out.getvalue()
    finally:
        sys.stdout = old


def post(srv, path, body, peer="127.0.0.1"):
    data = json.dumps(body).encode("utf-8")
    h = S._DetachedHandler(srv)
    h.path, h.client_address = path, (peer, 0)
    h.headers = {"Content-Length": str(len(data)), "Content-Type": "application/json"}
    h.rfile = io.BytesIO(data)
    r = h._do_POST()
    return r if isinstance(r, tuple) else (r, 200)


def fid_of(b):
    return (getattr(b, "c", None) or {}).get("id") if b is not None else None


def tids(d):
    """The fleet ids of a press answer's `targets` ({id, name, fw} each since 4.0.3; bare ids in 4.0.2)."""
    return [t.get("id") if isinstance(t, dict) else t for t in ((d or {}).get("targets") or [])]


# ---- the consoles' network, for the REAL bridges: their TCP gate and their HTTP answers ---------------------------- #
class Net(object):
    def __init__(self):
        self.up, self.health, self.devices, self.asked, self.other = {}, {}, {}, [], {}


NET = Net()


def net(up=None, health=None, devices=None, other=None):
    """What each console does now, by fleet id: up (its shop port answers), its /api/health, its /api/devices list - and
    `other`, {path: document} for any other route every console answers so."""
    NET.up = dict((IP[k], bool(v)) for k, v in (up or {}).items())
    NET.health = dict((IP[k], v) for k, v in (health or {}).items())
    NET.devices = dict((IP[k], v) for k, v in (devices or {}).items())
    NET.other = dict(other or {})
    del NET.asked[:]


class _Resp(object):
    def __init__(self, body, ctype="application/json"):
        self.body, self.headers = body, {"Content-Type": ctype}

    def read(self, *a):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _urlopen(req, timeout=None, **kw):
    url = str(getattr(req, "full_url", req))
    u = urlparse(url)
    host = u.hostname or ""
    NET.asked.append((host, u.path + (("?" + u.query) if u.query else "")))
    if not NET.up.get(host):
        raise urllib.error.URLError("stand-in: %s does not answer" % host)
    if u.path == "/api/health":
        doc = NET.health.get(host)
    elif u.path == "/api/devices":
        doc = NET.devices.get(host)
        doc = {"ok": True, "ps5": doc} if doc is not None else None
    elif u.path in NET.other:
        doc = dict(NET.other[u.path])
    else:
        doc = {"ok": True, "asked": u.path}
    if doc is None:
        raise urllib.error.URLError("stand-in: %s did not answer %s" % (host, u.path))
    return _Resp(json.dumps(doc).encode("utf-8"))


CLOCK = [1000.0]


def rig():
    """The real Ps5Bridge, its TCP gate and HTTP answered from NET; the liveness clock moved by hand."""
    stub(S.Ps5Bridge, "up", lambda self, budget=0.6, fresh=False: bool(NET.up.get(self.ip)))
    stub(S.urllib.request, "urlopen", _urlopen)
    stub(S.Ps5Bridge, "ftp_ok", lambda self, timeout=1.2: bool(NET.up.get(self.ip)))
    stub(S.Ps5Bridge, "running_title", lambda self, *a, **k: {})
    stub(S.Ps5Bridge, "helper_status", lambda self: {})
    stub(S.Ps5Bridge, "console_apps", lambda self, force=False: [])
    stub(S, "lan_ip", lambda *a, **k: "127.0.0.1")
    stub(S, "_net_brief", lambda *a, **k: "")
    if hasattr(S, "_live_now"):
        stub(S, "_live_now", lambda: CLOCK[0])
    CLOCK[0] = 1000.0


def ran(fn):
    try:
        fn()
    except Exception:                                                 # noqa: BLE001
        import traceback
        ok("%s ran to its end" % fn.__name__, False, traceback.format_exc()[-1500:])
    finally:
        unstub()
        try:
            D.unstub()
        except Exception:                                             # noqa: BLE001
            pass


# ===================================================================================================================== #
# T1, T2 - /api/health                                                                                                   #
# ===================================================================================================================== #
def t1_t2_health():
    rig()
    net(up={"ps5": True, "ps5-1": True, "ps4": False}, health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1")})
    srv = make_srv(cfg_of())
    doc, code = get(srv, "/api/health")
    cl = doc.get("console_list") or []
    by = dict((c.get("id"), c) for c in cl)
    ok("T1: /api/health lists every console - both PS5s and the PS4, in their order here",
       code == 200 and [c.get("id") for c in cl] == ["ps5", "ps4", "ps5-1"], cl)
    ok("T1: PS5 2 reads online True while it answers - never null for being the second PS5",
       (by.get("ps5-1") or {}).get("online") is True and (by.get("ps5") or {}).get("online") is True, cl)
    CLOCK[0] += S.LIVE_TICK_S + 3.0
    doc_b, _c = get(srv, "/api/health")
    by_b = dict((c.get("id"), c) for c in doc_b.get("console_list") or [])
    ok("T1: ...and the PS4 that is off reads \"checking\" (None) at its first look, off at the next one - never True",
       (by.get("ps4") or {}).get("online") is None and (by_b.get("ps4") or {}).get("online") is False
       and (by_b.get("ps5-1") or {}).get("online") is True, (by.get("ps4"), by_b.get("ps4")))
    p2 = by.get("ps5-1") or {}
    ok("T1: each entry says what that console said - its own id, firmware (fresh), readiness, shop version, when",
       p2.get("console_id") == CID["ps5-1"] and p2.get("fw") == "14.42" and p2.get("fw_fresh") is True
       and p2.get("engine_ready") is True and p2.get("shop_version") == "4.0.2" and p2.get("seen_s") == 0
       and p2.get("name") == "PS5 2" and p2.get("ip") == IP["ps5-1"] and p2.get("platform") == "ps5", p2)
    ok("T1: the ps5_* keys still describe the first PS5, and `consoles` is still a number",
       doc.get("ps5_ip") == IP["ps5"] and doc.get("ps5_online") is True and doc.get("consoles") == 3
       and doc.get("ps4_ip") == IP["ps4"] and doc.get("ps4_online") is False, dict((k, doc.get(k)) for k in (
           "ps5_ip", "ps5_online", "consoles", "ps4_ip", "ps4_online")))
    # T2: WHO IS READING
    doc2, _c = get(srv, "/api/health", peer=IP["ps5-1"])
    ok("T2: a request from PS5 2's own address is read by PS5 2 - viewer {id, console id, name}",
       doc2.get("viewer") == {"id": "ps5-1", "console_id": CID["ps5-1"], "name": "PS5 2"}
       and doc2.get("viewer_platform") == "ps5", (doc2.get("viewer"), doc2.get("viewer_platform")))
    doc3, _c = get(srv, "/api/health", peer=IP["ps5"])
    ok("T2: ...the first PS5's request by the first PS5, and a PC's by no console",
       (doc3.get("viewer") or {}).get("id") == "ps5" and doc.get("viewer") is None and doc.get("viewer_platform") == "",
       (doc3.get("viewer"), doc.get("viewer")))


# ===================================================================================================================== #
# T3 - which console a request means                                                                                     #
# ===================================================================================================================== #
def t3_bridge_for():
    srv = make_srv(cfg_of())

    def H(path="/x", peer="127.0.0.1"):
        return types.SimpleNamespace(path=path, client_address=(peer, 0))
    bf = S._bridge_for
    ok("T3: a console named by its fleet id or by its own id is that console",
       fid_of(bf(srv, H("/x?console=ps5-1"))) == "ps5-1" and fid_of(bf(srv, H(), {"console": CID["ps5-1"]})) == "ps5-1")
    ok("T3: a name that is no console here is nobody - never the first PS5",
       bf(srv, H("/x?console=ps5-9")) is None and bf(srv, H(), {"console": "ps5-9"}, want="ps5") is None,
       (fid_of(bf(srv, H("/x?console=ps5-9"))), fid_of(bf(srv, H(), {"console": "ps5-9"}, want="ps5"))))
    ok("T3: \"all\" is no one console - nobody, for an action about one",
       bf(srv, H(), {"console": "all"}) is None and bf(srv, H("/x?console=all")) is None,
       fid_of(bf(srv, H(), {"console": "all"})))
    ok("T3: a request from a console's own address is that console, whatever name it gives",
       [fid_of(bf(srv, H(p, IP["ps5-1"]))) for p in ("/x?console=ps5-9", "/x?console=all", "/x")] == ["ps5-1"] * 3)
    ok("T3: a read that says which console it describes (strict=False) keeps 4.0.2's fall-through",
       fid_of(bf(srv, H("/x?console=ps5-9"), strict=False)) == "ps5" and fid_of(bf(srv, H("/x?console=all"), strict=False)) == "ps5")
    ok("T3: a PC's request that names none is the first console of the kind it wants, as before",
       fid_of(bf(srv, H())) == "ps5" and fid_of(bf(srv, H(), want="ps4")) == "ps4")
    rig()
    net(up={"ps5": True, "ps5-1": True, "ps4": True},
        health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1"), "ps4": health_doc("ps4")})
    seen = []
    for path in ("/api/engine/state?console=ps5-9", "/api/console/apps?console=ps5-9", "/api/engine/log?console=all"):
        d, code = get(srv, path)
        seen.append((path, code, d.get("error"), d.get("say")))
    ok("T3: the routes about one console answer a console that is not set up with 404 console_not_set_up, in words",
       all(c == 404 and e == "console_not_set_up" and s == "msg_err_console_not_set_up" for _p, c, e, s in seen), seen)
    d, code = get(srv, "/api/console/apps?console=ps5-1")
    ok("T3: ...and the console it names when it is one", code == 200 and d.get("reachable") is True, (code, d))


# ===================================================================================================================== #
# T4 - rest-prepare and autostart                                                                                        #
# ===================================================================================================================== #
def t4_rest_and_autostart():
    rig()
    net(up={"ps5": True, "ps5-1": True, "ps4": True},
        health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1"), "ps4": health_doc("ps4")})
    srv = make_srv(cfg_of())
    d, code = get(srv, "/api/rest/prepare")
    ok("T4: rest-prepare from a PC that names no PS5, with two set up, is refused 409 name_the_console - nothing is asked of either",
       code == 409 and d.get("error") == "name_the_console" and d.get("say") == "msg_err_name_the_console"
       and (d.get("args") or {}).get("console") == "PS5" and not [a for a in NET.asked if a[1].startswith("/api/rest")],
       (code, d, NET.asked))
    del NET.asked[:]
    d, code = get(srv, "/api/rest/prepare?console=ps5-1&force=1")
    asked = [a for a in NET.asked if a[1].startswith("/api/rest")]
    ok("T4: rest-prepare named for PS5 2 asks PS5 2 alone, without the console= of the request",
       code == 200 and asked == [(IP["ps5-1"], "/api/rest/prepare?force=1")], (code, d, NET.asked))
    del NET.asked[:]
    d, code = get(srv, "/api/rest/prepare", peer=IP["ps5-1"])
    asked = [a for a in NET.asked if a[1].startswith("/api/rest")]
    ok("T4: ...and from PS5 2's own page it is PS5 2's", code == 200 and asked == [(IP["ps5-1"], "/api/rest/prepare")],
       (code, NET.asked))
    del NET.asked[:]
    d, code = get(srv, "/api/payloads/autostart")
    ok("T4: autostart from a PC that names no PS5 is refused 409 name_the_console",
       code == 409 and d.get("error") == "name_the_console" and not NET.asked, (code, d, NET.asked))
    d, code = get(srv, "/api/payloads/autostart?console=ps5-1&on=1")
    ok("T4: autostart named for PS5 2 asks PS5 2 alone, without the console= of the request",
       code == 200 and NET.asked == [(IP["ps5-1"], "/api/payloads/autostart?on=1")], (code, NET.asked))
    del NET.asked[:]
    d, code = get(srv, "/api/rest/prepare?console=ps5-9")
    ok("T4: a console that is not set up here gets 404 console_not_set_up, and nothing is asked",
       code == 404 and d.get("error") == "console_not_set_up" and not NET.asked, (code, d, NET.asked))
    # (4.0.4) ONLY THAT CONSOLE'S OWN WORK HOLDS ITS REST: an install on the PS4 and a backup going to the other PS5 used
    # to refuse PS5 2's, with a sentence that said "the PS5" whichever console was meant.
    busy = []
    for name, lane, fid in (("Grounded", "install", "ps4"), ("Riptide", "mount", "ps5"), ("Astro Bot", "install", "ps5-1")):
        busy.append(srv.queue.add({"name": name, "title_id": "CUSA0000%d" % len(busy), "kind": "base", "lane": lane,
                                   "console": fid}))
    with srv.queue.lock:
        for j in busy[:2]:
            srv.queue.tasks[j]["state"] = "transferring"
    del NET.asked[:]
    d, code = get(srv, "/api/rest/prepare?console=ps5-1")
    asked = [a for a in NET.asked if a[1].startswith("/api/rest")]
    ok("T4: rest-prepare for PS5 2 is not held by an install on the PS4 or on the other PS5 - only its own work holds it",
       code == 200 and asked == [(IP["ps5-1"], "/api/rest/prepare")], (code, d, NET.asked))
    with srv.queue.lock:
        srv.queue.tasks[busy[2]]["state"] = "transferring"
    del NET.asked[:]
    d, code = get(srv, "/api/rest/prepare?console=ps5-1")
    ok("T4: ...and PS5 2's own install refuses it, 409 busy, naming the install and PS5 2 - nothing is asked of the console",
       code == 409 and d.get("error") == "busy" and d.get("task") == "Astro Bot" and d.get("console") == "ps5-1"
       and d.get("console_name") == "PS5 2 (14.42)" and "PS5 2 (14.42)" in str(d.get("message") or "")
       and "the PS5" not in str(d.get("message") or "") and not [a for a in NET.asked if a[1].startswith("/api/rest")],
       (code, d, NET.asked))
    # (4.0.4) A PAYLOAD BEING DELIVERED HOLDS THE REST OF THE CONSOLES IT IS STILL GOING TO. A download row
    # names no console ("console": "") - its deliveries name theirs - so 4.0.4 let PS5 2's payloads be stopped while the PC
    # was applying an Update there: the console refuses only while the bytes are being written. Downloading to this PC (an
    # archive being opened here reads "promoting" too) holds no console, as before.
    with srv.queue.lock:
        for j in busy:
            srv.queue.tasks[j]["state"] = "playable"
    fj = srv.queue.add({"name": "kstuff", "title_id": "", "kind": "fetch", "lane": "fetch", "console": "",
                        "fetch": {"id": "kstuff", "platform": "PS5", "mode": "update", "body": {}, "then_done": False,
                                  "then": [{"what": "deliver", "body": {"console": "ps5", "mode": "update"}},
                                           {"what": "deliver", "body": {"console": "ps5-1", "mode": "update"}}]},
                        "phb": {"item": "kstuff", "platform": "PS5", "title": "kstuff", "mode": "update", "tag": "",
                                "targets": ["ps5", "ps5-1"], "steps": [], "outcome": ""}})

    def rest_at(state_, at, fid="ps5-1"):
        with srv.queue.lock:
            srv.queue.tasks[fj]["state"] = state_
            srv.queue.tasks[fj]["fetch"]["then_at"] = at
        del NET.asked[:]
        d_, code_ = get(srv, "/api/rest/prepare?console=%s" % fid)
        return code_, d_, [a for a in NET.asked if a[1].startswith("/api/rest")]
    seen = [rest_at("transferring", 0), rest_at("promoting", 0)]
    ok("T4: a payload downloading to this PC for PS5 2 does not hold its rest - nor an archive of it being opened here",
       [(c, a) for c, _d, a in seen] == [(200, [(IP["ps5-1"], "/api/rest/prepare")])] * 2, seen)
    held = [rest_at("promoting", 1), rest_at("promoting", 2)]
    ok("T4: ...once it is being delivered, PS5 2's rest is refused 409 busy, naming the payload and PS5 2 - while the first "
       "PS5's delivery is in hand and while PS5 2's own is - and nothing is asked of the console",
       all(c == 409 and d.get("error") == "busy" and d.get("task") == "kstuff" and d.get("console") == "ps5-1"
           and "kstuff is still being sent to PS5 2 (14.42)" in str(d.get("message") or "") and not a for c, d, a in held),
       held)
    done = rest_at("promoting", 2, fid="ps5")
    ok("T4: ...and the first PS5, whose delivery is behind it, is not held by it",
       done[0] == 200 and done[2] == [(IP["ps5"], "/api/rest/prepare")], done)


# ===================================================================================================================== #
# T5, T6 - a press, and a cancel during its delivery                                                                     #
# ===================================================================================================================== #
def press_srv(bridge2=None):
    """The house with test_pl_deliver's stand-in consoles: two PS5s that run the shop's 4.0.0 routes, and the PS4."""
    srv = make_srv(cfg_of())
    cons = dict((c["id"], c) for c in srv.fleet.consoles)
    srv.fleet.bridges = {"ps5": (bridge2 or D.FakeBridge2)(cons["ps5"], "PS5"), "ps4": D.FakeBridge(cons["ps4"], "PS4"),
                         "ps5-1": D.FakeBridge2(cons["ps5-1"], "PS5")}
    for b in srv.fleet.bridges.values():
        b.srv = srv
    return srv


def press(srv, it, tag, src, docs, more, peer="127.0.0.1", says=None, mode="update", before=None, stubs=()):
    """One press through the real route and the real worker, its deliveries through the real deliver route (as
    test_pl_deliver.pressed, for this house and any requesting address): (answer, code, row, status, says). `before`
    (srv, body) runs as each delivery is handed to that route; `stubs` are (object, name, value) for the press alone."""
    says = says or D.Ps5Says(apply={"restart": "started", "rid": 3})
    D.stub(P, "console_state", lambda ip, timeout=6.0, **kw: (P.parse_console_doc(json.loads(json.dumps(docs[ip])))
                                                              if ip in docs else None))
    D.stub(P, "console_json", says)
    D.stub(P, "console_record", lambda *a, **k: True)
    D.stub(P, "live_catalog", D.catalogue([it]))
    D.stub(P, "local_path", lambda cfg, i: src)
    D.stub(P, "known_versions", lambda root=None: dict(D.KNOWN_K))
    D.stub(P.time, "sleep", lambda s: None)
    D.stub(P, "upstream_lanes", lambda i, force=False, token="", max_age=0: (
        {"tag": tag, "assets": [{"name": os.path.basename(src), "size": 5, "digest": ""}], "url": ""}, []))
    D.stub(P, "pick_asset", lambda rel, i: rel["assets"][0])
    D.stub(S._DetachedHandler, "_pl_proves_here", lambda self, i, rel, a: True)
    D.stub(S._DetachedHandler, "_pl_reregister", lambda self: None)

    def deliver(p, action, body, timeout=900):
        if before is not None:
            before(srv, body)
        return D._doc(S._DetachedHandler(srv)._payloads_deliver(body))
    D.stub(P, "ask_peer", deliver)
    for obj, name, value in stubs:
        D.stub(obj, name, value)
    try:
        h = S._DetachedHandler(srv)
        h.client_address = (peer, 0)
        r = getattr(h, "_payloads_" + mode)(dict({"id": it["id"], "platform": it["platform"], "async": 1, "deliver": 1,
                                                  "confirm": 1, "from": "updates" if mode == "update" else ""}, **more))
        d, code = (r if isinstance(r, tuple) else (r, 200))
        row = st = None
        if d.get("job_id"):
            srv.queue._run_fetch(srv.queue.tasks[d["job_id"]])
            row = json.loads(json.dumps(next(x for x in srv.queue.snapshot() if x["id"] == d["job_id"]), default=str))
            st = json.loads(json.dumps(S.download_status(srv, d["job_id"]), default=str))
        return d, code, row, st, says
    finally:
        D.unstub()


def _smp():
    sel = D._elf("shadowmountplus-n.elf", b"\x15" * 900)
    return dict(D.SMP, sha256=P.sha256(sel)), sel


def _held_by(*fids):
    """Each console's /api/payloads document: ShadowMountPlus held (running) on every one named."""
    return dict((IP[f], dict(D.ps5_runs("shadowmountplus", "ec" * 32), console=CID[f])) for f in fids)


def t5_press():
    smp, sel = _smp()
    docs = _held_by("ps5", "ps5-1")
    srv = press_srv()
    d, code, row, st, _s = press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5-1"})
    w5, w51 = srv.fleet.bridges["ps5"].writes, srv.fleet.bridges["ps5-1"].writes
    ok("T5: an Update pressed for PS5 2 goes to PS5 2 alone, though the other PS5 has it too",
       tids(d) == ["ps5-1"] and w51 and not w5 and (st or {}).get("result", {}).get("outcome") in ("delivered", "running"),
       (d, len(w5), len(w51), (st or {}).get("result")))
    ok("T5: ...and its answer names it - {id, name, firmware}", d.get("targets") == [{"id": "ps5-1", "name": "PS5 2", "fw": "14.42"}],
       d.get("targets"))
    srv = press_srv()
    d, code, row, st, _s = press(srv, smp, "1.7beta7", sel, docs, {"console": "all"})
    ok("T5: a press for every console reaches both PS5s, in their order here",
       tids(d) == ["ps5", "ps5-1"] and srv.fleet.bridges["ps5"].writes and srv.fleet.bridges["ps5-1"].writes, d)
    srv = press_srv()
    d, code, row, st, _s = press(srv, smp, "1.7beta7", sel, docs, {"console": "all"}, peer=IP["ps5-1"])
    ok("T5: ...pressed on PS5 2's own page it starts there", tids(d) == ["ps5-1", "ps5"], d)
    srv = press_srv()
    d, code, row, st, _s = press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5", "also": [CID["ps5-1"]]})
    ok("T5: a press that adds the other PS5 (`also`, by its own id) reaches it after the one named",
       tids(d) == ["ps5", "ps5-1"], d)
    srv = press_srv()
    d, code, row, st, _s = press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5-9"})
    ok("T5: a press for a console that is not set up here is refused 404 console_not_set_up, and nothing is queued",
       code == 404 and d.get("error") == "console_not_set_up" and not d.get("job_id") and not srv.queue.order
       and not srv.fleet.bridges["ps5"].writes and not srv.fleet.bridges["ps5-1"].writes, (code, d))
    srv = press_srv()
    d, code, row, st, _s = press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5-9"}, peer=IP["ps5-1"])
    ok("T5: ...from a console's own page a name it gives itself is that console", tids(d) == ["ps5-1"], d)


def t6_cancel():
    smp, sel = _smp()
    docs = _held_by("ps5", "ps5-1")
    cut = {}

    class Cuts(D.FakeBridge2):
        """The first PS5: the person presses x on the row while its copy is being written."""
        def fs_write(self, path, data, timeout=0, size=None):
            D.FakeBridge2.fs_write(self, path, data, timeout, size)
            job = next((t["id"] for t in self.srv.queue.tasks.values() if t.get("lane") == "fetch"), "")
            out, old = io.StringIO(), sys.stdout
            sys.stdout = out
            try:
                cut["ok"] = self.srv.queue.cancel(job, who="198.51.100.7")
            finally:
                sys.stdout = old
            cut["job"], cut["log"] = job, out.getvalue()
            return True
    srv = press_srv(bridge2=Cuts)
    d, code, row, st, says = press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5", "also": ["ps5-1"]})
    steps = [(s.get("console"), s.get("k"), s.get("state"), s.get("why")) for s in ((row or {}).get("phb") or {}).get("steps") or []
             if s.get("k") == "deliver"]
    applied = [p for p, _post in says.calls if p.startswith(("/api/payloads/apply", "/api/payloads/run-once",
                                                            "/api/payloads/load", "/api/payloads/restart"))]
    ok("T6: a delivery stopped during its copy is never put in place - nothing is applied, restarted or started",
       cut.get("ok") is True and srv.fleet.bridges["ps5"].writes and not applied, (cut, applied, steps))
    ok("T6: ...its step says it stopped, and the other PS5 of the press is not sent anything",
       ("ps5", "deliver", "skipped", "canceled") in steps and ("ps5-1", "deliver", "skipped", "canceled") in steps
       and not srv.fleet.bridges["ps5-1"].writes and ((row or {}).get("phb") or {}).get("outcome") == "skipped",
       (steps, (row or {}).get("state"), ((row or {}).get("phb") or {}).get("outcome")))
    ok("T6: pms.log says who stopped it and what each console got",
       ("[queue] %s " % cut.get("job")) in cut.get("log", "")
       and "canceled from 198.51.100.7 - PS5 (13.60): stops before its next step; PS5 2 (14.42): not sent" in cut.get("log", ""),
       cut.get("log"))


# ===================================================================================================================== #
# T7 - the covers each console keeps, and the tracker's loop                                                             #
# ===================================================================================================================== #
class _VTime(object):
    """A `time` module whose clock is moved by hand (monotonic and time alike); sleep moves it."""
    def __init__(self, t0=5000.0, stop_after=None):
        self.t, self.stop_after, self.sleeps = t0, stop_after, []
        for k in ("strftime", "localtime", "gmtime", "perf_counter", "struct_time", "mktime", "timezone"):
            if hasattr(time, k):
                setattr(self, k, getattr(time, k))

    def monotonic(self):
        return self.t

    def time(self):
        return self.t

    def sleep(self, s):
        self.sleeps.append(s)
        if self.stop_after is not None and len(self.sleeps) > self.stop_after:
            raise _Stop()
        self.t += float(s)


class _Stop(BaseException):
    """Ends a loop that runs for ever (not an Exception: the loop's own `except Exception` lets it through)."""


class _Cov(object):
    """A console for the covers pass: its shop port open or not, each write taking `secs` and answering `wrote`."""
    def __init__(self, vt, fid, up=True, secs=30.0, wrote=False, n=10):
        self.vt, self.c, self.ip, self.name = vt, entry(fid), IP[fid], NAME[fid]
        self._up, self.secs, self.wrote, self.n, self.writes = up, secs, wrote, n, []
        self.base = 10000 if fid == "ps5" else 20000

    def up(self):
        return self._up

    def fs_list(self, path, timeout=20):
        return []

    def installed_titles(self, force=False):
        return ["PPSA%05d" % (self.base + i) for i in range(self.n)]

    def platform_id(self):
        return "ps5"

    def fs_mkdir(self, path, timeout=15):
        return True

    def fs_write(self, path, data, timeout=900, size=None):
        self.writes.append(path)
        self.vt.t += self.secs
        return self.wrote


def t7_covers_and_tracker():
    jpeg = b"\xff\xd8\xff\xe0" + b"\x00" * 200

    def thumb(url, timeout=None, **k):
        u = str(getattr(url, "full_url", url))
        if "/thumb/" not in u:
            raise OSError("stand-in: no network")
        return _Resp(jpeg, "image/jpeg")

    def run(cov, test_mode=False):
        vt = _VTime()
        srv = make_srv(cfg_of(("ps5", "ps5-1")))
        srv.fleet.bridges = dict((f, _Cov(vt, f, **kw)) for f, kw in cov.items())
        stub(S, "PMS_TEST_MODE", test_mode)
        stub(S, "time", vt)
        stub(S.urllib.request, "urlopen", thumb)
        try:
            t0 = vt.t
            n = S.seed_console_thumbs(srv, srv.cfg)
            return n, vt.t - t0, dict((f, len(b.writes)) for f, b in srv.fleet.bridges.items())
        finally:
            unstub()
    n, secs, writes = run({"ps5": {"up": False}, "ps5-1": {"up": False}})
    ok("T7: two consoles that are off cost nothing - not one write is tried", n == 0 and writes == {"ps5": 0, "ps5-1": 0} and secs == 0,
       (n, secs, writes))
    n, secs, writes = run({"ps5": {"secs": 30.0, "wrote": False}, "ps5-1": {"secs": 30.0, "wrote": False}})
    ok("T7: two consoles whose writes time out cost one failed write each, and the pass ends within its bound",
       n == 0 and writes == {"ps5": 1, "ps5-1": 1} and secs <= S.THUMB_PASS_S, (n, secs, writes))
    n, secs, writes = run({"ps5": {"secs": 10.0, "wrote": True, "n": 20}})
    ok("T7: a pass ends at its bound (about THUMB_PASS_S) however much is left to write", n == 6 and secs == 60.0, (n, secs, writes))
    n, secs, writes = run({"ps5": {"secs": 30.0, "wrote": False}, "ps5-1": {"secs": 1.0, "wrote": True, "n": 5}})
    ok("T7: ...and a console that fails a write leaves the pass to the next one, which gets its covers",
       n == 5 and writes == {"ps5": 1, "ps5-1": 5}, (n, secs, writes))
    n, secs, writes = run({"ps5": {"secs": 1.0, "wrote": True}}, test_mode=True)
    ok("T7: in test mode no cover is written to a console (C0.2)", n == 0 and writes == {"ps5": 0}, (n, writes))

    # THE TRACKER'S OWN LOOP, run here pass by pass on a clock moved by hand
    def tracker(passes, quiet_for):
        vt = _VTime(t0=100000.0, stop_after=passes)          # (sleep 40 first, then one 45 s sleep after each pass)
        srv = make_srv(cfg_of(("ps5", "ps4", "ps5-1")))
        log = {"scans": [], "covers": 0}

        def track(cfg, fleet, log=None, scan=True, peers=None, live=None):     # (4.0.4 fix: peers, live)
            LOG["scans"].append((vt.t, bool(scan)))
            return []
        LOG = log
        stub(S, "time", vt)
        stub(S, "_console_not_here", lambda c, timeout=1.2: quiet_for(c, vt.t))
        stub(S, "track_consoles", track)
        stub(S, "seed_console_thumbs", lambda *a, **k: log.__setitem__("covers", log["covers"] + 1) or 0)
        stub(S, "threading", types.SimpleNamespace(Thread=lambda target=None, daemon=None, name=None, **k: types.SimpleNamespace(
            start=lambda: _run_to_stop(target)), Lock=threading.Lock, RLock=threading.RLock, Event=threading.Event))
        try:
            S.start_console_tracker(srv)
        finally:
            unstub()
        return log
    log = tracker(3, lambda c, now: False)
    ok("T7: one pass of the console tracker never runs the covers pass", len(log["scans"]) == 3 and log["covers"] == 0, log)
    log = tracker(130, lambda c, now: c.get("id") == "ps4")
    at = [t for t, scan in log["scans"] if scan]
    gaps = [int(b - a) for a, b in zip(at, at[1:])]
    ok("T7: a console that stays quiet is looked for after 3, 6, 12, then every 30 minutes",
       len(at) >= 6 and gaps[:5] == [180, 360, 720, 1800, 1800], (at[:7], gaps[:7]))
    # A MOVE TO THE ADDRESS IT ALREADY HAS (the jailbroken-PS4 lane found the PS4 where it is)
    cfg = cfg_of(("ps5", "ps4"))
    stub(S, "console_probe", lambda ip, timeout=1.5: dict(health_doc("ps5")) if ip == IP["ps5"] else None)
    stub(S, "discover_ps5", lambda cfg, *a, **k: [{"ip": IP["ps4"], "confirmed": False, "loader": True, "platform": "ps4"}])
    try:
        said = S.track_consoles(cfg, None, scan=True)
    finally:
        unstub()
    ok("T7: a PS4 found at the address it already has is no move - nothing is said or changed",
       not [m for m in said or [] if "moved" in m] and [c["ip"] for c in cfg["consoles"]] == [IP["ps5"], IP["ps4"]], said)


def _run_to_stop(target):
    try:
        target()
    except _Stop:
        pass


# ===================================================================================================================== #
# T8, T9 - a card per console, and a hand edit never loses a console                                                     #
# ===================================================================================================================== #
def t8_cards():
    rig()
    net(up={"ps5": True, "ps5-1": True, "ps4": True},
        health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1"), "ps4": health_doc("ps4")})
    srv = make_srv(cfg_of())
    d, code = post(srv, "/api/config", {"consoles_patch": [{"id": "ps5-1", "ip": "198.51.100.103"}]})
    by = dict((c["id"], c) for c in srv.cfg.get("consoles") or [])
    ok("T8: PS5 2's card moves PS5 2 alone - the first PS5, its id and firmware stay as they are",
       code == 200 and d.get("patched") == ["ps5-1"] and by["ps5-1"]["ip"] == "198.51.100.103"
       and "console_id" not in by["ps5-1"] and by["ps5"]["ip"] == IP["ps5"] and by["ps5"].get("console_id") == CID["ps5"]
       and by["ps5"].get("fw") == "13.60" and srv.cfg.get("ps5_ip") == IP["ps5"]
       and srv.fleet.bridge("ps5-1").ip == "198.51.100.103", (code, d, by))
    before = json.dumps(srv.cfg.get("consoles"), sort_keys=True)
    d, code = post(srv, "/api/config", {"ps5_ip": "198.51.100.103"})
    ok("T8: the old PS5 box pointed at PS5 2's address is refused 409 already_set_up - nothing changes",
       code == 409 and d.get("error") == "already_set_up" and d.get("name") == "PS5 2"
       and json.dumps(srv.cfg.get("consoles"), sort_keys=True) == before and srv.cfg.get("ps5_ip") == IP["ps5"], (code, d))
    d, code = post(srv, "/api/config", {"consoles_patch": [{"id": "ps5", "ip": "198.51.100.103"}]})
    ok("T8: ...and so is a card given the address another card has", code == 409 and d.get("error") == "already_set_up"
       and json.dumps(srv.cfg.get("consoles"), sort_keys=True) == before, (code, d))
    d, code = post(srv, "/api/config", {"consoles_patch": [{"id": "ps5-7", "name": "Den"}]})
    ok("T8: a card for a console that is not set up here is refused 404 console_not_set_up",
       code == 404 and d.get("error") == "console_not_set_up" and json.dumps(srv.cfg.get("consoles"), sort_keys=True) == before,
       (code, d))
    d, code = post(srv, "/api/config", {"consoles_patch": [{"add": True, "platform": "ps5", "ip": "198.51.100.110", "name": "Den"}]})
    new = [c for c in srv.cfg.get("consoles") or [] if c.get("ip") == "198.51.100.110"]
    ok("T8: another PS5 is added by hand with an id of its own, set up by the person",
       code == 200 and d.get("added") == {"id": "ps5-2", "name": "Den"} and len(new) == 1 and new[0].get("added_by") == "person"
       and new[0].get("id") == "ps5-2" and "ps5-2" in srv.fleet.ids(), (code, d, new))
    d, code = post(srv, "/api/config", {"consoles_patch": [{"id": "ps5-2", "forget": True}]})
    ok("T8: ...and forgotten by its card", code == 200 and "ps5-2" not in [c.get("id") for c in srv.cfg.get("consoles") or []],
       (code, d))
    d, code = post(srv, "/api/config", {"consoles_patch": [{"id": "ps5-1", "ip": "not an address"}]})
    ok("T8: an address that is not one is refused 400 bad_address", code == 400 and d.get("error") == "bad_address", (code, d))


def t9_hand_edit():
    # the person sets the first PS5's address (an old page, a config file by hand) to where PS5 2's console is now - the
    # tracker's entry for that console still has its old address; the first PS5's console answers where it always did
    cfg = cfg_of(("ps5", "ps4", "ps5-1"))
    cfg["consoles"][2]["ip"] = "198.51.100.150"
    cfg["ps5_ip"] = IP["ps5-1"]
    S.reconcile_consoles(cfg)
    stub(S, "console_probe", lambda ip, timeout=1.5: ({IP["ps5"]: health_doc("ps5"), IP["ps5-1"]: health_doc("ps5-1"),
                                                      IP["ps4"]: health_doc("ps4")}.get(ip)))
    try:
        said = S.track_consoles(cfg, None, scan=False)
    finally:
        unstub()
    ids = sorted((c.get("console_id"), c.get("ip")) for c in cfg["consoles"])
    ok("T9: after a hand edit onto PS5 2's console, the console the entry had keeps an entry - nothing that answers is removed",
       ids == sorted([(CID["ps5"], IP["ps5"]), (CID["ps4"], IP["ps4"]), (CID["ps5-1"], IP["ps5-1"])]), (ids, said))
    ent = dict((c.get("id"), c) for c in cfg["consoles"])
    ok("T9: ...the person's entry is the console at the address they gave, the tracker's keeps the one it had - with its firmware",
       (ent.get("ps5") or {}).get("console_id") == CID["ps5-1"] and (ent.get("ps5-1") or {}).get("console_id") == CID["ps5"]
       and (ent.get("ps5-1") or {}).get("fw") == "13.60" and any("keeps the one" in m for m in said or []), (ent, said))


# ===================================================================================================================== #
# T10 - the storage bar                                                                                                  #
# ===================================================================================================================== #
DEVS5 = [{"id": "internal", "label": "Internal SSD", "free": 120 * 10**9, "total": 800 * 10**9, "detected": True}]
DEVS51 = [{"id": "internal", "label": "Internal SSD", "free": 50 * 10**9, "total": 800 * 10**9, "detected": True},
          {"id": "usb0", "label": "USB0", "free": 100 * 10**9, "total": 2000 * 10**9, "detected": True}]


def t10_storage():
    rig()
    stub(S, "_library_counts", lambda s: {"total": 0, "bytes": 0})
    stub(S, "_library_capacity", lambda s: {})
    # (a drive shows when it holds something: a game on each console's internal drive, and one on PS5 2's USB drive)
    apps = {IP["ps5"]: [{"platform": "PS4", "location": "0", "size": 10**9, "title_id": "CUSA00001"}],
            IP["ps5-1"]: [{"platform": "PS4", "location": "0", "size": 10**9, "title_id": "CUSA00002"},
                          {"platform": "PS5", "backup_path": "/mnt/usb0/homebrew/g.ffpfsc", "size": 10**9, "title_id": "PPSA00003"}]}
    stub(S.Ps5Bridge, "console_apps", lambda self, force=False: list(apps.get(self.ip) or []))
    srv = make_srv(cfg_of(("ps5", "ps5-1")))
    net(up={"ps5": True, "ps5-1": True}, health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1")},
        devices={"ps5": DEVS5, "ps5-1": DEVS51})
    h = S._DetachedHandler(srv)
    first = h._storage_looks(srv, "ps5")
    ok("T10: both PS5s answer - both their drives", first.get("ps5") == (DEVS5, False) and first.get("ps5-1") == (DEVS51, False), first)
    memo = srv.__dict__.get("_storage_good") or {}
    for k in list(memo):
        memo[k] = (memo[k][0] - 30.0, memo[k][1])                    # (half a minute later: PS5 2 is asked again)
    net(up={"ps5": True, "ps5-1": True}, health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1")},
        devices={"ps5": DEVS5})                                     # (PS5 2 misses this one look)
    second = h._storage_looks(srv, "ps5")
    ok("T10: one failed look keeps PS5 2's drives, marked stale", second.get("ps5-1") == (DEVS51, True), second)
    d, code = get(srv, "/api/storage?console=ps5")
    p2 = [t for t in d.get("drives") or [] if t.get("console_id") == "ps5-1"]
    ok("T10: ...and the bar shows them so - PS5 2's tiles carry stale: true, the first PS5's do not",
       p2 and all(t.get("stale") is True for t in p2)
       and all(not t.get("stale") for t in d.get("drives") or [] if t.get("console_id") == "ps5"), d.get("drives"))
    for k in list(memo):
        memo[k] = (memo[k][0] - 61.0, memo[k][1])
    third = h._storage_looks(srv, "ps5")
    ok("T10: ...for a minute at most: after that a console that does not answer shows no drives", third.get("ps5-1") == (None, False),
       third)
    net(up={"ps5": True, "ps5-1": True}, health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1")},
        devices={"ps5": DEVS5, "ps5-1": DEVS51})
    fourth = h._storage_looks(srv, "ps5")                           # (PS5 2 is not the bar's console: a memo could answer)
    ok("T10: a failure is never remembered as one - the next answer is used at once", fourth.get("ps5-1") == (DEVS51, False), fourth)


# ===================================================================================================================== #
# T11 - liveness                                                                                                         #
# ===================================================================================================================== #
def t11_liveness():
    rig()
    srv = make_srv(cfg_of(("ps5", "ps5-1")))
    fl, ip, ip0 = srv.fleet, IP["ps5-1"], IP["ps5"]
    fl.live_note(ip, True, health_doc("ps5-1"))                     # t=1000: PS5 2 answers
    fl.live_note(ip0, True, health_doc("ps5"))                      # ...and so does the first PS5
    CLOCK[0] += 1.0
    fl.live_note(ip, False)                                         # t=1001: one missed look
    ok("T11: one failed look right after an answer keeps the console online", fl.live("ps5-1") is True, fl.live_rec("ps5-1"))
    CLOCK[0] += 1.0
    fl.live_note(ip, False)                                         # t=1002: another, a second later
    ok("T11: two failures closer than LIVE_FAIL_GAP_S count as one", (fl.live_rec("ps5-1") or {}).get("fails") == 1,
       fl.live_rec("ps5-1"))
    CLOCK[0] += 18.0
    fl.live_note(ip0, False)                                        # t=1020: the first PS5 misses its first look
    ok("T11: one failure after the answer went stale is \"checking\" (None), not off", fl.live("ps5") is None, fl.live_rec("ps5"))
    fl.live_note(ip, False)                                         # t=1020: PS5 2's second failure, 19 s after its first
    ok("T11: two failures LIVE_FAIL_GAP_S apart, with no answer for LIVE_FRESH_S, are off", fl.live("ps5-1") is False,
       fl.live_rec("ps5-1"))
    fl.live_note(ip, True, health_doc("ps5-1"))
    ok("T11: an answer is online at once", fl.live("ps5-1") is True, fl.live_rec("ps5-1"))
    # ...and /api/consoles reads the same records: an answering console's one missed look is no "offline" there
    net(up={"ps5": True, "ps5-1": True}, health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1")})
    CLOCK[0] += 30.0
    rows = dict((r["id"], r) for r in fl.status())
    net(up={"ps5": True, "ps5-1": False}, health={"ps5": health_doc("ps5")})
    CLOCK[0] += S.LIVE_TICK_S + 2.5
    rows2 = dict((r["id"], r) for r in fl.status())
    ok("T11: /api/consoles - PS5 2 that answered and then missed one look still reads online, with its firmware and when",
       rows["ps5-1"]["online"] is True and rows2["ps5-1"]["online"] is True and rows2["ps5-1"].get("fw") == "14.42"
       and rows2["ps5-1"].get("seen_s") == int(S.LIVE_TICK_S + 2.5), (rows["ps5-1"], rows2["ps5-1"]))


# ===================================================================================================================== #
# T12 - an install's console                                                                                             #
# ===================================================================================================================== #
def t12_install():
    rig()
    net(up={"ps5": True, "ps5-1": True, "ps4": True},
        health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1"), "ps4": health_doc("ps4")})
    srv = make_srv(cfg_of())
    body = {"install_key": "Games/PS5/G.pkg", "title_id": "PPSA01234", "kind": "base", "name": "G", "dry_run": True}

    def inst(peer="127.0.0.1", **kw):
        h = S._DetachedHandler(srv)
        h.client_address = (peer, 0)
        r = h._install(dict(body, **kw))
        return r if isinstance(r, tuple) else (r, 200)
    d, code = inst(console=CID["ps5-1"])
    ok("T12: an install named by a console's own id goes to that console", code == 200 and d.get("consoles") == ["ps5-1"], (code, d))
    d, code = inst(console=CID["ps5-1"], console_id=CID["ps5"])
    ok("T12: an install whose console_id names another machine is refused 404 - not my console",
       code == 404 and d.get("error") == "console_not_set_up" and d.get("error_code") == "not-my-console", (code, d))
    d, code = inst(console="ps5-9")
    ok("T12: an install named for a console that is not set up, two PS5s awake, is refused 409 name_the_console",
       code == 409 and d.get("error") == "name_the_console" and (d.get("args") or {}).get("console") == "PS5", (code, d))
    d, code = inst(console="")
    ok("T12: an install that names no console, two PS5s awake, is refused 409 name_the_console",
       code == 409 and d.get("error") == "name_the_console", (code, d))
    d, code = inst(console="", peer=IP["ps5-1"])
    ok("T12: ...pressed on PS5 2's own page it is PS5 2's", code == 200 and d.get("consoles") == ["ps5-1"], (code, d))
    net(up={"ps5": True, "ps5-1": False, "ps4": True}, health={"ps5": health_doc("ps5"), "ps4": health_doc("ps4")})
    CLOCK[0] += 60.0
    d, code = inst(console="")
    ok("T12: ...and with only one of the two PS5s awake it is that one - a console whose look just failed is not one that could "
       "install now", code == 200 and d.get("consoles") == ["ps5"] and srv.fleet.live("ps5-1") is None, (code, d))


# ===================================================================================================================== #
# T13 - covers from every console                                                                                        #
# ===================================================================================================================== #
def t13_covers_from_every_console():
    icons, thumbs = os.path.join(WORK, "icons"), os.path.join(WORK, "thumbs")
    for d_ in (icons, thumbs):
        shutil.rmtree(d_, ignore_errors=True)
        os.makedirs(d_)
    stub(S, "ICON_DIR", icons)
    stub(S, "THUMB_DIR", thumbs)
    png = os.path.join(WORK, "cover.png")
    from PIL import Image
    Image.new("RGB", (96, 96), (40, 90, 160)).save(png, "PNG")
    asked = []

    class Art(object):
        def __init__(self, fid, has, up=True):
            self.c, self.ip, self.name, self.has, self._up = entry(fid), IP[fid], NAME[fid], has, up

        def up(self):
            return self._up

        def console_icon(self, tid, fresh=False):
            asked.append(self.c["id"])
            if tid not in self.has:
                return None
            dest = os.path.join(S.ICON_DIR, tid + ".png")
            shutil.copyfile(png, dest)
            return dest
    srv = make_srv(cfg_of(("ps5", "ps4", "ps5-1")))
    srv.fleet.bridges = {"ps5": Art("ps5", set()), "ps4": Art("ps4", set(), up=False), "ps5-1": Art("ps5-1", {"PPSA77777"})}
    h = S._DetachedHandler(srv)
    out = h._thumb_for("PPSA77777")
    ok("T13: a game only PS5 2 has gets its cover from PS5 2", bool(out) and os.path.isfile(out) and asked == ["ps5", "ps5-1"],
       (out, asked))
    ok("T13: ...and a console that is off is not asked", "ps4" not in asked, asked)


# ===================================================================================================================== #
# T14 - one console of each kind reads as 4.0.2                                                                          #
# ===================================================================================================================== #
def t14_one_console():
    rig()
    net(up={"ps5": True}, health={"ps5": health_doc("ps5")})
    srv = make_srv(cfg_of(("ps5",)))

    def H(path="/x", peer="127.0.0.1"):
        return types.SimpleNamespace(path=path, client_address=(peer, 0))
    got = [fid_of(S._bridge_for(srv, H(p), b)) for p, b in (("/x?console=ps5-9", None), ("/x", {"console": "all"}),
                                                              ("/x", None), ("/x?console=all", None))]
    got.append(fid_of(S._bridge_for(srv, H("/x", IP["ps5"]))))
    ok("T14: one PS5 - every name, \"all\" and none mean that PS5, as in 4.0.2", got == ["ps5"] * 5, got)
    doc, code = get(srv, "/api/health")
    cl = [dict((k, c.get(k)) for k in ("id", "name", "ip", "platform", "online")) for c in doc.get("console_list") or []]
    ok("T14: one PS5 - /api/health's shipped keys read as 4.0.2's",
       cl == [{"id": "ps5", "name": "PS5", "ip": IP["ps5"], "platform": "ps5", "online": True}]
       and doc.get("ps5_online") is True and doc.get("connected") is True and doc.get("consoles") == 1
       and doc.get("ps5_ip") == IP["ps5"] and doc.get("viewer_platform") == "", (cl, doc.get("ps5_online")))
    rows = [dict((k, r.get(k)) for k in ("id", "online", "fw", "fw_fresh")) for r in srv.fleet.status()]
    ok("T14: one PS5 - /api/consoles reads as 4.0.2's", rows == [{"id": "ps5", "online": True, "fw": "13.60", "fw_fresh": True}], rows)
    d, code = get(srv, "/api/rest/prepare")
    ok("T14: one PS5 - rest-prepare with no console named goes to it, as in 4.0.2",
       code == 200 and [a for a in NET.asked if a[1].startswith("/api/rest")] == [(IP["ps5"], "/api/rest/prepare")], (code, d))
    body = {"install_key": "Games/PS5/G.pkg", "title_id": "PPSA01234", "kind": "base", "name": "G", "dry_run": True}
    seen = []
    for con in ("", "ps5-9", "all", "ps5", CID["ps5"]):
        r = S._DetachedHandler(srv)._install(dict(body, console=con))
        d, code = r if isinstance(r, tuple) else (r, 200)
        seen.append((con, code, d.get("consoles")))
    ok("T14: one PS5 - an install with any console (none, unknown, all, its id) goes to it, as in 4.0.2",
       all(c == 200 and t == ["ps5"] for _n, c, t in seen), seen)
    # A PS5 AND A PS4: nothing can be mixed up, so nothing is asked - 4.0.2's answers, the first entry included
    srv = make_srv(cfg_of(("ps5", "ps4")))
    seen = []
    for up4, tid in ((True, "PPSA01234"), (True, "CUSA01234"), (False, "CUSA01234")):
        net(up={"ps5": True, "ps4": up4}, health=dict([("ps5", health_doc("ps5"))] + ([("ps4", health_doc("ps4"))] if up4 else [])))
        CLOCK[0] += 60.0
        for con in ("", "ps5-9"):
            r = S._DetachedHandler(srv)._install(dict(body, title_id=tid, console=con))
            d, code = r if isinstance(r, tuple) else (r, 200)
            seen.append((up4, tid, con, code, d.get("consoles")))
    ok("T14: a PS5 and a PS4 - an install that names none goes where 4.0.2 sent it",
       [(c, t) for _u, _t, _n, c, t in seen] == [(200, ["ps5"])] * 6, seen)
    # ...AND WHAT CONTRACT 1.4 CHANGES THERE ON PURPOSE: "all" and a name this PC does not have are no console for a route
    # about one console (4.0.2 took the first entry - the PS5, for a PS4 game's move as well); the reads that say which
    # console they describe keep 4.0.2's fall-through
    net(up={"ps5": True, "ps4": True}, health={"ps5": health_doc("ps5"), "ps4": health_doc("ps4")})
    stub(S, "_library_counts", lambda s: {"total": 0, "bytes": 0})
    stub(S, "_library_capacity", lambda s: {})
    seen = []
    for path in ("/api/console/apps?console=all", "/api/engine/state?console=ps5-0", "/api/move/status?console=all"):
        d, code = get(srv, path)
        seen.append((path, code, d.get("error")))
    d, code = get(srv, "/api/storage?console=all")
    ok("T14: a PS5 and a PS4 - \"all\" and a stale id on a route about one console are refused 404 console_not_set_up, "
       "and the storage bar, a read, still answers about the first console",
       [(c, e) for _p, c, e in seen] == [(404, "console_not_set_up")] * 3 and code == 200, (seen, code))


# ===================================================================================================================== #
# T6 (more) - a stop at each step of a delivery, what each console keeps, and what pms.log says                          #
# ===================================================================================================================== #
def _stop(srv):
    """The person's X on the download row, from another machine (Queue.cancel, as /api/queue/<id>/cancel calls it)."""
    job = next((t["id"] for t in srv.queue.tasks.values() if t.get("lane") == "fetch"), "")
    return srv.queue.cancel(job, who="198.51.100.7")


def _steps_of(row, k=None):
    return [(s.get("console"), s.get("k"), s.get("state"), s.get("why"), s.get("say"))
            for s in ((row or {}).get("phb") or {}).get("steps") or [] if k is None or s.get("k") == k]


def t6_cancel_more():
    smp, sel = _smp()
    docs = _held_by("ps5", "ps5-1")
    real_dec, real_deploy = P.restart_decision, P.deploy_payload

    # (a) STOPPED BETWEEN TWO DELIVERIES, the moment the next one is handed over: nothing is read, decided or sent
    srv, seen = press_srv(), []

    def at_hand(srv_, body):
        if body.get("console") == "ps5" and "stopped" not in seen:
            seen.append("stopped")
            _stop(srv_)

    def dec(*a, **k):
        seen.append("decided")
        return real_dec(*a, **k)
    (d, code, row, st, says), out = captured(lambda: press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5"}, before=at_hand,
                                                           stubs=[(P, "restart_decision", dec)]))
    ok("T6: a delivery stopped as it is handed over reads, decides and sends nothing - and says so, in pms.log too",
       seen == ["stopped"] and not srv.fleet.bridges["ps5"].writes
       and ("ps5", "deliver", "skipped", "canceled", "phb_stop_not_sent") in _steps_of(row)
       and "[payloads] ShadowMountPlus -> PS5 (13.60): stopped before anything was sent" in out,
       (seen, _steps_of(row), out[-900:]))

    # (b) STOPPED JUST BEFORE ITS WRITE: not even the console's own folder is written
    srv, armed = press_srv(), []

    def deploy(*a, **k):
        if armed:
            _stop(srv)
        return real_deploy(*a, **k)
    d, code, row, st, says = press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5"},
                                   before=lambda s_, b_: armed.append(1), stubs=[(P, "deploy_payload", deploy)])
    applied = [p for p, _post in says.calls if p.startswith("/api/payloads/apply")]
    ok("T6: a delivery stopped just before its write writes nothing - not even the console's own folder - and applies nothing",
       not srv.fleet.bridges["ps5"].writes and not applied
       and ("ps5", "deliver", "skipped", "canceled", "phb_stop_not_sent") in _steps_of(row), (_steps_of(row), applied))

    # (c) THE CONSOLE HAS THIS COPY ALREADY, ITS RESTART PENDING: stopped, the restart is not asked for
    fsha = P.sha256(sel)
    docs_c = {IP["ps5"]: dict(D.ps5_runs("shadowmountplus", fsha), console=CID["ps5"])}
    srv, armed = press_srv(), []

    def dec_c(*a, **k):
        if armed:
            _stop(srv)
        return real_dec(*a, **k)
    d, code, row, st, says = press(srv, smp, "1.7beta7", sel, docs_c, {"console": "ps5"}, before=lambda s_, b_: armed.append(1),
                                   stubs=[(P, "restart_decision", dec_c)])
    asked = [p for p, _post in says.calls if p.startswith("/api/payloads/apply") and "restart=1" in p]
    ok("T6: stopped while the console has the new copy with its restart pending, the restart is not asked for - the copy "
       "waits for its next start",
       not asked and ("ps5", "restart", "skipped", "canceled", "phb_stop_no_restart") in _steps_of(row), (_steps_of(row), says.calls))

    # (d) AN INSTALLER'S UPDATE STOPPED WHILE ITS COPY IS PUT IN PLACE: it is not run once - its tile runs it
    inst_src = D._elf("pms-test-installer.elf", b"\x16" * 700)
    inst = dict(D.SMP, id="pms-test-installer", file="pms-test-installer.elf", asset="pms-test-installer",
                title="Test Installer", on_update="run-once", game_guard=False, port=0, repo="someone/pms-test-installer",
                sha256=P.sha256(inst_src), version="1.0", size=os.path.getsize(inst_src), same_size=False,
                path="Payloads/PS5/Test Installer/pms-test-installer.elf")
    docs_d = {IP["ps5"]: dict(D.ps5_runs("pms-test-installer", "ec" * 32, live=False), console=CID["ps5"])}
    srv = press_srv()

    class StopAtApply(D.Ps5Says):
        def __call__(self, ip, path, post=False, timeout=8):
            if path.startswith("/api/payloads/apply"):
                _stop(srv)
            return D.Ps5Says.__call__(self, ip, path, post, timeout)
    d, code, row, st, says = press(srv, inst, "1.1", inst_src, docs_d, {"console": "ps5"}, says=StopAtApply(once={"ok": True, "ran": True}))
    ran_once = [p for p, _post in says.calls if p.startswith("/api/payloads/run-once")]
    ok("T6: an installer's update stopped while its copy is put in place is not run once - its tile runs it",
       not ran_once and ("ps5", "run", "skipped", "canceled", "phb_stop_not_run") in _steps_of(row), (_steps_of(row), says.calls))

    # (d2) AN OLDER CONSOLE, WHERE THIS PC RESTARTS A RUNNING PAYLOAD ITSELF: stopped during the copy, it is not restarted
    class CutsOld(D.FakeBridge2):
        def fs_write(self, path, data, timeout=0, size=None):
            D.FakeBridge2.fs_write(self, path, data, timeout, size)
            _stop(self.srv)
            return True
    docs_old = {IP["ps5"]: dict(D.ps5_runs("shadowmountplus", "ec" * 32), console=CID["ps5"], api=1)}
    srv = press_srv(bridge2=CutsOld)
    d, code, row, st, says = press(srv, smp, "1.7beta7", sel, docs_old, {"console": "ps5"})
    ok("T6: on an older console, where this PC restarts a running payload itself, a stop during the copy leaves it running as it was",
       srv.fleet.bridges["ps5"].writes and not srv.fleet.bridges["ps5"].restarts
       and ("ps5", "restart", "skipped", "canceled", "phb_stop_no_restart") in _steps_of(row),
       (_steps_of(row), srv.fleet.bridges["ps5"].restarts, len(srv.fleet.bridges["ps5"].writes)))

    # (e) STOPPED ONCE THE PAYLOAD IS IN PLACE: nothing more is written beside it
    srv, extras = press_srv(), []
    real_pdp = S.Handler._pl_deliver_payload

    def pdp(self, *a, **k):
        r = real_pdp(self, *a, **k)
        _stop(srv)
        return r
    d, code, row, st, says = press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5"},
                                   stubs=[(S.Handler, "_pl_deliver_payload", pdp),
                                          (S.Handler, "_pl_deliver_extras", lambda self, *a, **k: extras.append(a))])
    ok("T6: stopped once the payload is in place, nothing more is written beside it - and its step says so",
       not extras and ("ps5", "helpers", "skipped", "canceled", "phb_stop_no_helpers") in _steps_of(row), (_steps_of(row), extras))

    # (f) WHAT A STOP ENDS: only what was not delivered. The first PS5's delivery answered (it failed, and is tried again
    # by itself); the stop comes during PS5 2's copy - PS5 2's owe ends, the first one's stays
    class FailsOnFirst(D.Ps5Says):
        def __call__(self, ip, path, post=False, timeout=8):
            if ip == IP["ps5"] and path.startswith("/api/payloads/apply"):
                self.calls.append((path, post))
                return 200, {"ok": False, "error": "stage_failed", "detail": "The console could not put it where it starts from."}
            return D.Ps5Says.__call__(self, ip, path, post, timeout)

    class CutsSecond(D.FakeBridge2):
        def fs_write(self, path, data, timeout=0, size=None):
            D.FakeBridge2.fs_write(self, path, data, timeout, size)
            _stop(self.srv)
            return True
    srv = press_srv()
    srv.fleet.bridges["ps5-1"] = CutsSecond(dict((c["id"], c) for c in srv.fleet.consoles)["ps5-1"], "PS5")
    srv.fleet.bridges["ps5-1"].srv = srv
    S.pl_owed(srv).clear()
    (d, code, row, st, says), out = captured(lambda: press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5", "also": ["ps5-1"]},
                                                           says=FailsOnFirst(apply={"restart": "started", "rid": 3})))
    owed = sorted(str(e.get("fid")) for e in S.pl_owed(srv).values())
    ok("T6: a stop ends only what had not been delivered - the PS5 whose delivery had answered keeps what it is still owed, "
       "the other's owe ends",
       owed == ["ps5"] and "PS5 (13.60): failed; PS5 2 (14.42): stops before its next step" in out
       and "ShadowMountPlus -> PS5 2 (14.42): nothing is owed any more - canceled" in out, (owed, out[-1500:]))

    # (g) WHAT pms.log SAYS: each delivery as it starts, and a row taken off the list by whom
    srv = press_srv()
    (d, code, row, st, says), out = captured(lambda: press(srv, smp, "1.7beta7", sel, docs, {"console": "ps5-1"}))
    ok("T6: each delivery says in pms.log where it goes as it starts - by name and firmware",
       "[payloads] ShadowMountPlus -> PS5 2 (14.42): delivering" in out, out[-900:])
    job = d.get("job_id")
    gone, out2 = captured(lambda: srv.queue.dismiss(job, who="198.51.100.7"))
    ok("T6: a row taken off the list says who took it off", gone is True
       and ("[queue] %s ShadowMountPlus taken off the list from 198.51.100.7" % job) in out2, (gone, out2))


# ===================================================================================================================== #
# T11 (more) - the shared tick looks once per tick, and a missed connect of a console that just answered is tried again  #
# ===================================================================================================================== #
def t11_tick_and_gate():
    rig()
    srv = make_srv(cfg_of(("ps5", "ps5-1")))
    fl = srv.fleet
    looks, base, lock = {}, [0.0], threading.Lock()

    class Look(object):
        def __init__(self, fid, takes):
            self.c, self.ip, self.takes = entry(fid), IP[fid], takes

        def engine_available(self):
            with lock:                                                 # (the answer comes `takes` after the tick asked)
                looks[self.c["id"]] = looks.get(self.c["id"], 0) + 1
                CLOCK[0] = base[0] + self.takes
                fl.live_note(self.ip, True, health_doc(self.c["id"]))
            return True
    fl.bridges = {"ps5": Look("ps5", 0.05), "ps5-1": Look("ps5-1", 0.4)}
    start = CLOCK[0]
    for k in range(12):
        CLOCK[0] = base[0] = start + k * S.LIVE_TICK_S
        fl.live_tick()
    ok("T11: the shared tick looks at each console once per tick (about every LIVE_TICK_S), never every other one",
       looks == {"ps5": 12, "ps5-1": 12}, looks)
    unstub()

    # ONE MISSED CONNECT OF A CONSOLE THAT ANSWERED A MOMENT AGO IS TRIED ONCE MORE (up), before "down" is cached
    class Sock(object):
        script, seen = [], []

        def __init__(self, *a, **k):
            self.t = None

        def settimeout(self, t):
            self.t = t

        def connect_ex(self, addr):
            Sock.seen.append(self.t)
            return Sock.script.pop(0) if Sock.script else 111

        def close(self):
            pass
    stub(S, "socket", types.SimpleNamespace(socket=Sock))
    stub(S, "_live_now", lambda: CLOCK[0])
    srv = make_srv(cfg_of(("ps5", "ps5-1")))
    b = srv.fleet.bridge("ps5-1")
    srv.fleet.live_note(b.ip, True, health_doc("ps5-1"))
    Sock.script[:], Sock.seen[:] = [111, 0], []
    up1, tries1 = b.up(fresh=True), list(Sock.seen)
    ok("T11: a console that answered within LIVE_FRESH_S and misses one connect is tried once more, a little longer, before "
       "it is called down", up1 is True and len(tries1) == 2 and tries1[1] >= 1.5, (up1, tries1))
    b0 = srv.fleet.bridge("ps5")                                       # (it has not answered at all)
    Sock.script[:], Sock.seen[:] = [111, 0], []
    up0, tries0 = b0.up(fresh=True), list(Sock.seen)
    ok("T11: ...and one that has not answered lately pays one connect, as before", up0 is False and len(tries0) == 1, (up0, tries0))


# ===================================================================================================================== #
# T12 (more), T13 (more)                                                                                                 #
# ===================================================================================================================== #
def t12_install_words():
    rig()
    net(up={"ps5": True, "ps5-1": True, "ps4": True},
        health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1"), "ps4": health_doc("ps4")})
    srv = make_srv(cfg_of())
    h = S._DetachedHandler(srv)
    r = h._install({"install_key": "Games/PS4/G.pkg", "title_id": "CUSA01234", "kind": "base", "name": "G", "dry_run": True,
                    "console": ""})
    d, code = r if isinstance(r, tuple) else (r, 200)
    ok("T12: a PS4 game that names no console, beside a PS4 and two PS5s, is refused 409 \"more than one console\" - any of "
       "the three could take it", code == 409 and d.get("say") == "msg_err_name_a_console", (code, d))


def t13_icons():
    icons, thumbs = os.path.join(WORK, "icons2"), os.path.join(WORK, "thumbs2")
    for d_ in (icons, thumbs):
        shutil.rmtree(d_, ignore_errors=True)
        os.makedirs(d_)
    stub(S, "ICON_DIR", icons)
    stub(S, "THUMB_DIR", thumbs)
    png = os.path.join(WORK, "cover2.png")
    from PIL import Image
    Image.new("RGB", (96, 96), (160, 90, 40)).save(png, "PNG")
    asked = []

    class Art(object):
        """A console: its shop port (`up`), anything at all that answers (`reach`), the covers it has."""
        def __init__(self, fid, has, up=True, reach=None):
            self.c, self.ip, self.name, self.has, self._up = entry(fid), IP[fid], NAME[fid], has, up
            self._reach = up if reach is None else reach

        def up(self, budget=0.6, fresh=False):
            return self._up

        def _reachable_fast(self, budget=0.35):
            return self._reach

        def console_icon(self, tid, fresh=False):
            asked.append(self.c["id"])
            if tid not in self.has:
                return None
            dest = os.path.join(S.ICON_DIR, tid + ".png")
            shutil.copyfile(png, dest)
            return dest
    srv = make_srv(cfg_of(("ps5", "ps4", "ps5-1")))
    # (PS5 2's shop is not loaded - its FTP still answers, and has the art)
    srv.fleet.bridges = {"ps5": Art("ps5", set()), "ps4": Art("ps4", set(), up=False),
                         "ps5-1": Art("ps5-1", {"PPSA77771", "PPSA77772"}, up=False, reach=True)}
    out = S._DetachedHandler(srv)._thumb_for("PPSA77771")
    ok("T13: a console whose shop is not loaded is still asked for a cover - its FTP has it - and the console that is off is not",
       bool(out) and os.path.isfile(out) and asked == ["ps5", "ps5-1"], (out, asked))
    del asked[:]
    h, served = S._DetachedHandler(srv), []
    h._art_response = lambda path, data, ctype: served.append(path)
    h._plain = lambda text, code=200: served.append(code)
    h._serve_icon("PPSA77772.png")
    ok("T13: the full-size icon route asks the same consoles - every one anything of which answers, none that is off",
       served == [os.path.join(icons, "PPSA77772.png")] and asked == ["ps5", "ps5-1"], (served, asked))


# ===================================================================================================================== #
# T15 - the Updates folder with two PS5s (test_updates_folder's House: its folders, its consoles, its projects)          #
# ===================================================================================================================== #
def t15_drops():
    import test_updates_folder as U
    try:
        _t15(U)
    finally:
        D.CFG["consoles"][:] = [c for c in D.CFG["consoles"] if c["id"] != "ps5-2"]
        shutil.rmtree(U.WORK, ignore_errors=True)


def _t15(U):
    old, new = U.kstuff("1.04"), U.kstuff("1.06")

    def notes(h, con):
        return [(n.get("name"), n.get("why"), (n.get("args") or {}).get("console")) for n in h.updates(con)["drops"]]

    # ---- two 13.60 PS5s hold v1.04; v1.06 is put into the Updates folder; Update is pressed on the first one's list
    h = U.House()
    h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (U.sha(old), "v1.04")
    U._two_ps5(h, fw2="13.60")
    try:
        h.drop({"kstuff.elf": new})
        h.press("kstuff-ng", con="ps5")
        r2 = h.row("kstuff-ng", "ps5-2")
        ok("T15: a drop pressed on one PS5's list stays in the Updates folder for the other PS5, which still has an older copy - "
           "its own list offers it",
           h.slots[("ps5", "kstuff")][1] == "v1.06" and h.slots[("ps5-2", "kstuff")][1] == "v1.04" and h.left() == ["kstuff.elf"]
           and r2.get("local") == {"name": "kstuff.elf"} and r2.get("newer") is True and r2.get("tag") == "v1.06",
           (h.slots, h.left(), dict((k, r2.get(k)) for k in ("have", "tag", "newer", "local"))))
        n1 = notes(h, "ps5")
        ok("T15: ...and the first PS5's list says why it stays, naming the other PS5", ("kstuff.elf", "phb_drop_stays", "PS5 Pro") in n1, n1)
        # (the first PS5's facts a moment late - it still says v1.04 - when the other one's press ends)
        h.slots[("ps5", "kstuff")] = (U.sha(old), "v1.04")
        h.press("kstuff-ng", con="ps5-2")
        ok("T15: ...and once the other PS5 has it too the folder is empty - a console a press brought it to counts as having it, "
           "whatever its facts say a moment later", h.slots[("ps5-2", "kstuff")][1] == "v1.06" and h.left() == [], (h.slots, h.left()))
    finally:
        D.CFG["consoles"][:] = [c for c in D.CFG["consoles"] if c["id"] != "ps5-2"]

    # ---- the same press while the other PS5 is off: nothing says that one needs the file, and the folder is empty, as in 4.0.2
    h = U.House()
    h.slots[("ps5", "kstuff")] = h.slots[("ps5-2", "kstuff")] = (U.sha(old), "v1.04")
    U._two_ps5(h, fw2="13.60")
    try:
        h.on["ps5-2"] = False
        h.drop({"kstuff.elf": new})
        h.press("kstuff-ng", con="ps5")
        ok("T15: pressed for one PS5 while the other is off, the drop leaves the folder once that press is over",
           h.slots[("ps5", "kstuff")][1] == "v1.06" and h.left() == [], (h.slots, h.left()))
    finally:
        D.CFG["consoles"][:] = [c for c in D.CFG["consoles"] if c["id"] != "ps5-2"]

    # ---- the same version as the release the project offers: said so, never "the newer one is used instead"
    h = U.House()
    h.slots[("ps5", "kstuff")] = (U.sha(old), "v1.04")
    h.git[U.KNG["repo"]] = U.rel_of("v1.06", ("kstuff.elf", U.elf("Welcome To Kstuff NG 1.06", "the project's own build")))
    h.drop({"kstuff.elf": new})
    n = notes(h, "ps5")
    ok("T15: a drop of the version the project offers already is said to be offered - not \"the newer one is used instead\"",
       [x[1] for x in n] == ["phb_drop_offered"], n)

    # ---- a file the catalogue knows only by its marker, offered by no entry: named by that entry
    cur = json.loads(json.dumps(S.Handler._pl_add_curated()))
    cur.setdefault("payloads", {})["pms-test-identity"] = {"title": "Test Identity Only", "platform": "PS5",
                                                           "marker": "PMS TEST IDENTITY ONLY 4.0.3"}
    _SAVED.append((S.Handler, "_pl_add_curated", S.Handler.__dict__["_pl_add_curated"]))     # (the staticmethod itself)
    S.Handler._pl_add_curated = staticmethod(lambda: cur)
    h = U.House()
    h.drop({"PS5/identity-only.elf": U.elf("PMS TEST IDENTITY ONLY 4.0.3")})
    got = [(d_.get("name"), d_.get("why"), (d_.get("args") or {}).get("name")) for d_ in h.updates("ps5")["drops"]]
    ok("T15: a dropped file the catalogue knows by an entry that offers nothing is named by that entry - never \"nothing this "
       "app knows\"", got == [("identity-only.elf", "phb_drop_not_offered", "Test Identity Only")], got)


# ===================================================================================================================== #
# T16 - an update row says which other consoles the release also fits (`also`)                                           #
# ===================================================================================================================== #
def _smp_doc(fid, rv, fw):
    sha = ("ec" if fid == "ps5" else "ed") * 32
    d = D.ps5_runs("shadowmountplus", sha, ran=sha)                    # (the copy that runs is the slot's: nothing pending)
    for e in d["state"].get("ran") or []:
        e["rv"] = rv
    for k in ("have", "pm"):
        for e in d["state"][k]:
            e["rv"], e["vf"] = rv, ("release" if rv else "")
    d.update(console=CID[fid], fw=fw)
    return d


def _also_rows(rv51="1.7beta6-fix2", fw51="14.42", up51=True, extra=None, fleet=("ps5", "ps4", "ps5-1")):
    # (what a console said in /api/health is kept by address for the life of the process - _pl_cst folds it in: the
    # firmware an earlier check's PS5 2 said is not this one's)
    with S._HEALTH_FW_LOCK:
        S._HEALTH_FW.clear()
    smp, sel = _smp()
    smp.update(extra or {})
    docs = {IP["ps5"]: _smp_doc("ps5", "1.7beta6-fix2", "13.60")}
    if "ps5-1" in fleet:
        docs[IP["ps5-1"]] = _smp_doc("ps5-1", rv51, fw51)
    srv = make_srv(cfg_of(fleet))
    cons = dict((c["id"], c) for c in srv.fleet.consoles)
    srv.fleet.bridges = dict((f, (D.FakeBridge if f == "ps4" else D.FakeBridge2)(cons[f], "PS4" if f == "ps4" else "PS5"))
                             for f in fleet)
    for b in srv.fleet.bridges.values():
        b.srv = srv
    if not up51 and "ps5-1" in srv.fleet.bridges:
        srv.fleet.bridges["ps5-1"].up = lambda: False
    rel = {"tag": "1.7beta7", "lane": "github", "url": "u", "published": "x",
           "assets": [{"name": "shadowmountplus.elf", "size": 5, "digest": ""}]}
    D.stub(P, "console_state", lambda ip, timeout=6.0, **kw: (P.parse_console_doc(json.loads(json.dumps(docs[ip])))
                                                              if ip in docs else None))
    D.stub(P, "console_record", lambda *a, **k: False)
    D.stub(P, "remember_version", lambda *a, **k: True)
    D.stub(P, "live_catalog", D.catalogue([smp]))
    D.stub(P, "sweep_upstreams", lambda its, **kw: [json.loads(json.dumps(rel)) for _ in its])
    D.stub(P, "gh_token", lambda cfg: "")
    D.stub(P, "local_path", lambda cfg, i: sel)
    try:
        d = D._doc(S._DetachedHandler(srv)._payloads_updates({"console": ["ps5"]}))
    finally:
        D.unstub()
    return next((r for r in d.get("items") or [] if r.get("id") == "shadowmountplus"), {})


def t16_also_rows():
    r = _also_rows()
    ok("T16: an update row of the first PS5's list names PS5 2, whose older copy the release also fits - {id, name, firmware}",
       r.get("newer") is True and r.get("also") == [{"id": "ps5-1", "name": "PS5 2", "fw": "14.42"}], r)
    r = _also_rows(rv51="1.7beta7")
    ok("T16: ...not a PS5 that holds the release already", r.get("newer") is True and "also" not in r, r.get("also"))
    r = _also_rows(fw51="")
    ok("T16: ...nor one that has not said its firmware", r.get("newer") is True and "also" not in r, r.get("also"))
    r = _also_rows(up51=False)
    ok("T16: ...nor one that does not answer now", r.get("newer") is True and "also" not in r, r.get("also"))
    r = _also_rows(extra={"fw_range": "1.00-13.60"})
    ok("T16: ...nor one the build does not fit by its firmware (made for 13.60 and below, PS5 2 is on 14.42)",
       r.get("newer") is True and "also" not in r, r.get("also"))
    r = _also_rows(fleet=("ps5", "ps4"))
    ok("T14: one PS5 - no update row carries `also`, as in 4.0.2", r.get("newer") is True and "also" not in r, r)


# ===================================================================================================================== #
# T17 - clearing a title that is on a console twice, from a PC (the relay of /api/game/dedupe)                           #
# ===================================================================================================================== #
def t17_dedupe():
    rig()
    net(up={"ps5": True, "ps5-1": True, "ps4": True},
        health={"ps5": health_doc("ps5"), "ps5-1": health_doc("ps5-1"), "ps4": health_doc("ps4")},
        other={"/api/game/dedupe": {"ok": True, "removed": 1, "kept": "/mnt/ext0/homebrew/G.ffpfsc"}})
    srv = make_srv(cfg_of())
    scans = []
    srv.library.scan = lambda *a, **k: scans.append(1)
    d, code = get(srv, "/api/game/dedupe?console=ps5-9&tid=PPSA01234")
    ok("T17: clearing a duplicate on a console that is not set up here is refused 404 console_not_set_up - nothing is asked",
       code == 404 and d.get("error") == "console_not_set_up" and not [a for a in NET.asked if "dedupe" in a[1]], (code, d, NET.asked))
    d, code = get(srv, "/api/game/dedupe?console=ps5-1&tid=PPSA01234", headers={"Origin": "https://evil.example"})
    ok("T17: ...and another site's page is refused - it removes copies", code == 403 and d.get("error") == "forbidden_origin"
       and not [a for a in NET.asked if "dedupe" in a[1]], (code, d))
    d, code = get(srv, "/api/game/dedupe?console=ps5-1&tid=PPSA01234&keep=/mnt/ext0/homebrew/G.ffpfsc")
    ok("T17: the console named is asked - its title and the copy to keep - and its answer is the reply; the library is read again",
       code == 200 and d.get("removed") == 1 and scans
       and [a for a in NET.asked if "dedupe" in a[1]] == [(IP["ps5-1"], "/api/game/dedupe?tid=PPSA01234&keep=%2Fmnt%2Fext0%2Fhomebrew%2FG.ffpfsc")],
       (code, d, NET.asked, scans))


# ===================================================================================================================== #
TESTS = (t1_t2_health, t3_bridge_for, t4_rest_and_autostart, t5_press, t6_cancel, t6_cancel_more, t7_covers_and_tracker, t8_cards,
         t9_hand_edit, t10_storage, t11_liveness, t11_tick_and_gate, t12_install, t12_install_words, t13_covers_from_every_console,
         t13_icons, t14_one_console, t16_also_rows, t17_dedupe, t15_drops)
_WANT = {"t1_t2_health": ("T1", "T2"), "t3_bridge_for": ("T3",), "t4_rest_and_autostart": ("T4",), "t5_press": ("T5",),
         "t6_cancel": ("T6",), "t6_cancel_more": ("T6",), "t7_covers_and_tracker": ("T7",), "t8_cards": ("T8",),
         "t9_hand_edit": ("T9",), "t10_storage": ("T10",), "t11_liveness": ("T11",), "t11_tick_and_gate": ("T11",),
         "t12_install": ("T12",), "t12_install_words": ("T12",), "t13_covers_from_every_console": ("T13",), "t13_icons": ("T13",),
         "t14_one_console": ("T14",), "t16_also_rows": ("T16", "T14"), "t17_dedupe": ("T17",), "t15_drops": ("T15",)}


def run():
    only = [a for a in sys.argv[1:] if re.match(r"^T\d+$", a)]
    for fn in TESTS:
        if only and not set(only) & set(_WANT[fn.__name__]):
            continue
        ran(fn)
    ok("no connect left loopback, none reached port 8710, no datagram left this PC and no program was started",
       not VIOLATIONS, VIOLATIONS[:6])
    names = [n for n, _g in RESULTS]
    if len(set(names)) != len(names):
        ok("check names are unique", False, sorted(set(x for x in names if names.count(x) > 1)))
    bad = [n for n, good in RESULTS if not good]
    shutil.rmtree(WORK, ignore_errors=True)
    print("test_two_consoles_pc: %s (%d checks)" % ("FAIL" if bad else "OK", len(RESULTS)))
    return 1 if bad else 0


def perturb():
    with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
        heads = [ln[len("# PERTURBED: "):].rstrip("\n").split(" -> ", 1) for ln in f if ln.startswith("# PERTURBED: ")]
    bad = [] if [h[0] for h in heads] == [p[0] for p in PERTURB] else ["the PERTURBED lines are not the table's"]
    from concurrent.futures import ThreadPoolExecutor

    def one(i):
        env = dict(os.environ, PMS_TWO_PERTURB=str(i), PYTHONIOENCODING="utf-8", PMS_TEST_MODE="1")
        env.pop("PMS_CONFIG", None)
        env.pop("PMS_LIVE", None)
        want = re.match(r"^\((T\d+)\)", PERTURB[i][0])
        r = subprocess.run([sys.executable, "-B", os.path.abspath(__file__)] + ([want.group(1)] if want else []),
                           capture_output=True, timeout=900, env=env)
        return (r.stdout + r.stderr).decode("utf-8", "replace").replace("\r", "")
    with ThreadPoolExecutor(4) as ex:
        for i, out in enumerate(ex.map(one, range(len(PERTURB)))):
            red = all(("  FAIL: " + n.strip()) in out for n in heads[i][1].split(" ;; ")) if i < len(heads) else False
            print("[%s] %s" % ("red " if red else "MISS", PERTURB[i][0]))
            if not red:
                bad.append("%s: %s" % (PERTURB[i][0], "\n".join([ln for ln in out.split("\n")
                                                                  if "FAIL" in ln or "Error" in ln or "MISS" in ln][-6:])
                                       or out[-600:]))
    for b in bad:
        print("FAIL %s" % b)
    print("test_two_consoles_pc --perturb: %s (%d)" % ("FAIL" if bad else "OK", len(PERTURB)))
    return 1 if bad else 0


if __name__ == "__main__":
    if os.environ.get("PMS_LIVE"):
        raise SystemExit("test_two_consoles_pc asks no console - PMS_LIVE is not for it")
    try:
        sys.exit(perturb() if PERTURBING else run())
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
