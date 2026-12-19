"""The interpret step: a model with no tools writes the plain-language part of a trial's report; a script checks every figure in it against the computed results."""
import json
import re
from dataclasses import dataclass

from ops.core.operate import Files
from ops.core.shapes import Shape, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step, instruction
from ops.core.tree import FileText
from ops.trial.results import Results, prediction_rows, rule_effect
from ops.trial.settings import InterpretOutput

FIGURE = re.compile(r"(?<![\w.])[-\u2212+]?\d+(?:,\d{3})*(?:\.\d+)?")
Number = int | float


class InterpretChecked(Shape):
    figures_checked: bool
    prediction_rows: tuple[int, ...]


@dataclass(frozen=True)
class InterpretCtx:
    results: Results
    predictions: str       # the text of PREDICTIONS.md, or ""
    plan: str              # the text of PLAN.md, or ""


def figures(text: str, hide: tuple[str, ...] | list[str] = ()) -> list[tuple[str, float]]:
    """The figures a text states, as numbers. Arm and question labels are taken out first: they name things and may hold digits."""
    for h in sorted(hide, key=len, reverse=True):
        text = text.replace(h, " ")
    return [(m.group(0), abs(float(re.sub(r"[,+\u2212-]", "", m.group(0))))) for m in FIGURE.finditer(text)]


def known(r: Results) -> frozenset[float]:
    """Every number in the results data, as the report prints it: one decimal for a float, %g for the truth, whole numbers as they are."""
    out: set[float] = {95.0}

    def nums(*xs: Number | None) -> None:
        for x in xs:
            if x is not None:
                out.update({abs(float(f"{x:.1f}")), abs(float(f"{x:g}"))})

    def names(*ss: str) -> None:
        out.update(abs(float(s)) for s in ss if re.fullmatch(r"-?\d+(\.\d+)?", s))
    nums(r.interval_level, r.repeats, r.calls, r.calls_failed, r.replies_without_a_number)
    names(r.compared_with)
    for q in r.questions:
        names(q.id, q.label)
        nums(q.truth, q.lowest_answer, q.highest_answer)
        for v in q.versions:
            names(v.label)
            nums(v.mean, v.interval_low, v.interval_high, v.answers, v.no_number)
            for ac in v.answer_counts or ():
                names(ac.answer)
                nums(ac.count)
            if v.against_baseline:
                nums(v.against_baseline.difference, v.against_baseline.low, v.against_baseline.high)
    for m in r.main:
        names(m.panel, m.arm, m.against)
        nums(m.difference, m.low, m.high)
    return frozenset(out)


def verify(out: InterpretOutput, ctx: InterpretCtx) -> Accepted[InterpretChecked] | Rejected:
    """Reject the reply when a figure is not in the computed results, or the predictions do not match the rows of PREDICTIONS.md."""
    res = ctx.results
    ok = known(res)
    hide = res.labels

    def unknown(where: str, text: str) -> Rejected | None:
        for shown, v in figures(text, hide):
            if v not in ok:
                return Rejected(f"the figure {shown} in {where} is not in the computed results")
        return None
    rule = rule_effect(res)
    if out.effect != rule:
        return Rejected(f"`effect` is `{out.effect}`, but the rule-based result is `{rule}`: the answer and the rule-based verdict must agree on whether any version clearly differs from the baseline")
    checks = [unknown("the headline", out.headline), unknown("the answer", out.answer)]
    for i, p in enumerate(out.means, 1):
        checks.append(unknown(f"point {i} of `means`", p.text))
        checks += [unknown(f"`numbers` of point {i}", str(n)) for n in p.numbers]
    for r in checks:
        if r:
            return r
    rows = prediction_rows(ctx.predictions)
    got = sorted(p.n for p in out.predictions)
    if got != sorted(rows):
        return Rejected(f"`predictions` must have one entry for each numbered row of PREDICTIONS.md, rows {rows}, got {got}")
    for pr in out.predictions:
        if r := unknown(f"`measured` of prediction {pr.n}", pr.measured):
            return r
    quoted = {v for t in (ctx.plan, ctx.predictions) for _, v in figures(t)}     # a doubt may quote a figure that is in these files
    for i, d in enumerate(out.doubts, 1):
        for shown, v in figures(d, hide):
            if v not in ok and v not in quoted:
                return Rejected(f"the figure {shown} in doubt {i} is in neither the computed results nor PLAN.md or PREDICTIONS.md")
    return Accepted(InterpretChecked(figures_checked=True, prediction_rows=tuple(rows)))


def render(out: InterpretOutput, checked: InterpretChecked, meta: Meta) -> Files:
    """The validated JSON, as the run folder's interpretation.json. ops/trial/report.py is the only thing that writes markdown."""
    return Files(files=(FileText(path="interpretation.json", text=json.dumps(out.model_dump(mode="json"), indent=1, ensure_ascii=False) + "\n"),), message="")


STEP = Step(
    name="interpret",
    instruction=instruction("ops.trial.interpret"),
    settings=Settings(model="sonnet"),
    output=wire_of(InterpretOutput, InterpretOutput.example(), InterpretOutput.model_json_schema),
    checked=InterpretChecked, verify=verify, render=render)
