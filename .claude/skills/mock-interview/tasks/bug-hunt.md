# Task: bug-hunt

**The task:** existing code with bugs in it and a ticket that reports the symptoms (acceptance
criteria, out of scope). The candidate clarifies the ticket, traces the relevant path, reproduces
each bug, makes a narrow fix and proves every criterion with tests.

**Use when:** the user asks for "a ticket", "codebase", "bug hunt", "LeetCode-style", "one file",
or a named classic problem.

The exercise's `size` sets the shape:

- **small:** about 45 minutes, in one of two shapes:
  - **one file** holding a classic data-structure or algorithm solution (an LRU cache, a
    time-based store, a sliding-window median...), with bugs injected the way an AI might write
    them. Good size: `lrucache`.
  - **a contained codebase** with one ticket. Good size: `alertdesk`.
- **large:** a bigger codebase with real service boundaries and distractors, usually several
  tickets (pick two).

## Handed out
- **One file:** README (what the class does, its API, its contract/invariants), `TICKET.md`, and
  the commands.
- **A codebase:** a README summary, the tree, the environment/test commands, and the ticket(s):
  - **One ticket:** `TICKET.md` at the repo root.
  - **Several tickets:** a `tickets/` folder with one file per ticket, named by ticket id
    (`tickets/SHP-412.md`), plus `tickets/README.md` with the round brief (time box, "you won't
    finish all of them; pick and say why", what counts as done). Never put several tickets in
    one file.

Either way the hand-out is git-excluded (`TICKET.md` or `tickets/` in `.git/info/exclude`) unless
the platform says to commit it, so it stays out of `git diff main` and the attempt branches.

## Building
- **Existing tests pass on the buggy code** but don't exercise the failing case. That makes the
  candidate write the decisive test.
- **Ticket style:** a reporter, symptoms in user language, and numbered acceptance criteria. At
  least one criterion should cover a case the repro doesn't show.
- **One commit on `main`.** Don't build git-history puzzles: there isn't time to dig through
  history in a 45-minute round. Asked "when did it start?", the answer is "always, since 1.0".
  (fxblotter and pxhist predate this and have a regression commit; `git log -p` there is fair game,
  but never point the candidate at it.)
- **intro:** few-line bugs, with reproduction commands in the ticket.
- **Easier levers:** reproduction commands in the ticket, one root cause, fewer moving parts.
- **Harder levers:** masking (fixing bug 1 alone changes how bug 2 shows), data-dependent
  triggers (repeats, ties, long gaps), symptoms far from the cause, concurrency, two interacting
  defects.

### small, one file
- One module (about 60-150 lines), one test file that passes on the buggy code, a README and the
  ticket.
- 2-3 bugs from different `bug_classes`. At least one should be **not in the repro**: only an
  acceptance-criterion clue, an invariant check or a randomized differential test against a
  simple model finds it.
- State the contract or invariants in the module docstring or README. Checking them step by step
  should be a fair way to find the bugs.
- **Hidden suite:** named checks per criterion, plus seeded random-operation runs against a simple
  oracle (`OrderedDict`, `statistics.median`, `Fraction`...). Check complexity criteria with a
  timing test where possible, and by hand otherwise; say which in the notes.

### small, a codebase
- About 7 small modules, one contained path, one main bug, optionally a second edge case driven
  by an acceptance criterion.

### large
- More modules, real service boundaries and distractors, but the
  investigation is still bounded. 3-4 independent tickets on different paths through the code,
  sized so a well-run candidate finishes about two in the time box. Vary the size and priority so
  the choice is a real trade-off (e.g. the P1s are harder to reach). Give each ticket its own
  repro command. Put one hidden-suite file per ticket (`hidden/test_<ticket-id>.py`) so results
  can be reported per ticket. Triage and timeboxing are graded on top of the rubric: picking
  within about 5 minutes with a stated reason, and closing ticket 1 by about the halfway mark.

## Notes for the interviewer
- The tempting miss is "the repro is green, so I'm done". After the first fix, a good process
  question is "which criterion still has no failing test?" Use it only if the candidate stops.
- If the candidate reads module after module without a hypothesis, ask what path the ticket
  implicates.

## Rubric
Use interviewer.md's default rubric.
