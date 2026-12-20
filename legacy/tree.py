"""Shapes: the repository's files as a value, so that checks over files stay pure; what a step hands back to be written; the outcome of a test run."""
from typing import Callable

from core.files import FileText as FileText      # re-exported: every import of it from here keeps working
from legacy.shapes import Shape


class Tree(Shape):
    files: tuple[FileText, ...]

    def text(self, path: str) -> str | None:
        return next((f.text for f in self.files if f.path == path), None)

    def with_files(self, changed: tuple[FileText, ...]) -> "Tree":
        """A new tree in which each changed file replaces the file of that path, or is added."""
        paths = {f.path for f in changed}
        return Tree(files=tuple(f for f in self.files if f.path not in paths) + changed)


class Files(Shape):
    """What a file-writing step hands back: the new text of each file, and the commit message."""
    files: tuple[FileText, ...]
    message: str


class Outcome(Shape):
    code: int
    text: str


TestRunner = Callable[[tuple[FileText, ...]], Outcome]      # runs the tests on a copy of the repository with these files replaced
