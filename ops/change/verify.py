import ast, pathlib, re, shutil, subprocess, sys, tempfile
import trail

LINK = re.compile(r"\]\(([^)\s]+)\)")
NUMBER = re.compile(r"\b\d+(?:[.,]\d+)*\b")
FAIL = re.compile(r"^FAIL (\w+)", re.M)

def numbers(text):
    return set(NUMBER.findall(LINK.sub("]()", text)))

def test_defs(text):
    """The test functions of a Python source: name -> source text. A source that does not parse has none."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return {}
    return {n.name: ast.get_source_segment(text, n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}

def check_path(file, kind, only_under):
    rel = pathlib.PurePosixPath(file)
    if rel.is_absolute() or ".." in rel.parts or "runs" in rel.parts or rel.name in ("PREDICTIONS.md", "REQUEST.md"):
        raise ValueError(f"{file}: edits to this path are not allowed")
    if only_under and not file.startswith(tuple(only_under)):
        raise ValueError(f"{file}: this change may edit only files under {', '.join(only_under)}")
    if kind == "test_edits" and not (file == "tools/test_tools.py" or "fixtures" in rel.parts[:-1]):
        raise ValueError(f"{file}: `test_edits` may touch only tools/test_tools.py and files under a fixtures/ folder")
    return rel

def apply(copy, edits, kind, only_under):
    for e in edits:
        rel = check_path(e["file"], kind, only_under)
        path = copy / rel
        if e["old"] == "" and kind == "test_edits" and not path.exists():          # a new fixture file
            if "fixtures" not in rel.parts[:-1]:
                raise ValueError(f"{e['file']}: only a file under a fixtures/ folder can be created")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(e["new"])
            continue
        if not path.is_file():
            raise ValueError(f"{e['file']}: no such file")
        text = path.read_text()
        if text.count(e["old"]) != 1 or not e["old"]:
            raise ValueError(f"{e['file']}: `old` occurs {text.count(e['old'])} times, not once: {e['old'][:80]!r}")
        if path.suffix == ".md":
            for n in sorted(numbers(e["new"]) - numbers(e["old"])):
                linked = [(path.parent / t.split("#")[0]) for t in LINK.findall(e["new"]) if not re.match(r"[a-z]+:", t)]
                if not any(p.is_file() and copy.resolve() in p.resolve().parents and n in numbers(p.read_text()) for p in linked):
                    raise ValueError(f"{e['file']}: the number {n} is in the new text but in no file that the new text links to")
        path.write_text(text.replace(e["old"], e["new"]))

def tests(copy):
    r = subprocess.run([sys.executable, "tools/test_tools.py"], cwd=copy, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

def verify(out, ctx):
    """On a copy of the repository: apply `test_edits` alone and run the tests, which must fail with a failure that names a test those edits added or
    changed; then apply `edits` and run the tests, which must pass. A change whose `edits` are all .md files outside ops/ may have no `test_edits`.
    `ctx["only_under"]`, when given, lists the folders the change may touch. Returns the new text of each file touched."""
    root, only_under = ctx["root"], ctx.get("only_under")
    bad = [p for p in out["properties"] if p not in trail.words(root)]
    if bad:
        raise ValueError(f"properties not in TRAIL.md: {bad}")
    code = [e["file"] for e in out["edits"] if not e["file"].endswith(".md") or e["file"].startswith("ops/")]
    if not out["test_edits"] and code:
        raise ValueError(f"`test_edits` is empty but `edits` change {code}: only .md files outside ops/ may change without a test that fails first")
    if any(e["old"] == "" for e in out["edits"]):
        raise ValueError("`old` is empty in `edits`: only `test_edits` may create a file")
    with tempfile.TemporaryDirectory() as tmp:
        copy = pathlib.Path(tmp) / "repo"
        shutil.copytree(root, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        before = test_defs((copy / "tools/test_tools.py").read_text()) if ctx.get("run_tests", True) else {}
        failing = []
        if out["test_edits"]:
            apply(copy, out["test_edits"], "test_edits", only_under)
            if ctx.get("run_tests", True):
                after = test_defs((copy / "tools/test_tools.py").read_text())
                new = {n for n, src in after.items() if before.get(n) != src}
                code_, text = tests(copy)
                failing = sorted(set(FAIL.findall(text)) & new)
                if not code_:
                    raise ValueError("the new test does not fail before the fix: the tests pass with `test_edits` alone")
                if not failing:
                    raise ValueError("the new test does not fail before the fix: the tests fail, but no test that `test_edits` added or changed is among the failures "
                                     f"(added or changed: {sorted(new) or 'none; does tools/test_tools.py parse?'}):\n" + text[-1500:])
        apply(copy, out["edits"], "edits", only_under)
        if ctx.get("run_tests", True):
            code_, text = tests(copy)
            if code_:
                raise ValueError("tests fail after the edits:\n" + text[-1500:])
        files = dict.fromkeys(e["file"] for e in [*out["test_edits"], *out["edits"]])
        return {"files": {f: (copy / f).read_text() for f in files}, "failed_before_the_fix": failing}
