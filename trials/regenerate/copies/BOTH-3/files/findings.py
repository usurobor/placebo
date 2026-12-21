"""Pure: the shapes of the model's reply, the check of a quotation against its file, and the refusal of a reply that names what does not exist."""
import posixpath
from collections.abc import Mapping
from typing import Protocol

from core import shape, trail
from ops.audit import TRAIL


class Finding(shape.Shape):
    file: shape.Text      # the file the finding is about, from the repository root
    property: shape.Text      # the row of TRAIL.md the file breaks
    sentence: shape.Text      # what is wrong, in one sentence
    quote: shape.Text      # words quoted from quote_file as evidence
    quote_file: shape.Text      # the file the quotation is from, from the repository root
    new_property: shape.Text | None = None      # set when the property is proposed and is not yet a row of TRAIL.md


class AuditOutput(shape.Shape):
    findings: tuple[Finding, ...]      # every finding, in the order found
    clean: tuple[str, ...]      # files the model read and found fine

    @classmethod
    def example(cls) -> "AuditOutput":
        """One valid reply, for the model to see the form."""
        return cls(findings=(Finding(file="README.md", property="linked", sentence="The figure 85% is linked to reports that do not contain it.",
                                     quote="85% of runs", quote_file="FINDINGS.md"),),
                   clean=("GLOSSARY.md",))


class CheckedFinding(Finding):
    quote_found: bool      # the quotation is in quote_file, whitespace aside


class Reply(Protocol):
    """What is needed of the model's answer."""
    @property
    def value(self) -> AuditOutput: ...
    @property
    def turns(self) -> int | None: ...
    @property
    def cost_usd(self) -> float | None: ...


def file_text(files: Mapping[str, str], path: str) -> str | None:
    """The text of the repository file at `path`, or None when there is none or the path leaves the repository."""
    normal = posixpath.normpath(path)
    if normal.startswith("/") or normal == ".." or normal.startswith("../"):
        return None
    return files.get(normal)


def collapse_whitespace(text: str) -> str:
    """The text with each run of whitespace made one space, and no space at its ends."""
    return " ".join(text.split())


def quotation_is_in_file(finding: Finding, files: Mapping[str, str]) -> bool:
    """Whether the quotation of the finding is in the file it names, whitespace aside."""
    text = file_text(files, finding.quote_file)
    return text is not None and collapse_whitespace(finding.quote) in collapse_whitespace(text)


def get_findings(out: AuditOutput, files: Mapping[str, str]) -> tuple[CheckedFinding, ...]:
    """The findings in their order, each with whether its quotation was found."""
    return tuple(CheckedFinding(**dict(f), quote_found=quotation_is_in_file(f, files)) for f in out.findings)


def reason_refused(out: AuditOutput, files: Mapping[str, str]) -> str | None:
    """Why the reply is refused, or None when it is accepted."""
    known = trail.properties(files.get(TRAIL, ""))
    for f in out.findings:
        if file_text(files, f.file) is None:
            return f"file {f.file!r} is not a file of the repository, written from its root"
        if f.new_property is not None and (f.new_property != f.property or f.new_property in known):
            return f"new_property {f.new_property!r} must equal property {f.property!r} and not be a row of TRAIL.md"
        if f.new_property is None and f.property not in known:
            return f"property {f.property!r} is not a row of TRAIL.md and is not declared in new_property"
    found_in = {posixpath.normpath(f.file) for f in out.findings}
    for name in out.clean:
        if file_text(files, name) is None:
            return f"clean file {name!r} is not a file of the repository, written from its root"
        if posixpath.normpath(name) in found_in:
            return f"clean file {name!r} also has a finding"
    return None
