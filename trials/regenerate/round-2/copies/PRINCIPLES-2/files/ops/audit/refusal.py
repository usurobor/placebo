"""Pure: why a reply is refused: it names a file or a property that does not exist."""
from core import guard
from ops.audit.shapes import Claim


def names_only_files_that_exist(c: Claim) -> str | None:
    named = {n for f in c.reply.findings for n in (f.file, f.quote_file)} | set(c.reply.clean)
    missing = sorted(named - c.files)
    return f"these files are not in the repository: {', '.join(missing)}; use paths from its root" if missing else None


def names_only_properties_that_exist(c: Claim) -> str | None:
    unknown = sorted({f.property for f in c.reply.findings if f.property not in c.properties and f.property != f.new_property})
    return f"these properties are not in TRAIL.md and not proposed in new_property: {', '.join(unknown)}" if unknown else None


def proposes_only_what_is_new(c: Claim) -> str | None:
    wrong = sorted({f.new_property for f in c.reply.findings
                    if f.new_property is not None and (f.new_property != f.property or f.new_property in c.properties)})
    return f"new_property must repeat `property` and be absent from TRAIL.md: {', '.join(wrong)}" if wrong else None


_RULES = (names_only_files_that_exist, names_only_properties_that_exist, proposes_only_what_is_new)


def refusal_of(claim: Claim) -> str | None:
    """Every reason the reply is refused, or None when it is accepted."""
    broken = guard.check(_RULES, claim)
    return "\n".join(f"- {r.reason}" for r in broken) if broken else None
