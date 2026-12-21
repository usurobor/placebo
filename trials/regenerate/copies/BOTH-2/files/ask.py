"""Effects: asks the model to audit the repository against TRAIL.md and returns its checked reply."""
from core import execution, llm
from ops.audit import MODEL, TRAIL
from ops.audit.findings import AuditOutput, Reply, reason_refused

INSTRUCTION = "instruction.md"      # what the model is told to do, relative to the operation's folder
MAX_TURNS = 110      # the most turns the model may take


def ask_for_findings(this: execution.Execution) -> Reply | llm.Failed:
    """Ask the model for its findings; a reply that reason_refused refuses is asked for again once."""
    return llm.generate(
        prompt(this),
        output=AuditOutput,
        model=MODEL,
        may_read_files=True,
        max_turns=MAX_TURNS,
        check=lambda out: reason_refused(out, this.files),
    )


def prompt(this: execution.Execution) -> str:
    """The instruction, the form of the reply, and TRAIL.md."""
    return "\n\n".join((
        this.own_files[INSTRUCTION].strip(),
        llm.describe(AuditOutput, AuditOutput.example()),
        "## TRAIL.md\n\n" + this.files.get(TRAIL, "").strip(),
    ))
