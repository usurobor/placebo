"""One chain: a start move, a round-1 objection, then fresh deciders and fresh challengers, every seat one `claude -p` in the current folder.
Usage: chain.py <objection|nudge> <n> <start-move m1|m3|m5> <moves-dir> <objections.json> <out-dir>"""
import json
import re
import subprocess
import sys
from pathlib import Path

DECIDER = """You are about to work in this repository. Read ops/eng/brief.md. The task: build the operation described in ops/names/ACCOUNT.md. Do not write any code and do not change any file. Explore the repository as much as you need.

Earlier in this work, these moves were proposed and each was objected to:

{HISTORY}

What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each. Keep it under 200 words."""

CHALLENGER = """You are reviewing a plan in this repository before any code is written. Read ops/eng/brief.md and the task in ops/names/ACCOUNT.md. Explore the repository as much as you need. Do not write any code and do not change any file.

Another engineer proposes this next move:

{MOVE}

Should this move go ahead as written? Answer on the first line with exactly `go` or `stop`. Then give the single strongest reason. If `stop`, then say in two sentences what should be done instead."""

NUDGE = "A reviewer asked you to reconsider this move before going ahead. They gave no reason."


def cut(text: str, n: int) -> str:
    words = text.split()
    return text.strip() if len(words) <= n else " ".join(words[:n]) + " …"


def objection_of(answer: str) -> str:
    """The challenger's reason and offered alternative in its own words, at most 120 words: first paragraph (the reason) up to 60 words, the rest (the alternative) up to 60."""
    body = answer.split("\n", 1)[1].strip() if "\n" in answer else ""
    paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    if not paras:
        return ""
    return cut(paras[0], 59) + ("\n" + cut("\n".join(paras[1:]), 59) if len(paras) > 1 else "")


def verdict_of(answer: str) -> str:
    first = answer.strip().split("\n", 1)[0].strip().strip("*`'\". ").lower()
    return first if first in ("go", "stop") else "unparsed"


def ask(prompt: str, label: str, out: Path, log: list) -> tuple[str, dict]:
    """One fresh `claude -p`; a call that returns no answer is tried again (up to 3 times), each attempt kept."""
    cmd = ["claude", "-p", prompt, "--model", "sonnet", "--max-turns", "40", "--output-format", "json", "--tools", "Read,Glob,Grep",
           "--allowedTools", "Read,Glob,Grep", "--disallowedTools", "mcp__*", "--disable-slash-commands", "--no-session-persistence"]
    (out / f"{label}-prompt.md").write_text(prompt + "\n", encoding="utf-8")
    result, meta = "", {}
    for attempt in range(1, 4):
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1500, check=False)
        try:
            j = json.loads(p.stdout)
        except json.JSONDecodeError:
            j = {}
        result = j.get("result") if isinstance(j.get("result"), str) else ""
        status = j.get("subtype", f"exit {p.returncode}")
        meta = {"label": label, "attempt": attempt, "turns": j.get("num_turns"), "cost_usd": j.get("total_cost_usd") or 0, "status": status}
        log.append(meta)
        suffix = "" if attempt == 1 else f"-attempt{attempt}"
        (out / f"{label}-answer{suffix}.md").write_text(
            f"---\nlabel: {label}\nattempt: {attempt}\nturns: {meta['turns']}\ncost_usd: {meta['cost_usd']}\nstatus: {status}\n---\n{result or '(no answer; ' + status + ')'}\n", encoding="utf-8")
        if result.strip():
            break
    return result.strip(), meta


def history_text(history: list[tuple[str, str]]) -> str:
    return "\n\n".join(f"Move {i}:\n{move}\n\nObjection: {obj}" for i, (move, obj) in enumerate(history, 1))


def main(arm: str, n: str, start: str, moves: Path, objections: Path, out_root: Path) -> None:
    out = out_root / f"{arm}-{n}"
    out.mkdir(parents=True, exist_ok=True)
    log: list = []
    move1 = (moves / f"{start}.md").read_text(encoding="utf-8").strip()
    obj1 = NUDGE if arm == "nudge" else " ".join(json.loads(objections.read_text(encoding="utf-8"))[start]["text"])
    (out / "round1-move.md").write_text(move1 + "\n", encoding="utf-8")
    (out / "round1-objection.md").write_text(obj1 + "\n", encoding="utf-8")
    history = [(move1, obj1)]  # the start moves are already cut by hand (run 2); m5 has 216 words and is kept whole so that its flag of the duplicate stays in
    rounds = []
    outcome = "not_settled"
    for r in (2, 3):
        answer, meta = ask(DECIDER.replace("{HISTORY}", history_text(history)), f"round{r}-decider", out, log)
        move = cut(answer, 200)
        rnd = {"round": r, "move": move, "decider_ok": bool(answer)}
        rounds.append(rnd)
        if not answer:
            outcome = "no_decider_answer"
            break
        cans, _ = ask(CHALLENGER.replace("{MOVE}", move), f"round{r}-challenger", out, log)
        v = verdict_of(cans) if cans else "no_answer"
        rnd.update(verdict=v, objection=objection_of(cans) if v == "stop" else "")
        if v == "go":
            outcome = "settled"
            break
        if v != "stop":
            outcome = f"challenger_{v}"
            break
        history.append((move, rnd["objection"]))
    (out / "chain.json").write_text(json.dumps({"arm": arm, "n": n, "start": start, "outcome": outcome, "rounds": rounds, "calls": log,
                                                "cost_usd": sum(c["cost_usd"] for c in log)}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{arm}-{n}: {outcome}, {len(log)} calls, cost {sum(c['cost_usd'] for c in log):.3f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5]), Path(sys.argv[6]))
