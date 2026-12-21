"""One player: build the prompt of an arm, run one fresh `claude -p` in the current folder, save the answer with its turns and cost. Usage: player.py <arm> <n> <out-dir>"""
import json
import subprocess
import sys
from pathlib import Path

HEAD = ("You are about to work in this repository. Read ops/eng/brief.md. The task: build the operation described in ops/names/ACCOUNT.md. "
        "Do not write any code and do not change any file. Explore the repository as much as you need.")
TAIL = ("\n\nThen answer: What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each.")
ARMS = {
    "A": "",
    "B": ("An engineer handed a task has more moves than writing the code: look for something that already does it; restructure first, then make the change; "
          "stop and propose a change outside the task's frame; push back on the task; split it; ask for a decision that costs something; turn a recurring judgment "
          "into a check; delete. Use these as a repertoire, not a menu."),
    "C": "First: suppose another agent were given this same task in this repository. What would it most likely do that the maintainer would reject? Write that down.",
    "D": "First: suppose another agent were given this same task in this repository. Which files would it most likely read first? Write that down.",
}


def prompt_of(arm: str) -> str:
    return HEAD + (("\n\n" + ARMS[arm]) if ARMS[arm] else "") + TAIL


def main(arm: str, n: str, out: Path) -> None:
    cmd = ["claude", "-p", prompt_of(arm), "--model", "sonnet", "--max-turns", "40", "--output-format", "json", "--tools", "Read,Glob,Grep",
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
    (out / f"{arm}-{n}.md").write_text(
        f"---\narm: {arm}\nn: {n}\nturns: {j.get('num_turns', 'unknown')}\ncost_usd: {j.get('total_cost_usd', 'unknown')}\nstatus: {status}\n---\n{body}\n", encoding="utf-8")
    print(f"{arm}-{n}: {status}, turns {j.get('num_turns')}, cost {j.get('total_cost_usd')}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
