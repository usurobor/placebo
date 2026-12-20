"""Shapes: the repository's files as a value, so that checks over files stay pure; what a step hands back to be written; the outcome of a test run."""
from typing import Callable

from core.tree import FileText as FileText, Tree as Tree      # re-exported: every import of these from here keeps working
from legacy.shapes import Shape


class Files(Shape):
    """What a file-writing step hands back: the new text of each file, and the commit message."""
    files: tuple[FileText, ...]
    message: str


class Outcome(Shape):
    code: int
    text: str


TestRunner = Callable[[tuple[FileText, ...]], Outcome]      # runs the tests on a copy of the repository with these files replaced
