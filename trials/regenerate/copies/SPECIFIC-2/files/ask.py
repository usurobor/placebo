"""Effects: ask the model for the findings."""
from core import llm
from core.execution import Execution
from ops.audit import MODEL, TRAIL
from ops.audit.findings import AuditOutput, Reply, reason_refused

INSTRUCTION = "instruction.md"
MAX_TURNS = 110


def prompt(this: Execution) -> str:
    return "\n\n".join((
        this.own_files[INSTRUCTION].strip(),
        llm.describe(AuditOutput, AuditOutput.example()),
        "## TRAIL.md\n\n" + this.files.get(TRAIL, "").strip(),
    ))


def ask_for_findings(this: Execution) -> Reply | llm.Failed:
    return llm.generate(prompt(this), output=AuditOutput, model=MODEL, may_read_files=True, max_turns=MAX_TURNS,
                        check=lambda out: reason_refused(out, this.files))
