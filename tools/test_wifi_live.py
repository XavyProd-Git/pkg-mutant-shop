# -*- coding: utf-8 -*-
"""When a console counts as there, and what one missed look may decide (4.0.4, Wi-Fi).

ON WI-FI A LOOK CAN STALL FOR SECONDS: a lost SYN that Windows retries a second later, an access point's queue holding
megabytes of a package's pull ahead of a small health question, a power-save wake. One look that missed was believed:
a running shop was started over, ten queued installs held for a minute and more, a console back at a new lease was
looked for every 30 minutes, the header said "offline" beside a list that said online, and a console that was simply
off was "the shop is not loaded". What holds now:

  W-B5  up(): a console that answered a moment ago and missed one look is looked at again two seconds after that look,
        not eight; its file API's "not answering" is believed four seconds, not twenty; a folder app whose room could
        not be counted is not refused with "free some space there"
  W-B1  the PS4 autostart hands GoldHEN our payload only after three 4 s looks a pass apart missed with nothing heard
        since, the liveness record says the shop is gone, and nothing of this PC's is at work with that console (a
        running row of THAT console, a library stream to it still running, a pull that ended under AUTOSTART_BUSY_S
        ago) - and the only ports it touches are FTP's (never 9090); "Start it there" looks twice, 2 s apart, before
        anything is sent
  W-B3  a queue row looks twice more, 3 s apart, before it holds a console the liveness record says is there; the
        pending tick looks 4 s; one missed look of a console that answers does not restart its quiet minute; installs
        held for a console whose record says it has answered without a break for that minute go on at the next look,
        in the tick's one look at that console's facts
  A3    a quiet console that knows its id is looked for at the address another PC of the house names for it and at the
        addresses that asked this PC lately - a few looks a pass, each address seldom, never this PC's, a known PC's
        or a saved console's address, and nothing is ever added from a hint
  W-B6  /api/health's ps5_* / ps4_* keys follow the liveness record while it says the console answered (booleans
        still), and the page reads the first console of a kind from its console_list entry when that entry says
  W-B8  /api/health reads each console readout stale-while-revalidate: no poll waits for a call it has an earlier
        answer of, polls that overlap ask the console once, one with no answer yet waits HEALTH_FIRST_S at most (the
        consoles' own health as long as its one shared look takes); one FTP look shared with helper_status (believed a
        minute when its ports only timed out); "not answering" painted from the second missed poll; 8 s for the first
        PC a console's page tries
  D4    a console nothing at its address answers is "unreachable", in words of its own - asked only when its shop's
        port does not answer, kept 30 s per console and address, a PS4 by its FTP greeting alone, "looking for it" for
        120 s after the tracker found it quiet; a test-mode run asks nobody
  4.0.4, where these meet the house's queue and the road back:
        the autostart asks each PC of the house that is on, or was heard from within two minutes, for its own rows -
        all at once - and hands nothing over while one of them is at work with that PS4 or does not answer, a held pass
        spending no try; a console another PC of the house is at work with reads "checking" in console_list, never
        "offline"; /api/health's "road" names a console that could not come to this PC for a file, nothing from it since,
        and the pill then says it cannot reach this PC, the check's own sentence its tip; health connects inline to no
        other console for its running title; the single-instance guard counts a copy that answers late as there; the
        pill's tip goes with "not answering", and a console picked then paints no pill from the health before it

No console and no network: console_probe, the bridges' looks, Payload Manager, Sony's discovery and the FTP greeting
are stand-ins; urllib and sockets refuse anything else; every address is made up (10.250.x.x); nothing listens on any
port. The page's functions are lifted out of web/index.html and run in node.

    python tools/test_wifi_live.py
    python tools/test_wifi_live.py --perturb     each perturbation below must turn at least one check red
"""
import inspect
import io
import json
import os
import socket as _real_socket
import subprocess
import sys
import tempfile
import threading
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
PAGE = os.path.join(ROOT, "web", "index.html")
_CFG_DIR = tempfile.mkdtemp(prefix="pms-wifi-live-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
os.environ.setdefault("PMS_TEST_MODE", "1")
sys.path.insert(0, COMPANION)
sys.path.insert(0, HERE)
for _st in (sys.stdout, sys.stderr):
    try:
        _st.reconfigure(errors="backslashreplace")
    except Exception:                                 # noqa: BLE001
        pass

# (perturbation, which file, the text in it, what it becomes) - each must turn at least one check red
PERTURB = [
    # W-B5
    ("a missed look of a console that answered lately is believed eight seconds", "py",
     "    UP_TTL_DOWN_LATELY = 2.0\n", "    UP_TTL_DOWN_LATELY = 8.0\n"),
    ("...counted from the start of the look", "py",
     "ok, time.time(), self.UP_TTL_DOWN_LATELY", "ok, now, self.UP_TTL_DOWN_LATELY"),
    ("a file API that failed once is believed twenty seconds", "py",
     "    FS_TTL_DOWN_LATELY = 4.0", "    FS_TTL_DOWN_LATELY = 20.0"),
    ("a room that could not be counted is refused", "py",
     "                if more >= 1 << 62:\n", "                if False:\n"),
    # W-B1
    ("autostart hands over after two missed looks", "py", "AUTOSTART_MISSES = 3 ", "AUTOSTART_MISSES = 2 "),
    ("autostart's look is 1.2 s", "py", "AUTOSTART_PROBE_S = 4.0 ", "AUTOSTART_PROBE_S = 1.2 "),
    ("autostart does not ask the liveness record", "py",
     "        if n + 1 < AUTOSTART_MISSES or word is not False:\n", "        if n + 1 < AUTOSTART_MISSES:\n"),
    ("an answer to anybody does not start autostart's count again", "py",
     "            n = 0                      # (somebody heard it", "            pass                       # (somebody heard it"),
    ("autostart's own looks are no liveness looks", "py",
     "            fleet.live_note(ip, bool(h), h if isinstance(h, dict) else None)     # (this look is a liveness look too)\n",
     "            pass\n"),
    ("autostart over a running queue row", "py",
     "        return any(t.get(\"console\") in fids and t.get(\"state\") in RUNNING for t in q.snapshot())",
     "        return False"),
    ("autostart over a console that is pulling from this PC", "py",
     "    if seen and 0 <= time.time() - seen < AUTOSTART_BUSY_S:\n        return True\n", ""),
    ("autostart held off by any request from the console's address", "py",
     "    seen = _PULLED_BY.get(ip)\n", "    seen = _SEEN_FROM.get(ip)\n"),
    ("a library pull is not noted", "py",
     "                _PULLED_BY[self.client_address[0]] = time.time()     # (4.0.4 Wi-Fi", "                pass  # (4.0.4 Wi-Fi"),
    ("autostart with the console's FTP closed", "py",
     "        if not (is_open(ip, c.get(\"ftp_port\") or 2121) or is_open(ip, 1337)):\n            continue\n", ""),
    ("Start it there looks once", "py",
     "    if not up:\n        time.sleep(START_SHOP_AGAIN_S)\n        up = console_probe(ip, timeout=START_SHOP_ASK_S)\n", ""),
    ("Start it there's look is 1.5 s", "py", "START_SHOP_ASK_S = 4.0 ", "START_SHOP_ASK_S = 1.5 "),
    ("Start it there makes its second look at once", "py", "        time.sleep(START_SHOP_AGAIN_S)\n", "        pass\n"),
    ("a running queue row of any console holds a PS4's autostart", "py",
     "if str(getattr(fleet.bridge(f), \"ip\", \"\")) == str(ip))", "if True)"),
    ("a pull holds the autostart off for ever", "py", "AUTOSTART_BUSY_S = 120.0 ", "AUTOSTART_BUSY_S = 1e12 "),
    ("a stream that is running is no work with that console", "py",
     "        if _PULLING.get(str(ip), 0) > 0:\n            return True\n", "        pass\n"),
    ("a stream of a library file is not counted while it runs", "py",
     "            _pull_note(peer_ip, 1)       # (4.0.4 Wi-Fi", "            pass  # (4.0.4 Wi-Fi"),
    ("...nor its end", "py", "            _pull_note(peer_ip, -1)\n", "            pass\n"),
    ("the end of a stream is no pull just now", "py", "        if step < 0:\n            _PULLED_BY[ip] = time.time()\n", ""),
    # W-B3
    ("a queue row holds at the first missed look", "py", "    HOLD_RECHECKS = 2 ", "    HOLD_RECHECKS = 0 "),
    ("...looks again for a console nobody heard", "py",
     "        if live is not True:\n            return False\n        for _ in range(self.HOLD_RECHECKS):",
     "        for _ in range(self.HOLD_RECHECKS):"),
    ("...without a fresh connect", "py", "                bridge.up(fresh=True)\n", "                pass\n"),
    ("...with no gap between the looks", "py", "            time.sleep(self.HOLD_RECHECK_GAP_S)\n", "            pass\n"),
    ("one missed look restarts the quiet minute", "py",
     "        if was is not None and _pl_live(srv, fid) is True:\n            return \"\"\n", ""),
    ("a miss of a console the tick never heard is not noted", "py",
     "        if was is not None and _pl_live(srv, fid) is True:\n", "        if _pl_live(srv, fid) is True:\n"),
    ("held installs wait the quiet minute again", "py",
     "                held = held and (due or pl_held_settled(srv, fid))\n", "                held = held and due\n"),
    ("held installs go on for a console the record no longer says answers", "py",
     "    return bool(since) and _live_word(rec, _live_now()) is True and _live_now() - since >= PL_OWED_SETTLE_S\n",
     "    return bool(since) and _live_now() - since >= PL_OWED_SETTLE_S\n"),
    ("what is owed goes with the held installs before its turn", "py",
     "if _pl_same_console(e, cid)] if due else [], now,", "if _pl_same_console(e, cid)], now,"),
    ("the one look of a tick leaves the held installs out", "py", "                            held, cid)\n",
     "                            False, cid)\n"),
    ("the pending tick's look is 1.2 s", "py", "PL_PENDING_ASK_S = 4.0 ", "PL_PENDING_ASK_S = 1.2 "),
    ("the liveness record never says since when it answers", "py",
     "                        rec[\"on_since\"] = now ", "                        pass "),
    # A3
    ("not looked for where another PC names it", "py",
     "                told.setdefault(r[\"at\"], set()).add(r[\"cid\"])\n", "                pass\n"),
    ("...also from a PC that does not answer now", "py",
     "    for _via, _pid, rows in _peer_console_rows(peers):\n",
     "    for _via, _pid, rows in _peer_console_rows(peers, online_only=False):\n"),
    ("not looked for where it called this PC from", "py",
     "        out.append((ip, frozenset(want)))\n", "        pass\n"),
    ("a known PC's address asked", "py", " or ip in pcs or not _private_v4(ip)", " or not _private_v4(ip)"),
    ("this PC's own address asked", "py", " or ip in mine or ip in pcs", " or ip in pcs"),
    ("a saved console's address asked", "py", "if (ip in told or ip in held or ip in mine", "if (ip in told or ip in mine"),
    ("no cap on the looks of a pass", "py", "        if asked >= CON_HINT_MAX:\n            break\n", ""),
    ("an address asked again at once", "py",
     "                or 0 <= now - tried.get(ip, -1e18) < CON_HINT_SEEN_S):", "                ):"),
    ("an address that asked this PC long ago is asked", "py",
     "if 0 <= now - float(t or 0) < CON_HINT_RECENT_S),", "if True),"),
    ("an address another PC names is asked again every pass", "py",
     "        if not 0 <= now - tried.get(ip, -1e18) < CON_HINT_PEER_S:\n", "        if True:\n"),
    ("...or only after the longer wait", "py", "tried.get(ip, -1e18) < CON_HINT_PEER_S:\n",
     "tried.get(ip, -1e18) < CON_HINT_SEEN_S:\n"),
    ("...or after ten minutes", "py", "CON_HINT_PEER_S = 120.0 ", "CON_HINT_PEER_S = 600.0 "),
    ("an address that asked this PC at any time is asked", "py", "CON_HINT_RECENT_S = 600.0 ", "CON_HINT_RECENT_S = 1e12 "),
    ("another console's answer taken from a hint", "py",
     "        if isinstance(h, dict) and str(h.get(\"console_id\") or \"\") in ids:\n", "        if isinstance(h, dict):\n"),
    ("hints asked in test mode with no opt-in", "py",
     "    if PMS_TEST_MODE and not _CON_HINTS_IN_TEST:\n        return []\n", ""),
    ("the tracker never asks the hints", "py",
     "        heard.extend(_hinted_consoles(conf, silent, peers, heard))\n", "        pass\n"),
    # W-B6
    ("health's PS5 keys do not follow the liveness record", "py",
     "            if b is not None and _lv5 is True and _rec5.get(\"engine_ready\") is not None:\n", "            if False:\n"),
    ("health's PS4 keys do not follow the liveness record", "py",
     "            if _b4 is not None and _lv4 is True and _rec4.get(\"engine_ready\") is not None:\n", "            if False:\n"),
    ("the pill reads the first console of a kind from the health keys only", "web",
     "  if(c && c.ip && String(c.ip)===out.ip && e && (e.online===true || e.online===false)\n",
     "  if(false && c && c.ip && String(c.ip)===out.ip && e && (e.online===true || e.online===false)\n"),
    # W-B8
    ("helper_status makes an FTP look of its own", "py",
     "            res[\"ftp\"] = self.ftp_seen()\n", "            res[\"ftp\"] = self.ftp_ok(timeout=1.2)\n"),
    ("health makes an FTP look of its own", "py",
     "                ftp_on = b.ftp_seen(until=_hw) if b else False", "                ftp_on = b.ftp_ok() if b else False"),
    ("a look whose ports only timed out is believed HEALTH_MEMO_S", "py", "    FTP_QUIET_S = 60.0 ", "    FTP_QUIET_S = 11.0 "),
    ("...because it is never told from a fast no", "py", "(not ok) and time.monotonic() - t0 >= 1.0", "False"),
    ("...or every FTP look is believed a minute, a fast no too", "py",
     "(self.FTP_QUIET_S if (not ok) and time.monotonic() - t0 >= 1.0 else HEALTH_MEMO_S)", "self.FTP_QUIET_S"),
    ("health asks the running title on every poll", "py",
     "lambda: (b.running_title(ttl=HEALTH_MEMO_S) or {}, HEALTH_MEMO_S),",
     "lambda: (b.running_title() or {}, HEALTH_MEMO_S),"),
    ("a readout health has an older answer of is waited for", "py",
     "    if had is not None:\n        return had[1]\n    if until is None:", "    if until is None:"),
    ("a poll that comes while a look runs starts one of its own", "py", "            go = ev is None\n",
     "            go = True\n"),
    ("health waits for a readout it has no answer of however long it takes", "py",
     "            _hw = time.monotonic() + HEALTH_FIRST_S\n", "            _hw = None\n"),
    ("the consoles' own health is not waited for even the first time", "py",
     "    return _health_read(b, \"health\", look, first={}) or {}\n",
     "    return _health_read(b, \"health\", look, first={}, until=0) or {}\n"),
    ("a readout that could not be asked yet reads as an answer of nothing", "py",
     "    return got[1] if (got is not None and got[0] >= now) else first\n",
     "    return got[1] if (got is not None and got[0] >= now) else {\"shadowmount\": False}\n"),
    ("an answer kept from long ago stands in for a new one", "py",
     "            if had is not None and not 0 <= now - had[0] < had[2] + HEALTH_STALE_S:\n"
     "                had = None                           # (too old to stand in: asked as if nothing were kept)\n", ""),
    ("...or comes back after the wait for a new one ran out", "py",
     "    return got[1] if (got is not None and got[0] >= now) else first\n",
     "    return got[1] if got is not None else first\n"),
    ("health asks the helpers inline again", "py",
     "                _helpers = (_health_read(b, \"helpers\", lambda: (b.helper_status() or {}, HEALTH_MEMO_S), first={},\n"
     "                                         until=_hw) if (b and reachable) else {}) or {}\n",
     "                _helpers = (b.helper_status() if (b and reachable) else {}) or {}\n"),
    ("not answering painted at the first missed poll", "web", "if(++_hMiss>=2){", "if(++_hMiss>=1){"),
    ("an answer does not start the miss count again", "web", "    _pcMiss=0;_hMiss=0;", "    _pcMiss=0;"),
    ("the first PC a console's page tries gets 4 s", "web", "i===0?8000:4000", "4000"),
    # D4
    ("nothing answering is still 'the shop is not loaded'", "py",
     "            elif not out[\"shop_ok\"] and out.get(\"reach\") is False:\n", "            elif False:\n"),
    ("the reach answer is not kept", "py",
     "    if hit is not None and 0 <= t - hit[0] < ENGINE_REACH_TTL_S:\n        return hit[1]\n", ""),
    ("a test-mode run asks the network", "py",
     "        if PMS_TEST_MODE:\n            return None\n        ask = {", "        ask = {"),
    ("asked while the shop's port answers", "py",
     "                        if not b.up() and engine_reach(b, _fid) is False:\n",
     "                        if engine_reach(b, _fid) is False:\n"),
    ("a PS4 is asked for Payload Manager and Sony's discovery", "py",
     "(\"ftp\",) if ps4 else (\"pm\", \"ddp\")", "(\"ftp\", \"pm\", \"ddp\")"),
    ("the tracker's looking is never said", "py",
     "                            out[\"looking\"] = bool(_qa and 0 <= time.time() - _qa < 120)\n",
     "                            out[\"looking\"] = False\n"),
    ("...said however long ago the tracker found it quiet", "py",
     "out[\"looking\"] = bool(_qa and 0 <= time.time() - _qa < 120)", "out[\"looking\"] = bool(_qa)"),
    ("the reach answer is kept per console, not per address", "py",
     "    key = \"%s|%s\" % (fid, ip)\n", "    key = \"%s\" % (fid,)\n"),
    ("unreachable has no words of its own on the page", "web",
     "       :st===\"unreachable\"?\"msg_eng_detail_unreachable\"\n", ""),
    ("...nor says this PC looks for it", "web",
     "  return (st===\"unreachable\"&&e.looking)?s+t(\"msg_eng_detail_looking\"):s;", "  return s;"),
    # ---- 4.0.4 integration: the house's queue, the road back, the pill ----
    ("the autostart never asks the house", "py", "        held = house_busy(httpd, ip)\n", "        held = \"\"\n"),
    ("autostart over another PC's row at work with the PS4", "py",
     "        if any(_house_at_work_row(r, fids) for r in rows):\n            return \"%s is at work with it\" % name\n", ""),
    ("a PC of the house that does not answer lets the hand-over go on", "py",
     "        if rows is None:\n            return \"%s did not answer\" % name\n",
     "        if rows is None:\n            continue\n"),
    ("a held pass is said at every pass", "py",
     "            if _AUTOSTART_HELD.get(ip) != held:          # (one line when the reason changes, not one every pass)\n",
     "            if True:\n"),
    ("a held pass spends the 300 s", "py",
     "        held = house_busy(httpd, ip)\n        if held:\n",
     "        tried[ip] = time.time()\n        held = house_busy(httpd, ip)\n        if held:\n"),
    ("a PC off for long is asked too", "py",
     "if online or 0 <= now - heard.get(pid, 0) < AUTOSTART_PEER_RECENT_S * 1000]", "if True]"),
    ("a PC heard a minute ago is not asked", "py",
     "if online or 0 <= now - heard.get(pid, 0) < AUTOSTART_PEER_RECENT_S * 1000]", "if online]"),
    ("the PCs of the house are asked one after another", "py",
     "            th.start()\n            threads.append(th)\n        except Exception:                            # noqa: BLE001 - not asked: counted as no answer\n",
     "            th.run()\n        except Exception:                            # noqa: BLE001 - not asked: counted as no answer\n"),
    ("a console's own download in an older PC's list is a PC's work", "py",
     "                got[pid] = [x[1] for x in (house_row(r, pid, name) for r in doc[\"tasks\"]) if x is not None]\n",
     "                got[pid] = list(doc[\"tasks\"])\n"),
    ("another PC's row at work with any console counts", "py",
     "    return isinstance(row, dict) and row.get(\"console\") in fids and row.get(\"state\") in RUNNING\n",
     "    return isinstance(row, dict) and row.get(\"state\") in RUNNING\n"),
    ("a console another PC of the house is at work with reads off in console_list", "py",
     "            away = house_at_work(srv, {c.get(\"id\")}) if on is False else \"\"\n", "            away = \"\"\n"),
    ("...and its entry does not name that PC", "py", "            if away:\n                out[-1][\"elsewhere\"] = away\n", ""),
    ("a row in hand from longer ago than the house keeps one counts", "py",
     "                if st.get(\"ok\") is None or now - st[\"ok\"] > HOUSE_Q_GRACE_S:\n                    continue\n", ""),
    ("the pill keeps the keys for a console another PC is at work with", "web",
     "  if(c && c.ip && String(c.ip)===out.ip && e && e.online==null && e.elsewhere){ out.on=false; out.rdy=false; out.chk=true; return out; }\n",
     ""),
    ("health carries no road word", "py",
     "                               \"road\": road_health_word(cons, time.time()),\n",
     "                               \"road_\": road_health_word(cons, time.time()),\n"),
    ("a request from the console since does not end the road word", "py",
     "        if seen < failed:\n            out.append(", "        if True:\n            out.append("),
    ("a failed fetch of any age is a road word", "py",
     "        if not failed or not 0 <= now - failed < ROAD_WORD_S:\n", "        if not failed:\n"),
    ("a request on another address of this PC ends the road word", "py",
     "            seen = 0.0                               # (a request on another address says nothing of the told one)\n",
     "            pass\n"),
    ("the pill says ready to install beside the road word", "web",
     ":_road?t(\"msg_conn_road_closed\"):", ":"),
    ("the road word puts nothing on the pill's tip", "web",
     "  if(!tip && h && road) tip=tsub(\"diag_back_bad\",{console:String(road)});\n", ""),
    ("...it hides the firewall's tip", "web",
     "  if(!tip && h && road) tip=tsub(", "  if(h && road) tip=tsub("),
    ("another console's road word is painted on the pill's", "web",
     "String(_rl[_ri].ip||\"\")===String(_ip)", "true"),
    ("the firewall's tip stays on a pill that says not answering", "web", "      try{ fwWarnPaint(null); }catch(e){}\n", ""),
    ("a console picked after two misses paints the pill from the health before them", "web",
     " && !(typeof _hMiss===\"number\" && _hMiss>=2)) connPaint(state.health);", ") connPaint(state.health);"),
    ("health connects inline to every other console for its running title", "py",
     "                        if getattr(_ob, \"_up\", None) is False:     # (a console that is off is skipped, as before)\n",
     "                        if not _ob.up():\n"),
    ("...or asks one whose last connect failed", "py",
     "                        if getattr(_ob, \"_up\", None) is False:     # (a console that is off is skipped, as before)\n",
     "                        if False:\n"),
    ("the single-instance guard fails open on a copy that answers late", "py",
     "    except socket.timeout:\n        # (4.0.4) A SERVER TOOK THE CONNECTION", "    except ZeroDivisionError:\n        # (4.0.4) A SERVER TOOK THE CONNECTION"),
]

_SRC = {"py": os.path.join(COMPANION, "server.py"), "web": PAGE}
_TEXT = {k: io.open(p, encoding="utf-8", errors="replace").read() for k, p in _SRC.items()}
_one = os.environ.get("PMS_WIFI_PERTURB", "")
ONLY = ""                                             # a perturbation's run checks only the file it edited
if _one and "--perturb" not in sys.argv:
    _lab, _which, _old, _new = PERTURB[int(_one)]
    if _TEXT[_which].count(_old) != 1:
        raise SystemExit("PERTURB-MISS: the text occurs %d times in %s, not once"
                         % (_TEXT[_which].count(_old), os.path.basename(_SRC[_which])))
    _TEXT[_which] = _TEXT[_which].replace(_old, _new)
    ONLY = _which
if "--perturb" not in sys.argv:
    S = types.ModuleType("server")
    S.__file__ = _SRC["py"]
    sys.modules["server"] = S
    exec(compile(_TEXT["py"], S.__file__, "exec"), S.__dict__)

    # NOTHING HERE REACHES THE NETWORK: a request or a socket no stand-in caught fails at once, by name.
    def _no_network(url, *a, **k):
        raise OSError("test_wifi_live: no network (%s)" % (getattr(url, "full_url", url),))

    class _NoSock(object):
        def __init__(self, *a, **k):
            raise OSError("test_wifi_live: no network (a socket)")

    def _no_connect(*a, **k):
        raise OSError("test_wifi_live: no network (a connect to %r)" % (a[:1],))
    S.urllib.request.urlopen = _no_network
    _GUARD = types.SimpleNamespace(**dict((k, getattr(_real_socket, k)) for k in dir(_real_socket)
                                          if not k.startswith("__")))
    _GUARD.socket, _GUARD.create_connection = _NoSock, _no_connect
    S.socket = _GUARD

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, "" if cond else (" - " + str(detail)[:900])))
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


CLOCK = [1000.0]


def clock():
    """The liveness record's clock (_live_now), moved by hand."""
    stub(S, "_live_now", lambda: CLOCK[0])


class SleepRec(object):
    """server.py's `time` for one check: the real module, but sleep() only notes how long it was asked to wait."""
    def __init__(self):
        self.slept = []

    def sleep(self, s):
        self.slept.append(s)

    def __getattr__(self, k):
        return getattr(time, k)


def settle_bg(*owners, **kw):
    """Wait (at most `t` s) until no readout of /api/health's (_health_read) is being asked on these bridges."""
    end = time.monotonic() + kw.get("t", 6.0)
    while time.monotonic() < end:
        if not any((o.__dict__.get("_hr_busy") or {}) for o in owners):
            return True
        time.sleep(0.02)
    return False


def age(owner, name, by):
    """Make the readout `name` kept on `owner` (_health_read) `by` seconds older."""
    with S._HEALTH_READ_LOCK:
        m = owner._hr_memo[name]
        owner._hr_memo[name] = (m[0] - by,) + tuple(m[1:])


def health(cid, plat="ps5", ready=True):
    d = {"ok": True, "on_console": True, "version": "4.0.4", "engine_ready": ready, "console_id": cid}
    if plat == "ps4":
        d["platform"] = "ps4"
    return d


def fleet_of(*entries):
    cfg = {"consoles": [dict(e) for e in entries], "console": {"shop_port": 8710}, "ftp": {"port": 2121},
           "companion": {"port": 8710, "host": "0.0.0.0"}, "queue": {"max_parallel": 1}, "library": {},
           "device": {"id": "wifi-live-test", "name": "WIFI-LIVE-TEST"}}
    return cfg, S.Fleet(cfg)


P5 = {"id": "ps5", "name": "PS5", "ip": "10.250.1.10", "platform": "ps5", "console_id": "5a5a5a5a5a5a5a01"}
P4 = {"id": "ps4", "name": "PS4", "ip": "10.250.2.40", "platform": "ps4", "console_id": "4b4b4b4b4b4b4b02",
      "ftp_port": 2121}


# ===================================================================================================================== #
# W-B5 - up(), the file API's verdict, and the room check                                                               #
# ===================================================================================================================== #
class FakeSock(object):
    """up()'s TCP connect: each connect takes the next outcome of `plan` (False when it runs out); a miss takes 0.2 s."""
    plan, asked = [], []

    def __init__(self, *a, **k):
        self.t = None

    def settimeout(self, t):
        self.t = t

    def connect_ex(self, addr):
        FakeSock.asked.append((addr[0], addr[1], self.t))
        good = FakeSock.plan.pop(0) if FakeSock.plan else False
        if not good:
            time.sleep(0.2)
        return 0 if good else 10060

    def close(self):
        pass


def t_up():
    clock()
    stub(_GUARD, "socket", FakeSock)
    try:
        _cfg, fl = fleet_of(P5)
        b = fl.bridges["ps5"]
        fl.live_note(P5["ip"], True, health(P5["console_id"]))          # it answered a moment ago
        FakeSock.plan, FakeSock.asked = [False, False], []
        t0 = time.time()
        got = b.up()
        t1 = time.time()
        ok("W-B5: a console that answered a moment ago and misses one look gets a second, longer try (0.6 s, then 1.5 s)",
           got is False and [a[2] for a in FakeSock.asked] == [0.6, 1.5], FakeSock.asked)
        ok("W-B5: ...and its miss is counted from the end of that look", b._up_at >= t1 - 0.05,
           (round(t1 - b._up_at, 3), round(t1 - t0, 3)))
        n = len(FakeSock.asked)
        b.up()
        again_at_once = len(FakeSock.asked) - n
        b._up_at -= 2.1
        b.up()
        ok("W-B5: ...that miss is believed two seconds, not eight - then it is looked at again",
           again_at_once == 0 and len(FakeSock.asked) - n == 2, (again_at_once, FakeSock.asked[n:]))
        # a console nobody heard lately: one 0.6 s try, believed UP_TTL_DOWN
        _cfg2, fl2 = fleet_of(P5)
        b2 = fl2.bridges["ps5"]
        FakeSock.plan, FakeSock.asked = [False], []
        b2.up()
        first = [a[2] for a in FakeSock.asked]
        b2._up_at -= 2.1
        b2.up()
        mid = len(FakeSock.asked)
        b2._up_at -= 6.5
        b2.up()
        ok("W-B5: a console nobody heard lately keeps its single 0.6 s try, believed eight seconds",
           first == [0.6] and mid == 1 and len(FakeSock.asked) == 2, (first, mid, FakeSock.asked))
        # the file API: a failed call of a console that answered a moment ago is believed four seconds, not twenty
        b._up, b._up_at, b._up_ttl = True, time.time(), b.UP_TTL_DOWN
        b._fs_ok, b._fs_ok_at = False, time.time() - 5.0
        late = b._fs_http_ok()
        b._fs_ok, b._fs_ok_at = False, time.time() - 2.0
        soon = b._fs_http_ok()
        b2._up, b2._up_at, b2._up_ttl = True, time.time(), b2.UP_TTL_DOWN
        b2._fs_ok, b2._fs_ok_at = False, time.time() - 5.0
        other = b2._fs_http_ok()
        ok("W-B5: a file API call that failed on a console that answered a moment ago is tried over HTTP again after "
           "four seconds (FTP only meanwhile); one that has not answered lately keeps twenty",
           late is None and soon is False and other is False, (late, soon, other))
    finally:
        unstub()


def t_room():
    """_space_refusal: a folder app whose room could not be counted is not refused."""
    tmp = tempfile.mkdtemp(prefix="pms-wifi-room-")
    need = [(False, 1 << 62)]

    class FB(object):
        name, ip = "PS5", "10.250.1.10"

        def _shop(self, path, timeout=30, data=None):
            return {"ps5": [{"id": "internal", "label": "Internal SSD", "free": 100, "detected": True}]}

        def is_ps4(self):
            return False
    srv = types.SimpleNamespace(library=types.SimpleNamespace(file_registry={"k": tmp}),
                                fleet=types.SimpleNamespace(bridge=lambda cid: FB()),
                                queue=types.SimpleNamespace(_one_need=lambda b, dest, local, tid: need[0]))
    body = {"size": 1000, "install_key": "k", "_one": True, "_root": "/data/homebrew", "name": "Mihawk",
            "title_id": "TEST00001"}
    h = S._DetachedHandler(srv)
    cannot = h._space_refusal(dict(body), ["ps5"])
    need[0] = (False, 5000)
    full = h._space_refusal(dict(body), ["ps5"])
    ok("W-B5: a folder app whose room could not be counted (the console stopped answering while its folders were "
       "listed) is not refused with 'free some space' - and one that does not fit still is",
       cannot is None and "free some space there" in str(full), (cannot, full))


# ===================================================================================================================== #
# W-B1 - the PS4 autostart, and "Start it there"                                                                        #
# ===================================================================================================================== #
class AstRig(object):
    def __init__(self, rows=None, extra=()):
        self.cfg, self.fleet = fleet_of(P4, *extra)
        self.rows = list(rows or [])
        self.queue = types.SimpleNamespace(snapshot=lambda: list(self.rows))
        self.probes, self.ports, self.handed = [], [], []
        self.answer, self.ftp = None, True

    def probe(self, ip, timeout=1.5):
        self.probes.append(timeout)
        return dict(self.answer) if self.answer else None

    def port_open(self, ip, port, timeout=0.4):
        self.ports.append(port)
        return self.ftp

    def start(self, ip, log=None, bridge=None, cfg=None):
        self.handed.append(ip)
        return "started the shop on %s (stand-in)" % ip

    def go(self, tried, misses):
        return S.autostart_pass(self, tried, misses, probe=self.probe, port_open=self.port_open, start=self.start,
                                log=lambda m: None)


def t_autostart():
    clock()
    try:
        ip = P4["ip"]
        # 1. a PS4 on with no shop: handed over at the third missed look, a pass apart - not before
        r = AstRig()
        tried, misses, by = {}, {}, []
        for k in range(3):
            CLOCK[0] = 1000.0 + 30.0 * k
            by.append(list(r.go(tried, misses)))
        ok("W-B1: a PS4 whose shop is gone is handed our payload at the third missed look, a pass apart - not at the "
           "first or second", by == [[], [], [ip]], by)
        ok("W-B1: ...each look waits 4 s, not 1.2", r.probes and all(t == 4.0 for t in r.probes), r.probes)
        ok("W-B1: ...and the only ports it touches are its FTP's - never GoldHEN's loader on 9090",
           r.ports and 9090 not in r.ports and set(r.ports) <= {2121, 1337}, r.ports)
        CLOCK[0] = 1090.0
        ok("W-B1: ...and not again within 300 s", r.go(tried, misses) == [], r.handed)
        # 2. three missed looks, but the liveness record says it answered within LIVE_FRESH_S
        r = AstRig()
        CLOCK[0] = 2000.0
        r.fleet.live_note(ip, True, health(P4["console_id"], "ps4"))
        misses = {ip: (2, 2001.0)}
        CLOCK[0] = 2010.0
        ok("W-B1: a look that misses while the liveness record says the console answered 10 s ago hands nothing over",
           r.go({}, misses) == [], (r.handed, misses))
        # 3. somebody heard it after this loop's last miss: the count starts again
        r = AstRig()
        CLOCK[0] = 3005.0
        r.fleet.live_note(ip, True, health(P4["console_id"], "ps4"))
        for t in (3050.0, 3060.0):
            CLOCK[0] = t
            r.fleet.live_note(ip, False)
        CLOCK[0] = 3100.0
        misses = {ip: (2, 3001.0)}
        got = r.go({}, misses)
        ok("W-B1: an answer anybody heard after the last missed look starts the count again",
           got == [] and misses.get(ip, (0,))[0] == 1, (got, misses))

        # 4. nothing of this PC's may be at work with that console
        def due(rows=None, pulled=None, seen=None, streams=None, extra=()):
            rr = AstRig(rows, extra)
            for t in (4000.0, 4010.0):
                CLOCK[0] = t
                rr.fleet.live_note(ip, False)
            CLOCK[0] = 4100.0
            stub(S, "_PULLED_BY", dict(pulled or {}))
            stub(S, "_SEEN_FROM", dict(seen or {}))
            stub(S, "_PULLING", dict(streams or {}))
            try:
                return rr.go({}, {ip: (2, 4001.0)})
            finally:
                unstub()
                clock()
        busy_row = due(rows=[{"console": "ps4", "state": "transferring", "lane": "install"}])
        pulling = due(pulled={ip: time.time()})
        page = due(seen={ip: time.time()})
        idle = due()
        ok("W-B1: no hand-over while a queue row of that console runs, or while it pulls a file of this PC's library - "
           "and one when neither", busy_row == [] and pulling == [] and idle == [ip], (busy_row, pulling, idle))
        ok("W-B1: ...its page asking this PC things is no such work (a page left open would hold the shop off for good)",
           page == [ip], page)
        other_row = due(rows=[{"console": "ps5", "state": "transferring", "lane": "install"}], extra=(P5,))
        long_ago = due(pulled={ip: time.time() - 121.0})
        ok("W-B1: ...a running row of ANOTHER console holds nothing back, and a pull that ended 121 s ago is no work any "
           "more (AUTOSTART_BUSY_S, 120 s)", other_row == [ip] and long_ago == [ip], (other_row, long_ago))
        streaming = due(pulled={ip: time.time() - 600.0}, streams={ip: 1})
        ok("W-B1: ...but a stream to it that is still running is, however long ago its request began (one Range "
           "request over a slow link streams for minutes)", streaming == [], streaming)
        # 5. its FTP does not answer: it is off, not without a shop
        rr = AstRig()
        rr.ftp = False
        for t in (5000.0, 5010.0):
            CLOCK[0] = t
            rr.fleet.live_note(ip, False)
        CLOCK[0] = 5100.0
        ok("W-B1: a PS4 whose FTP does not answer is off - nothing is handed over", rr.go({}, {ip: (2, 5001.0)}) == [],
           (rr.handed, rr.ports))
        # 6. a shop that answers ends the count
        rr = AstRig()
        rr.answer = health(P4["console_id"], "ps4")
        m = {ip: (2, 5001.0)}
        CLOCK[0] = 6000.0
        ok("W-B1: a shop that answers ends the count", rr.go({}, m) == [] and ip not in m, m)
        # 7. what counts as a pull: a request for a file of this PC's library, from that address
        stub(S, "_PULLED_BY", {})
        stub(S, "_SEEN_FROM", {})
        srv = make_srv(Q5)
        try:
            get(srv, "/library/NOPE00001", peer="10.250.2.40")
        except Exception:                            # noqa: BLE001 - a detached handler has no socket to answer on
            pass
        get(srv, "/api/served/NOPE00001", peer="10.250.2.41")
        ok("W-B1: a request for a library file notes a pull from its address; any other request does not",
           "10.250.2.40" in S._PULLED_BY and "10.250.2.41" not in S._PULLED_BY
           and set(S._SEEN_FROM) == {"10.250.2.40", "10.250.2.41"}, (dict(S._PULLED_BY), dict(S._SEEN_FROM)))
    finally:
        unstub()


def t_stream():
    """_serve_library: a stream of a library file counts as work with that address while it runs, and its end is a pull
    just now (_PULLING, _PULLED_BY)."""
    ip = "10.250.2.42"
    tmp = tempfile.mkdtemp(prefix="pms-wifi-stream-")
    path = os.path.join(tmp, "Stream-CUSA00042.pkg")
    with open(path, "wb") as f:
        f.write(b"p" * 4096)
    during = []

    class W(object):
        def write(self, b):
            with S._PULL_LOCK:
                during.append((len(b), S._PULLING.get(ip, 0)))

        def flush(self):
            pass
    srv = make_srv(Q5)
    srv.library.file_registry = {"STREAM00042": path}
    h = S._DetachedHandler(srv)
    h.client_address, h.headers, h.wfile = (ip, 0), {}, W()
    h.request_version, h.requestline, h.command, h.path = "HTTP/1.1", "GET /library/STREAM00042 HTTP/1.1", "GET", "/"
    h.connection = types.SimpleNamespace(settimeout=lambda t: None)
    h.log_message = lambda *a, **k: None
    stub(S, "_PULLING", {})
    stub(S, "_PULLED_BY", {ip: time.time() - 600.0})
    try:
        t0 = time.time()
        h._serve_library("STREAM00042")
        data = [n for b, n in during if b == 4096]
        ok("W-B1: a stream of a library file is counted as work with its address while it runs, and its end is a pull "
           "just now - the count back to nothing", data == [1] and ip not in S._PULLING
           and S._PULLED_BY.get(ip, 0) >= t0, (during, dict(S._PULLING), S._PULLED_BY.get(ip, 0) - t0))
    finally:
        unstub()


def t_start_shop():
    probes, asked_pm = [], []
    answers = [None, {"on_console": True, "version": "4.0.4", "fw": "13.60"}]
    rec = SleepRec()
    stub(S, "console_probe", lambda ip, timeout=1.5: (probes.append(timeout), answers.pop(0) if answers else None)[1])
    stub(S, "pldmgr_identity", lambda ip, port=8084, timeout=2.0: asked_pm.append(ip))
    stub(S, "time", rec)                             # (the wait between the two looks is noted, not slept)
    try:
        code, ans = S._start_shop_lane("10.250.3.50", {"ftp": {"port": 2121}}, None, lambda m: None)
    finally:
        unstub()
    ok("W-B1: Start it there looks twice, 4 s each, before anything is sent - a shop that answers the second look is "
       "'already running', and Payload Manager is never asked",
       code == 200 and ans.get("state") == "already" and not asked_pm and probes == [4.0, 4.0], (code, ans, probes, asked_pm))
    ok("W-B1: ...the second look START_SHOP_AGAIN_S (2 s) after the first, not at once - inside the same stall",
       rec.slept == [S.START_SHOP_AGAIN_S] and S.START_SHOP_AGAIN_S >= 2.0, rec.slept)


class Reg(object):
    """The peer registry, as PeerRegistry.known() gives it."""
    def __init__(self, peers):
        self.peers = list(peers)

    def known(self):
        return [dict(p) for p in self.peers]


CASITA = {"id": "casitapc00000001", "name": "CASITA", "url": "http://10.250.7.7:8710", "online": True}
DESK = {"id": "deskpc0000000002", "name": "DESK", "url": "http://10.250.7.8:8710", "online": True}
RUN4 = {"id": "job-3", "state": "transferring", "kind": "base", "lane": "bgft", "console": "ps4", "name": "A Game",
        "title_id": "CUSA00001", "pct": 41, "ts": 1}


def house_due(peers, answer, extra=(), tried=None, misses=None, held=None):
    """A PS4 due for the payload on everything this PC knows - three missed looks, its record False, its FTP open,
    nothing of this PC's at work with it - in a house of `peers`. answer(url) is what a PC's GET /api/queue?own=1 gives:
    its rows, or an exception to raise; `held` the autostart's memory of why it waited (fresh by default). Returns
    (handed to, log lines, the urls and timeouts asked)."""
    ip = P4["ip"]
    rr = AstRig(None, extra)
    rr.peers = Reg(peers)
    for t in (4000.0, 4010.0):
        CLOCK[0] = t
        rr.fleet.live_note(ip, False)
    CLOCK[0] = 4100.0
    said, asked = [], []

    def get(url, timeout):
        asked.append((url, timeout))
        a = answer(url)
        if isinstance(a, Exception):
            raise a
        return {"tasks": a, "own": True}
    stub(S, "_house_get", get)
    stub(S, "_PULLED_BY", {})
    stub(S, "_SEEN_FROM", {})
    stub(S, "_PULLING", {})
    stub(S, "_AUTOSTART_HELD", {} if held is None else held)
    try:
        got = S.autostart_pass(rr, {} if tried is None else tried, {ip: (2, 4001.0)} if misses is None else misses,
                               probe=rr.probe, port_open=rr.port_open, start=rr.start, log=said.append)
    finally:
        unstub()
        clock()
    return got, said, asked


def _held_lines(said):
    return [m for m in said if "not handing it the payload" in m]


def t_autostart_house():
    """W-B1 beside the house's queue (4.0.4): another PC of the house at work with the PS4 holds the hand-over off."""
    clock()
    ip = P4["ip"]
    try:
        now = S.now_ms()
        on = dict(CASITA, last_seen=now)
        got, said, asked = house_due([on], lambda u: [dict(RUN4)])
        ok("house: no hand-over while another PC of the house has a row at work with that PS4 - its own list (?own=1) "
           "asked for HOUSE_Q_ASK_S - and the log says which PC", got == [] and any("CASITA is at work with it" in m for m in said)
           and asked == [(CASITA["url"] + "/api/queue?own=1", S.HOUSE_Q_ASK_S)], (got, said, asked))
        memo, lines = {}, []
        for answer in (lambda u: [dict(RUN4)], lambda u: [dict(RUN4)], lambda u: OSError("timed out")):
            lines += _held_lines(house_due([on], answer, held=memo)[1])
        ok("house: ...said once while the reason stays the same, pass after pass (a long stream is many passes), and "
           "again when it changes", len(lines) == 2 and "is at work with it" in lines[0] and "did not answer" in lines[1],
           lines)
        idle = [dict(RUN4, state="playable"), dict(RUN4, id="job-4", console="ps5")]
        got, _s, _a = house_due([on], lambda u: idle, extra=(P5,))
        ok("house: ...a finished row of it, and a row at work with ANOTHER console, hold nothing back", got == [ip], got)
        mirror = [dict(RUN4, lane="console-fetch"), dict(RUN4, id="peer:deskpc0000000002:job-9"), dict(RUN4, remote=True)]
        got, _s, _a = house_due([on], lambda u: mirror)
        ok("house: ...nor a console's own download in an older PC's whole list, nor a third PC's row", got == [ip], got)
        tried, misses = {}, {ip: (2, 4001.0)}
        held, said, _a = house_due([on], lambda u: OSError("timed out"), tried=tried, misses=misses)
        ok("house: a PC of the house the registry says is on and that does not answer now holds the hand-over off (on "
           "the same busy Wi-Fi, most likely)", held == [] and any("CASITA did not answer" in m for m in said), (held, said))
        got, _s, _a = house_due([on], lambda u: [], tried=tried, misses=misses)
        ok("house: ...and that held pass was no try - the next pass, with it answering, hands over at once (the 300 s "
           "were not spent)", got == [ip], (got, tried))
        got, _s, asked = house_due([dict(CASITA, online=False, last_seen=now - 121000)], lambda u: OSError("off"))
        ok("house: a PC the registry has off and last heard from 121 s ago is not asked - a PS4 that restarted while the "
           "other PCs are off still gets its shop", got == [ip] and asked == [], (got, asked))
        got, _s, asked = house_due([dict(CASITA, online=False, last_seen=now - 60000)], lambda u: OSError("timed out"))
        ok("house: ...one marked off but heard from a minute ago is asked, and its silence holds the hand-over off",
           got == [] and len(asked) == 1, (got, asked))
        bar = threading.Barrier(2, timeout=3.0)

        def both(u):
            bar.wait()                               # (raises when the other PC is not asked meanwhile)
            return []
        got, said, asked = house_due([on, dict(DESK, last_seen=now)], both)
        ok("house: two PCs of the house are asked at once - one wait, never one after another", got == [ip]
           and len(asked) == 2, (got, said, asked))
    finally:
        unstub()


def t_house_list():
    """console_list: a console that misses this PC's looks while another PC of the house is at work with it reads
    'checking', naming that PC - never 'offline' beside a Queue that shows that PC's row at work with it."""
    net_rig()
    try:
        srv = make_srv(Q5, Q4)
        srv.fleet.live_tick = lambda *a, **k: 0
        for t in (9400.0, 9404.0):
            CLOCK[0] = t
            srv.fleet.live_note(Q4["ip"], False)
        CLOCK[0] = 9425.0
        srv.fleet.live_note(Q5["ip"], True, health(Q5["console_id"]))
        hq = S.house_q_of(srv)
        hq.spawn = lambda fn: None                   # (nothing is asked here: the rows below are what is in hand)
        hc = [100.0]
        hq.clock = lambda: hc[0]

        def hold(row):
            oid, shown = S.house_row(row, CASITA["id"], "CASITA")
            hq.pcs[CASITA["id"]] = {"rows": [(oid, shown)], "ok": 100.0, "asked": 100.0, "busy": False, "gone": {},
                                    "off": False, "n": 1, "name": "CASITA", "url": CASITA["url"]}

        def entries():
            doc, _c = get(srv, "/api/health")
            return dict((e.get("id"), e) for e in doc.get("console_list") or []), doc
        hold(dict(RUN4))
        by, doc = entries()
        e4 = by.get("ps4") or {}
        ok("house: a PS4 that misses this PC's looks while another PC of the house has a row at work with it reads "
           "'checking' in console_list and names that PC - ps4_online stays a boolean", e4.get("online") is None
           and e4.get("elsewhere") == "CASITA" and doc.get("ps4_online") is False, (e4, doc.get("ps4_online")))
        hold(dict(RUN4, state="playable"))
        e4 = entries()[0].get("ps4") or {}
        ok("house: ...a row of it that is over leaves it off, naming nobody", e4.get("online") is False
           and "elsewhere" not in e4, e4)
        hold(dict(RUN4))
        hc[0] = 100.0 + S.HOUSE_Q_GRACE_S + 1.0
        e4 = entries()[0].get("ps4") or {}
        ok("house: ...and so does a row in hand from longer ago than the house keeps one (HOUSE_Q_GRACE_S)",
           e4.get("online") is False and "elsewhere" not in e4, e4)
        hc[0] = 100.0
        hold(dict(RUN4, console="ps5"))
        e5 = entries()[0].get("ps5") or {}
        ok("house: ...a console that answers keeps reading online, whatever another PC does with it",
           e5.get("online") is True and "elsewhere" not in e5, e5)
    finally:
        UP.clear()
        unstub()


def t_road():
    """/api/health's "road": a console that could not come to this PC for a file, nothing from it since - the connection
    check's own evidence, in memory."""
    net_rig()
    try:
        srv = make_srv(Q5, Q4)
        srv.fleet.live_tick = lambda *a, **k: 0
        CLOCK[0] = 9600.0
        srv.fleet.live_note(Q5["ip"], True, health(Q5["console_id"]))
        now = time.time()
        told = "10.250.9.9"
        stub(S, "_FETCH_FAILED_FROM", {Q5["ip"]: now - 60})
        stub(S, "_SEEN_FROM", {Q5["ip"]: now - 1000})
        stub(S, "_SEEN_VIA", {Q5["ip"]: told})
        stub(S, "_REGISTER_STATE", {"ps5": {"ok": True, "told": told, "at": now - 3, "n": 9}})

        def road():
            doc, _c = get(srv, "/api/health")
            return doc.get("road"), doc
        r1, doc = road()
        ok("road: health names the console that could not come to this PC for a file a minute ago, nothing from it "
           "since - still online and ready (it is only the road back that is closed)",
           isinstance(r1, list) and len(r1) == 1 and r1[0].get("id") == "ps5" and r1[0].get("ip") == Q5["ip"]
           and 60 <= r1[0].get("s", 0) <= 62 and doc.get("ps5_online") is True and doc.get("engine_ready") is True, (r1, doc.get("ps5_online")))
        S._SEEN_FROM[Q5["ip"]] = now - 10
        r2, _d = road()
        S._SEEN_VIA[Q5["ip"]] = "10.250.9.8"
        r3, _d = road()
        ok("road: ...a request from it since ends it", r2 == [], r2)
        ok("road: ...but not one that came in on another address of this PC (the old cable one says nothing of the "
           "address it is told now)", isinstance(r3, list) and len(r3) == 1, r3)
        S._SEEN_FROM[Q5["ip"]], S._SEEN_VIA[Q5["ip"]] = now - 1000, told
        S._FETCH_FAILED_FROM[Q5["ip"]] = now - 901
        r4, _d = road()
        ok("road: ...and a failure older than the check's 15 minutes is no word", r4 == [], r4)
    finally:
        UP.clear()
        unstub()


def t_health_stall():
    """In a link stall /api/health connects to no console inline but the one its keys describe: another console's
    running title is asked on a thread of its own, and one whose last connect failed is asked nothing."""
    clock()
    q52 = {"id": "ps5-2", "name": "PS5 2", "ip": "10.250.5.102", "platform": "ps5", "console_id": "5d5d5d5d5d5d5d06"}
    conns, runs, lock = [], [], threading.Lock()

    class StallSock(object):
        def __init__(self, *a, **k):
            self.t = None

        def settimeout(self, t):
            self.t = t

        def connect_ex(self, addr):
            with lock:
                conns.append((addr[0], threading.current_thread().name))
            time.sleep((self.t or 0) * 0.05)         # (a stalled connect, its timeout shortened)
            return 10060

        def connect(self, addr):                     # (the route look of companion_ip_for: no network here)
            raise OSError("test_wifi_live: no network (a route look)")

        def close(self):
            pass

    def running_title(self, ttl=4.0):
        with lock:
            runs.append((self.ip, threading.current_thread().name))
        return {}
    try:
        stub(_GUARD, "socket", StallSock)
        stub(S.Ps5Bridge, "running_title", running_title)
        stub(S, "lan_ip", lambda *a, **k: "10.250.9.9")
        stub(S, "_net_brief", lambda *a, **k: "")
        srv = make_srv(Q5, q52, Q4)
        srv.fleet.live_tick = lambda *a, **k: 0
        CLOCK[0] = 9700.0
        for c in (Q5, q52, Q4):
            srv.fleet.live_note(c["ip"], True, health(c["console_id"], "ps4" if c is Q4 else "ps5"))
        old = time.time() - 30.0
        b2, b4 = srv.fleet.bridges["ps5-2"], srv.fleet.bridges["ps4"]
        b2._up, b2._up_at = True, old                # its last connect got through, a while ago (its cache ran out)
        b4._up, b4._up_at = False, old               # its last connect failed
        main = threading.current_thread().name
        get(srv, "/api/health")
        settle_bg(*srv.fleet.bridges.values())
        mine = sorted(set(ip for ip, th in conns if th == main))
        ok("P4: in a link stall /api/health connects inline only to the PS5 its keys describe - not to PS5 2, not to "
           "the PS4 (one console after another took over 6 s a poll)", mine == [Q5["ip"]], (mine, conns))
        ok("P4: ...PS5 2's running title is still asked - on a thread of its own, never waited for",
           any(ip == q52["ip"] and th != main for ip, th in runs) and not any(ip == q52["ip"] and th == main for ip, th in runs),
           runs)
        ok("P4: ...and the PS4, whose last connect failed, is asked nothing at all",
           not any(ip == Q4["ip"] for ip, _t in runs) and not any(ip == Q4["ip"] for ip, _t in conns), (runs, conns))
    finally:
        unstub()


def t_guard():
    """The single-instance guard: a server that took the connection and did not answer in time is a copy already there;
    a connect that failed is none."""
    import urllib.error

    def raising(e):
        def urlopen(url, timeout=None, *a, **k):
            raise e
        return urlopen
    try:
        stub(S.urllib.request, "urlopen", raising(_real_socket.timeout("timed out")))
        slow = S._already_running(8799)
        stub(S.urllib.request, "urlopen", raising(urllib.error.URLError(_real_socket.timeout("timed out"))))
        cto = S._already_running(8799)
        stub(S.urllib.request, "urlopen", raising(urllib.error.URLError(ConnectionRefusedError(10061, "refused"))))
        refused = S._already_running(8799)
    finally:
        unstub()
    ok("P5: a server that took the connection and did not answer in 4 s is a copy already there ('?') - a slow cold "
       "health no longer lets a second copy bind beside it", slow == "?", slow)
    ok("P5: ...a connect that timed out or was refused (urllib wraps both) is none", cto is None and refused is None,
       (cto, refused))


# ===================================================================================================================== #
# W-B3 - a queue row's hold, and the pending tick                                                                       #
# ===================================================================================================================== #
def t_hold():
    clock()
    rec = SleepRec()
    try:
        class Q(S.Queue):
            def _grow_workers(self, n):
                self._workers = n

        class B(object):
            def __init__(self, seq):
                self.seq, self.calls, self.ups = list(seq), 0, 0

            def engine_available(self):
                self.calls += 1
                return self.seq.pop(0) if self.seq else False

            def up(self, budget=0.6, fresh=False):
                self.ups += int(bool(fresh))
                return True
        cfg, fl = fleet_of(P5)
        q = Q(fl, {}, cfg)
        cfg2, fl2 = fleet_of(P5)
        q2 = Q(fl2, {}, cfg2)
        CLOCK[0] = 7000.0
        fl.live_note(P5["ip"], True, health(P5["console_id"]))
        stub(S, "time", rec)                         # (the waits between the looks are noted, not slept)
        b = B([False, False, True])
        got = q._engine_online({"console": "ps5"}, b)
        ok("W-B3: a row whose console the liveness record says is there looks twice more, each a fresh connect first, "
           "before it holds - and goes on when one answers", got is True and b.calls == 3 and b.ups == 2, (got, b.calls, b.ups))
        b = B([False, False, False])
        del rec.slept[:]
        got = q._engine_online({"console": "ps5"}, b)
        ok("W-B3: ...and holds only when every look missed", got is False and b.calls == 3, (got, b.calls))
        ok("W-B3: ...the looks HOLD_RECHECK_GAP_S (3 s) apart - not three inside the same stall",
           rec.slept == [S.Queue.HOLD_RECHECK_GAP_S] * 2 and S.Queue.HOLD_RECHECK_GAP_S >= 3.0, rec.slept)
        b = B([False, True])
        got = q._engine_online({"console": "ps5", "cancel": True}, b)
        ok("W-B3: ...a row cancelled meanwhile stops looking", got is False and b.calls == 1, (got, b.calls))
        b = B([False, True])
        got = q2._engine_online({"console": "ps5"}, b)
        ok("W-B3: a console nobody heard lately is held at once, as before", got is False and b.calls == 1, (got, b.calls))
        unstub()
        clock()
        # pl_owed_seen: one missed look of a console that answers does not restart its quiet minute
        srv = types.SimpleNamespace(fleet=fl)
        first = S.pl_owed_seen(srv, "ps5", health(P5["console_id"]), 100.0)
        miss = S.pl_owed_seen(srv, "ps5", None, 130.0)
        kept = srv._pl_owed_seen.get("ps5")
        later = S.pl_owed_seen(srv, "ps5", health(P5["console_id"]), 161.0)
        srv2 = types.SimpleNamespace(fleet=fl2)
        S.pl_owed_seen(srv2, "ps5", health(P5["console_id"]), 100.0)
        S.pl_owed_seen(srv2, "ps5", None, 130.0)
        back = S.pl_owed_seen(srv2, "ps5", health(P5["console_id"]), 161.0)
        ok("W-B3: one missed look of a console the record says answers waits that look and keeps its quiet minute - "
           "one nobody heard starts it again",
           first == "new" and miss == "" and kept == (100.0, "new") and later == "settled" and back == "back",
           (first, miss, kept, later, back))
        srv3 = types.SimpleNamespace(fleet=fl)       # (the record says it answers; this tick never heard it yet)
        m3 = S.pl_owed_seen(srv3, "ps5", None, 100.0)
        noted = srv3._pl_owed_seen.get("ps5", "absent")
        b3 = S.pl_owed_seen(srv3, "ps5", health(P5["console_id"]), 130.0)
        ok("W-B3: ...but a miss of a console the tick has not heard answer yet is noted as one, whatever the record "
           "says - its next answer is 'back'", m3 == "" and noted is None and b3 == "back", (m3, noted, b3))
        # pl_held_settled: an old on_since alone is not enough - the record must say the console answers NOW
        _c4, fl4 = fleet_of(P5)
        CLOCK[0] = 7100.0
        fl4.live_note(P5["ip"], True, health(P5["console_id"]))          # on_since 7100
        srv4 = types.SimpleNamespace(fleet=fl4)
        CLOCK[0] = 7200.0                                                  # 100 s on, quiet for 100 s, no failure: None
        quiet = S.pl_held_settled(srv4, "ps5")
        for t in (7201.0, 7205.0):
            CLOCK[0] = t
            fl4.live_note(P5["ip"], False)                                 # two failures apart: False
        off = S.pl_held_settled(srv4, "ps5")
        for t in (7300.0, 7310.0, 7320.0, 7330.0):                         # back: on_since 7300, answers < LIVE_FRESH_S apart
            CLOCK[0] = t
            fl4.live_note(P5["ip"], True, health(P5["console_id"]))
        young = S.pl_held_settled(srv4, "ps5")
        for t in (7340.0, 7350.0, 7361.0):
            CLOCK[0] = t
            fl4.live_note(P5["ip"], True, health(P5["console_id"]))
        grown = S.pl_held_settled(srv4, "ps5")
        ok("W-B3: installs held for a console go on early only while its record says it answers and has without a break "
           "for a minute - not while it says 'checking' or off, however long ago its answers began",
           quiet is False and off is False and young is False and grown is True, (quiet, off, young, grown))
    finally:
        unstub()


def t_pending():
    """pl_pending_tick: the installs held for a console that has answered without a break for the quiet minute."""
    clock()
    looks, asked = [], []

    class QS(object):
        def offline_held(self, cid=""):
            return {"ps5"}

        def offline_follow(self):
            return {"ps5"}

        def offline_said(self, *a, **k):
            pass
    try:
        stub(S.pcfolders, "test_mode", lambda: False)
        stub(S, "console_probe", lambda ip, timeout=1.5: (asked.append(timeout), health(P5["console_id"]))[1])
        stub(S._DetachedHandler, "_pl_owed_look",
             lambda self, fid, b, rows, now, held=False, cid="": looks.append((fid, list(rows), held)))

        DEBT = {"fid": "ps5", "item": "wifi-live-item", "platform": "PS5", "title": "Item", "at": 1.0}

        def tick(streak, debt=False, seen_age=None):
            cfg, fl = fleet_of(P5)
            CLOCK[0] = 8000.0
            t = 8000.0
            fl.live_note(P5["ip"], True, health(P5["console_id"]))
            while t < 8000.0 + streak:
                t += 10.0
                CLOCK[0] = t
                fl.live_note(P5["ip"], True, health(P5["console_id"]))
            srv = types.SimpleNamespace(fleet=fl, queue=QS(), cfg=cfg, peers=None)
            srv.pending_actions, srv.owed = {}, ({"d1": DEBT} if debt else {})
            if seen_age is not None:                 # (the tick has watched it answer this long: its quiet minute)
                srv._pl_owed_seen = {"ps5": (50000.0 - seen_age, "new")}
            del looks[:]
            del asked[:]
            S.pl_pending_tick(srv, now=50000.0, start=lambda fn: fn())
            return list(looks), list(asked)
        settled, a1 = tick(70.0)
        fresh, a2 = tick(20.0)
        ok("W-B3: installs held for a console that has answered without a break for a minute go on at the first look - "
           "not after a second minute of the tick's own, nor after another PC's turn",
           settled == [("ps5", [], True)] and fresh == [], (settled, fresh))
        ok("W-B3: ...and the tick's look waits 4 s", a1 == [4.0] and a2 == [4.0], (a1, a2))
        both, _a = tick(70.0, debt=True, seen_age=1000.0)
        early, _a = tick(70.0, debt=True, seen_age=30.0)
        turn, _a = tick(20.0, debt=True, seen_age=1000.0)
        ok("W-B3: a tick whose console is owed something AND holds installs looks at its facts ONCE (one full read of "
           "its payloads, not two), the held installs in that one look",
           both == [("ps5", [DEBT], True)] and turn == [("ps5", [DEBT], True)], (both, turn))
        ok("W-B3: ...and what is owed still waits for its quiet minute and this PC's turn while the held installs go",
           early == [("ps5", [], True)], early)
    finally:
        unstub()


# ===================================================================================================================== #
# A3 - where a quiet console may be now                                                                                 #
# ===================================================================================================================== #
CID_A = "a3a3a3a3a3a3a3a3"


def t_hints():
    asked, swept = [], []
    net = {}

    def probe(ip, timeout=1.5):
        asked.append(ip)
        if ip not in net:
            return None
        plat, cid = net[ip]
        return {"ok": True, "on_console": True, "platform": plat, "console_id": cid}

    def run(entries, peers=None, seen=None, here=None, opt_in=True):
        """One tracker pass that may not sweep: (the config after it, what it said, the hint addresses it asked - every
        look after the first len(entries), which are step 1's looks at the saved addresses, in order)."""
        net.clear()
        net.update(here or {})
        del asked[:]
        stub(S, "console_probe", probe)
        stub(S, "discover_ps5", lambda cfg: swept.append(1) or [])
        stub(S, "save_config", lambda *a, **k: None)
        stub(S, "local_ips", lambda: ["10.250.9.9"])
        stub(S, "_SEEN_FROM", dict(seen or {}))
        stub(S, "_CON_HINTS_IN_TEST", opt_in)
        try:
            cfg = {"consoles": [dict(e) for e in entries], "ftp": {"port": 2121}}
            said = S.track_consoles(cfg, None, log=lambda m: None, scan=False, peers=peers)
            return cfg, said, asked[len(entries):]
        finally:
            unstub()
    try:
        a = {"id": "ps5", "name": "PS5", "ip": "10.250.4.10", "platform": "ps5", "console_id": CID_A}
        b4 = {"id": "ps4", "name": "PS4", "ip": "10.250.4.11", "platform": "ps4", "console_id": "b4b4b4b4b4b4b4b4"}
        peer = {"id": "peerpc0000000001", "name": "Casa", "online": True, "lan_ip": "10.250.9.20",
                "url": "http://10.250.9.20:8710",
                "consoles": [{"cid": CID_A, "at": "10.250.4.20", "plat": "ps5", "label": "PS5", "fid": "ps5"}]}
        now = time.time()
        # hint 1: another PC of the house names it at a new address
        S._CON_HINT_TRIED.clear()
        cfg, said, hint = run([a], peers=[peer], here={"10.250.4.20": ("ps5", CID_A)})
        ok("A3: a quiet console that another PC of the house names at a new address is looked at there and followed by "
           "its id - in a pass that does not sweep", cfg["consoles"][0]["ip"] == "10.250.4.20" and hint == ["10.250.4.20"]
           and not swept, (cfg["consoles"], hint, said))
        S._CON_HINT_TRIED.clear()
        off = dict(peer, online=False)
        cfg, said, hint = run([a], peers=[off], here={"10.250.4.20": ("ps5", CID_A)})
        ok("A3: ...only from a PC that answers now", cfg["consoles"][0]["ip"] == "10.250.4.10" and hint == [],
           (cfg["consoles"], hint))
        # hint 2: an address that asked this PC something - never this PC's, a known PC's or a saved console's
        S._CON_HINT_TRIED.clear()
        pc_only = dict(peer, consoles=[])
        seen = {"10.250.4.30": now, "10.250.9.9": now, "10.250.9.20": now, "10.250.4.11": now, "127.0.0.1": now}
        cfg, said, hint = run([a, b4], peers=[pc_only], seen=seen,
                              here={"10.250.4.30": ("ps5", CID_A), "10.250.4.11": ("ps4", "b4b4b4b4b4b4b4b4")})
        ok("A3: a quiet console is looked for at the address that asked this PC something - its own page, its library "
           "merge - and not at this PC's, a known PC's or a saved console's", cfg["consoles"][0]["ip"] == "10.250.4.30"
           and hint == ["10.250.4.30"], (cfg["consoles"], hint))
        # another console answering there: nothing moves, nothing is added
        S._CON_HINT_TRIED.clear()
        cfg, said, hint = run([a], seen={"10.250.4.50": now}, here={"10.250.4.50": ("ps5", "c0c0c0c0c0c0c0c0")})
        ok("A3: another console answering at a hinted address moves nothing and is never added from a hint",
           len(cfg["consoles"]) == 1 and cfg["consoles"][0]["ip"] == "10.250.4.10" and hint == ["10.250.4.50"],
           (cfg["consoles"], hint))
        # at most CON_HINT_MAX looks a pass, and each address seldom
        S._CON_HINT_TRIED.clear()
        five = dict(("10.250.4.%d" % n, now - n) for n in range(61, 66))
        _c, _s, h1 = run([a], seen=five)
        _c, _s, h2 = run([a], seen=five)
        ok("A3: at most three looks in a pass, and an address asked is not asked again within its wait",
           len(h1) == 3 and len(h2) == 2 and not set(h1) & set(h2), (h1, h2))
        # only an address that asked lately: one that asked this PC 700 s ago is never asked
        S._CON_HINT_TRIED.clear()
        cfg, said, hint = run([a], seen={"10.250.4.31": time.time() - 700.0}, here={"10.250.4.31": ("ps5", CID_A)})
        ok("A3: an address that last asked this PC 700 s ago is not asked (CON_HINT_RECENT_S, 600 s)",
           hint == [] and cfg["consoles"][0]["ip"] == "10.250.4.10", (hint, cfg["consoles"]))
        # the address another PC names, where nothing answers now: asked again only after CON_HINT_PEER_S
        S._CON_HINT_TRIED.clear()
        _c, _s, p1 = run([a], peers=[peer])
        _c, _s, p2 = run([a], peers=[peer])
        S._CON_HINT_TRIED["10.250.4.20"] -= 121.0
        _c, _s, p3 = run([a], peers=[peer])
        ok("A3: an address another PC names is asked again only after CON_HINT_PEER_S (120 s) - not at every pass, and "
           "not only after the longer wait of an address that called",
           p1 == ["10.250.4.20"] and p2 == [] and p3 == ["10.250.4.20"], (p1, p2, p3))
        # a test-mode companion asks only the consoles its config names
        S._CON_HINT_TRIED.clear()
        cfg, said, hint = run([a], peers=[peer], here={"10.250.4.20": ("ps5", CID_A)}, opt_in=False)
        ok("A3: a test-mode companion asks no hint unless a test says so", hint == [] and cfg["consoles"][0]["ip"] ==
           "10.250.4.10", (hint, cfg["consoles"]))
    finally:
        S._CON_HINT_TRIED.clear()
        unstub()


# ===================================================================================================================== #
# W-B6 / W-B8 / D4 - /api/health and /api/engine/state                                                                  #
# ===================================================================================================================== #
class Srv(object):
    pass


def make_srv(*entries):
    class Q(S.Queue):
        def _grow_workers(self, n):
            self._workers = n
    cfg, fl = fleet_of(*entries)
    srv = Srv()
    srv.cfg, srv.fleet = cfg, fl
    srv.queue = Q(fl, {}, cfg)
    srv.library = types.SimpleNamespace(file_registry={}, file_sizes={}, games=[], gen=0, last_scan_ms=0, cfg=cfg,
                                        is_empty=True, scan=lambda *a, **k: None)
    srv.engine = types.SimpleNamespace(sources=[], resolve=lambda fn: (None, None, None), set_sources=lambda s: None)
    srv.pl_gen, srv.transfers, srv.peers = 0, {}, None
    srv._pl_child_facts = S.collections.OrderedDict()
    srv.queue.server = srv
    srv.fleet.server = srv
    return srv


def get(srv, path, peer="127.0.0.1"):
    h = S._DetachedHandler(srv)
    h.path, h.client_address = path, (peer, 0)
    r = h._do_GET()
    return r if isinstance(r, tuple) else (r, 200)


Q5 = {"id": "ps5", "name": "PS5", "ip": "10.250.5.80", "platform": "ps5", "console_id": "5c5c5c5c5c5c5c05"}
Q4 = {"id": "ps4", "name": "PS4", "ip": "10.250.5.91", "platform": "ps4", "console_id": "4c4c4c4c4c4c4c04",
      "ftp_port": 2121}
UP, FT, RT = {}, [], []


def net_rig():
    clock()
    stub(S.Ps5Bridge, "up", lambda self, budget=0.6, fresh=False: bool(UP.get(self.ip)))
    stub(S.Ps5Bridge, "ftp_ok", lambda self, timeout=1.2: FT.append(self.ip) or False)
    stub(S.Ps5Bridge, "running_title", lambda self, ttl=4.0: RT.append(ttl) or {})
    stub(S, "lan_ip", lambda *a, **k: "10.250.9.9")
    stub(S, "_net_brief", lambda *a, **k: "")


def t_health():
    net_rig()
    try:
        keys = ("ps5_online", "engine_ready", "connected", "ps4_online", "ps4_engine_ready")
        # the record says both answered 5 s ago; their shop ports miss now (a stall: up() is down)
        srv = make_srv(Q5, Q4)
        CLOCK[0] = 9000.0
        srv.fleet.live_note(Q5["ip"], True, health(Q5["console_id"]))
        srv.fleet.live_note(Q4["ip"], True, health(Q4["console_id"], "ps4"))
        CLOCK[0] = 9005.0
        UP.clear()
        doc, _c = get(srv, "/api/health")
        ok("W-B6: /api/health keeps the PS5 online and ready through a missed look while its liveness record says it "
           "answered 5 s ago", doc.get("ps5_online") is True and doc.get("engine_ready") is True
           and doc.get("connected") is True, dict((k, doc.get(k)) for k in keys))
        ok("W-B6: ...and the PS4 too", doc.get("ps4_online") is True and doc.get("ps4_engine_ready") is True,
           dict((k, doc.get(k)) for k in keys))
        srv = make_srv(Q5, Q4)                       # nobody heard either yet, and their ports miss
        doc, _c = get(srv, "/api/health")
        ok("W-B6: ...while a console nobody heard is asked as before - every key a boolean, never None",
           all(doc.get(k) is False for k in keys), dict((k, doc.get(k)) for k in keys))
        # W-B8: one FTP look for the handler and helper_status; the running title at most every HEALTH_MEMO_S
        srv = make_srv(Q5)
        CLOCK[0] = 9100.0
        srv.fleet.live_note(Q5["ip"], True, health(Q5["console_id"]))
        UP.clear()
        UP[Q5["ip"]] = True
        del FT[:]
        del RT[:]
        doc, _c = get(srv, "/api/health")
        settle_bg(srv.fleet.bridges["ps5"])
        ok("W-B8: one /api/health makes one FTP look, shared by helper_status", FT == [Q5["ip"]], FT)
        ok("W-B8: ...and asks the running title through a memo of HEALTH_MEMO_S, longer than the 6 s poll",
           RT and all(t == S.HEALTH_MEMO_S for t in RT), RT)
    finally:
        UP.clear()
        unstub()


def t_ftp_seen():
    net_rig()
    nap = [0.0]

    def ftp_ok(self, timeout=1.2):
        """No FTP running: `nap` long, as a console's closed ports time out (or refuse at once, nap 0)."""
        FT.append(self.ip)
        time.sleep(nap[0])
        return False
    try:
        stub(S.Ps5Bridge, "ftp_ok", ftp_ok)
        _cfg, fl = fleet_of(Q5)
        b = fl.bridges["ps5"]
        del FT[:]
        nap[0] = 1.05                                # its ports only timed out
        b.ftp_seen()
        slow = b._hr_memo["ftp"][2]                  # (how long that answer stays good)
        age(b, "ftp", 30.0)
        b.ftp_seen()
        settle_bg(b)
        n_slow = len(FT)
        _cfg, fl2 = fleet_of(Q5)
        b2 = fl2.bridges["ps5"]
        del FT[:]
        nap[0] = 0.0                                 # a fast no (refused)
        b2.ftp_seen()
        age(b2, "ftp", 30.0)
        b2.ftp_seen()
        settle_bg(b2)
        ok("W-B8: an FTP look whose ports only timed out is believed a minute; a fast no is asked again after "
           "HEALTH_MEMO_S", slow == S.Ps5Bridge.FTP_QUIET_S and n_slow == 1 and len(FT) == 2, (slow, n_slow, FT))
    finally:
        unstub()


def t_overlap():
    """W-B8: /api/health never waits on a console call it has an earlier answer of, and polls that overlap ask once."""
    clock()
    calls, lock = [], __import__("threading").Lock()
    slow = 0.8

    sm = [True]                                      # what the console's /api/helpers says of ShadowMount

    def shop(self, path, timeout=30, data=None):
        with lock:
            calls.append(path.split("?")[0])
        if path.startswith("/api/helpers") or path.startswith("/api/cheat/running") or path == "/api/health":
            time.sleep(slow)
        if path.startswith("/api/helpers"):
            return {"ok": True, "shadowmount": sm[0]}
        if path == "/api/health":
            return health(Q5["console_id"])
        return {}

    def ftp_ok(self, timeout=1.2):
        with lock:
            calls.append("ftp")
        time.sleep(slow)                             # (no FTP running: a console's closed port is a timeout)
        return False

    def count(*names):
        with lock:
            return [sum(1 for c in calls if c == n) for n in names]

    def polls(srv, gap):
        took, docs = {}, {}

        def one(k):
            t0 = time.monotonic()
            docs[k] = get(srv, "/api/health")[0]
            took[k] = time.monotonic() - t0
        th = [__import__("threading").Thread(target=one, args=(k,)) for k in (0, 1)]
        th[0].start()
        time.sleep(gap)
        th[1].start()
        for x in th:
            x.join(30)
        return [round(took.get(k, 99.0), 2) for k in (0, 1)], [docs.get(k) or {} for k in (0, 1)]
    try:
        stub(S.Ps5Bridge, "up", lambda self, budget=0.6, fresh=False: True)
        stub(S.Ps5Bridge, "ftp_ok", ftp_ok)
        stub(S.Ps5Bridge, "_shop", shop)
        stub(S, "lan_ip", lambda *a, **k: "10.250.9.9")
        stub(S, "_net_brief", lambda *a, **k: "")
        stub(S, "HEALTH_FIRST_S", 0.35)
        # 1. the record says the PS5 answers; nothing asked yet - two polls overlap while its calls take 0.8 s each
        srv = make_srv(Q5)
        b = srv.fleet.bridges["ps5"]
        CLOCK[0] = 9500.0
        srv.fleet.live_note(Q5["ip"], True, health(Q5["console_id"]))
        took, docs = polls(srv, 0.25)
        bg = settle_bg(b)
        n1 = count("ftp", "/api/cheat/running", "/api/helpers")
        ok("W-B8: two overlapping /api/health polls with nothing asked yet each wait at most HEALTH_FIRST_S for the "
           "console's slow answers - and the console is asked each thing once",
           max(took) < 0.75 and bg and n1 == [1, 1, 1], (took, n1, bg))
        ok("W-B8: ...the helpers they could not wait for read 'unknown' (never 'not running'), and the next poll has the "
           "answers, asking nothing", docs[0].get("shadowmount") is None and docs[1].get("shadowmount") is None
           and get(srv, "/api/health")[0].get("shadowmount") is True and count("ftp", "/api/cheat/running",
                                                                               "/api/helpers") == [1, 1, 1],
           ([d.get("shadowmount") for d in docs], count("ftp", "/api/cheat/running", "/api/helpers")))
        # 2. every answer older than it stays good (and the bridge's own memos too): answered at once, asked once more
        for k in ("ftp", "running", "helpers"):
            age(b, k, 30.0)
        b._run_ts -= 30.0
        b._helpers_memo = (b._helpers_memo[0] - 30.0, b._helpers_memo[1])
        took2, docs2 = polls(srv, 0.1)
        bg2 = settle_bg(b)
        n2 = count("ftp", "/api/cheat/running", "/api/helpers")
        ok("W-B8: two overlapping polls whose answers have aged answer at once from them (no console call waited for) "
           "and ask each thing once more, in the background",
           max(took2) < 0.2 and bg2 and n2 == [2, 2, 2] and all(d.get("shadowmount") is True for d in docs2),
           (took2, n2, [d.get("shadowmount") for d in docs2]))
        # 2b. an answer past its time by more than HEALTH_STALE_S (a console off for long, no page open) stands in for none
        sm[0] = False
        age(b, "helpers", S.HEALTH_MEMO_S + S.HEALTH_STALE_S + 5.0)
        b._helpers_memo = (b._helpers_memo[0] - 100.0, b._helpers_memo[1])
        d2b = get(srv, "/api/health")[0]
        settle_bg(b)
        ok("W-B8: ...but an answer kept from longer ago than HEALTH_STALE_S past its time is not read out as if it were "
           "today's: 'unknown' until the new one is in, then that one", d2b.get("shadowmount") is None
           and get(srv, "/api/health")[0].get("shadowmount") is False, (d2b.get("shadowmount"), sm))
        # 3. the record has not heard it: the consoles' own health is waited for - by one look both polls share
        srv3 = make_srv(Q5)
        b3 = srv3.fleet.bridges["ps5"]
        # (a running app's shared tick makes the liveness looks console_list reads - start_liveness_tick - so it asks
        # nothing inline; a test runs no tick, and this check counts the readout's own looks)
        srv3.fleet.live_tick = lambda *a, **k: 0
        del calls[:]
        took3, docs3 = polls(srv3, 0.3)
        settle_bg(b3)
        ok("W-B8: with no earlier answer the console's own health is waited for - one look, shared by two overlapping "
           "polls, both reading it online",
           count("/api/health") == [1] and all(d.get("ps5_online") is True for d in docs3) and max(took3) < 2 * slow + 0.5,
           (count("/api/health"), [d.get("ps5_online") for d in docs3], took3))
    finally:
        unstub()


def t_engine_state():
    net_rig()
    asks, reach = [], {"pm": False, "ddp": False, "ftp": False}
    try:
        stub(S, "_REACH_ASK", dict((k, (lambda k: lambda ip: asks.append(k) or reach[k])(k)) for k in reach))
        stub(S, "_TRACKER_QUIET", {})
        S._ENGINE_REACH.clear()
        srv = make_srv(Q5, Q4)
        UP.clear()
        d, _c = get(srv, "/api/engine/state?console=ps5")
        first = list(asks)
        d2, _c = get(srv, "/api/engine/state?console=ps5")
        ok("D4: a PS5 that nothing at its address answers is 'unreachable', in words that name its address - asked for "
           "its Payload Manager and Sony's discovery", d.get("state") == "unreachable" and Q5["ip"] in str(d.get("detail"))
           and sorted(first) == ["ddp", "pm"], (d.get("state"), d.get("detail"), first))
        ok("D4: ...and that answer is kept, not asked on every poll of the Settings card",
           d2.get("state") == "unreachable" and len(asks) == 2, (d2.get("state"), asks))
        del asks[:]
        d, _c = get(srv, "/api/engine/state?console=ps4")
        ok("D4: a PS4 is asked for its FTP greeting alone", d.get("state") == "unreachable" and asks == ["ftp"],
           (d.get("state"), asks))
        S._ENGINE_REACH.clear()
        del asks[:]
        reach["ddp"] = True
        d, _c = get(srv, "/api/engine/state?console=ps5")
        ok("D4: a PS5 whose discovery answers (on, or resting) still says its shop is not answering",
           d.get("state") == "shop-down", d.get("state"))
        S._ENGINE_REACH.clear()
        del asks[:]
        reach["ddp"] = False
        UP[Q5["ip"]] = True                          # its shop's port answers; its health does not
        d, _c = get(srv, "/api/engine/state?console=ps5")
        ok("D4: nothing more is asked while the shop's own port answers", d.get("state") == "shop-down" and asks == [],
           (d.get("state"), asks))
        UP.clear()
        S._ENGINE_REACH.clear()
        S._TRACKER_QUIET["ps5"] = time.time()
        d, _c = get(srv, "/api/engine/state?console=ps5")
        ok("D4: ...and while the console tracker looks for that console, the answer says so",
           d.get("state") == "unreachable" and d.get("looking") is True, (d.get("state"), d.get("looking")))
        S._TRACKER_QUIET["ps5"] = time.time() - 121.0
        d, _c = get(srv, "/api/engine/state?console=ps5")
        ok("D4: ...but not once the tracker last found it quiet more than 120 s ago (the app may have stopped looking)",
           d.get("state") == "unreachable" and d.get("looking") is False, (d.get("state"), d.get("looking")))
        # the answer is kept per console AND address: a console the tracker moved is asked again at its new address
        S._ENGINE_REACH.clear()
        b5 = srv.fleet.bridge("ps5")
        old_ip, new_ip = b5.c["ip"], "10.250.5.81"
        stub(S, "_REACH_ASK", {"pm": lambda ip: ip == new_ip, "ddp": lambda ip: False, "ftp": lambda ip: False})
        try:
            r_old = S.engine_reach(b5, "ps5")
            b5.c["ip"] = new_ip
            r_new = S.engine_reach(b5, "ps5")
        finally:
            b5.c["ip"] = old_ip
        ok("D4: 'nothing answers' kept for a console's old address is not the answer for its new one",
           r_old is False and r_new is True, (r_old, r_new))
        # a test-mode run with no stand-ins asks nobody; outside test mode a PS4 is asked its FTP greeting only
        called = []
        stub(S, "pldmgr_identity", lambda ip, port=8084, timeout=2.0: called.append(("pm", ip)))
        stub(S, "ddp_ask", lambda ips, timeout=1.5: called.append(("ddp", tuple(ips))) or {})
        stub(S, "_identifies_as_ps4_jailbreak", lambda host, timeout=2.5, ftp_ports=(2121, 1337), out=None:
             called.append(("ftp", host, tuple(ftp_ports))) or False)
        stub(S, "_REACH_ASK", None)
        S._ENGINE_REACH.clear()
        d, _c = get(srv, "/api/engine/state?console=ps5")
        ok("D4: a test-mode run with no stand-ins asks nobody and says what it always said", d.get("state") == "shop-down"
           and called == [], (d.get("state"), called))
        stub(S, "PMS_TEST_MODE", False)
        S._ENGINE_REACH.clear()
        r4 = S.engine_reach(srv.fleet.bridge("ps4"), "ps4")
        four = list(called)
        del called[:]
        r5 = S.engine_reach(srv.fleet.bridge("ps5"), "ps5")
        real = inspect.signature(_REAL_JB).parameters["ftp_ports"].default      # (the real greeting's own ports)
        ok("D4: outside test mode a PS4 is asked for its FTP greeting only (2121, 1337 - never 9090) and a PS5 for its "
           "Payload Manager and Sony's discovery", r4 is False and r5 is False and four == [("ftp", Q4["ip"], (2121, 1337))]
           and sorted(c[0] for c in called) == ["ddp", "pm"] and 9090 not in real, (four, called, real))
    finally:
        S._ENGINE_REACH.clear()
        UP.clear()
        unstub()


# ===================================================================================================================== #
# The page: the pill, the engine's words, the health poll's misses, the PC a console's page tries                      #
# ===================================================================================================================== #
PAGE_FNS = ["connPillFor", "engineDetailText", "refreshHealth", "tryUpgrade"]
PRE = r"""
var OUT={};
var _IMM=setImmediate;
function micro(){ return new Promise(function(r){ _IMM(r); }); }
async function settle(n){ for(var i=0;i<(n||40);i++) await micro(); }
function t(k){ return (k in EN)?EN[k]:k; }
function tsub(k,v){ var s=t(k),p; for(p in v){ if(!v.hasOwnProperty(p)) continue; s=s.split("{"+p+"}").join(String(v[p]==null?"":v[p])); } return s; }
var state={consoles:[],consoleById:{},console:"",onConsole:false,health:null};
var PROFILE={onConsole:false,platform:"",consoleApi:"",servedIp:""};
var API="", APP_VERSION="4.0.4";
var CONN=[], LEDS=[], LOST=0, TOASTS=[], PAINTED=0, ASK=[];
function setConn(c,txt){ CONN.push([c,String(txt)]); }
function setLed(id,st){ LEDS.push([id,st]); }
function companionLost(){ LOST++; }
function toast(m,k){ TOASTS.push([String(m),k||""]); }
function $(s){ return null; }
var document={activeElement:null,documentElement:{classList:{add:function(){}}}};
function paintConnRow(){} function artNudge(){} function renderGrid(){} function connPaint(){ PAINTED++; }
function loadLibrary(){} function phbNoteServed(){} function onConsoleBadge(){ state.onConsole=true; }
function paintServices(){} function fillLibPath(){} function verNewer(){ return false; } function phbLaneReset(){}
var _libScan={busy:false,done:0}, _libGen=null, _appsSig=null;
var LS={}; var localStorage={getItem:function(k){ return (k in LS)?LS[k]:null; }, setItem:function(k,v){ LS[k]=String(v); },
  removeItem:function(k){ delete LS[k]; }};
var REPLY=function(){ return Promise.reject(new Error("timeout")); };
function api(path,opts,ms){ return REPLY(path,ms); }
function fetchJSONTimeout(u,ms){ ASK.push(ms); return Promise.reject(new Error("timeout")); }
"""
BODY = r"""
/* the pill: the first PS5 of the house, read from its console_list entry when that entry says either way */
state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",ip:"10.250.5.80",online:true}]; state.console="ps5";
var H={ps5_ip:"10.250.5.80",connected:false,engine_ready:false,console_list:[{id:"ps5",online:true,engine_ready:true}]};
OUT.first=connPillFor(H,"ps5");
H.console_list[0].online=null; OUT.chk=connPillFor(H,"ps5");
H={ps5_ip:"10.250.5.80",connected:true,engine_ready:true,console_list:[{id:"ps5",online:false,engine_ready:false}]};
OUT.off=connPillFor(H,"ps5");
delete H.console_list; OUT.old=connPillFor(H,"ps5");
/* (4.0.4) the first PS4 of the house while another PC of the house is at work with it: checking, never offline */
state.consoles=[{id:"ps4",platform:"ps4",name:"PS4",ip:"10.250.5.91",online:false}]; state.console="ps4";
var H4={ps4_ip:"10.250.5.91",ps4_online:false,ps4_engine_ready:false,console_list:[{id:"ps4",online:null,elsewhere:"CASITA"}]};
OUT.away=connPillFor(H4,"ps4");
delete H4.console_list[0].elsewhere; OUT.away_no=connPillFor(H4,"ps4");
/* the engine's words */
OUT.u=engineDetailText({state:"unreachable",platform:"ps5",console_ip:"10.250.5.80"});
OUT.l=engineDetailText({state:"unreachable",platform:"ps4",console_ip:"10.250.5.91",looking:true});
OUT.s=engineDetailText({state:"shop-down",platform:"ps5"});
/* the health poll: one miss paints nothing, the second does; an answer starts the count again */
REPLY=function(){ return Promise.reject(new Error("timeout")); };
refreshHealth(); await settle(); OUT.one={conn:CONN.length,leds:LEDS.length,lost:LOST};
refreshHealth(); await settle(); OUT.two={conn:CONN.length,leds:LEDS.length,lost:LOST,said:CONN.length?CONN[CONN.length-1][1]:""};
REPLY=function(){ return Promise.resolve({ok:true}); };
refreshHealth(); await settle(); OUT.answered=PAINTED;
REPLY=function(){ return Promise.reject(new Error("timeout")); };
refreshHealth(); await settle(); OUT.three={conn:CONN.length,leds:LEDS.length,lost:LOST};
/* the PCs a console's page tries */
var DONE=0; tryUpgrade(["http://10.250.6.1:8710","http://10.250.6.2:8710"],0,function(){ DONE++; }); await settle(80);
OUT.ms=ASK.slice(); OUT.done=DONE;
"""


def page_case(html, pre=PRE, body=None, fns=PAGE_FNS, vars_=("_healthBusy",)):
    import test_phb_lanes as L                         # (the node harness: Page, run_js)
    page = L.Page(html)
    names = list(vars_) + list(fns)
    parts = [page.var(v) for v in vars_] + [page.fn(f) for f in fns]
    missing = [n for n, s in zip(names, parts) if not s]
    if missing:
        return {"__error": "the page has no %s" % ", ".join(missing)}
    js = ("var EN=" + json.dumps(page.en()) + ";\n" + pre + "\n" + "\n".join(parts) +
          "\n(async function(){\n" + (BODY if body is None else body) +
          "\n})().then(function(){ console.log(JSON.stringify(OUT)); },"
          "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n")
    return L.run_js(js), page.en()


# (4.0.4) the pill's tip and words, painted for real: connPaint, fwWarnPaint, refreshHealth's misses, a console picked
PILL_FNS = ["connPillFor", "connPaint", "fwWarnPaint", "refreshHealth", "curChanged"]
PILL_PRE = PRE.replace("function $(s){ return null; }", "").replace("function connPaint(){ PAINTED++; }", "") + r"""
function El(){ var self=this; this.className=""; this.attrs={};
  this.classList={add:function(c){ if((" "+self.className+" ").indexOf(" "+c+" ")<0) self.className=(self.className+" "+c).replace(/^\s+/,""); },
                  remove:function(c){ self.className=(" "+self.className+" ").split(" "+c+" ").join(" ").replace(/^\s+|\s+$/g,""); }}; }
El.prototype.getAttribute=function(k){ return (k in this.attrs)?this.attrs[k]:null; };
El.prototype.setAttribute=function(k,v){ this.attrs[k]=String(v); };
El.prototype.removeAttribute=function(k){ delete this.attrs[k]; };
var TX=new El();
function $(s){ return s==="#connText"?TX:null; }
function setShown(){ return false; } function setPaintSummaries(){}
function curId(){ return state.console||""; }
function consolePlat(id){ var c=state.consoleById[id]; return c?String(c.platform||"ps5"):"ps5"; }
function herePlatform(){ return "ps5"; }
"""
PILL_BODY = r"""
state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",ip:"10.250.5.80",online:true}]; state.consoleById={ps5:state.consoles[0]};
state.console="ps5";
function last(){ return CONN.length?CONN[CONN.length-1][1]:""; }
var H={ps5_ip:"10.250.5.80",connected:true,engine_ready:true,console_list:[{id:"ps5",online:true,engine_ready:true}],
       road:[{id:"ps5",ip:"10.250.5.80",s:60}]};
/* the console the pill is about could not come to this PC for a file, nothing from it since */
connPaint(H); OUT.road=[last(), TX.getAttribute("data-tip"), TOASTS.length];
H.road=[{id:"ps4",ip:"10.250.5.91",s:60}]; connPaint(H); OUT.other=[last(), TX.getAttribute("data-tip")];
var F={verdict:"no-rule",profile:"Public",profile_key:"diag_net_public",ip:"10.250.9.9"};
H.road=[{id:"ps5",ip:"10.250.5.80",s:60}]; H.fw=F; connPaint(H); OUT.both=[last(), TX.getAttribute("data-tip")];
delete H.fw; H.console_list[0].engine_ready=false; H.engine_ready=false; connPaint(H); OUT.notready=last();
/* an answer with the firewall's word, then two missed polls: the tip goes with "not answering" */
var G={ps5_ip:"10.250.5.80",connected:true,engine_ready:true,console_list:[{id:"ps5",online:true,engine_ready:true}],fw:F};
REPLY=function(){ return Promise.resolve(G); };
refreshHealth(); await settle(); OUT.tip1=TX.getAttribute("data-tip");
REPLY=function(){ return Promise.reject(new Error("timeout")); };
refreshHealth(); await settle(); refreshHealth(); await settle();
OUT.tip2=[TX.getAttribute("data-tip"), last()];
/* a console picked after those misses paints no pill from the health in hand (it is from before them) */
var n=CONN.length; curChanged("pick"); OUT.cur=CONN.length-n;
_hMiss=0; n=CONN.length; curChanged("pick"); OUT.cur0=CONN.length-n;
"""


def t_page():
    got = page_case(_TEXT["web"])
    if isinstance(got, dict):
        ok("the page's functions run in node", False, got.get("__error"))
        return
    o, en = got
    if o.get("__error"):
        ok("the page's functions run in node", False, o["__error"])
        return
    f, c, off, old = o.get("first") or {}, o.get("chk") or {}, o.get("off") or {}, o.get("old") or {}
    ok("W-B6: the pill reads the first PS5 from its console_list entry - online and ready - though the health keys "
       "came from a look that missed", f.get("on") is True and f.get("rdy") is True and f.get("ip") == "10.250.5.80", f)
    ok("W-B6: ...offline when that entry says so; an entry still checking, and a PC that sends no list, keep the keys",
       off.get("on") is False and c.get("on") is False and old.get("on") is True and old.get("rdy") is True,
       [off, c, old])
    want_u = (en.get("msg_eng_detail_unreachable", "").replace("{ip}", "10.250.5.80").replace("{console}", "PS5")
              .replace("{btn}", en.get("set_find_title", "")))
    ok("D4: 'unreachable' reads as its own sentence: the address, the console, and the button to press",
       o.get("u") == want_u and "{" not in o.get("u", "{") and en.get("set_find_title", "?") in o.get("u", ""),
       (o.get("u"), want_u))
    ok("D4: ...with 'looking for it now' while the PC looks, naming a PS4 as a PS4; shop-down keeps its words",
       str(o.get("l", "")).endswith(en.get("msg_eng_detail_looking", "?")) and " PS4 " in o.get("l", "")
       and o.get("s") == en.get("msg_eng_detail_shop_down"), (o.get("l"), o.get("s")))
    one, two, three = o.get("one") or {}, o.get("two") or {}, o.get("three") or {}
    ok("W-B8: one missed health poll paints nothing and switches no light off - the second in a row does",
       one.get("conn") == 0 and one.get("leds") == 0 and two.get("conn") == 1 and two.get("leds") == 5
       and two.get("said") == en.get("msg_conn_companion_not_answering"), (one, two))
    ok("W-B8: ...an answer between two misses starts the count again; the console page's failover still counts each",
       o.get("answered") == 1 and three.get("conn") == 1 and three.get("leds") == 5 and three.get("lost") == 3,
       (o.get("answered"), three))
    ok("W-B8: a console's page gives the first PC it tries 8 s, the others 4 s",
       o.get("ms") == [8000, 4000] and o.get("done") == 1, (o.get("ms"), o.get("done")))
    aw, an = o.get("away") or {}, o.get("away_no") or {}
    ok("house: the pill reads the first PS4 'checking' while its entry names another PC of the house at work with it - "
       "never 'offline' beside that PC's row in the Queue; an entry checking for no such reason keeps the keys",
       aw.get("chk") is True and aw.get("on") is False and an.get("on") is False and not an.get("chk"), (aw, an))
    got = page_case(_TEXT["web"], pre=PILL_PRE, body=PILL_BODY, fns=PILL_FNS, vars_=("_healthBusy", "FW_TOLD"))
    if isinstance(got, dict) or (got[0] or {}).get("__error"):
        ok("the pill's paint runs in node", False, got.get("__error") if isinstance(got, dict) else got[0]["__error"])
        return
    o = got[0]
    pill = "PS5 10.250.5.80"
    back = en.get("diag_back_bad", "?").replace("{console}", "PS5 (10.250.5.80)")
    fwtip = en.get("fw_warn_pill", "?").replace("{profile}", en.get("diag_net_public", "?"))
    ok("road: the pill of a console that could not come to this PC for a file says it cannot reach this PC - not "
       "'ready to install' - and its tip is the connection check's own sentence; no toast (the failed row said it)",
       o.get("road") == [pill + en.get("msg_conn_road_closed", "?"), back, 0], o.get("road"))
    ok("road: ...another console's word leaves this pill ready to install, with no tip",
       o.get("other") == [pill + en.get("msg_conn_install_ready", "?"), None], o.get("other"))
    ok("road: ...the firewall's word, which names the cause, keeps the tip; a console whose engine is not ready says that",
       o.get("both") == [pill + en.get("msg_conn_road_closed", "?"), fwtip]
       and o.get("notready") == pill + en.get("msg_conn_engine_not_ready", "?"), (o.get("both"), o.get("notready")))
    t2 = o.get("tip2") or [None, None]
    ok("P6: the firewall's tip goes with the pill's words when health stops answering ('not answering' carries no tip "
       "about the firewall)", o.get("tip1") == fwtip and t2[0] is None
       and t2[1] == en.get("msg_conn_companion_not_answering"), (o.get("tip1"), t2))
    ok("P6: ...and a console picked after two missed polls paints no pill from the health in hand (it is from before "
       "them) - one picked while health answers does", o.get("cur") == 0 and (o.get("cur0") or 0) >= 1,
       (o.get("cur"), o.get("cur0")))


_REAL_JB = None


def run():
    global _REAL_JB
    _REAL_JB = S._identifies_as_ps4_jailbreak
    py = (t_up, t_room, t_autostart, t_stream, t_start_shop, t_hold, t_pending, t_hints, t_health, t_ftp_seen, t_overlap,
          t_engine_state, t_autostart_house, t_house_list, t_road, t_health_stall, t_guard)
    if ONLY == "py":
        todo = py
    elif ONLY == "web":
        todo = (t_page,)
    else:
        todo = py + (t_page,)
    for t in todo:
        try:
            t()
        except Exception as e:                       # noqa: BLE001 - a check that raised is a check that failed
            import traceback
            traceback.print_exc()
            ok("%s ran to its end" % t.__name__, False, repr(e))
            unstub()
    bad = [n for n, good in RESULTS if not good]
    print("\n%d check(s), %d failure(s)" % (len(RESULTS), len(bad)))
    return 1 if bad else 0


def perturb():
    """Each perturbation must turn at least one check red - else that check cannot fail."""
    missed = []
    for i, (lab, _w, _old, _new) in enumerate(PERTURB):
        env = dict(os.environ, PMS_WIFI_PERTURB=str(i))
        p = subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=900)
        out = p.stdout + p.stderr
        if "PERTURB-MISS" in out:
            missed.append("%s (the text is not in its file once)" % lab)
            print("  [MISS] %s" % lab)
        elif p.returncode == 0:
            missed.append(lab)
            print("  [GREEN] %s - nothing noticed" % lab)
        else:
            reds = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("[FAIL]")]
            print("  [red] %s -> %s" % (lab, reds[0][:150] if reds else out.strip().splitlines()[-1:]))
    print("\n%d perturbation(s), %d unnoticed" % (len(PERTURB), len(missed)))
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(perturb() if "--perturb" in sys.argv else run())
