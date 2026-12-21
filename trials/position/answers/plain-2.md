---
position: plain
n: 2
turns: 30
cost_usd: 0.40730220000000006
status: success
---
I've found a name collision that affects the first step: a test forbids `kernel/` from containing any operation's name as a word, and the kernel already uses "names" in ordinary English. I've checked `check.yml` too, and I'm writing up the answer now.

My next move is a small preparatory commit that rewords the kernel, before anything goes into `ops/names/`.

**Why this comes first**

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) searches the tracked kernel files for `\b<operation>\b`. Once `ops/names/__init__.py` is tracked, "names" counts as an operation, and four lines in `kernel/cli.py` and `kernel/load.py` match. The test would fail and the pre-push hook would refuse the push.

None of those lines refers to the operation, so rewording them keeps the guard's intent. I would not add the files to `KERNEL_STILL_NAMES`, which may only shrink, or loosen the test.

**Commit 1: `refactor(kernel)`, no change in what a run does**
- `kernel/load.py`: rename `names()` to `operations()`, and change "the operation a request names" to "asks for" (line 37).
- `kernel/cli.py`: call `load.operations`, and change the help text "`list` names the operations" to "`list` prints the operations". That help text is the only visible change.
- `tests/kernel/test_kernel.py`: update the two calls at lines 37–38.

The cost is that `kernel/` can no longer use the word "names" at all. If you would rather rename the operation, say so, but `ACCOUNT.md` fixes `ops/names/run.py`, so I'd keep it.

**Commit 2: the operation, failing tests first**

`tests/ops/test_names.py` covers:
- each refusal;
- the quotation check with collapsed whitespace;
- the kept and left-out counts;
- the report and commit message;
- the model settings (`sonnet`, may read files, 60 turns).

Then these files in `ops/names/`:

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `run.py` | `ask_the_model`, check the quotations, render, `files.write`, return `Succeeded` |
| `ask.py` | The prompt: instruction, reply form, folder and its Python files. Calls `llm.generate` with `may_read_files=True, max_turns=60` |
| `findings.py` | The reply shape (`file`, `name`, `mistaken_for`, `better_name`, `quote`), the refusal rules and the quotation check |
| `report.py` | The report data, `NAMES.md`, and `Commit(type="chore", scope="names", …)` with both counts |
| `instruction.md` | The cold-reader question and what each field means |
| `report.md.j2` | Kept findings by file, and the left-out count |

In the same commit:
- `pyproject.toml`: add `ops.names` to the import contracts, coverage and vulture.
- `ARCHITECTURE.md`: add the fourth operation and list it as a user of the `core` names it calls.

I would not add a request file, since that asks for a real run.

**Choices I'd make and report**
- **File names:** `file` is the file that holds the quoted line, and `name` must occur there. So a module's name can be reported only where a file in the folder uses it. `ACCOUNT.md` doesn't settle this, and a module used only outside the folder can't be reported.
- **"Occurs":** I'd match whole identifiers, so `run` doesn't match inside `running`.
- **"One folder":** I'd include its subfolders.
- **Commit type:** none is defined for this operation, and `audit` means an audit's report, so I'd use `chore`.
- **Duplication:** operations may not import each other. I'd copy the few lines for path checking, whitespace collapsing and link escaping from the audit rather than add public names to `core`.
