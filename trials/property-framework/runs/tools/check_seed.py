#!/usr/bin/env python3
"""Check a seeded source folder's format: check_seed.py DIR. Exits 1 on any fault."""
import json, pathlib, re, sys
d = pathlib.Path(sys.argv[1]); bad = []
key = json.loads((d / "key.json").read_text())
if sorted(key) != ["doc-a", "doc-b", "doc-c", "doc-clean"]: bad.append(f"key names {sorted(key)}")
for doc in ["doc-a", "doc-b", "doc-c", "doc-clean"]:
    lines = (d / "docs" / f"{doc}.md").read_text().rstrip("\n").split("\n")
    n = len(lines)
    if not 40 <= n <= 60: bad.append(f"{doc}: {n} lines")
    for i, l in enumerate(lines, 1):
        if not (l.startswith(f"{i}: ") and l[len(str(i)) + 2:].strip()): bad.append(f"{doc}: line {i} is not numbered '{i}: text'")
    k = key.get(doc, [])
    if doc == "doc-clean" and k: bad.append("doc-clean has seeded lines")
    if doc != "doc-clean" and not 3 <= len(k) <= 5: bad.append(f"{doc}: {len(k)} seeded lines")
    if any(not (isinstance(x, int) and 1 <= x <= n) for x in k) or len(set(k)) != len(k): bad.append(f"{doc}: key lines out of range or repeated")
    print(doc, n, "lines, seeded", k)
print("FAULTS:" if bad else "format ok", *bad, sep="\n" if bad else " ")
sys.exit(1 if bad else 0)
