#!/usr/bin/env python3
"""The casebook of each leaf property, read from the cases/ directory beside each property. No model involved.

A leaf's casebook is every finding about it on a known, quotable subject: ones that pass and ones that fail.
Target per leaf: 3 passes and 3 fails, with at least one of each held out from tuning.

Two things are listed and never counted: this project's own framework, which is the subject under test,
and changes in this repository's own history, which are our decisions.
"""
import json, pathlib, yaml

root = pathlib.Path(__file__).resolve().parent.parent
defs = {d["name"]: d for d in (yaml.safe_load(p.read_text()) for p in (root / "properties" / "defs").glob("**/property.yaml"))}
# Properties about cases and casebooks are settled by script or by a second reader, and get no casebook themselves.
cases = {n: [] for n, d in defs.items() if d.get("by") == "reader" and n.split(".")[0] not in ("case", "casebook")}
loose = []
for p in sorted((root / "properties" / "defs").glob("**/cases/*.yaml")):
    a = yaml.safe_load(p.read_text())
    for f in a["findings"]:
        cell = (a["subject"].get("relation", "?"), f.get("mechanism", "?"))
        cases.setdefault(f["property"], []).append((f["verdict"], a["held_out"], a["subject"]["name"], cell))
        if "?" in cell or "article" not in a["subject"]:
            loose.append(f"{p.name}: needs subject.relation, subject.article and finding.mechanism")
# Cases from this repository's own history. A commit that applies a property carries the trailer
#   Property: <name>
# and a later commit can record an earlier one with
#   Property-Applied: <name> <commit>
# The commit's parent is the fail case and the commit is the pass case. The verdict is ours.
import subprocess
own = {}
log = subprocess.run(["git", "log", "--format=%H%x00%(trailers:key=Property,valueonly,separator=%x01)%x00"
                      "%(trailers:key=Property-Applied,valueonly,separator=%x01)%x02"],
                     cwd=root, capture_output=True, text=True).stdout
for entry in filter(None, (e.strip("\n") for e in log.split("\x02"))):
    sha, here, earlier = (entry.split("\x00") + ["", ""])[:3]
    applied = [(n.strip(), sha) for n in here.split("\x01") if n.strip()]
    applied += [tuple(x.split()[:2]) for x in earlier.split("\x01") if len(x.split()) >= 2]
    for name, commit in applied:
        if name in cases:
            own.setdefault(name, []).append(f"decided here: fails before {commit[:7]}, passes at {commit[:7]}")
for p in sorted((root / "assessments").glob("*.yaml")):
    a = yaml.safe_load(p.read_text())
    for f in a["findings"]:
        own.setdefault(f["property"], []).append(f"under test: {a['subject']['name']} -> {f['verdict']}")
# Lessons live in the history: a commit that changes a case says why in a line
#   Lesson: <leaf> | <subject> | <added, edited, deleted, agreed, disagreed> | <why>
lessons = {}
for line in subprocess.run(["git", "log", "--format=%h %as%n%B"], cwd=root, capture_output=True, text=True).stdout.splitlines():
    if line.startswith("Lesson: "):
        parts = [x.strip() for x in line[8:].split("|")]
        lessons.setdefault(parts[0], []).append(" | ".join(parts[1:]))
short = 0
for name in sorted(cases):
    c = cases[name]
    n = lambda v, h=None: sum(1 for x in c if x[0] == v and (h is None or x[1] == h))
    ready = n("pass") >= 3 and n("fail") >= 3 and n("pass", True) >= 1 and n("fail", True) >= 1
    short += not ready
    print(f"{name}: {n('pass')} pass ({n('pass', True)} held out), {n('fail')} fail ({n('fail', True)} held out)"
          f"{'' if ready else '  <- short of 3 and 3'}")
    for v, h, s, cell in c:
        print(f"    {v:7} {s}{' [held out]' if h else ''}  ({cell[0]}; {cell[1]})")
    for side in ("pass", "fail"):                      # casebook.diverse
        cells = [x[3] for x in c if x[0] == side]
        top = max((cells.count(k) for k in set(cells)), default=0)
        if len(cells) >= 2 and top * 2 > len(cells):
            print(f"    casebook.diverse fails on the {side} side: {top} of {len(cells)} cases share one kind and mechanism")
    for line in own.get(name, []):
        print(f"    (not counted) {line}")
    for line in lessons.get(name, []):
        print(f"    lesson: {line}")
for line in sorted(set(loose)):
    print("case not fit: " + line)
print(f"{short} of {len(cases)} leaves are short of a full casebook")
