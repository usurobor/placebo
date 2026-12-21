"""Pure: print a run's report from its computed results. `python3 -m ops.trial.report <run folder>` (run_folder.py) reads the records and writes it.

The report reads top down: the question, the answer, what was done, the results, the limits, then details. The answer is worked out by rule from the comparisons trial.yaml names under `main`:
a comparison counts when its 95% interval excludes 0, and it is "closer" when the arm's mean is nearer the truth. The figures come from ops/trial/results.py.
"""
import html
import re
from dataclasses import dataclass
from typing import assert_never, get_args

from ops.trial.interpret.facts import facts_of, title
from ops.trial.interpret.shapes import Prose
from ops.trial.results import Computed, mean
from ops.trial.settings import Form, IntegerTask, JsonForm, Number, Outcome, TextForm
from ops.trial.solve.step import SolveNumber

INK, MUTED, GRID, MARK, SURFACE = "#191919", "#666666", "#e6e6e6", "#257de0", "#ffffff"


def chart(rows: list[tuple[str, float, float, float]], lo: Number, hi: Number, truth: Number | None, unit: str, what: str = "Mean answer with 95% interval") -> str:
    """Dot with its range per arm, on one shared axis. rows: (label, mean, ci_lo, ci_hi). Returns the SVG text."""
    W, left, right, top, rh = 760, 270, 60, 44, 34
    H = top + rh * len(rows) + 34

    def x(v: float) -> float:
        return left + (W - left - right) * (v - lo) / (hi - lo)
    e = html.escape
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" font-size="13">',
         f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>',
         f'<text x="{left}" y="16" fill="{MUTED}">{e(what)}{e(unit)}</text>']
    step = (hi - lo) / 4 if lo < 0 else (hi - lo) / 5 if (hi - lo) % 5 == 0 or hi - lo <= 1 else 1
    t: float = lo
    while t <= hi + 1e-9:
        s.append(f'<line x1="{x(t):.1f}" y1="{top - 8}" x2="{x(t):.1f}" y2="{H - 30}" stroke="{GRID}"/>')
        s.append(f'<text x="{x(t):.1f}" y="{H - 12}" fill="{MUTED}" text-anchor="middle">{t:g}</text>')
        t += step
    if truth is not None:
        anchor, dx = ("start", 6) if truth < (lo + hi) / 2 else ("end", -6)
        s.append(f'<line x1="{x(truth):.1f}" y1="{top - 14}" x2="{x(truth):.1f}" y2="{H - 30}" stroke="{INK}" stroke-dasharray="4 3"/>')
        s.append(f'<text x="{x(truth) + dx:.1f}" y="{top - 12}" fill="{INK}" text-anchor="{anchor}">{"no error" if lo < 0 else f"truth, about {truth:g}"}</text>')
    for i, (label, m, a, b) in enumerate(rows):
        y = top + rh * i + rh / 2
        s.append(f'<text x="{left - 14}" y="{y + 4:.1f}" fill="{INK}" text-anchor="end">{e(label)}</text>')
        if m == m:
            s.append(f'<line x1="{x(a):.1f}" y1="{y}" x2="{x(b):.1f}" y2="{y}" stroke="{MARK}" stroke-width="2" stroke-linecap="round"/>')
            s.append(f'<circle cx="{x(m):.1f}" cy="{y}" r="5.5" fill="{MARK}" stroke="{SURFACE}" stroke-width="2"/>')
            s.append(f'<text x="{x(b) + 10:.1f}" y="{y + 4:.1f}" fill="{INK}">{m:.1f}</text>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


def charts(c: Computed, interpretation: Prose | None) -> tuple[tuple[str, str], ...]:
    """(file name, SVG text) for each question."""
    what = ["Mean answer, with the range it likely falls in"] if interpretation else []
    return tuple((f"{p.id}.svg", chart([(c.label(a), p.stat(a).mean, *p.stat(a).ci) for a in c.trial.arm_ids()], p.lo, p.hi, p.truth, p.unit, *what)) for p in c.panels)


@dataclass(frozen=True)
class RunFiles:
    """What the run folder and the trial folder hold that the report mentions."""
    own_config: bool                     # the run folder has its own trial.yaml
    handwritten: tuple[str, ...]         # of PLAN.md, PREDICTIONS.md, REPORT.md, those the trial folder has
    interpretation_failed: str | None    # the text of interpretation-failed.txt
    dry: bool = False                    # the run was a dry run


def left_out_lines(c: Computed) -> list[str]:
    """Per version, the calls that failed from the outside and are left out of its means, and a warning when the versions differ in that number. Nothing when no call failed so."""
    counts = [(c.label(a), c.left_out_in(a)) for a in c.trial.arm_ids()]
    if not any(n for _, n in counts):
        return []
    each = ", ".join(f"{name} {n}" for name, n in counts)
    lines = [f"Failed from the outside and left out of the means: {each}."]
    if len({n for _, n in counts}) > 1:
        lines.append(f"Warning: the versions differ in how many calls failed from the outside ({each}); their means rest on different numbers of calls.")
    return lines


def render(c: Computed, interpretation: Prose | None, files: RunFiles) -> str:
    t, panels, arms = c.trial, c.panels, c.trial.arm_ids()
    lab, recs, repeats, rw, base = c.label, c.calls, c.repeats, c.rw, c.base
    solver = t.solver
    asked = any(a.form for a in t.arms)      # some version sets how the answer is asked for

    def how(form: Form | None) -> str:
        match form:
            case None:
                return f"the form, sample answer {SolveNumber.example().value}"
            case TextForm():
                return "free text"
            case JsonForm(example=None):
                return "the form, no sample answer"
            case JsonForm(example=n):
                return f"the form, sample answer {n}"
            case _ as never:
                assert_never(never)
    failed_note = files.interpretation_failed.strip() if files.interpretation_failed is not None else None
    mark = "DRY RUN, canned replies: " if files.dry else ""
    nomodel = " **A dry run: no model was called, and the figures mean nothing.**" if files.dry else ""
    sub = f"<sub>Trial `{c.trial_name}`, run {c.run_name} ET.{nomodel} This report is generated from the run's records by `ops/trial/report`; no model wrote it.</sub>"
    best_line = ["", f"Closest to the truth on every question: **{lab(c.best)}**."] if c.best else []
    main_id = c.mainrows[0].panel if c.mainrows else panels[0].id
    P = {p.id: p for p in panels}      # a local lookup table
    if interpretation:
        L = [f"# {mark}{interpretation.headline}", "",
             f"<sub>Trial `{c.trial_name}`, run {c.run_name} ET.{nomodel} A model wrote the text as a template and a script filled in every figure; the tables come from the records.</sub>", "",
             f"**The question.** {t.question or c.trial_name}", "", *([interpretation.figures, ""] if interpretation.figures else []), f"**Answer:** {interpretation.answer}", "", f"![{P[main_id].label}]({main_id}.svg)", "",
             "## What was done", ""]
    else:
        head = [f"# {mark}{title(c, facts_of(c, ()))}", "", f"**The question.** {t.question or c.trial_name}"] if t.answers else [f"# {mark}{t.question or c.trial_name}", "", f"**Answer: {c.word}**"]
        L = [*head, "", *c.lines, *best_line, "", sub, "", "## What was done", ""]
    models = " (" + ", ".join(c.models) + ")" if c.models else ""
    L += [f"{repeats} fresh {'copy' if repeats == 1 else 'copies'} of {solver.model if solver.model is not None else 'the model'}{models} per version answered "
          f"each question once: {len(recs)} calls, {c.failed} failed. Each copy started with nothing in its context"
          f"{' and had these tools: ' + ', '.join(solver.tools) if solver.tools else ' and had no tools'}. "
          f"The versions differ {'in the text placed before the question and in how the answer is asked for' if asked else 'only in the text placed before the question'}.", ""]
    for p in panels:
        if p.pooled:
            L += [f"**{p.label}** {len(p.pooled)} questions, each scored as the answer minus the observed value. One of them, as asked:", "",
                  *["> " + x for x in p.pooled[0].prompt.splitlines()], ""]
        if p.prompt:
            L += [f"**{p.label}** The question as asked:", "", *["> " + x for x in p.prompt.splitlines()], ""]
    if rw:
        L += [f"**The {len(rw)} tasks** are listed in `trial.yaml`; each has one checkable answer.", ""]
    L += [f"| Version | Text placed before the question |{' How the answer is asked |' if asked else ''}", "|---|---|" + "---|" * asked]
    L += [f"| {lab(a)} | {t.text_of(a) or '(nothing)'} |{' ' + how(t.form_of(a)) + ' |' if asked else ''}" for a in arms]
    L += ["", "## Results", ""]
    if interpretation:
        L += ([f"The rule named before the run says: **{c.word}**", "", *c.mlines] if c.mlines else
              [f"The rule named before the run had no comparison to judge here; each version is set against {lab(base)} below."])
        L += ["", "Likely range: where the average would probably fall with other copies of the same model.", ""]
    for p in panels:
        truth = f" Truth: about {p.truth:g}." if p.truth is not None else ""
        if p.pooled:
            truth = " 0 is a perfect forecast; above 0 the forecast is too high."
        L += [f"### {p.label}", "", *([] if interpretation and p.id == main_id else [f"![{p.label}]({p.id}.svg)", ""]),
              f"| Version | Mean | {'Likely range' if interpretation else '95% interval'} | Against {lab(base)} |", "|---|---|---|---|"]
        for a in arms:
            lo, hi = p.stat(a).ci
            if a == base:
                vs = "–"
            else:
                k = c.compare(p, a, base)
                vs = f"{k.d:+.1f} ({k.lo:+.1f} to {k.hi:+.1f})" + ("" if k.clear else ", no clear difference")
            L.append(f"| {lab(a)} | {p.stat(a).mean:.1f} | {lo:.1f} to {hi:.1f} | {vs} |")
        L += ["", f"{'Each mean is over' if interpretation else 'Each dot is the mean of'} {repeats} copies{' per task' if p.id == 'right-answers' else ' per question' if p.pooled else ''}.{truth}", ""]
    if interpretation:
        L += ["## What it means", ""] + [f"- {x}" for x in interpretation.means] + [""]
        if interpretation.predictions:
            def esc(x: str) -> str:
                return x.replace("|", "\\|").replace("\n", " ")
            rows = interpretation.predictions
            if any(x.verdict is None for x in rows):
                L += ["## Predictions", "", "Written before the run, in [PREDICTIONS.md](../../PREDICTIONS.md), as prose, so no script could judge them. As written:", "", "| # | Predicted |", "|---|---|"]
                L += [f"| {x.n} | {esc(x.predicted)} |" for x in rows] + [""]
            else:
                where = "[predictions.yaml](predictions.yaml); a script computed each verdict from the results" if interpretation.computed else "[PREDICTIONS.md](../../PREDICTIONS.md)"
                L += ["## Predictions", "", f"Written before the run, in {where}.", "", "| # | Predicted | Measured | Verdict |", "|---|---|---|---|"]
                L += [f"| {x.n} | {esc(x.predicted)} | {esc(x.measured or '')} | {x.verdict} |" for x in rows] + [""]
        left = [f"{c.failed} calls failed and {c.nonum} replies gave no number in range; they are left out of the means."] if c.failed + c.nonum else []
        left += left_out_lines(c)
        if failed_note is not None:
            left += [f"A model was asked to interpret this run and the step failed ({failed_note}); this report has no interpretation."]
        items: list[str] = []
        seen: set[str] = set()
        for x in [*left, *interpretation.doubts, *t.limits,
                  "The likely ranges cover other copies of this one model only; other models and other questions may differ."]:
            if re.sub(r"\W+", " ", x).strip().lower() not in seen:
                seen.add(re.sub(r"\W+", " ", x).strip().lower())
                items.append(x)
        L += ["## Limits", ""] + [f"- {x}" for x in items] + [""]
    else:
        L += ["## Limits", ""] + [f"- {x}" for x in t.limits]
        if failed_note is not None:
            L += [f"- A model was asked to interpret this run and the step failed ({failed_note}); this report has no interpretation."]
        L += [f"- {c.failed} calls failed and {c.nonum} replies gave no number in range; " + ("these are left out of the means." if c.failed + c.nonum else "nothing was left out.")]
        L += [f"- {x}" for x in left_out_lines(c)]
        L += ["- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.", ""]

    L += ["## Details", ""]
    for p in [x for x in panels if x.pooled]:
        assert p.pooled
        L += [f"**{p.label}** Mean answer per question:", "", "| Question | Observed | " + " | ".join(lab(a) for a in arms) + " |", "|---|---|" + "---|" * len(arms)]
        for pt in p.pooled:
            cells = [mean([r.value for r in recs if r.task == pt.id and r.arm == a and r.value is not None]) for a in arms]
            L.append(f"| {pt.label or pt.id} | {pt.number.truth:g} | " + " | ".join(f"{k:.0f}" for k in cells) + " |")
        L.append("")
    for p in [x for x in panels if x.id != "right-answers" and not x.pooled]:
        L += [f"**{p.label}** Answers given (value x copies):", "", "| Version | Answers | No number |", "|---|---|---|"]
        for a in arms:
            v = p.stat(a).vals
            L.append(f"| {lab(a)} | {', '.join(f'{x} x{v.count(x)}' for x in sorted(set(v)))} | {p.stat(a).missing} |")
        L.append("")
    grouped = [x for x in rw if isinstance(x, IntegerTask)]
    if grouped:
        kinds = get_args(Outcome)
        for a in arms:
            L += [f"**Outcomes by task group, {lab(a)}** (only `wrong` is a failure; `unknown` is the solver declining to answer):", "",
                  "| Group | Runs | Correct | Unknown | Wrong | No answer | Call failed | Wrong rate |", "|---|---|---|---|---|---|---|---|"]
            for g in dict.fromkeys(x.group or x.id for x in grouped):
                ids = {x.id for x in grouped if (x.group or x.id) == g}
                o = [r.outcome for r in recs if r.task in ids and r.arm == a]
                n = [o.count(k) for k in kinds]
                answered = len(o) - sum(r.failed_outside is True for r in recs if r.task in ids and r.arm == a)      # a call that failed from the outside is neither wrong nor right
                rate = f"{100 * n[2] / answered:.0f}%" if answered else "–"
                L.append(f"| {g} | {len(o)} | " + " | ".join(map(str, n)) + f" | {rate} |")
            L.append("")
    if rw and not grouped:
        L += ["**Right answers per task:**", "", "| Task | " + " | ".join(lab(a) for a in arms) + " |", "|---|" + "---|" * len(arms)]
        for task in rw:
            def cell(a: str, task_id: str = task.id) -> str:
                rs = [bool(r.right) for r in recs if r.task == task_id and r.arm == a and not r.failed_outside]
                return f"{sum(rs)}/{len(rs)}"
            L.append(f"| {task.id} | " + " | ".join(cell(a) for a in arms) + " |")
        L.append("")
    cost = sum((r.cost_usd or 0) + ((r.judge.cost_usd or 0) if r.judge else 0) for r in recs)
    links = [f"[{n}](../../{n})" for n in files.handwritten]
    L += [f"- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml]({'trial.yaml' if files.own_config else '../../trial.yaml'}).",
          f"- Written by hand for this trial: {', '.join(links) or 'nothing'}.",
          *(["- What the model returned, as checked: [interpretation.json](interpretation.json)."] if interpretation else []),
          f"- Cost as the CLI reports it (the API price; a subscription token is not billed this): ${cost:.2f}."]
    return "\n".join(L) + "\n"
