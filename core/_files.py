"""Shapes: the repository's files as a value, so that checks over files stay pure. What an operation may ask of it is one question: the text of a file."""
from core._shape import Shape


class FileText(Shape):
    path: str
    text: str


class Files(Shape):
    """The files git tracks at the commit a run looks at."""
    tracked: tuple[FileText, ...]

    def text(self, path: str) -> str | None:
        """The text of the tracked file at `path`, or None when there is no such file."""
        return next((f.text for f in self.tracked if f.path == path), None)
