"""Effects: the audit: a model with read-only tools checks the repository against TRAIL.md, and the report of the findings whose quotation is in the file named is its change."""
from datetime import datetime
from importlib import resources
from zoneinfo import ZoneInfo

from core import execution, llm
from ops.audit import findings
from ops.audit.findings import AuditOutput

MODEL = "sonnet"


def instruction() -> str:
    return resources.files("ops.audit").joinpath("instruction.md").read_text(encoding="utf-8").strip()


def prompt_for(trail_md: str) -> str:
    return "\n\n".join([instruction(), llm.describe(AuditOutput, AuditOutput.example()), "## TRAIL.md\n\n" + trail_md.strip()])


def run(this: execution.Execution) -> execution.Change | execution.Failed:
    """Audit the repository. Returns the report to commit, with the message that says what was found, or the reason there is none."""
    answer = llm.generate(prompt_for(this.files.text("TRAIL.md") or ""), output=AuditOutput, model=MODEL, tools=("Read", "Glob", "Grep"), max_turns=110,
                          in_repo=True, attempts=2, check=lambda a: findings.problem(a, this.files))
    if isinstance(answer, llm.Failed):
        return execution.Failed(reason=answer.reason)
    checked = findings.marked(answer.value, this.files)
    when = datetime.now(ZoneInfo("America/New_York")).strftime("%d %b %Y, %H:%M ET")
    report = findings.report(answer.value, checked, when, this.head, MODEL, answer.turns, None if answer.cost_usd is None else round(answer.cost_usd, 4))
    return execution.Change(files=(report,), message=findings.message(checked))
