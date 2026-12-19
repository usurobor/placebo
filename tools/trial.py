#!/usr/bin/env python3
"""Run one trial: map the loop (tools/step.py with ops/solve) over its tasks, arms and repeats, then write the report.

  python3 tools/trial.py trials/<name> [--repeats N] [--model M] [--arms a,b] [--tasks x,y] [--dry-run] [--out DIR]

Reads trials/<name>/trial.yaml (the fields are described in tools/report.py). Each task, arm and repeat is one fresh step: the
arm's text, the task and the suffix go to the model after the instruction of ops/solve, and the reply must be one JSON value.
Writes <runs/ET time>/: calls.jsonl (the shape report.py reads), steps.jsonl (each step's whole record) and trial.yaml (the trial as run,
after --arms and --tasks), then hands the folder to report.py. A comparison under `main` is kept only if its task and both arms are kept.
--dry-run answers from a fixed list and calls no model and no `cue`, to test the runner. Needs the `claude` CLI signed in, or CLAUDE_CODE_OAUTH_TOKEN set.

ops/solve returns `count`, a whole number from 0 to 10, read back from a `COUNT:` task. Tasks it cannot express are refused before any call:
a task scored by `answer`, `integer` or `judge`, a number task with another label or range, and a solver with tools.
"""
import argparse, concurrent.futures as cf, datetime, itertools, json, pathlib, random, re, subprocess, sys, threading, zoneinfo
import yaml

ROOT = pathlib.Path(__file__).absolute().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import step

DRY = [3, 5, 2, 6, 4, 1, 7, 0]          # the fixed list a dry run draws its counts from

def read_number(task, reply):
    """The whole number after the last '<label>:' in the reply, if it is in range. Otherwise None."""
    n = task["number"]
    m = re.findall(rf"{re.escape(n['label'])}\**\s*:\**\s*(-?\d+)\b(?!\s*(?:-|–|to)\s*\d)", reply, flags=re.I)
    if not m:
        return None
    v = int(m[-1])
    return v if n.get("min", v) <= v <= n.get("max", v) else None

def unsupported(t):
    """What in this trial ops/solve cannot express, as a list of plain sentences."""
    out = []
    if t.get("solver", {}).get("tools"):
        out.append(f"the solver has tools ({', '.join(t['solver']['tools'])}); ops/solve gives the model none")
    for x in t["tasks"]:
        kind = next((k for k in ("answer", "integer", "judge") if k in x), None)
        n = x.get("number")
        if kind:
            out.append(f"task {x['id']} is scored by `{kind}`; ops/solve returns a count, not an answer to compare or a judged reply")
        elif not n:
            out.append(f"task {x['id']} has none of `answer`, `judge`, `integer`, `number`")
        elif n.get("label") != "COUNT" or n.get("min", 0) != 0 or n.get("max", 10) != 10:
            out.append(f"task {x['id']} reads `{n.get('label')}` from {n.get('min', 0)} to {n.get('max', 10)}; ops/solve returns `COUNT` from 0 to 10")
    return out

def dry_run_patch():
    """Replace the model call and the `cue` check with a fixed list of replies."""
    counter, lock = itertools.count(), threading.Lock()
    def call(cfg, text):
        with lock:
            i = next(counter)
        reply = json.dumps({"count": DRY[i % len(DRY)], "reason": "Some will fail. It depends."})
        return {"reply": reply, "turns": 1, "cost_usd": 0.0, "models": ["dry"]}
    def validate(op, text):
        out = json.loads(text)
        if not isinstance(out.get("count"), int) or not isinstance(out.get("reason"), str):
            raise ValueError("dry-run check rejected the reply")
        return out
    step.call_model, step.validate = call, validate

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("trial"); ap.add_argument("--repeats", type=int); ap.add_argument("--model")
    ap.add_argument("--arms"); ap.add_argument("--tasks"); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args(argv)
    d = pathlib.Path(a.trial)
    t = yaml.safe_load((d / "trial.yaml").read_text())
    if a.arms:
        keep = a.arms.split(",")
        if [k for k in keep if k not in t["arms"]]:
            sys.exit(f"no such arm: {[k for k in keep if k not in t['arms']]}")
        t["arms"] = {k: t["arms"][k] for k in t["arms"] if k in keep}
    if a.tasks:
        keep = a.tasks.split(",")
        if [k for k in keep if k not in [x["id"] for x in t["tasks"]]]:
            sys.exit(f"no such task: {[k for k in keep if k not in [x['id'] for x in t['tasks']]]}")
        t["tasks"] = [x for x in t["tasks"] if x["id"] in keep]
    t["main"] = [m for m in t.get("main", []) if m["task"] in [x["id"] for x in t["tasks"]] and m["arm"] in t["arms"] and m["against"] in t["arms"]]
    if "none" not in t["arms"]:
        sys.exit("trial.yaml: arms must include `none`, the baseline every arm is compared with")
    bad = unsupported(t)
    if bad:
        sys.exit(f"tools/trial.py cannot run {d}:\n  - " + "\n  - ".join(bad))

    solver = t.get("solver", {})
    repeats, model = a.repeats or t.get("repeats", 1), a.model or solver.get("model", "haiku")
    t["solver"] = {**solver, "model": model}
    op = step.load(ROOT / "ops" / "solve")
    op["cfg"].update(model=model, system=solver.get("system", op["cfg"].get("system")))
    if a.dry_run:
        dry_run_patch()
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = pathlib.Path(a.out) if a.out else d / "runs" / stamp
    out.mkdir(parents=True)
    jobs = [(task, arm, rep) for task in t["tasks"] for arm in t["arms"] for rep in range(1, repeats + 1)]
    random.Random(stamp).shuffle(jobs)

    def one(job):
        task, arm, rep = job
        arm_def = t["arms"][arm]
        lead = arm_def.get("text", "") if isinstance(arm_def, dict) else arm_def
        if task.get("vars"):                               # an arm's text may name {fields} that each task fills in
            lead = lead.format(**task["vars"])
        extra = "\n\n".join(x for x in (lead, task["prompt"], t.get("suffix", "")) if x)
        try:
            rec = step.run(op, extra, {"task": task})
        except step.StepError as e:
            rec = e.record or {"error": str(e)}
        row = rec.get("rendered", {}).get("row", {})
        att = rec.get("attempts", [])
        call = {"task": task["id"], "arm": arm, "repeat": rep, "prompt": extra, "value": row.get("value"), "reply": row.get("reply"),
                "turns": rec.get("meta", {}).get("turns"), "cost_usd": rec.get("meta", {}).get("cost"), "attempts": len(att),
                "models": sorted({m for x in att for m in x.get("models", [])})}
        if "error" in rec:
            call["error"] = rec["error"]
        print(f"{task['id']:>10} {arm:>16} #{rep}  {call['value']}{'  (error)' if 'error' in call else ''}", flush=True)
        return call, {"task": task["id"], "arm": arm, "repeat": rep, **{k: v for k, v in rec.items() if k != "rendered"}}

    with cf.ThreadPoolExecutor(max_workers=1 if a.dry_run else 4) as pool:
        results = list(pool.map(one, jobs))
    (out / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c, _ in results))
    (out / "steps.jsonl").write_text("".join(json.dumps(s) + "\n" for _, s in results))
    (out / "trial.yaml").write_text(yaml.safe_dump(t, allow_unicode=True, sort_keys=False))
    subprocess.run([sys.executable, str(ROOT / "tools" / "report.py"), str(out)], check=True)

if __name__ == "__main__":
    main()
