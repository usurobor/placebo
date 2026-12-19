import pathlib, tempfile
import edits, trail

def fix_ok(rel):
    """A fix may change code and operations, never the tests, their fixtures or the evidence."""
    return rel.parts[0] in ("tools", "ops") and rel != pathlib.PurePosixPath("tools/test_tools.py") and "fixtures" not in rel.parts

def doc_ok(rel):
    return rel.suffix == ".md" and rel.parts[0] != "ops"

def verify(out, ctx):
    """On a copy of the repository: apply `edits`, then run the tests, which must pass. `ctx["fix"]` (the request is a failing test) allows code under
    tools/ and ops/ except tools/test_tools.py and fixtures/; without it only documents (.md outside ops/) may change. Returns the new text of each file touched."""
    root = ctx["root"]
    bad = [p for p in out["properties"] if p not in trail.words(root)]
    if bad:
        raise ValueError(f"properties not in TRAIL.md: {bad}")
    with tempfile.TemporaryDirectory() as tmp:
        copy = edits.copy_of(root, tmp)
        edits.apply(copy, out["edits"], fix_ok if ctx.get("fix") else doc_ok)
        if ctx.get("run_tests", True):
            code, text = edits.run_tests(copy)
            if code:
                raise ValueError("tests fail after the edits:\n" + text[-1500:])
        return {"files": {f: (copy / f).read_text() for f in dict.fromkeys(e["file"] for e in out["edits"])}}
