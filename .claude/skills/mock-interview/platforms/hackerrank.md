# Platform: hackerrank

An exercise built to import into HackerRank as a Code Repository question. Use the `-hr` suffix in
the exercise name.

## Constraints
- **No git history.** The ZIP import strips `.git`, so a history puzzle is impossible. Use a
  single commit locally (for attempt branches) and give no history clues.
- **The ticket is committed** (`TICKET.md` is in the repo, not git-excluded), because the platform
  shows repo files.
- **Keep it small:** one main module, README, ticket, and starter tests that already pass.

## Export for import
From `me/exercises/<name>/` on `main`: `git archive --format=zip -o ../../keys/<name>/<name>.zip main`.
That leaves out `.git` and `.venv`. Upload the ZIP.
