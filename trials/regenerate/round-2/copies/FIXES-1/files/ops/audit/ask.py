"""Asking the model: the prompt, the refusal of a reply that names what does not exist, and the answer."""
from collections.abc import Mapping
from functools import partial

from core import execution, llm, trail
from ops.audit.shapes import Answer, Reply

MODEL = "claude-opus-5-5"
MOST_TURNS = 80
INSTRUCTION_FILE = "instruction.md"
TRAIL_FILE = "TRAIL.md"


def get_prompt(this: execution.Execution) -> str:
    return f"{this.own_files[INSTRUCTION_FILE]}\n\n{llm.describe(Reply)}"


def get_refusal(files: Mapping[str, str], properties: frozenset[str], reply: Reply) -> str | None:
    """Why the reply names a file or a property that does not exist; None when it names only what exists."""
    problems = (
        *(f"`{name}` is not a file of the repository" for name in _missing_files(files, reply)),
        *(f"`{name}` is not a property of {TRAIL_FILE} and is not proposed as new" for name in _missing_properties(properties, reply)),
    )
    return "\n".join(f"- {p}" for p in problems) or None


def _missing_files(files: Mapping[str, str], reply: Reply) -> tuple[str, ...]:
    named = (*reply.clean, *(n for f in reply.findings for n in (f.file, f.quote_file)))
    return tuple(dict.fromkeys(n for n in named if n not in files))


def _missing_properties(properties: frozenset[str], reply: Reply) -> tuple[str, ...]:
    return tuple(dict.fromkeys(f.property for f in reply.findings if f.property not in properties and f.property != f.new_property))


def get_answer(this: execution.Execution) -> Answer:
    properties = trail.properties(this.files[TRAIL_FILE])
    answer = llm.generate(get_prompt(this), output=Reply, model=MODEL, max_turns=MOST_TURNS, may_read_files=True,
                          check=partial(get_refusal, this.files, properties))
    match answer:
        case llm.Failed(reason=reason):
            raise execution.Fault(reason)
        case _:
            return Answer(reply=answer.value, turns=answer.turns, cost_usd=answer.cost_usd, models=answer.models)
