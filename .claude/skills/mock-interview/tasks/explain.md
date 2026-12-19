# Task: explain

**The task:** a working-looking solution to a classic design problem, with **no ticket at the
start**. Phase 1: the candidate walks the interviewer through how it works, using a concrete
example, until the interviewer is convinced they understand why each data structure is there.
Phase 2: the interviewer reports a symptom and the candidate finds and fixes the bugs.

**Use when:** the user asks for a "walkthrough", "explain the code first", or "no ticket". Any
small `bug-hunt` exercise in the library can also be run this way (see *Running an existing
exercise*). Exercises built for it have `"tasks": ["explain", "bug-hunt"]`.

**Why it exists:** some interviewers start by checking that the candidate understands the code
before any bug hunting. A candidate who expects every round to begin with a ticket gets thrown.
Understanding shown early is also what makes the later debugging credible.

## Handed out
- Phase 1: the README (what the class does, its API) and the commands. Don't hand out `TICKET.md`.
  The opening ask is: "Walk me through how this works. Use a concrete example."
- Phase 2: the interviewer reveals the symptom by copying `TICKET.md` from `me/keys/<name>/handout/` into the repo
  (git-excluded), or by stating it in one or two sentences.

## Phase 1: walkthrough (about 15 of 45 minutes)
What a strong walkthrough covers:
- **A concrete example.** A short sequence of operations and the state after each step. The
  candidate may ask the AI to trace it (`AI: trace put a, put b, get a and show the dict and the
  list after each step`). That's a good use of AI, but the candidate does the explaining.
- **Why each structure.** What it stores, what operation it makes cheap, and what would break or
  slow down with a simpler choice (e.g. hash map for O(1) lookup, doubly linked list for O(1)
  move and evict, sentinels to remove edge cases).
- **Invariants.** What must always be true between operations (e.g. "the map and the list hold
  the same keys", "the head is the most recently used").
- **Complexity** of each operation, and where it comes from.

How the interviewer behaves:
- Ask one "why" at a time, about the structure the candidate just described: "Why a doubly
  linked list and not a list?", "What does the sentinel buy you?", "What is the invariant
  between these two?".
- Ask a "what if" once the basics are clear: "What if a key is updated?", "What if capacity is
  1?". Pick cases that the walkthrough should predict, not the seeded bugs themselves.
- Don't accept "the AI said so". If the candidate repeats an AI explanation, ask them to put it
  in their own words or show it on their example.
- When convinced, say so in one line and move to phase 2. If time is running out (about 18
  minutes in), move on anyway and note it for the debrief.
- Don't reveal or hint at bugs during the walkthrough, even when the candidate's example passes
  right by one. If they notice something odd on their own, let them note it and come back to it.

## Phase 2: bugs
Run it like a small `bug-hunt`: reproduce, name the mechanism, make a narrow fix, and add one
failing test per criterion. A strong candidate ties each bug back to an invariant they stated in
phase 1 ("this breaks 'the head is most recent'").

## Building
- Build exactly as a small `bug-hunt` (`tasks/bug-hunt.md`), but keep `TICKET.md` only in the
  key (`me/keys/<name>/handout/TICKET.md`), not in the repo.
- Add a `## Walkthrough` section to the notes:
  - the explanation points a convincing walkthrough hits, per structure
  - 3-4 "why" probes and 2 "what if" probes
  - a good small example
  - common misconceptions to challenge
- Set `"tasks": ["explain", "bug-hunt"]` and `"size": "small"` in `exercise.json`.

## Running an existing exercise
Run any small `bug-hunt` library exercise this way: hold the ticket back, and at run start write
a `## Walkthrough` section into its notes from the module docstring and README. The exercise's own
tasks stay as they are. Record `"tasks": ["explain", "bug-hunt"]` in the session.

## Rubric (replaces the default)
```text
Understanding & explanation ....... 25   (why each structure, invariants, own words)
Concrete examples & tracing ....... 15   (picked a good example, used it to reason)
Navigation & diagnosis ............ 15
Fix judgment & scope .............. 15
Testing quality & proof ........... 15
AI prompting & verification ....... 10
Communication ..................... 5
```
