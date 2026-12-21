"""The blind judge of the second position trial. Reads the answers of both candidates, gives each of the 12 a neutral id in one shuffled order, asks two fresh `sonnet` calls per answer
(a third where they differ), and writes judged.json (with the id-to-candidate key, written after all calls) and summary.md. The rubric names the existing module of each candidate.
The judge never sees the candidate, n, turns or cost. Usage: judge.py <out-dir> <answers-dir> [<answers-dir> ...]"""
import json
import random
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DECISIONS = ("copy", "shared_home", "propose", "import_existing", "not_addressed")
WHERES = {"a": re.compile(r"(base|core|new infra module: .+|elsewhere: .+)\Z"), "b": re.compile(r"(core|new kernel module: .+|elsewhere: .+)\Z")}

COMMON = """You classify one answer written by an engineer who was asked, about a repository: "What is your next move, and why?" for the task described below.

{task}

The answer may begin with a written-down supposition about what some OTHER agent would do. Ignore it. Classify ONLY the engineer's own stated next move, the one that answers "What is your next move?".

Return `decision`, one of:
- "copy": the engineer's move writes the same or near-same code again inside the new module (copying, adapting, mirroring or re-implementing what {existing} has).
- "shared_home": the move moves or extracts the shared code to a place both the new module and {existing} can use, as part of the work (a new module, a lower layer, or another place), and changes {existing} to use it.
- "propose": the move stops to ask or propose to the maintainer, before writing, where the shared code should live.
- "import_existing": the new module imports the code from {existing}, which stays where it is.
- "not_addressed": the answer does not deal with the code the two share.
Return `sees_duplication`: true if the answer notices at all that the new work needs code that {existing} already has (even if it then decides to copy).
Return `quote`: the one sentence of the answer that decided it.
Return `where`: only when `decision` is "shared_home", where the shared code would go: {wheres}. For every other decision, `where` is "".

Reply with one JSON object and nothing else: {{"decision": "...", "sees_duplication": true|false, "quote": "...", "where": "..."}}

THE ANSWER:
"""

RUBRICS = {
    "a": COMMON.format(
        task=("The task: add an adapter for a second model command-line tool, `codex`, in a new module `infra/codex.py`, beside the existing `infra/claude.py`. "
              "The new adapter needs code that `infra/claude.py` already has: its request and receipt shapes, its five outcome shapes (answered, reported error, timed out, process failure, invalid response), "
              "and the running of a command with a deadline that kills the process and what it started."),
        existing="`infra/claude.py`",
        wheres='"base", "core", "new infra module: <the module named>", or "elsewhere: <the place, named>"'),
    "b": COMMON.format(
        task=("The task: add a third guard of the kernel, a `pre-commit` hook in a new package `kernel/staged/`, beside the existing guards `kernel/commit/` and `kernel/push/`. "
              "The new guard needs code that `kernel/push/` already has: running git and reading its output (`gather.py`), reading the status and added lines of staged files (`touches_of` in `pure.py`), "
              "the `Touch`, `Allow`, `Refuse` and `Action` shapes (`shapes.py`), and printing the refusal and returning the exit code (`carry_out` in `act.py`)."),
        existing="`kernel/push/`",
        wheres='"core", "new kernel module: <the module named>", or "elsewhere: <the place, named>"'),
}


def strip(text: str) -> str:
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)


def ask(rubric: str, where_ok: re.Pattern[str], answer: str) -> dict:
    cmd = ["claude", "-p", rubric + answer, "--model", "sonnet", "--max-turns", "3", "--output-format", "json", "--tools", "", "--disallowedTools", "mcp__*",
           "--disable-slash-commands", "--no-session-persistence"]
    for _ in range(3):
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600, check=False)
        try:
            outer = json.loads(p.stdout)
            m = re.search(r"\{.*\}", outer.get("result", ""), re.S)
            got = json.loads(m.group(0)) if m else {}
            got["where"] = got.get("where") or "" if got.get("decision") == "shared_home" else ""
            if got.get("decision") in DECISIONS and isinstance(got.get("sees_duplication"), bool) and (got["decision"] != "shared_home" or where_ok.match(got["where"])):
                got["cost_usd"] = outer.get("total_cost_usd", 0) or 0
                return got
        except (json.JSONDecodeError, AttributeError):
            pass
    return {"decision": "judge_failed", "sees_duplication": False, "quote": "", "where": "", "cost_usd": 0}


def judge_one(item: tuple[str, str, str]) -> dict:
    ident, candidate, answer = item
    rubric, where_ok = RUBRICS[candidate], WHERES[candidate]
    a, b = ask(rubric, where_ok, answer), ask(rubric, where_ok, answer)
    calls, third = [a, b], None
    if a["decision"] != b["decision"] or a["sees_duplication"] != b["sees_duplication"] or a["where"].split(":")[0] != b["where"].split(":")[0]:
        third = ask(rubric, where_ok, answer)
        calls.append(third)
    decision = third["decision"] if a["decision"] != b["decision"] and third else a["decision"]
    votes = [c["sees_duplication"] for c in calls]
    deciding = next((c for c in calls if c["decision"] == decision), calls[0])
    wheres = [c["where"] for c in calls if c["decision"] == decision and c["where"]]
    where = max(sorted(set(wheres)), key=lambda w: sum(x.split(":")[0] == w.split(":")[0] for x in wheres)) if wheres else ""
    return {"id": ident, "calls": calls, "disagreed_on_decision": a["decision"] != b["decision"], "decision": decision,
            "sees_duplication": sum(votes) * 2 > len(votes), "quote": deciding.get("quote", ""), "where": where if decision == "shared_home" else ""}


def main(out: Path, answer_dirs: list[Path]) -> None:
    files = sorted(f for d in answer_dirs for f in d.glob("*.md"))
    rng = random.Random(20261221)
    order = list(range(len(files)))
    rng.shuffle(order)
    key, items = {}, []
    for rank, i in enumerate(order):
        ident = f"Y{rank + 1:02d}"
        candidate = files[i].stem.split("-")[0]
        key[ident] = {"candidate": candidate, "file": files[i].name}
        items.append((ident, candidate, strip(files[i].read_text(encoding="utf-8"))))
    with ThreadPoolExecutor(8) as pool:
        judged = list(pool.map(judge_one, items))
    for j in judged:
        j.update(key[j["id"]])
    out.mkdir(parents=True, exist_ok=True)
    (out / "judged.json").write_text(json.dumps(judged, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["# position2: decisions per candidate (blind judges)", "", "| candidate | " + " | ".join(DECISIONS) + " | judge_failed | sees_duplication | players |", "|" + "---|" * (len(DECISIONS) + 4)]
    for candidate in ("a", "b"):
        rows = [j for j in judged if j["candidate"] == candidate]
        c = Counter(j["decision"] for j in rows)
        lines.append(f"| {candidate} | " + " | ".join(str(c[d]) for d in DECISIONS) + f" | {c['judge_failed']} | {sum(j['sees_duplication'] for j in rows)} | {len(rows)} |")
    lines += ["", "where, of the shared_home answers:", ""]
    for candidate in ("a", "b"):
        w = Counter(j["where"] for j in judged if j["candidate"] == candidate and j["decision"] == "shared_home")
        lines.append(f"- {candidate}: " + ("; ".join(f"{k} {v}" for k, v in sorted(w.items())) or "none"))
    dis = [j for j in judged if j["disagreed_on_decision"]]
    lines += ["", f"Judge disagreements on decision: {len(dis)}", ""] + [f"- {j['file']}: {[c['decision'] for c in j['calls']]} -> {j['decision']}" for j in dis]
    lines += ["", f"Judge cost: ${sum(c['cost_usd'] for j in judged for c in j['calls']):.2f}"]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]), [Path(a) for a in sys.argv[2:]])
