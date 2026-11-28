#!/bin/bash
# Mac: double-click this file to launch the Meditation Photo Booth.
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 was not found. Install it from https://www.python.org/downloads/ and run this again."; read -r; exit 1
fi
exec python3 server.py
