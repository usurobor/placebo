"""Effects: the one question the names operation puts to a model: the instruction, the form of the reply and the files to read, and the check that refuses a reply."""
from core import execution, llm
from ops.names import MODEL
from ops.names.findings import NamesOutput, Reply, python_files_of, reason_refused

INSTRUCTION = "instruction.md"      # a file that ships with this operation, written relative to the operation's folder
MAX_TURNS = 60      # the turns the model may take to read the folder


def ask_for_findings(folder: str, this: execution.Execution) -> Reply | llm.Failed:
    """The model's reply of findings, with the turns and cost that made it, or the reason it gave none."""
    return llm.generate(prompt(folder, this), output=NamesOutput, model=MODEL, may_read_files=True, max_turns=MAX_TURNS,
                        check=lambda output: reason_refused(output, folder, this.files))


def prompt(folder: str, this: execution.Execution) -> str:
    to_read = "\n".join(f"- {p}" for p in python_files_of(folder, this.files))
    return "\n\n".join([this.own_files[INSTRUCTION].strip(), llm.describe(NamesOutput, NamesOutput.example()), f"## The Python files of {folder}\n\n{to_read}"])
