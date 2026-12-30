#!/usr/bin/env bash
# Build the whole PS4 side, in the one order that works.
#
# THREE THINGS COME OUT OF HERE, and they depend on each other in a line, not a circle:
#
#   0. pms-agent.prx                  the in-game agent, embedded by the PS4 ELF
#   1. IV0000-PKGM00001_00-...pkg     the home-screen app (the tile), carrying NO shop
#   2. PKG-MUTANT-SHOP-PS4.elf        the shop, carrying (1) and installing it on boot
#
# HOW THE CYCLE IS BROKEN. The ELF must carry the tile package and install it (as the PS5 ELF does
# with its tile), AND pressing the icon must start the shop with every PC off. The tile does the
# second WITHOUT carrying a shop: when the shop is not answering, the icon fetches THIS ELF back
# from /data/payloads - directly, or over GoldHEN's FTP on loopback - and hands it to the loader.
# So the ELF contains the package and the package contains no ELF: nothing contains itself, and the
# sizes do not grow with every rebuild. See ps4-app/tile-pkg/pms/main.c.
#
# Usage (WSL):  bash ps4-app/build-all-wsl.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "======== 0/2  the in-game agent plugin (the PS4 ELF embeds it)"
# FIRST, because the ELF .incbin's the .prx and an incbin of a stale file is a silent regression:
# the shop would lay down last build's agent and report success.
bash "$HERE/plugin/build-wsl.sh"

echo
echo "======== 1/2  the home-screen app package (carries no shop)"
bash "$HERE/tile-pkg/build-wsl.sh"

echo
echo "======== 2/2  the PS4 shop ELF (carries the package)"
bash "$HERE/onconsole/build-wsl.sh"

echo
echo "======== done"
ls -l "$HERE/tile-pkg/IV0000-PKGM00001_00-PKGMUTANTSHOP001.pkg" \
      "$HERE/onconsole/PKG-MUTANT-SHOP-PS4.elf"
