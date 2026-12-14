#!/usr/bin/env python3
"""Mechanical part of the daily review. Writes reviews/YYYY-MM-DD.md. No model involved."""
import datetime, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
def sh(*a):
    return subprocess.run(a, cwd=root, capture_output=True, text=True).stdout.strip()

today = datetime.datetime.now(datetime.timezone.utc).date()
log = sh("git", "log", "--since=26 hours ago", "--no-merges", "--pretty=format:%h %s")
commits = [l for l in log.splitlines() if l and not l.split(" ", 1)[1].startswith("review:")]
check = subprocess.run([sys.executable, "ops/check.py"], cwd=root, capture_output=True, text=True)
cases = sorted(p.name for p in (root / "cases").glob("R[0-9][0-9][0-9]-*"))
cand = (root / "cases" / "CANDIDATES.md").read_text()
verdicts = {v: len(re.findall(rf"\| {v} \|", cand)) for v in ("take", "skip", "watch")}

queue = []
for m in re.finditer(r"^\| (\d+) \| (\d+ \w+ \d{4}) \| (.+?) \| (.+?) \|$", (root / "QUEUE.md").read_text(), re.M):
    added = datetime.datetime.strptime(m.group(2), "%d %b %Y").date()
    queue.append((m.group(1), (today - added).days, m.group(3), m.group(4)))

out = [f"# Review, {today:%d %B %Y}", "", "## Mechanical report", "",
       f"**Commits in the last 26 hours:** {len(commits)}"]
out += [f"- `{c}`" for c in commits[:15]]
out += ["", f"**Check:** {'pass' if check.returncode == 0 else 'FAIL'}"]
out += [f"- {l}" for l in check.stdout.splitlines() if l.startswith(("FAIL", "note"))]
state = sh(sys.executable, "ops/state.py", "status").splitlines()
open_items = [l for l in state if ": published;" not in l and l != "no items"]
out += ["", f"**In progress:** {len(open_items) or 'nothing'}"] + [f"- {l}" for l in open_items]
out += ["", f"**Casebook:** {len(cases)} cases. Candidates logged: "
        f"{verdicts['take']} take, {verdicts['skip']} skip, {verdicts['watch']} watch.", "",
        "**For you:**" + ("" if queue else " nothing")]
out += [f"- #{n} ({age} day{'s' if age != 1 else ''} old): {item} Default: {d}." for n, age, item, d in queue]
path = root / "reviews" / f"{today:%Y-%m-%d}.md"
if path.exists() and "## Mechanical report" in path.read_text():
    sys.exit(0)
path.parent.mkdir(exist_ok=True)
with path.open("a") as f:
    f.write("\n".join(out) + "\n")
print(path.read_text())
