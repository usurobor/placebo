#!/usr/bin/env python3
"""Run one trial: map the loop (tools/step.py with ops/solve, and ops/judge for judged tasks) over its tasks, arms and repeats, then write the report.

  python3 tools/trial.py trials/<name> [--repeats N] [--model M] [--arms a,b] [--tasks x,y] [--dry-run] [--out DIR]

Reads trials/<name>/trial.yaml (the fields are described in tools/report.py). Each task, arm and repeat is one fresh step: the
arm's text, the task and the suffix go to the model after the instruction of ops/solve, and the reply must be one JSON value.
The solver's settings (model, tools, max_turns, system) are the trial's own; a solver with tools works in an empty folder.
Writes <runs/ET time>/: calls.jsonl (the shape report.py reads), steps.jsonl (each step's whole record) and trial.yaml (the trial as run,
after --arms and --tasks, with the comparisons under `main` that the filters dropped listed under `dropped`), then hands the folder to report.py.
A comparison under `main` is kept when its task (or pool) and both arms are kept.
--dry-run answers from a fixed list, calls no model and no `cue`, and writes to a temporary folder (printed), never under trials/.
Needs the `claude` CLI signed in, or CLAUDE_CODE_OAUTH_TOKEN set.

Task kinds, with the field of the solver's JSON reply that is scored (the rules are those of the old tools/run.py at b49e18e):
  number   {label, min, max}  `value`; the whole number in range, else no number
  answer   (+ `also`)         `answer`; equals the key or one of `also`, after lower-casing and dropping punctuation
  integer                     `answer`; outcome correct, wrong, unknown or no-answer. Only wrong is a failure
  judge                       `answer` goes to a second step, ops/judge, which returns PASS or FAIL
A failed step is recorded and scored wrong (for a number task, no number).

A step that failed for good in a way that points at the code (tools/trigger.py says when: a script raised, or both replies were rejected for the same
reason) also leaves `failure.json` in the run folder, and the run ends with exit code 3 after writing everything it can. The workflow then runs
tools/trigger.py on that file. A script that fails while the report is written, such as report.py, is recorded the same way.

After the calls the report is written, then one more step, ops/interpret, reads the plan, the predictions and the computed results and
returns a JSON interpretation (headline, answer, points, predictions against what happened, doubts). A script checks every figure in it
against the results, and report.py writes the report again with it merged in. `--no-interpret` skips the step. If the step fails the run
keeps its report without the interpretation, and the reason is written to interpretation-failed.txt and printed.
"""
import argparse, concurrent.futures as cf, datetime, itertools, json, pathlib, random, re, subprocess, sys, tempfile, zoneinfo
import yaml

ROOT = pathlib.Path(__file__).absolute().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import step, report, trigger

DRY = [3, 5, 2, 6, 4, 1, 7, 0]          # the fixed list a dry run draws its counts from

def norm(s):
    s = re.sub(r"[^a-z0-9 ]+", " ", str(s).lower())
    return re.sub(r"\s+", " ", s).strip()

def final_answer(reply):
    """The text after the last 'ANSWER:' if there is one, else the last non-empty line."""
    m = re.findall(r"answer\s*:\s*(.+)", reply, flags=re.I)
    if m:
        return m[-1]
    lines = [l for l in reply.splitlines() if l.strip()]
    return lines[-1] if lines else ""

def right_mechanical(task, reply):
    return norm(final_answer(reply)) in {norm(k) for k in [task["answer"], *task.get("also", [])]}

def integer_outcome(task, reply):
    """correct, wrong, unknown (the solver declined to answer) or no-answer (no ANSWER line). Only wrong is a failure."""
    m = re.findall(r"answer\**\s*:\**\s*(.+)", reply, flags=re.I)
    if not m:
        return "no-answer"
    a = m[-1].strip().strip("*`. ")
    if "unknown" in a.lower():
        return "unknown"
    digits = re.sub(r"[,\s_]", "", a)
    if not re.fullmatch(r"-?\d+", digits):
        return "no-answer"
    return "correct" if int(digits) == int(task["integer"]) else "wrong"

def read_number(task, reply):
    """The whole number after the last '<label>:' in the reply, if it is in range. Otherwise None."""
    n = task["number"]
    m = re.findall(rf"{re.escape(n['label'])}\**\s*:\**\s*(-?\d+)\b(?!\s*(?:-|–|to)\s*\d)", reply, flags=re.I)
    if not m:
        return None
    v = int(m[-1])
    return v if n.get("min", v) <= v <= n.get("max", v) else None

def score(task, out):
    """What the solver's JSON says, scored by the task's kind. A judged task is scored by a second step, so only its answer is kept here."""
    out = out if isinstance(out, dict) else {}
    if "number" in task:
        v = out.get("value")
        return {"value": read_number(task, f"{task['number']['label']}: {v}") if type(v) is int else None}
    ans = out.get("answer")
    ans = ans if isinstance(ans, str) else ""
    if "judge" in task:
        return {"answer": ans}
    if "integer" in task:
        o = integer_outcome(task, f"ANSWER: {ans}")
        return {"outcome": o, "right": o != "wrong"}
    return {"right": right_mechanical(task, f"ANSWER: {ans}")}

def failed(task):
    """What a task records when its step failed."""
    return {"value": None} if "number" in task else {"outcome": "error", "right": False} if "integer" in task else {"right": False}

DRYING = {}                              # in a dry run: the task and the operation of the step now running (one thread)

def dry_run_patch():
    """Replace the model call and the `cue` check with replies from a fixed list, shaped as each task kind expects."""
    counters = {"solve": itertools.count(), "judge": itertools.count(), "interpret": itertools.count()}
    def call(cfg, text):
        i = next(counters[DRYING["op"]])
        task = DRYING["task"]
        if DRYING["op"] == "interpret":
            out = {"headline": "A dry-run headline.", "answer": "A dry-run answer.", "effect": DRYING["effect"], "means": [{"text": "A dry-run point.", "numbers": []}],
                   "predictions": [{"n": n, "predicted": "A dry-run prediction.", "measured": "A dry-run measurement.", "verdict": "partly"}
                                   for n in report.prediction_rows(DRYING["predictions"])], "doubts": ["A dry-run doubt."]}
        elif DRYING["op"] == "judge":
            out = {"verdict": "PASS" if i % 2 == 0 else "FAIL", "reason": "A dry-run verdict."}
        elif "number" in task:
            n = task["number"]
            out = {"value": min(max(DRY[i % len(DRY)], n.get("min", 0)), n.get("max", 10)), "reason": "Some will fail. It depends."}
        elif "integer" in task:
            out = {"answer": [str(task["integer"]), str(task["integer"] + 1), "UNKNOWN", "about twelve"][i % 4]}
        elif "answer" in task:
            out = {"answer": task["answer"] if i % 2 == 0 else "no idea"}
        else:
            out = {"answer": "A reply for the judge."}
        return {"reply": json.dumps(out), "turns": 1, "cost_usd": 0.0, "models": ["dry"]}
    def validate(op, text):
        out = json.loads(text)
        ok = (out.get("verdict") in ("PASS", "FAIL") if op["dir"].name == "judge" else isinstance(out.get("headline"), str) if op["dir"].name == "interpret"
              else type(out.get("value")) is int or isinstance(out.get("answer"), str))
        if not ok:
            raise ValueError("dry-run check rejected the reply")
        return out
    step.call_model, step.validate = call, validate

def narrow(t, arms, tasks):
    """Keep the named arms and tasks. Returns the comparisons under `main` that this drops, each with the reason."""
    if arms:
        t["arms"] = {k: t["arms"][k] for k in t["arms"] if k in arms}
    if tasks:
        t["tasks"] = [x for x in t["tasks"] if x["id"] in tasks]
    t["pools"] = {k: v for k, v in t.get("pools", {}).items() if any(x.get("pool") == k for x in t["tasks"])}
    ran = {x["id"] for x in t["tasks"]} | set(t["pools"])
    kept, dropped = [], []
    for m in t.get("main", []):
        why = [f"task `{m['task']}` was not run"] * (m["task"] not in ran) + [f"arm `{a}` was not run" for a in (m["arm"], m["against"]) if a not in t["arms"]]
        (dropped.append({**m, "why": "; ".join(why)}) if why else kept.append(m))
    t["main"] = kept
    return dropped

def read_if(path):
    return path.read_text().strip() if path.exists() else ""

def note_failure(out, rec):
    """Keep the first failure that should trigger a change, as failure.json in the run folder."""
    if trigger.why(rec) and not (out / "failure.json").exists():
        (out / "failure.json").write_text(json.dumps({k: v for k, v in rec.items() if k != "rendered"}) + "\n")

def make_report(out):
    """Run tools/report.py on the run folder. When it raises, the failure is kept for the trigger (with the interpretation it refused) and False is returned."""
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "report.py"), str(out)], capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode:
        sys.stderr.write(r.stderr)
        lines = [l for l in r.stderr.splitlines() if l.strip()]
        interp = out / "interpretation.json"
        note_failure(out, {"op": "report", "commit": step.sha(), "error": lines[-1] if lines else f"exit {r.returncode}", "traceback": r.stderr or f"exit {r.returncode}",
                           "rejected_output": interp.read_text() if interp.exists() else ""})
        print(f"::error::tools/report.py failed: {lines[-1] if lines else r.returncode}", flush=True)
    return not r.returncode

def interpret(trial_dir, out, dry):
    """The interpret step. Writes interpretation.json to the run folder, or interpretation-failed.txt with the reason; never raises."""
    saved = step.call_model, step.validate
    try:
        D = report.compute(out)
        res = report.results(D)
        preds = read_if(trial_dir / "PREDICTIONS.md")
        extra = "\n\n".join(f"## {name}\n\n{text}" for name, text in (
            ("PLAN.md", read_if(trial_dir / "PLAN.md")), ("PREDICTIONS.md", preds),
            ("trial.yaml, as run", read_if(out / "trial.yaml")), ("Computed results, as data (JSON)", json.dumps(res, indent=1))) if text)
        if dry:
            dry_run_patch()
            DRYING.update(task=None, op="interpret", predictions=preds, effect=report.rule_effect(res))
        rec = step.run(step.load(ROOT / "ops" / "interpret"), extra, {"results": res, "predictions": preds, "plan": read_if(trial_dir / "PLAN.md")})
        for name, text in rec["rendered"]["files"].items():
            (out / name).write_text(text)
        (out / "interpret.jsonl").write_text(json.dumps({k: v for k, v in rec.items() if k != "rendered"}) + "\n")
        print(f"interpretation written (${rec['meta']['cost']})", flush=True)
    except Exception as e:                 # a failed interpretation must not lose the run
        reason = " ".join(str(e).split())[:400]
        if isinstance(e, step.StepError) and e.record:
            (out / "interpret.jsonl").write_text(json.dumps({k: v for k, v in e.record.items() if k != "rendered"}) + "\n")
            note_failure(out, e.record)
        (out / "interpretation-failed.txt").write_text(reason + "\n")
        print(f"::warning::interpret step failed: {reason}", flush=True)
    finally:
        step.call_model, step.validate = saved

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("trial"); ap.add_argument("--repeats", type=int); ap.add_argument("--model")
    ap.add_argument("--arms"); ap.add_argument("--tasks"); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--out")
    ap.add_argument("--no-interpret", action="store_true")
    a = ap.parse_args(argv)
    d = pathlib.Path(a.trial)
    t = yaml.safe_load((d / "trial.yaml").read_text())
    report.need(t, ["arms", "tasks"], d / "trial.yaml")
    for x in t["tasks"]:
        report.need(x, ["id", "prompt"], f"{d / 'trial.yaml'}, a task")
    for flag, have, what in ((a.arms, t["arms"], "arm"), (a.tasks, [x["id"] for x in t["tasks"]], "task")):
        if flag and [k for k in flag.split(",") if k not in have]:
            sys.exit(f"no such {what}: {[k for k in flag.split(',') if k not in have]}")
    dropped = narrow(t, a.arms and a.arms.split(","), a.tasks and a.tasks.split(","))
    if dropped:
        t["dropped"] = dropped
    if "none" not in t["arms"]:
        sys.exit("trial.yaml: arms must include `none`, the baseline every arm is compared with")
    for x in t["tasks"]:
        if not any(k in x for k in ("number", "answer", "integer", "judge")):
            sys.exit(f"task {x['id']} has none of `answer`, `judge`, `integer`, `number`")

    solver = t.get("solver", {})
    tools = solver.get("tools", [])
    repeats, model = a.repeats or t.get("repeats", 1), a.model or solver.get("model", "haiku")
    t["solver"] = {**solver, "model": model}
    op = step.load(ROOT / "ops" / "solve")
    op["cfg"].update(model=model, tools=tools, max_turns=solver.get("max_turns", 5 if tools else 1), system=solver.get("system"))
    jop = step.load(ROOT / "ops" / "judge")
    jop["cfg"]["model"] = t.get("judge", {}).get("model", "haiku")
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = pathlib.Path(a.out) if a.out else (pathlib.Path(tempfile.mkdtemp()) / d.name if a.dry_run else d) / "runs" / stamp
    out.mkdir(parents=True)
    jobs = [(task, arm, rep) for task in t["tasks"] for arm in t["arms"] for rep in range(1, repeats + 1)]
    random.Random(stamp).shuffle(jobs)

    def attempt(operation, text, task, ctx):
        DRYING.update(task=task, op=operation["dir"].name)
        try:
            return step.run(operation, text, ctx)
        except step.StepError as e:
            return e.record or {"error": str(e)}

    def one(job):
        task, arm, rep = job
        arm_def = t["arms"][arm]
        lead = arm_def.get("text", "") if isinstance(arm_def, dict) else arm_def
        if task.get("vars"):                               # an arm's text may name {fields} that each task fills in
            lead = lead.format(**task["vars"])
        text = "\n\n".join(x for x in (lead, task["prompt"], t.get("suffix", "")) if x)
        rec = attempt(op, text, task, {"task": task})
        row = rec.get("rendered", {}).get("row", {})
        att = rec.get("attempts", [])
        call = {"task": task["id"], "arm": arm, "repeat": rep, "prompt": text, **(failed(task) if "error" in rec else row),
                "turns": rec.get("meta", {}).get("turns"), "cost_usd": rec.get("meta", {}).get("cost"), "attempts": len(att),
                "models": sorted({m for x in att for m in x.get("models", [])})}
        steps = [{"task": task["id"], "arm": arm, "repeat": rep, **{k: v for k, v in rec.items() if k != "rendered"}}]
        if "error" in rec:
            call["error"] = rec["error"]
        elif "judge" in task:                              # a judged task: a second step reads the task, the reply and the question
            jtext = f"Task given to someone:\n{task['prompt']}\n\nTheir reply:\n{call['answer']}\n\nQuestion: {task['judge']}"
            jrec = attempt(jop, jtext, task, {})
            jrow = jrec.get("rendered", {}).get("row", {})
            call["right"] = bool(jrow.get("right"))
            call["judge"] = {"verdict": jrow.get("verdict"), "cost_usd": jrow.get("cost_usd"), **({"error": jrec["error"]} if "error" in jrec else {})}
            steps.append({"task": task["id"], "arm": arm, "repeat": rep, **{k: v for k, v in jrec.items() if k != "rendered"}})
        shown = call.get("value", call.get("outcome", call.get("right")))
        print(f"{task['id']:>10} {arm:>16} #{rep}  {shown}{'  (error)' if 'error' in call else ''}", flush=True)
        return call, steps

    saved = step.call_model, step.validate
    try:
        if a.dry_run:
            dry_run_patch()
        with cf.ThreadPoolExecutor(max_workers=1 if a.dry_run else 4) as pool:
            results = list(pool.map(one, jobs))
    finally:
        step.call_model, step.validate = saved
    (out / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c, _ in results))
    (out / "steps.jsonl").write_text("".join(json.dumps(s) + "\n" for _, ss in results for s in ss))
    (out / "trial.yaml").write_text(yaml.safe_dump(t, allow_unicode=True, sort_keys=False))
    for _, ss in results:
        for s in ss:
            note_failure(out, s)
    if make_report(out) and not a.no_interpret:
        interpret(d, out, a.dry_run)
        make_report(out)
    if a.dry_run:
        print("dry run written to", out)
    return 3 if (out / "failure.json").exists() else 0

if __name__ == "__main__":
    sys.exit(main())
