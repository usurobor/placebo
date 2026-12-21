"""Asking the model: the prompt, the refusal of a reply that names what does not exist, and the answer."""
from collections.abc import Mapping
from functools import partial

from core import llm
from core.execution import Execution, Fault
from core.trail import properties as trail_properties
from ops.audit.shapes import Audited, Finding, Reply

MODEL = "claude-opus-5-5"
MOST_TURNS = 60


def get_audited(this: Execution) -> Audited:
    """The model's reply to the instruction, one that names only files and properties that exist; the outside world failing raises."""
    labels = trail_properties(this.files["TRAIL.md"])
    answer = llm.generate(_get_prompt(this), output=Reply, model=MODEL, max_turns=MOST_TURNS, may_read_files=True,
                          check=partial(get_refusal, this.files, labels))
    if isinstance(answer, llm.Failed):
        raise Fault(answer.reason)
    return Audited(reply=answer.value, turns=answer.turns, cost_usd=answer.cost_usd, models=answer.models)


def _get_prompt(this: Execution) -> str:
    return f"{this.own_files['instruction.md']}\n\n{llm.describe(Reply)}"


def get_refusal(files: Mapping[str, str], labels: frozenset[str], reply: Reply) -> str | None:
    """Why the reply is refused, one line per problem; None when everything it names exists."""
    problems = (*(p for f in reply.findings for p in _problems_of(f, files, labels)),
                *(f"clean: `{name}` is not a file of the repository" for name in reply.clean if name not in files))
    return "\n".join(problems) or None


def _problems_of(f: Finding, files: Mapping[str, str], labels: frozenset[str]) -> tuple[str, ...]:
    return tuple(p for p in (
        None if f.file in files else f"file: `{f.file}` is not a file of the repository",
        None if f.quote_file in files else f"quote_file: `{f.quote_file}` is not a file of the repository",
        _property_problem(f, labels),
    ) if p)


def _property_problem(f: Finding, labels: frozenset[str]) -> str | None:
    if f.new_property is None:
        return None if f.property in labels else f"property: `{f.property}` is not a label of TRAIL.md; for a new one, put it in property and new_property"
    if f.new_property != f.property:
        return f"new_property: `{f.new_property}` must be the same word as property `{f.property}`"
    return f"new_property: `{f.new_property}` is already a label of TRAIL.md; leave new_property null" if f.property in labels else None
