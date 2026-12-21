"""The audit: one model reads the repository against TRAIL.md, and AUDIT.md reports the findings whose quotation is found."""
from core import execution
from ops.audit import ask, judge, report


def run(this: execution.Execution) -> execution.Succeeded:
    answer = ask.get_answer(this)
    verdict = judge.get_verdict(this.files, answer.reply)
    written = report.write_report(this, report.get_report(this, answer, verdict))
    return execution.Succeeded(message=report.get_message(written))
