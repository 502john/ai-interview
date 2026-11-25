# Format: seeded-problem

**The task:** one file holding a classic data-structure or algorithm solution (an LRU cache, a
time-based store, a sliding-window median...), with bugs injected the way an AI might write them.
A short ticket from a teammate reports the symptoms. The candidate finds and fixes the bugs and
proves each acceptance criterion.

**Use when:** the user asks for "LeetCode-style", "simple format", "one file", or a named classic
problem.

## Handed out
README (what the class does, its API, its contract/invariants), `TICKET.md`, and the commands.
Skip the round question.

## Building
- One module (about 60-150 lines), one test file that passes on the buggy code, a README and the
  ticket.
- A single commit on `main`, and no history puzzle. Asked "when did it start?", the answer is
  "always, since 1.0".
- 2-3 bugs from different `bug_classes`. At least one should be **not in the repro**: only an
  acceptance-criterion clue, an invariant check or a randomized differential test against a
  simple model finds it.
- State the contract or invariants in the module docstring or README. Checking them step by step
  should be a fair way to find the bugs.
- **Hidden suite:** named checks per criterion, plus seeded random-operation runs against a simple
  oracle (`OrderedDict`, `statistics.median`, `Fraction`...). Check complexity criteria with a
  timing test where possible, and by hand otherwise; say which in the notes.
- **Harder levers:** masking (fixing bug 1 alone changes how bug 2 shows), data-dependent
  triggers (repeats, ties, long gaps), symptoms far from the cause.
- **Good size:** the `lrucache` library exercise.

## Notes for the interviewer
- The tempting miss is "the repro is green, so I'm done". After the first fix, a good process
  question is "which criterion still has no failing test?" Use it only if the candidate stops.

## Rubric
Use interviewer.md's default rubric.
