import re
import trail

def squash(s):
    return re.sub(r"\s+", " ", s).strip()

def verify(out, ctx):
    """Reject the whole output if a property is neither a row of TRAIL.md nor declared as new. Mark each finding's quote found or not."""
    root, rows = ctx["root"], trail.words(ctx["root"])
    checked = []
    for f in out["findings"]:
        new = f.get("new_property")
        if new is not None and (new != f["property"] or new in rows):
            raise ValueError(f"new_property {new!r} must equal property {f['property']!r} and not be a row of TRAIL.md")
        if new is None and f["property"] not in rows:
            raise ValueError(f"property {f['property']!r} is not a row of TRAIL.md and is not declared in new_property")
        path = (root / f["quote_file"]).resolve()
        found = root in path.parents and path.is_file() and squash(f["quote"]) in squash(path.read_text())
        checked.append({**f, "found": found})
    return {"findings": checked}
