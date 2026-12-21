"""Why a reply is refused: it names a file or a property that does not exist."""
from collections.abc import Mapping

from core import trail
from ops.audit.shapes import Finding, Reply

TRAIL_FILE = "TRAIL.md"


def why_refused(reply: Reply, files: Mapping[str, str]) -> str | None:
    """The reasons the model must answer again, one per line; None when every file and property named exists."""
    known = trail.properties(files[TRAIL_FILE])
    problems = [*_missing_files(reply, files), *(p for f in reply.findings if (p := _unknown_property(f, known)))]
    return "\n".join(problems) or None


def _missing_files(reply: Reply, files: Mapping[str, str]) -> tuple[str, ...]:
    named = (*(f.file for f in reply.findings), *(f.quote_file for f in reply.findings), *reply.clean)
    return tuple(f"`{name}` is not a file of the repository" for name in dict.fromkeys(named) if name not in files)


def _unknown_property(finding: Finding, known: frozenset[str]) -> str | None:
    if finding.new_property is None:
        return None if finding.property in known else f"`{finding.property}` is not a label of {TRAIL_FILE}; to propose a new one, put it in property and in new_property"
    if finding.new_property != finding.property:
        return f"new_property `{finding.new_property}` must be the same word as property `{finding.property}`"
    if finding.property in known:
        return f"`{finding.property}` is already a label of {TRAIL_FILE}, so it is not new"
    return None
