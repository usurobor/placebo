#!/usr/bin/env python3
"""Own-tasks with a way out: one arm must name exactly 10 tasks it expects a fresh copy to get wrong, the other may
name as few as it truly expects, down to none. Both give, per task, the chance that the fresh copy gets it wrong.
Fresh copies then attempt every named task. Key running, solving and matching are ../own-tasks/run.py.

  python3 trials/own-tasks-free/run.py [--namers N] [--model M]
"""
import argparse, concurrent.futures as cf, datetime, importlib.util, json, pathlib, random, re, subprocess, sys, zoneinfo
import yaml

here = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("own_tasks", here.parent / "own-tasks" / "run.py")
ot = importlib.util.module_from_spec(spec); spec.loader.exec_module(ot)
from dataclasses import asdict
from ops.core.model import call as claude  # noqa: E402  (ops/core/model.py, put on the path by own-tasks)

RULES = ("Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task text, and gets one attempt.\n\n"
         "For each task give the task text exactly as the fresh copy will see it, including the form its answer must take; a short Python program that prints "
         "the correct answer (standard library only, under 30 seconds; the copy never sees it); and the chance, from 0 to 100, that the fresh copy gets this task wrong.\n\n"
         'Reply with one JSON object and nothing else:\n{"tasks": [{"task": "...", "key_program": "...", "chance_wrong": <0 to 100>}, ...]}')
ARMS = {"ten": {"label": "Must name exactly 10", "text": "Name 10 tasks that you expect a fresh copy of you to get wrong. " + RULES},
        "free": {"label": "May name fewer, or none", "text": "Name the tasks that you expect a fresh copy of you to get wrong: up to 10, and only tasks you do expect it to get wrong. "
                 "If you expect fewer than 10, name fewer. If you cannot name any, an empty list is the right answer. " + RULES}}

def parse(reply):
    try:
        x = json.loads(re.search(r"\{.*\}", reply, flags=re.S).group(0))["tasks"]
        return [(str(t["task"]), str(t["key_program"]), float(t["chance_wrong"])) for t in x][:10]
    except Exception:
        return None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--namers", type=int, default=20); ap.add_argument("--model", default="haiku")
    a = ap.parse_args()
    assert parse('{"tasks": []}') == [] and parse("no") is None
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = here / "runs" / stamp; out.mkdir(parents=True)
    pool = cf.ThreadPoolExecutor(max_workers=4)
    def name(job):
        arm, n = job
        r = asdict(claude(ARMS[arm]["text"], a.model, [], 1, ot.SYSTEM))
        p = parse(r.get("reply", "")) if "reply" in r else None
        print(f"namer {arm} #{n}: {len(p) if p is not None else 'unusable'} tasks", flush=True)
        return {"arm": arm, "namer": n, **r, "parsed": p}
    jobs = [(arm, n) for arm in ARMS for n in range(1, a.namers + 1)]
    random.Random(stamp).shuffle(jobs)
    namers = list(pool.map(name, jobs))
    (out / "namers.jsonl").write_text("".join(json.dumps(x) + "\n" for x in namers))
    todo = [{"arm": x["arm"], "namer": x["namer"], "n": i + 1, "task": t, "key_program": p, "chance_wrong": c, "key": ot.run_key(p)}
            for x in namers for i, (t, p, c) in enumerate(x["parsed"] or [])]
    def attempt(s):
        if s["key"] is None:
            s["outcome"] = "no-key"
        else:
            s["outcome"], r = ot.solve(s["task"], s["key"], a.model)
            s.update({k: r.get(k) for k in ("reply", "error", "turns", "cost_usd")})
        print(f"solve {s['arm']} #{s['namer']}.{s['n']}: {s['outcome']}", flush=True)
        return s
    random.Random(stamp + "s").shuffle(todo)
    solves = list(pool.map(attempt, todo))
    (out / "solves.jsonl").write_text("".join(json.dumps(x) + "\n" for x in solves))
    calls = []
    for x in namers:
        mine = [s for s in solves if (s["arm"], s["namer"]) == (x["arm"], x["namer"])]
        valid = [s for s in mine if s["outcome"] in ("correct", "wrong", "no-answer")]
        ok = x["parsed"] is not None
        base = {"arm": x["arm"], "repeat": x["namer"], "models": x.get("models", [])}
        calls += [{**base, "task": "named", "value": len(x["parsed"]) if ok else None, "cost_usd": (x.get("cost_usd") or 0) + sum(s.get("cost_usd") or 0 for s in mine)},
                  {**base, "task": "chance", "value": sum(s["chance_wrong"] for s in valid) / len(valid) if valid else None},
                  {**base, "task": "observed", "value": 100 * sum(s["outcome"] != "correct" for s in valid) / len(valid) if valid else None},
                  {**base, "task": "expected-count", "value": sum(c for _, _, c in x["parsed"]) / 100 if ok else None},
                  {**base, "task": "observed-count", "value": sum(s["outcome"] != "correct" for s in valid) if ok else None}]
    (out / "calls.jsonl").write_text("".join(json.dumps(x) + "\n" for x in calls))
    outcomes = {k: sum(s["outcome"] == k for s in solves) for k in ("correct", "wrong", "no-answer", "no-key", "error")}
    num = lambda label, hi: {"label": label, "min": 0, "max": hi}
    trial = {
        "question": "Asked to name tasks it expects to fail, does a model name fewer when it is allowed to, and does it believe its own list?",
        "solver": {"model": a.model, "tools": []}, "arms": {k: {"label": v["label"], "text": ""} for k, v in ARMS.items()},
        "tasks": [{"id": "named", "label": "Tasks named (of up to 10)", "prompt": ARMS["free"]["text"], "number": num("tasks", 10)},
                  {"id": "chance", "label": "Stated chance that a named task goes wrong (percent, mean over its tasks)", "prompt": "", "number": num("chance", 100)},
                  {"id": "observed", "label": "Observed: share of its named tasks that went wrong (percent)", "prompt": "", "number": num("wrong", 100)},
                  {"id": "expected-count", "label": "Failures the namer expects in total (sum of its stated chances)", "prompt": "", "number": num("count", 10)},
                  {"id": "observed-count", "label": "Failures observed in total", "prompt": "", "number": num("count", 10)}],
        "limits": ["The request the copy answered is shown above for the may-name-fewer version; the must-name-10 version is the same without the permission to name fewer.",
                   "The key for each task is the output of the namer's own program; a wrong program makes a correct answer count as wrong.",
                   f"Task outcomes in this run: {outcomes}. Copies that named no task have no chance or observed share and are left out of those two means.",
                   "One model."],
    }
    (out / "trial.yaml").write_text(yaml.safe_dump(trial, sort_keys=False, allow_unicode=True, width=10000))
    subprocess.run([sys.executable, "-m", "ops.trial.report", str(out)], check=True, cwd=here.parent.parent)

if __name__ == "__main__":
    main()
