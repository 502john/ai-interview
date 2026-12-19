# Task: spec-driven

**The task:** turn deliberately ambiguous requirements into a spec. It starts from a loose
product requirement and an almost empty file, and its artifact is the **spec**: a concrete
example, the data model, the operations, pseudocode and complexity.

**Part 2 varies.** One problem in one round, and what follows the spec depends on the round:
- **Build it yourself** (`"tasks": ["spec-driven", "implement"]`): the candidate implements their
  own spec, a feature or a LeetCode-style problem, with tests. Write `tasks/implement.md` when the
  first such exercise is built.
- **The AI builds it, then productionize** (`"tasks": ["spec-driven", "productionize"]`): code for
  the candidate's design is handed over (or the AI writes it from their spec) and they make it
  launch-ready. See `productionize.md`.
- **Spec only** (`"tasks": ["spec-driven"]`): the whole round is the spec.

**Use when:** the user asks for "spec first", "spec-driven", "design", "data modeling", "empty
file" or "ambiguous requirements".

**Why it exists:** some rounds hand over no code to debug. The candidate has to turn requirements
written in plain English, often with gaps, into a data model and leave an artifact that shows they understand the problem.
Jumping straight to code, or leaving behind notes that read like scattered pseudocode, fails
even when the communication is good. Strong candidates ask about the ambiguities, work
examples, define the data model and functions early, write pseudocode, discuss complexity, and
narrate all of it. Then they show the design survives contact with production concerns.

## Handed out
- `PROBLEM.md`: the requirement in product language. Aim for 6-12 lines, with 2-3 places left
  deliberately open (what happens on ties, deletes, time windows, scale, ordering). The
  ambiguity is the point, not a side effect.
- An almost empty module (`<name>.py` with a docstring or nothing), plus an empty `SPEC.md` or no
  doc at all. Don't hand out a template, because structuring the doc is part of the test.
- The full coding agent is available, in both plan and agent modes. The doc must still show the
  candidate's own reasoning.
- The opening ask: "Here is the requirement. Leave me a spec I could hand to another engineer,
  then we'll build it."

## Part 1: the spec (about 20-25 of 45 minutes, or the whole round alone)
What a strong `SPEC.md` contains, roughly in this order:
1. **Restated problem**, plus the clarifications asked and the answers (or stated assumptions).
2. **Worked examples:** at least two concrete input sequences with expected outputs, one of them
   an edge case. The candidate should generate these themselves, early.
3. **Data model:** each structure, what it stores, why it's there, and the invariant that links
   them. Name the read path and the write path, and say what is precomputed on write versus
   computed on read.
4. **Operations:** function signatures with inputs, outputs and errors.
5. **Pseudocode** for each operation, checked against the worked examples.
6. **Complexity:** time and space per operation, and the trade-off against at least one
   alternative model.
7. **Open questions and risks.**

How the interviewer behaves:
- Answer clarifications consistently from the key. Ambiguities the candidate never asks about
  stay ambiguous. Don't volunteer them.
- If 10 minutes pass with no data model, ask once: "What does your data model look like?". That's
  a process question and fair. Log it as `Q-ASKED`, not as a hint.
- Ask the candidate to run one of their own examples through the pseudocode out loud.
- Push back on a model that makes the hot path slow ("this is read 1000x more than it's
  written").

## Building
- **The problem:** a data-intensive read/write design. Examples: counters and rankings,
  time-windowed aggregates, leaderboards, deduplication, rate statistics, inventory
  reservations. Start from a well-known core and add 1-2 twists (a time window, updates and
  deletes, ties, multiple tenants). Use `problem_family` for the core, and vary it with
  `catalog.py suggest`.
- **Deliberate ambiguity:** list every open point in the key with its answer, and say which ones
  a strong candidate should ask about.
- **Reference spec** in the key (`reference_spec.md`), with the model, operations, pseudocode
  and complexity. Add 1-2 acceptable alternative models and their trade-offs.
- **Part 2**, when paired with `productionize`: build its handout from the reference spec (see
  `productionize.md`).
- **Grading:** grade the spec by hand against the checklist above, and record that checklist in
  the notes.
- Set `"round": "new-code"`, `"tasks": ["spec-driven", "productionize"]` (or just
  `["spec-driven"]`), and `"task_id"` to the problem's id.

## Rubric (replaces the default, also when paired with productionize)
```text
Problem understanding & examples .. 20   (clarified the ambiguities, generated examples early)
Data model & API .................. 25   (structures justified, read/write paths, signatures)
Algorithm & complexity ............ 15   (pseudocode checked against examples, trade-offs)
Production readiness & testing .... 20   (part 2: assessed, fixed at the cause, enabling tests;
                                          alone: worked examples written as tests)
AI prompting & verification ....... 10
Communication & artifact .......... 10   (the doc stands on its own; residual risk named)
```
