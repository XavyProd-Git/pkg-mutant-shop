# -*- coding: utf-8 -*-
"""Gate: the PC companion's file-type half (CONTRACT B3, A9, B4, E5) - companion/server.py.

In-process, on temporary folders and fake consoles only (never a console, never the user's folders):

  mount     B3: server.py's MOUNT_EXTS is exactly the four formats the mounters take (.ffpfsc .ffpfs
            .ffpkg .exfat) - .iso / .img / .fpkg / .ffpfsx are no backup, no library card and no change
            to the library's fingerprint, which keeps its archives and misplaced terms.
  peer      B3 through another PC: a 3.99.5 PC's .iso / .img / .fpkg "backups" leave the list; its
            .ffpfsc and game folders stay Mounts; "backup" alone proves nothing.
  fpkg      B2: an .fpkg whose header reads as a package is a package card like a .pkg (install lane,
            install key, the install lane's package path); any other .fpkg is no card; .pkg keys stay.
            Every place that asks "is this file a package" takes it: a package .fpkg in the main folder
            itself is a misplaced line and no card; its install is verified (state verifying, an
            integrity verdict); the drive-room answer counts no USB stick for it on a PS5; a PS5 (FIH)
            one with no title id never targets a PS4 (its header read, no card needed).
  image     B3: the mount lane checks the local file's first 0x10560 bytes before anything is sent -
            ONE read, at 0, of exactly that many bytes; for every mount format a 4 KiB file and a 1 MiB
            all-zero file are refused with nothing asked of the console; a magic mismatch is refused for
            a format in filetypes.MAGIC_PROVEN and only warned (and logged, and sent as before) for one
            that is not - both directions, by setting MAGIC_PROVEN in the test; under the SHIPPED
            MAGIC_PROVEN (.ffpfsc, measured on a real PS5) the spec's measured .ffpfsc heads go on
            unwarned and a .ffpfsc whose head is no PFS superblock is refused with nothing asked of
            the console; a real-shaped UFS2
            .ffpkg goes on unwarned; a game folder is never checked; a locked file goes on unchecked, a
            vanished one is missing; a Retry keeps nothing an earlier run said.
  far       B3 for an image ANOTHER PC holds: before the console is asked for anything (and before a
            copy through this PC starts), its first 0x10560 bytes are read from that PC - a real one, this
            server's own /library/ route - with one Range request and judged by the same rule; a PC that
            does not answer ranges, answers short, elsewhere, with an error, late or not at all is never a
            refusal: the image goes on as before, and the log says so; a game folder is never asked for.
            The whole look has one limit (a PC that sends its piece a little at a time is not waited for
            past it, and no more is read from it), an X pressed meanwhile ends the row with nothing asked of
            the console and nothing copied, and that PC is asked once a run. THE FILE'S OWN NAME, through
            the real install route: the console is told it - and the copy through this PC is called it -
            whatever the key is (PMSDRV-<serial>-<name> on a second drive, <name>.1 for a second file of
            one name); another file of that name in this library is never sent in its place.
  usb       A9 through the PC: a console's USB row the console marks installable:false (a PS4 listing a
            PS5 package from its stick) keeps installable/why, never gets an install key (top level,
            base, updates, add-ons) or the install lane; an installable one gets the install lane as
            before; two consoles holding one PS5 package give one installable row in either order;
            this PC's card with no base never takes a blocked row's base.
  relay     the consoles' 4.0.0 refusals, said with the page's key wherever the PC relays them:
            /api/fs/write 422 image_bad_magic (the push lane, and a console that sent no sentence),
            the console's own download of a backup ending image_bad_magic (the pull lane - never
            "stalled"; any other download error as before), a load refused elf_not_payload /
            elf_wrong_arch / unknown-raw-payload (a family's load), the cheat rescan's not_cheat; the
            CORS pre-check allows the mark to pages of this network only; the PC's English for every
            key is the page's en sentence - a refused image says what to do next, and an update that waits
            names the payload (or the installer), never an "it" that reads as the console.

    python tools/test_mount_lane.py              every group
    python tools/test_mount_lane.py --perturb    break each behaviour in an in-memory copy of server.py and
                                              require its checks to go red
    python tools/test_mount_lane.py --texts      only: does every perturbation text match once
"""
# PERTURBED: .iso put back in MOUNT_EXTS -> mount: MOUNT_EXTS is exactly the four mount formats
# PERTURBED: the mount lane's image check removed -> image: for every mount format a 4 KiB file and a 1 MiB all-zero file are refused before anything is sent
# PERTURBED: an unproven format refused (MAGIC_PROVEN ignored: every format taken as proven) -> image: a magic mismatch for a format NOT in MAGIC_PROVEN is only warned - logged, and sent as before
# PERTURBED: a proven format only warned (MAGIC_PROVEN never read) -> image: a magic mismatch for a format in MAGIC_PROVEN is refused before anything is sent; image: a .ffpfsc whose head is no PFS superblock is refused before anything is asked of the console (the shipped MAGIC_PROVEN)
# PERTURBED: a dead link left to the copy's own hour (socket.create_connection as Python has it, or no ioctl) -> dead link: HTTP's and FTP's connections are asked after
# PERTURBED: a game folder checked as an image -> image: a game folder is never checked
# PERTURBED: the console's installable:false dropped (every USB row gets the install lane) -> usb: a row the console marks installable:false keeps its why, gets no install key and never the install lane
# PERTURBED: image_bad_magic missing from the console refusals the PC words -> relay: /api/fs/write's image_bad_magic is worded with its format when the console sent no sentence, and keyed send_image_bad_magic
# PERTURBED: the push lane's refusal relayed without its key -> relay: the push lane relays the console's image refusal with why send_image_bad_magic
# PERTURBED: the console's own image refusal on a download read as a stall -> relay: the pull lane - a download the console refused as not an image is a refusal with why send_image_bad_magic, never "stalled"
# PERTURBED: a family's load refusal of the file read as "did not start" -> relay: a family's load the console refused (unknown-raw-payload / elf_not_payload / elf_wrong_arch) is answered with its error_code and the page's key
# PERTURBED: the cheat rescan relayed without not_cheat's sentence -> relay: the cheat rescan's not_cheat is relayed with why cheat_not_cheat and its count
# PERTURBED: the CORS pre-check does not allow the mark -> relay: the PC's CORS pre-check allows X-PMS-Request (a console-served page's marked POST)
# PERTURBED: the CORS pre-check allows the mark to every origin -> relay: the PC's CORS pre-check never allows the mark to a public page, to Origin null or to no origin
# PERTURBED: the image check reads the whole file -> image: the check reads the file once - at offset 0, exactly 0x10560 bytes
# PERTURBED: the image check reads 4 KiB -> image: a real-shaped UFS2 .ffpkg (zero boot block, magic at 0x1055C) goes on unwarned, proven or not; image: the check reads the file once ...
# PERTURBED: a file that could not be read refused (not sent unchecked) -> image: a file that is there but cannot be read goes on unchecked, and the log says so
# PERTURBED: a file gone before its check said as sent unchecked -> image: a file gone before its check - nothing asked of the console, the row says it is missing ...
# PERTURBED: a retried row keeps what an earlier run said -> image: a retried row keeps nothing an earlier run said (why, format, warns, register_path)
# PERTURBED: "backup" from a peer trusted on its own (a 3.99.5 PC's .iso is a Mount) -> peer: a 3.99.5 PC's .iso / .img / .fpkg leave the list ...; peer: "backup" on its own is no proof ...
# PERTURBED: a 3.99.5 peer's disc image kept in the list -> peer: a 3.99.5 PC's .iso / .img / .fpkg leave the list ...
# PERTURBED: an .fpkg package left off the cards -> fpkg: an .fpkg whose header reads as a package is a package card like a .pkg ...
# PERTURBED: every .fpkg taken for a package (its header not read) -> fpkg: an .fpkg that is no package is no card and no key; the .pkg keys are 3.99.5's
# PERTURBED: the install lane takes an .fpkg for no package -> fpkg: an .fpkg whose header reads as a package is a package card like a .pkg ... and the install lane takes it as a package
# PERTURBED: the fingerprint ignores an .fpkg -> fpkg: the library's fingerprint follows an added .fpkg
# PERTURBED: an installable:false row keeps its own install key -> usb: a row the console marks installable:false keeps its why, gets no install key and never the install lane
# PERTURBED: an installable:false row keeps a console-sent install lane -> usb: a row the console marks installable:false keeps its why, gets no install key and never the install lane
# PERTURBED: only the base of an installable:false row scrubbed -> usb: a row the console marks installable:false keeps its why, gets no install key and never the install lane
# PERTURBED: a blocked USB row folded with an installable one (the first console's row kept) -> usb: two consoles with one PS5 package on their sticks - one row, the PS5's installable one ...
# PERTURBED: every console download error read as an image refusal -> relay: the pull lane - a console's download error without a why is said as before (transfer_stalled, its own words, no key)
# PERTURBED: the PC's English for a key differs from the page's -> relay: the PC's English for every key it answers with is the page's en sentence, character for character
# PERTURBED: a package .fpkg in the main folder not listed as misplaced -> fpkg: a package .fpkg in the main folder itself is a misplaced line and no card ...
# PERTURBED: the install lane's integrity check takes a .pkg only -> fpkg: an install of an .fpkg package is verified like a .pkg (state verifying, an integrity verdict) ...
# PERTURBED: the drive-room answer takes a .pkg only for a package -> fpkg: the drive-room answer takes an .fpkg key for a package ...
# PERTURBED: the install route's PS5 header read takes a .pkg only -> fpkg: a PS5 (FIH) .fpkg with no title id sent to all consoles never targets a PS4 ...
# PERTURBED: a blocked USB row merged into this PC's card (its first guard removed) -> usb: this PC's card with no base never takes a blocked USB row's base ...
# PERTURBED: the image check reads only 8 bytes (the .ffpfsc PFS magic at 8 never seen) -> image: the .ffpfsc heads measured on a real PS5 go on unwarned under the shipped MAGIC_PROVEN
# PERTURBED: an image on another PC not looked at before its download -> far: a file on another PC that is no image is refused ...; far: a 4 KiB image on another PC is refused ...
# PERTURBED: the other PC asked for the whole file -> far: a file on another PC that is no image is refused before the console is asked for anything - one Range request for its first 0x10560 bytes
# PERTURBED: an answer without ranges judged all the same -> far: an answer that is not that whole piece is never a refusal ...
# PERTURBED: a short piece judged -> far: an answer that is not that whole piece is never a refusal ...
# PERTURBED: an image the other PC could not give a piece of refused -> far: an answer that is not that whole piece is never a refusal ...; far: a PC that is late or not there is never a refusal ...
# PERTURBED: no limit on how long the other PC may take -> far: a PC that is late or not there is never a refusal ...; far: a PC that sends its piece a little at a time ...
# PERTURBED: a limit for every byte instead of one for the whole look -> far: a PC that sends its piece a little at a time is not waited for past the one limit ...
# PERTURBED: more read from a PC nobody waits for any more -> far: ...and no more is read from it after that
# PERTURBED: an X pressed during the look waited out -> far: an X pressed while the other PC is waited for ends the row ...
# PERTURBED: an X pressed during the look not looked at after it -> far: an X pressed while the other PC is waited for ends the row ...
# PERTURBED: an X pressed while the PC that has it is asked, and the copy's own first look, both taken out -> far: an X pressed while the PC that has it is asked to send it ends the row before a copy starts
# PERTURBED: a game folder on another PC asked for its first bytes -> far: a game folder on another PC is never asked for its first bytes
# PERTURBED: a copy through this PC started without the look -> far: a backup copied through this PC first is refused before the copy starts ...
# PERTURBED: a copy's Retry keeps an earlier refusal's words -> far: a copy that fails on a Retry keeps nothing an earlier refusal said
# PERTURBED: the console told the key as the file's name -> far: the console is told the file's own name ...; far: a wrong image whose key ends in a number is looked at and refused
# PERTURBED: a path another PC says taken as the name -> far: the console is told the file's own name ...
# PERTURBED: a drive or a stream another PC says taken as a name -> far: a copy made here when that PC cannot send it is a plain name in the games folder, whatever it is called there
# PERTURBED: the copy through this PC called by its key -> far: a PC that cannot send it itself is asked for its first bytes once ...
# PERTURBED: the other PC asked for its first bytes a second time in one run -> far: a PC that cannot send it itself is asked for its first bytes once ...
# PERTURBED: another file of that name sent in its place -> far: another file of that name in this library is never sent in its place
# PERTURBED: a refused image not told what to do next -> relay: a refused image says what to do next ...
# PERTURBED: "restarts it" again (the console's restart, as it reads) -> relay: an update that waits names what restarts or runs ...
# PERTURBED: our own new build said to start by itself -> relay: an update that waits names what restarts or runs ...
# PERTURBED: an app folder with files of its release gone is copied as it is -> archive: a file of the release gone from the folder come out of the archive, the user's own files go with them
# PERTURBED: a file the user changed is replaced by the release's -> archive: ...nor can a file of the release its user changed
# PERTURBED: a game folder's locked file is said to be got on the console -> archive: a game folder is no project's release: the row names the file and says Retry, not to get it elsewhere
# PERTURBED: an app folder's files are copied in whatever order they lie -> archive: ...what makes it an app goes last: every other file, then eboot.bin, then sce_sys/param.json
# PERTURBED: a file this PC cannot read is the link's fault again -> archive: a file Windows keeps locked comes out of the archive too; archive: ...one of the user's own cannot: the row names it, and nothing makes half an app one
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-mountlane-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
for _k in ("PMS_SYSTEM_DRIVE", "PMS_ALLOW_MIGRATION", "PMS_PAYLOAD_SRC", "PMS_RENAME_START_S"):
    os.environ.pop(_k, None)
sys.path.insert(0, COMPANION)
SERVER_PATH = os.path.join(COMPANION, "server.py")
if "--server" in sys.argv:
    SERVER_PATH = sys.argv[sys.argv.index("--server") + 1]
j = os.path.join
FOUR = (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat")
# What a refused image says, whole: what happened and what to do next.
IMAGE_SAID = ("This file is not a %s image, so it was not put where the mounter would try it. It may be "
              "incomplete or have the wrong ending - copy or make it again.")
GONE = (".iso", ".img", ".fpkg", ".ffpfsx")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


RESULTS = []
SAID = []
_N = [0]


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    if not cond:
        # ASCII only: a detail holding a sentence with an arrow or a dash must never crash the group on
        # a console whose encoding cannot show it (its checks would then go missing, not red).
        print(("FAIL %s\n      %s" % (name, str(detail)[:900])).encode("ascii", "backslashreplace")
              .decode("ascii"))


def tmpdir(tag):
    _N[0] += 1
    d = j(WORK, "%02d-%s" % (_N[0], tag))
    os.makedirs(d)
    return d


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return path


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


def exfat_bytes(n=1 << 20):
    b = bytearray(filler(n))
    b[0:3] = b"\xeb\x76\x90"
    b[3:11] = b"EXFAT   "
    return bytes(b)


def ufs2_bytes(n=0x20000):
    """A UFS2 image as a real .ffpkg is laid out: a zero 64 KiB boot block, then the superblock, whose
    magic (LE 0x19540119) sits at 0x1055C - past any 4 KiB or 64 KiB read."""
    b = bytearray(n)
    b[0x10000:n] = filler(n - 0x10000, seed=11)
    b[0x1055C:0x10560] = b"\x19\x01\x54\x19"
    return bytes(b)


class Opens(object):
    """server.open, recorded: every read of a file opened for reading in binary, as (name, offset, n);
    `fail` = {basename: an exception to raise at open, or a callable run first}."""

    def __init__(self, S, fail=None):
        self.S, self.reads, self.fail = S, [], dict(fail or {})
        self.had = "open" in S.__dict__
        self.prev = S.__dict__.get("open")

    def __enter__(self):
        import builtins
        real, rec = builtins.open, self

        class F(object):
            def __init__(self, f, nm):
                self.f, self.nm = f, nm

            def read(self, n=-1):
                rec.reads.append((self.nm, self.f.tell(), n))
                return self.f.read(n)

            def __getattr__(self, a):
                return getattr(self.f, a)

            def __enter__(self):
                return self

            def __exit__(self, *a):
                self.f.close()

        def op(path, mode="r", *a, **k):
            nm = os.path.basename(str(path))
            if nm in rec.fail:
                v = rec.fail[nm]
                if callable(v) and not isinstance(v, BaseException):
                    v = v()
                if isinstance(v, BaseException):
                    raise v
            f = real(path, mode, *a, **k)
            return F(f, nm) if ("r" in mode and "b" in mode and "+" not in mode) else f
        self.S.open = op
        return self

    def __exit__(self, *a):
        if self.had:
            self.S.open = self.prev
        else:
            del self.S.open


class Rec(object):
    """A console that records every call made of it and answers as told."""

    def __init__(self, **answers):
        self.calls = []
        self.answers = answers
        self.name, self.ip = "PS5", "10.255.0.5"

    def __getattr__(self, attr):
        if attr.startswith("__"):
            raise AttributeError(attr)

        def call(*a, **k):
            self.calls.append(attr)
            v = self.answers.get(attr)
            return v(*a, **k) if callable(v) else v
        return call


def queue(S, b):
    q = S.Queue.__new__(S.Queue)
    q.lock = threading.Lock()
    q.cfg = {"companion": {"port": 8710}}
    q.fleet = types.SimpleNamespace(bridge=lambda cid: b)
    return q


def mount_task(local, lane="mount", **kw):
    t = {"id": "m", "console": "ps5", "local_path": local, "dest": "/mnt/ext1/homebrew", "lane": lane,
         "cancel": False, "state": "transferring", "title_id": "PPSA01234"}
    t.update(kw)
    return t


class Env(object):
    def __init__(self):
        self.attrs = []

    def attr(self, obj, name, value):
        self.attrs.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        for obj, name, value in reversed(self.attrs):
            setattr(obj, name, value)


# ------------------------------------------------------------------------------------------------ #
# mount: one list                                                                                  #
# ------------------------------------------------------------------------------------------------ #
def t_mount(S):
    ok("mount: MOUNT_EXTS is exactly the four mount formats",
       tuple(S.MOUNT_EXTS) == FOUR, S.MOUNT_EXTS)
    ok("mount: an .iso / .img / .fpkg / .ffpfsx is no backup by its name (fmt_from_filename, is_backup_item, "
       "the install route's mount test)",
       all(S.fmt_from_filename("Game-PPSA01234" + e) is None for e in GONE)
       and not any(S.is_backup_item({"file": "Game-PPSA01234" + e}) for e in GONE)
       and not any(S._is_mount_request({"install_key": "Game-PPSA01234" + e}, None) for e in GONE)
       and all(S.fmt_from_filename("G" + e) == e[1:] for e in FOUR), "")
    base = tmpdir("mount")
    main = j(base, "Mutant Shop")
    games = j(main, "Games", "PS5")
    for e in GONE:
        put(j(games, "Old-PPSA0100%d%s" % (GONE.index(e), e)), pfsc(1 << 17))
    put(j(games, "Good-PPSA01005.ffpfsc"), pfsc(1 << 17))
    put(j(games, "Pack.part1.rar"), b"Rar!\x1a\x07\x01\x00" + filler(4000))
    cfg = {"library": {"main_root": main, "local_paths": []}}
    PF = S.pcfolders
    with Env().attr(PF, "DRIVES", types.SimpleNamespace(drives=lambda: [], tick=lambda force=False: False,
                                                        left_out=lambda: [], network_letters=lambda: set(),
                                                        report=lambda: {"drives": [], "left_out": []})):
        lib = S.Library(cfg)
        lib.scan(rename=False)
        mounts = [i for g in lib.games for i in (g.get("base") or []) if i.get("kind") == "backup"]
        sig1 = S.library_signature(cfg)
        put(j(games, "Later-PPSA01006.iso"), pfsc(1 << 17))
        put(j(games, "Later-PPSA01007.ffpfsx"), pfsc(1 << 17))
        sig2 = S.library_signature(cfg)
        put(j(games, "Later-PPSA01008.ffpkg"), pfsc(1 << 17))
        sig3 = S.library_signature(cfg)
    ok("mount: the library lists the .ffpfsc as a backup and no .iso / .img / .fpkg / .ffpfsx at all",
       [i.get("file") for i in mounts] == ["Good-PPSA01005.ffpfsc"]
       and not [k for k, v in lib.file_registry.items() if os.path.splitext(v)[1].lower() in GONE],
       ([i.get("file") for i in mounts], sorted(lib.file_registry)))
    terms = [x for x in sig1 if isinstance(x, tuple) and x and x[0] in ("|archives", "|misplaced")]
    ok("mount: the library's fingerprint ignores an added .iso / .ffpfsx, follows an added .ffpkg, and keeps "
       "its archives and misplaced terms",
       sig1 == sig2 and sig3 != sig1 and [t[0] for t in terms] == ["|archives", "|misplaced"]
       and terms[0][1] == 1, (len(sig1), len(sig3), terms))


def t_peer(S):
    """B3 through another PC: a 3.99.5 peer filed its .iso / .img / .fpkg / .ffpfsx as backups."""
    url = "http://10.255.0.9:8710/library/"
    old = {"name": "OldPC", "id": "p1", "games": [
        {"title_id": "PPSA01013", "name": "Disc", "install_key": "Disc-PPSA01013.iso", "format": "iso",
         "items": [{"install_key": "Disc-PPSA01013.iso", "kind": "backup", "file": "Disc-PPSA01013.iso",
                    "format": "iso", "size": 1 << 30}]},
        {"title_id": "PPSA01014", "name": "Raw", "install_key": "Raw-PPSA01014.img", "format": "img",
         "items": [{"install_key": "Raw-PPSA01014.img", "kind": "backup", "file": "Raw-PPSA01014.img",
                    "size": 1 << 20}]},
        {"title_id": None, "name": "Pk", "install_key": "Pk-CUSA01015.fpkg"},
        {"title_id": "PPSA01016", "name": "Good", "install_key": "Good-PPSA01016.ffpfsc", "format": "ffpfsc",
         "items": [{"install_key": "Good-PPSA01016.ffpfsc", "kind": "backup", "file": "Good-PPSA01016.ffpfsc",
                    "format": "ffpfsc", "size": 1 << 30}]},
        {"title_id": "PPSA01017", "name": "Folder", "install_key": "PPSA01017-app", "format": "folder",
         "items": [{"install_key": "PPSA01017-app", "kind": "backup", "file": "PPSA01017-app",
                    "format": "folder", "size": 1 << 30}]}]}
    new = {"name": "NewPC", "id": "p2", "games": [
        {"title_id": "CUSA01018", "name": "Pkg", "install_key": "Pkg-CUSA01018.fpkg",
         "items": [{"install_key": "Pkg-CUSA01018.fpkg", "kind": "base", "file": "Pkg-CUSA01018.fpkg",
                    "wrapper": "cnt", "platform": "PS4", "size": 1 << 20}]}]}
    games, by = [], {}
    S._merge_peer_games(old, url, games, by)
    S._merge_peer_games(new, url, games, by)
    got = dict((g.get("name"), (g.get("lane"), g.get("format"))) for g in games)
    ok("peer: a 3.99.5 PC's .iso / .img / .fpkg leave the list; its .ffpfsc and game folder are Mounts; a "
       "header-reading PC's .fpkg package is an Install",
       got == {"Good": ("mount", "ffpfsc"), "Folder": ("mount", "folder"), "Pkg": ("install", None)}, got)
    ok("peer: \"backup\" on its own is no proof - an .iso filed as one is no backup, an .ffpfsc or a folder is",
       not S.is_backup_item({"kind": "backup", "format": "iso", "file": "x.iso"})
       and not S.is_backup_item({"kind": "backup", "install_key": "x.img"})
       and S.is_backup_item({"kind": "backup", "install_key": "x.ffpfsc"})
       and S.is_backup_item({"kind": "backup", "format": "folder", "file": "PPSA01017-app"})
       and S.is_backup_item({"kind": "backup", "file": "Game.exfat"}), "")


def t_fpkg(S):
    """B2: an .fpkg is what its bytes say - a package card like any .pkg, or no card."""
    sys.path.insert(0, j(HERE, "fixtures"))
    try:
        import pkg_builder as PB
    finally:
        sys.path.remove(j(HERE, "fixtures"))
    base = tmpdir("fpkg")
    main = j(base, "Mutant Shop")
    games = j(main, "Games", "PS4")
    a1 = put(j(games, "A", "base.pkg"), PB.cnt(title="Game A", title_id="CUSA00101"))
    pk = put(j(games, "B", "Real-CUSA00103.fpkg"), PB.cnt(title="Game C", title_id="CUSA00103"))
    a2 = put(j(games, "C", "base.pkg"), PB.cnt(title="Game B", title_id="CUSA00102"))
    put(j(games, "D", "Image-PPSA00104.fpkg"), pfsc(1 << 17))
    cfg = {"library": {"main_root": main, "local_paths": []}}
    PF = S.pcfolders
    with Env().attr(PF, "DRIVES", types.SimpleNamespace(drives=lambda: [], tick=lambda force=False: False,
                                                        left_out=lambda: [], network_letters=lambda: set(),
                                                        report=lambda: {"drives": [], "left_out": []})):
        lib = S.Library(cfg)
        lib.scan(rename=False)
        sig1 = S.library_signature(cfg)
        put(j(games, "E", "Later-CUSA00105.fpkg"), PB.cnt(title="Game E", title_id="CUSA00105"))
        sig2 = S.library_signature(cfg)
    reg = dict(lib.file_registry)
    card = next((g for g in lib.games if g.get("title_id") == "CUSA00103"), {})
    items = card.get("base") or []
    q = S.Queue.__new__(S.Queue)
    q.library = lib
    ok("fpkg: an .fpkg whose header reads as a package is a package card like a .pkg - its title, platform, "
       "an install key, the install lane - and the install lane takes it as a package",
       card.get("name") == "Game C" and card.get("platform") == "PS4" and card.get("lane") == "install"
       and [i.get("install_key") for i in items] == ["Real-CUSA00103.fpkg"]
       and os.path.normcase(reg.get("Real-CUSA00103.fpkg") or "") == os.path.normcase(pk)
       and os.path.normcase(q._task_pkg_path({"key": "Real-CUSA00103.fpkg"}) or "") == os.path.normcase(pk)
       and not S._is_mount_request({"install_key": "Real-CUSA00103.fpkg"}, None), (card, sorted(reg)))
    ok("fpkg: an .fpkg that is no package is no card and no key; the .pkg keys are 3.99.5's",
       not [g for g in lib.games if g.get("title_id") == "PPSA00104"]
       and not [k for k in reg if "Image-PPSA00104" in k]
       and os.path.normcase(reg.get("base.pkg") or "") == os.path.normcase(a1)
       and os.path.normcase(reg.get("base.pkg.1") or "") == os.path.normcase(a2), sorted(reg))
    ok("fpkg: the library's fingerprint follows an added .fpkg", sig1 != sig2, (len(sig1), len(sig2)))
    # A PACKAGE .fpkg IN THE MAIN FOLDER ITSELF (A3.11) is a misplaced line and never a card - also when
    # the main folder is itself a library root, whose walk reaches it; an .fpkg there that is no package
    # is neither.
    mdir = tmpdir("fpkg-main")
    put(j(mdir, "Lost-CUSA00106.fpkg"), PB.cnt(title="Game F", title_id="CUSA00106"))
    put(j(mdir, "Img-PPSA00107.fpkg"), pfsc(1 << 17))
    put(j(mdir, "Games", "PS4", "G", "base.pkg"), PB.cnt(title="Game G", title_id="CUSA00108"))
    cfgm = {"library": {"main_root": mdir, "local_paths": [mdir]}}
    with Env().attr(PF, "DRIVES", types.SimpleNamespace(drives=lambda: [], tick=lambda force=False: False,
                                                        left_out=lambda: [], network_letters=lambda: set(),
                                                        report=lambda: {"drives": [], "left_out": []})):
        libm = S.Library(cfgm)
        libm.scan(rename=False)
        mis_fn = S.misplaced_game_files(cfgm)[0]
    tids = sorted(str(g.get("title_id")) for g in libm.games)
    ok("fpkg: a package .fpkg in the main folder itself is a misplaced line and no card (the main folder a "
       "library root too); an .fpkg there that is no package is neither",
       libm.misplaced == ["Lost-CUSA00106.fpkg"] and mis_fn == ["Lost-CUSA00106.fpkg"]
       and "CUSA00106" not in tids and "CUSA00108" in tids
       and not [k for k in libm.file_registry if "Lost-CUSA00106" in k], (libm.misplaced, tids,
                                                                            sorted(libm.file_registry)))
    # THE INSTALL LANE VERIFIES AN .fpkg PACKAGE LIKE A .pkg (B7): state "verifying" and an integrity
    # verdict before anything is handed over. The job is canceled the moment it says "verifying", so it
    # stops at the next phase boundary with nothing sent; a .pkg key is the control.
    ran = {}
    for key in ("Real-CUSA00103.fpkg", "base.pkg"):
        qi = S.Queue.__new__(S.Queue)
        qi.lock = threading.Lock()
        qi.cfg = {"companion": {"port": 8710}}
        qi.library = lib
        bi = Rec(engine_available=True)
        qi.fleet = types.SimpleNamespace(bridge=lambda cid, b_=bi: b_)
        states = []

        def rec_set(tt, _st=states, **kw):
            _st.append(kw.get("state"))
            tt.update(kw)
            if kw.get("state") == "verifying":
                tt["cancel"] = True
        qi._set = rec_set
        ti = {"id": "i-" + key, "console": "ps5", "key": key, "lane": "install", "state": "claimed",
              "cancel": False, "url": "http://127.0.0.1:9/library/" + key, "title_id": "CUSA00103"}
        raised = None
        try:
            qi._run(ti)                  # unverified, it would go on to the (fake) hand-over
        except Exception as e:                                         # noqa: BLE001
            raised = "raised %s" % type(e).__name__
        ran[key] = ("verifying" in states, isinstance(ti.get("integrity"), dict), ti.get("state"),
                    list(bi.calls)[:3], raised)
    ok("fpkg: an install of an .fpkg package is verified like a .pkg (state verifying, an integrity verdict) "
       "before anything is handed over",
       ran["Real-CUSA00103.fpkg"] == ran["base.pkg"] == (True, True, "canceled", ["engine_available"], None), ran)
    # THE DRIVE-ROOM ANSWER TAKES AN .fpkg KEY FOR A PACKAGE: a PS5 never installs a package to a USB
    # stick, so with room only on the stick it is refused like a .pkg - a backup counts the stick.
    devs = {"ps5": [{"id": "ssd0", "label": "Internal", "detected": True, "free": 20 << 30},
                    {"id": "usb0", "label": "USB", "detected": True, "free": 500 << 30}]}
    b5 = types.SimpleNamespace(name="PS5", ip="10.255.0.5", is_ps4=lambda: False,
                               _shop=lambda p, timeout=20, **k: devs if p == "/api/devices" else {})
    rreg = {"Real-CUSA00103.fpkg": pk, "base.pkg": a1,
            "Good-PPSA00109.ffpfsc": j(base, "nowhere", "Good-PPSA00109.ffpfsc")}
    hs = S._DetachedHandler(types.SimpleNamespace(
        library=types.SimpleNamespace(file_registry=rreg, games=[]),
        fleet=types.SimpleNamespace(bridge=lambda cid: b5)))
    room = dict((k, hs._space_refusal({"install_key": k, "size": 60 << 30, "name": "Game C"}, ["ps5"]))
                for k in rreg)
    ok("fpkg: the drive-room answer takes an .fpkg key for a package - no USB stick counts on a PS5, as for a "
       ".pkg; a backup still counts it",
       bool(room["Real-CUSA00103.fpkg"]) and "Internal" in str(room["Real-CUSA00103.fpkg"])
       and bool(room["base.pkg"]) and room["Good-PPSA00109.ffpfsc"] is None, room)
    # A PS5 (FIH) .fpkg WITH NO TITLE ID, sent to all consoles, never targets a PS4: its own header says
    # PS5 (A6.1). No card names the key here, so the library's cards have nothing to say and the header
    # read alone decides; a PS4 (CNT) .fpkg is the control. A dry run: decided, nothing queued or sent.
    fih = put(j(base, "loose", "Odd-name.fpkg"), PB.fih(title_id="PPSA00110", title="Game P"))
    ireg = {"Odd-name.fpkg": fih, "Cnt-name.fpkg": pk}
    b4 = types.SimpleNamespace(name="PS4", ip="10.255.0.4", is_ps4=lambda: True)
    b5b = types.SimpleNamespace(name="PS5", ip="10.255.0.5", is_ps4=lambda: False)
    fl = {"ps4": b4, "ps5": b5b}
    hi = S._DetachedHandler(types.SimpleNamespace(
        library=types.SimpleNamespace(file_registry=ireg, games=[], pkg_facts=lib.pkg_facts),
        fleet=types.SimpleNamespace(ids=lambda: ["ps4", "ps5"], bridge=lambda cid: fl.get(cid))))
    to = {}
    for k in ireg:
        try:
            r = hi._install({"install_key": k, "console": "all", "kind": "base", "dry_run": True, "name": k})
            d = r[0] if isinstance(r, tuple) else r
            to[k] = d.get("consoles")
        except Exception as e:                                         # noqa: BLE001
            to[k] = "raised %r" % e
    ok("fpkg: a PS5 (FIH) .fpkg with no title id sent to all consoles never targets a PS4 (its header read); "
       "a PS4 (CNT) one goes to both",
       to.get("Odd-name.fpkg") == ["ps5"] and to.get("Cnt-name.fpkg") == ["ps4", "ps5"], to)


# ------------------------------------------------------------------------------------------------ #
# archive: an app folder this PC cannot read whole                                                 #
# ------------------------------------------------------------------------------------------------ #
def t_mount_archive(S):
    """MEASURED (PC5 v2.6.1, 5,181 files, 2026-12-03): Windows locked, then took away, one file of an app the
    app itself had just unpacked; the copy stopped at 53% with "[Errno 22] Invalid argument" and half an app
    lay in the console's watch folder. Such a file is read out of the archive the folder was opened from, and
    everything else is copied as it lies there - the user's own files in the folder are in no archive."""
    import hashlib
    import zipfile
    P = S.payload_engine
    files = {"eboot.bin": b"\x7fELF" + b"e" * 5000, "sce_sys/param.json": b'{"titleId":"PPSA01234"}',
             "win/a.dll": b"a" * 900, "win/b.dll": b"b" * 700, "win/only/c.dll": b"c" * 90000}
    at = "/mnt/ext1/homebrew/PPSA01234/"

    def make(name, note=True):
        base = tmpdir(name)
        z = j(base, "App.zip")
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
            for n, c in files.items():
                f.writestr("App-v2.6.1/PPSA01234/" + n, c)
            f.writestr("App-v2.6.1/README.txt", b"beside the app")
        sha = hashlib.sha256(open(z, "rb").read()).hexdigest()
        for n, c in files.items():
            put(j(base, "PPSA01234", *n.split("/")), c)
        if note:
            with io.open(j(base, "PPSA01234", P.RELEASE_NOTE), "w", encoding="utf-8") as f:
                json.dump({"tag": "v2.6.1", "repo": "x/app", "asset": "App.zip", "sha256": sha, "at": 1}, f)
        os.rename(z, z + P.UNPACKED_SUFFIX)
        put(j(base, "PPSA01234", "games", "My Game.iso"), b"G" * 4000)
        return j(base, "PPSA01234"), z + P.UNPACKED_SUFFIX

    def run(local, opener=None, **kw):
        sent, order, made = {}, [], []

        def write(path, data, timeout=0, size=None):
            got = b""
            while True:
                c = data.read(65536)
                if not c:
                    break
                got += c
            sent[path] = got if len(got) == size else "SIZE %s of %s" % (len(got), size)
            order.append(path)
            return True
        b = Rec(ensure_register_path="already", fs_mkdir=lambda p_: made.append(p_) or True, fs_write=write)
        b.kind_label = lambda: "PS5"
        q = queue(S, b)
        done, pcts = [], []
        q._mount_confirm = lambda t_, b_, d_: done.append(d_)
        keep = q._set
        q._set = lambda t_, **k: (pcts.append(k["pct"]) if "pct" in k else None, keep(t_, **k))[1]
        t = mount_task(local, name="App", **kw)
        with Env().attr(S.time, "sleep", lambda s_: None):
            if opener:
                S.open = opener
            try:
                q._run_mount(t)
            finally:
                if opener:
                    del S.open
        return t, sent, order, made, done, pcts

    def whole(sent, but=None):
        want = dict(files, **(but or {}))
        return all(sent.get(at + n) == c for n, c in want.items()) and sent.get(at + "games/My Game.iso") == b"G" * 4000
    folder, arc = make("arc-whole")
    t, sent, order, made, done, pcts = run(folder)
    ok("archive: an app folder that is whole is copied file by file, as ever",
       whole(sent) and len(sent) == len(files) + 2 and done == ["/mnt/ext1/homebrew"] and t.get("state") != "error",
       (order, t.get("msg")))
    ok("archive: ...what makes it an app goes last: every other file, then eboot.bin, then sce_sys/param.json",
       order[-2:] == [at + "eboot.bin", at + "sce_sys/param.json"], order)
    put(j(folder, "win", "a.dll"), b"the user's own")
    t, sent, order, made, done, pcts = run(folder)
    ok("archive: ...and so is one with a file its user changed", whole(sent, {"win/a.dll": b"the user's own"}) and done, order)
    os.remove(j(folder, "win", "b.dll"))
    shutil.rmtree(j(folder, "win", "only"))
    os.remove(j(folder, "eboot.bin"))
    here = sum(os.path.getsize(j(dp, f)) for dp, _d, fs in os.walk(folder) for f in fs)
    t, sent, order, made, done, pcts = run(folder, total=here)
    ok("archive: files of the release gone from the folder come out of the archive, the user's own files go with them",
       whole(sent, {"win/a.dll": b"the user's own"}) and len(sent) == len(files) + 2 and done == ["/mnt/ext1/homebrew"],
       (order, t.get("msg")))
    ok("archive: ...into a folder made for them, still the app's own files last, and the bar counts them",
       made.count(at + "win/only") == 1 and made.index(at + "win/only") > made.index(at + "win")
       and order[-2:] == [at + "eboot.bin", at + "sce_sys/param.json"]
       and pcts == sorted(pcts) and pcts[-1] == 99 and pcts.count(99) == 1, (made, order, pcts))
    folder, arc = make("arc-locked")
    real = open

    def lock(*names):
        def locked(path, *a, **k):
            if os.path.basename(str(path)) in names:
                raise OSError(22, "Invalid argument", str(path))
            return real(path, *a, **k)
        return locked
    t, sent, order, made, done, pcts = run(folder, opener=lock("b.dll"))
    ok("archive: a file Windows keeps locked comes out of the archive too",
       whole(sent) and done == ["/mnt/ext1/homebrew"], (order, t.get("msg")))
    t, sent, order, made, done, pcts = run(folder, opener=lock("My Game.iso"))
    ok("archive: ...one of the user's own cannot: the row names it, and nothing makes half an app one",
       t.get("state") == "error" and t.get("fail_reason") == "file_unreadable" and "My Game.iso" in t.get("msg")
       and not done and at + "eboot.bin" not in sent and at + "sce_sys/param.json" not in sent, (order, t))
    put(j(folder, "win", "a.dll"), b"changed by its user")
    t, sent, order, made, done, pcts = run(folder, opener=lock("a.dll"))
    ok("archive: ...nor can a file of the release its user changed", t.get("state") == "error" and "a.dll" in t.get("msg")
       and not done, t)
    os.remove(arc)
    t, sent, order, made, done, pcts = run(folder, opener=lock("b.dll"))
    ok("archive: with the archive gone too the row names the file and says where to get the app",
       t.get("state") == "error" and t.get("fail_reason") == "file_unreadable" and "b.dll" in t.get("msg")
       and "the console downloads and unpacks it itself" in t.get("msg") and not done, t)
    folder, arc = make("arc-game", note=False)
    t, sent, order, made, done, pcts = run(folder, opener=lock("b.dll"))
    ok("archive: a game folder is no project's release: the row names the file and says Retry, not to get it elsewhere",
       t.get("state") == "error" and "b.dll" in t.get("msg") and "press Retry" in t.get("msg")
       and "console downloads" not in t.get("msg") and not done, t)


# ------------------------------------------------------------------------------------------------ #
# image: the bytes before the watch folder                                                         #
# ------------------------------------------------------------------------------------------------ #
def t_image(S):
    FT = S.filetypes
    base = tmpdir("image")
    bad = []
    for e in FOUR:
        for tag, data in (("4k", filler(4096)), ("zero", b"\x00" * (1 << 20))):
            f = put(j(base, tag, "Game-PPSA01234" + e), data)
            b = Rec(ensure_register_path="already", fs_mkdir=True)
            t = mount_task(f)
            queue(S, b)._run_mount(t)
            if (t.get("state") != "error" or t.get("why") != "send_image_bad_magic" or b.calls
                    or t.get("fail_reason") != "image_bad_magic"
                    or ("not a %s image" % e) not in (t.get("msg") or "")):
                bad.append((e, tag, t.get("state"), t.get("why"), b.calls, t.get("msg")))
    ok("image: for every mount format a 4 KiB file and a 1 MiB all-zero file are refused before anything is "
       "sent (nothing asked of the console)", not bad, bad[:3])
    # A MAGIC MISMATCH, BOTH DIRECTIONS: exFAT bytes named .ffpfsc; bytes with no magic at all named .ffpfs.
    mis = put(j(base, "mis", "Game-PPSA01234.ffpfsc"), exfat_bytes())
    none = put(j(base, "mis", "Game-PPSA01235.ffpfs"), filler(1 << 20))
    got = {}
    for proven in (frozenset([".ffpfsc", ".ffpfs"]), frozenset()):
        with Env().attr(FT, "MAGIC_PROVEN", proven):
            for f in (mis, none):
                b = Rec(ensure_register_path="already", fs_mkdir=False)
                t = mount_task(f)
                del SAID[:]
                queue(S, b)._run_mount(t)
                got[(bool(proven), os.path.splitext(f)[1])] = (t, list(b.calls), list(SAID))
    ref = [got[(True, e)] for e in (".ffpfsc", ".ffpfs")]
    ok("image: a magic mismatch for a format in MAGIC_PROVEN is refused before anything is sent",
       all(t.get("state") == "error" and t.get("why") == "send_image_bad_magic" and not c for t, c, _s in ref),
       [(t.get("state"), t.get("why"), c) for t, c, _s in ref])
    warn = [got[(False, e)] for e in (".ffpfsc", ".ffpfs")]
    ok("image: a magic mismatch for a format NOT in MAGIC_PROVEN is only warned - logged, and sent as before",
       all(t.get("warns") == ["image_magic_unverified"] and "ensure_register_path" in c and "fs_mkdir" in c
           and t.get("why") is None and [x for x in s if "image_magic_unverified" in x] for t, c, s in warn),
       [(t.get("warns"), t.get("why"), c, s[-2:]) for t, c, s in warn])
    good = put(j(base, "good", "Game-PPSA01236.ffpfsc"), pfsc())
    b = Rec(ensure_register_path="already", fs_mkdir=False)
    t = mount_task(good)
    with Env().attr(FT, "MAGIC_PROVEN", frozenset([".ffpfsc"])):
        queue(S, b)._run_mount(t)
    ok("image: a real image goes on unwarned (proven or not)",
       "fs_mkdir" in b.calls and not t.get("warns") and t.get("fail_reason") != "image_bad_magic", (t, b.calls))
    # .ffpfsc IS PROVEN - 43 of 43 .ffpfsc images measured on a real PS5 start with a PFS superblock (LE u64
    # @8 == 20130315). Under the SHIPPED filetypes.MAGIC_PROVEN (this test sets nothing): the measured heads - the
    # spec's own "measured" cases, their 16 bytes at the start of a 128 KiB file - go on unwarned, and a
    # .ffpfsc whose head is no PFS superblock (the measured head one byte late, or bytes with no magic at all)
    # is refused before anything is asked of the console.
    with io.open(j(ROOT, "tools", "fixtures", "filetype_cases.json"), encoding="utf-8") as fh:
        meas = [c for c in json.load(fh)["cases"] if c.get("measured") and c["name"].lower().endswith(".ffpfsc")]

    def head_file(runs, n=0x20000):
        out = bytearray(n)
        for off, hx in runs:
            raw = bytes.fromhex(hx)
            out[int(off):int(off) + len(raw)] = raw
        return bytes(out)
    shipped = []
    for k, c in enumerate(meas):
        f = put(j(base, "measured", "Game-PPSA0125%d.ffpfsc" % k), head_file(c["runs"]))
        b = Rec(ensure_register_path="already", fs_mkdir=False)
        t = mount_task(f)
        del SAID[:]
        queue(S, b)._run_mount(t)
        shipped.append((c["id"], t, list(b.calls), list(SAID)))
    ok("image: the .ffpfsc heads measured on a real PS5 go on unwarned under the shipped MAGIC_PROVEN",
       len(meas) >= 3 and ".ffpfsc" in FT.MAGIC_PROVEN and
       all("ensure_register_path" in c and "fs_mkdir" in c and not t.get("warns") and not t.get("why")
           and t.get("fail_reason") != "image_bad_magic" and not [x for x in s if "image_magic_unverified" in x]
           for _i, t, c, s in shipped),
       [(i, t.get("warns"), t.get("why"), t.get("msg"), c) for i, t, c, _s in shipped] or "no measured case")
    late = head_file([[1, meas[0]["runs"][0][1]]]) if meas else b""
    refused = []
    for tag, data in (("late", late), ("nomagic", filler(1 << 20))):
        f = put(j(base, "notpfs", "Game-PPSA01260-%s.ffpfsc" % tag), data)
        b = Rec(ensure_register_path="already", fs_mkdir=True)
        t = mount_task(f)
        queue(S, b)._run_mount(t)
        refused.append((tag, t, list(b.calls)))
    ok("image: a .ffpfsc whose head is no PFS superblock is refused before anything is asked of the console "
       "(the shipped MAGIC_PROVEN)",
       bool(meas) and all(t.get("state") == "error" and t.get("why") == "send_image_bad_magic" and not c
                          and t.get("fail_reason") == "image_bad_magic" and "not a .ffpfsc image" in (t.get("msg") or "")
                          for _g, t, c in refused),
       [(g, t.get("state"), t.get("why"), t.get("msg"), c) for g, t, c in refused])
    folder = j(base, "dump", "Game-PPSA01237")
    put(j(folder, "sce_sys", "param.json"), b"{}")
    put(j(folder, "tiny.ffpfsc"), b"\x00" * 4096)
    b = Rec(ensure_register_path="already", fs_mkdir=False)
    t = mount_task(folder)
    queue(S, b)._run_mount(t)
    ok("image: a game folder is never checked", "ensure_register_path" in b.calls and "fs_mkdir" in b.calls
       and t.get("fail_reason") != "image_bad_magic", (t, b.calls))
    chk = S.mount_image_check(j(base, "4k", "Game-PPSA01234.ffpkg"))
    ok("image: mount_image_check answers the refusal in the page's words (send_image_bad_magic, the format)",
       chk["verdict"] == "refuse" and chk["why"] == "send_image_bad_magic" and chk["format"] == "ffpkg"
       and chk["message"] == IMAGE_SAID % ".ffpkg", chk)
    # A REAL-SHAPED UFS2 .ffpkg: zeros for 64 KiB, its magic at 0x1055C. It goes on unwarned whether the
    # format is proven or not - and the check reads it ONCE, from its start, exactly 0x10560 bytes (a whole
    # 100 GB image is never read into memory; a 4 KiB read would refuse every real .ffpkg).
    ufs = put(j(base, "ufs2", "Real-PPSA01240.ffpkg"), ufs2_bytes())
    res = []
    for proven in (frozenset(), frozenset(FOUR)):
        b = Rec(ensure_register_path="already", fs_mkdir=False)
        t = mount_task(ufs)
        with Env().attr(FT, "MAGIC_PROVEN", proven), Opens(S) as o:
            queue(S, b)._run_mount(t)
        res.append((bool(proven), "fs_mkdir" in b.calls, t.get("warns"), t.get("fail_reason"), list(o.reads)))
    ok("image: a real-shaped UFS2 .ffpkg (zero boot block, magic at 0x1055C) goes on unwarned, proven or not",
       all(r[1] and not r[2] and r[3] != "image_bad_magic" for r in res), res)
    ok("image: the check reads the file once - at offset 0, exactly 0x10560 bytes",
       all(r[4] == [("Real-PPSA01240.ffpkg", 0, 0x10560)] for r in res), [r[4] for r in res])
    # A FILE THAT IS THERE BUT CANNOT BE READ (locked by another program) goes on unchecked, and the log
    # says so; ONE THAT WENT AWAY between the lane's look and the check is never "sent unchecked": nothing
    # is sent and the row says the file is missing.
    lk = put(j(base, "locked", "Game-PPSA01241.ffpfsc"), pfsc())
    b = Rec(ensure_register_path="already", fs_mkdir=False)
    t = mount_task(lk)
    del SAID[:]
    with Opens(S, fail={"Game-PPSA01241.ffpfsc": PermissionError(13, "in use by another program")}):
        queue(S, b)._run_mount(t)
    ok("image: a file that is there but cannot be read goes on unchecked, and the log says so",
       "fs_mkdir" in b.calls and t.get("fail_reason") != "image_bad_magic" and not t.get("warns")
       and [x for x in SAID if "sent unchecked" in x], (t, b.calls, SAID[-2:]))
    gone = put(j(base, "gone", "Game-PPSA01242.ffpfsc"), pfsc())

    def vanish():
        os.remove(gone)
        return FileNotFoundError(2, "gone", gone)
    b = Rec(ensure_register_path="already", fs_mkdir=True)
    t = mount_task(gone)
    del SAID[:]
    raised = None
    with Opens(S, fail={"Game-PPSA01242.ffpfsc": vanish}):
        try:
            queue(S, b)._run_mount(t)
        except Exception as e:                                         # noqa: BLE001 - the lane must not
            raised = e
    ok("image: a file gone before its check - nothing asked of the console, the row says it is missing, the "
       "log never says sent unchecked",
       raised is None and t.get("state") == "error" and "missing" in (t.get("msg") or "") and not b.calls
       and not [x for x in SAID if "sent unchecked" in x] and [x for x in SAID if "not there any more" in x],
       (raised, t, b.calls, SAID[-2:]))
    # A RETRY STARTS CLEAN: what an earlier run of the row said (the image check's why/format/warns, the
    # register step's answer) is not this run's.
    good2 = put(j(base, "retry", "Game-PPSA01243.ffpfsc"), pfsc())
    t = mount_task(good2, why="send_image_bad_magic", format="ffpfsc", warns=["image_magic_unverified"],
                   register_path="user-off", state="queued")
    queue(S, Rec(ensure_register_path="already", fs_mkdir=False))._run_mount(t)

    def boom():
        raise OSError("the console did not answer")
    t2 = mount_task(good2, register_path="user-off", why="send_image_bad_magic")
    queue(S, Rec(ensure_register_path=boom, fs_mkdir=False))._run_mount(t2)
    ok("image: a retried row keeps nothing an earlier run said (why, format, warns, register_path)",
       t.get("register_path") == "already" and "why" not in t and "format" not in t and "warns" not in t
       and t.get("fail_reason") == "console_unreachable"
       and "register_path" not in t2 and "why" not in t2, (t, t2))


# ------------------------------------------------------------------------------------------------ #
# far: an image another PC holds                                                                   #
# ------------------------------------------------------------------------------------------------ #
def serve(handler, **attrs):
    from http.server import ThreadingHTTPServer
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    srv.daemon_threads = True
    for k, v in attrs.items():
        setattr(srv, k, v)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d/library/" % srv.server_address[1]


def far_task(url, name, **kw):
    """The row _install queues for a backup on another PC: an address and a name, no file here."""
    t = {"id": "f", "console": "ps5", "dest": "/mnt/ext1/homebrew", "lane": "mount", "cancel": False,
         "state": "transferring", "title_id": "PPSA01234", "url": url, "remote_name": name, "total": 1 << 20}
    t.update(kw)
    return t


def t_far(S):
    from http.server import BaseHTTPRequestHandler
    FT = S.filetypes
    base = tmpdir("far")
    bad, pfs = filler(1 << 20), bytearray(filler(1 << 20))
    pfs[0:16] = b"\x02" + b"\x00" * 7 + (20130315).to_bytes(8, "little")
    files = {"Bad-PPSA01270.ffpfsc": bad, "Tiny-PPSA01271.ffpkg": filler(4096),
             "Good-PPSA01272.ffpfsc": bytes(pfs), "Ufs-PPSA01273.ffpkg": ufs2_bytes(),
             "Odd-PPSA01274.ffpfs": bad}
    reg = dict((k, put(j(base, k), v)) for k, v in files.items())
    asked = []

    class Real(S.Handler):
        def log_message(self, *a):
            pass

        def _serve_library(self, key):
            asked.append((key, self.headers.get("Range")))
            return S.Handler._serve_library(self, key)
    srv, url = serve(Real, library=types.SimpleNamespace(file_registry=reg), transfers={}, cfg={})

    def run(name, u=None, task=None, **kw):
        """One row through the mount lane: (row, what the console was asked, the other PC's requests, the log)."""
        b = Rec(ensure_register_path="already", fs_mkdir=True, fetch_to=(False, {"error": "the console said no"}))
        t = far_task((url + name) if u is None else u, name, **kw)
        del asked[:]
        del SAID[:]
        queue(S, b)._run_mount(t)
        return t, list(b.calls), list(asked), list(SAID)
    piece = "bytes=0-%d" % (0x10560 - 1)
    try:
        t, c, a, _s = run("Bad-PPSA01270.ffpfsc")
        sent = (srv.transfers.get("Bad-PPSA01270.ffpfsc") or {}).get("sent")
        ok("far: a file on another PC that is no image is refused before the console is asked for anything - one "
           "Range request for its first 0x10560 bytes, the page's key and its whole sentence",
           piece == "bytes=0-66911" and a == [("Bad-PPSA01270.ffpfsc", piece)] and sent == 66912 and not c
           and t.get("state") == "error" and t.get("fail_reason") == "image_bad_magic"
           and t.get("why") == "send_image_bad_magic" and t.get("format") == "ffpfsc"
           and t.get("msg") == IMAGE_SAID % ".ffpfsc", (t, c, a, sent))
        t, c, a, _s = run("Tiny-PPSA01271.ffpkg")
        ok("far: a 4 KiB image on another PC is refused too (the whole file is the piece)",
           not c and len(a) == 1 and t.get("why") == "send_image_bad_magic" and t.get("format") == "ffpkg", (t, c, a))
        res = []
        for nm in ("Good-PPSA01272.ffpfsc", "Ufs-PPSA01273.ffpkg"):
            with Env().attr(FT, "MAGIC_PROVEN", frozenset(FOUR)):
                t, c, a, s = run(nm)
            res.append((nm, c, a, t.get("warns"), t.get("why"), t.get("msg"), [x for x in s if "unchecked" in x]))
        ok("far: a real image on another PC goes on to the console unwarned, its magic read where it is (.ffpfsc at 8, "
           ".ffpkg at 0x1055C)",
           all("fetch_to" in r[1] and r[2] == [(r[0], piece)] and not r[3] and not r[4] and not r[6]
               and r[5] == "the console said no" for r in res), res)
        t, c, _a, s = run("Odd-PPSA01274.ffpfs")
        ok("far: a format not proven yet is only warned, as for this PC's own file",
           "fetch_to" in c and t.get("warns") == ["image_magic_unverified"] and not t.get("why")
           and [x for x in s if "image_magic_unverified" in x], (t, c, s[-2:]))
        t, c, a, _s = run("PPSA01237-app")
        ok("far: a game folder on another PC is never asked for its first bytes",
           not a and "ensure_register_path" in c and t.get("fail_reason") != "image_bad_magic", (t, c, a))
        # A BACKUP THIS PC COPIES FIRST (the fallback when the PC that has it cannot send it): the look comes
        # before the copy.
        rows = []
        for nm in ("Bad-PPSA01270.ffpfsc", "Good-PPSA01272.ffpfsc"):
            q = queue(S, Rec())
            copied = []

            def copy(tt, _c=copied):
                _c.append(tt.get("url"))
                tt.update(state="error", msg="The copy stopped")
            q._run_pc_copy = copy
            t = far_task(url + nm, "", lane="peer-mount", file=nm, why="send_image_bad_magic", format="ffpfsc",
                         warns=["image_magic_unverified"])
            del asked[:]
            q._run_peer_mount(t)
            rows.append((t, copied, list(asked)))
        (t1, c1, a1), (t2, c2, a2) = rows
        ok("far: a backup copied through this PC first is refused before the copy starts when it is no image; a real "
           "one is copied",
           not c1 and a1 == [("Bad-PPSA01270.ffpfsc", piece)] and t1.get("state") == "error"
           and t1.get("why") == "send_image_bad_magic" and t1.get("msg") == IMAGE_SAID % ".ffpfsc"
           and c2 == [url + "Good-PPSA01272.ffpfsc"] and len(a2) == 1, rows)
        ok("far: a copy that fails on a Retry keeps nothing an earlier refusal said",
           c2 and t2.get("msg") == "The copy stopped" and not [k for k in ("why", "format", "warns") if k in t2], t2)
    finally:
        srv.shutdown()
        srv.server_close()

    # PCs THAT DO NOT GIVE THAT PIECE. Every one of them holds the file the rule refuses, so an answer judged
    # although it is not the piece asked for shows as a refusal.
    class Odd(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            how = self.path.split("/library/", 1)[-1].split("-", 1)[0]
            if how == "late":
                time.sleep(3)
            n = 0x10560
            if how in ("missing", "broken"):
                self.send_response(404 if how == "missing" else 500)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_response(200 if how == "whole" else 206)
            rng = {"elsewhere": "bytes 4096-%d/%d" % (4096 + n - 1, len(bad)), "half": "bytes 0-%d/%d" % (n // 2 - 1, len(bad)),
                   "short": "bytes 0-%d/%d" % (n - 1, len(bad)), "late": "bytes 0-%d/%d" % (n - 1, len(bad)),
                   "nosize": "bytes 0-%d/*" % (n - 1)}.get(how)
            if rng:
                self.send_header("Content-Range", rng)
            body = {"whole": bad, "half": bad[:n // 2], "short": bad[:70000][:5000]}.get(how, bad[:n])
            self.send_header("Content-Length", str(n if how == "short" else len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except OSError:
                pass
    srv, url = serve(Odd)
    try:
        got = {}
        for how in ("whole", "unranged", "elsewhere", "half", "short", "nosize", "missing", "broken"):
            nm = how + "-PPSA01275.ffpfsc"
            t, c, _a, s = run(nm, url + nm)
            got[how] = ("fetch_to" in c, t.get("why"), t.get("msg"), len([x for x in s if "sent unchecked" in x]))
        ok("far: an answer that is not that whole piece is never a refusal (no ranges, another place, too short, no "
           "size, an error) - the image goes on as before and the log says it was not checked",
           len(got) == 8 and all(v == (True, None, "the console said no", 1) for v in got.values()), got)
        with Env().attr(S, "PEER_HEAD_TIMEOUT_S", 0.4):
            at = time.time()
            t, c, _a, s = run("late-PPSA01276.ffpfsc", url + "late-PPSA01276.ffpfsc")
            took = time.time() - at
    finally:
        srv.shutdown()
        srv.server_close()
    t3, c3, _a, s3 = run("Off-PPSA01277.ffpfsc", url + "Off-PPSA01277.ffpfsc")     # nothing listens there now
    ok("far: a PC that is late or not there is never a refusal either, and is not waited for past its time",
       all("fetch_to" in x and not y.get("why") and [z for z in w if "sent unchecked" in z]
           for x, y, w in ((c, t, s), (c3, t3, s3))) and took < 2.5, (t, c, took, t3, c3))


def t_far_slow(S):
    """One limit for the whole look, and an X that ends it."""
    from http.server import BaseHTTPRequestHandler
    bad = filler(300000)
    n = 0x10560
    ended = {}

    class Drip(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            how = self.path.split("/library/", 1)[-1].split("-", 1)[0]
            head = ("HTTP/1.1 206 Partial Content\r\nContent-Range: bytes 0-%d/%d\r\nContent-Length: %d\r\n"
                    "Connection: close\r\n\r\n" % (n - 1, len(bad), n)).encode("ascii")
            if how == "silent":
                time.sleep(9)
                return
            # every piece comes well inside the limit; all of them take many times as long
            parts = ([head[i:i + 4] for i in range(0, len(head), 4)] + [bad[:n]] if how == "head" else
                     [head] + [bad[i:i + 2000] for i in range(0, n, 2000)])
            at = time.time()
            try:
                for p in parts:
                    self.wfile.write(p)
                    self.wfile.flush()
                    time.sleep(0.25)
                ended[how] = "all of it was taken"
            except OSError:
                ended[how] = round(time.time() - at, 1)
    srv, url = serve(Drip)

    def run(how, lane="mount", x=None, limit=0.8):
        """One row: (row, what the console was asked, what was copied, how long it took, the log)."""
        b = Rec(ensure_register_path="already", fs_mkdir=True, fetch_to=(False, {"error": "the console said no"}))
        q, copied = queue(S, b), []

        def copy(tt):
            copied.append(tt.get("url"))
            tt.update(state="error", msg="The copy stopped")
        q._run_pc_copy = copy
        nm = how + "-PPSA01280.ffpfsc"
        t = far_task(url + nm, nm, lane=lane, file=nm)
        if x:
            tm = threading.Timer(x, lambda: t.__setitem__("cancel", True))
            tm.daemon = True
            tm.start()
        del SAID[:]
        at = time.time()
        with Env().attr(S, "PEER_HEAD_TIMEOUT_S", limit):
            (q._run_peer_mount if lane == "peer-mount" else q._run_mount)(t)
        return t, list(b.calls), copied, time.time() - at, list(SAID)
    try:
        got = dict((how, run(how)) for how in ("head", "body"))
        ok("far: a PC that sends its piece a little at a time is not waited for past the one limit (its headers so, its "
           "bytes so) - the image goes on as before and the log says it was not checked",
           all("fetch_to" in c and not t.get("why") and took < 4 and len([x for x in s if "sent unchecked" in x]) == 1
               for t, c, _p, took, s in got.values()), dict((k, (v[0].get("msg"), v[1], v[3], v[4])) for k, v in got.items()))
        until = time.time() + 4
        while "body" not in ended and time.time() < until:
            time.sleep(0.05)
        ok("far: ...and no more is read from it after that", isinstance(ended.get("body"), float), ended)
        res = [run("silent", lane, 0.4, 6) for lane in ("mount", "peer-mount")]
        ok("far: an X pressed while the other PC is waited for ends the row as canceled at once - the console is asked for "
           "nothing and no copy starts",
           all(t.get("state") == "canceled" and not t.get("why") and not c and not p and took < 4
               for t, c, p, took, _s in res), [(r[0].get("state"), r[0].get("msg")) + r[1:4] for r in res])
    finally:
        srv.shutdown()
        srv.server_close()


def t_far_name(S):
    """The name a file on another PC goes by, from the press (the real /api/install) to the console; and the way through
    this PC when the one that holds it cannot send it itself."""
    base = tmpdir("far-name")
    bad, pfs = filler(300000), bytearray(filler(300000))
    pfs[0:16] = b"\x02" + b"\x00" * 7 + (20130315).to_bytes(8, "little")
    nm, piece = "Game-PPSA01270.ffpfsc", "bytes=0-66911"
    drv = "PMSDRV-1111AAAA-" + nm
    reg = {nm: put(j(base, "a", nm), bytes(pfs)), drv: put(j(base, "b", nm), bytes(pfs)),
           nm + ".1": put(j(base, "c", nm), bytes(pfs)), nm + ".2": put(j(base, "d", nm), bad),
           "PPSA01271-app": put(j(base, "e", nm), bytes(pfs))}
    asked, on_post = [], []

    class Owner(S.Handler):
        def log_message(self, *a):
            pass

        def _serve_library(self, key):
            asked.append(("GET", key, self.headers.get("Range")))
            return S.Handler._serve_library(self, key)

        def do_POST(self):                       # it cannot take the job
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            asked.append(("POST", self.path, None))
            for f in on_post:
                f()
            self.send_response(500)
            self.send_header("Content-Length", "0")
            self.end_headers()
    srv, url = serve(Owner, library=types.SimpleNamespace(file_registry=reg), transfers={}, cfg={})
    main = j(base, "Mutant Shop")
    cfg = {"companion": {"port": 8710}, "library": {"main_root": main, "local_paths": []}}

    def press(key, fname, items=True):
        """/api/install for a file that PC lists: the row it queues."""
        pg = {"title_id": "PPSA01270", "name": "Game", "platform": "PS5", "format": "ffpfsc", "install_key": key}
        if items:
            pg["items"] = [{"install_key": key, "kind": "backup", "file": fname, "format": "ffpfsc", "size": 300000,
                            "wrapper": "", "platform": "PS5"}]
        games, rows, said = [], [], []
        S._merge_peer_games({"name": "Other", "id": "p", "games": [pg]}, url, games, {})
        b = Rec(is_ps4=False)
        h = S.Handler.__new__(S.Handler)
        h.server = types.SimpleNamespace(
            cfg=cfg, library=types.SimpleNamespace(file_registry={}, file_sizes={}, games=[]),
            fleet=types.SimpleNamespace(bridge=lambda cid: b, ids=lambda: ["ps5"], bridges={"ps5": b},
                                        consoles=[{"id": "ps5", "kind": "ps5"}], items=lambda: [("ps5", b)],
                                        targets=lambda *a, **k: ["ps5"]),
            queue=types.SimpleNamespace(add=lambda t: rows.append(t) or "j1", tasks={}, order=[]))
        h.path, h.headers, h.client_address = "/api/install", {}, ("127.0.0.1", 1)
        h._origin_ok = lambda: True
        h._body = lambda: {"install_key": key, "console": "ps5", "drive": "ext1", "title_id": "", "force": True,
                           "kind": "base"}
        h._json = lambda o, code=200: said.append((code, o))
        with Env().attr(S, "build_federated_library", lambda _srv: {"games": games}):
            h._do_POST()
        return dict(rows[0], id="x", state="transferring", cancel=False) if rows else {"no row": said}

    def send(t, **answers):
        """The row through the real lanes: (row, the files the console was told to write, that PC's requests)."""
        told = []

        def fetch_to(u, dest, name, **k):
            told.append("%s/%s" % (dest, name))
            return False, answers.get("fetch") or {"error": "the console said no"}

        def fs_write(path, body, **k):
            told.append("pushed " + path)
            while body.read(1 << 16):
                pass
            return True
        q = queue(S, Rec(ensure_register_path="already", fs_mkdir=True, fetch_to=fetch_to, fs_write=fs_write))
        q.cfg = cfg
        q._mount_confirm = lambda tt, b, d: tt.update(state="playable", msg="sent")
        del asked[:]
        if "no row" not in t:
            q._run_mount(t)
        return t, told, list(asked)
    try:
        want = "/mnt/ext1/homebrew/" + nm
        got = {}
        for label, key, fname, items in (("main drive", nm, nm, True), ("second drive", drv, nm, True),
                                         ("second of one name", nm + ".1", nm, True),
                                         ("a path", nm, "..\\..\\x/" + nm, True), ("an older PC's title", nm, "Game", True),
                                         ("an older PC, no list", nm, None, False)):
            t, told, _a = send(press(key, fname, items))
            got[label] = (told, t.get("remote_name") or t)
        ok("far: the console is told the file's own name, never its key (a second drive's PMSDRV-, a second file's .1), "
           "nor a path; a PC that does not say it is taken at its key, as before",
           len(got) == 6 and all(v == ([want], nm) for v in got.values()), got)
        t, told, a = send(press(nm + ".2", nm))
        ok("far: a wrong image whose key ends in a number is looked at and refused like any other",
           a == [("GET", nm + ".2", piece)] and not told and t.get("why") == "send_image_bad_magic"
           and t.get("msg") == IMAGE_SAID % ".ffpfsc", (t, told, a))
        # THE WAY THROUGH THIS PC: a console that cannot download, and a PC that cannot take the job.
        old = {"fetch": {"unsupported": True}}
        here = j(S.pcfolders.copy_dest(cfg, "PS5"), nm)
        rows = []
        for key in (drv, nm + ".1"):
            t, told, a = send(press(key, nm), **old)
            rows.append((t.get("state"), told, a, os.path.isfile(here) and os.path.getsize(here),
                         sorted(os.listdir(os.path.dirname(here)))))
            if os.path.isfile(here):
                os.remove(here)
        ok("far: a PC that cannot send it itself is asked for its first bytes once, then for the file - which is called by "
           "its own name in this library and on the console",
           [r[0] for r in rows] == ["playable"] * 2 and all(r[3] == 300000 and r[4] == [nm] for r in rows)
           and [r[2] for r in rows] == [[("GET", k, piece), ("POST", "/api/install", None), ("GET", k, None)]
                                        for k in (drv, nm + ".1")]
           and all(r[1][0] == want and r[1][-1] == "pushed " + want and len(set(r[1])) == 2 for r in rows), rows)
        # ...BY A PLAIN NAME, WHATEVER THAT PC SAYS: a drive or a stream in it is not a place this PC writes to.
        rows = []
        for key, said in (("one", "C:evil.ffpfsc"), ("two", "game:evil.ffpfsc"), ("game%3Aevil.ffpfsc", "Game"),
                          ("%2e%2e", "Game")):
            reg[S.unquote(key)] = reg[drv]
            t, told, a = send(press(key, said), **old)
            made = sorted(os.listdir(os.path.dirname(here)))
            rows.append((t.get("state"), t.get("file"), made, t.get("local_path") == j(os.path.dirname(here), t.get("file")),
                         set(x.rsplit("/", 1)[-1] for x in told)))
            for x in made:
                os.remove(j(os.path.dirname(here), x))
        want_n = ["C_evil.ffpfsc", "game_evil.ffpfsc", "game_evil.ffpfsc", "backup.ffpfsc"]
        ok("far: a copy made here when that PC cannot send it is a plain name in the games folder, whatever it is called there",
           rows == [("playable", x, [x], True, {x}) for x in want_n], rows)
        t = press(drv, nm)
        on_post.append(lambda: t.__setitem__("cancel", True))
        t, told, a = send(t, **old)
        del on_post[:]
        ok("far: an X pressed while the PC that has it is asked to send it ends the row before a copy starts",
           t.get("state") == "canceled" and [x[0] for x in a] == ["GET", "POST"] and not os.path.exists(here)
           and not os.path.exists(here + ".part"), (t, a))
        put(here, b"another build of it")
        t, told, a = send(press(drv, nm), **old)
        ok("far: another file of that name in this library is never sent in its place",
           t.get("state") == "error" and nm in t.get("msg") and not [x for x in told if x.startswith("pushed")]
           and [x[0] for x in a] == ["GET", "POST"] and open(here, "rb").read() == b"another build of it", (t, told, a))
        os.remove(here)
    finally:
        srv.shutdown()
        srv.server_close()


# ------------------------------------------------------------------------------------------------ #
# usb                                                                                              #
# ------------------------------------------------------------------------------------------------ #
def t_usb(S):
    # The blocked row as a careless console might send it: a top-level install key, lane "install", and
    # keys on its base, update and add-on - every one of them must go.
    doc = {"games": [
        {"title_id": "PPSA01234", "name": "A PS5 game", "platform": "PS5", "source": "usb0", "lane": "install",
         "installable": False, "why": "snd_err_ps5_on_ps4", "local_path": "/mnt/usb0/a.pkg",
         "install_key": "local:/mnt/usb0/a.pkg",
         "base": [{"install_key": "local:/mnt/usb0/a.pkg", "file": "a.pkg"}],
         "updates": [{"install_key": "local:/mnt/usb0/a-upd.pkg", "file": "a-upd.pkg", "kind": "update"}],
         "dlc": [{"install_key": "local:/mnt/usb0/a-dlc.pkg", "file": "a-dlc.pkg", "kind": "dlc"}]},
        {"title_id": "CUSA01234", "name": "A PS4 game", "platform": "PS4", "source": "usb1",
         "install_key": "local:/mnt/usb1/b.pkg", "base": [{"install_key": "local:/mnt/usb1/b.pkg"}],
         "updates": [], "dlc": []},
        {"title_id": "CUSA05678", "name": "Installed", "source": "internal", "base": []}]}
    b = S.Ps5Bridge.__new__(S.Ps5Bridge)
    b._shop = lambda path, timeout=20, **k: doc if path == "/api/library" else {}
    rows = b.console_usb_packages()
    by = dict((r.get("title_id"), r) for r in rows)
    ps5 = by.get("PPSA01234") or {}
    ps4 = by.get("CUSA01234") or {}
    items = [x for part in ("base", "updates", "dlc") for x in (ps5.get(part) or [])]
    ok("usb: a row the console marks installable:false keeps its why, gets no install key and never the "
       "install lane",
       ps5.get("installable") is False and ps5.get("why") == "snd_err_ps5_on_ps4" and ps5.get("lane") != "install"
       and "install_key" not in ps5 and len(items) == 3 and all("install_key" not in x for x in items)
       and all(x.get("installable") is False for x in items), ps5)
    ok("usb: an installable USB row gets the install lane as before; a row not on a USB drive is not listed",
       ps4.get("lane") == "install" and ps4.get("install_key") == "local:/mnt/usb1/b.pkg"
       and "CUSA05678" not in by and len(rows) == 2, rows)
    # TWO CONSOLES, ONE PS5 PACKAGE ON BOTH STICKS: the PS4 lists it installable:false, the PS5 installable.
    # Whichever console the fleet lists first, the library has ONE row for it - the PS5's installable one -
    # and the blocked row never takes in, or hands over, an item.
    ps4_doc = {"games": [dict(doc["games"][0], source="usb0", lane="", base=[], updates=[], dlc=[])]}
    ps5_doc = {"games": [{"title_id": "PPSA01234", "name": "A PS5 game", "platform": "PS5", "source": "usb0",
                          "lane": "install", "local_path": "/mnt/usb0/a.pkg",
                          "base": [{"install_key": "local:/mnt/usb0/a.pkg", "file": "a.pkg", "kind": "base"}],
                          "updates": [], "dlc": []}]}

    def br(d):
        x = S.Ps5Bridge.__new__(S.Ps5Bridge)
        x._shop = lambda path, timeout=20, **k: d if path == "/api/library" else {}
        x.console_apps = lambda: []
        return x
    lib = types.SimpleNamespace(games=[], misplaced=[], misplaced_root="", archives=[])
    seen = []
    for order in (["ps4", "ps5"], ["ps5", "ps4"]):
        brs = {"ps4": br(ps4_doc), "ps5": br(ps5_doc)}
        srv = types.SimpleNamespace(library=lib, fleet=types.SimpleNamespace(ids=lambda o=order: list(o),
                                                                            bridge=lambda cid, b_=brs: b_[cid]))
        try:
            got = [g for g in S.build_library(srv)["games"] if g.get("title_id") == "PPSA01234"]
        except Exception as e:                                       # noqa: BLE001
            got = ["raised %r" % e]
        seen.append([(g.get("installable"), g.get("lane"), [x.get("install_key") for x in g.get("base") or []])
                     if isinstance(g, dict) else g for g in got])
    ok("usb: two consoles with one PS5 package on their sticks - one row, the PS5's installable one, whichever "
       "console is listed first",
       seen[0] == seen[1] == [(None, "install", ["local:/mnt/usb0/a.pkg"])], seen)
    # THIS PC'S CARD WITH NO BASE (only an update) AND A BLOCKED USB ROW OF THE SAME TITLE (the PS4 lists
    # the PS5 base from its stick, installable:false): the card never takes the blocked row's base.
    pc_card = {"title_id": "PPSA01234", "name": "A PS5 game", "platform": "PS5", "lane": "install",
               "base": [], "updates": [{"install_key": "upd.pkg", "file": "upd.pkg", "kind": "update"}],
               "dlc": []}
    ps4_full = {"games": [dict(doc["games"][0], source="usb0", lane="install",
                               base=[{"install_key": "local:/mnt/usb0/a.pkg", "file": "a.pkg", "kind": "base"}],
                               updates=[], dlc=[])]}
    lib_pc = types.SimpleNamespace(games=[pc_card], misplaced=[], misplaced_root="", archives=[])
    brs1 = {"ps4": br(ps4_full)}
    srv1 = types.SimpleNamespace(library=lib_pc, fleet=types.SimpleNamespace(ids=lambda: ["ps4"],
                                                                            bridge=lambda cid: brs1[cid]))
    try:
        rows1 = [g for g in S.build_library(srv1)["games"] if g.get("title_id") == "PPSA01234"]
    except Exception as e:                                           # noqa: BLE001
        rows1 = ["raised %r" % e]
    ok("usb: this PC's card with no base never takes a blocked USB row's base - the base stays empty, its "
       "update stays",
       len(rows1) == 1 and isinstance(rows1[0], dict) and rows1[0].get("base") == []
       and [x.get("install_key") for x in rows1[0].get("updates") or []] == ["upd.pkg"]
       and rows1[0].get("installable") is not False, rows1)


# ------------------------------------------------------------------------------------------------ #
# relay                                                                                            #
# ------------------------------------------------------------------------------------------------ #
def t_dead_link(S):
    """A console that is gone without a word: the connection a copy waits on is one the system asks after."""
    import ftplib
    import http.client
    import socket
    import threading
    ls = socket.socket()
    ls.bind(("127.0.0.1", 0))
    ls.listen(4)
    port, held = ls.getsockname()[1], []

    def answer():
        for _ in range(3):
            c, _a = ls.accept()
            held.append(c)
            if len(held) == 2:
                c.sendall(b"220 hi\r\n")
    threading.Thread(target=answer, daemon=True).start()
    h = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    h.connect()
    f = ftplib.FTP()
    f.connect("127.0.0.1", port, timeout=5)
    asked, real = [], socket.create_connection.made

    class Sock(object):
        def __init__(self, s):
            self.s = s

        def ioctl(self, *a):
            asked.append(a)

        def __getattr__(self, k):
            return getattr(self.s, k)
    try:
        S.watched_connection.made = lambda *a, **k: Sock(real(*a, **k))
        c = socket.create_connection(("127.0.0.1", port), 5)
    finally:
        S.watched_connection.made = real
    on = [s.getsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE) for s in (h.sock, f.sock, c)]
    secs = (asked[0][1][1] + 10 * asked[0][1][2]) / 1000.0 if asked else (
        c.getsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE)
        + c.getsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL) * c.getsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPCNT))
    ok("dead link: HTTP's and FTP's connections are asked after, and given up within two minutes", all(on) and 30 <= secs <= 120,
       (on, secs, asked))
    for x in [h, f, c, ls] + held:
        x.close()


def t_relay(S):
    s1 = S.fs_refusal_sentence({"error": "image_bad_magic", "format": "ffpfsc", "quarantined": True}, 422, sent=True)
    s2 = S.fs_refusal_sentence({"error": "image_bad_magic", "detail": "The console's own words."}, 422, sent=True)
    k1 = S.console_refusal({"error": "image_bad_magic", "format": "exfat"})
    ok("relay: /api/fs/write's image_bad_magic is worded with its format when the console sent no sentence, "
       "and keyed send_image_bad_magic",
       s1 == IMAGE_SAID % ".ffpfsc" and s2 == "The console's own words." and k1[0] == "send_image_bad_magic"
       and ".exfat image" in k1[1], (s1, s2, k1))
    codes = dict((c, S.console_refusal({"error": c})) for c in ("elf_not_payload", "elf_wrong_arch",
                                                                "unknown-raw-payload", "busy"))
    ok("relay: every 4.0.0 console refusal has the page's key (send_elf_not_payload, send_elf_wrong_arch, "
       "phb_not_runnable) and English; anything else has none",
       codes["elf_not_payload"][0] == "send_elf_not_payload" and codes["elf_wrong_arch"][0] == "send_elf_wrong_arch"
       and codes["unknown-raw-payload"][0] == "phb_not_runnable" and codes["busy"] == ("", "")
       and all(codes[c][1] for c in ("elf_not_payload", "elf_wrong_arch", "unknown-raw-payload")), codes)
    base = tmpdir("relay")
    img = put(j(base, "Game-PPSA01234.ffpfsc"), pfsc())
    said = S.FsRefusal("image_bad_magic", "This file is not a ffpfsc image, so it was not put where the "
                       "mounter would try it.", 422,
                       {"error": "image_bad_magic", "why": "send_image_bad_magic", "format": "ffpfsc",
                        "quarantined": True})
    b = Rec(ensure_register_path="already", fs_mkdir=True, fs_write=said)
    t = mount_task(img, lane="push")
    queue(S, b)._run_mount(t)
    ok("relay: the push lane relays the console's image refusal with why send_image_bad_magic",
       t.get("state") == "error" and t.get("why") == "send_image_bad_magic" and t.get("msg") == said.detail
       and t.get("fail_reason") == "console_refused", t)
    jobs = iter([{"job_id": 5, "state": "error", "why": "image_bad_magic",
                  "msg": "This file is not a ffpfsc image, so it was not put where the mounter would try it."}])
    b = Rec(ensure_register_path="already", fs_mkdir=True, fetch_to=(True, {"job_id": 5}),
            engine_job=lambda: next(jobs))
    t = mount_task(img, url="http://127.0.0.1:9/library/x.ffpfsc")
    queue(S, b)._run_mount(t)
    ok("relay: the pull lane - a download the console refused as not an image is a refusal with why "
       "send_image_bad_magic, never \"stalled\"",
       t.get("state") == "error" and t.get("why") == "send_image_bad_magic"
       and t.get("fail_reason") == "image_bad_magic" and "not a ffpfsc image" in (t.get("msg") or ""), t)
    # ...and any other download error - a 3.99.5 console's, with no why - is said as before: stalled, in
    # the console's own words, no key.
    jobs2 = iter([{"job_id": 6, "state": "error", "msg": "The drive is full on the console."}])
    b = Rec(ensure_register_path="already", fs_mkdir=True, fetch_to=(True, {"job_id": 6}),
            engine_job=lambda: next(jobs2))
    t = mount_task(img, url="http://127.0.0.1:9/library/x.ffpfsc")
    queue(S, b)._run_mount(t)
    ok("relay: the pull lane - a console's download error without a why is said as before (transfer_stalled, "
       "its own words, no key)",
       t.get("state") == "error" and t.get("fail_reason") == "transfer_stalled" and "why" not in t
       and t.get("msg") == "The drive is full on the console.", t)
    # a family's load refused by the console's own file check
    h = S.Handler.__new__(S.Handler)
    asked = []
    answers = {"x.bin": (409, {"ok": False, "error": "unknown-raw-payload", "why": "phb_not_runnable",
                               "message": "This raw payload is not one this app recognises, so it was not started."}),
               "p.elf": (409, {"ok": False, "error": "elf_not_payload", "why": "send_elf_not_payload"}),
               "w.elf": (409, {"ok": False, "error": "elf_wrong_arch"})}

    def cj(ip, path, post=False, timeout=8.0):
        asked.append(path)
        return answers[path.split("name=", 1)[1]]
    fam = [{"repo": "a/one"}, {"repo": "b/two"}]
    fb = types.SimpleNamespace(ip="10.255.0.5", name="PS4")
    with Env().attr(S.payload_engine, "console_json", cj):
        r1 = h._pl_console_load(fb, {"file": "x.bin"}, fam)
        r2 = h._pl_console_load(fb, {"file": "p.elf"}, fam)
        r3 = h._pl_console_load(fb, {"file": "w.elf"}, fam)
    a1 = h._pl_load_refused(fb, {"id": "x"}, fam, r1[1]) if r1[1] else {}
    a3 = h._pl_load_refused(fb, {"id": "w"}, fam, r3[1]) if r3[1] else {}
    d2 = []
    h._pl_d2_answer = lambda it, fam_, why, other="": d2.append(why) or {"error_code": why}
    a4 = h._pl_load_refused(fb, {"id": "k"}, fam, {"why": "slot-other-project", "other": "b/two"})
    ok("relay: a family's load the console refused (unknown-raw-payload / elf_not_payload / elf_wrong_arch) is "
       "answered with its error_code and the page's key",
       r1[0] is False and a1.get("error_code") == "unknown-raw-payload" and a1.get("why") == "phb_not_runnable"
       and "not started" in (a1.get("message") or "")
       and (r2[1] or {}).get("key") == "send_elf_not_payload"
       and a3.get("why") == "send_elf_wrong_arch" and a3.get("message") == "This program is not built for a PlayStation."
       and d2 == ["slot-other-project"] and a4 == {"error_code": "slot-other-project"} and len(asked) == 3,
       (r1, r2, r3, a1, a3, d2))
    # the cheat rescan
    ans = S.cheat_rescan_answer({"ok": True, "filed": 2, "not_cheat": 3})
    zero = S.cheat_rescan_answer({"ok": True, "filed": 2, "not_cheat": 0})
    import inspect
    route = inspect.getsource(S.Handler._do_GET).split('if path == "/api/cheats/rescan":', 1)[-1][:600]
    ok("relay: the cheat rescan's not_cheat is relayed with why cheat_not_cheat and its count",
       ans.get("why") == "cheat_not_cheat" and ans.get("args") == {"n": 3} and ans.get("filed") == 2
       and ans.get("message") == "3 files are not cheat files, so they were left where they are."
       and "why" not in zero and S.cheat_rescan_answer({}) == {"ok": False}
       and "cheat_rescan_answer(b.cheat_rescan())" in route, (ans, zero))
    # the CORS pre-check, from a real server on 127.0.0.1: the mark is allowed to a page of this network
    # (a console-served page, this PC's own) and to nobody else - not a public site, not "null" (a
    # sandboxed frame), not a pre-check that names no origin.
    from http.server import ThreadingHTTPServer
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    allow = {}
    try:
        for origin in ("http://10.0.0.99", "http://127.0.0.1:%d" % srv.server_address[1], "null",
                       "https://evil.example", None):
            req = urllib.request.Request("http://127.0.0.1:%d/api/payloads/add" % srv.server_address[1],
                                         method="OPTIONS")
            if origin is not None:
                req.add_header("Origin", origin)
            req.add_header("Access-Control-Request-Headers", "content-type,x-pms-request")
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=20) as r:
                allow[origin or "-"] = (r.headers.get("Access-Control-Allow-Headers") or "").lower()
    finally:
        srv.shutdown()
        srv.server_close()
    mark = dict((k, "x-pms-request" in v) for k, v in allow.items())
    ok("relay: the PC's CORS pre-check allows X-PMS-Request (a console-served page's marked POST)",
       mark.get("http://10.0.0.99") is True and mark.get("http://127.0.0.1:%d" % srv.server_address[1]) is True
       and all("content-type" in v for v in allow.values()), allow)
    ok("relay: the PC's CORS pre-check never allows the mark to a public page, to Origin null or to no origin",
       mark.get("null") is False and mark.get("https://evil.example") is False and mark.get("-") is False, allow)
    # THE PC'S ENGLISH IS THE PAGE'S: every sentence key the PC answers with (SENTENCE_EN) and every
    # console refusal it words (CONSOLE_REFUSALS) says exactly what web/index.html's en says for that key.
    en = page_en()
    diff = [(k, v, en.get(k)) for k, v in S.SENTENCE_EN.items() if en.get(k) != v]
    diff += [(c, said, en.get(key)) for c, (key, said) in S.CONSOLE_REFUSALS.items() if en.get(key) != said]
    ok("relay: the PC's English for every key it answers with is the page's en sentence, character for "
       "character (SENTENCE_EN, CONSOLE_REFUSALS)",
       len(en) > 500 and len(S.SENTENCE_EN) > 15 and not diff, diff[:4])
    ok("relay: a refused image says what to do next, in the page's words and here",
       en.get("send_image_bad_magic") == IMAGE_SAID % "{fmt}" == S.SENTENCE_EN["send_image_bad_magic"]
       == S._FS_REFUSED_BEFORE["image_bad_magic"], (en.get("send_image_bad_magic"), S.SENTENCE_EN["send_image_bad_magic"]))
    # "then restarts it" after "Waits until the console is idle" reads as the console restarting; and nothing
    # starts our shop by itself, so "starts with it next time" promised what does not happen.
    want = {"phb_act_restarts": "restarts the payload", "phb_act_runs_once": "runs the installer once",
            "phb_upd_ours_next": "The new build is on the console and runs the next time the shop starts"}
    ok("relay: an update that waits names what restarts or runs, and our own new build says when it runs - in the "
       "page's words and here",
       all(en.get(k) == v == S.SENTENCE_EN.get(k) for k, v in want.items())
       and S.pl_say("phb_upd_waits_game", action="phb_act_restarts")["msg"]
       == "Waits for the game to close, then restarts the payload",
       dict((k, (en.get(k), S.SENTENCE_EN.get(k))) for k in want))
    ok("relay: the page's en reader finds a sentence it knows (control)",
       en.get("phb_add_done") == "{name} is now in {folder}" and en.get("snd_failed") == "Did not arrive: {why}",
       (en.get("phb_add_done"), en.get("snd_failed")))


def page_en():
    """web/index.html's I18N.en as {key: sentence} - the object after `var I18N={` / `en:{`, its strings
    read as JSON strings (the page's own escapes)."""
    src = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    at = src.index("en:{", src.index("var I18N={")) + 3
    depth, i, q = 0, at, None
    while i < len(src):
        c = src[i]
        if q:
            if c == "\\":
                i += 2
                continue
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        i += 1
    block, out = src[at:i + 1], {}
    import re as _re
    for m in _re.finditer(r'(?<![\w$])([A-Za-z0-9_]+):"((?:[^"\\]|\\.)*)"', block):
        if m.group(1) not in out:
            out[m.group(1)] = json.loads('"' + m.group(2) + '"')
    return out


# ------------------------------------------------------------------------------------------------ #
# perturbations                                                                                    #
# ------------------------------------------------------------------------------------------------ #
PERTURBATIONS = [
    (".iso put back in MOUNT_EXTS",
     [('MOUNT_EXTS = (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat")\n',
       'MOUNT_EXTS = (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat", ".iso")\n')],
     ["mount: MOUNT_EXTS is exactly the four mount formats", "mount: an .iso / .img / .fpkg / .ffpfsx is no backup",
      "mount: the library lists the .ffpfsc as a backup and no .iso",
      "mount: the library's fingerprint ignores an added .iso"]),
    ("the mount lane's image check removed",
     [("        if have_local and not is_dir:\n            chk = mount_image_check(local)\n",
       "        if False:\n            chk = mount_image_check(local)\n")],
     ["image: for every mount format a 4 KiB file and a 1 MiB all-zero file are refused"]),
    ("an unproven format refused (MAGIC_PROVEN ignored: every format taken as proven)",
     [('    proven = frozenset(getattr(filetypes, "MAGIC_PROVEN", None) or ())\n',
       "    proven = frozenset(MOUNT_EXTS)\n")],
     ["image: a magic mismatch for a format NOT in MAGIC_PROVEN is only warned"]),
    ("a proven format only warned (MAGIC_PROVEN never read)",
     [('    proven = frozenset(getattr(filetypes, "MAGIC_PROVEN", None) or ())\n',
       "    proven = frozenset()\n")],
     ["image: a magic mismatch for a format in MAGIC_PROVEN is refused",
      "image: a .ffpfsc whose head is no PFS superblock is refused"]),
    ("a dead link left to the copy's own hour (socket.create_connection as Python has it, or no ioctl)",
     [("        s.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)\n", "        pass\n")],
     ["dead link: HTTP's and FTP's connections are asked after"]),
    ("a game folder checked as an image",
     [("    if ext not in MOUNT_EXTS or not local or os.path.isdir(local):\n",
       "    if os.path.isdir(local):\n        nm, ext = 'x.ffpfsc', '.ffpfsc'\n"
       "        return {'verdict': 'refuse', 'format': 'ffpfsc', 'why': 'send_image_bad_magic', 'message': 'x'}\n"
       "    if ext not in MOUNT_EXTS or not local:\n"),
      ("        if have_local and not is_dir:\n            chk = mount_image_check(local)\n",
       "        if have_local:\n            chk = mount_image_check(local)\n")],
     ["image: a game folder is never checked"]),
    ("the console's installable:false dropped (every USB row gets the install lane)",
     [('            if g.get("installable") is False:\n', "            if False:\n")],
     ["usb: a row the console marks installable:false keeps its why"]),
    ("image_bad_magic missing from the console refusals the PC words",
     [('    if err in _FS_REFUSED_BEFORE:\n        fmt = str(doc.get("format") or "").strip().lstrip(".")\n',
       '    if err in _FS_REFUSED_BEFORE and err != "image_bad_magic":\n'
       '        fmt = str(doc.get("format") or "").strip().lstrip(".")\n'),
      ('    if err not in CONSOLE_REFUSALS:\n        return "", ""\n',
       '    if err not in CONSOLE_REFUSALS or err == "image_bad_magic":\n        return "", ""\n')],
     ["relay: /api/fs/write's image_bad_magic is worded with its format"]),
    ("the push lane's refusal relayed without its key",
     [("                      detail=e.refusal.error, msg=e.refusal.detail, why=_rk)\n",
       "                      detail=e.refusal.error, msg=e.refusal.detail)\n")],
     ["relay: the push lane relays the console's image refusal"]),
    ("the console's own image refusal on a download read as a stall",
     [('                        if str(j.get("why") or "") == "image_bad_magic":\n', "                        if False:\n")],
     ["relay: the pull lane - a download the console refused as not an image"]),
    ("a family's load refusal of the file read as \"did not start\"",
     [("        if err in CONSOLE_REFUSALS:\n", "        if False:\n")],
     ["relay: a family's load the console refused"]),
    ("the cheat rescan relayed without not_cheat's sentence",
     [("    if n > 0:\n        out.setdefault(\"why\", \"cheat_not_cheat\")\n",
       "    if False:\n        out.setdefault(\"why\", \"cheat_not_cheat\")\n")],
     ["relay: the cheat rescan's not_cheat is relayed"]),
    ("the CORS pre-check does not allow the mark",
     [('        allow = ("Content-Type, X-PMS-Request" if self._page_origin_trusted(self._hdr("Origin"))\n'
       '                 else "Content-Type")\n',
       '        allow = "Content-Type"\n')],
     ["relay: the PC's CORS pre-check allows X-PMS-Request"]),
    ("the CORS pre-check allows the mark to every origin",
     [('        allow = ("Content-Type, X-PMS-Request" if self._page_origin_trusted(self._hdr("Origin"))\n'
       '                 else "Content-Type")\n',
       '        allow = "Content-Type, X-PMS-Request"\n')],
     ["relay: the PC's CORS pre-check never allows the mark"]),
    ("the image check reads the whole file",
     [("            head = f.read(IMAGE_CHECK_HEAD)\n", "            head = f.read()[:IMAGE_CHECK_HEAD]\n")],
     ["image: the check reads the file once"]),
    ("the image check reads 4 KiB",
     [("            head = f.read(IMAGE_CHECK_HEAD)\n", "            head = f.read(4096)\n")],
     ["image: a real-shaped UFS2 .ffpkg", "image: the check reads the file once"]),
    ("a file that could not be read refused (not sent unchecked)",
     [('        print("[mount] %s could not be read for its image check (%s) - sent unchecked" % (nm, e))\n'
       '        return out\n',
       '        return dict(out, verdict="refuse", why="send_image_bad_magic", message="x")\n')],
     ["image: a file that is there but cannot be read goes on unchecked"]),
    ("a file gone before its check said as sent unchecked",
     [('        if not os.path.exists(local):\n'
       '            print("[mount] %s is not there any more - nothing was sent" % nm)\n'
       '            return dict(out, verdict="missing")\n', "")],
     ["image: a file gone before its check"]),
    ("a retried row keeps what an earlier run said",
     [('            for _stale in ("why", "format", "warns", "register_path", "moved"):\n                t.pop(_stale, None)\n',
       "            pass\n")],
     ["image: a retried row keeps nothing an earlier run said"]),
    ("\"backup\" from a peer trusted on its own (a 3.99.5 PC's .iso is a Mount)",
     [('    if k == "backup" and _backup_by_its_own_name(item):\n', '    if k == "backup":\n')],
     ["peer: a 3.99.5 PC's .iso / .img / .fpkg leave the list", "peer: \"backup\" on its own is no proof"]),
    ("a 3.99.5 peer's disc image kept in the list",
     [('        pitems = [i for i in pitems if "wrapper" in i or is_backup_item(i, pg)\n'
       '                  or not _peer_gone_format(i, pg)]\n', "")],
     ["peer: a 3.99.5 PC's .iso / .img / .fpkg leave the list"]),
    ("an .fpkg package left off the cards",
     [("                    if low.endswith(\".fpkg\") and self._fpkg_is_package(ap, seen):\n",
       "                    if False:\n")],
     ["fpkg: an .fpkg whose header reads as a package is a package card"]),
    ("every .fpkg taken for a package (its header not read)",
     [('        return bool((self.pkg_facts(abspath, seen=seen) or {}).get("hdr"))\n', "        return True\n")],
     ["fpkg: an .fpkg that is no package is no card"]),
    ("the install lane takes an .fpkg for no package",
     [("        if p and str(p).lower().endswith(PKG_FILE_EXTS) and os.path.isfile(p):\n",
       "        if p and str(p).lower().endswith(\".pkg\") and os.path.isfile(p):\n")],
     ["fpkg: an .fpkg whose header reads as a package is a package card"]),
    ("the fingerprint ignores an .fpkg",
     [('                if not (low.endswith(".pkg") or low.endswith(MOUNT_EXTS) or low.endswith(".fpkg")):\n',
       '                if not (low.endswith(".pkg") or low.endswith(MOUNT_EXTS)):\n')],
     ["fpkg: the library's fingerprint follows an added .fpkg"]),
    ("an installable:false row keeps its own install key",
     [('                g.pop("install_key", None)\n', "                pass\n")],
     ["usb: a row the console marks installable:false keeps its why"]),
    ("an installable:false row keeps a console-sent install lane",
     [('                if g["lane"] == "install":\n', "                if False:\n")],
     ["usb: a row the console marks installable:false keeps its why"]),
    ("only the base of an installable:false row scrubbed",
     [('                for _part in ("base", "updates", "dlc"):\n', '                for _part in ("base",):\n')],
     ["usb: a row the console marks installable:false keeps its why"]),
    ("a blocked USB row folded with an installable one (the first console's row kept)",
     [('                    if cg.get("installable") is False:\n                        continue\n'
       '                    if ex.get("installable") is False:\n',
       "                    if False:\n                        continue\n                    if False:\n")],
     ["usb: two consoles with one PS5 package on their sticks"]),
    ("every console download error read as an image refusal",
     [('                        if str(j.get("why") or "") == "image_bad_magic":\n', "                        if True:\n")],
     ["relay: the pull lane - a console's download error without a why"]),
    ("the PC's English for a key differs from the page's",
     [('    "phb_not_runnable": "Not recognised - this app does not run unknown raw payloads",\n',
       '    "phb_not_runnable": "This raw payload cannot be run.",\n')],
     ["relay: the PC's English for every key it answers with is the page's en sentence"]),
    ("a package .fpkg in the main folder not listed as misplaced",
     [("            out.append(n)                   # an .fpkg that is a package is one (CONTRACT B2)\n",
       "            pass\n")],
     ["fpkg: a package .fpkg in the main folder itself is a misplaced line and no card"]),
    ("the install lane's integrity check takes a .pkg only",
     [("and local and local.lower().endswith(PKG_FILE_EXTS) and os.path.isfile(local):\n",
       "and local and local.lower().endswith(\".pkg\") and os.path.isfile(local):\n")],
     ["fpkg: an install of an .fpkg package is verified like a .pkg"]),
    ("the drive-room answer takes a .pkg only for a package",
     [("        pkg_only = bool(local) and local.lower().endswith(PKG_FILE_EXTS)\n",
       "        pkg_only = bool(local) and local.lower().endswith(\".pkg\")\n")],
     ["fpkg: the drive-room answer takes an .fpkg key for a package"]),
    ("the install route's PS5 header read takes a .pkg only",
     [("            if _hp and str(_hp).lower().endswith(PKG_FILE_EXTS) and hasattr(srv.library, \"pkg_facts\"):\n",
       "            if _hp and str(_hp).lower().endswith(\".pkg\") and hasattr(srv.library, \"pkg_facts\"):\n")],
     ["fpkg: a PS5 (FIH) .fpkg with no title id sent to all consoles never targets a PS4"]),
    ("a blocked USB row merged into this PC's card (its first guard removed)",
     [('                    if cg.get("installable") is False:\n                        continue\n'
       '                    if ex.get("installable") is False:\n',
       '                    if ex.get("installable") is False:\n')],
     ["usb: this PC's card with no base never takes a blocked USB row's base"]),
    ("the image check reads only 8 bytes (the .ffpfsc PFS magic at 8 never seen)",
     [("            head = f.read(IMAGE_CHECK_HEAD)\n", "            head = f.read(8)\n")],
     ["image: the .ffpfsc heads measured on a real PS5 go on unwarned"]),
    ("an image on another PC not looked at before its download",
     [('        if not have_local and self._peer_look(t, t.get("remote_name") or "backup.ffpfsc"):\n',
       "        if False:\n")],
     ["far: a file on another PC that is no image is refused", "far: a 4 KiB image on another PC is refused"]),
    ("the other PC asked for the whole file",
     [('headers={"Range": "bytes=0-%d" % (IMAGE_CHECK_HEAD - 1)})\n', "headers={})\n")],
     ["far: a file on another PC that is no image is refused"]),
    ("an answer without ranges judged all the same",
     [('        if r.status != 206 or not m:\n            raise ValueError("no ranges: HTTP %s" % r.status)\n'
       '        size = int(m.group(2))\n',
       '        size = int(m.group(2)) if m else int(r.headers.get("Content-Length") or 0)\n'),
      ("    if int(m.group(1)) != want - 1 or len(head) != want:\n", "    if len(head) != want:\n")],
     ["far: an answer that is not that whole piece is never a refusal"]),
    ("a short piece judged",
     [("    if int(m.group(1)) != want - 1 or len(head) != want:\n", "    if False:\n")],
     ["far: an answer that is not that whole piece is never a refusal"]),
    ("an image the other PC could not give a piece of refused",
     [('        print("[mount] %s: its first bytes could not be read from the other PC (%r) - sent unchecked"\n'
       '              % (nm, ans))\n        return out\n',
       '        print("[mount] %s: its first bytes could not be read from the other PC (%r) - sent unchecked"\n'
       '              % (nm, ans))\n        return dict(out, verdict="refuse", why="send_image_bad_magic", message="x")\n')],
     ["far: an answer that is not that whole piece is never a refusal", "far: a PC that is late or not there"]),
    ("no limit on how long the other PC may take",
     [("    with urllib.request.urlopen(req, timeout=PEER_HEAD_TIMEOUT_S) as r:\n",
       "    with urllib.request.urlopen(req) as r:\n"),
      ("    while th.is_alive() and time.monotonic() < end:\n", "    while th.is_alive():\n")],
     ["far: a PC that is late or not there", "far: a PC that sends its piece a little at a time"]),
    ("a limit for every byte instead of one for the whole look",
     [("    while th.is_alive() and time.monotonic() < end:\n", "    while th.is_alive():\n"),
      ("        while len(head) < want and time.monotonic() < end:\n", "        while len(head) < want:\n")],
     ["far: a PC that sends its piece a little at a time"]),
    ("more read from a PC nobody waits for any more",
     [("        while len(head) < want and time.monotonic() < end:\n", "        while len(head) < want:\n")],
     ["far: ...and no more is read from it after that"]),
    ("an X pressed during the look waited out",
     [("        if stop is not None and stop():\n            return out\n", "")],
     ["far: an X pressed while the other PC is waited for"]),
    ("an X pressed during the look not looked at after it",
     [('        if t.get("cancel"):\n            self._set(t, state="canceled", pct=0, msg="Canceled before it started")\n'
       '            return True\n', "")],
     ["far: an X pressed while the other PC is waited for"]),
    # (4.0.4: the copy now looks at the X before its first ask too, so an X pressed while the PC that has it is asked
    # is caught twice - only with both looks taken out does that row go on to copy)
    ("an X pressed while the PC that has it is asked, and the copy's own first look, both taken out",
     [('        if t.get("cancel"):\n            self._set(t, state="canceled", pct=0, msg="Canceled before it started")\n'
       '            return True\n', ""),
      ('            if t["cancel"]:\n                self._set(t, state="canceled", msg="Canceled \u2014 partial file kept for resume")\n'
       '                return\n            at = have\n', "            at = have\n")],
     ["far: an X pressed while the PC that has it is asked"]),
    ("a game folder on another PC asked for its first bytes",
     [("    if ext not in MOUNT_EXTS or not url:\n", "    if not url:\n")],
     ["far: a game folder on another PC is never asked for its first bytes"]),
    ("a copy through this PC started without the look",
     [('        if self._peer_look(t, t.get("file"), looked):\n', "        if False:\n")],
     ["far: a backup copied through this PC first is refused before the copy starts"]),
    ("a copy's Retry keeps an earlier refusal's words",
     [('                for _old in ("why", "format", "warns"):    # an earlier run\'s, as _run_mount\'s own start\n'
       '                    t.pop(_old, None)\n', "                pass\n")],
     ["far: a copy that fails on a Retry keeps nothing an earlier refusal said"]),
    ("the console told the key as the file's name",
     [('                    "remote_name": peer_image_name(peer_item),\n',
       '                    "remote_name": os.path.basename(unquote(peer_item.get("install_key") or "")),\n')],
     ["far: the console is told the file's own name", "far: a wrong image whose key ends in a number is looked at and refused"]),
    ("a path another PC says taken as the name",
     [('    own = plain_peer_name((item or {}).get("file"))\n', '    own = str((item or {}).get("file") or "")\n')],
     ["far: the console is told the file's own name"]),
    ("a drive or a stream another PC says taken as a name",
     [('    own = plain_peer_name((item or {}).get("file"))\n',
       '    own = re.split(r"[\\\\/]", str((item or {}).get("file") or ""))[-1]\n'),
      ('    key = plain_peer_name(unquote(str((item or {}).get("install_key") or "")))\n',
       '    key = os.path.basename(unquote(str((item or {}).get("install_key") or "")))\n')],
     ["far: a copy made here when that PC cannot send it is a plain name"]),
    ("the copy through this PC called by its key",
     [('                t["file"] = (t.get("remote_name") or os.path.basename(unquote(str(t.get("owner_key") or "")))\n',
       '                t["file"] = (os.path.basename(unquote(str(t.get("owner_key") or "")))\n')],
     ["far: a PC that cannot send it itself is asked for its first bytes once"]),
    ("the other PC asked for its first bytes a second time in one run",
     [("                return self._run_peer_delegate(t, looked=True)\n",
       "                return self._run_peer_delegate(t)\n")],
     ["far: a PC that cannot send it itself is asked for its first bytes once"]),
    ("another file of that name sent in its place",
     [('        if here is not None and here != t["total"]:\n', "        if False:\n")],
     ["far: another file of that name in this library is never sent in its place"]),
    ("a refused image not told what to do next",
     [('                       "try it. It may be incomplete or have the wrong ending - copy or make it "\n'
       '                       "again.",\n', '                       "try it.",\n')],
     ["relay: a refused image says what to do next",
      "relay: the PC's English for every key it answers with is the page's en sentence"]),
    ("\"restarts it\" again (the console's restart, as it reads)",
     [('    "phb_act_restarts": "restarts the payload",\n    "phb_act_runs_once": "runs the installer once",\n',
       '    "phb_act_restarts": "restarts it",\n    "phb_act_runs_once": "runs it once",\n')],
     ["relay: an update that waits names what restarts or runs"]),
    ("our own new build said to start by itself",
     [('"The new build is on the console and runs the next time the shop starts"',
       '"The new build is on the console and starts with it next time"')],
     ["relay: an update that waits names what restarts or runs"]),
    ("an app folder with files of its release gone is copied as it is",
     [("                for tail in rel_files.gone(local):\n", "                for tail in []:\n")],
     ["archive: files of the release gone from the folder come out of the archive, the user's own files go with them"]),
    ("a file the user changed is replaced by the release's",
     [("if of is None or size not in (None, of[1]):", "if of is None:")],
     ["archive: ...nor can a file of the release its user changed"]),
    ("a game folder's locked file is said to be got on the console",
     [("                           if app else\n", "                           if True else\n")],
     ["archive: a game folder is no project's release: the row names the file and says Retry, not to get it elsewhere"]),
    ("an app folder's files are copied in whatever order they lie",
     [("                files.sort(key=lambda x: x[0])", "                pass")],
     ["archive: ...what makes it an app goes last: every other file, then eboot.bin, then sce_sys/param.json"]),
    ("a file this PC cannot read is the link's fault again",
     [("                    of = rel_files.files.get(tail.lower()) if (rel_files is not None and tail) else None\n", "                    raise\n")],
     ["archive: a file Windows keeps locked comes out of the archive too",
      "archive: ...one of the user's own cannot: the row names it, and nothing makes half an app one"]),
]


def perturb():
    src = io.open(os.path.join(COMPANION, "server.py"), encoding="utf-8").read()
    bad = []
    dry = "--texts" in sys.argv
    for label, reps, reds in PERTURBATIONS:
        t = src
        miss = False
        for old, new in reps:
            n = t.count(old)
            if n != 1:
                bad.append("%s: its replacement matched %d times" % (label, n))
                miss = True
                break
            t = t.replace(old, new)
        if miss:
            print("%-90s UNMATCHED" % label[:90])
            continue
        if dry:
            continue
        d = tempfile.mkdtemp(prefix="pms-mountlane-p-")
        p = os.path.join(d, "server_under_test.py")
        io.open(p, "w", encoding="utf-8").write(t)
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--server", p, "--json"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        out = r.stdout.decode("utf-8", "replace")
        line = [x for x in out.splitlines() if x.startswith("RESULTS ")]
        res = json.JSONDecoder().raw_decode(line[-1][8:])[0] if line else {}   # (a thread's print can follow it on the line)
        hit = dict((nm, [k for k in res if k.startswith(nm)]) for nm in reds)
        still = [nm for nm in reds if not hit[nm] or any(res.get(k) is not False for k in hit[nm])]
        print("%-90s %s" % (label[:90], "red" if not still else "STILL GREEN: %s" % still))
        if still:
            bad.append(label)
        shutil.rmtree(d, ignore_errors=True)
    recorded = [x[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for x in io.open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
                if x.startswith("# PERTURBED: ")]
    if recorded != [p_[0] for p_ in PERTURBATIONS]:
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
    S = _load("server", SERVER_PATH)
    S._real_print = lambda *a, **k: SAID.append(" ".join(str(x) for x in a))
    S.ICON_DIR = j(WORK, "icons")
    S.HASH_CACHE_PATH = j(WORK, "hashes.json")
    S.ALIASES = S.AliasStore(j(WORK, "aliases.json"))
    S.KEY_PLACES = S.KeyPlaces(j(WORK, "keys-3995.json"))
    S.SERVED = S.ServedLog(j(WORK, "served.json"))
    for fn in (t_mount, t_peer, t_fpkg, t_mount_archive, t_image, t_far, t_far_slow, t_far_name, t_usb, t_relay, t_dead_link):
        try:
            fn(S)
        except Exception:                                             # noqa: BLE001
            import traceback
            ok("(no group crashes: %s)" % fn.__name__, False, traceback.format_exc()[-1500:])
    failed = [n for n, good, _d in RESULTS if not good]
    names = [n for n, _g, _d in RESULTS]
    if len(set(names)) != len(names):
        failed.append("(check names are unique)")
        print("FAIL check names are not unique")
    if "--json" in sys.argv:
        print("RESULTS " + json.dumps(dict((n, good) for n, good, _d in RESULTS)))
    shutil.rmtree(WORK, ignore_errors=True)
    if failed:
        print("test_mount_lane: %d of %d checks FAILED" % (len(failed), len(RESULTS)))
        return 1
    print("test_mount_lane: OK (%d checks)" % len(RESULTS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
