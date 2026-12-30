#!/usr/bin/env bash
# Build the on-console HTTP server (serves the shop UI + local API from the PS5 itself).
# Reuses the SDK + user-space clang set up by ps5-app/payload/build-wsl.sh. NO sudo.
# Usage (WSL):  bash build-wsl.sh  [PORT]        (from any directory - it cd's to its own)
set -e
PORT="${1:-8710}"
HERE="$(cd "$(dirname "$0")" && pwd)"
# Every .incbin in payload_bundle.h / tile_bundle.h / cheat_bundle.h is RELATIVE to this
# directory, so a build started from anywhere else failed in the assembler with a path error -
# or worse, found a stale copy somewhere on the way. Work from here, always.
cd "$HERE"
SDK=~/sdk/ps5-payload-sdk
export PS5_PAYLOAD_SDK="$SDK"
export LD_LIBRARY_PATH="$HOME/clang18/usr/lib/llvm-18/lib:$HOME/clang18/usr/lib/x86_64-linux-gnu"

if [ ! -x "$SDK/bin/prospero-clang" ]; then
  echo "SDK not found — run ps5-app/payload/build-wsl.sh once first (it fetches the SDK + clang)." >&2
  exit 1
fi

# THE SDK MUST KNOW THE FIRMWARE THIS BUILD IS FOR (4.0.2). The SDK's crt1.o carries the kernel offsets per
# firmware, and an ELF linked against one that lacks the console's firmware loads and starts nothing there:
# no process, no log line, no notification. The latest SDK release (v0.50) stops at 14.22 while
# companion/server.py's PS5_FW_SUPPORTED - the firmware the README and the release notes promise - is 14.42.
# ps5-app/update-sdk-wsl.sh writes PMS-CRT.txt into the SDK with the firmwares its crt1.o knows; when that
# file lists firmwares and PS5_FW_SUPPORTED is not one of them, the build stops here, before anything is
# compiled. No stamp (an SDK set up by ps5-app/payload/build-wsl.sh, or by hand), a stamp that names another
# crt1.o or none, a stamp that lists no firmwares, or no number to compare with: one warning line saying
# which, and the build goes on. Nothing is fetched and the updater never runs from here - an SDK changes
# only when a person runs it.
# (tools/test_update_sdk.py runs this script over stand-in SDKs until its first compile.)
SDK_STAMP="$SDK/PMS-CRT.txt"
FW_PROMISED="$(sed -n 's/^PS5_FW_SUPPORTED *= *"\([0-9.]*\)".*/\1/p' "$HERE/../../companion/server.py" 2>/dev/null | head -n 1 || true)"
SDK_KNOWS="$(sed -n 's/^firmwares=//p' "$SDK_STAMP" 2>/dev/null | head -n 1 | tr -d '\r' || true)"
SDK_CRT_SHA="$(sed -n 's/^crt1_sha256=//p' "$SDK_STAMP" 2>/dev/null | head -n 1 | tr -d '\r' || true)"
SDK_CRT_NOW="$(sha256sum "$SDK/target/lib/crt1.o" 2>/dev/null | cut -d' ' -f1 || true)"
if [ ! -f "$SDK_STAMP" ]; then
  echo "WARNING: the PS5 SDK has no PMS-CRT.txt, so nothing says whether it knows firmware ${FW_PROMISED:-PS5_FW_SUPPORTED} - building anyway; bash ps5-app/update-sdk-wsl.sh --check tells, and running it once without --check writes the file." >&2
elif [ -z "$SDK_CRT_SHA" ] || [ "$SDK_CRT_SHA" != "$SDK_CRT_NOW" ]; then
  echo "WARNING: the PS5 SDK's PMS-CRT.txt does not describe its crt1.o, so nothing says whether it knows firmware ${FW_PROMISED:-PS5_FW_SUPPORTED} - building anyway; bash ps5-app/update-sdk-wsl.sh --check tells." >&2
elif [ -z "$SDK_KNOWS" ]; then
  echo "WARNING: the PS5 SDK's PMS-CRT.txt lists no firmwares, so nothing says whether it knows firmware ${FW_PROMISED:-PS5_FW_SUPPORTED} - building anyway; running bash ps5-app/update-sdk-wsl.sh once without --check writes a new one." >&2
elif [ -z "$FW_PROMISED" ]; then
  echo "WARNING: companion/server.py names no PS5_FW_SUPPORTED, so the firmwares the PS5 SDK knows were not compared with it - building anyway." >&2
else
  case " $SDK_KNOWS " in
    *" $FW_PROMISED "*) ;;
    *)
      echo "ABORT: the PS5 SDK does not know firmware $FW_PROMISED (PS5_FW_SUPPORTED in companion/server.py; its PMS-CRT.txt stops at ${SDK_KNOWS##* }), so this ELF would not start there - run  bash ps5-app/update-sdk-wsl.sh  once, then build again." >&2
      exit 1 ;;
  esac
fi

# python3 is not optional. Without it this script used to skip the version stamp, the UI gate
# and BOTH bundle generators and then link anyway - shipping whatever web_bundle.h and
# cheats.pack happened to be lying around, which is precisely the stale-UI failure the gate
# below exists to stop.
if ! command -v python3 >/dev/null 2>&1; then
  echo "ABORT: python3 is not installed in WSL (sudo apt install python3). The build gates and the bundle generators need it." >&2
  exit 1
fi

# EACH BUNDLE IS WRITTEN IN A FOLDER OF THIS BUILD'S OWN AND RENAMED WHEN IT IS WHOLE. A generator
# writes its file from the start to the end, so a build that was stopped in the middle (Ctrl+C, a full
# disk, WSL shut down) left an empty or cut-off bundle at the real name - newer than its generator, so it
# was kept, and every later build stopped in the syntax pass until someone deleted it by hand. The folder
# carries this build's process id, so two builds at once cannot rename each other's half file, and goes
# when the script ends. cheats.pack goes in before cheat_bundle.h, the file that is asked about.
#
# A build that is KILLED (kill -9, WSL shut down) runs no trap and leaves its folder, up to 48 MB. The
# next build removes every such folder whose process is gone - one whose process still runs is another
# build's. Until then it is no change to the repository: the folder's own .gitignore covers all of it.
BUNDLE_TMP="$HERE/bundles.tmp.$$"
trap 'rm -rf "$BUNDLE_TMP"' EXIT
for d in "$HERE"/bundles.tmp.[0-9]*; do
  if [ -d "$d" ] && ! kill -0 "${d##*.}" 2>/dev/null; then rm -rf "$d" || true; fi
done
mkdir -p "$BUNDLE_TMP"
echo '*' > "$BUNDLE_TMP/.gitignore"
make_web_bundle() {
  python3 "$HERE/gen_web_bundle.py" "$HERE/../../web" "$BUNDLE_TMP/web_bundle.h" \
    && mv -f "$BUNDLE_TMP/web_bundle.h" "$HERE/web_bundle.h"
}
make_cheat_bundle() {
  python3 "$HERE/gen_cheat_bundle.py" "$HERE/../../assets/cheats" "$BUNDLE_TMP/cheat_bundle.h" "$BUNDLE_TMP/cheats.pack" \
    && mv -f "$BUNDLE_TMP/cheats.pack" "$HERE/cheats.pack" \
    && mv -f "$BUNDLE_TMP/cheat_bundle.h" "$HERE/cheat_bundle.h"
}
# <bundle> <its generator>: there, whole (its last line is the include guard's #endif - a bundle an
# older build left cut off is made again) and not older than the generator.
bundle_kept() {
  [ "$(tail -n 1 "$1" 2>/dev/null | tr -d '\r\000')" = "#endif" ] && [ ! "$2" -nt "$1" ]
}

# A FRESH CHECKOUT HAS NO BUNDLES YET. web_bundle.h and cheat_bundle.h are generated and gitignored,
# and server.c includes both, so the syntax pass below could not even open them on a clone that was
# never built: the build stopped there, before anything was made. Make them first when they are
# missing, cut off or older than their generator. Both are made again further down, after the version
# stamp and the UI gates, so what the ELF embeds is exactly what it always was.
# (tools/test_build_bundles.py runs this part in every one of those states.)
if ! bundle_kept "$HERE/web_bundle.h" "$HERE/gen_web_bundle.py"; then
  make_web_bundle || { echo "ABORT: could not make web_bundle.h for the syntax pass." >&2; exit 1; }
fi
if ! bundle_kept "$HERE/cheat_bundle.h" "$HERE/gen_cheat_bundle.py"; then
  make_cheat_bundle || { echo "ABORT: could not make cheat_bundle.h for the syntax pass." >&2; exit 1; }
fi

# A FAST SYNTAX PASS BEFORE ANY OF THE SLOW WORK. A typo in server.c used to surface only after
# the installer build and both bundle generators - minutes in. -fsyntax-only never reaches the
# assembler, so the .incbin'd blobs do not matter here. An undeclared Sony function is an error
# on clang 18 already; the flag says so in writing, because an inferred signature that compiles
# as an implicit int(...) call is exactly how a guessed syscall crashed the console once.
for src in server.c installer_probe.c; do
  "$SDK/bin/prospero-clang" -Wall -DPORT="$PORT" -fsyntax-only -Werror=implicit-function-declaration \
    "$HERE/$src" "$HERE/jb.c" || { echo "ABORT: $src does not compile - fix it before the bundles are rebuilt." >&2; exit 1; }
done

# THE SPAWNED INSTALLER FIRST. payload_bundle.h .incbin's payloads/pms-installer.elf straight into
# this ELF, so building the shop without rebuilding the installer ships a new shop carrying an old
# installer - and nothing anywhere says so. It was built by hand until 3.31.0, and it drifted.
bash "$HERE/build-installer-wsl.sh"

TOOLS="$HERE/../../tools"

# Keep the UI's version in step with the shipping one: it used to carry a stale hardcoded
# number that flashed on every load before /api/health answered. FATAL now - as a warning it
# scrolled past, and an ELF went out reporting a version the companion did not.
python3 "$TOOLS/stamp_version.py" || { echo "ABORT: could not stamp the version into the UI / server.c / homebrew.js." >&2; exit 1; }

# A page whose script will not parse blanks the app on every device while the server
# keeps answering normally - so refuse to embed one.
python3 "$TOOLS/check_web.py" || { echo "ABORT: the UI script is broken - not building." >&2; exit 1; }

# The two style gates the changelog cites. They were never run by any build until now.
python3 "$TOOLS/i18n_report.py" --check --allow-pending || { echo "ABORT: a language is missing keys the app uses - not building." >&2; exit 1; }
python3 "$TOOLS/message_report.py" --check || { echo "ABORT: a user-facing message is off house style - not building." >&2; exit 1; }

# A PS5 game must not offer a PS4 tab in its mods section. The rule lives in one line of
# modsTabConsoles(), which defers to eligibleConsoles() - so an edit to EITHER can undo it,
# and the symptom only appears on a two-console fleet, for one class of title.
python3 "$TOOLS/test_mods_tabs.py" || { echo "ABORT: the mods console tabs offer the wrong consoles." >&2; exit 1; }

# The PS4 shares THIS file's cheat engine through a generated header. If an edit here moves or
# renames a function the extractor looks for, the PS4 silently stops getting it - so this build
# fails too, not only the PS4 one. The failure belongs where the change was made.
python3 "$TOOLS/ps4_sync_cheat_core.py" --check \
  || { echo "ABORT: the PS4's cheat_core.h no longer matches this file - re-run tools/ps4_sync_cheat_core.py" >&2; exit 1; }
python3 "$TOOLS/ps4_sync_github_lane.py" --check \
  || { echo "ABORT: the PS4's github_lane.h no longer matches this file - re-run tools/ps4_sync_github_lane.py" >&2; exit 1; }

# Following a console that changed address is the only code allowed to REWRITE one, so its
# refusals matter as much as its successes - see the test for the nine cases.
python3 "$TOOLS/test_console_tracker.py" || { echo "ABORT: the console tracker would mis-address a console." >&2; exit 1; }

# The 304 lane, and the two copies of etag_matches() that must stay identical.
python3 "$TOOLS/test_etag.py" || { echo "ABORT: the conditional-GET lane is broken, or the two copies have drifted." >&2; exit 1; }

# THE RELEASE NOTES THE PAGE SHOWS (4.0.4): web/assets/release-notes.json is written from docs/release-notes for the
# version just stamped, so this ELF carries the notes of its own version - never the last build's. A version with no
# note of its own stops the build here, as tools/release.py would stop the release.
python3 "$TOOLS/gen_release_notes.py" || { echo "ABORT: the release notes for the page could not be written (docs/release-notes)." >&2; exit 1; }

# Embed the current web/ UI into the ELF (self-extracted to WEB_ROOT on boot) so loading the ELF
# updates the PS5 UI with no separate push. Regenerate the bundle header from web/ first.
make_web_bundle || { echo "ABORT: could not regenerate web_bundle.h - refusing to ship a console UI that is older than web/index.html." >&2; exit 1; }
# The cheat pack is .incbin'd the same way. A failure here used to be a warning, which meant an
# ELF could ship a stale 32 MB cheats.pack with no failure anywhere. Same rule as the UI.
make_cheat_bundle || { echo "ABORT: could not regenerate the cheat bundle - refusing to ship a stale cheats.pack." >&2; exit 1; }

# Link set mirrors the known-working reference implementation: the installer appears to need the
# wider system-library context, not AppInstUtil alone. -lSceRegMgr is gone: grep finds no RegMgr
# symbol in server.c or jb.c, and the install drive is the console's own setting with no registry
# key behind it. -g, never -O2 - see the installer.
# -ffile-prefix-map: the DWARF that -g emits records the ABSOLUTE path of every header the
# SDK pulled in, which put the build account's home directory inside a 45 MB binary published
# on a release page. This rewrites recorded paths only - it does not touch codegen, so the
# rule above (-g, never -O2, because -O2 breaks installs) still holds.
"$SDK/bin/prospero-clang" -Wall -g -ffile-prefix-map="$HOME"=/build -DPORT="$PORT" \
  -o "$HERE/PKG-MUTANT-SHOP.elf" "$HERE/server.c" "$HERE/jb.c" \
  -lkernel_sys -lSceNotification -lSceUserService -lSceSystemService \
  -lSceAppInstUtil -lScePad -lSceSsl -lSceHttp

# NO CONSOLE TAKES A PAYLOAD OF OVER 64 MiB (PLACE_MAX_BYTES in server.c: place and apply refuse it), and this ELF is one:
# past that no PC and no phone could update the shop any more. Two MiB are kept free. A build over it is removed,
# so that nothing can ship it.
ELF_MAX=$((62 * 1024 * 1024))
ELF_SIZE="$(stat -c %s "$HERE/PKG-MUTANT-SHOP.elf")"
if [ "$ELF_SIZE" -ge "$ELF_MAX" ]; then
  rm -f "$HERE/PKG-MUTANT-SHOP.elf"
  echo "ABORT: the ELF is $ELF_SIZE bytes, over $ELF_MAX - a console refuses a payload of over 64 MiB. Pack or leave out something payload_bundle.h embeds." >&2
  exit 1
fi
echo "BUILT: $HERE/PKG-MUTANT-SHOP.elf ($ELF_SIZE bytes)"
file "$HERE/PKG-MUTANT-SHOP.elf"
