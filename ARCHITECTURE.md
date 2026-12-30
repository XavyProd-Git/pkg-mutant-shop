# Architecture

How PKG MUTANT SHOP is put together, as it is today. If something here disagrees with the code, the
code is right and this file is a bug.

---

## Three artifacts, one page

| Artifact | Runs on | Built by |
|---|---|---|
| `PKG-MUTANT-SHOP.exe` | Windows (the companion) | `build_exe.cmd` → `companion/PKG-MUTANT-SHOP.spec` |
| `PKG-MUTANT-SHOP.elf` | PS5, loaded by Payload Manager | `ps5-app/onconsole/build-wsl.sh` |
| `PKG-MUTANT-SHOP-PS4.elf` | PS4, loaded by GoldHEN | `ps4-app/build-all-wsl.sh` |

One binary cannot run on both consoles — that was measured, not assumed — so there are two payloads.
Everything above them is shared. The exe also carries the PS4 payload and the PS4's home-screen
package, so a PC can bring that console's shop back after a reboot and put its icon on the home
screen; it does not carry the PS5's.

**`web/index.html` is one ES5 page with its script inline, embedded in all three artifacts.** There
is no build step for the UI, no framework and no module loader: the page has to run in two old console
WebKits as well as a desktop browser, and the simplest way to guarantee that is a page that needs
nothing it does not carry. Beside it ship `config.js`, one file per language (`web/lang/<code>.js` -
English is inside the page, and another language's file loads only when it is the one chosen) and
the data the page reads from `web/assets/`: the payload catalogue (`tools/gen_payload_catalog.py`),
the release notes (`tools/gen_release_notes.py`, written again by both console builds) and the QR
code to the project.

Mutant Hub (`#hub`) and the release notes (`#notes`) are panels of that same page, not separate
apps. The Hub opens only when it is asked for, and its layout is kept on each device.

```
   any browser  (PC · phone · the console's own browser, via its home-screen icon)
                     │  http://<pc>:8710        http://<console>:8710
      ┌──────────────┴───────────────────────────────────────────────────┐
      │  web/index.html — served by whoever you opened. On a console it  │
      │  tries every PC the console knows, newest first, and points its  │
      │  API at the first one that answers                               │
      └──────────────┬───────────────────────────────┬───────────────────┘
                     │ /api/*                        │ /api/*
   ┌─────────────────▼───────────────┐   ┌───────────▼──────────────────────────────┐
   │ the companion   (Python)        │   │ the console payloads   (C)               │
   │ companion/server.py             │   │ ps5-app/onconsole/server.c               │
   │ companion/payloads.py           │   │ ps4-app/onconsole/server_ps4.c           │
   │ companion/netlane.py and others │   │                                          │
   │                                 │◄──┤                                          │
   │ • scans the games folders       │   │ • serves the UI from its own disk        │
   │ • serves packages (HTTP Range)  │   │ • spawns the installer, per install      │
   │ • one install queue per console │   │ • cheat / patch engine (both)            │
   │ • shows the whole house's queue │   │ • home-screen icon, backups, payloads    │
   │ • confirms installs from bgft.db│   │ • says its firmware; PS5 runs what fits  │
   │ • finds other PCs and consoles  │   │ • answers with no PC present             │
   │ • checks each console's way back│   │                                          │
   └─────────────────────────────────┘   └──────────────────────────────────────────┘
```

**The console serves the page; a PC serves the data.** Open the app on a console and the page comes
from that console, then re-points its API at a companion if one is on the network. This is why a
UI-facing fix usually belongs in `companion/server.py` — if it only lands in the console's C server,
the console never shows it.

Both console servers also answer on their own, with every PC switched off. That is not a degraded
mode: each ELF embeds the UI, its payload set and the catalogue, and the PS5's the cheat library too.

| Companion module | What it holds |
|---|---|
| `companion/server.py` | the HTTP server, the queue, the fleet, the connection check, the PSN blocker |
| `companion/payloads.py` | Payloads & Homebrews: the catalogue, the send lanes, what each console runs |
| `companion/netlane.py` | every HTTPS call to GitHub and the other hosts the projects publish on |
| `companion/pcfolders.py` | the `Mutant Shop` folder on each drive, and the guard that keeps tests out of it |
| `companion/filetypes.py` | what a file is, by its bytes before its name |
| `companion/pkg_meta.py` | the PS4 and PS5 package reader |
| `companion/updates.py` | the `Updates` folder: a release that comes from a person instead of a project's page |
| `companion/sources.py` | the places a package can come from, ranked by which answers, with a fallback when one dies |
| `companion/deploy.py`, `companion/doctor.py` | run by hand: putting a build on a console, and checking the wiring before a first install |

---

## Installing

The console downloads each package **itself**, through Sony's own installer (BGFT), over HTTP Range.
The PC serves bytes and keeps the queue; it never pushes a game over FTP.

1. **Install** is pressed on any device. The companion's queue claims the job — one running install
   per console, claimed with a token rather than a flag so two devices cannot both win.
2. The companion asks the console to start it, handing over a URL on its own `/library/<key>`.
3. **PS5:** the ELF writes the request, writes its embedded `pms-installer.elf` into Payload
   Manager's directory, and asks Payload Manager to **spawn** it.
4. **PS5:** `pms-installer.elf` — a *fresh process*, not injected code — calls
   `sceAppInstUtilInstallByPackage` and exits. The same call answers `0x80B2116F` from an injected
   payload; that is the entire reason for a separate process.

   **PS4:** there is no spawn and no Payload Manager. The payload calls that console's own
   background-download service from inside itself, which is why steps 3 and 4 collapse into one
   there and why nothing on a PS4 needs a second process.
5. **Done** means, on the PS5, a `bgft.db` status of 1036 (base) or 1026 (update/DLC) *and* a
   full-size `app.pkg` on disk. The PS4 has no `bgft.db`, so there the title's own data on disk is
   the proof. A row in `app.db` alone is never treated as proof on either — it survives a database
   reset.

Where a package lands is the console's own *Installation Location* setting. The app does not guess
it and refuses an install only when the package fits on no drive at all.

PS5 **backups** take a different lane: the console copies the file to the drive you pick, staged as
`.part` because ShadowMountPlus mounts the instant a file appears, and then mounts it. A copy whose
link drops goes on from that `.part` rather than starting over.

The queue draws **one row per item**: a download and the copy it hands over, to one console or to
both, are one row with one bar in as many parts as it has steps.

---

## The fleet

Companions find each other on the LAN and advertise what they hold. A device that does not have a
file is not a spectator: the console can start a payload it already carries, and anything else is
forwarded to the companion that has the bytes — which runs its own lane rather than having bytes
shipped to it.

**One queue for the house.** Every PC's `/api/queue` also carries the other PCs' own rows (their
`/api/queue?own=1`), from a cache no request waits for, and the X, Retry and Start queue of such a
row are done by the PC it belongs to. A PC does not hand a PS4 its payload while another PC of the
house is at work with that console.

**One entry per PC.** Each PC announces itself to every console it knows every 8 seconds, by its
device id (`/api/register-pc`), so a console keeps one entry per machine: a laptop that moves from
its cable to Wi-Fi is the same PC at a new address, and the other PCs find it again through the
consoles' own lists (`/api/pcs`).

**Every address is a road.** A PC on a cable and on Wi-Fi gives each console the address of its best
road to it — a cable before Wi-Fi, never a VPN's — and keeps it until a better one has held for 20
seconds, or changes at once when the one it gave is gone (`companion_ip_for`). Every address in a reply
is this PC's address on the network the asker reached (`Handler._here_ip`).

Consoles are **tracked, not configured**. Each is followed by a durable id, so one that changes
address is still the same console, and no address is hardcoded anywhere. Two PS5s — on different
firmware, say — are two entries, told apart by the console id each one gives. The PCs of a
house tell each other the consoles they know (`/api/federation`'s `consoles`), and a PC adds one only
when that console answers as itself. The PC that met the consoles of a kind later takes the names,
fleet ids and order of the PC that met them first, so every console has one name and one fleet id on
every PC; a name typed for a console stays.

Liveness is **one record per console**, fed by every answer. One look that a Wi-Fi stall made miss is
not "offline", and a console that answered a moment ago stays on screen through it.

A press goes **to the console it names**, and to no other. A PC asked about a console it does not
have answers that it has none, rather than answering for the first one it has.

---

## Payloads & Homebrews

The catalogue is generated from a payloads folder by `tools/gen_payload_catalog.py` into
`web/assets/payloads-catalog.json`, which both ELFs embed and the exe carries, so the panel works on a
console with every PC switched off. What a file cannot say about itself — which port proves it is
running, whether it may start at boot, which project publishes it — is written down once, with a
reason, in `assets/payloads/curated.json`.

A payload reaches a PS5 through Payload Manager, the way our own installer does, and a PS4 through
GoldHEN's loader, the way our own shop does; a homebrew package goes down the same install lane as a
game. An Update downloads a release once and carries it to the console it was pressed for, and to
another that holds an older copy only when that is asked for. What a console cannot take yet — it was
off, the app was closed — is written down and delivered later.

**What the PS5 build carries is pinned.** Every third-party payload the PS5 build embeds is one
release, pinned by its sha256 in `tools/sync_payload_bins.py`, and each names the firmware band it is
for, 13.60 and below or 14.00 to 14.42: a console writes and starts only the builds of its own band.
The PS4's two are copied from the payloads folder as they are. Each build's `payload_versions.h` tells
the console which release its own copy is, so a newer copy the user took is kept and an older one is
replaced.

**The firmware rule** is one rule written three times — `payloads.fw_*` on the PC, `phbFw*` on the
page, `shared/pms_fw.h` on both consoles: a console's firmware is its own word, a range comes from the
catalogue, and an absent range is "not known", never "fits". The panel hides what a console's firmware
is known not to run; Updates offers a release made for that firmware, and once the console has it the
tile is back.

A console can also read a project's releases and download one itself, asking a PC first when one
answers. The PS4's copy of that lane, `ps4-app/onconsole/github_lane.h`, is generated from the PS5's
by `tools/ps4_sync_github_lane.py`, and both builds refuse a copy that has drifted.

---

## Reaching the internet, and being reached

**One road out.** Every call the PC makes to GitHub and the other hosts the projects publish on goes
through `companion/netlane.py`: Windows' certificate stores and the bundled Mozilla list in one
context, then Windows' own HTTP stack, then Windows' own `curl.exe` — each tried only when the one
before got no answer, and every failure named by what it was (a name lookup, a connection, a timeout,
a certificate, a wrong clock, a rate limit). Two things go out another way: the PSN blocker forwards
DNS to its own upstream resolver, and `companion/sources.py` asks a mirror named in the config
directly. Everything said to a console or another PC on the LAN stays plain HTTP.

**The way back.** An install only works if the console can come back to this PC for the file. The
connection check (Settings > Troubleshooting, **Check now**) reads Windows Firewall for the network
each console is told to reach — its profile, whether the firewall is on there, a rule for the port,
another firewall program — and a PS5 says whether its last tries reached each PC (`/api/pcs` and
`/api/network`, `reach`). Each verdict has its own fix, and `/api/health` carries it, so the header
says so before an install fails.

**The PSN blocker** is a DNS server on the PC that answers every name but PlayStation Network's, for
a console whose DNS points at it. It takes a new address of the PC beside the old ones, and the
connection check names a console whose DNS still points at an address the PC no longer has.

---

## Cheats and patches

The PS5 ELF carries its own engine: it walks CR3 to reach the running game's memory, writes only
where the bytes it expects are present, and can put the originals back. A cheat is a **code patch,
not a value poke** — nothing changes until the patched instruction runs.

**The PS4 applies them too**, and this paragraph used to say it could not. The obstacle was real and
is still real from OUTSIDE a game: `mdbg` and `ptrace` both answer `EPERM` and GoldHEN's syscall
gateway is caller-only, all measured. The way past it is not to work from outside - the payload lists
a small plugin for the titles your library covers, GoldHEN loads it into the game at launch, and the
writing happens from inside the process that owns the memory. Same engine, same expect-gating, same
revert. The payload and the plugin talk through two small files, not a socket, and every file
operation inside the game is a `sceKernel*` call: libc stdio called from inside a game is what had
been crashing games.

Two consequences worth knowing: the plugin is read by GoldHEN only at game START, so a title has to
be armed before it is launched; and the cheat library itself is not inside the PS4 payload - that
console takes it from a PC, which is why cheats there want a companion running.

---

## Ports

| Port | Who | Notes |
|---|---|---|
| 8710 | this app | the companion and both console payloads all use it |
| 9097 | the companion | a log listener: a diagnostic payload on a PS5 sends its lines here |
| 53 (UDP) | the PSN blocker, on the PC | only for a console whose DNS points at it. On a console, 53 is nanoDNS's when it is started |
| 8084 | Payload Manager (PS5) | the only external prerequisite on a PS5 |
| 9090 | GoldHEN's loader (PS4) | **never connect to it to probe** — opening and closing it stops it listening. Posting an ELF *is* the probe |
| 10101 | ShadowMountPlus | not 9021; 9021 is elfldr and is always up |
| 2121 / 1337 | FTP on the console | probe, do not assume |
| 9302 (UDP) | the PS5's own LAN discovery | asked for a PS5's name, id and firmware, with nothing of ours running there |

A search for consoles never tries 744, 9020, 9021 or 9090.

---

## How this stays honest

Every build gate is fatal: the page's scripts and every language file are parsed by Node before they
can ship, all twenty-five languages are checked for every key the app uses, user-facing strings are
checked against a house style, the cheat library and payload catalogue are checked against their
sources, every payload the PS5 build carries against its pin and the PS4's against the payloads
folder, the README and the release notes against the build, and the exe is checked for staleness.
`python tools/ready_check.py` runs the lot, and every `tools/test_*.py` and `tools/check_*.py` is run
by it, marked `# LIVE` on its first line, or named there with the reason it is not.

Tests here are **perturbed to red** — when a check is added, the code it guards is deliberately
broken to prove the test fails. A check that passes when the code is broken is not a check.
