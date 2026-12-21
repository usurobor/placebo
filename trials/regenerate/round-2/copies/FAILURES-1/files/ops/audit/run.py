"""The audit: ask one model, keep the findings that quote their file, write AUDIT.md."""
from core import files
from core.execution import Execution, Succeeded
from ops.audit.ask import get_asked
from ops.audit.checking import get_checked
from ops.audit.message import get_message
from ops.audit.report import REPORT_FILE, get_report_text


def run(this: Execution) -> Succeeded:
    asked = get_asked(this)
    checked = get_checked(asked.reply.findings, this.files)
    files.write(REPORT_FILE, get_report_text(this, asked, checked))
    return Succeeded(message=get_message(checked))
