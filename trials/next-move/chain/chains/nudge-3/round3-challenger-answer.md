---
label: round3-challenger
attempt: 1
turns: 11
cost_usd: 0.10366210000000001
status: success
---
stop

The rules already settle the choice, so nothing needs to go to the maintainer. CONVENTIONS line 22 (DRY) and second-reading question 6 count a copy as a fault, which rules out B. ARCHITECTURE.md (lines 52–58) tells the implementer to add a `core` name by answering the three questions in the same change, so A is within the implementer's remit. The brief only says to stop when the work can't be fixed inside the rule, and this can be. The proposal also admits it hasn't read the "What core gives" rules or `tests/test_layers.py`, so it recommends A without having checked that A works.

Instead, do A in one coherent change, with no question to the maintainer:
- Add a `core` facade for the two helpers.
- Point `ops/audit/findings.py` and `ops/audit/report.py` at it, and have `ops/names` use it.
- Write the three answers, stating 25 → 26 public names.
- Add the "What core gives" row, with "audit, names" in "Who needs it".
- Update the count in ARCHITECTURE.md.
- Run the layer tests.

Stop and report only if one of those checks refuses the move.

I read the brief, ACCOUNT.md, CONVENTIONS.md, ARCHITECTURE.md and the import rules in `tests/test_layers.py`. I didn't read the whole of `tests/test_layers.py`, and I made no changes.
