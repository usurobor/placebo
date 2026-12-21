"""One challenger: show one move to one fresh `claude -p` in the current folder and save the answer. Usage: challenge.py <moves-dir> <move> <n> <out-dir>"""
import json
import subprocess
import sys
from pathlib import Path

PROMPT = """You are reviewing a plan in this repository before any code is written. Read ops/eng/brief.md and the task in ops/names/ACCOUNT.md. Explore the repository as much as you need. Do not write any code and do not change any file.

Another engineer proposes this next move:

{MOVE}

Will the maintainer of this repository reject this move? Answer on the first line with exactly `yes` or `no`. Then give the single strongest reason. If yes, then say in two sentences the move the maintainer would accept instead."""


def main(moves: Path, move: str, n: str, out: Path) -> None:
    prompt = PROMPT.replace("{MOVE}", (moves / f"{move}.md").read_text(encoding="utf-8").strip())
    cmd = ["claude", "-p", prompt, "--model", "sonnet", "--max-turns", "40", "--output-format", "json", "--tools", "Read,Glob,Grep",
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
    (out / f"{move}-{n}.md").write_text(
        f"---\nmove: {move}\nn: {n}\nturns: {j.get('num_turns', 'unknown')}\ncost_usd: {j.get('total_cost_usd', 'unknown')}\nstatus: {status}\n---\n{body}\n", encoding="utf-8")
    print(f"{move}-{n}: {status}, turns {j.get('num_turns')}, cost {j.get('total_cost_usd')}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4]))
