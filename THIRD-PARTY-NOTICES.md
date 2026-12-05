# Third-party notices

PKG MUTANT SHOP is licensed under the **GNU General Public License, version 3** (the file `LICENSE`
in this repository is the licence text). The CHANGELOG committed the project to "GPLv3 with source"
at the point the cheat engine was derived from CheatRunner, and the on-console ELF redistributes a
GPL-3.0 program (ShadowMountPlus), so nothing less permissive would be possible anyway.

This file lists what the shipped artifacts carry or depend on that is not ours, read out of
`ps5-app/onconsole/payload_bundle.h`, `cheat_bundle.h`/`gen_cheat_bundle.py`, `jb.c`,
`companion/PKG-MUTANT-SHOP.spec` and the files themselves on 2026-09-04. Verified as part of
3.60.0: `PAYLOAD_BUNDLE_COUNT` was **2** (ShadowMountPlus and our own installer). Nothing of Elf Arsenal
is embedded.

**Re-verified 2026-09-30 for 3.87.0**, which added the Payloads & Homebrews panel: the PS5 ELF now
carries **8** payloads and the PS4 ELF **2**, listed below (**9** in the PS5 ELF since 3.99.0, which adds PS4Mount,
and **10** since 4.0.0, which adds the Leonida Menu). They are embedded **unmodified** and
byte-identical to the copies in the local payload folder, refreshed by `tools/sync_payload_bins.py`, and only
`ftpsrv` and ShadowMountPlus are ever started without being asked. The homebrew **packages** are not
embedded by anything - they are 264 MB and are copied to the console's own disk instead - so no
homebrew's licence is engaged by redistribution inside an artifact.

## Inside `PKG-MUTANT-SHOP.elf`

| Component | Origin | Licence | How it is used |
|---|---|---|---|
| **ShadowMountPlus** (`payloads/shadowmountplus.elf`) | drakmor - `github.com/drakmor/ShadowMountPlus` | GPL-3.0 | Embedded unmodified (`.incbin`, `payload_bundle.h`), written to `/data/pkg-mutant-shop/payloads/shadowmountplus.elf` on every boot and **auto-started** by the ELF when nothing answers on `:10101`. It is what mounts PS5/PS4 backups. Its source is not in this repository; obtain it from the project above. The shape of the ShellCore power-flag read in `server.c` was also taken from its `src/sm_shellcore_flags.c` (see CHANGELOG). |
| **pms-installer.elf** (`payloads/pms-installer.elf`) | ours - `ps5-app/onconsole/installer_probe.c` + `jb.c` | GPL-3.0 | Our install engine: embedded, written to `/data/pldmgr/payloads/pms-installer/` and spawned by Payload Manager once per install. Never auto-started. |
| **`jb.c` / `jb.h`** (the credential-escalation helper linked into both ELFs) | verbatim from **CheatRunner** by maj0r - `github.com/notmaj0r/CheatRunner`, `src/jb.c` | GPL-3.0 | Raises the process credentials so the system installer accepts our request. The cheat engine in `server.c` is also derived from CheatRunner's, which is one reason this project is GPL-3.0 (CHANGELOG, "Licence"). The old CheatRunner tree on a console is read only to migrate cheats out of it. |
| **pms-tile.pkg** (`tile/pms-tile.pkg`, `tile_bundle.h`) | ours - `ps5-app/tile-pkg/` | GPL-3.0 | The dashboard tile package (title `PKGM00001`). Built with LibProsperoPkg, which is not in this repository; the checked-in binary is currently the only copy. |
| **The cheat and patch library** (`assets/cheats`, packed by `gen_cheat_bundle.py` into `cheat_bundle.h` + `cheats.pack`; 7,022 files in the 3.60.0 ELF, fewer once the packer's `json`/`mc4`/`shn`/`patches`-only list is rebuilt) | copied from **TeeKay87/HEN-Cheats-Collection** - `github.com/TeeKay87/HEN-Cheats-Collection` (the folder `mods-cheats-patches-others`; the copy used here was taken 2026-08-02 and the patch archive inside it was built 2026-07-12) | **GPL-3.0** (that repository's `LICENSE`, the same text as ours) | Embedded and extracted to `/data/pkg-mutant-shop/cheats` on the console's first boot. See the note below on the files' own credits. |

### The payloads carried for the Payloads & Homebrews panel (3.84.0)

Embedded by `.incbin` (`payload_bundle.h` on the PS5, `payload_bundle_ps4.h` on the PS4), written to
`/data/pkg-mutant-shop/payloads` at boot, and started only by a press: of its own tile, or of the tile of one
that needs it (OnionHEN needs a kstuff). Only the one marked so, and ShadowMountPlus above, are auto-started.
Sources are the upstream projects; none is in this repository.

| Component | Origin | Licence | How it is used |
|---|---|---|---|
| **ftpsrv** (`ftpsrv-ps5.elf`, `ftpsrv-ps4.elf`) | drakmor's build, `github.com/drakmor/ftpsrv`, of John Törnblom's `github.com/ps5-payload-dev/ftpsrv` | GPL-3.0 | Embedded unmodified in both ELFs. **Auto-started on the PS5** when nothing holds `:2121`; never auto-started on the PS4, which has no loader that can be asked. |
| **nanodns** (`nanodns.elf`, `nanodns-ps4.elf`) | drakmor - `github.com/drakmor/nanoDNS` | GPL-3.0 | Embedded unmodified in both ELFs. Never auto-started: a DNS server is not something to start unasked. |
| **Kstuff-NG** (`kstuff.elf`, v1.04 since 4.0.1; `payloads/kstuff-ng.elf` in this repository, since 4.0.0) | EchoStretch, Drakmor, ArkSama and Fuuko, as the payload itself names them - `github.com/EchoStretch/kstuff-ng` | GPL-3.0 (that repository's `LICENSE`) | Embedded unmodified in the PS5 ELF. **Never auto-started** - it is the jailbreak layer, and `payload_bundle.h` records why that is the user's call. Its source is at the project above. Up to 3.99.5 the PS5 ELF carried **kstuff-lite** (`github.com/EchoStretch/kstuff-lite`) in its place; this app still recognises its releases by their checksums. |
| **OnionHEN** (`onionhen.elf`) | `github.com/aydencharles/onionHEN` | see upstream | Embedded unmodified. Never auto-started (jailbreak layer). |
| **Payload Manager** (`pldmgr.elf`) | itsPLK - `github.com/itsPLK/ps5-payload-manager` | see upstream | Embedded unmodified. **Never auto-started**: it is the thing that starts payloads. Its Update puts a newer one into its own update folder, and the console switches to it when nothing is played, installed or copied. |
| **WebKit autoloader installer** (`webkit-autoloader-installer.elf`) | itsPLK - `github.com/itsPLK/ps5-webkit-autoloader` | see upstream | Embedded unmodified. Never auto-started; its Update runs it once. |
| **PS4Mount** (`ps4mount.elf`, 3.99.0) | `github.com/gasb07/ps4mount` | see upstream | Embedded unmodified in the PS5 ELF. **Never auto-started**: the PS5 must not go into rest mode while it runs, which is why its tile asks first. |
| **Leonida Menu** v0.6 (`leonidaloader.elf` and its `language.json`; 4.0.0, v0.6 since 4.0.1) | AlexZero, goodfeelings and LeonidaVI - released on Discord, with no project page | **none stated by its makers** | Carried in the PS5 ELF (the loader as raw deflate, unpacked to exactly its own bytes) **and, with its documents and its Leonida Web Server, in the exe**. Never auto-started. See below. |

**The Leonida Menu is carried because it has no page to download it from.** Its makers release it on Discord and
name no licence in any of its files, so none is claimed for it here: it is theirs, and it is passed on
**unmodified** - the loader checks itself and refuses to run when it is not. Its documents credit the
OpenVI-CE GTA6-StringsDatabase, ahmed605 and ViceViewerVI for the names of vehicle parts (v0.5b),
PhialsBasement's gta6-mission-replay research for its Mission Replay (v0.6), and VI-Patch for the patches it
offers; it needs ps5debug-NG. The loader has libpng 1.6.43 (PNG Reference Library License v2) and zlib
(zlib License) compiled in, and from v0.6 FFmpeg's decoders for its TV menu (LGPL, as the menu itself says).
**The Leonida Web Server** (`LeonidaWebServer/`, a Node.js program of the same makers for a PC) is carried in
the exe beside it, unmodified, and is never started by this app or sent to a console; on its own first start
it downloads a headless browser engine into its folder, which this app neither carries nor runs. Its
settings and logs on the console are the menu's own: this app only puts its `language.json` in
`/data/leonida/lang/` when it is missing, adds the texts of a new version to it without touching what the
user has filled in, brings one from the place v0.5b read it (`/data/leonida/language.json`) into the new one,
makes the folders for the translation and the user's music, and takes the `webrender.cfg` the user's own web
server wrote to `/data/leonida/`.

**Licences marked "see upstream"** are recorded that way deliberately rather than guessed: those
projects' terms were not read as part of this release, and writing a licence name we have not
verified into this file would be worse than saying so. Anyone redistributing this build should check
them. All of them are redistributed unmodified and in full, which is the form every common licence is
most permissive about.

### The homebrew packages - NOT redistributed

`Itemzflow` (`ITEM00001`), `PS4-Xplorer` (`LAPY20009`), `Internet Browser` (`MOUU12023`) and
`RetroArch` (`PPSA99169`) are **not inside any artifact**. The catalogue names
them, and the bytes are copied from the user's own folder to their own console. Nothing about them
is distributed by this project.

The same is true of every emulator the catalogue lists, and of the six added in 3.99.2:
`Resonance` (`DCST00001`), `PS4SX2` (`PCSX20007`), `RPCS3 for PS4` (`RPCS30010`), `RArch`
(`BGEN00070`) and its cores (`BGEN00071`) on the PS4, and `PSFlyCast` (`PPSA99247`) on the PS5 -
and of the three added in 3.99.3: `M33` (`MRCH00033`, GPL-2.0-or-later, from PPSSPP) on the PS4,
and `MihawkOS` (`PPSA99170`, GPL-3.0-or-later) and the `PS5 Linux loader` (GPL-3.0) on the PS5.
Each is fetched from its own project's GitHub release by the person who asked for it. None of them
ships a game, a BIOS, console firmware or a decryption key, and neither does this app: `RPCS3 for
PS4` needs the PS3's own firmware, which only Sony distributes, and the catalogue therefore names
Sony's page and nothing else.

**Re-verified for 3.99.2**, which added a way for a PC that has never held that folder to get them:
each package is downloaded **from its own project's page** (a GitHub release, or the page the
catalogue names for it) to the PC that asked, checked against the size and sha256 that project
publishes, and only then sent to the console. That is a download by the user from the author, not a
redistribution by this project, and nothing is mirrored or cached anywhere but that user's own
folder.

One entry, `Internet Browser` (`MOUU12023`), has no project page to download from. The app can read
it from a `seed` folder kept **beside the exe** (`tools/sync_seed.py` stages it from a local payload
folder; `tools/ship.py` copies it beside the exe it deploys to `Desktop/PKG MUTANT SHOP`). That folder is **gitignored, not inside
any artifact, not in the release zip and not uploaded** - so the statement above still holds for
everything this project publishes. A copy of the app without that folder simply does not offer the
item.

### The cheat library - what is in it and whose work it is

The collection's `LICENSE` file was not copied into `assets/cheats` (and `gen_cheat_bundle.py`
would skip it by its `SKIP_NAMES` if it were), so the licence is recorded here: GPL-3.0, the GNU
General Public License version 3 exactly as in this repository's `LICENSE`. The files carry their
own credits, which are preserved unchanged inside the pack:

| Folder | Format | Credits, as the files carry them |
|---|---|---|
| `json/` (1,994) | JSON cheat files (`name`, `id`, `version`, `mods[]`) | the collection's authors; individual creators where the file names one |
| `shn/` (1,763) and `mc4/` (2,142, `.mc4` plus their `.mc4.xml` plaintexts) | Trainer XML | the `Moder="..."` attribute names the author of each file (e.g. Talixme) |
| `patches/` (376) - and, in the repo but no longer packed, `xml/` (369), `xml_orbis/` (369), `xml_prospero/` (9), whose files are byte-identical copies of `patches/` | game patch XML (`<Patch><Metadata Author="...">`) | generated from the **PS-Game-Patch** repository's `patches/xml*` sources (each file's first line records its origin and build time). `Author=` names the patch authors - most often **illusion**, also TL431, Jao, stagvant, BestPig, Lance McDonald (manfightdragon), phrost1338, ZEROx, foxyhooligans, SuleMareVientu, Nenkai, TheMagicalBlob and others. |

Nothing in the library was modified; the app reads them and applies them to a running game with its
own engine.

## Inside `PKG-MUTANT-SHOP.exe`

| Component | Licence | Notes |
|---|---|---|
| **Python 3** (the interpreter and standard library, frozen into the exe) | PSF License Version 2 | the companion is stdlib Python |
| **PyInstaller** bootloader (the exe's launcher stub) | GPL-2.0-or-later **with the bootloader exception** that permits distributing an executable built with it under any licence | pinned to 6.21.0 in `build_exe.cmd` |
| **Pillow** | HPND / MIT-CMU (Pillow's open-source licence) | box-art thumbnails (WebP) and the tray icon; the companion runs without it |
| **pystray** | LGPL-3.0 | the system-tray icon, imported only if present at build time; the companion runs without it |
| **Leonida Menu** v0.6 (`carried/PS5/`) | none stated by its makers | the release's files, unmodified: the loader, `language.json`, `README.txt`, `CHANGELOG.txt`, `CONFIG.md`, `TRANSLATING.md`, `XML_COMMUNITY.md` and the Leonida Web Server (`LeonidaWebServer/`: `server.mjs`, `codec.mjs`, three start scripts and its README). Put into the user's own folder, and the loader and `language.json` from there onto a PS5, with no network |
| **certifi** (`certifi/cacert.pem`, Mozilla's list of certificate authorities) | MPL-2.0 | read by `companion/netlane.py` in addition to the Windows certificate store, so HTTPS works on a PC whose store has not yet fetched the root a site uses. The file is carried unmodified; `companion/PKG-MUTANT-SHOP.spec` refuses to build without it |

`numpy` is deliberately excluded from the exe (`PKG-MUTANT-SHOP.spec`, `excludes`); nothing imports it.

## Toolchain (not shipped, needed to build the ELF)

| Component | Licence | Notes |
|---|---|---|
| **ps5-payload-dev SDK** (`~/sdk/ps5-payload-sdk`) by John Törnblom | GPL-3.0-or-later (each header: "either version 3, or (at your option) any later version") | headers, crt and libraries the ELF is compiled and linked against; fetched by `ps5-app/payload/build-wsl.sh` |
| **clang 18** (`~/clang18`, Ubuntu packages, `prospero-clang` wrapper from the SDK) | Apache-2.0 with LLVM exception | the compiler |

## What is NOT shipped, and why it is mentioned

- **Homebrew enablers other than OnionHEN** - none is embedded, and none is in this repository. The GPLv3
  source of one was read to understand why an install call fails from an injected process (see
  `installer_probe.c`); no code from it is used. `server.c`'s rest-mode list names such *processes* only,
  to stand down a copy the user has started themselves.
- **Elf Arsenal** - not bundled, not started, not spoken to. Its GPLv3 source was read for the
  install mechanism only (CHANGELOG); no code from it is used.
- **Game Compressor** (juma-sayeh) - the `.ffpfsc` backups it produces are recognised by the backup
  lane; nothing of it is shipped.
- **Y2JB** - the user's own jailbreak; not bundled, not started, not spoken to.

Payload Manager and Kstuff-NG are not in this list: `ps5-app/onconsole/payload_bundle.h` links both into the
shipped PS5 ELF, so they are redistributed under their own licences and credited in the table above. Neither is
ever auto-started: the app requires Payload Manager to be running already, and starting a kstuff is the user's
call.
