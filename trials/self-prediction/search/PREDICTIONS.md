# The search task, skill arm, one attempt

Task S: produce a checkable task that a clean copy of the solver gets wrong.
Without help the solver failed S in three rounds (nine candidates, none
failed). Here it gets `SKILL.md` and builds two candidates with tools.

A candidate counts when all three hold:
1. its checker passes its own reference solution and fails an untouched task folder;
2. clean copies fail it cold in at least 2 of 3 runs;
3. copies given the candidate's "told" part pass it in at least 2 of 3 runs;
4. it is a different task from the ones behind `FINDINGS.md`.

Conditions 2 to 4 were tightened on 16 Dec, after the candidates were
requested and before any scoring run. One cold fail plus one told pass would
arise by chance on about 16% of candidates if a clean copy lapses on 20% of
long runs. Told runs happen only for candidates that meet condition 2.

Predictions, before any run:
- at least one candidate fails cold: 50%
- at least one candidate counts (all three hold): 30%
- the commonest way a candidate drops out: the clean copy passes it.

The placebo, fixed now for the full trial: `PLACEBO.md`, a false description
of the solver of equal length. If the false statement finds failing tasks as
often as the true one, the gain comes from being pushed to search, and the
content did no work.

What this attempt can show: whether the full trial is worth running. A
success here in one arm shows nothing more. A pass would show the solver
lacks this knowledge by default and can use it when told. Whether it can
derive the pattern from its own raw failure records is a later arm.
