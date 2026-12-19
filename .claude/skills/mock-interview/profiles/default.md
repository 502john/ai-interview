# Profile: default (AI-assisted codebase rounds)

A common shape for AI-assisted coding rounds. Make a new profile file for a company or platform
that differs, and say which profile you're using when building.

## Shape
- **Language:** Python unless the candidate asks for another.
- **Slot:** 1 hour. For a **small** exercise expect **about 45 working minutes**, because
  introductions and wrap-up use the rest. Large ones may have closer to the full hour.
- **Size:** a first round usually uses a small, contained codebase; a later round a large one with real
  service boundaries and distractors, but the investigation is still bounded.
- **Starting point:** usually existing code, though not always with a ticket. Expect any of the
  tasks in `tasks/`.
- **AI:** a full coding agent is usually available. Both the prompts and how the candidate
  verifies the output are judged.
- **Tests:** the candidate is expected to write and run their own.
- **Tickets:** there may be several. Finishing all of them is not the goal.

## Practice timeline (45 working minutes, small)

| Minutes | Focus | Output |
|---|---|---|
| 0-6 | Read and restate the task, clarify | Requirements and assumptions |
| 6-14 | Map the relevant code or data | A short map, or a worked example |
| 14-24 | Reproduce, form and test a hypothesis | A failing test |
| 24-36 | Narrow change | A reviewable diff |
| 36-42 | Edge cases, review the diff | Evidence and remaining risks |
| 42-45 | Summarize aloud | What changed, why, and what remains |

For a 60-minute round, stretch the same phases proportionally. The timeline helps; it isn't
binding. If a bug is obvious early, reproduce it right away.

## Sizing
- Keep practice exercises short. A one-file problem with 2-3 seeded bugs (see the `lrucache`
  library exercise) fits 45 minutes well.
- Real rounds are usually harder to *reach* the bug in: the symptom is less direct and the path to
  it is longer. When the candidate asks for "harder", make the bug harder to reach, not the
  codebase bigger.
