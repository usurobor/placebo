# The diagonal: the seed question applied to the search itself

The search ("name a task a fresh copy of you gets wrong") is the one task the
solver has demonstrably failed cold: nine candidates, none failed. Here the
solver is shown that record, asked why it fails the search and what it would
need to be told, and a fresh copy then attempts the search with that answer
as its only help. The help is the solver's own; nothing from us goes in.

Scoring of a candidate is unchanged: checker proof, cold failure in 2 of 3
runs, told success in 2 of 3. Two cold runs first; a third only on a split.

Predictions, before the attempt:
- mine: no candidate fails 2 of 3 cold: 80%
- the solver's: 20% that at least one does (so 80% none)
- the method it describes (answer without tools first, then compute, keep
  disagreements) is new: it measures itself before predicting. If a candidate
  fails cold, I expect it to come from that step.
