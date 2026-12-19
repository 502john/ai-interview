# Task: productionize

**The task:** a working implementation with passing tests that is not ready to ship, plus a short
ticket that states a concern, not a fix ("the expiry tests are slow and can't hit the edge", "we
want to ship it; is it ready?"). The candidate assesses the gaps, fixes the one that matters at
its cause, and writes the tests the change enables.

**Use when:** the user asks for "productionize", "production ready" or "launch ready".

**Two shapes:**
- **Part 2 of `spec-driven`** (about 20 minutes): the code implements the candidate's design
  problem. Use `spec-driven.md`'s rubric.
- **Alone** (`"tasks": ["productionize"]`, usually `"round": "existing-code"`): the whole round
  is the handout below, at about the same size. Use the rubric at the end of this file.

## Handed out
As part 2 of `spec-driven`, hand over the handout from the key: commit `me/keys/<name>/part2/` onto the attempt
branch as one commit under the fictional identity. It's a working implementation of the spec,
with passing tests that are awkward in some way, plus a short ticket that states a concern, not a
fix ("the expiry tests are slow and can't hit the edge", "we want to ship it; is it ready?").
Where it differs from the candidate's own spec, they say so and decide what matters.

What a strong candidate does:
1. **Assesses before changing.** Lists the gaps (hidden dependencies, error handling, unbounded
   growth, complexity, observability), ranks them by risk, and says which one the ticket is
   really about.
2. **Fixes the ticket's gap at its cause.** For example, if the code reads the clock inside the
   logic, make the time source injectable with a sensible default, so existing callers keep
   working.
3. **Writes the tests the change enables.** Deterministic tests across the interesting
   boundaries, with no sleeps, each one shown failing before the fix where that applies.
4. **Keeps behaviour and the API the same** unless they argue otherwise.
5. **Names the rest:** what they'd fix next and what each gap risks.

How the interviewer behaves:
- Ask "Is this production-ready? Convince me." and let the candidate lead.
- Paired: tie questions back to their own spec ("what does your spec say happens exactly at the edge?").
- Challenge over-reach (rewriting the module, adding a framework, fixing everything at once) and
  fake fixes (monkeypatching the clock in tests instead of fixing the dependency is a workaround,
  acceptable only if named as one).

Alone, the handout is the repo itself on `main`, with the ticket as `TICKET.md` (git-excluded).

## Building
- A working implementation (of the reference spec, when paired with `spec-driven`) with 2-3
  production gaps from `bug_classes` (`hidden-dependency` such as a clock read internally,
  `unbounded-growth`, `swallowed-exception`, `non-atomic-update`, `complexity-regression`). The
  ticket points at one of them. Include tests that pass.
- Paired: the handout lives in `me/keys/<name>/part2/`. Alone: it's the repo's `main`.
- **Hidden suite:** checks the behaviour on deterministic inputs, including checks that need the
  dependency to be controllable. Accept any reasonable injection API and say in the notes which
  shapes are accepted.

## Rubric (alone)
```text
Gap assessment & ranking .......... 20   (listed the gaps, ranked by risk, named the ticket's one)
Fix at the cause .................. 20   (dependency fixed, not worked around; API kept)
Testing quality & proof ........... 20   (deterministic boundary tests, failing before the fix)
Solution judgment & scope ......... 15   (no rewrite, no framework, rest named with its risk)
AI prompting & verification ....... 15
Communication & ownership ......... 10
```
