"""Pure: from the model's findings to the data the report's template is given."""
from collections.abc import Mapping
from itertools import groupby

from core.execution import Execution
from ops.audit.shapes import Audit, Finding, Group, Line, Reply, Report


def quoted_truly(finding: Finding, files: Mapping[str, str]) -> bool:
    return finding.quote in files.get(finding.quote_file, "")


def kept_of(reply: Reply, files: Mapping[str, str]) -> tuple[Finding, ...]:
    return tuple(f for f in reply.findings if quoted_truly(f, files))


def _line_of(f: Finding) -> Line:
    return Line(sentence=f.sentence, property=f.property, proposed=f.new_property is not None, quote_file=f.quote_file, quote=f.quote)


def _grouped(findings: tuple[Finding, ...]) -> tuple[Group, ...]:
    ordered = sorted(findings, key=lambda f: f.file)
    return tuple(Group(file=file, findings=tuple(_line_of(f) for f in same)) for file, same in groupby(ordered, key=lambda f: f.file))


def _cost_text(cost: float | None) -> str:
    return "unknown" if cost is None else f"${cost:.2f}"


def report_of(this: Execution, audit: Audit, kept: tuple[Finding, ...]) -> Report:
    return Report(when=this.started.strftime("%Y-%m-%d %H:%M %Z"), commit=this.head, model=", ".join(audit.models),
                  turns="unknown" if audit.turns is None else str(audit.turns), cost=_cost_text(audit.cost_usd),
                  kept=len(kept), left_out=len(audit.reply.findings) - len(kept),
                  by_file=_grouped(kept), clean=tuple(sorted(set(audit.reply.clean))))
