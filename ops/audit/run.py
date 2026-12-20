"""Effects: the audit, as its steps."""
from core import execution, llm
from ops.audit.ask import ask_the_model
from ops.audit.findings import check_quotations
from ops.audit.report import update_audit_file, write_report


def run(this: execution.Execution) -> execution.Change | execution.Failed:
    reply = ask_the_model(this)
    if isinstance(reply, llm.Failed):
        return execution.Failed(reason=reply.reason)
    findings = check_quotations(reply, this.files)
    report = write_report(findings, reply, this)
    return update_audit_file(report, findings)
