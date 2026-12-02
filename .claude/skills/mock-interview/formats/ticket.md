# Format: ticket

**The task:** an existing multi-module codebase plus one engineering ticket (symptoms, acceptance
criteria, out of scope). The candidate clarifies the ticket, traces the relevant path, reproduces
the bug, makes a narrow fix and proves it with tests.

**Use when:** the user asks for "a ticket", "codebase", "round 1/2", or "bug hunt".

## Handed out
A README summary, the tree, the environment/test commands, and `TICKET.md` with its acceptance
criteria and out-of-scope list.

## Building
- **Round 1:** about 7 small modules, one contained path, one main bug, optionally a second
  edge case driven by an acceptance criterion.
- **Round 2:** more modules, real service boundaries and distractors, but the investigation is
  still bounded.
- **Beginner:** a single commit and no history puzzle. Few-line bugs, with reproduction commands
  in the ticket.
- **History as part of the puzzle** (off by default, trait `history-regression`): real rounds
  rarely hinge on git history, so build a single commit unless the user asks for a history
  puzzle. When asked: a correct baseline commit on `main`, then a realistic later commit that
  introduces the regression (a cache, a format migration, a refactor).
- **Existing tests pass on the buggy code** but don't exercise the failing case. That makes the
  candidate write the decisive test.
- **Ticket style:** a reporter, symptoms in user language, and numbered acceptance criteria. At
  least one criterion should cover a case the repro doesn't show.
- **Easier levers:** reproduction commands in the ticket, one root cause, fewer moving parts.
- **Harder levers:** concurrency, two interacting defects, a less direct symptom.

## Notes for the interviewer
- If the candidate reads module after module without a hypothesis, ask what path the ticket
  implicates.
- If they use git, `git log -p` on the regression commit is fair game. Don't point them at it.

## Rubric
Use interviewer.md's default rubric.
