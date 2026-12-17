#!/usr/bin/env python3
"""Mechanical checks on the casebook. Exit 1 on any failure."""
import csv, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
fails = []
sources = (root / "sources" / "SOURCES.md").read_text()
index = (root / "cases" / "README.md").read_text()
sections = ["## 1. Source", "## 2. Question", "## 3. Result", "## 4. Design",
            "## 5. Checklist", "## 6. What this project takes", "## 7. Verification"]

for d in sorted((root / "cases").glob("R[0-9][0-9][0-9]-*")):
    cid = d.name[:4]
    case = d / "CASE.md"
    if not case.exists():
        fails.append(f"{d.name}: no CASE.md"); continue
    text = case.read_text()
    for s in sections:
        if s not in text:
            fails.append(f"{d.name}: missing section '{s}'")
    ver = text.split("## 7. Verification")[-1].strip()
    if len(ver) < 200 or ver.startswith("Pending"):
        fails.append(f"{d.name}: verification section is empty or pending")
    if len(re.findall(rf"^\| {cid} \|", sources, re.M)) != 2:
        fails.append(f"{cid}: needs one row in each table of sources/SOURCES.md")
    if not re.search(rf"^\| {cid} \|.*`[0-9a-f]{{64}}`", sources, re.M):
        fails.append(f"{cid}: no SHA-256 in sources/SOURCES.md")
    if f"({d.name}/CASE.md)" not in index:
        fails.append(f"{cid}: not listed in cases/README.md")
    for n in range(1, 19):
        if not re.search(rf"^\| C{n} \|", text, re.M):
            fails.append(f"{d.name}: checklist row C{n} missing")
    # Sections 1 to 5 report the paper. Phrases of judgment belong in section 6.
    for m in re.finditer(r"should have|ought to|biases the|biased the|would have been better|we recommend|we suggest|we take",
                         text.split("## 6.")[0], re.I):
        fails.append(f"{d.name}: judgment phrase '{m.group(0)}' before section 6; move it there or quote the paper")
    for m in re.finditer(r"^\| (C\d+) \| [^|]* \| ([^|]*?) \|", text, re.M):
        if m.group(2) not in ("Reported", "Partly", "Not stated"):
            fails.append(f"{d.name}: {m.group(1)} verdict '{m.group(2)}' is not Reported, Partly or Not stated")
    rows = d / "rows.csv"
    if rows.exists():
        for i, r in enumerate(csv.DictReader(rows.open()), 2):
            try:
                if not 0 <= int(r["passes"]) <= int(r["runs"]):
                    fails.append(f"{d.name}/rows.csv line {i}: passes outside 0..runs")
            except (KeyError, ValueError):
                fails.append(f"{d.name}/rows.csv line {i}: bad row")

# Every runbook declares its steps by kind, and every model step says why a script cannot do it.
for rb in sorted((root / "ops").glob("*.md")):
    if rb.name in ("README.md", "DESIGN-CHECK.md"):
        continue
    text = rb.read_text()
    if "## Steps by kind" not in text:
        fails.append(f"ops/{rb.name}: no 'Steps by kind' table"); continue
    block = text.split("## Steps by kind", 1)[1].split("\n## ", 1)[0]
    for m in re.finditer(r"^\| (.+?) \| (\w+) \| (.*?) \|$", block, re.M):
        step, kind, why = m.groups()
        if kind == "Kind":
            continue
        if kind not in ("script", "model"):
            fails.append(f"ops/{rb.name}: step '{step}' has kind '{kind}'")
        if kind == "model" and len(why.strip()) < 10:
            fails.append(f"ops/{rb.name}: model step '{step}' gives no reason")
# Skills are data (skills/NAME.json) checked against skills/skill.cue by the workflow.
# Here: the generated Markdown is current, and each skill is in the registry.
import subprocess
if subprocess.run([sys.executable, "ops/render_skills.py", "--check"], cwd=root).returncode:
    fails.append("skills: generated Markdown is stale; run python3 ops/render_skills.py")
for sk in sorted((root / "skills").glob("*.json")):
    if f"({sk.stem}.md)" not in (root / "skills" / "README.md").read_text():
        fails.append(f"skills/{sk.name}: not listed in skills/README.md")
# Every script we wrote has a build-or-borrow row.
borrow = (root / "ops" / "log" / "build-or-borrow.md").read_text()
for py in sorted((root / "ops").glob("*.py")):
    if py.name not in ("render_skills.py",) and f"`ops/{py.name}`" not in borrow:
        fails.append(f"ops/{py.name}: no row in ops/log/build-or-borrow.md")
# Every instruction text a model follows is listed in the skills registry.
registry = (root / "skills" / "README.md").read_text()
for rb in sorted((root / "ops").glob("*.md")):
    if rb.name != "README.md" and f"ops/{rb.name}" not in registry:
        fails.append(f"ops/{rb.name}: not listed in skills/README.md")

urls = [l for l in (root / "sources" / "urls.txt").read_text().splitlines()
        if l.strip() and not l.startswith("#")]
if urls:
    print(f"note: {len(urls)} URL(s) waiting in sources/urls.txt")
for f in fails:
    print("FAIL", f)
print(f"{len(fails)} failure(s)")
sys.exit(1 if fails else 0)
