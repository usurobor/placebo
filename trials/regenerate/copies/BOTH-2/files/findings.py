"""Pure: the shapes of the model's reply, the check that refuses a reply, and the check of each quotation against its file."""
import posixpath
import re
from collections.abc import Mapping
from typing import Protocol

from core import shape, trail
from ops.audit import TRAIL


class Finding(shape.Shape):
    file: shape.Text      # the text that needs correction, from the repository root
    property: shape.Text      # the row of TRAIL.md the finding is an instance of, or the new word
    sentence: shape.Text      # what the text says and what the evidence shows instead
    quote: shape.Text      # an exact quotation from quote_file
    quote_file: shape.Text      # the file the quotation is copied from, from the repository root
    new_property: shape.Text | None = None      # the same word as property when it is proposed as a new row of TRAIL.md


class AuditOutput(shape.Shape):
    findings: tuple[Finding, ...]      # every problem the model demonstrated
    clean: tuple[str, ...]      # files in scope that were checked and found fine

    @classmethod
    def example(cls) -> "AuditOutput":
        """One valid reply, to show the model the form."""
        return cls(
            findings=(Finding(file="README.md", property="linked", sentence="The figure 85% is linked to reports that do not contain it.",
                              quote="85% of runs", quote_file="FINDINGS.md"),),
            clean=("GLOSSARY.md",),
        )


class CheckedFinding(Finding):
    quote_found: bool      # the quotation is in quote_file, whitespace collapsed


class Reply(Protocol):
    """What is needed of the model's answer."""
    value: AuditOutput
    turns: int | None
    cost_usd: float | None


def file_text(files: Mapping[str, str], path: str) -> str | None:
    """The text of a file of the repository named from its root, or None when there is none or the path leaves the repository."""
    normal = posixpath.normpath(path)
    if normal.startswith("/") or normal == ".." or normal.startswith("../"):
        return None
    return files.get(normal)


def collapse_whitespace(text: str) -> str:
    """The text with each run of whitespace made one space, and stripped."""
    return re.sub(r"\s+", " ", text).strip()


def quotation_is_in_file(finding: Finding, files: Mapping[str, str]) -> bool:
    """Whether the finding's quotation is in its quote_file, whitespace collapsed."""
    text = file_text(files, finding.quote_file)
    return text is not None and collapse_whitespace(finding.quote) in collapse_whitespace(text)


def get_findings(output: AuditOutput, files: Mapping[str, str]) -> tuple[CheckedFinding, ...]:
    """The findings in order, each with whether its quotation was found."""
    return tuple(CheckedFinding(**f.model_dump(), quote_found=quotation_is_in_file(f, files)) for f in output.findings)


def reason_refused(output: AuditOutput, files: Mapping[str, str]) -> str | None:
    """Why the reply is refused, or None when it is accepted."""
    known = trail.properties(files.get(TRAIL, ""))
    for f in output.findings:
        if file_text(files, f.file) is None:
            return f"file {f.file!r} is not a file of the repository, written from its root"
        if f.new_property is not None and (f.new_property != f.property or f.new_property in known):
            return f"new_property {f.new_property!r} must equal property {f.property!r} and not be a row of TRAIL.md"
        if f.new_property is None and f.property not in known:
            return f"property {f.property!r} is not a row of TRAIL.md and is not declared in new_property"
    found = {posixpath.normpath(f.file) for f in output.findings}
    for name in output.clean:
        if file_text(files, name) is None:
            return f"clean file {name!r} is not a file of the repository, written from its root"
        if posixpath.normpath(name) in found:
            return f"clean file {name!r} also has a finding"
    return None
