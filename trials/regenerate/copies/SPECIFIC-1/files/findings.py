"""Pure: the findings of the model, and the checks on them."""
import posixpath
import re
from collections.abc import Mapping
from typing import Protocol

from base.shape import Shape, Text
from core import trail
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
    def example(cls) -> "AuditOutput":
        return cls(findings=(Finding(file="README.md", property="linked", sentence="The figure 85% is linked to reports that do not contain it.",
                                     quote="85% of runs", quote_file="FINDINGS.md"),), clean=("GLOSSARY.md",))


class CheckedFinding(Finding):
    quote_found: bool


class Reply(Protocol):
    value: AuditOutput
    turns: int | None
    cost_usd: float | None


def file_text(files: Mapping[str, str], path: str) -> str | None:
    p = posixpath.normpath(path)
    if p.startswith("/") or p == ".." or p.startswith("../"):
        return None
    return files.get(p)


def collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def quotation_is_in_file(f: Finding, files: Mapping[str, str]) -> bool:
    text = file_text(files, f.quote_file)
    return text is not None and collapse_whitespace(f.quote) in collapse_whitespace(text)


def get_findings(out: AuditOutput, files: Mapping[str, str]) -> tuple[CheckedFinding, ...]:
    return tuple(CheckedFinding(**f.model_dump(), quote_found=quotation_is_in_file(f, files)) for f in out.findings)


def reason_refused(out: AuditOutput, files: Mapping[str, str]) -> str | None:
    known = trail.properties(files.get(TRAIL, ""))
    for f in out.findings:
        if file_text(files, f.file) is None:
            return f"file {f.file!r} is not a file of the repository, written from its root"
        if f.new_property is not None and (f.new_property != f.property or f.new_property in known):
            return f"new_property {f.new_property!r} must equal property {f.property!r} and not be a row of TRAIL.md"
        if f.new_property is None and f.property not in known:
            return f"property {f.property!r} is not a row of TRAIL.md and is not declared in new_property"
    found = {posixpath.normpath(f.file) for f in out.findings}
    for name in out.clean:
        if file_text(files, name) is None:
            return f"clean file {name!r} is not a file of the repository, written from its root"
        if posixpath.normpath(name) in found:
            return f"clean file {name!r} also has a finding"
    return None
