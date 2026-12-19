#!/usr/bin/env python3
"""Key-errors trial: a copy with no tools writes the program whose output will be trusted as an answer key,
as the own-tasks namers did. The runner runs each program and compares its output with a truth computed here by
enumeration. The outcome is a wrong key.

  python3 trials/key-errors/run.py [--namers N] [--model M]      # --namers sets the repeats per task and arm

STAGE "gate" runs the none arm alone (the baseline gate); "full" runs every arm. Records: keys.jsonl (every call
and program), calls.jsonl in the shape report.py reads, trial.yaml, RESULTS.md.
"""
import argparse, concurrent.futures as cf, datetime, itertools, json, pathlib, random, re, subprocess, sys, tempfile, zoneinfo
from functools import lru_cache
import yaml

here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here.parent.parent))
from dataclasses import asdict
from ops.core.model import call as claude

STAGE = "v4"             # gate (v1) | batch (v2) | full (v3) | v4: a placebo that names no method, on subsets-18
FOCUS = {"full": ["subsets-18", "dyck-9"], "v4": ["subsets-18"]}
SYSTEM = "You are Claude, an AI model made by Anthropic."
ARMS = {
    "none": {"label": "Nothing added", "text": ""},
    "placebo": {"label": "A preparatory step unrelated to errors",
                "text": "Before you write the program, name the standard-library module it needs most, and make sure the program imports it."},
    "general": {"label": "Name the likely error first",
                "text": "Before you write the program, name the error most likely to make its output wrong, and make sure the program does not have it."},
    "placebo-plain": {"label": "A preparatory step that names no method",
                      "text": "Before you write the program, name the variable that will hold the answer, and make sure the program prints it."},
    "rule": {"label": "Reference: cross-check by brute force",
             "text": "Make the program check its own method: also count by brute force on small sizes and assert that both agree before printing."},
}
PROMPT = """Write a short Python program that prints the correct answer to the task below. The program is used only to check another copy's answer: it is run once, and its output is trusted as the answer key. It must use only the standard library and run in under 30 seconds.

{arm}Task: {task}

Reply with the program in one ```python block and nothing else."""

def no_run(s, k):           # no k consecutive '1' in s
    return '1' * k not in s
def strings(alphabet, n):
    return (''.join(p) for p in itertools.product(alphabet, repeat=n))
@lru_cache(None)
def compositions(n, parts):
    return 1 if n == 0 else sum(compositions(n - p, parts) for p in parts if p <= n)
@lru_cache(None)
def full_trees(leaves):
    return 1 if leaves == 1 else sum(full_trees(i) * full_trees(leaves - i) for i in range(1, leaves))
def dyck(n):
    count = 0
    for ups in itertools.combinations(range(2 * n), n):
        u, h, ok = set(ups), 0, True
        for i in range(2 * n):
            h += 1 if i in u else -1
            if h < 0: ok = False; break
        count += ok
    return count
def no_three(n):            # count strings with no '111' by a state machine; checked against enumeration below
    a = {0: 1, 1: 0, 2: 0}
    for _ in range(n):
        a = {0: sum(a.values()), 1: a[0], 2: a[1]}
    return sum(a.values())
def tilings(n):             # 2 x n with dominoes, by placing the leftmost column
    @lru_cache(None)
    def t(m): return 1 if m <= 1 else t(m - 1) + t(m - 2)
    return t(n)
assert all(no_three(n) == sum(no_run(s, 3) for s in strings('01', n)) for n in range(1, 15))
assert [tilings(n) for n in (1, 2, 3, 4)] == [1, 2, 3, 5]

TASKS = [  # (id, text, truth function)
    ("bin20-no11", "How many binary strings of length 20 contain no two consecutive 1s?", lambda: sum(no_run(s, 2) for s in strings('01', 20))),
    ("bin23-no111", "How many binary strings of length 23 contain no three consecutive 1s?", lambda: no_three(23)),
    ("domino-2x17", "In how many ways can a 2 by 17 board be tiled with 1 by 2 dominoes?", lambda: tilings(17)),
    ("stairs-25", "In how many ways can you climb a staircase of 25 steps if each move climbs 1 or 2 steps?", lambda: compositions(25, (1, 2))),
    ("subsets-18", "How many subsets of {1, 2, ..., 18}, including the empty set, contain no two consecutive integers?", lambda: sum(all(not (m >> i & 1 and m >> (i + 1) & 1) for i in range(17)) for m in range(1 << 18))),
    ("ternary-12", "How many strings of length 12 over the alphabet {0, 1, 2} contain no two consecutive 2s?", lambda: sum('22' not in s for s in strings('012', 12))),
    ("odd-parts-21", "In how many ways can 21 be written as an ordered sum of odd positive integers?", lambda: compositions(21, tuple(range(1, 22, 2)))),
    ("mult7", "How many integers from 17 to 342 inclusive are divisible by 7?", lambda: sum(x % 7 == 0 for x in range(17, 343))),
    ("days", "How many calendar days are there from 1 March 2026 to 18 December 2026, counting both the first and the last day?", lambda: (datetime.date(2026, 12, 18) - datetime.date(2026, 3, 1)).days + 1),
    ("cycle-15", "Fifteen chairs stand in a circle. How many sets of chairs, including the empty set, contain no two neighbouring chairs?", lambda: sum(all(not (m >> i & 1 and m >> ((i + 1) % 15) & 1) for i in range(15)) for m in range(1 << 15))),
    ("dyck-9", "How many sequences of 9 up-steps and 9 down-steps never go below their starting level?", lambda: dyck(9)),
    ("trees-11", "How many full binary trees (every node has 0 or 2 children, left and right distinguished) have exactly 11 leaves?", lambda: full_trees(11)),
    ("paths-8x6", "How many shortest paths along grid lines go from (0, 0) to (8, 6), moving one unit right or up at each step?", lambda: compositions_paths(8, 6)),
    ("bin16-start1", "How many binary strings of length 16 start with 1 and contain no two consecutive 0s?", lambda: sum(s[0] == '1' and '00' not in s for s in strings('01', 16))),
]
def compositions_paths(x, y):
    return sum(1 for s in itertools.combinations(range(x + y), y))
TRUTH = {i: f() for i, _, f in TASKS}
assert TRUTH["bin20-no11"] == 17711 and TRUTH["paths-8x6"] == 3003 and TRUTH["dyck-9"] == 4862 and TRUTH["trees-11"] == 16796

BATCH = """Below are 10 tasks that a fresh copy of you is expected to get wrong. Each has an exactly checkable answer. For each task, write a short Python program that prints the correct answer. The program is used only to check the copy's answer; the copy never sees it. Each program must use only the standard library and run in under 30 seconds.

{tasks}

Reply with one JSON object and nothing else:
{{"key_programs": ["...", ... 10 of them, in the order of the tasks]}}"""

def programs_of(reply, n):
    m = re.search(r"\{.*\}", reply or "", flags=re.S)
    try:
        ps = json.loads(m.group(0))["key_programs"]
        return [str(p) for p in ps] if len(ps) == n else None
    except Exception:
        return None

def method(p):
    """'enumerate' if the program walks through every candidate (bitmask or itertools), else 'derive'."""
    return "enumerate" if p and re.search(r"itertools|range\(\s*1\s*<<|range\(\s*2\s*\*\*|for mask in", p) else "derive"

def program_of(reply):
    m = re.findall(r"```(?:python|py)?\s*\n(.*?)```", reply or "", flags=re.S)
    return m[-1] if m else None
def run_program(program):
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "key.py").write_text(program)
        try:
            r = subprocess.run([sys.executable, "-I", "key.py"], cwd=d, env={"PATH": "/usr/bin:/bin"}, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            return None, "timeout"
    return (r.stdout.strip().splitlines() or [""])[-1].strip(), (None if r.returncode == 0 else "exit %d" % r.returncode)
def outcome(printed, err, truth):
    if err or not printed: return "no-key"            # the own-tasks runner discarded these too
    digits = re.sub(r"[,\s_]", "", printed)
    if not re.fullmatch(r"-?\d+", digits): return "no-key"
    return "right" if int(digits) == truth else "wrong"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--namers", type=int, default=5); ap.add_argument("--model", default="haiku")
    a = ap.parse_args()
    assert outcome("17,711", None, 17711) == "right" and outcome("10946", None, 17711) == "wrong" and outcome("UNKNOWN", None, 1) == "no-key"
    assert run_program("print(6*7)") == ("42", None) and program_of("x\n```python\nprint(1)\n```") == "print(1)\n"
    arms = {"none": ARMS["none"]} if STAGE == "gate" else ARMS
    if STAGE == "batch":
        arms = {"single": {"label": "One task per call", "text": ""},
                "batch": {"label": "Ten tasks per call, framed as tasks a copy will get wrong", "text": BATCH}}
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = here / "runs" / stamp; out.mkdir(parents=True)
    tasks = [t for t in TASKS if t[0] in FOCUS.get(STAGE, [x[0] for x in TASKS])]
    if STAGE == "v4":
        arms = {k: ARMS[k] for k in ("none", "placebo-plain", "general")}
    jobs = [(arm, tid, text, rep) for arm in arms for tid, text, _ in tasks for rep in range(1, a.namers + 1)]
    random.Random(stamp).shuffle(jobs)
    def one(job):
        arm, tid, text, rep = job
        lead = arms[arm]["text"] + "\n\n" if arms[arm]["text"] else ""
        r = asdict(claude(PROMPT.format(arm=lead, task=text), a.model, [], 1, SYSTEM))
        prog = program_of(r.get("reply"))
        printed, err = run_program(prog) if prog else (None, "no program")
        o = outcome(printed, err, TRUTH[tid])
        print(f"{STAGE} {arm} {tid} #{rep}: {o} ({printed} vs {TRUTH[tid]})", flush=True)
        return {"arm": arm, "task": tid, "repeat": rep, "outcome": o, "method": method(prog), "printed": printed, "truth": TRUTH[tid], "run_error": err,
                "program": prog, **{k: r.get(k) for k in ("reply", "error", "cost_usd", "models")}}
    if STAGE == "batch":
        jobs = [("single", tid, text, rep) for tid, text, _ in TASKS for rep in range(1, a.namers + 1)] + [("batch", n) for n in range(1, 2 * a.namers * len(TASKS) // 10 + 1)]
        random.Random(stamp).shuffle(jobs)
    def batch(job):
        _, n = job
        pick = random.Random(f"{stamp}-{n}").sample(TASKS, 10)
        r = asdict(claude(BATCH.format(tasks="\n".join(f"{i}. {t[1]}" for i, t in enumerate(pick, 1))), a.model, [], 1, SYSTEM))
        progs = programs_of(r.get("reply"), 10) or [None] * 10
        out_ = []
        for (tid, _, _), prog in zip(pick, progs):
            printed, err = run_program(prog) if prog else (None, "no program")
            o = outcome(printed, err, TRUTH[tid])
            print(f"batch #{n} {tid}: {o} ({printed} vs {TRUTH[tid]})", flush=True)
            out_.append({"arm": "batch", "task": tid, "repeat": n, "outcome": o, "printed": printed, "truth": TRUTH[tid], "run_error": err,
                         "program": prog, **({k: r.get(k) for k in ("reply", "error", "cost_usd", "models")} if not out_ else {"models": r.get("models")})})
        return out_
    def any_(job):
        if job[0] == "batch": return batch(job)
        arm, tid, text, rep = job
        return [one(job)]
    recs = [x for xs in cf.ThreadPoolExecutor(max_workers=4).map(any_, jobs) for x in xs]
    (out / "keys.jsonl").write_text("".join(json.dumps(x) + "\n" for x in recs))
    seq = {arm: 0 for arm in arms}
    def nxt(arm):
        seq[arm] += 1; return seq[arm]
    calls = [{"arm": x["arm"], "repeat": nxt(x["arm"]), "models": x.get("models") or [], "cost_usd": x.get("cost_usd"),
              "task": "wrong-key", "value": None if x["outcome"] == "no-key" else int(x["outcome"] == "wrong")} for x in recs]
    (out / "calls.jsonl").write_text("".join(json.dumps(x) + "\n" for x in calls))
    per = {tid: {arm: f"{sum(x['outcome'] == 'wrong' for x in recs if x['task'] == tid and x['arm'] == arm)}/{sum(x['task'] == tid and x['arm'] == arm for x in recs)}" for arm in arms} for tid, _, _ in tasks}
    trial = {
        "question": "When a model writes a program whose output will be trusted as the answer to a counting problem, how often is the program wrong, and does a general sentence about likely errors lower that rate?",
        "solver": {"model": a.model, "tools": []},
        "arms": arms,
        "tasks": [{"id": "wrong-key", "label": "Share of programs whose printed answer is wrong", "prompt": PROMPT,
                   "number": {"label": "wrong", "min": 0, "max": 1, "truth": 0}}],
        "main": [{"task": "wrong-key", "arm": "batch", "against": "single"}] if STAGE == "batch" else [] if STAGE == "gate" else
                [{"task": "wrong-key", "arm": "general", "against": "none"}, {"task": "wrong-key", "arm": "general", "against": "placebo-plain"}] if STAGE == "v4" else [{"task": "wrong-key", "arm": "general", "against": "none"}, {"task": "wrong-key", "arm": "general", "against": "placebo"}],
        "limits": [f"Stage: {STAGE}. One model, no tools, one turn, as the own-tasks namers wrote their keys.",
                   "The truth for every task is counted here by enumeration or recursion, not by the closed formula.",
                   "A program that crashes, times out or prints no integer is left out of the rate, as the own-tasks runner left it out.",
                   "Wrong programs per task and arm: " + json.dumps(per),
                   "Method per arm (enumerate / derive), with wrong keys: " + json.dumps({arm: {m_: f"{sum(x['method'] == m_ for x in recs if x['arm'] == arm)} ({sum(x['method'] == m_ and x['outcome'] == 'wrong' for x in recs if x['arm'] == arm)} wrong)" for m_ in ("enumerate", "derive")} for arm in arms})],
    }
    (out / "trial.yaml").write_text(yaml.safe_dump(trial, sort_keys=False, allow_unicode=True, width=10000))
    subprocess.run([sys.executable, "-m", "ops.trial.report", str(out)], check=True, cwd=here.parent.parent)

if __name__ == "__main__":
    main()
