"""Edits that an operation returns, applied to a copy of the repository and checked there by the tests."""
import ast, pathlib, re, shutil, subprocess, sys, tempfile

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

def apply(copy, edits, ok, create=False):
    """Apply {file, old, new} edits under `copy`. `ok(path)` says which files an edit may touch; evidence (runs/, PREDICTIONS, REQUEST.md) never.
    `old` must occur exactly once; an empty `old` creates a new file when `create` is true. A number in new .md text must appear in a file it links to."""
    for e in edits:
        rel = pathlib.PurePosixPath(e["file"])
        if rel.is_absolute() or ".." in rel.parts or "runs" in rel.parts or rel.name in ("PREDICTIONS.md", "REQUEST.md") or not ok(rel):
            raise ValueError(f"{e['file']}: an edit to this path is not allowed here")
        path = copy / rel
        if e["old"] == "" and create and not path.exists():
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

def run_tests(copy):
    r = subprocess.run([sys.executable, "tools/test_tools.py"], cwd=copy, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

def copy_of(root, tmp):
    copy = pathlib.Path(tmp) / "repo"
    shutil.copytree(root, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    return copy
