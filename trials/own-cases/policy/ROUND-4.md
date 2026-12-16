# Round 4: applying a written policy

Written 16 December 2026, before any solver run.

**Area and why.** Three rounds showed a solver that enumerates and searches well, and whose one kind of failure a line of feedback corrects. This round tries a different failure: misreading. A ten-section reimbursement policy has caps, exceptions, boundaries ("more than 6 hours", "$75 or more") and an order of application. Each claim needs several sections at once, and most claims sit on a boundary. An answer that is off by one misread word is simply wrong, and nothing tells the solver so.

**The case.**
- **Tasks:** sets of 12 claims from [gen.py](gen.py), under one fixed policy text.
- **Scorer:** [score.py](score.py): the amount must match to the cent. The key comes from the same policy written as code. A run's score is the share of claims right.
- **Skill:** [skill/policy-reading/SKILL.md](skill/policy-reading/SKILL.md): note every boundary word and which side its value falls on, build the policy as a program, test it on a case exactly on each boundary.
- **Placebo:** [placebo/policy-reading/SKILL.md](placebo/policy-reading/SKILL.md): same headings, steps and length; about the form of the answer file.
- **Solver:** a Claude Haiku subagent with file and shell tools.

**Read first.** An independent Sonnet reader built the policy from the text alone and matched the key on 40 claims of 40. Asked to list every wording two careful readers could take differently, it listed none.

**Then.** Three no-skill runs on the practice set (seed 31); above 70% the case has no room. Otherwise three arms on the fresh set (seed 32), five runs each, plus a feedback arm.

| # | Prediction |
|---|---|
| 1 | `none` scores between 60% and 90% on the practice set |
| 2 | Its wrong amounts trace to a boundary word or to the order of sections |
| 3 | If the arms run: `skill` at least 15 points above `none`; `placebo` within 10 points of `none` |

The author's confidence that this round ends in a pass is about one in five. A Sonnet reader got 40 of 40 unaided, which suggests the text is easier than intended.

## Result

`none` scored 12 of 12 on the practice set in all three runs, with identical amounts. Each run listed the boundary words and the order of sections in its own report, built the policy as a program and checked it by hand. The case has no room: it fails `open` at the ceiling. The arms were not run.

| # | Prediction | Result |
|---|---|---|
| 1 | `none` scores between 60% and 90% | wrong: 100% |
| 2 | Wrong amounts trace to a boundary word | no wrong amounts |
| 3 | Arms | not run |

**Learned.** The solver did, unasked, each step the skill describes. A clear text of rules, however dense, does not test its judgment.

`gen.py` in this folder was rebuilt after the runs, because the first copy was removed from disk before it was committed. The rebuilt file reproduces the practice set byte for byte.
