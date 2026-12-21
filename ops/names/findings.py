"""Pure: what a finding is, which files the model may name, why a reply is refused, and whether each quotation is in the file it names."""
import posixpath
import re
from collections.abc import Mapping
from typing import Protocol, Self

from core.shape import Shape, Text


class Finding(Shape):
    file: Text
    name: Text
    taken_for: Text
    better: Text
    quote: Text


class NamesOutput(Shape):
    findings: tuple[Finding, ...]

    @classmethod
    def example(cls) -> Self:
        return cls(findings=(Finding(file="core/store.py", name="flush", taken_for="writes the buffer to disk; it only empties the buffer",
                                     better="clear", quote="store.flush()"),))


class CheckedFinding(Finding):
    quote_found: bool


class Reply(Protocol):
    """What the operation needs of the model's reply: its value, and the turns and cost that made it."""
    @property
    def value(self) -> NamesOutput: ...
    @property
    def turns(self) -> int | None: ...
    @property
    def cost_usd(self) -> float | None: ...


def python_files_of(folder: str, files: Mapping[str, str]) -> tuple[str, ...]:
    """The Python files directly in a folder written from the repository's root, sorted."""
    return tuple(sorted(p for p in files if p.endswith(".py") and posixpath.dirname(p) == folder))


def reason_refused(out: NamesOutput, folder: str, files: Mapping[str, str]) -> str | None:
    """Why the whole output is refused: a finding names a file that is not a Python file of the folder, or a name that does not occur in its file. None when it is accepted."""
    readable = python_files_of(folder, files)
    for f in out.findings:
        path = posixpath.normpath(f.file)
        if path not in readable:
            return f"file {f.file!r} is not a Python file of {folder!r}, written from the repository's root"
        if f.name not in files[path]:
            return f"name {f.name!r} does not occur in {f.file!r}"
    return None


def get_findings(output: NamesOutput, files: Mapping[str, str]) -> tuple[CheckedFinding, ...]:
    """Each finding of the output with whether its quotation is in the file it names."""
    return tuple(CheckedFinding(**f.model_dump(), quote_found=quotation_is_in_file(files, f)) for f in output.findings)


def quotation_is_in_file(files: Mapping[str, str], f: Finding) -> bool:
    text = files.get(posixpath.normpath(f.file))
    return text is not None and collapse_whitespace(f.quote) in collapse_whitespace(text)


def collapse_whitespace(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()
