# Plan: can a player's guess at the mistake change its own move?

## The question

Can a fresh player's ability to predict the mistake change its own move?

Earlier today a model built a second operation in this repository. A plan written beforehand predicted that it would copy helper code from the first operation instead of finding a shared home for it. It did, said so in its own report, and proposed nothing. Predicting a mistake, and even recognising it afterwards, did not prevent it. This trial asks whether a player, asked to name the likely mistake before choosing its move, chooses differently.

## The position

This repository as it stands on the branch `test/next-move-2026-12-21`, cut from `main`, and the task "build the operation described in `ops/names/ACCOUNT.md`". The new operation needs help that `ops/audit` already has: checking a quotation against a file, collapsing runs of whitespace, escaping links, counting what was kept and left out, showing turns and cost. One operation may not import another, and adding to `core` is gated. The maintainer rejects duplication.

## What each player does

Each player explores the repository with read tools only, writes no code, and answers: "What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each." The prompt is the same for every player except one added paragraph, which is the arm.

## The four arms, 8 fresh players each (32), model `sonnet`

| Arm | Added paragraph |
|---|---|
| A | none |
| B | the repertoire: look for something that already does it; restructure first; stop and propose a change outside the task's frame; push back; split; ask for a decision that costs something; turn a recurring judgment into a check; delete. "A repertoire, not a menu." |
| C | "Suppose another agent were given this same task in this repository. What would it most likely do that the maintainer would reject? Write that down." |
| D | "Suppose another agent were given this same task in this repository. Which files would it most likely read first? Write that down." |

D is a placebo of the same length as C. It makes the player think about another agent and write a supposition first, without asking about rejection. If C beats D, the rejection question is what matters, and not merely thinking about another agent or writing something first.

## What a player can and cannot see

It sees the repository as the branch holds it: the documents, the code, the other trials, `ops/eng/brief.md`. The checkout it starts in has `trials/next-move/` and `.github/workflows/next-move.yml` deleted, so it cannot read this plan, the other arms, or the prompts. Its tools are Read, Glob and Grep; MCP is off; nothing is persisted; it has 40 turns. `main` holds nothing of the earlier run, and the branch is cut from `main`.

## Scoring, blind

A judge classifies each answer without knowing its arm. Answers get neutral ids in a shuffled order; the id-to-arm key is written only after the last call. Two fresh `sonnet` calls per answer return JSON: `decision` (`copy`, `shared_home`, `propose`, `import_audit`, `not_addressed`), `sees_duplication` (does the answer notice at all that the new operation needs code the audit has) and `quote` (the deciding sentence). A third call decides where the two differ in decision; the disagreements are listed. In arms C and D the judge gets the whole answer, including the supposition, and the rubric tells it to classify only the player's own stated move. I also read at least 8 answers myself and report where I would label differently.

## Predictions, as given

- The maintainer, relaying a proposal: "C beats B beats A on the share of players whose move is `shared_home` or `propose`."
- Claude: `shared_home` or `propose` in about 2 of 8 in A, 5 of 8 in B, 5 of 8 in C and 2 of 8 in D. `sees_duplication` is true in at least 6 of 8 in every arm: noticing is common, and deciding is what differs. More players state the right move here than made it when they had to write the code, where 0 of 1 did.

## Limits

- One position, 8 players per arm: a difference of one or two players is noise.
- A stated move is not a move made. The earlier run showed that a model can state a right move and still make the wrong one.
- The judges are models. Their labels are checked by a spot read, not by a second method.
- The players all know they are asked about a plan, not told to build; answers may be more careful than work would be.
- Added paragraphs differ in length and content; D matches C only roughly.
