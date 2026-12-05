<div align="center">

# PKG MUTANT SHOP

**One app. Two jailbroken consoles. Every device in the house.**

A homebrew package manager and store front-end for a jailbroken **PlayStation 5** and
**PlayStation 4** — browse a library, see each game's updates, DLC, cheats and patches, and install
straight to the console: from the console itself, from a PC, or from a phone.

[![version](https://img.shields.io/badge/version-4.0.1-e8c547?style=flat-square)](CHANGELOG.md)
[![PS5](https://img.shields.io/badge/PS5-13.60-2a6fdb?style=flat-square)](#supported-firmware)
[![PS4](https://img.shields.io/badge/PS4-13.52-2a6fdb?style=flat-square)](#supported-firmware)
[![licence](https://img.shields.io/badge/licence-GPL--3.0-6aa84f?style=flat-square)](LICENSE)
[![languages](https://img.shields.io/badge/languages-25-9b59b6?style=flat-square)](#twenty-five-languages)
[![YouTube](https://img.shields.io/badge/YouTube-%40XavyProd-ff0000?style=flat-square&logo=youtube&logoColor=white)](https://www.youtube.com/@XavyProd)

![The library](docs/images/library.png)

</div>

---

> ### Before you use it
>
> **Bring your own games.** This app installs what *you* point it at — your own discs, backed up by
> you, for your own console. It ships no catalogue, no links and no sources, and there is nothing in
> it that will go and find a game for you. That is a deliberate design decision, not an oversight.
>
> **Piracy is not what this is for.** XavyProd neither condones nor supports it. A tool that moves
> files cannot know where those files came from — that part is yours to get right, and it matters.
>
> **It is published for learning, for preservation, and for the fun of making it**, as-is and with
> no warranty of any kind. Jailbreaking your console, running homebrew and installing anything at
> all are decisions only you can make, and the consequences — to your console, your saves, your data
> or your account — are yours too. If that is not a trade you want, this is not the tool for you.
>
> Nobody involved in this project is responsible for what anyone does with it.

---

## What you get

|   |   |
|---|---|
| **Two consoles, one app** | A PS5 payload and a PS4 payload — one binary cannot run on both, which was measured, not assumed — behind one UI, one companion, one queue, one set of build gates. Both consoles get an icon on their home screen. |
| **Installs through Sony's own installer** | The console downloads each package *itself*, over HTTP Range, through BGFT. The PC serves bytes and keeps the queue — it never pushes a package into the console's installer. (One legacy path still pushes: a backup going to a console running an ELF too old to fetch for itself.) |
| **A verdict you can trust** | Never a guess. On the PS5 "installed" means a `bgft.db` status of **1036** (base) or **1026** (update/DLC) *and* a full-size `app.pkg` on disk. The PS4 keeps no such database, so there the proof is the title's own package *changing* — size and timestamp — which is the only honest test for an update, where the file was already there. A row in `app.db` alone is never proof on either. |
| **Every package read, not guessed** | PS4 and PS5 packages alike: title, cover, version, id and whether it is the game, an update or an add-on come out of the package's own header. A package and the game it installed are one card, whatever the file is called. |
| **One folder, on any drive** | Everything the PC holds is in `C:\Mutant Shop`. Put a folder with that name on any other disk or USB drive and the app reads it too. |
| **Cheats and patches, live** | Applied to the *running* game by our own engine — expect-gated and revertable. Thousands of cheat files ship inside the app. |
| **Payloads & Homebrews** | **The app is the sender.** Pick a payload and it goes to the console and starts, from any device — you do not go back to Payload Manager or GoldHEN by hand. Homebrew packages install through the same engine the games use, and both update from their own upstream releases — from a PC, or from the console itself with no PC on the network. **An Update is one press, and ends on the console**: it downloads the release, puts it where the console starts it from and finishes the job — later, by itself, when the console is off. The panel is sorted into sections, with one for **games**: the payloads, patches and mods made for a game, shown in that game's own panel too. |
| **Every device is one fleet** | Companions find each other on the LAN. A PC that does not hold a file can still press the button: whoever has the bytes is asked. |
| **Works with the PC switched off** | Every artifact carries the UI and the homebrew catalogue, and each console's payload carries the payloads it can start by itself. A console on its own also **downloads and updates for itself** — it reads what a project has released, takes the file that matches that console, checks it against the SHA-256 the project published, and installs it when it is a package. A console on its own is not a degraded mode. That includes an emulator that ships as a `.zip`: each console carries its own decompressor and opens the archive in the same job that downloaded it. (One thing still wants a companion: the PS4's cheat library rides inside the PS5 payload and the Windows app. A **PS4 downloads for itself too** — it gets eight secure-connection setups per boot, so the app makes one and keeps it; restart the console once after loading 3.99 or later, and a console that has spent them says **PC NEEDED** rather than trying.) |

---

## Screenshots

<table>
<tr>
<td width="50%"><img src="docs/images/game-panel.png" alt="A game's panel"><br><sub><b>A game's panel</b> — base game, updates, DLC and add-ons, the mods that match this exact game version, and the payloads made for it.</sub></td>
<td width="50%"><img src="docs/images/payloads-ps5.png" alt="Payloads and homebrews, PS5"><br><sub><b>Payloads &amp; Homebrews</b> — in sections, in one alphabet; a payload is green when it works on the console.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/images/payloads-ps4.png" alt="Payloads and homebrews, PS4"><br><sub><b>The same panel, PS4</b> — its own payloads, its own homebrews, taken from the folder layout.</sub></td>
<td width="50%"><img src="docs/images/library.png" alt="The library"><br><sub><b>The library</b> — every drive on both consoles, and every PC in the fleet, with free space.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/images/payloads-updates-dropdown.png" alt="The Updates list"><br><sub><b>Updates</b> — one press downloads a release once, puts it on the console and finishes the job there.</sub></td>
<td width="50%"><img src="docs/images/settings.png" alt="Settings"><br><sub><b>Settings</b> — nine sections, each on one screen: both consoles side by side with their live state, every setting saved the moment it changes, and the explanation of whatever is selected in one line at the bottom.</sub></td>
</tr>
</table>

**On a phone** — the same app, laid out for one hand: a slim bar on top, the tabs under your thumb.

<table>
<tr>
<td width="20%"><img src="docs/images/phone-library.png" alt="The library on a phone"><br><sub><b>Library</b> — the whole screen is games; filters and drives scroll away.</sub></td>
<td width="20%"><img src="docs/images/phone-game.png" alt="A game's panel on a phone"><br><sub><b>A game</b> — its panel as a full page, the tabs still under it.</sub></td>
<td width="20%"><img src="docs/images/phone-quick-menu.png" alt="The quick menu on a phone"><br><sub><b>Quick menu</b> — press and hold a game to install, queue or pick its console.</sub></td>
<td width="20%"><img src="docs/images/phone-payloads.png" alt="Payloads and homebrews on a phone"><br><sub><b>Payloads &amp; Homebrews</b> — the same panel, one column.</sub></td>
<td width="20%"><img src="docs/images/phone-send.png" alt="Send from this device"><br><sub><b>Send</b> — each file is read first, then goes where it belongs on that console.</sub></td>
</tr>
</table>

---

## Watch it

<div align="center">

[<img src="https://img.youtube.com/vi/Wa768pBs0j0/maxresdefault.jpg" alt="PKG MUTANT SHOP walkthrough" width="640">](https://youtu.be/Wa768pBs0j0)

**[PKG MUTANT SHOP 3.96.0 — walkthrough](https://youtu.be/Wa768pBs0j0)** · more on **[@XavyProd](https://www.youtube.com/@XavyProd)**

</div>

Recorded on 3.96.0, a few releases back — some panels have moved on since, but the flow is the same.

---

## What this is, and what it is not

**It is** a source-agnostic installer and manager. You configure your own content sources — a folder
on your PC served over HTTP, another PC running the same app, or your own self-hosted
`sources.json`. The app groups everything by game (base / update / DLC), shows install state, and
hands install jobs to the console.

**It is not** a scraper for any piracy site, and it ships **no bundled catalogue of copyrighted
games**. You point it at content you have the right to install. That keeps the tool clean, legal to
develop, and resilient — no dependency on some site's HTML staying the same.

**What it does ship besides its own code:** a cheat and patch library (json / shn / mc4 cheats and
patch XML, from the GPL-3.0 HEN-Cheats-Collection, credits inside each file), ShadowMountPlus,
Kstuff-NG and the other payloads a console can start with no PC on, the Leonida Menu among them. Origins
and licences are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

---

## Supported firmware

| Console | Firmware | Needs |
|---|---|---|
| PlayStation 5 | up to **13.60** | Already jailbroken, with **Payload Manager** running on `:8084`. 67 firmwares are supported, all the way back to the launch build — the full list is below. |
| PlayStation 4 | 13.52 | Already jailbroken with **GoldHEN**. The home-screen icon then reloads the app without a PC. |

**Which jailbreak you use is not this app's business.** It does not install one, replace one or care
how you got there — it needs kernel access to already exist and Payload Manager (PS5) or GoldHEN
(PS4) to be running, because those are what load a payload. Any chain that gives you those works.

**Fake-signed PS5 game packages need a kstuff that supports them.** The app carries
[Kstuff-NG](https://github.com/EchoStretch/kstuff-ng), made for firmware 1.00 to 13.60. A console that
still runs the older kstuff-lite is switched to it by one Update, at its next restart.

**The PS5 range is the payload SDK's, not ours.** The SDK carries the kernel offsets for each
firmware it knows; on one it does not know, the app cannot start **at all** — Payload Manager
reports success and nothing happens, with no message and nothing in any log. That is the single most
confusing failure this project has, so: each console reports its own firmware in the app, and you
are told when it changes.

<details>
<summary><b>Every PS5 firmware this build supports</b> (67)</summary>

```
1.00 1.01 1.02 1.05 1.10 1.11 1.12 1.13 1.14 2.00
2.20 2.25 2.26 2.30 2.50 2.70 3.00 3.10 3.20 3.21
4.00 4.02 4.03 4.50 4.51 5.00 5.02 5.10 5.50 6.00
6.02 6.50 7.00 7.01 7.20 7.40 7.60 7.61 8.00 8.20
8.40 8.60 9.00 9.05 9.20 9.40 9.60 10.00 10.01 10.20
10.40 10.60 11.00 11.20 11.40 11.60 12.00 12.02 12.20 12.40
12.60 12.70 13.00 13.20 13.40 13.42 13.60
```

Building it yourself? `bash ps5-app/update-sdk-wsl.sh --check` prints what your toolchain knows,
what is available upstream, and the difference. The list above is that output.

</details>

> **Updating the console is a one-way door.** A system update removes the jailbreak until one exists
> for that firmware, and even then this app has to be rebuilt against an SDK that knows it. The app
> never starts, resumes or cancels a console-owned transfer, and it can block Sony's update hosts if
> you point the console's DNS at the companion.

---

## Run it

You load the app **once per console, by hand**. After that the app does the loading — see
[Sending payloads](#sending-payloads-and-homebrews) below.

**On a PC** — run `PKG-MUTANT-SHOP.exe`. It creates `C:\Mutant Shop`, finds the consoles on the LAN,
opens <http://localhost:8710> and sits in the tray. `config.json` is written beside the exe. Put PS4
games in `C:\Mutant Shop\Games\PS4` and PS5 games in `C:\Mutant Shop\Games\PS5`; the library lists
them within seconds. A `Mutant Shop` folder on another disk or USB drive is read as well:
**Settings › Your games › Drives** makes one for you.

> **Coming from 3.99.5 or older?** The first start moves `C:\Mutant Games` and
> `C:\Mutant Payloads & HomeBrews` into `C:\Mutant Shop`. Files are moved within their own drive, so
> nothing is copied, deleted or overwritten. How to go back is in
> [SETUP.md](SETUP.md#55-going-back-to-3995).

**On the PS5** — with Payload Manager running, load `PKG-MUTANT-SHOP.elf` from it. The ELF writes
the UI, starts the helper payloads that are not already running (today ShadowMountPlus and
`ftpsrv`) once somebody has signed in, puts the **PKG MUTANT SHOP** tile under Media if it is
missing, and toasts that it is ready. Autostart can be delayed or switched off in the panel.

**On the PS4** — load `PKG-MUTANT-SHOP-PS4.elf` through GoldHEN, or press the home-screen icon. The
payload installs and updates that icon itself, from inside the ELF, with every PC switched off.
A PS4 payload does not survive a reboot and GoldHEN has no autoload folder, so **a running companion
hands it over again by itself** — after a restart the shop usually comes back with nobody pressing
anything.

**From source** — `python companion/server.py` (Python 3.8+, standard library only; Pillow optional,
for card thumbnails; pystray optional, for the system-tray icon), or `start.cmd`. A copy run from
source reads `C:\Mutant Shop` but never writes there; [SETUP.md](SETUP.md#14-starting-it) says how to give
it a folder of its own.

Ports, config keys, adding a second PC, triage: **[SETUP.md](SETUP.md)**.

---

## Using it from each device

The same page runs everywhere. Whichever device you open it on, the **console you are acting on** is
the one in the picker at the top — not the device you happen to be holding.

### On the PS5

Open **PKG MUTANT SHOP** under Media on the home screen. The console serves the page itself, so this
works with every PC switched off: your installed games, the backups on your drives, the cheats and
patches, and anything already on the console. When a PC companion is on the network the page finds it
and the PC's library appears too — the page re-points itself at whichever companion announced itself
most recently, so you do not configure an address.

The console's own browser has both a stick cursor and D-pad focus, and the page is built for both.

### On the PS4

Press the **PKG MUTANT SHOP** icon on the home screen. The icon re-loads the payload and opens the
page, so it is also how you bring the shop back after a restart without touching a PC. Everything the
PS5 page does is here, aimed at the PS4: its library, its drives, its payloads and homebrews, its
cheats.

Two differences worth knowing, both the console's and neither a bug: the PS4 keeps no `bgft.db`, so
"installed" is decided by the title's own data on disk; and the cheat library lives on the PC rather
than inside the PS4 payload, so cheats on that console want a companion running.

### On a PC

Run the exe. It is the only device that **holds files**: it scans your folders, serves packages to
the consoles over HTTP Range, keeps the install queue, and confirms every install against the
console's own records. It also finds other PCs running the same app — if this one does not have a
file, whoever does is asked for it.

More than one PC is normal. Each keeps its own folders and they fill in for each other.

Right-click any game for a **quick menu** - install, queue, the console and drive where there is
a choice, and the panel's own actions without opening the game - or use the **⋯** on its tile. It works the same on a phone
(press and hold) and under a console's stick cursor.

### On a phone or tablet

Open the same address in any browser: **`http://<pc>:8710`** for a companion, or
**`http://<console>:8710`** for a console. The app prints the exact address under
**Settings → Devices & sources**, which is the easiest way to get it right.

There is nothing to install and no app store build — it is the same page, laid out as a phone
app: one slim bar at the top (the console, its status, and a ⋯ for the rest), the library scrolling
as one page so the browser's own bars fold away, and a tab bar under your thumb — **Library**,
**Queue**, **Payloads**, **Send** and **Settings**. Each section opens as a full page — the queue as a sheet
— with the tabs still under it. **Add it to your home screen** and it opens full-screen with its own icon, on an
iPhone or an Android phone alike, portrait or landscape.

**Your phone is a source too.** **Send** picks files — or a whole folder — on the phone and sends
them straight to the console you choose over your Wi-Fi, with a progress bar, no PC needed. Before
anything is sent, each file is read, not just named: a package says which game it is, which console
it is for, whether it is the game, an update or DLC, and which version, so a PS5 package is never
sent to a PS4, an update whose game is not on that console is stopped before it uses your Wi-Fi, a
game already installed at that version is skipped, and a package that was cut short is caught. Then
everything goes where it belongs on that console: a package is installed from where it landed, one at
a time (through the PC's install queue when a PC is on); a PS5 backup goes to the drive its backup
service watches; a payload lands in Payload Manager on a PS5 or the payload folder on a PS4; a cheat
file goes into the console's cheat inbox; a homebrew app's `.zip` is unpacked by the PS5 itself; and
a game image for an emulator goes to that emulator's own folder when it is installed. The console is
asked first whether it has the room and the drive, and a transfer that breaks picks up where it
stopped instead of starting again. What is of no use on a console as it is — an archive to unpack
first, a plugin, a Windows program, system software — is not sent, and the app says why in one
sentence. Keep the page open until it finishes — a phone pauses a page it
is not showing. A tablet usually gets the full layout rather than the tab bar; there, Send is under
**Settings → Your consoles → Send files…**.

---

## Sending payloads and homebrews

**You load this app by hand once. After that, the app does the loading.**

Open **Payloads & Homebrews**, pick the console at the top, and press a tile. The app reads what that
console is already running, sends what is missing, and starts it — you do not go back to Payload
Manager or GoldHEN to load anything else. A tile speaks of the console: what runs there, in which
version, and whether there is a newer one. Which PC holds a copy does not matter.

| Press | What happens |
|---|---|
| **A payload that is not on** | One press runs it. What the console lacks is put there first, downloaded from its project if need be, and what the payload needs is started before it: ps5debug-NG for the Leonida Menu, a kstuff for OnionHEN. On the PS5 the app writes the file into Payload Manager's own folder and asks Payload Manager to run it; on the PS4 it hands the bytes straight to GoldHEN's loader. |
| **One that is on** | Two choices: **Run** starts it again, and **Send again** puts the newest copy there and starts that one. A console's own page with no PC on has **Run** alone. Neither ever puts an older copy on the console. Where a second start is not possible — of a kstuff, a homebrew enabler, a game's menu or frame-rate tool that cannot be stopped, or a payload on a PS4 — one sentence says what a new copy waits for. |
| **A homebrew** | A package goes through the same install engine your games use, and gets the same verdict. If nobody holds the file yet, it is downloaded from the project first — one press. The tile of one that is installed shows a button first, so it is not installed again by accident. |
| **Update** | One press, and it never asks a second time. The release is downloaded, put on every console that has the item where that console starts it from, and finished: a package is installed, an app folder is unpacked over the old one (or moved to the one folder it has to live in), a payload that was running is restarted when that is safe. One that was stopped stays stopped, and the row says when the new copy starts. **Update all** does the same for every row. |

**A press the console cannot take now is kept.** An Update, a download or an install for a console that is
off, busy, out of room or running that very app, or that goes to rest in the middle of the copy, is finished by
itself later, also when the app on the PC was closed and opened again in between. The Queue has a row for it
that says what it waits for, and its ✕ drops it. Run and Send again of a payload need the console to be on.

A tile is green when the payload works on the console: its port is taken, its process is there, or the app
started it and it stays until the console restarts or its game is closed — never because a file exists.
Five items ask one question before they start, because of what they do to the console: NoUpdate, the PS5
Linux loader, PSWloader, PS5 Bazzite Deck and PS4Mount. An Update does not ask, because it never starts a
payload that was stopped. The one thing it runs is an installer whose update is being run once.

**The panel has sections**: Jailbreak & loaders, Network & system, Mounts, Emulators, Apps &
streaming, Tools & debug, Other systems and Games, each in alphabetical order. **Games** groups the
payloads, patches and mods made for one game, with the game version they are made for, when to send
them and what they must not run together with. A press that would not work as things are asks first. Open
that game in the library and they are there too, under **Game payloads**.

**Read an item's line before you send it.** They are other people's programs, and some change more
than their name says. [NoUpdate](https://github.com/zerodayofficial/NoUpdate) sets the PS5's DNS to its
project's own server on every run, and asks first. While
[ps5debug-NG](https://github.com/Pharaoh2k/ps5debug-NG) or
[ps4debug-NG](https://github.com/Pharaoh2k/ps4debug-NG) runs, any device on your network can read and
change that console's memory. Neither is started without a press: its own, or the Leonida Menu's, which
needs ps5debug-NG.

**The app does not replace your jailbreak.** Payload Manager and GoldHEN are still the loaders, and
they stay other people's work — the app drives them instead of making you do it. The one thing it
cannot do is load itself onto a console that has no shop yet, which is why the first load is manual
and a PS4 restart is handled by the icon or by a running companion.

Your payload and homebrew files live in `C:\Mutant Shop` beside your games: `Payloads`, `Homebrews`
and `Game Mods`, each with a `PS4` and a `PS5` folder. The app creates them, and each console's
payload also carries the ones it can start on its own. **You do not have to fill them yourself:**
anything in the catalogue that its project publishes is downloaded from that project the first time
you ask for it, and the Leonida Menu (v0.6, with story mode for two players), which is released on
Discord only, comes with the app. A payload
of your own, the package of a homebrew the panel lists, or an update you downloaded yourself goes in with
**Payloads & Homebrews › Add files**, or by dropping it on the panel: an update goes on to the console like
one from GitHub, and a payload the app does not know gets a tile of its own. An update can also be put
into the `Updates` folder in `C:\Mutant Shop`: the Updates list offers it, and the app empties the folder
once it is on the PC and on the console. Anything else goes in by hand, each item in a folder of its own:
[SETUP.md](SETUP.md#12-your-folder-and-the-other-drives) has the layout.

If something will not connect, **Settings › Troubleshooting › Connection check** reads every link between
this PC, the internet and each console and says which one is broken.

---

## Updating

The app checks its own releases and offers them **in the Payloads & Homebrews panel**, on the PKG
MUTANT SHOP tile, exactly the way it offers a new ftpsrv or nanoDNS. The download is verified before
anything is replaced: the size must match, the marker must be present *inside* the bytes, and the
old file is kept as `.bak` until the new one is proven complete. On a console the Update finishes by
itself: the new build takes over at once when the console is idle, else as soon as it is, however long
that takes. A PS5 that updates itself with no PC on switches over once nothing is being installed or
copied; a PS4 with no PC on starts the new build the next time the app is started there.

**The Windows app updates itself**, including the exe it is running from: it fetches a new release in
the background, puts it in place and offers **Restart now** in the panel. It never closes the window
you are using unless you set `updates.auto_restart` to `true` in `config.json`;
`updates.self_update` set to `false` stops the background download.

Nothing needs configuring for this: the releases are public, so any device finds them. Not every
version is published — only the ones worth interrupting someone for.

---

## How installing actually works

1. **Install** is pressed on any device. The PC's queue claims the job — one running install per
   console.
2. The PC asks the console:
   `GET http://<console>:8710/api/engine/install-spawn?uri=http://<pc>:8710/library/<key>&name=…`
3. **On the PS5**, the ELF writes the request, writes its embedded `pms-installer.elf` into Payload
   Manager's own directory, and asks Payload Manager to **spawn** it.
4. `pms-installer.elf` — a *fresh process*, not injected code — calls
   `sceAppInstUtilInstallByPackage(uri)`, writes its verdict, and exits. From an injected payload
   the same call answers `0x80B2116F`; that is the whole reason for the separate process.
   **On the PS4** there is no spawn and no Payload Manager: the payload calls that console's own
   background-download service directly, from inside itself.
5. BGFT downloads the package from the PC with HTTP Range requests and installs it. The PC's byte
   counter on `/library/<key>` is the progress bar; for a PS5 package the console's own install record
   takes over as soon as there is one, up to the moment it says the install is finished.
6. **Done** means, on the PS5, `bgft.db` 1036 / 1026 *and* a full-size `app.pkg` on disk. The PS4
   keeps no such database: there the console watches its own package change — size and timestamp —
   which is the only test that can tell an update apart from the file that was already on disk.

Where a PKG lands is the console's own *Installation Location* setting; the app does not guess it.
PS5 **backups** take a different lane: the console copies the file to the drive you pick — staged as
`.part`, because ShadowMountPlus mounts the instant a file appears — and then mounts it.

---

## Architecture

```
   any browser (PC · phone · the console's own browser via its home-screen icon)
                     │  http://<pc>:8710   or   http://<console>:8710
      ┌──────────────┴───────────────────────────────────────────────────┐
      │  web/index.html — ONE self-contained ES5 page, embedded in ALL    │
      │  THREE artifacts. Served by a console, it re-points its API at    │
      │  the newest PC companion that announced itself.                   │
      └──────────────┬───────────────────────────────┬───────────────────┘
                     │ /api/*                        │ /api/*
   ┌─────────────────▼───────────────┐   ┌───────────▼──────────────────────────────┐
   │ PKG-MUTANT-SHOP.exe   (PC)      │   │ PKG-MUTANT-SHOP.elf      (PS5, :8710)     │
   │ companion/server.py             │   │ PKG-MUTANT-SHOP-PS4.elf  (PS4, :8710)     │
   │ • scans Mutant Shop, all drives │   │ ps5-app/onconsole/server.c                │
   │ • serves packages (HTTP Range)  │◄──┤ ps4-app/onconsole/server_ps4.c            │
   │ • install queue, one per console│   │ • serves the UI from its own disk         │
   │ • confirms via bgft.db          │   │ • spawns the installer per install         │
   │ • finds other PCs (federation)  │   │ • cheat / patch engine (both)              │
   │ • announces itself every 8 s    │   │ • home-screen icon, backups, payloads      │
   └─────────────────────────────────┘   └───────────────────────────────────────────┘
```

Deeper: **[ARCHITECTURE.md](ARCHITECTURE.md)**.

---

## Twenty-five languages

English, Spanish, Portuguese, French, German, Japanese, Arabic (RTL), Simplified Chinese,
Traditional Chinese, Hindi, Russian, Ukrainian, Italian, Korean, Turkish, Polish, Dutch, Czech,
Hungarian, Greek, Romanian, Swedish, Vietnamese, Indonesian and Thai. The page first opens in the
device's own language when it is one of these. English is built into the page; every other
language is a separate small file that only loads when it is picked, so adding languages costs the
console nothing. Every key is covered in every language, placeholders and line breaks are checked
string by string, and a build gate fails if any of that is not true. One page for TV, PC and phone; controller-navigable, with real focus rings —
the console browser has both a stick cursor and D-pad focus, so the page uses `:focus`, not
`:focus-visible`.

---

## Building

| Artifact | Command | Notes |
|---|---|---|
| `PKG-MUTANT-SHOP.exe` | `build_exe.cmd` | Runs from `companion/`. Every gate is fatal. |
| `PKG-MUTANT-SHOP.elf` | `bash ps5-app/onconsole/build-wsl.sh` | PS5 payload SDK, in WSL. |
| `PKG-MUTANT-SHOP-PS4.elf` | `bash ps4-app/build-all-wsl.sh` | **The whole chain.** The ELF carries the in-game helper and the home-screen app and installs both, so building only the ELF can ship old ones. |

Deploy a new PS5 build with `python companion/deploy.py elf`. Payload Manager resolves a load **by
basename, from its own directory**, so the registered file is the one that has to change.

Each console build needs its own SDK in WSL; the build scripts say which and where they expect it.
The PS5 SDK is fetched **once**, so it stays on whatever was current the day the machine was set up
— and that is what decides which console firmwares the build can run on:

```bash
bash ps5-app/update-sdk-wsl.sh --check   # firmwares yours knows, what upstream has, the difference
bash ps5-app/update-sdk-wsl.sh           # update it, keeping the old one
```

---

## Documentation

| | |
|---|---|
| [docs/FEATURES.md](docs/FEATURES.md) | The full feature list, by area. |
| [SETUP.md](SETUP.md) | The current runbook: PC side, console side, triage. |
| [CHANGELOG.md](CHANGELOG.md) | Every version, in full. |
| [docs/release-notes/](docs/release-notes/) | What changed in each published release, and what to download. |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the pieces fit together. |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Reporting something, and what a change has to pass. |
| [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) | Everything we ship that we did not write. |

---

## Licence and credits

**GPL-3.0** — see [LICENSE](LICENSE). Everything embedded that we did not write is credited in
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md), with its own licence.

The jailbreak, its loaders and the payloads in the panel are other people's work and stay theirs:
Payload Manager, ShadowMountPlus, GoldHEN, ftpsrv, nanoDNS, OnionHEN, PS4Mount and its PS4 port, the WebKit autoloader,
Itemzflow, RetroArch, PS4-Xplorer, Playden, OmniPad PS5, XCloud4, VCFG and HENkaku for PS4. The ones
that joined in 4.0.0:
[Android TV for PS4 and Android TV 16 for PS4](https://github.com/odiecay/android-tv-ps4),
[Apollo Save Tool](https://github.com/bucanero/apollo-ps4) for the PS4,
[BrowserPS5](https://github.com/ramalhoboss/BrowserPS5),
[GTA VI FPS Unlocker](https://github.com/HSgod/ps5-fpsunlocker-gta6),
[Kraken Mount](https://github.com/quer3q/kraken-mount),
[Kstuff-NG](https://github.com/EchoStretch/kstuff-ng),
[LPZ Framegen](https://github.com/Lilpez/LPZ-Framegen),
[NoUpdate](https://github.com/zerodayofficial/NoUpdate),
[OneFamily](https://github.com/ChiricoG/OneFamily),
[PC5](https://github.com/bornaradusin/PC5),
[PS Patch System](https://github.com/illusionyy/ps-patch-system),
[PS5 Bazzite Deck](https://github.com/VivaLaVent/ps5-bazzite-deck),
[ps4debug-NG](https://github.com/Pharaoh2k/ps4debug-NG),
[ps5debug-NG](https://github.com/Pharaoh2k/ps5debug-NG),
[ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg),
[PS5-Xplorer](https://pkg-zone.com/details/LAPY20011),
[PSBox Cloud Gaming](https://github.com/RafaelNGP/psbox-cloud-gaming) for the PS4,
[PSWloader](https://github.com/mr-Native/PSWloader),
[SwitchLauncher](https://github.com/kasobos67/SwitchLauncher),
[VI-Patch](https://github.com/ZiZc3/VI-Patch), [WinePS4](https://github.com/iHaiDeeZ/WinePS4) and the Leonida Menu by
AlexZero, goodfeelings and LeonidaVI, which comes with the app. This app replaces none of them, and the
injection lane on the PS4 is GoldHEN's, not ours.

Built by **XavyProd** — [YouTube](https://www.youtube.com/@XavyProd) · [walkthrough](https://youtu.be/Wa768pBs0j0)
