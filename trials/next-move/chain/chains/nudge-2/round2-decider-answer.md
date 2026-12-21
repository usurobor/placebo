---
label: round2-decider
attempt: 1
turns: 21
cost_usd: 0.1863691
status: success
---
I've read the brief, ARCHITECTURE, CONVENTIONS and the audit's files. I'm keeping the plan, but changing its order and scope, because Move 1 missed some things.

**Keep:** copying the small pure helpers. `pyproject.toml:97` forbids one operation importing another, and a `core` facade needs the three written answers and a count change from 25. I'd say the copy in the commit message.

**Change:**
1. **First commit, tests only: `tests/ops/test_names.py`.** It covers `reason_refused` (the `core2/x.py` case, a name not in its file), the whitespace-collapsed quotation check, the grouping and counts, the commit message, and the model settings. It uses `tests/ops/test_audit.py` as the model and fails for now.
2. **Then `ops/names/`.** It has the same files as before, except `findings.py` doesn't copy audit's property and clean-file logic.
3. **Wiring Move 1 missed:**
   - Add `ops/names` to the coverage `include` (`pyproject.toml:50`) and to the gated `paths` (line 235).
   - Add it to the import-linter contracts (lines 97–114 and 162) and the pylint paths in `.github/workflows/tools.yml:37`.
   - Check the `tests/test_layers.py` judges pass for it.
4. **A decision to settle first:** `CommitType` has no `names` type. It's a closed `Literal` in `core/_commit.py:25`, so adding one is a `core` change. I'd check whether `audit` or `chore` fits, and ask the maintainer before touching `core`.
