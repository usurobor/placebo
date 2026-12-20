"""Effects: the audit, as its steps: `run` first, then each step in the order `run` calls it, each delegating to the modules below."""
from collections.abc import Mapping

from core import execution, files, llm, template
from core.commit import Commit
from ops.audit.ask import ask_for_findings
from ops.audit.findings import Answered, CheckedFinding, check_quotations
from ops.audit.report import REPORT, TEMPLATE, commit_for, report_data


def run(this: execution.Execution) -> execution.Succeeded | execution.Failed:
    reply = ask_the_model(this)
    if isinstance(reply, execution.Failed):
        return reply
    findings = get_findings(reply, this.files)
    report = render_report(findings, reply, this)
    update_audit_file(report)
    return execution.Succeeded(message=commit_message(findings))


def ask_the_model(this: execution.Execution) -> Answered | execution.Failed:
    asked = ask_for_findings(this)
    return execution.Failed(reason=asked.reason) if isinstance(asked, llm.Failed) else asked


def get_findings(reply: Answered, repository: Mapping[str, str]) -> tuple[CheckedFinding, ...]:
    return check_quotations(reply, repository)


def render_report(findings: tuple[CheckedFinding, ...], reply: Answered, this: execution.Execution) -> str:
    return template.render(this.own_files[TEMPLATE], report_data(findings, reply, this))


def update_audit_file(report: str) -> None:
    files.write(REPORT, report)


def commit_message(findings: tuple[CheckedFinding, ...]) -> Commit:
    return commit_for(findings)
