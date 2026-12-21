"""The audit: one model reads the repository against TRAIL.md; the findings whose quotation is found are written to AUDIT.md."""
from core import files, template
from core.execution import Execution, Succeeded
from ops.audit.asking import get_audited
from ops.audit.findings import get_kept_findings
from ops.audit.report import get_message, get_report
from ops.audit.shapes import REPORT


def run(this: Execution) -> Succeeded:
    audited = get_audited(this)
    kept = get_kept_findings(audited.reply.findings, this.files)
    report = get_report(this, audited, kept)
    files.write(REPORT, template.render(this.own_files["report.md.j2"], report))
    return Succeeded(message=get_message(report, kept))
