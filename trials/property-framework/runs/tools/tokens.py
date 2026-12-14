#!/usr/bin/env python3
"""Record the token count the Agent tool reported for a seat, and write meta.json per run.

  tokens.py RUNS SEAT=TOKENS [SEAT=TOKENS ...]    append to RUNS/tokens.jsonl
  tokens.py RUNS --meta                            write meta.json beside each skill or findings file

The counts are typed in from each Agent call's usage line (subagent_tokens), in the order the calls were made.
"""
import json, pathlib, sys
runs = pathlib.Path(sys.argv[1])
seats = {}
for line in (runs / "seats.jsonl").read_text().splitlines():
    r = json.loads(line); seats[r["seat"]] = r
if sys.argv[2] != "--meta":
    with (runs / "tokens.jsonl").open("a") as f:
        for pair in sys.argv[2:]:
            seat, n = pair.split("=")
            assert seat in seats, seat
            f.write(json.dumps({"seat": seat, "tokens": int(n)}) + "\n")
    sys.exit()
tok = {}
for line in (runs / "tokens.jsonl").read_text().splitlines():
    r = json.loads(line); tok[r["seat"]] = r["tokens"]
meta = {}
for sid, r in seats.items():
    if r["arm"].startswith("calibration") or sid not in tok: continue
    m = meta.setdefault((r["source"], r["arm"], r["repeat"]), {})
    m["writer_tokens" if r["kind"] == "write" else "checker_tokens"] = tok[sid]
    m["writer_seat" if r["kind"] == "write" else "checker_seat"] = sid
for (source, arm, repeat), m in sorted(meta.items()):
    d = runs / source / arm / repeat
    d.mkdir(parents=True, exist_ok=True)
    (d / "meta.json").write_text(json.dumps(m, sort_keys=True) + "\n")
print(len(meta), "meta.json files written")
