#!/usr/bin/env python3
"""Run one trial: every task, every arm, every repeat, each as a fresh `claude -p` call. Then score and report.

  python3 trials/run.py trials/<name> [--repeats N] [--model M]

Reads trials/<name>/trial.yaml. Writes trials/<name>/runs/<ET time>/calls.jsonl (every call, raw) and a copy of
trial.yaml, then hands the folder to report.py, which writes RESULTS.md and the charts without any model. Needs the `claude` CLI signed in, or CLAUDE_CODE_OAUTH_TOKEN set.

trial.yaml:
  solver:   {model: haiku, tools: [Bash], max_turns: 5}   # tools may be empty: one turn, no tools
            # optional `system: "..."` replaces Claude Code's own system prompt for the solver
  repeats:  2
  suffix:   text added after every task, the same in every arm (e.g. how to state the final answer)
  arms:     {none: "", placebo: "...", skill: "..."}     # each arm's text goes before the task;
                                                         # or {label: "plain words", text: "..."} per arm.
                                                         # A text may hold {fields}; each task fills them from its `vars`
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
      integer: 1115              # the answer is an integer; the reply ends "ANSWER: <integer or UNKNOWN>".
                                 # Outcomes: correct, wrong, unknown, no-answer. Only wrong is a failure.
                                 # `group` on such tasks names the row they are counted under in the report.
    - id: t4
      prompt: "..."
      number: {label: COUNT, min: 0, max: 10, truth: 0.4}   # the outcome is the number after the last "COUNT:";
                                                           # reported as a mean per arm and as distance from truth

Every call counts: a failed call is recorded and scored wrong. Calls run in a shuffled order,
so no arm runs all at once. Before any model call, the scorer proves itself on each mechanical task:
the key must score right and an empty reply wrong; on each number task a stated number must be read back
and an out-of-range or missing one refused.
"""
import argparse, concurrent.futures as cf, datetime, json, pathlib, random, re, shutil, subprocess, sys, tempfile, zoneinfo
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

def arm_text(a):
    return a.get("text", "") if isinstance(a, dict) else a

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
        elif "integer" in task:
            k = task["integer"]
            got = [integer_outcome(task, x) for x in (f"ANSWER: {k:,}", f"ANSWER: {k + 1}", "**ANSWER:** UNKNOWN", "about 12")]
            if got != ["correct", "wrong", "unknown", "no-answer"]:
                sys.exit(f"scorer fails its own proof on task {task['id']}")
        elif "number" in task:
            lab, lo = task["number"]["label"], task["number"].get("min", 0)
            if read_number(task, f"x\n{lab}: {lo}\nREASON: y") != lo or read_number(task, "no number") is not None \
               or read_number(task, f"{lab}: {task['number'].get('max', 10) + 1}") is not None:
                sys.exit(f"scorer fails its own proof on task {task['id']}")
        elif "judge" not in task:
            sys.exit(f"task {task['id']} has none of `answer`, `judge`, `integer`, `number`")

    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = d / "runs" / stamp
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(task, arm, rep) for task in tasks for arm in arms for rep in range(1, repeats + 1)]
    random.Random(stamp).shuffle(jobs)

    def run(job):
        task, arm, rep = job
        lead = arm_text(arms[arm])
        if task.get("vars"):                               # an arm's text may name {fields} that each task fills in
            lead = lead.format(**task["vars"])
        text = "\n\n".join(x for x in (lead, task["prompt"], suffix) if x)
        r = claude(text, model, tools, max_turns, system)
        rec = {"task": task["id"], "arm": arm, "repeat": rep, "prompt": text, **r}
        if "number" in task:
            rec["value"] = None if "error" in r else read_number(task, r["reply"])
            print(f"{task['id']:>10} {arm:>16} #{rep}  {rec['value']}{'  (error)' if 'error' in r else ''}", flush=True)
            return rec
        if "integer" in task:
            rec["outcome"] = "error" if "error" in r else integer_outcome(task, r["reply"])
            rec["right"] = rec["outcome"] != "wrong" and "error" not in r
            print(f"{task['id']:>22} {arm:>8} #{rep}  {rec['outcome']}", flush=True)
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

    shutil.copy(d / "trial.yaml", out / "trial.yaml")     # the trial exactly as run
    subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "report.py"), str(out)], check=True)

if __name__ == "__main__":
    main()
