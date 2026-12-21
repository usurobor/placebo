"""Asking the model for the audit."""
from functools import partial

from core import llm
from core.execution import Execution, Fault
from ops.audit.refusal import why_refused
from ops.audit.shapes import Asked, Reply

MODEL = "claude-opus-5-5"
MAX_TURNS = 60
INSTRUCTION = "instruction.md"


def get_asked(this: Execution) -> Asked:
    """The model's accepted reply with what it took; a call that ends without one is a fault of the outside world."""
    prompt = f"{this.own_files[INSTRUCTION]}\n{llm.describe(Reply)}"
    answer = llm.generate(prompt, output=Reply, model=MODEL, check=partial(why_refused, files=this.files), max_turns=MAX_TURNS, may_read_files=True)
    if isinstance(answer, llm.Failed):
        raise Fault(answer.reason)
    return Asked(reply=answer.value, models=answer.models, turns=answer.turns, cost_usd=answer.cost_usd)
