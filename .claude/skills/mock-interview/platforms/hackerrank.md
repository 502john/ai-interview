# Platform: hackerrank

What the HackerRank AI-assisted coding round is like, and how to build and run exercises that
practice it. Use the `-hr` suffix in the exercise name. This describes how the round works; don't
copy the platform's branding or styling into any practice material.

## What the round looks like
- **One scenario, several tickets.** The question page describes a product ("you are an engineer
  on X; several bugs have been reported; each is in `tickets/`; decide a course of action"). The
  repo has a `tickets/` folder with 2+ tickets and a `question.md`. Tickets are **read-only**.
- **Ticket shape** (Markdown): `# <TICKET-ID>-<slug>`, then `## Title`, `## Source` (e.g.
  Customer Support), `## Description` (symptoms in user language, **no code hints**), and
  `## Steps to reproduce`. There are no acceptance criteria, so the candidate has to derive them.
- **Rules:** the agent may be used freely to generate, refactor or debug, and its output may be
  edited by hand.
- **The agent has two modes.**
  - **Plan** is the default. It investigates and writes a plan file into the repo under `.plan/`
    with these sections: Goal and decision (with file:line refs), Implementation steps, Files
    involved, Validation, Risk and rollback.
  - **Build/Agent** implements the plan. It shows a trace of the steps it took and ends with a
    summary: changed files and the verification commands it ran.
- **Sessions.** Each agent session is a separate conversation. Candidates can keep one per
  ticket or investigation.
- **Panes:**
  - Editor: tickets are read-only.
  - Diff: changed files, with per-file revert.
  - Browser: run the app on a port.
  - Terminal.
- **The stack may not be Python.** The sample was a full-stack TypeScript app (Express, Mongo,
  Redis, React, Jest). It had a `setup.sh` and pre-seeded login credentials in the README. Ask
  the user which stack to practice if it matters.
- **No git history.** The ZIP import strips `.git`, so a history puzzle is impossible.

## What it rewards beyond the default rubric
- **Reviewing the plan before building.** Read the plan file, push back on scope, and edit it
  before saying build. Accepting the first plan unread is a visible miss.
- **Owning the diff.** Use the Diff pane (or `git diff`) after every build, revert out-of-scope
  edits, and run the tests yourself instead of trusting the agent's "Verified" list.
- **Choosing a ticket.** With several tickets, pick one or two, say why, and do them properly.

## Building an `-hr` exercise
- One scenario, a `tickets/` folder with 2-3 tickets in the shape above, and `question.md`.
  Give one ticket a clear root cause, and make another either smaller or a distractor. Record in
  the notes which ones are worth doing.
- Commit the tickets (they are repo files here, not git-excluded). Keep a single commit locally
  for attempt branches, and give no history clues.
- Keep it small: one main module (or a small package), a README, and starter tests that already
  pass.
- **Export for import:** from `me/exercises/<name>/` on `main`, run
  `git archive --format=zip -o ../../keys/<name>/<name>.zip main`. That leaves out `.git` and
  `.venv`. Upload the ZIP.

## Running it locally (simulating the platform)
- Make `tickets/` read-only (`chmod -R a-w tickets`) and say so when presenting.
- **Plan mode.** `AI plan: ...` asks the assistant to investigate and write
  `.plan/plan-<slug>-V1.md` with the five sections above. It then stops and asks whether to build.
- **Build mode.** `AI build` (or "build it") implements the latest plan. End with the changed
  files and the verification commands that actually ran.
- **New sessions.** `AI new session: ...` means a fresh session. Don't use findings from earlier
  AI sessions unless the candidate pastes them in.
- Log each plan, whether the candidate edited it before building, and each revert.
