"""The data of AUDIT.md, and its text."""
from core import template
from core.execution import Execution
from ops.audit.ask import MODEL
from ops.audit.shapes import Asked, Checked, FileFindings, Finding, Report, ReportedFinding

TEMPLATE = "report.md.j2"
REPORT_FILE = "AUDIT.md"


def get_report_text(this: Execution, asked: Asked, checked: Checked) -> str:
    return template.render(this.own_files[TEMPLATE], _get_report(this, asked, checked))


def _get_report(this: Execution, asked: Asked, checked: Checked) -> Report:
    return Report(when=this.started.strftime("%Y-%m-%d %H:%M %Z"), commit=this.head, model=", ".join(asked.models) or MODEL,
                  turns="not reported" if asked.turns is None else str(asked.turns),
                  cost="not reported" if asked.cost_usd is None else f"${asked.cost_usd:.2f}",
                  kept=len(checked.kept), left_out=checked.left_out, by_file=_by_file(checked.kept), clean=asked.reply.clean)


def _by_file(findings: tuple[Finding, ...]) -> tuple[FileFindings, ...]:
    return tuple(FileFindings(file=file, findings=tuple(_reported(f) for f in findings if f.file == file))
                 for file in sorted({f.file for f in findings}))


def _reported(f: Finding) -> ReportedFinding:
    return ReportedFinding(sentence=f.sentence, property=f.property, proposed=f.new_property is not None, quote_file=f.quote_file, quote=f.quote)
