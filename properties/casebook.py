#!/usr/bin/env python3
"""The casebook of each leaf property, derived from the assessments in exemplars/. No model involved.

A leaf's casebook is every finding about it: subjects that pass and subjects that fail, with evidence.
Target per leaf: 3 passes and 3 fails, with at least one of each held out from tuning.
"""
import json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
defs = {d["name"]: d for d in (json.loads(p.read_text()) for p in (root / "properties" / "defs").glob("*.json"))}
cases = {n: [] for n, d in defs.items() if "verify" in d}
for p in sorted((root / "exemplars").glob("*/*.json")):
    a = json.loads(p.read_text())
    for f in a["findings"]:
        cases.setdefault(f["property"], []).append((f["verdict"], a["held_out"], a["subject"]["name"]))
short = 0
for name in sorted(cases):
    c = cases[name]
    n = lambda v, h=None: sum(1 for x in c if x[0] == v and (h is None or x[1] == h))
    ready = n("pass") >= 3 and n("fail") >= 3 and n("pass", True) >= 1 and n("fail", True) >= 1
    short += not ready
    print(f"{name}: {n('pass')} pass ({n('pass', True)} held out), {n('fail')} fail ({n('fail', True)} held out)"
          f"{'' if ready else '  <- short of 3 and 3'}")
    for v, h, s in c:
        print(f"    {v:7} {s}{' [held out]' if h else ''}")
print(f"{short} of {len(cases)} leaves are short of a full casebook")
