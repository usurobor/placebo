# The trial held against the model of v1

I read the model (`/tmp/op-model-v1.md`) and the trial's tracked files. I did not open audit or anything else. "legacy" is treated as age. Where I say "equivalent need", I mean the need that a `legacy` import serves.

How the trial is built, so the quotes make sense. `__main__.py` starts `main` (runner.py) or `finish` (finish.py). `main` reads a trial folder, builds a list of jobs (task × arm × repeat), and maps a job function over them with a thread pool. A job asks a "solve" step and, for judged tasks, a "judge" step. Then `main` writes the records, calls the "interpret" step, and runs the report. The report is a separate module, started as a subprocess. Each model-call kind is a folder (`solve/`, `judge/`, `interpret/`) with `step.py` and `instruction.md`.

---

## PART A. RULE BY RULE

**1. Labels. PARTLY.**
- Every module with code opens with a label: `"""Effects: the trial operation: map the solve step …` (runner.py), `"""Pure: the solve step: one fresh copy answers one task as JSON.` (solve/step.py).
- The four `__init__.py` files (ops/trial, interpret, judge, solve) are empty: no label. (I counted their lines only.)
- One label is doubtful: settings.py says "Pure:" and has `raise SystemExit(f"{where}: {explain(e)}")`. Ending the process is an effect.

**2. Pure imports. YES.**
- Pure modules take shapes and step types: `from legacy.shapes import Shape, wire_of` / `from legacy.step import Accepted, Meta, Rejected, Settings, Step` (judge/step.py).
- Only effects modules touch the loop, clock and disk: `from legacy.loop import ROOT, head, now_et, run` (runner.py).
- Model calls are not made by the pure modules. `verify` is handed to a `Step` and the loop calls it.

**3. Entry is `run(this)`, a flat list. NO.**
- There is no `run`. The entry is `def main(argv: list[str] | None = None) -> int:` (runner.py), 90 lines.
- It parses arguments, builds `jobs`, defines a nested `def one(job: tuple[Task, str, int]) -> tuple[Call, list[StepRecord]]:` with `match outcome:` and `if isinstance(task, JudgeTask):`, writes files, and tests `a.dry_run` in eight places.
- `__main__.py`: `sys.exit(finish() if sys.argv[1:] == ["--pending"] else main(sys.argv[1:]))`.

**4. One argument `this`, returns `Succeeded`, no globals. NO.**
- Inputs come from argv: `ap.add_argument("trial")`, `--repeats`, `--model`, `--dry-run`, `--out`, `--no-interpret`.
- Globals and ambient calls: `ROOT`, `now_et()`, `tempfile.mkdtemp()`, `def finish(root: pathlib.Path = ROOT, model: Model | None = None) -> int:`.
- It returns an exit code: `return 3 if (out / "failure.md").exists() else 0`. No commit message comes back.

**5. Failure in three ways. PARTLY.**
- Expected failure is a value in a union: `case Failed(rec, error):` (runner.py); `-> Accepted[JudgeChecked] | Rejected:` (judge/step.py).
- There is no `Fault`. The process exits instead: `sys.exit("trial.yaml: arms must include `none`, the baseline every arm is compared with")` (runner.py); `raise SystemExit(f"{where}: {explain(e)}")` (settings.py, run_folder.py). These are below the entry, and one is in a "Pure" module.
- A defect of one item is data: `call = changed(with_score(base, failed(task)), error=error)`.
- A part-success exists: `return 3 if (out / "failure.md").exists() else 0`.
- A catch-all keeps the run alive: `except Exception as e:                 # a failed interpretation must not lose the run`.

**6. One-way dependencies. PARTLY.**
- No cycle. The order is settings ← results ← interpret/facts ← report ← run_folder ← runner ← finish ← `__main__`.
- But `from ops.trial.runner import interpret, make_report` (finish.py): a sibling imports the module that holds `main`.
- The report is also started as another process: `subprocess.run([sys.executable, "-m", "ops.trial.report", str(out)], capture_output=True, text=True, cwd=ROOT)`.

**7. Narrowest argument. PARTLY.**
- Narrow: `def unfinished(tree: Tree) -> tuple[str, ...]:`; `RunFiles` ("What the run folder and the trial folder hold that the report mentions"); `def read_number(task: NumberTask, reply: str)`.
- Wide: `def decider(c: Computed, facts)` reads only `c.trial.main`. `main_pick` the same. `rule_effect(c, facts)` reads `c.mainrows` and `c.base`. `labels_of(c)` reads arms and panels.

**8. Shapes, tuples, `Text`. PARTLY.**
- Shapes and tuples: `class Average(Shape):`, `tasks: Annotated[tuple[Task, ...], Field(min_length=1)]`, `answers: Answers | None = None`.
- Frozen dataclasses carry the in-memory bundles: `InterpretCtx`, `Computed`, `Panel`, `ArmStat`, `Compared`, `RunFiles`, `SolveCtx`.
- Anonymous tuples as data: `def refs(text: str) -> tuple[tuple[str, str], ...]:`, `def written_rows(text: str) -> tuple[tuple[int, str], ...]:`, `rows: list[tuple[str, float, float, float]]` (report/__init__.py).
- Dicts are marked: `by_id = {p.id: p for p in panels}      # a local lookup table`; `# the parsed file is a dictionary: read once, here, then typed`.
- `Text` is used for `answer: Text` and `text: Text # as a person wrote it`. Other text fields are `str`: `headline: str`, `prompt: str`.

**9. Cold-read names. PARTLY.**
- Good: `unfinished`, `interpretation_tried`, `facts_of`, `labels_of`, `rule_effect`, `with_score`, `integer_outcome`, `read_calls`.
- Poor: `def q(s: str)`, `def one(job…)` (nested), `def fixed(text: str) -> Model:`, `def said(text: bool, answer: str)`, `def shown(c: Call) -> object:`, `short`, `full`, `size`, `chance`, and the locals `L`, `P`.
- Clashes: `def failed(task: Task) -> Score:` (score.py) against `failed: int` (results.py). Two classes named `Comparison` (settings.py: task, arm, against; interpret/shapes.py: a computed fact). `run` from `legacy.loop` is the step runner, not the entry.

**10. Constants. NO.**
- File names are typed again and again: `"calls.jsonl"` (runner.py, run_folder.py, unfinished.py, report/__init__.py), `"trial.yaml"` (runner.py ×3, run_folder.py, unfinished.py, report), `"predictions.yaml"` (runner.py ×3, run_folder.py), `"RESULTS.md"` (run_folder.py, unfinished.py), `"runs"` (runner.py, and the regex `CALLS = re.compile(r"(trials/[^/]+/runs/[^/]+)/calls\.jsonl")`).
- Magic values: `"right-answers"` (results.py, facts.py, report), `"none"` (the baseline), `"haiku"` (twice in runner.py), `Settings(model="sonnet")`, `max_workers=1 if a.dry_run else 4`, `n: int = 10000`.
- The only owned constants: `DRY_MARK = "DRY-RUN.txt"      # a dry run leaves this file in its folder; …` and `DRY = [3, 5, 2, 6, 4, 1, 7, 0]          # the fixed list …`. No comment says which root a path is read from.
- `PLACEHOLDER` sits in the middle of facts.py.

**11. Model text in `instruction.md`. PARTLY (mostly yes).**
- Three `instruction.md` files exist. Code adds headers and data: `f"## {name}\n\n{text}"` (runner.py), `jtext = f"Task given to someone:\n{task.prompt}\n\nTheir reply:\n{call.answer}\n\nQuestion: {task.judge}"`.
- Refusal reasons are in code and are written to the model: `Rejected(f"{{{twice}}} is used twice in the answer. State each figure once")`. "Replies rejected twice" (runner.py docstring) shows they are sent back.
- The solver's prompt is trial data joined by code: `text = "\n\n".join(x for x in (lead, task.prompt, t.suffix or "") if x)`.

**12. Report text in a template. NO.**
- No template. `def render(c: Computed, interpretation: Prose | None, files: RunFiles) -> str:` is about 140 lines of f-strings building `L`.
- It decides wording and values inline: `{'copy' if repeats == 1 else 'copies'}`; `vs = f"{k.d:+.1f} ({k.lo:+.1f} to {k.hi:+.1f})" + ("" if k.clear else ", no clear difference")`. Other wording is decided in `ending`, `word` (results.py) and `title`, `short`, `full` (facts.py).

**13. Compute first, write last, once. PARTLY.**
- Records are written after all the work: `done = list(pool.map(one, jobs))`, then `(out / "calls.jsonl").write_text(…)`, then steps.jsonl, then `trial.yaml`.
- Later stages write their own files: `interpret` (interpret.jsonl, interpretation.json), `write_report` (charts, then `(run / "RESULTS.md").write_text(text)` last).
- The order is meaningful: `unfinished.py` treats "calls.jsonl and trial.yaml and no RESULTS.md" as unfinished.
- Not followed: writes sit inside computing functions (`interpret`), and `out.mkdir(parents=True)` runs before the work.

**14. Operation chooses model and limits, names constants, prints. PARTLY.**
- Literals, not constants: `settings=Settings(model="sonnet")`; `a.model or solver.model or "haiku"`; `(5 if solver.tools else 1)`.
- The model is also trial data or a flag, not the operation's choice.
- The report prints what ran, taken from the records: `models=tuple(sorted({m for x in rec.attempts for m in x.models}))`.
- The interpreter's model is not printed. The cost line leaves out the interpretation: `cost = sum((r.cost_usd or 0) + ((r.judge.cost_usd or 0) if r.judge else 0) for r in recs)`.

**15. One Shape parses and describes, with example. PARTLY.**
- Yes for interpret and judge: `wire=wire_of(InterpretOutput, InterpretOutput.example(), InterpretOutput.model_json_schema)`; `JudgeOutput.example()`.
- Solve has a union of two shapes and prose picks the field: `SolveReply = SolveNumber | SolveText`; `Fill the fields that match the task:` (solve/instruction.md).
- Some arms have no shape and no example: `TEXT: Wire[SolveReply | str] = dataclasses.replace(wire_of(SolveReply | str, None), raw=True)`; `example: int | None = None          # the number in the example reply; none shows no example`.

**16. Reply not trusted; check; say what was checked. YES for the reply, PARTLY for the report.**
- The check is passed into the step and refuses the whole reply with a reason: `Step("interpret", …, verify=verify, …)`; `return Rejected(f"`effect` is `{out.effect}`, but the rule-based result is `{ctx.rule}`: …`.
- The check returns the checked value, which the next function uses: `return Accepted(InterpretChecked(facts_used=tuple(dict.fromkeys(used))))`; `def render(out, checked, meta)`.
- The model writes no figure: placeholders like `{d1:full}` are filled by code (`fill`, facts.py).
- Gap: the judge's verdict is taken as truth (`return Accepted(JudgeChecked(right=True))`) and the report says `**The {len(rw)} tasks** are listed in `trial.yaml`; each has one checkable answer.`, which is false for judged tasks.

**17. Missing values spelled out. NO.**
- `return sum(xs) / len(xs) if xs else NAN`, then `{p.stat(a).mean:.1f}` prints `nan` for an empty arm.
- Missing cost counts as 0: `(r.cost_usd or 0)`; `print(f"interpretation written (${rec.meta.cost if rec.meta else 0})", flush=True)`.
- Good in one place: `{c.failed} calls failed and {c.nonum} replies gave no number in range`. `clean(x)` turns nan into None for stored data.

**18. Derived value is a new class extending the original. NO (the reason holds).**
- Derived values are copies: `call = changed(call, right=jrow.right, judge=JudgeInfo(verdict=jrow.verdict, cost_usd=jrow.cost_usd))`. The original is not changed.
- Related shapes repeat fields instead of extending: `Comparison` repeats `id, arm, question, version, short, asked, mean` of `Average` (interpret/shapes.py).

**19. Escape model text. NO.**
- Model text goes raw into Markdown: `f"**Answer:** {interpretation.answer}"`, `[f"- {x}" for x in interpretation.means]`. `verify` forbids digits and direction words, not Markdown links.
- Escaping exists elsewhere: `e = html.escape` in `chart`; `return x.replace("|", "\\|").replace("\n", " ")` for prediction cells.

**20. Comments on fields, docstrings. PARTLY.**
- Commented: `version: str                       # the arm's label`, `clear: bool                        # the rule: the range around d excludes 0`.
- Not commented: `Comparison.copies`, `Counts.calls`, `Call.attempts`, `Trial.suffix`, `Trial.repeats`; constants `DIRECTION`, `NEVER`, `CALLS`, `INK, MUTED, …`.
- Docstrings are many and say when None is returned: `"""… None when the trial names none."""` (`decider`). Missing on `q`, `chance`, `mean`, `boot`, `read_if`, `render` (judge).

---

## PART B. THE DISAGREEMENTS

### B1. Rule 3: no `run`, a long `main` with branches and nesting
- **CHANGE THE TRIAL** (high). Give it `run` as a flat list:
  ```
  trial = read_the_trial(...)
  jobs = jobs_of(trial)
  records = answer_all(jobs)
  write_records(records)
  interpretation = interpret_the_run(...)
  write_report(...)
  return Succeeded(...)
  ```
  The nested `one` becomes two named functions: `answer_task` and `judge_answer`. The `a.dry_run` tests move to one place (see C7).
  Could go wrong: the stage order must stay (records before interpretation before report), because `unfinished.py` reads the files as state.
- **CHANGE THE MODEL** (high). Rule 3 says "no logic of its own". The trial needs a loop over jobs and an optional stage. New wording: "`run` is a list of named steps; any loop, branch or retry is inside a named step". The audit satisfies it unchanged, since its `run` is a straight list.

### B2. Rule 4: inputs and result
- **CHANGE THE MODEL** (medium). The trial needs inputs that are not in the repository listing: which trial, repeats, a model override, dry run, an output folder, whether to interpret. The rule's own "wrong if" fires.
  New wording: "everything an operation needs beyond `this` is declared as one `Shape` of inputs, read once at the edge, with an error that names the file and the field; the operation reads no argv, environment or global." The audit would have to show an inputs shape or say it has none (its scope is inside `instruction.md`). Whether `this` carries inputs I cannot tell: OPEN (Q1).
- **CHANGE THE TRIAL** (medium). Return `Succeeded` with a commit message and use `this.started` for the run name (now `now_et().strftime("%Y-%m-%d-%H%M")`). Risk: minute resolution makes two runs in one minute collide at `out.mkdir(parents=True)`.

### B3. Rule 5: exits below the entry, part success, optional stage
- **CHANGE THE TRIAL** (high). `SystemExit` and `sys.exit` become a returned error or a `Fault` raised only in `run`. `read_trial` and `read_predictions` in settings.py return `Trial | ReadFailed`, so "Pure" stays true. The "arms must include `none`" test belongs in `Trial` as a validator.
- **CHANGE THE MODEL** (medium). Add the two kinds of failure the audit could not show: (a) a failure of one item among many is data on the record and is counted and said in the report; (b) a failure of an optional stage (interpret) leaves a reason beside the output and a line in the report. Wording that audit satisfies: "a defect of an item is data, counted in the report (`left_out`)". Whether a run with failures is `Succeeded` or a third result: OPEN (Q2). Today it is exit code 3.

### B4. Rule 6: `finish` imports `runner`
- **CHANGE THE TRIAL** (high, small). Move `interpret`, `make_report`, `note_failure`, `read_if` into a module that both `runner` and `finish` import. Also call `write_report` in-process inside a try at the edge in place of the subprocess (medium): the same failure is captured, and there is one way to fail less. Could go wrong: the subprocess may be wanted so a hand-run `python -m ops.trial.report <folder>` and the run use the same entry; the in-process call keeps that, since `report/__main__.py` stays.

### B5. Rule 7: narrowest argument
- **CHANGE THE MODEL** (low). The trial passes `Computed` as a named bundle on purpose, and audit passes `this` to `report_data` for two fields. Neither is narrow. Proposed: "a function takes what it reads; it takes a whole aggregate only when it reads most of it or hands it on, and says so in its docstring". OPEN (Q3: where is the line).
- **CHANGE THE TRIAL** (medium-low): `decider`, `main_pick` take `c.trial.main`; `labels_of` takes arms and panels.

### B6. Rule 8: shapes, dataclasses, `Text`, tuples
- **CHANGE THE TRIAL** (medium) for the repeated fields: `Comparison(Average)` plus `against, baseline, baseline_short, other, d, clear, copies`. That also meets rule 18. Risk: `match f: case Average():` then matches comparisons too; put `case Comparison()` first or give both a base `Fact` and test the exact class (this concerns `clause`, `short`, `measured`, `facts_of`, `verify`).
- **CHANGE THE TRIAL** (medium): turn anonymous tuples that carry meaning into small shapes: `refs` → `Ref(id, form)`, `written_rows` → `WrittenRow(n, text)`, `measured` → a named result.
- **CHANGE THE MODEL** (low): dataclass or `Shape` for in-memory bundles is OPEN (Q4). Dicts: "only at the edge (a parsed file) or as a local lookup table, marked by a comment" is what the trial does, and the audit shows no dict: PRINCIPLE.
- `Text` versus `str`: neither operation shows why. Q5.

### B7. Rule 9: names
- **CHANGE THE TRIAL** (high for the poor ones, medium for the rest). Suggested: `q` → `in_quotes`; `one` → `answer_task`; `fixed` → `model_that_replies_with`; `said` → `canned_reply_text`; `shown` → `call_summary_line`; `failed` (score.py) → `score_of_failed_call`; `short`/`full` → `fact_in_short_form`/`fact_in_full_form`; `L` → `lines`, `P` → `panel_by_id`; settings `Comparison` → `MainComparison`. A name with a cold-read problem here is cheap to fix and low risk.
- The rule stands. Add to the rule: "no one-letter names for functions". The audit's `get_findings` and `ask_the_model` are equally vague (document's own note): **CHANGE THE AUDIT** (low) if the maintainer agrees.

### B8. Rule 10: constants
- **CHANGE THE TRIAL** (high). Put in `ops/trial/__init__.py` (it is empty now) the names every module shares, each with a comment saying its root:
  ```
  CALLS = "calls.jsonl"            # in a run folder
  RUN_SETTINGS = "trial.yaml"      # in a run folder (the trial as run) and in the trial folder (as written)
  RESULTS = "RESULTS.md"           # in a run folder; written last, its absence marks unfinished work
  RUNS = "runs"                    # inside a trial folder
  BASELINE = "none"; RIGHT_ANSWERS = "right-answers"; WORKERS = 4
  ```
  Also `INTERPRET_MODEL`, `DEFAULT_SOLVER_MODEL`, `DEFAULT_JUDGE_MODEL`. Move `PLACEHOLDER` to the top of facts.py.
- **CHANGE THE MODEL** (high). The trial supplies what audit could not: "shared goes to `__init__`" is right when 3+ modules share a name, and the trial has six. And there are more than two roots: the repository, the operation's folder, the trial folder (input), the run folder (output). New wording: "each path constant says which of these roots it is read from."

### B9. Rule 11: where model text lives
- **CHANGE THE MODEL** (medium). Make it three sources: the operation's `instruction.md`; the operation's inputs when they are the thing under study (the arm text and task prompts); code only for headers, shape description and data. Answer to the document's doubt: refusal reasons are text for the model, written in code beside the check that produces them.
- No change to the trial. The judge's `jtext` header labels are in code as the audit's `f"## {TRAIL}\n\n"` is. Note `interpret/instruction.md` repeats what `verify` enforces; if `DIRECTION` and `TURN` change, the instruction must. Keep, but see B19-l.

### B10. Rule 12: report text and logic
- **CHANGE THE MODEL** (medium). The strong form ("the template only places and loops") is false of the audit (it has `{{ " (proposed new)" if f.proposed else "" }}`) and cannot hold for the trial, whose report has two layouts, plural wording and tables with computed columns. New wording: "every number and every decided phrase is a field of a report shape built outside the layout; the layout (a template or one renderer module) holds fixed words, placing, loops and presence-conditionals." The audit would have to move `" (proposed new)"` and the `join` into `report.py` to satisfy it, or the rule keeps "presence-conditionals" only for these.
- **CHANGE THE TRIAL** (medium). Split `render` into section functions that each return lines (`what_was_done`, `results`, `limits`, `details`). Compute table cells (`vs`, grouped outcome counts, cost) before `render`, in `results.py`. Do **not** convert it to a template: the page is mostly computed and has two layouts. Could go wrong: a split must keep the output byte-identical; compare a rendered report before and after.

### B11. Rule 13: when writes happen
- **CHANGE THE MODEL** (high). Replace with: "each stage computes its whole content and then writes it in one named step; a stage that can stop halfway writes a marker file last, and a repeat of the operation does only what the markers show is missing." The trial supports it: `calls.jsonl` → `trial.yaml` → `interpretation.json` → `RESULTS.md`. The audit satisfies it as a one-stage operation (one write, last).
- **CHANGE THE TRIAL** (medium). `interpret` should return the files and let one function write them (as `interpret/step.py` already does: `return Files(files=(FileText(path="interpretation.json", …),), message="")`). Calls should be saved as they finish (C3).

### B12. Rule 14: model and limits
- **CHANGE THE MODEL** (medium). "The model and limits come from one place, which is the operation (a constant) or a declared input (the trial's `solver.model`); each call receives them; the report prints the model that answered." The trial's model is the variable under test, so "the operation chooses" does not fit.
- **CHANGE THE AUDIT** (medium-low). The trial prints the models taken from the answers (`models=…`), not the models it asked for. That is better: the report says what ran. For the audit that needs the reply to expose its model; the document's `Reply` shows only turns and cost. Q6.
- **CHANGE THE TRIAL** (high, small): name the literals; print the interpreter's model; include the interpretation's cost in `cost` and say so, or say what the line leaves out.

### B13. Rule 15: reply shape
- **CHANGE THE MODEL** (high). "A structured reply is one Shape that parses and describes itself. A free-text reply is allowed where the text is what is measured; then one named function reads it (`read_number`) and the run records that it was raw." The trial's text arms are the reason. The audit satisfies the first sentence.
- **CHANGE THE TRIAL** (low): `SolveReply = SolveNumber | SolveText` with the instruction "Fill the fields that match the task" lets prose choose the shape, although `step_for` already knows the task kind from `SolveCtx`. Choose the wire from task kind and form. Could go wrong: the shared shape may be deliberate, so the arms see the same prompt text; Q7.

### B14. Rule 16: check
- **CHANGE THE MODEL** (medium). Add: "the check returns either a reason or the checked value, and the next step uses that value without recomputing." The trial does this (`Accepted(InterpretChecked(...))`). Add a second form that is new: "the model writes a template, code fills in values", so the model cannot state a figure.
- **CHANGE THE AUDIT** (low). As described, `reason_refused` returns `str | None` and `get_findings` then recomputes `quotation_is_in_file`. If that is the same pass twice, return the matches from the check.
- **CHANGE THE TRIAL** (medium). Say in the report that judged tasks were scored by a model; fix `each has one checkable answer`.

### B15. Rule 17: missing values
- **CHANGE THE TRIAL** (high). `mean([]) = NAN` should not reach print. Show "no answers" where an arm has none. Cost: if any `cost_usd` is None, print "at least $X; N calls unknown". Interpretation cost to the same line.
- **CHANGE THE MODEL** (medium). New wording: "a value that may be missing is spelled out or counted in the report; it is never printed as blank, nan, or 0." This covers audit's "unknown" and the trial's `{c.failed} calls failed`.

### B16. Item failures are counted wrongly (no rule; a defect found while checking rules 5 and 17)
- **CHANGE THE TRIAL** (medium-high). The report says `{c.failed} calls failed and {c.nonum} replies gave no number in range; they are left out of the means.` For right-or-wrong tasks a failed call is stored as `right=False` (`failed(task)` returns `RightScore(right=False)`) and the mean uses `lambda r: 100.0 * bool(r.right)`, so it is counted as a wrong answer, not left out. Same for integer tasks: `IntegerScore(outcome="error", right=False)`. A failed judge is also `right=False, judge=JudgeInfo(error=jerror)`, and the report counts no judge failures. Fix: either leave failed calls out (`value=None`) or change the sentence and count judge failures. Which is right depends on the experiment's meaning: Q8.

### B17. Rule 18: derived values
- **CHANGE THE MODEL** (medium). "A derived value is a new value; the original is not changed. Add a field by extending the class (`CheckedFinding(Finding)`); replace fields by `changed(...)`." Both operations then pass (the audit via the first, the trial via the second).
- **CHANGE THE TRIAL** (low-medium). `Call` is a bag of optionals (`value`, `right`, `outcome`, `answer`) whose presence "depends on the task's kind". A union per kind would be clearer. Risk: old `calls.jsonl` files must still read (see `dropped: tuple[()] = ()      # a run is always whole; kept empty only so …`).

### B18. Rule 19: escape model text
- **CHANGE THE TRIAL** (medium-high). Escape `](` (as the audit does) in `answer`, `means`, `doubts` when they enter RESULTS.md, or make `verify` reject links. The model could write `[x](http://…)` today.
- **CHANGE THE MODEL** (medium). "Text that comes from the model is escaped for the format it enters; this includes SVG (`html.escape`) and table cells (`|`)." The trial escapes those two but not Markdown links; the audit escapes links only.

### B19. Rule 20 and the things with no rule
- **CHANGE THE MODEL** (medium): the missing rule about docstrings. "A function has a docstring when it can return None or a choice, or when its result has a unit or a condition; the docstring says which." The trial does this; audit's `commit_message`, `shown` would add one line each (**change the audit**, low).
- **CHANGE THE TRIAL** (low): comments on `Comparison.copies`, `Counts.*`, `Call.attempts`, `Trial.repeats`, `Trial.suffix`, and on `DIRECTION`, `NEVER`, `CALLS`, `INK…`.
- Things the trial does that the document has no rule for:
  - a. **Step folders**: `solve/`, `judge/`, `interpret/`, each `step.py` + `instruction.md`, with `STEP` or `step_for`. **CHANGE THE MODEL**: new rule (D-20).
  - b. **State in the folder, repeatable** (`unfinished.py`, `finish.py`): see B11. Model.
  - c. **Exhaustive match**: `case _: assert_never(outcome)` ×12. Model: new rule (D-25).
  - d. **Same records give the same report**: `random.Random(seed)` in `boot`, seeded by run name and panel. Model: new rule (D-32).
  - e. **The settings as run are stored** (`(out / "trial.yaml").write_text(yaml.safe_dump(t.model_dump(…)))`, with the CLI override applied). No change to the audit: its report already prints its model and limits. Model: new rule (D-32).
  - f. **Optional stage that degrades**: interpretation failure writes `interpretation-failed.txt` and the report says so. Model: with B3.
  - g. **A file as hand-off to another operation**: `failure.md` is "given to ops.eng.test" and exit code 3. Model has nothing; Q9.
  - h. **Three layers**: `results.py` (numbers) → `interpret/facts.py` (words for facts) → `report/__init__.py` (layout). Matches the audit's `report.py` + template; supports a rule "decide first, lay out last" (B10).
  - i. **Report reads outside the run folder**: `written.read_text()` for `PREDICTIONS.md`, `trial_dir / n` for `PLAN.md`. A report regenerated later may differ from the one first made. **CHANGE THE TRIAL** (low-medium): copy them into the run folder, as `predictions.yaml` already is.
  - j. **Compatibility field** `dropped: tuple[()] = ()`. Not a model matter; Q10.
  - k. **A crash risk in a job**: `lead = lead.format(**{v.name: v.value for v in task.vars})` raises KeyError on an arm text with other braces; inside `pool.map` that ends the run and loses the records. **CHANGE THE TRIAL** (low-medium): catch per job and record it as a failed call.
  - l. **Repeated lists**: `DIRECTION` and `TURN` share a word list; `clause` and `full` share wording; `lines` and `mlines` in results.py; `size` computed inline in `clause` and again in `size()`. **CHANGE THE TRIAL** (medium): one source each. The model gets a DRY rule (D-33).

---

## PART C. WHAT THE FIRST EXAMPLE COULD NOT TELL

**Many model calls.**
- Today: `jobs = [(task, arm, rep) for task in t.tasks for arm in t.arm_ids() for rep in range(1, repeats + 1)]` and `done = list(pool.map(one, jobs))`. Each call kind is a `Step(name, package, settings, wire, checked, verify, render)`.
- Keep: yes, the step per call kind is a good pattern.
- Rule: each kind of model call is a folder or module of its own: one reply shape, settings, a check, a rendering of the checked value, an `instruction.md`.

**Calls that fail one by one.**
- Today: `case Failed(_, error): call = changed(with_score(base, failed(task)), error=error)`; "A step whose replies were rejected twice only fails."
- Keep: the value-in-union and the re-ask with a reason. Not keep: failed counts as a wrong answer (B16).
- Rule: a failed call is a record with its error; it is counted in the report; the report says how it entered the figures; every kind of call fails the same way.

**Long work.**
- Today: `print(f"{task.id:>10} {arm:>16} #{rep}  {shown(call)}{'  (error)' if call.error else ''}", flush=True)` from worker threads; no timeouts; all records written after the last call.
- Keep: the stage resume (`--pending`). Not keep: one write at the end. Every call that costs money should leave its record at once, so a stop at 90% loses only the running calls.
- Rule: a record is saved when its call ends (appended by the main thread as results arrive, e.g. `as_completed`); progress prints "k of N" from one function. Resuming skipped jobs: Q11.

**Several output files.**
- Today: calls.jsonl, steps.jsonl, trial.yaml, predictions.yaml, interpret.jsonl, interpretation.json, interpretation-failed.txt, failure.md, DRY-RUN.txt, one SVG per question, RESULTS.md; in `trials/<name>/runs/<stamp>`.
- Keep: one run, one folder named for the time; state by marker.
- Rule: file names are constants in one place; a pure function returns the files (a shape of path and text); one function writes them; the marker is written last.

**Files written as the work goes.**
- Today: not done (see above), except the stages.
- Rule: "a stage writes its content once, whole; a stage of many items appends each item's record as it ends."

**A choice that depends on a result.**
- Today: `if isinstance(task, JudgeTask):` then a second step; `if not tried: interpret(...)` (finish.py); `match outcome:`.
- Keep: yes, the dependency is clear. The place is wrong: inside a nested closure in `main`.
- Rule: a branch on a result is in a named step, with a closed match that ends in `assert_never`.

**A dry run.**
- Today: `dry = fixed(dry_solve(task, next(solve_n), form)) if a.dry_run else None`; `DRY = [3, 5, 2, 6, 4, 1, 7, 0]`; canned replies are built from the reply shapes (`SolveText(answer=answer).model_dump_json()`); a mark file and a title prefix say so; `--repeats` only with `--dry-run`; one worker, fixed order, a temp folder.
- Keep: canned replies built from the same shapes (a shape change breaks the dry run, which is wanted); the marks; the guard on `--repeats`.
- Not keep: `a.dry_run` tested in eight places.
- Rule: a dry run replaces only the model function, chosen once; everything else runs as in a real run; its output says it is a dry run.

**Parallel work.**
- Today: `with cf.ThreadPoolExecutor(max_workers=1 if a.dry_run else 4) as pool:`; the job returns `(Call, list[StepRecord])` and shares nothing but a print; jobs shuffled with `random.Random("dry run" if a.dry_run else stamp).shuffle(jobs)`.
- Keep: jobs return values and write nothing; order does not matter; results are put in order.
- Rule: parallel jobs are independent, return their record, and do not write; the worker count is a named constant.

**Inputs and settings.**
- Today: `trials/<name>/trial.yaml` read by `read_trial(text, where)` into `Trial`; flags; "arms must include `none`" in `main`; the trial as run is saved in the run folder.
- Keep: read once at the edge, typed after, error names file and field; the settings as run are saved.
- Not keep: a rule in `main` that belongs in the shape.
- Rule: inputs are one shape; cross-field rules are validators in it; the settings as run (with overrides) are written beside the output.

**Progress output.**
- Today: `print(...)` in `main`, `interpret`, `finish`, `make_report`, `write_report`; `::warning::`, `::error::` prefixes.
- Keep: one line per unit of work, flushed; the annotation prefixes for what needs attention.
- Rule: lines are made by a function of the record and printed in one place; errors and warnings are marked.

---

## PART D. THE MODEL, SECOND VERSION

**How an operation is written here, as far as audit and trial show**

1. Every module with code opens its docstring with "Effects:" or "Pure:", and the label is true; a module that ends the process is Effects. — PRINCIPLE. (v1 rule 1; the trial's `settings.py` shows "Pure" can be false when it exits; empty `__init__.py` files are exempt.)
2. A Pure module imports shapes, types and plain helpers only; effects modules import the loop, files, clock and templates. — PRINCIPLE. (rule 2; both hold.)
3. The entry is `run(this) -> Succeeded`, a list of named steps with each result passed on; loops, branches and retries are inside named steps. — PRINCIPLE for the list; the straight line is no longer required. (rule 3; the trial needs a loop and an optional stage.)
4. Everything an operation needs beyond `this` is one declared inputs shape, read once at the edge; no argv, environment or global is read in the steps. — OPEN. (rule 4; how `this` carries inputs is unknown, Q1.)
5. Failure of the run is a `Fault` raised only in `run`; below it, expected failures are values in a union or a reason string. — PRINCIPLE. (rule 5 first part; the trial's `SystemExit` calls break it.)
6. A defect of one item is data, recorded and counted in the report; a failed optional stage leaves a reason beside the output and a line in the report. — PRINCIPLE. (new from rule 5 and the trial's interpret stage.)
7. A run with failed items still returns `Succeeded`, or a third result. — OPEN. (Q2.)
8. Dependencies run one way, with no cycle, and nothing imports the entry module. — PRINCIPLE. (rule 6; the trial's `finish` imports `runner`.)
9. A function takes what it reads; a whole aggregate only when it reads most of it or passes it on, and then says so. — OPEN. (rule 7; both break the narrow form once; Q3.)
10. Data passed between functions is a `Shape`; collections are tuples; options say `| None`; a pair that carries meaning is a small shape. — PRINCIPLE. (rule 8; the trial's anonymous tuples break it.)
11. A dict is allowed only for a parsed file at the edge or a local lookup table, marked by a comment. — PRINCIPLE. (new; the trial marks each one.)
12. In-memory bundles are `Shape` or frozen dataclass, and the choice is made one way. — OPEN. (Q4.)
13. Names let a call read cold: step functions are verb phrases, others are named for their result; no function has a one-letter name; no two classes in an operation share a name. — PRINCIPLE. (rule 9, tightened by the trial's `q`, `one`, two `Comparison`.)
14. A constant is defined once, in capitals, at the top of the module that owns it; names used by three or more modules, and every file name of the operation, go in `__init__.py`; a path constant says which root it is read from (repository, operation folder, input folder, run folder). — PRINCIPLE. (rule 10; the trial shows the shared case and the extra roots.)
15. A literal that stands for a choice (a model, a limit, a worker count, a default, a baseline name) is a named constant. — PRINCIPLE. (rules 10 and 14; the trial has many literals.)
16. Text shown to the model lives in `instruction.md`, or comes from the operation's inputs when the inputs are what is studied; code adds only the shape description, headers and data; refusal reasons are written in code, to the model. — PRINCIPLE. (rule 11 widened.)
17. In a report, every number and every decided phrase is a field built before the layout; the layout (a template or one renderer module) holds fixed words, placing, loops and presence-conditionals. — OPEN. (rule 12; the audit and the trial each break the strong form; whether the trial's report should be a template is not settled, Q12.)
18. Each stage computes its whole content, then writes it in one named step; a stage that can stop halfway writes a marker last, and a repeat does only what the markers show is missing. — PRINCIPLE. (rule 13; one-write became per-stage.)
19. A record of an item that costs money is saved when its call ends. — OPEN. (new from C; only the trial has the need, and it does not do it; Q11.)
20. Each kind of model call has its own module or folder: one reply shape, settings, a check, a rendering of the checked value, an `instruction.md`. — PRINCIPLE. (new; trial has it, audit's `ask.py` is the one-call case.)
21. The model and the limits come from one place, a constant or a declared input, are given to every call, and the report prints the model that answered and the full cost. — PRINCIPLE for "one place, given to every call"; OPEN for "the model that answered" (Q6). (rule 14.)
22. A structured reply is one `Shape` that parses and describes itself, with an example; a free-text reply is allowed where the text is what is measured, read by one named function. — PRINCIPLE. (rule 15 plus the trial's raw wire.)
23. A reply is not trusted: a check, given to the call, refuses a whole reply with a reason; it returns the checked value for the next step; the report says what was checked and what was not (a model's own judgement is named as such). — PRINCIPLE. (rule 16 plus the trial's `Accepted[Checked]`.)
24. Where the model writes prose about figures, the model writes a template and code fills the figures. — PRINCIPLE (trial only; audit's items are quotations, so it has no use for it).
25. A match over a closed set of kinds ends with `assert_never`. — PRINCIPLE. (new; trial ×12; audit has no such match.)
26. Derived values are new values: extend the class to add fields, `changed(...)` to replace them; the original is never changed. — PRINCIPLE. (rule 18 widened.)
27. A missing or failed value is spelled out or counted in the report; it is never printed as blank, `nan` or 0. — PRINCIPLE. (rule 17 widened; the trial breaks it.)
28. Text from the model is escaped for the format it enters (Markdown links, SVG, table cells). — PRINCIPLE. (rule 19 widened; the trial skips links.)
29. Fields and constants whose meaning the name does not give have a trailing comment; a function has a docstring when it can return None or a choice, or has a unit or a condition. — PRINCIPLE. (rule 20, now with a test for functions.)
30. A dry run replaces only the model function, chosen once; canned replies are built from the reply shapes; the output says it is a dry run. — PRINCIPLE (trial only; audit has no reason against).
31. Parallel jobs are independent: each returns its record and writes nothing; the worker count is a named constant. — PRINCIPLE (trial only).
32. The settings an operation ran with (including overrides) are stored beside its output, and the same records give the same report (all randomness seeded from the run). — PRINCIPLE (trial only; audit's report prints its model and limits).
33. The same fact, list or phrase is written once (DRY). — PRINCIPLE. (new; the trial repeats word lists and field lists.)
34. A model-visible rule is stated once in `instruction.md` and once in the check; they are changed together. — OPEN. (Q13: could the check's word lists be read into the instruction?)

---

## PART E. THREE LISTS

**1. What should change in the trial (most important first)**
1. Fix the false sentence and the counts of failed calls and judge failures (B16).
2. Escape or refuse Markdown links in the interpreter's text (B18).
3. Make `run(this)` a flat list; split `main` and the nested `one`; one place for `dry_run` (B1, C7).
4. Save each record when its call ends (C3, B11).
5. Names: constants module for file names and literals; comment each root (B8).
6. `SystemExit`/`sys.exit` out of `settings.py`, `run_folder.py`, `runner.py`; arm `none` check into `Trial` (B3).
7. Never print `nan` or `0` for a missing figure; cost says "at least" (B15, B12).
8. Rename `q`, `one`, `fixed`, `said`, `shown`, `failed`, `short`/`full`, `L`, `P`, settings `Comparison` (B7).
9. Split `render`; compute table cells in `results.py` (B10).
10. Move `interpret`, `make_report` below `runner`; call the report in-process (B4).
11. `Comparison(Average)`; small shapes for tuples (B6).
12. Say in the report that judged tasks are model-judged (B14).
13. Copy PLAN.md and PREDICTIONS.md into the run folder (B19-i).
14. Catch a failing `lead.format` per job (B19-k).
15. Print the interpreter's model; name the model literals (B12).
16. Remove the repeated word lists and wording (B19-l).
17. Add comments for the fields listed (B19).

**2. What should change in the audit (from the document alone)**
1. Print the model that answered, if `core` gives it (B12). Low.
2. If `reason_refused` and `get_findings` repeat one check, return the checked matches (B14). Low.
3. Give `commit_message`, `shown` a docstring or a clearer name; rename `get_findings`, `ask_the_model` (B7, B19). Low.
4. Move `" (proposed new)"` and the `join` out of the template, or accept the new rule 17 (B10). Low.

**3. Questions for the maintainer**
- Q1. Does `this` carry operation inputs (a trial folder, flags), or are they passed another way?
- Q2. Is a run in which some calls failed `Succeeded` with the failures recorded, or a different result?
- Q3. May a function take a whole aggregate for two fields, as `report_data` takes `this`?
- Q4. For in-memory bundles (`Computed`, `Panel`, `InterpretCtx`), `Shape` or frozen dataclass?
- Q5. What is `Text` for, and which fields must use it?
- Q6. Can `core`'s reply give the model that answered, so a report prints it?
- Q7. Is the solve reply's shared union (`SolveNumber | SolveText`) deliberate, so every task sees one reply format?
- Q8. In a right-or-wrong panel, should a failed call count as wrong or be left out?
- Q9. Is a file (`failure.md`) plus exit code the way one operation hands work to another?
- Q10. Must old run folders stay readable (the `dropped` field, optional `Call` fields)?
- Q11. Should a stopped run resume its finished calls, or only save them?
- Q12. Is the trial's report to be a template, or one renderer module?
- Q13. Should the check's word lists be written into `instruction.md` from the same constants?

---

## The three decisions I am least sure of
1. **B10, rule 12: keep the trial's report as a renderer module and not convert it to a template.** The page is mostly computed and has two layouts, but a template would put the layouts in one reviewable place. Confidence low.
2. **B12, change the audit to print the model that answered.** It depends on what `core`'s reply holds, which I cannot see. Confidence low.
3. **B2/B3, how `run(this)` receives inputs and reports a run with failed items (D-4, D-7).** I made them OPEN because both depend on `core`. The trial needs them; I cannot say the shape. Confidence low.

## Files opened
- `/tmp/op-model-v1.md`
- In `/tmp/p2/ops/trial/` (read): `__main__.py`, `dry.py`, `finish.py`, `interpret/facts.py`, `interpret/shapes.py`, `interpret/step.py`, `interpret/instruction.md`, `judge/instruction.md`, `judge/step.py`, `report/__init__.py`, `report/__main__.py`, `results.py`, `run_folder.py`, `runner.py`, `score.py`, `settings.py`, `solve/instruction.md`, `solve/step.py`, `unfinished.py`.
- Line count only (no content): the four empty `__init__.py` files (ops/trial, interpret, judge, solve), through `wc -l`; `wc` also touched three `__pycache__` folders and printed "Is a directory". I also ran `git ls-files` on the trial folder. No `report.md.j2` exists in the trial.
- I ran no code and changed nothing except this document, written to `/tmp/op-model-turn2.md`.
