"""The repository's files as a value, so that checks over files stay pure. `read_tree` is the one place that reads them."""
import pathlib

from ops.core.shapes import Shape

SKIP = {".git", "__pycache__", ".mypy_cache"}


class FileText(Shape):
    path: str
    text: str


class Tree(Shape):
    files: tuple[FileText, ...]

    def text(self, path: str) -> str | None:
        return next((f.text for f in self.files if f.path == path), None)

    def with_files(self, changed: tuple[FileText, ...]) -> "Tree":
        """A new tree in which each changed file replaces the file of that path, or is added."""
        paths = {f.path for f in changed}
        return Tree(files=tuple(f for f in self.files if f.path not in paths) + changed)


def read_tree(root: pathlib.Path) -> Tree:
    out: list[FileText] = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if SKIP & set(rel.parts) or not p.is_file() or p.stat().st_size > 2_000_000:
            continue
        try:
            out.append(FileText(path=rel.as_posix(), text=p.read_text()))
        except UnicodeDecodeError:
            continue
    return Tree(files=tuple(out))
