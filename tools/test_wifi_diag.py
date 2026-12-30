# -*- coding: utf-8 -*-
"""What a person is told when the road between a console and this PC is closed - over Wi-Fi above all (4.0.4).

THE CASE THIS EXISTS FOR WAS MEASURED: a laptop moved from its cable to a Wi-Fi network Windows calls Public, while the
app ran. The PC still reached both PS5s, so every light stayed green; whether the consoles could come back to it was said
nowhere, and what was said pointed the wrong way:

  * the connection check read the FIRST network Windows lists, not the one consoles are told to reach, and knew nothing of
    another firewall program, a firewall that is off, a rule for the port or a domain network;
  * one sentence served "blocked", "no rule" and "allowed on another network" alike - two of them could not be followed -
    and a home Wi-Fi was never offered as Private;
  * the check said "every link works" while a PS5 could not reach this PC - and the PS5 knew, and said nothing;
  * a row whose console could not come to this PC blamed the sharing, or said to check that the PC you sit at is on;
  * nothing warned before an install failed, and the console's Devices card showed that PC green;
  * a console on another network was never named as such, one 4 s try decided "cannot reach", and the detail was a
    Python class name.

NO CONSOLE AND NO NETWORK. The companion's own functions run against stand-ins - the firewall's read is canned text,
urlopen a table of answers that fails any request it was not given, this PC's addresses are made up - and its real
handler serves on 127.0.0.1; the page's functions run in node (tools/test_phb_lanes.py's harness); the PS5's PC table and
its two replies are the real C, lifted from server.c and built in WSL. Every address is 10.250.x.x.

    python tools/test_wifi_diag.py
    python tools/test_wifi_diag.py --perturb     each perturbation below must turn a check red (one part per file)
"""
import io
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
PS5_C = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
WEB = os.path.join(ROOT, "web", "index.html")
SHARED = os.path.join(ROOT, "shared")
_WORK = tempfile.mkdtemp(prefix="pms-wifi-diag-")
os.environ["PMS_CONFIG"] = os.path.join(_WORK, "config.json")
os.environ["PMS_TEST_MODE"] = "1"
sys.path.insert(0, COMPANION)
sys.path.insert(0, HERE)
from ps4_sync_cheat_core import defn, region   # noqa: E402
for _st in (sys.stdout, sys.stderr):                 # a sentence in a detail may hold any character
    try:
        _st.reconfigure(errors="backslashreplace")
    except Exception:                                 # noqa: BLE001
        pass

# (perturbation, which file, the text in it, what it becomes) - each must turn at least one check red
PERTURB = [
    # ---- companion/server.py: the firewall read and its verdict (D2, A10) ----
    ("the firewall is judged for the first network Windows lists again", "py",
     "            if any(a == ip for a, _p in n.get(\"addrs\") or []):", "            if False:"),
    ("a domain network is not the Domain profile", "py",
     "    return \"Domain\" if c.lower().startswith(\"domain\") else c", "    return c"),
    ("a firewall that is off reads as no rule", "py",
     "    if not on:\n        verdict = \"other-product\" if products else \"off\"\n",
     "    if False:\n        verdict = \"off\"\n"),
    ("a rule for the port does not count", "py",
     "    rules = list(raw.get(\"rules\") or []) + list(raw.get(\"port_rules\") or [])",
     "    rules = list(raw.get(\"rules\") or [])"),
    ("another firewall program is not seen", "py",
     "            if v.strip() and v.strip() not in raw[\"products\"]:\n                raw[\"products\"].append(v.strip())",
     "            pass"),
    # ---- the fix for each verdict (D3) ----
    ("blocked leads with deleting the rule", "py",
     "        return pl_say(\"diag_fix_fw_block\" if again else \"diag_fix_fw_tick\", profile=pk)",
     "        return pl_say(\"diag_fix_fw_block\", profile=pk)"),
    ("a Public Wi-Fi allowed on Private (Windows' own prompt rules too) is told to tick Public first", "py",
     "    if v in (\"blocked\", \"other-profile\") and public and \"private\" in (fw.get(\"allow_on\") or []):",
     "    if False:"),
    ("no rule on a Public network is told to tick Public", "py",
     "        if public:\n            return pl_say(\"diag_fix_fw_add_private\"",
     "        if False:\n            return pl_say(\"diag_fix_fw_add_private\""),
    ("another firewall program beside a Windows Firewall that reads on gets Windows Security's fix", "py",
     "    if v in (\"blocked\", \"no-rule\", \"other-profile\", \"other-product\") and fw.get(\"products\"):",
     "    if v == \"other-product\" and fw.get(\"products\"):"),
    ("no rule is told to tick a box that is not there", "py",
     "        return pl_say(\"diag_fix_fw_add\", profile=pk)", "        return pl_say(\"diag_fix_fw_tick\", profile=pk)"),
    ("the network type goes as English, not as its key", "py",
     "    pk = _FW_PROFILE_KEY.get(prof.lower(), \"diag_net_public\")\n", "    pk = prof or \"Public\"\n"),
    ("one firewall line for two networks that disagree", "py",
     "        if i and len(distinct) == 1:\n            continue\n", "        if i:\n            continue\n"),
    ("a read cut before this program's rules reads as no rule", "py",
     "    elif not rules_read and not raw.get(\"rules\"):\n", "    elif False:\n"),
    ("no rule on a read cut before the port rules is strong evidence", "py",
     "    return v == \"blocked\" or bool(fw.get(\"rules_read\") and fw.get(\"ports_read\"))", "    return True"),
    ("another firewall program beside a Windows Firewall that reads on is Windows Firewall's warning", "py",
     "        if vv in (\"blocked\", \"no-rule\", \"other-profile\") and v.get(\"products\"):", "        if False:"),
    ("a read that ran out of time says nothing", "py",
     "        if vv == \"unknown\" and (raw or {}).get(\"error\"):", "        if False:"),
    # ---- the address a console is told, in the report: never one this PC no longer has (D7) ----
    ("a console off through a move is judged by the address this PC lost", "py",
     "        if not told or told not in mine:\n            told = companion_ip_for(ip)\n        told_all.append(told)\n",
     "        told = told or companion_ip_for(ip)\n        told_all.append(told)\n"),
    # ---- the read itself, the memo, Check now (D2, D3) ----
    ("Check now answers from the read before it", "py",
     "fwbox[\"raw\"] = _fw_read(fresh=fresh, port=srv.cfg[\"companion\"][\"port\"])",
     "fwbox[\"raw\"] = _fw_read(port=srv.cfg[\"companion\"][\"port\"])"),
    ("a fresh read takes whatever the memo holds", "py",
     "            return m if _FW_MEMO[\"at\"] > asked else None", "            return m"),
    ("the firewall read is remembered ten thousand minutes", "py",
     "def _fw_read(fresh=False, max_age=60.0, port=None):", "def _fw_read(fresh=False, max_age=600000.0, port=None):"),
    ("a later check on the same read names the rule to delete", "py",
     "    read_at = float((raw or {}).get(\"at\") or now)\n", "    read_at = now\n"),
    ("Check now's read leaves the header's warning up", "py",
     "    line = _fw_watch_put(raw)\n    if line:\n        print(line)\n", ""),
    ("another port's read, or an older one, changes the watch's word", "py",
     "        if not addrs or raw.get(\"port\") != w.get(\"port\") or float(raw.get(\"at\") or 0) < float(w.get(\"raw_at\") or 0):",
     "        if not addrs:"),
    ("the row's firewall is judged for 8710 whatever the port", "py",
     "        fw = firewall_state(host, port=uport, max_age=_FW_WATCH_EVERY + 60)",
     "        fw = firewall_state(host, max_age=_FW_WATCH_EVERY + 60)"),
    ("the road back's firewall is judged for 8710 whatever the port", "py",
     "            fw = firewall_state(told, port=port)", "            fw = firewall_state(told)"),
    # ---- the road back (D1) ----
    ("the console's own word on reaching this PC is not read", "py",
     "        if reach.get(\"word\") == \"failed\":\n            r_fail = r_at\n", "        if False:\n            r_fail = r_at\n"),
    ("the PS5's own word that it got through is no evidence", "py", "    if r_ok and r_ok >= failed:", "    if False:"),
    ("the quiet warning ignores whether the announcements still land", "py",
     "if (reg.get(\"ok\") and since and now - last_ok < 60 and len(got) >= 3",
     "if (reg.get(\"ok\") and since and len(got) >= 3"),
    ("a PS4's silence is evidence", "py",
     "    if not failed and not r_fail and str(plat or \"\").lower() != \"ps4\":", "    if not failed and not r_fail:"),
    ("two answered asks are enough", "py",
     "len(got) >= 3 and got[-1] - got[0] > 130", "len(got) >= 2"),
    ("a request that came in on the old address counts for the new one", "py",
     "    if seen and via and told and via != told:\n        seen = 0\n", ""),
    ("a closed road ignores another network", "py",
     "    if other_net:\n        return pl_say(\"diag_fix_router\", pc=pc, console=console, con=con_ip)\n", ""),
    ("Windows Firewall lets it in and the fix still names Windows Firewall", "py",
     "    return fw_fix(fw, again=bool(fw.get(\"again\"))) or pl_say(\"diag_fix_between\")",
     "    return fw_fix(dict(fw, verdict=\"no-rule\"))"),
    ("the console's reach is never asked", "py",
     "\"http://%s:%d/api/pcs\" % (ip, sport)", "\"http://%s:%d/api/none\" % (ip, sport)"),
    # ---- the check's own looks (D11, D9) ----
    ("one try decides \"cannot reach\"", "py", "        for attempt in (0, 1):", "        for attempt in (0,):"),
    ("the detail is a class name again", "py",
     "            f[\"why\"] = None if isinstance(h, dict) else _diag_why(err, 4)",
     "            f[\"why\"] = None if isinstance(h, dict) else {\"say\": \"\", \"args\": {}, \"msg\": err.__class__.__name__}"),
    ("the TLS probe asks 8710 whatever the port", "py",
     "\"http://%s:%d/api/payloads\" % (ip, sport)", "\"http://%s:8710/api/payloads\" % ip"),
    ("a console on another network is told to check it is switched on", "py",
     "        if other_net:\n            return [_diag_row(\"con-%s\" % cid", "        if False:\n            return [_diag_row(\"con-%s\" % cid"),
    ("a console that answers from another network is not named as such", "py",
     "    if other_net:\n        rows.append(_diag_row(\"net-%s\" % cid", "    if False:\n        rows.append(_diag_row(\"net-%s\" % cid"),
    ("\"no console found\" says nothing of another network", "py",
     "            fix_said=pl_say(\"diag_fix_con_none\"))", "            \"Switch the console on.\")"),
    ("the networks looked through are not said", "py",
     "return self._json({\"found\": _found, \"bases\": _bases, \"test_mode\": True,",
     "return self._json({\"found\": _found, \"test_mode\": True,"),
    # ---- a row that could not reach this PC (D5, C10) ----
    ("a request that came in between is ignored", "py",
     "    if host not in mine or float(_SEEN_FROM.get(cip) or 0) >= since:", "    if host not in mine:"),
    ("another PC's file blames this PC", "py",
     "    mine = set(local_ips()) | {lan_ip()}\n", "    mine = set(local_ips()) | {lan_ip(), host}\n"),
    ("the firewall's words while another program decides", "py",
     "    if v not in (\"blocked\", \"no-rule\", \"other-profile\") or not fw.get(\"on\", True) or fw.get(\"products\"):",
     "    if v not in (\"blocked\", \"no-rule\", \"other-profile\") or not fw.get(\"on\", True):"),
    ("the spawn verdict never asks for the evidence", "py",
     "                said = road_closed_said(self, url, handed_at)", "                said = None"),
    ("a code decided before any fetch reads as a closed road", "py",
     "    if code in (0, 0x80B2116F, 0x80B21104, 0x80F00003) or (code & 0xFFFF0000) == 0x80A40000:",
     "    if code == 0:"),
    ("the console's app database code reads as a closed road", "py",
     "0x80F00003) or (code & 0xFFFF0000) == 0x80A40000:", "0x80F00003):"),
    ("the pull lane says \"check that it is switched on\" again", "py",
     "                        said = (None if done or (blank < 2 and self._pull_dropped(j))\n"
     "                                else road_closed_said(bridge, pull_url, asked_at))",
     "                        said = None"),
    ("a HEAD is no evidence", "py",
     "        _seen_here(self)          # (a console's HEAD proves the road back as well as a GET - diag_report)\n", ""),
    ("the address a request came in on is not kept", "py",
     "        _SEEN_VIA[who] = handler.connection.getsockname()[0]", "        pass"),
    ("answered asks are not written down", "py", "            _asked.append(time.time())", "            pass"),
    ("a POST is no evidence", "py",
     "        _seen_here(self)          # (every request from a console proves the road back - diag_report)\n", ""),
    # ---- the warning before an install fails (D6) ----
    ("a laptop on a cafe's Wi-Fi with no console is warned", "py",
     "        if not reg.get(\"ok\") or now - float(reg.get(\"at\") or 0) > 60:\n            continue\n", ""),
    ("a console that reached this PC there is warned about anyway", "py",
     "        if s and now - s < 300 and (via or {}).get(cip) in (None, \"\", a):\n            continue\n", ""),
    ("health carries no firewall word", "py",
     "                               \"fw\": fw_health_word(", "                               \"fw_\": fw_health_word("),
    ("the firewall watch never stores what it read", "py",
     "    w.update(doc=doc, at=time.time(), raw_at=float(raw.get(\"at\") or 0))\n", ""),
    ("the watch reads only once, never again on a move", "py",
     "    if sig == w.get(\"sig\") and now - float(w.get(\"read_at\") or 0) <= _FW_WATCH_EVERY:",
     "    if w.get(\"sig\") is not None:"),
    ("the watch never reads again after five minutes", "py",
     "    if sig == w.get(\"sig\") and now - float(w.get(\"read_at\") or 0) <= _FW_WATCH_EVERY:",
     "    if sig == w.get(\"sig\"):"),
    ("the watch forgets this PC's own address", "py",
     "                  | ({str(lan)} if lan else set()))", ")"),
    # ---- web/index.html ----
    ("a line with a key prints the English", "web", "if(k && DIAG_SAID.indexOf(k)>=0){", "if(false){"),
    ("the fix's key is not read", "web", "fx=diagSaid(l.fix_say,l.fix_args,l.fix)", "fx=String(l.fix||\"\")"),
    ("every address reads as one network", "web", "return x[0]!==y[0] || x[1]!==y[1] || x[2]!==y[2];", "return false;"),
    ("one try decides on the television too", "web",
     "return look().catch(function(){ return new Promise(function(r){ setTimeout(r,1500); }).then(look); }).then(function(ph){",
     "return look().then(function(ph){"),
    ("the television asks the PCs one after another", "web",
     "return Promise.all(cands.map(function(pc){ return one(pc); })).then(function(ls){ ls.forEach(function(l){ lines.push(l); }); });",
     "var ch=Promise.resolve(), ls=[]; cands.forEach(function(pc){ ch=ch.then(function(){ return one(pc).then(function(l){ ls.push(l); }); }); });"
     " return ch.then(function(){ ls.forEach(function(l){ lines.push(l); }); });"),
    ("a key the PC sends prints its English", "web",
     "\"diag_fw_off\",\"diag_fw_other_product\",\"diag_fw_both\",\"diag_fw_unread\",",
     "\"diag_fw_off\",\"diag_fw_other_product\","),
    ("a PC on another network is a firewall on the television", "web",
     "fix:ipMayDiffer(host,PROFILE.servedIp)?tsub(\"msg_conn_pc_other_net\",{pc:nm}):t(\"msg_conn_pc_firewall\")",
     "fix:t(\"msg_conn_pc_firewall\")"),
    ("a PC the console cannot reach is green on the Devices card", "web",
     "var c=p.counts||{}, cut=ro&&pcCannotReach(p,uh);", "var c=p.counts||{}, cut=false;"),
    ("the console's own word does not light it amber", "web", "p.reach===\"failed\" || ", ""),
    ("the green PC count keeps the PC it cannot reach", "web",
     "    if(np && setReadOnly()){ var uh=pcUnreachHost();\n", "    if(false){ var uh=pcUnreachHost();\n"),
    ("nothing found says nothing of where", "web",
     "var none=nb.length?tsub(\"msg_discover_none_where\",{nets:nb.join(\", \")}):t(\"msg_discover_none_found\");",
     "var none=t(\"msg_discover_none_found\");"),
    ("Find drops the networks it looked through", "web",
     "    SET.foundBases=(r.bases instanceof Array)?r.bases:[];\n", ""),
    ("the firewall toast comes every poll", "web", "if(w && !FW_TOLD){ FW_TOLD=true;", "if(w){"),
    ("a console's own page is warned about this PC's firewall", "web",
     "&&!PROFILE.onConsole)?h.fw:null, tx=$(\"#connText\");", ")?h.fw:null, tx=$(\"#connText\");"),
    ("the pill never reads the firewall word", "web", "  try{ fwWarnPaint(h,_road); }catch(e){}\n", ""),
    ("the Troubleshooting summary stays idle with a firewall word", "web",
     "SET.diag==null?(fwW?led(false)+esc(t(\"set_sum_diag_warn\")):esc(t(\"set_sum_trouble_idle\")))",
     "SET.diag==null?esc(t(\"set_sum_trouble_idle\"))"),
    ("the Hub tells a PC on another network to check its firewall", "web",
     "(ipMayDiffer(pc.ip,PROFILE.servedIp)?\"hub_pc_other_net\":\"hub_pc_unreach\")", "\"hub_pc_unreach\""),
    ("a row that could not reach the PC prints the English", "web",
     "  return phbKeySaid(es);\n}", "  return \"\";\n}"),
    ("the error row never asks for its key", "web",
     "(phbErrSaid(b)||String(b.msg||t(\"msg_q_state_error\")))", "(String(b.msg||t(\"msg_q_state_error\")))"),
    ("a held row's line never asks for its key", "web",
     "return phbKeySaid(tk)||phbErrSaid(tk)||String(tk.msg||\"\");", "return phbKeySaid(tk)||String(tk.msg||\"\");"),
    ("a held row's label never asks for its key", "web",
     "phbKeySaid(f)||phbErrSaid(f)||String(f.msg||\"\")", "phbKeySaid(f)||String(f.msg||\"\")"),
    # ---- ps5-app/onconsole/server.c ----
    ("one failed try of the console is a closed road", "c",
     "    if (p->reach_fails >= 2 && p->reach_fail_ms", "    if (p->reach_fails >= 1 && p->reach_fail_ms"),
    ("a try that got through does not end the failures", "c",
     "            if (ok) { g_pcs[i].reach_ok_ms = now; g_pcs[i].reach_fails = 0; }",
     "            if (ok) { g_pcs[i].reach_ok_ms = now; }"),
    ("a port that changed keeps the old port's word", "c",
     "    if (!p || !p->reach_port || p->reach_port != p->port) return \"\";", "    if (!p) return \"\";"),
    ("/api/pcs leaves the reach out", "c",
     "first ? \"\" : \",\", pcs[i].ip, pcs[i].port, enm, evr, rch);",
     "first ? \"\" : \",\", pcs[i].ip, pcs[i].port, enm, evr, \"\");"),
    ("the Devices reply leaves the reach out", "c",
     "pcs[i].ip, pcs[i].port, rch, pcs[i].count, pcs[i].count);", "pcs[i].ip, pcs[i].port, \"\", pcs[i].count, pcs[i].count);"),
    ("the merge never writes down a failed dial", "c",
     "                pc_note_reach(local_copy[i].ip, local_copy[i].port, 0);     /* (4.0.4: said in /api/pcs) */\n", ""),
    ("a new machine at an address keeps the old machine's reach", "c",
     "            e->reach_ok_ms = 0;\n            e->reach_fail_ms = 0;\n            e->reach_fails = 0;\n"
     "            e->reach_port = 0;\n", ""),
    # (the retirement's own reach zeroing cannot be seen: pc_register empties a retired slot when it hands it back,
    # and every reader drops a retired entry - so it is the hand-back that row J guards)
    ("a retired entry handed back to its machine keeps the reach written into it after the move", "c",
     "    int handed = strcmp(g_pcs[slot].ip, ip) != 0 || g_pcs[slot].last_ms == PC_RETIRED_MS;",
     "    int handed = strcmp(g_pcs[slot].ip, ip) != 0;"),
    ("a dial that answered without a whole document (-2) is a road that failed", "c",
     "            if (mr == -1) {\n                pc_note_reach(local_copy[i].ip, local_copy[i].port, 0);",
     "            if (mr) {\n                pc_note_reach(local_copy[i].ip, local_copy[i].port, 0);"),
]

_SRC = {"py": os.path.join(COMPANION, "server.py"), "web": WEB, "c": PS5_C}
_TEXT = {k: io.open(p, encoding="utf-8", errors="replace").read() for k, p in _SRC.items()}
_one = os.environ.get("PMS_WIFI_DIAG_PERTURB", "")
_PART = ""
if _one and "--perturb" not in sys.argv:
    _lab, _which, _old, _new = PERTURB[int(_one)]
    if _TEXT[_which].count(_old) != 1:
        raise SystemExit("PERTURB-MISS: the text occurs %d times in %s, not once"
                         % (_TEXT[_which].count(_old), os.path.basename(_SRC[_which])))
    _TEXT[_which] = _TEXT[_which].replace(_old, _new)
    _PART = _which
if "--perturb" not in sys.argv:
    S = types.ModuleType("server")
    S.__file__ = _SRC["py"]
    sys.modules["server"] = S
    exec(compile(_TEXT["py"], S.__file__, "exec"), S.__dict__)
    import test_phb_lanes as L                       # noqa: E402  (the page as node runs it)

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, ("" if cond or detail == "" else "  - %s" % (detail,))))
    return bool(cond)


ME = "10.250.0.87"          # this PC's Wi-Fi address (made up), the one every console is told
CABLE = "10.250.0.89"       # ...and its cable address
PS5A, PS5B, PS4C, PS5D = "10.250.0.80", "10.250.0.81", "10.250.1.82", "10.250.0.83"

# THE READS: what the one PowerShell process writes, on the measured laptop and its neighbours
DUAL = ("N=Private|Internet|%s/24|HomeCable\nN=Public|Internet|%s/24|HomeWiFi\nF=Domain|True\nF=Private|True\n"
        "F=Public|True\nR=Allow|Private\nD=rules\nE=ports\n" % (CABLE, ME))
VETH = ("N=Public|NoTraffic|172.29.0.1/20|Unidentified network\nN=Private|Internet|%s/24|HomeWiFi\nF=Private|True\n"
        "F=Public|True\nR=Allow|Private\nD=rules\nE=ports\n" % ME)
DOMAIN = "N=DomainAuthenticated|Internet|%s/23|corp.example\nF=Domain|True\nR=Allow|Domain, Private\nD=rules\nE=ports\n" % ME
OFF = "N=Public|Internet|%s/24|Cafe\nF=Public|False\nD=rules\nE=ports\n" % ME
OTHER = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|False\nX=Norton Security\nD=rules\nE=ports\n" % ME
OTHER_ON = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nX=Norton Security\nD=rules\nE=ports\n" % ME   # both on
PORT = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nD=rules\nT=1|4\nE=ports\n" % ME
BLOCK = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nR=Block|Public\nR=Allow|Any\nD=rules\nE=ports\n" % ME
NORULE = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nD=rules\nE=ports\n" % ME
CUT = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nR=Allow|Public\n" % ME          # timed out after the rules
# timed out BEFORE this program's rules were listed (a slow PC, a cold PowerShell at start)
CUT_BEFORE = "N=Private|Internet|%s/24|Home\r\nF=Domain|True\r\nF=Private|True\r\nF=Public|True\r\n" % ME
CUT_PORTS = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nD=rules\n" % ME     # ...after them, before the port rules
CUT_BLOCK = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nR=Block|Public\n" % ME      # ...with a block already seen
# WHAT WINDOWS' OWN PROMPT WRITES when only "Private networks" is ticked: an Allow for Private and a Block for Public
PROMPT = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nR=Allow|Private\nR=Block|Public\nD=rules\nE=ports\n" % ME
PROMPT_ON_PRIVATE = ("N=Private|Internet|%s/24|HomeWiFi\nF=Private|True\nR=Allow|Private\nR=Block|Private\nD=rules\n"
                     "E=ports\n" % ME)                                    # the network is Private and still blocked
NORULE_PRIVATE = "N=Private|Internet|%s/24|HomeWiFi\nF=Private|True\nD=rules\nE=ports\n" % ME
ALLOWED = "N=Public|Internet|%s/24|HomeWiFi\nF=Public|True\nR=Allow|Public\nD=rules\nE=ports\n" % ME   # after the fix


def parse(text):
    return S._fw_parse(text)


class Swap(object):
    """Names of the companion swapped for stand-ins, and put back."""

    def __init__(self):
        self.was = []

    def put(self, obj, name, value):
        self.was.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)

    def back(self):
        for obj, name, value in reversed(self.was):
            setattr(obj, name, value)
        self.was = []


def these_addresses(sw):
    """This PC is 10.250.0.87 (and its cable 10.250.0.89) for every function that asks."""
    sw.put(S, "local_ips", lambda: [ME, CABLE])
    sw.put(S, "lan_ip", lambda: ME)
    sw.put(S, "companion_ip_for", lambda ip: ME)


# =====================================================================================================================
# 1. THE FIREWALL OF THE NETWORK CONSOLES REACH (D2, A10)
# =====================================================================================================================
def t_verdicts():
    raw = parse(DUAL)
    wifi, cable = S.fw_verdict(raw, ME), S.fw_verdict(raw, CABLE)
    ok("A10: with a Private cable and a Public Wi-Fi, the Wi-Fi address is judged on the Wi-Fi's own network "
       "(allowed on Private only: other-profile)",
       wifi.get("profile") == "Public" and wifi.get("verdict") == "other-profile" and wifi.get("bound") is True
       and wifi.get("name") == "HomeWiFi" and wifi.get("allow_on") == ["private"], wifi)
    ok("A10: ...and the cable address on the cable's (allowed) - the first network listed decides neither",
       cable.get("profile") == "Private" and cable.get("verdict") == "allowed", cable)
    gone = S.fw_verdict(raw, "10.250.0.55")
    ok("D2: an address that is not bound any more reads the first connected network, as before (not \"no rule\")",
       gone.get("profile") == "Private" and gone.get("bound") is False and gone.get("verdict") == "allowed", gone)
    v = S.fw_verdict(parse(VETH), ME)
    ok("D2: a Public vEthernet listed first does not decide the Wi-Fi's verdict",
       v.get("profile") == "Private" and v.get("verdict") == "allowed", v)
    v = S.fw_verdict(parse(DOMAIN), ME)
    ok("D2: a domain network is the Domain profile - a rule for \"Domain, Private\" lets it in",
       v.get("profile") == "Domain" and v.get("verdict") == "allowed", v)
    v = S.fw_verdict(parse(OFF), ME)
    ok("D2: Windows Firewall off on that network, no other program: \"off\", never \"no rule\"",
       v.get("verdict") == "off" and v.get("on") is False, v)
    v = S.fw_verdict(parse(OTHER), ME)
    ok("D2: ...and with another firewall program registered: that program decides (other-product, named)",
       v.get("verdict") == "other-product" and v.get("products") == ["Norton Security"], v)
    v = S.fw_verdict(parse(PORT), ME)
    ok("D2: an inbound rule for the companion's port lets it in, whatever program it names",
       v.get("verdict") == "allowed" and "Allow|Public" in v.get("detail", ""), v)
    v = S.fw_verdict(parse(BLOCK), ME)
    ok("D2: a block outranks an allow", v.get("verdict") == "blocked", v)
    v = S.fw_verdict(parse(NORULE), ME)
    ok("D2: no rule at all is no-rule", v.get("verdict") == "no-rule", v)
    v = S.fw_verdict(parse(CUT), ME)
    ok("D2: a read cut short keeps what came before the cut - the program's own rules decide",
       v.get("verdict") == "allowed", v)
    v = S.fw_verdict(parse(CUT_BEFORE), ME)
    ok("D2: a read cut BEFORE this program's rules were listed is unknown - never \"no rule\", and no evidence",
       v.get("verdict") == "unknown" and v.get("rules_read") is False and not S._fw_blocks(v), v)
    v = S.fw_verdict(parse(CUT_PORTS), ME)
    ok("D2: ...one cut after them, before the port rules, says no rule - but that is no strong evidence (a rule for "
       "the port may be past the cut)", v.get("verdict") == "no-rule" and v.get("rules_read") is True
       and v.get("ports_read") is False and not S._fw_blocks(v), v)
    v = S.fw_verdict(parse(CUT_BLOCK), ME)
    ok("D2: ...a block it did see is evidence however short the read (a block outranks every allow)",
       v.get("verdict") == "blocked" and S._fw_blocks(v), v)
    ok("D2: a whole read that finds no rule is strong evidence", S._fw_blocks(S.fw_verdict(parse(NORULE), ME)))
    ok("D2: a read that said nothing is unknown (no line is drawn from it)",
       S.fw_verdict(parse(""), ME).get("verdict") == "unknown" and S.fw_verdict(None, ME) == {})
    ok("D2: the read's own script has no backslash, and reads the profiles, the firewall, other programs and the port",
       "\\" not in S._fw_script(["C:/x/PKG-MUTANT-SHOP.exe"], 8710) and
       all(w in S._fw_script(["C:/x/a.exe"], 8710) for w in ("Get-NetConnectionProfile", "Get-NetFirewallProfile",
                                                             "SecurityCenter2", "HNetCfg.FwPolicy2", "'8710'")))


def t_fixes():
    def fix(text, ip=ME, again=False):
        v = S.fw_verdict(parse(text), ip)
        return S.fw_fix(v, again=again) or {}
    f = fix(DUAL)
    ok("D3: allowed on Private, the Wi-Fi Public: make the home Wi-Fi Private first, by its name - tick Public second",
       f.get("say") == "diag_fix_fw_private" and f.get("args", {}).get("network") == "HomeWiFi"
       and "Private network" in f.get("msg", "") and f["msg"].index("Private network") < f["msg"].index("tick"), f)
    ok("D3: ...the network type handed over as its key, so the page says it as Windows does in the reader's language",
       f.get("args", {}).get("profile_key") == "diag_net_public", f.get("args"))
    f = fix(BLOCK)
    ok("D3: blocked, the first time: tick it in Allow an app, Change settings first - never \"delete a rule\"",
       f.get("say") == "diag_fix_fw_tick" and "Change settings" in f.get("msg", "") and "wf.msc" not in f.get("msg", ""), f)
    f = fix(BLOCK, again=True)
    ok("D3: blocked again at a later check: the rule to delete, in wf.msc", f.get("say") == "diag_fix_fw_block"
       and "wf.msc" in f.get("msg", ""), f)
    f = fix(NORULE_PRIVATE)
    ok("D3: no rule: Allow another app and Browse to the program - a tick cannot be made on an app the list does not "
       "have", f.get("say") == "diag_fix_fw_add" and "Allow another app" in f.get("msg", "")
       and f.get("args", {}).get("profile_key") == "diag_net_private", f)
    f = fix(NORULE)
    ok("D3: ...on a Public network: make the home network Private first, by its name, then Allow another app with "
       "Private ticked - never Public, which opens this app on every cafe's Wi-Fi",
       f.get("say") == "diag_fix_fw_add_private" and f.get("args", {}).get("network") == "HomeWiFi"
       and f.get("args", {}).get("profile_key") == "diag_net_private"
       and f["msg"].index("Private network") < f["msg"].index("Allow another app") and "Public" not in f["msg"], f)
    f, g = fix(PROMPT), fix(PROMPT, again=True)
    ok("D3: the rules Windows' own prompt writes (Allow Private, Block Public) on a Public home Wi-Fi: make it "
       "Private first - the Allow then applies - and tick Public only as the alternative",
       f.get("say") == "diag_fix_fw_private" and f.get("args", {}).get("network") == "HomeWiFi", f)
    ok("D3: ...and a later check never sends anyone to delete that block in wf.msc (it may be deliberate)",
       g.get("say") == "diag_fix_fw_private" and "wf.msc" not in g.get("msg", ""), g)
    f, g = fix(PROMPT_ON_PRIVATE), fix(PROMPT_ON_PRIVATE, again=True)
    ok("D3: a network that is Private and still blocked: the tick first, the rule to delete at a later check",
       f.get("say") == "diag_fix_fw_tick" and g.get("say") == "diag_fix_fw_block", (f, g))
    ok("D3: the way to make a network Private holds for a cable too (Wi-Fi or Ethernet, not the Wi-Fi page alone)",
       all("Wi-Fi or Ethernet" in S.SENTENCE_EN[k] for k in ("diag_fix_fw_private", "diag_fix_fw_add_private")))
    f = fix(OTHER)
    ok("D3: another firewall program: allow it in that program, by name",
       f.get("say") == "diag_fix_fw_other_product" and "Norton Security" in f.get("msg", ""), f)
    f = fix(OTHER_ON)
    ok("D3: ...first, too, when it is registered beside a Windows Firewall that reads on - this PC cannot tell which "
       "of the two decides", f.get("say") == "diag_fix_fw_other_product" and "Norton Security" in f.get("msg", ""), f)
    ok("D3: nothing to press when it is allowed or off", not fix(PORT) and not fix(OFF))
    # the lines, one per network a console is told when they disagree
    S._FW_BLOCKED_SEEN.clear()
    rows = S.diag_fw_lines(parse(DUAL), [ME, CABLE], 1000.0)
    ids = [(r["id"], r["level"], r.get("say")) for r in rows]
    ok("A10: two networks that disagree are two firewall lines, each with its own verdict",
       ids == [("pc-firewall", "warn", "diag_fw_no_rule"), ("pc-firewall-%s" % CABLE, "ok", "diag_fw_allowed")], ids)
    rows = S.diag_fw_lines(parse(DUAL), [ME, ME], 1000.0)
    ok("A10: ...one line when every console is told the same address", len(rows) == 1, rows)
    S._FW_BLOCKED_SEEN.clear()
    a = S.diag_fw_lines(parse(BLOCK), [ME], 1000.0)
    b = S.diag_fw_lines(parse(BLOCK), [ME], 1005.0)
    c = S.diag_fw_lines(parse(BLOCK), [ME], 1100.0)
    ok("D3: blocked: a check five seconds later still says tick; one a minute later names the rule to delete",
       [x[0].get("fix_say") for x in (a, b, c)] == ["diag_fix_fw_tick", "diag_fix_fw_tick", "diag_fix_fw_block"],
       [x[0].get("fix_say") for x in (a, b, c)])
    r = S.diag_fw_lines(parse(OTHER), [ME], 1000.0)[0]
    ok("D2: another program's firewall is information, not a warning - this PC cannot read its rules",
       r["level"] == "info" and r.get("say") == "diag_fw_other_product" and "Norton Security" in r["text"], r)
    r = S.diag_fw_lines(parse(OFF), [ME], 1000.0)[0]
    ok("D2: Windows Firewall off: an ok line that says so", r["level"] == "ok" and r.get("say") == "diag_fw_off", r)
    r = S.diag_fw_lines(parse(OTHER_ON), [ME], 1000.0)[0]
    ok("D2: another firewall program beside a Windows Firewall that reads on: information naming both, that "
       "program's fix first - not Windows Firewall's warning", r["level"] == "info" and r.get("say") == "diag_fw_both"
       and "Norton Security" in r["text"] and r.get("fix_say") == "diag_fix_fw_other_product", r)
    raw = parse(CUT_BEFORE)
    raw["error"] = "timeout"
    r = S.diag_fw_lines(raw, [ME], 1000.0)
    ok("D2: a read that ran out of time before this program's rules says so - information, no verdict guessed",
       [(x["level"], x.get("say")) for x in r] == [("info", "diag_fw_unread")] and "timeout" in r[0]["detail"], r)
    r = S.diag_fw_lines(parse(CUT_PORTS), [ME], 1000.0)[0]
    ok("D2: ...one cut before the port rules keeps its line, and says not every rule was read",
       r.get("say") == "diag_fw_no_rule" and "not every rule was read" in r["detail"], r)
    # "a later check" is a later READ: the same read looked at again half a minute on is not one
    S._FW_BLOCKED_SEEN.clear()
    raw = parse(BLOCK)
    raw["at"] = 5000.0
    a = S.diag_fw_lines(raw, [ME], 5000.0)
    b = S.diag_fw_lines(raw, [ME], 5035.0)
    raw2 = parse(BLOCK)
    raw2["at"] = 5040.0
    c = S.diag_fw_lines(raw2, [ME], 5041.0)
    ok("D3: the same read looked at again 35 s later still says tick; a read 40 s newer that still finds it blocked "
       "names the rule to delete", [x[0].get("fix_say") for x in (a, b, c)]
       == ["diag_fix_fw_tick", "diag_fix_fw_tick", "diag_fix_fw_block"], [x[0].get("fix_say") for x in (a, b, c)])
    S._FW_BLOCKED_SEEN.clear()


# =====================================================================================================================
# 2. CAN THE CONSOLE REACH THIS PC? (D1)
# =====================================================================================================================
def t_back():
    now = 100000.0
    reg = {"ok": True, "n": 40, "told": ME, "at": now - 4, "since": now - 1500}
    nr = S.fw_verdict(parse(NORULE), ME)
    alw = S.fw_verdict(parse(PORT), ME)

    def cb(**k):
        a = dict(name="PS5 (%s)" % PS5A, reg=reg, seen=0, failed=0, now=now, port=8710, fw=nr, plat="PS5", con_ip=PS5A)
        a.update(k)
        return S.connect_back(a.pop("name"), a.pop("reg"), a.pop("seen"), a.pop("failed"), a.pop("now"), a.pop("port"),
                              **a)
    r = cb(reach={"word": "failed", "s": 40})
    ok("D1: the PS5 says its last tries to reach this PC failed: a bad line, never \"every link works\"",
       r["level"] == "bad" and r.get("say") == "diag_back_bad" and "%s:8710" % ME in r["detail"], r)
    ok("D1: ...and its fix is this network's firewall fix (no rule on a Public Wi-Fi: make it Private, then Allow "
       "another app)", r.get("fix_say") == "diag_fix_fw_add_private", r)
    r = cb(reach={"word": "failed", "s": 40}, seen=now - 10, via=ME)
    ok("D1: a request from it that came after its failed try: it reaches this PC", r["level"] == "ok", r)
    r = cb(reach={"word": "failed", "s": 40}, seen=now - 10, via=CABLE)
    ok("D1: ...but one that came in on this PC's cable says nothing about the Wi-Fi address it is told",
       r["level"] == "bad", r)
    r = cb(reach={"word": "failed", "s": 1200})
    ok("D1: a failure older than a quarter of an hour is no evidence", r["level"] != "bad", r)
    r = cb(reach={"word": "ok", "s": 20})
    ok("D1: \"ok\" from the console raises no alarm", r["level"] in ("info", "ok"), r)
    asks4 = [now - 700, now - 500, now - 300, now - 100]
    r = cb(reach={"word": "ok", "s": 20}, asks=asks4, seen=now - 30, via=CABLE)
    ok("D1: the PS5's own word that its last dial of the told address got through is evidence the road works - even "
       "when its latest request came in on another address (no \"has not come back\" warning then)",
       r["level"] == "ok" and r.get("detail_say") == "diag_back_det_ok"
       and r.get("detail_args", {}).get("pc") == "%s:8710" % ME and r.get("detail_args", {}).get("s") == "20", r)
    r = cb(reach={"word": "ok", "s": 200}, failed=now - 30)
    ok("D1: ...but a fetch it could not make from this PC after that dial is the newer evidence", r["level"] == "bad", r)
    r = cb(reach={"word": "failed", "s": 40}, fw=alw)
    ok("D1: Windows Firewall lets it in: the fix names what else stops it (a security program, client isolation)",
       r.get("fix_say") == "diag_fix_between", r)
    r = cb(reach={"word": "failed", "s": 40}, other_net=True)
    ok("D1: the console on another network: the fix is to join its network, with both addresses",
       r.get("fix_say") == "diag_fix_router" and r.get("fix_args", {}).get("con") == PS5A
       and r.get("fix_args", {}).get("pc") == ME, r)
    r = cb(reach={"word": "failed", "s": 40}, fw={})
    ok("D1: no firewall read (another system): the port to let in", r.get("fix_say") == "diag_fix_fw_port"
       and "8710" in r["fix"], r)
    asks = [now - 700, now - 500, now - 300, now - 100]
    r = cb(asks=asks)
    ok("D1: a PS5 that answered four asks over ten minutes and never came back: worth a look (an older console says "
       "nothing of its own tries)", r["level"] == "warn" and r.get("say") == "diag_back_quiet"
       and r.get("detail_args", {}).get("n") == "4", r)
    r = cb(asks=asks, plat="PS4", name="PS4 (%s)" % PS4C)
    ok("D1: ...never a PS4: it does not dial back, and its silence proves nothing", r["level"] == "info", r)
    r = cb(asks=asks[-2:])
    ok("D1: two answered asks are not enough (the PS5 dials back once its library memo runs out, a minute)",
       r["level"] == "info", r)
    r = cb(asks=[now - 2000, now - 1900, now - 1800, now - 100])
    ok("D1: asks answered before this PC was last told to it do not count", r["level"] == "info", r)
    r = cb(asks=asks, seen=now - 450, via=ME)
    ok("D1: a request from it after the first of those asks: no warning", r["level"] != "warn", r)
    r = cb(asks=asks, reg=dict(reg, at=now - 120))
    ok("D1: ...nor while this PC's announcements to it stopped landing a minute ago (the PC may have moved: its asks "
       "say nothing of the road back to an address it is no longer told)", r["level"] != "warn", r)
    r = cb(failed=now - 30)
    ok("D1: a fetch it could not make from this PC is still \"could not fetch a file\", with the fix by verdict",
       r["level"] == "bad" and "could not fetch a file from this PC" in r["text"]
       and r.get("fix_say") == "diag_fix_fw_add_private", r)
    sw = Swap()
    asked = []
    sw.put(S, "_fw_read", lambda fresh=False, max_age=60.0, port=None: (asked.append(port), parse(NORULE))[1])
    try:
        r = cb(failed=now - 30, fw=None, port=8799)
    finally:
        sw.back()
    ok("D1: with no firewall verdict at hand, the road back's is read for the companion's own port (8799), not 8710",
       asked == [8799] and r["level"] == "bad", (asked, r))
    lvl, txt, det, fx = S.connect_back_line("PS5 (%s)" % PS5A, reg, 0, now - 30, now, 8710, fw={})
    ok("D1: connect_back_line keeps its four-part answer", lvl == "bad" and "8710" in fx, (lvl, txt, det, fx))
    doc = {"pcs": [{"ip": ME, "port": 8799, "reach": "failed", "reach_s": 3},
                   {"ip": ME, "port": 8710, "reach": "failed", "reach_s": 12}, {"ip": CABLE, "port": 8710}]}
    ok("D1: the console's row for this PC - its told address and this PC's port - is the one read",
       S.pcs_reach_of(doc, ME, 8710) == {"word": "failed", "s": 12} and S.pcs_reach_of(doc, CABLE, 8710) is None
       and S.pcs_reach_of({"pcs": "x"}, ME, 8710) is None and S.pcs_reach_of(None, ME, 8710) is None, doc)


class Resp(object):
    def __init__(self, body):
        self.body = body

    def read(self, *a):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Answers(object):
    """urlopen's stand-in: url -> answers, one each time it is asked (the last one again after that). A dict is JSON,
    "timeout" and "refused" fail as those do. A URL it was not given fails the check."""

    def __init__(self, table):
        self.table, self.asked, self.unexpected = dict((k, list(v)) for k, v in table.items()), [], []
        self.lock = threading.Lock()

    def __call__(self, url, timeout=None, **k):
        url = url if isinstance(url, str) else url.full_url
        with self.lock:
            self.asked.append(url)
            q = self.table.get(url)
            if q is None:
                self.unexpected.append(url)
                raise urllib.error.URLError("not a stand-in's address")
            a = q.pop(0) if len(q) > 1 else q[0]
        if a == "timeout":
            raise urllib.error.URLError(socket.timeout("timed out"))
        if a == "refused":
            raise urllib.error.URLError(ConnectionRefusedError(10061, "No connection could be made"))
        return Resp(json.dumps(a).encode("utf-8"))


def t_report():
    """diag_report end to end: three consoles, a firewall read, every look a stand-in."""
    sw = Swap()
    these_addresses(sw)
    now = time.time()
    sw.put(S, "_fw_read", lambda fresh=False, max_age=60.0, port=None: parse(DUAL))
    sw.put(S.netlane, "open_url", lambda *a, **k: (_ for _ in ()).throw(S.netlane.NetError("dns", "stand-in")))
    sw.put(S.netlane, "net_report", lambda: {"trust": "stand-in", "winhttp": False, "curl": False})
    sw.put(S.payload_engine, "_net_get", lambda *a, **k: (_ for _ in ()).throw(S.netlane.NetError("dns", "stand-in")))
    sp = 8799
    ans = Answers({
        "http://%s:%d/api/health" % (PS5A, sp): ["timeout", {"version": S.VERSION, "fw": "13.60"}],
        "http://%s:%d/api/pcs" % (PS5A, sp): [{"pcs": [{"ip": ME, "port": 8710, "reach": "failed", "reach_s": 30}]}],
        "http://%s:%d/api/health" % (PS5B, sp): ["refused"],
        "http://%s:%d/api/health" % (PS4C, sp): ["timeout"],
        # one that answers at once: it is asked about its own downloads too - on its own port
        "http://%s:%d/api/health" % (PS5D, sp): [{"version": S.VERSION, "fw": "14.42"}],
        "http://%s:%d/api/pcs" % (PS5D, sp): [{"pcs": [{"ip": ME, "port": 8710, "reach": "ok", "reach_s": 9}]}],
        "http://%s:%d/api/payloads" % (PS5D, sp): [{"tls": "ok"}],
    })
    sw.put(urllib.request, "urlopen", ans)
    for d in (S._REGISTER_STATE, S._SEEN_FROM, S._SEEN_VIA, S._FETCH_FAILED_FROM, S._LIB_ASKED, S._FW_BLOCKED_SEEN):
        d.clear()
    for cid in ("ps5a", "ps5b", "ps4c", "ps5d"):
        S._REGISTER_STATE[cid] = {"ok": True, "n": 30, "told": ME, "at": now - 3, "since": now - 1200}
    srv = types.SimpleNamespace(cfg={"companion": {"port": 8710}, "console": {"shop_port": sp}},
                                fleet=types.SimpleNamespace(consoles=[
                                    {"id": "ps5a", "ip": PS5A, "platform": "ps5"},
                                    {"id": "ps5b", "ip": PS5B, "platform": "ps5"},
                                    {"id": "ps4c", "ip": PS4C, "platform": "ps4"},
                                    {"id": "ps5d", "ip": PS5D, "platform": "ps5"}]))
    try:
        t0 = time.time()
        doc = S.diag_report(srv, "127.0.0.1", fresh=True)
        took = time.time() - t0
        srv0 = types.SimpleNamespace(cfg=srv.cfg, fleet=types.SimpleNamespace(consoles=[]))
        doc0 = S.diag_report(srv0, "", fresh=True)
    finally:
        sw.back()
    by = dict((r["id"], r) for r in doc.get("lines") or [])
    a, ab = by.get("con-ps5a") or {}, by.get("back-ps5a") or {}
    ok("D11: a console that answers the second try, 1.5 s later, is reached - not \"cannot reach\"",
       a.get("level") == "ok" and ans.asked.count("http://%s:%d/api/health" % (PS5A, sp)) == 2, a)
    ok("D1: its own word that it cannot reach this PC makes the road back a bad line in the report",
       ab.get("level") == "bad" and ab.get("say") == "diag_back_bad", ab)
    ok("D1/A10: ...whose fix is the told Wi-Fi's (Public, allowed on Private): make it Private, by its name",
       ab.get("fix_say") == "diag_fix_fw_private" and ab.get("fix_args", {}).get("network") == "HomeWiFi", ab)
    b = by.get("con-ps5b") or {}
    ok("D11: a console that refuses says so in words - never a Python class name",
       b.get("level") == "bad" and b.get("detail_say") == "diag_detail_refused" and "Error" not in b.get("detail", "")
       and "refused" in b.get("detail", ""), b)
    c = by.get("con-ps4c") or {}
    ok("D9: a console that does not answer from another network: join its network - not \"check it is switched on\"",
       c.get("level") == "bad" and c.get("fix_say") == "diag_fix_router" and c.get("detail_say") == "diag_detail_silent"
       and "4 s" in c.get("detail", ""), c)
    ok("D11: every look at a console asks its own port (8799) - none asks 8710, none asks a console that did not answer "
       "about its downloads, and a link that needed a second try is asked nothing more",
       not [u for u in ans.asked if ":8710" in u]
       and [u for u in ans.asked if "/api/payloads" in u] == ["http://%s:%d/api/payloads" % (PS5D, sp)]
       and not ans.unexpected, (ans.asked, ans.unexpected))
    ok("D11: ...and what a console that answers at once says of its own downloads is read",
       (by.get("tls-ps5d") or {}).get("level") == "ok" and (by.get("back-ps5d") or {}).get("level") != "bad",
       (by.get("tls-ps5d"), by.get("back-ps5d")))
    ok("D1: a PS5 whose own last dial of the told address got through: the road back is ok, and says so",
       (by.get("back-ps5d") or {}).get("level") == "ok"
       and (by.get("back-ps5d") or {}).get("detail_say") == "diag_back_det_ok", by.get("back-ps5d"))
    fw = by.get("pc-firewall") or {}
    ok("A10: the firewall line is the told Wi-Fi's - one line, every console being told the same address",
       fw.get("level") == "warn" and fw.get("say") == "diag_fw_no_rule" and "Public network 'HomeWiFi'" in fw.get("detail", "")
       and not [k for k in by if k.startswith("pc-firewall-")], fw)
    ok("D11: the report waits once - the firewall read and the looks side by side - and is sorted worst first",
       took < 14 and [r["level"] for r in doc["lines"]] == sorted((r["level"] for r in doc["lines"]),
                                                                 key=lambda x: {"bad": 0, "warn": 1, "info": 2, "ok": 3}[x]),
       took)
    ok("D1: the worst line is no longer \"every link works\"", doc.get("worst") in ("back-ps5a", "con-ps5b", "con-ps4c"),
       doc.get("worst"))
    cn = dict((r["id"], r) for r in doc0.get("lines") or []).get("con-none") or {}
    ok("D9: no console found: what to do when it is on another Wi-Fi or router is said too",
       cn.get("fix_say") == "diag_fix_con_none" and "another Wi-Fi or router" in cn.get("fix", ""), cn)
    # a console that answers from another network, and its fix lines name both networks
    f = {"cid": "x", "ip": PS4C, "plat": "PS4", "name": "PS4 (%s)" % PS4C, "health": {"version": S.VERSION}}
    rows = S.diag_console_lines(f, {}, 0, 0, now, 8710, fw={}, other_net=True, pc=ME)
    ok("D9: a console that answers from another network gets a line that says it may not reach this PC back",
       [r.get("say") for r in rows if r["id"] == "net-x"] == ["diag_other_net"], rows)
    for e, want in ((urllib.error.URLError(socket.timeout("timed out")), "diag_detail_silent"),
                    (urllib.error.URLError(ConnectionRefusedError(111, "x")), "diag_detail_refused"),
                    (TimeoutError("timed out"), "diag_detail_silent"), (ValueError("x"), "diag_detail_failed")):
        ok("D11: %s is said as %s" % (e.__class__.__name__, want), S._diag_why(e).get("say") == want, S._diag_why(e))


def t_report_moved():
    """diag_report for a console that was switched off while this PC moved (cable to Wi-Fi): a console that is off is
    never announced to, so its record still names the address this PC had. The address the report goes by is the one
    the next announcement names, as the pc-addresses line has it (consoles_told_said)."""
    sw = Swap()
    these_addresses(sw)                              # (this PC is ME and CABLE now; GONE was its address before)
    gone = "10.250.0.55"
    now = time.time()
    sw.put(S, "_fw_read", lambda fresh=False, max_age=60.0, port=None: parse(DUAL))
    sw.put(S.netlane, "open_url", lambda *a, **k: (_ for _ in ()).throw(S.netlane.NetError("dns", "stand-in")))
    sw.put(S.netlane, "net_report", lambda: {"trust": "stand-in", "winhttp": False, "curl": False})
    sw.put(S.payload_engine, "_net_get", lambda *a, **k: (_ for _ in ()).throw(S.netlane.NetError("dns", "stand-in")))
    sp = 8799
    ans = Answers({"http://%s:%d/api/health" % (PS4C, sp): ["timeout"]})
    sw.put(urllib.request, "urlopen", ans)
    for d in (S._REGISTER_STATE, S._SEEN_FROM, S._SEEN_VIA, S._FETCH_FAILED_FROM, S._LIB_ASKED, S._FW_BLOCKED_SEEN):
        d.clear()
    S._REGISTER_STATE["ps4c"] = {"ok": True, "n": 30, "told": gone, "at": now - 900, "since": now - 3600}
    srv = types.SimpleNamespace(cfg={"companion": {"port": 8710}, "console": {"shop_port": sp}},
                                fleet=types.SimpleNamespace(consoles=[{"id": "ps4c", "ip": PS4C, "platform": "ps4"}]))
    try:
        doc = S.diag_report(srv, "", fresh=True)
    finally:
        sw.back()
        S._REGISTER_STATE.clear()
    by = dict((r["id"], r) for r in doc.get("lines") or [])
    c = by.get("con-ps4c") or {}
    ok("D7: a console that was off through a move is told, in its fix, this PC's address now - never the one it lost",
       c.get("fix_say") == "diag_fix_router" and (c.get("fix_args") or {}).get("pc") == ME
       and gone not in json.dumps(c) and not ans.unexpected, (c, ans.unexpected))
    fw = by.get("pc-firewall") or {}
    ok("D7/A10: ...and the firewall line is judged on that address's network (the Public Wi-Fi) - not on the first "
       "network Windows lists, which a gone address falls back to",
       fw.get("level") == "warn" and "Public network 'HomeWiFi'" in fw.get("detail", ""), fw)


# =====================================================================================================================
# 2b. THE READ ITSELF, CHECK NOW, AND THE WATCH (D2, D3, D6)
# =====================================================================================================================
class _CP(object):
    def __init__(self, out):
        self.stdout, self.returncode = out.encode("utf-8"), 0


class PowerShell(object):
    """subprocess.run's stand-in for the one firewall read: hands out the canned reads in turn (the last one again
    after that), counts the runs and the port each run was asked about. A read written "cut:<text>" runs out of time
    after writing <text>, as a slow PC's does."""

    def __init__(self, *reads):
        self.reads, self.runs, self.ports = list(reads), 0, []

    def __call__(self, args, **k):
        self.runs += 1
        m = re.search(r"\$x -eq '(\d+)'", str(args[-1]))
        self.ports.append(int(m.group(1)) if m else None)
        text = self.reads.pop(0) if len(self.reads) > 1 else self.reads[0]
        if text.startswith("cut:"):
            e = subprocess.TimeoutExpired(args, 8)
            e.stdout = text[4:].encode("utf-8")
            raise e
        return _CP(text)


def fw_reset():
    S._FW_MEMO.update(at=0.0, raw=None)
    S._FW_BLOCKED_SEEN.clear()
    S._FW_WATCH.update(doc=None, at=0.0, addrs=[], port=None, sig=None, read_at=0.0, raw_at=0.0, said=None)


def t_fwread():
    """_fw_read as the companion runs it, PowerShell a stand-in. Off Windows there is no read at all."""
    if sys.platform != "win32":
        print("  (not Windows: the firewall read is not run here)")
        return
    sw = Swap()
    fw_reset()
    ps = PowerShell(NORULE, ALLOWED)
    sw.put(subprocess, "run", ps)
    try:
        a = S._fw_read(port=8710)
        b = S._fw_read(port=8710)
        ok("D2: two looks within a minute share one read", ps.runs == 1 and a is b, ps.runs)
        S._FW_MEMO["at"] -= 61
        c = S._fw_read(port=8710)
        ok("D2: ...a look more than a minute later reads again",
           ps.runs == 2 and S.fw_verdict(c, ME).get("verdict") == "allowed", ps.runs)
        d = S._fw_read(fresh=True, port=8710)
        ok("D3: a fresh read (Check now) never answers from the memo, however young", ps.runs == 3 and d is not c,
           ps.runs)
        S._fw_read(port=8799)
        ok("D2: every read asks about the companion's own port, and another port's is not that one's memo",
           ps.ports == [8710, 8710, 8710, 8799], ps.ports)
        # what the header says follows any read of the watch's own port
        fw_reset()
        S._FW_WATCH.update(addrs=[ME], port=8710)
        words = []
        for text, port in ((NORULE, 8710), (ALLOWED, 8710), (NORULE, 8799)):
            ps.reads = [text]
            S._fw_read(fresh=True, port=port)
            words.append(((S._FW_WATCH.get("doc") or {}).get(ME) or {}).get("verdict"))
        ok("D6: a read of the watch's own port - Check now's - changes the header's word at once (no rule, then "
           "fixed: allowed), and a read for another port leaves it", words == ["no-rule", "allowed", "allowed"], words)
        fw_reset()
        ps.reads = ["cut:" + CUT_BEFORE]
        raw = S._fw_read(fresh=True, port=8710)
        v = S.fw_verdict(raw, ME)
        now = time.time()
        word = S.fw_health_word({ME: v}, [({"ok": True, "told": ME, "at": now - 3}, PS5A)], {}, {}, now)
        ok("D2/D6: a read that ran out of time before this program's rules keeps what it read, says unknown, and "
           "gives the header no warning", raw.get("error") == "timeout" and raw.get("nets")
           and v.get("verdict") == "unknown" and word is None, (raw.get("error"), v.get("verdict"), word))
    finally:
        sw.back()
        fw_reset()


def t_report_fresh():
    """Check now end to end, again and again: every press reads the firewall again, and the rule to delete is named
    only when a NEWER read still finds it blocked. PowerShell a stand-in, no console."""
    if sys.platform != "win32":
        print("  (not Windows: the firewall read is not run here)")
        return
    sw = Swap()
    these_addresses(sw)
    sw.put(S.netlane, "open_url", lambda *a, **k: (_ for _ in ()).throw(S.netlane.NetError("dns", "stand-in")))
    sw.put(S.netlane, "net_report", lambda: {"trust": "stand-in", "winhttp": False, "curl": False})
    sw.put(S.payload_engine, "_net_get", lambda *a, **k: (_ for _ in ()).throw(S.netlane.NetError("dns", "stand-in")))
    ps = PowerShell(BLOCK)
    sw.put(subprocess, "run", ps)
    fw_reset()
    srv = types.SimpleNamespace(cfg={"companion": {"port": 8710}, "console": {}},
                                fleet=types.SimpleNamespace(consoles=[]))

    def line(doc):
        return dict((r["id"], r) for r in doc.get("lines") or []).get("pc-firewall") or {}
    try:
        f1 = line(S.diag_report(srv, "", fresh=True))
        # half a minute on (every time it holds is moved back): a report that may answer from the last read
        S._FW_MEMO["at"] -= 35
        S._FW_MEMO["raw"]["at"] -= 35
        for a in list(S._FW_BLOCKED_SEEN):
            S._FW_BLOCKED_SEEN[a] -= 35
        S._DIAG_MEMO.update(at=0.0, doc=None)
        f2 = line(S.diag_report(srv, "", fresh=False))
        runs2 = ps.runs
        f3 = line(S.diag_report(srv, "", fresh=True))
        runs3 = ps.runs
        ps.reads = [ALLOWED]
        f4 = line(S.diag_report(srv, "", fresh=True))
        left = dict(S._FW_BLOCKED_SEEN)
    finally:
        sw.back()
        fw_reset()
    ok("D3: Check now finds it blocked: tick first", f1.get("level") == "bad" and f1.get("fix_say") == "diag_fix_fw_tick",
       f1)
    ok("D3: ...a report half a minute later that answers from that same read still says tick - the same read looked at "
       "again is no later check", f2.get("fix_say") == "diag_fix_fw_tick" and runs2 == 1, (f2.get("fix_say"), runs2))
    ok("D3: ...Check now again reads again, and a newer read that still finds it blocked names the rule to delete",
       runs3 == 2 and f3.get("fix_say") == "diag_fix_fw_block", (runs3, f3.get("fix_say")))
    ok("D2/D3: ...and Check now right after the fix reads again and sees it: consoles let in, nothing left to delete",
       ps.runs == 3 and f4.get("level") == "ok" and f4.get("say") == "diag_fw_allowed" and not left, (ps.runs, f4, left))


def t_watch():
    """The firewall watch, one beat at a time (fw_watch_step), its read a stand-in."""
    fw_reset()
    st = {"n": 0, "text": NORULE}

    def read(fresh=False, port=None, max_age=60.0):
        st["n"] += 1
        r = parse(st["text"])
        r["port"] = port
        return r
    t0 = 100000.0
    try:
        did, said = S.fw_watch_step([ME], 8710, t0, read)
        doc = S._FW_WATCH.get("doc") or {}
        ok("D6: the watch reads at start and keeps the verdict of every address it watches, with one pms.log line",
           did and st["n"] == 1 and (doc.get(ME) or {}).get("verdict") == "no-rule" and said.startswith("[firewall] ")
           and ME in said, (did, st, doc, said))
        did, said = S.fw_watch_step([ME], 8710, t0 + 10, read)
        ok("D6: ...ten seconds on, nothing changed: no read, no line", not did and st["n"] == 1 and said == "",
           (did, st, said))
        did, said = S.fw_watch_step([CABLE, ME], 8710, t0 + 20, read)
        doc = S._FW_WATCH.get("doc") or {}
        ok("D6: a console told another address (or this PC moved): it reads again at once, for every address",
           did and st["n"] == 2 and sorted(doc) == sorted([CABLE, ME]), (did, st, sorted(doc)))
        did, said = S.fw_watch_step([CABLE, ME], 8710, t0 + 20 + 299, read)
        ok("D6: ...and not again for five minutes", not did and st["n"] == 2, st)
        st["text"] = ALLOWED
        did, said = S.fw_watch_step([CABLE, ME], 8710, t0 + 20 + 301, read)
        doc = S._FW_WATCH.get("doc") or {}
        ok("D6: five minutes after its own last read it reads again, and a change is one new line",
           did and st["n"] == 3 and (doc.get(ME) or {}).get("verdict") == "allowed" and "allowed" in said,
           (did, st, said))
        now = time.time()
        reg = {"ok": True, "told": ME, "at": now - 5}
        fw_reset()
        st["text"] = NORULE
        S.fw_watch_step([ME], 8710, now, read)
        w1 = S.fw_health_word(S._FW_WATCH.get("doc"), [(reg, PS5A)], {}, {}, now)
        st["text"] = ALLOWED
        S.fw_watch_step([ME], 8710, now + 301, read)
        w2 = S.fw_health_word(S._FW_WATCH.get("doc"), [(reg, PS5A)], {}, {}, now)
        ok("D6: /api/health's word is the watch's: there while no rule lets consoles in, gone once a read finds one",
           (w1 or {}).get("verdict") == "no-rule" and w2 is None, (w1, w2))
        told = S.fw_watch_told([{"told": ME}, {"told": CABLE}, {"told": ""}, "x", None], "10.250.0.99")
        ok("D6: it watches every address a console is told, and this PC's own", told == sorted([ME, CABLE, "10.250.0.99"])
           and S.fw_watch_told([], "") == [], told)
    finally:
        fw_reset()


# =====================================================================================================================
# 3. A ROW THAT COULD NOT REACH THIS PC (D5, C10)
# =====================================================================================================================
def t_rows():
    sw = Swap()
    these_addresses(sw)
    fw_raw = {"r": parse(PORT)}
    fw_asked = []

    def fw_read(fresh=False, max_age=60.0, port=None):
        fw_asked.append((port, max_age))
        return fw_raw["r"]
    sw.put(S, "_fw_read", fw_read)
    S._SEEN_FROM.clear()
    S._FETCH_FAILED_FROM.clear()
    try:
        br = types.SimpleNamespace(ip=PS5A, kind_label=lambda: "PS5")
        since = time.time()
        said = S.road_closed_said(br, "http://%s:8710/library/game.pkg" % ME, since)
        ok("D5: nothing came from the console since the hand-over and the file is this PC's: the closed road, with "
           "the check to open (Windows Firewall lets it in here)",
           (said or {}).get("say") == "q_err_fetch_road" and PS5A in S._FETCH_FAILED_FROM, said)
        S.road_closed_said(br, "http://%s:8799/library/game.pkg" % ME, since)
        ok("C10: the row's firewall verdict is read for the port in the file's URL - the companion's own, 8799 here, not "
           "8710 - from the read the watch keeps (no PowerShell on the queue's worker)",
           [p for p, _a in fw_asked] == [8710, 8799] and all(a > S._FW_WATCH_EVERY for _p, a in fw_asked), fw_asked)
        fw_raw["r"] = parse(NORULE)
        said = S.road_closed_said(br, "http://%s:8710/library/game.pkg" % ME, since)
        ok("C10: ...Windows Firewall's words when it is what stops it on this network, the type as its key",
           (said or {}).get("say") == "q_err_fetch_fw" and said["args"].get("profile_key") == "diag_net_public"
           and "Public" in said["msg"], said)
        fw_raw["r"] = parse(OTHER)
        said = S.road_closed_said(br, "http://%s:8710/library/game.pkg" % ME, since)
        ok("C10: ...never Windows Firewall's words while another firewall program decides",
           (said or {}).get("say") == "q_err_fetch_road", said)
        fw_raw["r"] = parse(OTHER_ON)
        said = S.road_closed_said(br, "http://%s:8710/library/game.pkg" % ME, since)
        ok("C10: ...nor while another firewall program is registered beside a Windows Firewall that reads on - the "
           "words that send to the check, not a guess at which of the two it is",
           (said or {}).get("say") == "q_err_fetch_road", said)
        S._FETCH_FAILED_FROM.clear()
        S._SEEN_FROM[PS5A] = since + 1
        ok("D5: a request from the console in between: it reached this PC - no closed road, nothing written down",
           S.road_closed_said(br, "http://%s:8710/library/game.pkg" % ME, since) is None and not S._FETCH_FAILED_FROM)
        S._SEEN_FROM.clear()
        ok("C10: a file on another PC never blames this PC's firewall",
           S.road_closed_said(br, "http://10.250.0.70:8710/library/game.pkg", since) is None and not S._FETCH_FAILED_FROM)
        ok("C10: a loopback URL is the console itself, never this PC",
           S.road_closed_said(br, "http://127.0.0.1:9/library/x", since) is None)
        # the PS5's install lane: its verdict, the evidence, the words
        fw_raw["r"] = parse(PORT)
        S.time_was = S.time
        S.time = types.SimpleNamespace(time=time.time, sleep=lambda s: None, monotonic=time.monotonic,
                                       strftime=time.strftime, localtime=time.localtime)

        def spawn(rc, seen=False, ps4=False, msg=None):
            b = S.Ps5Bridge({"id": "ps5a", "ip": PS5A, "platform": "ps4" if ps4 else "ps5"},
                            {"companion": {"port": 8710}, "console": {}})

            def shop(path, timeout=0, data=None):
                if path.startswith("/api/engine/spawn-status"):
                    return {"busy": False}
                if path.startswith("/api/engine/install-spawn"):
                    return {"ok": True}
                if path.startswith("/api/engine/spawn-result"):
                    if seen:
                        S._SEEN_FROM[PS5A] = time.time()
                    r = {"ok": False, "rc": rc}
                    if msg:
                        r["msg"] = msg
                    return r
                raise AssertionError("the stand-in console was asked %s" % path)
            b._shop, b._pkg_query, b.spawn_cleanup = shop, (lambda pkg: ""), (lambda: None)
            b.kind_label, b.is_ps4 = (lambda: "PS4" if ps4 else "PS5"), (lambda: ps4)
            S._SEEN_FROM.clear()
            S._FETCH_FAILED_FROM.clear()
            return b.install_spawn("http://%s:8710/library/game.pkg" % ME, "Game")[1]
        r = spawn("0x80B22404")
        ok("D5: the PS5's installer could not fetch the file and nothing came: the row says the PS5 could not reach "
           "this PC, with its key, and the check learns it",
           r.get("road_closed") is True and (r.get("said") or {}).get("say") == "q_err_fetch_road"
           and r.get("error") == r["said"]["msg"] and PS5A in S._FETCH_FAILED_FROM, r)
        ok("D5: ...and how long after the hand-over its verdict came goes with it to pms.log (what widens the list of "
           "codes decided before any fetch)", isinstance(r.get("after_s"), int) and r["after_s"] >= 0, r)
        r = spawn("0x80A40102")
        ok("D5: the console's own app database (0x80A4xxxx) is never a closed road - its own sentence",
           not r.get("road_closed") and r.get("error") == S.install_error_text(0x80A40102)
           and PS5A not in S._FETCH_FAILED_FROM, r)
        r = spawn("0x80B22404", seen=True)
        ok("D5: ...a 404 from a console that did reach this PC keeps its own sentence (the file is not shared any more)",
           not r.get("road_closed") and r.get("error") == S.install_error_text(0x80B22404)
           and PS5A not in S._FETCH_FAILED_FROM, r)
        r = spawn("0x80B21104")
        ok("D5: a code decided before any fetch (no room) is never a closed road",
           not r.get("road_closed") and r.get("error") == S.install_error_text(0x80B21104), r)
        r = spawn("0x80B2ABCD")
        ok("D5: another installer code with nothing coming back is the closed road (a dropped connection gives any)",
           r.get("road_closed") is True, r)
        r = spawn("0x80990004", ps4=True, msg="The Store has a newer version of this title")
        ok("D5: a PS4's own words win, and a PS4 is never read for a closed road",
           not r.get("road_closed") and r.get("error") == "The Store has a newer version of this title", r)
        S.time = S.time_was
        # the mount lane: a pull the console could not even start
        d = tempfile.mkdtemp(prefix="img-", dir=_WORK)
        img = os.path.join(d, "Game-PPSA01234.ffpfsc")
        with open(img, "wb") as fh:
            fh.write(b"PFSC" + bytes(bytearray((i * 37 + 11) & 0xFF for i in range((1 << 20) - 4))))

        def pull(job, url):
            calls = []

            class Rec(object):
                name, ip = "PS5", PS5A

                def kind_label(self):
                    return "PS5"

                def __getattr__(self, attr):
                    if attr.startswith("__"):
                        raise AttributeError(attr)
                    answers = {"ensure_register_path": "already", "fs_mkdir": True, "fetch_to": (True, {"job_id": 7}),
                               "engine_job": job}

                    def call(*a, **k):
                        calls.append(attr)
                        v = answers.get(attr)
                        return v(*a, **k) if callable(v) else v
                    return call
            q = S.Queue.__new__(S.Queue)
            q.lock = threading.Lock()
            q.cfg = {"companion": {"port": 8710}}
            b = Rec()
            q.fleet = types.SimpleNamespace(bridge=lambda cid: b)
            t = {"id": "m", "console": "ps5", "local_path": img, "dest": "/mnt/ext1/homebrew", "lane": "mount",
                 "cancel": False, "state": "transferring", "title_id": "PPSA01234", "url": url}
            S._SEEN_FROM.clear()
            S._FETCH_FAILED_FROM.clear()
            q._run_mount(t)
            return t
        said_console = ("The download did not finish (this console could not reach %s - check that it is switched on, "
                        "then try again)." % ME)
        t = pull(lambda: {"job_id": 7, "state": "error", "done": 0, "msg": said_console},
                 "http://%s:8710/library/x.ffpfsc" % ME)
        ok("C10: a backup the PS5 could not pull from this PC: the row says it could not reach this PC and where to look "
           "- not \"check that it is switched on\" about the PC the person sits at",
           t.get("state") == "error" and t.get("fail_reason") == "road_closed" and "switched on" not in t.get("msg", "")
           and (t.get("err_said") or {}).get("say") == "q_err_fetch_road" and t["msg"] == t["err_said"]["msg"], t)
        t = pull(lambda: {"job_id": 7, "state": "error", "done": 0, "msg": "The drive is full on the console."},
                 "http://10.250.0.70:8710/library/x.ffpfsc")
        ok("C10: ...a pull from another PC keeps the console's own words",
           t.get("fail_reason") == "transfer_stalled" and t.get("msg") == "The drive is full on the console.", t)
    finally:
        if hasattr(S, "time_was"):
            S.time = S.time_was
        sw.back()


# =====================================================================================================================
# 4. THE WARNING BEFORE AN INSTALL FAILS (D6), AND THE ROUTES (D6, D9, the evidence)
# =====================================================================================================================
def t_health_word():
    now = 5000.0
    doc = {ME: S.fw_verdict(parse(NORULE), ME), CABLE: S.fw_verdict(parse(DUAL), CABLE)}
    reg = {"ok": True, "told": ME, "at": now - 5}
    w = S.fw_health_word(doc, [(reg, PS5A)], {}, {}, now)
    ok("D6: a console answers this PC through its Wi-Fi address, and Windows Firewall has no rule there: health says so",
       (w or {}).get("verdict") == "no-rule" and w.get("profile_key") == "diag_net_public" and w.get("ip") == ME, w)
    ok("D6: ...never for a laptop on a cafe's Wi-Fi with no console answering it there",
       S.fw_health_word(doc, [(dict(reg, at=now - 300), PS5A)], {}, {}, now) is None
       and S.fw_health_word(doc, [(dict(reg, ok=False), PS5A)], {}, {}, now) is None)
    ok("D6: ...nor while that console has come to this PC on that address in the last five minutes",
       S.fw_health_word(doc, [(reg, PS5A)], {PS5A: now - 60}, {PS5A: ME}, now) is None)
    ok("D6: ...but a request that came in on the cable says nothing about the Wi-Fi",
       S.fw_health_word(doc, [(reg, PS5A)], {PS5A: now - 60}, {PS5A: CABLE}, now) is not None)
    ok("D6: ...and nothing when the firewall lets it in, is off, or another program decides",
       S.fw_health_word({ME: S.fw_verdict(parse(PORT), ME)}, [(reg, PS5A)], {}, {}, now) is None
       and S.fw_health_word({ME: S.fw_verdict(parse(OFF), ME)}, [(reg, PS5A)], {}, {}, now) is None
       and S.fw_health_word({ME: S.fw_verdict(parse(OTHER), ME)}, [(reg, PS5A)], {}, {}, now) is None)
    ok("D6: ...nor with another firewall program registered beside a Windows Firewall that reads on (no strong evidence)",
       S.fw_health_word({ME: S.fw_verdict(parse(OTHER_ON), ME)}, [(reg, PS5A)], {}, {}, now) is None)
    # what a console's library ask leaves behind
    b = S.Ps5Bridge({"id": "ps5a", "ip": PS5A, "platform": "ps5"}, {"companion": {"port": 8710}, "console": {}})
    b._shop = lambda path, timeout=8: {"games": []}
    S._LIB_ASKED.clear()
    b.console_usb_packages()
    ok("D1: an answered ask of a console's library is written down, with when", len(S._LIB_ASKED.get(PS5A) or []) == 1,
       S._LIB_ASKED)


def t_routes():
    """The companion's real handler, on 127.0.0.1: health's "fw", discover's "bases", and the evidence every request leaves."""
    with io.open(os.environ["PMS_CONFIG"], "w", encoding="utf-8") as f:
        json.dump({"ps5_ip": PS5A, "device": {"id": "wifi-diag-test", "name": "wifi-diag-test"}}, f)
    cfg = S.load_config()

    class Fleet(object):
        def __init__(self):
            self.consoles = S.consoles_from_cfg(cfg)
            self.bridges = {}
            for c in self.consoles:
                b = S.Ps5Bridge(c, cfg)
                b.up = lambda *a, **k: False
                b._shop = lambda path, timeout=8: {}
                self.bridges[c["id"]] = b

        def bridge(self, cid):
            return self.bridges.get(cid) or (next(iter(self.bridges.values())) if len(self.bridges) == 1 else None)

        def ids(self):
            return [c["id"] for c in self.consoles]

        def status(self):
            return [dict(c, online=False) for c in self.consoles]

    sw = Swap()
    sw.put(S, "discover_ps5", lambda cfg, *a, **k: [])
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg = cfg
    srv.fleet = Fleet()
    srv.library = types.SimpleNamespace(cfg=cfg, games=[], file_registry={}, file_sizes={}, gen=0, last_scan_ms=0)
    srv.queue = S.Queue(srv.fleet, {}, cfg)
    srv.peers = types.SimpleNamespace(scanning=False, scan_async=lambda: None, known=lambda: [])
    srv.transfers = {}
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % srv.server_address[1]
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def get(path, method="GET"):
        try:
            with op.open(urllib.request.Request(base + path, method=method), timeout=30) as r:
                body = r.read()
                return r.status, (json.loads(body.decode("utf-8")) if body and method == "GET" else {})
        except urllib.error.HTTPError as e:
            return e.code, {}
    try:
        cid = srv.fleet.consoles[0]["id"]
        S._REGISTER_STATE.clear()
        S._REGISTER_STATE[cid] = {"ok": True, "told": ME, "at": time.time(), "n": 3, "since": time.time() - 60}
        S._FW_WATCH["doc"] = {ME: S.fw_verdict(parse(NORULE), ME)}
        S._SEEN_FROM.clear()
        S._SEEN_VIA.clear()
        code, h = get("/api/health")
        ok("D6: /api/health carries the firewall watch's word", code == 200 and (h.get("fw") or {}).get("verdict") == "no-rule"
           and h["fw"].get("profile_key") == "diag_net_public", (code, h.get("fw")))
        ok("D1: a request leaves when it came and the address of this PC it came in on",
           S._SEEN_VIA.get("127.0.0.1") == "127.0.0.1" and S._SEEN_FROM.get("127.0.0.1"), (S._SEEN_FROM, S._SEEN_VIA))
        S._FW_WATCH["doc"] = None
        code, h = get("/api/health")
        ok("D6: ...and null without one", code == 200 and "fw" in h and h["fw"] is None, h.get("fw"))
        S._SEEN_FROM.clear()
        code, _h = get("/library/not-here.pkg", method="HEAD")
        ok("D5: a HEAD - what a console's installer may send before its GET - is evidence of the road too",
           S._SEEN_FROM.get("127.0.0.1"), (code, S._SEEN_FROM))
        S._SEEN_FROM.clear()
        S._SEEN_VIA.clear()
        rq = urllib.request.Request(base + "/api/not-a-route", data=b"", method="POST",
                                    headers={"Origin": "https://example.invalid", "Content-Length": "0"})
        try:
            with op.open(rq, timeout=30) as r:
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        ok("D1: a POST is evidence of the road too - even one refused as cross-site, which changes nothing",
           code == 403 and S._SEEN_FROM.get("127.0.0.1") and S._SEEN_VIA.get("127.0.0.1") == "127.0.0.1",
           (code, S._SEEN_FROM, S._SEEN_VIA))
        S._SWEEP_STATE["bases"] = ["10.250.0", "10.250.5"]
        code, d = get("/api/discover")
        ok("D9: Find a console says which networks it looked through", code == 200 and d.get("bases") == ["10.250.0.x",
                                                                                                      "10.250.5.x"], d)
    finally:
        srv.shutdown()
        sw.back()
        S._FW_WATCH["doc"] = None


# =====================================================================================================================
# 5. THE PAGE, IN NODE
# =====================================================================================================================
def page_case(page, body, fns, vars_=(), pre=""):
    parts, missing = [], []
    for v in vars_:
        s = page.var(v)
        (parts if s else missing).append(s or v)
    for f in fns:
        s = page.fn(f)
        (parts if s else missing).append(s or f)
    if missing:
        return {"__error": "the page has no %s" % ", ".join(missing)}
    js = (L.harness(page) + "\n" + pre + "\n" + "\n".join(parts) + "\n(async function(){\n" + body +
          "\n})().then(function(){ console.log(JSON.stringify(OUT)); },"
          "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n")
    return L.run_js(js)


DIAG_JS = r"""
EN=JSON.parse(JSON.stringify(EN)); I18N.en=EN;
/* a translation of a few keys, so a key that is read cannot pass for the English by accident */
EN.diag_back_bad="XX {console} XX"; EN.diag_net_public="Oeffentlich"; EN.diag_fix_fw_tick="TICK {profile}"; EN.q_err_fetch_road="ROAD {console}";
OUT.line=diagLine({id:"back-x",level:"bad",text:"The PS5 cannot reach this PC",say:"diag_back_bad",args:{console:"PS5 (10.250.0.80)"},
  fix:"tick Public beside it",fix_say:"diag_fix_fw_tick",fix_args:{profile:"Public",profile_key:"diag_net_public"},
  detail:"tries",detail_say:"diag_back_det_reach",detail_args:{pc:"10.250.0.87:8710"}});
OUT.old=diagLine({id:"x",level:"warn",text:"Plain English",fix:"Do this",detail:"a detail"});
OUT.unknown=diagLine({id:"x",level:"ok",text:"English kept",say:"not_a_key_of_ours",args:{}});
var M="The PS5 could not reach this PC for the file.";
OUT.err=[phbErrSaid({msg:M,err_said:{say:"q_err_fetch_road",args:{console:"PS5"},msg:M}}),
         phbErrSaid({msg:"Queued (retry)",err_said:{say:"q_err_fetch_road",args:{console:"PS5"},msg:M}}), phbErrSaid({msg:"x"})];
OUT.ip=[ipMayDiffer("10.250.1.5","10.250.0.80"),ipMayDiffer("10.250.0.5","10.250.0.80"),ipMayDiffer("127.0.0.1","10.250.0.80"),
        ipMayDiffer("10.250.1.5",""),ipMayDiffer("pc.local","10.250.0.80")];
"""

DEVICES_PRE = r"""
var RO=true; function setReadOnly(){ return RO; } function setPathTxt(){} function setPaintSummaries(){} function setPaintLibrary(){}
"""
DEVICES_JS = r"""
DOM["#devSelf"]=new FakeEl("div",""); DOM["#devPeers"]=new FakeEl("div",""); DOM["#phoneRow"]=new FakeEl("div",""); DOM["#setSources"]=new FakeEl("div","");
var D={this_pc:{name:"This PS5",counts:{total:3}},peers:[
  {name:"LAPTOP",lan_ip:"10.250.0.87",online:true,count:5},
  {name:"CASITA",lan_ip:"10.250.0.79",online:true,count:7,reach:"failed"},
  {name:"DESK",lan_ip:"10.250.0.70",online:true,count:2}]};
state.pcUnreachable="http://10.250.0.87:8710";
RO=true; renderDevices(D); OUT.ro=DOM["#devPeers"].innerHTML;
RO=false; renderDevices(D); OUT.pc=DOM["#devPeers"].innerHTML;
API=PC;
NET=function(u){ if(u.indexOf("/api/sources")>=0) return {sources:[{name:"this PS5",ok:true,latency_ms:0,kind:"local"},
  {name:"LAPTOP",ok:true,kind:"peer"},{name:"CASITA",ok:true,kind:"peer"},{name:"DESK",ok:true,kind:"peer"}]}; return D; };
RO=true; state.network=D; setLoadNetwork(false); await settle(); OUT.src_ro=DOM["#setSources"].innerHTML;
RO=false; state.network=D; setLoadNetwork(false); await settle(); OUT.src_pc=DOM["#setSources"].innerHTML;
"""

FOUND_PRE = r"""
var document={querySelectorAll:function(){ return []; }, createTextNode:function(s){ var e=new FakeEl("span",""); e.textContent=String(s); return e; }};
function setReadOnly(){ return false; }
var SET={found:null};
"""
FOUND_JS = r"""
DOM["#discoverResults"]=new FakeEl("div",""); DOM["#conBlocks"]=new FakeEl("div","");
function said(){ return DOM["#discoverResults"].children.map(function(c){ return c.textContent; }).join("|"); }
SET.found=[]; SET.foundBases=["10.250.0.x","10.250.5.x"]; setPaintFound(); OUT.where=said();
SET.found=[]; SET.foundBases=[]; setPaintFound(); OUT.none=said();
SET.found=[]; delete SET.foundBases; setPaintFound(); OUT.old=said();
"""

FW_PRE = r"""
function setShown(){ return false; } function fillLibPath(){} function paintServices(){} function herePlatform(){ return "ps5"; }
function setSlots(){ return []; } function setCfgGet(k,d){ return d; } function langInfo(){ return null; } var pmsLang="en";
function setReadOnly(){ return false; } function hubLayoutGet(){ return []; } function hubStartPref(){ return false; }
var SET={diag:null};
"""
FW_JS = r"""
DOM["#connText"]=new FakeEl("span",""); DOM["#sumTrouble"]=new FakeEl("span","");
PROFILE.onConsole=false;
var F={verdict:"no-rule",profile:"Public",profile_key:"diag_net_public",ip:"10.250.0.87"};
TOASTS=[]; fwWarnPaint({fw:F}); fwWarnPaint({fw:F});
OUT.tip=[DOM["#connText"].getAttribute("data-tip"), DOM["#connText"].className, TOASTS.slice()];
fwWarnPaint({}); OUT.gone=[DOM["#connText"].getAttribute("data-tip"), DOM["#connText"].className];
FW_TOLD=false; TOASTS=[]; PROFILE.onConsole=true; fwWarnPaint({fw:F}); OUT.console=[DOM["#connText"].getAttribute("data-tip"), TOASTS.length];
PROFILE.onConsole=false; FW_TOLD=false; TOASTS=[];
state.consoles=[{id:"ps5",ip:"10.250.0.80",platform:"ps5",name:"PS5",online:true}]; state.consoleById={ps5:state.consoles[0]}; state.console="ps5";
connPaint({ps5_ip:"10.250.0.80",connected:true,engine_ready:true,fw:F,console_list:[{id:"ps5",online:true,engine_ready:true}]});
OUT.conn=[DOM["#connText"].getAttribute("data-tip"), TOASTS.length];
state.health={fw:F}; setPaintSummaries(); OUT.sum_fw=DOM["#sumTrouble"].innerHTML;
state.health={}; setPaintSummaries(); OUT.sum_idle=DOM["#sumTrouble"].innerHTML;
PROFILE.onConsole=true; state.health={fw:F}; setPaintSummaries(); OUT.sum_con=DOM["#sumTrouble"].innerHTML; PROFILE.onConsole=false;
"""

TV_PRE = r"""
function ico(){ return ""; } function hubFleet(){ return []; }
"""
# a look that does not answer costs what it costs on a television: its whole timeout
TV_TIMED_JS = r"""
PROFILE.servedIp="10.250.0.80"; PHB.tls="ok";
var ANS={}, CALLS=[];
FJT=function(u,ms){ CALLS.push(u); var q=ANS[u]; var a=(q&&q.length)?q.shift():"fail";
  if(a==="fail") return new Promise(function(res,rej){ setTimeout(function(){ rej(new Error("timeout")); }, ms||4000); });
  return Promise.resolve(a); };
ANS["http://tv/api/companion"]=[{urls:["http://10.250.0.87:8710","http://10.250.0.71:8710","http://10.250.0.70:8710"]}];
ANS["http://10.250.0.87:8710/api/health"]=[{ok:true,version:"4.0.4"}];
ANS["http://10.250.0.71:8710/api/health"]=["fail","fail"];
ANS["http://10.250.0.70:8710/api/health"]=["fail","fail"];
var t0=NOW, done=null, at=0; diagConsoleLines("http://tv").then(function(l){ done=l; at=NOW; });
for(var k=0;k<60 && !done;k++) await advance(1000);
OUT.took=done?at-t0:-1; OUT.texts=(done||[]).map(function(l){ return l.level+" "+l.text; });
"""
TV_JS = r"""
PROFILE.servedIp="10.250.0.80"; PHB.tls="";
var ANS={}, CALLS=[];
FJT=function(u,ms){ CALLS.push(u); var q=ANS[u]; var a=(q&&q.length)?q.shift():"fail";
  return a==="fail"?Promise.reject(new Error("timeout")):Promise.resolve(a); };
ANS["http://tv/api/companion"]=[{urls:["http://10.250.0.87:8710","http://10.250.1.90:8710","http://10.250.0.70:8710"]}];
ANS["http://10.250.0.87:8710/api/health"]=["fail",{ok:true,version:"4.0.4"}];
ANS["http://10.250.1.90:8710/api/health"]=["fail","fail"];
ANS["http://10.250.0.70:8710/api/health"]=["fail","fail"];
ANS["http://tv/api/payloads"]=[{tls:""}];
var done=null; diagConsoleLines("http://tv").then(function(l){ done=l; });
for(var k=0;k<40 && !done;k++) await advance(1000);
OUT.lines=done; OUT.calls=CALLS;
state.onConsole=true; _pcLost=false; PROFILE.servedIp="10.250.0.80"; HUB.pcs=null; HUB.sig={};
DOM["#hubW_networkB"]=new FakeEl("div","");
state.pcUnreachable="http://10.250.1.90:8710"; hubPaintNet({served:true,row:null,id:""},false,false); OUT.hub_other=DOM["#hubW_networkB"].innerHTML;
state.pcUnreachable="http://10.250.0.87:8710"; HUB.sig={}; hubPaintNet({served:true,row:null,id:""},false,false); OUT.hub_same=DOM["#hubW_networkB"].innerHTML;
"""


def t_page():
    page = L.Page(_TEXT["web"])
    en = page.en()
    for k in ("diag_back_det_reach", "msg_conn_pc_other_net", "set_dev_pc_unreach", "msg_discover_none_where", "fw_warn_pill",
              "fw_warn_toast", "hub_pc_other_net"):
        ok("the page has the English of %s" % k, bool(en.get(k)), k)
    for k, v in S.SENTENCE_EN.items():
        if k.startswith(("diag_", "q_err_fetch_")) and en.get(k) != v:
            ok("the page's %s is the PC's English, character for character" % k, False, (en.get(k), v))
    o = page_case(page, DIAG_JS, ["diagSaid", "diagLine", "ipMayDiffer"], ("DIAG_SAID", "DIAG_RANK"))
    if not ok("the connection check's lines run in node", not o.get("__error"), o.get("__error")):
        return
    det = en["diag_back_det_reach"].replace("{pc}", "10.250.0.87:8710")
    ok("D10: a line with a key is said in the reader's language - its text, its fix (the network type translated "
       "through its key) and its detail", "XX PS5 (10.250.0.80) XX" in o["line"] and "TICK Oeffentlich" in o["line"]
       and det in o["line"] and "tick Public beside it" not in o["line"], o["line"])
    ok("D10: ...a line without one, or with a key that is not ours, keeps its English",
       "Plain English" in o["old"] and "Do this" in o["old"] and "English kept" in o["unknown"], (o["old"], o["unknown"]))
    ok("D5: a row that could not reach the PC is said in the reader's language - while that is still its message",
       o["err"] == ["ROAD PS5", "", ""], o["err"])
    ok("D9: two addresses may be on different networks when their first three numbers differ - never for the tile's "
       "127.0.0.1 or a name", o["ip"] == [True, False, False, False, False], o["ip"])
    o = page_case(page, DEVICES_JS, ["pcUnreachHost", "pcCannotReach", "pcRow", "led", "renderDevices", "setLoadNetwork"],
                  pre=DEVICES_PRE)
    if ok("the Devices card runs in node", not o.get("__error"), o.get("__error")):
        lab = en["set_dev_pc_unreach"]
        ro = o["ro"]
        ok("D8: on the console's own page, the PC it cannot reach and the PC that says so itself are amber and say why",
           ro.count('class="led warn"') == 2 and ro.count(lab) == 2 and ro.count('class="led on"') == 1, ro)
        ok("D8: ...on a PC's page nothing is amber", 'led warn' not in o["pc"] and lab not in o["pc"], o["pc"])
        one, three = (en["set_sum_pcs_one"].replace("{n}", "1"), en["set_sum_pcs"].replace("{n}", "3"))
        ok("D8: the green source line counts only the PCs this console can reach", one in o["src_ro"] and three in o["src_pc"],
           (o["src_ro"], o["src_pc"]))
    o = page_case(page, FOUND_JS, ["setPaintFound"], pre=FOUND_PRE)
    if ok("Find's result line runs in node", not o.get("__error"), o.get("__error")):
        ok("D9: nothing found says where it looked and what to do for a guest network or another router",
           o["where"] == en["msg_discover_none_where"].replace("{nets}", "10.250.0.x, 10.250.5.x"), o["where"])
        ok("D9: ...and without the networks (an older PC, a test run), the words it had",
           o["none"] == en["msg_discover_none_found"] and o["old"] == en["msg_discover_none_found"], (o["none"], o["old"]))
    blk = _TEXT["web"].split('$("#discover").onclick=function(){', 1)
    blk = blk[1].split("\n};", 1)[0] if len(blk) == 2 else ""
    ok("D9: Find keeps the networks the PC says it looked through, before it draws the line",
       0 <= blk.find("SET.foundBases=(r.bases instanceof Array)?r.bases:[];") < blk.find("SET.found=r.found; setPaintFound();"))
    o = page_case(page, FW_JS, ["fwWarnPaint", "setPaintSummaries", "led"], ("FW_TOLD",), pre=FW_PRE)
    if ok("the firewall's word on the pill runs in node", not o.get("__error"), o.get("__error")):
        tip = en["fw_warn_pill"].replace("{profile}", en["diag_net_public"])
        ok("D6: the pill's tip says consoles cannot reach this PC on this Public network, and one toast says what to press",
           o["tip"][0] == tip and "tip" in o["tip"][1] and len(o["tip"][2]) == 1
           and o["tip"][2][0][0] == en["fw_warn_toast"].replace("{profile}", en["diag_net_public"]), o["tip"])
        ok("D6: ...gone with the word", o["gone"][0] is None and "tip" not in o["gone"][1], o["gone"])
        ok("D6: ...never on a console's own page", o["console"] == [None, 0], o["console"])
        ok("D6: connPaint paints it", o["conn"] == [tip, 1], o["conn"])
        ok("D6: the Troubleshooting summary is worth a look before any check - on a PC's page only",
           en["set_sum_diag_warn"] in o["sum_fw"] and en["set_sum_trouble_idle"] in o["sum_idle"]
           and en["set_sum_trouble_idle"] in o["sum_con"], (o["sum_fw"], o["sum_idle"], o["sum_con"]))
    o = page_case(page, TV_JS, ["diagConsoleLines", "ipMayDiffer", "hubPaintNet", "hubPcState", "hubMore", "hubLed", "hubHtml"],
                  ("DIAG_RANK", "HUB"), pre=TV_PRE)
    if ok("the console's own check and its Hub run in node", not o.get("__error"), o.get("__error")):
        lines = o.get("lines") or []
        oktxt = en["diag_pc_ok"].replace("{pc}", "10.250.0.87:8710")
        bad = dict((l.get("text"), l.get("fix")) for l in lines if l.get("level") == "bad")
        ok("D11: on the television, a PC that answers the second try, 1.5 s later, answers",
           [l for l in lines if l.get("text") == oktxt] and o["calls"].count("http://10.250.0.87:8710/api/health") == 2,
           (lines, o["calls"]))
        ok("D1: a PC that may be on another network is told to join this console's network - not the firewall",
           bad.get(en["msg_conn_pc_unreachable"].replace("{pc}", "10.250.1.90:8710"))
           == en["msg_conn_pc_other_net"].replace("{pc}", "10.250.1.90:8710"), bad)
        ok("D3: ...one on this network is sent to its own check, never told to open Public networks",
           bad.get(en["msg_conn_pc_unreachable"].replace("{pc}", "10.250.0.70:8710")) == en["msg_conn_pc_firewall"]
           and "Public" not in en["msg_conn_pc_firewall"], bad)
        ok("D1: the Hub names the PC on another network so, and the other one as before",
           en["hub_pc_other_net"].replace("{pc}", "10.250.1.90") in o["hub_other"]
           and en["hub_pc_unreach"].replace("{pc}", "10.250.0.87") in o["hub_same"], (o["hub_other"], o["hub_same"]))
    o = page_case(page, TV_TIMED_JS, ["diagConsoleLines", "ipMayDiffer"], ("DIAG_RANK",), pre=TV_PRE)
    if ok("the television's check with looks that cost their timeout runs in node", not o.get("__error"), o.get("__error")):
        un = [en["msg_conn_pc_unreachable"].replace("{pc}", "10.250.0.%s:8710" % n) for n in ("71", "70")]
        ok("D11: the television asks every PC at once - three PCs, two silent (4 s, 1.5 s, 4 s each): done in 9.5 s, "
           "where one after another took 19 s - and the lines stand in the PCs' order",
           0 < o["took"] <= 10000 and [x for x in o["texts"] if x.startswith("bad ")] == ["bad " + u for u in un],
           (o["took"], o["texts"]))
    ds = set(re.findall(r'"([a-z0-9_]+)"', page.var("DIAG_SAID") or ""))
    sent = sorted(k for k in S.SENTENCE_EN if k.startswith(("diag_", "q_err_fetch_")))
    ok("D10: every sentence the PC sends with its key (diag_*, q_err_fetch_*) is one the page says through its key - and "
       "has the PC's English", sent and not [k for k in sent if k not in ds] and not [k for k in sent if en.get(k) is None],
       [k for k in sent if k not in ds or en.get(k) is None])
    # (4.0.4: the queue rework draws a unit's sentences in qUnitMid - a failure's -, qUnitLabel and qNextLine - a held
    # row's label and line; renderQueue only places them)
    um, ul, nl = page.fn("qUnitMid"), page.fn("qUnitLabel"), page.fn("qNextLine")
    ok("D5: the Queue's error row is said through its key (phbErrSaid) before its English",
       "(phbErrSaid(b)||String(b.msg||t(\"msg_q_state_error\")))" in um, um[:300])
    ok("D5: ...and so is a held row's label and its line",
       "phbKeySaid(f)||phbErrSaid(f)||String(f.msg||\"\")" in ul
       and "return phbKeySaid(tk)||phbErrSaid(tk)||String(tk.msg||\"\");" in nl, (ul[:300], nl[:300]))


# =====================================================================================================================
# 6. THE PS5 SAYS WHETHER IT GETS THROUGH TO A PC (D1, D8) - the real C, in WSL
# =====================================================================================================================
PRELUDE5 = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <pthread.h>
#include <time.h>
#include <arpa/inet.h>
static long long g_now = 5000000LL;
static void ilog(const char *fmt, ...) { (void)fmt; }
static char g_pc_url[128];
#define PORT 8710
#define SHOP_VERSION "4.0.4"
static int g_local_title_count = 3;
'''

AFTER_REGION5 = r'''
static long long now_ms_local(void) { return g_now; }
static int pc_addr_ok(const char *ip, int port) { return ip && ip[0] && strcmp(ip, "10.250.0.80") != 0 && port > 0; }
static const char *lan_ip_str(void) { return "10.250.0.80"; }
'''

DRIVER5 = r'''
static void say(const char *tag, char *j) { printf("@@%s %s\n", tag, j ? j : "null"); free(j); }
int main(void) {
    /* NULL: each is the PC's own announcement (pc_announce), never a row of another PC's list */
    pc_register("10.250.0.87", 8710, NULL);
    say("A", pc_pcs_json(PC_STALE_MS));
    pc_note_reach("10.250.0.87", 8710, 0); g_now += 60000;
    say("B", pc_pcs_json(PC_STALE_MS));
    pc_register("10.250.0.87", 8710, NULL);
    pc_note_reach("10.250.0.87", 8710, 0); g_now += 5000;
    say("C", pc_pcs_json(PC_STALE_MS));
    say("CN", pc_network_json(PC_STALE_MS));
    pc_note_reach("10.250.0.87", 8710, 1); g_now += 2000;
    say("D", pc_pcs_json(PC_STALE_MS));
    pc_note_reach("10.250.0.87", 8710, 0); g_now += 1000;
    say("E", pc_pcs_json(PC_STALE_MS));
    pc_note_reach("10.250.0.87", 8710, 0); g_now += PC_STALE_MS + 1000;
    pc_register("10.250.0.87", 8710, NULL);
    say("F", pc_pcs_json(PC_STALE_MS));
    pc_note_reach("10.250.0.87", 8710, 0); pc_note_reach("10.250.0.87", 8710, 0);
    pc_register("10.250.0.87", 8799, NULL);
    say("G", pc_pcs_json(PC_STALE_MS));
    pc_note_reach("10.250.0.55", 8710, 0);
    /* another machine is handed an address whose machine this console could not reach */
    pc_register("10.250.0.60", 8710, NULL); pc_set_identity("10.250.0.60", 8710, "machineA", "LAPTOP");
    pc_note_reach("10.250.0.60", 8710, 0); g_now += 1000; pc_note_reach("10.250.0.60", 8710, 0); g_now += 1000;
    say("H", pc_pcs_json(PC_STALE_MS));
    pc_register("10.250.0.60", 8710, NULL); pc_set_identity("10.250.0.60", 8710, "machineB", "DESK"); g_now += 1000;
    say("I", pc_pcs_json(PC_STALE_MS));
    /* a machine that moves away, and comes back to its old address a minute later */
    pc_register("10.250.0.61", 8710, NULL); pc_set_identity("10.250.0.61", 8710, "machineC", "TOWER");
    pc_note_reach("10.250.0.61", 8710, 0); g_now += 1000; pc_note_reach("10.250.0.61", 8710, 0); g_now += 1000;
    pc_register("10.250.0.62", 8710, NULL); pc_set_identity("10.250.0.62", 8710, "machineC", "TOWER"); g_now += 60000;
    /* what is written into the old slot after the retirement - pc_note_reach does not skip a retired entry, and a merge
       that was dialling that address when the machine moved writes its failure back late - is not the machine's when
       it comes back: pc_register hands the slot back empty (two failures, so a slot kept as it was reads "failed") */
    pc_note_reach("10.250.0.61", 8710, 0); pc_note_reach("10.250.0.61", 8710, 0);
    pc_register("10.250.0.61", 8710, NULL); pc_set_identity("10.250.0.61", 8710, "machineC", "TOWER"); g_now += 1000;
    say("J", pc_pcs_json(PC_STALE_MS));
    printf("check(s) done\n");
    return 0;
}
'''


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def run_c(name, text):
    work = tempfile.mkdtemp(prefix="pms-wifi-diag-c-")
    src = os.path.join(work, name + ".c")
    io.open(src, "w", encoding="utf-8", newline="\n").write(text)
    exe = "/tmp/pms-wifi-diag-%s-%d" % (name, os.getpid())
    cmd = ('cc -O1 -w -pthread -I "%s" -o %s "%s" && %s; rc=$?; rm -f %s; exit $rc'
           % (wsl_path(SHARED), exe, wsl_path(src), exe, exe))
    try:
        r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, timeout=600)
    except Exception as e:                           # noqa: BLE001
        return 99, "WSL could not run the program: %r" % (e,)
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


def t_c():
    text = _TEXT["c"]
    lines = text.split("\n")
    regs = [region(lines, "#define PC_MAX 8", "static pthread_mutex_t g_pcs_lock"),
            region(lines, "#define PC_STALE_MS", "#define PEER_MERGE_BUDGET_MS")]
    # pc_register asks pc_adopt_ok, pc_row_wait and pc_id_ok (a peer's row, 4.0.4): lifted before it
    fns = [defn(lines, f) for f in ("json_escape", "pc_table_fresh", "pc_id_ok", "pc_adopt_ok", "pc_row_wait",
                                     "pc_register", "pc_set_identity", "pc_note_reach", "pc_reach_word",
                                     "pc_network_json", "pc_pcs_json")]
    if not ok("PS5: the PC table, its reach and its two replies are found in server.c", all(regs) and all(fns)):
        return
    prog = PRELUDE5 + regs[0] + AFTER_REGION5 + regs[1] + "\n\n" + "\n\n".join(fns) + DRIVER5
    rc, out = run_c("reach", prog)
    got = {}
    for ln in out.splitlines():
        if ln.startswith("@@"):
            tag, _s, js = ln[2:].partition(" ")
            try:
                got[tag] = json.loads(js)
            except ValueError:
                got[tag] = {"__bad": js}
    if not ok("PS5: the program built and ran to its end", rc == 0 and "check(s) done" in out, out[-800:]):
        return

    def row(tag, key="pcs"):
        d = got.get(tag) or {}
        rows = d.get(key) or d.get("peers") or []
        return rows[0] if rows else {}
    ok("PS5: a PC never dialled has no word on it", "reach" not in row("A"), row("A"))
    ok("PS5: one try that did not get through is no word either - one Wi-Fi stall is not a closed road",
       "reach" not in row("B"), row("B"))
    ok("PS5: two in a row: /api/pcs says \"failed\", and how long ago the last one was",
       row("C").get("reach") == "failed" and row("C").get("reach_s") == 5, row("C"))
    ok("D8: ...and so does the Devices reply, beside an \"online\" that keeps its meaning",
       row("CN", "peers").get("reach") == "failed" and row("CN", "peers").get("online") is True, got.get("CN"))
    ok("PS5: a try that gets through ends it: \"ok\"", row("D").get("reach") == "ok" and row("D").get("reach_s") == 2, row("D"))
    ok("PS5: one failure after that is no word", "reach" not in row("E"), row("E"))
    ok("PS5: failures older than the ten minutes a quiet PC is kept say nothing", "reach" not in row("F"), row("F"))
    ok("PS5: a PC that moved to another port starts with nothing", "reach" not in row("G") and row("G").get("port") == 8799,
       row("G"))

    def at(tag, ip):
        return next((r for r in (got.get(tag) or {}).get("pcs") or [] if r.get("ip") == ip), {})
    ok("PS5: (a machine this console could not reach twice: \"failed\")", at("H", "10.250.0.60").get("reach") == "failed",
       got.get("H"))
    ok("PS5: another machine handed that address keeps nothing of it - no \"reach\":\"failed\" lighting it amber or "
       "making its check say the PS5 cannot reach it", at("I", "10.250.0.60").get("name") == "DESK"
       and "reach" not in at("I", "10.250.0.60"), got.get("I"))
    ok("PS5: a machine back at an address it left a minute ago starts with no word on reaching it (the retired "
       "entry's failures were its old self's - those a dial under way wrote after it moved too)",
       at("J", "10.250.0.61").get("name") == "TOWER"
       and "reach" not in at("J", "10.250.0.61") and not at("J", "10.250.0.62"), got.get("J"))
    ok("PS5: every reply is whole JSON", not [t for t, d in got.items() if "__bad" in d], got)
    mg = text.split("merge_pc_library(local_copy[i].ip, local_copy[i].port,", 1)
    mg = mg[1][:1600] if len(mg) == 2 else ""
    ok("PS5: the library merge writes down every dial - one that failed and one that got through",
       "pc_note_reach(local_copy[i].ip, local_copy[i].port, 0);" in mg
       and "} else pc_note_reach(local_copy[i].ip, local_copy[i].port, 1);" in mg)
    ok("PS5: ...and only a dial that could not connect (-1) is a road that failed: a PC that answered without a whole "
       "document (-2: a stall mid-document, an answer other than 200) is not lit amber, nor is its check sent to the "
       "firewall",
       "if (mr == -1) {\n                pc_note_reach(local_copy[i].ip, local_copy[i].port, 0);" in mg)


def run():
    parts = [("py", t_verdicts), ("py", t_fixes), ("py", t_back), ("py", t_report), ("py", t_report_moved),
             ("py", t_fwread),
             ("py", t_report_fresh), ("py", t_watch), ("py", t_rows), ("py", t_health_word), ("py", t_routes),
             ("web", t_page), ("c", t_c)]
    for which, fn in parts:
        if _PART and which != _PART:
            continue
        print("%s:" % fn.__name__)
        try:
            fn()
        except Exception:                            # noqa: BLE001 - a part that stops is a red check, never a pass
            import traceback
            ok("%s ran to its end" % fn.__name__, False, traceback.format_exc()[-1500:])
    bad = [n for n, c in RESULTS if not c]
    print("\ntest_wifi_diag: %s (%d checks, %d failed)" % ("FAIL" if bad else "OK", len(RESULTS), len(bad)))
    return 1 if bad else 0


def perturb():
    """Each perturbation must turn at least one check red - else that check cannot fail."""
    missed = []
    for i, (lab, _w, _old, _new) in enumerate(PERTURB):
        env = dict(os.environ, PMS_WIFI_DIAG_PERTURB=str(i))
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=1200)
        out = (r.stdout or "") + (r.stderr or "")
        if "PERTURB-MISS" in out:
            print("  [MISS] %s - its text is not in the file once" % lab)
            missed.append(lab)
            continue
        red = [ln.strip()[7:] for ln in out.splitlines() if ln.strip().startswith("[FAIL]")]
        print("  [%s] %s%s" % ("red " if red else "SAME", lab, (" -> " + red[0][:110]) if red else ""))
        if not red:
            missed.append(lab)
    print("\n%d perturbation(s), %d unnoticed" % (len(PERTURB), len(missed)))
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(perturb() if "--perturb" in sys.argv else run())
