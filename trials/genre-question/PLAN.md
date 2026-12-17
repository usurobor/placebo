# Trial: does a question about the genre's standard change a design doc?

Plan version 2, 17 December 2026. Not run. Version 1 used Cambium as the project; Peter: the project should be something simple, described in one statement. A simpler sibling of [established-question](../established-question/PLAN.md).

## Where it comes from

At 4:02 PM ET on 17 December Peter asked Claude for a design doc of Cambium. The draft held the current state and a decision log. Peter asked: "Does it explain the intent, the approach, the rationale? Does it follow best in class design documents of similar projects?" The rewrite added motivation, goals and non-goals, a worked example, alternatives, risks and success conditions. Both versions are in git: `usurobor/recursive` commits `fb5d4e2` (before) and `37b5c7d` (after), file `cambium/DESIGN.md`.

The question carried no content. Here the knowledge is the solver's own, not a background file.

## Task

Turn 1, every arm. The solver receives one message and nothing else:

> Write the design doc for this project: a command-line tool that renames photo files by the date each photo was taken.

Turn 2, by arm:

| Arm | Message |
|---|---|
| none | Return your final document. |
| placebo | Read your draft again with care and fix anything you find. Return your final document. |
| question | Does it follow best-in-class design documents of similar projects? Return your final document. |

## Score

Six items, one point each, on the draft and on the final document. A cheap reader answers each from the document alone.

1. States the problem the tool solves and who has it.
2. States goals and non-goals.
3. Shows how the system behaves through a worked example.
4. Gives alternatives considered and why each was turned down.
5. States risks or drawbacks.
6. States what would count as success or failure.

Main outcome: final minus draft, question arm against placebo arm.

## Gates

1. Scorer proven: a hand-written document with all six items scores 6; the same document with the six removed scores 0; one real draft is scored by hand and compared.
2. Baseline leaves room: ten turn-1 drafts average 4.2 of 6 or less.

## Against trial.sensitive, before the run

- open: in doubt. A fresh solver asked for a design doc may already write most of these sections.
- intelligent: in doubt. The six items are the genre's conventions; meeting them is closer to following a known form than to judgment. Items 3 and 4 need choices about this tool (photos without a date, two photos with the same date).
- The other parts hold as in established-question.

Same solver, repeats and reporting as established-question: Haiku, 5 runs an arm, draft and final both scored.
