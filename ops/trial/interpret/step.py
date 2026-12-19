"""Pure: the interpret step: a model with no tools writes the plain-language part of a trial's report as a template over computed facts; a script checks that it writes no figure of its own."""
import json
import re
from dataclasses import dataclass
from typing import Literal

from ops.core.shapes import Shape, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step
from ops.core.tree import FileText, Files
from ops.trial.interpret.facts import PLACEHOLDER, refs
from ops.trial.interpret.shapes import Average, Comparison, Fact, InterpretOutput

DIRECTION = re.compile(r"\b(lower\w*|higher|rais\w+|reduc\w+|increas\w+|decreas\w+|drop\w*|fell|fall\w*|rose|rise\w*|fewer|less|more|bigger|smaller)\b", re.I)
NEVER = re.compile(r"(?!)")
TURN = re.compile(r"\b(lower\w*|higher|rais\w+|reduc\w+|increas\w+|decreas\w+|drop\w*|fell|fall\w*|rose|rise\w*)\b", re.I)      # says which way; banned in the answer even with no fact, since the title states the direction


class InterpretChecked(Shape):
    facts_used: tuple[str, ...]


@dataclass(frozen=True)
class InterpretCtx:
    facts: tuple[Fact, ...]
    labels: tuple[str, ...]        # version and question labels: names, which may hold digits
    rule: Literal["clear", "none"]      # the rule-based effect, "clear" or "none"


def verify(out: InterpretOutput, ctx: InterpretCtx) -> Accepted[InterpretChecked] | Rejected:
    """Reject the reply when its `effect` disagrees with the rule, a placeholder names no fact, the model wrote a digit itself, a word of direction or change
    stands in a point, a doubt or the answer that points at an average or comparison (the comparison fact's own words are the only statement of direction: with averages available as short values,
    "rose from {m1} to {m2}" would say what the figures do not), or the answer uses a fact twice."""
    if out.effect != ctx.rule:
        return Rejected(f"`effect` is `{out.effect}`, but the rule-based result is `{ctx.rule}`: the answer and the rule-based verdict must agree on whether any version clearly differs from the baseline")
    known = {f.id for f in ctx.facts}
    fields = [("the answer", out.answer)] + [(f"point {i} of `means`", m) for i, m in enumerate(out.means, 1)] + [(f"doubt {i}", d) for i, d in enumerate(out.doubts, 1)]
    averages = {f.id for f in ctx.facts if isinstance(f, (Average, Comparison))}      # facts that hold a figure a direction could be read into
    used: list[str] = []
    for where, text in fields:
        ids = [i for i, _ in refs(text)]
        if bad := [i for i in ids if i not in known]:
            return Rejected(f"{where} names no fact: {{{bad[0]}}}. Use only the ids listed under Facts")
        own = PLACEHOLDER.sub(" ", text)
        for label in sorted(ctx.labels, key=len, reverse=True):
            own = own.replace(label, " ")
        if digit := re.search(r"\d", own):
            near = own[max(0, digit.start() - 25):digit.end() + 15].strip()
            return Rejected(f"{where} has the digit {digit.group(0)} of its own, in \u201c{near}\u201d. Write no figure, not even one that restates the question (say \u201ca set of tasks\u201d, not a number of tasks): point at a fact instead, as {{{next(iter(known))}}}")
        if word := (DIRECTION if any(i in averages for i in ids) else TURN if where == "the answer" else NEVER).search(own):
            return Rejected(f"{where} has the word `{word.group(0)}`, a word of direction or change. Only a comparison fact states a direction, in its own words: remove yours")
        used += ids
    top = [i for i, _ in refs(out.answer)]
    if twice := next((i for i in top if top.count(i) > 1), None):
        return Rejected(f"{{{twice}}} is used twice in the answer. State each figure once")
    return Accepted(InterpretChecked(facts_used=tuple(dict.fromkeys(used))))


def render(out: InterpretOutput, checked: InterpretChecked, meta: Meta) -> Files:
    """The validated JSON, as the run folder's interpretation.json. ops/trial/report is the only thing that writes markdown."""
    return Files(files=(FileText(path="interpretation.json", text=json.dumps(out.model_dump(mode="json"), indent=1, ensure_ascii=False) + "\n"),), message="")


STEP = Step(
    name="interpret",
    package="ops.trial.interpret",
    settings=Settings(model="sonnet"),
    output=wire_of(InterpretOutput, InterpretOutput.example(), InterpretOutput.model_json_schema),
    checked=InterpretChecked, verify=verify, render=render)
