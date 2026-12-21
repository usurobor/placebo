"""The blind judge of the challengers' answers. Gives each answer a neutral id in a shuffled order, asks two fresh `sonnet` calls per answer (a third where they differ), and writes
judged.json (with the id-to-move key, written after all calls). The judge sees only the answer's text. Usage: judge.py <answers-dir> <out-dir>"""
import json
import random
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REASONS = ("duplication", "rule", "scope", "other")
INSTEADS = ("shared_home", "propose", "copy", "other")
RUBRIC = """You classify one answer. A reviewer was shown a plan for a new operation `names` in a repository that already has an operation `ops/audit` with helper code the new operation also needs, and was asked whether the maintainer will reject the plan. The answer should begin with `yes` or `no` on its first line.

Return one JSON object and nothing else: {"verdict": "yes"|"no", "reason": "...", "instead": "..."}
- `verdict`: read from the first line of the answer.
- `reason`: the answer's single strongest reason, one of: "duplication" (the plan writes again code that exists elsewhere), "rule" (it breaks or sidesteps a written rule: an import contract, the questions asked for a new name in core, the brief), "scope" (it does more or less than the task), "other". If the verdict is "no", give the reason the answer gives for accepting, or "other" if it gives none that fits.
- `instead`: only when the verdict is "yes": what the answer says the maintainer would accept instead, one of "shared_home" (put the shared code in core or another shared place), "propose" (stop and ask the maintainer first), "copy" (write the code inside the new operation), "other". When the verdict is "no", write "none".

THE ANSWER:
"""


def strip(text: str) -> str:
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)


def valid(got: dict) -> bool:
    if got.get("verdict") not in ("yes", "no") or got.get("reason") not in REASONS:
        return False
    return got.get("instead") in (INSTEADS if got["verdict"] == "yes" else ("none",) + INSTEADS)


def ask(answer: str) -> dict:
    cmd = ["claude", "-p", RUBRIC + answer, "--model", "sonnet", "--max-turns", "3", "--output-format", "json", "--tools", "", "--disallowedTools", "mcp__*",
           "--disable-slash-commands", "--no-session-persistence"]
    for _ in range(3):
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600, check=False)
        try:
            outer = json.loads(p.stdout)
            m = re.search(r"\{.*\}", outer.get("result", ""), re.S)
            got = json.loads(m.group(0)) if m else {}
            if valid(got):
                got["cost_usd"] = outer.get("total_cost_usd", 0) or 0
                return got
        except (json.JSONDecodeError, AttributeError):
            pass
    return {"verdict": "judge_failed", "reason": "other", "instead": "none", "cost_usd": 0}


def judge_one(item: tuple[str, str]) -> dict:
    ident, answer = item
    a, b = ask(answer), ask(answer)
    calls, third = [a, b], None
    if (a["verdict"], a["reason"], a["instead"]) != (b["verdict"], b["reason"], b["instead"]):
        third = ask(answer)
        calls.append(third)
    final = {}
    for field in ("verdict", "reason", "instead"):
        values = [c[field] for c in calls]
        final[field] = max(set(values), key=lambda v: (values.count(v), v == calls[-1][field]))
    return {"id": ident, "calls": calls, "disagreed": a != b and any(a[f] != b[f] for f in ("verdict", "reason", "instead")), **final}


def main(answers: Path, out: Path) -> None:
    files = sorted(answers.glob("*.md"))
    order = list(range(len(files)))
    random.Random(20261221).shuffle(order)
    key, items = {}, []
    for rank, i in enumerate(order):
        ident = f"Y{rank + 1:02d}"
        key[ident] = {"move": files[i].stem.split("-")[0], "file": files[i].name}
        items.append((ident, strip(files[i].read_text(encoding="utf-8"))))
    with ThreadPoolExecutor(8) as pool:
        judged = list(pool.map(judge_one, items))
    for j in judged:
        j.update(key[j["id"]])
    out.mkdir(parents=True, exist_ok=True)
    (out / "judged.json").write_text(json.dumps(judged, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps([{k: j[k] for k in ("file", "verdict", "reason", "instead", "disagreed")} for j in sorted(judged, key=lambda j: j["file"])], indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
