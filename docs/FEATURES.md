# Features

Everything the app does, by area. The numbers and the limits in here came off real hardware.

Legend: **PS5** · **PS4** · **PC** — where the feature lives. "Both" means both consoles.

---

## The library

* **Real metadata, real art.** Titles, versions, sizes and region come out of each package's
  `param.sfo`; the cards use the package's own `icon0.png`. Nothing is scraped and nothing is
  guessed from a filename. *(PC)*
* **Grouped by game, not by file.** Base game, updates, DLC and add-ons collapse into one title, so
  a game with six files is one card with six rows. *(all)*
* **Install state from the console**, read live. On the PS5 that is `bgft.db` plus a full-size
  `app.pkg` on disk; the PS4 keeps no `bgft.db`, so there the title's own data on disk decides. A row
  in `app.db` alone is never treated as proof on either — it survives a database reset and once
  produced 53 phantom "installed" titles. *(all)*
* **Every drive, with free space** — internal, extended storage, and each USB — for both consoles at
  once, plus every PC in the fleet. *(all)*
* **Search, filters and sort**: installed / not installed / has an update / add-ons, by platform, by
  name or size. *(all)*
* **Twenty-five languages**, RTL included, with a build gate that fails when one language is missing a
  key the app uses. *(all)*
* **A phone layout that is an app, not a squeezed desktop.** One slim bar at the top, the library
  scrolling as one page (so the browser's toolbars fold away), and a tab bar at the thumb: Library,
  Queue, Payloads, Send, Settings. Every section is a full page above the tabs; the install queue
  is a sheet with its whole header; the four header controls that do not need a permanent place
  live behind ⋯. Safe areas, notches and the home indicator are respected, portrait and landscape,
  from 320px up; **Add to Home Screen** opens it full-screen on iPhone and Android. *(phone)*
* **Send from this device.** Pick files or a whole folder on a phone and send them straight to a
  console over the LAN with a progress bar, PC or no PC. Every file is read before it is sent: a
  package's own header says which game, which console, game / update / DLC and which version, so a
  PS5 package is refused for a PS4, an update whose game is not on that console is stopped, a game
  already installed at that version is skipped and a package cut short is caught. Then it goes where
  it belongs on that console: a package is installed from where it lands, one at a time; a PS5 backup
  goes to the drive its backup service watches; a payload into Payload Manager (PS5) or the payload
  folder (PS4); a cheat file into the cheat inbox; a homebrew `.zip` is unpacked by the PS5 itself;
  a game image to the folder of an installed emulator that reads it; anything else to the folder
  named. The console is asked first whether the drive is there and has room, and a broken transfer
  resumes from where it stopped. Each transfer is a row in the install queue and can be stopped
  there. *(phone, any browser)*
* **Settings in nine sections** - Your consoles, Your games, Installing, Power & helpers, Cheats &
  mods, Devices & sources, Language, Troubleshooting, About - one at a time, with a one-line summary
  under each name. A list beside the page on a PC or a TV, the list as the first page on a phone.
  Every control saves itself the moment it changes, and only that one value is sent; a console's
  address is checked before it is kept and is only ever removed by emptying it on purpose. Each
  console has its own block with its live state, a test, and how to open the app on its TV. On a
  page served by a console, the settings that belong to a PC are shown and explained, not offered.
  *(all)*
* **A quick menu on every game.** Right-click a tile, press and hold it on a phone, or use the ⋯ on
  it: install, queue (or take it out of the queue), the console and the drive, the panel's own extra
  actions, mods and patches, or the full panel - without opening it. It makes the panel's own
  decisions through the panel's own functions, so the two cannot disagree, and nothing it does is
  aimed at the last game whose panel was open. A sheet along the bottom on a phone; off in
  **Settings › Your games** for anyone who wants the browser's menu back. *(all)*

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
  it is the same bytes the console is reading.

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
* **Identity is what is inside the file.** A payload is recognised by a marker string in its bytes,
  so renaming it changes nothing: it keeps its port, its upstream and its warnings.
* **Running is observed, never assumed.** A tile is green when a port answered, when the loader
  listed the process, or — for a UDP service like nanoDNS, which answers nothing from the LAN — when
  a bind test proves the port is taken. When nothing can be observed, the tile says so.
* **Upstream releases**, per item, with the asset that would actually replace *this* file — one
  project can ship both consoles in one release. The download is verified before anything is
  replaced, and the old file is kept as `.bak` until the new one is proven complete.
* **Test builds are found, and labelled.** Most of these projects publish their newest work as a
  pre-release, which GitHub's "latest release" deliberately hides — so an update you could see on
  the project's own page was invisible here. The panel reads the whole release list and marks a row
  as a pre-release, because taking a beta is your decision rather than the app's.
* **It says when it cannot tell.** An item the app could not form an opinion about used to be drawn
  nowhere at all, which on a panel whose only output is a count reads as "everything is current".
  Each one is now named with the reason — *the release has no file that could replace this one*,
  *this file does not say which version it is*, *the two are numbered differently*. When the release
  has a file that fits, the row offers it — **Update to v1.3.1** — with the project's page one press
  away beside it, instead of offering only the page.
* **One version rule everywhere.** The page, the PC and both consoles compare versions the same
  way: a build hash at the end is ignored, `-beta` counts as a pre-release of the same number, a final
  release beats its own betas, and two names with no numbers are only "the same" when they really are.
  On a console, the version is the one that console actually runs — its own install record, or the
  installed title's own number when that follows the project's tags (for PSFlyCast, only its first
  two numbers do) — never what a PC's folder happens to hold.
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
  tile lines by the same rules. A copy only this PC holds reads "This PC has ... - not on the PS5
  yet", a download never reads as an install, and an update staged behind a running copy says so
  until it switches. *(all)*
* **An Update finishes the job.** One press downloads the release once and carries it to every
  console that has the item: a package is installed, an app folder is unpacked into the folder its
  copy is already in, a payload is put where Payload Manager or the PS4 starts it from, helpers,
  extra files, allowlist lines and partner packages follow, and the version is written down on the
  console. With no PC, the console's own page does the same job by itself. *(both)*
* **A payload is restarted only if it was running, and only when it is safe.** A running
  ShadowMountPlus, FTP or nanoDNS switches to the new copy - but never while a game is running, and
  FTP never during a transfer. One that was stopped is updated and left stopped. The jailbreak layer,
  helpers, OmniPad and PS4Mount are updated and never started or restarted by the app. *(PS5; the PS4
  cannot stop a payload, so it switches at the next boot)*
* **The Queue shows every step** - download, unpack, extra files, copy, install, helpers, allowlist
  lines, restart, record the version - each done, skipped with its reason, or failed, and then what
  is left to do, such as "close the game, then restart it from its tile". A console's own job shows
  in the PC's Queue too. *(all)*
* **A power cycle keeps what you sent.** Each console keeps a payload by its bytes, so a restart
  never puts the bundled copy back over a newer one sent from a PC or a phone, and an update that
  was done is not offered again. *(both)*
* **Get more is a grid of tiles, three across** — one line each: the name, and one button at the
  right-hand end that says which press it is (a down arrow for something you do not have, a circular
  arrow for something already in your folder). The description, the firmware it was built for and
  the setup note are on the item's tooltip, which both consoles can show; the button has its own,
  so pointing at either one answers the question you actually asked.
* **An upstream does not have to be GitHub.** A project that publishes on its own page can be
  followed there, with a **separate build for each console** where it offers one — and the console
  reads that page itself, because the browser cannot (the host sends no header that would let it).
* **Updating a payload replaces the copy you actually start it from.** Payload Manager runs the
  file in its own folder, and it resolves by *name* — so a second name for one payload is a second
  entry in your list rather than a replacement. Every lane now writes the name that is already
  there, and writes the metadata file that makes the folder appear if there is not one.
* **A jailbreak-layer payload is never started as a side effect.** Those need an explicit confirm,
  every time.
* **A PC that holds nothing can still fetch what each project publishes.** A tile for something this PC does not have
  fetches it from the project first and then carries on with the same press. A download is a job —
  a percentage, a Cancel, and it resumes after a dropped connection — and it is checked before it
  counts: its length, the checksum the project published, and that it is the kind of file it
  claims to be. A newer copy you already hold is never replaced by an older one. *(PC)*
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
  only ever inside a folder that already exists. *(No entry in the catalogue needs a data file
  since 3.99.1; the rest of this is in use by the emulators.)*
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
  whichever PC has the game.
* **Every device can press every button.** A PC that does not hold a file is not a spectator: the
  console can start a payload it carries itself, and anything else is forwarded to the companion
  that has the bytes — which then runs its *own* deploy lane rather than having bytes shipped to it.
* **Consoles are tracked, not configured.** Each one is followed by a durable id, so a console that
  changes address is still the same console, and nothing anywhere hardcodes an IP. Every private
  network the PC is on is searched for one, not only the one that holds the default route.
* **A connection check** in **Settings › Troubleshooting** reads every link, worst first, with the one thing to do about
  each: this PC to the internet, this PC to each console, each console back to this PC (the one a
  firewall breaks while both screens stay green), and whether a console can download by itself.

## On the console, with every PC switched off *(both)*

* Every artifact embeds the UI and the homebrew catalogue. What else each one carries differs, and
  the difference is what you can do with a PC switched off:
  | | UI | catalogue | payloads it can start | cheat library |
  |---|---|---|---|---|
  | `PKG-MUTANT-SHOP.elf` (PS5) | yes | yes | yes | yes |
  | `PKG-MUTANT-SHOP-PS4.elf` (PS4) | yes | yes | yes | **no** — taken from a PC |
  | `PKG-MUTANT-SHOP.exe` (PC) | yes | yes | the PS4's payload, to hand it over | yes |
* Each console serves the page itself, and the page then re-points its API at the newest companion
  that announced itself — so the same page is a full app with a PC and a working app without one.
* **A PC being switched off cannot slow the console down, let alone stop it.** Every outbound
  connection the console makes has a deadline — a host that is simply off does not answer, and
  waiting for the network stack to give up on it took over a minute each time. A companion that has
  gone quiet is not dialled at all, one that refuses is left alone for a while, and the whole search
  has a ceiling. The console draws its library immediately from its own storage and picks up a PC in
  the background if one appears.
* **A home-screen icon on both consoles.** The PS5 gets a tile; the PS4 gets a real application, and
  the payload installs and updates that icon itself, from inside the ELF, comparing versions and
  then bytes so a current icon is left alone.
* The PS4 helper **arms itself** for exactly the installed titles the library covers, because
  GoldHEN reads its plugin list only at game start.

## Housekeeping

* **Rest mode is safe.** The panic that used to follow it was other payloads, not this one; the app
  stands them down first.
* **PSN blocking** — point the console's DNS at the companion and Sony's update and telemetry hosts
  stop resolving. The app never starts, resumes or cancels a console-owned transfer.
* **Notifications that actually render.** The icon form of the PS5 toast returns success and draws
  nothing on this firmware, so the app sends the plain form.

## How it is kept honest

Every claim above is something the app can be held to, and the build refuses to produce an artifact
that breaks one: the UI script is parsed before it can ship, all twenty-five languages are checked for
every string the app uses, and the cheat library and payload catalogue are checked against the
sources they are generated from. The engineering rules behind that are in
[CONTRIBUTING.md](../CONTRIBUTING.md); the measurements behind individual claims are in
[CHANGELOG.md](../CHANGELOG.md).
