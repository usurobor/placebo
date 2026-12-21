"""Effects: the one call to the model: its instruction, the shape of its reply, and what makes it answer again."""
from functools import partial

from core import llm, trail
from core.execution import Execution, Fault
from ops.audit.refusal import get_refusal
from ops.audit.shapes import INSTRUCTION_FILE, MODEL, MOST_TURNS, TRAIL_FILE, Asked, Reply


def get_asked(ex: Execution) -> Asked:
    """The model's reply, free of unknown files and properties, with what the calls cost; a call that fails is a `Fault`."""
    prompt = f"{ex.own_files[INSTRUCTION_FILE]}\n\n{llm.describe(Reply)}"
    refusal = partial(get_refusal, files=ex.files, properties=trail.properties(ex.files[TRAIL_FILE]))
    answer = llm.generate(prompt, output=Reply, model=MODEL, check=refusal, max_turns=MOST_TURNS, may_read_files=True)
    if isinstance(answer, llm.Failed):
        raise Fault(answer.reason)
    return Asked(reply=answer.value, turns=answer.turns, cost_usd=answer.cost_usd, models=answer.models)
