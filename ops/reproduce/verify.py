import pathlib, tempfile
import edits

def test_ok(rel):
    return rel == pathlib.PurePosixPath("tools/test_tools.py") or "fixtures" in rel.parts[:-1]

def verify(out, ctx):
    """On a copy of the repository: apply the edits (tools/test_tools.py and files under fixtures/ only) and run the tests, which must fail with a
    FAIL line that names a test the edits added or changed. A test that passes does not reproduce anything."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = edits.copy_of(ctx["root"], tmp)
        before = edits.test_defs((copy / "tools/test_tools.py").read_text())
        edits.apply(copy, out["edits"], test_ok, create=True)
        after = edits.test_defs((copy / "tools/test_tools.py").read_text())
        new = {n for n, src in after.items() if before.get(n) != src}
        code, text = edits.run_tests(copy)
        if not code:
            raise ValueError("the new test does not fail: the tests pass with these edits, so nothing is reproduced")
        failing = sorted(set(edits.FAIL.findall(text)) & new)
        if not failing:
            raise ValueError(f"the tests fail, but no FAIL line names a test you added or changed (added or changed: {sorted(new) or 'none; does tools/test_tools.py parse?'}):\n" + text[-1500:])
        return {"files": {f: (copy / f).read_text() for f in dict.fromkeys(e["file"] for e in out["edits"])}, "failing": failing}
