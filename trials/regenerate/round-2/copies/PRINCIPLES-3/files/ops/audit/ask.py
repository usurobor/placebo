"""Effects: the one call to the model, and its reply read as a `Reply`."""
from core import llm, trail
from core.execution import Execution, Fault
from ops.audit.refusal import refusal_of
from ops.audit.shapes import Reply, Spent

_MODEL = "claude-opus-5-5"
_MAX_TURNS = 60


def _prompt_of(instruction: str) -> str:
    return f"{instruction}\n\n{llm.describe(Reply)}"


def reply_and_cost(ex: Execution) -> tuple[Reply, Spent]:
    """The model's checked reply, and what it took. A call that gave none raises `Fault`."""
    files = ex.files
    answer = llm.generate(_prompt_of(ex.own_files["instruction.md"]), output=Reply, model=_MODEL, max_turns=_MAX_TURNS, may_read_files=True,
                          check=refusal_of(files, trail.properties(files["TRAIL.md"])))
    if isinstance(answer, llm.Failed):
        raise Fault(answer.reason)
    return answer.value, Spent(models=answer.models, turns=answer.turns, cost_usd=answer.cost_usd)
