"""Effects: asks the model to read the repository against TRAIL.md, and has its reply checked."""
from core import execution, llm
from ops.audit import MODEL, TRAIL
from ops.audit.findings import AuditOutput, Reply, reason_refused

INSTRUCTION = "instruction.md"  # what the model is told to do: relative to the operation's folder
MAX_TURNS = 110  # the most turns the model may take


def ask_for_findings(this: execution.Execution) -> Reply | llm.Failed:
    """Ask the model for its findings; the reply is refused and asked again when it breaks a rule."""
    return llm.generate(
        prompt(this),
        output=AuditOutput,
        model=MODEL,
        may_read_files=True,
        max_turns=MAX_TURNS,
        check=lambda out: reason_refused(out, this.files),
    )


def prompt(this: execution.Execution) -> str:
    """The whole prompt: the instruction, the shape of the reply, and TRAIL.md."""
    return "\n\n".join((
        this.own_files[INSTRUCTION].strip(),
        llm.describe(AuditOutput, AuditOutput.example()),
        "## TRAIL.md\n\n" + this.files.get(TRAIL, "").strip(),
    ))
