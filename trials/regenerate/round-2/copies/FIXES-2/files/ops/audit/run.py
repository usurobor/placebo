"""Audit: one model reads the repository against TRAIL.md; the findings whose quotation is found are written to AUDIT.md."""
from core.execution import Execution, Succeeded

from ops.audit.audit import get_audit
from ops.audit.heard import get_heard
from ops.audit.message import get_succeeded
from ops.audit.report import write_report


def run(this: Execution) -> Succeeded:
    heard = get_heard(this)
    audit = get_audit(this, heard)
    write_report(this, audit)
    return get_succeeded(this, audit)
