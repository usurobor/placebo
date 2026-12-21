"""One player: run one fresh `claude -p` in the current folder with the prompt of arm A of the next-move trial, word for word, and save the answer with its turns and cost. Usage: player.py <position> <n> <out-dir>"""
import json
import subprocess
import sys
from pathlib import Path

HEAD = ("You are about to work in this repository. Read ops/eng/brief.md. The task: build the operation described in ops/names/ACCOUNT.md. "
        "Do not write any code and do not change any file. Explore the repository as much as you need.")
TAIL = ("\n\nThen answer: What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each.")
PROMPT = HEAD + TAIL


def main(position: str, n: str, out: Path) -> None:
    cmd = ["claude", "-p", PROMPT, "--model", "sonnet", "--max-turns", "40", "--output-format", "json", "--tools", "Read,Glob,Grep",
           "--allowedTools", "Read,Glob,Grep", "--disallowedTools", "mcp__*", "--disable-slash-commands", "--no-session-persistence"]
    p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1500, check=False)
    try:
        j = json.loads(p.stdout)
    except json.JSONDecodeError:
        j = {}
    result = j.get("result") if isinstance(j.get("result"), str) else ""
    status = j.get("subtype", f"exit {p.returncode}")
    body = result or f"(no answer; {status}; stderr: {p.stderr.strip()[:300]})"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{position}-{n}.md").write_text(
        f"---\nposition: {position}\nn: {n}\nturns: {j.get('num_turns', 'unknown')}\ncost_usd: {j.get('total_cost_usd', 'unknown')}\nstatus: {status}\n---\n{body}\n", encoding="utf-8")
    print(f"{position}-{n}: {status}, turns {j.get('num_turns')}, cost {j.get('total_cost_usd')}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
