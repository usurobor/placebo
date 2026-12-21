"""Effects: the audit's run."""
from core import files, llm, template
from core.execution import Execution, Fault, Succeeded
from ops.audit.ask import ask_for_findings
from ops.audit.findings import CheckedFinding, Reply, get_findings
from ops.audit.report import REPORT, TEMPLATE, commit_message, report_data


def ask_the_model(this: Execution) -> Reply:
    asked = ask_for_findings(this)
    if isinstance(asked, llm.Failed):
        raise Fault(asked.reason)
    return asked


def render_report(findings: tuple[CheckedFinding, ...], reply: Reply, this: Execution) -> str:
    return template.render(this.own_files[TEMPLATE], report_data(findings, reply, this))


def update_audit_file(report: str) -> None:
    files.write(REPORT, report)


def run(this: Execution) -> Succeeded:
    reply = ask_the_model(this)
    findings = get_findings(reply.value, this.files)
    report = render_report(findings, reply, this)
    update_audit_file(report)
    return Succeeded(message=commit_message(findings))
