"""Edits that a step returns, applied to a copy of the repository held as a value. Whether the tests then pass is decided by the caller."""
import ast
import posixpath
import re
from pathlib import PurePosixPath
from typing import Callable

from ops.core.shapes import Shape, Text
from ops.core.step import Rejected
from ops.core.tree import FileText, Tree

LINK = re.compile(r"\]\(([^)\s]+)\)")
NUMBER = re.compile(r"\b\d+(?:[.,]\d+)*\b")
FAIL = re.compile(r"^FAIL (\w+)", re.M)


class Edit(Shape):
    file: Text
    old: str
    new: str


def numbers(text: str) -> set[str]:
    return set(NUMBER.findall(LINK.sub("]()", text)))


class TestDef(Shape):
    name: str
    source: str


def test_defs(text: str) -> tuple[TestDef, ...]:
    """The test functions of a Python source. A source that does not parse has none."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return ()
    return tuple(TestDef(name=n.name, source=ast.get_source_segment(text, n) or "") for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"))


def _one(tree: Tree, e: Edit, ok: Callable[[PurePosixPath], bool], create: bool) -> Tree | Rejected:
    rel = PurePosixPath(e.file)
    if rel.is_absolute() or ".." in rel.parts or "runs" in rel.parts or rel.name in ("PREDICTIONS.md", "REQUEST.md") or not ok(rel):
        return Rejected(f"{e.file}: an edit to this path is not allowed here")
    text = tree.text(e.file)
    if e.old == "" and create and text is None:
        return tree.with_files((FileText(path=e.file, text=e.new),))
    if text is None:
        return Rejected(f"{e.file}: no such file")
    if text.count(e.old) != 1 or not e.old:
        return Rejected(f"{e.file}: `old` occurs {text.count(e.old)} times, not once: {e.old[:80]!r}")
    if rel.suffix == ".md":
        for n in sorted(numbers(e.new) - numbers(e.old)):
            linked = [posixpath.normpath(posixpath.join(posixpath.dirname(e.file), t.split("#")[0])) for t in LINK.findall(e.new) if not re.match(r"[a-z]+:", t)]
            if not any(not p.startswith("..") and (tree.text(p) or "") and n in numbers(tree.text(p) or "") for p in linked):
                return Rejected(f"{e.file}: the number {n} is in the new text but in no file that the new text links to")
    return tree.with_files((FileText(path=e.file, text=text.replace(e.old, e.new)),))


def apply(tree: Tree, edits: tuple[Edit, ...], ok: Callable[[PurePosixPath], bool], create: bool = False) -> Tree | Rejected:
    """Apply the edits in order. `ok(path)` says which files an edit may touch; evidence (runs/, PREDICTIONS, REQUEST.md) never.
    `old` must occur exactly once; an empty `old` creates a new file when `create` is true. A number in new .md text must appear in a file it links to."""
    for e in edits:
        result = _one(tree, e, ok, create)
        if isinstance(result, Rejected):
            return result
        tree = result
    return tree
