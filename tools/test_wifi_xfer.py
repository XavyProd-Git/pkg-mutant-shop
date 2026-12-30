# -*- coding: utf-8 -*-
"""Transfers over a link that drops - the PC's half (4.0.4, Wi-Fi).

A laptop on Wi-Fi loses its link for a few seconds when its adapter re-associates, for twenty or thirty when a 5 GHz
channel changes or a roam has to sign in again, and it may come back with another address. Every transfer of the PC
was written for a cable: one break ended it - or said something false about it ("load it again", "rejected", 0%).

  handoff  a hand-over that never left this PC (`not_sent`: the look in front of the call said no, or the request
           could not be written) is no hand-over and no "load it again": the queue looks once more, hands it over
           again once when the console answers, else holds the row as not reachable (nothing installed) - and older
           presses of the package go on waiting. One whose answer was lost is held as one that never reported back.
           "Could not ask whether the installer is busy" is not "it is free". The "did it stop answering" look is
           a fresh one, past the cached verdict.
  push     fs_write to a console that takes the mark: a send the link broke off goes again after 1, 2, 4, 8 s - a big
           one from where the console's part ends (resume=1, the offset from a marked check, never past what was
           sent), a small one whole; the count starts over while the part grows; a newer send of the file that took
           over, or a refusal, ends it; a link that stays down is FsDropped - no FTP while the port answers, and the
           row never says "rejected". An older console is sent exactly as before. A missed look at the start is
           asked again before FTP; a broken mkdir does not mark the file API dead while the console answers.
  pull     the console pulling a backup: a missed look keeps the bar and the stall clock (never "0% (0 B)"); five
           silent minutes end the row as lost touch at the percent it had; a download the link ended is asked for
           again from the address this PC has now, after 10/20/40/60 s, the new job pinned - never after a cancel,
           a refusal, the drive or a file that is gone; "a download is already running" for this very file is
           followed, for another ends the row; the cancel is asked past the cached verdict, three times, and the row
           says whether the console heard it. A fetch that never left is asked again after a look, one whose answer
           was lost is looked for on the console first; a missed mkdir is asked again after a look. A job that ended
           before the file's first answer, with no request at this PC, is asked for once more (one gap), then said as
           a closed road - judged on the address and the time of the ask it answered, at the percent the bar had.
  install  both install transfer loops keep their last answer when a look misses.
  copy     a copy from another PC that drops goes on from the bytes that are here, the count starting over while the
           part grows; an answer for another file starts it again from the first byte; a PC that never answered, an
           HTTP status and this PC's own disk are not asked again.
  mirror   a row that mirrors another PC's job says it lost touch after five silent minutes, not after one.
  github   netlane.download, once bytes came: a drop, a stall or a lookup that fails is asked again after a wait (a
           cancel ends the wait) for a minute of tries that bring nothing - a try brings something only when the file
           ends further than it has been (a server that ignores Range ends), and a part longer than the file starts
           again with a minute of its own; a kept part is carried on although the host was just found unreachable;
           fetch_file keeps the part when the lookup failed, and counts only a part under its own key as an earlier
           press's.
  page     phbJobWatch gives a server that does not answer five minutes, not twenty misses, then says it lost touch.
  keys     a row a dropped link ended (the pull that kept dropping or lost touch, the push, the mirror, the console-local
           lane) carries its sentence's key (`err_said`), and the page has each key with the PC's English - the Queue
           says it in the reader's language (phbErrSaid). So does a row at work that waits to pick a dropped link up again
           (`run_said`: the Queue says "Reconnecting", its sentence the tip) and a cancel the console did not hear; a pull
           that lost touch ends with its own reason (transfer_lost: "Lost touch", its key still held).

No console, no network, no port 8710 contacted: the console, the other PC and the internet are stand-ins inside this
process, the clock is a stand-in that a sleep moves, and every address is made up (10.250.x.x). Needs node for `page`.

    python tools/test_wifi_xfer.py
    python tools/test_wifi_xfer.py --perturb     each perturbation below must turn every check it names red
    python tools/test_wifi_xfer.py --perturb --pick <words>   only the perturbations whose label holds those words
    python tools/test_wifi_xfer.py --texts       only: does every perturbation's text match exactly once
"""
import importlib.util
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-wifi-xfer-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
for _k in ("PMS_SYSTEM_DRIVE", "PMS_ALLOW_MIGRATION", "PMS_PAYLOAD_SRC", "PMS_RENAME_START_S"):
    os.environ.pop(_k, None)
sys.path.insert(0, COMPANION)
sys.path.insert(0, HERE)
for _st in (sys.stdout, sys.stderr):                 # a sentence in a detail may hold any character
    try:
        _st.reconfigure(errors="backslashreplace")
    except Exception:                                 # noqa: BLE001
        pass
_REAL_TIME = time

USE = {}                                             # --use name=path: a module taken from that file
WEB = os.path.join(ROOT, "web", "index.html")
_a = sys.argv[1:]
for _i, _v in enumerate(_a):
    if _v == "--use" and _i + 1 < len(_a):
        _n, _p = _a[_i + 1].split("=", 1)
        USE[_n] = _p
    if _v == "--web" and _i + 1 < len(_a):
        WEB = _a[_i + 1]
ONLY = set()
if "--only" in _a:
    ONLY = set(_a[_a.index("--only") + 1].split(","))

# (perturbation, which file, the text in it, what it becomes, the checks of which at least one must turn red)
PERTURB = [
    # ---- handoff
    ("a hand-over the gate never sent read as one whose answer was lost", "server",
     "        except (ConsoleDown, urllib.error.URLError) as e:\n            # NOTHING LEFT THIS PC (4.0.4, Wi-Fi). The look",
     "        except (KeyboardInterrupt,) as e:\n            # NOTHING LEFT THIS PC (4.0.4, Wi-Fi). The look",
     ["handoff: a hand-over that met the cached"]),
    ("a lane-wait look that missed read as \"not busy\"", "server",
     "            return None\n\n    def _not_sent(", "            return {}\n\n    def _not_sent(",
     ["handoff: a lane-wait look that missed is asked again"]),
    ("a hand-over that never left kept as handed over", "server",
     "or no.get(\"lane_busy\") or no.get(\"not_sent\")))", "or no.get(\"lane_busy\")))",
     ["handoff: _handed_over - nothing left this PC"]),
    ("the queue does not look again at a hand-over that never left", "server",
     "            if not ok and isinstance(res, dict) and res.get(\"not_sent\"):", "            if False:",
     ["handoff: _run - nothing left this PC, the console answers again", "handoff: _run - nothing left this PC, "
      "the console does not answer"]),
    ("a hand-over that never left is handed over again without end", "server",
     "                if not resent and self._looks_back(t, bridge):", "                if self._looks_back(t, bridge):",
     ["handoff: _run - nothing left this PC twice"]),
    ("the \"stopped answering\" look reads the cached verdict", "server",
     "                if not self._answers_now(bridge):", "                if not bridge.engine_available():",
     ["handoff: _run - a refusal after a stall is no dead console"]),
    ("an HTTP status from spawn-status read as \"could not ask\"", "server",
     "        except ShopHTTPError:\n            return {}                                # (it answered",
     "        except KeyboardInterrupt:\n            return {}                                # (it answered",
     ["handoff: a spawn-status that answers with an HTTP status"]),
    ("the lane wait's looks that could not ask not timed", "server",
     "                if time.monotonic() - missed >= self.SPAWN_ASK_S:", "                if False:",
     ["handoff: a lane-wait look that hangs"]),
    ("the console-local lane takes a hand-over that never left for one whose answer was lost", "server",
     "            except (ConsoleDown, urllib.error.URLError) as e:\n                # NOTHING LEFT THIS PC (4.0.4, Wi-Fi): the "
     "look in front of the call missed",
     "            except (KeyboardInterrupt,) as e:\n                # NOTHING LEFT THIS PC (4.0.4, Wi-Fi): the "
     "look in front of the call missed",
     ["handoff: the console-local lane - nothing left this PC: one fresh look",
      "handoff: the console-local lane - a hand-over that never left"]),
    ("the console-local lane says \"load it again\" after a lost answer", "server",
     "                said = pl_say(\"q_err_local_lost\", console=bridge.kind_label())\n"
     "                self._set(t, state=\"error\", detail=str(e)[:300], msg=said[\"msg\"], err_said=said)",
     "                self._set(t, state=\"error\", detail=str(e)[:300],\n"
     "                          msg=\"PKG MUTANT SHOP on the %s did not answer - load it again\" % bridge.kind_label())",
     ["handoff: the console-local lane - an answer that was lost"]),
    # ---- a failed row's key (err_said): the Queue says these in the reader's language
    ("a lost-touch mirror row without its key", "server",
     "                    said = pl_say(\"q_err_lost_pc\", pc=who)\n"
     "                    self._set(t, state=\"error\", msg=said[\"msg\"], err_said=said)\n",
     "                    said = pl_say(\"q_err_lost_pc\", pc=who)\n"
     "                    self._set(t, state=\"error\", msg=said[\"msg\"])\n",
     ["mirror: ...in words that carry their key"]),
    ("a pull that kept dropping ends without its key", "server",
     "fail_reason=\"transfer_stalled\", msg=said[\"msg\"], err_said=said)\n                return None",
     "fail_reason=\"transfer_stalled\", msg=said[\"msg\"])\n                return None",
     ["pull: ...and that end carries its key too"]),
    # ---- a row at work whose link dropped (run_said), a cancel the console did not hear, lost touch's own reason
    ("the wait before a pull is asked again carries no key", "server",
     "            self._set(t, state=\"transferring\", pct=pct, msg=said[\"msg\"], run_said=said)",
     "            self._set(t, state=\"transferring\", pct=pct, msg=said[\"msg\"])",
     ["pull: ...the waits of a dropped link carry their key"]),
    ("the reconnecting row carries no key", "server",
     "size=human_size(last_done))\n                        self._set(t, msg=said[\"msg\"], run_said=said)",
     "size=human_size(last_done))\n                        self._set(t, msg=said[\"msg\"])",
     ["pull: ...the waits of a dropped link carry their key"]),
    ("the wait for a console after a lost answer carries no key", "server",
     "console=bridge.kind_label())\n            self._set(t, msg=said[\"msg\"], run_said=said)",
     "console=bridge.kind_label())\n            self._set(t, msg=said[\"msg\"])",
     ["pull: ...that wait carries its key too"]),
    ("the copy from another PC waits with no key", "server",
     "s=wait)\n                self._set(t, msg=said[\"msg\"], run_said=said)",
     "s=wait)\n                self._set(t, msg=said[\"msg\"])",
     ["copy: ...the wait of a dropped link carries its key"]),
    ("a cancel the console did not hear carries no key", "server",
     "                            self._set(t, state=\"canceled\", msg=said[\"msg\"], err_said=said)",
     "                            self._set(t, state=\"canceled\", msg=said[\"msg\"])",
     ["pull: ...a cancel the console did not hear says so with its key"]),
    ("lost touch is a stalled pull again", "server",
     "fail_reason=\"transfer_lost\", msg=said[\"msg\"],", "fail_reason=\"transfer_stalled\", msg=said[\"msg\"],",
     ["pull: ...with its own reason"]),
    ("lost touch lets its key go", "server",
     "\"console_stalled_download\", \"transfer_lost\")", "\"console_stalled_download\")",
     ["pull: ...with its own reason"]),
    ("the page's English of a row key drifts from the PC's", "web",
     "    q_err_lost_pc:\"Lost touch with {pc} - it may still be sending this to the console. Press Retry to look again.\",",
     "    q_err_lost_pc:\"Lost touch with {pc}. Press Retry.\",",
     ["keys: every failed transfer row's key"]),
    # ---- push
    ("a big send carries no resume=1", "server",
     "                    url += \"&resume=1\" + (\"&offset=%d\" % at if at else \"\")", "                    url += \"\"",
     ["push: a big file the link broke off"]),
    ("no new try for a send the link broke off", "server",
     "        if http is not False and redo:", "        if False:",
     ["push: a big file the link broke off", "push: a small file the link broke off"]),
    ("a new try without a wait", "server",
     "                self._fs_wait(self.FS_REDO_WAITS[drops - 1], data)", "                pass",
     ["push: a link that stays down", "push: an X pressed while it waits"]),
    ("the console's part taken although it is longer than what was sent", "server",
     "            return \"at\", (have if 0 < have <= guess else 0)", "            return \"at\", (have if 0 < have else 0)",
     ["push: a part longer than what was sent"]),
    ("a newer send of the file that took over is waited for", "server",
     "        if err == \"busy\" and not j.get(\"superseded\"):", "        if err == \"busy\":",
     ["push: a newer send of the file took over"]),
    ("FTP after the tries while the port answers", "server",
     "        if not self.up(fresh=True) and self.ftp_ok(timeout=1.2):", "        if True:",
     ["push: a link that stays down"]),
    ("a missed look at the start goes to FTP", "server",
     "        if http is False and redo and self.up(fresh=True):", "        if False:",
     ["push: a missed look at the start"]),
    ("a broken mkdir marks the file API dead while the console answers", "server",
     "                if not self._answered_lately():\n                    self._fs_ok, self._fs_ok_at = False, time.time()",
     "                self._fs_ok, self._fs_ok_at = False, time.time()",
     ["push: a broken mkdir"]),
    ("a dropped push said as \"did not arrive\" again", "server",
     "                if isinstance(ok, FsDropped):\n                    raise _PushDropped(remote_path, ok)\n", "",
     ["push: the row of a push"]),
    ("a part far below what was sent carried on", "server",
     "            if measured and have > 0 and guess - have > self.FS_RESUME_SLACK:", "            if False:",
     ["push: a part far below what this PC had sent"]),
    ("an answer that asks for the file again taken as a refusal", "server",
     "                broke = self._fs_send_broke(e.code, j)\n", "                broke = \"\"\n",
     ["push: a first send whose header did not arrive whole", "push: a short write in the connection's words"]),
    ("a try nothing of which was written carried on from the console's part", "server",
     "                if same:\n                    break                            # (from where this try began",
     "                if False:\n                    break                            # (from where this try began",
     ["push: a first send whose header did not arrive whole"]),
    ("a short write in the drive's words sent again", "server",
     "        if err == \"short write\" and \"connection stopped\" in str(j.get(\"detail\") or \"\").lower():",
     "        if err == \"short write\":",
     ["push: a short write in the drive's words"]),
    # ---- pull
    ("a missed look read as zero bytes", "server",
     "                    j = bridge.engine_job()\n                    if j is None:",
     "                    j = bridge.engine_job() or {}\n                    if j is None:",
     ["pull: missed looks keep the bar", "pull: five silent minutes"]),
    ("a download the link ended is not asked for again", "server",
     "                        if self._pull_dropped(j):", "                        if False:",
     ["pull: a download the link ended"]),
    ("the words of a dropped link not known", "server",
     "    PULL_DROP_WORDS = (\"the connection dropped\", \"could not reach\", \"did not answer\", \"ended before\")",
     "    PULL_DROP_WORDS = ()",
     ["pull: a download the link ended"]),
    ("a cancel that raced a dropped link undone", "server",
     "        if j.get(\"canceled\") or (\"outcome\" in j and not str(j.get(\"outcome\") or \"\")):", "        if False:",
     ["pull: a canceled download"]),
    ("the new pull's job not pinned", "server",
     "                            info, again, took, pull_url, asked_at = gone",
     "                            _i, again, took, pull_url, asked_at = gone",
     ["pull: a download the link ended"]),
    ("the closed-road check judges the first ask's address and time after an ask-again", "server",
     "                            info, again, took, pull_url, asked_at = gone",
     "                            info, again, took, _u, _a = gone",
     ["pull: a PC that moved behind a closed road"]),
    ("one gap before the file's first answer read as a closed road", "server",
     "                        said = (None if done or (blank < 2 and self._pull_dropped(j))\n",
     "                        said = (None if done\n",
     ["pull: one gap right after an ask", "pull: a road that stays closed", "pull: a PC that moved behind a closed road"]),
    ("a closed road found mid-pull drops the bar to 0%", "server",
     "                            self._set(t, state=\"error\", pct=pct, fail_reason=\"road_closed\", msg=said[\"msg\"],",
     "                            self._set(t, state=\"error\", pct=0, fail_reason=\"road_closed\", msg=said[\"msg\"],",
     ["pull: a PC that moved behind a closed road"]),
    ("the pull address taken from before the reconnect", "server",
     "            return \"http://%s:%d/library/%s\" % (companion_ip_for(bridge.ip), self.cfg[\"companion\"][\"port\"], t[\"key\"])",
     "            return \"http://%s:%d/library/%s\" % (\"10.250.0.87\", self.cfg[\"companion\"][\"port\"], t[\"key\"])",
     ["pull: a download the link ended"]),
    ("the stall clock reset by every look", "server",
     "                        if done != last_done:\n                            moved_at = time.monotonic()\n",
     "                        moved_at = time.monotonic()\n",
     ["pull: the stall clock"]),
    ("the cancel asked once, through the cached verdict", "server",
     "        for n in range(3):\n            if n:\n                time.sleep(self.XFER_LOOK_S)\n",
     "        for n in range(1):\n            if n:\n                time.sleep(self.XFER_LOOK_S)\n",
     ["pull: the cancel"]),
    ("a fetch that never left is not asked again", "server",
     "        if (info.get(\"not_sent\") or info.get(\"no_verdict\")) and self._looks_back(t, bridge):", "        if False:",
     ["pull: a fetch that never left"]),
    ("a fetch whose answer was lost is asked again before the console is looked at", "server",
     "        if lost or \"already running\" in str(info.get(\"error\") or \"\"):", "        if False:",
     ["pull: a fetch whose answer was lost"]),
    ("a missed mkdir ends the row", "server",
     "                if not (self._looks_back(t, bridge) and bridge.fs_mkdir(dest)):", "                if True:",
     ["pull: a missed mkdir"]),
    ("the mkdir asked again without the look", "server",
     "                if not (self._looks_back(t, bridge) and bridge.fs_mkdir(dest)):",
     "                if not bridge.fs_mkdir(dest):",
     ["pull: a mkdir right after a config read"]),
    ("a look that answered leaves the file API marked dead", "server",
     "        if getattr(bridge, \"_fs_ok\", None) is False:\n            bridge._fs_ok_at = 0.0",
     "        if False:\n            bridge._fs_ok_at = 0.0",
     ["pull: a mkdir right after a config read"]),
    ("fetch_to takes a request that never left for one whose answer was lost", "server",
     "        except (ConsoleDown, urllib.error.URLError) as e:\n            # NOTHING LEFT THIS PC (4.0.4, Wi-Fi): the gate said no",
     "        except (KeyboardInterrupt,) as e:\n            # NOTHING LEFT THIS PC (4.0.4, Wi-Fi): the gate said no",
     ["pull: fetch_to - the gate down"]),
    ("a job that has said nothing of its bytes paints 0%", "server",
     "                    if done or int(j.get(\"total\") or 0) or not pct:", "                    if True:",
     ["pull: after a new ask the console's job says nothing"]),
    ("a fetch whose answer was lost is looked for three times only", "server",
     "            j, heard = self._pull_running(bridge, dest, name, t=t, wait_s=self.PULL_LOST_S if lost else 0.0)",
     "            j, heard = self._pull_running(bridge, dest, name, 3 if lost else 1, t=t)",
     ["pull: a fetch whose answer was lost and a console silent for a minute",
      "pull: a fetch whose answer was lost and five silent minutes"]),
    ("a console silent after a lost answer said as \"did not answer\"", "server",
     "            if lost and not heard and not t.get(\"cancel\"):", "            if False:",
     ["pull: a fetch whose answer was lost and five silent minutes"]),
    ("the row says nothing while it looks for the console after a lost answer", "server",
     "        if lost:\n            said = pl_say(\"q_run_pull_wait\"",
     "        if False:\n            said = pl_say(\"q_run_pull_wait\"",
     ["pull: a fetch whose answer was lost and a console silent for a minute"]),
    ("a finished job of the same file taken for this pull", "server",
     "                return (j if mine and str(j.get(\"state\") or \"\") in (\"downloading\", \"installing\") else None), True",
     "                return (j if mine else None), True",
     ["pull: a finished job of the same file"]),
    # ---- install
    ("the package transfer loop reads a missed look as 0%", "server",
     "                    pr = self._progress(t)\n                    pr = seen = (pr if pr is not None else seen)",
     "                    pr = self._progress(t) or {}",
     ["install: the PS4 and peer transfer loop"]),
    ("the PS5 transfer phase reads a missed look as 0%", "server",
     "            pr = self._progress(t)\n            pr = seen = (pr if pr is not None else seen)",
     "            pr = self._progress(t) or {}",
     ["install: the PS5 transfer phase"]),
    # ---- copy
    ("a copy the link broke off is not asked for again", "server",
     "                if not answered or not _link_broke(e) or tries >= len(self.COPY_AGAIN_S):", "                if True:",
     ["copy: a copy the link broke off"]),
    ("a copy glues the answer for another file on", "server",
     "                    elif not self._copy_same(was, now):", "                    elif False:",
     ["copy: the file changed on the other PC"]),
    ("a PC that never answered is asked again", "server",
     "                if not answered or not _link_broke(e) or tries >= len(self.COPY_AGAIN_S):",
     "                if not _link_broke(e) or tries >= len(self.COPY_AGAIN_S):",
     ["copy: a PC that never answered"]),
    ("a copy answer that ends early without an error taken as whole", "server",
     "                if want and have < want:\n                    # (an answer that ended early without a word",
     "                if False:\n                    # (an answer that ended early without a word",
     ["copy: an answer that ends early without an error"]),
    # ---- mirror
    ("a mirror gives up after twenty silent looks", "server",
     "            if doc is None:\n                # NO ANSWER AT ALL IS NOT A JOB THAT WENT (4.0.4, Wi-Fi)",
     "            if False:\n                # NO ANSWER AT ALL IS NOT A JOB THAT WENT (4.0.4, Wi-Fi)",
     ["mirror: four silent minutes"]),
    ("the mirror's silence clock not started over by an answer", "server",
     "                time.sleep(3)\n                continue\n            lost_at = None\n",
     "                time.sleep(3)\n                continue\n",
     ["mirror: a silence, an answer, then another silence"]),
    # ---- github
    ("a failed lookup after bytes came is not asked again", "netlane",
     "                if moved and e.kind in (\"connect\", \"timeout\", \"dns\"):",
     "                if moved and e.kind in (\"connect\", \"timeout\"):",
     ["github: a drop, then a lookup that fails"]),
    ("a new try without a wait (netlane)", "netlane",
     "                        pause(min(2 ** drops, 15), now_have)\n", "",
     ["github: a drop, then a lookup that fails", "github: a cancel while it waits"]),
    ("a kept part not carried on while the host was just unreachable", "netlane",
     "    res, tried = _run(host, lanes, attempt, shortcut=not start0)", "    res, tried = _run(host, lanes, attempt)",
     ["github: a kept part"]),
    ("fetch_file throws the part away when the lookup failed", "payloads",
     "        keep = e.kind in (\"connect\", \"timeout\", \"dns\")", "        keep = e.kind in (\"connect\", \"timeout\")",
     ["github: fetch_file keeps the part"]),
    ("a failed lookup with an earlier press's part said as \"stopped arriving\"", "payloads",
     "        if keep and os.path.exists(part) and (e.kind != \"dns\" or os.path.getsize(part) > before):",
     "        if keep and os.path.exists(part):",
     ["github: a PC with no route out"]),
    ("a part another release left counted as an earlier press's", "payloads",
     "            if f.read(4096) == key and os.path.isfile(part):\n", "            if os.path.isfile(part):\n",
     ["github: a lookup that fails after a part another release left"]),
    ("a try that ends past where it began counts as getting further, though the file was written again from 0", "netlane",
     "                if now_have > best:\n", "                if now_have > have:\n",
     ["github: a server that ignores Range"]),
    ("a part longer than the file the 416 states leaves no minute for the new file", "netlane",
     "                    if 0 < total < have:\n                        best = 0", "                    if False:\n                        best = 0",
     ["github: a kept part longer than the file (a 416 that states a smaller size)"]),
    ("a part longer than the release leaves no minute for the new file", "netlane",
     "                have = best = 0\n", "                have = 0\n",
     ["github: a kept part longer than the file (a release size smaller than the part)"]),
    # ---- page
    ("the page's watch gives up after forty seconds again", "web",
     "      if(Date.now()-gone<lostMs) return false;", "      if(Date.now()-gone<40000) return false;",
     ["page: a minute and a half without an answer"]),
    ("the page's silence clock not reset by an answer", "web",
     "        gone=0;\n        if(j.job_id!==jobId){", "        if(j.job_id!==jobId){",
     ["page: answers in between"]),
    ("the page says \"load it again\" when it lost touch", "web",
     "done({ok:false,lost:true,error:t(\"phb_lost_touch\")});", "done({ok:false,error:t(\"msg_err_engine_unreachable\")});",
     ["page: five minutes without an answer"]),
    ("a watch that lost touch toasted as a failure", "web",
     "function phbFailTone(r){ return (r && r.lost===true)?\"warn\":\"err\"; }", "function phbFailTone(r){ return \"err\"; }",
     ["page: a watch that lost touch is said as a warning"]),
    ("the Update's toast does not ask whether touch was lost", "web",
     "    toast(errText(r,t(\"phb_failed\")),phbFailTone(r));", "    toast(errText(r,t(\"phb_failed\")),\"err\");",
     ["page: a watch that lost touch is said as a warning"]),
]

RESULTS = []
SAID = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    if not cond:
        print(("FAIL %s\n      %s" % (name, str(detail)[:900])).encode("ascii", "backslashreplace").decode("ascii"))


# THE KEY OF A ROW'S SENTENCE (`err_said`, the PC's pl_say): the page says a failed row through it (phbErrSaid) while it is
# still the row's message. "" when the row carries none, or one that is not its message any more.
ROW_KEYS = ("q_err_pull_dropping", "q_err_pull_lost_at", "q_err_pull_lost", "q_err_push_dropped", "q_err_lost_pc",
            "q_err_local_not_sent", "q_err_local_lost", "q_cancel_not_heard",
            # (a row at work whose link dropped: `run_said`)
            "q_run_pull_again", "q_run_pull_reconnect", "q_run_pull_wait", "q_run_copy_again")


def said_key(t):
    es = (t or {}).get("err_said")
    return str(es.get("say") or "") if isinstance(es, dict) and es.get("msg") == (t or {}).get("msg") else ""


def run_key(h):
    """The key of a row's sentence while it works (`run_said`) in one _set of its history - while it is that _set's message
    (the page reads it so: qRunSaid). "" when it carries none."""
    rs = (h or {}).get("run_said")
    return str(rs.get("say") or "") if isinstance(rs, dict) and rs.get("msg") == (h or {}).get("msg") else ""


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def modules():
    for name in ("netlane", "payloads"):
        if name in USE:
            _load(name, USE[name])
    S = _load("server", USE["server"]) if "server" in USE else __import__("server")
    import netlane as N                               # noqa: E402
    import payloads as P                              # noqa: E402
    S._real_print = lambda *a, **k: SAID.append(" ".join(str(x) for x in a))
    return S, N, P


# ------------------------------------------------------------------------------------------------ #
# stand-ins                                                                                        #
# ------------------------------------------------------------------------------------------------ #
class Clock(object):
    """`time` as a module reads it, with a sleep that moves the clock instead of waiting."""

    def __init__(self):
        self.t, self.slept = 0.0, []

    def sleep(self, s):
        s = max(0.0, float(s))
        self.slept.append(s)
        self.t += s

    def time(self):
        return _REAL_TIME.time() + self.t

    def monotonic(self):
        return _REAL_TIME.monotonic() + self.t

    def __getattr__(self, k):
        return getattr(_REAL_TIME, k)


_NONE = object()


class Patch(object):
    """Attributes set for one check and put back after it."""

    def __init__(self):
        self.saved = []

    def set(self, obj, name, value):
        was = getattr(obj, name, _NONE) if isinstance(obj, types.ModuleType) else obj.__dict__.get(name, _NONE)
        self.saved.append((obj, name, was))
        setattr(obj, name, value)
        return value

    def __enter__(self):
        return self

    def __exit__(self, *a):
        for obj, name, was in reversed(self.saved):
            if was is _NONE:
                try:
                    delattr(obj, name)
                except AttributeError:
                    pass
            else:
                setattr(obj, name, was)


class H(dict):
    def get(self, k, d=None):
        for kk, v in self.items():
            if kk.lower() == str(k).lower():
                return v
        return d


class Resp(object):
    """An answer: its status, headers and body - `cut`: how many body bytes arrive before the link breaks; `stop`: how many
    arrive before the body ends early with no error at all (a read that returns nothing)."""

    def __init__(self, body=b"", status=200, headers=None, cut=None, stop=None):
        if not isinstance(body, (bytes, bytearray)):
            body = json.dumps(body).encode("utf-8")
        self.status, self.headers = status, H(headers or {})
        self._b, self._cut, self._stop = io.BytesIO(bytes(body)), cut, stop

    def read(self, n=-1):
        if self._stop is not None:
            left = self._stop - self._b.tell()
            if left <= 0:
                return b""
            if n is None or n < 0 or n > left:
                n = left
        if self._cut is not None:
            left = self._cut - self._b.tell()
            if left <= 0:
                raise ConnectionResetError(10054, "the link broke off")
            if n is None or n < 0 or n > left:
                n = left
        return self._b.read(n) if (n is not None and n >= 0) else self._b.read()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def http_error(url, code, doc):
    return urllib.error.HTTPError(url, code, "x", H(), io.BytesIO(json.dumps(doc).encode("utf-8")))


class Wire(object):
    """urllib.request as server.py sees it for one check: `answer(req)` answers every request."""

    def __init__(self, answer):
        self.answer, self.calls = answer, []

    def urlopen(self, req, timeout=None, **k):
        self.calls.append(req)
        return self.answer(req)

    def __getattr__(self, k):
        return getattr(urllib.request, k)


def wire(p, S, answer):
    w = Wire(answer)
    p.set(S, "urllib", types.SimpleNamespace(request=w, error=urllib.error, parse=urllib.parse))
    return w


def url_of(req):
    return req if isinstance(req, str) else req.full_url


def q_of(req):
    return dict((k, v[0]) for k, v in urllib.parse.parse_qs(urllib.parse.urlsplit(url_of(req)).query).items())


def hdr(req, name):
    return None if isinstance(req, str) else req.get_header(name.capitalize())


def filler(n, seed=7):
    """n bytes that are no known magic, no text and never all zero."""
    out = bytearray()
    x = seed
    while len(out) < n:
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        out.append((x >> 16) & 0xFF)
    out[0:4] = b"\x00\x01\x02\x03"
    return bytes(out)


def pfsc(n=1 << 20):
    return b"PFSC" + filler(n - 4)


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return path


_N = [0]


def tmpdir(tag):
    _N[0] += 1
    d = os.path.join(WORK, "%02d-%s" % (_N[0], tag))
    os.makedirs(d)
    return d


class Rec(object):
    """A console that records every call made of it and answers as told (a callable answer is called)."""

    def __init__(self, **answers):
        self.calls, self.answers = [], answers
        self.name, self.ip = "PS5", "10.250.0.5"

    def __getattr__(self, attr):
        if attr.startswith("__"):
            raise AttributeError(attr)

        def call(*a, **k):
            self.calls.append((attr, a, k))
            v = self.answers.get(attr)
            return v(*a, **k) if callable(v) else v
        return call

    def n(self, attr):
        return len([c for c in self.calls if c[0] == attr])


def seq(items, then=None):
    """A stand-in answer that gives `items` in turn, then `then` (an exception class: raised - a loop that never ends
    would otherwise hang the suite)."""
    it = iter(list(items))

    def f(*a, **k):
        try:
            v = next(it)
        except StopIteration:
            if isinstance(then, type) and issubclass(then, BaseException):
                raise then("the stand-in ran out of answers")
            return then
        return v(*a, **k) if callable(v) else v
    return f


class Spent(Exception):
    pass


def mini_queue(S, b, tasks=()):
    q = S.Queue.__new__(S.Queue)
    q.lock = threading.RLock()
    q.cfg = {"companion": {"port": 8710}}
    q.fleet = types.SimpleNamespace(bridge=lambda cid: b, console_id_of=lambda cid: "")
    q.tasks, q.order, q.transfers, q.server = {}, [], {}, None
    for t in tasks:
        q.tasks[t["id"]] = t
        q.order.append(t["id"])
    return q


def history(q):
    """Every _set of a queue, recorded."""
    seen = []
    real = q._set

    def rec(t, **kw):
        seen.append(dict(kw))
        return real(t, **kw)
    q._set = rec
    return seen


# ------------------------------------------------------------------------------------------------ #
# handoff (W-B2)                                                                                   #
# ------------------------------------------------------------------------------------------------ #
def spawn_bridge(S, shop):
    b = S.Ps5Bridge({"id": "ps5", "name": "PS5", "ip": "10.250.0.5", "platform": "ps5"}, {"console": {"shop_port": 8710}})
    b._shop = shop
    b.up = lambda budget=0.6, fresh=False: True
    return b


class Con(object):
    """A console as Queue._run's install lane asks it (a PS4, so nothing of the PS5's package identity runs): `installs`
    answers each hand-over in turn; a fresh look (up(fresh=True)) finds it there or not (`fresh_up`), and
    engine_available says what the last look found."""

    def __init__(self, installs, fresh_up=True):
        self.name, self.ip = "PS4", "10.250.0.4"
        self.c = {"id": "ps4", "name": "PS4", "ip": "10.250.0.4", "platform": "ps4"}
        self._seen_id = "cid4"
        self.installs, self.sent, self.fresh_up, self.cached, self.looked = list(installs), [], fresh_up, True, 0

    def up(self, budget=0.6, fresh=False):
        if fresh:
            self.looked += 1
            self.cached = self.fresh_up
        return self.cached

    def engine_available(self):
        return self.cached

    def is_ps4(self):
        return True

    def kind_label(self):
        return "PS4"

    def reload_suffix(self):
        return ""

    def installed_titles(self, force=False):
        return []

    def console_apps(self, force=False):
        return []

    def install(self, url, name="", **k):
        self.sent.append(url)
        if len(self.sent) > 5:
            raise Spent("handed over more than five times")
        a = self.installs.pop(0) if self.installs else (False, {"not_sent": True, "error": "x"})
        return a(self) if callable(a) else a


def install_row(**kw):
    t = {"id": "r1", "console": "ps4", "url": "http://10.250.0.9:8710/library/Game.pkg", "name": "Game", "lane": "install",
         "state": "claimed", "cancel": False}
    t.update(kw)
    return t


def t_handoff(S):
    url = "http://10.250.0.9:8710/library/Game.pkg"
    # the gate down for every call: nothing is asked of the installer, nothing is stamped
    asked = []

    def down(path, timeout=30, data=None):
        asked.append(path.split("?")[0])
        raise S.ConsoleDown("the console is not answering on the network")
    with Patch() as p:
        clock = p.set(S, "time", Clock())
        b = spawn_bridge(S, down)
        was = S._LANE_LAST.get(b.ip)
        okk, res = b.install_spawn(url, "Game")
    ok("handoff: the gate down - nothing handed over, no \"load it again\", the lane not stamped, the installer never "
       "asked to install",
       okk is False and res.get("not_sent") is True and res.get("do_not_reload") is True
       and "load it again" not in str(res.get("error")) and S._LANE_LAST.get(b.ip) == was
       and "/api/engine/install-spawn" not in asked and asked.count("/api/engine/spawn-status") >= 2
       and sum(clock.slept) >= 20, (res, asked[:5], len(asked)))
    # the lane answered, then the hand-over met the cached "down", or could not be written (urllib wraps a connect or a
    # send in URLError): nothing left this PC either way
    said = {}
    for label, fault in (("down", S.ConsoleDown("the console is not answering on the network")),
                         ("refused", urllib.error.URLError(ConnectionRefusedError(10061, "refused")))):
        with Patch() as p:
            p.set(S, "time", Clock())

            def refused(path, timeout=30, data=None, fault=fault):
                if path.startswith("/api/engine/spawn-status"):
                    return {"busy": False}
                raise fault
            b = spawn_bridge(S, refused)
            was = S._LANE_LAST.get(b.ip)
            okk, res = b.install_spawn(url, "Game")
            said[label] = (okk, res, S._LANE_LAST.get(b.ip) == was)
    ok("handoff: a hand-over that met the cached \"down\", or could not be written, is not_sent - the lane not stamped",
       all(v[0] is False and v[1].get("not_sent") is True and v[2] and "load it again" not in str(v[1].get("error"))
           for v in said.values()), said)
    # the request went out and its answer was lost: held as no verdict, the lane stamped
    with Patch() as p:
        p.set(S, "time", Clock())

        def lost(path, timeout=30, data=None):
            if path.startswith("/api/engine/spawn-status"):
                return {"busy": False}
            raise socket.timeout("timed out")
        b = spawn_bridge(S, lost)
        okk, res = b.install_spawn(url, "Game")
    ok("handoff: an answer that was lost is no_verdict, do_not_reload, the lane stamped - never \"load it again\"",
       okk is False and res.get("no_verdict") is True and res.get("do_not_reload") is True
       and not res.get("not_sent") and (S._LANE_LAST.get(b.ip) or ("",))[0] == url
       and "load it again" not in str(res.get("error")), res)
    # a lane-wait look that missed is asked again, never read as "not busy"
    with Patch() as p:
        p.set(S, "time", Clock())
        order = []
        st = seq([S.ConsoleDown("x"), S.ConsoleDown("x"), {"busy": False}], then={"busy": False})

        def shop(path, timeout=30, data=None):
            order.append(path.split("?")[0])
            if path.startswith("/api/engine/spawn-status"):
                v = st()
                if isinstance(v, BaseException):
                    raise v
                return v
            if path.startswith("/api/engine/install-spawn"):
                return {"ok": True}
            if path.startswith("/api/engine/spawn-result"):
                return {"ok": True, "rc": 0}
            return {"ok": True}
        b = spawn_bridge(S, shop)
        okk, res = b.install_spawn(url, "Game")
    first = order.index("/api/engine/install-spawn") if "/api/engine/install-spawn" in order else -1
    ok("handoff: a lane-wait look that missed is asked again - the installer is asked only after the lane answered",
       okk is True and first == 3 and order[:3] == ["/api/engine/spawn-status"] * 3, (okk, order[:6]))
    # _handed_over: nothing left this PC is "took nothing" - the older presses go on waiting
    gave = []
    b = Con([])
    t = install_row(_submitted_at=1.0, _once=False, key="Game.pkg")
    older = {"id": "r0", "console": "ps4", "key": "Game.pkg", "lane": "install", "state": "held",
             "fail_reason": "console_offline", "_goes": True}
    q = mini_queue(S, b, [older, t])
    q._gives_way = lambda x, to: gave.append(x["id"])
    q._handed_over(t, [older], False, {"not_sent": True, "error": "x"})
    t2 = install_row(id="r2", _submitted_at=1.0, _once=True, key="Game.pkg")
    q._handed_over(t2, [], False, {"not_sent": True, "error": "x"})
    t3 = install_row(id="r3", _submitted_at=1.0, key="Game.pkg")
    older3 = dict(older, id="r9", _goes=True)
    q._handed_over(t3, [older3], False, {"no_verdict": True, "error": "x"})
    ok("handoff: _handed_over - nothing left this PC is never a hand-over: the row's mark goes, the older press keeps "
       "waiting; one an earlier run handed over stays unsure; a lost answer still makes the older press give way",
       "_submitted_at" not in t and gave == ["r9"] and "_goes" not in older and older["state"] == "held"
       and t2.get("_submitted_at") == 1.0 and t3.get("_submitted_at") == 1.0, (t, older, t2, gave))
    # _run: nothing left this PC, the console answers again: handed over once more - and only once
    for label, installs, fresh, want_sent, want_state in (
            ("the console answers again", [(False, {"not_sent": True, "error": "x"}), (True, {"res": "0"})], True, 2,
             "submitted"),
            ("the console does not answer", [(False, {"not_sent": True, "error": "x"})], False, 1, "held"),
            ("twice", [(False, {"not_sent": True, "error": "x"}), (False, {"not_sent": True, "error": "x"})], True, 2,
             "held")):
        with Patch() as p:
            clock = p.set(S, "time", Clock())
            b = Con(installs, fresh_up=fresh)
            t = install_row()
            q = mini_queue(S, b, [t])
            err = ""
            try:
                q._run(t)
            except Exception as e:                       # noqa: BLE001
                err = repr(e)
        name = ("handoff: _run - nothing left this PC twice: handed over again once, then held as not reachable"
                if label == "twice" else "handoff: _run - nothing left this PC, %s" % label)
        ok(name, not err and len(b.sent) == want_sent and t.get("state") == want_state
           and t.get("fail_reason") != "dpi_down" and "load it again" not in str(t.get("msg") or "").lower()
           and (want_state != "held" or (t.get("fail_reason") == "console_offline" and "not reachable" in t.get("msg", "")
                                         and "nothing was installed" in t.get("msg", "")))
           and sum(clock.slept) >= 3, (err, b.sent, t))
    # a refusal after a stall: the dpi_down look is a fresh one
    with Patch() as p:
        p.set(S, "time", Clock())

        def refuse(con):
            con.cached = False                       # (the stall left "down" cached)
            return (False, {"error": "No.", "queued": False, "rc": "0x1"})
        b = Con([refuse], fresh_up=True)
        t = install_row()
        q = mini_queue(S, b, [t])
        q._fpkg_note = lambda tt, bb: ""
        q._run(t)
    ok("handoff: _run - a refusal after a stall is no dead console: the look is fresh, the row says the refusal",
       t.get("state") == "error" and t.get("fail_reason") == "pkg_rejected" and b.looked >= 1, t)
    # an HTTP status from spawn-status is an answer: the lane goes ahead at once
    with Patch() as p:
        p.set(S, "time", Clock())
        order = []

        def status404(path, timeout=30, data=None):
            order.append(path.split("?")[0])
            if path.startswith("/api/engine/spawn-status"):
                raise S.ShopHTTPError(404, {}, "", "http://10.250.0.5:8710" + path)
            if path.startswith("/api/engine/spawn-result"):
                return {"ok": True, "rc": 0}
            return {"ok": True}
        b = spawn_bridge(S, status404)
        okk, res = b.install_spawn(url, "Game")
    ok("handoff: a spawn-status that answers with an HTTP status is an answer - the lane goes ahead at once",
       okk is True and order[:2] == ["/api/engine/spawn-status", "/api/engine/install-spawn"], (okk, res, order[:5]))
    # a lane-wait look that hangs (the port takes the connect, no answer comes): timed, then nothing is handed over
    with Patch() as p:
        clock = p.set(S, "time", Clock())
        asked = []

        def hang(path, timeout=30, data=None):
            asked.append(path.split("?")[0])
            if path.startswith("/api/engine/spawn-status"):
                clock.sleep(timeout)                 # (its whole timeout, then nothing)
                raise socket.timeout("timed out")
            return {"ok": True}
        b = spawn_bridge(S, hang)
        okk, res = b.install_spawn(url, "Game")
    ok("handoff: a lane-wait look that hangs is timed - half a minute of looks that could not ask, then nothing handed over",
       okk is False and res.get("not_sent") is True and "/api/engine/install-spawn" not in asked
       and 30 <= sum(clock.slept) <= 45, (res, len(asked), sum(clock.slept)))
    # the console-local lane (a package already on the console's own drive)

    def local_run(first, answers=True):
        calls = []

        def inst(path, name=""):
            calls.append(path)
            if len(calls) == 1 and first is not None:
                raise first
            return {"ok": True}
        rb = Rec(install_local_on_console=inst, kind_label="PS5", up=answers, engine_available=answers,
                 _shop=lambda path, timeout=15: {"done": True, "ok": True}, installed_titles=[], is_ps4=False)
        t = {"id": "l1", "console": "ps5", "local_path": "/mnt/usb0/Game.pkg", "title_id": "CUSA00001", "name": "Game",
             "lane": "console-local", "cancel": False, "state": "claimed", "pct": 0}
        with Patch() as p:
            clock = p.set(S, "time", Clock())
            q = mini_queue(S, rb, [t])
            q._finished_installing = lambda tt: None
            err = ""
            try:
                q._run_console_local(t)
            except Exception as e:                   # noqa: BLE001
                err = repr(e)
        return t, calls, clock, err
    t, calls, clock, err = local_run(S.ConsoleDown("the console is not answering on the network"))
    ok("handoff: the console-local lane - nothing left this PC: one fresh look, handed over once more, and it installs",
       not err and t.get("state") == "playable" and len(calls) == 2 and sum(clock.slept) >= 3, (err, t, calls))
    t, calls, clock, err = local_run(urllib.error.URLError(ConnectionRefusedError(10061, "refused")), answers=False)
    ok("handoff: the console-local lane - a hand-over that never left, the console silent after the look: nothing was "
       "handed over, never \"load it again\"",
       not err and t.get("state") == "error" and t.get("fail_reason") == "console_unreachable" and len(calls) == 1
       and "nothing was handed over" in (t.get("msg") or "") and "load it again" not in (t.get("msg") or ""), (err, t))
    ok("handoff: ...its sentence carries its key, so the page says it in the reader's language (err_said)",
       said_key(t) == "q_err_local_not_sent", t)
    t, calls, clock, err = local_run(socket.timeout("timed out"))
    ok("handoff: the console-local lane - an answer that was lost says the console may be installing it, never \"load "
       "it again\"",
       not err and t.get("state") == "error" and "may be installing" in (t.get("msg") or "")
       and "load it again" not in (t.get("msg") or "") and len(calls) == 1, (err, t))
    ok("handoff: ...and so does that one (err_said)", said_key(t) == "q_err_local_lost", t)


# ------------------------------------------------------------------------------------------------ #
# push (C2)                                                                                        #
# ------------------------------------------------------------------------------------------------ #
class FsConsole(object):
    """/api/fs/write and /api/fs/check by the rules both consoles keep: a write without offset starts a new <path>.part,
    offset=n continues one that holds exactly n bytes (409 offset_mismatch with `have` otherwise), resume=1 keeps what
    arrived when the body breaks off, and the part becomes the file once the whole body is in. `drops`: per write in turn,
    how many bytes of its body arrive before the link breaks (None: all). `checks`: answers given to the first checks
    (a dict: 200 or its "__status"; an exception: raised); later checks are answered by the rules. `answers`: what the
    first writes are answered after their whole body was read (None: by the rules; a dict: its "__status" and its words,
    with "__keep" bytes of the body kept in the part when the write asked to resume)."""

    def __init__(self, drops=(), checks=(), on_drop=None, answers=()):
        self.parts, self.files, self.writes, self.checks_seen = {}, {}, [], []
        self.drops, self.checks, self.on_drop, self.received = list(drops), list(checks), on_drop, 0
        self.answers = list(answers)

    def __call__(self, req):
        u, q = url_of(req), q_of(req)
        path = q.get("path", "")
        if "/api/fs/check" in u:
            self.checks_seen.append((dict(q), hdr(req, "X-PMS-Request")))
            if self.checks:
                a = self.checks.pop(0)
                if isinstance(a, BaseException):
                    raise a
                st = a.get("__status", 200)
                doc = dict((k, v) for k, v in a.items() if k != "__status")
                if st != 200:
                    raise http_error(u, st, doc)
                return Resp(doc)
            off = int(q.get("offset") or 0)
            have = len(self.parts[path]) if path in self.parts else -1
            if off > 0 and have != off:
                raise http_error(u, 409, {"ok": False, "error": "offset_mismatch", "have": have})
            return Resp({"ok": True, "have": have, "free": 1 << 40, "need": 1})
        if "/api/fs/write" in u:
            off = int(q.get("offset") or 0)
            resume = q.get("resume", "") not in ("", "0")
            clen = int(hdr(req, "Content-Length") or 0)
            self.writes.append({"offset": off, "resume": resume, "clen": clen, "mark": hdr(req, "X-PMS-Request")})
            if off > 0 and (path not in self.parts or len(self.parts[path]) != off):
                raise http_error(u, 409, {"ok": False, "error": "offset_mismatch",
                                          "have": len(self.parts[path]) if path in self.parts else -1})
            ans = self.answers.pop(0) if self.answers else None
            n = None if ans is not None else (self.drops.pop(0) if self.drops else None)
            body = req.data
            if isinstance(body, (bytes, bytearray)):
                got = bytes(body[:clen if n is None else min(n, clen)])
            else:
                want = clen if n is None else min(n, clen)
                got = b""
                while len(got) < want:
                    c = body.read(min(8192, want - len(got)))
                    if not c:
                        break
                    got += c
                if n is not None:
                    body.read(8192)                  # (one block more left this PC than arrived)
            self.received += len(got)
            if ans is not None:
                if ans.get("__keep") is not None and resume:
                    self.parts[path] = (self.parts.get(path, b"") if off else b"") + got[:ans["__keep"]]
                raise http_error(u, ans.get("__status", 500), dict((k, v) for k, v in ans.items() if not k.startswith("__")))
            part = (self.parts.get(path, b"") if off else b"") + got
            if n is not None and n < clen:
                if resume:
                    self.parts[path] = part
                else:
                    self.parts.pop(path, None)
                if self.on_drop:
                    self.on_drop()
                raise urllib.error.URLError(ConnectionResetError(10054, "the link broke off"))
            self.parts.pop(path, None)
            self.files[path] = part
            return Resp({"ok": True})
        if "/api/fs/mkdir" in u:
            raise urllib.error.URLError(ConnectionResetError(10054, "the link broke off"))
        raise AssertionError("nothing expected %s" % u)


def fs_bridge(S, p, shop="4.0.3"):
    b = S.Ps5Bridge({"id": "ps5", "name": "PS5", "ip": "10.250.0.5", "platform": "ps5"}, {"console": {"shop_port": 8710}})
    b._shop_ver, b._shop_ver_at = shop, 1e18
    b.up = lambda budget=0.6, fresh=False: True
    b._answered_lately = lambda: True
    b.ftp_ok = lambda timeout=1.2: False
    b.ftps = []

    def ftp(timeout=6):
        b.ftps.append(timeout)
        raise OSError("no FTP here")
    b._ftp = ftp
    return b


def t_push(S):
    big = filler(300000, seed=3)
    path = "/mnt/ext1/homebrew/Game-PPSA01234.ffpfsc"
    base = tmpdir("push")
    src = put(os.path.join(base, "Game.ffpfsc"), big)
    # a big file the link broke off at 40%
    with Patch() as p:
        clock = p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        con = FsConsole(drops=[120000])
        wire(p, S, con)
        b = fs_bridge(S, p)
        bar = []
        with open(src, "rb") as f:
            r = b.fs_write(path, S._ProgressReader(f, lambda n, tot: bar.append(tot)), timeout=60, size=len(big))
    w = con.writes
    ok("push: a big file the link broke off goes on from where the console's part ends - resume=1 from the start, a "
       "marked check, then offset=<the part> with the rest - and the console has the whole file",
       r is True and con.files.get(path) == big and len(w) == 2 and w[0]["resume"] and not w[0]["offset"]
       and w[1] == {"offset": 120000, "resume": True, "clen": len(big) - 120000, "mark": "1"}
       and con.checks_seen and con.checks_seen[0][1] == "1" and 120000 <= int(con.checks_seen[0][0]["offset"]) <= len(big)
       and con.received < len(big) * 1.5 and not b.ftps and sum(clock.slept) >= 1, (r, w, con.checks_seen, b.ftps))
    ok("push: ...and the bar counts the bytes that are there, not the ones sent twice",
       bar and max(bar) <= len(big) and bar[-1] == len(big), bar[-3:])
    # a small file the link broke off: sent again whole
    small = filler(5000, seed=5)
    with Patch() as p:
        p.set(S, "time", Clock())
        con = FsConsole(drops=[2000])
        wire(p, S, con)
        b = fs_bridge(S, p)
        r = b.fs_write("/data/x/cheat.json", small, timeout=20)
    ok("push: a small file the link broke off goes again whole - no resume, no offset, no check, no FTP",
       r is True and con.files.get("/data/x/cheat.json") == small and len(con.writes) == 2
       and not any(x["resume"] or x["offset"] for x in con.writes) and not con.checks_seen and not b.ftps, con.writes)
    # a link that stays down
    with Patch() as p:
        clock = p.set(S, "time", Clock())
        con = FsConsole(drops=[0] * 9)
        wire(p, S, con)
        b = fs_bridge(S, p)
        r = b.fs_write("/data/x/cheat.json", small, timeout=20)
    ok("push: a link that stays down - five sends, waits of 1+2+4+8 s, then FsDropped (falsy, no refusal, its "
       "sentence), no FTP while the port answers, the file API not marked dead",
       isinstance(r, S.FsDropped) and not r and not isinstance(r, S.FsRefusal) and r.detail == S._FS_DROPPED_SENTENCE
       and len(con.writes) == 5 and sum(clock.slept) >= 15 and not b.ftps and b._fs_ok is not False,
       (r, len(con.writes), clock.slept, b.ftps, b._fs_ok))
    # a newer send of the same file took over
    with Patch() as p:
        p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        said = "A newer send of this same file has taken over. Let that one finish, or send it again."
        con = FsConsole(drops=[100000], checks=[{"__status": 409, "ok": False, "error": "busy", "superseded": True,
                                                  "detail": said}])
        wire(p, S, con)
        b = fs_bridge(S, p)
        with open(src, "rb") as f:
            r = b.fs_write(path, S._ProgressReader(f), timeout=60, size=len(big))
    ok("push: a newer send of the file took over - the console's words, and nothing sent again",
       isinstance(r, S.FsRefusal) and r.detail == said and len(con.writes) == 1, (r, con.writes))
    # a broken try still leaving (plain busy), then the part
    with Patch() as p:
        p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        con = FsConsole(drops=[90000], checks=[{"__status": 409, "ok": False, "error": "busy", "have": 90000}])
        wire(p, S, con)
        b = fs_bridge(S, p)
        with open(src, "rb") as f:
            r = b.fs_write(path, S._ProgressReader(f), timeout=60, size=len(big))
    ok("push: a broken try that is still leaving is asked about again - then the send goes on from its part",
       r is True and con.files.get(path) == big and len(con.checks_seen) == 2 and len(con.writes) == 2
       and con.writes[1]["offset"] == 90000, (r, con.writes, con.checks_seen))
    # a part longer than what was sent is not this send's
    with Patch() as p:
        p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        con = FsConsole(drops=[50000], checks=[{"__status": 409, "ok": False, "error": "offset_mismatch",
                                                 "have": len(big) - 10}])
        wire(p, S, con)
        b = fs_bridge(S, p)
        with open(src, "rb") as f:
            r = b.fs_write(path, S._ProgressReader(f), timeout=60, size=len(big))
    ok("push: a part longer than what was sent is not this send's - it goes again from its first byte",
       r is True and con.files.get(path) == big and len(con.writes) == 2 and not con.writes[1]["offset"], con.writes)
    # a part far below what this PC had sent is another send's of the same file
    with Patch() as p:
        p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        p.set(S.Ps5Bridge, "FS_RESUME_SLACK", 1 << 15)
        con = FsConsole(drops=[200000], checks=[{"__status": 409, "ok": False, "error": "offset_mismatch", "have": 20000}])
        wire(p, S, con)
        b = fs_bridge(S, p)
        with open(src, "rb") as f:
            r = b.fs_write(path, S._ProgressReader(f), timeout=60, size=len(big))
    ok("push: a part far below what this PC had sent is another send's - stopped in the words of a send that met "
       "another, nothing glued on",
       isinstance(r, S.FsRefusal) and r.detail == S._FS_CUT_OFF_SENTENCE and len(con.writes) == 1, (r, con.writes))
    # answers that ask for the file again: a header that did not arrive whole - nothing of that try was written
    with Patch() as p:
        clock = p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        con = FsConsole(answers=[{"__status": 431, "ok": False, "error": "header_incomplete",
                                  "detail": "The upload's request header did not arrive in full, so nothing was written. "
                                            "Send the file again."}])
        con.parts[path] = filler(50000, seed=99)     # (a part an earlier send left there: not this file's bytes)
        wire(p, S, con)
        b = fs_bridge(S, p)
        with open(src, "rb") as f:
            r = b.fs_write(path, S._ProgressReader(f), timeout=60, size=len(big))
    ok("push: a first send whose header did not arrive whole goes again as it was - never a refusal, and never carried on "
       "from a part an earlier send left",
       r is True and con.files.get(path) == big and len(con.writes) == 2 and not con.writes[1]["offset"]
       and sum(clock.slept) >= 1, (r, con.writes, con.checks_seen))
    # ...the connection stopped mid-body: it goes on from what the console kept
    with Patch() as p:
        p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        con = FsConsole(answers=[{"__status": 500, "__keep": 120000, "ok": False, "error": "short write",
                                  "written": 120000, "expected": len(big), "kept": True, "have": 120000,
                                  "detail": "The connection stopped before the whole file arrived. What arrived is kept, "
                                            "so the send can carry on."}])
        wire(p, S, con)
        b = fs_bridge(S, p)
        with open(src, "rb") as f:
            r = b.fs_write(path, S._ProgressReader(f), timeout=60, size=len(big))
    ok("push: a short write in the connection's words goes on from the part the console kept",
       r is True and con.files.get(path) == big and len(con.writes) == 2 and con.writes[1]["offset"] == 120000,
       (r, con.writes, con.checks_seen))
    # ...but in the drive's words it is the console's no
    with Patch() as p:
        p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        drive = "The console could not write the file - the drive may be full or read-only."
        con = FsConsole(answers=[{"__status": 500, "__keep": 120000, "ok": False, "error": "short write",
                                  "written": 120000, "expected": len(big), "kept": True, "have": 120000,
                                  "detail": drive + " What arrived is kept, so the send can carry on."}])
        wire(p, S, con)
        b = fs_bridge(S, p)
        with open(src, "rb") as f:
            r = b.fs_write(path, S._ProgressReader(f), timeout=60, size=len(big))
    ok("push: a short write in the drive's words is the console's no - not sent again",
       isinstance(r, S.FsRefusal) and len(con.writes) == 1 and drive in (r.detail or ""), (r, con.writes))
    # an older console: as before
    with Patch() as p:
        p.set(S, "time", Clock())
        con = FsConsole(drops=[2000])
        wire(p, S, con)
        b = fs_bridge(S, p, shop="3.99.3")
        r = b.fs_write("/data/x/cheat.json", small, timeout=20)
    ok("push: an older console (no mark) is sent as before - one try, the file API marked dead, FTP",
       r is False and len(con.writes) == 1 and b.ftps and b._fs_ok is False, (r, con.writes, b.ftps))
    # an X pressed while it waits
    with Patch() as p:
        p.set(S, "time", Clock())
        p.set(S.Ps5Bridge, "FS_RESUME_MIN", 1 << 16)
        stop = [False]
        con = FsConsole(drops=[60000], on_drop=lambda: stop.__setitem__(0, True))
        wire(p, S, con)
        b = fs_bridge(S, p)

        def cb(n, tot):
            if stop[0]:
                raise S._Cancelled()
        raised = False
        with open(src, "rb") as f:
            try:
                b.fs_write(path, S._ProgressReader(f, cb), timeout=60, size=len(big))
            except S._Cancelled:
                raised = True
    ok("push: an X pressed while it waits ends it there - nothing sent again", raised and len(con.writes) == 1,
       (raised, con.writes))
    # a missed look at the start
    with Patch() as p:
        p.set(S, "time", Clock())
        con = FsConsole()
        wire(p, S, con)
        b = fs_bridge(S, p)
        b.up = lambda budget=0.6, fresh=False: bool(fresh)
        r = b.fs_write("/data/x/cheat.json", small, timeout=20)
    ok("push: a missed look at the start is asked again before FTP is chosen", r is True and not b.ftps
       and con.files.get("/data/x/cheat.json") == small, (r, b.ftps))
    # a broken mkdir
    with Patch() as p:
        con = FsConsole()
        wire(p, S, con)
        b = fs_bridge(S, p)
        b.fs_mkdir("/mnt/ext1/homebrew/PPSA01234/sce_sys")
        live = b._fs_ok
        b2 = fs_bridge(S, p)
        b2._answered_lately = lambda: False
        b2.fs_mkdir("/mnt/ext1/homebrew/PPSA01234/sce_sys")
    ok("push: a broken mkdir does not mark the file API dead while the console answers (and does when it has not)",
       live is not False and b2._fs_ok is False, (live, b2._fs_ok))
    # the row of a push
    img = put(os.path.join(base, "Push-PPSA01234.ffpfsc"), pfsc())
    for label, said, want, never in (("FsDropped", S.FsDropped("reset"), "The connection to PS5 dropped while copying",
                                      "rejected"),
                                     ("False", False, "did not arrive", "rejected")):
        rb = Rec(fs_mkdir=True, fs_write=said, kind_label="PS5")
        t = {"id": "m", "console": "ps5", "local_path": img, "dest": "/mnt/ext1/homebrew", "lane": "push",
             "cancel": False, "state": "transferring", "title_id": "PPSA01234", "name": "Push Game"}
        mini_queue(S, rb)._run_mount(t)
        ok("push: the row of a push the link kept breaking off (%s) says so, never \"rejected\"" % label,
           t.get("state") == "error" and want in (t.get("msg") or "") and never not in (t.get("msg") or ""), t)
        if label == "FsDropped":
            ok("push: ...in words that carry their key (err_said)", said_key(t) == "q_err_push_dropped", t)


# ------------------------------------------------------------------------------------------------ #
# pull (W-B4, C1, C6, W-B10, W-B2's mount half)                                                    #
# ------------------------------------------------------------------------------------------------ #
DROP = "The download did not finish (the connection dropped at 40 bytes - try again)."


def pull_task(img, **kw):
    t = {"id": "m", "console": "ps5", "local_path": img, "dest": "/mnt/ext1/homebrew", "lane": "mount",
         "cancel": False, "state": "transferring", "title_id": "PPSA01234", "url": "http://10.250.0.80:8710/library/G"}
    t.update(kw)
    return t


def pull_run(S, img, jobs, fetches, task=None, **answers):
    """One run of the mount lane's pull: (row, console, the queue's _set history, clock)."""
    a = dict(ensure_register_path="already", fs_mkdir=True, fetch_to=seq(fetches, then=Spent),
             engine_job=seq(jobs, then=Spent), kind_label="PS5", up=True, engine_available=True)
    a.update(answers)
    b = Rec(**a)
    t = task if task is not None else pull_task(img)
    with Patch() as p:
        clock = p.set(S, "time", Clock())
        q = mini_queue(S, b)
        q._mount_confirm = lambda tt, bb, d: tt.update(state="playable", msg="mounted")
        hist = history(q)
        try:
            q._run_mount(t)
        except Spent as e:
            t["__spent"] = str(e)
    return t, b, hist, clock


def t_pull(S):
    base = tmpdir("pull")
    img = put(os.path.join(base, "Game-PPSA01234.ffpfsc"), pfsc())
    part = "/mnt/ext1/homebrew/Game-PPSA01234.ffpfsc.part"
    # missed looks, then a dropped link: asked again from the address this PC has now
    ips = iter(["10.250.0.89", "10.250.0.87"])
    with Patch() as p:
        p.set(S, "companion_ip_for", lambda ip: next(ips))
        t, b, hist, clock = pull_run(S, img, [
            {"job_id": 1, "state": "downloading", "done": 30, "total": 100}, None, None,
            {"job_id": 1, "state": "downloading", "done": 40, "total": 100},
            {"job_id": 1, "state": "error", "done": 40, "total": 100, "outcome": "failed", "msg": DROP},
            {"job_id": 2, "state": "downloading", "done": 70, "total": 100},
            {"job_id": 2, "state": "done", "done": 100, "total": 100}],
            [(True, {"ok": True, "job_id": 1}), (True, {"ok": True, "job_id": 2})],
            task=pull_task(img, url="", key="Game-PPSA01234.ffpfsc"))
    urls = [c[1][0] for c in b.calls if c[0] == "fetch_to"]
    pcts = [h["pct"] for h in hist if "pct" in h]
    after = pcts[next((i for i, v in enumerate(pcts) if v), len(pcts)):]
    ok("pull: missed looks keep the bar - no 0% after the first answer, the row says it is reconnecting",
       after and 0 not in after and any("reconnecting" in str(h.get("msg")) for h in hist), (after, hist[:8]))
    ok("pull: a download the link ended is asked for again from the address this PC has now, after the wait, its new "
       "job pinned - and the backup arrives",
       t.get("state") == "playable" and len(urls) == 2 and "10.250.0.89" in urls[0] and "10.250.0.87" in urls[1]
       and sum(clock.slept) >= 10 and any("The connection dropped at 39%" in str(h.get("msg")) for h in hist)
       and "__spent" not in t, (t, urls, clock.slept[:6]))
    waits = [(run_key(h), str(h.get("msg"))) for h in hist
             if "reconnecting" in str(h.get("msg")) or "picking it up again" in str(h.get("msg"))]
    ok("pull: ...the waits of a dropped link carry their key (run_said) - the Queue says \"Reconnecting\" with the "
       "sentence as its tip, where it said \"Copying to the PS5\"",
       any("reconnecting" in m for _k, m in waits) and any("picking it up again" in m for _k, m in waits)
       and all(k == ("q_run_pull_reconnect" if "reconnecting" in m else "q_run_pull_again") for k, m in waits), waits)
    # not a link: the drive, a canceled download that raced a drop
    for label, job, name in (
            ("the drive", {"job_id": 1, "state": "error", "outcome": "failed",
                           "msg": "The download did not finish (this console could not write the file to that drive - "
                                  "free some space on it, then try again)."}, "pull: not a link - the drive"),
            ("canceled", {"job_id": 1, "state": "error", "outcome": "", "msg": DROP}, "pull: a canceled download")):
        t, b, hist, _c = pull_run(S, img, [job], [(True, {"ok": True, "job_id": 1})])
        ok("%s ends the row in the console's words - never asked for again" % name,
           b.n("fetch_to") == 1 and t.get("state") == "error" and t.get("fail_reason") == "transfer_stalled"
           and t.get("msg") == job["msg"], (b.n("fetch_to"), t))
    # a console that says why itself
    t, b, hist, _c = pull_run(S, img, [{"job_id": 1, "state": "error", "outcome": "failed", "why": "net", "msg": "x"},
                                       {"job_id": 2, "state": "done"}],
                              [(True, {"ok": True, "job_id": 1}), (True, {"ok": True, "job_id": 2})])
    ok("pull: a console that says the link went (why net) is believed", t.get("state") == "playable"
       and b.n("fetch_to") == 2, t)
    # five silent minutes
    t, b, hist, clock = pull_run(S, img, [{"job_id": 1, "state": "downloading", "done": 50, "total": 100}] + [None] * 400,
                                 [(True, {"ok": True, "job_id": 1})])
    ok("pull: five silent minutes end the row as lost touch, at the percent it had - the console may still be at it",
       t.get("state") == "error" and "lost touch" in (t.get("msg") or "") and t.get("pct") == 49
       and "Retry" in (t.get("msg") or "") and 300 <= sum(clock.slept) <= 320, (t, sum(clock.slept)))
    ok("pull: ...in words that carry their key (err_said)", said_key(t) == "q_err_pull_lost_at", t)
    ok("pull: ...with its own reason (transfer_lost): the Queue says \"Lost touch\", never \"Stopped moving\" - and its "
       "key stays held, as a stalled pull's does", t.get("fail_reason") == "transfer_lost" and S.Library._job_holds_key(t), t)
    # the stall clock runs on real answers only: misses between frozen answers do not reset it
    frozen = []
    for _i in range(400):
        frozen += [{"job_id": 1, "state": "downloading", "done": 10, "total": 100}, None]
    t, b, hist, clock = pull_run(S, img, frozen, [(True, {"ok": True, "job_id": 1})])
    ok("pull: the stall clock runs on real answers - a frozen download between missed looks still ends as stopped",
       t.get("state") == "error" and "stopped downloading at 9%" in (t.get("msg") or "") and "__spent" not in t, t)
    # another download took the lane between the tries
    t, b, hist, _c = pull_run(S, img, [{"job_id": 1, "state": "error", "outcome": "failed", "msg": DROP},
                                       {"job_id": 7, "state": "downloading", "path": "/mnt/ext1/homebrew/Other.ffpfsc.part"}],
                              [(True, {"ok": True, "job_id": 1}),
                               (False, {"error": "a download is already running - let it finish first"})])
    ok("pull: \"a download is already running\" for another file ends the row in those words - no loop",
       t.get("state") == "error" and "already running" in (t.get("msg") or "") and b.n("fetch_to") == 2, t)
    # ...for this very file: that is this pull
    t, b, hist, _c = pull_run(S, img, [{"job_id": 1, "state": "error", "outcome": "failed", "msg": DROP},
                                       {"job_id": 8, "state": "downloading", "path": part},
                                       {"job_id": 8, "state": "done"}],
                              [(True, {"ok": True, "job_id": 1}),
                               (False, {"error": "a download is already running - let it finish first"})])
    ok("pull: \"a download is already running\" for this very file is followed - it is this pull",
       t.get("state") == "playable" and b.n("fetch_to") == 2, t)
    # the tries spent
    t, b, hist, clock = pull_run(S, img, [{"job_id": n, "state": "error", "outcome": "failed", "done": 40, "total": 100,
                                           "msg": DROP} for n in range(1, 7)],
                                 [(True, {"ok": True, "job_id": n}) for n in range(1, 7)])
    ok("pull: a link that keeps dropping with nothing gained ends after four new tries - what arrived is kept",
       t.get("state") == "error" and "kept dropping" in (t.get("msg") or "") and "kept" in (t.get("msg") or "")
       and b.n("fetch_to") == 5 and sum(clock.slept) >= 10 + 20 + 40 + 60, (t, b.n("fetch_to")))
    ok("pull: ...and that end carries its key too (err_said)", said_key(t) == "q_err_pull_dropping", t)
    # the cancel, past the cached verdict
    for label, shop, want in (("heard", seq([S.ConsoleDown("x"), {"ok": True}], then={"ok": True}),
                               "the console was asked to stop"),
                              ("not heard", seq([S.ConsoleDown("x")] * 3, then=S.ConsoleDown("x")),
                               "did not answer, so it may still finish")):
        t = pull_task(img)

        def job(t=t):
            t["cancel"] = True
            return {"job_id": 1, "state": "downloading", "done": 5, "total": 100}

        def raising(*a, **k):
            v = shop()
            if isinstance(v, BaseException):
                raise v
            return v
        tt, b, hist, _c = pull_run(S, img, [job], [(True, {"ok": True, "job_id": 1})], task=t, _shop=raising)
        ok("pull: the cancel is asked past the cached verdict, three times - and the row says whether it was heard (%s)"
           % label, tt.get("state") == "canceled" and want in (tt.get("msg") or "") and b.n("up") >= 1, (tt, b.n("_shop")))
        ok("pull: ...a cancel the console did not hear says so with its key, so the Queue shows it (%s)" % label,
           said_key(tt) == ("q_cancel_not_heard" if label == "not heard" else ""), tt)
    # W-B2's mount half
    t, b, hist, clock = pull_run(S, img, [{"job_id": 3, "state": "done"}],
                                 [(False, {"error": "PKG MUTANT SHOP on the PS5 did not answer", "not_sent": True}),
                                  (True, {"ok": True, "job_id": 3})])
    ok("pull: a fetch that never left is asked again after a fresh look", t.get("state") == "playable"
       and b.n("fetch_to") == 2 and sum(clock.slept) >= 3, t)
    t, b, hist, clock = pull_run(S, img, [{"job_id": 4, "state": "downloading", "path": part},
                                          {"job_id": 4, "state": "done"}],
                                 [(False, {"error": "PKG MUTANT SHOP on the PS5 did not answer", "no_verdict": True}),
                                  (False, {"error": "a download is already running - let it finish first"})])
    ok("pull: a fetch whose answer was lost is looked for on the console first - its download followed, nothing asked "
       "twice", t.get("state") == "playable" and b.n("fetch_to") == 1, (t, b.n("fetch_to")))
    t, b, hist, clock = pull_run(S, img, [{"job_id": 5, "state": "done"}], [(True, {"ok": True, "job_id": 5})],
                                 fs_mkdir=seq([False, True], then=True))
    ok("pull: a missed mkdir is asked again after a fresh look", t.get("state") == "playable" and b.n("fs_mkdir") == 2, t)
    # fetch_to itself: a request that never left, and one that went out and lost its answer
    fb = S.Ps5Bridge({"id": "ps5", "name": "PS5", "ip": "10.250.0.5", "platform": "ps5"}, {"console": {"shop_port": 8710}})
    said = {}
    for label, fault in (("down", S.ConsoleDown("the console is not answering on the network")),
                         ("refused", urllib.error.URLError(ConnectionRefusedError(10061, "refused"))),
                         ("lost", socket.timeout("timed out")),
                         ("reset", ConnectionResetError(10054, "reset while the answer was read"))):
        def raiser(path, timeout=30, data=None, fault=fault):
            raise fault
        fb._shop = raiser
        okf, info = fb.fetch_to("http://10.250.0.89:8710/library/G", "/mnt/ext1/homebrew", "G.ffpfsc", size=100)
        said[label] = (okf, bool(info.get("not_sent")), bool(info.get("no_verdict")))
    ok("pull: fetch_to - the gate down or a request that could not be written is not_sent; one that went out and lost its "
       "answer is no_verdict",
       said == {"down": (False, True, False), "refused": (False, True, False), "lost": (False, False, True),
                "reset": (False, False, True)}, said)
    # a config read the link cut a moment before the mkdir: the look that answers clears the file API's dead mark
    with Patch() as p:
        p.set(S, "time", Clock())
        heard, cut = [], [False]

        def answer(req):
            u = url_of(req)
            heard.append(urllib.parse.urlsplit(u).path)
            if "/api/fs/read" in u and not cut[0]:
                cut[0] = True
                raise urllib.error.URLError(ConnectionAbortedError(10053, "the adapter re-associated"))
            if "/api/fs/mkdir" in u:
                return Resp({"ok": True})
            raise AssertionError("nothing expected %s" % u)
        wire(p, S, answer)
        mb = fs_bridge(S, p)
        mb.engine_available = lambda: True
        mb.ensure_register_path = lambda: (mb.fs_read("/data/shadowmount/config.ini", timeout=8), "unknown")[1]
        mb.fetch_to = lambda u, dest, name, timeout=60, size=0: (True, {"ok": True, "job_id": 6})
        mb.engine_job = seq([{"job_id": 6, "state": "done"}], then=Spent)
        t = pull_task(img)
        q = mini_queue(S, mb)
        q._mount_confirm = lambda tt, bb, d: tt.update(state="playable", msg="mounted")
        err = ""
        try:
            q._run_mount(t)
        except Exception as e:                       # noqa: BLE001
            err = repr(e)
    ok("pull: a mkdir right after a config read the link cut reaches the console after the look - no second FTP try, "
       "never \"could not reach\"",
       not err and t.get("state") == "playable" and heard.count("/api/fs/mkdir") == 1, (err, t.get("msg"), heard, mb.ftps))
    # after a new ask the console's job says nothing of its bytes yet (done 0, total 0), and that ask fails at connect
    reach = ("The download did not finish (this console could not reach 10.250.0.87 - check that it is switched on, then "
             "try again).")
    jobs = [{"job_id": 1, "state": "downloading", "done": 30, "total": 100},
            {"job_id": 1, "state": "error", "done": 30, "total": 100, "outcome": "failed", "msg": DROP}]
    for n in range(2, 7):
        jobs += [{"job_id": n, "state": "downloading", "done": 0, "total": 0, "msg": "Starting"},
                 {"job_id": n, "state": "error", "done": 0, "total": 0, "outcome": "failed", "msg": reach}]
    t, b, hist, clock = pull_run(S, img, jobs, [(True, {"ok": True, "job_id": n}) for n in range(1, 7)])
    pcts = [h["pct"] for h in hist if "pct" in h]
    after = pcts[next((i for i, v in enumerate(pcts) if v), len(pcts)):]
    said = [str(h.get("msg")) for h in hist if "The connection dropped at" in str(h.get("msg"))]
    ok("pull: after a new ask the console's job says nothing of its bytes yet - the bar keeps its percent, and a new ask "
       "that fails at connect says the percent that is kept",
       after and 0 not in after and len(said) == 4 and all("dropped at 29%" in m for m in said)
       and t.get("state") == "error" and "stopped at 29%" in (t.get("msg") or "") and t.get("pct") == 29
       and "__spent" not in t, (pcts, said[:3], t))
    # a fetch whose answer was lost, and a console silent for a minute: its download is found and followed
    lost = (False, {"error": "PKG MUTANT SHOP on the PS5 did not answer", "no_verdict": True})
    t, b, hist, clock = pull_run(S, img, [None] * 30 + [{"job_id": 4, "state": "downloading", "path": part},
                                                        {"job_id": 4, "state": "done"}], [lost])
    ok("pull: a fetch whose answer was lost and a console silent for a minute - the row says it waits for the console, "
       "its download is found and followed, nothing asked twice",
       t.get("state") == "playable" and b.n("fetch_to") == 1 and "__spent" not in t and sum(clock.slept) >= 60
       and any("Waiting for the PS5 to answer" in str(h.get("msg")) for h in hist),
       (t, b.n("fetch_to"), sum(clock.slept)))
    ok("pull: ...that wait carries its key too (run_said)",
       [run_key(h) for h in hist if "Waiting for the PS5 to answer" in str(h.get("msg"))][:1] == ["q_run_pull_wait"],
       hist[:6])
    # ...and five silent minutes: lost touch - the console may be downloading it
    t, b, hist, clock = pull_run(S, img, [None] * 200, [lost])
    ok("pull: a fetch whose answer was lost and five silent minutes - the row says it lost touch and the console may be "
       "downloading it, never \"did not answer\"",
       t.get("state") == "error" and t.get("fail_reason") == "transfer_lost" and "lost touch" in (t.get("msg") or "")
       and "Retry" in (t.get("msg") or "") and "did not answer" not in (t.get("msg") or "") and b.n("fetch_to") == 1
       and 300 <= sum(clock.slept) <= 310 and "__spent" not in t, (t, sum(clock.slept)))
    ok("pull: ...that lost touch carries its key as well (err_said)", said_key(t) == "q_err_pull_lost", t)
    # a finished job of the same file is not this pull: the console is asked again
    t, b, hist, clock = pull_run(S, img, [{"job_id": 4, "state": "done", "path": part}, {"job_id": 5, "state": "done"}],
                                 [lost, (True, {"ok": True, "job_id": 5})])
    ok("pull: a finished job of the same file is not taken for this pull - the console is asked again and the new job "
       "followed", t.get("state") == "playable" and b.n("fetch_to") == 2 and "__spent" not in t, (t, b.n("fetch_to")))
    # THE CLOSED-ROAD CHECK AND THE ASK-AGAIN TOGETHER: the console is sent to this PC's own address (a key, no url).
    # The check judges the ask each job answers - its address and its time - and only once an ask-again reached nothing
    # either: one gap right after an ask fails a job the same way.
    con_ip, old_ip, new_ip = "10.250.0.5", "10.250.0.89", "10.250.0.87"
    allowed = {"verdict": "allowed", "on": True, "rules_read": True, "ports_read": True}
    blocks = {"verdict": "no-rule", "on": True, "products": [], "rules_read": True, "ports_read": True,
              "profile": "public"}

    def reach(ip):
        return ("The download did not finish (this console could not reach %s - check that it is switched on, then try "
                "again)." % ip)

    def road(jobs, moved, fw_new):
        """One pull of this PC's own backup while this PC is at old_ip, then (moved[0] True) at new_ip, where the
        firewall reads `fw_new`: (row, the hosts each ask sent the console to)."""
        with Patch() as p:
            p.set(S, "companion_ip_for", lambda ip: new_ip if moved[0] else old_ip)
            p.set(S, "local_ips", lambda: [new_ip] if moved[0] else [old_ip])
            p.set(S, "lan_ip", lambda: new_ip if moved[0] else old_ip)
            p.set(S, "firewall_state", lambda ip="", port=None, max_age=60.0: fw_new if ip == new_ip else allowed)
            S._SEEN_FROM.pop(con_ip, None)
            try:
                t, b, _h, _c = pull_run(S, img, jobs, [(True, {"ok": True, "job_id": n}) for n in range(1, 9)],
                                        task=pull_task(img, url="", key="Game-PPSA01234.ffpfsc"))
            finally:
                S._SEEN_FROM.pop(con_ip, None)
                S._FETCH_FAILED_FROM.pop(con_ip, None)
        return t, [urllib.parse.urlsplit(c[1][0]).hostname for c in b.calls if c[0] == "fetch_to"]

    def blank(n, ip):
        return [{"job_id": n, "state": "downloading", "done": 0, "total": 0, "msg": "Starting"},
                {"job_id": n, "state": "error", "done": 0, "total": 0, "outcome": "failed", "why": "net", "msg": reach(ip)}]
    # the first pull gets through (its GET reaches this PC), the cable comes out at 29%, and this PC is on a Wi-Fi network
    # whose firewall stops the console: every ask-again (to the new address) reaches nothing
    moved = [False]

    def seen():
        S._SEEN_FROM[con_ip] = S.time.time()
        return {"job_id": 1, "state": "downloading", "done": 30, "total": 100}

    def gone():
        moved[0] = True
        return {"job_id": 1, "state": "error", "done": 40, "total": 100, "outcome": "failed", "why": "net", "msg": DROP}
    jobs = [seen, gone]
    for n in range(2, 8):
        jobs += blank(n, new_ip)
    t, hosts = road(jobs, moved, blocks)
    ok("pull: a PC that moved behind a closed road after the first pull got through - once an ask-again from its new "
       "address reaches nothing either, the row says why (the firewall's own words) at the percent it had, not \"kept "
       "dropping\"",
       t.get("state") == "error" and t.get("fail_reason") == "road_closed"
       and (t.get("err_said") or {}).get("say") == "q_err_fetch_fw" and t.get("msg") == t["err_said"]["msg"]
       and t.get("pct") == 29 and hosts == [old_ip, new_ip, new_ip] and "__spent" not in t,
       (hosts, t.get("state"), t.get("fail_reason"), t.get("pct"), t.get("msg"), t.get("__spent")))
    # one gap right after the first ask: nothing arrived, no request reached this PC - and the next ask gets through

    def through():
        S._SEEN_FROM[con_ip] = S.time.time()
        return {"job_id": 2, "state": "downloading", "done": 50, "total": 100}
    t, hosts = road(blank(1, new_ip) + [through, {"job_id": 2, "state": "done", "done": 100, "total": 100}], [True],
                    allowed)
    ok("pull: one gap right after an ask (nothing arrived, no request reached this PC) is asked for once more - never a "
       "closed road at once - and the backup arrives",
       t.get("state") == "playable" and hosts == [new_ip, new_ip] and "__spent" not in t,
       (hosts, t.get("state"), t.get("fail_reason"), t.get("msg")))
    # a road that stays closed: the ask-again reaches nothing either
    t, hosts = road(blank(1, new_ip) + blank(2, new_ip) + blank(3, new_ip), [True], allowed)
    ok("pull: a road that stays closed is said as one after a single ask-again - the words that send to the check",
       t.get("state") == "error" and t.get("fail_reason") == "road_closed" and hosts == [new_ip, new_ip]
       and (t.get("err_said") or {}).get("say") == "q_err_fetch_road" and "__spent" not in t,
       (hosts, t.get("state"), t.get("fail_reason"), t.get("msg")))


# ------------------------------------------------------------------------------------------------ #
# install (C6's install loops)                                                                     #
# ------------------------------------------------------------------------------------------------ #
def t_install(S):
    with Patch() as p:
        p.set(S, "time", Clock())
        b = Con([(True, {"res": "0"})])
        t = install_row(progress_url="http://10.250.0.79:8710/api/served/Game.pkg", total=100)
        q = mini_queue(S, b, [t])
        q._progress = seq([{"max": 30, "total": 100}, None, None, {"max": 50, "total": 100},
                           {"state": "error", "msg": "stopped here"}], then=Spent)
        hist = history(q)
        err = ""
        try:
            q._run(t)
        except Exception as e:                       # noqa: BLE001
            err = repr(e)
    after = [h["pct"] for h in hist if "pct" in h and h.get("msg", "").startswith("Downloading")]
    ok("install: the PS4 and peer transfer loop keeps its bar when a look misses",
       not err and after[:1] == [27] and 0 not in after and t.get("msg") == "stopped here", (err, after, t))
    with Patch() as p:
        p.set(S, "time", Clock())
        b = Con([])
        t = {"id": "p5", "title_id": "", "install_size": 100, "cancel": False, "console": "ps5"}
        q = mini_queue(S, b, [t])
        q._progress = seq([{"max": 30, "sent": 30, "total": 100}, None, None, {"state": "error", "msg": "stopped"}],
                          then=Spent)
        hist = history(q)
        err = ""
        try:
            q._ps5_transfer(t, b, 100)
        except Exception as e:                       # noqa: BLE001
            err = repr(e)
    after = [h["pct"] for h in hist if "pct" in h and str(h.get("msg", "")).startswith("Downloading")]
    ok("install: the PS5 transfer phase keeps its bar when a look misses", not err and after and 0 not in after,
       (err, after))


# ------------------------------------------------------------------------------------------------ #
# copy (C9, W-B4's PC copy)                                                                        #
# ------------------------------------------------------------------------------------------------ #
def copy_answer(src, cut=None, tag='"a"', later=None, fail=None, stop=None):
    """The other PC's /library/<key>: the whole file from 0 (cut short at `cut` the first time, or ended early with no
    error at `stop`), a range with Content-Range; `later`: (ETag, bytes) it answers a range with from the second request
    on; `fail`: an exception raised for every request from the second on (None: none)."""
    seen = []

    def answer(req):
        rng = hdr(req, "Range")
        seen.append(rng)
        if fail is not None and len(seen) > 1:
            raise fail
        body, et = (later[1], later[0]) if (later and len(seen) > 1) else (src, tag)
        if not rng:
            return Resp(body, 200, {"Content-Length": str(len(body)), "ETag": et},
                        cut=cut if len(seen) == 1 else None, stop=stop if len(seen) == 1 else None)
        at = int(rng.split("=")[1].split("-")[0])
        return Resp(body[at:], 206, {"Content-Length": str(len(body) - at), "ETag": et,
                                     "Content-Range": "bytes %d-%d/%d" % (at, len(body) - 1, len(body))})
    return answer, seen


def copy_row(dest, **kw):
    t = {"id": "c1", "url": "http://10.250.0.79:8710/library/Game.pkg", "dest": dest, "file": "Game.pkg",
         "cancel": False, "state": "claimed", "from_pc": "Casita", "console": ""}
    t.update(kw)
    return t


def t_copy(S):
    src = filler(300000, seed=9)
    src2 = filler(300000, seed=11)
    hists = []

    def run(answer, **kw):
        dest = tmpdir("copy")
        t = copy_row(dest, **kw)
        with Patch() as p:
            clock = p.set(S, "time", Clock())
            wire(p, S, answer)
            q = mini_queue(S, None)
            hists.append(history(q))
            q._run_pc_copy(t)
        f = os.path.join(dest, "Game.pkg")
        return t, (open(f, "rb").read() if os.path.isfile(f) else None), clock
    answer, seen = copy_answer(src, cut=120000)
    t, got, clock = run(answer, total=len(src))
    ok("copy: a copy the link broke off goes on from the bytes that are here (Range) - and the file is whole",
       t.get("state") == "playable" and got == src and seen == [None, "bytes=120000-"] and sum(clock.slept) >= 5,
       (t, seen))
    waits = [(run_key(h), str(h.get("msg"))) for h in (hists[-1] if hists else []) if "picking it up again" in str(h.get("msg"))]
    ok("copy: ...the wait of a dropped link carries its key (run_said): the Queue says \"Reconnecting\", the other PC named "
       "in its tip", waits and all(k == "q_run_copy_again" for k, _m in waits), waits)
    answer, seen = copy_answer(src, cut=120000, later=('"b"', src2))
    t, got, clock = run(answer, total=len(src))
    ok("copy: the file changed on the other PC - the copy starts again from its first byte, never glued",
       t.get("state") == "playable" and got == src2 and seen == [None, "bytes=120000-", None], (t, seen))
    answer, seen = copy_answer(src, stop=120000)
    t, got, clock = run(answer, total=len(src))
    ok("copy: an answer that ends early without an error is a dropped link too - asked again from the bytes that are "
       "here, and the file is whole",
       t.get("state") == "playable" and got == src and seen == [None, "bytes=120000-"], (t, seen))

    def never(req):
        raise urllib.error.URLError(ConnectionRefusedError(10061, "refused"))
    w_seen = []
    t, got, clock = run(lambda req: (w_seen.append(1), never(req))[1])
    ok("copy: a PC that never answered is not asked again - the row says the copy stopped",
       t.get("state") == "error" and len(w_seen) == 1 and "The copy stopped" in (t.get("msg") or ""), (t, w_seen))
    answer, seen = copy_answer(src, cut=120000, fail=http_error("x", 404, {"error": "gone"}))
    t, got, clock = run(answer, total=len(src))
    ok("copy: an HTTP status is an answer - not asked again", t.get("state") == "error" and len(seen) == 2, (t, seen))
    answer, seen = copy_answer(src, cut=120000, fail=urllib.error.URLError(ConnectionResetError(10054, "reset")))
    t, got, clock = run(answer, total=len(src))
    ok("copy: four new tries that bring nothing end it - the part is kept",
       t.get("state") == "error" and len(seen) == 5 and sum(clock.slept) >= 5 + 10 + 20 + 40, (t, len(seen)))


# ------------------------------------------------------------------------------------------------ #
# mirror (C11, the PC's half)                                                                      #
# ------------------------------------------------------------------------------------------------ #
def t_mirror(S):
    def run(answers):
        t = {"id": "d1", "owner_url": "http://10.250.0.79:8710", "owner_job": "job-4", "from_pc": "Casita",
             "cancel": False, "state": "transferring", "title_id": "PPSA01234"}
        with Patch() as p:
            clock = p.set(S, "time", Clock())
            p.set(S, "http_get_json", seq(answers, then=Spent))
            p.set(S, "remember_installed", lambda tid: None)
            q = mini_queue(S, None)
            q._finished_installing = lambda tt: None
            err = ""
            try:
                q._run_peer_delegate(t)
            except Spent as e:
                err = repr(e)
        return t, err, clock
    row = lambda st, pct=40: {"tasks": [{"id": "job-4", "state": st, "pct": pct, "msg": "Sending"}]}   # noqa: E731
    t, err, clock = run([row("transferring")] + [None] * 80 + [row("playable", 100)])
    ok("mirror: four silent minutes do not end the row - the other PC's end does", not err and t.get("state") == "playable",
       (err, t))
    t, err, clock = run([row("transferring")] + [None] * 200)
    ok("mirror: five silent minutes end it as lost touch - it may still be sending, Retry looks again",
       not err and t.get("state") == "error" and "Lost touch with Casita" in (t.get("msg") or "")
       and "stopped reporting" not in (t.get("msg") or "") and 300 <= sum(clock.slept) <= 310, (err, t, sum(clock.slept)))
    ok("mirror: ...in words that carry their key, the other PC's name among their arguments (err_said)",
       said_key(t) == "q_err_lost_pc" and ((t.get("err_said") or {}).get("args") or {}).get("pc") == "Casita", t)
    t, err, clock = run([row("transferring")] + [{"tasks": []}] * 30)
    ok("mirror: an answer without the row still ends it as before (the job was cleared there)",
       not err and t.get("state") == "error" and "stopped reporting" in (t.get("msg") or ""), (err, t))
    t, err, clock = run([row("transferring")] + [None] * 67 + [row("transferring")] + [None] * 67 + [row("playable", 100)])
    ok("mirror: a silence, an answer, then another silence - each under five minutes - do not end the row",
       not err and t.get("state") == "playable", (err, t, sum(clock.slept)))


# ------------------------------------------------------------------------------------------------ #
# github (C5)                                                                                      #
# ------------------------------------------------------------------------------------------------ #
def t_github(S, N, P):
    url = "https://example.invalid/x.zip"
    body = filler(1000, seed=13)

    def follow(steps):
        calls = []

        def f(hop, lane, u, hdrs, timeout, on_headers, https_only, use_proxy):
            calls.append(dict(hdrs or {}))
            step = steps.pop(0) if steps else None
            if step is None:
                raise AssertionError("no more answers")
            return step(hdrs or {}, on_headers)
        return f, calls

    def drop_at(n):
        def s(hdrs, on_headers):
            sink = on_headers(200, {"content-length": str(len(body))})
            sink(body[:n])
            raise N.NetError("connect", "reset after %d" % n, "py")
        return s

    def fail(kind):
        def s(hdrs, on_headers):
            raise N.NetError(kind, "the gap", "py")
        return s

    def rest(hdrs, on_headers):
        at = int(str(hdrs.get("Range")).split("=")[1].split("-")[0])
        sink = on_headers(206, {"content-range": "bytes %d-%d/%d" % (at, len(body) - 1, len(body))})
        sink(body[at:])
        return 206, {}, b"", url

    def fresh(tag):
        d = tmpdir("gh-" + tag)
        return os.path.join(d, "x.zip.part")
    # a drop, then the gap fails a lookup: asked again after a wait, and the file is whole
    with Patch() as p:
        clock = p.set(N, "time", Clock())
        p.set(N, "_lane_order", lambda host, lanes: ["py"])
        f, calls = follow([drop_at(600), fail("dns"), rest])
        p.set(N, "_follow", f)
        dest = fresh("a")
        err = ""
        try:
            res = N.download(url, dest, progress_cb=lambda d, t: None, expect_size=len(body), resume_key="k1")
        except Exception as e:                       # noqa: BLE001
            err, res = repr(e), {}
    ok("github: a drop, then a lookup that fails in the gap - asked again after a wait, and the file is whole",
       not err and res.get("bytes") == len(body) and open(dest, "rb").read() == body and len(calls) == 3
       and sum(clock.slept) >= 2 + 4, (err, res, len(calls), clock.slept[:4]))
    # a cancel while it waits
    with Patch() as p:
        p.set(N, "time", Clock())
        p.set(N, "_lane_order", lambda host, lanes: ["py"])
        f, calls = follow([drop_at(600), rest])
        p.set(N, "_follow", f)
        told = [0]

        class Stop(Exception):
            pass

        def cb(d, t):
            # (the first 600 is the transfer's own report; another 600 can only come from the wait before the next try)
            if d == 600:
                told[0] += 1
                if told[0] >= 2:
                    raise Stop()
        raised = False
        try:
            N.download(url, fresh("b"), progress_cb=cb, expect_size=len(body), resume_key="k2")
        except Stop:
            raised = True
        except Exception:                            # noqa: BLE001
            raised = False
    ok("github: a cancel while it waits ends the download there", raised and len(calls) == 1, (raised, len(calls)))
    # no bytes ever: fails at once, as before
    with Patch() as p:
        clock = p.set(N, "time", Clock())
        p.set(N, "_lane_order", lambda host, lanes: ["py"])
        f, calls = follow([fail("dns")])
        p.set(N, "_follow", f)
        kind = ""
        try:
            N.download(url, fresh("c"), expect_size=len(body), resume_key="k3")
        except N.NetError as e:
            kind = e.kind
    ok("github: no byte ever came - the lookup that fails ends it at once, as before (a PC with no route out)",
       kind == "dns" and len(calls) == 1 and sum(clock.slept) == 0, (kind, len(calls), clock.slept))
    # a kept part, while the host was just found unreachable
    with Patch() as p:
        p.set(N, "time", Clock())
        p.set(N, "_lane_order", lambda host, lanes: ["py"])
        dest = fresh("d")
        put(dest, body[:600])
        with open(dest + ".key", "w") as fk:
            fk.write("k4")
        p.set(N, "_down", {"example.invalid": (N.NetError("dns", "x", "py"), N.time.time() + 30)})
        f, calls = follow([rest])
        p.set(N, "_follow", f)
        err = ""
        try:
            res = N.download(url, dest, expect_size=len(body), resume_key="k4")
        except Exception as e:                       # noqa: BLE001
            err, res = repr(e), {}
        f2, calls2 = follow([rest])
        p.set(N, "_follow", f2)
        kind = ""
        try:
            N.download(url, fresh("e"), expect_size=len(body), resume_key="k5")
        except N.NetError as e:
            kind = e.kind
    ok("github: a kept part is carried on although the host was just found unreachable - a new download is not",
       not err and res.get("bytes") == len(body) and res.get("resumed_from") == 600 and len(calls) == 1
       and kind == "dns" and not calls2, (err, res, len(calls), kind, calls2))
    # fetch_file keeps the part when the lookup failed
    part = fresh("f")

    def dl(u, dest, **k):
        put(dest, body[:600])
        with open(dest + ".key", "w") as fk:
            fk.write("k6")
        raise N.NetError("dns", "the gap", "py")
    with Patch() as p:
        p.set(P.netlane, "download", dl)
        fok, got, info = P.fetch_file(url, part, expect_size=len(body), name="x.zip")
    ok("github: fetch_file keeps the part and its key when the lookup failed - the next press carries on",
       fok is False and info.get("keep") is True and info.get("code") == "stopped" and os.path.isfile(part)
       and os.path.isfile(part + ".key"), info)
    # a PC with no route out, and a part an earlier press left: the lookup's own words, the part kept
    part2 = fresh("g")
    put(part2, body[:600])
    with open(part2 + ".key", "w") as fk:
        fk.write(url)                                # (fetch_file's key with no digest: the part a download carries on)

    def offline(u, dest, **k):
        raise N.NetError("dns", "no route out", "py")
    with Patch() as p:
        p.set(P.netlane, "download", offline)
        fok, got, info = P.fetch_file(url, part2, expect_size=len(body), name="x.zip")
    ok("github: a PC with no route out and a part an earlier press left - the lookup's own words, and the part kept",
       fok is False and info.get("code") == "dns" and info.get("keep") is True
       and info.get("sentence") == N.sentence("dns", N.host_of(url)) + "." and os.path.isfile(part2)
       and os.path.isfile(part2 + ".key"), info)
    # ...but a part another release left (another key) is thrown away by the download first: when a lookup then fails,
    # every byte the part holds came in this press - the bytes stopped arriving, it is no PC without a route out
    part3 = fresh("h")
    put(part3, filler(3000, seed=5))
    with open(part3 + ".key", "w") as fk:
        fk.write("another release")
    with Patch() as p:
        p.set(N, "time", Clock())
        p.set(N, "_lane_order", lambda host, lanes: ["py"])
        p.set(N, "_down", {})
        f, calls = follow([drop_at(600)] + [fail("dns")] * 40)
        p.set(N, "_follow", f)
        fok, got, info = P.fetch_file(url, part3, name="x.zip")
    ok("github: a lookup that fails after a part another release left was thrown away - what the part holds came in this "
       "press, so the download stopped arriving, not a PC with no route out",
       fok is False and info.get("code") == "stopped" and info.get("keep") is True and os.path.isfile(part3)
       and os.path.getsize(part3) == 600, (info, os.path.getsize(part3) if os.path.isfile(part3) else None, len(calls)))
    # a server that ignores Range, cut short every time: the download ends by itself once its tries stop getting further
    # than the file has been - not with the bar falling to 0 and climbing again for ever
    big = filler(4000, seed=17)
    cuts = [0.50, 0.48, 0.52, 0.47, 0.53, 0.49, 0.51, 0.46, 0.54, 0.45, 0.55]
    with Patch() as p:
        clock = p.set(N, "time", Clock())
        p.set(N, "_lane_order", lambda host, lanes: ["py"])
        p.set(N, "_down", {})
        asked = []

        def ignores(hop, lane, u, hdrs, timeout, on_headers, https_only, use_proxy):
            asked.append(dict(hdrs or {}).get("Range"))
            if len(asked) > 120:
                raise AssertionError("asked %d times - a loop that does not end" % len(asked))
            sink = on_headers(200, {"content-length": str(len(big))})
            sink(big[:int(len(big) * cuts[(len(asked) - 1) % len(cuts)])])
            raise N.NetError("connect", "the connection was cut", "py")
        p.set(N, "_follow", ignores)
        kind, err = "", ""
        try:
            N.download(url, fresh("i"), expect_size=len(big), resume_key="k10")
        except N.NetError as e:
            kind = e.kind
        except Exception as e:                       # noqa: BLE001
            err = repr(e)
    ok("github: a server that ignores Range and is cut short every time - the download ends by itself once its tries stop "
       "getting further than the file has been",
       kind == "connect" and not err and 10 <= len(asked) <= 40 and sum(clock.slept) >= 60,
       (kind, err, len(asked), sum(clock.slept)))
    # a kept part longer than the file - a 416 that states a smaller size, or a release size smaller than the part - is
    # started again from byte 0, and that new file has a minute of its own: a drop then is asked again
    for label, size, answers in (
            ("a 416 that states a smaller size", 0,
             [lambda hdrs, on_headers: (416, {"content-range": "bytes */%d" % len(body)}, b"", url), drop_at(600), rest]),
            ("a release size smaller than the part", len(body), [drop_at(600), rest])):
        with Patch() as p:
            p.set(N, "time", Clock())
            p.set(N, "_lane_order", lambda host, lanes: ["py"])
            p.set(N, "_down", {})
            dest = fresh("j")
            put(dest, filler(1200, seed=19))
            with open(dest + ".key", "w") as fk:
                fk.write("k11")
            f, calls = follow(list(answers))
            p.set(N, "_follow", f)
            err = ""
            try:
                res = N.download(url, dest, expect_size=size, resume_key="k11")
            except Exception as e:                   # noqa: BLE001
                err, res = repr(e), {}
        ok("github: a kept part longer than the file (%s) starts again from byte 0 - and a drop then is asked again"
           % label, not err and res.get("bytes") == len(body) and open(dest, "rb").read() == body
           and len(calls) == len(answers), (err, res, len(calls)))


# ------------------------------------------------------------------------------------------------ #
# page (C11, the page's half)                                                                      #
# ------------------------------------------------------------------------------------------------ #
PAGE_BODY = r"""
NET=function(u){ return {__reject:"off"}; };
var r1=null; phbJobWatch("job-1",null,"",null,PC).then(function(x){ r1=x; });
await advance(90000);
OUT.at90=r1;
await advance(5*60000);
OUT.at390=r1;
var r2=null, phase="off";
NET=function(u){ if(phase==="off") return {__reject:"off"};
  return phase==="run"?{ok:true,job_id:"job-2",state:"downloading",done:NOW,total:1e12,pct:1,msg:"x"+NOW}
                      :{ok:true,job_id:"job-2",state:"done",msg:"ok"}; };
phbJobWatch("job-2",null,"",null,PC).then(function(x){ r2=x; });
await advance(4*60000); phase="run"; await advance(5000); phase="off"; await advance(4*60000);
OUT.back=r2;
phase="done"; await advance(5000);
OUT.done=r2;
OUT.tone=[phbFailTone({ok:false,lost:true,error:"x"}), phbFailTone({ok:false,error:"x"}), phbFailTone(null)];
"""


def t_page():
    try:
        import test_phb_lanes as L                   # noqa: E402  (the node harness and its fake DOM)
    except Exception as e:                           # noqa: BLE001
        ok("page: the node harness loads", False, repr(e))
        return
    html = io.open(WEB, encoding="utf-8").read()
    page = L.Page(html)
    en = page.en()
    js = (L.harness(page) + "\n(async function(){\n" + PAGE_BODY +
          "\n})().then(function(){ console.log(JSON.stringify(OUT)); },"
          "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n")
    o = L.run_js(js)
    if o.get("__error"):
        ok("page: the watch runs clean under node", False, o["__error"])
        return
    said = en.get("phb_lost_touch") or ""
    ok("page: a minute and a half without an answer does not end the watch (twenty misses ended it)",
       o.get("at90") is None, o.get("at90"))
    ok("page: five minutes without an answer end it - lost touch, in its own words, never \"load it again\"",
       isinstance(o.get("at390"), dict) and o["at390"].get("lost") is True and o["at390"].get("error") == said
       and said and "load it again" not in said.lower(), (o.get("at390"), said))
    ok("page: answers in between start the silence over - the watch goes on, and ends with the job",
       o.get("back") is None and isinstance(o.get("done"), dict) and o["done"].get("ok") is True, (o.get("back"), o.get("done")))
    up_one = page.fn("phbUpOne")
    ok("page: a watch that lost touch is said as a warning, not a failure - by the Update and every Update all row",
       o.get("tone") == ["warn", "err", "err"] and 'toast(errText(r,t("phb_failed")),phbFailTone(r));' in up_one,
       (o.get("tone"), len(up_one)))


def t_keys(S):
    """A failed transfer row's sentence with its key (`err_said`): the Queue says it in the reader's language (phbErrSaid,
    in qUnitMid) - so the page has each key with the PC's English, and names it with the other keys the PC sends."""
    try:
        import test_phb_lanes as L                   # noqa: E402
    except Exception as e:                           # noqa: BLE001
        ok("keys: the page loads", False, repr(e))
        return
    import re
    page = L.Page(io.open(WEB, encoding="utf-8").read())
    en = page.en()
    named = set(re.findall(r'"([a-z0-9_]+)"', page.var("DIAG_SAID") or ""))
    off = [k for k in ROW_KEYS if S.SENTENCE_EN.get(k) is None or en.get(k) != S.SENTENCE_EN.get(k) or k not in named]
    ok("keys: every failed transfer row's key - and every key of a row at work whose link dropped - is the page's, with the "
       "PC's English, named with the keys the PC sends", not off, off)


# ------------------------------------------------------------------------------------------------ #
# the run                                                                                          #
# ------------------------------------------------------------------------------------------------ #
def perturb():
    srcs = {"server": os.path.join(COMPANION, "server.py"), "netlane": os.path.join(COMPANION, "netlane.py"),
            "payloads": os.path.join(COMPANION, "payloads.py"), "web": os.path.join(ROOT, "web", "index.html")}
    texts = dict((k, io.open(v, encoding="utf-8", newline="").read()) for k, v in srcs.items())
    bad = []
    pick = sys.argv[sys.argv.index("--pick") + 1] if "--pick" in sys.argv else ""
    for label, which, old, new, reds in PERTURB:
        if pick and pick not in label:
            continue
        n = texts[which].count(old)
        if n != 1:
            bad.append("%s: its text matched %d times" % (label, n))
            print("%-90s UNMATCHED (%d)" % (label[:90], n))
            continue
        if "--texts" in sys.argv:
            continue
        d = tempfile.mkdtemp(prefix="pms-wifi-xfer-p-")
        path = os.path.join(d, os.path.basename(srcs[which]))
        io.open(path, "w", encoding="utf-8", newline="").write(texts[which].replace(old, new))
        arg = ["--web", path] if which == "web" else ["--use", "%s=%s" % (which, path)]
        # (the child is this suite, on the perturbed copy; it loads the companion in-process, in test mode, on WORK)
        groups = sorted(set(red.split(":", 1)[0] for red in reds))
        child = subprocess.run([sys.executable, os.path.abspath(__file__), "--json", "--only", ",".join(groups)] + arg,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
        out = child.stdout.decode("utf-8", "replace")
        line = [x for x in out.splitlines() if x.startswith("RESULTS ")]
        res = json.JSONDecoder().raw_decode(line[-1][8:])[0] if line else {}   # (a thread's print can follow it on the line)
        crashed = [k for k in res if k.startswith("(no group crashes") and res[k] is False]
        still = [nm for nm in reds if not any(k.startswith(nm) and v is False for k, v in res.items())]
        if crashed and still:
            still = [nm for nm in still if not any(c.split(": ", 1)[-1].rstrip(")") == nm.split(":", 1)[0]
                                                    for c in crashed)]
        print("%-90s %s" % (label[:90], "red" if not still else "STILL GREEN: %s" % still))
        if still:
            bad.append(label)
        shutil.rmtree(d, ignore_errors=True)
    print("perturbations: %d, still green or unmatched: %d"
          % (len([x for x in PERTURB if not pick or pick in x[0]]), len(bad)))
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


def main():
    if "--perturb" in sys.argv or "--texts" in sys.argv:
        rc = perturb()
        shutil.rmtree(WORK, ignore_errors=True)
        return rc
    S, N, P = modules()
    groups = [("handoff", lambda: t_handoff(S)), ("push", lambda: t_push(S)), ("pull", lambda: t_pull(S)),
              ("install", lambda: t_install(S)), ("copy", lambda: t_copy(S)), ("mirror", lambda: t_mirror(S)),
              ("github", lambda: t_github(S, N, P)), ("page", t_page), ("keys", lambda: t_keys(S))]
    for name, fn in groups:
        if ONLY and name not in ONLY:
            continue
        try:
            fn()
        except Exception:                            # noqa: BLE001
            import traceback
            ok("(no group crashes: %s)" % name, False, traceback.format_exc()[-1800:])
    names = [n for n, _g in RESULTS]
    failed = [n for n, good in RESULTS if not good]
    if len(set(names)) != len(names):
        failed.append("(check names are unique)")
        print("FAIL check names are not unique: %s" % sorted(set(n for n in names if names.count(n) > 1)))
    if "--json" in sys.argv:
        print("RESULTS " + json.dumps(dict((n, good) for n, good in RESULTS)))
    shutil.rmtree(WORK, ignore_errors=True)
    if failed:
        print("test_wifi_xfer: %d of %d checks FAILED" % (len(failed), len(RESULTS)))
        return 1
    print("test_wifi_xfer: OK (%d checks)" % len(RESULTS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
