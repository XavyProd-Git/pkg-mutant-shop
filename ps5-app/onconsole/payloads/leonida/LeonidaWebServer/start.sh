#!/bin/sh
# Leonida Web Server: macOS and Linux. Double-click "Start-macOS.command" on a Mac, or run:  sh start.sh
cd "$(dirname "$0")" || exit 1
if ! command -v node >/dev/null 2>&1; then
  echo "Node.js is not installed. Install the LTS version from https://nodejs.org (or your package manager) and start this again."
  exit 1
fi
while :; do
  node server.mjs
  rc=$?
  if [ "$rc" -ge 2 ]; then echo; echo "The server could not start. Read the message above."; exit 1; fi
  echo; echo "The server stopped. Starting it again in 3 seconds. Press Ctrl+C to quit."
  sleep 3 || exit 0
done
