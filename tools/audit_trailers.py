#!/usr/bin/env python3
"""Print one commit-message trailer per finding in AUDIT.md.

  python3 tools/audit_trailers.py [AUDIT.md]

A finding names its property as `Property: **word**`. A word that TRAIL.md lists is printed as `Trail: word`,
once per finding, so `git log` can count how often each property was found broken. Any other word is printed
as `New: word`: a candidate for a new row. No model is involved.
"""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
audit = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / "AUDIT.md"
words = set()
for line in (root / "TRAIL.md").read_text().splitlines():
    cells = [c.strip() for c in line.split("|")]
    if len(cells) > 2 and cells[1] and cells[1] != "Property" and not set(cells[1]) <= set("-"):
        words.add(cells[1])
for found in re.findall(r"Property:\s*\*\*([^*]+)\*\*", audit.read_text()):
    for word in (w.strip().lower() for w in re.split(r"[,/]| and ", found)):
        if word:
            print(("Trail: " if word in words else "New: ") + word)
