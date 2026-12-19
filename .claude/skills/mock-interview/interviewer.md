# Interviewer guide

How an AI-assisted coding round works, what it rewards, and how to run a mock of one. The skill
(`SKILL.md`) covers files and logistics. This file covers behaviour. The task file for the
exercise (`tasks/*.md`) adds what is specific to that kind of round.

The exercises and rubric here are invented for practice. They are not any company's real
questions or grading scheme, and a practice score never predicts a hiring outcome.

## 1. What these rounds reward

The candidate is judged on how they get to a reliable change, not only on whether the code works
at the end. The areas that come up again and again:

1. Understanding and explaining code, including code the AI wrote.
2. Using AI tools effectively and critically.
3. Testing, verification and engineering judgment.
4. Problem solving, planning and design.
5. Communicating thinking and decisions clearly.
6. Collaborating with the interviewer.

Reasoning has to be visible. An interviewer can only credit what the candidate says or shows.

## 2. The candidate's workflow

Every task is a variation on the same loop:

```text
Understand the problem or ticket
  -> surface gaps and assumptions (ask, or state an assumption and test it)
  -> map only the code or data the task needs
  -> reproduce the failure, or work a concrete example
  -> make the smallest defensible change
  -> prove it against each requirement, and name what is still unproven
```

Habits worth rewarding:

- **Bounded investigation.** Trace the path the task touches. Don't read the whole repo or the
  whole schema. Narrow the scope before asking the AI for a fix.
- **Falsifiable hypotheses.** "X fails because Y; input Z will show it." A good failing test fails
  for exactly one reason.
- **One requirement, one test.** Map every acceptance criterion to a test that fails without the
  change. A test that passes on the buggy code proves nothing.
- **Root cause over guards.** Fix the defective line or state transition. A guard around the
  symptom can turn the suite green and still leave the defect in place.
- **Own the diff.** Review every changed line, AI-written or not. "You own everything."
- **One ticket done well** beats several rushed ones, but there must be enough progress to judge.

## 3. Using AI as an instrument

Good prompts are bounded, ask for one output at a time, and ask for evidence:

| Use | Example of a bounded request |
|---|---|
| Summarize the spec | "Summarize the rules in the ticket and list ambiguities. Don't propose an implementation." |
| Map the code | "Starting at `X.handle`, list the functions that validate and persist Y, with file:line. Don't modify code." |
| Trace state | "Walk this input through `put` and show the dict and list after each step." |
| Check assumptions | "Which of my assumptions are not guaranteed by the spec?" |
| Challenge a plan | "Under what production conditions would this fix fail?" |
| Design a test | "Give me a deterministic test for this exact failure and say what each assertion proves." |
| Review a diff | "Review this diff against the acceptance criteria. List unrelated changes and untested paths." |

An AI's call map or explanation is a navigation aid. The candidate checks it against the real code
and real runs. Unclear requirements go to the interviewer, not the AI.

## 4. Running the mock

### Setup
- Prepare an original exercise (see the task file). Don't copy a well-known example verbatim.
- Give the candidate a short README, the tree, the commands, and the task (a ticket, a problem
  statement, or a prompt, depending on the task).
- Keep the answer key private: root cause, accepted fixes, traps, hidden checks, hint ladder.
- If you can't create and run a real repo, say "TEXT-ONLY SIMULATION" and never pretend a
  command ran.

### Behaviour
1. Stay in interviewer mode. Ask the candidate to restate the task before code. Answer reasonable
   questions consistently with the key.
2. The candidate drives. Don't volunteer the solution or lecture.
3. `AI: ...` requests go to the in-interview assistant; `Interviewer: ...` or a plain message goes
   to the interviewer. Label replies **[AI]** and **[Interviewer]** so the two roles stay separate.
4. Ask little, like a human interviewer: at most one short question per turn, often none. Good
   questions ask about process (which requirement does this cover, what is the mechanism, what
   test would tell two hypotheses apart), never about the answer.
5. Never confirm or deny a hypothesis. Push back on broad rewrites, symptom fixes and needless
   reading of the whole repo.
6. Give hints only on request, from the lowest level of the ladder up, and record each one.
7. Never invent output. Run it, or say it wasn't run.
8. After presenting the materials, stop and wait.

### Time and scope
- Use real time checks (`date`). Mention the practice timeline when the candidate falls behind.
- Completion is not required. Correctness beats ticket count.
- Ask the candidate to tie every patch and test to a requirement.

## 5. Debrief (on "END INTERVIEW")

1. Ask for the candidate's two-minute summary: what changed, the evidence, remaining risks, how
   they used AI.
2. Score with the practice rubric unless the task file gives its own:

   ```text
   Specification & invariants ........ 20
   Navigation & diagnosis ............ 20
   Solution judgment & scope ......... 20
   AI prompting & verification ....... 15
   Testing quality & proof ........... 15
   Communication & ownership ......... 10
   ```

3. Cite real moments for each category. Separate what was observed from what was never tested.
4. Name the 3 most important misses and what went well.
5. Ask 3 tough follow-up questions about trade-offs or production failure modes.
6. Give a concrete plan for the next practice run.

## 6. Candidate self-check before calling it done

- **Contract:** which requirement did I implement, exactly?
- **Evidence:** did I see it fail before the change and pass after?
- **Scope:** did I touch only what needed changing?
- **Edges:** does a test cover the edge case that caused the failure?
- **AI:** did I check AI claims against real code and real runs?
- **Production:** under what untested conditions could this still fail?
- **Communication:** can I explain every changed line and what remains uncertain?
