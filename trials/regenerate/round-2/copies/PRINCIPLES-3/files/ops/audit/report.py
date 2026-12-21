"""Pure: the audit's data, and the text of AUDIT.md rendered from it."""
from itertools import groupby

from core import template
from core.execution import Execution
from ops.audit.shapes import Finding, Group, Report, Shown, Spent


def _shown(finding: Finding) -> Shown:
    return Shown(sentence=finding.sentence, property=finding.property, proposed=finding.new_property is not None,
                 quote_file=finding.quote_file, quote=finding.quote)


def _groups(findings: tuple[Finding, ...]) -> tuple[Group, ...]:
    by_file = sorted(findings, key=lambda f: f.file)      # stable: the model's order holds inside a file
    return tuple(Group(file=name, findings=tuple(_shown(f) for f in group)) for name, group in groupby(by_file, key=lambda f: f.file))


def report_of(ex: Execution, spent: Spent, kept: tuple[Finding, ...], left_out: int, clean: tuple[str, ...]) -> Report:
    return Report(when=ex.started.strftime("%Y-%m-%d %H:%M %Z"), commit=ex.head, model=", ".join(spent.models) or "unknown model",
                  turns="unknown" if spent.turns is None else str(spent.turns),
                  cost="unknown" if spent.cost_usd is None else f"${spent.cost_usd:.2f}",
                  kept=len(kept), left_out=left_out, by_file=_groups(kept), clean=clean)


def text_of(template_text: str, report: Report) -> str:
    return template.render(template_text, report)
