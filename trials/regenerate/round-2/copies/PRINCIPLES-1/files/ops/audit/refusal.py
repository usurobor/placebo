"""What makes a reply unacceptable: a file or a property that does not exist. Pure."""
from collections.abc import Callable, Collection

from ops.audit.shapes import Finding, Reply


def _missing_files(reply: Reply, files: Collection[str]) -> tuple[str, ...]:
    named = (*(f.file for f in reply.findings), *(f.quote_file for f in reply.findings), *reply.clean)
    return tuple(dict.fromkeys(n for n in named if n not in files))


def _unknown_property(finding: Finding, known: frozenset[str]) -> str | None:
    if finding.new_property is None:
        return None if finding.property in known else finding.property
    proposal_is_sound = finding.new_property == finding.property and finding.property not in known and "\n" not in finding.property
    return None if proposal_is_sound else finding.property


def _unknown_properties(reply: Reply, known: frozenset[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(p for f in reply.findings if (p := _unknown_property(f, known)) is not None))


def refusal_of(files: Collection[str], known: frozenset[str]) -> Callable[[Reply], str | None]:
    """The check for `llm.generate`: None when every file exists and every property is a row of TRAIL.md or a well-formed proposal."""
    def refuse(reply: Reply) -> str | None:
        reasons = (
            *(f"the file `{n}` does not exist in the repository" for n in _missing_files(reply, files)),
            *(f"`{p}` is not a property of TRAIL.md; use its exact label, or put the same new word in property and new_property, and a proposal must not repeat a label of TRAIL.md"
              for p in _unknown_properties(reply, known)),
        )
        return "\n".join(reasons) or None
    return refuse
