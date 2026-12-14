#!/usr/bin/env python3
"""Mechanical facts about the skills and their properties. No model involved."""
import difflib, json, pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
skills = {p.stem: json.loads(p.read_text()) for p in sorted((root / "skills").glob("*.json"))}
shared = {p.stem: json.loads(p.read_text()) for p in sorted((root / "skills" / "properties").glob("*.json"))}

own, uses = [], {k: [] for k in shared}
for name, s in skills.items():
    for p in s["properties"]:
        if "use" in p:
            uses.setdefault(p["use"], []).append(name)
        else:
            own.append((name, p))

print(f"skills: {len(skills)}; own properties: {len(own)}; shared properties: {len(shared)}")
print(f"schema: {len((root / 'skills' / 'skill.cue').read_text().splitlines())} lines")
for k, users in uses.items():
    if k not in shared:
        print(f"BROKEN: '{k}' is used by {', '.join(users)} and does not exist")
    elif len(users) < 2:
        print(f"shared too early: '{k}' has {len(users)} user(s); the rule is two")
for i, (sa, pa) in enumerate(own):
    for sb, pb in own[i + 1:]:
        r = difflib.SequenceMatcher(None, pa["statement"].lower(), pb["statement"].lower()).ratio()
        if sa != sb and r > 0.6:
            print(f"candidate to share ({r:.2f}): {sa}: '{pa['statement']}' ~ {sb}: '{pb['statement']}'")
for name, p in own + [(k, v) for k, v in shared.items()]:
    if not any(c["by"] == "script" for c in p["verify"]):
        print(f"reader only: {name}: '{p['statement']}'")
for name, s in skills.items():
    if len(s["properties"]) > 7:
        print(f"long: {name} has {len(s['properties'])} properties")
registry = (root / "skills" / "README.md").read_text()
for m in re.finditer(r"^\| (.+?) \| \[(.+?)\]\((.+?)\) \|", registry, re.M):
    target = m.group(3)
    if not target.endswith(".md") or target.startswith("../ops/") or (root / "skills" / target).with_suffix(".json").exists():
        continue
    print(f"not yet properties: {m.group(1)} ({target})")
