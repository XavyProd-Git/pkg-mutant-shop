# PKG MUTANT SHOP - setup and runbook

This is the one current document for installing, running, updating and triaging the app. Every
sentence in it was read out of the code as it is today (`companion/server.py`,
`ps5-app/onconsole/server.c`, `ps5-app/onconsole/installer_probe.c`, `payload_bundle.h`). Where an
older document disagrees with this one, this one is right. For how the pieces fit together see
[ARCHITECTURE.md](ARCHITECTURE.md).

Three artifacts, nothing else:

| Artifact | Runs on | What it is |
|---|---|---|
| `PKG-MUTANT-SHOP.exe` | a Windows PC | the companion: scans your game folders, serves the packages over HTTP, runs the install queue, serves the UI |
| `PKG-MUTANT-SHOP.elf` | the PS5 (jailbroken, firmware up to 14.42) | the on-console server on `:8710`: the UI, the install engine, the cheat engine, the dashboard tile, and the helpers it carries inside itself |
| `PKG-MUTANT-SHOP-PS4.elf` | the PS4 (FW 13.52, GoldHEN) | the same server and the same UI on `:8710`, plus the home-screen application it installs itself |

Nothing has to be downloaded separately. Each ELF embeds the UI, its helper payloads and the homebrew
catalogue; the PS5's also carries ShadowMountPlus, the cheat/patch library, its own installer
(`pms-installer.elf`) and the dashboard tile package; its helpers come in a build for each firmware band
(section 2.3). The PS4 takes its cheats from a PC.

**The folders are made for you.** On startup the companion creates `C:\Mutant Shop` with `Games`,
`Game Mods`, `Homebrews` and `Payloads` in it, each with a `PS4` and a `PS5` folder. Nothing has to be
created by hand.

---

## 1. PC side

### 1.1 Files

Put `PKG-MUTANT-SHOP.exe` in a folder of its own. It reads and writes **beside itself**:

```
PKG-MUTANT-SHOP.exe
config.json          settings - created and rewritten by the app (auto-found console, Settings panel)
installed.json       what it has confirmed installed
folders-4.0.0.json   what was moved into C:\Mutant Shop, and what was left where it was
aliases.json         the old names of renamed packages, so an old download link still works
console-state\       what each console last said, and the presses that still wait for one (owed.json)
pms.log              the companion's log (rotated)
.cache\              extracted box art and card thumbnails
```

The exe does **not** read `companion/config.json` from the repo. That file is only used when
running from source (`python companion/server.py`). If you copy only the exe to a new PC, it starts
on defaults and writes a fresh `config.json` next to itself.

### 1.2 Your folder, and the other drives

```
C:\Mutant Shop\
    Games\PS4\        PS4 packages (.pkg) - base games, updates, DLC
    Games\PS5\        PS5 packages (.pkg), PS5 backups (.ffpfsc / .ffpkg / .ffpfs / .exfat), game folders
    Game Mods\PS4\    payloads made for one game (.elf, .bin), a folder per game
    Game Mods\PS5\    the same (.elf), e.g. Game Mods\PS5\GTA 6\
    Homebrews\PS4\    homebrew packages and app folders, each in a folder of its own
    Homebrews\PS5\
    Payloads\PS4\     payloads (.elf, .bin), each in a folder of its own
    Payloads\PS5\     payloads (.elf), the same
    Updates\          updates of your own: an .elf, a .pkg, a .zip release or an unpacked folder
```

Put a game in `Games\PS4` or `Games\PS5` and the library lists it within about ten seconds. A game file
put in `C:\Mutant Shop` itself is not listed; the library says so in one line.

Payloads, homebrews and game payloads are normally downloaded into their folders by the app. The Leonida
Menu comes with the Windows app, which puts it into `Game Mods\PS5\GTA 6` when you first send it, and its
documents, `language.json` (the file for your own translation) and the `LeonidaWebServer` folder into
`Leonida Menu` there; a newer copy of your own is used instead.

**The Leonida Web Server** is what the menu's web browser in the game's phone needs (the Web Broweser app,
since v0.6). It runs on a PC in the same network as the PS5, and you start it yourself:

1. Install Node.js 20 or newer (LTS) from https://nodejs.org.
2. Open `Game Mods\PS5\GTA 6\Leonida Menu\LeonidaWebServer` and double-click `Start-Windows.bat` (on a
   Mac `Start-macOS.command`, on Linux `sh start.sh`). Allow it in the firewall window for private
   networks. The first start downloads its browser engine, about 100 MB, into that folder.
3. When it says **Ready** it has written `webrender.cfg` beside it. Press **Run** on the Leonida Menu's tile
   (or Send again while it runs): the app copies that file to `/data/leonida/webrender.cfg` on the PS5.
4. Start the game, then in the menu turn on **Game Mods Menu > Web Broweser (phone app)** and open it in the
   phone. Keep the server window open while you play.

When the PC's address changes, start the server again and press Run once more: the app replaces the
console's file with the new one of the same server. Read `LeonidaWebServer\README.txt` for the rest.

**A file of your own** goes in one of two ways:

- **Payloads & Homebrews > Add files** (or drop the files on the panel) puts it into the right folder. It
  takes a payload (`.elf`, and for a PS4 a `.bin` the app knows), the package of a homebrew the panel lists,
  a `.zip` release, or a whole folder. An update of something the panel lists goes on to the console at once,
  like one from GitHub. A payload the app knows as one for a game goes into that game's folder, any other
  into `Payloads`.
- **By hand**, for the rest: the package of a homebrew the panel does not list, or a payload for a game
  that the app does not know. Give it a folder of its own, such as `Homebrews\PS4\My app\my-app.pkg` or
  `Game Mods\PS5\My game\menu.elf`. A file put directly into `Homebrews\PS4` or `Payloads\PS5` is not
  listed.

In `Game Mods` the app lists `.elf` payloads, and `.bin` ones for a PS4. Other files there - plugins, patch
files, archives - are left alone. A payload it does not know is listed in **Games** under the name of its
folder. With the game's id in the folder's or the file's name, as in `menu-PPSA12345.elf`, it is listed
under the game itself, and in the game's own panel in the library (for a game the app has nothing else
for, once Payloads & Homebrews has been opened for that console).

**The main folder is on C:.** Only a PC whose Windows is on another drive, and which has never had the
app's folders on C:, gets it on that drive. Downloads, and games copied from another PC, always go
to the main folder.

**Other drives.** Every fixed disk and USB drive with a `Mutant Shop` folder at its top is read as well:
games, payloads, homebrews and mods are listed, sent and installed from where they are, and nothing
is downloaded onto that drive. **Settings > Your games > Drives > Choose drives...** shows each drive,
makes the folder on one (**Make a folder here**) and switches one off. A drive is remembered by its
own serial number, so it may come back under another letter. The same game on two drives is one
card. Network drives, discs and folders kept by a cloud service are never searched: a game would have
to be fetched from them before the console could fetch it from the PC. To use a network folder all
the same, name it in `library.local_paths` (1.6); a cloud folder is not read even there.

**Package names.** A package is read from its own header, so its name does not matter to the library.
The app still gives every package a name the console can fetch, with the game and its id in it:

| File | Becomes |
|---|---|
| a name with spaces, brackets or other characters a URL cannot carry | `Title-TITLEID.pkg`, from the header, as soon as it is found |
| a name that is nothing but an id | `Title-TITLEID.pkg`, from the header |
| any other name without the title id | the same name with `-TITLEID` added |

The last two start ten minutes after the app does. An update or a DLC carries its kind and version as
well. Never renamed: a package whose header cannot be read, one part of a set, a file sent in the last 15
minutes, and a title a console is installing. `python tools/rename_preview.py <folder>` prints what
would happen to a folder and changes nothing.

**The first start after 3.99.5 or older.** The app moves the two folders it used before:

| Before | After |
|---|---|
| `C:\Mutant Games` | `C:\Mutant Shop\Games` |
| `C:\Mutant Payloads & HomeBrews\Payloads`, `\Homebrews` and whatever else is in it | `C:\Mutant Shop\Payloads`, `\Homebrews`, ... |

- Files are moved within their own drive. Nothing is copied, deleted or overwritten, and it takes a
  moment whatever the size. Another drive that holds one of the old folders is done the same way, on
  that drive.
- A file whose name is already taken in the new folder stays in the old one. **Settings > Your games**
  says how many.
- While a file is in use the folders are not moved and the app works from the old ones. Close what
  uses it and press **Finish moving** in the same place, or start the app again.
- Not moved: an old folder that is a link, is kept by a cloud service, or has the app's own exe in it;
  and any folder you added yourself.

### 1.3 Ports

| Port | Protocol | Who listens | Used for |
|---|---|---|---|
| **8710** | TCP | the exe | the UI, `/api/*`, and `/library/<key>` - the file server the **console downloads packages from** (HTTP Range, resumable) |
| 9097 | TCP | the exe | the console's log relay (the PS5 pushes its log lines here) |
| 53 | UDP | the exe | the PSN blocker, on this PC's address toward each console (private addresses only): a console whose DNS is set to that address is told Sony's hosts do not exist (they stop resolving), and every other name is passed on. `psn_block.enabled` set to `false` turns it off |

Windows Firewall must allow inbound connections to the exe on 8710 (private network). If it does
not, the console reports `0x80B22404` on every install: it could not fetch the file. Windows asks
once, when the app first listens, and keeps the answer for that exe's path and per network type (move
or rename the exe and it asks again): an answer given on a Private network does not cover a Public one,
which is what Windows calls a new connection by default. On a Public Wi-Fi this PC then reaches the
consoles and they cannot come back to it. **Settings > Troubleshooting > Check now** reads the firewall
for the network each console uses and says what to press - on your own home network, make it Private -
and while it stops the consoles the header says so.

### 1.4 Starting it

Double-click the exe. It

1. moves the folders of 3.99.5 into `C:\Mutant Shop` if they are there, creates what is missing in it
   and scans the library,
2. looks for the consoles: the saved ones first. With none saved, or when the one saved console answers
   neither on 8710 nor through Payload Manager, it looks through this PC's networks - the saved
   consoles' first, private ones only, at most three: every address is tried on the ports this app
   uses (8710, 8084, 2121, 1337 - never a payload loader's), and each host that answered is asked what
   it is (the shop's `/api/health`, Payload Manager's own answers, the PS4 jailbreak's FTP greeting, the
   PS5's own LAN discovery). Only a console that confirms it is one is saved - a host that will not is
   used for this run only - another PS5 is added beside the one you have, never in its place, and a
   console you removed in Settings is not added again,
3. binds `0.0.0.0:8710`, opens `http://localhost:8710` in your browser, and sits in the system tray
   (right-click - Open / Quit),
4. announces itself to each console every 8 s (`/api/register-pc`, with its device id and name) so the
   page a console serves knows where the packages are. The address it gives a console is its best road
   there - a cable before Wi-Fi, then the lower metric - and changes only when a better one has held for
   20 s or the one given is gone.

Running from source instead: `python companion/server.py` (Python 3.8+, stdlib; **Pillow** is used for
card thumbnails and the tray icon, both degrade gracefully without it). `start.cmd` does the same
and creates `companion/config.json` from `config.example.json` the first time. **A copy run from source
never writes into `C:\Mutant Shop`** or into the two folders used before it - it reads them, moves
nothing and downloads nothing there. For a working copy of your own set `library.main_root` and
`payloads.root` in `companion/config.json` to another folder, e.g. `"D:/pms-dev"`. On Linux and macOS
there is no `C:\Mutant Shop`: set both, and make `Games/PS4` and `Games/PS5` inside that folder.

### 1.5 A second PC (federation)

Run the exe on the other PC with its own `C:\Mutant Shop`. Nothing to configure: each companion
sweeps the LAN for others at start and every five minutes, and re-checks the ones it knows every
20 s; one that moved to another address - a laptop from its cable to Wi-Fi - is found again through
the consoles' own lists of PCs on that same beat. The library you see is the union, deduplicated by
title id, and a game that lives on the other PC is installed by the console **straight from that
PC** - nothing is proxied. A PC on another subnet or behind a tunnel can be listed by hand under
`federation.peers` (`"http://host:8710"`). The console page picks, among all PCs announcing
themselves, the newest build first.
It does not matter on which PC you press a payload or a homebrew: it goes to the console, and never over a
newer copy there.

The PCs of a house tell each other the consoles they know, so each console has one name and one place
in the list on every PC, and a PC adds a console another PC knows once that console answers it as
itself. Every PC's Queue shows what the other PCs are sending and installing, marked *on* and that
PC's name; the X, Retry and Start queue of such a row are done by the PC it belongs to.

Keep every PC on the same version. A PC on 3.99.5 or older knows its PS5 packages only by their file
names, so on the other PCs those can stay cards of their own until it is updated.

### 1.6 The config keys that matter

| Key | Default | Meaning |
|---|---|---|
| `ps5_ip`, `consoles[].ip` | auto-found | the console. `consoles[]` also takes `name` and `ftp_port` |
| `dpi.pldmgr_port` | `8084` | Payload Manager on the console - the only external requirement of an install. (The section keeps its old `dpi` name so old files still parse; `mode`, `host`, `port_v2`, `port_v1`, `port_ezremote`, `auto_reload`, `live_probe` are ignored) |
| `ftp.port` | `2121` | first FTP port tried; 1337 is tried next and whichever answers is remembered. FTP is optional - `deploy.py elf`, **Start it there** for a Payload Manager older than 0.6, a read or a copy when the console's own file API does not answer, and a few diagnostics use it |
| `shadowmount.port` | `10101` | where ShadowMountPlus reports (loopback-only on the console; the PC only relays what the ELF says). **Not 9021** - that is elfldr |
| `shadowmount.scan_path` | `/data/homebrew` | where a backup sent to "internal" lands; other drives are `/mnt/<drive>/homebrew` |
| `library.main_root` | `""` | the main folder; empty means `C:\Mutant Shop` (1.2) |
| `library.local_paths` | `[]` | more game folders to scan, wherever they are - a network folder too. The app adds its own `Games` folder to the list, so that a 3.99.5 started later still finds it |
| `library.drives` | `{}` | which other drives are used, by volume serial. Written by Settings > Your games > Drives |
| `payloads.root` | `""` | where payloads, homebrews and game mods are; empty means the main folder |
| `updates.self_update` | `true` | fetch a new release of the Windows app in the background, every six hours. The panel offers it either way |
| `updates.auto_restart` | `false` | restart into that release without being asked |
| `queue.max_parallel` | `2` | transfers in flight across consoles; per console it is always one at a time |
| `companion.host` / `port` | `0.0.0.0` / `8710` | keep `0.0.0.0` - the console has to reach it |
| `integrity.on_local_corrupt` | `"warn"` | `"block"` refuses to hand over a package whose PFS image does not fit |
| `federation.peers` | `[]` | hand-listed companions, in addition to the discovered ones |
| `discovery.connect_timeout` | `0.6` | seconds per port when looking for consoles and other PCs, held to 0.2-3. Raise it where a busy Wi-Fi keeps a console from being found |
| `psn_block.enabled` / `listen_ip` | `true` / `""` | the PSN blocker on UDP 53 (1.3). `listen_ip` names the one private address to answer on; empty means this PC's address toward each console, which follows the PC to a new address within 20 s |

---

## 2. Console side

### 2.1 What has to be running first

The jailbreak, then Payload Manager. The jailbreak depends on the firmware; on 13.60 and below one
working chain is:

```
Y2JB (from the YouTube app)  ->  the autoloader  ->  pldmgr (Payload Manager, web page + API on :8084)
```

On 14.00 to 14.42 the autoloader the app offers is another one: the El Nino autoloader installer in
Payloads & Homebrews puts it on the home screen. On every firmware, Payload Manager is the **only**
thing the app requires. It is how the ELF gets loaded, and it is what spawns our installer for every
install. `kstuff` and `shadowmountplus` are normally in the autoloader's list as well; the ELF starts
ShadowMountPlus itself if it is not already up.

Nothing else needs to be, or should be, running: no DPI host, no install daemon, nothing on 12800.

### 2.1b If the console is a PS4

A PS4 on 13.52 needs its own payload, `PKG-MUTANT-SHOP-PS4.elf` - the PS5 one will not run there,
and the jailbreak's loader accepts it and then does nothing, which looks like a crash but is simply
the wrong machine. Post it to the loader the jailbreak provides:

```
curl -X POST --data-binary @PKG-MUTANT-SHOP-PS4.elf http://<ps4>:9090/
```

Wait about twelve seconds, then `http://<ps4>:8710/api/health` should answer with
`"platform":"ps4"`. Put that address in **Settings -> Your consoles -> PS4 address** and the console
joins the picker. Reloading over a running copy is fine: the old one hands the port over.

**A PS4 loses its payload loader in rest mode.** After a suspend and resume the jailbreak's FTP and
klog come back and the loader on 9090 does not, so the exploit has to be re-run before another ELF
can be pushed - and the shop has to be loaded again too. `/api/rest/prepare` says so rather than
pretending there is something to stop.

There is no `deploy.py` for the PS4: that script drives Payload Manager, which is a PS5 tool, and
this app does not reach into the PS4's jailbreak.

### 2.1c The PS4's home-screen app

The PS4's home-screen app is a real PS4 application that puts the shop on the console's home
screen, so it opens from an icon instead of only existing while a payload is loaded.

**It is not a file you download.** There are three artefacts and no more: `PKG-MUTANT-SHOP.exe`,
`PKG-MUTANT-SHOP.elf` for the PS5 and `PKG-MUTANT-SHOP-PS4.elf` for the PS4. The application's
package is carried *inside* both the PS4 ELF and the exe, so whichever of them is running can put
the icon on the console without anything else being present.

**It is installed for you**: by the PS4 payload when it starts, and by the PC when the icon will not open
or is older than the one the console's shop carries. Settings -> Your consoles -> **PS4 home screen
app** shows its state with a button to put it back. That row shows a dash while the PS4 is switched
off: the app does not guess about a console that cannot answer.

Pressing the icon starts the shop from the PS4's own copy, `/data/payloads/PKG-MUTANT-SHOP-PS4.elf`, by
handing it to the jailbreak's loader, so **the jailbreak has to be running** - the same as every other
homebrew on a PS4. After a sleep or a power cycle, run the jailbreak again and then press the icon.
When that file is not on the console, the icon says to send it once from a PC or a phone.

To rebuild it: `bash ps4-app/tile-pkg/build-wsl.sh` (fetches the OpenOrbis PS4 toolchain on first
run). The package carries no shop; the PS4 ELF carries the package, so build the ELF after it, or
everything in the right order with `bash ps4-app/build-all-wsl.sh`.

### 2.2 Loading the shop

Payload Manager 0.6 and newer keep each payload in a slot of its own. The shop's is normally

```
/data/pldmgr/payloads/local/pkg-mutant-shop/PKG-MUTANT-SHOP.elf
```

(Payload Manager 0.5 and older ran it from `/data/pldmgr/payloads/PKG-MUTANT-SHOP/PKG-MUTANT-SHOP.elf`, and 0.6
moved that folder into its slot the first time it started.) Put the ELF there (FTP, uploaded as `.part` and renamed,
or let `python companion/deploy.py elf` find the slot and do it - section 5), then load it from Payload Manager's
page or with `POST http://<ps5>:8084/loadpayload:<that path>` with the header `X-PLDMGR-Request: 1` (Payload
Manager 0.6 and newer refuse a GET of it). Payload Manager runs **its own registered copy**, so the file in that slot
is the one that has to be replaced - a copy uploaded anywhere else loads the old build and says OK.

The ELF is not persistent across reboots: load it again after each boot, or add its slot to Payload Manager's
autoload list (`/data/pldmgr/autoload.txt`, one `local/<slot>` line each).

**From a PC, with nothing loaded yet:** **Settings > Your consoles > Find a console on this network**
also finds a PS5 whose Payload Manager answers while the shop does not, with its firmware. Its **Start
it there** sends this PC's PS5 build through that Payload Manager's own upload (over FTP for a Payload
Manager older than 0.6) and starts it, and says so only once the shop answers with that version.
Nothing is saved until you choose which console it is.

### 2.3 What the ELF does when it starts

In this order:

1. raises its own credentials (root, sandbox escape) so `/data`, `/mnt/ext1` and the system
   databases are reachable;
2. writes the embedded UI to `/data/pkg-mutant-shop/web` (every boot, so a new ELF is a new UI);
3. starts extracting the cheat/patch library to `/data/pkg-mutant-shop/cheats` (several thousand
   files on the first boot; later boots write only what is missing);
4. binds `:8710`. If an older copy of the shop still owns the port it asks it to quit
   (`/api/quit`) and takes over;
5. toasts **"PKG MUTANT SHOP v<version> is ready - Open it from Media, or <ip>:8710 in any browser"**.
   From this moment installs are possible: the engine needs nothing running beforehand;
6. in the background: if the dashboard tile is missing it installs `pms-tile.pkg` (embedded; written
   to `/data/pkg-mutant-shop/pms-tile.pkg` and handed to the console's own installer) - the tile
   appears under **Media** with no reboot. A tile that is there is never installed over (section 3
   says how to get a newer one);
7. still in the background, after a delay (`/data/pkg-mutant-shop/autostart-delay`, seconds,
   default 30, max 600), once Payload Manager answers and a user is signed in: starts the two helper
   payloads that are marked to auto-start, if they are not running yet: **ShadowMountPlus**
   (`shadowmountplus.elf`, never while Kraken Mount runs or is in Payload Manager's autoload list) and
   the **FTP server** (`ftpsrv.elf`). The helpers come in a build per firmware band, and a console
   writes, starts and offers only those of its own firmware. On 13.60 and below the other seven are written to
   `/data/pkg-mutant-shop/payloads/` and left alone - `pms-installer.elf` is spawned per install, and
   Kstuff-NG, OnionHEN, Payload Manager, nanodns, PS4Mount and the WebKit autoloader installer are
   started by a press only. On 14.00 to 14.42 the other three are `pms-installer.elf`, Kstuff-NG's
   14.xx build and nanodns. The Leonida Menu comes from the PC, which sends it with the first press. A
   newer copy sent to the console is kept, never replaced by the one the ELF carries. Create
   `/data/pkg-mutant-shop/no-autostart` to start nothing.

### 2.4 Where things live on the console

```
/data/pkg-mutant-shop/
    web/                     the UI (rewritten every boot)
    cheats/                  json/ mc4/ shn/ patches/ ... - the cheat and patch library
    payloads/                the payloads the ELF carries for this firmware (2.3), and what was sent since
    install/                 staging for console-local transfers
    quarantine/              game images that were refused before they reached a watch folder. Never
                             emptied by the app; a USB or extended drive has its own, under
                             <drive>/pkg-mutant-shop/quarantine
    pms-tile.pkg             the dashboard tile package
    installer-req.txt        one install's request (URI, display name, token) - consumed by the installer
    installer-res.json       that install's verdict - read once, then cleared
    install.log              every install, with its result code - survives a crash (O_SYNC)
    power.log                suspend/resume observations
    no-autostart             flag: do not start helpers
    autostart-delay          flag: seconds to wait before starting helpers
/data/pldmgr/payloads/local/pkg-mutant-shop/                  the shop's slot: what Payload Manager runs
/data/pldmgr/payloads/pms-installer/pms-installer.elf        our installer, written per install
/data/pldmgr/payloads/pldmgr/                                Payload Manager's own updates, the app's included
/data/leonida/                                               the Leonida Menu: your translation (lang/language.json),
                                                             your MP3s (player/), its Lua plugins (plugins/lua4u/),
                                                             webrender.cfg, its settings (config/) and logs (logs/)
/data/homebrew, /mnt/<drive>/homebrew                        ShadowMount watch folders (backups)
/system_data/priv/mms/bgft.db                                the installer's own ledger (proof - section 4)
/system_data/priv/mms/app.db                                 the dashboard's registry (never proof on its own)
```

---

## 3. Phone, tablet, TV

| Open | What you get |
|---|---|
| `http://<ps5>:8710` | the page from the console. It reads `on_console:true` from its own `/api/health`, then asks `/api/companion` for the PCs that announced themselves, tries them newest build first (8 s for the first, 4 s for each other) and re-points its API at the first that answers. Installs from a PC work from here. With no PC on, it runs console-only: what is installed, backups already on a drive, cheats and patches - but a package that lives on a PC cannot be installed |
| `http://<pc>:8710` | the same page from the PC; everything comes from the PC |
| either address with `#hub` at the end | the same page, opened on Mutant Hub |
| the **PKG MUTANT SHOP** tile under Media | opens `http://127.0.0.1:8710/` in the PS5's browser - the first row above |

One page for every device: PS5 WebKit, PC browsers, iPhone Safari. It is plain ES5 on purpose. The
console the page is about is the one picked in its header; a console's own page is about that console.

**The PS5's tile** shows the app's own background when it is focused and its own picture while it
starts. The shop installs a tile only where there is none, never over one, so a console that has an
older tile keeps it until it is deleted: delete PKG MUTANT SHOP from the home screen once (Options,
Delete - it holds no data), then load the shop again from Payload Manager (2.2), and it puts the new
tile back by itself.

Open the PC's page by its address, by the PC's name or by that name with `.local`. Under any other name -
a name a router or a web site gives it - the page opens, but the PC refuses its buttons.

---

## 4. How an install actually flows

```
Install pressed (any device)
  -> the PC's queue takes the job (one running install per console; two transfers across consoles)
  -> the PC checks the package fits its own PFS image (warns, does not block, by default)
  -> GET http://<ps5>:8710/api/engine/install-spawn?uri=http://<pc>:8710/library/<key>&name=<title>
  -> the ELF writes /data/pkg-mutant-shop/installer-req.txt (URI, name, a per-request token),
     writes its embedded pms-installer.elf to /data/pldmgr/payloads/pms-installer/, and asks
     Payload Manager (:8084 /loadpayload:) to SPAWN it
  -> pms-installer.elf, a fresh process, calls sceAppInstUtilInstallByPackage(uri),
     writes installer-res.json {ok, rc, content_id, token} and exits
  -> the console's own installer (BGFT) downloads the package from the PC - HTTP Range, resumable -
     and installs it, with the PS5's own toasts (Downloading -> Installing -> Ready to play)
  -> the PC shows progress - its own byte counter on /library/<key>, and for a PS5 package the console's
     own download record as soon as there is one - then waits for the proof below
```

Why a separate process: `sceAppInstUtilInstallByPackage` answers `0x80B2116F` when called from a
payload injected into a hijacked host (which the shop ELF is) and `0` from a freshly spawned one.
`pms-installer.elf` must be built with `-g`, never `-O2` (`build-installer-wsl.sh` does this).

**Proof.** An install is "playable" only when `bgft.db` (`tbl_downloads`) carries the title at
status **1036** (a base game) or **1026** (an update or add-on), and for a base game
`/user/app/<TID>/app.pkg` (or `/mnt/ext1/user/app/<TID>/app.pkg`) exists **with its bytes**. A row in
`app.db` proves nothing: it survives a reset and once produced 53 phantom installs. If the console
cannot be read, the job is neither passed nor failed on that basis - absence of evidence is not
failure.

**Fake-signed PS5 packages** need a kstuff that supports them: Kstuff-NG, which the app carries for
firmware 1.00 to 13.60 (`kstuff.elf`) and for 14.00 to 14.42 (its release's `kstuff-14xx.elf`, which a
console keeps as `kstuff.elf` like every kstuff); each console is given the one made for its firmware. A
PS5 update that is a package of its own is listed under its game and installs the same way.

**Kstuff-NG takes the place of kstuff-lite.** They are the same file to the console - `kstuff.elf`, in Payload
Manager's `kstuff` slot - and kstuff-lite is no longer in the app: your own file of it stays in its folder and
is not listed. A PS5 that starts kstuff-lite from that slot goes on doing so until one Update, or one press of
the Kstuff-NG tile; what runs is left alone, and Kstuff-NG starts with the next restart of the console. There
is one kstuff per boot: a second one is never loaded. If Payload Manager starts a kstuff it installed from its
own repository (its autoload list then says `repo/kstuff-lite...`), swap it there - the app never edits that
list.

**Where it lands.** A PKG goes wherever the console's own *Installation Location* setting points
(Settings > Storage). No API reports or sets that, and the app does not guess it; it only refuses
up front when a package fits on **no** connected drive. A **PS5 backup** is different: the console
copies the file into `/mnt/<drive>/homebrew` (or `/data/homebrew` for internal) on the drive you
pick, as `<name>.part` renamed only when complete, and ShadowMountPlus mounts it. An image that is
empty or really another kind of file is refused before that.

**Cheats and patches** are applied by the ELF itself to the running game (memory writes through the
kernel, with expected-bytes checks and revert). No third-party cheat engine is involved.

---

## 5. Updating

**Update the exe first, then the consoles.** A PS4 payload does not survive a restart, so a running
exe hands GoldHEN its own PS4 build when a PS4 that is on has had no shop for several looks in a row -
an older exe, an older build. Then load the new `.elf` on each console (5.1, 2.1b).

### 5.1 The ELF (the console)

```
python companion/deploy.py elf [path\to\PKG-MUTANT-SHOP.elf] [--ip <console>] [--expect <version>]
```

It first checks that Payload Manager answers on `:8084` and that the shop is not in the middle of a
download, install hand-off or move (`--force` overrides), then uploads over FTP (2121, then 1337) to
the registered path as `.part`, verifies the size, keeps the old copy as
`/data/pkg-mutant-shop/PKG-MUTANT-SHOP.elf.prev`, renames, asks the running shop to quit, **waits for the shop
to acknowledge the quit and then for two consecutive failed connects to `:8710`** - on these
consoles a port that has stopped listening times out rather than refusing, so waiting for a refusal
would hang for ever, and one failed connect on its own can just be a busy accept loop - loads
through Payload Manager, and polls
`/api/health` until `version` is the expected one. By hand, the same four steps:

1. FTP the ELF over the copy in the shop's slot, `/data/pldmgr/payloads/local/pkg-mutant-shop/PKG-MUTANT-SHOP.elf`
   (section 2.2; `.part`, then rename)
2. `GET http://<ps5>:8710/api/quit` and wait for `:8710` to close
3. `POST http://<ps5>:8084/loadpayload:/data/pldmgr/payloads/local/pkg-mutant-shop/PKG-MUTANT-SHOP.elf` with the
   header `X-PLDMGR-Request: 1` (Payload Manager 0.6 and newer refuse a GET of it)
4. `GET http://<ps5>:8710/api/health` - check **both** `version` and `built` (the compile stamp).
   Same `built` as before = the old process is still running and owns the port.

Loading an older ELF rolls the UI back too, since the UI is rewritten from the ELF every boot.

### 5.2 From inside the app

Open **Payloads & Homebrews** in the top bar and use the **Updates** dropdown beside the close
button (the **Updates** button beside Mutant Hub's X opens the same list). It checks this project's
own releases as well as every bundled payload's upstream, shows what is newer, and updates one row or
all of them. A download is verified before anything is replaced: the size must match, the marker must
be present *inside* the bytes, and the file it replaces is kept as `.bak` until the new one is proven
complete. A payload whose build is known not to fit a console's firmware has no tile there; when its
project publishes a release made for that firmware, the list offers it - to a press of its own, never
to **Update all** - and once the console holds it, its tile is back.

**One press finishes it, and never asks again.** The release is downloaded once and carried to the
console whose tab it was pressed on. With two consoles of one kind, a row also says **Also on PS5
(13.60)** when the other one holds an older copy the new build fits, and one press there updates that
one too; every press says which console it is for. **Stop downloads** stops what the panel is
downloading and the copies not made yet. What each kind ends as:

| Item | After the press |
|---|---|
| a package, an app folder | installed, or unpacked into the folder its copy is in. MihawkOS and Playden have to live in `/data/homebrew`: the new version goes there, and once it is whole the folder on another drive is removed with everything in it. Their games, saves and sign-in lie elsewhere and stay |
| a payload that was running (ShadowMountPlus, FTP, nanodns) | restarted on the new copy. While a game runs the PS5 waits, and does it once the game has been closed for a minute. It waits up to six hours, not counting rest mode; after that, press **Run** on its tile. A console restart ends the wait, and the new copy is the one that starts from then on |
| a payload that was stopped | in place, and still stopped |
| the jailbreak layer (kstuff, HENs, the loaders of other systems, debuggers), OmniPad, Kraken Mount, PS4Mount | in place, never started or restarted: it starts at the next boot when it is in Payload Manager's autoload list, else from its tile |
| Payload Manager | in its own update folder, and running: the PS5 switches to it within seconds when nothing is played, installed or copied, else at its next start |
| the WebKit autoloader installer, and on 14.xx the El Nino autoloader installer | run once, when no game is running |
| a game's payload or mod | in place: send it before you start the game, or while it runs, as its line says. LPZ Framegen, when it is on, keeps the old copy until the console restarts |
| PKG MUTANT SHOP on a console | running: the new build takes over at once when the console is idle, else as soon as it is, however long that takes |
| a payload on a PS4 that was running | in place; a PS4 cannot stop a payload, so it switches at the next console start |

A console that already has a newer build keeps it. When a console is off, busy or out of room, when it goes to
rest in the middle of the copy, or when the app to update is running there, the press is kept and finished by
itself later, also when the exe was closed and started again in between. The Queue has a row for it that says
what it waits for, and its X drops it. Install and Send again of a homebrew are kept the same way, and so are
downloads from **Get more**, which go on to the console too: a homebrew is installed there, a payload is put
there and started by a press of its tile. With no console set up yet, a download goes to the first one that is.
A package whose Install is still in line behind another one is forgotten when the exe is closed.

**On a tile** one press runs a payload that is not on, whatever its kind, and first starts what it needs
(ps5debug-NG for the Leonida Menu, a kstuff for OnionHEN and nexHEN). One that is on offers **Run**, which
starts it again, and **Send again**, which puts the newest copy there and starts that one. The console has
to be on for both. NoUpdate, the PS5 Linux loader, PSWloader, PS5 Bazzite Deck, PS4Mount and nexHEN ask one
question before they start, because of what they do to the console. A payload for a game asks when it would
not work as things are: its game runs already or is another version, or another payload that changes the
same things runs.

**The Updates folder.** `C:\Mutant Shop\Updates` is read too, for updates that are not published on GitHub
(the Leonida Menu, for one) or that you downloaded yourself. Put the file in it - a payload, a package, a
`.zip` release or the folder you unpacked - and the Updates list offers it as an ordinary update, with a small
"Updates folder" mark. The app tells what it is by what is inside the file, not by its name: which item, which
console and which version. A file that says nothing about its console can go into a folder named `PS4` or
`PS5` inside `Updates`. It is used only when it is newer than what the project publishes, when it is the
project's own file (then nothing is downloaded), or when the console has never had the item; an older file
never replaces a newer one. Documents published beside it go into the item's own folder, and a file you
changed yourself there is kept. Once the update is in its folder on the PC and on the console, or waits only
for a console that is off, the app removes it from `Updates` by itself. What it could not use stays there,
and a line under the Updates list says why. `.rar` and `.7z` archives are not opened: unpack them first.

### 5.3 The exe (the PC)

**It updates itself.** The app fetches a new release in the background, or when you take the PKG MUTANT
SHOP row in **Payloads & Homebrews -> Updates**, replaces its own exe and offers **Restart now**. The
GitHub button in the header shows the notes of a newer release, and says to update it from its tile
in Payloads & Homebrews.
`config.json`, `installed.json` and `.cache\` beside it are kept. `updates.auto_restart` set to `true` in
`config.json` restarts it without asking; `updates.self_update` set to `false` stops the background
download.

By hand, if you prefer: quit the tray app (right-click the tray icon - Quit), copy the new
`PKG-MUTANT-SHOP.exe` over the old one, start it. The copy silently does nothing while the app is
running - Windows will not replace a mapped image - so quit first and check the version afterwards.

### 5.4 Building

- exe: `build_exe.cmd` (runs `companion/PKG-MUTANT-SHOP.spec`, whose gates - version stamp, UI
  parse check, i18n, message style, storage-tile test - are all fatal). Output `companion/dist/`.
- PS5 ELF: in WSL, `bash ps5-app/onconsole/build-wsl.sh` (syntax pass, the installer first, the
  same gates, both bundles, then the link). Output `ps5-app/onconsole/PKG-MUTANT-SHOP.elf`.
- PS4 ELF: in WSL, `bash ps4-app/build-all-wsl.sh` - **the whole chain, not just the ELF.** The ELF
  embeds the in-game helper and the home-screen package and installs that package on boot, so a plain
  ELF build can ship a stale helper or an unbumped tile; build-all builds them in the order that works.
- Toolchain: `bash ps5-app/payload/build-wsl.sh` once, fetches the ps5-payload-dev SDK and clang 18
  into `~/sdk` and `~/clang18` (no sudo). The latest SDK release (v0.50) stops at firmware 14.22, so
  run `bash ps5-app/update-sdk-wsl.sh` once after that first setup to reach 14.42; the PS5 build stops
  when the SDK's `PMS-CRT.txt` lists firmwares without it, and warns while there is no such file. The
  updater brings in the newer firmwares from upstream's source and writes that file into the SDK.
- Toolchain, later: that fetch is guarded by `if [ ! -d ~/sdk/ps5-payload-sdk ]`, so it happens
  **once per machine and never again** - and the SDK is what decides which console firmwares the PS5
  build can run on. When a console is updated past it, the ELF cannot establish kernel read/write
  and dies before it logs anything: Payload Manager reports success and nothing starts.
  `bash ps5-app/update-sdk-wsl.sh --check` prints what yours knows against upstream; without
  `--check` it updates it and keeps the old one.

`python tools/ready_check.py --offline` checks the repo without a console;
`python tools/ready_check.py` waits for the console and checks the live lane.

### 5.5 Going back to 3.99.5

The settings file already names the new folder, so 3.99.5 finds every game and payload in
`C:\Mutant Shop` and nothing has to be moved back. 3.99.5's PS5 build runs on firmware up to 13.60, so a
PS5 on 14.00 or newer cannot go back to it.

1. Close the app (right-click the tray icon - Quit).
2. In `config.json` beside the exe set `"self_update": false` inside `"updates"`. Otherwise 3.99.5
   fetches the newest release again by itself.
3. Put the `PKG-MUTANT-SHOP.exe` of the 3.99.5 release over the new one and start it.
4. On each console put the `.elf` of the same release **over the newer file the console keeps**, over FTP,
   and only then load it:
   - PS4: replace `/data/payloads/PKG-MUTANT-SHOP-PS4.elf`, then post the same file to the loader (2.1b).
     The shop of 3.99.5 starts a newer copy it finds there - right after it starts, and again after every
     restart of the console - and the home-screen icon starts that file too. Loaded without replacing it,
     3.99.5 is the newer version again a moment later.
   - PS5: replace the copy in the shop's slot, `/data/pldmgr/payloads/local/pkg-mutant-shop/PKG-MUTANT-SHOP.elf`
     (2.2), and load that one from Payload Manager. A copy put anywhere else starts the newer one.
5. From then on do not press Update or Send on the PKG MUTANT SHOP tile, or **Update all**: each of them
   puts the newest release back on the console.

What is different there: 3.99.5 makes an empty `C:\Mutant Games` again, which the next start of a 4.0
release removes; it reads the games of the main folder only, plus what `library.local_paths` names; and
it cannot read a PS5 package, so it lists one with its id in the name as an add-on. The files are fine.

---

## 6. Triage

| Symptom | Check | Meaning / what to do |
|---|---|---|
| Engine LED red, "not ready to install" | `http://<ps5>:8710/api/health` - `engine_ready` | `engine_ready` is "does Payload Manager answer on :8084". Reload Payload Manager on the console; nothing else is involved |
| Shop not answering (`http://<ps5>:8710` dead) | Payload Manager's page on `:8084` | the ELF is not loaded (it does not survive a reboot). Load it - section 2.2 - then check `version` in `/api/health` |
| Shop not answering, **and loading it changes nothing** | Payload Manager's `/log`, then `fw` in `/api/health` | it loads and no process appears: pldmgr logs `Sent <n> bytes to loader` and nothing starts, nothing reaches `install.log`, no toast. **The console's firmware is past what this build's SDK knows** - it cannot establish kernel read/write and dies before its first log line. `bash ps5-app/update-sdk-wsl.sh --check`, then rebuild. Beware: an OLD third-party payload fails the same way, so "somebody else's payload also will not start" does not mean the loader is broken |
| "only packages already on the PS5 (USB or internal) can be installed" | from the console's network, `http://<pc>:8710/api/health` | the console page found no PC. Start the exe; check the firewall on 8710; the PC announces itself every 8 s |
| The header says **cannot reach this PC**, or its tip and a toast say "Consoles cannot reach this PC on this Public network yet" | Settings > Troubleshooting > **Check now** | this PC reaches the console and the console cannot come back to it, so it cannot fetch a game. The check names the cause and what to press: Windows Firewall on a network Windows calls Public (on your own home network, make it Private), no rule for the app, another firewall program, a console that may be on another network, or - where the firewall lets it in - a security program or client isolation in the router |
| A queue row says **Reconnecting** | - | the link dropped, often a Wi-Fi stall. The transfer carries on from where it stopped, from the address the PC has now; a row says it lost touch only after five silent minutes |
| A payload is missing from Payloads & Homebrews on a PS5 on 14.xx | the console's firmware: Mutant Hub > This console, or `fw` in `http://<ps5>:8710/api/health` | its build is known not to fit that firmware, so it has no tile. When its project publishes a release made for 14.xx, the Updates list offers it, and the tile is back once the console holds it |
| Only one of two PS5s is listed | Settings > Your consoles > **Find a console on this network** | press **Add as another PS5** beside the PS5 it finds, in the line above the cards. The other PCs of the house learn it by themselves once that console answers them |
| The PS5's tile still shows the old picture | - | the shop never installs over a tile that is there. Delete PKG MUTANT SHOP from the home screen once (Options, Delete), then load the shop again from Payload Manager (section 3) |
| Install refused, **0x80B21104**, no row in `bgft.db` | free space on the drive *Installation Location* points to | **out of space** - the installer refuses before it starts, so there is no download row. Free space or change the setting; the package is fine |
| **0x80B22404** | can the console reach `http://<pc>:8710/library/...`? | the console could not fetch the file: firewall, PC asleep, wrong network. Not an engine fault |
| A PS5 package is refused on firmware 12.00 or newer | which kstuff runs (the Kstuff-NG tile names it) | a console that still runs kstuff-lite cannot install fake-signed PS5 packages there. Update Kstuff-NG, restart the console, install again |
| "Some files were in use, so the folders were not moved yet" | what has a file open in `C:\Mutant Games` or `C:\Mutant Payloads & HomeBrews` | the app works from the old folders meanwhile. Close it, then Settings > Your games > Finish moving |
| A game on another drive is not listed | Settings > Your games > Drives | the folder has to be `X:\Mutant Shop\Games\PS4` or `\PS5` at the top of the drive, and the drive switched on there. USB drives are looked at every half minute |
| "This file is not a ... image" | the file itself | it is empty, cut off at the start or another kind of file, so it was not put where the console mounts from. Get it again |
| The page opens but every button is refused | the name in the browser's address bar | the PC takes presses only under its own address or name (section 3) |
| **0x80B2116F** | `built` in `/api/health`; how the installer was built | the call came from an injected process, or `pms-installer.elf` was built `-O2`. Reload the shop from Payload Manager; rebuild the installer with `-g` |
| **0x80A4xxxx** | - | the console's own game database is sick. Rebuild the database from Safe Mode; the package is not the problem |
| New ELF loaded, old behaviour | `version` **and** `built` in `/api/health` | a copy put outside the shop's slot (section 2.2) or the old process still owning `:8710`. Overwrite the copy in the slot; quit and wait for the port to close |
| A game "installed" but its tile crashes | `app.pkg` under `/user/app/<TID>/` or `/mnt/ext1/user/app/<TID>/` | metadata-only registration. Delete the title on the console and install again |
| Backup mounts half-written / crashes the console | how it was uploaded | a file placed in a watch folder under its final name is mounted the instant it appears. Let the app copy it (it stages `.part`) |
| Blank page on every device, servers answer 200 | `python tools/check_web.py` | one bad token in `web/index.html`; all three artifacts embed it |
| Console panics entering rest mode | Settings > Power & helpers > **Stop all homebrew now** (`/api/rest/prepare`) | it stops the helper payloads that do not survive suspend; the shop is reloaded by Payload Manager afterwards |
| Toasts never appear | - | the ELF sends the plain notification form only; the icon form returns 0 and draws nothing on this firmware. If a build stops toasting, that is what changed |
