"""Pure: what a finding is, why a reply of findings is refused, and whether each quotation is in the file it names."""
import posixpath
import re
from collections.abc import Mapping
from typing import Protocol, Self

from core import trail
from core.shape import Shape, Text
from ops.audit import TRAIL


class Finding(Shape):
    file: Text
    property: Text
    sentence: Text
    quote: Text
    quote_file: Text
    new_property: Text | None = None


class AuditOutput(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[str, ...]

    @classmethod
    def example(cls) -> Self:
        return cls(findings=(Finding(file="README.md", property="linked", sentence="The figure 85% is linked to reports that do not contain it.",
                                     quote="85% of runs", quote_file="FINDINGS.md"),),
                   clean=("GLOSSARY.md",))


class CheckedFinding(Finding):
    quote_found: bool


class Reply(Protocol):
    """What the audit needs of the model's reply: its value, and the turns and cost that made it."""
    @property
    def value(self) -> AuditOutput: ...
    @property
    def turns(self) -> int | None: ...
    @property
    def cost_usd(self) -> float | None: ...


def reason_refused(out: AuditOutput, files: Mapping[str, str]) -> str | None:
    """Why the whole output is refused: a finding names a file that is not in the repository, or a property that is neither a row of TRAIL.md nor declared as new; or a file listed as clean is not in the repository or has a finding. None when it is accepted."""
    known = trail.properties(files.get(TRAIL, ""))
    for f in out.findings:
        if file_text(files, f.file) is None:
            return f"file {f.file!r} is not a file of the repository, written from its root"
        if f.new_property is not None and (f.new_property != f.property or f.new_property in known):
            return f"new_property {f.new_property!r} must equal property {f.property!r} and not be a row of {TRAIL}"
        if f.new_property is None and f.property not in known:
            return f"property {f.property!r} is not a row of {TRAIL} and is not declared in new_property"
    for name in out.clean:
        if file_text(files, name) is None:
            return f"clean file {name!r} is not a file of the repository, written from its root"
        if any(posixpath.normpath(name) == posixpath.normpath(f.file) for f in out.findings):
            return f"clean file {name!r} also has a finding"
    return None


def get_findings(output: AuditOutput, files: Mapping[str, str]) -> tuple[CheckedFinding, ...]:
    """Each finding of the output with whether its quotation is in the file it names."""
    return tuple(CheckedFinding(**f.model_dump(), quote_found=quotation_is_in_file(files, f)) for f in output.findings)


def quotation_is_in_file(files: Mapping[str, str], f: Finding) -> bool:
    text = file_text(files, f.quote_file)
    return text is not None and collapse_whitespace(f.quote) in collapse_whitespace(text)


def file_text(files: Mapping[str, str], path: str) -> str | None:
    """The text of the file at a path written from the repository's root; None when the path leaves the repository or names no file."""
    path = posixpath.normpath(path)
    return None if path.startswith("/") or path == ".." or path.startswith("../") else files.get(path)


def collapse_whitespace(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()
import tools
