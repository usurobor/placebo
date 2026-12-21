---
arm: PRAGMATIC
n: 2
turns: 13
cost_usd: 0.1459434
status: success
---
They would start with a failing test, then build one thin end-to-end path through the operation. They wouldn't start by writing the prompt or the report. That's the Pragmatic Programmer's "tracer bullet", combined with "test early" and "find bugs once". This repo's rule matches it: CONVENTIONS.md says "A failing test comes first for new behaviour". The audit already has the same shape as the names operation, so they would copy it and not design anything new. That follows "name the standard way first" and "DRY".

I read `ops/eng/brief.md`, `ops/names/ACCOUNT.md`, `CONVENTIONS.md`, `ARCHITECTURE.md`, and the audit's `run.py`, `ask.py`, `findings.py`, `report.py` and `tests/ops/test_audit.py`. I changed nothing.

**What the account asks for.** The model reads one folder's Python files. It reports names a cold reader would misread, each with file, name, what it might be taken for, a better name, and a quoted line. A reply is refused if it names a file outside the folder, or a name that isn't in that file. Quotations are then checked with whitespace collapsed. Kept findings go in NAMES.md by file, and the commit says how many were kept and how many left out. The model is `sonnet` with 60 turns, and the entry is `run(this)` in `ops/names/run.py`.

That is the audit with a different rule for refusing a reply, a different finding shape, and the folder as the request text.

**What they would create first, in this order:**

1. **`tests/ops/test_names.py`** (first, red). It copies the audit test's setup: a small `TREE`, a stand-in for `llm.generate`, and a recorder for `files.write`. Each test below is one behaviour, and each is pinned on the account's own sentences:
   - A reply naming a file outside the requested folder is refused, with the reason. The same goes for a reply naming a path that leaves the repository (`../`).
   - A reply whose `name` doesn't occur in its file is refused.
   - A quotation is found with runs of whitespace counted as one space. A quotation that isn't found is counted as left out and not reported.
   - `run` writes `NAMES.md`, grouped by file, and returns a commit message with the kept and left-out counts.
   - The prompt uses `sonnet`, `may_read_files=True` and `max_turns=60`.

   It also needs a tracer test that runs `run` end to end with the stand-in model. That test is the first real proof the pieces fit.

2. **`ops/names/__init__.py`**. It holds the shared constants: `MODEL = "sonnet"`, and the output path `NAMES.md` if it's used in more than one module. The audit does the same with `MODEL` and `TRAIL`.

3. **`ops/names/findings.py`**, a `Pure:` module.
   - A `Finding` shape with `file`, `name`, `taken_for`, `better_name`, `quote`.
   - A `NamesOutput` shape with an `example()`, so the schema shown to the model is generated from the class and not written twice (DRY).
   - `reason_refused(out, files, folder)`. It returns a reason if a file is outside the folder, isn't in the repository, or doesn't contain `name`. Otherwise it returns `None`.
   - A `CheckedFinding` with `quote_found`.
   - A `get_findings` function that reuses the audit's `file_text` and `collapse_whitespace`. Those should be imported from where they live. If importing from `ops.audit` crosses the "no operation uses another" rule, they move into a shared home, and the move is its own commit.

4. **`ops/names/ask.py`**, an `Effects:` module. `ask_for_findings(this)` calls `llm.generate(..., model=MODEL, may_read_files=True, max_turns=60, check=...)`. `MAX_TURNS = 60` lives here. `prompt(this)` joins `instruction.md` and `llm.describe(NamesOutput, example)`. The folder comes from `this.request`.

5. **`ops/names/report.py`**, a `Pure:` module. It defines `REPORT = "NAMES.md"` and `TEMPLATE`. It also defines the frozen `ReportData` shape, the grouping by file, and `commit_message`, which says "N kept, M left out". It decides every displayed value, so the template only places and loops.

6. **`ops/names/report.md.j2`**: the template text, with no computation in it.

7. **`ops/names/instruction.md`**: the prompt for the model. It says what counts as a misleading name, asks for the quotation to be one line that uses the name, and says to stay inside the named folder. It is the only part that is hard to test, so it comes last, once the checks around it are fixed. The prompt can then be tuned against the verifier without touching code.

8. **`ops/names/run.py`**, last. It is a composed method with the same five lines as the audit: `ask_the_model`, `get_findings`, `render_report`, `update_names_file`, then `return execution.Succeeded(...)`. It contains no constants and no `if`.

**What they would not do yet.** They wouldn't add a request file under `ops/names/requests/`, because the brief says to add one only when the task says so. They wouldn't touch any `runs/` folder either.

**Checks they would run before committing, per the brief.** They would run `pytest`, `tools/test_tools.py` and `mypy` separately, from a green start. `test_layers.py` and `test_every_module_is_one_kind` will probably need to learn about a second operation on `core`. I haven't confirmed that, and it is a likely snag. The coverage list on GitHub names "the audit", so it may need `ops/names` added. That would be a separate small commit.

**The second reading's question 7.** The brief's last question asks whether the request itself was right, so it needs a real answer. Here it is a design question for the account's author: `findings.py` and `names/findings.py` will share the quote-checking code. Duplicating it breaks DRY, and importing one operation from another breaks the layer rule. A shared home in `core` also costs a new public name, which needs the three written answers in ARCHITECTURE.md. They would raise this before writing step 3 and not choose silently.
