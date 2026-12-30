#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: what nobody publishes comes with the app - the PC's half (4.0.0; curated `bundled` "carried/...").

The Leonida Menu is handed round as a file: a new user has nowhere to download it, and no lane can ask whether
there is a newer one. So the app brings it, with what its makers publish beside it, and to every lane that
file is a RELEASE WHOSE ONE FILE IS HERE ALREADY (payloads.ours_release):

  path     "carried/<console>/..." names one place - the repository's copy from source, the unpacked one in the
           exe - and nothing outside it
  rank     the newer of the folder's copy and the app's is the one sent: by version, and at one version by the
           day the file says it was built. The user's own stays whenever the app's is not proven later
  merge    the file a user fills in (language.json): no filled value is ever lost, none is replaced by an empty
           one, no text of the console's file goes, the new version's are there in its order - and doing it
           twice changes nothing
  folder   on this PC: a folder of its own with its documents, whatever the folder its copy lies in is called and
           whatever else is in there; a document is replaced only when a release came with those very bytes; an
           older copy is replaced in place; a newer one of the user's keeps its documents; two presses at once
  console  what send_data_files does with that file, case by case, and the folders it makes
  moved    (4.0.1) the same file where an earlier version read it: what is filled in there comes along and wins, as the
           payload's own move has it, the new place's file is kept aside first when a text of it is replaced, the old file
           goes only when the new one is proven - and a shop older than 4.0.1, which would make an empty one there
           again, is sent none of it (nor any lane: no copy, no start); one updated a minute ago is asked once more, not
           taken for the one it replaced, and what a press read from the console itself is what is judged
  server   (4.0.1) what a program in the item's folder writes on this PC (webrender.cfg) goes to the console, a newer one
           over the older one of the same program and over nobody else's
  lanes    the Updates rows, the Update press, Send, Run and a delivery, with no network at all: a request any of
           them makes fails the check that made it. The older build is never what is sent: not when the folder
           cannot take the newer one, not from a PC that has none, not under another name for the same bytes -
           and (4.0.4) not by the Update the queue's fetch lane delivers with its download's sha256

Two builds of an invented version stand for the app's copy and the user's, so nothing here depends on which
version the repository holds; the last group asks the real files.

    python tools/test_carried.py              the checks (some seconds; no network, no console)
    python tools/test_carried.py --perturb    each PERTURBED line below, in a process of its own: the module is
                                              edited in memory and its check must go red
"""
# PERTURBED: carried_path takes ".." -> path: nothing outside the one place is ever named
# PERTURBED: build_cmp never asks the day -> rank: at one version the build made later wins
# PERTURBED: carried_source always takes the app's copy -> rank: a newer copy of the user's own is the one that is sent
# PERTURBED: carried_source takes the app's at a tie -> rank: bytes nobody can place are the user's own, and stay
# PERTURBED: carried_source calls it by the file's version alone -> rank: the second file of one version goes by the name that says so
# PERTURBED: mark_superseded does not ask the day -> rank: of two files of one version in the folder the later build is the item
# PERTURBED: merge_filled lets this PC's value win -> merge: the table
# PERTURBED: merge_filled takes an empty value for a filled one -> merge: no filled value is lost
# PERTURBED: merge_filled forgets what the new version dropped -> merge: no filled value is lost
# PERTURBED: merge_filled drops the console's texts that are still empty -> console: a Run of an older copy takes no text out of a newer version's file
# PERTURBED: merge_filled keeps the console's order -> merge: the table
# PERTURBED: merge_filled keeps an older version's notes -> merge: the table
# PERTURBED: a filled-in file is replaced on Send again (the ordinary data_files lane) -> console: a filled-in file is never replaced
# PERTURBED: a file that is no JSON is written over -> console: a file that cannot be read as one is left alone
# PERTURBED: _send_filled writes although nothing changed -> console: nothing is written when nothing changed
# PERTURBED: the app's list of texts is put over a newer version's file -> console: the texts of a copy of the user's own are its own file's
# PERTURBED: the list the app put on this PC is taken for the user's own version's -> console: ...and the file this app put on this PC is not its list, translated or not
# PERTURBED: make_dirs not read -> console: the folders for the user's own files are made
# PERTURBED: the place an earlier version read it from is not looked at -> moved: a translation from an earlier version comes along
# PERTURBED: its empty texts come along too -> moved: a translation from an earlier version comes along
# PERTURBED: the new place's text wins over the old place's -> moved: ...and where both have a text the old place's wins
# PERTURBED: the new place's file is not kept aside -> moved: ...and the new place's file is kept beside it first
# PERTURBED: the old place's file is kept aside in its stead -> moved: ...and the new place's file is kept beside it first
# PERTURBED: a file that cannot be kept aside is written over all the same -> moved: ...and when it cannot be kept, nothing is written over it
# PERTURBED: the new place's file is kept aside when nothing of it is replaced -> moved: ...where the new place has a gap the old place fills
# PERTURBED: the old file goes before the new one is proven -> moved: the old file stays until the new one is there
# PERTURBED: an old file that cannot be read is not waited for -> moved: an old file that is no JSON leaves both as they are
# PERTURBED: the file goes to a shop from before 4.0.1 -> moved: a shop from before 4.0.1 is sent none of it
# PERTURBED: every shop is taken for an older one -> moved: a translation from an earlier version comes along
# PERTURBED: a shop that does not say which it is is taken for a new one -> lanes: nothing of it goes to a shop that does not say which it is
# PERTURBED: a shop the bridge remembers as older is not asked again -> moved: a shop updated a minute ago is asked once more, not taken for the one it replaced
# PERTURBED: the shop's version is answered from memory when it is to be asked now -> moved: a shop updated a minute ago is asked once more, not taken for the one it replaced
# PERTURBED: the 15 s limit holds back a fresh ask -> moved: ...and one asked a few seconds before it was updated is asked again too
# PERTURBED: the version the press read is not trusted -> moved: the version the press read from the console itself is the one judged
# PERTURBED: any version the press read is taken for a new one -> moved: the version the press read from the console itself is the one judged
# PERTURBED: a delivery does not say which shop it read -> lanes: ...and when its /api/health fails right then, or still names the one it replaced
# PERTURBED: a Run does not say which shop it read -> lanes: ...and when its /api/health fails right then, or still names the one it replaced
# PERTURBED: the folder a data file lies in is not read -> server: its settings file goes to the console
# PERTURBED: a settings file that lacks a line is sent -> server: one that lacks a line is not sent
# PERTURBED: any server's file is replaced by this PC's -> server: another server's file is replaced on Send again alone
# PERTURBED: the same server's older file is asked about -> server: ...and the same server's at its new address goes over the older one
# PERTURBED: carried_home puts the documents into the folder its copy lies in -> folder: an older copy in the game's folder is replaced in place, its documents in a folder of its own
# PERTURBED: carried_home knows only a folder of the item's name -> folder: the folder its makers packed is its own: what is missing goes there, and the user's translation is the one in it
# PERTURBED: carried_with writes beside a copy that is not the app's -> folder: a newer copy of the user's own gets no documents of an older version
# PERTURBED: carried_with replaces the filled-in file on this PC -> folder: what was filled in on this PC is kept when a new version comes in
# PERTURBED: carried_with replaces no document -> folder: ...and the documents are the new version's
# PERTURBED: carried_with replaces any document -> folder: ...and one with a line of the user's own stays, on the next press and with the next version
# PERTURBED: carried_with puts an empty one into the item's folder beside the user's -> folder: a translation beside the ELF is the one, wherever that is: brought up to date there, with no second one
# PERTURBED: carried_with starts an empty one while the user's lies on another drive -> folder: an older copy on another drive stays as it is, and its translation comes along
# PERTURBED: a folder published beside it is left out -> folder: a PC that has none gets it in a folder of its own, with everything published beside it
# PERTURBED: one file that cannot be written keeps the others out -> folder: one that is open in another program keeps no other from coming
# PERTURBED: owner_data_file takes any file of that name -> lanes: another mod's files in the same folder are nobody's to touch, nor its language.json to send
# PERTURBED: two presses write a carried copy at once -> folder: two presses at once: both say it is there, and there is one
# PERTURBED: a PC that has none puts it straight into the game's folder -> folder: a PC that has none gets it in a folder of its own, with everything published beside it
# PERTURBED: _merged does not know an offer of it from the shipped row -> folder: ...and its tile is there before that, with the version the app brings
# PERTURBED: the Updates list leaves an item with no project out -> lanes: a console with an older copy gets an ordinary row
# PERTURBED: ours_release leaves a carried item out -> lanes: a console with an older copy gets an ordinary row
# PERTURBED: any other file of the same version reads as published again -> lanes: ...and not for bytes this PC cannot place
# PERTURBED: _payloads_update refuses an item with no project -> lanes: one press brings the folder up to date, and fetches nothing
# PERTURBED: seed_bundled copies it as it copies a seed file -> folder: a PC that has none gets it in a folder of its own, with everything published beside it
# PERTURBED: a copy out of this app is said to be downloaded -> lanes: one press brings the folder up to date, and fetches nothing
# PERTURBED: a Run sends what the folder has -> lanes: a Run from a PC with an older copy sends the app's
# PERTURBED: a delivery sends what the folder has -> lanes: ...and so does a delivery
# PERTURBED: a folder that does not take it sends its older file -> lanes: a folder that cannot take the newer copy sends it out of the app: Send, Run and a delivery
# PERTURBED: an Update ends at a folder that cannot take it -> lanes: ...and an Update or a Get that delivers goes on to the console
# PERTURBED: a canceled Update goes on -> lanes: ...but not one that was canceled
# PERTURBED: a Run from a PC with none starts the console's older copy -> lanes: a Run from a PC that has none brings the app's when every copy the console has is proven older
# PERTURBED: a copy under another name counts as the file a delivery is about -> lanes: the same file put into the console's folder by hand under its own name does not stand for the one a Send writes
# PERTURBED: a copy nobody can name is taken for an older one -> lanes: ...and starts the console's own when that is as new, newer, or nobody can name it
# PERTURBED: the same bytes are ranked by their two names -> lanes: the very bytes the console has are never the older ones, whatever either side calls them
# PERTURBED: this PC's block has the file's version alone -> lanes: ...and they go out under the name that says which build it is
# PERTURBED: a download of it is recorded as a project's -> lanes: ...and no project's name is written for those bytes
# PERTURBED: a delivery goes to a shop from before 4.0.1 -> lanes: nothing of it goes to a shop from before 4.0.1 (4.0.0)
# PERTURBED: a Run or a Send goes to a shop from before 4.0.1 -> lanes: nothing of it goes to a shop from before 4.0.1 (4.0.0)
# PERTURBED: _pl_press_bytes turns a carried copy into the row of the press's sha256 -> lanes: ...and so does an Update the queue's fetch lane delivers, with the tag and the sha256 of its download
# PERTURBED: _pl_press_bytes keeps any tag beside a carried copy -> lanes: ...while the tag of a release that is not the copy which goes stays behind
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
os.environ["PMS_TEST_MODE"] = "1"
for _k in ("PMS_PAYLOAD_SRC", "PMS_ALLOW_MIGRATION"):
    os.environ.pop(_k, None)
WORK = tempfile.mkdtemp(prefix="pms-carried-")
os.environ["PMS_SYSTEM_DRIVE"] = os.path.join(WORK, "drive")
os.makedirs(os.environ["PMS_SYSTEM_DRIVE"])
sys.path.insert(0, COMPANION)
sys.path.insert(0, HERE)

# (the label, as in the PERTURBED line; the module; its text; what stands there instead)
PERTURB = [
    ('carried_path takes ".."', "payloads", 'or any(x in ("", ".", "..") or ":" in x for x in parts)):', "or False):"),
    ("build_cmp never asks the day", "payloads",
     "    return (a[1] > b[1]) - (a[1] < b[1]) if a[1] and b[1] else 0\n", "    return 0\n"),
    ("carried_source always takes the app's copy", "payloads",
     "    rank = 0 if a == b else build_cmp(ours, held)\n", "    rank = 0 if a == b else 1\n"),
    ("carried_source takes the app's at a tie", "payloads",
     "    if rank == 1:\n        return src, build_name(", "    if rank >= 0:\n        return src, build_name("),
    ("carried_source calls it by the file's version alone", "payloads",
     '    return k if v and k.startswith(v + "-") and k[len(v) + 1:].isdigit() else v\n', "    return v\n"),
    ("mark_superseded does not ask the day", "payloads",
     '        return (_other_type(it), -int(it.get("_built") or 0),\n', "        return (_other_type(it), 0,\n"),
    ("merge_filled lets this PC's value win", "payloads",
     "                      c[k] if _filled(c.get(k)) else m[k] if _filled(m.get(k)) else v)\n",
     "                      m[k] if _filled(m.get(k)) else c[k] if _filled(c.get(k)) else v)\n"),
    ("merge_filled takes an empty value for a filled one", "payloads",
     '    return v is not None and v != ""\n', "    return v is not None\n"),
    ("merge_filled forgets what the new version dropped", "payloads",
     "    for k, v in list(t.items()) + list(c.items()):\n", "    for k, v in list(t.items()):\n"),
    ("merge_filled drops the console's texts that are still empty", "payloads",
     "    for k, v in list(t.items()) + list(c.items()):\n",
     "    for k, v in list(t.items()) + [x for x in c.items() if _filled(x[1])]:\n"),
    ("merge_filled keeps the console's order", "payloads",
     "    for k, v in list(t.items()) + list(c.items()):\n", "    for k, v in list(c.items()) + list(t.items()):\n"),
    ("merge_filled keeps an older version's notes", "payloads",
     'out[k] = (t[k] if _filled(t.get(k)) and str(k).startswith("_") else', "out[k] = ("),
    ("a filled-in file is replaced on Send again (the ordinary data_files lane)", "payloads",
     '        if ent.get("merge") == "filled":\n            _ok, _msg', '        if False:\n            _ok, _msg'),
    ("a file that is no JSON is written over", "payloads",
     "        doc = _json_object(cur)\n", "        doc = _json_object(cur) or {}\n"),
    ("_send_filled writes although nothing changed", "payloads",
     "    if not has or both != there:\n", "    if True:\n"),
    ("the app's list of texts is put over a newer version's file", "payloads",
     "        elif has:\n", "        elif False:\n"),
    ("the list the app put on this PC is taken for the user's own version's", "payloads",
     "        if any(k not in (new or {}) and not _filled(v) for k, v in (mine or {}).items()):\n", "        if mine:\n"),
    ("make_dirs not read", "payloads",
     'for d in (() if dry_run else ((item or {}).get("make_dirs") or ())):', "for d in ():"),
    ("the place an earlier version read it from is not looked at", "payloads",
     "    if _data_dest_ok(was):\n        at_old", "    if False:\n        at_old"),
    ("its empty texts come along too", "payloads", "            old = _typed(old)\n", "            pass\n"),
    ("the new place's text wins over the old place's", "payloads",
     "    both = merge_filled(new, dict(there, **old), mine)", "    both = merge_filled(new, there, mine)"),
    ("the new place's file is not kept aside", "payloads",
     "        kept = _keep_aside(bridge, dest, cur) if any(", "        kept = \"\" if any("),
    ("the old place's file is kept aside in its stead", "payloads",
     "_keep_aside(bridge, dest, cur)", "_keep_aside(bridge, dest, oldb)"),
    ("a file that cannot be kept aside is written over all the same", "payloads",
     "        if kept is None:\n", "        if False:\n"),
    ("the new place's file is kept aside when nothing of it is replaced", "payloads",
     "if any(both.get(k) != v for k, v in _typed(there).items()) else \"\"", "if there else \"\""),
    ("the old file goes before the new one is proven", "payloads",
     "        if now is None or _json_object(now) != both:\n            return\n", ""),
    ("an old file that cannot be read is not waited for", "payloads",
     "            if old is None:\n                return False, \" \".join(said), 0\n", "            old = old or {}\n"),
    ("the file goes to a shop from before 4.0.1", "payloads",
     '        if ent.get("was") and not shop_knows_moved(shop or _shop_of(bridge)):\n', "        if False:\n"),
    ("every shop is taken for an older one", "payloads",
     '    return bool(str(ver or "")) and version_cmp(str(ver), WAS_SINCE) in (0, 1)\n', "    return False\n"),
    ("a shop that does not say which it is is taken for a new one", "payloads",
     '    return bool(str(ver or "")) and version_cmp(str(ver), WAS_SINCE) in (0, 1)\n',
     '    return not str(ver or "") or version_cmp(str(ver), WAS_SINCE) in (0, 1)\n'),
    ("a shop the bridge remembers as older is not asked again", "payloads",
     '        return str(bridge.shop_version(fresh=True) or "") or ver\n', "        return ver\n"),
    ("the shop's version is answered from memory when it is to be asked now", "server",
     "        if v and now - at < self.SHOP_VER_TTL and not fresh:\n", "        if v and now - at < self.SHOP_VER_TTL:\n"),
    ("the 15 s limit holds back a fresh ask", "server",
     '        if now - getattr(self, "_shop_ver_try", 0.0) < 15.0 and not fresh:\n',
     '        if now - getattr(self, "_shop_ver_try", 0.0) < 15.0:\n'),
    ("the version the press read is not trusted", "payloads",
     "shop_knows_moved(shop or _shop_of(bridge))", "shop_knows_moved(_shop_of(bridge))"),
    ("any version the press read is taken for a new one", "payloads",
     "shop_knows_moved(shop or _shop_of(bridge))", "(shop or shop_knows_moved(_shop_of(bridge)))"),
    ("a delivery does not say which shop it read", "server",
     'log=lambda m: print(m), shop=str(cst.get("version") or ""))', "log=lambda m: print(m))"),
    ("a Run does not say which shop it read", "server",
     "        beside = self._pl_send_beside(b, it, body, cst)\n", "        beside = self._pl_send_beside(b, it, body)\n"),
    ("the folder a data file lies in is not read", "payloads",
     "        gdir = os.path.join(gdir, sub) if gdir and sub else gdir\n", ""),
    ("a settings file that lacks a line is sent", "payloads",
     "            if any(not mine.get(x) for x in lines):\n", "            if False:\n"),
    ("any server's file is replaced by this PC's", "payloads",
     "if not force and not (lines and _lines_of(cur).get(lines[0]) == mine[lines[0]]):", "if not force and not lines:"),
    ("the same server's older file is asked about", "payloads",
     "if not force and not (lines and _lines_of(cur).get(lines[0]) == mine[lines[0]]):", "if not force:"),
    ("carried_home puts the documents into the folder its copy lies in", "payloads",
     "    if not home or _named_after(home, item):\n        return home\n", "    return home\n"),
    ("carried_home knows only a folder of the item's name", "payloads",
     "    if any(_published(os.path.join(home, n), n, kv) for n in", "    if False and any(n for n in"),
    ("carried_with writes beside a copy that is not the app's", "payloads",
     '    if sha != sha256_cached(src) or ((item or {}).get("root_id") and not refresh):\n', "    if False:\n"),
    ("carried_with replaces the filled-in file on this PC", "payloads",
     "    if old and not _published(old, name, kv):\n",
     "    if old and not own and not _published(old, name, kv):\n"),
    ("carried_with replaces no document", "payloads",
     "    if old and not _published(old, name, kv):\n", "    if old:\n"),
    ("carried_with replaces any document", "payloads",
     "    if old and not _published(old, name, kv):\n", "    if own:\n"),
    ("carried_with puts an empty one into the item's folder beside the user's", "payloads",
     "    own = owner_data_file(cfg, item, name) if _merges(item, name) else None\n",
     "    own = dest if _merges(item, name) and os.path.exists(dest) else None\n"),
    ("carried_with starts an empty one while the user's lies on another drive", "payloads",
     '    old = own or (dest if os.path.exists(dest) else "")\n',
     '    old = dest if os.path.exists(dest) else ""\n'),
    ("a folder published beside it is left out", "payloads",
     "    for dp, _dn, fn in os.walk(box or \"\"):\n", "    for dp, _dn, fn in list(os.walk(box or \"\"))[:1]:\n"),
    ("one file that cannot be written keeps the others out", "payloads",
     "            except OSError as e:                         # (one that",
     "            except OSError as e:\n                break\n            except OSError as e:                         # (one that"),
    ("owner_data_file takes any file of that name", "payloads",
     "                        ours is None or _named_after(gdir, item) or", "                        True or"),
    ("two presses write a carried copy at once", "payloads",
     "carried_lock = threading.RLock()\n", "carried_lock = contextlib.nullcontext()\n"),
    ("a PC that has none puts it straight into the game's folder", "payloads",
     '    if not it["have"] and is_carried(it) and isinstance(it.get("game"), dict):\n', "    if False:\n"),
    ("_merged does not know an offer of it from the shipped row", "payloads",
     '            out.append((plat, "carried", str(it["bundled"]).lower()))     # it has neither of the other two\n',
     "            pass\n"),
    ("the Updates list leaves an item with no project out", "server",
     'if not (it.get("repo") or payload_engine.source_key(it) or payload_engine.carried_here(it)):',
     'if not (it.get("repo") or payload_engine.source_key(it)):'),
    ("ours_release leaves a carried item out", "payloads",
     "    if is_carried(it):\n        src, v, older = carried_source(cfg, it)\n", "    if False:\n        src, v, older = carried_source(cfg, it)\n"),
    ("any other file of the same version reads as published again", "server",
     '            if rel.get("carried"):\n                older_only = ', '            if False:\n                older_only = '),
    ("_payloads_update refuses an item with no project", "server",
     '''        if not repo and not payload_engine.source_key(it) and not payload_engine.carried_here(it) and not drop:
            return self._json({"ok": False, "error_code": "no-upstream",
                               "message": "There is no upstream recorded for this one."}, 400)
        in_job''', '''        if not repo and not payload_engine.source_key(it):
            return self._json({"ok": False, "error_code": "no-upstream",
                               "message": "There is no upstream recorded for this one."}, 400)
        in_job'''),
    ("seed_bundled copies it as it copies a seed file", "payloads",
     "    if is_carried(item):\n        return take_carried(cfg, item, log)\n", ""),
    ("a copy out of this app is said to be downloaded", "server",
     'did = "Copied" if (asset or {}).get("here") else "Downloaded"', 'did = "Downloaded"'),
    ("a Run sends what the folder has", "server",
     '            it = self._pl_take_carried(it, seed=(what == "send"))\n', "            pass\n"),
    ("a delivery sends what the folder has", "server",
     '        it = self._pl_take_carried(it)\n        placed = ', "        placed = "),
    ("a folder that does not take it sends its older file", "server",
     "            return payload_engine.from_app(it)\n", "            return it\n"),
    ("an Update ends at a folder that cannot take it", "server",
     '        if not (deliver and rel.get("carried")) or', '        if True or'),
    ("a canceled Update goes on", "server",
     """(deliver and rel.get("carried")) or (info or {}).get("code") == "cancelled":""",
     """(deliver and rel.get("carried")):"""),
    ("a Run from a PC with none starts the console's older copy", "server",
     '                if what == "run" and not body.get("dry_run") and self._pl_app_newer(it, _con, _cst):\n', "                if False:\n"),
    ("a copy under another name counts as the file a delivery is about", "payloads",
     ' and _s(have.get("f") or pb_name).lower() == pb_name.lower():', ":"),
    ("a copy nobody can name is taken for an older one", "server",
     "        return bool(have) and all(payload_engine.version_cmp(v, x) == 1 for x in have)\n",
     "        return bool(have) and all(not x or payload_engine.version_cmp(v, x) == 1 for x in have)\n"),
    ("the same bytes are ranked by their two names", "payloads",
     '    return bool(mine) and mine == _sha_of(ref.get("sha"))\n', "    return False\n"),
    ("this PC's block has the file's version alone", "server",
     '            out["version"] = payload_engine.build_name(lp, out["version"])\n', "            pass\n"),
    ("a download of it is recorded as a project's", "server",
     'if not dg or it.get("ours") or rel.get("carried"):', 'if not dg or it.get("ours"):'),
    ("a delivery goes to a shop from before 4.0.1", "server",
     "        _moved = payload_engine.moved_refusal(it, cst, cname)\n", "        _moved = None\n"),
    ("a Run or a Send goes to a shop from before 4.0.1", "server",
     '        _moved = payload_engine.moved_refusal(it, _cst, getattr(b, "name", "") or _fid)\n', "        _moved = None\n"),
    # 4.0.4: _pl_press_bytes and a copy this app carries
    ("_pl_press_bytes turns a carried copy into the row of the press's sha256", "server",
     '        if it.get("_from_app") or payload_engine.is_carried(it):\n', "        if False:\n"),
    ("_pl_press_bytes keeps any tag beside a carried copy", "server",
     '            mine = bool(tag) and payload_engine.same_version(tag, it.get("version"))\n', "            mine = bool(tag)\n"),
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


_one = os.environ.get("PMS_CARRIED_PERTURB", "")
if _one:
    edited(*PERTURB[int(_one)][1:])
import test_pl_deliver as D                                           # noqa: E402 - its stand-ins: a server, a fleet, no network
S, P = D.S, D.P

RESULTS = []


def ok(cond, what, why=""):
    RESULTS.append((what, bool(cond)))
    if not cond:
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:900]) if why != "" else ""))


CUR = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "curated.json"), encoding="utf-8"))["payloads"]["leonidaloader"]
WEB = os.path.join(ROOT, "web")
GAME = "Game Mods/PS5/GTA 6"
HOME = GAME + "/Leonida Menu"
DEST, WAS = "/data/leonida/lang/language.json", "/data/leonida/language.json"
DOCS = ["CHANGELOG.txt", "CONFIG.md", "LeonidaWebServer/README.txt", "LeonidaWebServer/server.mjs", "TRANSLATING.md"]
NOTES = DOCS + ["language.json"]


def files_in(folder):
    """Every file in a folder, by its path in it."""
    return P.beside_files(folder)


def build(ver, built="Dec  3 2026 02:17:46", more=b""):
    """A build of it, as far as anything here can tell: the marker, the line its version is read from, its day."""
    return (D.ELF_HEAD + b"\x01" * 400 + CUR["marker"].encode() + b"1.8, menu %s, built " + built.encode() + b"\0"
            b"==== Leonida menu v" + ver.encode() + b" boot %d\0" + more)


_clock = [1700000000]


def put(path, data):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, "wb") as f:
        f.write(data)
    # A TIME OF ITS OWN FOR EVERY FILE: the app remembers a folder by its names, sizes and seconds, and the folders made here
    # within one second differ in nothing else.
    _clock[0] += 10
    os.utime(path, (_clock[0], _clock[0]))
    return path


def get(path):
    try:
        with io.open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


def words(**kv):
    return json.dumps(kv, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"


class Pc(object):
    """A PC: its payloads folder, and what the app it runs brings."""
    n = 0

    def __init__(self, app, texts=None, docs=b"of the app's version"):
        Pc.n += 1
        self.at = os.path.join(WORK, "pc%d" % Pc.n)
        self.root = os.path.join(self.at, "Mutant Shop")
        self.app = os.path.join(self.at, "app")
        for top in ("Payloads", "Homebrews"):
            os.makedirs(os.path.join(self.root, top, "PS5"))
        self.cfg = {"payloads": {"root": self.root}}
        self.brings(app, texts, docs)
        D.stub(P, "carried_path", self.carried)

    def brings(self, app, texts=None, docs=b"of the app's version"):
        put(os.path.join(self.app, "leonidaloader.elf"), app)
        for name in DOCS:
            put(os.path.join(self.app, "leonida", *name.split("/")), name.encode() + b" " + docs)
        put(os.path.join(self.app, "leonida", "language.json"),
            words(**{"_1_about": "a note", "God mode": "", "Fly": ""}) if texts is None else texts)

    def carried(self, rel):
        tail = str(rel or "").split("/")[2:]
        p = os.path.join(self.app, *tail) if tail else ""
        return p if p and os.path.exists(p) else None

    def file(self, rel):
        return os.path.join(self.root, *rel.split("/"))

    def item(self):
        cat, _sig = P.live_catalog(self.cfg, WEB)
        rows = [i for i in cat["items"] if i["id"] == "leonidaloader" and not i.get("superseded")]
        return rows[0] if len(rows) == 1 else {"rows": len(rows)}

    def tree(self):
        out = []
        for dp, _dn, fn in os.walk(os.path.join(self.root, "Game Mods")):
            out += [os.path.relpath(os.path.join(dp, f), self.root).replace("\\", "/") for f in fn]
        return sorted(out)


class Console(D.FakeBridge):
    """A console whose file system is a dict - and which has a Payload Manager."""

    def __init__(self, c=None, plat="PS5", files=None):
        D.FakeBridge.__init__(self, c or D.CFG["consoles"][0], plat)
        self.files, self.dirs, self.pm, self.silent = dict(files or {}), [], D.FakePM(), False
        self.ver, self.gone, self.garbles = "4.0.1", [], False

    @property
    def pldmgr(self):
        return self.pm

    def fs_list(self, path, timeout=0):
        if self.silent:
            return None
        return [{"name": p.rpartition("/")[2], "size": len(b)} for p, b in self.files.items() if p.rpartition("/")[0] == path]

    def fs_read(self, path, timeout=0):
        return self.files.get(path)

    def fs_write(self, path, data, timeout=0, size=None):
        self.writes.append((path, None))
        self.files[path] = data if isinstance(data, bytes) else data.read()
        if self.garbles:                                 # what it says is written is not what is there
            self.files[path] = b"{}"
        return True

    def fs_mkdir(self, path, timeout=0):
        self.dirs.append(path)
        return True

    def shop_version(self, fresh=False):
        return self.ver

    def fs_delete(self, path, timeout=0):
        """As the PS5's: the old place alone, with a file in the new one - and not before 4.0.1 (pl_moved_file)."""
        if self.ver != "4.0.1" or path != WAS or not self.files.get(DEST):
            return False
        self.gone.append(path)
        return self.files.pop(path, None) is not None


def remembers(b, was, ago=60, says=None):
    """A console's bridge as the app has it after the shop there was updated: the real Ps5Bridge.shop_version, which
    still remembers what /api/health said `ago` seconds before (`was`, for SHOP_VER_TTL; and asks no more often than every
    15 s), while the console runs b.ver. Asked now, /api/health says b.ver - or `says`: another version, or the exception
    it fails with. What it was asked is in b.health."""
    b.health = []

    def shop(path, timeout=0, data=None):
        b.health.append(path)
        if path != "/api/health":
            raise OSError("not asked here")
        if isinstance(says, Exception):
            raise says
        return {"on_console": True, "version": says or b.ver}
    b._shop, b._seen_platform, b._seen_id = shop, "", ""
    b._shop_ver, b._shop_ver_at, b._shop_ver_try = was, time.time() - ago, time.time() - ago
    b.SHOP_VER_TTL = S.Ps5Bridge.SHOP_VER_TTL
    b._note_platform = types.MethodType(S.Ps5Bridge._note_platform, b)
    b.shop_version = types.MethodType(S.Ps5Bridge.shop_version, b)
    return b


# =================================================================================================
def t_path():
    real = os.path.join(ROOT, "ps5-app", "onconsole", "payloads")
    ok(P.carried_path("carried/PS5/leonidaloader.elf") == os.path.join(real, "leonidaloader.elf")
       and P.carried_path("carried/PS5/leonida") == os.path.join(real, "leonida"),
       "path: from source it is the very file the PS5's build embeds", P.carried_path("carried/PS5/leonidaloader.elf"))
    bad = ["carried/PS5/../payload_bundle.h", "carried/PS5/leonida/../../server.c", "carried/PS5/", "carried/PS5",
           "carried/PS3/leonidaloader.elf", "seed/PS5/leonidaloader.elf", "carried/PS5/C:/Windows/win.ini", "", None,
           "carried/PS5/./leonidaloader.elf", "/carried/PS5/leonidaloader.elf", "carried/PS5/not-there.elf"]
    ok(all(P.carried_path(b) is None for b in bad), "path: nothing outside the one place is ever named",
       [b for b in bad if P.carried_path(b)])
    it = {"bundled": "carried/PS5/leonidaloader.elf"}
    ok(P.carried_here(it) and not P.is_carried(dict(it, repo="x/y")) and P.seed_source(dict(it, repo="x/y")) is None
       and not P.is_carried({"bundled": "seed/PS5/x.pkg"}) and not P.carried_here({"bundled": "carried/PS5/gone.elf"}),
       "path: ...and only for an entry that has nowhere to be fetched from")
    exe = os.path.join(WORK, "meipass")
    put(os.path.join(exe, "carried", "PS5", "leonidaloader.elf"), build("0.5b"))
    had = (getattr(sys, "frozen", None), getattr(sys, "_MEIPASS", None))
    try:
        sys.frozen, sys._MEIPASS = True, exe
        got = (P.carried_path("carried/PS5/leonidaloader.elf"), P.carried_path("carried/PS5/leonida"))
    finally:
        for k, v in zip(("frozen", "_MEIPASS"), had):
            if v is None:
                delattr(sys, k)
            else:
                setattr(sys, k, v)
    ok(got == (os.path.join(exe, "carried", "PS5", "leonidaloader.elf"), None),
       "path: in the exe it is the copy unpacked with it", got)


def t_rank():
    early, late = "Dec  3 2026 02:17:46", "Dec  3 2026 02:17:47"
    t = os.path.join(WORK, "facts")
    f = [P.build_facts(put(t + "1", build("0.5b", early)), CUR["ver_re"]), P.build_facts(put(t + "2", build("0.10b2", late)), CUR["ver_re"]),
         P.build_facts(put(t + "3", b"\x7fELF nothing"), CUR["ver_re"]), P.build_facts(t + "-gone", CUR["ver_re"]),
         P.build_facts(put(t + "4", build("0.5b", early, b"built Jan 10 2025 10:00:00")), CUR["ver_re"]),
         P.build_facts(put(t + "5", build("0.5b", "Foo 12 2026 10:00:00")), CUR["ver_re"])]
    ok(f == [("0.5b", 20261203021746), ("0.10b2", 20261203021747), ("", 0), ("", 0), ("0.5b", 0), ("0.5b", 0)],
       "rank: the version and the day are read out of the file - none when it says none, or two different ones", f)
    c = [P.build_cmp(("0.6b", 1), ("0.5b", 2)), P.build_cmp(("0.5b", 2), ("0.6b", 1)), P.build_cmp(("v0.5b", 2), ("0.5b", 1)),
         P.build_cmp(("0.5b", 1), ("0.5b", 2)), P.build_cmp(("0.5b", 0), ("0.5b", 2)), P.build_cmp(("", 3), ("0.5b", 2)),
         P.build_cmp(("", 0), ("0.5b", 2))]
    ok(c == [1, -1, 1, -1, 0, 1, 0], "rank: the version first; the day where it says the same or cannot tell; never a guess", c)

    def send(app, mine):
        pc = Pc(app)
        if mine is not None:
            put(pc.file(GAME + "/LeonidaLoader.elf"), mine)
        it = pc.item()
        src, ver, older = P.carried_source(pc.cfg, it)
        return ("app" if src == pc.carried("carried/PS5/leonidaloader.elf") else "mine" if src else "", ver,
                [x == P.sha256(pc.file(GAME + "/LeonidaLoader.elf")) for x in older],
                P.ours_release(pc.cfg, it, {"error": "no upstream"}))
    a = send(build("0.5b", early), None)
    ok(a[:3] == ("app", "0.5b", []) and a[3]["tag"] == "v0.5b" and a[3]["assets"][0]["name"] == "LeonidaLoader_v0.5b.elf"
       and a[3]["here"] and a[3]["carried"] and a[3]["assets"][0]["url"] == "",
       "rank: with none in the folder it is the app's, under its release's own name", a)
    a = send(build("0.5b", early), build("0.4b", late))
    ok(a[:3] == ("app", "0.5b", [True]) and a[3]["older"] and a[3]["tag"] == "v0.5b", "rank: an older copy in the folder is beaten by it", a)
    a = send(build("0.5b", late), build("0.6b", early))
    ok(a[:3] == ("mine", "0.6b", [False]) and a[3]["tag"] == "v0.6b", "rank: a newer copy of the user's own is the one that is sent", a)
    a, b = send(build("0.5b", late), build("0.5b", early)), send(build("0.5b", early), build("0.5b", late))
    ok(a[:3] == ("app", "0.5b", [True]) and b[:3] == ("mine", "0.5b", [False]), "rank: at one version the build made later wins", (a, b))
    a, b = send(build("0.5b", early), build("0.5b", early, b"somebody's own change")), send(build("0.5b", early), build("0.5b", early))
    ok(a[:3] == ("mine", "0.5b", []) and b[:3] == ("mine", "0.5b", []) and a[3]["older"] == [],
       "rank: bytes nobody can place are the user's own, and stay", (a, b))
    # A FILE PUBLISHED AGAIN UNDER THE VERSION IT HAD is called "v0.5b-2" in known-versions: that ranks above the first one on
    # a console, which reads no day
    kv = P.known_versions()
    D.stub(P, "known_versions", lambda root=None: dict(kv, **{P.hashlib.sha256(build("0.5b", late)).hexdigest(): {
        "version": "v0.5b-2", "from": "", "asset": "LeonidaLoader_v0.5b.elf"}}))
    a, b = send(build("0.5b", late), build("0.5b", early)), send(build("0.5b", late), build("0.5b", "Dec 30 2026 02:17:46"))
    ok(a[3]["tag"] == "v0.5b-2" and a[3]["assets"][0]["name"] == "LeonidaLoader_v0.5b.elf" and P.version_cmp(a[3]["tag"], "v0.5b") == 1
       and b[0] == "mine" and b[3]["tag"] == "v0.5b", "rank: the second file of one version goes by the name that says so", (a, b))
    gone = {"id": "leonidaloader", "platform": "PS5", "bundled": "carried/PS5/gone.elf", "marker": CUR["marker"]}
    rel = {"error": "no upstream"}
    ok(P.ours_release({}, gone, rel) is rel and P.ours_release({}, {"id": "x", "repo": "a/b"}, rel) is rel,
       "rank: a copy of the app without the file, and any other item, has no such release")
    pc = Pc(build("0.5b", early))
    pc.brings(build("0.1b", early))
    first, again = GAME + "/LeonidaLoader_v0.5b.elf", GAME + "/LeonidaLoader_v0.5b (1).elf"
    put(pc.file(first), build("0.5b", early))
    put(pc.file(again), build("0.5b", late))
    one = pc.item().get("path")
    put(pc.file(first), build("0.5b", "Dec 20 2026 02:17:46"))
    put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), build("0.4b", "Dec 24 2026 02:17:46"))
    two = pc.item()
    cat, _s = P.live_catalog(pc.cfg, WEB)
    ok(one == again and two.get("path") == first and not [i for i in cat["items"] if "_built" in i],
       "rank: of two files of one version in the folder the later build is the item", (one, two.get("path")))


MERGE = [  # (what, the new version's, the console's, this PC's, the file)
    ("nothing there", {"b": "", "a": ""}, {}, {}, {"b": "", "a": ""}),
    ("the console's values are kept, in the new order", {"b": "", "a": ""}, {"a": "x", "b": "y"}, {}, {"b": "y", "a": "x"}),
    ("a new text is added, empty", {"a": "", "new": "", "b": ""}, {"a": "x", "b": ""}, {}, {"a": "x", "new": "", "b": ""}),
    ("gaps are filled from this PC", {"a": "", "b": ""}, {"a": "x", "b": ""}, {"a": "mine", "b": "mine"}, {"a": "x", "b": "mine"}),
    ("a text the version has not is kept: the console's filled or not, this PC's filled", {"a": ""},
     {"a": "", "old": "kept", "other": ""}, {"older": "too", "old": "no", "e": "", "other": "mine"},
     {"a": "", "old": "kept", "other": "mine", "older": "too"}),
    ("the template's own value where nobody has one", {"_note": "n2", "a": ""}, {"_note": "", "a": ""}, None, {"_note": "n2", "a": ""}),
    ("...and the console's where it has", {"stock": "s2"}, {"stock": "s1"}, {"stock": "s0"}, {"stock": "s1"}),
    # REWRITTEN 4.0.1: a note of the makers was kept as the console had it, and v0.5b's says where v0.5b read the file.
    ("a note of the makers is the new version's, and one it has not is kept", {"_how": "n2", "a": ""}, {"_how": "n1", "_old": "n1"},
     {"_how": "n0"}, {"_how": "n2", "a": "", "_old": "n1"}),
    ("a space is a choice, not a gap", {"a": "", "b": ""}, {"a": " ", "b": None}, {"a": "x", "b": "y"}, {"a": " ", "b": "y"}),
    ("a value that is no text is kept", {"a": "", "n": ""}, {"a": 0, "n": ["x"]}, {"a": "x"}, {"a": 0, "n": ["x"]}),
    ("no list at all: the two joined, as the console has it", {}, {"z": "", "a": "x"}, {"b": "y", "a": "z", "c": ""},
     {"z": "", "a": "x", "b": "y"}),
]


def t_merge():
    bad = []
    for what, t, c, m, want in MERGE:
        keep = json.dumps([t, c, m])
        got = P.merge_filled(t, c, m)
        if got != want or list(got) != list(want) or json.dumps([t, c, m]) != keep:
            bad.append((what, got))
    ok(not bad, "merge: the table - what each side's value becomes, and in which order", bad)
    rnd, lost = random.Random(400), []
    for _i in range(600):
        t, c, m = [dict((rnd.choice("abcdefgh"), rnd.choice(["", "", "1", "2"])) for _j in range(rnd.randint(0, 7))) for _s in range(3)]
        g = P.merge_filled(t, c, m)
        if (any(v and g.get(k) != v for k, v in c.items()) or any(v and not g.get(k) for k, v in m.items())
                or not set(t) | set(c) <= set(g) or any(not v and k not in t and k not in c for k, v in g.items())
                or list(g)[:len(t)] != list(t) or P.merge_filled(t, g, m) != g):
            lost.append((t, c, m, g))
    ok(not lost, "merge: no filled value is lost, none is replaced by an empty one, and doing it twice changes nothing (600 made-up "
       "files)", lost[:1])
    ok(P._json_object(b"\xef\xbb\xbf{\"a\": 1}") == {"a": 1} and [P._json_object(b) for b in (
        b"[1]", b"{", b"", b"null", b"\xff\xfe{}", b"[" * 100000)] == [None] * 6, "merge: a BOM is no part of it, and anything but an object is none")
    odd = {"a": "\ud800", "b": "Modo dios ñ"}
    ok(json.loads(P._filled_bytes(odd).decode("utf-8")) == odd and P._filled_bytes({"b": "ñ"}) == '{\n  "b": "ñ"\n}\n'.encode("utf-8"),
       "merge: it is written as its makers write it, whatever is in it")


def t_folder():
    # ---- a PC that has none
    pc = Pc(build("0.5b"))
    it = pc.item()
    ok(it.get("have") is False and it.get("bundled") and str(it.get("path")).startswith(HOME + "/LeonidaLoader_v") and not it.get("offer")
       and it.get("version") and not it.get("local_only"),
       "folder: ...and its tile is there before that, with the version the app brings", {k: it.get(k) for k in ("have", "path", "offer", "bundled", "version", "rows")})
    good, said = P.seed_bundled(pc.cfg, it)
    ok(good and "\\" not in said and pc.tree() == sorted([HOME + "/LeonidaLoader_v0.5b.elf"] + [HOME + "/" + n for n in NOTES])
       and get(pc.file(HOME + "/LeonidaLoader_v0.5b.elf")) == build("0.5b"),
       "folder: a PC that has none gets it in a folder of its own, with everything published beside it", (good, said, pc.tree()))
    it = pc.item()
    ok(it.get("have") is True and it.get("version") == "0.5b" and it.get("path") == HOME + "/LeonidaLoader_v0.5b.elf"
       and P.seed_bundled(pc.cfg, it) == (True, "Leonida Menu is already in your folder."), "folder: ...and then it has it", it.get("path"))

    # ---- an older copy where the first version of this app said to put it: the game's own folder
    kv = P.known_versions()
    sha = lambda b: P.hashlib.sha256(b).hexdigest()                    # noqa: E731
    doc = lambda body, name: {sha(body): {"version": "v0.4b", "from": "", "asset": name}}    # noqa: E731
    two = dict((n, n.encode() + b" two") for n in DOCS)
    D.stub(P, "known_versions", lambda root=None: dict(
        kv, **dict(doc(b"of 0.4b", "CHANGELOG.txt"), **dict(x for n in two for x in doc(two[n], n).items()))))
    pc = Pc(build("0.5b"), docs=b"two")
    old = put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), build("0.4b"))
    put(pc.file(GAME + "/CHANGELOG.txt"), b"another mod's")
    put(pc.file(HOME + "/CHANGELOG.txt"), b"of 0.4b")
    put(pc.file(HOME + "/language.json"), words(**{"God mode": "Modo dios", "Old text": "viejo", "Gone": ""}))
    good, said = P.take_carried(pc.cfg, pc.item())
    ok(good and not os.path.exists(old) and get(pc.file(GAME + "/LeonidaLoader_v0.5b.elf")) == build("0.5b")
       and get(pc.file(GAME + "/CHANGELOG.txt")) == b"another mod's" and get(pc.file(HOME + "/CONFIG.md")) == b"CONFIG.md two"
       and not [t for t in pc.tree() if t.endswith((".part", ".bak"))],
       "folder: an older copy in the game's folder is replaced in place, its documents in a folder of its own", (good, said, pc.tree()))
    ok(get(pc.file(HOME + "/CHANGELOG.txt")) == b"CHANGELOG.txt two", "folder: ...and the documents are the new version's",
       get(pc.file(HOME + "/CHANGELOG.txt")))
    kept = json.loads((get(pc.file(HOME + "/language.json")) or b"{}").decode("utf-8"))
    ok(kept == {"_1_about": "a note", "God mode": "Modo dios", "Fly": "", "Old text": "viejo", "Gone": ""},
       "folder: what was filled in on this PC is kept when a new version comes in", kept)
    put(pc.file(HOME + "/CONFIG.md"), b"with a line of my own")
    put(pc.file(HOME + "/language.json"), b"{ not json")
    n = P.carried_with(pc.cfg, pc.item())
    was = get(pc.file(HOME + "/CONFIG.md"))
    pc.brings(build("0.6b"), docs=b"three")
    P.take_carried(pc.cfg, pc.item())
    ok(n == 0 and was == get(pc.file(HOME + "/CONFIG.md")) == b"with a line of my own"
       and get(pc.file(HOME + "/CHANGELOG.txt")) == b"CHANGELOG.txt three",
       "folder: ...and one with a line of the user's own stays, on the next press and with the next version",
       (n, was, get(pc.file(HOME + "/CONFIG.md")), get(pc.file(HOME + "/CHANGELOG.txt"))))
    ok(get(pc.file(HOME + "/language.json")) == b"{ not json", "folder: a file there that is no JSON is left as it is")

    # ---- the folder its makers packed, as it was unpacked: its files are there, the translation in it
    box = GAME + "/LeonidaMenu_v0.4b"
    pc = Pc(build("0.5b"), docs=b"two")
    put(pc.file(box + "/LeonidaLoader_v0.4b.elf"), build("0.4b"))
    put(pc.file(box + "/CHANGELOG.txt"), b"of 0.4b")
    put(pc.file(box + "/language.json"), words(**{"_1_about": "a note", "God mode": "Modo dios", "Dropped": ""}))
    P.take_carried(pc.cfg, pc.item())
    kept = P._json_object(get(pc.file(box + "/language.json")))
    ok(pc.tree() == sorted([box + "/LeonidaLoader_v0.5b.elf"] + [box + "/" + n for n in NOTES])
       and get(pc.file(box + "/CHANGELOG.txt")) == two["CHANGELOG.txt"]
       and kept == {"_1_about": "a note", "God mode": "Modo dios", "Fly": "", "Dropped": ""},
       "folder: the folder its makers packed is its own: what is missing goes there, and the user's translation is the one in it",
       (pc.tree(), kept))
    # ---- a translation beside the ELF in a folder with other things
    mix = "Payloads/PS5/My stuff"
    pc = Pc(build("0.5b"), docs=b"two")
    put(pc.file(mix + "/LeonidaLoader_v0.4b.elf"), build("0.4b"))
    put(pc.file(mix + "/language.json"), words(**{"God mode": "Modo dios", "Fly": ""}))
    P.take_carried(pc.cfg, pc.item())
    P.carried_with(pc.cfg, pc.item())
    kept, own = P._json_object(get(pc.file(mix + "/language.json"))), P.owner_data_file(pc.cfg, pc.item(), "language.json")
    ok(kept == {"_1_about": "a note", "God mode": "Modo dios", "Fly": ""} and own == pc.file(mix + "/language.json")
       and files_in(pc.file(mix + "/Leonida Menu")) == DOCS,
       "folder: a translation beside the ELF is the one, wherever that is: brought up to date there, with no second one",
       (kept, own, os.listdir(pc.file(mix))))

    # ---- an older copy on another drive, whose folder this app only reads
    pc = Pc(build("0.5b"), docs=b"two")
    far = os.path.join(pc.at, "far")
    put(os.path.join(far, *(HOME + "/LeonidaLoader_v0.4b.elf").split("/")), build("0.4b"))
    mine = put(os.path.join(far, *(HOME + "/language.json").split("/")), words(**{"God mode": "Modo dios"}))
    D.stub(P, "_root_path", lambda cfg, rid: far)
    D.stub(P, "_still_the_scanned", lambda p, it: True)
    it = dict(pc.item(), path=HOME + "/LeonidaLoader_v0.4b.elf", root_id="far", have=True, version="0.4b")
    n = P.carried_with(pc.cfg, it, sha=sha(build("0.5b")))
    good, said = P.take_carried(pc.cfg, it)
    ok(n == 0 and good and sorted(os.listdir(os.path.dirname(mine))) == ["LeonidaLoader_v0.4b.elf", "language.json"]
       and get(mine) == words(**{"God mode": "Modo dios"}) and len(pc.tree()) == 1 + len(NOTES)
       and P._json_object(get(pc.file(HOME + "/language.json"))) == {"_1_about": "a note", "God mode": "Modo dios", "Fly": ""},
       "folder: an older copy on another drive stays as it is, and its translation comes along", (n, good, said, pc.tree()))

    # ---- two presses at once, each with the row it read before the other was done
    copy, inside, most = P._copy_here, [], []

    def slow(*a, **k):
        inside.append(1)
        got = copy(*a, **k)
        time.sleep(0.3)                                  # (time enough for the other press to come in, if it may)
        most.append(len(inside))
        inside.pop()
        return got
    D.stub(P, "_copy_here", slow)
    pc = Pc(build("0.5b"))
    put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), build("0.4b"))
    it, out = pc.item(), [None, None]
    th = [threading.Thread(target=lambda i=i: out.__setitem__(i, P.take_carried(pc.cfg, it))) for i in (0, 1)]
    for t in th:
        t.start()
    for t in th:
        t.join(60)
    D.stub(P, "_copy_here", copy)
    ok(out == [(True, "Leonida Menu is in your folder.")] * 2 and most == [1, 1]
       and [t for t in pc.tree() if "Loader" in t] == [GAME + "/LeonidaLoader_v0.5b.elf"]
       and get(pc.file(GAME + "/LeonidaLoader_v0.5b.elf")) == build("0.5b"),
       "folder: two presses at once: both say it is there, and there is one", (out, most, pc.tree()))

    # ---- the user's own newer copy, with the documents of its own version
    pc = Pc(build("0.5b"))
    put(pc.file(GAME + "/LeonidaMenu_v0.6b/LeonidaLoader_v0.6b.elf"), build("0.6b"))
    put(pc.file(GAME + "/LeonidaMenu_v0.6b/CHANGELOG.txt"), b"of 0.6b")
    was = pc.tree()
    good, said = P.take_carried(pc.cfg, pc.item())
    ok(good and P.carried_with(pc.cfg, pc.item(), refresh=True) == 0 and pc.tree() == was
       and get(pc.file(GAME + "/LeonidaMenu_v0.6b/CHANGELOG.txt")) == b"of 0.6b",
       "folder: a newer copy of the user's own gets no documents of an older version", (good, said, pc.tree()))
    # ---- the same bytes already there, without their documents: put beside it at the next press
    pc = Pc(build("0.5b"))
    put(pc.file(GAME + "/LeonidaLoader_v0.5b.elf"), build("0.5b"))
    ok(P.carried_with(pc.cfg, pc.item()) == len(NOTES) and files_in(pc.file(HOME)) == NOTES,
       "folder: a copy put there by hand gets the files published beside it too", pc.tree())
    # ---- what the user's own server writes there, and changed in it, is theirs
    put(pc.file(HOME + "/LeonidaWebServer/webrender.token"), b"secret")
    put(pc.file(HOME + "/LeonidaWebServer/server.mjs"), b"with a line of my own")
    os.remove(pc.file(HOME + "/LeonidaWebServer/README.txt"))
    os.remove(pc.file(HOME + "/TRANSLATING.md"))
    real = os.replace

    def locked(a, b):
        if b.endswith("README.txt"):
            raise PermissionError(13, "open in another program", b)
        return real(a, b)
    D.stub(P, "os", types.SimpleNamespace(**dict(vars(os), replace=locked)))
    n = P.carried_with(pc.cfg, pc.item())
    D.stub(P, "os", os)
    ok(n == 1 and get(pc.file(HOME + "/TRANSLATING.md")) == b"TRANSLATING.md of the app's version",
       "folder: one that is open in another program keeps no other from coming", (n, pc.tree()))
    n = P.carried_with(pc.cfg, pc.item(), refresh=True)
    ok(n == 1 and get(pc.file(HOME + "/LeonidaWebServer/server.mjs")) == b"with a line of my own"
       and get(pc.file(HOME + "/LeonidaWebServer/webrender.token")) == b"secret" and len(files_in(pc.file(HOME))) == len(NOTES) + 1,
       "folder: ...and in a folder that came with it what the user changed, or their server wrote, stays", (n, pc.tree()))


def t_console():
    pc = Pc(build("0.5b"), words(**{"_1_about": "a note", "God mode": "", "New": "", "Fly": ""}))
    it = pc.item()

    def send(files, mine=None, force=False, dry=False):
        p = pc.file(HOME + "/language.json")
        if os.path.exists(p):
            os.remove(p)
        if mine is not None:
            put(p, mine)
        b = Console(files=files)
        res = P.send_data_files(b, pc.cfg, pc.item(), force=force, dry_run=dry)
        doc = b.files.get(DEST)
        try:
            doc = json.loads(doc.decode("utf-8"))
        except (ValueError, AttributeError):
            pass
        return res[0], res[2], doc, res[1], b
    put(pc.file(HOME + "/LeonidaLoader_v0.5b.elf"), build("0.5b"))
    a = send({"/data/x": b""})
    ok(a[:3] == (True, 1, {"_1_about": "a note", "God mode": "", "New": "", "Fly": ""}) and "Its language.json is on the console now" in a[3]
       and a[4].files[DEST] == get(pc.carried("carried/PS5/leonida/language.json")),
       "console: with none there the release's empty one is put there, byte for byte", a[:4])
    a = send({"/data/x": b""}, words(**{"God mode": "Modo dios"}))
    ok(a[:3] == (True, 1, {"_1_about": "a note", "God mode": "Modo dios", "New": "", "Fly": ""}) and "Your language.json" in a[3],
       "console: ...or the one filled in on this PC, with every text of this version", a[:4])
    there = words(**{"Fly": "Volar", "God mode": "", "Old": "viejo"})
    full = {"_1_about": "a note", "God mode": "Modo dios", "New": "", "Fly": "Volar", "Old": "viejo"}
    a = send({DEST: there}, words(**{"Fly": "otra cosa", "God mode": "Modo dios"}))
    b = send({DEST: there}, words(**{"Fly": "otra cosa", "God mode": "Modo dios"}), force=True)
    ok(a[:3] == (True, 1, full) and b[:3] == (True, 1, full),
       "console: a filled-in file is never replaced - not on Send again either: its values stay, gaps are filled, new texts are added", (a[:4], b[:4]))
    six = {"God mode": "Modo dios", "Text of 0.6": "", "Another": "", "Fly": ""}
    a = send({DEST: words(**six)})
    ok(a[2] == dict(six, **{"_1_about": "a note", "New": ""}), "console: a Run of an older copy takes no text out of a newer version's file",
       a[:4])
    a = send({DEST: P._filled_bytes(full)}, words(**{"God mode": "x"}))
    b = send({DEST: json.dumps(dict(reversed(list(full.items())))).encode()})
    c = send({DEST: P._filled_bytes(dict(full, **{"a text of a newer version": ""}))})
    ok(a[:2] == (True, 0) and not a[4].writes and a[3] == "" and b[:2] == (True, 0) and not b[4].writes
       and c[:2] == (True, 0) and not c[4].writes,
       "console: nothing is written when nothing changed, however the file is laid out", (a[:4], b[:4], c[:4]))
    a, b = send({DEST: b"{ \"God mode\": \"Modo dios\", }"}, force=True), send({DEST: b"[]"})
    ok(a[:2] == (False, 0) and not a[4].writes and "not valid JSON" in a[3] and not b[4].writes,
       "console: a file that cannot be read as one is left alone, and that is said", (a[:4], b[:4]))
    a = send({DEST: there}, b"{ broken")
    ok(a[0] is False and a[1] == 1 and a[2]["Fly"] == "Volar" and "New" in a[2] and "was not used" in a[3],
       "console: a broken one on this PC is said and changes nothing of the console's", a[:4])
    a = send({DEST: there}, dry=True)
    ok(a[1] == 0 and not a[4].writes and not a[4].dirs, "console: a dry run writes nothing", a[:4])
    b = Console(files={})
    b.silent = True
    a = P.send_data_files(b, pc.cfg, pc.item())
    ok(a[0] is False and not b.writes and "did not answer" in a[1], "console: one that does not answer is not written to", a)
    a = send({DEST: there})
    # (4.0.3: and v0.7.1's folder for its Lua plugins, which its README says to copy mods into)
    ok(a[4].dirs == ["/data/leonida/lang", "/data/leonida/player", "/data/leonida/plugins/lua4u"],
       "console: the folders for the user's own files are made", a[4].dirs)
    # A COPY OF THE USER'S OWN has a list of texts of its own, or none.
    os.remove(pc.file(HOME + "/LeonidaLoader_v0.5b.elf"))
    put(pc.file(HOME + "/LeonidaLoader_v0.6b.elf"), build("0.6b"))
    six = words(**{"God mode": "Modo dios", "Text of 0.6": ""})
    a, b = send({DEST: six}), send({"/data/x": b""})
    c = send({DEST: words(**{"God mode": "Modo dios"})}, words(**{"Text of 0.6": "", "God mode": ""}))
    ok(a[:2] == (True, 0) and not a[4].writes and b[:2] == (True, 1) and list(c[2]) == ["Text of 0.6", "God mode"] and c[2]["God mode"] == "Modo dios",
       "console: the texts of a copy of the user's own are its own file's - the app's older list is only better than no file", (a[:4], b[:4], c[:4]))
    mine = {"_1_about": "a note", "God mode": "", "New": "", "Fly": ""}
    a, b = send({DEST: six}, words(**mine)), send({DEST: six}, words(**dict(mine, Fly="Volar", Old="viejo")))
    ok(a[:2] == (True, 0) and not a[4].writes and b[2] == {"God mode": "Modo dios", "Text of 0.6": "", "Fly": "Volar", "Old": "viejo"},
       "console: ...and the file this app put on this PC is not its list, translated or not - what is translated in it goes in", (a[:4], b[:4]))
    ok(P._merges(it, "LANGUAGE.JSON") and not P._merges(it, "CONFIG.md"), "console: only the file the catalogue says is merged is")


def t_moved():
    pc = Pc(build("0.6"), words(**{"_2_how": "copy it to lang", "God mode": "", "New": "", "Fly": ""}))
    put(pc.file(HOME + "/LeonidaLoader_v0.6.elf"), build("0.6"))

    def send(files, mine=None, ver="4.0.1", garbles=False, silent=False, dry=False, keeps=True, remember=None, ago=60, says=None,
             shop=""):
        p = pc.file(HOME + "/language.json")
        if os.path.exists(p):
            os.remove(p)
        if mine is not None:
            put(p, mine)
        b = Console(files=dict({"/data/x": b""}, **files))
        b.ver, b.garbles, b.silent = ver, garbles, silent
        if remember is not None:
            remembers(b, remember, ago, says)
        if not keeps:                                    # (one that does not take a file kept aside)
            def write(path, data, timeout=0, size=None, b=b, real=b.fs_write):
                if re.search(r"\.old\d*$", path):
                    b.writes.append((path, None))
                    return False
                return real(path, data, timeout=timeout, size=size)
            b.fs_write = write
        res = P.send_data_files(b, pc.cfg, pc.item(), dry_run=dry, **({"shop": shop} if shop else {}))
        return P._json_object(b.files.get(DEST) or b""), WAS in b.files, res, b
    was = words(**{"_2_how": "copy it to the old place", "God mode": "Modo dios", "Fly": "", "Dropped": "viejo", "Never filled": ""})
    a = send({WAS: was}, words(**{"Fly": "Volar", "God mode": "otra cosa"}))
    ok(a[0] == {"_2_how": "copy it to lang", "God mode": "Modo dios", "New": "", "Fly": "Volar", "Dropped": "viejo"} and not a[1]
       and a[2][:1] + a[2][2:] == (True, 1) and "what it had filled in was kept" in a[2][1],
       "moved: a translation from an earlier version comes along into the new place, with the new texts - and the old file goes", (a[0], a[2], a[3].writes))
    # REWRITTEN 4.0.1: the new place's text stood here. The menu itself moves a file in the old place over the one in the new
    # place and keeps that one as <name>.old - so the old place's text wins, the menu's way, whether a PC or the menu goes first.
    now, short = words(**{"_2_how": "copy it to lang", "God mode": "Dios", "New": "Nuevo", "Fly": ""}), words(**{"God mode": "Dios"})
    a = send({WAS: was, DEST: now})
    b = send({WAS: was, DEST: short, DEST + ".old": b"an older one"})
    ok(a[0] == {"_2_how": "copy it to lang", "God mode": "Modo dios", "New": "Nuevo", "Fly": "", "Dropped": "viejo"} and not a[1]
       and b[0]["God mode"] == "Modo dios" and not b[1] and "kept beside it as language.json.old" in a[2][1],
       "moved: ...and where both have a text the old place's wins, as the menu itself does it - the new place's other texts stay",
       (a[0], b[0], a[2]))
    ok(a[3].files.get(DEST + ".old") == now and b[3].files.get(DEST + ".old1") == short and b[3].files[DEST + ".old"] == b"an older one"
       and [w[0] for w in a[3].writes] == [DEST + ".old", DEST],
       "moved: ...and the new place's file is kept beside it first, under the name the menu gives it - nothing there is written over",
       (sorted(a[3].files), sorted(b[3].files), a[3].writes))
    c = send({WAS: was, DEST: now}, keeps=False)
    ok(c[1] and c[3].files[DEST] == now and [w[0] for w in c[3].writes] == [DEST + ".old"] and c[2][0] is False
       and "nothing was changed" in c[2][1], "moved: ...and when it cannot be kept, nothing is written over it", (c[2], c[3].writes))
    a = send({WAS: words(**{"Fly": "Volar"}), DEST: now})
    ok(a[0] == {"_2_how": "copy it to lang", "God mode": "Dios", "New": "Nuevo", "Fly": "Volar"} and DEST + ".old" not in a[3].files
       and not a[1] and "kept beside" not in a[2][1],
       "moved: ...where the new place has a gap the old place fills, nothing of it is replaced, and none is kept", (a[2], sorted(a[3].files)))
    full = words(**{"_2_how": "copy it to lang", "God mode": "Dios", "New": "Nuevo", "Fly": "Volar"})
    a = send({WAS: words(**{"_2_how": "old", "God mode": "", "Fly": ""}), DEST: full})
    ok(a[3].files[DEST] == full and not a[1] and not a[3].writes and a[2] == (True, "", 0),
       "moved: an empty one in the old place goes, and the filled one in the new place is not touched", (a[2], a[3].writes))
    a, b = send({WAS: was}, garbles=True), send({WAS: was}, dry=True)
    c = Console(files={WAS: was})
    c.fs_write = lambda *x, **k: False
    P.send_data_files(c, pc.cfg, pc.item())
    ok(a[1] and not a[3].gone and b[1] and not b[3].writes and not b[3].gone and WAS in c.files and not c.gone,
       "moved: the old file stays until the new one is there: not written, or not what was written, and it is not removed", (a[3].gone, b[3].writes))
    a, b = send({WAS: b"{ \"God mode\": \"Modo dios\", }"}), send({WAS: b"{ broken", DEST: full})
    ok(not a[3].writes and a[1] and a[2][0] is False and "not valid JSON" in a[2][1] and not b[3].writes and b[1],
       "moved: an old file that is no JSON leaves both as they are, and that is said", (a[2], a[3].writes, b[3].writes))
    # REWRITTEN 4.0.1: such a shop had the whole file written to both places. It makes an empty one in the old place again
    # whenever the menu has moved the last one away, so it is sent none of it - its shop is updated first (moved_refusal).
    got = [send({WAS: was}, ver="4.0.0"), send({WAS: words(**{"God mode": ""}), DEST: full}, ver="4.0.0"), send({DEST: full}, ver="3.99.5"),
           send({WAS: was}, ver="")]
    ok(all(not x[3].writes and not x[3].gone and x[2][0] is False and x[2][2] == 0
           and "Update PKG MUTANT SHOP on the PS5 first" in x[2][1] for x in got)
       and got[0][3].files[WAS] == was and got[1][3].files[DEST] == full,
       "moved: a shop from before 4.0.1 is sent none of it, and told to be updated first - nor one that does not say which it is",
       [(x[2], x[3].writes) for x in got])
    # A SHOP UPDATED A MINUTE AGO: what its bridge remembers is the one it replaced (Ps5Bridge.SHOP_VER_TTL), while the press
    # has read the new one from the console itself. Asked once more it is the new one - and one that is old stays old.
    a, b, c = send({WAS: was}, remember="4.0.0"), send({WAS: was}, ver="4.0.0", remember="4.0.0"), send({WAS: was}, remember="4.0.1")
    ok(a[0] and a[0].get("God mode") == "Modo dios" and not a[1] and a[2][0] is True and "Update PKG" not in a[2][1]
       and a[3].health == ["/api/health"] and not b[3].writes and b[1] and b[2][0] is False
       and "Update PKG MUTANT SHOP on the PS5 first" in b[2][1] and b[3].health == ["/api/health"]
       and c[0] and not c[1] and c[3].health == [],
       "moved: a shop updated a minute ago is asked once more, not taken for the one it replaced - its translation comes along",
       [(x[2], x[3].writes, x[3].health) for x in (a, b, c)])
    # ...AND ONE ASKED A FEW SECONDS BEFORE IT WAS UPDATED (the write of the shop's own new ELF asks once the two minutes are
    # over): the bridge asks no more often than every 15 s, and the translation's press comes inside them.
    a, b = send({WAS: was}, remember="4.0.0", ago=5), send({WAS: was}, ver="4.0.0", remember="4.0.0", ago=5)
    ok(a[0] and a[0].get("God mode") == "Modo dios" and not a[1] and a[2][0] is True and "Update PKG" not in a[2][1]
       and a[3].health == ["/api/health"] and not b[3].writes and b[1] and b[2][0] is False
       and "Update PKG MUTANT SHOP on the PS5 first" in b[2][1] and b[3].health == ["/api/health"],
       "moved: ...and one asked a few seconds before it was updated is asked again too, not held back for 15 s",
       [(x[2], x[3].writes, x[3].health) for x in (a, b)])
    # THE VERSION A PRESS READ FROM THE CONSOLE ITSELF (send_data_files `shop`, which moved_refusal let through) is the one
    # judged: the bridge is not asked, so a /api/health that fails right then, or still names the one it replaced, takes
    # nothing away. An older one stays refused - and with none given the bridge's answer is all there is.
    a = send({WAS: was}, remember="4.0.0", says=OSError("timed out"), shop="4.0.1")
    b = send({WAS: was}, remember="4.0.0", says="4.0.0", shop="4.0.1")
    c = send({WAS: was}, ver="4.0.0", remember="4.0.0", says="4.0.1", shop="4.0.0")
    d = send({WAS: was}, remember="4.0.0", says=OSError("timed out"))
    ok(all(x[0] and x[0].get("God mode") == "Modo dios" and not x[1] and x[2][0] is True and "Update PKG" not in x[2][1]
           and x[3].health == [] for x in (a, b))
       and all(not x[3].writes and not x[3].gone and x[1] and x[2][0] is False and x[2][2] == 0
               and "Update PKG MUTANT SHOP on the PS5 first" in x[2][1] for x in (c, d))
       and c[3].health == [] and d[3].health == ["/api/health"],
       "moved: the version the press read from the console itself is the one judged",
       [(x[2], x[3].writes, x[3].health) for x in (a, b, c, d)])
    a, b = send({DEST: full}), send({})
    ok(not a[1] and not a[3].writes and not b[1] and [w[0] for w in b[3].writes] == [DEST],
       "moved: nothing is written to the old place of a shop that knows the new one", (a[3].writes, b[3].writes))
    a = send({WAS: was}, silent=True)
    ok(a[1] and not a[3].writes and a[2][0] is False, "moved: a console that does not answer keeps its file", a[2])


def t_server():
    pc = Pc(build("0.6"))
    put(pc.file(HOME + "/LeonidaLoader_v0.6.elf"), build("0.6"))
    to, at = "/data/leonida/webrender.cfg", HOME + "/LeonidaWebServer/webrender.cfg"
    cfg = lambda host, token="a" * 24: ("host=%s\nport=9050\ntoken=%s\n" % (host, token)).encode()   # noqa: E731

    def send(mine, there=None, force=False, where=at):
        put(pc.file(where), mine)
        b = Console(files=dict({DEST: pc_lang}, **({to: there} if there is not None else {})))
        res = P.send_data_files(b, pc.cfg, pc.item(), force=force)
        os.remove(pc.file(where))
        return b.files.get(to), res[1], [w[0] for w in b.writes], res[0]
    pc_lang = get(pc.carried("carried/PS5/leonida/language.json"))
    P.carried_with(pc.cfg, pc.item())
    one, two = cfg("192.0.2.10"), cfg("192.0.2.77")
    a = send(one)
    os.rename(pc.file(HOME + "/LeonidaLoader_v0.6.elf"), pc.file(GAME + "/LeonidaLoader_v0.6.elf"))
    b = send(one), send(one, where=GAME + "/LeonidaWebServer/webrender.cfg")
    ok(a == (one, "Your webrender.cfg is on the console.", [to], True) == b[0] == b[1],
       "server: its settings file goes to the console, from its folder beside the payload", (a, b))
    a, b = send(one, one), send(two, one)
    ok(a == (one, "", [], True), "server: ...once, and not a word about it afterwards", a)
    ok(b == (two, "Your webrender.cfg is on the console.", [to], True),
       "server: ...and the same server's at its new address goes over the older one, with no second press", b)
    other = cfg("192.0.2.10", "b" * 24)
    a, b = send(one, other), send(one, other, force=True)
    ok(a[0] == other and not a[2] and "send again to replace it" in a[1] and b[0] == one,
       "server: another server's file is replaced on Send again alone", (a, b))
    a = [send(x) for x in (b"host=192.0.2.10\nport=9050\n", b"", b"host=\nport=9050\ntoken=%s\n" % (b"a" * 24))]
    ok(all(x[0] is None and not x[2] and "not complete" in x[1] for x in a), "server: one that lacks a line is not sent, and that is said", a)
    b = Console(files={DEST: pc_lang, to: other})
    res = P.send_data_files(b, pc.cfg, pc.item())
    ok(b.files[to] == other and not b.writes and res == (True, "", 0), "server: with none on this PC the console's is left alone", res)


class Rig(object):
    """A PC with a console, and no network: what a lane asked for is in `asked`."""

    def __init__(self, pc, slot=None, pb=None, live=(), shop="4.0.1"):
        self.pc = pc
        self.srv = D.make_server()
        self.srv.cfg = dict(D.CFG, payloads=pc.cfg["payloads"])
        self.b = self.srv.fleet.bridges["ps5"] = Console(self.srv.fleet.consoles[0])
        self.b.ver = shop
        # REWRITTEN 4.0.0: what the menu needs is started before it now (tools/test_press.py has that), so here it runs.
        st = {"live": ["ps5debug-ng.elf"] + list(live), "live_asked": ["leonidaloader", "ps5debug-ng"], "have": [], "pm": []}
        if slot:
            st["pm"] = [{"n": "leonidaloader", "slot": "leonidaloader", "f": "LeonidaLoader.elf", "layout": 2, "primary": True,
                         "s": 1, "m": 1, "sha": slot[0], "rv": slot[1], "vf": "known" if slot[1] else ""}]
        if pb:
            st["have"] = [{"n": (pb + ("leonidaloader.elf",))[2], "s": 1, "m": 1, "v": pb[1], "sha": pb[0], "rv": pb[1], "vf": "known"}]
        D.ANSWERS.clear()
        # REWRITTEN 4.0.1: the stand-ins' 3.99.5 shop stood here. Nothing of the menu goes to a shop older than 4.0.1 since its
        # translation moved (payloads.moved_refusal) - that one has its own checks below.
        D.ANSWERS["10.250.0.5"] = D.api2_answer("PS5", "cid5", st, shop_version=shop)
        self.asked, self.applied, self.learned, self.tags = [], [], [], []
        D.stub(P, "console_state", D.fake_console_state)
        D.stub(P, "console_record", lambda *a, **k: True)
        D.stub(P, "github_latest", lambda repo, **k: self.asked.append(repo) or {"error": "unreachable", "error_code": "unreachable"})
        D.stub(P, "direct_latest", lambda it, **k: self.asked.append(it.get("id")) or {"error": "unreachable", "error_code": "unreachable"})
        D.stub(P, "fetch_file", lambda url, part, **k: self.asked.append(url) or (False, 0, {"code": "unreachable", "sentence": "no network"}))
        D.stub(P, "remember_version", lambda it, tag, repo, name, root=None: self.learned.append((it.get("sha256"), tag, repo)) or True)
        D.stub(P, "console_apply", self.apply)
        self.h = S._DetachedHandler(self.srv)
        self.h.path = "/api/payloads?console=ps5"

    def apply(self, ip, name, **k):
        self.applied.append(k.get("sha"))
        self.tags.append(k.get("tag"))
        return 200, {"ok": True, "staged": "/data/pldmgr/payloads/local/leonidaloader/LeonidaLoader.elf", "restart": "skipped"}

    def row(self, console="ps5"):
        rows = D._doc(self.h._payloads_updates({"console": [console]} if console else {})).get("items") or []
        hit = [r for r in rows if r["id"] == "leonidaloader"]
        return hit[0] if hit else {}

    def act(self, what, **more):
        return D._doc(self.h._payloads_act(what, dict({"id": "leonidaloader", "platform": "PS5", "console": "ps5"}, **more)))

    def ours_asked(self):
        """What was asked of the network for THIS item: nothing has a name for it but its own."""
        return [a for a in self.asked if "leonida" in str(a).lower() or not a]


def t_lanes():
    real_copy = P._copy_here
    five, four, six = build("0.5b"), build("0.4b"), build("0.6b")
    sha = lambda b: P.hashlib.sha256(b).hexdigest()                    # noqa: E731
    said = lambda r: {k: r.get(k) for k in ("tag", "newer", "have", "why", "error", "have_from")}    # noqa: E731

    # ---- the rows
    pc = Pc(five)
    put(pc.file(GAME + "/LeonidaLoader_v0.5b.elf"), five)
    r = Rig(pc, slot=(sha(four), "v0.4b")).row()
    ok(r.get("tag") == "v0.5b" and r.get("newer") is True and r.get("have") == "v0.4b" and not r.get("error") and not r.get("why"),
       "lanes: a console with an older copy gets an ordinary row", said(r))
    r = Rig(pc, slot=(sha(five), "v0.5b")).row()
    ok(r.get("tag") == "v0.5b" and not r.get("newer"), "lanes: ...and one with the app's is current", said(r))
    r = Rig(pc, slot=(sha(six), "v0.6b")).row()
    ok(not r.get("newer"), "lanes: ...and so is one with a newer one than the app's", said(r))
    r = Rig(pc).row("")
    ok(r.get("tag") == "v0.5b" and not r.get("newer") and r.get("have"), "lanes: this PC's own copy is current", said(r))
    put(pc.file(GAME + "/LeonidaLoader_v0.6b.elf"), six)
    r = Rig(pc, slot=(sha(five), "v0.5b")).row()
    ok(r.get("tag") == "v0.6b" and r.get("newer") is True, "lanes: a newer copy of the user's own is what the console is offered", said(r))
    # one version, two builds
    late = build("0.5b", "Dec  4 2026 10:00:00")
    pc = Pc(late)
    put(pc.file(GAME + "/LeonidaLoader_v0.5b.elf"), five)
    r, q = Rig(pc).row(""), Rig(pc, slot=(sha(five), "v0.5b")).row()
    ok(r.get("newer") is True and r.get("why") == "republished" and q.get("newer") is True and q.get("why") == "republished",
       "lanes: the same version published again is offered over the build this PC knows to be the earlier one", (said(r), said(q)))
    q = Rig(pc, slot=(sha(build("0.5b", "Dec 30 2026 10:00:00")), "v0.5b")).row()
    ok(q.get("tag") == "v0.5b" and not q.get("newer") and q.get("why") != "republished", "lanes: ...and not for bytes this PC cannot place", said(q))

    # ---- one press
    pc = Pc(five)
    old = put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
    rig = Rig(pc)
    d = D._doc(rig.h._payloads_update({"id": "leonidaloader", "platform": "PS5"}))
    ok(d.get("ok") is True and d.get("tag") == "v0.5b" and not os.path.exists(old) and get(pc.file(GAME + "/LeonidaLoader_v0.5b.elf")) == five
       and os.path.isfile(pc.file(HOME + "/language.json")) and not rig.asked and "ownloaded" not in json.dumps(d),
       "lanes: one press brings the folder up to date, and fetches nothing", (d, pc.tree(), rig.asked))
    ok(not [x for x in rig.learned if x[0] == sha(five)], "lanes: ...and no project's name is written for those bytes", rig.learned)
    d = D._doc(rig.h._payloads_update({"id": "leonidaloader", "platform": "PS5", "_job": 1, "deliver": 1}))
    ok(d.get("ok") is True and d.get("skipped") is True and not rig.asked, "lanes: a second one copies nothing again", d)
    pc = Pc(five)
    rig = Rig(pc)
    d = D._doc(rig.h._payloads_get({"id": "leonidaloader", "platform": "PS5", "_job": 1, "deliver": 1}))
    ok(d.get("ok") is True and pc.tree() == sorted([HOME + "/LeonidaLoader_v0.5b.elf"] + [HOME + "/" + n for n in NOTES]) and not rig.asked
       and d.get("message") == "Leonida Menu v0.5b is in your folder." and "ownloaded" not in json.dumps(d),
       "lanes: Get more puts it there under its own name, with its documents", (d, pc.tree()))
    gone = Pc(five)
    os.remove(gone.carried("carried/PS5/leonidaloader.elf"))
    rig = Rig(gone)
    d = D._doc(rig.h._payloads_update({"id": "leonidaloader", "platform": "PS5"}))
    ok(d.get("error_code") == "no-upstream" and not rig.row(), "lanes: a copy of the app without the file says there is none, and shows no row", d)

    # ---- what is sent
    for what in ("run", "send"):
        pc = Pc(five)
        put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
        rig = Rig(pc, slot=(sha(four), "v0.4b"))
        d = rig.act(what)
        ok(d.get("ok") is True and rig.applied == [sha(five)] and rig.b.files.get("/data/pkg-mutant-shop/payloads/leonidaloader.elf") == five
           and rig.b.pm.loaded and DEST in rig.b.files and "/data/leonida/player" in rig.b.dirs and not rig.asked,
           "lanes: a %s from a PC with an older copy sends the app's, with its file and folder, and starts it" % what.capitalize(),
           (d, rig.applied, sorted(rig.b.files), rig.b.dirs))
    pc = Pc(five)
    rig = Rig(pc)
    d = rig.act("send")
    ok(d.get("ok") is True and rig.applied == [sha(five)] and HOME + "/LeonidaLoader_v0.5b.elf" in pc.tree() and not rig.asked,
       "lanes: a Send from a PC with none takes the app's first", (d, rig.applied, pc.tree()))
    pc = Pc(five)
    rig = Rig(pc, pb=(sha(five), "v0.5b"))
    D.stub(P, "console_load", lambda b, it, timeout=60: {"ok": True})
    d = rig.act("run")
    ok(d.get("ok") is True and not rig.applied and not pc.tree(), "lanes: a Run of the copy the console's own build brought copies nothing", (d, pc.tree()))
    pc = Pc(five)
    put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
    rig = Rig(pc, slot=(sha(four), "v0.4b"))
    d = D._doc(rig.h._payloads_deliver({"id": "leonidaloader", "platform": "PS5", "console": "ps5", "mode": "update"}))
    ok(d.get("ok") is True and rig.applied == [sha(five)] and "data" in [s.get("k") for s in d.get("steps") or []] and DEST in rig.b.files
       and not rig.b.pm.loaded, "lanes: ...and so does a delivery, which starts nothing", (d, rig.applied))
    pc = Pc(five)
    put(pc.file(GAME + "/LeonidaLoader_v0.6b.elf"), six)
    rig = Rig(pc, slot=(sha(five), "v0.5b"))
    d = rig.act("send")
    ok(d.get("ok") is True and rig.applied == [sha(six)], "lanes: ...and a newer copy of the user's own goes as it is", (d, rig.applied))

    # ---- a folder another mod shares, whatever it is called
    pc = Pc(five)
    other = {"CHANGELOG.txt": b"another mod's changelog, and my notes", "CONFIG.md": b"another mod's settings",
             "language.json": words(**{"menu.title": "Otro mod", "menu.exit": "Salir", "Fly": ""})}
    put(pc.file("Game Mods/PS5/GTA VI/LeonidaLoader_v0.4b.elf"), four)
    for n, body in other.items():
        put(pc.file("Game Mods/PS5/GTA VI/" + n), body)
    rig = Rig(pc, slot=(sha(four), "v0.4b"))
    d = rig.act("run")
    there = P._json_object(rig.b.files.get(DEST))
    ok(d.get("ok") is True and all(get(pc.file("Game Mods/PS5/GTA VI/" + n)) == body for n, body in other.items())
       and files_in(pc.file("Game Mods/PS5/GTA VI/Leonida Menu")) == NOTES and "menu.title" not in (there or {"menu.title": 1}),
       "lanes: another mod's files in the same folder are nobody's to touch, nor its language.json to send", (d, there, pc.tree()))

    # ---- the folder cannot take the newer copy: the older file is open in another program, the drive is full
    D.stub(P, "_copy_here", lambda src, part, digest, progress=None, cancel=None: (False, 0, {
        "code": "write-failed", "sentence": "Could not copy it into the folder (PermissionError)."}))
    got = []
    for what, slot in (("send", four), ("run", five), ("run", None), ("deliver", four)):
        pc = Pc(five)
        put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
        rig = Rig(pc, slot=slot and (sha(slot), "v0.4b" if slot is four else "v0.5b"))
        d = rig.act(what) if what != "deliver" else D._doc(rig.h._payloads_deliver(
            {"id": "leonidaloader", "platform": "PS5", "console": "ps5", "mode": "update"}))
        got.append((what, d.get("ok"), rig.applied, get(pc.file(GAME + "/LeonidaLoader_v0.4b.elf")) == four))
    # REWRITTEN 4.0.0: a Run on a console that has these very bytes starts them there, and sends nothing.
    ok([g[1:] for g in got] == [(True, [] if i == 1 else [sha(five)], True) for i in range(4)],
       "lanes: a folder that cannot take the newer copy sends it out of the app: Send, Run and a delivery", got)
    press = {"id": "leonidaloader", "platform": "PS5", "_job": 1, "deliver": 1}
    pc = Pc(five)
    put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
    u, g = D._doc(Rig(pc).h._payloads_update(dict(press))), D._doc(Rig(Pc(five)).h._payloads_get(dict(press)))
    ok(all(x.get("ok") is True and x.get("skipped") is True and x.get("tag") == "v0.5b" for x in (u, g)),
       "lanes: ...and an Update or a Get that delivers goes on to the console", (u, g))
    # ...AS THE QUEUE'S FETCH LANE DELIVERS IT (4.0.4): the whole Update press - the real _payloads_update run
    # by the queue's _run_fetch, whose delivery carries its download's tag and sha256 (the sha256 of the folder's older file,
    # which _pl_copy_answer hashes) - sends the app's copy under its own release, to a console with the older one and to one
    # that runs the app's already, and nothing is offered again after it. (The checks above call the delivery with no tag
    # and no sha256, a body that lane never makes: 4.0.4 delivered the folder's v0.4b under the tag v0.5b here, over a v0.5b
    # too, and its row then read "republished" for ever.)
    got = []
    for slot in (four, five):
        pc = Pc(five)
        put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
        rig = Rig(pc, slot=(sha(slot), "v0.4b" if slot is four else "v0.5b"))
        sent = []
        D.stub(P, "ask_peer", lambda p, what, body, timeout=900, rig=rig, sent=sent: (
            sent.append(dict(body)) or D._doc(rig.h._payloads_deliver(dict(body)))))
        d = D._doc(rig.h._payloads_update({"id": "leonidaloader", "platform": "PS5", "async": 1, "deliver": 1,
                                           "console": "ps5", "confirm": 1, "from": "updates"}))
        if d.get("job_id"):
            rig.srv.queue._run_fetch(rig.srv.queue.tasks[d["job_id"]])
        # (what that console then says of its copy: those bytes, under the name the delivery gave them)
        after = Rig(pc, slot=(rig.applied[-1], "v" + rig.tags[-1].lstrip("vV")) if rig.applied else None).row()
        got.append((len(sent), [b.get("tag") for b in sent], rig.applied, rig.tags, after.get("newer"), after.get("why"),
                    get(pc.file(GAME + "/LeonidaLoader_v0.4b.elf")) == four))
    ok([g[:7] for g in got] == [(1, ["v0.5b"], [sha(five)], ["v0.5b"], False, "", True)] * 2,
       "lanes: ...and so does an Update the queue's fetch lane delivers, with the tag and the sha256 of its download", got)
    pc = Pc(five)
    put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
    rig = Rig(pc, slot=(sha(four), "v0.4b"))
    d = D._doc(rig.h._payloads_deliver({"id": "leonidaloader", "platform": "PS5", "console": "ps5", "mode": "update",
                                        "tag": "v0.6b", "sha": sha(six)}))
    ok(d.get("ok") is True and rig.applied == [sha(five)] and rig.tags == ["0.5b"],
       "lanes: ...while the tag of a release that is not the copy which goes stays behind - it goes under its own name",
       (d.get("message"), rig.applied, rig.tags))
    D.stub(P, "_copy_here", lambda src, part, digest, progress=None, cancel=None: (False, 0, {"code": "cancelled", "sentence": "Canceled."}))
    u, g = D._doc(Rig(pc).h._payloads_update(dict(press))), D._doc(Rig(Pc(five)).h._payloads_get(dict(press)))
    ok(u.get("ok") is False and g.get("ok") is False, "lanes: ...but not one that was canceled", (u, g))
    D.stub(P, "_copy_here", real_copy)

    # ---- a Run from a PC that has none, on a console that has its own
    said, started = [], []
    D.stub(P, "console_load", lambda b, it, timeout=60: started.append(1) or {"ok": True})
    for slot, pb in (((sha(four), "v0.4b"), (sha(four), "v0.4b")), ((sha(four), "v0.4b"), None), (None, (sha(four), "v0.4b")),
                     ((sha(four), "v0.4b"), (sha(five), "v0.5b")), ((sha(six), "v0.6b"), (sha(five), "v0.5b")), ((sha(late), ""), (sha(late), ""))):
        pc = Pc(five)
        rig = Rig(pc, slot=slot, pb=pb)
        D.stub(P, "console_load", lambda b, it, timeout=60: started.append(1) or {"ok": True})
        del started[:]
        d = rig.act("run")
        # REWRITTEN 4.0.0: what was written there is asked. A newer copy in the console's own folder is put in place by its apply too.
        said.append((d.get("ok"), rig.b.files.get("/data/pkg-mutant-shop/payloads/leonidaloader.elf") == five, bool(started), bool(pc.tree())))
    ok(said[:3] == [(True, True, False, True)] * 3,
       "lanes: a Run from a PC that has none brings the app's when every copy the console has is proven older", said)
    ok(said[3:] == [(True, False, True, False)] * 3,
       "lanes: ...and starts the console's own when that is as new, newer, or nobody can name it", said)

    pc = Pc(five)
    put(pc.file(GAME + "/LeonidaLoader_v0.6b.elf"), six)
    rig = Rig(pc, slot=(sha(five), "v0.5b"), pb=(sha(six), "", "LeonidaLoader_v0.6b.elf"))
    d = rig.act("send")
    ok(d.get("ok") is True and rig.b.files.get("/data/pkg-mutant-shop/payloads/leonidaloader.elf") == six,
       "lanes: the same file put into the console's folder by hand under its own name does not stand for the one a Send writes",
       (d, sorted(rig.b.files)))

    # ---- one version published twice: the second build has a name of its own in known-versions
    kv, two = P.known_versions(), {sha(late): {"version": "v0.5b-2", "from": "", "asset": "LeonidaLoader_v0.5b.elf"}}
    said = []
    for names in (two, {}):                          # ...and an older app than the console's shop has not read it yet
        D.stub(P, "known_versions", lambda root=None, names=names: dict(kv, **names))
        pc = Pc(late)
        put(pc.file(GAME + "/LeonidaLoader_v0.5b.elf"), late)
        rig = Rig(pc, slot=(sha(late), "v0.5b-2"), pb=(sha(late), "v0.5b-2"))
        d = rig.act("send")
        e = D._doc(rig.h._payloads_deliver({"id": "leonidaloader", "platform": "PS5", "console": "ps5", "mode": "update"}))
        said.append((d.get("ok"), d.get("needs_confirm"), e.get("outcome"), rig.tags))
    ok([s[:3] for s in said] == [(True, None, "current")] * 2,
       "lanes: the very bytes the console has are never the older ones, whatever either side calls them", said)
    ok(said[0][3] == ["0.5b-2"], "lanes: ...and they go out under the name that says which build it is", said)

    # ---- a translation made for the version that read it from the old place, and the shop on the console (4.0.1)
    D.stub(P, "known_versions", lambda root=None: kv)
    mine = {"God mode": "Modo dios", "Fly": "Volar", "Only in the old one": "viejo"}
    for shop in ("4.0.0", "3.99.5", ""):
        got = []
        for what in ("run", "send", "update", "a debt"):
            pc = Pc(five)
            put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
            rig = Rig(pc, slot=(sha(four), "v0.4b"), shop=shop)
            rig.b.files[WAS] = words(**mine)
            D.stub(P, "console_load", lambda b, it, timeout=60: started.append(1) or {"ok": True})
            del started[:]
            d = rig.act(what) if what in ("run", "send") else D._doc(rig.h._payloads_deliver(dict(
                {"id": "leonidaloader", "platform": "PS5", "console": "ps5", "mode": "update"}, **({"owed": 1} if what == "a debt" else {}))))
            got.append((what, d.get("why"), d.get("outcome"), d.get("say") or ((d.get("steps") or [{}])[0]).get("say"), rig.applied, rig.b.writes, rig.b.gone, started[:], rig.b.pm.loaded,
                        sorted(rig.b.files), "Update PKG MUTANT SHOP on the PS5 first" in str(d.get("message"))))
        ok(all(g[1:4] == ("need-shop-update", "skipped" if g[0] in ("update", "a debt") else None, "phb_upd_need_shop_update")
               and not any(g[4:9]) and g[9] == [WAS] and g[10] for g in got),
           "lanes: nothing of it goes to a shop %s - no copy, no start, no file: that shop is to be updated first"
           % ("that does not say which it is" if not shop else "from before 4.0.1 (%s)" % shop), got)
    pc = Pc(five)
    put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
    rig = Rig(pc, slot=(sha(four), "v0.4b"))
    rig.b.files[WAS] = words(**mine)
    d = D._doc(rig.h._payloads_deliver({"id": "leonidaloader", "platform": "PS5", "console": "ps5", "mode": "update"}))
    there = P._json_object(rig.b.files.get(DEST) or b"") or {}
    ok(d.get("ok") is True and rig.applied == [sha(five)] and all(there.get(k) == v for k, v in mine.items()) and WAS not in rig.b.files
       and set(there) >= {"God mode", "Fly", "_1_about"},
       "lanes: ...and on a 4.0.1 shop one press brings it into the new place with every text filled in, and no file is left in the old one",
       (d, there, sorted(rig.b.files)))
    # ...A MINUTE AFTER THAT SHOP WAS UPDATED: the console answers as 4.0.1 and its bridge still remembers 4.0.0 (remembers).
    got = []
    for what in ("update", "run"):
        pc = Pc(five)
        put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
        rig = Rig(pc, slot=(sha(four), "v0.4b"))
        remembers(rig.b, "4.0.0")
        rig.b.files[WAS] = words(**mine)
        D.stub(P, "console_load", lambda b, it, timeout=60: {"ok": True})
        d = rig.act("run") if what == "run" else D._doc(rig.h._payloads_deliver(
            {"id": "leonidaloader", "platform": "PS5", "console": "ps5", "mode": "update"}))
        there = P._json_object(rig.b.files.get(DEST) or b"") or {}
        got.append((what, d.get("ok"), bool(rig.applied), all(there.get(k) == v for k, v in mine.items()), WAS in rig.b.files,
                    "Update PKG MUTANT SHOP" in json.dumps(d), [s.get("state") for s in d.get("steps") or [] if s.get("k") == "data"]))
    ok(got == [("update", True, True, True, False, False, ["done"]), ("run", True, True, True, False, False, [])],
       "lanes: ...and a minute after that shop was updated, with the one it replaced still remembered: an Update and a Run bring it",
       got)
    # ...AND WHEN ITS /api/health FAILS RIGHT THEN, OR STILL NAMES THE ONE IT REPLACED: the press read 4.0.1 from the console
    # itself, and its translation is judged by that - no Run starts the menu without it, nobody is told to update a new shop.
    got = []
    for says in (OSError("timed out"), "4.0.0"):
        for what in ("update", "run"):
            pc = Pc(five)
            put(pc.file(GAME + "/LeonidaLoader_v0.4b.elf"), four)
            rig = Rig(pc, slot=(sha(four), "v0.4b"))
            remembers(rig.b, "4.0.0", says=says)
            rig.b.files[WAS] = words(**mine)
            D.stub(P, "console_load", lambda b, it, timeout=60: {"ok": True})
            d = rig.act("run") if what == "run" else D._doc(rig.h._payloads_deliver(
                {"id": "leonidaloader", "platform": "PS5", "console": "ps5", "mode": "update"}))
            there = P._json_object(rig.b.files.get(DEST) or b"") or {}
            got.append((what, d.get("ok"), bool(rig.applied), all(there.get(k) == v for k, v in mine.items()), WAS in rig.b.files,
                        "Update PKG MUTANT SHOP" in json.dumps(d), [s.get("state") for s in d.get("steps") or [] if s.get("k") == "data"]))
    ok(got == [("update", True, True, True, False, False, ["done"]), ("run", True, True, True, False, False, [])] * 2,
       "lanes: ...and when its /api/health fails right then, or still names the one it replaced: an Update and a Run bring it", got)


def t_real():
    """The release the repository holds, through the lane a new user's first press takes."""
    box = P.carried_path("carried/PS5/leonida")
    # (4.0.3: v0.7.1 adds LUA_LICENSES.txt, the notices of the Lua and Luau compiled into it, and XML_TELEPORTS.md)
    NOTES = ["CHANGELOG.txt", "CONFIG.md", "LUA_LICENSES.txt", "LeonidaWebServer/README.txt", "LeonidaWebServer/Start-Windows.bat",
             "LeonidaWebServer/Start-macOS.command", "LeonidaWebServer/codec.mjs", "LeonidaWebServer/server.mjs",
             "LeonidaWebServer/start.sh", "README.txt", "TRANSLATING.md", "XML_COMMUNITY.md", "XML_TELEPORTS.md", "language.json"]
    body = get(os.path.join(box, "language.json"))
    doc = P._json_object(body)
    ok(P._filled_bytes(doc) == body and len(doc) > 1000 and P.merge_filled(doc, doc) == doc,
       "real: the release's own language.json goes through this app unchanged, byte for byte")
    some = [k for k, v in doc.items() if not v][::100]
    mine = dict((k, "T:" + k) for k in some)
    out = P.merge_filled(doc, dict(mine, **{"a text of an older menu": "kept"}))
    ok(len(some) > 10 and all(out[k] == "T:" + k for k in some) and len(out) == len(doc) + 1 and out["a text of an older menu"] == "kept"
       and list(out)[:len(doc)] == list(doc), "real: a translation of some of it keeps every text in the release's own order")
    kv = P.known_versions()
    ok(files_in(box) == NOTES and all(P._published(os.path.join(box, n), n, kv) for n in NOTES)
       and not P._published(os.path.join(box, NOTES[0]), NOTES[1], kv),
       "real: known-versions has the sha256 of every file published beside it - a later release could not tell them from the user's own",
       [n for n in NOTES if not P._published(os.path.join(box, n), n, kv)])
    # WHAT 4.0.0 MADE IN THE OLD PLACE: its own v0.5b file, which the console's build removes (payload_bundle.h PAYLOAD_WAS_STOCK)
    # by its size and sha256 alone - one byte off, and the menu moves it over the translation again. (The bytes themselves are
    # in this repository's history, where 4.0.0 was built: asked when it has it.)
    hdr = get(os.path.join(ROOT, "ps5-app", "onconsole", "payload_bundle.h")).decode("utf-8")
    rows = re.findall(r'\{\s*"(/[^"]+)"\s*,\s*(\d+)\s*,\s*"([0-9a-f]{64})"\s*\}', hdr)
    try:
        was0 = subprocess.run(["git", "-C", ROOT, "show", "4f0cc4d:ps5-app/onconsole/payloads/leonida/language.json"],
                              capture_output=True, timeout=60)
        was0 = was0.stdout if was0.returncode == 0 and was0.stdout else None
    except (OSError, subprocess.SubprocessError):
        was0 = None
    ok([r[0] for r in rows] == [WAS] and (kv.get(rows[0][2]) or {}).get("asset") == "language.json"
       and kv[rows[0][2]].get("version") == "v0.5b"
       and (was0 is None or (len(was0), P.hashlib.sha256(was0).hexdigest()) == (int(rows[0][1]), rows[0][2])),
       "real: the empty file an older shop made in the old place is the one the console's build knows, by its size and sha256",
       (rows, was0 and len(was0)))
    root = os.path.join(WORK, "real", "Mutant Shop")
    for top in ("Payloads", "Homebrews"):
        os.makedirs(os.path.join(root, top, "PS5"))
    cfg = {"payloads": {"root": root}}
    it = [i for i in P.live_catalog(cfg, WEB)[0]["items"] if i["id"] == "leonidaloader"][0]
    good, said = P.take_carried(cfg, it)
    src = P.carried_path("carried/PS5/leonidaloader.elf")
    home = os.path.join(root, *HOME.split("/"))
    files = files_in(home)
    ver = P.build_facts(src, CUR["ver_re"])[0]
    ok(good and files == sorted(NOTES + ["LeonidaLoader_v%s.elf" % ver]) and get(os.path.join(home, "LeonidaLoader_v%s.elf" % ver)) == get(src)
       and all(get(os.path.join(home, n)) == get(os.path.join(box, n)) for n in NOTES),
       "real: a new PC's folder holds the release's files, unchanged, its folder for the PC too", (good, said, files))
    ent = CUR["data_files"]["webrender.cfg"]
    srv = (get(os.path.join(box, ent["in"], "server.mjs")) or b"").decode("utf-8")
    elf = get(src)
    ok("path.join(HERE, 'webrender.cfg')" in srv and "`host=${host}\\nport=${opt.port}\\ntoken=${TOKEN}\\n`" in srv
       and all(p.encode() + b"\0" in elf for p in (ent["dest"], DEST, WAS)) and CUR["data_files"]["language.json"]["was"] == WAS,
       "real: the places the loader reads are the catalogue's, and the lines its web server writes")
    now = [i for i in P.live_catalog(cfg, WEB)[0]["items"] if i["id"] == "leonidaloader"]
    ok(len(now) == 1 and now[0]["have"] is True and now[0]["version"] == ver and now[0]["sha256"] == P.sha256(src)
       and re.match(r"^\d", ver), "real: ...which its panel shows as the item", now and now[0].get("version"))


TESTS = (t_path, t_rank, t_merge, t_folder, t_console, t_moved, t_server, t_lanes, t_real)


def run():
    for fn in TESTS:
        try:
            fn()
        except Exception as e:                                        # noqa: BLE001
            import traceback
            traceback.print_exc()
            ok(False, "%s ran to its end" % fn.__name__, repr(e))
        finally:
            D.unstub()
    bad = [w for w, good in RESULTS if not good]
    print("test_carried: %s (%d checks)" % ("FAIL" if bad else "OK", len(RESULTS)))
    return 1 if bad else 0


def perturb():
    with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
        heads = [ln[len("# PERTURBED: "):].rstrip("\n").split(" -> ", 1) for ln in f if ln.startswith("# PERTURBED: ")]
    bad = [] if [h[0] for h in heads] == [p[0] for p in PERTURB] else ["the PERTURBED lines are not the table's"]
    for i, (label, _m, _a, _b) in enumerate(PERTURB):
        r = subprocess.run([sys.executable, "-B", os.path.abspath(__file__)], capture_output=True, timeout=600,
                           env=dict(os.environ, PMS_CARRIED_PERTURB=str(i), PYTHONIOENCODING="utf-8"))
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        red = "  FAIL: " + heads[i][1] in out.replace("\r", "")
        print("[%s] %s" % ("red " if red else "MISS", label))
        if not red:
            bad.append("%s: %s" % (label, out[-700:]))
    for b in bad:
        print("FAIL %s" % b)
    print("test_carried --perturb: %s (%d)" % ("FAIL" if bad else "OK", len(PERTURB)))
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(perturb() if "--perturb" in sys.argv else run())
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
