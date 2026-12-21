"""The report: the audit laid out as data for the template, rendered, and written to AUDIT.md."""
from core.execution import Execution
from core.files import write
from core.template import render

from ops.audit.names import MODEL, REPORT, TEMPLATE
from ops.audit.shapes import Audit, FileFindings, ReportView

_UNKNOWN = "unknown"


def write_report(this: Execution, audit: Audit) -> None:
    write(REPORT, render(this.own_files[TEMPLATE], dict(get_view(this, audit))))


def get_view(this: Execution, audit: Audit) -> ReportView:
    return ReportView(when=this.started.strftime("%Y-%m-%d %H:%M %Z"), commit=this.head, model=", ".join(audit.models) or MODEL,
                      turns=_UNKNOWN if audit.turns is None else str(audit.turns),
                      cost=_UNKNOWN if audit.cost_usd is None else f"${audit.cost_usd:.2f}",
                      kept=len(audit.kept), left_out=audit.left_out, by_file=get_by_file(audit), clean=audit.clean)


def get_by_file(audit: Audit) -> tuple[FileFindings, ...]:
    return tuple(FileFindings(file=file, findings=tuple(f for f in audit.kept if f.file == file)) for file in sorted({f.file for f in audit.kept}))
