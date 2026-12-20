"""Effects: the audit: a model that may read the repository's files checks them against TRAIL.md, and the report of the findings whose quotation is in the file named is its change."""
from core import execution, llm
from ops.audit import findings
from ops.audit.findings import AuditOutput

MODEL = "sonnet"
INSTRUCTION = "ops/audit/instruction.md"      # a tracked file, so the audit reads it from the files it is given
REPORT = "AUDIT.md"


def prompt_for(instruction: str, trail_md: str) -> str:
    return "\n\n".join([instruction.strip(), llm.describe(AuditOutput, AuditOutput.example()), "## TRAIL.md\n\n" + trail_md.strip()])


def run(this: execution.Execution) -> execution.Change | execution.Failed:
    """Audit the repository. Returns the report to commit, with the message that says what was found, or the reason there is none."""
    answer = llm.generate(prompt_for(this.files[INSTRUCTION], this.files.get("TRAIL.md") or ""), output=AuditOutput, model=MODEL, may_read_files=True, max_turns=110,
                          attempts=2, check=lambda a: findings.problem(a, this.files))
    if isinstance(answer, llm.Failed):
        return execution.Failed(reason=answer.reason)
    checked = findings.marked(answer.value, this.files)
    report = findings.report(answer.value, checked, this.started.strftime("%d %b %Y, %H:%M ET"), this.head, MODEL, answer.turns,
                             None if answer.cost_usd is None else round(answer.cost_usd, 4))
    return execution.Change(files={REPORT: report}, message=findings.message(checked))
