"""The report: the data of the run, and the template that renders it."""
from core import commit, execution, files, template
from ops.audit.shapes import Answer, FileFindings, Finding, Report, Verdict

REPORT_FILE = "AUDIT.md"
TEMPLATE_FILE = "report.md.j2"
_WHEN_FORMAT = "%Y-%m-%d %H:%M %Z"
_NOT_KNOWN = "not known"


def get_report(this: execution.Execution, answer: Answer, verdict: Verdict) -> Report:
    return Report(when=this.started.strftime(_WHEN_FORMAT), commit=this.head, model=", ".join(answer.models) or _NOT_KNOWN,
                  turns=_NOT_KNOWN if answer.turns is None else str(answer.turns),
                  cost=_NOT_KNOWN if answer.cost_usd is None else f"${answer.cost_usd:.2f}",
                  kept=len(verdict.kept), left_out=len(verdict.left_out), by_file=_by_file(verdict.kept), clean=answer.reply.clean)


def _by_file(findings: tuple[Finding, ...]) -> tuple[FileFindings, ...]:
    names = sorted({f.file for f in findings})
    return tuple(FileFindings(file=n, findings=tuple(f for f in findings if f.file == n)) for n in names)


def write_report(this: execution.Execution, report: Report) -> Report:
    files.write(REPORT_FILE, template.render(this.own_files[TEMPLATE_FILE], {name: getattr(report, name) for name in Report.model_fields}))
    return report


def get_message(report: Report) -> commit.Commit:
    return commit.Commit(type="audit", subject=f"report {report.kept} findings kept and {report.left_out} left out")
