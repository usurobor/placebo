"""Pure: the text sent to the model: the instruction, the form of the reply with an example, and TRAIL.md."""
from core import execution, llm
from ops.audit import TRAIL
from ops.audit.findings import AuditOutput

# A file that ships with this operation, written relative to the operation's folder.
INSTRUCTION = "instruction.md"


def text(this: execution.Execution) -> str:
    return "\n\n".join([this.own_files[INSTRUCTION].strip(), llm.describe(AuditOutput, AuditOutput.example()), "## TRAIL.md\n\n" + this.files.get(TRAIL, "").strip()])
