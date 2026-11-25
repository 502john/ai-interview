# Format: spec-first

**The task:** a short, deliberately loose product requirement and an almost empty file. The
artifact is the **spec** the candidate writes and keeps up to date throughout: a concrete
example, the data model, the operations, pseudocode and complexity. Part 2 builds directly on
part 1: implement from the spec, then make it production-ready (see `formats/productionize.md`).

**Use when:** the user asks for "spec first", "design", "data modeling", "empty file", or
"ambiguous requirements".

**Why it exists:** some rounds hand over no code to debug. The candidate has to turn requirements
into a data model and leave an artifact that shows they understand the problem. Jumping straight
to code, or leaving behind notes that read like scattered pseudocode, fails even when the
communication is good. Strong candidates work examples, define the data model and functions
early, write pseudocode, discuss complexity, and narrate all of it.

## Handed out
- `PROBLEM.md`: the requirement in product language. Aim for 6-12 lines, with 2-3 places left
  deliberately open (what happens on ties, deletes, time windows, scale, ordering).
- An almost empty module (`<name>.py` with a docstring or nothing), plus an empty `SPEC.md` or no
  doc at all. Don't hand out a template, because structuring the doc is part of the test.
- The full coding agent is available, in both plan and agent modes. The doc must still show the
  candidate's own reasoning.
- The opening ask: "Here is the requirement. Leave me a spec I could hand to another engineer,
  then we'll build it."

## Part 1: the spec (about 20-25 of 45 minutes)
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

## Part 2: build and productionize (about 20 minutes)
Hand over the part 2 handout from the key: commit `me/keys/<name>/part2/` onto the attempt
branch as one commit under the fictional identity. It's an implementation of the spec plus a
short ticket (e.g. "this is hard to test" or "we want to ship it"). The candidate builds from
their own spec where it differs, then runs it as `formats/productionize.md`: decide whether it's
production-ready, then make narrow improvements with tests.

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
- **Part 2 handout** (`me/keys/<name>/part2/`): a working implementation of the reference spec
  with 2-3 production gaps from `bug_classes` (`hidden-dependency` such as a clock constructed
  internally, `unbounded-growth`, `swallowed-exception`, `complexity-regression`), plus the
  ticket and tests that pass.
- **Hidden suite:** checks the part 2 behaviour on deterministic inputs. Grade the part 1 spec
  by hand against the checklist above, and record that checklist in the notes.
- Set `"format": "spec-first"` and `"task_id"` to the problem's id.

## Rubric (replaces the default)
```text
Problem understanding & examples .. 20   (clarified, generated examples early)
Data model & API .................. 25   (structures justified, read/write paths, signatures)
Algorithm & complexity ............ 15   (pseudocode checked against examples, trade-offs)
Production readiness & testing .... 20   (part 2)
AI prompting & verification ....... 10
Communication & artifact .......... 10   (the doc stands on its own)
```
