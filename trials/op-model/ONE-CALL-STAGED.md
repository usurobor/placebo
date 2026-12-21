# Operation model from audit, applied to trial

## STAGE 1. How an operation is written here, as far as audit shows

1. **An operation is a package whose `run.py` holds `run(this: execution.Execution) -> execution.Succeeded`, written as a short list of named steps piping results forward.**
   Lines: run.py 8-13 `reply = ask_the_model(this)` / `findings = get_findings(reply.value, this.files)` / `report = render_report(findings, reply, this)` / `update_audit_file(report)` / `return execution.Succeeded(message=commit_message(findings))`.
   For: a reader sees the whole operation in five lines. PRINCIPLE. Too narrow if: an op with branching, loops or many items cannot be a flat linear list.
2. **Every module opens with a docstring whose first word is `Pure:` or `Effects:`, and a `Pure` module performs no I/O.**
   Lines: `__init__.py` "Pure: what two modules...", findings.py/report.py "Pure:", run.py/ask.py "Effects:". For: the seam between testable logic and side effects is visible at the top of each file. PRINCIPLE. Too narrow if: an op has a module mixing both and cannot be split without contortion.
3. **Only `run.py` (and the effectful `ask.py`) touch the outside world; effects are single-line calls in named step functions.**
   Lines: run.py 28 `files.write(REPORT, report)`; ask.py 12 `llm.generate(...)`. For: effects are findable. PRINCIPLE. Too narrow if: effects must happen interleaved with work (files written as the work goes).
4. **The op talks to the outside only through the `core` package (`execution`, `files`, `llm`, `template`, `trail`, `shape`, `commit`), never a vendor or stdlib I/O directly.**
   Lines: run.py 2 `from core import execution, files, llm, template`; findings.py 7-8. For: one place to change/fake the world. PRINCIPLE (stdlib `re`, `posixpath` string helpers are fine). Too narrow if: another op needs something core lacks and has to go around it.
5. **Constants both modules need live once in `__init__.py`; module-local constants live at the top of the module that uses them, with a comment saying what kind of path/choice they are.**
   Lines: `__init__.py` 2-3 `TRAIL`, `MODEL`; ask.py 6-7 `INSTRUCTION`, `MAX_TURNS`; report.py 8-9. For: DRY, each fact said once. PRINCIPLE. Too narrow if: settings come from the user/CLI rather than constants.
6. **Paths are labelled by what they are relative to: repository root vs the operation's own folder.**
   Lines: report.py 8 "a file of the repository, written from its root"; 9 "a file that ships with this operation, written relative to the operation's folder"; run.py 24 `this.own_files[TEMPLATE]` vs `this.files`. For: no ambiguity on where a file is. PRINCIPLE.
7. **Data shapes are classes deriving from `Shape`, with field types from `core.shape` (`Text`) and no loose dicts crossing a function boundary.**
   Lines: findings.py 12-18 `class Finding(Shape)`, report.py 12-36. For: typed, checkable data. PRINCIPLE.
8. **A shape carries an `example()` and the prompt shows it to the model via `llm.describe`, so the model's reply form is defined once as a type.**
   Lines: findings.py 25-29; ask.py 17 `llm.describe(AuditOutput, AuditOutput.example())`; ask.py 12 `output=AuditOutput`. For: one definition of the reply's form for prompt and parser. PRINCIPLE for ops calling a model.
9. **Core's types are consumed through a narrow `Protocol` stating only what the op needs.**
   Lines: findings.py 36-43 `class Reply(Protocol)`. For: decoupling from core internals. PARTICULAR-leaning: shows one use; unclear whether it is a convention.
10. **A model reply is checked in the same call that obtains it, by a `check=` function returning a reason string or `None`; a refused reply is retried/failed by the call itself.**
    Lines: ask.py 13 `check=lambda output: reason_refused(output, this.files)`; findings.py 46-61. For: invalid output never reaches later steps. PRINCIPLE. Too narrow if: a check needs a second model call or cannot be decided from the reply alone.
11. **A failed model call is a returned value (`llm.Failed`), turned into an exception `execution.Fault(reason)` at one place in run.py.**
    Lines: ask.py 10 `-> Reply | llm.Failed`; run.py 18-19. For: failure is explicit in types, and raising happens at one level. PRINCIPLE for a single call.
12. **A model's claims are verified mechanically where possible: each finding carries a quotation and the op checks it appears in the named file; unverified claims are counted and left out, not silently kept.**
    Lines: findings.py 69-71 `quotation_is_in_file`; report.py 48 `if f.quote_found`; report.md.j2 3 "{{ left_out }} left out because it was not." For: output is hard to build, easy to verify. PRINCIPLE for model output with evidence.
13. **The report states only what was checked: the wording says "quotation found", not "verified".**
    Lines: report.py 40 "A found quotation does not verify a finding, and the report says only that the quotation was found."; j2 line 3. PRINCIPLE.
14. **Report data is fully decided in Python (strings formatted, counts computed, "unknown" for missing) so the template only places and loops.**
    Lines: report.py 27 "every value is already decided here, so the template only places and loops"; 56-61 `turns_shown`, `cost_shown`. PRINCIPLE.
15. **Report records provenance: time, commit, model, turns, cost.**
    Lines: report.py 42 `when=..., commit=this.head, model=MODEL, turns=..., cost=...`; j2 line 3. For: a reader can tell which run made it. PRINCIPLE.
16. **The report file is one fixed path, replaced on every run; history is git's.**
    Lines: report.py 8 `REPORT = "AUDIT.md"`; j2 5 "Each run replaces this file; earlier audits are in its history." PARTICULAR: suits a single-output op.
17. **The result of the op is a `Succeeded(message=Commit(...))` whose structured message says what was found; the op itself does not commit.**
    Lines: run.py 13; report.py 77-81 `Commit(type="audit", subject=..., trail=..., new=...)`. For: the framework commits. PRINCIPLE (assumed), cannot confirm from here who commits.
18. **Untrusted text going into the report is neutralised for its target format (whitespace collapsed, links escaped).**
    Lines: report.py 14 "on one line, with its links escaped"; 73-74 `escape_links`. PRINCIPLE for any model text rendered into markdown.
19. **Functions are small, single-purpose, with names that say the result (`kept_of`, `left_out_of`, `turns_shown`, `grouped_by_file`); docstrings only where the name does not say it all; step names are verb phrases (`ask_the_model`, `update_audit_file`).**
    Lines: report.py 46-65; run.py 16, 23, 27. PRINCIPLE (style).
20. **The model's instruction is a markdown file shipped beside the code, not a string in Python; the prompt is assembled by a pure-looking function from that file, the reply shape and repo context.**
    Lines: ask.py 6 `INSTRUCTION = "instruction.md"`; 16-17 `prompt(this)`. For: prose edited as prose. PRINCIPLE. (Assembly: instruction, shape, `## TRAIL.md` context.)

### What this one example cannot tell
- Many model calls (here one), and calls that fail one by one (here one failure fails the whole run).
- Long work / resumption: nothing is saved midway; `max_turns=110` is the only bound.
- Several output files: one `AUDIT.md`.
- Files written as the work goes: one write at the end.
- A choice that depends on a result: the flow is linear.
- A dry run: nothing in audit supports one.
- Parallel work.
- Inputs and settings: `MODEL` and `MAX_TURNS` are constants; `this.files`, `this.own_files`, `this.head`, `this.started` are the only inputs; no per-run parameters.
- How tests, logging or cost limits attach.

(Stage 1 was written before any trial file was opened.)

---

## STAGE 2. The trial against each rule

Verdicts: Y yes, P partly, N no, n/a does not apply. Line numbers are of the trial's files.

| # | Rule (short) | Verdict | Where in the trial |
|---|---|---|---|
| 1 | `run(this)` is a short list of named steps | **N** | Entry is `main(argv)` in runner.py 94-183: ~90 lines with a nested closure `one` (124-159), argparse, settings, job planning, pool, writing, interpret, dry-run marking, report. Only `finish.py` 12-24 reads as a list. |
| 2 | Pure/Effects docstring labels | **P** | Labels present: runner.py 1 "Effects:", settings.py 1 "Pure:", dry.py 1, unfinished.py 1, run_folder.py 1, solve/step.py 1. A third label "Shapes:" in interpret/shapes.py 1. A "Pure" module raises `SystemExit`: settings.py 248 `raise SystemExit(f"{where}: {explain(e)}")`. run_folder.py 24 does the same. |
| 3 | Effects only in named step functions at the edge | **P** | `one` prints and calls models inside the pool: runner.py 158 `print(f"{task.id:>10} ...")`, 132 `run(solve_step(...))`. `interpret` (62-87) writes files and prints. |
| 4 | Outside world only through core | **P** | `from legacy.loop import ROOT, head, now_et, run` (23); direct `import subprocess`, `tempfile`, `yaml`, `argparse`, `concurrent.futures` (11-21); `(out / "failure.md").write_text(...)` (43). Cannot tell what `legacy` wraps. |
| 5 | Constants said once | **P** | `"haiku"` twice: 113 `a.model or solver.model or "haiku"` and 116 `... else "haiku"`; `"sonnet"` in interpret/step.py 66; `max_workers=1 if a.dry_run else 4` (161); `5 if solver.tools else 1` (115); `"interpretation.json"` in interpret/step.py 60, run_folder.py 44, unfinished.py 19; `"PLAN.md"` in runner.py 67 and run_folder.py 48. `DRY_MARK` is said once (run_folder.py 14). |
| 6 | Paths labelled by what they are relative to | **N** | `trial_dir = run.parent.parent` (run_folder.py 34, 42); regex `(trials/[^/]+/runs/[^/]+)/calls\.jsonl` (unfinished.py 6); report links `../../{n}` (report/__init__.py 185); no comment says "from root / relative to folder". |
| 7 | Data shapes are `Shape` classes | **P** | settings.py is thoroughly `Shape` with discriminated unions (33, 87, 220). But `Computed`, `Panel`, `ArmStat`, `Compared` (results.py 36-100) are `@dataclass(frozen=True)`, as are `SolveCtx` (solve/step.py 45) and `InterpretCtx` (interpret/step.py 22). |
| 8 | Reply shape has `example()` and is shown to the model | **Y** | solve/step.py 19 `SolveNumber.example`, 69 `wire_of(SolveReply, SolveNumber.example())`; judge/step.py 12, 43; interpret/shapes.py 71-74. |
| 9 | Narrow `Protocol` for framework types | **n/a** | No Protocol. The seam is the callable `Model` (runner.py 24, 90-91 `fixed`) and the `Step` generic. |
| 10 | Reply verified in the same call by a pure check returning a reason | **Y** | `verify(...) -> Accepted[...] | Rejected` in solve/step.py 50, judge/step.py 27, interpret/step.py 29; runner.py 8 "replies were rejected twice only fails". |
| 11 | Failed model call is a value, turned into a Fault in one place | **P** | A value, yes: `match outcome: case Failed(_, error)` (137-139, 78). But never raised: recorded per call, run continues, `failure.md`, exit 3 (40-43, 183). Different policy because there are many calls. |
| 12 | Model claims verified mechanically; unverified ones counted, not kept silently | **P** | Strong for interpret: no digits, no direction words, ids must be known (interpret/step.py 29-55). Solve answers scored mechanically (score.py). **Judge**: verdict taken at face value, `reason` never checked (judge/step.py 27-35). |
| 13 | Report says only what was checked | **P** | report/__init__.py 53 "no model wrote it"; interval wording is hedged. But Limits says "they are left out of the means" for failed calls (report 140-141, 156) and failed answer/judge/integer calls are in the means as 0 (score.py 87-97, results.py 134-135, see Stage 3 D10). |
| 14 | Report data decided in Python; template only places | **N** | No template. `render` (report/__init__.py 67-206) is ~140 lines of string assembly with decisions inline (e.g. `'copy' if repeats == 1 else 'copies'`, `' per task' if p.id == 'right-answers' else ...`). Partly decided earlier in `compute`, which also builds display strings `lines`, `mlines` (results.py 163-170). |
| 15 | Provenance: when, commit, model, turns, cost | **P** | `Trial ..., run {c.run_name} ET`, models, cost, calls, failed (report 78, 106-110, 200-204). Commit is in the step records (runner.py 57 `Meta(commit=head(ROOT)...)`) but not printed in the report. |
| 16 | One fixed report path replaced each run | **N** | `runs/<stamp>/` per run (runner.py 117-119), several files each. |
| 17 | Result is `Succeeded(message=Commit(...))` | **N** | `main` returns `3 if (out / "failure.md").exists() else 0` (183); no Commit message. |
| 18 | Untrusted text escaped for the target format | **N** | `interpretation.answer`, `.means`, `.doubts` go raw into markdown (report 82-85, 163, 188); task prompts are quoted with `> ` only; only prediction cells escape `|` (report 167-169). No link escaping. |
| 19 | Small single-purpose functions with verb names; step names say the result | **N** | `one`, `fixed`, `q`, `chance`, `size`, `short`; locals `P`, `L`, `t`, `c`, `d`, `a`, `m`; `main` 90 lines; `render` 140 lines. Good names exist too: `unfinished`, `interpretation_tried`, `note_failure`, `read_calls`. |
| 20 | Instruction prose in markdown beside code; prompt assembled by a named function | **P** | Three `instruction.md` files exist. But the solve prompt is built inline (runner.py 126-129 `"\n\n".join(x for x in (lead, task.prompt, t.suffix or "") if x)`) and the judge text is an inline f-string (145 `f"Task given to someone:\n{task.prompt}\n\nTheir reply:..."`). |

Not covered by the 20 rules, but present: the `Step` structure (solve/step.py 84, judge/step.py 43, interpret/step.py 63-68); parallel pool and seeded job shuffle (runner.py 120-121, 161-162); dry run by injected model (131, 146, 175, 179); `--pending` resume (finish.py, unfinished.py); settings file validated at the edge (settings.py 243-256); predictions committed before the run and copied into the run (runner.py 107-108, 166-167); subprocess for the report (48); catch-all `except Exception` for the optional interpret step (83); several output files; records written after all calls are done (163-165).

---

## STAGE 3. Decisions

Kinds: CT = change the trial, CM = change the model, CA = change the audit.

**D1. Rule 1 (entry is a list of steps). CT, high.** `main` becomes: `trial = read_settings(argv)` → `jobs = plan_jobs(trial)` → `records = run_jobs(jobs)` → `write_records(out, records)` → `interpret(...)` → `make_report(out)` → `exit_status(out)`, each a named function; the per-job body `one` becomes `solve_one_job` (plus `judge_one_job`) at module level. Both operations then read top-down. The rule holds; nothing in the trial's needs contradicts it.

**D2. Rule 2 (Pure/Effects). CT, medium.** Only the vocabulary is off: a Pure module must not exit the process. `read_trial` and `read_run_predictions` should raise a typed error that the `__main__` edge turns into the exit with message; the "Shapes:" label becomes "Pure:". Medium because `SystemExit` with a file-and-field message may be the maintainer's chosen edge style.

**D3. Rule 3 (effects at the edge). CT, medium.** `one` should return `(call, records)` and let the caller print; model call stays in a named step function. Printing from worker threads also interleaves lines. Rule holds for the trial's many-job case if the per-job function is only "call, score, return".

**D4. Rule 4 (only through core). CM, low.** Trial uses `legacy` plus `yaml`, `subprocess`, `argparse`, `pathlib` directly, and I do not know whether `core` offers wrappers. Corrected rule: "an operation reaches the model, the repository's files, the clock and the commit through the project's framework package; reading a settings file or command line is confined to one edge module." Audit and trial both satisfy it (modulo which framework).

**D5. Rule 5 (constants once). CT, high.** Single `DEFAULT_SOLVER_MODEL`, `DEFAULT_JUDGE_MODEL`, `INTERPRET_MODEL`, `WORKERS`, `DEFAULT_TURNS_WITH_TOOLS/WITHOUT`, and file names (`interpretation.json`, `PLAN.md`, `calls.jsonl`, `failure.md`) each defined once in the package `__init__` or a `names` module. The two `"haiku"` fallbacks (113, 116) can already disagree if one is edited.

**D6. Rule 6 (path labels). CM, medium.** Rule is too narrow: the trial's problem is a folder layout (`trials/<name>/runs/<stamp>/...`) known implicitly in five places. New wording: "every path or folder layout an operation reads or writes is named once, with a comment saying what it is relative to; other modules ask that one place." Trial then needs a `RunFolder` shape with named members. Audit satisfies it trivially.

**D7. Rule 7 (Shape). CM, low.** Trial uses frozen dataclasses for in-memory working values and `Shape` for anything stored or read. May be intended, may be legacy. Corrected rule: "data that is stored, read from a file or returned by a model is a `Shape`; working values may be frozen dataclasses". Marked OPEN in stage 4.

**D8. Rule 9 (Protocol). CM, low.** One use in audit, none in trial. Demote to OPEN: "a type from the framework is seen through only what the op needs" is a style, not shown to matter.

**D9. Step triple (`verify`, `checked`, `render`). CM, medium.** Trial separates (a) verify: reply and context → accepted or a reason, (b) a typed `Checked` result, (c) render: reply + checked + metadata → the record kept. Audit has the same split informally (`reason_refused`, `get_findings`, `report_data`). The rule: "what an op does with a model reply is three pure functions: verify (accept or reason), derive (what was checked), keep (what is stored)". Medium: I have not seen `legacy.step` or `core.llm`, so I cannot tell which is the framework's native form.

**D10. Failed items are scored inconsistently and disclosed wrongly. CT, high.** Number tasks: a failed call gets `value=None`, is left out of the means (results.py 129-134 `_stats` counts it missing). Answer, judge and integer tasks: `failed()` gives `right=False` / `outcome="error"` (score.py 87-97), the mean is `100.0 * bool(r.right)` (results.py 134-135), so the failed call counts as a wrong answer inside the mean. The report then says "{failed} calls failed … left out of the means" (report 156, 140-141), which holds only for number tasks. Fix: choose one treatment for all kinds (leave out and say how many; or count wrong and say so), and word the Limits line from the actual treatment. This is a candidate for the error that affects reports; I read it from code, did not run anything.

**D11. Judge verdict at face value; judge errors silent. CT, high.** `case Failed(_, jerror): call = changed(call, right=False, judge=JudgeInfo(error=jerror))` (runner.py 152-153): a judge that fails marks the answer wrong, and `c.failed` counts only `r.error` (results.py 174), so judge failures appear nowhere in the report's failure count. Also the report presents `right` without saying a model judged it. Fix: judge failure is a call-level failure counted in the same number and shown; the report says "judged by `<model>`"; judge `reason` is kept in calls.jsonl (it is not: `JudgeInfo` holds verdict and cost only).

**D12. Rule 14 (decide before presenting). CT, medium.** Split `render` into section functions (`question_section`, `what_was_done`, `results_section`, `limits_section`, `details_section`), each taking a decided `ReportData`; move `lines`/`mlines` display strings out of `compute`. Whether the presentation engine is a template is the maintainer's call; the principle (values decided first) holds either way, so model rule 16 below is worded without "template".

**D13. Rule 15 (provenance). CT, medium.** Add the commit the records already carry (runner.py 57 shows `head(ROOT)` is available) to the report's `<sub>` line, plus number of attempts (rejected replies) from `Call.attempts`.

**D14. Rule 16 (fixed output path). CM, high.** The audit's single replaced file is a particular. Trial keeps every run as a folder, which is needed when runs are the evidence. New rule: "an operation names where its output lives and whether a run replaces it (one file, history in git) or adds to it (a folder per run, never overwritten)."

**D15. Rule 17 (Succeeded + Commit). CM, low.** Trial ends with an exit code and files; its partial outcome (everything written, some calls failed, exit 3) has no analogue in audit's two-valued outcome. Probably the framework has this; I cannot tell. New rule: "an operation's result says whether it succeeded, succeeded with failures, or failed, as a value the caller acts on, and a failure leaves its reason in a file." OPEN.

**D16. Rule 18 (escaping). CT, medium.** Model-written `answer`, `means`, `doubts` go into markdown unescaped; interpret's checker looks for digits and direction words but not for `](`, backticks or HTML. Apply the audit's `escape_links` and whitespace collapse. Medium because the text is constrained by the checker already.

**D17. Rule 19 (names, size). CT, high.** Rename `one` → e.g. `run_job`, `fixed` → `canned_model`, `q` → `quoted`, `P` → `panels_by_id`, `L` → `lines`, `t` → `trial`, `c` → `computed`; `main` and `render` split (D1, D12).

**D18. Rule 20 (prompt assembly). CT, medium.** Move runner.py 126-129 into `solve/step.py: solve_prompt(task, arm_text, suffix)` and 145 into `judge/step.py: judge_prompt(task, call)`. Pure, testable, and the run loop loses its only string building.

**D19. Report built through a subprocess. CT, medium.** runner.py 48 `subprocess.run([sys.executable, "-m", "ops.trial.report", ...])` runs the report in a child to isolate its failure. A function call inside `try` gives the same isolation and keeps the traceback as a value. The subprocess hides the dependency (renaming the module breaks it silently) and costs a second interpreter start.

**D20. Optional step may fail without losing the run. CM, medium.** Trial's `interpret` "never raises" (63, 83-87): a failed interpretation leaves `interpretation-failed.txt` and the report falls back. This is not in the audit's rules and is a good pattern: new rule "a step that only adds to the result may fail; the run keeps what it has, records the reason in a file, and the report says so (report 116, 193)". Catch-all `except Exception` is too wide; catching the framework's step error would be enough.

**D21. Display wording duplicated. CT, medium.** The comparison sentence ("lower/higher", "could be chance") is written in `facts.clause` (facts.py 16-32), `facts.size`, results.py `lines`/`mlines` (163-170), and report 'vs' cells. One source of wording: `facts`.

**D22. Audit reports attempts. CA, low.** The trial's `Call.attempts` and `models` show how many replies were rejected before one was kept; audit's `check` can reject too (ask.py 13) but the report says "by one fresh copy of `sonnet`" (report.md.j2 3) with no count, which would be wrong after a retry. Add the number of attempts if `Reply` can supply it. Low: depends on `core.llm`.

**D23. Audit accepts an injected model. CA, low.** Trial runs the same flow with a canned model (`run(step, ctx, text, dry)`, runner.py 131) and marks the output. Audit's `ask_for_findings` calls `llm.generate` directly, so its whole flow cannot run without a model. Low: audit may get this from `core` or tests; decide at the framework level.

Totals: CT 13 (D1, D2, D3, D5, D10, D11, D12, D13, D16, D17, D18, D19, D21), CM 8 (D4, D6, D7, D8, D9, D14, D15, D20), CA 2 (D22, D23). 23 decisions.

### Needs from the "cannot tell" list that the trial has

- **Many model calls.** Today: `jobs = [(task, arm, rep) for task in t.tasks for arm in t.arm_ids() for rep in range(1, repeats + 1)]` then `done = list(pool.map(one, jobs))` (runner.py 120, 161-162). Keep: the jobs list as values, one named function per job, results in job order. Rule: "work over many items is a list of job values built up front and a function from job to result".
- **Calls that fail one by one.** `case Failed(_, error): call = changed(with_score(base, failed(task)), error=error)` (138-139) and `failure.md` + exit 3. Keep the shape (failure is a value in the item's record, the run continues, the end status says so); change the scoring (D10). Rule 12/13 in stage 4.
- **Long work.** Today nothing is saved until all jobs finish: `(out / "calls.jsonl").write_text(...)` after `pool.map` (163-164). Not worth keeping: a crash loses all calls. Proposed rule (OPEN): records are appended as each job finishes, so `--pending` (finish.py) can also cover half-run folders.
- **Several output files.** `calls.jsonl`, `steps.jsonl`, `interpret.jsonl`, `trial.yaml`, `predictions.yaml`, `interpretation.json`, `RESULTS.md`, `<panel>.svg`, `failure.md`, `DRY-RUN.txt`. Keep, with names defined once (D5/D6). Rule: "records are written once, by the run; derived files (report, charts) are a pure function of the records and can be rebuilt without a model" (`ops.trial.report <run>`, report/__main__.py 7).
- **Files written as the work goes.** Not done by the trial (see long work).
- **A choice that depends on a result.** `if isinstance(task, JudgeTask): ... jout = run(judging, ...)` (144-155) and interpret fallback (116, 193). Keep: a `match` with `assert_never` over the result variants, so an unhandled variant fails type-checking. Rule 12 stage 4.
- **A dry run.** `dry = fixed(dry_solve(task, next(solve_n), form)) if a.dry_run else None` (131), and the same in 146, 175; `DRY-RUN.txt` written (179) and the report title says so. Keep the injection; not the 8 repeated `if a.dry_run` branches. Rule 25 stage 4 (OPEN): supply the model function once at the top; the flow then has no dry-run branches except the marker.
- **Parallel work.** `ThreadPoolExecutor(max_workers=1 if a.dry_run else 4)` (161), job order shuffled by a seeded rng (121) so the order is fixed for a dry run. Keep with caveats: the worker count is a setting, not a literal; dry run uses 1 worker because canned replies depend on job order via counters `solve_n`, `judge_n` — a job's reply should depend on the job, not on the order it ran (use a job index). Rule 24 stage 4 (OPEN).
- **Inputs and settings.** `read_trial((d / "trial.yaml").read_text(), ...)` typed once, error names the file and field (settings.py 243-248); CLI flags override (`--model`, `--repeats` dry only); the run stores the settings as run, including the resolved model (`t = changed(t, solver=changed(solver, model=model_name))`, 114, 165); predictions copied in as they stood (166-167). Keep: rule 27 stage 4 (OPEN, one example).

---

## STAGE 4. The model, second version

Each rule can be checked against both operations. Changes are marked with the decision.

1. PRINCIPLE. An operation's entry function is a short list of named steps, each step's result piped to the next; per-item work is a named function mapped over a list of jobs. *Changed: added the mapped per-item function (trial needs; D1).*
2. PRINCIPLE. Every module opens with `Pure:` or `Effects:`; a Pure module reads no files, prints nothing, and does not exit the process. *Changed: added "does not exit" (D2).*
3. PRINCIPLE. Effects happen in named step functions or at the edge; functions that run per item return values and do not print. *Changed: per-item functions (D3).*
4. OPEN. An operation reaches the model, files, clock and commit through the project's framework package; reading a settings file or command line is confined to one edge module. *Changed: weakened from "only through core" because the trial's framework differs and yaml/argparse are edge concerns (D4).*
5. PRINCIPLE. A constant or default (models, limits, worker counts, file names) is said once. *Changed: widened from "constants both modules need" to every default (D5).*
6. PRINCIPLE. Every path and folder layout an operation reads or writes is named once, with what it is relative to. *Changed: widened from path comments to layouts (D6).*
7. OPEN. Data stored, read from a file or returned by a model is a `Shape`; in-memory working values may be frozen dataclasses. *Changed: narrowed (D7).*
8. PRINCIPLE. A model's reply form is a type with an example, shown to the model and used to parse (unchanged; both follow).
9. OPEN. Framework types are seen through only what the operation needs (a narrow protocol or callable). *Changed: demoted, one use (D8).*
10. PRINCIPLE. A model reply is verified by a pure function returning accept or a reason, in the same call that obtains it; the reason goes back to the model for a retry, and the number of attempts is recorded. *Changed: verified by pure function, attempts recorded (D9, D22).*
11. OPEN. What an operation does with a reply is three pure functions: verify (accept or reason), derive what was checked, keep what is stored. *New: the trial's Step triple (D9).*
12. PRINCIPLE. A failure is a value. With one call the run fails with the reason; with many items one item's failure is recorded in its own record, the run continues, and the end status says "finished with failures". Variants of a result are matched exhaustively. *Changed: many-item case; exhaustive match (needs list).*
13. PRINCIPLE. A failed item is counted one way in every figure, and the report says which way and how many. *New: found in the trial (D10, D11).*
14. PRINCIPLE. A model's claim is checked mechanically where it can be (quotation in file; no figure of its own; known ids); a claim that cannot be checked is labelled as the model's and its failures are counted. *Changed: second half added for judge (D11).*
15. PRINCIPLE. The report says only what was checked: it names what the check found, and which parts are a model's judgement (unchanged in spirit; widened).
16. PRINCIPLE. Report values are decided before presentation; presentation (template or section functions) only places and loops; one source for each sentence of wording. *Changed: "template" removed; DRY added (D12, D21).*
17. PRINCIPLE. A report is a pure function of the records on disk and can be rebuilt without a model call. *New: the trial's `ops.trial.report <run>`.*
18. PRINCIPLE. A report states when, which commit, which model(s), cost, number of calls, failures and attempts. *Changed: counts added (D13).*
19. OPEN. An operation names where its output lives and whether a run replaces it (one file, history in git) or adds to it (a folder per run). *Changed: the audit's fixed path became one of two options (D14). Open: when to use which.*
20. OPEN. An operation's result says succeeded, succeeded with failures, or failed, as a value the caller acts on; a failure leaves its reason in a file. *Changed: three states (D15).*
21. PRINCIPLE. Text from a model or from settings that goes into markdown is whitespace-collapsed and has links escaped. *Changed: widened from findings to all model text (D16).*
22. PRINCIPLE. Names are verb phrases for steps and say the result for values; no single-letter names outside a one-line lambda; the entry and each step fit on a screen. *Changed: added length and single letters (D17).*
23. PRINCIPLE. Instruction prose is markdown beside the code; the function that places data in a prompt is a named pure function in the step's module. *Changed: assembly named (D18).*
24. OPEN. Work over many items: jobs are values built up front; parallelism is a setting; a job's result does not depend on completion order or a shared counter. *New (needs list).*
25. OPEN. A dry run is the same flow with the model function supplied once from the top; its output is marked. *New (needs list).*
26. OPEN. Unfinished work is visible from the files present; every repair action is safe to repeat. *New: finish.py / unfinished.py.*
27. OPEN. Settings are one file read once at the edge into a typed shape, an error names file and field, and the run stores the settings as run. *New (needs list).*
28. OPEN. Records are appended as each job finishes, so a crash keeps what was done. *New: absent in both operations; the trial's `--pending` assumes it.*
29. PRINCIPLE. A step that only adds to the result may fail without failing the run: the reason is recorded in a file and the report says so; the catch is of the framework's step error, not of every exception. *New: interpret fallback (D20).*

Counts: 29 rules. PRINCIPLE = 1, 2, 3, 5, 6, 8, 10, 12, 13, 14, 15, 16, 17, 18, 21, 22, 23, 29 = 18; OPEN = 4, 7, 9, 11, 19, 20, 24, 25, 26, 27, 28 = 11.

---

## STAGE 5

### (1) What should change in the trial (most important first)
1. Score and count failed calls one way for every task kind and say so in the report; today answer, judge and integer tasks count a failed call as wrong inside the means while the Limits line says failed calls are "left out of the means" (score.py 87-97, results.py 134-135, report 156). (D10)
2. Count judge failures with the other failures and say a model judged; keep the judge's reason. A failing judge currently marks the answer wrong and appears in no count (runner.py 152-153). (D11)
3. Rewrite `runner.main` as a list of named steps and lift `one` out of it; remove the eight `a.dry_run` branches by supplying the model function once. (D1, D3)
4. Say each default and file name once ("haiku" twice, "sonnet", 4, 5/1, "interpretation.json" in three modules). (D5)
5. Split `report.render` (140 lines) into section functions over decided values and drop display strings from `compute`; keep one wording of the comparison sentence. (D12, D21)
6. Write calls.jsonl as jobs finish, not after all of them, so a crash keeps the work.
7. Name the run folder layout once (`RunFolder`) instead of `run.parent.parent`, the regex and `../../`. (D6)
8. Escape model text and links in the report. (D16)
9. Call the report as a function inside `try`, not through a subprocess. (D19)
10. Move prompt assembly (runner 126-129, 145) into the solve and judge modules. (D18)
11. Print the commit and number of attempts in the report's provenance line. (D13)
12. Rename `one`, `fixed`, `q`, `P`, `L`, `t`, `c`; keep `SystemExit` out of Pure modules. (D17, D2)

### (2) What should change in the audit
1. Report the number of attempts if the framework can give it; "by one fresh copy" is not true after a rejected reply. (D22)
2. Let the model function be supplied from outside so the whole operation runs without a model, as the trial's dry run does. (D23)

### (3) Questions for the maintainer
1. Is `legacy` the older framework and `core` its replacement; should the trial move to `core.execution` (`run(this) -> Succeeded`) or stay a command line that returns exit codes?
2. Who commits the trial's run folder (the workflow?) and does the trial need a `Commit` message like the audit's?
3. Should a failed call count as a wrong answer (current for answer, judge, integer tasks) or be left out of the means (current for number tasks)?
4. Should a judge failure count as wrong, as a failed call, or trigger a rerun of the judge?
5. When does an operation replace one file and when does it write a folder per run?
6. Must every operation support a dry run, and a model injected from outside?
7. May working values be frozen dataclasses while stored data are `Shape`s?
8. May an operation use `yaml`, `argparse`, `subprocess` directly, or only via `core`?
9. Should the trial's report be a template file like the audit's, or section functions in Python?
10. Are records required to be written as the work goes?

---
Files opened: audit: __init__.py, run.py, ask.py, findings.py, report.py, report.md.j2, instruction.md. Trial: __main__.py, runner.py, settings.py, run_folder.py, finish.py, unfinished.py, dry.py, solve/step.py, solve/instruction.md, judge/step.py, judge/instruction.md, interpret/step.py, interpret/shapes.py, interpret/instruction.md, score.py, results.py, report/__init__.py, report/__main__.py, interpret/facts.py (first 50 lines only). Not opened: the empty __init__.py files. Also ran `git ls-files` and `wc -l` on those paths.
