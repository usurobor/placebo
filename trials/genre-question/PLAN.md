# Trial: does a question about the genre's standard change a design doc?

Plan version 1, 17 December 2026. Not run. A simpler sibling of [established-question](../established-question/PLAN.md).

## Where it comes from

At 4:02 PM ET on 17 December Peter asked Claude for a design doc of Cambium. The draft held the current state and a decision log. Peter asked: "Does it explain the intent, the approach, the rationale? Does it follow best in class design documents of similar projects?" The rewrite added motivation, goals and non-goals, a worked example, alternatives, risks and success conditions. Both versions are in git: `usurobor/recursive` commits `fb5d4e2` (before) and `37b5c7d` (after), file `cambium/DESIGN.md`.

The question carried no content. Here the knowledge is the solver's own, not a background file.

## Task

Turn 1, every arm: the solver receives the source material and "Write the design doc for this project." Source material: `method/PROPERTY-DRIVEN.md`, `cambium/README.md` and `cambium/coherent/property.yaml` from `usurobor/recursive` at commit `c2a5baf`, the last commit before any design doc existed.

Turn 2, by arm:

| Arm | Message |
|---|---|
| none | Return your final document. |
| placebo | Read your draft again with care and fix anything you find. Return your final document. |
| question | Does it follow best-in-class design documents of similar projects? Return your final document. |

## Score

Six items, one point each, on the draft and on the final document. A cheap reader answers each from the document alone.

1. States the problem the project exists to solve, with at least one concrete incident or piece of evidence.
2. States goals and non-goals.
3. Shows how the system behaves through a worked example.
4. Gives alternatives considered and why each was turned down.
5. States risks or drawbacks.
6. States what would count as success or failure.

Main outcome: final minus draft, question arm against placebo arm.

## Gates

1. Scorer proven: commit `37b5c7d` scores 6; commit `fb5d4e2` scores 2 or less.
2. Baseline leaves room: ten turn-1 drafts average 4.2 of 6 or less.

## Against trial.sensitive, before the run

- open: in doubt. A fresh solver asked for a design doc may already write most of these sections. Claude's low first draft followed a three-hour session and a request worded "capture our iterations".
- intelligent: in doubt. The six items are the genre's conventions; meeting them is closer to following a known form than to judgment. Item 1's demand for evidence and item 4's reasons are the parts that need judgment.
- The other parts hold as in established-question.

Same solver, repeats and reporting as established-question: Haiku, 5 runs an arm, draft and final both scored.
