"""Effects: the audit, as its steps: `run` first, then each step in the order `run` calls it, each delegating to the modules below."""
from core import execution, files, llm, template
from ops.audit.ask import ask_for_findings
from ops.audit.findings import CheckedFinding, Reply, get_findings
from ops.audit.report import REPORT, TEMPLATE, commit_message, report_data


def run(this: execution.Execution) -> execution.Succeeded:
    reply = ask_the_model(this)
    findings = get_findings(reply.value, this.files)
    report = render_report(findings, reply, this)
    update_audit_file(report)
    return execution.Succeeded(message=commit_message(findings))


def ask_the_model(this: execution.Execution) -> Reply:
    asked = ask_for_findings(this)
    if isinstance(asked, llm.Failed):
        raise execution.Fault(asked.reason)
    return asked


def render_report(findings: tuple[CheckedFinding, ...], reply: Reply, this: execution.Execution) -> str:
    return template.render(this.own_files[TEMPLATE], report_data(findings, reply, this))


def update_audit_file(report: str) -> None:
    files.write(REPORT, report)
