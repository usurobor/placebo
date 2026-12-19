"""The trial operation, as a function: map the loop (ops/trial/solve, and ops/trial/judge for judged tasks) over its tasks, arms and repeats, then write the report.

  python3 -m ops.trial trials/<name> [--repeats N] [--model M] [--arms a,b] [--tasks x,y] [--dry-run] [--out DIR] [--no-interpret]

Reads trials/<name>/trial.yaml (the fields are the classes of ops/trial/settings.py). Each task, arm and repeat is one fresh step: the
arm's text, the task and the suffix go to the model after the instruction of the solve step, and the reply must be one JSON value.
The solver's settings (model, tools, max_turns, system) are the trial's own; a solver with tools works in an empty folder.
Writes <runs/ET time>/: calls.jsonl (the shape report.py reads), steps.jsonl (each step's whole record) and trial.yaml (the trial as run,
after --arms and --tasks, with the comparisons under `main` that the filters dropped listed under `dropped`), then hands the folder to report.py.
A comparison under `main` is kept when its task (or pool) and both arms are kept.
--dry-run answers from a fixed list, calls no model, and writes to a temporary folder (printed), never under trials/.
Needs the `claude` CLI signed in, or CLAUDE_CODE_OAUTH_TOKEN set.

Task kinds, with the field of the solver's JSON reply that is scored (ops/trial/score.py):
  number   {label, min, max}  `value`; the whole number in range, else no number
  answer   (+ `also`)         `answer`; equals the key or one of `also`, after lower-casing and dropping punctuation
  integer                     `answer`; outcome correct, wrong, unknown or no-answer. Only wrong is a failure
  judge                       `answer` goes to a second step, the judge, which returns PASS or FAIL
A failed step is recorded and scored wrong (for a number task, no number).

A step whose script raised (the record has a `traceback`) also leaves `failure.md` in the run folder, and the run ends with exit code 3 after writing
everything it can. The workflow then gives that file to ops.core.reproduce. A script that fails while the report is written is recorded the same way.
A step whose replies were rejected twice only fails: the run is kept and the workflow ends red.

After the calls the report is written, then one more step, interpret, reads the plan, the predictions and the computed results and returns an
interpretation (headline, answer, points, predictions against what happened, doubts). A script checks every figure in it against the results, and
report.py writes the report again with it merged in. `--no-interpret` skips the step. If the step fails the run keeps its report without the
interpretation, and the reason is written to interpretation-failed.txt and printed.
"""
import argparse
import concurrent.futures as cf
import itertools
import json
import pathlib
import random
import subprocess
import sys
import tempfile
from typing import Callable, assert_never

import yaml

from ops.core.loop import ROOT, head, now_et, run
from ops.core.model import Model, Reply
from ops.core.operate import Files
from ops.core.step import Attempt, Done, Failed, Meta, Settings, StepRecord, failure_text
from ops.trial import report
from ops.trial.interpret.step import STEP as INTERPRET, InterpretCtx
from ops.trial.judge.step import step_for as judge_step
from ops.trial.results import prediction_rows, results, rule_effect
from ops.trial.score import IntegerScore, JudgedScore, NumberScore, RightScore, Score, failed
from ops.trial.settings import AnswerTask, Call, Dropped, IntegerTask, InterpretOutput, JudgeInfo, JudgeTask, NumberTask, Task, Trial, read_trial
from ops.trial.solve.step import SolveCtx, step_for as solve_step

DRY = [3, 5, 2, 6, 4, 1, 7, 0]          # the fixed list a dry run draws its counts from


def narrow(t: Trial, arms: list[str] | None, tasks: list[str] | None) -> tuple[Trial, tuple[Dropped, ...]]:
    """Keep the named arms and tasks. Returns the narrowed trial and the comparisons under `main` that this drops, each with the reason."""
    new_arms = tuple(a for a in t.arms if not arms or a.id in arms)
    new_tasks = tuple(x for x in t.tasks if x.id in tasks) if tasks else t.tasks
    pools = tuple(p for p in t.pools if any(x.pool == p.id for x in new_tasks))
    ran = {x.id for x in new_tasks} | {p.id for p in pools}
    kept, dropped = [], []
    for m in t.main:
        why = [f"task `{m.task}` was not run"] * (m.task not in ran) + [f"arm `{a}` was not run" for a in (m.arm, m.against) if a not in {x.id for x in new_arms}]
        (dropped.append(Dropped(task=m.task, arm=m.arm, against=m.against, why="; ".join(why))) if why else kept.append(m))
    return t.model_copy(update={"arms": new_arms, "tasks": new_tasks, "pools": pools, "main": tuple(kept)}), tuple(dropped)


def read_if(path: pathlib.Path) -> str:
    return path.read_text().strip() if path.exists() else ""


def note_failure(out: pathlib.Path, rec: StepRecord) -> None:
    """Keep the first failure of a script that raised, as failure.md in the run folder."""
    if rec.traceback and not (out / "failure.md").exists():
        (out / "failure.md").write_text(failure_text(rec))


def make_report(out: pathlib.Path) -> bool:
    """Run ops.trial.report on the run folder. When it raises, the failure is kept (with the interpretation it refused) and False is returned."""
    r = subprocess.run([sys.executable, "-m", "ops.trial.report", str(out)], capture_output=True, text=True, cwd=ROOT)
    sys.stdout.write(r.stdout)
    if r.returncode:
        sys.stderr.write(r.stderr)
        lines = [x for x in r.stderr.splitlines() if x.strip()]
        interp = out / "interpretation.json"
        error = lines[-1] if lines else f"exit {r.returncode}"
        note_failure(out, StepRecord(op="report", input="", attempts=(Attempt(reply=interp.read_text() if interp.exists() else ""),), error=error,
                                     traceback=r.stderr or f"exit {r.returncode}",
                                     meta=Meta(commit=head(ROOT), model="", turns=0, cost=0, attempts=0, when="")))
        print(f"::error::ops.trial.report failed: {error}", flush=True)
    return not r.returncode


def interpret(trial_dir: pathlib.Path, out: pathlib.Path, model: Model | None = None) -> None:
    """The interpret step. Writes interpretation.json to the run folder, or interpretation-failed.txt with the reason; never raises."""
    try:
        res = results(report.load_run(out))
        preds, plan = read_if(trial_dir / "PREDICTIONS.md"), read_if(trial_dir / "PLAN.md")
        extra = "\n\n".join(f"## {name}\n\n{text}" for name, text in (
            ("PLAN.md", plan), ("PREDICTIONS.md", preds), ("trial.yaml, as run", read_if(out / "trial.yaml")), ("Computed results, as data (JSON)", res.model_dump_json(indent=1))) if text)
        outcome = run(INTERPRET, InterpretCtx(res, preds, plan), extra, model)
        match outcome:
            case Done(rec, rendered):
                for f in rendered.files:
                    (out / f.path).write_text(f.text)
                (out / "interpret.jsonl").write_text(rec.model_dump_json(exclude_none=True) + "\n")
                print(f"interpretation written (${rec.meta.cost if rec.meta else 0})", flush=True)
            case Failed(rec, error):
                (out / "interpret.jsonl").write_text(rec.model_dump_json(exclude_none=True) + "\n")
                note_failure(out, rec)
                (out / "interpretation-failed.txt").write_text(" ".join(error.split())[:400] + "\n")
                print(f"::warning::interpret step failed: {' '.join(error.split())[:400]}", flush=True)
            case _:
                assert_never(outcome)
    except Exception as e:                 # a failed interpretation must not lose the run
        reason = " ".join(str(e).split())[:400]
        (out / "interpretation-failed.txt").write_text(reason + "\n")
        print(f"::warning::interpret step failed: {reason}", flush=True)


def fixed(text: str) -> Model:
    return lambda settings, prompt, cwd: Reply(text, 1, 0.0, ("dry",))


def dry_reply(op: str, task: Task | None, i: int, predictions: str, effect: str) -> str:
    """The reply a dry run gives, shaped as each task kind expects."""
    if op == "interpret":
        return json.dumps({"headline": "A dry-run headline.", "answer": "A dry-run answer.", "effect": effect, "means": [{"text": "A dry-run point.", "numbers": []}],
                           "predictions": [{"n": n, "predicted": "A dry-run prediction.", "measured": "A dry-run measurement.", "verdict": "partly"} for n in prediction_rows(predictions)],
                           "doubts": ["A dry-run doubt."]})
    if op == "judge":
        return json.dumps({"verdict": "PASS" if i % 2 == 0 else "FAIL", "reason": "A dry-run verdict."})
    match task:
        case NumberTask(number=n):
            return json.dumps({"value": min(max(DRY[i % len(DRY)], n.min if n.min is not None else 0), n.max if n.max is not None else 10), "reason": "Some will fail. It depends."})
        case IntegerTask(integer=k):
            return json.dumps({"answer": [str(k), str(k + 1), "UNKNOWN", "about twelve"][i % 4]})
        case AnswerTask(answer=a):
            return json.dumps({"answer": a if i % 2 == 0 else "no idea"})
        case JudgeTask() | None:
            return json.dumps({"answer": "A reply for the judge."})
        case _:
            assert_never(task)


def shown(c: Call) -> object:
    return c.value if c.value is not None else c.outcome if c.outcome is not None else c.right


def with_score(c: Call, s: Score) -> Call:
    match s:
        case NumberScore(value=v):
            return c.model_copy(update={"value": v})
        case RightScore(right=r):
            return c.model_copy(update={"right": r})
        case IntegerScore(outcome=o, right=r):
            return c.model_copy(update={"outcome": o, "right": r})
        case JudgedScore(answer=a):
            return c.model_copy(update={"answer": a})
        case _:
            assert_never(s)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("trial")
    ap.add_argument("--repeats", type=int)
    ap.add_argument("--model")
    ap.add_argument("--arms")
    ap.add_argument("--tasks")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--no-interpret", action="store_true")
    a = ap.parse_args(argv)
    d = pathlib.Path(a.trial)
    trial = read_trial((d / "trial.yaml").read_text(), str(d / "trial.yaml"))
    for flag, have, what in ((a.arms, trial.arm_ids(), "arm"), (a.tasks, [x.id for x in trial.tasks], "task")):
        if flag and [k for k in flag.split(",") if k not in have]:
            sys.exit(f"no such {what}: {[k for k in flag.split(',') if k not in have]}")
    t, dropped = narrow(trial, a.arms and a.arms.split(","), a.tasks and a.tasks.split(","))
    if dropped:
        t = t.model_copy(update={"dropped": dropped})
    if "none" not in t.arm_ids():
        sys.exit("trial.yaml: arms must include `none`, the baseline every arm is compared with")
    solver = t.solver
    repeats, model_name = a.repeats or t.repeats or 1, a.model or solver.model or "haiku"
    t = t.model_copy(update={"solver": solver.model_copy(update={"model": model_name})})
    solving = solve_step(Settings(model=model_name, tools=solver.tools, max_turns=solver.max_turns if solver.max_turns is not None else (5 if solver.tools else 1), system=solver.system))
    judging = judge_step(t.judge.model if t.judge and t.judge.model else "haiku")
    stamp = now_et().strftime("%Y-%m-%d-%H%M")
    out = pathlib.Path(a.out) if a.out else (pathlib.Path(tempfile.mkdtemp()) / d.name if a.dry_run else d) / "runs" / stamp
    out.mkdir(parents=True)
    jobs = [(task, arm, rep) for task in t.tasks for arm in t.arm_ids() for rep in range(1, repeats + 1)]
    random.Random(stamp).shuffle(jobs)
    counters = {k: itertools.count() for k in ("solve", "judge", "interpret")}

    def one(job: tuple[Task, str, int]) -> tuple[Call, list[StepRecord]]:
        task, arm, rep = job
        lead = t.text_of(arm)
        if task.vars:                               # an arm's text may name {fields} that each task fills in
            lead = lead.format(**{v.name: v.value for v in task.vars})      # a local lookup table: str.format takes its fields as keywords
        text = "\n\n".join(x for x in (lead, task.prompt, t.suffix or "") if x)
        dry = fixed(dry_reply("solve", task, next(counters["solve"]), "", "")) if a.dry_run else None
        outcome = run(solving, SolveCtx(task), text, dry)
        rec = outcome.record
        base = Call(task=task.id, arm=arm, repeat=rep, prompt=text, turns=rec.meta.turns if rec.meta else None, cost_usd=rec.meta.cost if rec.meta else None,
                    attempts=len(rec.attempts), models=tuple(sorted({m for x in rec.attempts for m in x.models})))
        steps = [rec.model_copy(update={"task": task.id, "arm": arm, "repeat": rep})]
        match outcome:
            case Failed(_, error):
                call = with_score(base, failed(task)).model_copy(update={"error": error})
            case Done(_, row):
                call = with_score(base, row.score)
                if isinstance(task, JudgeTask):          # a judged task: a second step reads the task, the reply and the question
                    jtext = f"Task given to someone:\n{task.prompt}\n\nTheir reply:\n{call.answer}\n\nQuestion: {task.judge}"
                    jdry = fixed(dry_reply("judge", None, next(counters["judge"]), "", "")) if a.dry_run else None
                    jout = run(judging, None, jtext, jdry)
                    steps.append(jout.record.model_copy(update={"task": task.id, "arm": arm, "repeat": rep}))
                    match jout:
                        case Done(_, jrow):
                            call = call.model_copy(update={"right": jrow.right, "judge": JudgeInfo(verdict=jrow.verdict, cost_usd=jrow.cost_usd)})
                        case Failed(_, jerror):
                            call = call.model_copy(update={"right": False, "judge": JudgeInfo(error=jerror)})
                        case _:
                            assert_never(jout)
            case _:
                assert_never(outcome)
        print(f"{task.id:>10} {arm:>16} #{rep}  {shown(call)}{'  (error)' if call.error else ''}", flush=True)
        return call, steps

    with cf.ThreadPoolExecutor(max_workers=1 if a.dry_run else 4) as pool:
        done = list(pool.map(one, jobs))
    (out / "calls.jsonl").write_text("".join(c.model_dump_json(exclude_none=True) + "\n" for c, _ in done))
    (out / "steps.jsonl").write_text("".join(s.model_dump_json(exclude_none=True) + "\n" for _, ss in done for s in ss))
    (out / "trial.yaml").write_text(yaml.safe_dump(t.model_dump(mode="json", exclude_none=True), allow_unicode=True, sort_keys=False))
    for _, ss in done:
        for s in ss:
            note_failure(out, s)
    if make_report(out) and not a.no_interpret:
        if a.dry_run:
            preds = read_if(d / "PREDICTIONS.md")
            effect = rule_effect(results(report.load_run(out)))
            interpret(d, out, fixed(dry_reply("interpret", None, 0, preds, effect)))
        else:
            interpret(d, out)
        make_report(out)
    if a.dry_run:
        print("dry run written to", out)
    return 3 if (out / "failure.md").exists() else 0

