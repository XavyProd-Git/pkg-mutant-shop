#!/usr/bin/env bash
# Refresh the ps5-payload-dev SDK, because the console's firmware moves and ours does not.
#
# WHY THIS EXISTS. build-wsl.sh fetches the SDK exactly once - `if [ ! -d ~/sdk/ps5-payload-sdk ]` -
# so the toolchain stays pinned to whatever was current the day the machine was set up, and nothing
# ever says otherwise. The SDK is where the KERNEL OFFSETS PER FIRMWARE live: crt1.o carries a
# switch on kernel_get_fw_version() and returns -ENOSYS for a firmware it has never heard of, so our
# ELF cannot establish kernel read/write and dies before it reaches its own first log line.
#
# Measured 2026-10-01 on our PS5: the console was updated past 13.40, the installed SDK knew
# up to 13.40, and from then on Payload Manager accepted all 45 MB of the shop and started nothing -
# no process, no boot line, no notification, four times running. The payloads that kept working were
# third-party builds that had been rebuilt for the new firmware; an old third-party one (ps5debug-NG
# v1.3.2) failed exactly like ours, which is worth remembering because it makes "is it our code or
# the console" look answered when it is not. Nothing about our own source was wrong.
#
# THE LATEST RELEASE IS NOT ALWAYS ENOUGH (4.0.2). Read 2026-12-27: the latest SDK release, v0.50 of
# 2026-11-19, stops at firmware 14.22; 14.23, 14.40 and 14.42 were only on upstream master (crt/kernel.c,
# 2026-11-29 and 2026-12-23), so anything built from v0.50 gets -ENOSYS from its crt on a 14.42 PS5 before
# main() - which is what a build of ours from an SDK that stopped at 13.60 was seen doing there: loaded,
# then nothing. So after unpacking the latest release this reads the firmware list of master's
# crt/kernel.c, and when master names firmwares the release lacks - and drops none it has - it builds
# ONLY crt1.o from master, with the SDK's own crt Makefile and LLVM_CONFIG pointed at the clang shim:
# exactly the hand build that started on a 14.42 console, and byte for byte the same crt1.o (sha256
# ac2734a4..., master dfcd88c, clang 18). The release's own crt1.o stays beside it as crt1.o.<tag>;
# everything else in the SDK is the release's.
#
# IT WRITES DOWN WHAT IT DID. PMS-CRT.txt inside the installed SDK names the release, the master commit,
# which crt1.o went in (with its sha256) and the firmwares that crt1.o knows - read from upstream's
# SOURCE. --check reports from that file. It used to decode BCD-shaped immediates out of crt1.o, which
# cannot work: the compiler turns a run of `case` labels into a range compare or a jump table, so most
# firmwares never appear as an immediate - that check called 14.23, 14.40 and 14.42 missing from an SDK
# that had all three. An SDK with no stamp (installed before 4.0.2, or by hand) is matched by its
# crt1.o against the crt1.o of each recent release zip; the list is then upstream's source for that tag.
#
# SAFETY. Everything is staged in a folder beside the installed SDK and swapped in only at the end - once
# the release is unpacked, crt1.o is built and a test program has linked against the result. Until then
# the installed SDK is not touched, and any failure leaves it exactly as it was. The SDK that is replaced
# is kept as <sdk>.bak-<date>. No build script runs this, and it refuses to replace an SDK unless a person
# started it - from a terminal, or with PMS_SDK_YES=1 when a person asked for it through something else
# (tools/test_update_sdk.py holds it to both).
#
# THE BUILD READS THE STAMP. ps5-app/onconsole/build-wsl.sh stops before it compiles anything when
# PMS-CRT.txt lists firmwares and PS5_FW_SUPPORTED is not one of them, and warns when there is no stamp
# (4.0.2). It never runs this script and never fetches anything: an SDK changes only when a person runs it.
#
# Usage (WSL):  bash ps5-app/update-sdk-wsl.sh [--check]
#   --check   say which firmwares the installed SDK knows and what upstream has; change nothing.
#
# Settings (environment) - the defaults are what the build uses; the rest is for a test or a second
# toolchain:
#   PMS_PS5_SDK     the SDK folder               (default ~/sdk/ps5-payload-sdk, what build-wsl.sh uses)
#   PMS_CLANG_BIN   clang's bin folder           (default ~/clang18/usr/lib/llvm-18/bin)
#   PMS_SDK_TAG     install this release instead of the latest
#   PMS_SDK_YES     1 = a person asked for this update (needed when there is no terminal)
#   PMS_SDK_REPO    upstream's git repository    (default https://github.com/ps5-payload-dev/sdk.git)
#   PMS_SDK_GITHUB  upstream's release pages     (default https://github.com/ps5-payload-dev/sdk)
#   PMS_SDK_RAW     upstream's raw files         (default https://raw.githubusercontent.com/ps5-payload-dev/sdk)
set -u
set -o pipefail

SDK="${PMS_PS5_SDK:-$HOME/sdk/ps5-payload-sdk}"
BIN="${PMS_CLANG_BIN:-$HOME/clang18/usr/lib/llvm-18/bin}"
REPO="${PMS_SDK_REPO:-https://github.com/ps5-payload-dev/sdk.git}"
WEB="${PMS_SDK_GITHUB:-https://github.com/ps5-payload-dev/sdk}"
RAW="${PMS_SDK_RAW:-https://raw.githubusercontent.com/ps5-payload-dev/sdk}"
ASSET="ps5-payload-sdk.zip"
STAMP_NAME="PMS-CRT.txt"
HERE="$(cd "$(dirname "$0")" && pwd)"
SERVER_PY="$HERE/../companion/server.py"
LOOKBACK=15            # an unstamped crt1.o is compared with this many releases, newest first

case "${1:-}" in
  "") MODE=update ;;
  --check) MODE=check ;;
  *) echo "usage: bash $0 [--check]" >&2; exit 2 ;;
esac

WORK="$(mktemp -d "${TMPDIR:-/tmp}/pms-ps5-sdk.XXXXXX")" || { echo "ABORT: no temporary folder" >&2; exit 1; }
STAGE=""
cleanup() { rm -rf "$WORK"; if [ -n "$STAGE" ]; then rm -rf "$STAGE"; fi; }
trap cleanup EXIT
trap 'exit 130' INT TERM
# NOTHING BELOW DEPENDS ON THE FOLDER IT WAS STARTED FROM. Started inside a git worktree made on Windows
# (its .git file names a C:/ path WSL's git cannot follow), every `git ls-remote` died before it read its
# URL; and Python puts the current folder first on its module path. So: absolute paths, then the
# temporary folder, and Python isolated (-I).
case "$SDK" in /*) ;; *) SDK="$PWD/$SDK" ;; esac
case "$BIN" in /*) ;; *) BIN="$PWD/$BIN" ;; esac
cd "$WORK" || { echo "ABORT: no temporary folder" >&2; exit 1; }

say() { printf '%s\n' "$*"; }
die() { printf 'ABORT: %s\n' "$*" >&2; exit 1; }
vsort() { sort -u -t. -k1,1n -k2,2n; }
words() { tr '\n' ' ' | sed 's/^ *//; s/ *$//'; }
lines() { tr ' ' '\n' | sed '/^$/d'; }
list10() { xargs -n 10 | sed 's/^/   /'; }
sha256() { sha256sum "$1" 2>/dev/null | cut -d' ' -f1; }
stamp_get() { sed -n "s/^$2=//p" "$1" 2>/dev/null | head -n 1; }
clang_libs() { printf '%s' "$BIN/../lib:$BIN/../../x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"; }

# THE FIRMWARE LIST IS UPSTREAM'S `case` LABELS. crt/kernel.c switches on kernel_get_fw_version() &
# 0xffff0000 and returns -ENOSYS for anything it has no case for; every label is BCD, 0x14420000 being
# 14.42. Read from the source, never from crt1.o. Prints one firmware per line, oldest first.
fw_list() {
  grep -oiE 'case[[:space:]]+0x[0-9a-f]{7,8}[[:space:]]*:' "$1" 2>/dev/null \
    | grep -oiE '0x[0-9a-f]+' \
    | while read -r v; do
        n=$(( v ))
        [ $(( n & 0xFFFF )) -eq 0 ] || continue
        printf '%x.%02x\n' $(( (n >> 24) & 0xFF )) $(( (n >> 16) & 0xFF ))
      done \
    | grep -E '^[0-9]{1,2}\.[0-9]{2}$' | vsort
}

fetch() {   # fetch URL FILE [SECONDS] - true when FILE holds a non-empty answer
  rm -f "$2"
  curl -fsSL --retry 2 --connect-timeout 20 --max-time "${3:-120}" -o "$2" "$1" 2>/dev/null && [ -s "$2" ]
}

ref_list() {   # ref_list REF - the firmware list of upstream's crt/kernel.c at a tag or commit
  local f
  f="$WORK/kernel-$(printf '%s' "$1" | tr -c 'A-Za-z0-9._-' '_').c"
  fetch "$RAW/$1/crt/kernel.c" "$f" 60 && fw_list "$f"
}

latest_tag() {   # the newest release, by the page GitHub redirects "latest" to
  if [ -n "${PMS_SDK_TAG:-}" ]; then printf '%s\n' "$PMS_SDK_TAG"; return 0; fi
  local loc
  loc="$(curl -sSI --connect-timeout 20 --max-time 40 "$WEB/releases/latest" 2>/dev/null \
         | tr -d '\r' | sed -n 's/^[Ll]ocation:[[:space:]]*//p' | tail -n 1)"
  case "$loc" in
    */releases/tag/?*) printf '%s\n' "${loc##*/releases/tag/}" ;;
    *) return 1 ;;
  esac
}

# WHICH RELEASE SHIPPED THIS crt1.o. Only the zip's directory is read (size and CRC of each member, a few
# hundred KB of a 9 MB file, by HTTP ranges); a crt1.o equal in both to a release's is that release's.
release_of_crt() {   # release_of_crt CRT1O - prints the tag
  local tags
  tags="$(git ls-remote --tags --refs "$REPO" 2>/dev/null | sed 's#.*refs/tags/##' | sort -V -r | head -n "$LOOKBACK")"
  [ -n "$tags" ] || return 1
  # shellcheck disable=SC2086
  python3 -I - "$1" "$WEB" "$ASSET" $tags <<'PY'
import io, sys, urllib.request, zipfile, zlib

crt, web, asset, tags = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
with open(crt, "rb") as f:
    data = f.read()
want = (len(data), zlib.crc32(data) & 0xFFFFFFFF)
UA = {"User-Agent": "pms-sdk-check"}


class Remote(io.RawIOBase):
    """A release zip read in pieces: zipfile needs only its end and its directory."""

    def __init__(self, url):
        req = urllib.request.Request(url, headers=dict(UA, Range="bytes=0-0"))
        r = urllib.request.urlopen(req, timeout=40)
        rng = r.headers.get("Content-Range") or ""
        self.url, self.pos = r.geturl(), 0
        if getattr(r, "status", None) == 206 and "/" in rng:
            self.full, self.size = None, int(rng.rsplit("/", 1)[1])
            r.read()
        else:                       # no ranges there (a file:// folder, say): read it whole
            self.full = r.read()
            self.size = len(self.full)

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = {0: 0, 1: self.pos, 2: self.size}[whence] + off
        return self.pos

    def read(self, n=-1):
        end = self.size if n is None or n < 0 else min(self.size, self.pos + n)
        if end <= self.pos:
            return b""
        if self.full is not None:
            out = self.full[self.pos:end]
        else:
            req = urllib.request.Request(self.url, headers=dict(UA, Range="bytes=%d-%d" % (self.pos, end - 1)))
            out = urllib.request.urlopen(req, timeout=40).read()
        self.pos += len(out)
        return out

    def readinto(self, b):
        out = self.read(len(b))
        b[:len(out)] = out
        return len(out)


for tag in tags:
    try:
        z = zipfile.ZipFile(Remote("%s/releases/download/%s/%s" % (web, tag, asset)))
        hits = [i for i in z.infolist() if i.filename.endswith("target/lib/crt1.o")]
    except Exception:
        continue
    if any((i.file_size, i.CRC) == want for i in hits):
        print(tag)
        sys.exit(0)
sys.exit(1)
PY
}

# WHAT THE REPOSITORY PROMISES. companion/server.py PS5_FW_SUPPORTED is the number on the README and in
# the release notes; an SDK that does not know it builds an ELF that does not start there. An SDK whose
# list cannot be read - no stamp, and a crt1.o no recent release shipped (a hand build) - used to get no
# line at all, so the one question that matters went unanswered; "cannot tell" is an answer (4.0.2).
# With no SDK at all, "there is none" above has said it already.
promise() {   # promise "LIST" - one line on PS5_FW_SUPPORTED against the list
  local sup
  sup="$(sed -n 's/^PS5_FW_SUPPORTED *= *"\([0-9.]*\)".*/\1/p' "$SERVER_PY" 2>/dev/null | head -n 1)"
  [ -n "$sup" ] || return 0
  if [ -z "$1" ]; then
    if [ -f "$SDK/target/lib/crt1.o" ]; then
      say "cannot tell whether this SDK knows $sup (PS5_FW_SUPPORTED in companion/server.py) - running this script without --check writes $STAMP_NAME"
    fi
    return 0
  fi
  if printf '%s\n' "$1" | grep -Fxq "$sup"; then
    say "PS5_FW_SUPPORTED in companion/server.py is $sup - this SDK knows it."
  else
    say "WARNING: PS5_FW_SUPPORTED in companion/server.py is $sup and this SDK does not know $sup -"
    say "         an ELF built with it does not start on that firmware."
  fi
}

show_list() {   # show_list "LIST"
  say "   it knows these $(printf '%s\n' "$1" | wc -l | tr -d ' ') firmwares:"
  printf '%s\n' "$1" | list10
  say "   highest: $(printf '%s\n' "$1" | tail -n 1)"
}

check() {
  local crt="$SDK/target/lib/crt1.o" st="$SDK/$STAMP_NAME" have="" tag msha mlist missing lt ll
  say "installed SDK: $SDK"
  if [ ! -f "$crt" ]; then
    say "   there is none (no target/lib/crt1.o)"
  elif [ -f "$st" ] && [ "$(stamp_get "$st" crt1_sha256)" = "$(sha256 "$crt")" ]; then
    have="$(stamp_get "$st" firmwares | lines | vsort)"
    if [ "$(stamp_get "$st" crt1)" = "master" ]; then
      say "   release $(stamp_get "$st" release), crt1.o built from upstream master" \
          "$(stamp_get "$st" master_commit | cut -c1-10) of $(stamp_get "$st" master_date | cut -c1-10)"
    else
      say "   release $(stamp_get "$st" release), crt1.o as released"
    fi
    say "   (from $STAMP_NAME, written $(stamp_get "$st" written))"
  else
    if [ -f "$st" ]; then
      say "   $STAMP_NAME is there, but crt1.o has changed since it was written - it no longer describes this SDK"
    else
      say "   no $STAMP_NAME (installed before 4.0.2, or by hand)"
    fi
    say "   comparing crt1.o with the last $LOOKBACK releases..."
    if tag="$(release_of_crt "$crt")"; then
      have="$(ref_list "$tag")"
      if [ -n "$have" ]; then
        say "   crt1.o is the one release $tag shipped (the newest release with exactly this file) -"
        say "   the list is upstream's source for $tag"
      else
        say "   crt1.o is the one release $tag shipped, but $tag's crt/kernel.c could not be read"
      fi
    else
      say "   crt1.o is not the one any of those releases shipped (or GitHub was not reached), and no"
      say "   stamp says how it was built - which firmwares it knows cannot be read from it. Running"
      say "   this script without --check installs an SDK that says."
    fi
  fi
  if [ -n "$have" ]; then show_list "$have"; fi

  msha="$(git ls-remote "$REPO" HEAD 2>/dev/null | cut -f1 | head -n 1)"
  mlist=""
  if [ -n "$msha" ]; then mlist="$(ref_list "$msha")"; fi
  if [ -n "$mlist" ]; then
    say "upstream master (${msha:0:10}): $(printf '%s\n' "$mlist" | wc -l | tr -d ' ') firmwares, highest $(printf '%s\n' "$mlist" | tail -n 1)"
    if [ -n "$have" ]; then
      missing="$(comm -13 <(printf '%s\n' "$have" | sort) <(printf '%s\n' "$mlist" | sort) | vsort | words)"
      if [ -n "$missing" ]; then
        say "   MISSING vs upstream master: $missing"
        say "   bash ps5-app/update-sdk-wsl.sh  brings them in (the current SDK is kept)."
      else
        say "   nothing missing - this SDK knows every firmware upstream master knows"
      fi
    fi
  else
    say "upstream master: not reached - nothing to compare with"
  fi
  if lt="$(latest_tag)"; then
    ll="$(ref_list "$lt")"
    if [ -n "$ll" ]; then say "latest release: $lt, highest $(printf '%s\n' "$ll" | tail -n 1)"; fi
  fi
  promise "$have"
}

write_shim() {   # write_shim SDKDIR
  # THE CLANG SHIM LIVES INSIDE THE SDK DIRECTORY, so unpacking a new one destroys it. build-wsl.sh writes
  # it on first setup only, so a plain re-extract left a toolchain that cannot find clang - and that
  # surfaced much later as an unrelated linker error. The crt build below asks it for --bindir too.
  printf '#!/bin/bash\ncase "$1" in\n  --bindir) echo "%s";;\n  --libdir) echo "%s/../lib";;\n  *) echo "";;\nesac\n' \
    "$BIN" "$BIN" > "$1/bin/prospero-llvm-config" && chmod +x "$1/bin/prospero-llvm-config"
}

clang_links() {   # the SDK's tool wrappers (as plain copies) look for llvm-<tool>; add the missing ones
  [ -d "$BIN" ] || return 0
  local t
  for t in clang clang++ ar nm objcopy ranlib strip; do
    [ -e "$BIN/llvm-$t" ] || [ -L "$BIN/llvm-$t" ] || ln -s "$t" "$BIN/llvm-$t" 2>/dev/null || true
  done
  [ -e "$BIN/llvm-lld" ] || [ -L "$BIN/llvm-lld" ] || ln -s ld.lld "$BIN/llvm-lld" 2>/dev/null || true
}

build_crt() {   # build_crt SDKDIR - crt1.o from the master checkout, by the SDK's own crt Makefile
  make -C "$WORK/src/crt" clean >/dev/null 2>&1 || true
  LD_LIBRARY_PATH="$(clang_libs)" make -C "$WORK/src/crt" LLVM_CONFIG="$1/bin/prospero-llvm-config" crt1.o \
    >"$WORK/crt-build.log" 2>&1 && [ -s "$WORK/src/crt/crt1.o" ]
}

smoke() {   # smoke SDKDIR - a test program compiles and links against it, crt1.o included
  printf '#include <ps5/kernel.h>\nint main(void) { return kernel_get_fw_version() ? 0 : 1; }\n' > "$WORK/smoke.c"
  rm -f "$WORK/smoke.elf"
  LD_LIBRARY_PATH="$(clang_libs)" "$1/bin/prospero-clang" -Wall -o "$WORK/smoke.elf" "$WORK/smoke.c" -lkernel_sys \
    >"$WORK/smoke.log" 2>&1 && [ -s "$WORK/smoke.elf" ]
}

update() {
  local need tag when parent new zsha rel msha mdate mlist added dropped crt_from knows csha bak
  if [ ! -t 0 ] && [ "${PMS_SDK_YES:-}" != "1" ]; then
    die "this replaces the SDK every build uses, so a person starts it: run it from a terminal, or set PMS_SDK_YES=1 when a person asked for it. Nothing was changed."
  fi
  for need in curl git python3 sha256sum; do
    command -v "$need" >/dev/null 2>&1 || die "$need is not installed in WSL - nothing was changed"
  done
  tag="$(latest_tag)" || die "could not tell which SDK release is the latest (GitHub not reached) - nothing was changed"
  when="$(date +%Y%m%d-%H%M%S)"
  parent="$(dirname "$SDK")"
  mkdir -p "$parent" || die "cannot create $parent - nothing was changed"
  STAGE="$parent/.pms-sdk-stage-$when-$$"
  mkdir "$STAGE" || die "cannot create $STAGE - nothing was changed"

  say "[update] downloading release $tag..."
  fetch "$WEB/releases/download/$tag/$ASSET" "$WORK/sdk.zip" 900 \
    || die "the download of $tag failed or is empty - nothing was changed"
  python3 -I -m zipfile -t "$WORK/sdk.zip" >/dev/null 2>&1 || die "the download of $tag is not a whole zip - nothing was changed"
  zsha="$(sha256 "$WORK/sdk.zip")"
  python3 -I -m zipfile -e "$WORK/sdk.zip" "$STAGE/" || die "could not unpack $tag - nothing was changed"
  new="$STAGE/ps5-payload-sdk"
  [ -f "$new/target/lib/crt1.o" ] && [ -f "$new/bin/prospero-clang" ] \
    || die "$tag's zip holds no ps5-payload-sdk folder - nothing was changed"
  chmod +x "$new"/bin/* 2>/dev/null || true
  clang_links
  write_shim "$new" || die "could not write the clang shim - nothing was changed"

  say "[update] reading the firmware lists from upstream's source..."
  rel="$(ref_list "$tag")"
  [ -n "$rel" ] || die "could not read the firmware list of $tag (crt/kernel.c) - nothing was changed"
  git clone --quiet --depth 1 "$REPO" "$WORK/src" >"$WORK/clone.log" 2>&1 \
    || die "could not fetch upstream's source - nothing was changed"
  msha="$(git -C "$WORK/src" rev-parse HEAD)"
  mdate="$(git -C "$WORK/src" log -1 --format=%cI)"
  mlist="$(fw_list "$WORK/src/crt/kernel.c")"
  [ -n "$mlist" ] || die "could not read the firmware list of upstream master - nothing was changed"
  added="$(comm -13 <(printf '%s\n' "$rel" | sort) <(printf '%s\n' "$mlist" | sort) | vsort | words)"
  dropped="$(comm -23 <(printf '%s\n' "$rel" | sort) <(printf '%s\n' "$mlist" | sort) | vsort | words)"
  crt_from=release
  knows="$rel"
  if [ -n "$added" ] && [ -z "$dropped" ]; then
    say "[update] $tag stops at $(printf '%s\n' "$rel" | tail -n 1); upstream master ${msha:0:10} also knows: $added"
    [ -x "$BIN/clang" ] || die "building master's crt1.o needs clang at $BIN - nothing was changed"
    command -v make >/dev/null 2>&1 || die "building master's crt1.o needs make in WSL (sudo apt install make) - nothing was changed"
    say "[update] building crt1.o from master with the SDK's own crt Makefile..."
    if ! build_crt "$new"; then
      tail -n 15 "$WORK/crt-build.log" >&2
      die "crt1.o did not build from master - nothing was changed"
    fi
    cp -p "$new/target/lib/crt1.o" "$new/target/lib/crt1.o.$tag" || die "could not keep $tag's crt1.o - nothing was changed"
    cp "$WORK/src/crt/crt1.o" "$new/target/lib/crt1.o" || die "could not put master's crt1.o in - nothing was changed"
    crt_from=master
    knows="$mlist"
  elif [ -n "$dropped" ]; then
    say "[update] upstream master no longer lists $dropped - $tag's own crt1.o stays"
  else
    say "[update] upstream master knows no firmware $tag does not - $tag's own crt1.o stays"
  fi

  if [ -x "$BIN/clang" ]; then
    smoke "$new" || { tail -n 15 "$WORK/smoke.log" >&2; die "a test program does not link against the new SDK - nothing was changed"; }
    say "[update] a test program links against it"
  else
    say "[update] no clang at $BIN - the new SDK was not test-linked"
  fi

  csha="$(sha256 "$new/target/lib/crt1.o")"
  {
    say "# What this ps5-payload-sdk is. Written by ps5-app/update-sdk-wsl.sh (PKG MUTANT SHOP); its --check reads it."
    say "# Every firmware list is the case labels of upstream's crt/kernel.c, read from the source."
    say "release=$tag"
    say "release_zip_sha256=$zsha"
    say "release_firmwares=$(printf '%s\n' "$rel" | words)"
    say "master_commit=$msha"
    say "master_date=$mdate"
    say "master_firmwares=$(printf '%s\n' "$mlist" | words)"
    say "crt1=$crt_from"
    say "crt1_sha256=$csha"
    say "firmwares=$(printf '%s\n' "$knows" | words)"
    say "written=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  } > "$new/$STAMP_NAME" || die "could not write $STAMP_NAME - nothing was changed"

  bak=""
  if [ -e "$SDK" ] || [ -L "$SDK" ]; then
    bak="$SDK.bak-$when"
    [ -e "$bak" ] && die "$bak is in the way - nothing was changed"
    mv "$SDK" "$bak" || die "could not move the installed SDK aside - nothing was changed"
  fi
  if ! mv "$new" "$SDK"; then
    if [ -n "$bak" ]; then mv "$bak" "$SDK"; fi
    die "could not put the new SDK in place - the previous one is back where it was"
  fi
  rm -rf "$STAGE"
  STAGE=""

  say
  if [ "$crt_from" = "master" ]; then
    say "[update] installed release $tag with crt1.o built from upstream master ${msha:0:10} ($STAMP_NAME says so)"
  else
    say "[update] installed release $tag ($STAMP_NAME says so)"
  fi
  show_list "$knows"
  promise "$knows"
  say
  say "Now rebuild:  bash ps5-app/onconsole/build-wsl.sh"
  if [ -n "$bak" ]; then say "The previous SDK is at $bak if anything has to go back."; fi
}

if [ "$MODE" = "check" ]; then check; else update; fi
