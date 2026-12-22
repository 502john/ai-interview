# AI-assisted coding interview practice

**Browse the exercises: [502john.github.io/ai-interview](https://502john.github.io/ai-interview/)**

Mock interviews for AI-assisted coding rounds, run by Claude Code inside real, runnable repos.
Claude plays the interviewer and, when you ask, the in-interview AI assistant. You investigate the
code, clarify the task, reproduce bugs, make a narrow change and prove it with tests. Then you
get a scored debrief and a short teaching recap.

The exercises are invented for practice. They aren't any company's real interview questions, and
practice scores don't predict hiring outcomes.

## Setup

You need three things: **Claude Code**, **Python 3.10+** and **git**.

1. **Install the tools.**
   - Claude Code: the [VS Code extension](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code)
     or the [CLI](https://code.claude.com/docs/en/setup).
   - macOS and Linux: Python and git are usually there already. Check with `python3 --version` and `git --version`.
   - Windows: install [Git for Windows](https://git-scm.com/download/win) (Claude Code uses its Git Bash)
     and Python from [python.org](https://www.python.org/downloads/), ticking **"Add python.exe to PATH"**.
     Check with `py --version` and `git --version`.
2. **Get the repo and open the folder.** Claude needs to run commands inside it.
   ```sh
   git clone https://github.com/502john/ai-interview.git
   cd ai-interview
   code .        # VS Code; or run `claude` here for the CLI
   ```
   In VS Code, open the Claude Code panel *from this folder*, not from another project.
3. **Say hi.** Type "I'm new, what do I do?". Claude checks your setup, shows a short welcome and
   points you to [What is an AI interview?](https://502john.github.io/ai-interview/#what).

## Quick start

1. Open the repo in Claude Code (see *Setup*).
2. Pick one:
   - **Use a library exercise:** say "run lrucache" (see [library/README.md](library/README.md)).
     Claude installs it into `me/` and starts the clock.
   - **Build a new one:** say "make me a new small bug hunt I haven't done". Claude checks the
     catalog for unused genres, builds and verifies the exercise, then tells you to start a fresh chat
     and type `/mock-interview run <name>`.
3. During the interview, prefix requests to the assistant with `AI:`. You can also say "hint",
   "pause", or "END INTERVIEW".

The library is online at [502john.github.io/ai-interview](https://502john.github.io/ai-interview/). To build it locally: `python3 -I tools/catalog.py site && open _site/index.html`.

## Layout

```
.claude/skills/mock-interview/
  SKILL.md          how Claude builds, runs and debriefs (start here to change behaviour)
  interviewer.md    interviewer behaviour, candidate workflow, debrief rubric
  tasks/            one file per task: bug-hunt, spec-driven, productionize, explain
  platforms/        environment constraints (e.g. hackerrank: no git history, ZIP import)
  profiles/         timing and round shapes (default: ~45 working minutes for a small exercise)
  genres.json       controlled vocabulary: rounds, sizes, difficulty, domains, bug classes, traits
library/<name>/     shareable exercises: repo.bundle, TICKET.md or tickets/, exercise.json, key.tar.gz
site/               the library page (shelf.html), its notes (content/) and colour palettes
.github/            CI: runs tools/verify.sh on every pull request
tools/              install_exercise.py, publish_exercise.py, catalog.py, export_transcript.py, verify.sh
me/                 YOUR practice space, gitignored: exercises, answer keys, progress, transcripts
```

Everything outside `me/` is shareable. Everything inside `me/` stays on your machine:
- `me/exercises/<name>/` holds the repos you work in. `main` is the handed-out state, and each
  attempt goes on its own `attempt_N` branch.
- `me/keys/<name>/` holds the answer keys. They're hidden in VS Code by `.vscode/settings.json`.
- `me/progress/` holds your profile and history, which Claude uses to aim new exercises at your
  weak spots, and `sessions.jsonl`: one line per session with the date, exercise, score and score
  breakdown. Only numbers and ids, so you can publish it as a score timeline if you want.
- `me/transcripts/` holds exported interview transcripts.

## Genres and the catalog

Each exercise carries metadata from a fixed vocabulary, so a person or an LLM can query what
exists and build something new:

- **Spoiler-free fields:** `library/<name>/exercise.json` has a short `name` and a `long_name`,
  the round (`existing-code`, `new-code`, `system-design`), its tasks (one or more), size
  (`small`, `large`), difficulty (`easy`, `medium`, `hard`), domain, problem family, ticket and `version`.
- **Spoiler fields:** bug classes and traits are kept inside each answer key (`key.json`).
- **Vocabulary:** `genres.json` defines every allowed value. Tasks and platforms are simply
  the file names in `tasks/` and `platforms/`.

```sh
python3 -I tools/catalog.py list      # what exists, what you've done
python3 -I tools/catalog.py suggest   # unused tasks, domains, bug classes (never names an exercise's bugs)
python3 -I tools/catalog.py json      # published exercises as one JSON document (--include-private adds yours)
python3 -I tools/catalog.py check     # validate metadata and your session log against the vocabulary
python3 -I tools/catalog.py site      # build the library page into _site/index.html
sh tools/verify.sh                    # everything CI checks: metadata, index, page, clean install of every exercise
```

## Extending

- **New task** (e.g. a lesson from a real round): add `tasks/<id>.md` with sections for the task, what's handed out,
  building, interviewer notes and rubric. Copy an existing task file.
- **New platform or company shape:** add `platforms/<id>.md` or `profiles/<id>.md`.
- **New vocabulary:** add domains, bug classes or traits to `genres.json`.
- **Share an exercise you built:** ask Claude to publish it, or run
  `python3 -I tools/publish_exercise.py <name>` and then `python3 -I tools/catalog.py index`.
  Publishing bundles `main` only, strips your run data from the notes, and refuses if personal
  paths or details remain anywhere in the repo's history. Run `sh tools/verify.sh` before
  committing; CI runs it too, and fails if an already-published file is edited in place.
