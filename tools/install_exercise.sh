#!/bin/sh
# Install a library exercise into your personal space (me/), ready to run.
#   sh tools/install_exercise.sh <name>
# Creates me/exercises/<name> (git repo, main = handed-out state, you on attempt_1, .venv ready)
# and me/keys/<name> (answer key, hidden from the IDE by .vscode/settings.json).
# A failed install removes what it created, so it can simply be run again.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
N=${1:?usage: sh tools/install_exercise.sh <name>   (see library/README.md)}
L="$ROOT/library/$N"; E="$ROOT/me/exercises/$N"; K="$ROOT/me/keys/$N"
[ -f "$L/repo.bundle" ] || { echo "no library exercise '$N'. Available:"; ls "$ROOT/library" | grep -v README; exit 1; }
[ -e "$E" ] && { echo "$E already exists. To retry: git -C '$E' switch -c attempt_<N+1> main"; exit 1; }

NEW_KEY=no
cleanup() {
  status=$?
  if [ "$status" -ne 0 ]; then
    rm -rf "${E:?}"
    [ "$NEW_KEY" = yes ] && rm -rf "${K:?}"
    echo "install of $N failed; removed the partial install. Fix the error above and run it again." >&2
  fi
}
trap cleanup EXIT

git clone -q -b main "$L/repo.bundle" "$E"
git -C "$E" remote remove origin

if [ -e "$K" ]; then
  echo "keeping existing key at me/keys/$N"
else
  NEW_KEY=yes
  mkdir -p "$K"
  tar -xzf "$L/key.tar.gz" -C "$K"
  cp "$L/exercise.json" "$K/exercise.json"
fi

# The canonical hand-out lives in the key folder and is never edited during a run; retries restore from it.
mkdir -p "$K/handout"
if [ -f "$L/TICKET.md" ] && [ ! -f "$K/handout/TICKET.md" ]; then cp "$L/TICKET.md" "$K/handout/TICKET.md"; fi
if [ -d "$L/tickets" ] && [ ! -d "$K/handout/tickets" ]; then cp -R "$L/tickets" "$K/handout/tickets"; fi

# The candidate's copy stays out of git. An explain round starts with no ticket: it waits in the key until phase 2.
if ! grep -q '"explain"' "$L/exercise.json"; then
  if [ -f "$K/handout/TICKET.md" ]; then cp "$K/handout/TICKET.md" "$E/TICKET.md"; echo "TICKET.md" >> "$E/.git/info/exclude"; fi
  if [ -d "$K/handout/tickets" ]; then cp -R "$K/handout/tickets" "$E/tickets"; echo "tickets/" >> "$E/.git/info/exclude"; fi
fi

python3 -m venv "$E/.venv"
for r in requirements-dev.txt requirements.txt; do
  if [ -f "$E/$r" ]; then "$E/.venv/bin/pip" install -q --disable-pip-version-check -r "$E/$r"; fi
done
git -C "$E" switch -q -c attempt_1

# The handed-out tests must pass on the buggy code; if they don't, the install is broken.
if out=$(cd "$E" && .venv/bin/python -m pytest -q -p no:cacheprovider 2>&1); then
  echo "installed $N: me/exercises/$N on attempt_1; $(printf '%s\n' "$out" | tail -1)"
else
  printf '%s\n' "$out" | tail -20 >&2
  echo "the handed-out tests fail, so this package is broken." >&2
  exit 1
fi
