"""The audit: one model reads the repository against TRAIL.md; the findings whose quotation is found are written to AUDIT.md."""
from core import files
from core.execution import Execution, Succeeded
from ops.audit.ask import get_asked
from ops.audit.judge import get_judged
from ops.audit.report import get_message, get_report_text

REPORT = "AUDIT.md"


def run(this: Execution) -> Succeeded:
    asked = get_asked(this)
    judged = get_judged(this, asked)
    files.write(REPORT, get_report_text(this, judged))
    return Succeeded(message=get_message(judged))
