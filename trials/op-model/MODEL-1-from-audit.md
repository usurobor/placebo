# How an operation is written here, as far as audit shows

## PART 1. THE SHAPE

An operation is a folder of seven kinds of file. `__init__.py` holds constants that two or more modules share. `run.py` holds the entry function `run` and the step functions it calls, and it is the only place that writes a file or renders a template. `ask.py` holds the one model call, and `instruction.md` holds the text sent to the model. `findings.py` and `report.py` are pure: shapes, checks, and the data and commit message for the report. `report.md.j2` is the report's template. A reader starts at `run.py`, whose docstring says the steps follow in the order `run` calls them. A run asks the model, checks each reply item against the repository, renders the report, writes `AUDIT.md`, and returns `Succeeded` with a commit message. Failure of the model call is raised as a `Fault`.

## PART 2. THE RULES (most general first)

**1. Every module's docstring opens with "Effects:" or "Pure:", and the label is true.**
- Shown by: `"""Effects: the audit, as its steps…` (run.py); `"""Effects: the one question the audit puts to a model…` (ask.py); `"""Pure: what a finding is, why a reply of findings is refused…` (findings.py); `"""Pure: the data of AUDIT.md for its template…` (report.py); `"""Pure: what two modules of the audit both need, each said once."""` (`__init__.py`).
- For: a reader knows before reading whether a module can touch the world.
- PRINCIPLE.
- Too narrow or wrong if: another operation has a module that must mix a computation with an effect, so that neither label fits without splitting it into awkward halves.

**2. A Pure module imports from `core` only shapes, types and plain helpers. It never imports `llm`, `files` or `template`. Effects modules import those.**
- Shown by: `from core import trail` / `from core.shape import Shape, Text` (findings.py); `from core import execution` / `from core.commit import Commit` (report.py). Compare `from core import execution, files, llm, template` (run.py) and `from core import execution, llm` (ask.py).
- For: effects cannot hide inside the code that computes values, and the pure code can be checked without running anything. (This is my reading.)
- PRINCIPLE.
- Wrong if: another operation's pure module has to import `llm` or `files` to do its job, for example a pure check that must read a file.

**3. The entry function is `run(this: execution.Execution) -> execution.Succeeded`. Its body is a short list of named steps, each result passed to the next, with no logic of its own.**
- Shown by: `def run(this: execution.Execution) -> execution.Succeeded:` / `reply = ask_the_model(this)` / `findings = get_findings(reply, this.files)` / `report = render_report(findings, reply, this)` / `update_audit_file(report)` / `return execution.Succeeded(message=commit_message(findings))` (run.py).
- For: the whole operation can be read as one list from top to bottom, and mechanics stay in the modules below.
- PRINCIPLE for the signature and the flat list of steps. The straight line with no branch is a PARTICULAR.
- Wrong if: another operation needs a loop, a branch or a retry in `run` itself, so that the body is not a straight list.

**4. An operation receives exactly one argument, the execution, called `this`. It reads every input from it and returns a `Succeeded` carrying a commit message. It uses no globals or environment for input.**
- Shown by: `this.files`, `this.own_files[TEMPLATE]`, `this.started`, `this.head`, and `return execution.Succeeded(message=commit_message(findings))`.
- For: everything an operation depends on can be listed from the signature and the use of `this`. (I am inferring this.)
- PRINCIPLE.
- Wrong if: another operation takes parameters (a path, a scope, a flag) that `this` does not carry.

**5. Failure is expressed in three ways, and none returns None for failure silently.**
- An expected failure of a core call comes back as a value in a union: `-> Reply | llm.Failed`.
- `run.py` turns that value into `raise execution.Fault(asked.reason)`.
- A refusal check returns `str | None`: the reason, or None when the reply is accepted. A weaker defect is data, not failure: `quote_found: bool`, and the report counts `left_out`.
- Shown by: `if isinstance(asked, llm.Failed):` / `raise execution.Fault(asked.reason)` (run.py); `-> str | None:` (findings.py).
- For: failure is visible in the types, and one place decides that a failure stops the run.
- PRINCIPLE for "the signature shows failure" and "only the entry module raises `Fault`". Which cases count as failure and which as data is a PARTICULAR.
- Wrong if: another operation raises `Fault` below `run.py`, or needs a result that is part success and part failure.

**6. Dependencies run one way: `__init__` ← `findings` ← `ask` and `report` ← `run`. Nothing imports `run`, and sibling imports name what they take.**
- Shown by: `from ops.audit.ask import ask_for_findings` (run.py); `from ops.audit import MODEL, TRAIL` (ask.py, report.py); `from ops.audit.findings import AuditOutput, Reply, reason_refused` (ask.py).
- For: no cycles, and a reader can go bottom-up or top-down.
- PRINCIPLE.
- Wrong if: another operation's modules need each other both ways.

**7. A function takes the narrowest thing it needs: a mapping of files, a Protocol for the part of the reply it uses, or a value. It takes the whole execution only when it needs several of its fields.**
- Shown by: `def get_findings(reply: Reply, files: Mapping[str, str])` (called with `this.files`, not `this`); `class Reply(Protocol):` with the docstring `"""What the audit needs of the model's reply: its value, and the turns and cost that made it."""`.
- Against it: `report_data(findings, reply, this)` takes the whole execution for `started` and `head`.
- For: functions can be tested and understood with small inputs, and a core change cannot reach them far. (I am guessing.)
- Probably a PRINCIPLE, but audit breaks it once itself.
- Wrong if: narrowing leads to long argument lists, so that passing `this` is clearer.

**8. Data passed between functions is a typed `Shape` class, not a dict. Collections are tuples. Optional fields say `| None`. Text fields use `Text`.**
- Shown by: `class Finding(Shape):` / `new_property: Text | None = None`; `findings: tuple[Finding, ...]`; `class ReportData(Shape):`.
- For: the form of data is stated once and checked, and cannot drift from use to use.
- PRINCIPLE (the maintainer prefers shapes as Python classes, and audit follows that).
- Wrong if: another operation passes plain dicts or lists somewhere and that is acceptable. Also `ShownFinding` uses `str` where other fields use `Text`: `sentence: str`, `property: Text`. I cannot tell why.

**9. Names say what the thing is or does, so a call reads cold. Step functions are verb phrases. Functions that choose or format are named for the result.**
- Shown by: `ask_the_model`, `render_report`, `update_audit_file`, `ask_for_findings`, `reason_refused`, `get_findings`, `quotation_is_in_file`, `collapse_whitespace`, `kept_of`, `turns_shown`, `grouped_by_file`, `escape_links`, `commit_message`.
- For: a reader does not have to open a function to know its role.
- PRINCIPLE, though "cold-read" is a judgement and cannot be checked mechanically. `get_findings` is vague: it adds a check to each finding. `ask_the_model` is generic in a file whose other name is `ask_for_findings`.
- Wrong if: another operation has a step whose honest name is long or needs a noun that the codebase has no word for.

**10. Constants sit at the top of a module, in capitals. Each is defined once, in the module that owns it. Constants used by two modules go in `__init__.py`. Each path constant says in a comment how it is read.**
- Shown by: `TRAIL = "TRAIL.md"      # a file of the repository, written from its root`; `REPORT = "AUDIT.md"      # a file of the repository, written from its root`; `TEMPLATE = "report.md.j2"      # a file that ships with this operation, written relative to the operation's folder`; `INSTRUCTION = "instruction.md"      # a file that ships…`. Shared: `MODEL = "sonnet"` in `__init__.py`.
- For: a path is never typed twice, and the reader knows which root it is relative to (repository or operation folder).
- PRINCIPLE for "once" and "say the root". "Shared goes to `__init__`" depends on the module count, so it is a PARTICULAR.
- Wrong if: another operation computes a path, or a constant is used in three modules and the single owner is unclear.

**11. Text shown to the model lives in the operation's own `instruction.md`. Code adds only the shape description, the section header and the data. Refusal reasons are written in code.**
- Shown by: `this.own_files[INSTRUCTION].strip()`, `llm.describe(AuditOutput, AuditOutput.example())`, `f"## {TRAIL}\n\n" + this.files.get(TRAIL, "").strip()`. The refusal strings, e.g. `f"file {f.file!r} is not a file of the repository, written from its root"`, are text for the model and are in code.
- For: the prompt is edited and reviewed as prose, not as string-building. (I am inferring this.)
- Probably a PRINCIPLE for the instruction. The refusal strings are an exception, or they are not shown to the model. I cannot tell which.
- Wrong if: another operation needs prompt pieces that depend on data in too many places for one file.

**12. Text printed in the report lives in the template. Every value is decided in `report.py`, so the template only places and loops.**
- Shown by: `"""What the template of AUDIT.md places: every value is already decided here, so the template only places and loops."""`; `turns_shown`, `cost_shown`. Template: `Run {{ when }} on commit `{{ commit }}``.
- Against it: `{{ " (proposed new)" if f.proposed else "" }}` and `{{ clean | join("`, `") }}` decide wording and format in the template. The commit subject is built in code.
- For: logic stays testable in Python, and the template stays readable as the page.
- A PRINCIPLE, partly kept. I would not rely on it.
- Wrong if: another operation's report needs a plural, a conditional wording or a table, and putting that in Python makes the template unreadable.

**13. Work is computed first. The writes come last, in a step of their own, once, with the whole content.**
- Shown by: `update_audit_file(report)` as the last step before the return, and `def update_audit_file(report: str) -> None:` / `files.write(REPORT, report)`.
- For: a failure before the write leaves the repository untouched.
- PARTICULAR (one file, written once).
- Wrong if: another operation writes as it works, or writes several files, and a half-finished state is acceptable.

**14. The operation chooses its model and limits itself, names them as constants, passes them in every call, and the report prints what was used.**
- Shown by: `MODEL = "sonnet"      # which model audits is the audit's own decision, and its report prints it`; `MAX_TURNS = 110      # the turns the model may take to read the repository`; `model=MODEL, may_read_files=True, max_turns=MAX_TURNS`; `model=MODEL` in `report_data`.
- For: a reader of the report knows what produced it, and the cost is bounded.
- PRINCIPLE for model and report. The number 110 and `may_read_files=True` are PARTICULARS.
- Wrong if: another operation takes the model or the limits from elsewhere (a run setting, the caller).

**15. The form of the reply is one `Shape`. The same class parses the reply and describes it to the model, with a built-in example.**
- Shown by: `output=AuditOutput`; `llm.describe(AuditOutput, AuditOutput.example())`; `def example(cls) -> Self:`.
- For: what the model is told and what is accepted cannot differ.
- PRINCIPLE for structured replies. Inferred.
- Wrong if: another operation has a free-text reply, or one where the example cannot be a real value.

**16. The model's reply is not trusted. A check is passed into the call and can refuse the whole output. After acceptance each item is checked against the source and flagged. The report says only what was checked.**
- Shown by: `check=lambda reply: reason_refused(reply, this.files)`; `quote_found=quotation_is_in_file(files, f)`; `"""… A found quotation does not verify a finding, and the report says only that the quotation was found."""`.
- For: a made-up file, label or quotation does not enter the report as fact.
- PARTICULAR in its details (audit's items are quotations). The idea of check-and-say-what-was-checked may be a PRINCIPLE for any operation that uses a model.
- Wrong if: another operation's model output has nothing to check against.

**17. A value that may be missing is spelled out in the report data, not left empty.**
- Shown by: `return "unknown" if reply.turns is None else str(reply.turns)`; `"unknown" if reply.cost_usd is None else f"${round(reply.cost_usd, 4)}"`.
- For: the report never prints "None" or a blank where a figure is expected.
- PARTICULAR (it is about turns and cost).
- Wrong if: another operation wants to omit a missing value, or fail on it.

**18. A value derived from another is a new class extending it, not a changed original.**
- Shown by: `class CheckedFinding(Finding):` / `quote_found: bool`; `CheckedFinding(**f.model_dump(), quote_found=quotation_is_in_file(files, f))`.
- For: the original reply stays as the model gave it, and nothing is changed in place.
- PARTICULAR, I think. It may be an accident of one check.
- Wrong if: another operation builds a chain of derived shapes that becomes hard to follow.

**19. Text from the model that goes into a document is escaped before it is placed.**
- Shown by: `def escape_links(text: str) -> str:` / `return text.replace("](", r"]\(")`, with the comment `# with its links escaped: a quoted link must not become a link in AUDIT.md`.
- For: quoted text cannot turn into live links or markup in the output.
- PARTICULAR (it is about Markdown links). The idea that model text is data may be a PRINCIPLE.
- Wrong if: another operation's output is not Markdown, or has a different risk.

**20. Every constant and every shape field whose meaning the name does not give has a trailing comment. Functions have a docstring when the name is not enough.**
- Shown by: `kept: int      # findings whose quotation was found in the file named`; `turns: str      # a number, or "unknown"`; `proposed: bool      # the property is not a row of TRAIL.md`. `commit_message`, `shown` and `ask_the_model` have no docstring.
- For: the reader does not guess meanings. I cannot tell the rule for when a function gets a docstring.
- PRINCIPLE for fields and constants. The docstring on functions is not consistent.
- Wrong if: another operation has fields so self-evident that comments are noise.

## PART 3. THE SEAM (use only; `core` was not opened)

**Given to the operation:**
- The execution `this`. From use, it has:
  - `this.files`: repository files, a mapping from path (written from the repository root) to text, used with `.get(path)` and as `Mapping[str, str]`.
  - `this.own_files`: the operation's own shipped files, keyed by name relative to its folder, giving text.
  - `this.started`: a datetime.
  - `this.head`: the commit, shown as text.
- `Shape` and `Text` for declaring data (inferred: `Shape` is pydantic-like, from `model_dump()` and `Self`).

**May ask of `core`:**
- `llm.generate(prompt, output=<Shape>, model=, may_read_files=, max_turns=, check=<fn from reply to str or None>)`. It returns a reply with `.value`, `.turns` and `.cost_usd`, or `llm.Failed` with `.reason`. Inferred: the model reads repository files itself, and `check` may be re-asked or may end the call; I cannot tell which.
- `llm.describe(<Shape>, example)` returns text for the prompt.
- `template.render(template_text, <Shape>)` returns a string.
- `files.write(path, text)` writes into the repository from its root.
- `trail.properties(text)` returns the property labels (rows) of the trail file. Inferred: it supports `in`.
- `Commit(type=, subject=, trail=, new=)`, a shape for a commit message.

**Hands back:**
- `execution.Succeeded(message=<Commit>)`, or `raise execution.Fault(reason)`. Inferred: something outside makes the commit and handles the fault.

## PART 4. WHAT ONE EXAMPLE CANNOT TELL

- **Many model calls.** No hint. There is exactly one: `ask_for_findings`, "the one question".
- **Calls that fail one by one.** A weak hint: a failed call is a returned `llm.Failed`, not an exception, so a loop could collect them. Audit only turns the single failure into a `Fault`. There is nothing on partial success, retry or skipping.
- **Work that takes hours.** No hint beyond `MAX_TURNS`. Nothing on progress, resume or timeouts.
- **Several output files.** No hint. One `REPORT` constant and one `files.write`.
- **Files written as work goes.** No hint. Rule 13 is written for one write at the end.
- **A choice of next step that depends on a result.** No hint. `run` is a straight line. The only branch is the failure turned into `Fault`.
- **A dry run.** Slight hint: the one write is isolated in `update_audit_file`, but there is no flag, and `this` is not seen to carry one.
- **Parallel work.** No hint.
- **Operation inputs or settings** (which paths, which scope). No hint; the scope is fixed inside `instruction.md`.
- **Logging or progress output.** None shown.
- **Tests, and how `core` finds and starts `run`.** Not shown. The `type="audit"` in `Commit` suggests the operation's name is used by `core`.
- **Who commits.** The operation only returns the message. How a commit happens is not shown.
- **Large repositories.** `this.files` is a whole map of text and `files.get(TRAIL, "")` goes into the prompt. No pattern for size limits.

## Least sure to be principles
Rule 7 (narrowest arguments; audit itself breaks it in `report_data`), rule 12 (the template only places; it has conditionals), rule 10 (the constants-placement part; "shared goes in `__init__`" may be an accident of module count).
