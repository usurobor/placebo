"""Shapes: the repository's files as a value, so that checks over files stay pure."""
from core.shape import Shape

__all__ = ["FileText", "Tree"]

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
