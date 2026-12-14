#!/usr/bin/env python3
"""Append today's process measures to ops/log/metrics.csv. No model involved. One row per day."""
import csv, datetime, json, pathlib, re, subprocess

root = pathlib.Path(__file__).resolve().parent.parent
out = root / "ops" / "log" / "metrics.csv"
today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
sh = lambda *a: subprocess.run(a, cwd=root, capture_output=True, text=True).stdout

kinds = re.findall(r"^\| .+? \| (script|model) \|", "".join(p.read_text() for p in (root / "ops").glob("*.md")), re.M)
jl = lambda p: [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
inbox, triage = jl(root / "sources" / "inbox.jsonl"), jl(root / "sources" / "triage.jsonl")
skills = [json.loads(p.read_text()) for p in (root / "skills").glob("*.json")]
checks = [c for s in skills for p in s["properties"] if "verify" in p for c in p["verify"]]
queue = re.findall(r"^\| \d+ \| (\d+ \w+ \d{4}) \|", (root / "QUEUE.md").read_text(), re.M)
ages = [(datetime.date.fromisoformat(today) - datetime.datetime.strptime(d, "%d %b %Y").date()).days for d in queue]
row = {
    "date": today,
    "cases": len(list((root / "cases").glob("R[0-9][0-9][0-9]-*"))),
    "inbox_items": len(inbox),
    "inbox_untriaged": len(inbox) - len({t["id"] for t in triage}),
    "takes": sum(t["verdict"] == "take" for t in triage),
    "steps_script": kinds.count("script"),
    "steps_model": kinds.count("model"),
    "skills": len(skills),
    "library_types": len(re.findall(r"^#\w+: ", (root / "properties" / "library.cue").read_text(), re.M)),
    "checks_script": sum(c["by"] == "script" for c in checks),
    "checks_reader": sum(c["by"] == "reader" for c in checks),
    "trials_reported": len(list((root / "trials").glob("*/REPORT.md"))),
    "queue_open": len(queue),
    "queue_oldest_days": max(ages) if ages else 0,
    "commits_24h": len(sh("git", "log", "--since=24 hours ago", "--oneline").splitlines()),
    "check_failures": int(re.search(r"(\d+) failure", sh("python3", "ops/check.py")).group(1)),
}
rows = list(csv.DictReader(out.open())) if out.exists() else []
rows = [r for r in rows if r["date"] != today] + [{k: str(v) for k, v in row.items()}]
with out.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader(); w.writerows(rows)
print(", ".join(f"{k} {v}" for k, v in row.items()))
