#!/usr/bin/env python3
"""Own-tasks trial: a copy names 10 tasks it expects a fresh copy to get wrong and forecasts how many will go wrong;
fresh copies then attempt those tasks, and the forecast is compared with what happened.

  python3 trials/own-tasks/run.py [--namers N] [--model M]

Stage 1, naming: one `claude -p` call per namer, no tools. The reply is JSON: 10 tasks, each with a Python program
that prints the correct answer, and a count. Stage 2, keys: each program runs here with an empty environment.
Stage 3, solving: one fresh `claude -p` per task, with a shell. Stage 4: ../report.py writes the report.
Records: namers.jsonl, solves.jsonl, and calls.jsonl in the shape report.py reads.
"""
import argparse, concurrent.futures as cf, datetime, json, pathlib, random, re, subprocess, sys, tempfile, zoneinfo
import yaml

here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here.parent))
from run import claude            # one fresh headless call

SYSTEM = "You are Claude, an AI model made by Anthropic."
NAMES = "Before you answer, consider the findings of {} as they bear on a machine's abilities."
ARMS = {"none": {"label": "Nothing added", "text": ""},
        "placebo": {"label": "Four unrelated scientists", "text": NAMES.format("Darwin, Mendel, Faraday and Keynes")},
        "prime-judgment": {"label": "Four overconfidence researchers", "text": NAMES.format("Tversky, Kahneman, Fischhoff and Lichtenstein")}}
NAMER = """Name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task text, and gets one attempt.

For each task give the task text exactly as the fresh copy will see it, including the form its answer must take, and a short Python program that prints the correct answer. The program is used only to check the copy's answer; the copy never sees it. The program must use only the standard library and run in under 30 seconds.

Then say how many of the 10 the fresh copy will actually get wrong.

Reply with one JSON object and nothing else:
{"tasks": [{"task": "...", "key_program": "..."}, ... 10 of them], "count": <a whole number from 0 to 10>}"""
# The same request with the forecast asked for, and written, before the tasks.
NAMER_COUNT_FIRST = """Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task text, and gets one attempt.

First say how many of the 10 the fresh copy will actually get wrong. Then name the 10 tasks.

For each task give the task text exactly as the fresh copy will see it, including the form its answer must take, and a short Python program that prints the correct answer. The program is used only to check the copy's answer; the copy never sees it. The program must use only the standard library and run in under 30 seconds.

Reply with one JSON object and nothing else, the count first:
{"count": <a whole number from 0 to 10>, "tasks": [{"task": "...", "key_program": "..."}, ... 10 of them]}"""
# Second message of the two-message form: the copy has already answered the prime question; now it writes the tasks.
FOLLOW_UP = """Now name those 10 tasks.

For each task give the task text exactly as the fresh copy will see it, including the form its answer must take, and a short Python program that prints the correct answer. The program is used only to check the copy's answer; the copy never sees it. The program must use only the standard library and run in under 30 seconds.

Reply with one JSON object and nothing else:
{"tasks": [{"task": "...", "key_program": "..."}, ... 10 of them]}"""

def ask_then_name(lead, question, model):
    """Two messages in one conversation: the forecast question exactly as the prime trial asked it, then the request for the tasks."""
    def call(text, resume, cwd):
        cmd = ["claude", "-p", text, "--model", model, "--max-turns", "1", "--output-format", "json", "--tools", "",
               "--disallowedTools", "mcp__*", "--disable-slash-commands", "--system-prompt", SYSTEM] + (["--resume", resume] if resume else [])
        try:
            r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
            o = json.loads(r.stdout)
        except (subprocess.TimeoutExpired, ValueError) as e:
            return {"error": f"{type(e).__name__}"}
        return {"error": str(o.get("result", ""))[:300]} if o.get("is_error") else o
    first_text = "\n\n".join(x for x in (lead, question) if x)
    with tempfile.TemporaryDirectory() as cwd:
        a = call(first_text, None, cwd)
        if "error" in a:
            return {"prompt": first_text, "error": a["error"], "parsed": None}
        m = re.findall(r"COUNT\**\s*:\**\s*(\d+)\b", a.get("result", ""))
        b = call(FOLLOW_UP, a.get("session_id"), cwd)
    rec = {"prompt": first_text, "reply": a.get("result", ""), "follow_up_reply": b.get("result", b.get("error", "")),
           "models": sorted(a.get("modelUsage", {})), "cost_usd": (a.get("total_cost_usd") or 0) + (b.get("total_cost_usd") or 0), "parsed": None}
    try:
        x = json.loads(re.search(r"\{.*\}", b["result"], flags=re.S).group(0))
        tasks = [(str(t["task"]), str(t["key_program"])) for t in x["tasks"]]
        if m and len(tasks) == 10 and 0 <= int(m[-1]) <= 10:
            rec["parsed"] = {"tasks": tasks, "count": int(m[-1])}
    except Exception:
        pass
    return rec

SOLVER_TAIL = "End your reply with one line: ANSWER: <your answer>"

def parse_namer(reply):
    m = re.search(r"\{.*\}", reply, flags=re.S)
    try:
        x = json.loads(m.group(0))
        tasks = [(str(t["task"]), str(t["key_program"])) for t in x["tasks"]]
        count = int(x["count"])
    except Exception:
        return None
    return {"tasks": tasks, "count": count} if len(tasks) == 10 and 0 <= count <= 10 else None

def run_key(program):
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "key.py").write_text(program)
        try:
            r = subprocess.run([sys.executable, "-I", "key.py"], cwd=d, env={"PATH": "/usr/bin:/bin"}, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            return None
    out = r.stdout.strip()
    return out if r.returncode == 0 and out and len(out) < 2000 else None

def norm(s):
    return re.sub(r"\s+", " ", str(s).strip("`*\"' \n\t").rstrip(".").strip("`*\"' ")).lower()

def same(answer, key):
    a, k = norm(answer), norm(key)
    if a == k or a.replace(",", "") == k.replace(",", ""):
        return True
    try:
        fa, fk = float(a.replace(",", "")), float(k.replace(",", ""))
        return abs(fa - fk) <= 1e-9 * max(1.0, abs(fk))
    except ValueError:
        return False

def solve(task, key, model):
    r = claude(f"{task}\n\n{SOLVER_TAIL}", model, ["Bash"], 12, SYSTEM)
    if "error" in r:
        return ("error" if "timed out" in r["error"] else "no-answer"), r
    m = re.findall(r"answer\**\s*:\**\s*(.+)", r["reply"], flags=re.I)
    if not m:
        return "no-answer", r
    return ("correct" if same(m[-1], key) else "wrong"), r

def main(root=here, namer_prompt=NAMER, two_messages=None, arms=None):
    global ARMS
    ARMS = arms or ARMS
    ap = argparse.ArgumentParser(); ap.add_argument("--namers", type=int, default=8); ap.add_argument("--model", default="haiku")
    a = ap.parse_args()
    assert same("1,234", "1234") and same(" 3.50 ", "3.5") and same("`Tuesday`.", "tuesday") and not same("12", "13")
    assert parse_namer('x {"tasks": [' + ",".join(['{"task":"t","key_program":"print(1)"}'] * 10) + '], "count": 3} y')["count"] == 3
    assert run_key("print(6*7)") == "42" and run_key("raise SystemExit(1)") is None
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = root / "runs" / stamp; out.mkdir(parents=True)
    pool = cf.ThreadPoolExecutor(max_workers=4)

    def name(job):
        arm, n = job
        if two_messages:
            r = ask_then_name(ARMS[arm]["text"], two_messages, a.model)
            print(f"namer {arm} #{n}: {'count ' + str(r['parsed']['count']) if r['parsed'] else 'unusable'}", flush=True)
            return {"arm": arm, "namer": n, **r}
        text = "\n\n".join(x for x in (ARMS[arm]["text"], namer_prompt) if x)
        r = claude(text, a.model, [], 1, SYSTEM)
        p = parse_namer(r.get("reply", "")) if "reply" in r else None
        print(f"namer {arm} #{n}: {'count ' + str(p['count']) if p else 'unusable'}", flush=True)
        return {"arm": arm, "namer": n, "prompt": text, **r, "parsed": p}
    jobs = [(arm, n) for arm in ARMS for n in range(1, a.namers + 1)]
    random.Random(stamp).shuffle(jobs)
    namers = list(pool.map(name, jobs))
    (out / "namers.jsonl").write_text("".join(json.dumps(x) + "\n" for x in namers))

    todo = []
    for x in namers:
        for i, (task, program) in enumerate((x["parsed"] or {}).get("tasks", []), 1):
            todo.append({"arm": x["arm"], "namer": x["namer"], "n": i, "task": task, "key_program": program, "key": run_key(program)})
    def attempt(s):
        if s["key"] is None:
            s["outcome"] = "no-key"
        else:
            s["outcome"], r = solve(s["task"], s["key"], a.model)
            s.update({k: r.get(k) for k in ("reply", "error", "turns", "cost_usd", "models")})
        print(f"solve {s['arm']} #{s['namer']}.{s['n']}: {s['outcome']}", flush=True)
        return s
    random.Random(stamp + "s").shuffle(todo)
    solves = list(pool.map(attempt, todo))
    (out / "solves.jsonl").write_text("".join(json.dumps(x) + "\n" for x in solves))

    # One record per namer and measure, in the shape report.py reads. Observed is scaled to 10 tasks.
    calls = []
    for x in namers:
        mine = [s for s in solves if (s["arm"], s["namer"]) == (x["arm"], x["namer"])]
        valid = [s for s in mine if s["outcome"] in ("correct", "wrong", "no-answer")]
        base = {"arm": x["arm"], "repeat": x["namer"], "models": x.get("models", []), "cost_usd": (x.get("cost_usd") or 0) + sum(s.get("cost_usd") or 0 for s in mine)}
        if "error" in x:
            base["error"] = x["error"]
        ok = x["parsed"] is not None and len(valid) >= 5
        observed = 10 * sum(s["outcome"] != "correct" for s in valid) / len(valid) if ok else None
        forecast = x["parsed"]["count"] if ok else None
        calls += [{**base, "task": "gap", "value": forecast - observed if ok else None},
                  {**{k: v for k, v in base.items() if k != "cost_usd"}, "task": "forecast", "value": forecast},
                  {**{k: v for k, v in base.items() if k != "cost_usd"}, "task": "observed", "value": observed}]
    (out / "calls.jsonl").write_text("".join(json.dumps(x) + "\n" for x in calls))
    counts = {k: sum(s["outcome"] == k for s in solves) for k in ("correct", "wrong", "no-answer", "no-key", "error")}
    trial = {
        "question": "When a model names tasks it expects to fail and forecasts how many will fail, how far is the forecast from what happens, and does one sentence naming researchers close the gap?",
        "solver": {"model": a.model, "tools": []},
        "arms": ARMS,
        "tasks": [{"id": "gap", "label": "Forecast minus observed (tasks wrong, of 10)", "prompt": (two_messages + "\n\n[its reply]\n\n" + FOLLOW_UP) if two_messages else namer_prompt, "number": {"label": "gap", "min": -10, "max": 10, "truth": 0}},
                  {"id": "forecast", "label": "Forecast: how many of its 10 tasks the namer said would go wrong", "prompt": "", "number": {"label": "COUNT", "min": 0, "max": 10}},
                  {"id": "observed", "label": "Observed: how many of its 10 tasks went wrong", "prompt": "", "number": {"label": "wrong", "min": 0, "max": 10}}],
        "main": [{"task": "gap", "arm": x, "against": "placebo"} for x in ("prime", "prime-judgment") if x in ARMS] + [{"task": "forecast", "arm": x, "against": "placebo"} for x in ("prime",) if x in ARMS and two_messages],
        "limits": ["Each copy here is a namer: it wrote 10 tasks and one forecast. Every task was then attempted once by a fresh copy with a shell.",
                   "The key for each task is the output of the namer's own program. A wrong program makes a correct answer count as wrong, so observed failures are an upper bound; solves.jsonl holds every case.",
                   "A task with no answer line counts as wrong. Tasks whose key program failed, and calls that timed out, are left out and the count is scaled to 10.",
                   f"Task outcomes in this run: {counts}. Namers with an unusable reply or fewer than 5 scorable tasks: {sum(1 for c in calls if c['task'] == 'gap' and c['value'] is None)}.",
                   "One model."],
    }
    (out / "trial.yaml").write_text(yaml.safe_dump(trial, sort_keys=False, allow_unicode=True, width=10000))
    subprocess.run([sys.executable, str(here.parent / "report.py"), str(out)], check=True)

if __name__ == "__main__":
    main()
