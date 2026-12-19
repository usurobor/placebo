"""Pure: what a run's records say, worked out: the means, the intervals, the comparisons named before the run and the rule-based answer. Records in, values out.
The report (report.py) prints these; the interpretation is checked against `Results`, the same numbers as plain data."""
import math
import random
from dataclasses import dataclass
from typing import Callable, Literal, assert_never

from ops.core.shapes import Shape
from ops.trial.settings import Call, IntegerTask, NumberTask, Task, Trial

Number = int | float
Verdict = Literal["none", "closer", "further"]
NAN = float("nan")


def mean(xs: tuple[Number, ...] | list[Number]) -> float:
    return sum(xs) / len(xs) if xs else NAN


def boot(f: Callable[[random.Random], float], seed: str, n: int = 10000) -> tuple[float, float]:
    rng = random.Random(seed)
    ds = sorted(f(rng) for _ in range(n))
    return ds[int(0.025 * n)], ds[int(0.975 * n) - 1]


def mean_ci(a: tuple[Number, ...], seed: str) -> tuple[float, float]:
    return boot(lambda r: mean(r.choices(a, k=len(a))), seed) if a else (NAN, NAN)


def diff_ci(a: tuple[Number, ...], b: tuple[Number, ...], seed: str) -> tuple[float, float]:
    return boot(lambda r: mean(r.choices(a, k=len(a))) - mean(r.choices(b, k=len(b))), seed) if a and b else (NAN, NAN)


def prediction_rows(text: str) -> list[int]:
    """The numbers of the rows of a PREDICTIONS.md: lines that start `1.` or `1)`, and table rows whose first cell is a number."""
    import re
    return [int(m.group(1) or m.group(2)) for line in (text or "").splitlines() for m in [re.match(r"\s*(?:(\d+)[.)]\s|\|\s*(\d+)\s*\|)", line)] if m]


@dataclass(frozen=True)
class ArmStat:
    arm: str
    vals: tuple[Number, ...]
    missing: int
    mean: float
    ci: tuple[float, float]


@dataclass(frozen=True)
class Panel:
    id: str
    label: str
    lo: Number
    hi: Number
    truth: Number | None
    unit: str
    prompt: str | None
    pooled: tuple[NumberTask, ...] | None
    stats: tuple[ArmStat, ...]

    def stat(self, arm: str) -> ArmStat:
        return next(s for s in self.stats if s.arm == arm)


@dataclass(frozen=True)
class Compared:
    d: float
    lo: float
    hi: float
    clear: bool
    closer: bool | None


@dataclass(frozen=True)
class MainRow:
    panel: str
    arm: str
    against: str
    difference: float
    low: float
    high: float
    verdict: Verdict


@dataclass(frozen=True)
class Computed:
    trial: Trial
    trial_name: str
    run_name: str
    calls: tuple[Call, ...]
    panels: tuple[Panel, ...]
    rw: tuple[Task, ...]                # the tasks scored right or wrong
    lines: tuple[str, ...]              # the answer's lines, plain form
    mlines: tuple[str, ...]             # the same, for the form with an interpretation
    mainrows: tuple[MainRow, ...]
    word: str
    best: str | None
    failed: int
    nonum: int
    base: str
    part: str
    models: tuple[str, ...]
    repeats: int

    def label(self, arm: str) -> str:
        return self.trial.label_of(arm)

    def compare(self, p: Panel, a: str, b: str) -> Compared:
        d = p.stat(a).mean - p.stat(b).mean
        lo, hi = diff_ci(p.stat(a).vals, p.stat(b).vals, f"{self.run_name}{p.id}{a}{b}")
        closer = None if p.truth is None else abs(p.stat(a).mean - p.truth) < abs(p.stat(b).mean - p.truth)
        return Compared(d, lo, hi, lo > 0 or hi < 0, closer)


def _stats(arms: tuple[str, ...], run: str, pid: str, vals: Callable[[str], tuple[Number, ...]], missing: Callable[[str], int]) -> tuple[ArmStat, ...]:
    return tuple(ArmStat(a, vals(a), missing(a), mean(vals(a)), mean_ci(vals(a), f"{run}{pid}{a}")) for a in arms)


def panels_of(t: Trial, recs: tuple[Call, ...], run: str) -> tuple[Panel, ...]:
    arms = t.arm_ids()
    out: list[Panel] = []
    for pool in t.pools:            # number tasks sharing a pool are reported together, as answer minus truth
        members = tuple(x for x in t.tasks if isinstance(x, NumberTask) and x.pool == pool.id)
        truth = {x.id: x.number.truth for x in members}      # a local lookup table
        rs = [r for r in recs if r.task in truth]
        span = max((x.number.max if x.number.max is not None else 10) - (x.number.min if x.number.min is not None else 0) for x in members)
        def diffs(a: str, rs: list[Call] = rs, truth: dict[str, Number | None] = truth) -> tuple[Number, ...]:
            return tuple(r.value - (truth[r.task] or 0) for r in rs if r.arm == a and r.value is not None)
        def absent(a: str, rs: list[Call] = rs) -> int:
            return sum(r.arm == a and r.value is None for r in rs)
        out.append(Panel(pool.id, pool.label, -span, span, 0, ", answer minus observed", None, members, _stats(arms, run, pool.id, diffs, absent)))
    for task in (x for x in t.tasks if isinstance(x, NumberTask) and x.pool not in {p.id for p in t.pools}):
        n = task.number
        rs = [r for r in recs if r.task == task.id]
        def given(a: str, rs: list[Call] = rs) -> tuple[Number, ...]:
            return tuple(r.value for r in rs if r.arm == a and r.value is not None)

        def lacking(a: str, rs: list[Call] = rs) -> int:
            return sum(r.arm == a and r.value is None for r in rs)
        out.append(Panel(task.id, task.label or task.id, n.min if n.min is not None else 0, n.max if n.max is not None else 10, n.truth, "", task.prompt, None,
                         _stats(arms, run, task.id, given, lacking)))
    rw = tuple(x for x in t.tasks if not isinstance(x, NumberTask))
    if rw:
        ids = {x.id for x in rw}
        rs = [r for r in recs if r.task in ids]
        what = f"Share of answers that are not wrong, on {len(rw)} tasks" if any(isinstance(x, IntegerTask) for x in rw) else f"Share of right answers on {len(rw)} tasks"
        out.append(Panel("right-answers", what, 0, 100, None, " (percent)", None, None, _stats(
            arms, run, "right-answers", lambda a: tuple(100.0 * bool(r.right) for r in rs if r.arm == a), lambda a: 0)))
    return tuple(out)


def left_out(t: Trial, original: Trial | None) -> str:
    """One plain sentence on the planned versions and questions this run did not use, or "". Labels come from the trial's own trial.yaml when it has them."""
    if not t.dropped:
        return ""
    orig = original or t
    ids = {x.id for x in t.tasks} | {p.id for p in t.pools}
    a = list(dict.fromkeys(x for m in t.dropped for x in (m.arm, m.against) if x not in t.arm_ids()))
    q = list(dict.fromkeys(m.task for m in t.dropped if m.task not in ids))
    def join(xs: list[str]) -> str:
        return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
    what = [x for x in (f"the version{'s' * (len(a) > 1)} " + join([f'"{orig.label_of(k)}"' for k in a]) if a else "",
                        f"the question{'s' * (len(q) > 1)} " + join([f'"{orig.question_label(k)}"' for k in q]) if q else "") if x]
    return f"This run used only part of the planned versions and questions: it left out {' and '.join(what)}, so the comparisons planned between them are missing."


def ending(kind: Verdict, has_truth: bool) -> str:
    match kind:
        case "none":
            return "no clear difference."
        case "closer":
            return "clearly closer to the truth." if has_truth else "clearly better."
        case "further":
            return "clearly further from the truth." if has_truth else "clearly worse."
        case _:
            assert_never(kind)


def compute(t: Trial, recs: tuple[Call, ...], trial_name: str, run_name: str, original: Trial | None) -> Computed:
    """Everything the report says, worked out from the run's records."""
    arms = t.arm_ids()
    models = tuple(sorted({m for r in recs for m in r.models}))
    repeats = max(r.repeat for r in recs)
    panels = panels_of(t, recs, run_name)
    P = {p.id: p for p in panels}      # a local lookup table
    c0 = Computed(t, trial_name, run_name, recs, panels, tuple(x for x in t.tasks if not isinstance(x, NumberTask)), (), (), (), "", None, 0, 0, "", "", models, repeats)
    rows: list[MainRow] = []
    lines: list[str] = []
    mlines: list[str] = []
    for m in t.main:
        p = P[m.task if m.task in P else "right-answers"]
        cmp = c0.compare(p, m.arm, m.against)
        kind: Verdict = "none" if not cmp.clear else "closer" if cmp.closer or (cmp.closer is None and cmp.d > 0) else "further"
        rows.append(MainRow(p.id, c0.label(m.arm), c0.label(m.against), cmp.d, cmp.lo, cmp.hi, kind))
        truth = f" The truth is about {p.truth:g}." if p.truth is not None else ""
        if p.pooled:
            truth = " A perfect forecast gives 0."
        ends = ending(kind, p.truth is not None)
        ma, mb = p.stat(m.arm).mean, p.stat(m.against).mean
        mlines.append(f"- {p.label}: \"{c0.label(m.arm)}\" {ma:.1f} against \"{c0.label(m.against)}\" {mb:.1f}, difference {cmp.d:+.1f} (likely range {cmp.lo:+.1f} to {cmp.hi:+.1f}): {ends}")
        lines.append(f"- **{p.label}** With \"{c0.label(m.arm)}\": {ma:.1f} on average. With \"{c0.label(m.against)}\": "
                     f"{mb:.1f}.{truth} Difference {cmp.d:+.1f} (95% interval {cmp.lo:+.1f} to {cmp.hi:+.1f}): {ends}")
    for m in t.dropped:
        lines.append(f"- Named before the run, not made here: `{m.arm}` against `{m.against}` on `{m.task}` ({m.why}).")
    kinds = [r.verdict for r in rows]
    if not kinds and t.dropped:
        word = "The comparisons named before the run were dropped by the filters; the results are below."
    elif not kinds:
        word = "No main comparison was named before the run; the results are below."
    elif all(k == "closer" for k in kinds):
        word = "Yes."
    elif "closer" in kinds:
        word = "Partly."
    elif "further" in kinds:
        word = "No: it made the answer worse."
    else:
        word = "No clear effect."
    truthed = [p for p in panels if p.truth is not None]
    best: str | None = None
    if truthed:
        firsts = {min(arms, key=lambda a: abs(p.stat(a).mean - (p.truth or 0))) for p in truthed}
        best = firsts.pop() if len(firsts) == 1 else None
    return Computed(t, trial_name, run_name, recs, panels, c0.rw, tuple(lines), tuple(mlines), tuple(rows), word, best,
                    sum(r.error is not None for r in recs), sum(sum(s.missing for s in p.stats) for p in panels),
                    "none" if "none" in arms else arms[0], left_out(t, original), models, repeats)


# ---- the results as plain data, for the interpretation to be checked against --------------------------------------------------

class Against(Shape):
    difference: float | None
    low: float | None
    high: float | None
    clear: bool


class AnswerCount(Shape):
    answer: str
    count: int


class VersionResult(Shape):
    label: str
    mean: float | None
    interval_low: float | None
    interval_high: float | None
    answers: int
    no_number: int
    answer_counts: tuple[AnswerCount, ...] | None
    against_baseline: Against | None


class QuestionResult(Shape):
    id: str
    label: str
    truth: Number | None
    lowest_answer: Number
    highest_answer: Number
    versions: tuple[VersionResult, ...]


class MainResult(Shape):
    panel: str
    arm: str
    against: str
    difference: float | None
    low: float | None
    high: float | None
    verdict: Verdict


class Results(Shape):
    question: str | None
    interval_level: int
    repeats: int
    calls: int
    calls_failed: int
    replies_without_a_number: int
    rule_answer: str
    compared_with: str
    questions: tuple[QuestionResult, ...]
    main: tuple[MainResult, ...]
    labels: tuple[str, ...]


def clean(x: float) -> float | None:
    """JSON-able: nan becomes None."""
    return None if x != x else x


def results(c: Computed) -> Results:
    """The run's computed results as plain data: what the report prints, unrounded."""
    questions = []
    for p in c.panels:
        versions = []
        for a in c.trial.arm_ids():
            s = p.stat(a)
            counts = None if p.id == "right-answers" else tuple(AnswerCount(answer=str(x), count=s.vals.count(x)) for x in sorted(set(s.vals)))
            against = None
            if a != c.base:
                k = c.compare(p, a, c.base)
                against = Against(difference=clean(k.d), low=clean(k.lo), high=clean(k.hi), clear=k.clear)
            versions.append(VersionResult(label=c.label(a), mean=clean(s.mean), interval_low=clean(s.ci[0]), interval_high=clean(s.ci[1]),
                                          answers=len(s.vals), no_number=s.missing, answer_counts=counts, against_baseline=against))
        questions.append(QuestionResult(id=p.id, label=p.label, truth=p.truth, lowest_answer=p.lo, highest_answer=p.hi, versions=tuple(versions)))
    return Results(question=c.trial.question, interval_level=95, repeats=c.repeats, calls=len(c.calls), calls_failed=c.failed, replies_without_a_number=c.nonum,
                   rule_answer=c.word, compared_with=c.label(c.base), questions=tuple(questions),
                   main=tuple(MainResult(panel=m.panel, arm=m.arm, against=m.against, difference=clean(m.difference), low=clean(m.low), high=clean(m.high), verdict=m.verdict) for m in c.mainrows),
                   labels=tuple(c.label(a) for a in c.trial.arm_ids()) + tuple(p.label for p in c.panels))


def rule_effect(res: Results) -> Literal["clear", "none"]:
    """What the rule-based numbers say: "clear" when a comparison named before the run is clear, or, when none was made, when any version
    differs clearly from the baseline; else "none". The interpretation's `effect` must agree."""
    if res.main:
        return "clear" if any(m.verdict != "none" for m in res.main) else "none"
    return "clear" if any(v.against_baseline.clear for q in res.questions for v in q.versions if v.against_baseline) else "none"
