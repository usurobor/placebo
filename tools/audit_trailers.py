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
ALIASES = {"stale": "current", "unlinked numbers": "linked"}

def normal(word):
    """Map a negated or variant form onto the trail's word: inconsistent -> consistent, unlinked -> linked."""
    word = ALIASES.get(word, word)
    for prefix in ("in", "un"):
        if word.startswith(prefix) and word[len(prefix):] in words:
            return word[len(prefix):]
    return word

# A finding names its property on a line holding the word "Property", in any of the forms seen so far:
# `Property: **word**`, `**Property:** word`, `Property: word (a note)`.
for line in audit.read_text().splitlines():
    m = re.search(r"Property\W*?:\W*(.+)", line)
    if not m:
        continue
    found = re.split(r"[.(]", m.group(1).replace("*", ""))[0]
    for word in (w.strip().lower() for w in re.split(r"[,/]| and ", found)):
        if word and "`" not in word and len(word.split()) <= 3:
            word = normal(word)
            print(("Trail: " if word in words else "New: ") + word)
