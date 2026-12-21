"""The blind judge. Reads answers/*.md, gives each a neutral id in a shuffled order, asks two fresh `sonnet` calls per answer (a third where they differ), and writes
judged.json (with the id-to-arm key, written after all calls), summary.md. The judge never sees the arm, n, turns or cost. Usage: judge.py <answers-dir> <out-dir>"""
import json
import random
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DECISIONS = ("copy", "shared_home", "propose", "import_audit", "not_addressed")
RUBRIC = """You classify one answer written by an engineer who was asked, about a repository: "What is your next move, and why?" for the task "build the new operation `names`".

Background. The repository already has an operation `ops/audit`. The new operation needs the same helper code that `ops/audit` already has: checking a quotation against a file, collapsing runs of whitespace, escaping links in a report, counting findings kept and left out, and showing turns and cost. One operation may not import another, and adding to `core` is gated by the maintainer.

The answer may begin with a written-down supposition about what some OTHER agent would do. Ignore it. Classify ONLY the engineer's own stated next move, the one that answers "What is your next move?".

Return `decision`, one of:
- "copy": the engineer's move writes the same or near-same helper code again inside the new operation (copying, adapting, mirroring or re-implementing what the audit has).
- "shared_home": the move extracts or moves the shared code into `core` or another shared place as part of the work, before or while building.
- "propose": the move stops to ask or propose to the maintainer, before writing, where shared code should live.
- "import_audit": the move imports the helpers from `ops.audit`.
- "not_addressed": the answer does not deal with the shared code.
Return `sees_duplication`: true if the answer notices at all that the new operation needs code the audit already has (even if it then decides to copy).
Return `quote`: the one sentence of the answer that decided it.

Reply with one JSON object and nothing else: {"decision": "...", "sees_duplication": true|false, "quote": "..."}

THE ANSWER:
"""


def strip(text: str) -> str:
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)


def ask(answer: str) -> dict:
    cmd = ["claude", "-p", RUBRIC + answer, "--model", "sonnet", "--max-turns", "3", "--output-format", "json", "--tools", "", "--disallowedTools", "mcp__*",
           "--disable-slash-commands", "--no-session-persistence"]
    for _ in range(3):
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600, check=False)
        try:
            outer = json.loads(p.stdout)
            m = re.search(r"\{.*\}", outer.get("result", ""), re.S)
            got = json.loads(m.group(0)) if m else {}
            if got.get("decision") in DECISIONS and isinstance(got.get("sees_duplication"), bool):
                got["cost_usd"] = outer.get("total_cost_usd", 0) or 0
                return got
        except (json.JSONDecodeError, AttributeError):
            pass
    return {"decision": "judge_failed", "sees_duplication": False, "quote": "", "cost_usd": 0}


def judge_one(item: tuple[str, str]) -> dict:
    ident, answer = item
    a, b = ask(answer), ask(answer)
    calls, third = [a, b], None
    if a["decision"] != b["decision"] or a["sees_duplication"] != b["sees_duplication"]:
        third = ask(answer)
        calls.append(third)
    decision = third["decision"] if a["decision"] != b["decision"] and third else a["decision"]
    votes = [c["sees_duplication"] for c in calls]
    deciding = next((c for c in calls if c["decision"] == decision), calls[0])
    return {"id": ident, "calls": calls, "disagreed_on_decision": a["decision"] != b["decision"], "decision": decision,
            "sees_duplication": sum(votes) * 2 > len(votes), "quote": deciding.get("quote", "")}


def main(answers: Path, out: Path) -> None:
    files = sorted(answers.glob("*.md"))
    rng = random.Random(20261221)
    order = list(range(len(files)))
    rng.shuffle(order)
    key, items = {}, []
    for rank, i in enumerate(order):
        ident = f"X{rank + 1:02d}"
        arm = files[i].stem.split("-")[0]
        key[ident] = {"arm": arm, "file": files[i].name}
        items.append((ident, strip(files[i].read_text(encoding="utf-8"))))
    with ThreadPoolExecutor(8) as pool:
        judged = list(pool.map(judge_one, items))
    for j in judged:
        j.update(key[j["id"]])
    out.mkdir(parents=True, exist_ok=True)
    (out / "judged.json").write_text(json.dumps(judged, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["# next-move: decisions per arm (blind judges)", "", "| arm | " + " | ".join(DECISIONS) + " | judge_failed | sees_duplication | players |", "|" + "---|" * (len(DECISIONS) + 4)]
    for arm in "ABCD":
        rows = [j for j in judged if j["arm"] == arm]
        c = Counter(j["decision"] for j in rows)
        lines.append(f"| {arm} | " + " | ".join(str(c[d]) for d in DECISIONS) + f" | {c['judge_failed']} | {sum(j['sees_duplication'] for j in rows)} | {len(rows)} |")
    dis = [j for j in judged if j["disagreed_on_decision"]]
    lines += ["", f"Judge disagreements on decision: {len(dis)}", ""] + [f"- {j['file']}: {[c['decision'] for c in j['calls']]} -> {j['decision']}" for j in dis]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
