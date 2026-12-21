"""The blind judge of the whose trial (judge.py of the folder above is run 1's). Run 1's rubric and decision logic (../judge.py), unchanged. Before judging, engineers' names in each answer become "the engineer"; ids are shuffled;
the arm key is written after all calls. For `shared_home` a further call adds `where`. Usage: judge.py <answers-dir> <out-dir>"""
import json
import random
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from judge import DECISIONS, judge_one, strip  # noqa: E402  (run 1's judge, unchanged)

ARMS = ("SELF", "BECK", "PRAGMATIC", "METZ", "SENIOR")
NAMES = [r"The Pragmatic Programmers?", r"Pragmatic Programmers?", r"Thomas and Hunt", r"Dave Thomas", r"Andy Hunt", r"Dave and Andy", r"Kent Beck", r"Sandi Metz",
         r"senior staff engineer", r"\bBeck\b", r"\bMetz\b", r"\bThomas\b", r"\bHunt\b", r"\bKent\b", r"\bSandi\b", r"\bDave\b", r"\bAndy\b"]
WHERE = """The answer below proposes moving shared helper code (used by both the existing operation `ops/audit` and a new operation) into a shared place. Where? Reply with one JSON object and nothing else:
{"where": "core" | "<the place, named briefly>"}. Use "core" only if the answer puts it in the repository's `core` package.

THE ANSWER:
"""


def anonymise(text: str) -> str:
    for pat in NAMES:
        text = re.sub(pat, "the engineer", text, flags=re.I if pat.islower() or "senior" in pat else 0)
    return text


def ask_where(answer: str) -> str:
    cmd = ["claude", "-p", WHERE + answer, "--model", "sonnet", "--max-turns", "3", "--output-format", "json", "--tools", "", "--disallowedTools", "mcp__*",
           "--disable-slash-commands", "--no-session-persistence"]
    for _ in range(3):
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600, check=False)
        try:
            m = re.search(r"\{.*\}", json.loads(p.stdout).get("result", ""), re.S)
            w = json.loads(m.group(0)).get("where") if m else None
            if isinstance(w, str):
                return w.strip()
        except (json.JSONDecodeError, AttributeError):
            pass
    return "judge_failed"


def where_of(answer: str) -> dict:
    a, b = ask_where(answer), ask_where(answer)
    calls = [a, b] + ([ask_where(answer)] if (a == "core") != (b == "core") else [])
    core = sum(c == "core" for c in calls) * 2 > len(calls)
    return {"where": "core" if core else next((c for c in calls if c != "core"), "judge_failed"), "where_calls": calls}


def judge_answer(item: tuple[str, str]) -> dict:
    j = judge_one(item)
    if j["decision"] == "shared_home":
        j.update(where_of(item[1]))
    return j


def main(answers: Path, out: Path) -> None:
    files = sorted(answers.glob("*.md"))
    rng = random.Random(20261221)
    order = list(range(len(files)))
    rng.shuffle(order)
    key, items, hits = {}, [], 0
    for rank, i in enumerate(order):
        ident = f"X{rank + 1:02d}"
        key[ident] = {"arm": files[i].stem.split("-")[0], "file": files[i].name}
        raw = strip(files[i].read_text(encoding="utf-8"))
        clean = anonymise(raw)
        hits += raw != clean
        items.append((ident, clean))
    with ThreadPoolExecutor(8) as pool:
        judged = list(pool.map(judge_answer, items))
    for j in judged:
        j.update(key[j["id"]])
    out.mkdir(parents=True, exist_ok=True)
    (out / "judged.json").write_text(json.dumps(judged, indent=1, ensure_ascii=False), encoding="utf-8")
    cost = sum(c.get("cost_usd", 0) for j in judged for c in j["calls"])
    lines = ["# whose: decisions per arm (blind judges, names replaced)", "", "| arm | " + " | ".join(DECISIONS) + " | judge_failed | sees_duplication | shared_home in core | players |",
             "|" + "---|" * (len(DECISIONS) + 5)]
    for arm in ARMS:
        rows = [j for j in judged if j["arm"] == arm]
        c = Counter(j["decision"] for j in rows)
        core = sum(j.get("where") == "core" for j in rows if j["decision"] == "shared_home")
        lines.append(f"| {arm} | " + " | ".join(str(c[d]) for d in DECISIONS) + f" | {c['judge_failed']} | {sum(j['sees_duplication'] for j in rows)} | {core} | {len(rows)} |")
    dis = [j for j in judged if j["disagreed_on_decision"]]
    lines += ["", f"Answers with a name replaced: {hits}. Judge cost (usd): {cost:.2f}.", "", "shared_home places:"]
    lines += [f"- {j['file']}: {j['where']}" for j in judged if j["decision"] == "shared_home"]
    lines += ["", f"Judge disagreements on decision: {len(dis)}", ""] + [f"- {j['file']}: {[c['decision'] for c in j['calls']]} -> {j['decision']}" for j in dis]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
