"""Pure: what makes a reply refused: a file or a property it names that does not exist."""
from collections.abc import Mapping

from ops.audit.shapes import Finding, Reply


def _unknown_files(finding: Finding, files: Mapping[str, str]) -> tuple[str, ...]:
    return tuple(f"`{path}` is not a file of the repository" for path in (finding.file, finding.quote_file) if path not in files)


def _unknown_property(finding: Finding, properties: frozenset[str]) -> tuple[str, ...]:
    proposed = finding.new_property == finding.property
    return () if finding.property in properties or proposed else (
        f"`{finding.property}` is not a property of TRAIL.md; to propose a new one, put the same word in property and new_property",)


def _problems_of(finding: Finding, files: Mapping[str, str], properties: frozenset[str]) -> tuple[str, ...]:
    return (*_unknown_files(finding, files), *_unknown_property(finding, properties))


def get_refusal(reply: Reply, files: Mapping[str, str], properties: frozenset[str]) -> str | None:
    """Every problem of the reply, one per line; None when it names only what exists."""
    problems = (
        *(f"finding about `{f.file}`: {p}" for f in reply.findings for p in _problems_of(f, files, properties)),
        *(f"clean: `{path}` is not a file of the repository" for path in reply.clean if path not in files),
    )
    return "\n".join(problems) or None
