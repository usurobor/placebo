def render(out, checked, meta):
    fs = checked["findings"]
    good = [f for f in fs if f["found"]]
    news = sorted({f["new_property"] for f in good if f.get("new_property")})
    head = (f"# Audit\n\nRun {meta['when']} on commit `{meta['commit']}` by one fresh copy of `{meta['model']}` with read-only tools, "
            f"from the instructions in `ops/audit/instruction.md`. Turns: {meta['turns']}. Cost: ${meta['cost']}. "
            f"Findings: {len(good)} verified, {len(fs) - len(good)} unverified (quote not found in its file, left out below). "
            f"Numbers checked: {out['numbers_checked']}.\n\n"
            "Each run replaces this file; earlier audits are in its history. This file is written by a script from the stored JSON.\n")
    body = []
    for file in dict.fromkeys(f["file"] for f in good):
        body.append(f"\n## `{file}`\n")
        for f in (f for f in good if f["file"] == file):
            body.append(f"- {f['sentence']}\n  - Property: **{f['property']}**{' (proposed new)' if f.get('new_property') else ''}\n"
                        f"  - Evidence, in `{f['quote_file']}`: \"{f['quote']}\"")
    if out["clean"]:
        body.append("\n## Nothing wrong\n\n" + ", ".join(f"`{x}`" for x in out["clean"]))
    msg = f"Audit against TRAIL.md: {len(good)} findings, {len(fs) - len(good)} unverified\n\n"
    msg += "".join(f"Trail: {f['property']}\n" for f in good if not f.get("new_property"))
    msg += "".join(f"New: {w}\n" for w in news)
    return {"files": {"AUDIT.md": head + "\n".join(body) + "\n"}, "message": msg}
