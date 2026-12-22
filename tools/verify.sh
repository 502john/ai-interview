#!/bin/sh
# Check the inventory: what CI runs, and what to run before publishing.
#   sh tools/verify.sh               # metadata, index, page build, clean install of every exercise
#   BASE=<commit> sh tools/verify.sh # also refuse edits to already-published files since <commit>
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
T=$(mktemp -d)
trap 'rm -rf "${T:?}"' EXIT

echo "== metadata and session log"
python3 -I tools/catalog.py check

echo "== library/README.md matches exercise.json"
cp library/README.md "$T/README.before"
python3 -I tools/catalog.py index >/dev/null
if ! cmp -s library/README.md "$T/README.before"; then
  cp "$T/README.before" library/README.md
  echo "library/README.md is stale: run python3 -I tools/catalog.py index and commit it" >&2
  exit 1
fi

echo "== page builds"
python3 -I tools/catalog.py site "$T/site/index.html"

if [ -n "${BASE:-}" ]; then
  echo "== published files are not edited in place"
  # Fixing a published exercise means a new version beside it. Retiring one (deleting it whole) is allowed.
  changed=$(git diff --name-only --diff-filter=M "$BASE" HEAD -- \
    'library/*/repo.bundle' 'library/*/key.tar.gz' 'library/*/TICKET.md' 'library/*/tickets/*')
  if [ -n "$changed" ]; then
    printf 'published files changed since %s:\n%s\n' "$BASE" "$changed" >&2
    exit 1
  fi
fi

echo "== every exercise installs cleanly and its handed-out tests pass"
mkdir -p "$T/root/tools"
cp tools/install_exercise.py "$T/root/tools/"
cp -R library "$T/root/library"
for bundle in library/*/repo.bundle; do
  name=$(basename "$(dirname "$bundle")")
  python3 "$T/root/tools/install_exercise.py" "$name"
done

echo "ok"
