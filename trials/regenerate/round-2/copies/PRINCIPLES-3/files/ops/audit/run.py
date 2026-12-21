"""The audit: ask the model for findings, keep those whose quotation is found, write AUDIT.md, say how many were kept."""
from core import commit, files
from core.execution import Execution, Succeeded
from ops.audit.ask import reply_and_cost
from ops.audit.refusal import is_quoted
from ops.audit.report import report_of, text_of
from ops.audit.shapes import Finding

_REPORT = "AUDIT.md"


def _kept(findings: tuple[Finding, ...], ex: Execution) -> tuple[Finding, ...]:
    return tuple(f for f in findings if is_quoted(f, ex.files))


def _message(kept: int, left_out: int) -> commit.Commit:
    return commit.Commit(type="audit", subject=f"{kept} findings kept, {left_out} left out")


def run(this: Execution) -> Succeeded:
    reply, spent = reply_and_cost(this)
    kept = _kept(reply.findings, this)
    left_out = len(reply.findings) - len(kept)
    files.write(_REPORT, text_of(this.own_files["report.md.j2"], report_of(this, spent, kept, left_out, reply.clean)))
    return Succeeded(message=_message(len(kept), left_out))
