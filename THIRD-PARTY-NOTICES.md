# Third-party notices

PKG MUTANT SHOP is licensed under the **GNU General Public License, version 3** (the file `LICENSE`
in this repository is the licence text). The CHANGELOG committed the project to "GPLv3 with source"
at the point the cheat engine was derived from CheatRunner, and the on-console ELF redistributes a
GPL-3.0 program (ShadowMountPlus), so nothing less permissive would be possible anyway.

This file lists what the shipped artifacts carry or depend on that is not ours. It was first read out of
`ps5-app/onconsole/payload_bundle.h`, `cheat_bundle.h`/`gen_cheat_bundle.py`, `jb.c`,
`companion/PKG-MUTANT-SHOP.spec` and the files themselves on 2026-09-04, for 3.60.0, when
`PAYLOAD_BUNDLE_COUNT` was **2** (ShadowMountPlus and our own installer; nothing of Elf Arsenal is
embedded), and re-verified on 2026-09-30 for 3.87.0, after 3.84.0 added the Payloads & Homebrews panel.

**Re-verified 2026-12-30 for 4.0.4**, against both consoles' bundle headers (`payload_bundle.h`,
`payload_bundle_ps4.h`, `agent_bundle.h`, both `tile_bundle.h`), their `payload_versions.h`, the pins in
`tools/sync_payload_bins.py`, the exe's spec, the file list of the PS4 home-screen package, and each
project's own repository. The PS5 ELF's payload table has **13** rows (`PAYLOAD_BUNDLE_COUNT`): our
installer, eight third-party payloads for firmware 13.60 and below and four builds for 14.00 to 14.42 -
plus the Leonida Menu's empty translation, which is not a payload. The PS4 ELF carries **2**
(`PS4_PAYLOAD_BUNDLE_COUNT`). On the way there: 8 in the PS5 ELF at 3.87.0, 9 from 3.99.0 (PS4Mount),
10 from 4.0.0 (the Leonida Menu), four builds for 14.00 to 14.42 in 4.0.2, the Leonida Menu itself
moved to the exe in 4.0.3, and in 4.0.4 a newer build of seven of the eight for 13.60 and below
(PS4Mount stays at v0.8.0), with the version noted in each row and the one 4.0.1 to 4.0.3 carried
beside it.

Every payload is embedded **unmodified**, and `payload_versions.h` names the release each embedded file
is by its sha256. The PS5's rows are pinned to those builds in `tools/sync_payload_bins.py`, so a newer
file in a payloads folder replaces none of them; the builds new in 4.0.2 and 4.0.4 were each checked
against their release's published sha256 before they were carried. Only `ftpsrv` and ShadowMountPlus
are ever started without being asked. The homebrew **packages** are not embedded by anything - they are
copied, or downloaded from their own projects, to the console's own disk instead - so no homebrew's
licence is engaged by redistribution inside an artifact.

**Licences are as each project's own repository states them**, read from its licence file - or its
README, where it has no such file - on 2026-12-30. Where a project states none, none is claimed for it
here: it is its makers', and each of its files is passed on **unmodified**. Anyone redistributing this
build should read those projects' terms for themselves.

## Inside `PKG-MUTANT-SHOP.elf`

| Component | Origin | Licence | How it is used |
|---|---|---|---|
| **ShadowMountPlus** (`payloads/shadowmountplus.elf`; since 4.0.4 the release tagged 1.17beta13b, which calls itself 1.7beta13b - 1.7beta12 from 4.0.1 to 4.0.3) | drakmor - `github.com/drakmor/ShadowMountPlus` | GPL-3.0 (that repository's `LICENSE`) | Embedded unmodified (`.incbin`, `payload_bundle.h`), written to `/data/pkg-mutant-shop/payloads/shadowmountplus.elf` on every boot and **auto-started** by the ELF when nothing answers on `:10101`. It is what mounts PS5/PS4 backups. Its source is not in this repository; obtain it from the project above. The shape of the ShellCore power-flag read in `server.c` was also taken from its `src/sm_shellcore_flags.c` (see CHANGELOG). |
| **pms-installer.elf** (`payloads/pms-installer.elf`) | ours - `ps5-app/onconsole/installer_probe.c` + `jb.c` | GPL-3.0 | Our install engine: embedded, written to `/data/pldmgr/payloads/pms-installer/` and spawned by Payload Manager once per install. Never auto-started. |
| **`jb.c` / `jb.h`** (the credential-escalation helper linked into this ELF and into `pms-installer.elf`) | verbatim from **CheatRunner** by maj0r - `github.com/notmaj0r/CheatRunner`, `src/jb.c` | GPL-3.0 (that repository's `LICENSE`) | Raises the process credentials so the system installer accepts our request. The cheat engine in `server.c` is also derived from CheatRunner's - and the PS4 ELF carries the same engine, copied out of `server.c` into `cheat_core.h` - which is one reason this project is GPL-3.0 (CHANGELOG, "Licence"). The old CheatRunner tree on a console is read only to migrate cheats out of it. |
| **pms-tile.pkg** (`tile/pms-tile.pkg`, `tile_bundle.h`) | ours - `ps5-app/tile-pkg/` | GPL-3.0 | The dashboard tile package (title `PKGM00001`): its icon and its two backgrounds, built since 4.0.3 from `ps5-app/tile-pkg/src` with LibProsperoPKG, which is fetched for the build and is not in this repository (see the toolchain below). |
| **The cheat and patch library** (`assets/cheats`, packed by `gen_cheat_bundle.py` into `cheat_bundle.h` + `cheats.pack`: 5,569 files in 4.0.4 - json 1,994, shn 1,763, mc4 1,436, patches 376 - the same set the exe carries as `cheats-library.zip`; 7,022 in the 3.60.0 ELF) | most of the cheat files (json, shn, mc4) are from **GoldHEN's cheat repository** - `github.com/GoldHEN/GoldHEN_Cheat_Repository`, which on 2026-08-02 held the names of 1,873 of the 1,994 json, 1,699 of the 1,763 shn and 1,159 of the 1,436 mc4 files. The copy used here was taken that day from the `cheats/` folder of **TeeKay87/HEN-Cheats-Collection** - `github.com/TeeKay87/HEN-Cheats-Collection` - a collection that merges them with other sources. The patch files are from **PS-Game-Patch** - `github.com/illusionyy/PS-Game-Patch` - 328 of the 376 recording, in the comment after their XML declaration, that they were generated from its `patches/xml*` sources on 2026-07-12 | **GPL-3.0** (GoldHEN's cheat repository's `LICENSE`) for the files from it; **none stated** for the patch files and the rest: neither PS-Game-Patch nor HEN-Cheats-Collection has a licence file or names a licence in its README | Embedded and extracted to `/data/pkg-mutant-shop/cheats` on the console's first boot. See the note below on the files' own credits. |

### The payloads carried for the Payloads & Homebrews panel (3.84.0)

Embedded by `.incbin` (`payload_bundle.h` on the PS5, `payload_bundle_ps4.h` on the PS4), written to
`/data/pkg-mutant-shop/payloads` at boot, and started only by a press: of its own tile, or of the tile of one
that needs it (OnionHEN needs a kstuff). Only the one marked so, and ShadowMountPlus above, are auto-started.
Sources are the upstream projects; none is in this repository.

| Component | Origin | Licence | How it is used |
|---|---|---|---|
| **ftpsrv** (`ftpsrv-ps5.elf`, `ftpsrv-ps4.elf`; 1.16.2-ng in both since 4.0.4 - 1.16-ng-stable from 4.0.1 to 4.0.3) | drakmor's build, `github.com/drakmor/ftpsrv`, of John Törnblom's `github.com/ps5-payload-dev/ftpsrv` | GPL-3.0 (both repositories' `LICENSE`) | Embedded unmodified in both ELFs. **Auto-started on the PS5** when nothing holds `:2121`; never auto-started on the PS4, which has no loader that can be asked. |
| **nanodns** (`nanodns.elf`, `nanodns-ps4.elf`; 0.4a in both since 4.0.4 - 0.4 from 4.0.1 to 4.0.3) | drakmor - `github.com/drakmor/nanoDNS` | GPL-3.0 (that repository's `LICENSE`) | Embedded unmodified in both ELFs. Never auto-started: a DNS server is not something to start unasked. |
| **Kstuff-NG** (`kstuff.elf`, v1.05 since 4.0.4 - v1.04 from 4.0.1 to 4.0.3; v1.05 is the newest its makers tested on 13.60 and below; `payloads/kstuff-ng.elf` in this repository, since 4.0.0) | EchoStretch, Drakmor, ArkSama and Fuuko, as the payload itself names them - `github.com/EchoStretch/kstuff-ng` | GPL-3.0 (that repository's `LICENSE`) | Embedded unmodified in the PS5 ELF. **Never auto-started** - it is the jailbreak layer, and `payload_bundle.h` records why that is the user's call. Its source is at the project above. Up to 3.99.5 the PS5 ELF carried **kstuff-lite** (`github.com/EchoStretch/kstuff-lite`) in its place; this app still recognises its releases by their checksums. |
| **OnionHEN** (`onionhen.elf`, v1.0.0-beta10 since 4.0.4 - v1.0.0-beta2 from 4.0.1 to 4.0.3) | `github.com/aydencharles/onionHEN` | **none stated**: its repository has no licence file and its README names none | Embedded unmodified in the PS5 ELF. Never auto-started (jailbreak layer). |
| **Payload Manager** (`pldmgr.elf`, v0.6.7 since 4.0.4 - v0.6.5 from 4.0.1 to 4.0.3) | itsPLK - `github.com/itsPLK/ps5-payload-manager` | GPL-3.0 (that repository's `LICENSE`) | Embedded unmodified in the PS5 ELF. **Never auto-started**: it is the thing that starts payloads. Its Update puts a newer one into its own update folder, and the console switches to it when nothing is played, installed or copied. |
| **WebKit autoloader installer** (`webkit-autoloader-installer.elf`, v0.9.1 since 4.0.4 - v0.8.4 from 4.0.1 to 4.0.3) | itsPLK - `github.com/itsPLK/ps5-webkit-autoloader` | GPL-3.0 (that repository's `LICENSE`) | Embedded unmodified in the PS5 ELF. Never auto-started; its Update runs it once. |
| **PS4Mount** (`ps4mount.elf`, since 3.99.0; v0.8.0) | `github.com/gasb07/ps4mount` | GPL-3.0 (that repository's `LICENSE`) | Embedded unmodified in the PS5 ELF. **Never auto-started**: the PS5 must not go into rest mode while it runs, which is why its tile asks first. |
| **The builds for firmware 14.00 to 14.42** (`payloads/fw14/`, 4.0.2): **Kstuff-NG** v1.06 `kstuff-14xx.elf`, **ShadowMountPlus** 1.17beta13b, **ftpsrv** 1.16.2-ng and **nanoDNS** 0.4a | the same projects as the rows above - `github.com/EchoStretch/kstuff-ng`, `github.com/drakmor/ShadowMountPlus`, `github.com/drakmor/ftpsrv`, `github.com/drakmor/nanoDNS` | GPL-3.0 (each project's `LICENSE`) | Embedded unmodified in the PS5 ELF beside the rows above, each checked against its release's published sha256; a console on 14.00 to 14.42 writes and starts these and never the builds for 13.60 and below. Since 4.0.4 the ShadowMountPlus, ftpsrv and nanoDNS builds here are the same files as the rows above. ShadowMountPlus's is stored as raw deflate only to keep the ELF small, and unpacked to exactly its own bytes. ShadowMountPlus and ftpsrv start at boot there as they do below it; Kstuff-NG never. |
| **Leonida Menu**'s empty translation (`payloads/leonida/language.json`, v0.7.1 since 4.0.3) | AlexZero, goodfeelings and LeonidaVI - released on Discord, with no project page | **none stated by its makers** | The file the menu reads its texts from, embedded unmodified so a console makes it when a PC has put the menu there. **The menu itself** (the loader) was carried in the PS5 ELF from 4.0.0 to 4.0.2; since 4.0.3 only the exe carries it, with its documents and its Leonida Web Server. Never auto-started. See below. |

**The Leonida Menu is carried because it has no page to download it from.** Its makers release it on Discord and
name no licence in any of its files, so none is claimed for it here: it is theirs, and it is passed on
**unmodified** - the loader checks itself and refuses to run when it is not. Its documents credit the
OpenVI-CE GTA6-StringsDatabase, ahmed605 and ViceViewerVI for the names of vehicle parts (v0.5b),
PhialsBasement's gta6-mission-replay research for its Mission Replay (v0.6), and VI-Patch for the patches it
offers; it needs ps5debug-NG. The loader has libpng 1.6.43 (PNG Reference Library License v2) and zlib
(zlib License) compiled in, from v0.6 FFmpeg's decoders for its TV menu (LGPL, as the menu itself says), and from
v0.7.1 Lua 5.4.9 and Luau 0.748 for its plugin loader (both MIT; their notices are its `LUA_LICENSES.txt`, carried
beside it).
**The Leonida Web Server** (`LeonidaWebServer/`, a Node.js program of the same makers for a PC) is carried in
the exe beside it, unmodified, and is never started by this app or sent to a console; on its own first start
it downloads a headless browser engine into its folder, which this app neither carries nor runs. Its
settings and logs on the console are the menu's own: this app only puts its `language.json` in
`/data/leonida/lang/` when it is missing, adds the texts of a new version to it without touching what the
user has filled in, brings one from the place v0.5b read it (`/data/leonida/language.json`) into the new one,
makes the folders for the translation, the user's music and (v0.7.1) its Lua plugins, and takes the
`webrender.cfg` the user's own web server wrote to `/data/leonida/`.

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

The entries added in 4.0.3, and the nineteen added in 4.0.4 - the emulators PS5SX3, Crux2,
SwanStationPS5, OGBox, Mupen64Plus PS5, FBNeo PS5, YmirPS5, Mariachii and EglantinePS5, and VLC, Haul,
Web File Manager, OmniPad CE, ProsperoStore, RecompStore, nexHEN, PS5Upload, KBM-PS4 and a second
RPCS3 for PS4 - are the same: none is inside any artifact, and each is downloaded from its own
project's GitHub release by the person who asks for it. Where one needs a BIOS, a console's firmware or
keys, the catalogue asks for the user's own; this app carries none.

**Re-verified for 3.99.2**, which added a way for a PC that has never held that folder to get them:
each package is downloaded **from its own project's page** (a GitHub release, or the page the
catalogue names for it) to the PC that asked, checked against the size and sha256 that project
publishes, and only then sent to the console. That is a download by the user from the author, not a
redistribution by this project, and nothing is mirrored or cached anywhere but that user's own
folder.

One entry, `Internet Browser` (`MOUU12023`), has no project page to download from. The app can read
it from a `seed` folder kept **beside the exe** (`tools/sync_seed.py` stages it from a local payload
folder; `tools/ship.py` copies it beside the exe in the folder it ships to). That folder is **gitignored,
not inside any artifact, not in the release zip and not uploaded** - so the statement above still holds
for everything this project publishes. A copy of the app without that folder simply does not offer the
item.

### The cheat library - what is in it and whose work it is

Most of the cheat files come from GoldHEN's cheat repository, which is GPL-3.0; the patch files' source
and the collection the copy was taken from state no licence, so none is claimed for the rest. Every file
is passed on unmodified, and the credits the files carry are preserved unchanged inside the pack:

| Folder | Format | Credits, as the files carry them |
|---|---|---|
| `json/` (1,994) | JSON cheat files (`name`, `id`, `version`, `mods[]`) | the collection's authors; individual creators where the file names one |
| `shn/` (1,763) and `mc4/` (1,436 `.mc4`; the 706 `.mc4.xml` plaintexts beside them in this repository are not packed) | Trainer XML | the `Moder="..."` attribute names the author of each file (e.g. Talixme) |
| `patches/` (376) - and, in the repo but no longer packed, `xml/` (369), `xml_orbis/` (369), `xml_prospero/` (9), whose files are byte-identical copies of `patches/` | game patch XML (`<Patch><Metadata Author="...">`) | 328 of the 376 were generated from the **PS-Game-Patch** repository's `patches/xml*` sources (each of those records its origin and build time in the comment after its XML declaration). Every file's `Author=` names its patch authors - most often **illusion**, also TL431, Jao, stagvant, BestPig, Lance McDonald (manfightdragon), phrost1338, ZEROx, foxyhooligans, SuleMareVientu, Nenkai, TheMagicalBlob and others. |

Nothing in the library was modified; the app reads them and applies them to a running game with its
own engine.

## Inside `PKG-MUTANT-SHOP-PS4.elf`

| Component | Origin | Licence | How it is used |
|---|---|---|---|
| **ftpsrv** and **nanoDNS** for the PS4 (`payload_bundle_ps4.h`) | the projects in the table above | GPL-3.0 | Embedded unmodified; neither is started without a press. |
| **The cheat engine** (`cheat_core.h`) | ours, derived from CheatRunner's (see `jb.c` above) | GPL-3.0 | The PS5's engine, copied out of `ps5-app/onconsole/server.c` by `tools/ps4_sync_cheat_core.py`; both builds refuse a copy that has drifted. |
| **pms-agent.prx**, the in-game helper (`agent_bundle.h`) | ours - `ps4-app/plugin/` | GPL-3.0 | Built with the OpenOrbis toolchain and our own start-up code (`ps4-app/plugin/source/crt_prx.c`), against its stub libraries only. Written to the console, and listed for GoldHEN's plugin loader only for the titles the cheat library covers. |
| **The PS4 home-screen package** (`ps4-app/tile-pkg/IV0000-PKGM00001_00-PKGMUTANTSHOP001.pkg`, `tile_bundle.h`) | ours - `ps4-app/tile-pkg/` | GPL-3.0, except the three files in the next row | Its `eboot.bin` is ours (`ps4-app/tile-pkg/pms/main.c`), linked with the OpenOrbis toolchain's `crt1.o` and C library - OpenOrbis's fork of musl, `github.com/OpenOrbis/musl`, MIT (its `COPYRIGHT`). This ELF installs the package; the exe carries a copy too. |
| `sce_sys/about/right.sprx`, `sce_module/libc.prx` and `sce_module/libSceFios2.prx`, inside that package | Sony-provided files (as `ps4-app/tile-pkg/build-wsl.sh` notes), as the OpenOrbis PS4 Toolchain v0.5.4's `samples/hello_world` ships them (its README calls `sce_module` the package's dependency modules) | **none stated** by the toolchain for these files | The three files every PS4 application package carries beside its own, copied unmodified from the toolchain by `ps4-app/tile-pkg/build-wsl.sh`. They are not checked in on their own; they are inside the built package, which is. |
| **The BGFT declarations** (`bgft.h`) | the OpenOrbis PS4 Toolchain's `include/orbis/Bgft.h` and `_types/bgft.h`, which in turn come from flatz's stub-library work - `github.com/OpenOrbis/OpenOrbis-PS4-Toolchain` | GPL-3.0 (that repository's `LICENSE`) | Copied rather than inferred, so no signature of the console's background-download service is guessed. |
| **GoldHEN's SDK interface** (in `server_ps4.c`: its system-call stub and the command numbers and structures of its `include/GoldHEN.h`, verbatim) | the **GoldHEN Plugins SDK** - `github.com/GoldHEN/GoldHEN_Plugins_SDK`, `source/Syscall.c` and `include/GoldHEN.h` | MIT (that repository's `LICENSE`) | Used only by the payload's diagnostic routes. GoldHEN itself is not shipped: it is the console's own jailbreak. |

## Inside `PKG-MUTANT-SHOP.exe`

| Component | Licence | Notes |
|---|---|---|
| **Python 3** (the interpreter and standard library, frozen into the exe) | PSF License Version 2 | the companion is stdlib Python. The Windows build of Python carries parts of other projects - OpenSSL, libffi, bzip2 and Microsoft's distributable runtime code among them - under the terms its own `LICENSE.txt` reproduces; SQLite, which the companion reads the consoles' databases with, is in the public domain |
| **PyInstaller** bootloader (the exe's launcher stub) and the run-time files it embeds | GPL-2.0-or-later **with the bootloader exception** that permits distributing an executable built with it under any licence; its run-time hooks and modules are Apache-2.0 (PyInstaller's `COPYING.txt`) | pinned to 6.21.0 in `build_exe.cmd` |
| **Pillow** | MIT-CMU (Pillow's `LICENSE`) | box-art thumbnails (WebP) and the tray icon; the companion runs without it. Its Windows build has the image libraries it is made with linked in - libjpeg-turbo, libpng, zlib-ng, libwebp, FreeType, HarfBuzz and others - each under the licence Pillow's own `LICENSE` file reproduces |
| **pystray** | LGPL-3.0 | the system-tray icon, imported only if present at build time; the companion runs without it |
| **Leonida Menu** v0.7.1 (`carried/PS5/`; v0.6 up to 4.0.2) | none stated by its makers (Lua and Luau inside it: MIT, `LUA_LICENSES.txt`) | the release's files, unmodified: the loader, `language.json`, `README.txt`, `CHANGELOG.txt`, `CONFIG.md`, `TRANSLATING.md`, `XML_COMMUNITY.md`, `XML_TELEPORTS.md`, `LUA_LICENSES.txt` and the Leonida Web Server (`LeonidaWebServer/`: `server.mjs`, `codec.mjs`, three start scripts and its README). Since 4.0.3 the exe is the only artifact that carries the loader. Put into the user's own folder, and the loader and `language.json` from there onto a PS5, with no network |
| **certifi** (`certifi/cacert.pem`, Mozilla's list of certificate authorities) | MPL-2.0 | read by `companion/netlane.py` in addition to the Windows certificate store, so HTTPS works on a PC whose store has not yet fetched the root a site uses. The file is carried unmodified; `companion/PKG-MUTANT-SHOP.spec` refuses to build without it |
| **The PS4 payload and the PS4 home-screen package** (`ps4-elf/`, `ps4-tile/`) | as listed under `PKG-MUTANT-SHOP-PS4.elf` above | carried so a PC can start a PS4's shop and put its icon on the home screen. The PS5's ELF is not carried |
| **The cheat and patch library** (`cheats-pack/cheats-library.zip`) | GPL-3.0 for the files from GoldHEN's cheat repository, none stated for the rest (see the cheat library above) | the same 5,569 files as the PS5 ELF's, packed by `tools/pack_cheats.py`, for a PS4 that takes its cheats from this PC |

`numpy` is deliberately excluded from the exe (`PKG-MUTANT-SHOP.spec`, `excludes`); nothing imports it.

## Inside the page (`web/`, in all three artifacts)

| Component | Licence | Notes |
|---|---|---|
| **Octicons** `mark-github` (16 px) by GitHub - `github.com/primer/octicons` | MIT | the GitHub mark on the header's release-notes button, in that panel and in the phone's menu (4.0.4): its path, unmodified, drawn as an inline SVG |

The QR code the release-notes panel shows on a television (`web/assets/github-qr.svg`) is computed by
`tools/gen_github_qr.py` with **segno** (BSD-3-Clause) when the file is made; the SVG is written by that script and
nothing of segno is shipped.

## Toolchain (needed to build; what of it is linked into an artifact is said in its row)

| Component | Licence | Notes |
|---|---|---|
| **ps5-payload-dev SDK** (`~/sdk/ps5-payload-sdk`) by John Törnblom | GPL-3.0-or-later (its README: GPLv3+, BSD for its FreeBSD headers; each header: "either version 3, or (at your option) any later version") | headers, crt and libraries the PS5 ELF and `pms-installer.elf` are compiled and linked against; fetched by `ps5-app/payload/build-wsl.sh`, and given upstream's newer `crt1.o` by `ps5-app/update-sdk-wsl.sh` when that knows more firmwares (4.0.2) |
| **ps4-payload-dev SDK** (`~/sdk/ps4-payload-sdk`) by John Törnblom | GPL-3.0-or-later (its README: GPLv3+, BSD for its FreeBSD headers) | headers, crt and libraries the PS4 ELF is compiled and linked against; cloned by `ps4-app/onconsole/build-wsl.sh`, which applies `sdk-goldhen.patch.py` to its crt so a payload runs under GoldHEN |
| **OpenOrbis PS4 Toolchain** v0.5.4 - `github.com/OpenOrbis/OpenOrbis-PS4-Toolchain` | GPL-3.0 (that repository's `LICENSE`); its LLVM binaries Apache-2.0, as its README says | builds the PS4 home-screen package and the in-game helper; fetched by `ps4-app/tile-pkg/build-wsl.sh`. What of it is inside the package is in the rows above |
| **LibProsperoPKG** v3.0 by SvenGDK - `github.com/SvenGDK/LibProsperoPKG` | GPL-3.0 (that repository's `LICENSE`) | builds and validates the PS5 home-screen tile (`ps5-app/tile-pkg/tool`, 4.0.3); fetched for that build, not in this repository |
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
