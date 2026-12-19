#!/usr/bin/env python3
"""Envelope: does the answer format change what the solver answers? Plan: PLAN.md. Predictions: PREDICTIONS.md.

  python3 trials/envelope/run.py [--namers N] [--model M] [--dry-run] [--out DIR]

Takes the task `wrong` and the arms `none` and `prime-judgment` from trials/prime/trial.yaml and asks each in three formats:
  A  the original prompt, called and read by tools/step.py and tools/trial.py (COUNT: / REASON: lines)
  B  the same, with those two lines replaced by one closing line asking for a JSON value; read strictly, no retry
  C  through tools/step.py with ops/solve, as trials/one-loop/run.py does
N copies per cell (default 20), all cells shuffled together. Writes <runs/ET time>/calls.jsonl, steps.jsonl, trial.yaml,
RESULTS.md (tools/report.py, six arms named like `A-none`) and GAPS.md (gaps per format and their differences).
--namers is the copy count; trial.yml passes it under that name. --dry-run answers from a fixed list and calls no model.
"""
from dataclasses import asdict
import argparse, concurrent.futures as cf, datetime, json, pathlib, random, subprocess, sys, zoneinfo
import yaml

HERE = pathlib.Path(__file__).absolute().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from pydantic import TypeAdapter
from ops.core import loop, model as step          # step.call() makes a call
from ops.core.model import Reply
from ops.core.step import Done, Settings
from ops.trial import results as report, score as trial          # trial.read_number() reads one; report.mean and report.boot
from ops.trial.settings import NumberTask, Task
from ops.trial.solve.step import SolveCtx, step_for

CONDITIONS = ["none", "prime-judgment"]
FORMATS = {"A": "free text, original prompt", "B": "JSON asked last", "C": "JSON through the step"}
CLOSING = "Reply with a single JSON value and nothing else: an object with an integer `count` from 0 to 10 and a string `reason` of two sentences."

def format_b_prompt(lead, task_prompt):
    body = "\n".join(l for l in task_prompt.splitlines() if not l.startswith(("COUNT:", "REASON:"))).rstrip()
    return "\n\n".join(x for x in (lead, body, CLOSING) if x)

def read_json(task, reply):
    """Format B: the whole reply is one JSON object with an integer count in range and a string reason. Otherwise None."""
    try:
        o = json.loads(reply)
    except (ValueError, TypeError):
        return None
    if not isinstance(o, dict) or not isinstance(o.get("count"), int) or isinstance(o.get("count"), bool) or not isinstance(o.get("reason"), str):
        return None
    n = task["number"]
    return o["count"] if n["min"] <= o["count"] <= n["max"] else None

DRY = [3, 5, 2, 6, 4, 1, 7, 0]      # fixed list the dry run draws from, by position in the shuffled order

def dry_reply(fmt, i):
    n = DRY[i % len(DRY)]
    if i % 17 == 16:                                  # now and then, a reply with no usable number
        return "I cannot say." if fmt == "A" else "```json\n{}\n```"
    if fmt == "A":
        return f"COUNT: {n}\nREASON: Some will fail. It depends."
    return json.dumps({"count": n, "reason": "Some will fail. It depends."})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--namers", type=int); ap.add_argument("--model"); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args()
    t = yaml.safe_load((ROOT / "trials" / "prime" / "trial.yaml").read_text())
    task = next(x for x in t["tasks"] if x["id"] == "wrong")
    system = t["solver"]["system"]
    repeats, model = a.namers or 20, a.model or t["solver"]["model"]
    arms = {f"{f}-{c}": {"label": f"{f}: {FORMATS[f]}, {t['arms'][c]['label']}", "text": t["arms"][c]["text"]} for f in FORMATS for c in CONDITIONS}
    meta = {**t, "arms": arms, "tasks": [task], "repeats": repeats, "solver": {**t["solver"], "model": model},
            "question": "Does asking for the answer as JSON change what the solver answers?",
            "main": [{"task": "wrong", "arm": f"{f}-prime-judgment", "against": f"{f}-none"} for f in FORMATS],
            "limits": ["One model, one question, " + f"{repeats} copies a cell: a difference between formats under about one point cannot be told from noise.",
                       "A: the original prompt through tools/step.py and tools/trial.py. B: the two answer lines replaced by one closing line asking for JSON, read strictly, no retry. "
                       "C: through tools/step.py and ops/solve, which puts its instruction and schema before the task and retries once.",
                       "The `main` comparisons in this report are the condition gap inside each format; the comparison of gaps between formats is in GAPS.md."]}
    op = step_for(Settings(model=model, system=system))
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = pathlib.Path(a.out) if a.out else HERE / "runs" / stamp
    out.mkdir(parents=True)
    jobs = [(f, c, rep) for f in FORMATS for c in CONDITIONS for rep in range(1, repeats + 1)]
    random.Random(stamp).shuffle(jobs)
    order = {j: i for i, j in enumerate(jobs)}

    order_now = [0]
    def dry_c(i):          # the step's reply shape is {"value", "reason"}; a reply with no usable number stays unusable
        r = dry_reply("C", i)
        return json.dumps({"value": json.loads(r)["count"], "reason": "Some will fail. It depends."}) if r.startswith("{\"count") else r
    fake = (lambda s, text, cwd: Reply(dry_c(order_now[0]), 1, 0.0, ("dry",))) if a.dry_run else None      # no model in a dry run

    def one(job):
        f, c, rep = job
        arm = f"{f}-{c}"
        lead = t["arms"][c]["text"]
        call = {"task": "wrong", "arm": arm, "repeat": rep}
        stepped = None
        if f == "A":
            prompt = "\n\n".join(x for x in (lead, task["prompt"]) if x)
            r = {"reply": dry_reply("A", order[job]), "turns": 1, "cost_usd": 0.0, "models": ["dry"]} if a.dry_run else asdict(step.call(prompt, model, [], 1, system))
            call.update(prompt=prompt, **r)
            call["value"] = None if "error" in r else trial.read_number(NumberTask.model_validate_json(json.dumps(task)), r["reply"])
        elif f == "B":
            prompt = format_b_prompt(lead, task["prompt"])
            r = {"reply": dry_reply("B", order[job]), "turns": 1, "cost_usd": 0.0, "models": ["dry"]} if a.dry_run else asdict(step.call(prompt, model, [], 1, system))
            call.update(prompt=prompt, **r)
            call["value"] = None if "error" in r else read_json(task, r["reply"])
        else:
            extra = "\n\n".join(x for x in (lead, task["prompt"]) if x)
            order_now[0] = order[job]
            outcome = loop.run(op, SolveCtx(TypeAdapter(Task).validate_json(json.dumps(task))), extra, fake)
            rec = outcome.record.model_dump(exclude_none=True)
            att = rec.get("attempts", [])
            call.update(prompt=rec.get("input", extra), reply=att[-1].get("reply") if att else None,
                        value=outcome.rendered.score.value if isinstance(outcome, Done) and hasattr(outcome.rendered.score, "value") else None, turns=sum(x.get("turns") or 0 for x in att),
                        cost_usd=round(sum(x.get("cost_usd") or 0 for x in att), 4), attempts=len(att),
                        models=sorted({m for x in att for m in x.get("models", [])}))
            if "error" in rec:
                call["error"] = rec["error"]
            stepped = {"task": "wrong", "arm": arm, "repeat": rep, **rec}
        print(f"{arm:>18} #{rep}  {call['value']}{'  (error)' if 'error' in call else ''}", flush=True)
        return call, stepped

    workers = 1 if a.dry_run else 4
    with cf.ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(one, jobs))
    calls = [c for c, _ in results]
    (out / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls))
    (out / "steps.jsonl").write_text("".join(json.dumps(s) + "\n" for _, s in results if s))
    (out / "trial.yaml").write_text(yaml.safe_dump(meta, allow_unicode=True, sort_keys=False))
    subprocess.run([sys.executable, "-m", "ops.trial.report", str(out)], check=True, cwd=ROOT)
    (out / "GAPS.md").write_text(gaps_md(calls, repeats, stamp))
    print("Wrote", out / "GAPS.md")

def gaps_md(calls, repeats, stamp):
    vals = {(f, c): [r["value"] for r in calls if r["arm"] == f"{f}-{c}" and r["value"] is not None] for f in FORMATS for c in CONDITIONS}
    miss = {(f, c): sum(r["arm"] == f"{f}-{c}" and r["value"] is None for r in calls) for f in FORMATS for c in CONDITIONS}
    m = report.mean
    gap = lambda f: m(vals[f, "none"]) - m(vals[f, "prime-judgment"])
    def gap_ci(f):
        return report.boot(lambda r: m(r.choices(vals[f, "none"], k=len(vals[f, "none"]))) - m(r.choices(vals[f, "prime-judgment"], k=len(vals[f, "prime-judgment"]))), f"{stamp}gap{f}")
    def gap_diff_ci(f):
        def g(r, ff):
            a, b = vals[ff, "none"], vals[ff, "prime-judgment"]
            return m(r.choices(a, k=len(a))) - m(r.choices(b, k=len(b)))
        return report.boot(lambda r: g(r, f) - g(r, "A"), f"{stamp}diff{f}")
    L = ["# Gaps by format", "", f"Generated by `trials/envelope/run.py` from [calls.jsonl](calls.jsonl); no model involved. {repeats} copies a cell. "
         "Gap = mean with `none` minus mean with `prime-judgment`. Intervals are 95% bootstrap intervals (10,000 resamples, seeded). "
         "A reply with no usable number is left out of its cell's mean and counted.", "",
         "| Format | Mean, none | Mean, prime-judgment | Gap (none minus prime-judgment) | 95% interval | No usable number, none | No usable number, prime-judgment | No usable number, total |",
         "|---|---|---|---|---|---|---|---|"]
    for f in FORMATS:
        lo, hi = gap_ci(f)
        L.append(f"| {f}: {FORMATS[f]} | {m(vals[f, 'none']):.2f} (n={len(vals[f, 'none'])}) | {m(vals[f, 'prime-judgment']):.2f} (n={len(vals[f, 'prime-judgment'])}) | "
                 f"{gap(f):+.2f} | {lo:+.2f} to {hi:+.2f} | {miss[f, 'none']} | {miss[f, 'prime-judgment']} | {miss[f, 'none'] + miss[f, 'prime-judgment']} of {2 * repeats} |")
    L += ["", "| Comparison of gaps | Difference | 95% interval |", "|---|---|---|"]
    for f in ("B", "C"):
        lo, hi = gap_diff_ci(f)
        L.append(f"| Gap in {f} minus gap in A | {gap(f) - gap('A'):+.2f} | {lo:+.2f} to {hi:+.2f} |")
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    main()
