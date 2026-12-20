"""Effects: the audit: a model that may read the repository's files checks them against TRAIL.md, and the report of the findings whose quotation is in the file named is its change."""
from core import execution, llm
from ops.audit import MODEL, findings, prompt, report
from ops.audit.findings import AuditOutput

REPORT = "AUDIT.md"      # a file of the repository, written from its root
MAX_TURNS = 110      # the turns the model may take to read the repository


def run(this: execution.Execution) -> execution.Change | execution.Failed:
    """Audit the repository. Returns the report to commit, with the message that says what was found, or the reason there is none."""
    answer = llm.generate(prompt.text(this), output=AuditOutput, model=MODEL, may_read_files=True, max_turns=MAX_TURNS,
                          check=lambda reply: findings.reason_refused(reply, this.files))
    if isinstance(answer, llm.Failed):
        return execution.Failed(reason=answer.reason)
    checked = findings.with_quotation_checked(answer.value, this.files)
    # run writes nothing itself: core writes the files and commits them when the run ends
    return execution.Change(files={REPORT: report.text(checked, answer, this)}, message=report.commit_message(checked))
