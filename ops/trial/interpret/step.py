"""Pure: the interpret step: a model with no tools writes the plain-language part of a trial's report as a template over computed facts; a script checks that it writes no figure of its own."""
import json
import re
from dataclasses import dataclass
from typing import Literal

from ops.core.shapes import Shape, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step
from ops.core.tree import FileText, Files
from ops.trial.interpret.facts import PLACEHOLDER
from ops.trial.interpret.shapes import Comparison, Fact, InterpretOutput

DIRECTION = re.compile(r"\b(lower\w*|higher|rais\w+|reduc\w+|increas\w+|decreas\w+|drop\w*|fell|fall\w*|rose|rise\w*|fewer|less|more|bigger|smaller)\b", re.I)


class InterpretChecked(Shape):
    facts_used: tuple[str, ...]


@dataclass(frozen=True)
class InterpretCtx:
    facts: tuple[Fact, ...]
    labels: tuple[str, ...]        # version and question labels: names, which may hold digits
    rule: Literal["clear", "none"]      # the rule-based effect, "clear" or "none"


def verify(out: InterpretOutput, ctx: InterpretCtx) -> Accepted[InterpretChecked] | Rejected:
    """Reject the reply when its `effect` disagrees with the rule, a placeholder names no fact, the model wrote a digit itself, the headline or answer uses no fact,
    the headline leaves out the comparison, or a direction word stands beside a comparison (the fact's own words give the direction)."""
    if out.effect != ctx.rule:
        return Rejected(f"`effect` is `{out.effect}`, but the rule-based result is `{ctx.rule}`: the answer and the rule-based verdict must agree on whether any version clearly differs from the baseline")
    kinds = {f.id: isinstance(f, Comparison) for f in ctx.facts}      # a local lookup table
    fields = [("the headline", out.headline), ("the answer", out.answer)] + [(f"point {i} of `means`", m) for i, m in enumerate(out.means, 1)] + [(f"doubt {i}", d) for i, d in enumerate(out.doubts, 1)]
    used: list[str] = []
    for where, text in fields:
        ids = PLACEHOLDER.findall(text)
        if bad := [i for i in ids if i not in kinds]:
            return Rejected(f"{where} names no fact: {{{bad[0]}}}. Use only the ids listed under Facts")
        own = PLACEHOLDER.sub(" ", text)
        for label in sorted(ctx.labels, key=len, reverse=True):
            own = own.replace(label, " ")
        if digit := re.search(r"\d", own):
            near = own[max(0, digit.start() - 25):digit.end() + 15].strip()
            return Rejected(f"{where} has the digit {digit.group(0)} of its own, in \u201c{near}\u201d. Write no figure, not even one that restates the question (say \u201ca set of tasks\u201d, not a number of tasks): point at a fact instead, as {{{next(iter(kinds))}}}")
        if any(kinds[i] for i in ids) and (word := DIRECTION.search(own)):
            return Rejected(f"{where} puts the word `{word.group(0)}` beside a comparison. The comparison's own words give the direction: remove yours")
        used += ids
    for where, text in fields[:2]:
        if not PLACEHOLDER.search(text):
            return Rejected(f"{where} uses no fact: it must point at one, as {{{next(iter(kinds))}}}")
    if any(kinds.values()) and not any(kinds[i] for i in PLACEHOLDER.findall(out.headline)):
        return Rejected("the headline must point at a comparison fact, so that it carries what the comparison says about chance")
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
