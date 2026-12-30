# Contributing

## Reporting something

Open an issue. The two most useful things you can give are **what the app said** and **what the
console said**, word for word. An error code is worth more than a paragraph: `0x80B21104` with no
install row means out of space, `0x80990033` means the URL had no `.pkg` on the end, and they are
not interchangeable.

Say which console and firmware, which version of the app (the number under the logo), and where you
were looking at it — a console's own browser, a PC, or a phone. Those three behave differently and
"it doesn't work" rarely survives knowing which one you meant.

When a console cannot reach the PC, or a transfer stops, say whether the PC was on a cable or on
Wi-Fi and what the connection check says (Settings > Troubleshooting, **Check now**). With more than
one PC or two consoles of one kind, say which one the problem was on.

## Before you open a pull request

```bash
python tools/ready_check.py
```

That is every gate that can run on one machine, and all of them are fatal. None are
advisory, and none report a problem without failing. `--offline` leaves out the part that needs a
console.

The full run needs Node.js, and WSL with both payload SDKs set up, because it links both console payloads.
It takes 18 to 30 minutes, so run the one `tools/test_*.py` you are working on while you work.

The exceptions are `test_fleet_two_consoles.py` and `test_job_claim.py`, which talk to real consoles. Their
first line is `# LIVE`, `ready_check.py` never starts them, and they refuse to run unless you set
`PMS_LIVE=1` yourself. Every other test works on stand-ins and temporary folders, and is refused when it
tries to write into the app's real ones. Every `tools/test_*.py` and `tools/check_*.py` is run by
`ready_check.py`, marked `# LIVE`, or named there with the reason it is not, so a new test has to be
added to its list.

Some gates read the app's own `Mutant Shop` folder on the system drive, or the folder `PMS_PAYLOAD_SRC`
names (`gen_payload_catalog.py --check`, `sync_payload_bins.py --check`, `sync_seed.py --check`). On a
machine that has never had it they fail and say that the folder is missing: that is about the folder,
not about your change. Rebuild what they check only if you actually changed a payload. The payloads
the PS5 build carries are pinned by their sha256 in `tools/sync_payload_bins.py`: a newer file in that
folder replaces none of them, and a new build goes in by changing its pin. The PS4's two are copied
from the folder as they are.

| Gate | What it refuses |
|---|---|
| `test_real_roots.py` | anything at all until it is green: it proves no test can change the app's real folders |
| `check_web.py` | a `web/index.html` whose inline scripts, or a language file in `web/lang/`, do not parse, or use something the console's browser does not have |
| `check_mobile.py` | a header child with no place in the phone layout — an unplaced one jumps to the front, not to where it was |
| `check_docs.py` | a README whose badges no longer match the build, a release note that does not say what changed or names another firmware than its build's, or a stamp point that has been reworded past the stamper |
| `i18n_report.py --check` | a string the app uses that is missing from any of the twenty-five languages, or a translation that lost a placeholder |
| `message_report.py --check` | a user-facing string that breaks the house style |
| `gen_payload_catalog.py --check` | a payload catalogue that has drifted from the folder it describes |
| `sync_payload_bins.py --check` | an embedded payload that is not its pinned build (PS5) or the folder's copy (PS4), a packed copy that does not unpack to its file, or a version table that no longer says which release each one is |
| `gen_release_notes.py --check` | release notes in the page that are behind `docs/release-notes/` |
| `pack_cheats.py --check` | a cheat archive for the exe that is behind `assets/cheats` |
| `check_stale_exe.py` | an exe in the repo that is missing something it should bundle |
| `test_*.py` | the behaviour those tests pin |

## The rules this codebase actually holds itself to

**A check that passes when the code is broken is not a check.** When you add a test, break the code
it guards and watch it go red. There are several notes in this repo about checks that could not
fail and the bugs they let through.

**Measure, don't assume.** Claims in comments and docs here are expected to have a number behind
them. "Compression might help" became "a PKG gzips to 98.9%, so it will not". If you cannot measure
it, say that instead.

**Say what actually happened.** A message that says "Sent X" when nothing was sent is a bug. So is a
verdict the code cannot back — "installed" here means a `bgft.db` row *and* a full-size file on
disk, because both halves have been wrong on their own.

**Never guess a syscall signature.** Inferring one crashed a console. If the signature is not in
front of you, stop.

**Never update a console.** A system update removes the jailbreak this whole project depends on.
Nothing here starts, resumes or cancels a console-owned transfer.

## Working on the UI

`web/index.html` is one file whose script is inline — a short language preamble, then the app — and
it is embedded in all three artifacts. That makes it a single point of failure: one bad token blanks
the app on every device while the servers keep answering `200`. `check_web.py` parses it, but note
what that does *not* catch — a deleted element id. `$("#gone").onclick = ...` parses perfectly and
throws at load. If you move or rename anything in the markup, open the page in a real browser and
check the console.

English is inside the page; every other language is its own file in `web/lang/`, loaded only when it
is chosen. A new user-facing string goes into all twenty-five, and `i18n_report.py --check` says
which are missing.

Two things the console browsers do differently, both learned the hard way:

- `classList.toggle(name, force)` — the second argument is ignored. Use `add`/`remove`.
- `:focus-visible` never fires there. The console moves focus with the D-pad and never reports the
  heuristic it waits for, so a focus style defined only on `:focus-visible` is invisible to a
  controller.

## Building

| Artifact | Command |
|---|---|
| `PKG-MUTANT-SHOP.exe` | `build_exe.cmd` (runs from `companion/`) |
| `PKG-MUTANT-SHOP.elf` | `bash ps5-app/onconsole/build-wsl.sh` |
| `PKG-MUTANT-SHOP-PS4.elf` | `bash ps4-app/build-all-wsl.sh` |

The PS4 one is the **whole chain** on purpose: the ELF carries the in-game helper and the home-screen
application and installs both, so building only the ELF can ship old ones. On a machine that has never
built it, run `bash ps4-app/tile-pkg/build-wsl.sh` once first: it fetches the OpenOrbis toolchain,
which the in-game helper — the chain's first step — is built with.

Each console build needs its own SDK in WSL; the scripts say which and where they expect it. The PS5
SDK is fetched once, and its latest release (v0.50) stops at firmware 14.22: run
`bash ps5-app/update-sdk-wsl.sh` once after that first setup. The PS5 build stops when the SDK's
`PMS-CRT.txt` lists firmwares without the one `PS5_FW_SUPPORTED` names in `companion/server.py`, and
it removes an ELF of over 62 MiB, because a console takes no payload over 64 MiB.

The PS5 home-screen tile is built on its own, from `ps5-app/tile-pkg/src` with LibProsperoPKG
(`ps5-app/tile-pkg/tool/README.md`); the PS5 build embeds the package it finds at
`ps5-app/onconsole/tile/pms-tile.pkg`.

## Licence

GPL-3.0. By contributing you agree your work is licensed the same way. Anything embedded that we did
not write is credited in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) — if you add something,
add it there too, with its licence as its own project states it.
