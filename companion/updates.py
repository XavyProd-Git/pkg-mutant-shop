# -*- coding: utf-8 -*-
"""THE UPDATES FOLDER: an update that comes from a person instead of from a project's page.

<main Mutant Shop>\\Updates takes whatever somebody downloaded themselves - a payload, a package, an app folder, a
project's release as a .zip or opened - because its project publishes it nowhere this app can ask, or because they want
that very file. The panel's drop routes (server.py, /api/payloads/drop) store into the same folder.

ONE TOP-LEVEL ENTRY IS ONE DROP, with everything in it; "PS4" and "PS5" there are no drops but say which console their
own entries are for. What a drop holds that this app can deliver is a UNIT: one file (or app folder) that is proven, by
what is in it, to be one item of the catalogue or of this PC's own folder. To every lane such a unit is a RELEASE WHOSE
ONE FILE IS HERE ALREADY, exactly as our own build and what the app carries are (payloads.ours_release) - so the Update
and Get lanes do all the work and nothing is installed from here.

    read      what is in a file is read once for its size and time, in a thread of its own when somebody waits for an answer;
              until then, and while a file still grows, the drop is "being read"
    resolve   which item it is, for which console and which version: asked again at every look, because the catalogue, the
              folder and the consoles move
    release   the release an item has because of it: only when it is newer than the project's own - or the project's own
              file, which then need not be downloaded - or when a person put it there for this (`word`)
    clean     AFTERWARDS THE FOLDER IS EMPTY: what is proven to lie in the item's own folder, byte for byte, goes. Nothing
              else does, and nothing outside this folder ever.

This module asks no console and no network, and knows nothing of the server; what a console has is the caller's to say.
"""
import io
import json
import os
import re
import shutil
import stat
import threading
import time
import zipfile

import filetypes
import payloads as P
import pcfolders

HINTS = ("PS4", "PS5")
INCOMING = ".incoming"                   # what the drop route is still receiving, one folder per batch
OPENED = ".opened"                       # what an archive held, and the archive made of an app folder
STATE_NAME = ".drops.json"               # which drops a person made on the panel, and what could not be used
BESIDE_NOTE = "mutant-beside.json"       # beside an item: the files a drop put there, and what they were
SETTLE_S = 3.0                           # a file that changed this lately may still be arriving
LOOK_S = 2.0                             # one look serves every poll of this long
MAX_DEPTH = 24                           # (an app folder is taken whole, or not at all)
MAX_FILES = 20000
OPEN_MAX = 16 << 30
SPARE = 1 << 30                          # room left on the drive
BATCH_KEEP_S = 24 * 3600.0
BATCH_RE = re.compile(r"[A-Za-z0-9_-]{8,40}\Z")

# What can be a unit: everything else in a drop was published beside one.
BEARING = (".elf", ".bin", ".pkg", ".zip", ".rar", ".7z", ".tar", ".gz", ".xz")
_ARRIVING = (".part", ".part.from", ".crdownload", ".tmp", ".download", ".partial", ".opdownload", ".bak")
_JUNK = ("thumbs.db", "desktop.ini", ".ds_store")               # what Windows and macOS leave in a folder by themselves
_BAD_PART = re.compile(r'[<>:"|?*\x00-\x1f]|[. ]\Z')
_NAME_VER_RE = re.compile(
    r"(?:^|[_\- (])(?:v?(\d+(?:\.\d+)+[a-z]*\d*(?:[-._](?:alpha|beta|rc|pre|preview|dev|test|fix|hotfix)[-._]?\d*)*)"
    r"|v(\d+[a-z]?))(?=[_\-. )]|$)", re.I)


def folder(cfg):
    return os.path.join(pcfolders.main_root(cfg), pcfolders.UPDATES_DIR)


def name_version(name):
    """The version a file or folder name says, with what makes it a test build ("0.3-alpha"), or ""."""
    m = _NAME_VER_RE.search(str(name or ""))
    v = (m.group(1) or m.group(2)) if m else ""
    return "" if re.match(r"20\d\d(?!\d)", v) else v       # (a day is no version, and is above every one)


def _versioned(name, ver, ext=""):
    """`name` with `ver` where it carries a version, written as it writes its own (with a "v" or without) - none where `ver` is
    none -, and the type `ext` says; `name` as it is when it carries no version."""
    stem, own = os.path.splitext(name)
    m = P._BUILD_VER_RE.search(stem)
    if m is not None:
        new = (("v" if m.group(0)[:1] in "vV" else "") + str(ver).lstrip("vV")) if ver else ""
        stem = stem[:m.start()] + new + stem[m.end():] if new else stem[:m.start()].rstrip(" ._-") + stem[m.end():]
    return stem + (ext.lower() or own)


def _arriving(name):
    low = str(name).lower()
    return low.endswith(_ARRIVING) or low.startswith("~$")


def working(path):
    """Is this a file in the middle of being written, or a program's backup - in any part of its path? Such a file is no
    part of what somebody drops: it is left out, never refused."""
    return any(_arriving(x) or x.lower().endswith(P.UNPACKED_SUFFIX) for x in str(path or "").replace("\\", "/").split("/"))


def helper_names(curated):
    """(name, extension) of every file a catalogue item does not work without (its `extras`): such a file is that item's
    helper, never a payload of its own."""
    out = []
    for what in ("payloads", "homebrews"):
        for c in ((curated or {}).get(what) or {}).values():
            for e in (c.get("extras") or []) if isinstance(c, dict) else ():
                if isinstance(e, dict) and e.get("asset"):
                    out.append((str(e["asset"]).lower(), str(e.get("ext") or "").lower()))
    return out


def is_helper(name, helpers):
    low = str(name or "").lower()
    return any(n in low and (not x or low.endswith(x)) for n, x in helpers or ())


def helper_of(name, curated):
    """The title of the catalogue item this file is a helper of (helper_names), or "": what it is said to belong to."""
    for what in ("payloads", "homebrews"):
        for k, c in ((curated or {}).get(what) or {}).items():
            if isinstance(c, dict) and is_helper(name, [(str(e["asset"]).lower(), str(e.get("ext") or "").lower()) for e in (
                    c.get("extras") or []) if isinstance(e, dict) and e.get("asset")]):
                return str(c.get("title") or k)
    return ""


def _linked(path):
    return os.path.islink(path) or pcfolders.is_reparse(path)


def _count(v):
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _junk(rel):
    parts = str(rel).lower().replace("\\", "/").split("/")
    return parts[-1] in _JUNK or "__macosx" in parts


def _sig_of(st):
    return st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9))


def _remove(path):
    try:
        try:
            os.remove(path)
        except PermissionError:
            os.chmod(path, stat.S_IWRITE)
            os.remove(path)
        return True
    except OSError:
        return False


def _same_file(a, b):
    try:
        return os.path.getsize(a) == os.path.getsize(b) and P.sha256_cached(a) == P.sha256_cached(b)
    except OSError:
        return False


def _copy(src, dst):
    d = os.path.dirname(dst)
    if not os.path.isdir(d):
        os.makedirs(d)
    shutil.copyfile(src, dst + ".part")
    os.replace(dst + ".part", dst)


class Drops(object):
    """The folder as this run of the app knows it."""

    def __init__(self):
        self.lock = threading.RLock()
        self.tidying = threading.Lock()
        self._facts = {}                                  # file -> (size and time, what is in it)
        self._seen = {}                                   # file -> (size and time, since when it is so)
        self._todo, self._reader = [], None
        self._look = (0.0, "", None)                      # when, where, what
        self._last = []
        self._gen = 0                                     # moves with every file that has been read
        self.ended = set()                                # the units (key) whose press came to its end
        # (4.0.3) the units (key) whose press came to its end ON SOME CONSOLES -> those consoles (fleet ids): a press is for the
        # console it names, and the drop stays for another console of its platform that still has an older copy (server.py
        # pl_drops_over, Handler._pl_drop_word).
        self.ended_on = {}
        # The units (key) of a drop on the panel whose own press is made -> the Queue row it made ("" while it is being made):
        # the person's word is for that row and no other (server.py _pl_drop).
        self.going = {}
        self.kids = {}                                    # an install row of a drop's press -> that drop's unit (key)
        self.pressed = {}                                 # an item pressed in this run -> the drops its press was made on (about)
        # An item whose drop on the panel is being pressed just now -> that unit (key): what the press owes a console carries
        # the person's word with it (server.py pl_owed_press), for the row that goes there later.
        self.word = {}
        self.made = {}                                    # an archive this app made of an app folder (ready) -> the row it is for
        self.counts = {}                                  # batch -> files it has received

    # ---- the folder -----------------------------------------------------------------------------------------------
    def _walk(self, top, base, out, now, depth=0):
        """Every file under `top`, never through a link. False when there is more than anybody drops."""
        try:
            with os.scandir(top) as it:
                rows = sorted(it, key=lambda e: e.name.lower())
        except OSError:
            return True
        for e in rows:
            try:
                st = e.stat(follow_symlinks=False)
                if e.is_symlink() or getattr(st, "st_file_attributes", 0) & pcfolders.FILE_ATTRIBUTE_REPARSE_POINT:
                    continue
                is_dir = e.is_dir(follow_symlinks=False)
            except OSError:
                continue
            if is_dir:
                if depth >= MAX_DEPTH or not self._walk(e.path, base, out, now, depth + 1):
                    return False
                continue
            # (The directory's own copy of a size and a time can be old while the file is still being written.)
            try:
                sig = _sig_of(os.stat(e.path))
            except OSError:
                continue
            out.append((e.path, os.path.relpath(e.path, base).replace("\\", "/"), sig))
            if len(out) > MAX_FILES:
                return False
        return True

    def look(self, cfg, fresh=False):
        """The drops as files: [{name, hint, base, tops, files, whole}] - names, sizes and times only."""
        root, now = folder(cfg), time.time()
        with self.lock:
            at, where, rows = self._look
            if rows is not None and where == root and not fresh and 0 <= now - at < LOOK_S:
                return rows
        rows, mine = [], self._state(cfg)
        for hint in ("",) + HINTS:
            d = os.path.join(root, hint) if hint else root
            try:
                names = sorted(os.listdir(d), key=str.lower)
            except OSError:
                continue
            files, dirs = [], []
            for n in names:
                p = os.path.join(d, n)
                if n.startswith(".") or _arriving(n) or _junk(n) or pcfolders.is_reparse(p):
                    continue
                if not os.path.isdir(p):
                    files.append(n)
                elif hint or n.upper() not in HINTS:
                    dirs.append(n)
            # LOOSE FILES BESIDE ONE THAT CAN BE USED were published with it: a release opened straight into this folder. Never
            # beside one dropped on the panel - that is a copy this app made, and what lay there before is somebody's own.
            word = lambda n: bool((mine.get(n) or {}).get("word"))                       # noqa: E731
            main = [n for n in files if n.lower().endswith(BEARING)]
            rest = [n for n in files if n not in main and not word(n)] if len(main) == 1 and not word(main[0]) else []
            for n in dirs + [f for f in files if f not in rest]:
                tops = [os.path.join(d, x) for x in [n] + (rest if main == [n] else [])]
                x = {"name": n, "hint": hint or str((mine.get(n) or {}).get("plat") or ""), "tops": tops, "files": [],
                     "base": tops[0] if n in dirs else d, "whole": True, "word": word(n),
                     "kept": _count((mine.get(n) or {}).get("kept")), "named": str((mine.get(n) or {}).get("named") or "")}
                if n in dirs:
                    x["whole"] = self._walk(tops[0], tops[0], x["files"], now)
                else:
                    for p in tops:
                        try:
                            x["files"].append((p, os.path.basename(p), _sig_of(os.stat(p))))
                        except OSError:
                            pass
                rows.append(x)
        with self.lock:
            here = set()
            for x in rows:
                x["still"] = False
                for p, rel, sig in x["files"]:
                    here.add(p)
                    was = self._seen.get(p)
                    if was is None or was[0] != sig:
                        self._seen[p] = was = (sig, now if was else 0.0)
                    # (Windows gives a copy its final size at once and the original's time at the end: so is what changed
                    # between two looks.)
                    if not x["word"] and (0 <= now - sig[1] / 1e9 < SETTLE_S or 0 <= now - was[1] < SETTLE_S or (
                            _arriving(rel) and 0 <= now - sig[1] / 1e9 < 600)):
                        x["still"] = True
            for p in [k for k in self._seen if k not in here]:
                del self._seen[p]
            self._look = (now, root, rows)
        return rows

    def idle(self, cfg, fresh=False):
        """Is there nothing at all to look at: no drop, and nothing this app made there itself? (`fresh`: by a look made now.)"""
        root = folder(cfg)
        return not self.look(cfg, fresh) and not any(os.path.isdir(os.path.join(root, n)) for n in (OPENED, INCOMING))

    def sig(self, cfg):
        """Changes when the drops do, when one that was being read has been, and when another program lets go of one; "" for an
        empty folder."""
        rows = self.look(cfg)
        if not rows:
            return ""
        with self.lock:
            held = [p for x in self._last if x["reading"] for p, _rel, sig in x["files"] if self._known(p, sig) is None]
        held = sum(1 for p in held if P._still_held(p))
        with self.lock:
            return "%s-%d-%d" % (P.hashlib.sha256(repr([(x["name"], x["hint"], x["still"], x["word"], x["kept"], [
                (rel, s) for _p, rel, s in x["files"]]) for x in rows]).encode("utf-8", "replace")).hexdigest()[:12], self._gen, held)

    # ---- what this app knows of a drop beside its files --------------------------------------------------------------
    def _state(self, cfg):
        try:
            with io.open(os.path.join(folder(cfg), STATE_NAME), encoding="utf-8") as f:
                d = json.load(f)
            return dict((str(k), v) for k, v in d.items() if isinstance(v, dict))
        except (OSError, ValueError, AttributeError):
            return {}

    def _say(self, cfg, name, **kv):
        """Write down something about one drop; None takes it back. An empty table has no file."""
        with self.lock:
            path = os.path.join(folder(cfg), STATE_NAME)
            doc = self._state(cfg)
            doc[name] = dict(doc.get(name) or {}, **kv)
            doc = dict((k, dict((a, b) for a, b in v.items() if b)) for k, v in doc.items())
            doc = dict((k, v) for k, v in doc.items() if v and any(
                os.path.lexists(os.path.join(folder(cfg), h, k)) for h in ("",) + HINTS))
            self._look = (0.0, "", None)
            try:
                if not doc:
                    if os.path.exists(path):
                        pcfolders.guard_write(path, cfg, "remove")
                        _remove(path)
                    return
                pcfolders.guard_write(path, cfg, "write")
                with io.open(path + ".part", "w", encoding="utf-8") as f:
                    f.write(json.dumps(doc, indent=1, sort_keys=True))
                os.replace(path + ".part", path)
            except OSError as e:
                print("[updates] %s could not be written: %r" % (STATE_NAME, e))

    # ---- what is in a file ------------------------------------------------------------------------------------------
    def _known(self, path, sig):
        with self.lock:
            hit = self._facts.get(path)
        if not hit or hit[0] != sig:
            return None
        # (What an archive held is known only while what it was opened into is there: a sweep or another drop's clean-up
        # may have taken it away.)
        return None if hit[1].get("kind") == "arc" and not os.path.isdir(hit[1].get("at") or "") else hit[1]

    def _read(self, cfg, curated, path, sig, deep=0):
        """What one file is, remembered while it stands still. None while another program holds it."""
        hit = self._known(path, sig)
        if hit is not None:
            return hit
        try:
            got = self._in_it(cfg, curated, path, sig[0], deep)
            if _sig_of(os.stat(path)) != sig:
                return None
        except OSError:
            return None
        with self.lock:
            if len(self._facts) > 4 * MAX_FILES:
                self._facts.clear()
            self._facts[path] = (sig, got)
            self._gen += 1
        return got

    def _in_it(self, cfg, curated, path, size, deep):
        name = os.path.basename(path)
        pays = (curated or {}).get("payloads") or {}
        with io.open(path, "rb") as f:
            head = f.read(0x10560)
        v = filetypes.classify(name, size, lambda off, n: head[off:off + n] if 0 <= off < len(head) else b"") or {}
        kind = str(v.get("kind") or "")
        if kind in ("elf_payload", "bin_payload"):
            sha = P.sha256_cached(path)
            out = {"kind": "elf" if kind == "elf_payload" else "bin", "sha": sha,
                   "cut": kind == "elf_payload" and P.elf_fault(path) == "cut",
                   "ids": dict((p, P.identify_elf(path, pays, p)) for p in P.PLATFORMS)}
            rec = P.known_versions().get(sha) or {}
            mine = any(i[0] == P.OURS_ID for i in out["ids"].values())
            out["con"] = (P.ours_console(path) or ("PS4" if P.ours_ps4_name(P.plain_name(name)) else "PS5") if mine else
                          "PS4" if kind == "bin_payload" else P.named_console(rec.get("asset")) or P.elf_console(path, sha))
            return out
        if kind in ("pkg_ps4", "pkg_ps5"):
            m = P.read_pkg(path) or {}
            ver, frm = P._pkg_version(name, m)
            # (A package with the PS4's header is as often a PS5 app's: that header says nothing.)
            con = "PS5" if kind == "pkg_ps5" else "PS4" if re.match("CUSA", str(m.get("title_id") or "")) else ""
            return {"kind": "pkg", "sha": P.sha256_cached(path), "con": con, "ver": ver, "from": frm,
                    "tid": str(m.get("title_id") or "").strip().upper()}
        # A FILE AN ITEM PLACES AS IT IS is that item's, whatever it holds - an archive among them (y2jb's own .zip) -, when
        # what proves it that item's is in it (its `marker`, as the download lane asks): else it is any other file.
        key = P.placed_key(name, pays)
        key = key if key and P._marker_in(path, str((pays.get(key) or {}).get("marker") or "")) else ""
        if key:
            return {"kind": "file", "sha": P.sha256_cached(path), "key": key, "con": ""}
        if kind.startswith("archive_") and zipfile.is_zipfile(path):
            return self._in_zip(cfg, curated, path, deep)
        if kind.startswith("archive_") or name.lower().endswith((".rar", ".7z")):
            return {"kind": "other", "why": "phb_drop_broken" if name.lower().endswith(".zip") else "phb_drop_unpack"}
        return {"kind": "other"}

    def _in_zip(self, cfg, curated, path, deep):
        for key, c in ((curated or {}).get("homebrews") or {}).items():
            if isinstance(c, dict) and c.get("pack_dir"):
                plan = P.zip_plan(path, pack_dir=c["pack_dir"])
                if plan["kind"] == "pack" and plan["ok"]:
                    return {"kind": "pack", "sha": P.sha256_cached(path), "con": "PS5", "key": key,
                            "ver": P.pack_zip_version(path, c["pack_dir"])}
        plan = P.zip_plan(path)
        if plan["ok"] and plan["kind"] == "app":
            tid, ver = P.zip_app(path)
            return {"kind": "zip", "sha": P.sha256_cached(path), "con": "PS5", "tid": tid, "ver": ver}
        if deep:
            return {"kind": "other"}                      # (an archive in an archive, and no app)
        if not plan["ok"]:
            return {"kind": "other", "why": "phb_drop_none" if "empty" in plan["why"] else "phb_drop_broken"}
        return self._open(cfg, path)

    def _open(self, cfg, path):
        """AN ARCHIVE WITH FILES FOR MORE THAN ONE PLACE - a project's release as it is downloaded - is opened beside the drops,
        and what was in it is the drop."""
        sha = P.sha256_cached(path)
        dest = os.path.join(folder(cfg), OPENED, "%s-%s" % (sha[:12], os.path.splitext(os.path.basename(path))[0][:60].rstrip(". ")))
        out = {"kind": "arc", "sha": sha, "at": dest}
        if os.path.isdir(dest):
            return out
        tmp = "%s.%d.part" % (dest, threading.get_ident())
        try:
            with zipfile.ZipFile(path) as z:
                infos = z.infolist()
                if len(infos) > MAX_FILES or sum(max(0, i.file_size) for i in infos) > OPEN_MAX:
                    return {"kind": "other", "why": "phb_drop_unpack"}
                pcfolders.guard_write(tmp, cfg, "open an archive into")
                os.makedirs(tmp)
                if shutil.disk_usage(tmp).free - sum(i.file_size for i in infos) < SPARE:
                    raise MemoryError()
                for i in infos:
                    parts = i.filename.replace("\\", "/").rstrip("/").split("/")
                    if not P._zip_safe(i.filename) or any(not x or _BAD_PART.search(x) for x in parts) or len(parts) > MAX_DEPTH:
                        continue
                    at = os.path.join(tmp, *parts)
                    if i.filename.endswith(("/", "\\")):
                        os.makedirs(at, exist_ok=True)
                        continue
                    os.makedirs(os.path.dirname(at), exist_ok=True)
                    with z.open(i) as a, io.open(at, "wb") as b:
                        shutil.copyfileobj(a, b, 1 << 20)
            try:
                os.rename(tmp, dest)
            except OSError:
                if not os.path.isdir(dest):               # (another look was as fast)
                    raise
            return out
        except MemoryError:
            return {"kind": "other", "why": "phb_drop_big"}
        except pcfolders.RealRootRefused as e:
            print("[updates] %s" % e)
            return {"kind": "other", "why": "phb_drop_unpack"}
        except (OSError, zipfile.BadZipFile, RuntimeError, ValueError, NotImplementedError) as e:
            print("[updates] %s did not open: %r" % (os.path.basename(path), e))
            return {"kind": "other", "why": "phb_drop_unpack" if isinstance(e, (RuntimeError, NotImplementedError))
                    else "phb_drop_broken"}
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # ---- a drop, read ------------------------------------------------------------------------------------------------
    @staticmethod
    def _apps(files):
        """The app folders among these files: the folder of every eboot.bin with a sce_sys/param.json beside it."""
        low = dict((rel.lower(), rel) for _p, rel, _s in files)
        return sorted(rel[:-len("/eboot.bin")] if "/" in rel else "" for k, rel in low.items()
                      if (k == "eboot.bin" or k.endswith("/eboot.bin")) and k[:-len("eboot.bin")] + "sce_sys/param.json" in low)

    def _units(self, cfg, curated, x, files, base, read, deep=0):
        """What can be used in these files, and what stands there instead of an answer: (units, strangers, all read)."""
        units, odd, whole = [], [], True
        apps = self._apps(files)
        for a in apps:
            d = os.path.join(base, *a.split("/")) if a else base
            pj = P.folder_app(d) or {}
            units.append({"kind": "app", "path": d, "rel": a, "name": os.path.basename(d), "con": "PS5", "sha": "",
                          "tid": str(pj.get("titleId") or os.path.basename(d)).strip().upper(),
                          "ver": str(pj.get("contentVersion") or pj.get("masterVersion") or ""),
                          "size": sum(s[0] for _p, rel, s in files if not a or rel.startswith(a + "/"))})
        for p, rel, sig in files:
            if any(not a or rel.startswith(a + "/") for a in apps) or _junk(rel) or _arriving(rel):
                continue
            # (A file that was dropped on its own is looked into whatever it is called.)
            if not (rel.lower().endswith(BEARING) or (len(x["files"]) == 1 and not deep)):
                continue
            f = read(p, sig, deep)
            if f is None:
                whole = False
                continue
            if f["kind"] == "arc":
                inner = []
                self._walk(f["at"], f["at"], inner, time.time())
                u, o, w = self._units(cfg, curated, x, inner, f["at"], read, deep + 1)
                for r in u + o:
                    r.setdefault("arc", p)
                    r.setdefault("inner", (f["at"], inner))
                x["arcs"].append((p, f["at"], inner))
                units, odd, whole = units + u, odd + o, whole and w
                if not u and not o:
                    odd.append({"path": p, "name": os.path.basename(p), "why": "phb_drop_none"})
                continue
            row = dict(f, path=p, rel=rel, name=os.path.basename(p), size=sig[0])
            if f["kind"] == "other" and not f.get("why"):
                self._helper(row, curated)
            (odd if f["kind"] == "other" else units).append(row)
        return units, odd, whole

    @staticmethod
    def _helper(row, curated):
        """A FILE AN ITEM DOES NOT WORK WITHOUT is that item's helper: never a payload of somebody's own, and said as that item's."""
        whose = helper_of(row["name"], curated)
        if whose:
            row.update(why="phb_drop_helper", helper=True, args={"file": row["name"], "name": whose})

    def scan(self, cfg, curated, items, wait=2.0, only=None, settle=None):
        """The drops with what they are: {name, word, kept, reading, units, odd, ...}. `wait`: how many seconds the caller has for
        files that have not been read yet - None for as long as it takes; what is not read by then is "being read".

        `only`: the names of the drops that are read now - every other one is what was read of it before, or "being read"
        (A PRESS NEVER WAITS FOR, HASHES OR OPENS ANOTHER ITEM'S FILE). `settle`: wait first for what is still arriving among
        them (with `wait` None, unless it is said)."""
        settle = wait is None if settle is None else settle
        mine = lambda x: only is None or x["name"] in only                           # noqa: E731
        rows = [dict(x, arcs=[]) for x in self.look(cfg, fresh=True)]
        end = time.time() + 120
        while settle and any(x["still"] and mine(x) for x in rows) and time.time() < end:
            time.sleep(0.5)                               # (a press waits for what is still arriving: it is what it is about)
            rows = [dict(x, arcs=[]) for x in self.look(cfg, fresh=True)]
        if not rows:
            self._last = []
            return []
        end = time.time() + (wait or 0)

        def read(p, sig, deep, now=True):
            if not now:
                return self._known(p, sig)
            if wait is None:
                return self._read(cfg, curated, p, sig, deep)
            hit = self._known(p, sig)
            if hit is None:
                with self.lock:
                    if all(t[2] != p for t in self._todo):
                        self._todo.append((cfg, curated, p, sig, deep))
                    if self._reader is None or not self._reader.is_alive():
                        self._reader = threading.Thread(target=self._work, name="updates-reader", daemon=True)
                        self._reader.start()
                    rd = self._reader
                while hit is None and time.time() < end and rd.is_alive():
                    time.sleep(0.02)
                    hit = self._known(p, sig)
            return hit
        for x in rows:
            if x["still"]:
                x.update(units=[], odd=[], reading=True)
                continue
            if not x["whole"]:
                x.update(units=[], odd=[{"path": x["tops"][0], "name": x["name"]}], reading=False)
                continue
            now = mine(x)
            units, odd, whole = self._units(cfg, curated, x, x["files"], x["base"], lambda p, sig, deep: read(p, sig, deep, now))
            x.update(units=units, odd=odd, reading=not whole)
            for u in list(units):
                u["drop"], u["word"], u["beside"] = x["name"], x["word"], []
                self._resolve(u, curated, items, x)
                if u.get("why"):
                    units.remove(u)
                    odd.append(u)
            self._beside(x)
        self._join(rows)
        with self.lock:
            self._last = rows
        return rows

    def _join(self, rows):
        """A FILE AN ITEM DOES NOT WORK WITHOUT, PUT INTO THE FOLDER BY HAND BESIDE THAT ITEM - a drop of its own, at the same
        level -, is part of the item's drop: used with it (_helpers), and taken away with it (clean). Never with a drop on the
        panel: what lay beside one is somebody's own (look). Its press reads it with the item's drop (`with`, about)."""
        for y in [y for y in rows if y["odd"] and not (y["units"] or y["word"] or y["reading"]) and all(o.get("helper") for o in y["odd"])]:
            at = os.path.dirname(y["tops"][0])
            for x in rows:
                if x is y or x["word"] or x["reading"] or os.path.dirname(x["tops"][0]) != at or not any(
                        all(any(w in o["name"].lower() for w in self._wants(u["row"])) for o in y["odd"]) for u in x["units"]):
                    continue
                x["files"], x["tops"] = x["files"] + y["files"], x["tops"] + y["tops"]
                for u in x["units"]:
                    u["with"] = u.get("with", []) + [y["name"]]
                rows.remove(y)
                break

    def _work(self):
        while True:
            with self.lock:
                if not self._todo:
                    self._reader = None
                    return
                job = self._todo[0]
            try:
                self._read(*job)
            except Exception as e:                        # noqa: BLE001 - one file nobody can read is no end of the others
                print("[updates] %s could not be read: %r" % (os.path.basename(job[2]), e))
                with self.lock:
                    self._facts[job[2]] = (job[3], {"kind": "other"})
                    self._gen += 1
            finally:
                with self.lock:
                    self._todo.remove(job)

    # ---- which item it is ----------------------------------------------------------------------------------------------
    def _resolve(self, u, curated, items, x):
        """Fill in `plat`, `row` (the catalogue's) and the version - or `why` it can be none of them."""
        pays = (curated or {}).get("payloads") or {}
        rows = [i for i in items if not i.get("superseded") and i.get("runnable") is not False]
        kind, name, found = u["kind"], u["name"], {}
        u["args"] = {"file": name}

        def of(key, p, what):
            c = ((curated or {}).get(what + "s") or {}).get(key) or {}
            hit = [i for i in rows if i.get("kind") == what and str(i.get("platform") or "").upper() == p
                   and key in (i.get("curated_key"), i.get("id"))] or [
                       i for i in rows if i.get("kind") == what and str(i.get("platform") or "").upper() == p
                       and c and i.get("offer") and i.get("id") == P.slug(c.get("title") or key)]
            return hit[0] if hit and (not c or P.curated_serves(c, p)) else None
        if kind in ("elf", "bin"):
            if u.get("cut"):
                u["why"] = "phb_elf_cut"
                return
            kv = P.known_versions()
            old = next((o for o in (P.retired_entry(curated, i[0], u["sha"], kv) for i in u["ids"].values()) if o), None)
            if old:
                new = pays.get(str(old["retired"])) or {}
                u.update(why="phb_add_retired", plat=str(old.get("platform") or u.get("con") or ""), args={"old": old.get("title") or "", "name": new.get("title") or str(old["retired"])})
                return
            for p in P.PLATFORMS:
                key = u["ids"][p][0] or next((k for k, c in pays.items() if isinstance(c, dict) and not c.get("marker") and c.get(
                    "asset") and P.curated_serves(c, p) and str(c["asset"]).lower() in name.lower()), None)
                row = of(key, p, "payload") if key and (kind == "elf" or p == "PS4") else None
                if row is not None:
                    found[p] = row
        elif kind in ("pack", "file"):
            for p in P.PLATFORMS:
                row = of(u["key"], p, "homebrew" if kind == "pack" else "payload")
                if row is not None:
                    found[p] = row
        else:
            want = ".pkg" if kind == "pkg" else ".zip"
            for p in P.PLATFORMS:
                hit = [i for i in rows if i.get("kind") == "homebrew" and str(i.get("platform") or "").upper() == p and u["tid"]
                       and u["tid"] in (str(i.get("title_id") or "").upper(), str(i.get("id") or "").upper(),
                                        str(i.get("curated_key") or "").upper())
                       and want == (str(i.get("ext") or "").lower() or (".pkg" if i.get("shape") == "pkg" else ".zip"))]
                if hit:
                    found[p] = sorted(hit, key=lambda i: i.get("have") is False)[0]
        # WHICH CONSOLE: its bytes say it, else the only one it is for, else its name, else the folder it was put into or the tab
        # it was dropped on.
        p = u.get("con") or (list(found)[0] if len(found) == 1 else "") or P.named_console(name) or x["hint"]
        u["plat"] = p
        if not found or (p and p not in found):
            u["why"] = "phb_drop_unknown"
            self._helper(u, curated)
            if kind in ("elf", "bin") and not u.get("helper"):
                # THESE VERY BYTES ARE A PAYLOAD OF THE PERSON'S OWN ON THIS PC (a copy dropped on the panel got its tile): what
                # lies in its folder is what this file is, and it goes as any other file that was used (_proven, clean).
                u["same"] = next((i for i in rows if i.get("kind") == "payload" and u["sha"]
                                  and str(i.get("sha256") or "").lower() == u["sha"] and not i.get("curated_key")), None)
            return
        if not p:
            u["why"] = "phb_drop_which"
            return
        it = u["row"] = found[p]
        u["id"] = it.get("id")
        u["version"], u["from"] = self._version(u, it, x)
        self._firmware(u, it, p)
        # ONE BUILD OF SEVERAL THAT THIS PC HOLDS IS AN ITEM OF ITS OWN (4.0.2): kstuff-14xx.elf beside kstuff.elf is a second item
        # of Kstuff-NG - the row of a 14.xx console's list (server.py pl_fw_fold) -, and a drop of that build is that item's.
        var = next((v for v in P._fw_variants(it) if u.get("variant") and v.get("asset_name") == u["variant"]), None)
        if var is not None and it.get("curated_key") and not self._is_build(it, var):
            twin = next((i for i in rows if i.get("kind") == it.get("kind") and i.get("curated_key") == it.get("curated_key")
                         and str(i.get("platform") or "").upper() == p and self._is_build(i, var)), None)
            if twin is not None:
                u["row"], u["id"] = twin, twin.get("id")

    @staticmethod
    def _is_build(it, var):
        """Is an item's file that build of its entry (a variant: by its asset_name, or the name it lands under)?"""
        name = os.path.basename(str(it.get("file") or it.get("path") or "").replace("\\", "/"))
        return P._fw_asset_is(var.get("asset_name"), name) or P._fw_asset_is(os.path.basename(str(var.get("file_as") or "")), name)

    @staticmethod
    def _firmware(u, it, p):
        """WHICH FIRMWARE A DROPPED PAYLOAD IS MADE FOR, BY ITS BYTES (4.0.2): `fw_range` - known-versions' record of its sha256, else
        the entry's own word for that version (payloads.fw_range_for) - and, of an entry that publishes a build per firmware
        (`variants`), `variant`: the one whose file its project published these very bytes as. Never by the name the person gave
        the file, nor by the entry's one name: Kstuff-NG's kstuff.elf (13.60 and below) and kstuff-14xx.elf (14.00 to 14.42) carry
        one marker and one version, and neither checks the firmware it is on. One whose build nobody can tell is used nowhere,
        and says why (`why`: the list's notes, and the answer to a drop on the panel). Which consoles a file goes to is the
        server's (pl_drop_fw)."""
        u["variant"], u["fw_range"] = "", ""
        if u["kind"] not in ("elf", "bin"):
            return
        vs = [v for v in it.get("variants") if isinstance(v, dict)] if isinstance(it.get("variants"), list) else []
        rec = (P.known_versions().get(u["sha"]) or {}) if u["sha"] else {}
        named = os.path.basename(str(rec.get("asset") or "").replace("\\", "/")) if rec.get("asset") and (
            str(rec.get("from") or "").strip().lower() == str(it.get("repo") or "").strip().lower()) else ""
        if vs:
            var = next((v for v in vs if named and P._fw_asset_is(v.get("asset_name"), named)), None)
            if var is None:
                u.update(why="phb_drop_fw_unknown", args={"file": u["name"], "name": it.get("title") or u.get("id") or ""})
                return
            u["variant"] = str(var.get("asset_name") or "")
        u["fw_range"] = P.fw_range_for(it, p, version=u["version"] or None, sha=u["sha"] or None,
                                       asset=named if vs else None) or ""

    @staticmethod
    def _version(u, it, x):
        """(version, who says so): the file itself ("file"), the project's own name for these bytes ("known"), the package's or
        the app's number where that is what its releases go by ("number"), or a name ("name"). ("", "") when nobody does."""
        if u["kind"] in ("elf", "bin") and u["ids"][u["plat"]][1]:
            return P.build_name(u["path"], u["ids"][u["plat"]][1]), "file"
        v = str((P.known_versions().get(u["sha"]) or {}).get("version") or "") if u["sha"] else ""
        if v:
            return v, "known"
        n = str(u.get("ver") or "")
        if n and (u["kind"] == "pack" or (u["kind"] == "pkg" and not it.get("own_numbers"))
                  or (u["kind"] in ("zip", "app") and it.get("param_is_tag") is True)):
            return n, "number"
        if it.get("own_numbers"):
            return "", ""                                 # (what its files are called is that other number as well)
        for s in (u["name"], os.path.basename(u.get("arc") or ""), x["name"]):
            v = name_version(os.path.splitext(s)[0] if s.lower().endswith(BEARING) else s)
            if v:
                return v, "name"
        return "", ""

    # ---- what was published beside it ------------------------------------------------------------------------------------
    def _beside(self, x):
        """Give every other file to the unit it lies with: the first one whose folder holds it, the nearest folder first."""
        for base, files, units in [(x["base"], x["files"], [u for u in x["units"] if not u.get("arc")])] + [
                (at, inner, [u for u in x["units"] if u.get("arc") == p]) for p, at, inner in x["arcs"]]:
            if not units:
                continue
            for p, rel, _sig in files:
                low = rel.lower()
                if low.endswith(BEARING) or _junk(rel) or _arriving(rel) or any(
                        u["kind"] == "app" and (not u["rel"] or rel.startswith(u["rel"] + "/")) for u in units):
                    continue
                at = [(u, u["rel"].rpartition("/")[0]) for u in units]
                own = [(u, d) for u, d in at if not d or rel.startswith(d + "/")] or [(units[0], "")]
                u, d = max(own, key=lambda o: len(o[1]))
                if u["kind"] in ("app", "zip") and self._tree_of(u, rel, d):
                    continue                              # (it goes into the archive that is made of the app folder)
                u["beside"].append((p, rel[len(d) + 1:] if d else rel))

    @staticmethod
    def _tree_of(u, rel, d):
        """Is this file in one of the data folders that travel with the app (the entry's `data_dirs`)?"""
        tail = rel[len(d) + 1:] if d else rel
        return u["kind"] == "app" and "/" in tail and tail.split("/", 1)[0] in (u["row"].get("data_dirs") or {})

    @staticmethod
    def home(cfg, it):
        """The folder on this PC that is the item's own (P.carried_home) - and for one that does not lie among a game's mods also
        the folder it was given when nothing else that can be used lies in it, whatever that is called."""
        d = P.write_folder(cfg, it)
        where = str(it.get("path") or it.get("dest_dir") or "").replace("\\", "/")
        if not d or P.is_carried(it) or where.lower().startswith(P.GAME_MODS.lower() + "/"):
            return P.carried_home(cfg, it)
        mine = os.path.basename(where).lower() if it.get("path") else ""
        try:
            return P.carried_home(cfg, it) if any(n.lower().endswith(BEARING) and n.lower() != mine for n in os.listdir(d)) else d
        except OSError:
            return d

    def place_beside(self, cfg, it, u, log=print):
        """THE FILES THAT WERE PUBLISHED BESIDE IT, into the item's own folder on this PC. A file there that is the user's own -
        none that this lane or a release put there (P._published) - is never replaced; one the user fills in gets the new
        version's texts and keeps theirs (P.merge_filled)."""
        done, data = 0, dict((str(k).lower(), k) for k in (it.get("data_files") or {}) if isinstance(it.get("data_files"), dict))
        if not u.get("beside"):
            return 0
        with P.carried_lock:
            try:
                home = self.home(cfg, it)
                if not home:
                    return 0
                pcfolders.guard_write(home, cfg, "write the documents into")
                note = self._note(home)
                kv = P.known_versions()
                for src, rel in u["beside"]:
                    dest, body = self._goes(cfg, it, home, data, src, rel)
                    if not dest or _same_file(src, dest) or (body is not None and body == P._bytes_of(dest)):
                        continue
                    if body is None and os.path.exists(dest) and not (
                            note.get(rel) == P.sha256_cached(dest) or P._published(dest, rel, kv)
                            or P._published(dest, os.path.basename(rel), kv)):
                        continue
                    if body is None:
                        _copy(src, dest)
                        note[rel] = P.sha256_cached(src)
                    else:
                        os.makedirs(os.path.dirname(dest), exist_ok=True)
                        with io.open(dest + ".part", "wb") as f:
                            f.write(body)
                        os.replace(dest + ".part", dest)
                    done += 1
                if done:
                    with io.open(os.path.join(home, BESIDE_NOTE), "w", encoding="utf-8") as f:
                        f.write(json.dumps({"files": note}, indent=1, sort_keys=True))
                    log("[updates] %s: %d file(s) of its release beside it in %s" % (it.get("id"), done, home))
            except pcfolders.RealRootRefused as e:
                log("[updates] %s" % e)
            except OSError as e:
                log("[updates] the files beside %s: %r" % (it.get("id"), e))
        return done

    @staticmethod
    def _note(home):
        try:
            with io.open(os.path.join(home, BESIDE_NOTE), encoding="utf-8") as f:
                return dict((str(k), str(v)) for k, v in (json.load(f).get("files") or {}).items())
        except (OSError, ValueError, AttributeError):
            return {}

    @staticmethod
    def _goes(cfg, it, home, data, src, rel):
        """(where this file goes, its bytes when they are not simply the drop's). A file the console is sent (`data_files`) lies
        where this PC looks for the user's own one."""
        name = data.get(rel.lower())
        if not name:
            return os.path.join(home, *rel.split("/")), None
        own = P.owner_data_file(cfg, it, name)
        dest = own or os.path.join(home if P.is_carried(it) else P.write_folder(cfg, it) or home, name)
        if P.read_only_root_of(dest):
            dest, own = os.path.join(home, name), dest
        if not P._merges(it, name):
            return dest, None
        new, was = P._json_object(P._bytes_of(src)), P._json_object(P._bytes_of(own)) if own else None
        if new is None:
            return "", None
        if was is None:
            return ("", None) if own else (dest, None)    # (theirs, and no text this app can read: left alone)
        return dest, P._filled_bytes(P.merge_filled(new, was))

    # ---- the release an item has because of it ---------------------------------------------------------------------------
    def unit(self, it, prefer=(), ok=None):
        """The drop an item is about, out of the last scan: one whose own press this is (`prefer`, its keys) first, then the
        newest. `ok`: only a drop it says yes to - the one made for a console's firmware (4.0.2, server.py pl_drop_fw)."""
        best, prefer = None, set(prefer)
        with self.lock:
            rows = [u for x in self._last for u in x["units"]]
        rank = lambda u: (self.key(u) in prefer, bool(u["version"]))                 # noqa: E731
        for u in rows:
            if u["id"] != it.get("id") or u["plat"] != str(it.get("platform") or "").upper():
                continue
            if ok is not None and not ok(u):
                continue
            if best is None or rank(u) > rank(best) or (rank(u) == rank(best) and P.version_cmp(u["version"], best["version"]) == 1):
                best = u
        return best

    @staticmethod
    def key(u):
        """What a unit is called while its press runs: this very file."""
        return "%s|%s|%s" % (u["path"], u["sha"], u["size"])

    def end(self, key, on=None):
        """A drop's press came to its end with its bytes where they belong: that unit is done - AND SO IS EVERY OTHER DROP OF
        THESE VERY BYTES (a copy put in by hand, then dropped on the panel because its note said so): what it would bring is
        there. Never by a size alone: an app folder, which has no checksum of its own, is the same only file for file, byte for
        byte (_ident).

        `on` (4.0.3): the consoles (fleet ids) the press brought it to, when it was for those alone - then it is done THERE, and
        whoever asks how far it has come asks every other console of its platform (server.py Handler._pl_drop_word). None: a
        press for every console of its platform, done for all of them, as before."""
        path, _s, tail = str(key).partition("|")
        with self.lock:
            if on is None:
                self.ended.add(key)
            else:
                self.ended_on.setdefault(key, set()).update(on)
            rows = [u for x in self._last for u in x["units"] if self.key(u).partition("|")[2] == tail]
        mine = self._ident(path)
        same = [self.key(u) for u in rows if self._ident(u["path"]) == mine]
        with self.lock:
            if on is None:
                self.ended.update(same)
            else:
                for k in same:
                    self.ended_on.setdefault(k, set()).update(on)

    def ended_where(self, key):
        """(done everywhere, the consoles it is done on): what the presses of this unit came to (end)."""
        with self.lock:
            return key in self.ended, frozenset(self.ended_on.get(key) or ())

    def _ident(self, path):
        """What is in an app folder: the name and the checksum of every file in it. (Nothing is in a file: its own checksum is
        in its key.)"""
        out = []
        for p, rel in self._app_files({"path": path}):
            try:
                out.append((rel, P.sha256_cached(p)))
            except OSError:
                out.append((rel, p))                      # (what cannot be read is the same as nothing else)
        return sorted(out)

    @staticmethod
    def item_key(it):
        return "%s|%s" % (it.get("id"), str(it.get("platform") or "").upper())

    def about(self, it, u):
        """A PRESS OF THIS ITEM WAS MADE IN THIS RUN, on the drop the list showed for it (u, or None for none): what its own Queue
        row reads (pressed) - that drop, with a helper put in beside it (_join), and no other file."""
        with self.lock:
            self.pressed[self.item_key(it)] = set([u["drop"]] + list(u.get("with") or [])) if u else set()
            while len(self.pressed) > 400:
                self.pressed.pop(next(iter(self.pressed)))

    def pressed_on(self, it):
        """The drops the last press of this item in this run was made on, by name: what is written down with what it owes a
        console (server.py pl_owed_press), so that its row, started again by the next run, reads them and no other file."""
        with self.lock:
            return sorted(self.pressed.get(self.item_key(it)) or ())

    def release(self, cfg, it, rel, u=None, held=False):
        """The release of `it` with the Updates folder in it: `rel`, its project's, unless the drop is better (see the module).

        `u`: the drop, when the caller has it (`own`: this is the press its drop on the panel made). `held`: a console has the
        item. `local` names the drop. `unproven`: no project is known to have published these bytes, so nothing may ever be
        written down that says it did."""
        u = self.unit(it) if u is None else u
        if u is None:
            return rel
        rel = rel or {}
        local = {"name": u["drop"]}
        tag = "" if rel.get("error") else str(rel.get("tag") or "")
        v = u["version"]
        c = P.version_cmp(v, tag) if v and tag else None
        # A PERSON'S WORD - a file dropped on the panel - COUNTS FOR THE PRESS IT MADE, and for no later one: a drop whose
        # delivery failed, or that is still there, is any other file of the folder from then on.
        word = bool(u["word"] and u.get("own"))
        for a in () if rel.get("error") else rel.get("assets") or []:
            if u["sha"] and (a.get("digest") or c in (0, None)) and P.proves_release(a, {"sha256": u["sha"], "size": u["size"], "same_size": it.get("same_size"),
                                                 "shape": "folder" if u["kind"] == "app" else ""}):
                # THE PROJECT'S OWN FILE: its release, which need not be downloaded.
                mine = dict(a, here=u["path"], here_sha=u["sha"], drop=True)
                return dict(rel, local=local, assets=[mine if b is a else self._with(b, it, u) for b in rel["assets"]])
        if c == 0 or (tag and c != 1 and not word):
            return rel                                    # (the same version again is the project's: it says which bytes are right)
        if not v and not word and (it.get("have") is not False or held):
            return rel                                    # nobody can tell whether it is newer than what is there
        if v and u["from"] != "known" and not re.match("[0-9]", tag):
            v = "v" + v.lstrip("vV")                      # as this project writes its own
        name = self._named(it, u)
        asset = {"name": name, "size": u["size"], "url": "", "here": u["path"], "here_sha": u["sha"], "drop": True,
                 "digest": ("sha256:" + u["sha"]) if u["sha"] else ""}
        more = [{"name": os.path.basename(p), "size": sig[0], "url": "", "here": p, "here_sha": P.sha256_cached(p), "digest": ""}
                for p, _rel, sig in self._helpers(it, u)]
        return {"repo": rel.get("repo") or it.get("repo") or "", "tag": v, "url": "", "published": "", "prerelease": False,
                "assets": [asset] + more, "here": True, "local": local, "unproven": True}

    @staticmethod
    def _named(it, u):
        """What the file of a local release is called: A PAYLOAD GOES BY THE NAME ITS PROJECT PUBLISHES - the one known-versions
        has for these very bytes, else the entry's one name (`file_as`) -, else BY THE NAME THIS PC'S COPY GOES BY (the item's
        `file`) with its own version in it; whatever the person's copy is called, so that it replaces the older copy on this PC
        in place and is the same payload to the console, as an update from the project's page is (P.own_copy). Anything else
        by its own name (an app folder: its archive's).

        NEVER ANOTHER BUILD UNDER THE NAME OF THE ONE THIS PC HOLDS: a project may publish one for each console model
        (P._same_build). Where the two names are two builds, version aside, and either is one its project publishes, the file
        keeps its own name; whether it replaces the copy here is the download lane's to say, by that copy's bytes (P.own_copy)."""
        if u["kind"] == "app":
            return "%s.zip" % u["tid"]
        if u["kind"] in ("elf", "bin"):
            rec = P.known_versions().get(u["sha"]) or {}
            if rec.get("asset") and str(rec.get("from") or "").strip().lower() == str(it.get("repo") or "").strip().lower():
                return os.path.basename(str(rec["asset"]).replace("\\", "/"))
            if it.get("file_as"):
                return os.path.basename(str(it["file_as"]).replace("\\", "/"))
            if it.get("file") and (P._build_stem(it["file"]) == P._build_stem(u["name"])
                                   or not Drops._published(it, (it["file"], u["name"]))):
                return _versioned(str(it["file"]), u["version"], os.path.splitext(u["name"])[1])
        return P.plain_name(u["name"])

    @staticmethod
    def _published(it, names):
        """Is one of these names a build its item's project publishes: the name, version aside, of a file known-versions has
        from that project, or the one the entry's `asset` picks out of its releases?"""
        repo, needle = str(it.get("repo") or "").strip().lower(), str(it.get("asset") or "").lower()
        stems = set(P._build_stem(n) for n in names)
        return any(needle and needle in P.plain_name(n).lower() for n in names) or bool(repo and any(
            isinstance(r, dict) and r.get("asset") and str(r.get("from") or "").strip().lower() == repo
            and P._build_stem(os.path.basename(str(r["asset"]).replace("\\", "/"))) in stems for r in P.known_versions().values()))

    @staticmethod
    def _wants(it):
        return [str(x.get("asset") or "").lower() for x in (it or {}).get("extras") or [] if isinstance(x, dict) and x.get("asset")]

    def _helpers(self, it, u):
        """The files of the drop that an item does not work without (its `extras`) - in what an archive held too, and beside it."""
        want = self._wants(it)
        if not want:
            return []
        with self.lock:
            x = next((d for d in self._last if d["name"] == u["drop"] and any(v["path"] == u["path"] for v in d["units"])), None)
        files = ((u["inner"][1] if u.get("inner") else []) + [f for f in x["files"] if all(f[0] != a[0] for a in x["arcs"])]) if x else []
        return [f for f in files if f[0] != u["path"] and any(w in os.path.basename(f[0]).lower() for w in want)]

    def stray_helpers(self, x):
        """The helpers in a drop that none of its items has a use for: another item's, said as that item's (`args`)."""
        used = set(f[0] for u in x["units"] for f in self._helpers(u["row"], u))
        return [o for o in x["odd"] if o.get("why") == "phb_drop_helper" and o["path"] not in used]

    def _with(self, a, it, u):
        hit = [p for p, _rel, _s in self._helpers(it, u) if os.path.basename(p).lower() == str(a.get("name") or "").lower()
               and "sha256:" + P.sha256_cached(p) == str(a.get("digest") or "").lower()]
        return dict(a, here=hit[0], here_sha=P.sha256_cached(hit[0])) if hit else a

    def ready(self, cfg, it, asset, job=""):
        """The asset as the download lane takes it: an app FOLDER becomes the archive that lane opens - when it is asked for, and
        made the same way every time. No checksum of it is the project's, so it states none. IT IS THE ROW'S (`job`) WHILE THAT
        ROW RUNS, and no longer (done_with): a second copy of a whole app is never left in the Updates folder."""
        src = str(asset.get("here") or "")
        if not asset.get("drop") or not os.path.isdir(src):
            return asset
        with self.lock:
            u = next((v for x in self._last for v in x["units"] if v["path"] == src), None)
        u = u or self.unit(it) or {}
        up, out = os.path.dirname(src), os.path.join(folder(cfg), OPENED, "%s.zip" % (u.get("tid") or os.path.basename(src)))
        trees = [src] + [os.path.join(up, d) for d in sorted(it.get("data_dirs") or {}) if u.get("rel") and os.path.isdir(os.path.join(up, d))]
        if job:
            with self.lock:
                self.made[out] = str(job)
        pcfolders.guard_write(out, cfg, "make an archive in")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with zipfile.ZipFile(out + ".part", "w", zipfile.ZIP_STORED, allowZip64=True) as z:
            z.comment = P.PACKED_MARK
            for t in trees:
                rows, top = [], u.get("tid") if t == src else os.path.basename(t)
                self._walk(t, t, rows, time.time())
                for p, rel, _sig in rows:
                    if _junk(rel):
                        continue
                    i = zipfile.ZipInfo("%s/%s" % (top, rel), (2020, 1, 1, 0, 0, 0))
                    with io.open(p, "rb") as a, z.open(i, "w", force_zip64=True) as b:
                        shutil.copyfileobj(a, b, 1 << 20)
        os.replace(out + ".part", out)
        return dict(asset, here=out, here_sha=P.sha256(out), size=os.path.getsize(out), digest="")

    def done_with(self, cfg, job):
        """That row has ended, however: the archives made for it (ready) go."""
        with self.lock:
            mine = [p for p, j in self.made.items() if j == str(job or "-")]
            for p in mine:
                self.made.pop(p, None)
        for p in mine:
            try:
                for q in (p, p + ".part"):
                    if os.path.isfile(q):
                        self._gone(cfg, q)
                os.rmdir(os.path.dirname(p))
            except pcfolders.RealRootRefused as e:
                print("[updates] %s" % e)
            except OSError:
                pass                                      # (something else lies there)

    # ---- afterwards --------------------------------------------------------------------------------------------------------
    @staticmethod
    def variant_file(it, u):
        """The name one build of several lands under on this PC (4.0.2): its variant's file_as - kstuff-14xx.elf beside the item's
        kstuff.elf, never over it -, or "" for a unit that is no variant's."""
        vs = it.get("variants") if isinstance(it.get("variants"), list) else []
        var = next((v for v in vs if isinstance(v, dict) and u.get("variant") and v.get("asset_name") == u["variant"]), None)
        return os.path.basename(str(var.get("file_as") or u["variant"]).replace("\\", "/")) if var else ""

    def in_folder(self, cfg, u):
        """Does the item's own folder on this PC hold these very bytes? (One build of several: in its own file there.)"""
        lp = P.local_path(cfg, u["row"])
        if not lp or u["row"].get("root_id") not in (None, "", pcfolders.MAIN_SHOP_ROOT_ID):
            return False
        if self.variant_file(u["row"], u):
            lp = os.path.join(os.path.dirname(lp), self.variant_file(u["row"], u))
        if u["kind"] == "app":
            return os.path.isdir(lp) and all(_same_file(p, os.path.join(lp, *r.split("/"))) for p, r in self._app_files(u))
        if u["kind"] == "zip":
            return os.path.isdir(lp) and (str(P.read_release_doc(lp).get("sha256") or "") == u["sha"] or bool(
                P.archive_of_folder(lp) and P.sha256_cached(P.archive_of_folder(lp)) == u["sha"]) or self._opened_beside(lp, u))
        return os.path.isfile(lp) and _same_file(u["path"], lp)

    @staticmethod
    def _opened_beside(lp, u):
        """Was the app opened from these very bytes - the archive kept beside it once it was (P.UNPACKED_SUFFIX)? An archive that
        says no version gets no release note to say so."""
        up = os.path.dirname(lp)
        try:
            return any(os.path.getsize(os.path.join(up, n)) == u["size"] and P.sha256_cached(os.path.join(up, n)) == u["sha"]
                       for n in os.listdir(up) if n.lower().endswith(".zip" + P.UNPACKED_SUFFIX))
        except OSError:
            return False

    def _app_files(self, u):
        rows = []
        self._walk(u["path"], u["path"], rows, time.time())
        return [(p, rel) for p, rel, _s in rows if not _junk(rel)]

    def _proven(self, cfg, x, p, rel):
        """Is this file of a drop proven to lie in an item's own folder? (An archive is judged by what was in it: clean.)"""
        if _junk(rel):
            return True
        same = next((o["same"] for o in x["odd"] if o.get("same") and o["path"] == p), None)
        if same is not None:
            return _same_file(p, P.local_path(cfg, same) or "")
        for u in x["units"]:
            it, lp = u["row"], P.local_path(cfg, u["row"])
            if p == u["path"]:
                return self.in_folder(cfg, u)
            if u["kind"] == "app" and p.startswith(u["path"] + os.sep):
                return bool(lp) and _same_file(p, os.path.join(lp, os.path.relpath(p, u["path"])))
            if u["kind"] == "app" and self._tree_of(u, rel, u["rel"].rpartition("/")[0]):
                tail = os.path.relpath(p, os.path.dirname(u["path"]))
                return bool(lp) and _same_file(p, os.path.join(os.path.dirname(lp), P.EXTRAS_DIR, tail))
            mine = next((r for q, r in u["beside"] if q == p), None)
            if mine is not None:
                home = self.home(cfg, it)
                data = dict((str(k).lower(), k) for k in (it.get("data_files") or {}))
                dest, body = self._goes(cfg, it, home, data, p, mine) if home else ("", None)
                return bool(dest) and (_same_file(p, dest) or (body is not None and body == P._bytes_of(dest)))
            if any(p == h[0] for h in self._helpers(it, u)):
                return _same_file(p, os.path.join(P.write_folder(cfg, it) or "", os.path.basename(p)))
        return False

    @staticmethod
    def copies(x):
        """Is all a drop put there by hand holds that could be used a payload of the person's own that this PC has already, byte
        for byte (_resolve `same`)? Then there is nothing left to do with it."""
        return bool(x["odd"] and not (x["units"] or x["word"] or x["reading"]) and all(o.get("same") for o in x["odd"]))

    def clean(self, cfg, x):
        """Take away what a finished drop has no more use for. What a person dropped on the panel is a copy this app made, and goes
        whole; of what they put into the folder themselves only what is proven to be in the item's own (_proven). How many files
        went: nothing is written down or said when none did.

        AN ARCHIVE STAYS WHILE ANYTHING IN IT WAS NOT USED; of what this app opened of it, what was used goes, and what was not
        is counted as left. Its press is forgotten either way: the same file put back later is looked at again."""
        self._forget(x)
        if x["word"]:
            return self.drop_out(cfg, x)
        left, gone, keep = 0, 0, set()
        for p, rel, sig in x["files"]:
            try:
                same = _sig_of(os.stat(p)) == sig
            except OSError:
                continue
            arc = next((a for a in x["arcs"] if a[0] == p), None) if same else None
            bad = [q for q, r, _s in arc[2] if not self._proven(cfg, x, q, r)] if arc else []
            if bad:
                keep.add(arc[1])
                gone += sum(1 for q, _r, _s in arc[2] if q not in bad and self._gone(cfg, q))
                left += len(bad)
                continue
            if same and (arc is not None or self._proven(cfg, x, p, rel)) and self._gone(cfg, p):
                gone += 1
            else:
                left += 1
        self._empty(cfg, x, keep)
        if gone:
            self._say(cfg, x["name"], kept=left or None)
            print("[updates] %s: used%s" % (x["name"], "" if not left else ", %d file(s) of it stay in the Updates folder" % left))
        return gone

    def drop_out(self, cfg, x):
        """Take a drop of the panel's away whole. How many files went."""
        self._forget(x)
        gone = sum(1 for p, _rel, _sig in x["files"] if self._gone(cfg, p))
        self._empty(cfg, x)
        self._say(cfg, x["name"], word=None, plat=None, kept=None, named=None)
        return gone

    def _forget(self, x):
        with self.lock:
            for u in x["units"]:
                self.ended.discard(self.key(u))
                self.ended_on.pop(self.key(u), None)
                self.going.pop(self.key(u), None)

    def _gone(self, cfg, p):
        root = os.path.normcase(os.path.abspath(folder(cfg))) + os.sep
        if not os.path.normcase(os.path.abspath(p)).startswith(root):
            return False
        pcfolders.guard_write(p, cfg, "remove")
        return _remove(p)

    def _empty(self, cfg, x, keep=()):
        """The folders a clean-up left empty go - never through a link to somewhere else. What this app opened of an archive goes
        whole, unless the archive stays (`keep`)."""
        for _p, at, _inner in x["arcs"]:
            if at in keep or _linked(at):
                self._prune(at, False)
                continue
            shutil.rmtree(at, ignore_errors=True)         # (what this app opened of it)
            try:
                os.rmdir(os.path.dirname(at))
            except OSError:
                pass
        for top in x["tops"]:
            self._prune(top)

    @staticmethod
    def _prune(top, itself=True):
        if not os.path.isdir(top) or _linked(top):
            return
        walked = []
        for dp, dn, _fn in os.walk(top):
            dn[:] = [d for d in dn if not _linked(os.path.join(dp, d))]       # (a junction is somebody else's folder)
            walked.append(dp)
        for dp in reversed(walked if itself else walked[1:]):
            try:
                os.rmdir(dp)
            except OSError:
                pass

    def sweep(self, cfg, rows, now=None):
        """What this app made itself and nothing is about any more: opened archives, uploads that stopped a day ago, and an
        archive made of an app folder that no running row is copying (ready) - whatever else lies in the folder."""
        root, now = folder(cfg), time.time() if now is None else now
        used = set(os.path.normcase(at) for x in rows for _p, at, _i in x["arcs"])
        with self.lock:
            used.update(os.path.normcase(p + e) for p in self.made for e in ("", ".part"))
        if any(x["reading"] for x in rows):
            return
        for sub, old in ((OPENED, 0.0), (INCOMING, BATCH_KEEP_S)):
            d = os.path.join(root, sub)
            for n in os.listdir(d) if os.path.isdir(d) else ():
                p = os.path.join(d, n)
                try:
                    if os.path.normcase(p) in used or (old and now - os.stat(p).st_mtime < old):
                        continue
                    pcfolders.guard_write(p, cfg, "remove")
                except OSError:
                    continue
                shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else _remove(p)
            try:
                os.rmdir(d)
            except OSError:
                pass

    # ---- what the panel sends ------------------------------------------------------------------------------------------------
    def batch_dir(self, cfg, batch):
        return os.path.join(folder(cfg), INCOMING, batch)

    def first(self, cfg, batch):
        """The name of the first thing a batch holds, as it was dropped: what a refusal of it is about. "" for none - nothing of
        it was stored, or only what is left out (working)."""
        try:
            return sorted((n for n in os.listdir(self.batch_dir(cfg, batch)) if not working(n)), key=str.lower)[0]
        except (OSError, IndexError):
            return ""

    def forget_batch(self, cfg, batch):
        """A batch that is not taken leaves nothing behind."""
        src = self.batch_dir(cfg, batch)
        with self.lock:
            self.counts.pop(batch, None)
            try:
                if os.path.isdir(src) and not _linked(src):
                    pcfolders.guard_write(src, cfg, "remove")
                    shutil.rmtree(src, ignore_errors=True)
            except pcfolders.RealRootRefused as e:
                print("[updates] %s" % e)
            try:
                os.rmdir(os.path.dirname(src))
            except OSError:
                pass                                      # (another one is still arriving)

    def take(self, cfg, batch, plat, files=None, helpers=()):
        """A finished upload becomes a drop, or one for each thing in it: their names. None when not everything arrived - and then
        nothing of it is kept.

        THE FILES OF ONE RELEASE ARE ONE DROP, also when they were picked one by one: with a document among them, or with a file
        that an item does not work without (`helpers`, helper_names), they are put into one folder, named after the one that can
        be used. A file being written, or a program's backup, is no part of it (working): it is left out, the drop is not refused."""
        src = self.batch_dir(cfg, batch)
        rows = []
        self._walk(src, src, rows, time.time())
        for p, _rel, _s in [r for r in rows if working(r[1])]:
            _remove(p)
        rows = [r for r in rows if not working(r[1])]
        if not rows or (files is not None and len(rows) != files):
            self.forget_batch(cfg, batch)
            return None
        # A NAME THE FOLDER NEVER READS is no drop: a system file (Thumbs.db, .DS_Store) goes at once, and a leading dot is
        # left off the name it is put in under - else it would lie in the Updates folder for ever, unread and never cleaned.
        gone = [r for r in rows if _junk(r[1].split("/", 1)[0]) or not r[1].split("/", 1)[0].strip(".")]
        for p, _rel, _s in gone:
            _remove(p)
        rows = [r for r in rows if r not in gone]
        if not rows:
            self.forget_batch(cfg, batch)
            return []
        root, tops = folder(cfg), sorted(set(r[1].split("/", 1)[0] for r in rows), key=str.lower)
        bears = [t for t in tops if any(r[1].split("/", 1)[0] == t and (
            r[1].lower().endswith(BEARING) or r[1].lower().endswith("eboot.bin")) for r in rows)]
        helps = [t for t in bears if os.path.isfile(os.path.join(src, t)) and is_helper(t, helpers)]
        out = []
        pcfolders.guard_write(os.path.join(root, tops[0].lstrip(".")), cfg, "put a drop into")
        with self.lock:
            # ONE RELEASE is at most ONE thing that can be used, with its documents and helpers - the rule look() has for loose
            # files. Two or more that can be used are each a drop of their own, so none of them is filed under another's name.
            if bears and len([t for t in bears if t not in helps]) <= 1 and (len(bears) < len(tops) or (helps and len(helps) < len(bears))):
                lead = min([t for t in bears if t not in helps] or bears, key=lambda t: (os.path.isdir(os.path.join(src, t)), t.lower()))
                to = self._free(os.path.join(root, (os.path.splitext(lead)[0] if os.path.isfile(os.path.join(src, lead)) else lead).lstrip(".") or "drop"), True)
                self._prune(src, False)
                os.rename(src, to)
                out.append((os.path.basename(to), ""))
            else:
                for t in tops:
                    to = self._free(os.path.join(root, t.lstrip(".")), os.path.isdir(os.path.join(src, t)))
                    os.rename(os.path.join(src, t), to)
                    out.append((os.path.basename(to), t))
                shutil.rmtree(src, ignore_errors=True)
            self.counts.pop(batch, None)
            try:
                os.rmdir(os.path.dirname(src))
            except OSError:
                pass                                      # (another one is still arriving)
            for n, was in out:
                # (A name that was taken is changed; what the person called it is what they are told, and what a tile is called.)
                self._say(cfg, n, word=1, plat=plat, named=was if was and was != n else None)
        return [n for n, _was in out]

    @staticmethod
    def _free(path, folder=False):
        """`path`, or the first "<name> (2)" beside it that nothing has - for a folder after its whole name."""
        if os.path.basename(path).upper() in HINTS:
            path += " files"
        if not folder:
            return P._free_name(path)
        k, out = 1, path
        while os.path.lexists(out):
            k += 1
            out = "%s (%d)" % (path, k)
        return out
