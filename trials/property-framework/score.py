#!/usr/bin/env python3
"""Score checker findings against a seeding key. No model involved.

  score.py KEY.json FINDINGS.json        one run: recall, false alarms
  score.py --table RUNS_DIR              every run under RUNS_DIR, as CSV rows

KEY.json:      {"doc-a": [12, 30], "doc-b": [7], "doc-clean": []}     seeded line numbers per document
FINDINGS.json: {"doc-a": [12, 18], "doc-b": [], "doc-clean": [4]}     line numbers the checker reported
A finding matches a seeded violation when it names the same document and the same line.
A document missing from the findings counts as no findings. A run with no findings file scores recall 0.
"""
import csv, json, pathlib, sys

def score(key: dict[str, list[int]], found: dict[str, list[int]]) -> dict[str, float | int | None]:
    seeded = sum(len(v) for v in key.values())
    hit = sum(len(set(key[d]) & set(found.get(d, []))) for d in key)
    false = sum(len(set(found.get(d, [])) - set(key[d])) for d in key)
    return {"seeded": seeded, "found": hit, "recall": round(hit / seeded, 3) if seeded else None, "false_alarms": false}

if __name__ == "__main__":
    if sys.argv[1] == "--table":
        w = csv.writer(sys.stdout)
        w.writerow(["source", "arm", "repeat", "seeded", "found", "recall", "false_alarms", "writer_tokens", "checker_tokens", "status"])
        for run in sorted(pathlib.Path(sys.argv[2]).glob("*/*/*")):       # source/arm/repeat
            if not run.is_dir():
                continue
            key = json.loads((run.parent.parent / "key.json").read_text())
            f = run / "findings.json"
            try:
                found = json.loads(f.read_text()) if f.exists() else {}
                status = "ok" if f.exists() else "no findings file"
            except ValueError:
                found, status = {}, "unreadable findings"
            meta = json.loads((run / "meta.json").read_text()) if (run / "meta.json").exists() else {}
            s = score(key, found)
            w.writerow([run.parent.parent.name, run.parent.name, run.name, s["seeded"], s["found"], s["recall"],
                        s["false_alarms"], meta.get("writer_tokens", ""), meta.get("checker_tokens", ""), status])
    else:
        print(json.dumps(score(json.loads(open(sys.argv[1]).read()), json.loads(open(sys.argv[2]).read()))))
