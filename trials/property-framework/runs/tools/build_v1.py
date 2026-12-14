#!/usr/bin/env python3
"""Build runs/guidance/v1.md: the framework as rendered text, from the files at commit 4aebe23.
Parts, in order: the Format section of skills/README.md, skills/skill.cue, ops/PROPERTIES.md,
and the shared property rendered the way ops/render_skills.py renders a property."""
import json, pathlib, re, subprocess
C = "4aebe23"
root = pathlib.Path(__file__).resolve().parents[4]
def show(path):
    return subprocess.run(["git", "show", f"{C}:{path}"], cwd=root, check=True, capture_output=True, text=True).stdout
readme = show("skills/README.md")
fmt = re.search(r"^## Format\n(.*?)(?=^## )", readme, re.S | re.M).group(1).strip()
cue = show("skills/skill.cue").rstrip()
runbook = show("ops/PROPERTIES.md").strip()
runbook = re.sub(r"^(#+) ", lambda m: "#" + m.group(1) + " ", runbook, flags=re.M)   # one level down
runbook = re.sub(r"^## Properties\n", "## The properties runbook\n", runbook)
p = json.loads(show("skills/properties/located-claim.json"))
lib = [f"### {p['statement']}", "", f"**Why.** {p['why']}", "", "**Verify.**", ""]
lib += [f"- By {c['by']}: {c['how']}" for c in p["verify"]]
lib += ["", f"- ❌ {p['miss']}", f"- ✅ {p['fix']}"]
text = "\n".join([
    "# How skills are written here", "",
    "## Format", "", fmt, "",
    "## The schema: skill.cue", "", "```cue", cue, "```", "",
    runbook, "",
    "## The library of shared properties", "", "One shared property so far: `located-claim`.", "",
    *lib, ""])
out = root / "trials/property-framework/runs/guidance/v1.md"
out.write_text(text)
print(out, len(text.split()), "words")
