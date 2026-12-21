"""From the findings kept to the text of AUDIT.md: a view built from data, rendered by the template. Pure."""
from collections.abc import Mapping

from core import template
from core.execution import Execution
from ops.audit.shapes import Finding, Group, Report, ShownFinding


def quote_is_found(files: Mapping[str, str], finding: Finding) -> bool:
    return finding.quote in files[finding.quote_file]


def _shown(finding: Finding) -> ShownFinding:
    return ShownFinding(sentence=finding.sentence, property=finding.property, proposed=finding.new_property is not None,
                        quote_file=finding.quote_file, quote=finding.quote)


def _grouped(findings: tuple[Finding, ...]) -> tuple[Group, ...]:
    return tuple(Group(file=file, findings=tuple(_shown(f) for f in findings if f.file == file))
                 for file in sorted({f.file for f in findings}))


def report_of(ex: Execution, models: tuple[str, ...], turns: int | None, cost_usd: float | None,
              kept: tuple[Finding, ...], left_out: int, clean: tuple[str, ...]) -> Report:
    return Report(when=ex.started.strftime("%Y-%m-%d %H:%M %Z"), commit=ex.head, model=", ".join(models) or "an unnamed model",
                  turns="unknown" if turns is None else str(turns),
                  cost="unknown" if cost_usd is None else f"${cost_usd:.2f}",
                  kept=len(kept), left_out=left_out, by_file=_grouped(kept), clean=tuple(sorted(set(clean))))


def text_of(report: Report, template_text: str) -> str:
    return template.render(template_text, report)
