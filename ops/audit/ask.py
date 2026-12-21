"""Effects: the one question the audit puts to a model: the instruction, the form of the reply and TRAIL.md, and the check that refuses a reply."""
from core import execution, llm
from ops.audit import MODEL, TRAIL
from ops.audit.findings import AuditOutput, Reply, reason_refused

INSTRUCTION = "instruction.md"      # a file that ships with this operation, written relative to the operation's folder
MAX_TURNS = 110      # the turns the model may take to read the repository


def ask_for_findings(this: execution.Execution) -> Reply | llm.Failed:
    """The model's reply of findings, with the turns and cost that made it, or the reason it gave none."""
    return llm.generate(prompt(this), output=AuditOutput, model=MODEL, may_read_files=True, max_turns=MAX_TURNS,
                        check=lambda output: reason_refused(output, this.files))


def prompt(this: execution.Execution) -> str:
    return "\n\n".join([this.own_files[INSTRUCTION].strip(), llm.describe(AuditOutput, AuditOutput.example()), f"## {TRAIL}\n\n" + this.files.get(TRAIL, "").strip()])
