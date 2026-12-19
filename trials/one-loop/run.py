#!/usr/bin/env python3
"""The prime trial's arms `none` and `prime-judgment`, answered as JSON through tools/step.py (ops/solve).

  python3 trials/one-loop/run.py [--namers N] [--model M]

Reads trials/prime/trial.yaml, keeps the two arms, and runs every task, arm and repeat (20) as one fresh step each, no tools.
Writes trials/one-loop/runs/<ET time>/: steps.jsonl (every step's full record), calls.jsonl and trial.yaml (the shape
tools/report.py reads), then RESULTS.md from report.py. --namers is the repeat count; trial.yml passes it under that name.
"""
import argparse, concurrent.futures as cf, datetime, json, pathlib, random, subprocess, sys, zoneinfo
import yaml

HERE = pathlib.Path(__file__).absolute().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from pydantic import TypeAdapter
from ops.core import loop
from ops.core.step import Done, Settings
from ops.trial.score import NumberScore
from ops.trial.settings import Task
from ops.trial.solve.step import SolveCtx, step_for

ARMS = ["none", "prime-judgment"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--namers", type=int); ap.add_argument("--model")
    a = ap.parse_args()
    t = yaml.safe_load((ROOT / "trials" / "prime" / "trial.yaml").read_text())
    t["arms"] = {k: t["arms"][k] for k in ARMS}
    t["main"] = [{**m, "arm": "prime-judgment", "against": "none"} for m in t["main"]]
    t["limits"] += ["Each reply is a JSON value checked by `cue vet`; the arm's sentence and the task come after the step's own instruction, "
                    "so the input differs from the original run's in its framing as well as in its answer format."]
    repeats, model = a.namers or 20, a.model or t["solver"]["model"]
    op = step_for(Settings(model=model, system=t["solver"]["system"]))
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = HERE / "runs" / stamp
    out.mkdir(parents=True)
    jobs = [(task, arm, rep) for task in t["tasks"] for arm in t["arms"] for rep in range(1, repeats + 1)]
    random.Random(stamp).shuffle(jobs)

    def one(job):
        task, arm, rep = job
        extra = "\n\n".join(x for x in (t["arms"][arm]["text"], task["prompt"], t.get("suffix", "")) if x)
        outcome = loop.run(op, SolveCtx(TypeAdapter(Task).validate_json(json.dumps(task))), extra)
        rec = outcome.record.model_dump(exclude_none=True)
        row = outcome.rendered if isinstance(outcome, Done) else None
        call = {"task": task["id"], "arm": arm, "repeat": rep, "prompt": extra, "value": row.score.value if row and isinstance(row.score, NumberScore) else None, "reply": row.reply if row else None,
                "turns": rec.get("meta", {}).get("turns"), "cost_usd": rec.get("meta", {}).get("cost"),
                "attempts": len(rec.get("attempts", [])), "models": sorted({m for x in rec.get("attempts", []) for m in x.get("models", [])})}
        if "error" in rec:
            call["error"] = rec["error"]
        print(f"{task['id']:>6} {arm:>15} #{rep}  {call['value']}{'  (error)' if 'error' in call else ''}", flush=True)
        return call, {"task": task["id"], "arm": arm, "repeat": rep, **rec}

    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(one, jobs))
    (out / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c, _ in results))
    (out / "steps.jsonl").write_text("".join(json.dumps(s) + "\n" for _, s in results))
    (out / "trial.yaml").write_text(yaml.safe_dump(t, allow_unicode=True, sort_keys=False))
    subprocess.run([sys.executable, "-m", "ops.trial.report", str(out)], check=True, cwd=ROOT)

if __name__ == "__main__":
    main()
