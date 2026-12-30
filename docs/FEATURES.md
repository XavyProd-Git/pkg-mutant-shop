# Features

Everything the app does, by area. The numbers and the limits in here came off real hardware.

Legend: **PS5** · **PS4** · **PC** — where the feature lives. "Both" means both consoles.

---

## The library

* **Real metadata, real art.** Titles, versions, sizes and region come out of each package's own
  header — `param.sfo` in a PS4 package, `param.json` in a PS5 one — and the cards use the package's
  own `icon0.png`. Whether it is the game, an update or an add-on is what the package says, not what
  its file is called. Nothing is scraped; a file name is only used when a header cannot be read. *(PC)*
* **A package and the game it installed are one card**, for PS5 packages as for PS4 ones, with the
  right platform, cover and state. When a title has both a package and a backup that mounts, its panel
  offers the two: **Install PKG** and **Mount backup**. *(PC)*
* **One folder for everything, on any drive.** `C:\Mutant Shop` holds `Games`, `Game Mods`, `Homebrews`
  and `Payloads`, and a folder with that name at the top of any other disk or USB drive is read too.
  **Settings › Your games › Drives** makes it, or switches a drive off. The same game on two drives is
  one card, and a drive that comes back under another letter is the same drive. Network drives and
  folders kept by a cloud service are never searched, because a transfer from them is only as fast as
  they are. *(PC)*
* **Package names that work and that you can read.** A name the console cannot fetch becomes
  `Title-TITLEID.pkg` from the package's header, and a name without its id gets the id added. A file
  being sent or installed, one part of a set and a package that cannot be read are never renamed. *(PC)*
* **What is not a game is not a card.** Game files put in `C:\Mutant Shop` itself instead of in
  `Games\PS4` or `Games\PS5` get one line that says where they go. An archive in the games folders is
  never a card either, and no message asks you to unpack it. *(PC)*
* **Grouped by game, not by file.** Base game, updates, DLC and add-ons collapse into one title, so
  a game with six files is one card with six rows. *(all)*
* **Install state from the console**, read live. On the PS5 that is `bgft.db` plus a full-size
  `app.pkg` on disk; the PS4 keeps no `bgft.db`, so there the title's own data on disk decides. A row
  in `app.db` alone is never treated as proof on either — it survives a database reset and once
  produced 53 phantom "installed" titles. *(all)*
* **Every drive, with free space** — internal, extended storage, and each USB — for every console at
  once, plus every PC in the fleet. A console that misses a look keeps its drives on the bar for a
  minute. *(all)*
* **Search, filters and sort**: installed / not installed / has an update / add-ons, by platform; sorted
  by name, size (biggest first), platform or format — PKG, FFPFSC, FFPFS, FFPKG, EXFAT, folder, then
  installed apps, each card saying its format while that sort is chosen — and the sort is remembered on
  each device. One alphabetical order in the library, the payload panel and its updates, accents and
  digits included. *(all)*
* **Twenty-five languages**, RTL included, with a build gate that fails when one language is missing a
  key the app uses. *(all)*
* **A phone layout that is an app, not a squeezed desktop.** One slim bar at the top, the library
  scrolling as one page (so the browser's toolbars fold away), and a tab bar at the thumb: Library,
  Queue, Payloads, Send, Settings. Every section is a full page above the tabs; the install queue
  is a sheet with its whole header; the four header controls that do not need a permanent place
  (Mutant Hub, the release notes and the queue's two tidying buttons) live behind ⋯. Safe areas,
  notches and the home indicator are respected, portrait and landscape, from 320px up; **Add to Home
  Screen** opens it full-screen on iPhone and Android. *(phone)*
* **Send from this device.** Pick files or a whole folder on a phone and send them straight to a
  console over the LAN with a progress bar, PC or no PC. Every file is read before it is sent: a
  package's own header says which game, which console, game / update / DLC and which version, so a
  PS5 package is refused for a PS4, an update whose game is not on that console is stopped, a game
  already installed at that version is skipped and a package cut short is caught. Then it goes where
  it belongs on that console: a package is installed from where it lands, one at a time; a PS5 backup
  goes to the drive its backup service watches; a payload into Payload Manager (PS5) or the payload
  folder (PS4); a cheat file into the cheat inbox; a homebrew `.zip` is unpacked by the PS5 itself;
  a disc image to the folder of an installed emulator that reads it, with the other files of its set;
  anything else to the folder named. What is of no use on a console as it is stays on the device, with
  the reason in one sentence. The console is asked first whether the drive is there and has room, and
  a broken transfer resumes from where it stopped. Each transfer is a row in the install queue and can
  be stopped there. *(phone, any browser)*
* **Settings in ten sections** - Your consoles, Your games, Installing, Power & helpers, Cheats &
  mods, Devices & sources, Language, Mutant Hub, Troubleshooting, About - one at a time, with a
  one-line summary under each name. A list beside the page on a PC or a TV, the list as the first page
  on a phone. Every control saves itself the moment it changes, and only that one value is sent; a
  console's address is checked before it is kept, an address another console's card already has is
  refused, and a console is only ever removed by emptying its address on purpose - a console removed
  that way is not brought back by a search or by another PC. Each console has a card of its own, two
  PS5s included, with its live state, a test, and how to open the app on its TV; **Find a console on
  this network** says when a console it finds is set up already, and offers **Add as another PS5** rather
  than replacing the one there. **Rescan the library** is in Your games and **Stop all homebrew now**
  in Power & helpers. On a page served by a console, the settings that belong to a PC are shown and
  explained, not offered. *(all)*
* **Mutant Hub** - this console (its name, the address to open the app from a phone or a PC, its
  firmware and the app's version), its drives with their free space, what is downloading, on its way or
  installing with how far it got, how fast it moves and how long is left (and, for a row that stopped,
  why), Quick launch, what else is running, the PCs and the other consoles, and the games with the
  updates that wait for them - each fact once. Quick launch holds up to eight payloads, each started
  with one press and every check its tile makes; a press made before the console has answered is made
  once it does, and a payload that cannot start on this console stays in its place, dimmed, with the
  reason. The Updates button beside its X opens the Updates list of Payloads & Homebrews. Its gear
  moves, widens, hides and brings back each widget, and Reset layout puts them back; **Settings ›
  Mutant Hub** has the same choices, the quick-launch picker and a switch to open it when the app
  starts (off unless it is switched on), all kept on each device. It opens when asked: its header
  button, the phone's ⋯ menu, or `#hub` at the end of the address; the D-pad and Circle work it on a
  TV, and it never scrolls there. *(all)*
* **A quick menu on every game.** Right-click a tile, press and hold it on a phone, or use the ⋯ on
  it: install, queue (or take it out of the queue), the console and the drive, the panel's own extra
  actions, mods and patches, or the full panel - without opening it. It makes the panel's own
  decisions through the panel's own functions, so the two cannot disagree, and nothing it does is
  aimed at the last game whose panel was open. A sheet along the bottom on a phone; off in
  **Settings › Your games** for anyone who wants the browser's menu back. *(all)*

## Files, and what happens to each

Every file is recognised by its first bytes, then by its structure, and by its name only when the
bytes say nothing. The PC, the page and the consoles are held to one table of cases, so they agree.

| File | What the app does |
|---|---|
| PS4 package (`.pkg`, and `.fpkg` when it is one) | installs it, on a PS4 or a PS5: the game first, then updates, then DLC |
| PS5 package | installs it on a PS5; a PS4 is never offered it. An update that is a package of its own is listed under its game and installs like one |
| a split PS5 package | listed as one; merge the parts first |
| `.ffpfsc`, `.ffpfs`, `.ffpkg`, `.exfat` image, or a game folder | copied to the PS5 and mounted. An image is checked first, so one that is empty or really another kind of file is stopped |
| `.elf` payload | sent and started: through Payload Manager on a PS5, GoldHEN on a PS4. One for another machine is refused |
| `.bin` payload | put on the PS4, and started when its content is known. An unknown raw payload is never run |
| plugin (`.prx`, `.sprx`), signed program | stays on the PC: it belongs inside an app or a plugin folder |
| cheat or patch (`.json`, `.shn`, `.mc4`, `.xml`) | goes to the console's cheat inbox. Any other JSON is left alone |
| disc image for an emulator (ISO, CHD, CSO, RVZ, GDI, BIN with its CUE and others) | goes to the folder that emulator reads, when it is installed |
| an installation disc or a raw disk image | stays on the PC: it is written to a USB drive there |
| `.zip` of a homebrew app | unpacked into an app folder |
| `.7z`, `.rar`, split and other archives | stay on the PC: unpack them there first |
| `.lua`, `.js`, `.jar` for a loader | stay on the PC: send them with that loader's own tool |
| `.ini` and other settings, `.txt` notes, saves | stay on the PC; a console's own settings are never overwritten |
| a Windows program, PlayStation system software | never sent |

A FAT32 drive is marked as one, and Send refuses a file over 4 GB for it before anything is sent.

## Installing

* **The console installs it.** Every package goes through Sony's own installer (BGFT), which fetches
  the bytes from the PC over HTTP Range. The PC never pushes a game over FTP. *(both)*
* **The console fetches backups too, at the speed of the cable.** A backup is handed to the console
  as a URL on the PC that holds it, and the console pulls it with its own downloader — one hop, from
  whichever machine has the bytes. Measured on gigabit ethernet: **111.7 MB/s sustained (894
  Mbit/s)**, so a 35 GB game lands and mounts in a little over two minutes and a 112 GB one takes
  about seventeen. The PC pushes only for a game stored as a folder, or to a console whose payload
  is too old to be asked. *(both)*
* **A spawned process, not injected code.** `sceAppInstUtilInstallByPackage` answers `0x80B2116F`
  from a payload injected into a hijacked host, and succeeds from a freshly spawned one — so the app
  ships its own tiny installer and has Payload Manager spawn it per install. *(PS5)*
* **One install per console, claimed atomically.** The queue hands out a token, not a flag, so two
  devices pressing Install at the same moment cannot both win. *(PC)*
* **A verdict that is checked both ways.** "Console rejected this package" is not believed without a
  `bgft.db` row, and neither is "it worked" — the app has been wrong in both directions and now
  reads the databases that actually decide. *(all)*
* **Integrity before hand-off**, and an out-of-space refusal only when a package fits on *no* drive
  — where it lands is the console's own *Installation Location* setting and the app does not guess
  it. *(PC)*
* **Progress you can trust**: the byte counter on the file being served is the progress bar, because
  it is the same bytes the console is reading. For a PS5 package the console's own download record
  takes over as soon as there is one, up to the moment it says the install is finished.
* **One row per item in the Queue.** A download and its copy to the console are one row - also when it
  goes to two consoles - with one short bar in as many parts as it has steps (download, unpack, extra
  files, copy to each console, install) and the percent beside it. Where it is going sits in the middle
  of the row - the console and the drive while it works, then the result - and under the bar the step
  it is on: "Downloading…", "Unpacking…", "Copying to the PS5…", "Installing…", changing smoothly from
  one to the next and ending on Done, Installed or the reason it failed; the row never changes height
  when its step changes. The header's count, the phone's tab and the Hub count the same items the
  drawer lists. *(all)*
* **Fake-signed PS5 packages** need a kstuff that supports them: Kstuff-NG, which the app carries for
  firmware 1.00 to 13.60 (`kstuff.elf`) and 14.00 to 14.42 (`kstuff-14xx.elf`). When a console on 12.00
  or newer that still runs kstuff-lite refuses one, the message says so. *(PS5)*
* **A drive unplugged in the middle is named**, so it can be plugged back in and the job tried again. *(PC)*

## Backups and drives *(PS5)*

* Copy a backup to **any** drive the console can see, staged as `.part` — ShadowMountPlus mounts the
  instant a file appears, and a half-written game crashes the console.
* Move and delete backups, with a two-tier root boundary: a drive root is not a watch folder, and
  confusing the two is how four separate bugs got in.
* **A large transfer is not cut off part-way.** Serving a package clears the send timeout the rest
  of the API runs with, because the console stops reading for as long as it takes to file away what
  it already has — routinely longer than thirty seconds on a big title.
* **A game that is on the console twice is reported, and can be cleared in one press.** The backup
  service scans several folders, mounts one copy of a title and ignores the other — and every lane
  on both ends was written to show one card per game, which is right for a card and hid exactly
  this. The card now says how many copies there are and where the other one is, and **Clear the
  duplicate** removes the extras while keeping the copy the console actually mounts. It is
  deliberately not the delete button: that one removes *every* copy, which is right for deleting a
  game and catastrophic here.
* **A folder app reports its own size.** It used to report 64 KB — the folder's own entry rather
  than its contents — and describe itself as a compressed container.

## Cheats, mods and patches *(both consoles)*

* **Applied to the running game**, by the app's own engine — a CR3 walk to the game's memory, an
  expect-gated write, and a revert that puts the original bytes back.
* **A cheat is a code patch, not a value poke.** Nothing changes until the patched instruction runs,
  which is why the panel never claims an effect it cannot see.
* **Matched to the exact game version.** A cheat file built for 01.00 is not offered for 01.02; the
  panel has a version picker because the library genuinely differs between them.
* **Thousands of cheat and patch files ship inside the app**, so a console with no PC still has them.
* **The PS4 reaches the game from the inside.** A payload there cannot write another process's
  memory from outside — measured, not assumed: `mdbg` and `ptrace` both return `EPERM` and GoldHEN's
  syscall gateway only ever answers for its caller. So the app ships a small helper that is loaded
  *into* the game instead, and the payload lists it for exactly the installed titles your library
  has cheats for. The one limit that follows: the plugin list is read when a game **starts**, so a
  game that was already running when the helper was listed cannot be written to — start it again.

## Payloads & Homebrews *(both)*

* **Send a payload ELF to either console** — through Payload Manager on the PS5, through GoldHEN's
  loader on the PS4 — and **install homebrew packages** through the same engine the games use.
* **Eight sections** — Jailbreak & loaders, Network & system, Mounts, Emulators, Apps & streaming, Tools
  & debug, Other systems, Games — with All in front and only the ones that have something for this
  console. Get more shows its tiles in the panel's own sections. *(all)*
* **Emulators, apps and tools to fetch**, among them: for the PS5, emulators for the PlayStation 3
  (PS5SX3), the PlayStation 2 (Crux2, PS5SX2), the PlayStation (SwanStationPS5), the original Xbox
  (OGBox), the Nintendo 64 (Mupen64Plus PS5), arcade games (FBNeo PS5), the Saturn (YmirPS5) and the
  Switch 2 (Mariachii and EglantinePS5, both early alphas); VLC, Haul, Web File Manager, OmniPad CE,
  PrefBar, HearBridge, PS5Upload and the ProsperoStore and RecompStore app stores; for the PS4, two ports
  of RPCS3 and KBM-PS4, which makes a USB keyboard and mouse a DualShock 4. *(all)*
* **Each console sees what its firmware can run.** Every console says its firmware, and what a
  payload's makers say it is made for decides where it is offered, sent, started and updated - on the
  PC, on each console's page and on the consoles themselves. A tile, a Get more row or a game panel row
  whose build is known not to fit the console's firmware is not drawn, so a PS5 on 14.xx does not list
  payloads made for 13.60 and below; anything the console runs, holds or has installed stays, and so do
  Payload Manager and this app. When a project publishes a release made for that firmware - its makers
  say so in its notes, or the app knows the build - the Updates list offers it, and once it is on the
  console its tile is back. A PS5 on 13.60 and below sees everything but the builds made only for
  14.xx. A range the makers never stated is "not known", never "fits"; and when a console
  moves to another firmware, its Updates rows name each copy there that was made for the old one ("PS5
  is on firmware 14.42 now - Kstuff-NG there is the build for 1.00 to 13.60"). *(all)*
* **A build per firmware.** Where a project makes one build for 13.60 and below and another for 14.00
  to 14.42 - Kstuff-NG's `kstuff.elf` and `kstuff-14xx.elf` - they are one entry: a PC holds both, and
  every lane takes the one made for the console it is for. *(all)*
* **Games: payloads, patches and mods made for one game**, grouped under it. Each says what it does, the
  game version it was made for and whether that is the version installed, when to send it, what it
  needs and what it must not run with. A press that would not work as things are asks first: the game
  runs already or is another version, or something that changes the same things runs. The same items are
  in that game's own panel under **Game payloads**, with their buttons. VI-Patch, LPZ Framegen, FGNG,
  ViceTuner, Leonida Enhanced Edition and PS Patch System go on when the game is closed and are there for
  its next start; VI-Patch ends with rest mode. *(all)*
* **The Leonida Menu comes with the app on the PC**, with all of its files - with VI2GETHER, its makers'
  experimental co-op mode (up to eight players, by their page). It is released on Discord only, so the
  PC's app brings it and sends it to a PS5 with the first press. One press starts it, and puts its
  translation file and the folders for it, your own MP3s and its Lua plugins into `/data/leonida`, where
  its makers want them. An older copy on a PC or a PS5 gets an ordinary Update from the PC, with no
  internet. What you have filled in on the console is never lost: the texts a new version adds are put
  in and what you have filled in is kept, also when it still lies where v0.5b read it - it is brought
  into `lang/language.json`, and where both places hold a different text the old place's is used, as the
  menu itself does, with the other file kept beside it as `language.json.old`. The Leonida Web Server
  for the game phone's web browser comes with it on the PC, and the `webrender.cfg` it writes goes to the
  PS5 with the next Run. A newer copy of your own in `Game Mods\PS5` is used instead. *(all; a PS5 has it
  once a PC has sent it)*
* **Your own payloads for a game.** An `.elf` in `Game Mods\PS5`, or an `.elf` or `.bin` in `Game Mods\PS4`,
  in a folder per game, gets a tile in Games under its folder's name. With the game's id in the folder's
  or the file's name it is listed under the game itself, there and in the game's own panel. Other files
  in those folders are left alone. *(PC)*
* **Add files.** One button in the panel's header, right before Get more and Updates: choose files, or
  drop files, zips or whole folders anywhere on the panel. An update of something the panel lists goes to
  the console at once, like an update from GitHub; a payload the app does not know gets a tile of its own.
  A payload the app knows as one for a game goes into that game's folder, never over a file that is there.
  *(PC)*
* **The Updates folder.** `Mutant Shop\Updates` holds updates that are not on GitHub, or that you downloaded
  yourself: an `.elf`, a `.pkg`, a `.zip` release or an unpacked folder. The Updates list offers each as an
  ordinary update with an "Updates folder" mark, told apart by what is inside the file - item, console and
  version - and never older than what the console or the project has. Documents published with it go into
  the item's own folder. Once it is on the PC and on the console, the app empties the folder by itself;
  what it could not use stays, with a line saying why. *(PC)*
* **Identity is what is inside the file.** A payload is recognised by a marker string in its bytes,
  so renaming it changes nothing: it keeps its port, its upstream and its warnings.
* **One press runs a payload that is not on.** What the console lacks is put there first, and what the
  payload needs is started before it and waited for: ps5debug-NG for the Leonida Menu, a kstuff for
  OnionHEN and nexHEN. One that is on offers two things: **Run** starts it again, **Send again** puts the
  newest copy there and starts that one, downloaded first if the project has a newer one. A game or a
  transfer that is in the way is waited for, and where a second start is not possible one sentence says
  what a new copy waits for: the next start of its game for the Leonida Menu, a restart of the console for
  LPZ Framegen. *(all; Send again needs a PC)*
* **Never an older copy over a newer one.** Run and Send again compare the PC's copy with every copy on the
  console and with the one that runs. Where the console's is newer, nothing is sent: a payload is started from
  its own copy there, an installed app stays as it is, and one sentence says so. *(PC)*
* **Green means it works on the console.** A tile is green when a port answered, when the loader listed the
  process, when the process its own start made is still there, or — for a UDP service like nanoDNS or
  ps5debug-NG — when a test on the console shows the port is taken. A payload that works inside the system or
  its game and leaves none of these is green, once the app has started it, until the console restarts or its
  game is closed. One whose process has no name reads "Not running" when Payload Manager started it and not
  this app. When nothing can be observed, the tile says so.
* **Upstream releases**, per item, with the asset that would actually replace *this* file — one
  project can ship both consoles in one release. The download is verified before anything is
  replaced, and the old file is kept as `.bak` until the new one is proven complete.
* **Test builds are found, and labelled.** Most of these projects publish their newest work as a
  pre-release, which GitHub's "latest release" deliberately hides — so an update you could see on
  the project's own page was invisible here. The panel reads the whole release list and marks a row
  as a pre-release, because taking a beta is your decision rather than the app's. An entry whose
  project publishes test builds beside its full releases can be held to the full ones, and one that
  has published nothing but test builds takes its newest.
* **It says when it cannot tell.** An item the app could not form an opinion about used to be drawn
  nowhere at all, which on a panel whose only output is a count reads as "everything is current".
  Each one is now named with the reason — *the release has no file that could replace this one*,
  *this file does not say which version it is*, *the two are numbered differently*. When the release
  has a file that fits, the row offers it — **Update to v1.3.1** — with the project's page one press
  away beside it, instead of offering only the page.
* **One version rule everywhere.** The page, the PC and both consoles compare versions the same
  way: a build hash at the end is ignored, `-beta` counts as a pre-release of the same number, a final
  release beats its own betas, and two names with no numbers are only "the same" when they really are.
  On a console, the version is the one that console actually runs — its own install record, the
  release written down when the app was put there, or the installed title's own number when that
  follows the project's tags (for a project whose number holds only the first two numbers of its
  tags, those two) — never what a PC's folder happens to hold.
* **An emulator arrives as an archive, and the console opens it itself.** Most of these projects
  ship a `.zip`, and neither payload could read one — so with no PC the Updates drawer turned into
  a link to somebody's release page. Both consoles carry their own decompressor and ZIP reader now:
  one job fetches, unpacks and places the app folder, so there is one progress bar and no window in
  which a 750 MB archive sits on the console with nothing coming to open it. An install **merges**
  into an existing folder rather than replacing it, so your saves and roms are left alone.
* **A project that publishes by tag is read properly.** Some projects tag a build and attach no
  file to it. The panel reports the version they are at and says plainly that there is nothing
  attached and where the build is, instead of "this project has published nothing to download yet"
  about a project whose own page shows a version. A project that publishes no build at all keeps
  its row too, with a link to its page in place of a download button.
* **A tile for anything the console has installed**, whether or not any PC holds the file. What is
  on the console is the question that grid answers.
* **A project that publishes two programs is two entries.** One release can hold two packages with
  two title ids - RetroArch's front end and its cores do exactly that - and both get their own tile
  and their own button.
* **What belongs together installs together.** An entry can name the entries it is installed with
  (RArch names its cores), and one press then installs each one the console lacks, after it and in
  the same queue - from this PC, from the copy the console already holds, or downloading it first.
  One already installed is sent again only when its bytes provably differ, so "Send again" on a
  small front end never re-sends a 511 MB partner. *(both)*
* **A package the console already holds is installed from where it is**, and has a tile even when
  no PC has ever downloaded it. On a console with no PC, a download of a release it already holds
  is skipped. *(both)*
* **A build linked in the release notes is still a build.** Some projects keep their builds on a
  branch and link them from the release instead of attaching them; the app reads those links - on a
  PC and on each console by itself - after the attachments, which always win, and checks the
  download against the checksum printed beside the link. *(all)*
* **The console knows which release it was given.** When a PC installs a package or an app folder
  whose bytes are a proven release, the console writes that release down once the install has
  really finished, so with the PC switched off it still compares the right version. *(both)*
* **Every window shows the same thing: what the console holds and runs.** The PC page, each
  console's own page and a phone read one report from the console - every copy of a payload by its
  checksum, which one it starts from, what is running and which build - and turn it into the same
  tile lines by the same rules. A payload the console does not have reads "Not on the PS5 yet" whatever a PC
  holds, a newer version is the bold number beside the console's own, a download never reads as an install,
  and an update staged behind a running copy says so until it switches. The Updates list holds only what that
  console has, or what waits for it. *(all)*
* **One press ends on the console.** An Update, a download or an install for a console that is off, busy, out
  of room or running that very app, or that goes to rest in the middle of the copy, is kept and finished by
  itself later, also when the app on the PC was closed and opened again in between. The Queue has a row for it
  that says what it waits for, and its ✕ drops it. A package the console has taken and not confirmed is never
  sent a second time on a guess. One that waited for its console goes to that console only, and not over the
  same or a newer version unless you asked for just that. Run and Send again of a payload need the console to be
  on. *(PC)*
* **An Update finishes the job, and never asks twice.** One press downloads the release once and
  carries it to the console whose tab it was pressed on: a package is installed, an app folder is
  unpacked into the folder its copy is already in, a payload is put where Payload Manager or the PS4
  starts it from, helpers, extra files, allowlist lines and partner packages follow, and the version is
  written down on the console. **Update all** does it for every row. With no PC, the console's own page
  does the same job by itself. **Stop downloads** stops what the panel is downloading and the copies not
  made yet; a console that already has the new copy keeps it. *(both)*
* **Two consoles of one kind are told apart.** A press - an Update, a Get, a file from the Updates
  folder - goes to the console you are looking at and nowhere else. When the other console of that kind
  holds an older copy the new build fits, the row says **Also on PS5 (13.60)**, and one press there
  updates that one too. With two of a kind set up, every press says which console it is for: the
  Updates header, the toasts, the queue rows and the questions before deleting or reinstalling.
  *(all)*
* **An app that has to live in one folder is moved there.** MihawkOS and Playden belong in `/data/homebrew`.
  An Update or an install puts the new version there, and removes the older folder on another drive, with
  everything in it, once the new one is whole - never while the app runs. Their games, saves and sign-in lie
  elsewhere and stay. Every other app is updated where it is. *(PS5)*
* **An Update restarts a payload only if it was running, and only when it is safe.** A running
  ShadowMountPlus, FTP or nanoDNS switches to the new copy - but never while a game is running, and
  FTP never during a transfer. The PS5 then waits by itself and restarts it once the game has closed. It
  waits up to six hours; after that, press **Run** on its tile.
  One that was stopped is updated and left stopped. The jailbreak layer, helpers, game payloads, OmniPad,
  Kraken Mount and PS4Mount are updated and never started or restarted by an Update. *(PS5; the PS4
  cannot stop a payload, so it switches at the next boot)*
* **Payload Manager and this app change over to their new version by themselves.** Their Update puts the new
  copy in place and the console switches to it within seconds when nothing is installed or copied -
  Payload Manager also needs no game to be running; otherwise later, or at the console's next start.
  Nothing else that runs is touched, and the tile says which version runs and which one waits.
  *(both; Payload Manager is the PS5's)*
* **An installer whose update is to be run** — the WebKit autoloader installer, and on 14.00 to 14.42 the
  El Nino autoloader installer — is run once by its Update. *(PS5)*
* **One kstuff: Kstuff-NG.** The app carries it for a console with no PC on, in the build for that
  console's firmware. Where a console still starts the older kstuff-lite, one Update puts Kstuff-NG in its
  place for the next restart. The two are told apart by their content and never by their numbers,
  kstuff-lite never goes over Kstuff-NG, and a kstuff the app cannot name is replaced only after you are
  asked. *(PS5)*
* **A kstuff or a homebrew enabler is loaded once.** A press on one that is loaded already never starts a
  second one beside it: the new copy starts when the console restarts. Of OnionHEN, HyperHEN and nexHEN only
  one is loaded until then. *(PS5)*
* **Two payloads that clash never run together.** Kraken Mount and ShadowMountPlus watch the same folders,
  and OmniPad CE and OmniPad PS5 share one folder, so the app refuses to start one of a pair while the other
  runs. *(PS5)*
* **The Queue shows every step.** A row's tip lists them - download, unpack, extra files, copy, install,
  helpers, allowlist lines, restart, record the version - each done, skipped with its reason, or failed,
  and under its name is what happens next, such as "Waits for the game to close, then restarts the
  payload". A console's own job shows in the PC's Queue too. *(all)*
* **A power cycle keeps what you sent.** Each console keeps a payload by its bytes, so a restart
  never puts the bundled copy back over a newer one sent from a PC or a phone, and an update that
  was done is not offered again. *(both)*
* **Get more opens inside the panel itself** — the same section tabs on top, the same two columns and
  tiles as the main view, nothing to scroll; press Get more again, Back or Escape to return. A tile says
  which press it is (a down arrow for something you do not have, a circular arrow for something a folder or
  the console has already). What it downloads goes on to the console: a
  homebrew is installed there, a payload is put there and started by a press of its tile.
* **Short tips that never cover the button.** A tile's tip says what the item is and the one thing to
  know before pressing it, in a sentence or two; it never covers its tile or its buttons, none shows over
  a tile whose buttons are open, and any key hides it. Both consoles show them. *(all)*
* **An upstream does not have to be GitHub.** A project that publishes on its own page can be
  followed there, with a **separate build for each console** where it offers one — and the console
  reads that page itself, because the browser cannot (the host sends no header that would let it).
* **Updating a payload replaces the copy you actually start it from.** Payload Manager runs the
  file in its own folder, and it resolves by *name* — so a second name for one payload is a second
  entry in your list rather than a replacement. Every lane now writes the name that is already
  there, and writes the metadata file that makes the folder appear if there is not one.
* **The app starts a jailbreak-layer payload for a press, never with an Update or at boot.** Its tooltip says
  what to know first: a debugger, for one, opens the console's memory to the whole network while it runs. Six
  items ask one question before they start: NoUpdate sets the PS5's DNS to its project's own server, the PS5
  Linux loader, PSWloader and PS5 Bazzite Deck put the console into rest mode and the app loses it, with
  PS4Mount running the PS5 must never go into rest mode, and nexHEN replaces the console's ELF loader and
  writes into system folders. nexHEN's PS4 build is recognised and never offered, and a copy of your own asks
  first too: on a PS4 with GoldHEN it ends the process this app runs in.
* **A PC that holds nothing can still fetch what each project publishes.** A tile for something this PC does not have
  fetches it from the project first and then carries on with the same press. A download is a job —
  a percentage, a Cancel, and it resumes after a dropped connection — and it is checked before it
  counts: its length, the checksum the project published, and that it is the kind of file it
  claims to be. The checksum is taken as the file is written, so a finished download is not read
  again, and an archive of many files unpacks on up to four workers at once - about twice as fast for
  a large homebrew. A newer copy you already hold is never replaced by an older one. *(PC)*
* **Update checks made through a PC do not use GitHub's hourly limit.** The PC reads releases from
  each project's own page; the rate-limited API is only its fallback. Every project is asked at
  once, the answers are kept between runs, and a project that cannot be asked right now keeps
  showing its last answer. *(PC)*
* **A fresh Windows PC can reach GitHub.** Windows only trusts the certificate authorities it has
  already met, so the app carries its own list as well, then falls back to Windows' own network
  stack, then to `curl` — and a failure is named: no lookup, no connection, a timeout, an untrusted
  certificate, a wrong clock, a rate limit. *(PC)*
* **What an app needs beside its own file travels with it.** When an entry names a data file an
  app reads from a fixed path, your own copy from beside the package — or an empty, valid one — is
  put there, and a file already on the console is not overwritten by a first press. When a PC does
  the install, helper files go into Payload Manager's folder with their emulator, a line a helper's
  allowlist needs is added to it, and a file that has to sit at one exact path is placed there,
  only ever inside a folder that already exists. *(Data files: ps5-mvfg, and the Leonida Menu, whose
  translation file also gets a new version's texts, and whose web server's settings file replaces an older
  one of the same server.)*
* **When a console cannot fetch something itself, it says "PC NEEDED" before you press.** A PS4
  gets eight secure-connection setups per boot and every load of a payload shares them — measured
  — so the app makes one, keeps it, and hands it to the next load; a console that has already
  spent them says a PC is needed until it is restarted. The update *check* for a project
  published on GitHub still works there: the page reads its releases itself.
* **The app's own build is in this panel too**, and that is where its updates arrive. On a PC it
  fetches a new build in the background and then *offers* a restart rather than closing a window you
  are using — and a copy that did not unpack properly says so instead of quietly running with
  pieces missing. *(PC)*

## The fleet *(PC)*

* **Companions find each other on the LAN** and share their libraries; the console installs from
  whichever PC has the game. They tell each other the consoles they know too, so every console has one
  name and one place in the list on every PC, and a PC adds a console another PC knows once that
  console answers it as itself.
* **Every PC shows the whole house's queue.** A PC's Queue lists what the other PCs are sending and
  installing, marked *on* and that PC's name, and the X, Retry and Start queue of such a row are done
  by the PC it belongs to; a PC that does not answer is named, and nothing changes. *(PC)*
* **Every device can press every button.** A PC that does not hold a file is not a spectator: the
  console can start a payload it carries itself, and anything else is forwarded to the companion
  that has the bytes — which then runs its *own* deploy lane rather than having bytes shipped to it.
* **Consoles are tracked, not configured.** Each one is followed by a durable id, so a console that
  changes address is still the same console, and nothing anywhere hardcodes an IP. A look for consoles
  goes through up to three private networks the PC is on, not only the one that holds the default
  route: the saved consoles' first, a virtual switch's or a VPN's last. Every address is tried on
  the ports this app uses, then each host that answered is asked what it is: the shop, Payload
  Manager, the PS4 jailbreak's FTP greeting, the PS5's own LAN discovery. So a PS5 that does not run
  the app yet is found, with its firmware, and **Start it there** sends this PC's PS5
  build through its Payload Manager and starts it; nothing is saved until you choose which console it is.
* **One console per page.** The header, the Payloads & Homebrews tab, a game's panel and Send from this
  device follow the console you picked, and the storage bar starts with its drives; a console's own
  page is about that console, two PS5s included. A console that is slow to answer once reads
  "checking" instead of disappearing. *(all)*
* **A connection check** in **Settings › Troubleshooting** reads every link, worst first, with the one
  thing to do about each: this PC to the internet, this PC to each console, each console back to this
  PC (the one a firewall breaks while both screens stay green), and whether a console can download by
  itself. It reads Windows Firewall for the network each console uses and says what to press - on a
  network Windows calls Public, to make the home network Private - and names another firewall program,
  a console that may be on another network, or, where the firewall lets it in, a security program or
  client isolation in the router. It says which address each console pulls from, over the cable or
  Wi-Fi, and names a console whose DNS still points at an address this PC no longer has. While the
  firewall stops the consoles, the header says so before an install fails. On a console's own page
  its check asks every PC at once, and a PC the console cannot reach is amber, with the advice to join
  the console's network when it may be on another.

## Over Wi-Fi

* **The cable's address, not the Wi-Fi's.** A PC on its cable and on Wi-Fi in one network gives each
  console its best road - a cable before Wi-Fi, then the lower metric - and keeps it until a better one
  has held for 20 seconds or the one given is gone, so a backup crosses the cable rather than the radio.
  An unplugged cable's old address is never offered, and every address the PC hands out is the one on
  the network that asked. *(PC)*
* **A PC that moves keeps its place.** A laptop moved from its cable to Wi-Fi is one entry on each
  console, wherever it goes, and the other PCs find it again within seconds through the consoles' own
  lists. A queued game held on another PC follows that PC to its new address, and one missed answer does
  not take a PC's games out of the library. *(all)*
* **Transfers go on after a dropped link.** A backup the console pulls, a push to the console, a copy
  from another PC and a GitHub download carry on from where they stopped, from the address the PC has
  now, instead of failing. While the link is down the row says "Reconnecting"; a row says it lost touch
  only after five silent minutes, and never that the console refused what it never received. A cancel
  the console did not hear says so, as the backup may still arrive. *(all)*
* **One slow answer is not "offline".** A console that answered a moment ago stays on screen through a
  Wi-Fi stall, a PS4 whose shop runs is not handed a new one because a few looks missed, and installs
  that wait for a console go on as soon as it answers. *(all)*

## On the console, with every PC switched off *(both)*

* Every artifact embeds the UI and the homebrew catalogue. What else each one carries differs, and
  the difference is what you can do with a PC switched off:
  | | UI | catalogue | payloads it can start | cheat library |
  |---|---|---|---|---|
  | `PKG-MUTANT-SHOP.elf` (PS5) | yes | yes | yes | yes |
  | `PKG-MUTANT-SHOP-PS4.elf` (PS4) | yes | yes | yes | **no** — taken from a PC |
  | `PKG-MUTANT-SHOP.exe` (PC) | yes | yes | the PS4's payload, to hand it over, and the Leonida Menu | yes |
* Each console serves the page itself, and the page then re-points its API at the newest companion
  that announced itself — so the same page is a full app with a PC and a working app without one.
* **A PC being switched off cannot slow the console down, let alone stop it.** Every outbound
  connection the console makes has a deadline — a host that is simply off does not answer, and
  waiting for the network stack to give up on it took over a minute each time. A companion that has
  gone quiet is not dialled at all, one that refuses is left alone for a while, and the whole search
  has a ceiling. The console draws its library immediately from its own storage and picks up a PC in
  the background if one appears.
* **A slow PC cannot cut the library short.** A PS5 counts a PC's library only when it arrived whole,
  asks the PCs that answer quickly first, and takes back a PC that missed one look within seconds.
* **One PS5 build for firmware 1.00 to 14.42.** For 14.00 to 14.42 it carries the builds made for
  those firmwares - Kstuff-NG's 14.xx build, ShadowMountPlus, the FTP server and nanoDNS - and a
  console writes, starts and offers only the builds of its own firmware. On those firmwares Payloads &
  Homebrews offers the El Nino autoloader installer, which puts that autoloader on the home screen.
* **A home-screen icon on both consoles.** The PS5 gets a tile with the app's own background behind it
  when it is focused and its own picture while it starts. A tile is put on a console only where there is
  none, never over one: a console with the older tile gets this one once that is deleted from the home
  screen and the shop is started again. The PS4 gets a real application, and the payload installs and
  updates that icon itself, from inside the ELF, comparing versions and then bytes so a current icon
  is left alone.
* The PS4 helper **arms itself** for exactly the installed titles the library covers, because
  GoldHEN reads its plugin list only at game start.

## Housekeeping

* **Release notes and GitHub, in the app.** The GitHub button in the header, right before the Hub's,
  opens the notes of this version and of the ones before it - carried in the app itself, so they open
  with no network and no PC - and, when GitHub has a newer release, its notes and where to update it
  (the PKG MUTANT SHOP tile in Payloads & Homebrews). The project's page, its Releases and its changelog
  are one press away; on a TV the address is in large type with a QR code to scan with a phone, and the
  D-pad scrolls the notes. The notes are in English in every language of the app. *(all)*
* **Rest mode is safe.** The panic that used to follow it was other payloads, not this one; the app
  stands them down first, from **Settings › Power & helpers**.
* **PSN blocking** — point the console's DNS at the companion and Sony's update and telemetry hosts
  stop resolving. It answers on this PC's own address toward each console, private addresses only, and
  follows the PC to a new address within seconds; the connection check names a console whose DNS still
  points at the old one. The app never starts, resumes or cancels a console-owned transfer.
* **Notifications that actually render.** The icon form of the PS5 toast returns success and draws
  nothing on this firmware, so the app sends the plain form.

## How it is kept honest

Every claim above is something the app can be held to, and the build refuses to produce an artifact
that breaks one: the UI script is parsed before it can ship, all twenty-five languages are checked for
every string the app uses, and the cheat library and payload catalogue are checked against the
sources they are generated from. The engineering rules behind that are in
[CONTRIBUTING.md](../CONTRIBUTING.md); the measurements behind individual claims are in
[CHANGELOG.md](../CHANGELOG.md).
