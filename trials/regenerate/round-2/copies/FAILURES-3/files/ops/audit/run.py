"""The audit: one model reads the repository against TRAIL.md; the findings whose quotation is found are reported in AUDIT.md."""
from core import commit, files, trail
from core.execution import Execution, Succeeded
from ops.audit.ask import get_asked
from ops.audit.findings import get_kept
from ops.audit.report import get_message, get_report, get_text
from ops.audit.shapes import REPORT_FILE, TEMPLATE_FILE, TRAIL_FILE


def run(this: Execution) -> Succeeded:
    properties = trail.properties(this.files[TRAIL_FILE])
    asked = get_asked(this)
    kept = get_kept(asked.reply.findings, this.files)
    report = get_report(asked, kept, properties, this.started.strftime("%Y-%m-%d %H:%M %Z"), this.head)
    files.write(REPORT_FILE, get_text(report, this.own_files[TEMPLATE_FILE]))
    return Succeeded(message=get_message(report, kept, properties))
