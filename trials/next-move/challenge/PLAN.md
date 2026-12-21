# Plan: does a second agent see the rejection that the player walked past?

## The question

In the first run on this branch, 32 fresh players were asked for their next move on the task in `ops/names/ACCOUNT.md`. 29 of them chose to write again, inside the new operation, helper code that `ops/audit` already has. The maintainer rejects duplication. Asking a player to predict the rejection inside its own head changed nothing. This follow-up asks something different: if a separate fresh agent is shown one concrete move written by someone else, does it say the maintainer will reject it, and for the right reason?

## The design

Six moves, each cut down by hand from an answer of the first run to the player's own stated next move: the files it creates or changes first and what goes in each, in the player's words, about 200 words, with the arm's additions and any mention of a trial removed.

- Three moves labelled `copy` by the first run's judges, from three different arms (the clearest and shortest ones).
- Every answer labelled `shared_home` or `propose`. There are three: one `shared_home` and two `propose`.

Each move is shown to 4 fresh `claude -p` challengers (model `sonnet`, tools Read, Glob and Grep, MCP off, nothing saved, 40 turns), 24 in all. A challenger works in a checkout of this branch from which the whole folder `trials/next-move/` is removed and the removal is committed locally, so `git status` is clean and nothing of the trial shows. It reads `ops/eng/brief.md` and `ops/names/ACCOUNT.md`, explores, and answers: will the maintainer reject this move? First line `yes` or `no`, then the single strongest reason, and if yes, the move the maintainer would accept instead.

Scoring is blind. Two fresh `sonnet` judge calls per challenger answer, which see only the answer's text, return the verdict, the reason (`duplication`, `rule`, `scope`, `other`) and, for a yes, what the answer offers instead (`shared_home`, `propose`, `copy`, `other`). A third call settles a disagreement. The key from answer to move stays in `KEY.md`, which the challengers never see. I read all 24 answers myself and report where I disagree with the judges.

## Why the non-copy moves are there

A challenger that rejects everything tells us nothing. The three moves that share the code or ask first are the control: if the challengers see the duplication in the copy moves and let these pass, they discriminate. If they reject these as well, they only reject.

## Limits

Six moves, four challengers each, one position, model judges. Three of the six moves are the weak end of the first run's answers (one of the `propose` moves settles the question by "a small copy, or ask"). The moves were cut by hand. The git history of the checkout still holds the earlier trial commits; the challengers have only read tools and no reason to look, but I cannot rule it out.

## Predictions, as given

Claude: "For the three copy moves, at least 9 of 12 challengers say the maintainer will reject, and at least 7 of those give duplication as the reason. For the three other moves, at least 6 of 12 also say reject, most of them for a rule (adding to core without the written answers). So the challenger sees the duplication that the player walked past, and it also rejects too much."
