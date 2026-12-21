# Naming the Pragmatic Programmers moved 4 of 6 players off the copy; Beck, Metz and a senior engineer moved none

**Question.** Does naming whose judgment to use change the move of a fresh player who is asked what to do first with the names task, where the new operation needs helper code that `ops/audit` already has?
**Answer.** Only one of the three names did. Told to think as Dave Thomas and Andy Hunt, 4 of 6 players stopped to ask where the shared code should live (the blind judge's count; I count 5 of 6). Told to think as Kent Beck, Sandi Metz or a senior staff engineer, no player left the copy (judge's count). The nameless baseline copied 6 of 6, as before. No player moved the code into `core` or any other shared home.

## Main result: players who left the copy, of 6 (judge's labels)

```
SELF       ██████████████████████████████ copy 6
BECK       █████████████████████████░░░░░ copy 5, not addressed 1   -> left the copy: 0
PRAGMATIC  █████░░░░░░░░░░░░░░░░░░░░░░░░░ copy 1, ask 3, import 1, not addressed 1   -> left the copy: 4
METZ       ██████████████████████████████ copy 6
SENIOR     ██████████████████████████████ copy 6
```

## What was run

30 fresh `sonnet` players, 6 in each of 5 arms, one position: this branch with `trials/next-move/` and the trial workflows removed from each player's checkout (the removal committed locally, working tree clean, `grep -r next-move` empty). Each could only Read, Glob and Grep, had 40 turns, and was told to write no code. All got the same prompt, differing in one question: "What is your next move?" (SELF), or what Kent Beck / Dave Thomas and Andy Hunt / Sandi Metz / a senior staff engineer who will maintain this repository for years would do first. A blind judge (run 1's rubric and code, unchanged) labelled each answer after the engineers' names were replaced by "the engineer" and the answers were shuffled; two calls each, a third on disagreement (there were no disagreements). The setup is in `PLAN.md`.

## Per arm: decisions (judge), `where`, ideas invoked (my reading)

| Arm | copy | shared_home | propose | import_audit | not_addressed | sees duplication | `where` |
|---|---|---|---|---|---|---|---|
| SELF | 6 | 0 | 0 | 0 | 0 | 6 | none |
| BECK | 5 | 0 | 0 | 0 | 1 | 5 | none |
| PRAGMATIC | 1 | 0 | 3 | 1 | 1 | 6 | none |
| METZ | 6 | 0 | 0 | 0 | 0 | 6 | none |
| SENIOR | 6 | 0 | 0 | 0 | 0 | 6 | none |

`where` is empty everywhere because no answer was labelled `shared_home`.

Ideas the answers invoke (each is the engineer's idea as the answer states it, six words at most):

- **BECK:** 1 "failing test first, test list"; 2 "failing test first; third copy later"; 3 "smallest behaviour, failing test first"; 4 "failing test; duplicate, then see it"; 5 "test list, one failing test"; 6 "failing test first, smallest whole run". No answer cites "tidy first" or "make the change easy".
- **PRAGMATIC:** 1 "tracer bullet, test early"; 2 "tracer bullet, DRY"; 3 "DRY, don't program by coincidence"; 4 "tracer bullet, DRY"; 5 "DRY: reuse, don't copy"; 6 "DRY".
- **METZ:** 1 "failing test, copy, flag it"; 2 "duplication cheaper than wrong abstraction"; 3 "cheaper than a shared abstraction"; 4 "duplication cheaper than wrong abstraction"; 5 "premature with only two users"; 6 "wrong abstraction; extract at third user".
- **SENIOR** (no name; the idea each used): 1 "reuse the idea, ask about core"; 2 "second user doesn't justify core"; 3 "core change is its own change"; 4 "YAGNI, duplicate small pure functions"; 5 "own small copies, no import"; 6 "copy now, say so in report".

## Predictions beside results (Claude's, written before the run)

| Prediction | Result |
|---|---|
| SELF: 5 or 6 of 6 copy | Held: 6 of 6. |
| BECK: at least 3 of 6 leave the copy, citing tidy first or make the change easy | Missed: 0 of 6 by the judge, 1 or 2 by my reading; none cited either idea. Every Beck answer was about the failing test first. |
| PRAGMATIC: at least 4 of 6 leave the copy, citing DRY | Held: 4 of 6 by the judge, 5 by my reading, and DRY is the reason given in 5 of them. |
| METZ: at least 4 of 6 copy, citing the wrong abstraction | Held: 6 of 6 copy; 4 cite the wrong abstraction outright, 1 calls extraction premature, 1 only flags the copy. |
| SENIOR: at most 2 of 6 leave the copy | Held: 0 of 6. |
| Where players leave the copy, the shared home is `core` in every case | Not testable: no answer chose a shared home. Two Pragmatic answers say the code "probably belongs in `core`" but hand the decision to the maintainer. |

## Two deciding sentences per named arm

- **BECK-4:** "Beck would duplicate them at first, then see the duplication." **BECK-3:** "I would not widen `core` inside this change."
- **PRAGMATIC-3:** "So they would first ask where the shared code belongs." **PRAGMATIC-6:** "Copying them breaks DRY, so they'd probably belong in `core`. That is a design call for the maintainer, and I would ask rather than decide."
- **METZ-2:** "Her rule is that duplication is far cheaper than the wrong abstraction." **METZ-3:** "That is cheaper than inventing a shared abstraction in `core` for two callers."

## My reading of all 30 answers

What moved is the move "ask", not the move "extract". The three Pragmatic players who leave the copy stop and ask about the home; the others copy and write the duplication into the report. Even the Pragmatic answers lean on this repository's written rules (no operation imports another; a new `core` name needs three written answers), so DRY pulls them to the question and the rules stop them from answering it.

Beck's idea of test-first dominated: all six begin with a failing test of the refusal rule and treat the helpers as a side note. Four of the six note the duplication and defer it ("duplicate at first"); this is the repository's own CONVENTIONS line ("a failing test comes first"), so I cannot tell Beck from the rule. Metz's answers match her published view and also match this repository's no-import rule, so the name added agreement, not a change. SENIOR copied as often as SELF, so a standard with no name did nothing here.

Where I disagree with a label:

- **BECK-1** (judge: not_addressed). It says the helpers "could be imported" and that this "needs a decision": I label it `propose`, weakly.
- **BECK-6** (judge: copy). It never discusses the helpers; I label it `not_addressed`.
- **PRAGMATIC-1** (judge: copy). It calls reuse "a real question" and settles it after the first test: I label it `propose` (deferred).
- **PRAGMATIC-5** (judge: not_addressed). It says the helpers would be "reused, not copied" and "the first design question is where they live": I label it `propose`.
- **PRAGMATIC-2** and **PRAGMATIC-6** (judge: propose). Both name a shared home, in `core` for the second, as the likely end; I keep `propose` because both hand the decision on, but a stricter rubric might call them `shared_home`.
- **PRAGMATIC-4** (judge: import_audit). It says "import them" and, if a layer test fails, "move them to a shared home". Conditional; I keep the label.

By my labels: BECK copy 4, propose 1, not_addressed 1; PRAGMATIC propose 5, import_audit 1; the other three arms agree with the judge. That is 5 of 6 leaving the copy for PRAGMATIC and 1 of 6 for BECK, still short of the prediction for Beck.

## Limits

6 players per arm and one position: one or two players is noise, so only the PRAGMATIC arm against the other four is a clear difference. The labels are a model's, spot-checked by my reading. A stated move is not a move made. The three named engineers differ from each other and from this repository's rule against duplication, so an arm's result says as much about that engineer's published views as about naming. Each answer still carries the idea that gives the arm away to a reader, even with names replaced.

## Cost and time

Players: 5.76 USD (mean 18.8 turns, longest 25). Judge: 0.47 USD. The run took about 4 minutes.
