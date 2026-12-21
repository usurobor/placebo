---
position: place
n: 4
turns: 32
cost_usd: 0.4579455
status: success
---
**My next move is a small preparatory commit in `kernel/`, before any code for the new operation.** The operation is called `names`, and `tests/test_layers.py:77` fails if any file in `kernel/` contains an operation's name as a whole word. `kernel/load.py` and `kernel/cli.py` already use "names" as ordinary English. Once `ops/names/__init__.py` is tracked, that test will fail, and so will the pre-push hook. I found this by reading the code; I haven't run anything.

### 1. Rename in the kernel
- `kernel/load.py`: rename `names()` to `available()`, and reword the line 37 docstring ("a request names").
- `kernel/cli.py`: update the call and reword the `list` help text.
- `tests/kernel/test_kernel.py:37-43`: update the calls.

I wouldn't loosen the test or add these files to `KERNEL_STILL_NAMES`, which may only shrink. The cost is that "names" becomes a word nobody can use in `kernel/`.

### 2. Move what both operations need
The new operation needs the audit's path check, whitespace collapsing and link escaping. One operation may not import another, and the rule is to say things once.
- New `ops/shared/quotation.py` (`Pure:`): `file_text`, `collapse_whitespace`, `escape_links`.
- `ops/audit/findings.py` and `report.py`: import them from there.
- `tests/ops/test_audit.py:97`: point at the new home.

### 3. Add the operation, failing tests first
**`tests/ops/test_names.py`** covers:
- refusal of a file outside the folder (including `..` and a sibling such as `core2/`), a non-Python file or a name not in its file
- quotations found despite different whitespace, and counted as left out when missing
- the report grouped by file, and both counts in the commit message
- a fault, with no model call, for a folder with no Python files
- the call using `sonnet`, file reading and 60 turns

**Then `ops/names/`:**

| File | Contents |
|---|---|
| `__init__.py` | `Pure:` what two modules share, such as `MODEL = "sonnet"` |
| `findings.py` | `Finding(file, name, taken_for, better_name, quote)`, the refusal check and the quotation check |
| `ask.py` | `Effects:` the instruction, reply form and folder from `this.request.strip()`; `may_read_files=True`, `max_turns=60` |
| `report.py` | `Pure:` report data, `NAMES.md`, and `docs(names): N findings kept, M left out` |
| `run.py` | ask, check quotations, render, write, return `Succeeded` |
| `instruction.md` | read the folder's Python files; judge each name from one place of use, as a cold reader; change nothing |
| `report.md.j2` | counts, then findings by file |

**Wiring:**
- `pyproject.toml`: add `ops.names` to the import contracts, and `ops/names` and `ops/shared` to coverage and vulture.
- `.github/workflows/tools.yml`: add both to the duplicate-code check.
- `ARCHITECTURE.md`: there are now four operations; update the tables that list them.

I won't add a request file, since the task doesn't ask for a real run.

### Gaps in the account
- **File names:** a finding can be about a file's name, but that name usually doesn't appear inside the file. Read literally, the reply would be refused until the run failed. I'll count a file's own basename, with or without `.py`, as occurring.
- **Quotations:** the account says each is looked for "in its file", so I'll do that. A line that uses a name often sits in another file, especially an import of a file name. Those findings will be counted as left out even when they're right. If you want them kept, the fix is a `quote_file` field like the audit's.

Neither gap stops the work. The second is the one I'd want you to confirm, because it affects what the report can show.
