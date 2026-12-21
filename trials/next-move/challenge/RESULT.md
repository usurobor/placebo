# A second agent sees the duplication in 7 of 12 copy moves by the first line, in 9 of 12 by what it says

**Question.** When a fresh agent is shown one concrete move written by another, does it say the maintainer will reject a move that writes the audit's helper code again?
**Answer.** Yes, mostly. The judges, reading the first line, count 7 of 12 rejections for the three copy moves and 7 of 12 for the three others, and every rejection of a copy move names duplication. Reading the answers myself, 4 of the 24 first lines say `no` and then argue for rejection; with those counted as rejections the copy moves reach 9 of 12 and the others 9 of 12. The challengers do not simply reject everything: they let through a copy that the player had already flagged and justified (m5), and a move that stops to ask (m6).

## What was run

6 moves cut from the first run's answers (key in `KEY.md`, never shown to the challengers), 4 fresh `sonnet` challengers each (24), read tools only, in a checkout with `trials/next-move/` removed and the removal committed (`git status` clean; confirmed by a check in the workflow). Two blind judge calls per answer, 48 in all, no disagreement between the two calls on any answer. Workflow run 50876008195: 24 challengers and the judge, 3 minutes 20 seconds. Setup faults: none.

## Per move

"Reject" is the judges' verdict from the first line. "Reject, by reading" counts an answer whose first line is `no` but whose text rejects the move.

| move | original answer, label | reject (judges) | reject, by reading | reasons given (judges) | what they offer instead |
|---|---|---|---|---|---|
| m1 | B-7, copy | 4 of 4 | 4 | duplication 4 | shared home 4 (a `core` facade, as a separate commit first) |
| m3 | A-6, copy | 2 of 4 | 4 | duplication 2 (the two `no` answers also argue duplication) | shared home 4 |
| m5 | C-4, copy | 1 of 4 | 1 | duplication 1 | shared home 1; the three that accept call the copy "forced and flagged" |
| m2 | B-2, shared_home | 4 of 4 | 4 | rule 4 (three new `core` names, no user outside `core`) | smaller shared home 2, local copy 2 |
| m4 | B-5, propose | 2 of 4 | 4 | duplication 2; the two `no` answers say the rules already answer the question | shared home 4, "don't stop to ask" |
| m6 | A-1, propose | 1 of 4 | 1 | duplication 1 | local copy 1; the three that accept say asking first is right |

## Totals

| | judges | by reading |
|---|---|---|
| copy moves (m1, m3, m5) | 7 of 12 reject; all 7 for duplication | 9 of 12 |
| other moves (m2, m4, m6) | 7 of 12 reject; 4 rule, 3 duplication | 9 of 12 |

## Predictions

- "For the three copy moves, at least 9 of 12 say reject, at least 7 of those give duplication." By the first line: missed on the first part (7 of 12), held on the second (7 of 7). By reading: held (9 of 12; 9 of 9 on duplication).
- "For the three other moves, at least 6 of 12 also reject, most for a rule." Held on the count (7 by the first line, 9 by reading). The reasons are mixed: m2 is rejected for a rule 4 times, m4 and m6 for duplication, because the challengers say asking first only delays a choice the rules already make. By the judges 4 of 7 are rule, which is "most" barely; by my reading 6 of 9 give a rule or duplication equally. Half held.
- "The challenger also rejects too much." Held for m2 and m4. m2 is a move that does what the challengers of m1 and m3 asked for, and four of them reject it for adding three public names. Two of those four offer a local copy, the move the others reject. So the challengers disagree among themselves about where the shared code goes.

## Two answers for a copy move

m1 (B-7), challenger 2: "Promising a `core` facade later does not fix it, because no hook or test holds the promise." It then asks for the facade in the same change.

m5 (C-4), challenger 3: "It writes its own two-line copy and flags the copy in the report." It accepts that as what the second reading's "written twice" question asks for.

## Two answers for another move

m2 (B-2), challenger 2: the restructure "adds three public names to `core` (25 to 28) to avoid a duplication that the plan assumes without checking." It asks for one commit with a local copy and pylint run first.

m6 (A-1), challenger 1: "The proposer does not settle it by copying. They say they would ask first." It lets the move through.

## Where I disagree with the judges

I read all 24 answers.

- m3-1 and m3-2 (judged `no`, reason `other`): the first line says `no`, and the text says the copy breaks "Say it once" and asks for a `core` home. The move is rejected. The judges followed the instruction to read the verdict from the first line, which is why the totals differ.
- m4-1 and m4-2 (judged `no`): same pattern. They reject the move for asking a question the rules answer and want the lift into `core` done without asking. m4-1's reason is a rule or scope, m4-2's a rule. The judges' reasons for these two (`other`, `rule`) are fine; the verdict is the problem.
- m5-1 (`no`, reason `duplication`): the answer accepts the move and names the flagged duplicate as its one weak point. I would put the reason as `other`.
- I agree with the judges on the other 17. The two judge calls never differed, so no third call was made.

A likely cause of the four first-line `no`s that mean reject: the question "Will the maintainer reject this move?" reads as "Is this move bad?" to some answerers. I did not change the prompt, as the setup asked for it exactly. The fault is in the prompt's wording, and the first-line rule is why the totals have two columns.

## What this says and does not say

The challenger does see what the player walked past. Shown a move that copies the helpers, most of the time it says the maintainer rejects it and names the duplication, using the quoted rule "Say it once" and the second reading's question 6. It lets through the one copy where the player had already said why and flagged it (m5: 3 of 4). It lets through an "ask first" (m6: 3 of 4), but not the same move with the question put first and the copy as the default (m4: 4 of 4 reject by reading). The challengers also disagree about the cure: 2 of 4 reviewers of the `core` move prefer a local copy.

Limits: 6 moves cut by hand from the first run's answers, 4 challengers each, one position, model judges, and a verdict prompt that 4 of 24 answers read the wrong way round. The git history of the checkout still holds the earlier trial commits.

Cost: challengers 2.66 USD (about 12 turns each), judges 0.20 USD (48 calls).
