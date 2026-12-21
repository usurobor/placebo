"""Effects: the names operation, as its steps: `run` first, then each step in the order `run` calls it, each delegating to the modules below."""
import posixpath

from core import execution, files, llm, template
from ops.names.ask import ask_for_findings
from ops.names.findings import CheckedFinding, Reply, get_findings, python_files_of
from ops.names.report import REPORT, TEMPLATE, commit_message, report_data


def run(this: execution.Execution) -> execution.Succeeded:
    folder = folder_to_read(this)
    reply = ask_the_model(folder, this)
    findings = get_findings(reply.value, this.files)
    report = render_report(folder, findings, reply, this)
    update_names_file(report)
    return execution.Succeeded(message=commit_message(folder, findings))


def folder_to_read(this: execution.Execution) -> str:
    folder = posixpath.normpath(this.request.strip())
    if not python_files_of(folder, this.files):
        raise execution.Fault(f"the request names {folder!r}, which holds no Python file: write a folder from the repository's root, for example `core`")
    return folder


def ask_the_model(folder: str, this: execution.Execution) -> Reply:
    asked = ask_for_findings(folder, this)
    if isinstance(asked, llm.Failed):
        raise execution.Fault(asked.reason)
    return asked


def render_report(folder: str, findings: tuple[CheckedFinding, ...], reply: Reply, this: execution.Execution) -> str:
    return template.render(this.own_files[TEMPLATE], report_data(folder, findings, reply, this))


def update_names_file(report: str) -> None:
    files.write(REPORT, report)
