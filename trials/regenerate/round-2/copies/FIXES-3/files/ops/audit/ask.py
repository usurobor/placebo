"""The step that asks the model: the instruction and the shape of the reply in, the reply and what the call cost out."""
from functools import partial

from core import llm
from core.execution import Execution, Fault
from core.trail import properties
from ops.audit.shapes import Asked, Reply

MODEL = "claude-opus-5-5"
MOST_TURNS = 60
INSTRUCTION = "instruction.md"
TRAIL = "TRAIL.md"


def get_asked(this: Execution) -> Asked:
    """The model's reply, checked against the files and the properties that exist; a call that failed raises."""
    prompt = f"{this.own_files[INSTRUCTION]}\n\n{llm.describe(Reply)}"
    answer = llm.generate(prompt, output=Reply, model=MODEL, max_turns=MOST_TURNS, may_read_files=True,
                          check=partial(get_refusal, this.files))
    if isinstance(answer, llm.Failed):
        raise Fault(answer.reason)
    return Asked(reply=answer.value, models=answer.models, turns=answer.turns, cost_usd=answer.cost_usd)


def get_refusal(files: dict[str, str], reply: Reply) -> str | None:
    """Why the reply names something that does not exist, or None."""
    known = properties(files.get(TRAIL, ""))
    problems = (
        *(f"`{f.file}` is not a file of the repository" for f in reply.findings if f.file not in files),
        *(f"`{f.quote_file}` is not a file of the repository" for f in reply.findings if f.quote_file not in files),
        *(f"`{f.property}` is not a property of {TRAIL}; to propose one, put the same word in property and new_property"
          for f in reply.findings if f.property not in known and f.property != f.new_property),
        *(f"`{c}` is not a file of the repository" for c in reply.clean if c not in files),
    )
    return "\n".join(dict.fromkeys(problems)) or None
