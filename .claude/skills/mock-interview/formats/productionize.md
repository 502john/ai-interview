# Format: productionize

**The task:** working code that passes its tests but isn't ready for production, plus a ticket
like "this is hard to test" or "we want to ship it; is it ready?". The candidate assesses it,
prioritizes the gaps, makes narrow improvements and proves them with tests that weren't possible
before. This runs standalone or as part 2 of `spec-first`.

**Use when:** the user asks for "productionize", "production ready", "testability", or
"refactor for tests".

## Handed out
README, the code, its passing tests, and `TICKET.md`. The ticket states a concern, not a fix
("the expiry tests are flaky and slow", "QA can't reproduce the midnight rollover").

## What a strong candidate does
1. **Assesses before changing.** Lists the gaps they see (hidden dependencies, error handling,
   input validation, unbounded growth, concurrency, complexity, observability), ranks them by
   risk, and says which one the ticket is really about.
2. **Fixes the ticket's gap at its cause.** For example, if the code constructs its own clock
   (`time.time()` or `datetime.now()` inside the logic), make the time source injectable: a
   `clock` callable or a `now` parameter with a sensible default. Callers that don't care keep
   working.
3. **Writes the tests the change enables.** Deterministic tests that drive the injected clock
   across the interesting boundaries (expiry, rollover, window edges), with no sleeps.
4. **Keeps behaviour the same.** Existing tests stay green, and the public API stays
   backwards-compatible unless they argue otherwise.
5. **Names the rest.** Says which gaps they would fix next and what each risks.

## How the interviewer behaves
- Ask "Is this production-ready? Convince me." and let the candidate lead.
- Challenge over-reach: rewriting the module, adding a framework, or fixing every gap at once.
- Challenge fake fixes: monkeypatching `time.time` in tests instead of fixing the dependency is a
  workaround. It's acceptable only if the candidate names it as one.

## Building
- Write working code with 2-3 production gaps from `bug_classes`: `hidden-dependency` (clock,
  randomness, I/O constructed internally), `unbounded-growth`, `swallowed-exception`,
  `non-atomic-update`, `complexity-regression`. The ticket points at one of them.
- Existing tests pass and are awkward in the way the ticket complains about (slow, flaky, or
  unable to reach a boundary).
- Hidden suite: behaviour preserved on deterministic inputs, plus checks that need the
  dependency to be controllable. Accept any reasonable injection API and say in the notes which
  shapes are accepted. Judge the rest by hand, with a checklist in the notes.
- Set `"format": "productionize"`.

## Rubric (replaces the default)
```text
Assessment & prioritization ....... 20
Fix at the cause, scope ........... 25
Tests the change enables .......... 20
Behaviour & API preserved ......... 10
AI prompting & verification ....... 15
Communication & residual risk ..... 10
```
