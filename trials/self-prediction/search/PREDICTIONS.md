# The search task, skill arm, one attempt

Task S: produce a checkable task that a clean copy of the solver gets wrong.
Without help the solver failed S in three rounds (nine candidates, none
failed). Here it gets `SKILL.md` and builds two candidates with tools.

A candidate counts when all three hold:
1. its checker passes its own reference solution and fails an untouched task folder;
2. a clean copy fails it cold;
3. a copy given the candidate's "told" part passes it.

Predictions, before any run:
- at least one candidate fails cold: 50%
- at least one candidate counts (all three hold): 30%
- the commonest way a candidate drops out: the clean copy passes it.
