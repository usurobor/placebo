# Reading the audit and the trial operations

Files are named from /tmp/p2/ops/. Line numbers are those of the files as opened.

## PART 1. How an operation is written here

1. Each module opens with a one-line docstring that starts "Pure:" or "Effects:" and says what the module is for. PRINCIPLE.
   `audit/findings.py:1` `"""Pure: what a finding is, why a reply of findings is refused, and whether each quotation is in the file it names."""`; `trial/runner.py:1` `"""Effects: the trial operation: map the solve step ...`. Exceptions in the trial: `trial/interpret/shapes.py:1` starts `"""Shapes:`, and four `__init__.py` files are empty.
2. A "Pure:" module does no I/O and does not end the process. Only "Effects:" modules touch files, models or the process. PRINCIPLE.
   `audit/run.py:2` `from core import execution, files, llm, template` is the only module besides `ask.py` that imports effects. The trial claims the same split but breaks it (Part 2, item 15).
3. The entry function is a list of named steps, each result piped to the next. PRINCIPLE (the trial has no reason against it; it simply does not do it).
   `audit/run.py:9-13`: `reply = ask_the_model(this)` / `findings = get_findings(reply.value, this.files)` / `report = render_report(findings, reply, this)` / `update_audit_file(report)` / `return execution.Succeeded(message=commit_message(findings))`.
4. An operation's entry is `run(this: execution.Execution) -> execution.Succeeded`, and success carries a commit message. OPEN.
   `audit/run.py:8` `def run(this: execution.Execution) -> execution.Succeeded:`. The trial has `trial/runner.py:94` `def main(argv: list[str] | None = None) -> int:` and returns `3 if (out / "failure.md").exists() else 0`.
5. The entry only delegates. What is asked, what is checked, and what is shown each live in their own module below it. PRINCIPLE.
   `audit/run.py:1` `each delegating to the modules below`; `trial/run_folder.py` and `trial/interpret/facts.py` do the same for the trial's report.
6. A template only places and loops. Every value is decided in Python first. PRINCIPLE.
   `audit/report.py:27` `"""What the template of AUDIT.md places: every value is already decided here, so the template only places and loops."""`. The trial has no template.
7. A value two modules share is a named constant said once in the package's `__init__.py`, with a trailing comment. PRINCIPLE.
   `audit/__init__.py:2-3` `TRAIL = "TRAIL.md"      # a file of the repository, written from its root` and `MODEL = "sonnet"      # which model audits is the audit's own decision, and its report prints it`.
8. A record is a `Shape` class with typed fields and a comment on each field that is not obvious. PRINCIPLE.
   `audit/report.py:28-36`; `trial/interpret/shapes.py:21-35` `d: float                           # mean minus other`.
9. Records may also be plain `@dataclass(frozen=True)` classes beside `Shape`. OPEN.
   `trial/results.py:33-34` `@dataclass(frozen=True)` `class ArmStat:`, while `trial/results.py:67` `class MainResult(Shape):`. The audit uses only `Shape` (and a `Protocol`, `audit/findings.py:36`).
10. A shape the model must return has an `example()` classmethod that is shown to the model. PRINCIPLE.
    `audit/findings.py:25-26` `@classmethod` `def example(cls) -> Self:`; `trial/judge/step.py:12-14`; `trial/interpret/shapes.py:71-74`.
11. A model reply is checked by a script that gives a one-sentence reason when it refuses. PRINCIPLE.
    `audit/findings.py:46` `def reason_refused(out: AuditOutput, files: Mapping[str, str]) -> str | None:`; `trial/interpret/step.py:34` `return Rejected(f"`effect` is `{out.effect}`, but the rule-based result is `{ctx.rule}`: ...`.
12. The check returns `str | None`, or returns `Accepted(...)`/`Rejected(...)`. OPEN.
    `audit/ask.py:13` `check=lambda output: reason_refused(output, this.files)` against `trial/judge/step.py:27` `def verify(out: JudgeOutput, ctx: None) -> Accepted[JudgeChecked] | Rejected:`.
13. What the instruction tells the model is what the check enforces. PRINCIPLE.
    `audit/instruction.md:26` `Use the exact TRAIL.md label in property. If none fits, put the same new word in property and new_property.` matches `audit/findings.py:52-55`. The trial's list at `trial/interpret/instruction.md:5` `The script rejects your reply when:` is not complete (Part 2, item 16).
14. Nothing a model wrote reaches the report unchecked. A quotation must be found in its file, and a figure comes from a fact. PRINCIPLE.
    `audit/findings.py:66` `quote_found=quotation_is_in_file(files, f)`; `trial/interpret/instruction.md:5` `You never compute and never write a figure.`
15. A report says what it does not establish. PRINCIPLE.
    `audit/report.py:40` `A found quotation does not verify a finding, and the report says only that the quotation was found.`; `trial/report/__init__.py:158` `L += ["## Limits", ""] + ...`.
16. A report says who produced the result: model, turns, cost. PRINCIPLE.
    `audit/report.md.j2:3` `by one fresh copy of `{{ model }}` ... Turns: {{ turns }}. Cost: {{ cost }}.`; `trial/report/__init__.py:205` `Cost as the CLI reports it`.
17. The prompt is built in one named function. PRINCIPLE (the trial does not follow it).
    `audit/ask.py:16-17` `def prompt(this: execution.Execution) -> str:`.
18. A file that ships with the operation is named by a constant and read through the execution. PRINCIPLE.
    `audit/ask.py:6` `INSTRUCTION = "instruction.md"      # a file that ships with this operation, written relative to the operation's folder`; `audit/report.py:9`.
19. Names are whole words that say what the thing does. PRINCIPLE (the trial does not follow it).
    `audit/run.py:16` `def ask_the_model`, `audit/run.py:27` `def update_audit_file`, `audit/report.py:46` `def kept_of`.
20. Every function has full type annotations. It has a docstring when its name does not say what comes back. PRINCIPLE.
    `audit/report.py:56-57` `def turns_shown(reply: Reply) -> str:` has none; `audit/report.py:46-47` `kept_of` has one.
21. A `match` over a closed set ends with `case _: assert_never(...)`. PRINCIPLE (only the trial has `match`).
    `trial/score.py:83-84` `case _:` / `assert_never(task)`.
22. A failure that loses the whole result raises a Fault. A failure of one part among many is recorded as data. PRINCIPLE.
    `audit/run.py:18-19` `if isinstance(asked, llm.Failed): raise execution.Fault(asked.reason)`; `trial/runner.py:138-139` `case Failed(_, error): call = changed(with_score(base, failed(task)), error=error)`.
23. `__init__.py` holds only what the package's modules share. PRINCIPLE.
    `audit/__init__.py:1` `"""Pure: what two modules of the audit both need, each said once."""`. Three trial `__init__.py` files are empty. `trial/report/__init__.py` breaks it (Part 2, item 6).
24. A run replaces one file, or a run gets its own folder. OPEN.
    `audit/report.md.j2:5` `Each run replaces this file; earlier audits are in its history.` against `trial/runner.py:118` `... / "runs" / stamp`.
25. A dictionary made in code carries a comment that says what it is. OPEN.
    `trial/report/__init__.py:91` `P = {p.id: p for p in panels}      # a local lookup table`. The audit makes no dictionary literal. It does call `dict.fromkeys(...)` uncommented at `audit/report.py:65`.
26. Effects go through the services of `core` (`files`, `llm`, `template`), not through raw `pathlib`, `subprocess` or `sys`. PRINCIPLE, low confidence because I have not seen `core` or `legacy`.
    `audit/run.py:28` `files.write(REPORT, report)` against `trial/run_folder.py:52` `(run / "RESULTS.md").write_text(text)` and `trial/runner.py:48` `r = subprocess.run([sys.executable, "-m", "ops.trial.report", str(out)], ...`.

## PART 2. The disagreements, and what looks wrong

Each item gives the decision, my confidence, and a reason.

1. **Entry function.** CHANGE THE TRIAL. High.
   `trial/runner.py:94-183` is one 90-line `main` holding a 35-line nested `one` (`runner.py:124-159`). It parses arguments, builds jobs, calls the model, scores, writes files, interprets, reports. The audit's rule 3 is the better shape. The trial can be a list: read the trial, make the jobs, run the jobs, write the records, interpret, report.
2. **Names.** CHANGE THE TRIAL. High.
   The trial leans on one-letter names: `q` (`facts.py:10`), `L` and `P` (`report/__init__.py:91,93`), `t`, `c`, `a`, `d`, `m` (`runner.py:102-112`). The line `t = trial` (`runner.py:109`) only renames. Two different classes share one name: `Comparison` in `settings.py:90` is a plan entry and in `interpret/shapes.py:21` a computed fact. Locals shadow module functions: `chance = ...` inside `clause` (`facts.py:22`) hides `def chance` (`facts.py:35`), `size` at `facts.py:20` hides `def size` (`facts.py:39`), `short = [...]` at `facts.py:169` hides `def short` (`facts.py:45`). The audit's names read well cold.
3. **Report built in code or by template.** CHANGE THE TRIAL. Medium.
   `trial/report/__init__.py:67-206` is one 140-line function that decides and prints at once, for example `report/__init__.py:107` `L += [f"**{p.label}** {len(p.pooled)} questions, each scored as the answer minus the observed value. One of them, as asked:", "",`. The audit decides in `ReportData` and lets the template place. The trial's report has many branches, so some decisions will stay in code. They can be moved into a data shape that is filled before printing.
4. **Constants said once.** CHANGE THE TRIAL. High.
   `"haiku"` appears twice (`runner.py:113`, `runner.py:116`). `"sonnet"` is in `interpret/step.py:66`. `"right-answers"` appears in `results.py:139`, `facts.py:85`, `facts.py:119`, `report/__init__.py:174`. `"none"` is required at `runner.py:110` `sys.exit("trial.yaml: arms must include `none`, ...` and again at `results.py:198` `"none" if "none" in arms else arms[0]`. That fallback can never run, so the two places disagree about whether `none` is required.
5. **Prompt built inline.** CHANGE THE TRIAL. Medium.
   Three prompts are assembled inside effect code: `runner.py:68-69` (`extra = "\n\n".join(...)`), `runner.py:129` (`text = "\n\n".join(...)`) and `runner.py:145` (`jtext = f"Task given to someone:...`). The audit has `prompt()`. Named pure functions can be read and checked without a run.
6. **Code in `report/__init__.py`.** CHANGE THE TRIAL. Medium.
   `audit/__init__.py` holds shared constants only. `trial/report/__init__.py` holds the chart and the whole renderer, and `report/__main__.py` imports from elsewhere. Put the code in `report/render.py` and `report/chart.py`.
7. **Operation signature.** CHANGE THE TRIAL. Low.
   The audit is called by the framework with `this` and returns `Succeeded(message=Commit)`. The trial is a command-line program with `argparse` (`runner.py:95-102`) and exit codes 0, 1, 3. The package name `legacy` suggests it is waiting to move. I cannot tell whether the trial is meant to be an operation at all (question 1).
8. **Shape or dataclass.** CHANGE THE TRIAL. Low.
   Within the trial, `results.py` mixes `@dataclass` (`Panel`, `Compared`, `Computed`) with `Shape` (`MainResult`). `clean` at `results.py:77` says `"""JSON-able: nan becomes None."""`, yet no JSON is written in the files I read. One record kind is simpler. The audit uses `Shape` for everything it stores.
9. **Check result type.** NEITHER. Medium.
   Rule: a check returns data only when a later step needs it. The audit's check only refuses, so `str | None` is enough (`findings.py:46`). The trial's steps carry checked data forward (`SolveChecked.score`, `solve/step.py:32-33`; `InterpretChecked.facts_used`), so `Accepted`/`Rejected` fits. I have not seen `legacy.step`, so I cannot say whether the two kinds should be one.
10. **Replace one file, or one folder per run.** NEITHER. High.
    The audit gives a summary of one repository state, and git keeps the history (`report.md.j2:5`). The trial gives evidence from a paid experiment, which must stay beside its siblings (`runner.py:118`). Rule: a summary of the current state is replaced; a record of an experiment is kept in its own folder.
11. **Failure policy.** NEITHER. Medium.
    One failed audit question means no result, so `raise execution.Fault(asked.reason)` (`run.py:19`). One failed call among hundreds is a data point, so the trial records it (`runner.py:139`). Rule 22 covers both.
12. **Broad catch in `interpret`.** CHANGE THE TRIAL. Medium.
    `runner.py:83-84` `except Exception as e:                 # a failed interpretation must not lose the run` then `reason = str(e)`, cut to 400 characters (`runner.py:85`). A bug in `facts_of` or `load_run` (both inside the `try`, `runner.py:65-66`) becomes a text file and a `::warning::`, and the run goes on with no interpretation. Catch the model call and its check. Let a bug in our own code stop the run.
13. **Report in a subprocess, files through `pathlib`.** CHANGE THE TRIAL. Low.
    `runner.py:48` starts a new Python process just to call `write_report`. The stated reason is to leave "no report" when the report raises (`runner.py:9`). A `try`/`except` around the call would give the same. Direct `write_text` calls are spread across `run_folder.py`, `runner.py`, `finish.py`. Moving them behind a service depends on what `legacy` and `core` offer.
14. **"A local lookup table" comments.** CHANGE THE TRIAL. Low.
    `report/__init__.py:91`, `facts.py:188`, `facts.py:226`, `runner.py:128`. The comment says what a dictionary is, not why it is here. The names (`by_id`, `P`) can say that. Question 7 asks if a rule requires these.
15. **`settings.py` is called Pure but exits the process.** CHANGE THE TRIAL. Medium.
    `settings.py:1` `"""Pure: the shapes of a trial: ...` and `settings.py:248` `raise SystemExit(f"{where}: {explain(e)}")` (also `settings.py:256, 266`, and `run_folder.py:24`). Raise a plain error in the pure module and let the effect module turn it into an exit.
16. **Instruction and check disagree (trial).** CHANGE THE TRIAL. High.
    - `interpret/step.py:15` `TURN = re.compile(...)  # ... banned in the answer even with no fact` rejects words such as "rose" in the answer even when it points at no fact. `interpret/instruction.md:9` lists the direction ban only for text that "points at an average or a comparison". The model is told one thing and refused for another.
    - `interpret/instruction.md:25` says `effect` is `clear` "when some version clearly differs from the baseline". `facts.py:211-212` `if c.mainrows: return "clear" if any(m.verdict != "none" for m in c.mainrows)` looks only at the comparisons named before the run when there are any.
    Change the instruction text; the checks are the intended rules.
17. **Failed calls are counted twice, and the report says something false.** CHANGE THE TRIAL. High.
    `results.py:197` `sum(r.error is not None for r in recs), sum(sum(s.missing for s in p.stats) for p in panels)`. A failed number call has `value=None` (`score.py:91`), so it is in both `failed` and `nonum`. The report then prints `report/__init__.py:148` `{c.failed} calls failed and {c.nonum} replies gave no number in range; they are left out of the means.` A failed call on a right-or-wrong task is not left out: `score.py:94-95` records `RightScore(right=False)`, and `results.py:140` `lambda r: 100.0 * bool(r.right)` averages it in as a wrong answer. That changes the means the report prints. Count each call once, and say which calls are in the means.
18. **A failed judge counts as a wrong answer, and is not counted as failed.** CHANGE THE TRIAL. Medium.
    `runner.py:152-153` `case Failed(_, jerror): call = changed(call, right=False, judge=JudgeInfo(error=jerror))`. `Call.error` stays `None`, so `failed` (`results.py:197`) does not count it and the report does not mention it. A flaky judge lowers the score of whichever arm it hits.
19. **Integer tasks: unparsed reply counts as not wrong; failed call counts as wrong.** CHANGE THE TRIAL. Medium.
    `score.py:80` `return IntegerScore(outcome=o, right=o != "wrong")` makes `no-answer` and `unknown` count as right. `score.py:93` `IntegerScore(outcome="error", right=False)` counts a failed call as wrong. The panel is titled `results.py:138` `Share of answers that are not wrong`. The docstring at `score.py:48` says "Only wrong is a failure", which `error` contradicts. Use one rule for both.
20. **"Closest to the truth" from point means only.** CHANGE THE TRIAL. Medium.
    `report/__init__.py:89` `best_line = ["", f"Closest to the truth on every question: **{lab(c.best)}**."]`. `results.py:194-195` takes the arm with the smallest distance in the means, with no interval. The report's own rule (`report/__init__.py:3-4`) counts a comparison only when its interval excludes 0, and the interpret instruction demands "the strength its fact gives it, no stronger" (`interpret/instruction.md:17`). Say "could be chance" when the gap is not clear, or drop the line.
21. **One copy by default.** CHANGE THE TRIAL. Medium.
    `runner.py:113` `repeats, model_name = a.repeats or t.repeats or 1, ...`. With one value per arm, `diff_ci` (`results.py:29-30`) resamples that single value and returns `(d, d)`, so `clear` (`results.py:111` `lo > 0 or hi < 0`) is true for any nonzero difference. Require `repeats` in the settings (it is optional, `settings.py:128`) or refuse a run below a minimum.
22. **Records are written only at the end.** CHANGE THE TRIAL. Medium.
    `runner.py:162-164` `done = list(pool.map(one, jobs))` and then `(out / "calls.jsonl").write_text(...)`. An exception in one job, or an interrupt, loses every paid call. `finish.py` assumes records exist. One possible exception is `runner.py:128` `lead.format(**...)`, which raises on a stray `{` in an arm's text when a task has `vars`. Append each call to the file as it completes.
23. **Duplicated logic.** CHANGE THE TRIAL. High.
    - `facts.py:83-85` `decider` and `facts.py:116-120` `main_pick` hold the same selection expression.
    - `clause`, `short`, `full`, `chance`, `size` render one fact five ways, and `clause` repeats `chance` and `size` inline (`facts.py:20-22`).
    - `interpret/step.py:13` `DIRECTION` and `interpret/step.py:15` `TURN` share most of one regex.
    - `facts.py:195` filters `p.truth is not None` twice.
    - `NEVER = re.compile(r"(?!)")` (`interpret/step.py:14`) is a pattern that never matches, used as a null object.
24. **Number range: default differs between scoring and chart.** CHANGE THE TRIAL. Low.
    `score.py:68` `in_range` accepts any value when `min`/`max` is `None`. `results.py:134` plots with `n.min if n.min is not None else 0, n.max if n.max is not None else 10`. A reply of 15 passes scoring and falls off the chart axis.
25. **Model text goes into the report without escaping.** NEITHER. Medium.
    The audit escapes links (`report.py:73-74` `escape_links`) because it prints quotations from arbitrary files. The trial's `answer`, `means`, `doubts` come from a model that sees only plan and facts, so the risk is small, and the table cell is escaped (`report/__init__.py:138-139`). Rule: escape text that quotes outside material; keep escaping in tables.
26. **Dead field and dated docstring.** CHANGE THE TRIAL. Low.
    `settings.py:134` `dropped: tuple[()] = ()      # a run is always whole; kept empty only so the stored trial.yaml of runs 2026-12-19-1150 and 2026-12-19-1201, which hold `dropped: []`, still read`. `interpret/shapes.py:64` says `from 2026-12-19`. A field kept only for two old files is code with no use. Edit the two files, or accept the field.
27. **Commit not printed in the trial report.** CHANGE THE TRIAL. Low.
    The audit prints `commit=this.head` (`report.py:42`). The trial report prints a run name and no commit. The commit is stored in step records (`runner.py:57`), but a reader of RESULTS.md cannot tell what code produced it.
28. **Missing TRAIL.md silently becomes an empty string.** CHANGE THE AUDIT. Medium.
    `audit/ask.py:17` `this.files.get(TRAIL, "").strip()` and `audit/findings.py:48` `known = trail.properties(files.get(TRAIL, ""))`. If the file is absent, the model sees an empty trail and every finding must declare a new property. The report would still say "proposed new". A missing input should raise.
29. **Path form differs between check and report.** CHANGE THE AUDIT. Medium.
    `findings.py:59` compares `posixpath.normpath(name) == posixpath.normpath(f.file)`, but `report.py:65` `f.file == file` groups by the raw string. `README.md` and `./README.md` become two groups in the report, and a file could be listed in two places. Normalise once, in `get_findings`.
30. **"ET" label is fixed text.** CHANGE THE AUDIT. Low.
    `report.py:42` `this.started.strftime("%d %b %Y, %H:%M ET")` prints "ET" whatever the time zone of `this.started`. The trial converts with a named function (`runner.py:117` `now_et()`). I do not know what `started` holds (question 3).
31. **Scope is only in prose.** NEITHER. Low.
    `reason_refused` accepts any file of the repository in `findings` and `clean`, while `instruction.md:28` limits `clean` to files in scope. The report words it "Files the model says are fine" (`report.md.j2:18`), so it does not claim more. Rule 15 covers it. A scope check in code is possible, but the scope list would then live in two places.
32. **A quotation can be one word.** CHANGE THE AUDIT. Low.
    `findings.py:71` `collapse_whitespace(f.quote) in collapse_whitespace(text)` is true for any substring, including a very short one. If `Text` allows an empty string, an empty quote always passes. I have not seen `core.shape`. A minimum length would make "found" mean more.

Tally of decisions: CHANGE THE TRIAL 23 (items 1-8, 12-24, 26-27), CHANGE THE AUDIT 4 (28, 29, 30, 32), NEITHER 5 (9, 10, 11, 25, 31).

## PART 3. The three lists

### 1. What should change in the trial
1. Count each failed call once, and say which calls are left out of which means (item 17: `results.py:197`, `report/__init__.py:148`).
2. Count a judge failure as a failure, and say so in the report (item 18: `runner.py:152-153`).
3. Write each call to `calls.jsonl` as it finishes (item 22: `runner.py:162-164`).
4. Rewrite `main` as a short list of steps (item 1: `runner.py:94-183`).
5. Make the interpret instruction say what the checks refuse (item 16: `step.py:15`, `facts.py:211`).
6. Give integer tasks one rule for unparsed, unknown and failed replies (item 19: `score.py:80,93`).
7. Qualify or drop "Closest to the truth on every question" (item 20: `report/__init__.py:89`).
8. Require `repeats`, or refuse a run with one copy (item 21: `runner.py:113`).
9. Say each constant once (`"haiku"`, `"sonnet"`, `"right-answers"`, `"none"`) (item 4).
10. Rename one-letter names, the two `Comparison` classes, and the shadowed `chance`, `size`, `short` (item 2).
11. Remove duplicated selection and rendering code in `facts.py` and `interpret/step.py` (item 23).
12. Narrow `except Exception` in `interpret` to the model call (item 12: `runner.py:83`).
13. Move the prompt builders into named pure functions (item 5).
14. Move code out of `report/__init__.py`, and decide the report's values in a data shape (items 3, 6).
15. Make `settings.py` truly pure by raising errors that an effect module turns into exits (item 15).
16. Align the range defaults of scoring and chart (item 24); print the commit in the report (item 27); drop `dropped` (item 26).

### 2. What should change in the audit
1. Raise when `TRAIL.md` is missing, instead of using an empty string (`ask.py:17`, `findings.py:48`).
2. Normalise paths once, so the grouping in `report.py:65` agrees with the check in `findings.py:59`.
3. Convert `this.started` to ET explicitly, or print the zone it has (`report.py:42`).
4. Set a minimum length for a quotation (`findings.py:71`).
5. Nothing else I could demonstrate from the files. The audit's `run` and `report_data` are what I would copy.

### 3. Questions for the maintainer
1. Is the trial meant to become an operation shaped like the audit (`run(this) -> Succeeded`), or is it a command-line program?
2. Should a failed call on a right-or-wrong task be left out of the mean, as it is for a number task, or count as wrong?
3. Does `this.started` always hold Eastern Time?
4. Should an integer reply with no `ANSWER:` line count as "not wrong" (`score.py:80`)?
5. Is a trial without `repeats` meant to run one copy?
6. Is the subprocess at `runner.py:48` there so that the report always runs the current code, or only so that a raise leaves no report?
7. Is there a rule that a dictionary in code carries a comment, or are the "local lookup table" comments leftovers?
8. May `Shape` and `@dataclass` records live side by side, and if so, when is each used?
9. Should the check that refuses a model reply have one result type across operations (`str | None` or `Accepted|Rejected`)?
10. Do you want the two old `trial.yaml` files edited so that `dropped` can go?
11. Should the audit's check in code limit findings and `clean` to the scope named in `instruction.md`?
12. Is the model's reply kept in the run's record when the audit's check refuses it, as `report.md.j2:5` says the answer is kept?

## Files opened
/tmp/p2/ops/audit/__init__.py, run.py, ask.py, findings.py, report.py, report.md.j2, instruction.md.
/tmp/p2/ops/trial/__init__.py, __main__.py, dry.py, finish.py, results.py, run_folder.py, runner.py, score.py, settings.py, unfinished.py, interpret/__init__.py, interpret/facts.py, interpret/instruction.md, interpret/shapes.py, interpret/step.py, judge/__init__.py, judge/instruction.md, judge/step.py, report/__init__.py, report/__main__.py, solve/__init__.py, solve/instruction.md, solve/step.py.
(Also ran `git ls-files` and `wc -c` for the lists and sizes; the first, over-long listing was truncated and I re-read the parts it cut off.)
