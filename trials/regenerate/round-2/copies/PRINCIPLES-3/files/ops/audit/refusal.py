"""Pure: why a reply is refused: it names a file or a property that does not exist."""
from collections.abc import Callable, Mapping

from ops.audit.shapes import Finding, Reply


def _missing_files(finding: Finding, files: Mapping[str, str]) -> tuple[str, ...]:
    return tuple(f"`{name}` is not a file of the repository" for name in (finding.file, finding.quote_file) if name not in files)


def _unknown_property(finding: Finding, properties: frozenset[str]) -> tuple[str, ...]:
    if finding.new_property is not None:
        return () if finding.new_property == finding.property and finding.property not in properties else (
            f"`{finding.property}` and `new_property` must be one new word, not in TRAIL.md",)
    return () if finding.property in properties else (f"`{finding.property}` is not a property of TRAIL.md; use a label from its first column, or propose a new word in `property` and `new_property`",)


def _problems_of(finding: Finding, files: Mapping[str, str], properties: frozenset[str]) -> tuple[str, ...]:
    return (*_missing_files(finding, files), *_unknown_property(finding, properties))


def refusal_of(files: Mapping[str, str], properties: frozenset[str]) -> Callable[[Reply], str | None]:
    """The check of a reply, for `llm.generate`: None when it names only what exists, else every problem, one line each."""
    def refuse(reply: Reply) -> str | None:
        lines = tuple(f"- finding {n} ({f.file}): {p}" for n, f in enumerate(reply.findings, 1) for p in _problems_of(f, files, properties))
        lines += tuple(f"- clean: `{name}` is not a file of the repository" for name in reply.clean if name not in files)
        return "\n".join(lines) if lines else None
    return refuse


def is_quoted(finding: Finding, files: Mapping[str, str]) -> bool:
    return finding.quote in files[finding.quote_file]
