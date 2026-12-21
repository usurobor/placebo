"""Which findings stand: those whose quotation is in the file it is quoted from."""
from collections.abc import Mapping

from ops.audit.shapes import FileGroup, Finding, ReportedFinding


def get_kept_findings(findings: tuple[Finding, ...], files: Mapping[str, str]) -> tuple[Finding, ...]:
    return tuple(f for f in findings if f.quote in files[f.quote_file])


def get_groups_by_file(findings: tuple[Finding, ...]) -> tuple[FileGroup, ...]:
    return tuple(FileGroup(file=name, findings=tuple(_to_reported(f) for f in findings if f.file == name))
                 for name in sorted({f.file for f in findings}))


def get_proposed_properties(findings: tuple[Finding, ...]) -> tuple[str, ...]:
    return tuple(sorted({f.new_property for f in findings if f.new_property is not None}))


def _to_reported(f: Finding) -> ReportedFinding:
    return ReportedFinding(sentence=f.sentence, property=f.property, proposed=f.new_property is not None, quote_file=f.quote_file, quote=f.quote)
