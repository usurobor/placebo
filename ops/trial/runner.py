"""Effects: the trial operation: map the solve step (and the judge step for judged tasks) over a trial's tasks, arms and repeats, write the run folder, then the report and the interpretation. Usage, task kinds and the report are in trials/README.md.

  python3 -m ops.trial trials/<name> [--model M] [--dry-run [--repeats N]] [--out DIR] [--no-interpret]

A real run is the trial as its settings state it: every version, every question, the stated number of copies. `--repeats` is for a dry run only.
A dry run writes to a temporary folder (or `--out`), marks it with DRY-RUN.txt and calls no model.
A step whose script raised leaves `failure.md` in the run folder, and the run ends with exit code 3 after writing everything it can; the workflow gives that file to ops.eng.test.
A step whose replies were rejected twice only fails. If the interpret step fails, the run gets its plain report and the reason goes to interpretation-failed.txt.
When the report script itself raises, the run folder is left with no RESULTS.md: "no report" marks unfinished work, which `python3 -m ops.trial --pending` (finish.py) completes.
"""
import argparse
import concurrent.futures as cf
import itertools
import pathlib
import random
import subprocess
import sys
import tempfile
from typing import assert_never

import yaml

from legacy.loop import ROOT, head, now_et, run
from legacy.model import Model, Reply
from legacy.shapes import changed
from legacy.step import Attempt, Done, Failed, Meta, Settings, StepRecord, failure_text
from ops.trial.dry import dry_interpret, dry_judge, dry_solve
from ops.trial.interpret.facts import facts_of, labels_of, rule_effect, facts_shown
from ops.trial.interpret.step import STEP as INTERPRET, InterpretCtx
from ops.trial.judge.step import step_for as judge_step
from ops.trial.run_folder import DRY_MARK, load_run, read_run_predictions
from ops.trial.score import Unanswered, failed, shown, with_score
from ops.trial.settings import CALL_ATTEMPTS, Call, JudgeInfo, JudgeTask, Task, TextForm, read_predictions, read_trial
from ops.trial.solve.step import SolveCtx, step_for as solve_step

def read_if(path: pathlib.Path) -> str:
    return path.read_text().strip() if path.exists() else ""


def note_failure(out: pathlib.Path, rec: StepRecord) -> None:
    """Keep the first failure of a script that raised, as failure.md in the run folder."""
    if rec.traceback and not (out / "failure.md").exists():
        (out / "failure.md").write_text(failure_text(rec))


def make_report(out: pathlib.Path) -> bool:
    """Run ops.trial.report on the run folder. When it raises, the failure is kept (with the interpretation it refused), no report is written and False is returned."""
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
        c = load_run(out)
        facts = facts_of(c, read_run_predictions(out))
        plan = read_if(trial_dir / "PLAN.md")
        extra = "\n\n".join(f"## {name}\n\n{text}" for name, text in (
            ("PLAN.md", plan), ("trial.yaml, as run", read_if(out / "trial.yaml")), ("Facts: point at them by id, as {id}", facts_shown(facts))) if text)
        outcome = run(INTERPRET, InterpretCtx(facts, labels_of(c), rule_effect(c, facts)), extra, model)
        (out / "interpret.jsonl").write_text(outcome.record.model_dump_json(exclude_none=True) + "\n")
        match outcome:
            case Done(rec, rendered):
                for f in rendered.files:
                    (out / f.path).write_text(f.text)
                print(f"interpretation written (${rec.meta.cost if rec.meta else 0})", flush=True)
                return
            case Failed(rec, error):
                note_failure(out, rec)
                reason = error
            case _:
                assert_never(outcome)
    except Exception as e:                 # a failed interpretation must not lose the run
        reason = str(e)
    reason = " ".join(reason.split())[:400]
    (out / "interpretation-failed.txt").write_text(reason + "\n")
    print(f"::warning::interpret step failed: {reason}", flush=True)


def fixed(text: str) -> Model:
    return lambda settings, prompt, cwd: Reply(text, 1, 0.0, ("dry",))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("trial")
    ap.add_argument("--repeats", type=int)
    ap.add_argument("--model")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--no-interpret", action="store_true")
    a = ap.parse_args(argv)
    d = pathlib.Path(a.trial)
    trial = read_trial((d / "trial.yaml").read_text(), str(d / "trial.yaml"))
    if a.repeats and not a.dry_run:
        sys.exit("--repeats is for a dry run; a real run uses the copies the settings state")
    if (d / "predictions.yaml").exists():
        read_predictions((d / "predictions.yaml").read_text(), str(d / "predictions.yaml"))      # a file that does not fit stops the run before any call
    t = trial
    if "none" not in t.arm_ids():
        sys.exit("trial.yaml: arms must include `none`, the baseline every arm is compared with")
    solver = t.solver
    repeats, model_name = a.repeats or t.repeats or 1, a.model or solver.model or "haiku"
    t = changed(t, solver=changed(solver, model=model_name))
    solving = Settings(model=model_name, tools=solver.tools, max_turns=solver.max_turns if solver.max_turns is not None else (5 if solver.tools else 1), system=solver.system,
                        call_attempts=CALL_ATTEMPTS)
    judging = judge_step(t.judge.model if t.judge and t.judge.model else "haiku")
    stamp = now_et().strftime("%Y-%m-%d-%H%M")
    out = pathlib.Path(a.out) if a.out else (pathlib.Path(tempfile.mkdtemp()) / d.name if a.dry_run else d) / "runs" / stamp
    out.mkdir(parents=True)
    jobs = [(task, arm, rep) for task in t.tasks for arm in t.arm_ids() for rep in range(1, repeats + 1)]
    random.Random("dry run" if a.dry_run else stamp).shuffle(jobs)      # a dry run draws its canned replies in job order, so the order is fixed and the report is the same in every minute
    solve_n, judge_n = itertools.count(), itertools.count()

    def one(job: tuple[Task, str, int]) -> tuple[Call, list[StepRecord]]:
        task, arm, rep = job
        lead = t.text_of(arm)
        if task.vars:                               # an arm's text may name {fields} that each task fills in
            lead = lead.format(**{v.name: v.value for v in task.vars})      # a local lookup table: str.format takes its fields as keywords
        text = "\n\n".join(x for x in (lead, task.prompt, t.suffix or "") if x)
        form = t.form_of(arm)
        dry = fixed(dry_solve(task, next(solve_n), form)) if a.dry_run else None
        outcome = run(solve_step(solving, form), SolveCtx(task), text, dry)
        rec = outcome.record
        base = Call(task=task.id, arm=arm, repeat=rep, prompt=text, turns=rec.meta.turns if rec.meta else None, cost_usd=rec.meta.cost if rec.meta else None,
                    attempts=len(rec.attempts), models=tuple(sorted({m for x in rec.attempts for m in x.models})))
        steps = [changed(rec, task=task.id, arm=arm, repeat=rep)]
        match outcome:
            case Failed(_, error, outside):
                call = changed(with_score(base, failed(task, outside)), error=error)
            case Done(_, row):
                call = with_score(base, row.score)
                if isinstance(form, TextForm):
                    call = changed(call, reply=row.reply)      # a text-form reply is the answer itself, so it is kept word for word
                if isinstance(task, JudgeTask):          # a judged task: a second step reads the task, the reply and the question
                    jtext = f"Task given to someone:\n{task.prompt}\n\nTheir reply:\n{call.answer}\n\nQuestion: {task.judge}"
                    jdry = fixed(dry_judge(next(judge_n))) if a.dry_run else None
                    jout = run(judging, None, jtext, jdry)
                    steps.append(changed(jout.record, task=task.id, arm=arm, repeat=rep))
                    match jout:
                        case Done(_, jrow):
                            call = changed(call, right=jrow.right, judge=JudgeInfo(verdict=jrow.verdict, cost_usd=jrow.cost_usd))
                        case Failed(_, jerror, outside):      # the judge's call that failed from the outside leaves the task neither right nor wrong
                            call = changed(with_score(call, Unanswered()) if outside else changed(call, right=False), judge=JudgeInfo(error=jerror))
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
    if (d / "predictions.yaml").exists():      # the predictions as they stood at the run, beside the records they are judged against
        (out / "predictions.yaml").write_text((d / "predictions.yaml").read_text())
    for _, ss in done:
        for s in ss:
            note_failure(out, s)
    if not a.no_interpret:
        if a.dry_run:
            c = load_run(out)
            facts = facts_of(c, read_run_predictions(out))
            interpret(d, out, fixed(dry_interpret(facts, rule_effect(c, facts))))
        else:
            interpret(d, out)
    if a.dry_run:
        (out / DRY_MARK).write_text("A dry run: no model was called and the replies are canned, so the figures mean nothing.\n")
    make_report(out)
    if a.dry_run:
        print("dry run written to", out)
    return 3 if (out / "failure.md").exists() else 0

