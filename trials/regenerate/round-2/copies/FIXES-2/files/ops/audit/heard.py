"""What the model said: ask it once, with the reply refused until it names only files and properties that exist."""
from collections.abc import Mapping
from functools import partial

from core.execution import Execution, Fault
from core.llm import Failed, describe, generate
from core.trail import properties

from ops.audit.names import INSTRUCTION, MODEL, MOST_TURNS, TRAIL
from ops.audit.shapes import Heard, Reply


def get_heard(this: Execution) -> Heard:
    answer = generate(get_prompt(this), output=Reply, model=MODEL, max_turns=MOST_TURNS, may_read_files=True,
                      check=partial(get_refusal, this.files))
    if isinstance(answer, Failed):
        raise Fault(answer.reason)
    return Heard(reply=answer.value, turns=answer.turns, cost_usd=answer.cost_usd, models=answer.models)


def get_prompt(this: Execution) -> str:
    return this.own_files[INSTRUCTION] + "\n\n" + describe(Reply)


def get_refusal(files: Mapping[str, str], reply: Reply) -> str | None:
    """Every name in the reply that does not exist, one per line; None when all do."""
    known = properties(files[TRAIL])
    problems = (*_missing_files(files, reply), *_missing_properties(known, reply))
    return "\n".join(problems) if problems else None


def _missing_files(files: Mapping[str, str], reply: Reply) -> tuple[str, ...]:
    named = (*(f.file for f in reply.findings), *(f.quote_file for f in reply.findings), *reply.clean)
    return tuple(f"`{name}` is not a file of the repository; use paths from its root" for name in dict.fromkeys(named) if name not in files)


def _missing_properties(known: frozenset[str], reply: Reply) -> tuple[str, ...]:
    return tuple(f"`{f.property}` is not a label of TRAIL.md; use its exact label, or the same new word in property and new_property"
                 for f in reply.findings if not _is_a_property(known, f.property, f.new_property))


def _is_a_property(known: frozenset[str], property: str, new_property: str | None) -> bool:
    if new_property is None:
        return property in known
    return new_property == property and property not in known
