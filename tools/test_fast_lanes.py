# -*- coding: utf-8 -*-
"""Gate (4.0.4): the faster download and unpack lanes write exactly what the slower ones wrote.

WHAT WAS SLOW, MEASURED. A download read its whole file a second time for its sha256
after the last byte had come - 0.43 s for 500 MB, three times that on a processor without SHA instructions -
and the archive it became was read whole twice more (the look at the folder after the move, and the archive
again under its .zip.unpacked name). An archive's files were opened one at a time: PC5's 5,119 files took
5.7 s. Now the download hashes what it writes, the digest follows the file through its two renames, and
several workers open an archive of many files.

  digest   netlane.download's "sha256" is the digest of the file AS IT IS ON DISK, of bytes this call wrote
           itself: after a clean transfer, a drop mid-file, a server that starts again (200 to a Range), a
           part of another release (it starts again). A part an earlier call left is NOT read for it - the
           request goes out at once, and Cancel and the bar keep working - so it has none, and neither has
           a wrong earlier part, a part that was already whole, or curl.exe's lane.
  fetch    fetch_file checks the release's digest with it and reads nothing again; a download its lane
           gave no digest for is read whole once, as before; a file shorter than the bytes that were hashed
           is read whole as before, and refused; a wrong digest is refused; the part's digest is
           remembered, download_asset hands it to the file in its place, and over its own older copy reads
           nothing of the new file whole.
  memo     sha256() is hashlib's for every length; sha256_known remembers only a real digest, only
           while the size and the time stand still; sha256_moved moves an entry only to a file that
           stands as the remembered one stood.
  unpack   the workers write exactly the tree the one-at-a-time loop writes - every file's bytes,
           every empty folder, the notes, the archive kept - for an app with data trees and names in
           other scripts, a bare data drop and an update over the user's files; an archive whose names
           could land two files on one path of this PC (twice, by case, a trailing dot, a short name,
           a dotless i, a file where a folder goes - a folder it names, or one above it) is opened by that
           loop; what fails is what that loop meets first, whichever worker met which first (one corrupt
           member, two, a folder that cannot be made before or after one) and nothing is left behind and
           no worker running; a worker that cannot open the archive leaves its share to the others, and
           when none can this thread writes it all; the number of workers is min(4, processors, files);
           a package archive is the loop's; the archive's digest follows it to .zip.unpacked, and the
           app's eboot.bin digest is remembered.

NOTHING HERE TOUCHES THE INTERNET, A CONSOLE OR ANOTHER PC: the release host is a server on 127.0.0.1 on a
port the system picks, and every folder is a temporary one.

    python tools/test_fast_lanes.py              every group
    python tools/test_fast_lanes.py --perturb    break each behaviour in a copy of netlane.py / payloads.py
                                                 and require its checks to go red
    python tools/test_fast_lanes.py --texts      only: does every perturbation text match once
"""
# PERTURBED: the download's sink hashes nothing -> digest: a clean transfer returns the file's own sha256
# PERTURBED: a part an earlier call left is read before the request -> digest: a part an earlier call left is not read
# PERTURBED: a part an earlier call left is trusted unread -> digest: a part an earlier call left is not read
# PERTURBED: a server that starts again keeps the old hash -> digest: a server that answers 200 to the resume ...
# PERTURBED: fetch_file reads the whole file again for its digest -> fetch: the plain lane checks the release's digest ...
# PERTURBED: fetch_file trusts a digest of fewer bytes than the file -> fetch: a file shorter than the bytes that were hashed ...
# PERTURBED: fetch_file remembers no digest for the part -> fetch: the part's digest is remembered
# PERTURBED: fetch_file takes a lane's missing digest for the release's -> fetch: a download with no digest from its lane ...
# PERTURBED: own_copy reads the new file whole -> fetch: download_asset over its own older copy ...
# PERTURBED: download_asset's move into place forgets the digest -> fetch: download_asset reads nothing whole
# PERTURBED: unpack_zip's rename of the archive forgets its digest -> unpack: the archive's digest follows it to .zip.unpacked
# PERTURBED: sha256_moved moves a digest to a file that is not the one it was -> memo: sha256_moved moves nothing to a file ...
# PERTURBED: sha256_known takes any string -> memo: sha256_known refuses what is not a sha256
# PERTURBED: sha256() hashes the whole buffer on a short read -> memo: sha256() is hashlib's for every length
# PERTURBED: the workers never run -> unpack: the workers opened the app with data trees
# PERTURBED: a worker skips the last file -> unpack: the workers write the tree ... (app with data trees)
# PERTURBED: the workers' number ignores the number of files -> unpack: two files, two workers; three files, ...
# PERTURBED: eboot.bin's digest is read whole and not remembered -> unpack: the app's eboot.bin digest is remembered
# PERTURBED: a name twice goes to the workers -> unpack: an archive with a name twice is opened ...
# PERTURBED: a file where a folder goes reaches the workers -> unpack: an archive with a file where a folder goes ...
# PERTURBED: an empty folder the archive names is no folder -> unpack: ... a file, then a folder of its name ...
# PERTURBED: the folders above an empty folder are no folders -> unpack: ... a file, then an empty folder below it ...
# PERTURBED: a trailing dot is a plain name -> unpack: an archive with a trailing dot is opened ...
# PERTURBED: names are compared as they are spelled -> unpack: an archive with a name twice by case is opened ...
# PERTURBED: a worker's failure is not raised -> unpack: a corrupt member fails the same way with the workers
# PERTURBED: the first failure in time is raised -> unpack: a failure met second in time, first in the archive, ...
# PERTURBED: the workers stop at the first failure -> unpack: a failure met second in time, first in the archive, ...
# PERTURBED: a folder that cannot be made fails before the files the loop writes first -> unpack: a folder ... after a corrupt member ...
# PERTURBED: a folder's failure is counted after every file, and stops none -> unpack: a folder ... before a corrupt member ...
# PERTURBED: a worker that cannot open the archive fails the unpack -> unpack: ... (app when one worker cannot open it)
# PERTURBED: what no worker took is left undone -> unpack: ... (app when no worker can open it)
# PERTURBED: a short 8.3 name is a plain name -> unpack: an archive with a short 8.3 name is opened ...
# PERTURBED: a device name is a plain name -> unpack: device names, streams and refused characters are not plain
import hashlib
import io
import json
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import warnings
import zipfile
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-fast-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
os.environ["NO_PROXY"] = "127.0.0.1,localhost"
MODDIR = sys.argv[sys.argv.index("--moddir") + 1] if "--moddir" in sys.argv else ""
sys.path.insert(0, COMPANION)
if MODDIR:
    sys.path.insert(0, MODDIR)                 # a perturbed netlane.py / payloads.py
import netlane as NL                                                  # noqa: E402
import payloads as P                                                  # noqa: E402

RESULTS = []
NET, PAY = "companion/netlane.py", "companion/payloads.py"


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, ("  -> " + repr(detail)[:300]) if not cond else ""))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def blob(n, seed):
    return random.Random(seed).randbytes(n)


def put(path, data):
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, "wb") as f:
        f.write(data)
    return path


def read(path):
    with io.open(path, "rb") as f:
        return f.read()


def clear(*paths):
    for p in paths:
        for q in (p, p + ".key"):
            try:
                os.remove(q)
            except OSError:
                pass


class Counted(object):
    """P.sha256, counted: how many whole files were read for a digest."""

    def __init__(self):
        self.real, self.calls = P.sha256, []

    def __enter__(self):
        def counted(path):
            self.calls.append(os.path.basename(path))
            return self.real(path)
        P.sha256 = counted
        return self

    def __exit__(self, *a):
        P.sha256 = self.real


# ---- the release host, on 127.0.0.1 ------------------------------------------------------------- #
DATA, CUT, NO_RANGE, ASKED = {}, {}, set(), []


class Up(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def do_GET(self):
        name = self.path.lstrip("/").split("?")[0]
        body, rng = DATA.get(name), self.headers.get("Range") or ""
        ASKED.append((name, rng))
        if body is None:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        start = 0
        m = re.match(r"bytes=(\d+)-$", rng)
        if m and name not in NO_RANGE:
            start = int(m.group(1))
            if start >= len(body):
                self.send_response(416)
                self.send_header("Content-Range", "bytes */%d" % len(body))
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_response(206)
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, len(body) - 1, len(body)))
        else:
            self.send_response(200)
        self.send_header("Content-Length", str(len(body) - start))
        self.end_headers()
        out = body[start:]
        if name in CUT:
            out = out[:CUT.pop(name)]               # the connection drops here, once
        self.wfile.write(out)


def start_host():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Up)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d" % srv.server_address[1]


# ---- digest -------------------------------------------------------------------------------------- #
def t_digest(base):
    data = blob(300000, 1)
    DATA["a.bin"] = data
    url = base + "/a.bin"
    dest = os.path.join(WORK, "dl", "a.part")
    os.makedirs(os.path.dirname(dest), exist_ok=True)

    reads = []                                    # every time netlane opened the part to read it

    def counted_open(path, mode="r", *a, **k):
        if "r" in mode and "b" in mode and os.path.normcase(os.path.abspath(str(path))) == os.path.normcase(dest):
            reads.append(mode)
        return io.open(path, mode, *a, **k)

    def dl(**kw):
        del ASKED[:]
        del reads[:]
        NL.open = counted_open                    # (netlane's own name for open, for this call only)
        try:
            return NL.download(url, dest, timeout=10, lanes=("py",), https_only=False, use_proxy=False, **kw)
        finally:
            del NL.open
    clear(dest)
    res = dl(resume_key="k1")
    ok("digest: a clean transfer returns the file's own sha256", res.get("sha256") == sha(data) and read(dest) == data,
       res)
    clear(dest)
    CUT["a.bin"] = 120000
    res = dl(resume_key="k1")
    ok("digest: a connection that drops mid-file and is continued gives the whole file's sha256",
       res.get("sha256") == sha(data) and read(dest) == data and not reads
       and [r for _n, r in ASKED][:2] == ["", "bytes=120000-"], (res, ASKED, reads))
    clear(dest)
    put(dest, data[:100000])
    put(dest + ".key", b"k1")
    res = dl(resume_key="k1")
    ok("digest: a part an earlier call left is not read - no sha256, the caller reads the finished file",
       "sha256" not in res and read(dest) == data and not reads and ASKED[:1] == [("a.bin", "bytes=100000-")],
       (res, ASKED, reads))
    wrong = b"X" * 100000
    put(dest, wrong)
    put(dest + ".key", b"k1")
    res = dl(resume_key="k1")
    held = read(dest)
    ok("digest: a wrong earlier part gives no digest, never the release's",
       held == wrong + data[100000:] and "sha256" not in res and not reads, (res, reads))
    clear(dest)
    NO_RANGE.add("a.bin")
    CUT["a.bin"] = 50000
    try:
        res = dl(resume_key="k1")
    finally:
        NO_RANGE.discard("a.bin")
    ok("digest: a server that answers 200 to the resume starts the file again",
       res.get("sha256") == sha(data) and read(dest) == data and [r for _n, r in ASKED][:2] == ["", "bytes=50000-"],
       (res, ASKED))
    put(dest, b"Y" * 3000)
    put(dest + ".key", b"yesterday")
    res = dl(resume_key="k1")
    ok("digest: a part of another release starts again, and the digest is the new file's",
       res.get("sha256") == sha(data) and read(dest) == data and ASKED[:1] == [("a.bin", "")], (res, ASKED))
    put(dest, data)
    put(dest + ".key", b"k1")
    res = dl(resume_key="k1", expect_size=len(data))
    ok("digest: a part that was already whole is not read here (no sha256 - the caller reads it)",
       "sha256" not in res and res.get("bytes") == len(data) and not ASKED, (res, ASKED))
    clear(dest)
    if NL.curl_exe():
        del ASKED[:]
        res = NL.download(url, dest, timeout=10, lanes=("curl",), https_only=False, use_proxy=False, resume_key="k1")
        ok("digest: curl.exe's lane gives no sha256 (it writes the file itself)",
           "sha256" not in res and read(dest) == data and res.get("lane") == "curl", res)
        clear(dest)
    else:
        print("  (no curl.exe on this PC: its lane is not asked)")


# ---- fetch --------------------------------------------------------------------------------------- #
def t_fetch(base):
    data = blob(200000, 2)
    DATA["f.zip"] = b"PK\x03\x04" + data
    whole = DATA["f.zip"]
    url = base + "/f.zip"
    part = os.path.join(WORK, "fetch", "f.zip.part")
    os.makedirs(os.path.dirname(part), exist_ok=True)
    clear(part)
    with Counted() as c:
        good, got, info = P.fetch_file(url, part, expect_size=len(whole), digest="sha256:" + sha(whole), name="f.zip")
    ok("fetch: the plain lane checks the release's digest without reading the file again",
       good and got == len(whole) and read(part) == whole and not c.calls, (good, info, c.calls))
    with Counted() as c:
        mem = P.sha256_cached(part)
    ok("fetch: the part's digest is remembered", mem == sha(whole) and not c.calls, (mem, c.calls))
    clear(part)
    bad, _g, info = P.fetch_file(url, part, digest="sha256:" + "0" * 64, name="f.zip")
    ok("fetch: a file that is not the release's is still refused, and not kept",
       not bad and info.get("code") == "digest-mismatch" and not os.path.exists(part), info)
    # THE LANE THE INTERNET USES (https), with netlane's answer in hand: its digest is used, and only for the file
    # as it stands.
    real = P.netlane.download

    def fake(body, said, size):
        def run(u, dest, **kw):
            put(dest, body)
            return {"bytes": size, "total": size, "lane": "py", "sha256": said}
        return run
    try:
        P.netlane.download = fake(whole, sha(whole), len(whole))
        clear(part)
        with Counted() as c:
            good, _g, info = P.fetch_file("https://example.invalid/f.zip", part, expect_size=len(whole),
                                          digest="sha256:" + sha(whole), name="f.zip")
        ok("fetch: the internet's lane checks the release's digest with the one it worked out",
           good and not c.calls and read(part) == whole, (info, c.calls))
        P.netlane.download = fake(whole[:-1], sha(whole), len(whole))
        clear(part)
        with Counted() as c:
            good, _g, info = P.fetch_file("https://example.invalid/f.zip", part, expect_size=len(whole),
                                          digest="sha256:" + sha(whole), name="f.zip")
        ok("fetch: a file shorter than the bytes that were hashed is read whole and refused",
           not good and info.get("code") == "digest-mismatch" and c.calls == ["f.zip.part"], (info, c.calls))
        # A PART AN EARLIER PRESS LEFT: the lane gives no digest (it does not read what it did not write), so
        # fetch_file reads the finished file once, as it always did - and that digest is the one remembered.
        P.netlane.download = fake(whole, "", len(whole))
        clear(part)
        with Counted() as c:
            good, _g, info = P.fetch_file("https://example.invalid/f.zip", part, expect_size=len(whole),
                                          digest="sha256:" + sha(whole), name="f.zip")
            mem = P.sha256_cached(part) if good else ""
        ok("fetch: a download with no digest from its lane is read whole once, checked and remembered",
           good and c.calls == ["f.zip.part"] and mem == sha(whole), (info, c.calls))
    finally:
        P.netlane.download = real
    clear(part)
    # download_asset, end to end: the new file's digest is known at its own name - nothing is read whole.
    root = tempfile.mkdtemp(prefix="pms-fast-da-", dir=WORK)
    cfg = {"payloads": {"root": root}, "library": {"main_root": root, "local_paths": []}}
    item = {"title": "Fast", "id": "fast", "kind": "homebrew", "platform": "PS5", "dest_dir": "Homebrews/PS5/Fast",
            "path": ""}
    asset = {"name": "f.zip", "url": url, "size": len(whole), "digest": "sha256:" + sha(whole)}
    with Counted() as c:
        dok, msg, _v = P.download_asset(cfg, item, asset)
        dest = os.path.join(root, "Homebrews", "PS5", "Fast", "f.zip")
        mem = P.sha256_cached(dest) if os.path.isfile(dest) else ""
    ok("fetch: download_asset reads nothing whole - the digest it checked names the file in its place",
       dok and read(dest) == whole and mem == sha(whole) and not c.calls, (dok, msg, c.calls))
    # ...and over its own older copy: own_copy compares that copy with the new file by the digest the download
    # worked out - the old copy is read (as ever), the new one is not.
    root2 = tempfile.mkdtemp(prefix="pms-fast-da2-", dir=WORK)
    old = put(os.path.join(root2, "Homebrews", "PS5", "Fast", "f.zip"), whole)
    cfg2 = {"payloads": {"root": root2}, "library": {"main_root": root2, "local_paths": []}}
    item2 = dict(item, path="Homebrews/PS5/Fast/f.zip")
    with Counted() as c:
        dok, msg, _v = P.download_asset(cfg2, item2, asset)
    left = sorted(os.listdir(os.path.dirname(old)))
    ok("fetch: download_asset over its own older copy reads nothing of the new file whole",
       dok and read(old) == whole and left == ["f.zip"] and "f.zip.part" not in c.calls, (dok, msg, c.calls, left))
    src = put(os.path.join(WORK, "fetch", "here.bin"), data)
    cp = os.path.join(WORK, "fetch", "here.bin.part")
    gok, _n, _i = P._copy_here(src, cp, "sha256:" + sha(data))
    with Counted() as c:
        mem = P.sha256_cached(cp)
    ok("fetch: a copy of this PC's own file is remembered by the digest it was copied under",
       gok and mem == sha(data) and not c.calls, (gok, c.calls))


# ---- memo ---------------------------------------------------------------------------------------- #
def t_memo():
    d = os.path.join(WORK, "memo")
    os.makedirs(d, exist_ok=True)
    sizes = (0, 1, (1 << 20) - 1, 1 << 20, (1 << 20) + 1, 3 * (1 << 20) + 12345)
    got = []
    for n in sizes:
        b = blob(n, n)
        got.append(P.sha256(put(os.path.join(d, "s%d" % n), b)) == sha(b))
    ok("memo: sha256() is hashlib's for every length", all(got), dict(zip(sizes, got)))
    p = put(os.path.join(d, "k.bin"), b"known bytes")
    fake = "ab" * 32
    with Counted() as c:
        P.sha256_known(p, fake)
        first = P.sha256_cached(p)
    ok("memo: a digest worked out while the bytes were written is used, and nothing is read",
       first == fake and not c.calls, (first, c.calls))
    st = os.stat(p)
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 5 * 10 ** 9))
    with Counted() as c:
        after = P.sha256_cached(p)
    ok("memo: a file whose time moved is read again", after == sha(b"known bytes") and c.calls == ["k.bin"],
       (after, c.calls))
    with Counted() as c:
        P.sha256_known(p, fake)
        put(p, b"other bytes, longer")
        after = P.sha256_cached(p)
    ok("memo: a file whose size changed is read again", after == sha(b"other bytes, longer") and c.calls, c.calls)
    q = put(os.path.join(d, "q.bin"), b"q")
    refused = [P.sha256_known(q, x) for x in ("", "zz" * 32, "ab" * 31, None, "sha256:" + "ab" * 32)]
    with Counted() as c:
        mem = P.sha256_cached(q)
    ok("memo: sha256_known refuses what is not a sha256", refused == [False] * 5 and mem == sha(b"q") and c.calls,
       (refused, c.calls))
    a = put(os.path.join(d, "m1.bin"), b"moving")
    P.sha256_known(a, fake)
    b = os.path.join(d, "m2.bin")
    os.replace(a, b)
    moved = P.sha256_moved(a, b)
    with Counted() as c:
        mem = P.sha256_cached(b)
    ok("memo: sha256_moved takes a renamed file's digest with it, and forgets the old name",
       moved and mem == fake and not c.calls and os.path.normcase(os.path.abspath(a)) not in P._sha_memo,
       (moved, c.calls))
    x = put(os.path.join(d, "x1.bin"), b"x")
    y = put(os.path.join(d, "x2.bin"), b"another file")
    P.sha256_known(x, fake)
    moved = P.sha256_moved(x, y)
    with Counted() as c:
        mem = P.sha256_cached(y)
    ok("memo: sha256_moved moves nothing to a file that does not stand as the remembered one",
       not moved and mem == sha(b"another file") and c.calls, (moved, mem))
    ok("memo: sha256_moved and sha256_known never raise for a name that is not there",
       P.sha256_moved(os.path.join(d, "none1"), os.path.join(d, "none2")) is False
       and P.sha256_known(os.path.join(d, "none3"), fake) is False)


# ---- unpack -------------------------------------------------------------------------------------- #
PARALLEL = []


def zip_of(path, members):
    """members: [(name, bytes or None for a folder, compression)]."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")                       # (a name twice is what one of them is about)
        with zipfile.ZipFile(path, "w") as z:
            for name, body, ct in members:
                if body is None:
                    z.writestr(zipfile.ZipInfo(name), b"")
                else:
                    z.writestr(name, body, compress_type=ct)
    return path


D, S = zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED
PJ = json.dumps({"titleId": "PPSA99203", "contentVersion": "01.000.000"}).encode()


def app_members():
    m = [("WRAP/PPSA99203/eboot.bin", blob(3 << 20, 3), D),            # bigger than a megabyte once deflated
         ("WRAP/PPSA99203/sce_sys/param.json", PJ, D),
         ("WRAP/PPSA99203/empty/", None, D),
         (u"WRAP/PPSA99203/patches/\u304a\u59c9\u30c1\u30e3\u30f3\u30d0\u30e9 \uff5e.toml", b"jp", D),
         (u"WRAP/PPSA99203/patches/Viva Pi\u00f1ata.toml", b"pinata", S),
         ("WRAP/PPSA99203/shaders/~CRT Adamant Raw 709 (Dot Mask) [2160p].slangp", b"crt", D),
         ("WRAP/PCSX2/bios/", None, D), ("WRAP/PCSX2/games/", None, D),
         ("WRAP/PCSX2/inis/PCSX2.ini", b"[ini]", D), ("WRAP/PCSX2/inis/GS.ini", blob(40000, 4), S)]
    m += [("WRAP/PPSA99203/assets/a%02d/f%03d.txt" % (i % 7, i), ("asset %d " % i).encode() * (i + 1),
           D if i % 3 else S) for i in range(90)]
    return m


def app_minimal(extra):
    return [("PPSA00001/eboot.bin", b"\x7fELF boot", D), ("PPSA00001/sce_sys/param.json", PJ.replace(b"99203", b"00001"), D),
            ("PPSA00001/x1.txt", b"one", D), ("PPSA00001/x2.txt", b"two", D)] + extra


def snapshot(d):
    out = {}
    for dp, dn, fns in os.walk(d):
        rel = os.path.relpath(dp, d).replace("\\", "/")
        out["D " + rel] = sorted(dn)
        for fn in sorted(fns):
            b = read(os.path.join(dp, fn))
            if fn == P.RELEASE_NOTE:
                doc = json.loads(b.decode("utf-8"))
                doc.pop("at", None)
                b = json.dumps(doc, sort_keys=True).encode()
            out["F %s/%s" % (rel, fn)] = sha(b)
    return out


def open_in(zpath, workers, name, before=None, again=False, tag="v1.0"):
    """unpack_zip of a copy of `zpath` in a fresh payload root, with this many workers allowed: (answer, the
    folder's tree, the folder). `before` puts files in the folder first; `again` opens a second copy over the first."""
    root = tempfile.mkdtemp(prefix="pms-fast-u%d-" % workers, dir=WORK)
    gd = os.path.join(root, "Homebrews", "PS5", name)
    os.makedirs(gd)
    for rel, body in (before or {}).items():
        put(os.path.join(gd, *rel.split("/")), body)
    cfg = {"payloads": {"root": root}, "library": {"main_root": root, "local_paths": []}}
    item = {"title": name, "id": name.lower(), "platform": "PS5", "shape": "zip",
            "path": "Homebrews/PS5/%s/%s" % (name, os.path.basename(zpath)), "data_dirs": {"PCSX2": "/data/PCSX2"}}
    keep = P.UNPACK_WORKERS
    P.UNPACK_WORKERS = workers
    try:
        r = None
        for _k in range(2 if again else 1):
            shutil.copyfile(zpath, os.path.join(gd, os.path.basename(zpath)))
            if again and _k == 1:
                put(os.path.join(gd, "PPSA99203", "memstick", "save.dat"), b"the user's own save")
            r = P.unpack_zip(cfg, item, tag=tag, repo="t/fast", sha="1" * 64)
    finally:
        P.UNPACK_WORKERS = keep
    return r, snapshot(gd), gd


def t_unpack():
    real_par = P._unpack_parallel

    def spy(src, infos, dirs, files, workers, **k):
        PARALLEL.append((os.path.basename(src), workers, len(files)))
        return real_par(src, infos, dirs, files, workers, **k)
    P._unpack_parallel = spy
    P.remember_version = lambda *a, **k: True                # (it would write into the tree's assets/)
    zd = os.path.join(WORK, "zips")
    os.makedirs(zd, exist_ok=True)
    real_cpu = os.cpu_count
    os.cpu_count = lambda: 16                                # (the same answers on a PC of any size)
    try:
        _t_unpack(zd)
    finally:
        P._unpack_parallel = real_par
        os.cpu_count = real_cpu


def _same(label, zpath, name, parallel, **kw):
    """Open one archive both ways; True when both answers and both trees are one."""
    del PARALLEL[:]
    one = open_in(zpath, 1, name, **kw)
    ran_one = list(PARALLEL)
    del PARALLEL[:]
    four = open_in(zpath, 4, name, **kw)
    ran = list(PARALLEL)
    same = one[0][:2] == four[0][:2] and one[1] == four[1]
    took = bool(ran) and not ran_one
    ok("unpack: the workers write the tree the one-at-a-time loop writes (%s)" % label, same,
       (one[0][:2], four[0][:2], sorted(k for k in set(one[1]) | set(four[1]) if one[1].get(k) != four[1].get(k))[:6]))
    if parallel:
        ok("unpack: the workers opened the %s" % label, took and one[0][0], (ran, ran_one))
    else:
        ok("unpack: an archive with %s is opened one file at a time" % label, not ran and not ran_one, ran)
    return one, four


def _t_unpack(zd):
    app = zip_of(os.path.join(zd, "PS5SX2-test.zip"), app_members())
    one, four = _same("app with data trees", app, "PS5SX2", True)
    t = four[1]
    ok("unpack: (the app's tree is what the archive holds - its folders, empty ones too, the data tree, the notes)",
       four[0][0] and "D PPSA99203/empty" in t and t.get("D _extras/PCSX2") == ["bios", "games", "inis"]
       and "F _extras/mutant-extras.json" in t and "F PPSA99203/mutant-release.json" in t
       and "F ./PS5SX2-test.zip.unpacked" in t
       and len([k for k in t if k.startswith("F PPSA99203/assets/")]) == 90, sorted(t)[:8])
    nfiles = sum(1 for _n, body, _c in app_members() if body is not None)
    ok("unpack: the workers' number is min(4, processors, files)",
       PARALLEL[:1] == [("PS5SX2-test.zip", 4, nfiles)] and nfiles == 97, (PARALLEL, nfiles))
    eb = os.path.join(four[2], "PPSA99203", "eboot.bin")
    with Counted() as c:
        mem = P.sha256_cached(eb)
    ok("unpack: the app's eboot.bin digest is remembered - the next look at it reads nothing",
       mem == sha(read(eb)) and not c.calls, c.calls)
    # the archive's digest follows it to its new name
    root = tempfile.mkdtemp(prefix="pms-fast-memo-", dir=WORK)
    gd = os.path.join(root, "Homebrews", "PS5", "PS5SX2")
    os.makedirs(gd)
    z = os.path.join(gd, "PS5SX2-test.zip")
    shutil.copyfile(app, z)
    P.sha256_known(z, sha(read(z)))
    r = P.unpack_zip({"payloads": {"root": root}}, {"title": "PS5SX2", "id": "ps5sx2", "shape": "zip",
                                                     "path": "Homebrews/PS5/PS5SX2/PS5SX2-test.zip"}, tag="v1", sha="")
    with Counted() as c:
        mem = P.sha256_cached(z + P.UNPACKED_SUFFIX) if os.path.isfile(z + P.UNPACKED_SUFFIX) else ""
    ok("unpack: the archive's digest follows it to .zip.unpacked", r[0] and mem == sha(read(app)) and not c.calls,
       (r[:2], c.calls))
    # a bare data drop, and an update over the user's own files
    data = zip_of(os.path.join(zd, "drop.zip"), [("folderA/x.txt", b"x", D), ("folderA/sub/y.txt", b"y" * 5000, D),
                                                 ("folderB/z.bin", blob(70000, 5), S), ("top.txt", b"top", D),
                                                 ("folderB/deep/", None, D)])
    _same("bare data drop", data, "Drop", True)
    _same("update over the user's files", app, "PS5SX2", True, again=True)
    one = open_in(app, 4, "PS5SX2", again=True)
    ok("unpack: (an update keeps the user's own file inside the app)",
       one[0][0] and one[1].get("F PPSA99203/memstick/save.dat") == sha(b"the user's own save"), one[0][:2])
    # names that could land two files on one path of this PC
    cases = [("a name twice", [("PPSA00001/x1.txt", b"again", D)]),
             ("a name twice by case", [("PPSA00001/Data/a.txt", b"a", D), ("PPSA00001/data/A.TXT", b"A", D)]),
             ("a trailing dot", [("PPSA00001/b.", b"dot", D), ("PPSA00001/c", b"c", D)]),
             ("a short 8.3 name", [("PPSA00001/LONGFI~1.TXT", b"short", D), ("PPSA00001/longfilename.txt", b"l", D)]),
             ("a dotless i", [(u"PPSA00001/f\u0131le.txt", b"i", D), ("PPSA00001/FILE.txt", b"I", D)]),
             ("a file where a folder goes", [("PPSA00001/q", b"file", D), ("PPSA00001/q/r.txt", b"r", D)]),
             # (an empty folder the archive names is a folder too - and so is every folder above it)
             ("a file, then a folder of its name", [("PPSA00001/q", b"file", D), ("PPSA00001/q/", None, D)]),
             ("a folder, then a file of its name", [("PPSA00001/q/", None, D), ("PPSA00001/q", b"file", D)]),
             ("a file, then an empty folder below it", [("PPSA00001/q", b"file", D), ("PPSA00001/q/r/", None, D)]),
             ("an empty folder, then a file where its parent goes",
              [("PPSA00001/q/r/", None, D), ("PPSA00001/q", b"file", D)])]
    for label, extra in cases:
        zp = zip_of(os.path.join(zd, "case-%d.zip" % cases.index((label, extra))), app_minimal(extra))
        _same(label, zp, "Case", False)
    names = [u"\u304a\u59c9.toml", u"Viva Pi\u00f1ata.toml", "~CRT Adamant Raw 709 (Dot Mask) [2160p].slangp",
             "a.b.c", ".gitignore", "x~1 y"]
    refused = ["CON", "con.txt", "NUL .log", "com1", u"lpt\u00b9", "conin$", "a:b", 'a"b', "a?b", "a*b", "a|b",
               "a<b", "end.", "end ", "LONGFI~1.TXT", "A~1", "", ".", "..", "tab\tname"]
    ok("unpack: device names, streams and refused characters are not plain",
       not [n for n in refused if P._plain_part(n)], [n for n in refused if P._plain_part(n)])
    ok("unpack: names in other scripts and long names with a tilde are plain", all(P._plain_part(n) for n in names),
       [n for n in names if not P._plain_part(n)])
    ok("unpack: one spelling for the names NTFS takes as one (case, dotless i), and some it does not (ss)",
       P._path_key(u"x/f\u0131le") == P._path_key("x/FILE") == P._path_key("X/file")
       and P._path_key(u"x/Stra\u00dfe") == P._path_key("x/STRASSE") and P._path_key("x/a") != P._path_key("x/b"))
    # a corrupt member: the same failure both ways, nothing left behind, no worker running
    members = app_minimal([("PPSA00001/m%02d.bin" % i, blob(30000 + i, 100 + i), S) for i in range(30)])
    bad = zip_of(os.path.join(zd, "corrupt.zip"), members)
    with zipfile.ZipFile(bad) as z:
        info = z.getinfo("PPSA00001/m17.bin")
    raw = bytearray(read(bad))
    at = info.header_offset + 30 + len(info.filename.encode("utf-8")) + len(info.extra) + 1000
    raw[at] ^= 0xFF
    put(bad, bytes(raw))
    del PARALLEL[:]
    one = open_in(bad, 1, "Bad")
    four = open_in(bad, 4, "Bad")
    left = sorted(os.listdir(four[2]))
    running = [t.name for t in threading.enumerate() if t.name.startswith("unpack-")]
    ok("unpack: a corrupt member fails the same way with the workers",
       one[0][:2] == four[0][:2] == (False, "The archive did not open (BadZipFile).") and PARALLEL
       and one[1] == four[1], (one[0][:2], four[0][:2], PARALLEL))
    ok("unpack: ...and leaves only the archive, with no worker still running",
       left == ["corrupt.zip"] and not running, (left, running))
    _t_failures(zd, app)
    # a package archive: the loop's, as ever
    pk = zip_of(os.path.join(zd, "pkg.zip"), [("PPSA00002/game.pkg", b"\x7fCNT" + blob(2 << 20, 6), D)])
    one, four = _same("a package inside", pk, "Pkg", False)
    ok("unpack: (a package archive is flattened)", four[0][0] and "F ./game.pkg" in four[1], sorted(four[1]))
    # the workers' number on a PC with fewer processors, and on one with a single one
    real = os.cpu_count
    try:
        os.cpu_count = lambda: 2
        del PARALLEL[:]
        open_in(app, 4, "PS5SX2")
        two = list(PARALLEL)
        os.cpu_count = lambda: 1
        del PARALLEL[:]
        r1 = open_in(app, 4, "PS5SX2")
        single = list(PARALLEL)
        os.cpu_count = lambda: None                          # (the system could not say: one)
        del PARALLEL[:]
        open_in(app, 4, "PS5SX2")
        single += list(PARALLEL)
    finally:
        os.cpu_count = real
    small = zip_of(os.path.join(zd, "small.zip"), app_minimal([]))
    del PARALLEL[:]
    open_in(small, 4, "Small")
    ok("unpack: two processors, two workers; one processor, the one-at-a-time loop; four files, four workers",
       [w for _n, w, _f in two] == [2] and not single and r1[0][0] and [w for _n, w, _f in PARALLEL] == [4],
       (two, single, PARALLEL))
    # ...and never more workers than files: an archive of one file is the loop's
    ran, answers = [], []
    for nm, members in (("two.zip", app_minimal([])[:2]), ("three.zip", app_minimal([])[:3]),
                        ("one.zip", [("only/x.txt", b"x", D)])):
        del PARALLEL[:]
        r = open_in(zip_of(os.path.join(zd, nm), members), 4, "Few")
        ran += PARALLEL
        answers.append(r[0][0])
    ok("unpack: two files, two workers; three files, three workers; one file, the one-at-a-time loop",
       ran == [("two.zip", 2, 2), ("three.zip", 3, 3)] and answers == [True, True, True], (ran, answers))


def corrupt(zpath, member, off, value=None):
    """Spoil one byte of a member's stored bytes: `off` bytes into them, flipped, or set to `value`."""
    with zipfile.ZipFile(zpath) as z:
        ho = z.getinfo(member).header_offset
    raw = bytearray(read(zpath))
    fnl, exl = struct.unpack("<HH", bytes(raw[ho + 26:ho + 30]))
    p = ho + 30 + fnl + exl + off
    raw[p] = raw[p] ^ 0xFF if value is None else value
    put(zpath, bytes(raw))


def _both(label, zpath, name, said):
    """Open one archive both ways: one answer, `said`, one tree (only the archive left), and the workers ran."""
    del PARALLEL[:]
    one = open_in(zpath, 1, name)
    del PARALLEL[:]
    four = open_in(zpath, 4, name)
    ran = list(PARALLEL)
    running = [t.name for t in threading.enumerate() if t.name.startswith("unpack-")]
    ok(label, one[0][:2] == four[0][:2] == (False, "The archive did not open (%s)." % said) and ran
       and one[1] == four[1] and sorted(os.listdir(four[2])) == [os.path.basename(zpath)] and not running,
       (one[0][:2], four[0][:2], ran, running))


def _t_failures(zd, app):
    """WHAT FAILS IS WHAT THE ONE-AT-A-TIME LOOP MEETS FIRST, whichever worker met which first."""
    ms = [("PPSA00001/m%02d.bin" % i, blob(30000 + i, 200 + i), S) for i in range(12)]
    late = ("PPSA00001/late.bin", blob(3 << 19, 7), D)              # 1.5 MB that will not deflate: taken first
    # Two corrupt members: the late big one is taken first and zlib refuses its first block; the early small one
    # fails its CRC. The loop meets the small one first.
    two = zip_of(os.path.join(zd, "two-bad.zip"), app_minimal(ms + [late]))
    corrupt(two, "PPSA00001/late.bin", 0, value=0x07)                 # (a block type that does not exist)
    corrupt(two, "PPSA00001/m03.bin", 1000)
    _both("unpack: of two corrupt members the workers raise the one the loop meets first", two, "Two", "BadZipFile")
    # ...and the same with the timing held: every other worker waits until the late member's failure is in (its
    # worker comes back for another file), so the early member fails second in time and is still the one raised.
    held = zip_of(os.path.join(zd, "held.zip"), app_minimal(ms + [("PPSA00001/late.bin", blob(3 << 19, 8), S)]))
    real_open = zipfile.ZipFile.open
    gate, late_by = threading.Event(), []

    def held_open(self, name, *a, **k):
        nm = str(getattr(name, "filename", name))
        me = threading.current_thread()
        if nm.endswith("/late.bin"):
            if me.name.startswith("unpack-"):
                late_by.append(me)
            raise zlib.error("the late member")
        if me.name.startswith("unpack-"):
            if late_by and me is late_by[0]:
                gate.set()
            elif not gate.is_set():
                gate.wait(3)
        if nm.endswith("/m08.bin"):
            raise zipfile.BadZipFile("the early member")
        return real_open(self, name, *a, **k)
    zipfile.ZipFile.open = held_open
    try:
        _both("unpack: a failure met second in time, first in the archive, is the one raised", held, "Held",
              "BadZipFile")
    finally:
        zipfile.ZipFile.open = real_open
    # A FOLDER THAT CANNOT BE MADE fails where the loop meets it: after the files before it, before the ones after.
    real_md = os.makedirs

    def no_folder(p, *a, **k):
        if os.path.basename(os.path.normpath(p)) == "nomake":
            raise PermissionError(13, "the folder may not be made", p)
        return real_md(p, *a, **k)
    nomake = ("PPSA00001/nomake/", None, D)
    after = zip_of(os.path.join(zd, "folder-after.zip"), app_minimal(ms[:10] + [nomake] + ms[10:]))
    before = zip_of(os.path.join(zd, "folder-before.zip"), app_minimal(ms[:2] + [nomake] + ms[2:]))
    for zp in (after, before):
        corrupt(zp, "PPSA00001/m03.bin", 1000)
    os.makedirs = no_folder
    try:
        _both("unpack: a folder that cannot be made, after a corrupt member: the member's failure", after, "After",
              "BadZipFile")
        _both("unpack: a folder that cannot be made, before a corrupt member: the folder's failure", before, "Before",
              "PermissionError")
    finally:
        os.makedirs = real_md
    # A WORKER THAT CANNOT OPEN THE ARCHIVE leaves its share to the others; when none can, this thread writes it all.
    real_zf, blocked = zipfile.ZipFile, set()

    class NoHandle(real_zf):
        def __init__(self, *a, **k):
            me = threading.current_thread().name
            if me in blocked or ("*" in blocked and me.startswith("unpack-")):
                raise OSError(24, "no handle for this worker")
            real_zf.__init__(self, *a, **k)
    zipfile.ZipFile = NoHandle
    try:
        blocked.add("unpack-0")
        _same("app when one worker cannot open it", app, "PS5SX2", True)
        blocked.add("*")
        _same("app when no worker can open it", app, "PS5SX2", True)
    finally:
        zipfile.ZipFile = real_zf


# ---- perturbations ------------------------------------------------------------------------------- #
PERTURBATIONS = [
    ("the download's sink hashes nothing",
     [(NET, '                        if hs["h"] is not None:\n                            hs["h"].update(chunk)\n',
       '                        if hs["h"] is not None:\n')],
     ["digest: a clean transfer returns the file's own sha256"]),
    ("a part an earlier call left is read before the request",
     [(NET, '        elif hs["at"] != have:\n            hs["h"] = None\n',
       '        elif hs["at"] != have:\n            with open(dest, "rb") as f:\n'
       '                hs["h"], hs["at"] = hashlib.sha256(f.read(have)), have\n')],
     ["digest: a part an earlier call left is not read", "digest: a wrong earlier part gives no digest"]),
    ("a part an earlier call left is trusted unread",
     [(NET, '        elif hs["at"] != have:\n            hs["h"] = None\n', '        elif False:\n            pass\n'),
      (NET, '        if hs["h"] is not None and hs["at"] == res["bytes"] == os.path.getsize(dest):\n',
       '        if hs["h"] is not None:\n')],
     ["digest: a part an earlier call left is not read", "digest: a wrong earlier part gives no digest"]),
    ("a server that starts again keeps the old hash",
     [(NET, '                        hs["h"], hs["at"] = hashlib.sha256(), 0         # (...so the file starts again)\n',
       '')],
     ["digest: a server that answers 200 to the resume starts the file again"]),
    ("fetch_file reads the whole file again for its digest",
     [(PAY, "            have = streamed or sha256(part)\n", "            have = sha256(part)\n")],
     ["fetch: the plain lane checks the release's digest without reading the file again"]),
    ("fetch_file trusts a digest of fewer bytes than the file",
     [(PAY, '        if not re.match(r"^[0-9a-f]{64}$", streamed) or os.path.getsize(part) != got:\n',
       '        if not re.match(r"^[0-9a-f]{64}$", streamed):\n')],
     ["fetch: a file shorter than the bytes that were hashed is read whole and refused"]),
    ("fetch_file remembers no digest for the part",
     [(PAY, "    if streamed:\n        sha256_known(part, streamed)\n", "")],
     ["fetch: the part's digest is remembered"]),
    ("fetch_file takes a lane's missing digest for the release's",
     [(PAY, "            have = streamed or sha256(part)\n", "            have = streamed or dg[7:]\n")],
     ["fetch: a download with no digest from its lane is read whole once"]),
    ("own_copy reads the new file whole",
     [(PAY, "new and os.path.getsize(new) == size and sha256_cached(new) == sha):",
       "new and os.path.getsize(new) == size and sha256(new) == sha):")],
     ["fetch: download_asset over its own older copy reads nothing of the new file whole"]),
    ("download_asset's move into place forgets the digest",
     [(PAY, "    sha256_moved(part, dest)        #", "    # sha256_moved(part, dest)        #")],
     ["fetch: download_asset reads nothing whole"]),
    ("unpack_zip's rename of the archive forgets its digest",
     [(PAY, "            sha256_moved(src, kept)              #", "            # sha256_moved(src, kept)              #")],
     ["unpack: the archive's digest follows it to .zip.unpacked"]),
    ("sha256_moved moves a digest to a file that is not the one it was",
     [(PAY, '    if (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9))) != (hit[0], hit[1]):\n        return False\n',
       "")],
     ["memo: sha256_moved moves nothing to a file that does not stand as the remembered one"]),
    ("sha256_known takes any string",
     [(PAY, '    d = str(digest or "").strip().lower()\n    if not re.match(r"^[0-9a-f]{64}$", d):\n',
       '    d = str(digest or "").strip().lower()\n    if not d:\n')],
     ["memo: sha256_known refuses what is not a sha256"]),
    ("sha256() hashes the whole buffer on a short read",
     [(PAY, "            h.update(view[:n])\n", "            h.update(buf)\n")],
     ["memo: sha256() is hashlib's for every length"]),
    ("the workers never run",
     [(PAY, "                workers = min(UNPACK_WORKERS, os.cpu_count() or 1, len(jobs[1])) if jobs else 0\n",
       "                workers = 0\n")],
     ["unpack: the workers opened the app with data trees"]),
    ("a worker skips the last file",
     [(PAY, "            if stop[0] or at[0] >= len(order):\n", "            if stop[0] or at[0] >= len(order) - 1:\n")],
     ["unpack: the workers write the tree the one-at-a-time loop writes (app with data trees)"]),
    ("the workers' number ignores the number of files",
     [(PAY, "workers = min(UNPACK_WORKERS, os.cpu_count() or 1, len(jobs[1])) if jobs else 0",
       "workers = min(UNPACK_WORKERS, os.cpu_count() or 1) if jobs else 0")],
     ["unpack: two files, two workers; three files, three workers; one file, the one-at-a-time loop"]),
    ("eboot.bin's digest is read whole and not remembered",
     [(PAY, 'remember_version({"sha256": sha256_cached(_eb)}, tag, repo,',
       'remember_version({"sha256": sha256(_eb)}, tag, repo,')],
     ["unpack: the app's eboot.bin digest is remembered"]),
    ("a name twice goes to the workers",
     [(PAY, "                if key in fkeys:\n                    return None\n", "")],
     ["unpack: an archive with a name twice is opened one file at a time"]),
    ("a file where a folder goes reaches the workers",
     [(PAY, "    return None if fkeys & dkeys else (dirs, files)\n", "    return (dirs, files)\n")],
     ["unpack: an archive with a file where a folder goes is opened one file at a time"]),
    ("an empty folder the archive names is no folder",
     [(PAY, "                dd = dst\n                dirs.append((dd, len(files)))\n",
       "                dirs.append((dst, len(files)))\n                dd = staging\n")],
     ["unpack: an archive with a file, then a folder of its name is opened one file at a time",
      "unpack: an archive with a folder, then a file of its name is opened one file at a time"]),
    ("the folders above an empty folder are no folders",
     [(PAY, "                dd = dst\n                dirs.append((dd, len(files)))\n",
       "                dirs.append((dst, len(files)))\n                dkeys.add(key)\n                dd = staging\n")],
     ["unpack: an archive with a file, then an empty folder below it is opened one file at a time",
      "unpack: an archive with an empty folder, then a file where its parent goes is opened one file at a time"]),
    ("a trailing dot is a plain name",
     [(PAY, '    if not p or p in (".", "..") or p[-1] in ". " or _BAD_PART.search(p):\n',
       '    if not p or p in (".", "..") or _BAD_PART.search(p):\n')],
     ["unpack: an archive with a trailing dot is opened one file at a time"]),
    ("names are compared as they are spelled",
     [(PAY, "    return os.path.normcase(p).upper()\n", "    return p\n")],
     ["unpack: an archive with a name twice by case is opened one file at a time"]),
    ("a worker's failure is not raised",
     [(PAY, "    if errs:\n        # (an interrupt before any file's failure; then the first failure in the loop's order)\n"
            "        raise min(errs, key=lambda x: (isinstance(x[1], Exception), x[0]))[1]\n", "")],
     ["unpack: a corrupt member fails the same way with the workers"]),
    ("the first failure in time is raised",
     [(PAY, "        raise min(errs, key=lambda x: (isinstance(x[1], Exception), x[0]))[1]\n",
       "        raise errs[0][1]\n")],
     ["unpack: a failure met second in time, first in the archive, is the one raised"]),
    ("the workers stop at the first failure",
     [(PAY, "            if stop[0] or at[0] >= len(order):\n", "            if stop[0] or errs or at[0] >= len(order):\n")],
     ["unpack: a failure met second in time, first in the archive, is the one raised",
      "unpack: a folder that cannot be made, after a corrupt member: the member's failure"]),
    ("a folder that cannot be made fails before the files the loop writes first",
     [(PAY, "            errs.append((before - 0.5, e))\n            bound[0] = before\n            break\n",
       "            raise\n")],
     ["unpack: a folder that cannot be made, after a corrupt member: the member's failure"]),
    ("a folder's failure is counted after every file, and stops none",
     [(PAY, "            errs.append((before - 0.5, e))\n            bound[0] = before\n",
       "            errs.append((len(files), e))\n")],
     ["unpack: a folder that cannot be made, before a corrupt member: the folder's failure"]),
    ("a worker that cannot open the archive fails the unpack",
     [(PAY, "        except Exception:                                            # noqa: BLE001 - its share is the "
            "others'\n            return\n",
       "        except Exception as e:\n            with lock:\n                errs.append((-1, e))\n"
       "                bound[0] = -1\n            return\n")],
     ["unpack: the workers write the tree the one-at-a-time loop writes (app when one worker cannot open it)"]),
    ("what no worker took is left undone",
     [(PAY, "        if left():\n", "        if False:\n")],
     ["unpack: the workers write the tree the one-at-a-time loop writes (app when no worker can open it)"]),
    ("a short 8.3 name is a plain name",
     [(PAY, '    if "~" in p and " " not in p:\n', '    if False:\n')],
     ["unpack: an archive with a short 8.3 name is opened one file at a time"]),
    ("a device name is a plain name",
     [(PAY, '    if p.split(".", 1)[0].rstrip(" ").lower() in _DEVICES:\n', '    if False:\n')],
     ["unpack: device names, streams and refused characters are not plain"]),
]


def perturb():
    texts = dict((f, io.open(os.path.join(ROOT, *f.split("/")), encoding="utf-8").read()) for f in (NET, PAY))
    bad = []
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    dry = "--texts" in sys.argv
    for label, reps, reds in PERTURBATIONS:
        if only and only not in label:
            continue
        t = dict(texts)
        miss = False
        for f, old, new in reps:
            n = t[f].count(old)
            if n != 1:
                bad.append("%s: its replacement in %s matched %d times" % (label, f, n))
                miss = True
                break
            t[f] = t[f].replace(old, new)
        if miss:
            print("%-80s %s" % (label[:80], "UNMATCHED"))
            continue
        if dry:
            continue
        d = tempfile.mkdtemp(prefix="pms-fast-p-")
        for f in (NET, PAY):
            if t[f] != texts[f]:
                io.open(os.path.join(d, f.split("/")[-1]), "w", encoding="utf-8").write(t[f])
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--moddir", d, "--json"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900,
                           env=dict(os.environ, PMS_TEST_MODE="1"))
        out = r.stdout.decode("utf-8", "replace")
        line = [x for x in out.splitlines() if x.startswith("RESULTS ")]
        res = json.JSONDecoder().raw_decode(line[-1][8:])[0] if line else {}   # (a thread's print can follow it on the line)
        hit = dict((n, [k for k in res if k.startswith(n)]) for n in reds)
        still = [n for n in reds if not hit[n] or any(res.get(k) is not False for k in hit[n])]
        print("%-80s %s" % (label[:80], "red" if not still else "STILL GREEN: %s" % still))
        if still:
            bad.append(label)
        shutil.rmtree(d, ignore_errors=True)
    recorded = [x[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for x in io.open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
                if x.startswith("# PERTURBED: ")]
    if recorded != [p[0] for p in PERTURBATIONS]:
        bad.append("the # PERTURBED: header lines are not the PERTURBATIONS list")
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), len(bad)))
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


def main():
    if "--perturb" in sys.argv or "--texts" in sys.argv:
        rc = perturb()
        shutil.rmtree(WORK, ignore_errors=True)
        return rc
    srv, base = start_host()
    try:
        for fn, args in ((t_digest, (base,)), (t_fetch, (base,)), (t_memo, ()), (t_unpack, ())):
            try:
                fn(*args)
            except Exception:                                         # noqa: BLE001
                import traceback
                ok("(no group crashes: %s)" % fn.__name__, False, traceback.format_exc()[-1500:])
    finally:
        srv.shutdown()
        srv.server_close()
    failed = [n for n, good, _d in RESULTS if not good]
    names = [n for n, _g, _d in RESULTS]
    if len(set(names)) != len(names):
        failed.append("(check names are unique)")
        print("FAIL check names are not unique: %s" % sorted(set(n for n in names if names.count(n) > 1)))
    if "--json" in sys.argv:
        print("RESULTS " + json.dumps(dict((n, good) for n, good, _d in RESULTS)))
    shutil.rmtree(WORK, ignore_errors=True)
    if failed:
        print("test_fast_lanes: %d of %d checks FAILED" % (len(failed), len(RESULTS)))
        return 1
    print("test_fast_lanes: OK (%d checks)" % len(RESULTS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
