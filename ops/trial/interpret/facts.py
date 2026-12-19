"""Pure: the facts of a run, written once as plain words; the verdict of each prediction, computed; the substitution of facts into the model's template; the prose the report prints."""
import re
from typing import Literal, assert_never

from ops.trial.interpret.shapes import (Average, Comparison, Counts, EarlierInterpretation, Fact, InterpretOutput, LeftOut, PredictionFact, PredictionRow,
                                         PredictionVerdict, Prose, Stored, Truth)
from ops.trial.results import Computed
from ops.trial.settings import DifferenceAbout, MeanAbout, NoNumberAbout, PredictionEntry, Range


def q(s: str) -> str:
    return f"\u201c{s}\u201d"


def clause(f: Fact) -> str:
    """The fact as words that fit inside a sentence: its figures, its direction and, for a comparison, what the rule says about chance."""
    match f:
        case Average():
            return f"with {q(f.version)} the average on {q(f.asked)} was {f.mean:.1f}"
        case Comparison():
            size = f"{abs(f.d):.1f}"
            how = "about the same as" if size == "0.0" else f"{size} {'lower' if f.d < 0 else 'higher'} than"
            chance = "a gap this size is more than chance would give" if f.clear else "a gap this size could be chance"
            return (f"with {q(f.version)} the average on {q(f.asked)} was {how} with {q(f.baseline)} ({f.mean:.1f} against {f.other:.1f}), "
                    f"in this run of {f.copies} copies each; {chance}")
        case Truth():
            return f"the trial states the true figure for {q(f.asked)} as about {f.truth:g}"
        case Counts():
            return f"the run made {f.calls} calls; {f.failed} failed and {f.no_number} replies gave no number in range"
        case LeftOut():
            return f.said[0].lower() + f.said[1:].rstrip(".")
        case PredictionFact():
            return f"prediction {f.n}, {q(f.text)}: {f.verdict}; {f.measured}"
        case _:
            assert_never(f)


def sentence(f: Fact) -> str:
    c = clause(f)
    return c[0].upper() + c[1:] + "."


def said_range(r: Range) -> str:
    match r.low, r.high:
        case lo, None:
            return f"predicted at least {lo:g}"
        case None, hi:
            return f"predicted at most {hi:g}"
        case lo, hi:
            return f"predicted between {lo:g} and {hi:g}"


def measured(e: PredictionEntry, facts: tuple[Fact, ...]) -> tuple[Fact, float] | None:
    """The fact a prediction is about, and the figure to hold against its range; None when this run has no such fact."""
    match e.about:
        case MeanAbout(arm=a, task=t):
            return next(((f, f.mean) for f in facts if isinstance(f, Average) and (f.arm, f.question) == (a, t)), None)
        case DifferenceAbout(arm=a, against=b, task=t):
            return next(((f, f.d) for f in facts if isinstance(f, Comparison) and (f.arm, f.against, f.question) == (a, b, t)), None)
        case NoNumberAbout():
            return next(((f, float(f.no_number)) for f in facts if isinstance(f, Counts)), None)
        case _:
            assert_never(e.about)


def judged(e: PredictionEntry, facts: tuple[Fact, ...]) -> tuple[PredictionVerdict, str]:
    """held, missed or not tested, and the words that show why. The only place a verdict is made."""
    counts = next(f for f in facts if isinstance(f, Counts))
    short = [f"it needs at least {need} {what} and this run had {have}"
             for need, have, what in ((e.needs.copies, counts.copies, "copies per version"), (e.needs.calls, counts.calls, "calls")) if need is not None and have < need]
    if short:
        return "not tested", "; ".join(short)
    got = measured(e, facts)
    if got is None:
        return "not tested", "this run has no such figure (a version or question it names was not run)"
    fact, value = got
    r = e.range
    inside = (r.low is None or value >= r.low) and (r.high is None or value <= r.high)
    return ("held" if inside else "missed"), f"{clause(fact)}; {said_range(r)}"


def facts_of(c: Computed, entries: tuple[PredictionEntry, ...]) -> tuple[Fact, ...]:
    """Every fact the interpretation may point at, with ids stable within a run: m (averages), d (comparisons), t (truths), n (counts), x (what was left out), p (predictions)."""
    arms = c.trial.arm_ids()
    means = [Average(id=f"m{i}", arm=a, question=p.id, version=c.label(a), asked=p.label, mean=p.stat(a).mean)
             for i, (p, a) in enumerate(((p, a) for p in c.panels for a in arms), 1)]
    pairs = [(p, a, c.base) for p in c.panels for a in arms if a != c.base]
    by_id = {p.id: p for p in c.panels}      # a local lookup table
    pairs += [(by_id[m.task if m.task in by_id else "right-answers"], m.arm, m.against) for m in c.trial.main if m.against != c.base]
    diffs = []
    for i, (p, a, b) in enumerate(pairs, 1):
        k = c.compare(p, a, b)
        diffs.append(Comparison(id=f"d{i}", arm=a, against=b, question=p.id, version=c.label(a), baseline=c.label(b), asked=p.label,
                                mean=p.stat(a).mean, other=p.stat(b).mean, d=k.d, clear=k.clear, copies=c.repeats))
    truths = [Truth(id=f"t{i}", asked=p.label, truth=p.truth) for i, p in enumerate((p for p in c.panels if p.truth is not None), 1) if p.truth is not None]
    base: tuple[Fact, ...] = (*means, *diffs, *truths, Counts(id="n1", calls=len(c.calls), failed=c.failed, no_number=c.nonum, copies=c.repeats),
                              *([LeftOut(id="x1", said=c.part)] if c.part else []))
    preds = []
    for e in entries:
        verdict, why = judged(e, base)
        preds.append(PredictionFact(id=f"p{e.n}", n=e.n, text=e.text, verdict=verdict, measured=why))
    return (*base, *preds)


def labels_of(c: Computed) -> tuple[str, ...]:
    """The names of the versions and questions: they may hold digits that the model's own text may repeat."""
    return tuple(c.label(a) for a in c.trial.arm_ids()) + tuple(p.label for p in c.panels)


def rule_effect(c: Computed, facts: tuple[Fact, ...]) -> Literal["clear", "none"]:
    """"clear" when a comparison named before the run is clear or, when none was named, when any version differs clearly from the baseline; else "none"."""
    if c.mainrows:
        return "clear" if any(m.verdict != "none" for m in c.mainrows) else "none"
    return "clear" if any(f.clear for f in facts if isinstance(f, Comparison) and f.against == c.base) else "none"


PLACEHOLDER = re.compile(r"\{([^{}]*)\}")


def fill(text: str, facts: tuple[Fact, ...]) -> str:
    """The text with each `{id}` replaced by the fact's words; a fact at the start of a sentence starts with a capital."""
    by_id = {f.id: f for f in facts}      # a local lookup table

    def one(m: re.Match[str]) -> str:
        words = clause(by_id[m.group(1)])
        before = text[:m.start()].rstrip()
        return words[0].upper() + words[1:] if not before or before[-1] in ".!?" else words
    return PLACEHOLDER.sub(one, text)


def written_rows(text: str) -> tuple[tuple[int, str], ...]:
    """The numbered rows of a PREDICTIONS.md as written: lines that start `1.` or `1)`, and table rows whose first cell is a number."""
    out = []
    for line in text.splitlines():
        m = re.match(r"\s*(?:(\d+)[.)]\s+(.*)|\|\s*(\d+)\s*\|(.*))", line)
        if m:
            out.append((int(m.group(1) or m.group(3)), (m.group(2) or " ".join(m.group(4).strip().strip("|").split("|"))).strip()))
    return tuple(out)


def prose_of(stored: Stored, c: Computed, entries: tuple[PredictionEntry, ...], rows: tuple[tuple[int, str], ...]) -> Prose:
    """What the report prints. A template is filled from the facts and its predictions are the computed ones, or the rows as written when the trial has none as data."""
    match stored:
        case EarlierInterpretation():
            return Prose(headline=stored.headline, answer=stored.answer, means=tuple(p.text for p in stored.means), doubts=stored.doubts, computed=False, earlier=True,
                         predictions=tuple(PredictionRow(n=p.n, predicted=p.predicted, measured=p.measured, verdict=p.verdict) for p in sorted(stored.predictions, key=lambda p: p.n)))
        case InterpretOutput():
            facts = facts_of(c, entries)
            judged_rows = tuple(PredictionRow(n=f.n, predicted=f.text, measured=f.measured[0].upper() + f.measured[1:] + ".", verdict=f.verdict)
                                for f in sorted((f for f in facts if isinstance(f, PredictionFact)), key=lambda f: f.n))
            written = tuple(PredictionRow(n=n, predicted=t, measured=None, verdict=None) for n, t in rows)
            return Prose(headline=fill(stored.headline, facts), answer=fill(stored.answer, facts), means=tuple(fill(m, facts) for m in stored.means),
                         doubts=tuple(fill(d, facts) for d in stored.doubts), predictions=judged_rows or written, computed=bool(judged_rows), earlier=False)
        case _:
            assert_never(stored)
