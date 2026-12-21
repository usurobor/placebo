"""Effects: the audit's run: asks the model, checks its quotations, and writes AUDIT.md."""
from core import execution, files, llm, template
from ops.audit.ask import ask_for_findings
from ops.audit.findings import CheckedFinding, Reply, get_findings
from ops.audit.report import REPORT, TEMPLATE, commit_message, report_data


def run(this: execution.Execution) -> execution.Succeeded:
    """Read the repository against TRAIL.md, and write the findings whose quotations are found."""
    reply = ask_the_model(this)
    findings = get_findings(reply.value, this.files)
    report = render_report(findings, reply, this)
    update_audit_file(report)
    return execution.Succeeded(message=commit_message(findings))


def ask_the_model(this: execution.Execution) -> Reply:
    """The model's accepted reply; a failed call is a fault."""
    asked = ask_for_findings(this)
    if isinstance(asked, llm.Failed):
        raise execution.Fault(asked.reason)
    return asked


def render_report(findings: tuple[CheckedFinding, ...], reply: Reply, this: execution.Execution) -> str:
    """The text of the report."""
    return template.render(this.own_files[TEMPLATE], report_data(findings, reply, this))


def update_audit_file(report: str) -> None:
    """Write the report file."""
    files.write(REPORT, report)
