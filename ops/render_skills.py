#!/usr/bin/env python3
"""Render each skills/NAME.json to skills/NAME.md. With --check, fail if any rendering is stale."""
import json, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent

def render(s):
    out = [f"# {s['title']}", "",
           f"<!-- Generated from {s['name']}.json by ops/render_skills.py. Edit the JSON. -->", "",
           s["purpose"], ""]
    for n, p in enumerate(s["properties"], 1):
        out += [f"### {n}. {p['statement']}", "", f"**Why.** {p['why']}", "", "**Verify.**", ""]
        out += [f"- By {c['by']}: {c['how']}" for c in p["verify"]]
        out += ["", f"- ❌ {p['miss']}", f"- ✅ {p['fix']}", ""]
    return "\n".join(out)

stale = []
for src in sorted((root / "skills").glob("*.json")):
    text = render(json.loads(src.read_text()))
    dst = src.with_suffix(".md")
    if "--check" in sys.argv:
        if not dst.exists() or dst.read_text() != text:
            stale.append(dst.name)
    else:
        dst.write_text(text)
if stale:
    print("stale:", ", ".join(stale)); sys.exit(1)
