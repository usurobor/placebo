#!/usr/bin/env python3
"""Make isolated seat folders for writers and checkers, and collect what they wrote.

  seats.py write   RUNS SEATS SOURCE ARM REPEAT     folder with source.md and guidance.md
  seats.py check   RUNS SEATS SOURCE ARM REPEAT     folder with skill.md and the four documents
  seats.py collect RUNS SEATS                       copy skill.md / findings.json back into RUNS

A seat folder's name is a hash, so it does not show the arm. A checker's documents are renamed
doc-1 to doc-4 in an order fixed by the same hash, so the file name does not show which one is clean;
collect maps the checker's answer back to doc-a, doc-b, doc-c and doc-clean.
Arm `rules` (and `calibration-before` / `calibration-after`) gives the checker the source's rules,
without the provenance header, in place of a produced skill.
The seat map (seats.jsonl in RUNS) is written by this script and never shown to a seat.
"""
import hashlib, json, pathlib, random, shutil, sys
DOCS = ["doc-a", "doc-b", "doc-c", "doc-clean"]
RULE_ARMS = ("rules", "calibration-before", "calibration-after")

def seat_id(kind, source, arm, repeat):
    return hashlib.sha256(f"pilot-2026-12-14|{kind}|{source}|{arm}|{repeat}".encode()).hexdigest()[:12]

def make(kind, runs, seats, source, arm, repeat):
    sid = seat_id(kind, source, arm, repeat)
    d = seats / sid
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    rec = {"seat": sid, "kind": kind, "source": source, "arm": arm, "repeat": repeat}
    if kind == "write":
        shutil.copy(runs / source / "source.md", d / "source.md")
        shutil.copy(runs / "guidance" / f"{arm}.md", d / "guidance.md")
    else:
        if arm in RULE_ARMS:
            (d / "skill.md").write_text((runs / source / "source.md").read_text().split("\n---\n", 1)[1].lstrip("\n"))
        else:
            shutil.copy(runs / source / arm / repeat / "skill.md", d / "skill.md")
        order = DOCS[:]
        random.Random(sid).shuffle(order)
        (d / "docs").mkdir()
        rec["docs"] = {}
        for i, doc in enumerate(order, 1):
            shutil.copy(runs / source / "docs" / f"{doc}.md", d / "docs" / f"doc-{i}.md")
            rec["docs"][f"doc-{i}"] = doc
    with (runs / "seats.jsonl").open("a") as f:
        f.write(json.dumps(rec) + "\n")
    print(d)

def collect(runs, seats):
    recs = {}
    for line in (runs / "seats.jsonl").read_text().splitlines():
        r = json.loads(line); recs[r["seat"]] = r          # the last record for a seat wins
    for sid, r in recs.items():
        d = seats / sid
        if not d.exists(): continue
        if r["arm"].startswith("calibration"):
            out = runs / r["source"] / "calibration"
        else:
            out = runs / r["source"] / r["arm"] / r["repeat"]
        if r["kind"] == "write":
            if (d / "skill.md").exists():
                out.mkdir(parents=True, exist_ok=True)
                shutil.copy(d / "skill.md", out / "skill.md")
            else:
                print("no skill.md:", sid, r["source"], r["arm"], r["repeat"])
            continue
        f = d / "findings.json"
        name = "findings.json" if not r["arm"].startswith("calibration") else f"{r['arm'].split('-')[1]}-findings.json"
        if not f.exists():
            print("no findings.json:", sid, r["source"], r["arm"], r["repeat"]); continue
        out.mkdir(parents=True, exist_ok=True)
        try:
            raw = json.loads(f.read_text())
            mapped = {r["docs"][k]: sorted(set(int(x) for x in v)) for k, v in raw.items()}
            (out / name).write_text(json.dumps({k: mapped.get(k, []) for k in DOCS}) + "\n")
        except Exception as e:                              # kept as written, so the scorer marks it unreadable
            shutil.copy(f, out / name)
            print("unreadable findings kept as written:", sid, r["source"], r["arm"], r["repeat"], e)

if __name__ == "__main__":
    runs, seats = pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    if sys.argv[1] == "collect": collect(runs, seats)
    else: make(sys.argv[1], runs, seats, *sys.argv[4:7])
