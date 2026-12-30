# -*- coding: utf-8 -*-
"""Gate: the first 4.0.0 start, end to end - the companion itself moves a 3.99.5 PC's folders (CONTRACT C3,
Tests (C) "End to end").

companion/server.py is STARTED (in the sandbox of tools/test_real_roots.py: the real-folder guard in place
before its first line, no network but 127.0.0.1, no browser, no tray) on a FAKE system drive inside the
temporary folder - PMS_TEST_MODE=1, PMS_SYSTEM_DRIVE=<tmp>\\fakeC, PMS_ALLOW_MIGRATION=1, which
pcfolders.may_migrate() honours only because that drive is inside the temporary folder - with a config
shaped like a 3.99.5 PC's (library.local_paths naming the fake drive's Mutant Games, no payloads). The
fake drive is seeded from tools/fixtures/legacy_tree.json: the shapes of the folders (CUSA/PPSA-named
packages, unsafe names, nested game folders, a split set, a .ffpfsc, a folder dump, payload and homebrew
groups with release notes, an extra folder) - names invented, small files.

  s1        both folders move with two renames (relative path, size and mtime of every file kept);
            the journal says done; the config is downgrade-safe and saved (config_rev 2, local_paths
            and payloads.root naming the new places); hashes.json follows; /api/library's install
            keys are the ones 3.99.5's own Library (git 8401f8a, loaded with `git cat-file`) gives the
            same files; /api/payloads lists the same items as the 3.99.5 folder held.
  restart   a second start changes nothing: the drive, the journal, the config and hashes.json as
            they were.
  s2        a 3.99.5 started in between (a downgrade) recreated the legacy trees with new files and
            put its folder back into the config: the next 4.0.0 start merges them - a new file moves,
            a name already taken is left where it is and listed, emptied folders go, the config is
            downgrade-safe again.
  inuse     a file of the games folder held open by this test: the payloads move, the games wait
            (partial; the 3.99.5 folder stays a library root); closed, the next start finishes.
  noallow   the same fake drive and config, PMS_ALLOW_MIGRATION not set: a test-mode companion that did
            not ask for the migration moves nothing and writes no journal (CONTRACT C0.4; the gate's
            other half - the dynamic part of tools/test_real_roots.py, perturbation (1b) - runs the
            same perturbation against the real-folder trap).

    python tools/test_migration_e2e.py                    every case
    python tools/test_migration_e2e.py --perturb          break each behaviour (an in-memory copy of
                                                          server.py, pcfolders.py or payloads.py in the
                                                          started companion), run EVERY case, and
                                                          require the checks it names to go red
    python tools/test_migration_e2e.py --replica <json>   the same s1/restart over a zero-byte replica
                                                          of a listing ({"files": [{"path"}]} or a list
                                                          of paths relative to the drive; never
                                                          committed)
"""
# PERTURBED: the config not rewritten after the move -> s1: the config is downgrade-safe and saved (config_rev 2, local_paths and payloads.root name the new places)
# PERTURBED: the hash cache not rewritten after the move -> s1: hashes.json follows the moved files
# PERTURBED: main() never moves the folders (migrate_main_drive returns at once) -> s1: both folders moved into Mutant Shop, every file kept (path, size, mtime)
# PERTURBED: the companion takes itself for a second copy and never starts -> s1: the companion came up on the fake drive with the migration allowed
# PERTURBED: the journal never written -> s1: the journal (folders-4.0.0.json beside the config) says done: payloads and games moved
# PERTURBED: main-drive keys lower-cased -> s1: /api/library's install keys are the ones 3.99.5's own Library gives the same files
# PERTURBED: the payload panel reads the 3.99.5 payload folder after the move (source_root returns DEFAULT_SRC) -> s1: /api/payloads lists what the 3.99.5 folder held, the same ids and paths
# PERTURBED: /api/pc/storage says nothing about the move -> s1: /api/pc/storage names the new main folder and the move
# PERTURBED: the journal written on every start -> restart: a second start changes nothing - the drive, the journal and hashes.json as they were
# PERTURBED: the main games folder named again on every start (downgrade_safe_config) -> restart: ...and the config says what it said (nothing rewritten by the move)
# PERTURBED: a name already taken in the new folder not listed as left behind -> s2: after a downgrade, the next start merges: a new file moves, a taken name stays where it is and is listed, emptied folders go
# PERTURBED: downgrade_safe_config names the new games folder twice when the list already holds it -> s2: ...and the config names the new places again (the 3.99.5 folder it had put back is replaced)
# PERTURBED: the 3.99.5 games folder is never a library root (legacy roots dropped) -> inuse: a file of the games folder held open - the payloads move, the games wait (partial), and the 3.99.5 games folder stays a library root; s2: the moved game is listed under 3.99.5's key, and the file left behind is still listed
# PERTURBED: a games folder's merge moves nothing (every name taken) -> inuse: closed, the next start finishes the move (done)
# PERTURBED: the main drive is moved without may_migrate() (the server's gate removed, migrate handed an explicit fs) -> noallow: a test-mode companion that did not ask (no PMS_ALLOW_MIGRATION) moves nothing on the fake drive - no Mutant Shop, no journal
import importlib.util
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
SERVER_PY = os.path.join(COMPANION, "server.py")
FIXTURE = os.path.join(HERE, "fixtures", "legacy_tree.json")
WEB_DIR = os.path.join(ROOT, "web")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "fixtures"))
sys.path.insert(0, COMPANION)

import test_real_roots as RR                                          # noqa: E402 - the sandboxed child
import pkg_builder as PB                                              # noqa: E402
import pcfolders as PF                                                # noqa: E402 - test mode, guard hook
PF.install_guard_hook()

REF_COMMIT = "8401f8a"
MS, LG, LP = "Mutant Shop", "Mutant Games", "Mutant Payloads & HomeBrews"
AGE = 7200
RESULTS = []
j = os.path.join


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, ("  -> " + str(detail)[:600]) if not cond else ""))
    return bool(cond)


def nc(p):
    return os.path.normcase(os.path.abspath(p or ""))


# ------------------------------------------------------------------------------------------------ #
# the fake drive                                                                                   #
# ------------------------------------------------------------------------------------------------ #
def _bytes_of(e):
    mk = e.get("make")
    if mk == "ps4":
        return PB.cnt(title=e.get("title") or "Game", title_id=e["title_id"], category=e.get("category", "gd"),
                      app_ver=e.get("app_ver", "01.00"), pfs_size=0x800)
    if mk == "ps5":
        return PB.fih(title_id=e["title_id"], title=e.get("title") or "Game")
    if mk == "ps5_app":
        return PB.fih(title_id=e["title_id"], title=e.get("title") or "App", content_type=PB.CT_PS5_APP,
                      content_flags=0x06020000)
    if mk == "filler":
        return b"\x00" * int(e.get("size") or 0)
    if mk == "param_json":
        return PB.param_json(title_id=e["title_id"], titles={"en-US": e.get("title") or "Dump"})
    if mk == "elf":
        return b"\x7fELF\x02\x01\x01" + b"\x00" * 57 + os.path.basename(e["path"]).encode("ascii")
    if mk == "note":
        return json.dumps({"tag": e.get("tag", ""), "repo": e.get("repo", ""), "asset": e.get("asset", ""),
                           "at": 1700000000}).encode("utf-8")
    if mk == "text":
        return (e.get("text") or "").encode("utf-8")
    return b""


def seed(fake, entries):
    for e in entries:
        p = j(fake, *e["path"].split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(_bytes_of(e))
    age(fake)


def age(root, secs=AGE):
    old = time.time() - secs
    for dp, dn, fn in sorted(os.walk(root), key=lambda x: -len(x[0])):
        for n in fn:
            os.utime(j(dp, n), (old, old))


def files_of(root):
    """{relative path: (size, mtime_ns)} of every file under root."""
    out = {}
    for dp, dn, fn in os.walk(root):
        for n in fn:
            p = j(dp, n)
            st = os.stat(p)
            out[os.path.relpath(p, root)] = (st.st_size, st.st_mtime_ns)
    return out


def listing(root):
    """Every file AND folder under root with its mtime: a folder made and removed again still shows."""
    out = {".": os.stat(root).st_mtime_ns}
    for dp, dn, fn in os.walk(root):
        for n in dn + fn:
            p = j(dp, n)
            st = os.lstat(p)
            out[os.path.relpath(p, root)] = (os.path.isdir(p), st.st_size, st.st_mtime_ns)
    return out


def moved_name(rel):
    """Where 4.0.0 puts a file of a 3.99.5 folder (C2)."""
    parts = rel.split(os.sep)
    if parts[0] == LG:
        return os.sep.join([MS, "Games"] + parts[1:])
    if parts[0] == LP:
        return os.sep.join([MS] + parts[1:])
    return rel


# ------------------------------------------------------------------------------------------------ #
# the companion, started on the fake drive                                                         #
# ------------------------------------------------------------------------------------------------ #
def _free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]
    finally:
        s.close()


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _get(port, path, timeout=60):
    with _OPENER.open("http://127.0.0.1:%d%s" % (port, path), timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def start_companion(tmp, fake, cfg_path, tag, asks=("/api/library", "/api/payloads", "/api/pc/storage"),
                    allow=True):
    """Start companion/server.py on the fake drive, wait for it, ask `asks`, stop it. Returns
    ({path: answer}, its log text). allow=False: no PMS_ALLOW_MIGRATION (a test that did not ask)."""
    extra = {"PMS_ALLOW_MIGRATION": "1"} if allow else {}
    port = _free_port()
    with io.open(cfg_path, encoding="utf-8") as f:
        doc = json.load(f)
    doc.setdefault("companion", {})
    doc["companion"].update({"host": "127.0.0.1", "port": port})
    with io.open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
    child = RR.write_child(tmp)
    log_path = j(tmp, "server-%s.log" % tag)
    answers = {}
    with open(log_path, "w", encoding="utf-8", errors="replace") as logf:
        proc = subprocess.Popen([sys.executable, "-B", child, "sandbox-server", "loopback", SERVER_PY, ""],
                                cwd=tmp, stdout=logf, stderr=subprocess.STDOUT,
                                env=dict(RR.child_base_env(), PMS_TEST_MODE="1", PMS_CONFIG=cfg_path,
                                         PMS_SYSTEM_DRIVE=fake, **extra))
        try:
            deadline = time.time() + 180
            while time.time() < deadline:
                if proc.poll() is not None:
                    break
                try:
                    answers["/api/health"] = _get(port, "/api/health", timeout=5)
                    break
                except Exception:                                    # noqa: BLE001
                    time.sleep(1.0)
            if "/api/health" in answers:
                for p in asks:
                    try:
                        answers[p] = _get(port, p, timeout=120)
                    except Exception as e:                            # noqa: BLE001
                        answers[p] = {"_error": repr(e)}
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=20)
                except Exception:                                    # noqa: BLE001
                    proc.kill()
            RR.drop_test_dir(proc.pid)
    with open(log_path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    plog = j(os.path.dirname(cfg_path), "pms.log")
    if os.path.isfile(plog):
        with open(plog, encoding="utf-8", errors="replace") as f:
            text += "\n" + f.read()
    RR._note_applied(text)
    return answers, text


def write_config(cfg_path, doc):
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    base = {"consoles": [], "ps5_ip": "", "ps4_ip": "", "psn_block": {"enabled": False},
            "device": {"id": "e2emigration0001", "name": "e2e"}}
    base.update(doc)
    with io.open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(base, f, indent=2)


def read_json(p):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def mtime_of(p):
    """st_mtime_ns, or None when the file is not there (a perturbed run may not have written it)."""
    try:
        return os.stat(p).st_mtime_ns
    except OSError:
        return None


def size_of(p):
    try:
        return os.stat(p).st_size
    except OSError:
        return None


def bytes_of(p):
    try:
        with open(p, "rb") as f:
            return f.read()
    except OSError:
        return None


# ------------------------------------------------------------------------------------------------ #
# 3.99.5's own key algorithm, from git                                                             #
# ------------------------------------------------------------------------------------------------ #
def git_blob(spec):
    """`<commit>:<path>` from this repository's history, read with `git cat-file --batch` (the object
    name on stdin): reading a file out of git is not starting it."""
    r = subprocess.run(["git", "-C", ROOT, "cat-file", "--batch"], input=(spec + "\n").encode("utf-8"),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    head, _sep, rest = r.stdout.partition(b"\n")
    parts = head.split()
    if len(parts) != 3 or parts[1] != b"blob":
        raise RuntimeError("%s is not in this repository's history (%r)" % (spec, head[:80]))
    return rest[:int(parts[2])]


_R = []


def _no_icons(pm):
    """pkg_meta as 3.99.5's Library sees it, minus the icon it writes beside every parse: this test
    compares keys, and a freshly written image can be held by the system a moment after the test
    ends, leaving the temporary folder behind."""
    import types
    shim = types.ModuleType("pkg_meta_keys_only")
    shim.__dict__.update(pm.__dict__)
    shim.parse_pkg = lambda path, *a, **k: pm.parse_pkg(path)
    return shim


def keys_3995(tmp, roots):
    """{file name: [install keys]} as 3.99.5's Library (git 8401f8a) registers the files under `roots`
    - its renamer switched off (this compares keys, not names), its icons and catalogue kept away."""
    if not _R:
        d = j(tmp, "ref3995")
        os.makedirs(d)
        p = j(d, "server3995.py")
        with open(p, "wb") as f:
            f.write(git_blob(REF_COMMIT + ":companion/server.py"))
        spec = importlib.util.spec_from_file_location("server3995_e2e", p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod._real_print = lambda *a, **k: None
        mod.ICON_DIR = j(d, "icons")
        mod.pkg_meta = _no_icons(mod.pkg_meta)        # keys only: no icon file written (nothing to hold)
        mod.Library.normalise_pkg_names = lambda self, *a, **k: []
        mod.payload_engine = type("P", (), {"live_catalog": staticmethod(lambda cfg, web: ({"items": []}, ""))})
        mod.load_sources = lambda cfg: []
        _R.append(mod)
    R = _R[0]
    lib = R.Library({"library": {"local_paths": list(roots), "sources_file": ""}})
    lib.scan()
    out = {}
    for k, path in lib.file_registry.items():
        out.setdefault(os.path.basename(path), []).append(k)
    return out


def keys_now(answer):
    """{file name: [install keys]} of this PC's own items in a /api/library answer (an entry hosted by
    this PC: hosts[].local)."""
    out = {}
    for g in (answer or {}).get("games") or []:
        if not any(h.get("local") for h in (g.get("hosts") or [])):
            continue                                  # another PC's title
        for kind in ("base", "updates", "dlc"):
            for it in g.get(kind) or []:
                for p in ([it] + list(it.get("parts") or [])):
                    keys = out.setdefault(p.get("file") or "", [])
                    if p.get("install_key") and p.get("file") and p["install_key"] not in keys:
                        keys.append(p["install_key"])   # a split set's item is its first part too
    out.pop("", None)
    return out


def payload_items(answer):
    """{(platform, id, path)} of the items this PC's payload folder holds, from a /api/payloads answer
    or a catalogue."""
    out = set()
    for it in (answer or {}).get("items") or []:
        if it.get("path") and not it.get("offer") and not it.get("superseded"):
            out.add((it.get("platform"), it.get("id"), it.get("path")))
    return out


# ------------------------------------------------------------------------------------------------ #
# cases                                                                                            #
# ------------------------------------------------------------------------------------------------ #
def case_s1(tmp, entries, only_s1=False, replica=False):
    fake = j(tmp, "fakeC")
    os.makedirs(fake)
    seed(fake, entries)
    cfg_dir = j(tmp, "cfg")
    cfg_path = j(cfg_dir, "config.json")
    write_config(cfg_path, {"library": {"local_paths": [j(fake, LG)]}})      # 3.99.5's shape: no payloads
    before = files_of(fake)
    # what the 3.99.5 folder holds, as the payload panel reads it (read only, before the move)
    import payloads as P
    pl_before = payload_items(P.live_catalog({"payloads": {"root": j(fake, LP)}}, WEB_DIR)[0]) \
        if os.path.isdir(j(fake, LP)) else set()
    # the hash cache of the companion (beside its config in test mode) names two games by their old path
    cache = j(cfg_dir, ".cache")
    os.makedirs(cache)
    seeded = {}
    for rel in sorted(before):
        if rel.startswith(LG + os.sep) and rel.endswith(".pkg") and len(seeded) < 2:
            st = os.stat(j(fake, rel))
            seeded["%s|%d|%d" % (j(fake, rel), st.st_size, int(st.st_mtime))] = "%064x" % (len(seeded) + 1)
    with io.open(j(cache, "hashes.json"), "w", encoding="utf-8") as f:
        json.dump(seeded, f)
    ans, text = start_companion(tmp, fake, cfg_path, "s1")
    ok("s1: the companion came up on the fake drive with the migration allowed",
       "/api/health" in ans and "test mode: on" in text, text[-400:])
    after = files_of(fake)
    want = dict((moved_name(k), v) for k, v in before.items())
    ok("s1: both folders moved into Mutant Shop, every file kept (path, size, mtime)",
       after == want and not os.path.exists(j(fake, LG)) and not os.path.exists(j(fake, LP)),
       sorted(set(want) ^ set(after))[:6])
    jr = read_json(j(cfg_dir, PF.JOURNAL_NAME)) or {}
    ents = [e for e in (jr.get("drives") or {}).values() if e.get("main")]
    steps = dict((s.get("id"), s.get("result")) for s in ((ents[0].get("steps") if ents else None) or []))
    ok("s1: the journal (folders-4.0.0.json beside the config) says done: payloads and games moved",
       len(ents) == 1 and ents[0].get("state") == "done" and steps == {"payloads": "moved", "games": "moved"},
       jr)
    cfg = read_json(cfg_path) or {}
    lp = [nc(x) for x in ((cfg.get("library") or {}).get("local_paths") or [])]
    ok("s1: the config is downgrade-safe and saved (config_rev 2, local_paths and payloads.root name the "
       "new places)",
       cfg.get("config_rev") == 2 and lp == [nc(j(fake, MS, "Games"))]
       and nc((cfg.get("payloads") or {}).get("root")) == nc(j(fake, MS)), cfg.get("library"))
    hashes = read_json(j(cache, "hashes.json")) or {}
    ok("s1: hashes.json follows the moved files",
       len(hashes) == len(seeded) == 2
       and all(nc(k.rsplit("|", 2)[0]).startswith(nc(j(fake, MS, "Games")) + os.sep) for k in hashes)
       and sorted(hashes.values()) == sorted(seeded.values()), sorted(hashes))
    if only_s1:
        return
    now = keys_now(ans.get("/api/library"))
    try:
        old = keys_3995(tmp, [j(fake, MS, "Games")])
    except Exception as e:                                            # noqa: BLE001
        old = {"_error": repr(e)}
    common = [n for n in now if n in old]
    ok("s1: /api/library's install keys are the ones 3.99.5's own Library gives the same files",
       "_error" not in old and len(common) >= (3 if replica else 8)
       and all(sorted(now[n]) == sorted(old[n]) for n in common),
       ("_error" in old and old["_error"]) or [(n, now[n], old[n]) for n in common if sorted(now[n]) != sorted(old[n])][:4]
       or (len(common), sorted(now)))
    if not replica:
        pl_after = payload_items(ans.get("/api/payloads"))
        ok("s1: /api/payloads lists what the 3.99.5 folder held, the same ids and paths",
           pl_before and pl_before <= pl_after, sorted(pl_before ^ pl_after)[:6])
    st = ans.get("/api/pc/storage") or {}
    ok("s1: /api/pc/storage names the new main folder and the move",
       nc(st.get("main_root")) == nc(j(fake, MS)) and nc(st.get("games_root")) == nc(j(fake, MS, "Games"))
       and ((st.get("migration") or {}).get("drives") or {}) == (jr.get("drives") or {}), sorted(st))
    # ---- restart: zero operations ----
    snap = listing(fake)
    # (config.json is compared by what it says below: this test itself writes its port line into it)
    mt = dict((p, mtime_of(p)) for p in (j(cfg_dir, PF.JOURNAL_NAME), j(cache, "hashes.json")))
    jbytes = bytes_of(j(cfg_dir, PF.JOURNAL_NAME))
    ans2, _text2 = start_companion(tmp, fake, cfg_path, "restart")
    same = dict((p, mtime_of(p)) for p in mt)
    ok("restart: a second start changes nothing - the drive, the journal and hashes.json as they were",
       "/api/health" in ans2 and listing(fake) == snap and jbytes is not None
       and bytes_of(j(cfg_dir, PF.JOURNAL_NAME)) == jbytes and None not in mt.values() and same == mt,
       sorted(set(listing(fake)) ^ set(snap))[:6])
    cfg2 = read_json(cfg_path) or {}
    ok("restart: ...and the config says what it said (nothing rewritten by the move)",
       cfg2.get("library") == cfg.get("library") and cfg2.get("payloads") == cfg.get("payloads")
       and cfg2.get("config_rev") == 2, cfg2.get("library"))
    if replica:
        return
    # ---- S2: a 3.99.5 ran in between (a downgrade) ----
    new_game = j(fake, LG, "PS4", "New Game", "New-Game-CUSA00160.pkg")
    PB.write(new_game, PB.cnt(title="New Game", title_id="CUSA00160", pfs_size=0x800))
    clash = j(fake, LG, "PS5", "Digger-PPSA00105.pkg")                 # a name the new folder already has
    PB.write(clash, b"\x00" * 300)
    os.makedirs(j(fake, LG, "PS5"), exist_ok=True)
    new_elf = j(fake, LP, "Payloads", "PS5", "New Group", "new.elf")
    PB.write(new_elf, b"\x7fELF\x02\x01\x01" + b"\x00" * 57 + b"new")
    os.makedirs(j(fake, LP, "Payloads", "PS4"), exist_ok=True)
    os.makedirs(j(fake, LP, "Homebrews", "PS4"), exist_ok=True)
    age(j(fake, LG))
    age(j(fake, LP))
    doc = read_json(cfg_path) or {}
    doc.setdefault("library", {})["local_paths"] = [j(fake, LG), j(fake, MS, "Games")]    # 3.99.5's _adopt
    with io.open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
    clash_before = size_of(clash)
    kept_digger = size_of(j(fake, MS, "Games", "PS5", "Digger-PPSA00105.pkg"))
    ans3, _text3 = start_companion(tmp, fake, cfg_path, "s2")
    jr3 = read_json(j(cfg_dir, PF.JOURNAL_NAME)) or {}
    e3 = [e for e in (jr3.get("drives") or {}).values() if e.get("main")]
    left = [nc(x.get("path")) for x in ((e3[0].get("left_behind") if e3 else None) or [])]
    ok("s2: after a downgrade, the next start merges: a new file moves, a taken name stays where it is and "
       "is listed, emptied folders go",
       os.path.isfile(j(fake, MS, "Games", "PS4", "New Game", "New-Game-CUSA00160.pkg"))
       and os.path.isfile(j(fake, MS, "Payloads", "PS5", "New Group", "new.elf"))
       and os.path.isfile(clash) and size_of(clash) == clash_before and kept_digger is not None
       and size_of(j(fake, MS, "Games", "PS5", "Digger-PPSA00105.pkg")) == kept_digger
       and nc(clash) in left and not os.path.exists(j(fake, LP)) and not os.path.exists(j(fake, LG, "PS4"))
       and e3 and e3[0].get("state") == "done", (e3, os.listdir(fake)))
    cfg3 = read_json(cfg_path) or {}
    ok("s2: ...and the config names the new places again (the 3.99.5 folder it had put back is replaced)",
       [nc(x) for x in ((cfg3.get("library") or {}).get("local_paths") or [])] == [nc(j(fake, MS, "Games"))]
       and nc((cfg3.get("payloads") or {}).get("root")) == nc(j(fake, MS)), cfg3.get("library"))
    now3 = keys_now(ans3.get("/api/library"))
    ok("s2: the moved game is listed under 3.99.5's key, and the file left behind is still listed",
       now3.get("New-Game-CUSA00160.pkg") == ["New-Game-CUSA00160.pkg"]
       and len(now3.get("Digger-PPSA00105.pkg") or []) == 2, (now3.get("New-Game-CUSA00160.pkg"),
                                                              now3.get("Digger-PPSA00105.pkg")))


def case_inuse(tmp, entries):
    fake = j(tmp, "fakeU")
    os.makedirs(fake)
    seed(fake, [e for e in entries if e["path"].startswith((LG + "/PS4/Racer Game", LP + "/Payloads"))])
    held = j(fake, LG, "PS4", "Racer Game", "Racer-Game-CUSA00102.pkg")
    cfg_dir = j(tmp, "cfgU")
    cfg_path = j(cfg_dir, "config.json")
    write_config(cfg_path, {"library": {"local_paths": [j(fake, LG)]}})
    fh = open(held, "rb")
    try:
        ans, _text = start_companion(tmp, fake, cfg_path, "inuse", asks=("/api/pc/storage",))
    finally:
        fh.close()
    jr = read_json(j(cfg_dir, PF.JOURNAL_NAME)) or {}
    ent = [e for e in (jr.get("drives") or {}).values() if e.get("main")]
    steps = dict((s.get("id"), (s.get("result"), s.get("why"))) for s in ((ent[0].get("steps") if ent else None) or []))
    paths = [nc(x) for x in (ans.get("/api/health") or {}).get("library_paths") or []]
    ok("inuse: a file of the games folder held open - the payloads move, the games wait (partial), and the "
       "3.99.5 games folder stays a library root",
       ent and ent[0].get("state") == "partial" and steps.get("payloads", ("",))[0] == "moved"
       and steps.get("games") == ("deferred", "in_use") and os.path.isfile(held)
       and nc(j(fake, LG)) in paths and os.path.isdir(j(fake, MS, "Payloads")), (steps, paths))
    ans2, _text2 = start_companion(tmp, fake, cfg_path, "inuse2", asks=("/api/pc/storage",))
    jr2 = read_json(j(cfg_dir, PF.JOURNAL_NAME)) or {}
    ent2 = [e for e in (jr2.get("drives") or {}).values() if e.get("main")]
    ok("inuse: closed, the next start finishes the move (done)",
       ent2 and ent2[0].get("state") == "done"
       and os.path.isfile(j(fake, MS, "Games", "PS4", "Racer Game", "Racer-Game-CUSA00102.pkg"))
       and not os.path.exists(j(fake, LG)), ent2)


def case_noallow(tmp, entries):
    """C0.4: PMS_SYSTEM_DRIVE points at the fake drive (where the code LOOKS) but the test did not ask
    for the migration: nothing on the fake drive changes and no journal is written."""
    fake = j(tmp, "fakeN")
    os.makedirs(fake)
    seed(fake, [e for e in entries if e["path"].startswith((LG + "/PS4/Racer Game", LP + "/Payloads"))])
    cfg_dir = j(tmp, "cfgN")
    cfg_path = j(cfg_dir, "config.json")
    write_config(cfg_path, {"library": {"local_paths": [j(fake, LG)]}})
    snap = listing(fake)
    ans, _text = start_companion(tmp, fake, cfg_path, "noallow", asks=("/api/pc/storage",), allow=False)
    ok("noallow: a test-mode companion that did not ask (no PMS_ALLOW_MIGRATION) moves nothing on the fake "
       "drive - no Mutant Shop, no journal",
       "/api/health" in ans and listing(fake) == snap and not os.path.exists(j(fake, MS))
       and not os.path.exists(j(cfg_dir, PF.JOURNAL_NAME)), sorted(set(listing(fake)) ^ set(snap))[:6])


def _case(fn, *a, **k):
    """One case; a case that cannot go on (a perturbed run, a file a broken start never wrote) is a red
    check of its own and the next case still runs."""
    try:
        fn(*a, **k)
    except Exception:                                                 # noqa: BLE001
        import traceback
        ok("(%s ran to its end)" % fn.__name__, False, traceback.format_exc()[-700:])


def _drop(tmp):
    """The temporary folder, gone - retried: a companion that was just stopped can hold a file of it
    (an icon it was writing) a moment longer, and one rmtree then leaves that folder behind."""
    import gc
    for _i in range(6):
        shutil.rmtree(tmp, ignore_errors=True)
        if not os.path.exists(tmp):
            return True
        gc.collect()
        time.sleep(0.5)
    print("  [ .. ] could not remove all of %s" % tmp)
    return False


def run(only_s1=False, replica=None):
    entries = json.load(io.open(FIXTURE, encoding="utf-8"))["files"]
    if replica:
        doc = json.load(io.open(replica, encoding="utf-8"))
        rows = doc.get("files") if isinstance(doc, dict) else doc
        entries = [{"path": (r.get("path") if isinstance(r, dict) else str(r)).replace("\\", "/"), "make": "zero"}
                   for r in rows or []]
    tmp = tempfile.mkdtemp(prefix="pms-mige2e-")
    try:
        _case(case_s1, tmp, entries, only_s1=only_s1, replica=bool(replica))
        if not only_s1 and not replica:
            _case(case_inuse, tmp, entries)
            _case(case_noallow, tmp, entries)
    finally:
        if "--keep" in sys.argv:
            print("  [ .. ] kept %s" % tmp)
        else:
            _drop(tmp)


SRV, PCF, PAY = "companion/server.py", "companion/pcfolders.py", "companion/payloads.py"
PERTURBATIONS = [
    ("the config not rewritten after the move",
     [(SRV, "    if changed:\n        for k in (\"library\", \"payloads\", \"config_rev\"):\n",
       "    if False:\n        for k in (\"library\", \"payloads\", \"config_rev\"):\n")],
     ["s1: the config is downgrade-safe and saved"]),
    ("the hash cache not rewritten after the move",
     [(SRV, "                n = pcfolders.rewrite_hash_paths(HASH_CACHE_PATH, moved, lock=_state_lock)\n",
       "                n = 0\n")],
     ["s1: hashes.json follows the moved files"]),
    ("main() never moves the folders (migrate_main_drive returns at once)",
     [(SRV, "    if not pcfolders.may_migrate():\n        return None\n    jp = pcfolders.journal_path(CONFIG_PATH)\n",
       "    if True:\n        return None\n    jp = pcfolders.journal_path(CONFIG_PATH)\n")],
     ["s1: both folders moved into Mutant Shop, every file kept (path, size, mtime)"]),
    ("the companion takes itself for a second copy and never starts",
     [(SRV, '    _other = _already_running(cfg["companion"]["port"])\n', '    _other = "0.0.0"\n')],
     ["s1: the companion came up on the fake drive with the migration allowed"]),
    ("the journal never written",
     [(SRV, "        pcfolders.write_journal(jp, j)\n", "        pass\n")],
     ["s1: the journal (folders-4.0.0.json beside the config) says done"]),
    ("main-drive keys lower-cased",
     [(SRV, "                k395 = pcfolders.register_key(sh, quote(os.path.basename(abspath)), abspath, False)\n",
       "                k395 = pcfolders.register_key(sh, quote(os.path.basename(abspath)).lower(), abspath, False)\n")],
     ["s1: /api/library's install keys are the ones 3.99.5's own Library gives the same files"]),
    ("the payload panel reads the 3.99.5 payload folder after the move (source_root returns DEFAULT_SRC)",
     [(PAY, "    return pcfolders.payload_root(cfg)\n", "    return DEFAULT_SRC\n")],
     ["s1: /api/payloads lists what the 3.99.5 folder held"]),
    ("/api/pc/storage says nothing about the move",
     [(SRV, '            "network": [r["path"] for r in roots if r.get("network")],\n'
            '            "migration": migration_journal()}',
       '            "network": [r["path"] for r in roots if r.get("network")],\n'
       '            "migration": {}}')],
     ["s1: /api/pc/storage names the new main folder and the move"]),
    ("the journal written on every start",
     [(SRV, "    if json.dumps(j, sort_keys=True) != json.dumps(before or {}, sort_keys=True):\n", "    if True:\n")],
     ["restart: a second start changes nothing"]),
    ("the main games folder named again on every start (downgrade_safe_config)",
     [(PCF, "        if not any(_cfg_key(mg) == _cfg_key(o) for o in out):\n            out.insert(0, mg)\n",
       "        if True:\n            out.insert(0, mg)\n")],
     ["restart: ...and the config says what it said"]),
    ("a name already taken in the new folder not listed as left behind",
     [(PCF, '            left.append({"path": s, "why": WHY_SAME_NAME})\n', "            pass\n")],
     ["s2: after a downgrade, the next start merges"]),
    ("downgrade_safe_config names the new games folder twice when the list already holds it",
     [(PCF, "        if swapped and any(_cfg_key(q) == _cfg_key(o) for o in out + paths[i + 1:]):\n",
       "        if swapped and any(_cfg_key(q) == _cfg_key(o) for o in out):\n")],
     ["s2: ...and the config names the new places again"]),
    ("the 3.99.5 games folder is never a library root (legacy roots dropped)",
     [(SRV, "    return pcfolders.library_roots(cfg, drives=drives)\n",
       "    return [r for r in pcfolders.library_roots(cfg, drives=drives) if r.get(\"source\") != \"legacy\"]\n")],
     ["inuse: a file of the games folder held open", "s2: the moved game is listed under 3.99.5's key"]),
    ("a games folder's merge moves nothing (every name taken)",
     [(PCF, "                    why = run.rename(s, d)\n                    if why == WHY_SAME_NAME:\n"
            "                        gleft.append(",
       "                    why = WHY_SAME_NAME\n                    if why == WHY_SAME_NAME:\n"
       "                        gleft.append(")],
     ["inuse: closed, the next start finishes the move (done)"]),
    ("the main drive is moved without may_migrate() (the server's gate removed, migrate handed an explicit fs)",
     [(SRV, "    if not pcfolders.may_migrate():\n        return None\n    jp = pcfolders.journal_path(CONFIG_PATH)\n",
       "    jp = pcfolders.journal_path(CONFIG_PATH)\n"),
      (SRV, "        res = pcfolders.migrate(cfg, jp, keep_out=_app_paths(), write=False,\n",
       "        res = pcfolders.migrate(cfg, jp, fs=pcfolders.RealFs(), keep_out=_app_paths(), write=False,\n")],
     ["noallow: a test-mode companion that did not ask"]),
]


def perturb():
    """Each perturbation over the WHOLE run (s1, restart, s2, inuse, noallow): every check it names
    must go red, and the started companion must have applied it (@@RR-APPLIED@@ from the child)."""
    bad = []
    texts = dict((f, io.open(os.path.join(ROOT, *f.split("/")), encoding="utf-8").read()) for f in (SRV, PCF, PAY))
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    for label, reps, expects in PERTURBATIONS:
        if only and only not in label:
            continue
        print("\n==== PERTURB: %s" % label)
        miss = [f for f, o, _n in reps if texts[f].count(o) != 1]
        if miss:
            print("  MISS  %s -> its text does not occur exactly once in %s" % (label, miss))
            bad.append(label)
            continue
        del RESULTS[:]
        RR.APPLIED.clear()
        RR.ACTIVE[:] = [{"file": f, "old": o, "new": n} for f, o, n in reps]
        try:
            run()
        finally:
            RR.ACTIVE[:] = []
        red = [n for n, good, _d in RESULTS if not good]
        hits = dict((e, [n for n in red if n.startswith(e)]) for e in expects)
        applied = all(f in RR.APPLIED for f, _o, _n in reps)
        verdict = "RED" if (all(hits.values()) and applied) else ("MISS" if not applied else "NOT RED")
        print("  %s  %s -> %s" % (verdict, label, "; ".join(sum(hits.values(), []) or red[:2])[:240]))
        if verdict != "RED":
            bad.append(label)
    recorded = [x[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for x in io.open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
                if x.startswith("# PERTURBED: ")]
    if recorded != [p[0] for p in PERTURBATIONS]:
        bad.append("the # PERTURBED: header lines are not the PERTURBATIONS list")
    print("\nperturbations: %d, not red or not applied: %d" % (len(PERTURBATIONS), len(bad)))
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


def main():
    if "--perturb" in sys.argv:
        return perturb()
    replica = sys.argv[sys.argv.index("--replica") + 1] if "--replica" in sys.argv else None
    run(replica=replica)
    bad = [n for n, good, _d in RESULTS if not good]
    print("\n%d checks, %d failed" % (len(RESULTS), len(bad)))
    for n in bad:
        print("  FAILED: " + n)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
