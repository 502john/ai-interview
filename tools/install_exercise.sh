#!/bin/sh
# Install a library exercise into your personal space (me/), ready to run.
#   sh tools/install_exercise.sh <name>
# Creates me/exercises/<name> (git repo, main = handed-out state, you on attempt_1, .venv ready)
# and me/keys/<name> (answer key, hidden from the IDE by .vscode/settings.json).
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
N=${1:?usage: sh tools/install_exercise.sh <name>   (see library/README.md)}
L="$ROOT/library/$N"; E="$ROOT/me/exercises/$N"; K="$ROOT/me/keys/$N"
[ -f "$L/repo.bundle" ] || { echo "no library exercise '$N'. Available:"; ls "$ROOT/library" | grep -v README; exit 1; }
[ -e "$E" ] && { echo "$E already exists. To retry: git -C '$E' switch -c attempt_<N+1> main"; exit 1; }

git clone -q -b main "$L/repo.bundle" "$E"
git -C "$E" remote remove origin
if [ -f "$L/TICKET.md" ]; then cp "$L/TICKET.md" "$E/TICKET.md"; echo "TICKET.md" >> "$E/.git/info/exclude"; fi

if [ -e "$K" ]; then echo "keeping existing key at me/keys/$N"
else mkdir -p "$K" && tar -xzf "$L/key.tar.gz" -C "$K" && cp "$L/exercise.json" "$K/exercise.json"; fi

python3 -m venv "$E/.venv"
for r in requirements-dev.txt requirements.txt; do
  [ -f "$E/$r" ] && "$E/.venv/bin/pip" install -q --disable-pip-version-check -r "$E/$r"
done
git -C "$E" switch -q -c attempt_1
echo "installed $N: me/exercises/$N on attempt_1; $(cd "$E" && .venv/bin/python -m pytest -q -p no:cacheprovider 2>&1 | tail -1)"
