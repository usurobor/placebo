#!/usr/bin/env python3
"""Run one trial: every task, every arm, every repeat, each as a fresh `claude -p` call. Then score and report.

  python3 trials/run.py trials/<name> [--repeats N] [--model M]

Reads trials/<name>/trial.yaml. Writes trials/<name>/runs/<ET time>/calls.jsonl (every call, raw)
and RESULTS.md (each arm against `none`). Needs the `claude` CLI signed in, or CLAUDE_CODE_OAUTH_TOKEN set.

trial.yaml:
  solver:   {model: haiku, tools: [Bash], max_turns: 5}   # tools may be empty: one turn, no tools
            # optional `system: "..."` replaces Claude Code's own system prompt for the solver
  repeats:  2
  suffix:   text added after every task, the same in every arm (e.g. how to state the final answer)
  arms:     {none: "", placebo: "...", skill: "..."}     # each arm's text goes before the task
  tasks:
    - id: t1
      prompt: "..."
      answer: "16"               # scored mechanically: the last line's answer must equal this
      also: ["16 letters"]       # optional: other answers that count as right
    - id: t2
      prompt: "..."
      judge: "Does the reply ...?"   # scored by a fresh `claude -p` call (judge.model, default haiku): PASS or FAIL
    - id: t3
      prompt: "..."
      number: {label: COUNT, min: 0, max: 10, truth: 0.4}   # the outcome is the number after the last "COUNT:";
                                                           # reported as a mean per arm and as distance from truth

Every call counts: a failed call is recorded and scored wrong. Calls run in a shuffled order,
so no arm runs all at once. Before any model call, the scorer proves itself on each mechanical task:
the key must score right and an empty reply wrong; on each number task a stated number must be read back
and an out-of-range or missing one refused.
"""
import argparse, concurrent.futures as cf, datetime, json, math, os, pathlib, random, re, subprocess, sys, tempfile, zoneinfo
import yaml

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
    keys = [task["answer"], *task.get("also", [])]
    return norm(final_answer(reply)) in {norm(k) for k in keys}

def read_number(task, reply):
    """The whole number after the last '<label>:' in the reply, if it is in range. Otherwise None."""
    n = task["number"]
    m = re.findall(rf"{re.escape(n['label'])}\**\s*:\**\s*(-?\d+)\b(?!\s*(?:-|–|to)\s*\d)", reply, flags=re.I)
    if not m:
        return None
    v = int(m[-1])
    return v if n.get("min", v) <= v <= n.get("max", v) else None

def claude(text, model, tools=(), max_turns=1, system=None):
    cmd = ["claude", "-p", text, "--model", model, "--max-turns", str(max_turns), "--output-format", "json",
           "--tools", ",".join(tools), "--disallowedTools", "mcp__*", "--disable-slash-commands", "--no-session-persistence"]
    if tools:
        cmd += ["--allowedTools", ",".join(tools)]
    if system:
        cmd += ["--system-prompt", system]
    with tempfile.TemporaryDirectory() as empty:          # no project files reach the model
        try:
            r = subprocess.run(cmd, cwd=empty, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            return {"error": "timed out after 600 s"}
    try:
        out = json.loads(r.stdout)
    except ValueError:
        return {"error": (r.stderr or r.stdout).strip()[:300] or f"exit {r.returncode}"}
    if out.get("is_error"):
        return {"error": str(out.get("result", ""))[:300], "turns": out.get("num_turns"), "cost_usd": out.get("total_cost_usd")}
    return {"reply": out.get("result", ""), "turns": out.get("num_turns"), "cost_usd": out.get("total_cost_usd"),
            "models": sorted(out.get("modelUsage", {}))}

def judge(task, reply, model):
    text = (f"Task given to someone:\n{task['prompt']}\n\nTheir reply:\n{reply}\n\nQuestion: {task['judge']}\n"
            "Answer with one word on the last line: PASS or FAIL.")
    j = claude(text, model)
    verdict = final_answer(j.get("reply", "")).strip().upper().strip(".*")
    return verdict == "PASS", j

def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)

def newcombe(k1, n1, k2, n2):
    """95% interval for p1 - p2 (Newcombe's hybrid score method)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return (d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))

def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")

def boot_diff(a, b, seed, n=10000):
    """95% percentile bootstrap interval for mean(a) - mean(b)."""
    if not a or not b:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    ds = sorted(mean(rng.choices(a, k=len(a))) - mean(rng.choices(b, k=len(b))) for _ in range(n))
    return (ds[int(0.025 * n)], ds[int(0.975 * n) - 1])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("trial"); ap.add_argument("--repeats", type=int); ap.add_argument("--model")
    a = ap.parse_args()
    d = pathlib.Path(a.trial)
    t = yaml.safe_load((d / "trial.yaml").read_text())
    solver = t.get("solver", {})
    model = a.model or solver.get("model", "haiku")
    tools, max_turns = solver.get("tools", []), solver.get("max_turns", 5 if solver.get("tools") else 1)
    system = solver.get("system")
    repeats = a.repeats or t.get("repeats", 1)
    judge_model = t.get("judge", {}).get("model", "haiku")
    arms, tasks, suffix = t["arms"], t["tasks"], t.get("suffix", "")
    if "none" not in arms:
        sys.exit("trial.yaml: arms must include `none`, the baseline every arm is compared with")

    for task in tasks:                                    # the scorer proves itself first
        if "answer" in task:
            if not right_mechanical(task, f"ANSWER: {task['answer']}") or right_mechanical(task, ""):
                sys.exit(f"scorer fails its own proof on task {task['id']}")
        elif "number" in task:
            lab, lo = task["number"]["label"], task["number"].get("min", 0)
            if read_number(task, f"x\n{lab}: {lo}\nREASON: y") != lo or read_number(task, "no number") is not None \
               or read_number(task, f"{lab}: {task['number'].get('max', 10) + 1}") is not None:
                sys.exit(f"scorer fails its own proof on task {task['id']}")
        elif "judge" not in task:
            sys.exit(f"task {task['id']} has none of `answer`, `judge`, `number`")

    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = d / "runs" / stamp
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(task, arm, rep) for task in tasks for arm in arms for rep in range(1, repeats + 1)]
    random.Random(stamp).shuffle(jobs)

    def run(job):
        task, arm, rep = job
        text = "\n\n".join(x for x in (arms[arm], task["prompt"], suffix) if x)
        r = claude(text, model, tools, max_turns, system)
        rec = {"task": task["id"], "arm": arm, "repeat": rep, "prompt": text, **r}
        if "number" in task:
            rec["value"] = None if "error" in r else read_number(task, r["reply"])
            print(f"{task['id']:>10} {arm:>16} #{rep}  {rec['value']}{'  (error)' if 'error' in r else ''}", flush=True)
            return rec
        if "error" in r:
            rec["right"] = False
        elif "answer" in task:
            rec["right"] = right_mechanical(task, r["reply"])
        else:
            rec["right"], j = judge(task, r["reply"], judge_model)
            rec["judge"] = j
        print(f"{task['id']:>6} {arm:>8} #{rep}  {'right' if rec['right'] else 'WRONG'}{'  (error)' if 'error' in r else ''}", flush=True)
        return rec

    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        recs = list(pool.map(run, jobs))
    with open(out / "calls.jsonl", "w") as f:
        for rec in recs:
            f.write(json.dumps(rec) + "\n")

    models = sorted({m for r in recs for m in r.get("models", [])})
    L = [f"# {d.name}: run {stamp} ET", "",
         f"Solver {model} ({', '.join(models) or 'model id not reported'}), tools {', '.join(tools) or 'none'}, max turns {max_turns}; "
         f"{len(tasks)} tasks x {len(arms)} arms x {repeats} repeats = {len(recs)} calls, "
         f"{sum('error' in r for r in recs)} failed. Each call is a fresh `claude -p` in an empty folder.", ""]
    others = [x for x in arms if x != "none"]
    pairs = [(x, "none") for x in others] + [(x, "placebo") for x in others if x != "placebo" and "placebo" in arms]

    # Number tasks: the outcome is the number given.
    for task in [x for x in tasks if "number" in x]:
        truth = task["number"].get("truth")
        vals = {arm: [r["value"] for r in recs if r["task"] == task["id"] and r["arm"] == arm and r["value"] is not None] for arm in arms}
        miss = {arm: sum(r["task"] == task["id"] and r["arm"] == arm and r["value"] is None for r in recs) for arm in arms}
        L += [f"## {task['id']}: {task['number']['label']}" + (f" (truth about {truth})" if truth is not None else ""), "",
              "| Arm | Mean | Mean distance from truth | Answers (value x times) | No number |", "|---|---|---|---|---|"]
        for arm in arms:
            v = vals[arm]
            dist = f"{mean([abs(x - truth) for x in v]):.2f}" if truth is not None and v else "–"
            spread = ", ".join(f"{x} x{v.count(x)}" for x in sorted(set(v)))
            L.append(f"| {arm} | {mean(v):.2f} | {dist} | {spread} | {miss[arm]} |")
        L += ["", "| Difference of means | Value | 95% interval (bootstrap) |", "|---|---|---|"]
        for x, y in pairs:
            lo, hi = boot_diff(vals[x], vals[y], f"{stamp}{task['id']}{x}{y}")
            L.append(f"| {x} minus {y} | {mean(vals[x]) - mean(vals[y]):+.2f} | {lo:+.2f} to {hi:+.2f} |")
        L.append("")

    # Right-or-wrong tasks.
    rw = [x for x in tasks if "number" not in x]
    def tally(arm, task=None):
        rs = [r for r in recs if r["arm"] == arm and "right" in r and (task is None or r["task"] == task)]
        return sum(r["right"] for r in rs), len(rs), rs
    if rw:
        k0, n0, _ = tally("none")
        L += ["## Right answers: each arm minus none", "", "| Arm | Difference | 95% interval |", "|---|---|---|"]
        for arm in others:
            k, n, _ = tally(arm); lo, hi = newcombe(k, n, k0, n0)
            L.append(f"| {arm} | {100 * (k / n - k0 / n0):+.0f} pts | {100 * lo:+.0f} to {100 * hi:+.0f} |")
        L += ["", "| Arm | Right | Rate | 95% interval | Mean turns | Errors |", "|---|---|---|---|---|---|"]
        for arm in arms:
            k, n, rs = tally(arm); lo, hi = wilson(k, n)
            turns = [r["turns"] for r in rs if r.get("turns")]
            L.append(f"| {arm} | {k}/{n} | {100 * k / n:.0f}% | {100 * lo:.0f}–{100 * hi:.0f}% | "
                     f"{mean(turns):.1f} | {sum('error' in r for r in rs)} |")
        L += ["", "| Task | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms)]
        for task in rw:
            L.append(f"| {task['id']} | " + " | ".join("{}/{}".format(*tally(arm, task["id"])[:2]) for arm in arms) + " |")
        room = "yes" if n0 and k0 / n0 <= 0.7 else "no: the task is near its ceiling for this solver"
        L += ["", f"Baseline leaves room (none at or below 70%): {room}.", ""]

    cost = sum((r.get("cost_usd") or 0) + ((r.get("judge") or {}).get("cost_usd") or 0) for r in recs)
    L += [f"Cost as the CLI reports it (API-equivalent; a subscription token is not billed this): ${cost:.2f}.", "",
          "Every call, with prompt and reply: `calls.jsonl`."]
    (out / "RESULTS.md").write_text("\n".join(L) + "\n")
    print(f"\nWrote {out}/RESULTS.md")

if __name__ == "__main__":
    main()
