import pathlib, re, shutil, subprocess, sys, tempfile
import trail

LINK = re.compile(r"\]\(([^)\s]+)\)")
NUMBER = re.compile(r"\b\d+(?:[.,]\d+)*\b")

def numbers(text):
    return set(NUMBER.findall(LINK.sub("]()", text)))

def verify(out, ctx):
    """Apply the edits to a copy of the repository; reject the whole change on any failure. Returns the new text of each file."""
    root = ctx["root"]
    bad = [p for p in out["properties"] if p not in trail.words(root)]
    if bad:
        raise ValueError(f"properties not in TRAIL.md: {bad}")
    with tempfile.TemporaryDirectory() as tmp:
        copy = pathlib.Path(tmp) / "repo"
        shutil.copytree(root, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        for e in out["edits"]:
            rel = pathlib.PurePosixPath(e["file"])
            if rel.is_absolute() or ".." in rel.parts or "runs" in rel.parts or rel.name == "PREDICTIONS.md":
                raise ValueError(f"{e['file']}: edits to this path are not allowed")
            path = copy / rel
            if not path.is_file():
                raise ValueError(f"{e['file']}: no such file")
            text = path.read_text()
            if text.count(e["old"]) != 1:
                raise ValueError(f"{e['file']}: `old` occurs {text.count(e['old'])} times, not once: {e['old'][:80]!r}")
            for n in sorted(numbers(e["new"]) - numbers(e["old"])):
                linked = [(path.parent / t.split("#")[0]) for t in LINK.findall(e["new"]) if not re.match(r"[a-z]+:", t)]
                if not any(p.is_file() and copy.resolve() in p.resolve().parents and n in numbers(p.read_text()) for p in linked):
                    raise ValueError(f"{e['file']}: the number {n} is in the new text but in no file that the new text links to")
            path.write_text(text.replace(e["old"], e["new"]))
        if ctx.get("run_tests", True):
            r = subprocess.run([sys.executable, "tools/test_tools.py"], cwd=copy, capture_output=True, text=True)
            if r.returncode:
                raise ValueError("tests fail after the edits:\n" + (r.stdout + r.stderr)[-1500:])
        return {"files": {e["file"]: (copy / e["file"]).read_text() for e in out["edits"]}}
