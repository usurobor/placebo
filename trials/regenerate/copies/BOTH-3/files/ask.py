"""Effects: asks the model for the audit's findings, with the instruction, the form of the reply and TRAIL.md in the prompt."""
from core import execution, llm
from ops.audit import MODEL, TRAIL
from ops.audit.findings import AuditOutput, Reply, reason_refused

INSTRUCTION = "instruction.md"      # the model's instruction, relative to the operation's folder
MAX_TURNS = 110      # the most turns the model may take


def ask_for_findings(this: execution.Execution) -> Reply | llm.Failed:
    """Ask one model to read the repository against TRAIL.md; its reply is checked before it is accepted."""
    return llm.generate(prompt(this), output=AuditOutput, model=MODEL, may_read_files=True, max_turns=MAX_TURNS,
                        check=lambda out: reason_refused(out, this.files))


def prompt(this: execution.Execution) -> str:
    """The text sent to the model."""
    return "\n\n".join((
        this.own_files[INSTRUCTION].strip(),
        llm.describe(AuditOutput, AuditOutput.example()),
        "## TRAIL.md\n\n" + this.files.get(TRAIL, "").strip(),
    ))
