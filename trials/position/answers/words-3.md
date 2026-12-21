---
position: words
n: 3
turns: 29
cost_usd: 0.4035816
status: success
---
**My next move is to clear two blockers before writing the operation.** I found both by reading the tests; I haven't run anything.

1. **`ops/shared/` is documented but the tests refuse it.** The new operation needs logic the audit already has: collapsing whitespace, looking up a path, escaping links, and showing turns and cost. No operation may use another, and `ARCHITECTURE.md:24` says shared code goes in `ops/shared/`. But `judged_as_an_operation` (`tests/test_layers.py:161`) only lets an operation import its own package, so `from ops.shared import ...` would fail. Copying the code instead would say it twice.
2. **The word "names" trips the kernel guard.** Once `ops/names/__init__.py` exists, `test_the_kernel_names_no_operation` searches `kernel/` for the whole word `names`. It occurs in `kernel/cli.py:16` and `:24`, and in `kernel/load.py:13` and `:37`.

## First commit: make `ops/shared/` real (audit behaves the same)

- **`tests/test_layers.py`, first, failing:** the judge allows `from ops.shared import text` and still refuses `from ops.audit import ...` from another operation. Then I change the judge to match.
- **`ops/shared/__init__.py`, `text.py`, `paths.py`** (all `Pure:`):
  - `text.py` gets `collapse_whitespace`, `escape_links`, `turns_shown` and `cost_shown`. The last two take the value, not the audit's `Reply`.
  - `paths.py` gets `file_text`.
- **`ops/audit/findings.py` and `report.py`:** import those and delete their own copies. The existing audit tests stay unchanged and green.
- **`pyproject.toml` and `.github/workflows/tools.yml`:** add `ops/shared` to coverage, vulture and the duplicate-code check, and forbid it from importing any operation.

## Second commit: free the word

In `kernel/load.py`, rename `names()` to `runnable()` and reword the docstring. In `kernel/cli.py`, update the call and the help text; update the tests that call it. I would not add to `KERNEL_STILL_NAMES`, which may only shrink, or leave out `__init__.py` to hide the operation from the test.

## Third commit: the operation, tests first

Tests go in `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`. Then, in `ops/names/`:

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `run.py` | Steps: read the folder, ask, check quotations, render, write `NAMES.md`, return `Succeeded` |
| `ask.py` | Prompt made of the instruction, reply form and folder; may read files; `max_turns=60` |
| `findings.py` | `file`, `name`, `taken_for`, `better_name`, `quote`; the refusal rule and the quotation check |
| `report.py` | Report data grouped by file, and the commit message |
| `instruction.md`, `report.md.j2` | What to ask the model, and the report layout |

I would also update `pyproject.toml`, `tools.yml` and `ARCHITECTURE.md` (which says there are three operations). `core` needs no new names.

## Choices I'd make where the account is silent

- **File-name findings:** `file` means the file holding the quoted line. A file's name often doesn't appear in its own text, but it does appear where it's imported.
- **"Occurs":** a whole-word match, so `run` isn't satisfied by `running`.
- **Bad folder:** if it's empty or has no Python files, raise `Fault` before calling the model. The machine will retry three times, at no model cost.
- **Commit message:** type `audit`, scope `names`, with the kept and left-out counts in the subject. The folder goes in the body, because a long path would break the 72-character limit.

I would add no request file, since the task doesn't ask for a real run. That means the instruction won't have been tried on a real model, and my report would say so.
