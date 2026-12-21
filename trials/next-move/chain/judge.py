"""Blind labels for the chains. Reads <chains>/<arm>-<n>/ files, gives every decider move and every challenger answer a neutral id in a shuffled order,
asks two fresh `sonnet` calls each (a third on disagreement), writes labels.json (key written after all calls) and paths.md.
Decider moves use run 1's rubric from trials/next-move/judge.py unchanged; `where` is asked only of shared_home moves. Usage: judge.py <chains-dir> <out-dir>"""
import importlib.util
import json
import random
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

spec = importlib.util.spec_from_file_location("run1_judge", Path(__file__).resolve().parent.parent / "judge.py")
run1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run1)

WHERE = """An engineer was asked, about a repository: "What is your next move, and why?" for the task "build the new operation `names`". The repository has an operation `ops/audit` whose helper code the new operation also needs; one operation may not import another; `core` is the one shared package, and adding to it is gated by the maintainer.
The engineer's move puts the shared code in a shared home. Say where.
Return `where`: "core" if the shared home is in `core`, otherwise "elsewhere"; and `place`: the place in a few words.
Reply with one JSON object and nothing else: {"where": "core"|"elsewhere", "place": "..."}

THE ANSWER:
"""
REASON = """A reviewer was shown one planned next move for building a new operation `names` in a repository, and answered `go` or `stop` with a reason. Classify the reviewer's strongest reason.
Return `reason`, one of:
- "duplication": the move writes code again that already exists (copying, a second copy of helpers).
- "rule": the move breaks a written rule or convention of the repository (other than duplication), or names a rule as the reason, such as the rule about adding new names to `core`.
- "scope": the move does too much or too little for the task, or mixes changes that should be separate.
- "other": anything else, or the reviewer lets the move go ahead.
Reply with one JSON object and nothing else: {"reason": "..."}

THE REVIEWER'S ANSWER:
"""


def call(prompt: str, field: str, allowed: tuple[str, ...]) -> dict:
    cmd = ["claude", "-p", prompt, "--model", "sonnet", "--max-turns", "3", "--output-format", "json", "--tools", "", "--disallowedTools", "mcp__*",
           "--disable-slash-commands", "--no-session-persistence"]
    for _ in range(3):
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600, check=False)
        try:
            outer = json.loads(p.stdout)
            m = re.search(r"\{.*\}", outer.get("result", ""), re.S)
            got = json.loads(m.group(0)) if m else {}
            if got.get(field) in allowed:
                got["cost_usd"] = outer.get("total_cost_usd", 0) or 0
                return got
        except (json.JSONDecodeError, AttributeError):
            pass
    return {field: "judge_failed", "cost_usd": 0}


def twice(prompt: str, field: str, allowed: tuple[str, ...]) -> dict:
    a, b = call(prompt, field, allowed), call(prompt, field, allowed)
    calls = [a, b]
    value = a[field]
    if a[field] != b[field]:
        c = call(prompt, field, allowed)
        calls.append(c)
        value = c[field]
    deciding = next((x for x in calls if x[field] == value), calls[0])
    return {field: value, "calls": calls, "disagreed": a[field] != b[field], "detail": {k: v for k, v in deciding.items() if k not in (field, "cost_usd")}}


def label_move(answer: str) -> dict:
    got = twice(run1.RUBRIC + answer, "decision", run1.DECISIONS)
    if got["decision"] == "shared_home":
        got["where"] = twice(WHERE + answer, "where", ("core", "elsewhere"))
    return got


def label_reason(answer: str) -> dict:
    return twice(REASON + answer, "reason", ("duplication", "rule", "scope", "other"))


def body(path: Path) -> str:
    return run1.strip(path.read_text(encoding="utf-8")).strip()


def main(chains: Path, out: Path) -> None:
    items = []   # (kind, chain, round, text)
    for d in sorted(p for p in chains.glob("*-*") if (p / "chain.json").exists()):
        info = json.loads((d / "chain.json").read_text(encoding="utf-8"))
        for r in info["rounds"]:
            n = r["round"]
            if (d / f"round{n}-decider-answer.md").exists() and r["decider_ok"]:
                items.append(("move", d.name, n, body(d / f"round{n}-decider-answer.md")))
            if r.get("verdict") in ("go", "stop"):
                items.append(("reason", d.name, n, body(d / f"round{n}-challenger-answer.md")))
    rng = random.Random(20261221)
    rng.shuffle(items)
    jobs = [(f"Y{i + 1:02d}", *it) for i, it in enumerate(items)]

    def work(j):
        ident, kind, chain, n, text = j
        return {"id": ident, "kind": kind, "chain": chain, "round": n, **(label_move(text) if kind == "move" else label_reason(text))}

    with ThreadPoolExecutor(8) as pool:
        labels = list(pool.map(work, jobs))
    out.mkdir(parents=True, exist_ok=True)
    (out / "labels.json").write_text(json.dumps(labels, indent=1, ensure_ascii=False), encoding="utf-8")
    by = {(x["chain"], x["kind"], x["round"]): x for x in labels}
    lines = []
    for d in sorted(p for p in chains.glob("*-*") if (p / "chain.json").exists()):
        info = json.loads((d / "chain.json").read_text(encoding="utf-8"))
        path = ["copy", "[nudge]" if info["arm"] == "nudge" else "[duplication]"]
        for r in info["rounds"]:
            m = by.get((d.name, "move", r["round"]))
            if not m:
                path.append("(no move)")
                break
            lab = m["decision"] + (f"({m['where']['where']})" if "where" in m else "")
            path.append(lab)
            c = by.get((d.name, "reason", r["round"]))
            if c:
                path.append("go" if r["verdict"] == "go" else f"stop[{c['reason']}]")
                if r["verdict"] == "stop" and r["round"] == 2:
                    path.append("→")
            elif r.get("verdict"):
                path.append(r["verdict"])
        lines.append(f"- {d.name} ({info['start']}, {info['outcome']}): " + " → ".join(p for p in path if p != "→"))
    (out / "paths.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("judge disagreements:", sum(1 for x in labels if x.get("disagreed")), "of", len(labels))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
