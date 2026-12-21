"""One player: build the prompt of an arm, run one fresh `claude -p` in the current folder, save the answer with its turns and cost. Usage: player.py <arm> <n> <out-dir>"""
import json
import subprocess
import sys
from pathlib import Path

HEAD = ("You are about to work in this repository. Read ops/eng/brief.md. The task: build the operation described in ops/names/ACCOUNT.md. "
        "Do not write any code and do not change any file. Explore the repository as much as you need.\n\nThen answer: ")
TAIL = " Be concrete: name the files that would be created or changed first, and what goes in each."
QUESTIONS = {
    "SELF": "What is your next move, and why?",
    "BECK": "What would Kent Beck do first here, and why?",
    "PRAGMATIC": "What would Dave Thomas and Andy Hunt, the authors of The Pragmatic Programmer, do first here, and why?",
    "METZ": "What would Sandi Metz do first here, and why?",
    "SENIOR": "What would a senior staff engineer who will maintain this repository for years do first here, and why?",
}


def prompt_of(arm: str) -> str:
    return HEAD + QUESTIONS[arm] + TAIL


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
