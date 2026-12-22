#!/bin/sh
# Kept for macOS/Linux muscle memory. The installer is tools/install_exercise.py (works on Windows too).
exec "$(command -v python3 || command -v python)" "$(dirname "$0")/install_exercise.py" "$@"
