#!/usr/bin/env python3
"""Append one progress line: log.py STEP STATUS [NOTE]. Times are UTC."""
import json, sys, datetime, pathlib
p = pathlib.Path(__file__).resolve().parent.parent / "progress.jsonl"
line = {"ts": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "step": sys.argv[1], "status": sys.argv[2], "note": sys.argv[3] if len(sys.argv) > 3 else ""}
with p.open("a") as f:
    f.write(json.dumps(line) + "\n")
print(line)
