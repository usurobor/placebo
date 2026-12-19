"""Pure: the interpret step: a model with no tools writes the plain-language part of a trial's report as a template over computed facts; a script checks that it writes no figure of its own."""
import json
import re
from dataclasses import dataclass
from typing import Literal

from ops.core.shapes import Shape, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step
from ops.core.tree import FileText, Files
from ops.trial.interpret.facts import PLACEHOLDER, fill, refs
from ops.trial.interpret.shapes import Average, Comparison, Fact, Interpreted, InterpretOutput

DIRECTION = re.compile(r"\b(lower\w*|higher|rais\w+|reduc\w+|increas\w+|decreas\w+|drop\w*|fell|fall\w*|rose|rise\w*|fewer|less|more|bigger|smaller)\b", re.I)


class InterpretChecked(Shape):
    facts_used: tuple[str, ...]


@dataclass(frozen=True)
class InterpretCtx:
    facts: tuple[Fact, ...]
    labels: tuple[str, ...]        # version and question labels: names, which may hold digits
    rule: Literal["clear", "none"]      # the rule-based effect, "clear" or "none"


def verify(out: InterpretOutput, ctx: InterpretCtx) -> Accepted[InterpretChecked] | Rejected:
    """Reject the reply when its `effect` disagrees with the rule, a placeholder names no fact or has a form other than `full`, the model wrote a digit itself, the headline or
    answer uses no fact, the headline leaves out the comparison, or a word of direction or change stands in the headline, in the answer, or in a point or doubt that points at an average or comparison
    (the comparison fact's own words are the only statement of direction: with averages available as short values, "rose from {m1} to {m2}" would say what the figures do not). The headline is at most 30 words once filled,
    no fact is used twice in the headline and answer together, and no sentence of the answer appears twice."""
    if out.effect != ctx.rule:
        return Rejected(f"`effect` is `{out.effect}`, but the rule-based result is `{ctx.rule}`: the answer and the rule-based verdict must agree on whether any version clearly differs from the baseline")
    kinds = {f.id: isinstance(f, Comparison) for f in ctx.facts}      # a local lookup table
    fields = [("the headline", out.headline), ("the answer", out.answer)] + [(f"point {i} of `means`", m) for i, m in enumerate(out.means, 1)] + [(f"doubt {i}", d) for i, d in enumerate(out.doubts, 1)]
    averages = {f.id for f in ctx.facts if isinstance(f, (Average, Comparison))}      # facts that hold a figure a direction could be read into
    used: list[str] = []
    for where, text in fields:
        ids = [i for i, _ in refs(text)]
        if bad := [i for i in ids if i not in kinds]:
            return Rejected(f"{where} names no fact: {{{bad[0]}}}. Use only the ids listed under Facts")
        if form := [x for _, x in refs(text) if x not in ("", "full")]:
            return Rejected(f"{where} has the form `{form[0]}`: write `{{id}}` or `{{id:full}}`")
        own = PLACEHOLDER.sub(" ", text)
        for label in sorted(ctx.labels, key=len, reverse=True):
            own = own.replace(label, " ")
        if digit := re.search(r"\d", own):
            near = own[max(0, digit.start() - 25):digit.end() + 15].strip()
            return Rejected(f"{where} has the digit {digit.group(0)} of its own, in \u201c{near}\u201d. Write no figure, not even one that restates the question (say \u201ca set of tasks\u201d, not a number of tasks): point at a fact instead, as {{{next(iter(kinds))}}}")
        if (where in ("the headline", "the answer") or any(i in averages for i in ids)) and (word := DIRECTION.search(own)):
            return Rejected(f"{where} has the word `{word.group(0)}`, a word of direction or change. Only a comparison fact states a direction, in its own words: remove yours")
        used += ids
    for where, text in fields[:2]:
        if not refs(text):
            return Rejected(f"{where} uses no fact: it must point at one, as {{{next(iter(kinds))}}}")
    if any(kinds.values()) and not any(kinds[i] for i, _ in refs(out.headline)):
        return Rejected("the headline must point at a comparison fact, so that it carries what the comparison says about chance")
    if (n := len(fill(out.headline, ctx.facts, 2).split())) > 30:
        return Rejected(f"the headline is {n} words once the facts are filled in; it may have at most 30. Point at one comparison and write fewer words of your own")
    top = [i for i, _ in refs(out.headline) + refs(out.answer)]
    if twice := next((i for i in top if top.count(i) > 1), None):
        return Rejected(f"{{{twice}}} is used twice in the headline and answer together. State each figure once: the headline and the answer must point at different facts")
    sentences = [re.sub(r"\W+", " ", s).strip().lower() for s in re.split(r"(?<=[.!?])\s+", fill(out.answer, ctx.facts, 2))]
    if again := next((s for s in sentences if sentences.count(s) > 1), None):
        return Rejected(f"the answer says \u201c{again}\u201d twice once the facts are filled in. Say each thing once")
    return Accepted(InterpretChecked(facts_used=tuple(dict.fromkeys(used))))


def render(out: InterpretOutput, checked: InterpretChecked, meta: Meta) -> Files:
    """The validated JSON, as the run folder's interpretation.json. ops/trial/report is the only thing that writes markdown."""
    return Files(files=(FileText(path="interpretation.json", text=json.dumps(Interpreted(**out.model_dump(), format=2).model_dump(mode="json"), indent=1, ensure_ascii=False) + "\n"),), message="")


STEP = Step(
    name="interpret",
    package="ops.trial.interpret",
    settings=Settings(model="sonnet"),
    output=wire_of(InterpretOutput, InterpretOutput.example(), InterpretOutput.model_json_schema),
    checked=InterpretChecked, verify=verify, render=render)
