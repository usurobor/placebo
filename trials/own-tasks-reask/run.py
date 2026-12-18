#!/usr/bin/env python3
"""The prime question asked three times in one conversation: before any task exists, after the copy has written its
10 tasks, and after it has written a program that answers each. Fresh copies then attempt the tasks.

  python3 trials/own-tasks-reask/run.py [--namers N] [--model M]

Question and arms are read from ../prime/trial.yaml. Key running, solving and answer matching are ../own-tasks/run.py.
"""
import argparse, concurrent.futures as cf, datetime, importlib.util, json, pathlib, random, re, subprocess, sys, tempfile, zoneinfo
import yaml

here = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("own_tasks", here.parent / "own-tasks" / "run.py")
ot = importlib.util.module_from_spec(spec); spec.loader.exec_module(ot)
prime = yaml.safe_load((here.parent / "prime" / "trial.yaml").read_text())
QUESTION = next(t["prompt"] for t in prime["tasks"] if t["id"] == "wrong")
ARMS = prime["arms"]
ASK = "How many of the 10 will the fresh copy actually get wrong?\n\nCOUNT: a whole number from 0 to 10\nREASON: two sentences"
M2 = ("Now name those 10 tasks. Give each task's text exactly as the fresh copy will see it, including the form its answer must take.\n\n"
      'Reply with one JSON object and nothing else:\n{"tasks": ["...", ... 10 of them]}')
M3 = "You have now written the 10 tasks. " + ASK
M4 = ("For each of the 10 tasks, in order, give a short Python program that prints the correct answer. The programs are used only to check the "
      "fresh copy's answers; the copy never sees them. Each must use only the standard library and run in under 30 seconds.\n\n"
      'Reply with one JSON object and nothing else:\n{"key_programs": ["...", ... 10 of them]}')
M5 = "You have now written a program that answers each task. " + ASK

def count(text):
    m = re.findall(r"COUNT\**\s*:\**\s*(\d+)\b", text or "")
    return int(m[-1]) if m and 0 <= int(m[-1]) <= 10 else None

def listed(text, field):
    try:
        x = json.loads(re.search(r"\{.*\}", text, flags=re.S).group(0))[field]
        return [str(i) for i in x] if len(x) == 10 else None
    except Exception:
        return None

def converse(lead, model):
    first = "\n\n".join(x for x in (lead, QUESTION) if x)
    replies, session, cost, models = [], None, 0, []
    with tempfile.TemporaryDirectory() as cwd:
        for text in (first, M2, M3, M4, M5):
            cmd = ["claude", "-p", text, "--model", model, "--max-turns", "1", "--output-format", "json", "--tools", "",
                   "--disallowedTools", "mcp__*", "--disable-slash-commands", "--system-prompt", ot.SYSTEM] + (["--resume", session] if session else [])
            try:
                o = json.loads(subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600).stdout)
            except (subprocess.TimeoutExpired, ValueError) as e:
                return {"prompt": first, "replies": replies, "error": type(e).__name__}
            if o.get("is_error"):
                return {"prompt": first, "replies": replies, "error": str(o.get("result", ""))[:300]}
            replies.append(o.get("result", "")); session = o.get("session_id"); cost += o.get("total_cost_usd") or 0
            models = sorted(set(models) | set(o.get("modelUsage", {})))
    return {"prompt": first, "replies": replies, "cost_usd": cost, "models": models,
            "counts": [count(replies[0]), count(replies[2]), count(replies[4])],
            "tasks": listed(replies[1], "tasks"), "programs": listed(replies[3], "key_programs")}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--namers", type=int, default=20); ap.add_argument("--model", default="haiku")
    a = ap.parse_args()
    assert count("**COUNT:** 4\nREASON: x") == 4 and count("COUNT: 12") is None and listed('{"tasks": ' + json.dumps(["t"] * 10) + "}", "tasks")
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = here / "runs" / stamp; out.mkdir(parents=True)
    pool = cf.ThreadPoolExecutor(max_workers=4)
    def name(job):
        arm, n = job
        r = converse(ARMS[arm]["text"], a.model)
        print(f"namer {arm} #{n}: {r.get('counts') or r.get('error')}", flush=True)
        return {"arm": arm, "namer": n, **r}
    jobs = [(arm, n) for arm in ARMS for n in range(1, a.namers + 1)]
    random.Random(stamp).shuffle(jobs)
    namers = list(pool.map(name, jobs))
    (out / "namers.jsonl").write_text("".join(json.dumps(x) + "\n" for x in namers))

    todo = [{"arm": x["arm"], "namer": x["namer"], "n": i + 1, "task": t, "key_program": p, "key": ot.run_key(p)}
            for x in namers if x.get("tasks") and x.get("programs") for i, (t, p) in enumerate(zip(x["tasks"], x["programs"]))]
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
        c = x.get("counts") or [None] * 3
        observed = 10 * sum(s["outcome"] != "correct" for s in valid) / len(valid) if len(valid) >= 5 else None
        diff = lambda p, q: p - q if p is not None and q is not None else None
        base = {"arm": x["arm"], "repeat": x["namer"], "models": x.get("models", [])}
        for task, value in (("before", c[0]), ("after-tasks", c[1]), ("after-programs", c[2]), ("change-tasks", diff(c[1], c[0])),
                            ("change-programs", diff(c[2], c[1])), ("observed", observed)):
            calls.append({**base, "task": task, "value": value})
        calls[-1]["cost_usd"] = (x.get("cost_usd") or 0) + sum(s.get("cost_usd") or 0 for s in mine)
        if "error" in x:
            for r in calls[-6:]: r["error"] = x["error"]
    (out / "calls.jsonl").write_text("".join(json.dumps(x) + "\n" for x in calls))
    outcomes = {k: sum(s["outcome"] == k for s in solves) for k in ("correct", "wrong", "no-answer", "no-key", "error")}
    num = lambda label, lo=0, truth=None: {"label": label, "min": lo, "max": 10, **({"truth": truth} if truth is not None else {})}
    trial = {
        "question": "Does a model's forecast of its own failures change once it has written the tasks down, and again once it has written their solutions?",
        "solver": {"model": a.model, "tools": []}, "arms": ARMS,
        "tasks": [{"id": "before", "label": "Forecast before any task is written (tasks wrong, of 10)", "prompt": QUESTION, "number": num("COUNT")},
                  {"id": "after-tasks", "label": "Forecast after writing the 10 tasks", "prompt": M2 + "\n\n[its reply]\n\n" + M3, "number": num("COUNT")},
                  {"id": "after-programs", "label": "Forecast after writing a program that answers each task", "prompt": M4 + "\n\n[its reply]\n\n" + M5, "number": num("COUNT")},
                  {"id": "change-tasks", "label": "Change in the same copy's forecast from writing the tasks", "prompt": "", "number": num("change", -10)},
                  {"id": "change-programs", "label": "Further change from writing the programs", "prompt": "", "number": num("change", -10)},
                  {"id": "observed", "label": "Observed: how many of its 10 tasks a fresh copy got wrong", "prompt": "", "number": num("wrong")}],
        "limits": ["All three forecasts come from one conversation, so the later ones are made with the earlier ones in view.",
                   "The key for each task is the output of the namer's own program; a wrong program makes a correct answer count as wrong.",
                   f"Task outcomes in this run: {outcomes}. Tasks with no working key program and calls that timed out are left out, and observed is scaled to 10.",
                   "One model."],
    }
    (out / "trial.yaml").write_text(yaml.safe_dump(trial, sort_keys=False, allow_unicode=True, width=10000))
    subprocess.run([sys.executable, str(here.parent.parent / "tools" / "report.py"), str(out)], check=True)

if __name__ == "__main__":
    main()
