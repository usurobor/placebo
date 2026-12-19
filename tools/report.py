#!/usr/bin/env python3
"""Write a run's report from its records. No model involved.

  python3 tools/report.py trials/<name>/runs/<time>

Reads calls.jsonl and trial.yaml in the run folder (the trial's own trial.yaml if the run has no copy).
Writes RESULTS.md and one chart per question (<task>.svg) beside them. Running it again rewrites both.

Order of the report: the question, the answer, what was done, the results, the limits, then details.
The answer is worked out by rule from the comparisons trial.yaml names under `main`:
a comparison counts when its 95% interval excludes 0, and it is "closer" when the arm's mean is nearer the truth.

trial.yaml fields the report uses, beyond those trial.py needs:
  question: one sentence, no project terms
  arms:     {name: {label: "plain words", text: "..."}}      # a bare string is also accepted
  tasks:    each may carry `label`, the question in a few plain words
  main:     [{task: wrong, arm: prime, against: placebo}]            # `task` is a task id or a pool id
  dropped:  written by tools/trial.py: the `main` comparisons that --arms or --tasks removed, each with `why`
  limits:   ["One model, one question"]                      # written before the run
"""
import html, json, math, pathlib, random, re, sys
import yaml

INK, MUTED, GRID, MARK, SURFACE = "#191919", "#666666", "#e6e6e6", "#257de0", "#ffffff"

def need(obj, keys, where):
    """Stop with a message naming the file and the field when a required field is missing. tools/trial.cue holds the whole shape."""
    missing = [k for k in keys if not isinstance(obj, dict) or k not in obj]
    if missing:
        sys.exit(f"{where}: missing required field {', '.join(missing)} (see tools/trial.cue)")

def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")

def boot(f, seed, n=10000):
    rng = random.Random(seed)
    ds = sorted(f(rng) for _ in range(n))
    return ds[int(0.025 * n)], ds[int(0.975 * n) - 1]

def mean_ci(a, seed):
    return boot(lambda r: mean(r.choices(a, k=len(a))), seed) if a else (float("nan"),) * 2

def diff_ci(a, b, seed):
    return boot(lambda r: mean(r.choices(a, k=len(a))) - mean(r.choices(b, k=len(b))), seed) if a and b else (float("nan"),) * 2

def chart(path, rows, lo, hi, truth, unit, what="Mean answer with 95% interval"):
    """Dot with its range per arm, on one shared axis. rows: (label, mean, ci_lo, ci_hi)."""
    W, left, right, top, rh = 760, 270, 60, 44, 34
    H = top + rh * len(rows) + 34
    x = lambda v: left + (W - left - right) * (v - lo) / (hi - lo)
    e = html.escape
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" font-size="13">',
         f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>',
         f'<text x="{left}" y="16" fill="{MUTED}">{e(what)}{e(unit)}</text>']
    step = (hi - lo) / 4 if lo < 0 else (hi - lo) / 5 if (hi - lo) % 5 == 0 or hi - lo <= 1 else 1
    t = lo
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
    path.write_text("\n".join(s) + "\n")

def prediction_rows(text):
    """The numbers of the rows of a PREDICTIONS.md: lines that start `1.` or `1)`, and table rows whose first cell is a number."""
    return [int(m.group(1) or m.group(2)) for l in (text or "").splitlines() for m in [re.match(r"\s*(?:(\d+)[.)]\s|\|\s*(\d+)\s*\|)", l)] if m]

KEYS = "t trial_dir cfg run recs arms lab solver models repeats panels P rw compare lines mains mainrows word best failed nonum base mlines part".split()

def compute(run):
    """Everything the report says, worked out from the run's records; writes nothing."""
    run = pathlib.Path(run)
    trial_dir = run.parent.parent
    cfg = run / "trial.yaml"
    where = cfg if cfg.exists() else trial_dir / "trial.yaml"
    t = yaml.safe_load(where.read_text())
    need(t, ["arms", "tasks"], where)
    for x in t["tasks"]:
        need(x, ["id"], f"{where}, a task")
    recs = [json.loads(l) for l in (run / "calls.jsonl").read_text().splitlines() if l.strip()]
    for i, r in enumerate(recs, 1):
        need(r, ["task", "arm", "repeat"], f"{run / 'calls.jsonl'} line {i}")
    arms = {k: (v if isinstance(v, dict) else {"text": v}) for k, v in t["arms"].items()}
    lab = lambda a: arms[a].get("label", a)
    solver = t.get("solver", {})
    models = sorted({m for r in recs for m in r.get("models", [])})
    repeats = max(r["repeat"] for r in recs)

    # Each question becomes one panel: {id, label, lo, hi, truth, unit, vals{arm: [..]}, missing{arm: n}, prompt}
    panels = []
    pools = t.get("pools", {})          # {id: label}: number tasks sharing a pool are reported together, as answer minus truth
    for pid, plabel in pools.items():
        members = [x for x in t["tasks"] if x.get("pool") == pid]
        truth = {x["id"]: x["number"]["truth"] for x in members}
        rs = [r for r in recs if r["task"] in truth]
        span = max(x["number"].get("max", 10) - x["number"].get("min", 0) for x in members)
        panels.append(dict(id=pid, label=plabel, lo=-span, hi=span, truth=0, unit=", answer minus observed", prompt=None, pooled=members,
                           vals={a: [r["value"] - truth[r["task"]] for r in rs if r["arm"] == a and r.get("value") is not None] for a in arms},
                           missing={a: sum(r["arm"] == a and r.get("value") is None for r in rs) for a in arms}))
    for task in [x for x in t["tasks"] if "number" in x and x.get("pool") not in pools]:
        n = task["number"]
        rs = [r for r in recs if r["task"] == task["id"]]
        panels.append(dict(id=task["id"], label=task.get("label", task["id"]), lo=n.get("min", 0), hi=n.get("max", 10),
                           truth=n.get("truth"), unit="", prompt=task["prompt"],
                           vals={a: [r["value"] for r in rs if r["arm"] == a and r.get("value") is not None] for a in arms},
                           missing={a: sum(r["arm"] == a and r.get("value") is None for r in rs) for a in arms}))
    rw = [x for x in t["tasks"] if "number" not in x]
    if rw:
        ids = {x["id"] for x in rw}
        rs = [r for r in recs if r["task"] in ids]
        panels.append(dict(id="right-answers", label=f"Share of answers that are not wrong, on {len(rw)} tasks" if any("integer" in x for x in rw) else f"Share of right answers on {len(rw)} tasks", lo=0, hi=100, truth=None,
                           unit=" (percent)", prompt=None,
                           vals={a: [100.0 * bool(r.get("right")) for r in rs if r["arm"] == a] for a in arms},
                           missing={a: 0 for a in arms}))
    P = {p["id"]: p for p in panels}
    for p in panels:
        p["mean"] = {a: mean(v) for a, v in p["vals"].items()}
        p["ci"] = {a: mean_ci(v, f"{run.name}{p['id']}{a}") for a, v in p["vals"].items()}

    def compare(p, a, b):
        d = p["mean"][a] - p["mean"][b]
        lo, hi = diff_ci(p["vals"][a], p["vals"][b], f"{run.name}{p['id']}{a}{b}")
        clear = lo > 0 or hi < 0
        closer = None if p["truth"] is None else abs(p["mean"][a] - p["truth"]) < abs(p["mean"][b] - p["truth"])
        return d, lo, hi, clear, closer

    # The answer, by rule.
    mains, lines, mainrows, mlines = [], [], [], []
    for m in t.get("main", []):
        p = P[m["task"] if m["task"] in P else "right-answers"]
        d, lo, hi, clear, closer = compare(p, m["arm"], m["against"])
        kind = "none" if not clear else "closer" if closer or (closer is None and d > 0) else "further"
        mains.append(kind)
        mainrows.append(dict(panel=p["id"], arm=lab(m["arm"]), against=lab(m["against"]), difference=d, low=lo, high=hi, verdict=kind))
        truth = f" The truth is about {p['truth']:g}." if p["truth"] is not None else ""
        if p.get("pooled"):
            truth = " A perfect forecast gives 0."
        mlines.append(f"- {p['label']}: \"{lab(m['arm'])}\" {p['mean'][m['arm']]:.1f} against \"{lab(m['against'])}\" {p['mean'][m['against']]:.1f}, difference {d:+.1f} (likely range {lo:+.1f} to {hi:+.1f}): "
                      + {"none": "no clear difference.", "closer": "clearly closer to the truth." if p["truth"] is not None else "clearly better.",
                         "further": "clearly further from the truth." if p["truth"] is not None else "clearly worse."}[kind])
        lines.append(f"- **{p['label']}** With \"{lab(m['arm'])}\": {p['mean'][m['arm']]:.1f} on average. With \"{lab(m['against'])}\": "
                     f"{p['mean'][m['against']]:.1f}.{truth} Difference {d:+.1f} (95% interval {lo:+.1f} to {hi:+.1f}): "
                     + {"none": "no clear difference.", "closer": "clearly closer to the truth." if p["truth"] is not None else "clearly better.",
                        "further": "clearly further from the truth." if p["truth"] is not None else "clearly worse."}[kind])
    for m in t.get("dropped", []):
        lines.append(f"- Named before the run, not made here: `{m['arm']}` against `{m['against']}` on `{m['task']}` ({m['why']}).")
    if not mains and t.get("dropped"):
        word = "The comparisons named before the run were dropped by the filters; the results are below."
    elif not mains:
        word = "No main comparison was named before the run; the results are below."
    elif all(k == "closer" for k in mains):
        word = "Yes."
    elif "closer" in mains:
        word = "Partly."
    elif "further" in mains:
        word = "No: it made the answer worse."
    else:
        word = "No clear effect."
    truthed = [p for p in panels if p["truth"] is not None]
    best = None
    if truthed:
        firsts = {min(arms, key=lambda a: abs(p["mean"][a] - p["truth"])) for p in truthed}
        best = firsts.pop() if len(firsts) == 1 else None

    part = left_out(t, trial_dir, arms)
    failed = sum("error" in r for r in recs)
    nonum = sum(sum(p["missing"].values()) for p in panels)
    base = "none" if "none" in arms else next(iter(arms))
    return {k: v for k, v in locals().items() if k in KEYS}

def left_out(t, trial_dir, arms):
    """One plain sentence on the planned versions and questions this run did not use, or "". Labels come from the trial's own trial.yaml when it has them."""
    dropped = t.get("dropped", [])
    if not dropped:
        return ""
    orig = yaml.safe_load((trial_dir / "trial.yaml").read_text()) if (trial_dir / "trial.yaml").exists() else {}
    name = lambda v, k: v.get("label", k) if isinstance(v, dict) else k
    tasks = {x["id"]: x.get("label", x["id"]) for x in orig.get("tasks", [])} | dict(orig.get("pools", {}))
    ids = {x["id"] for x in t["tasks"]} | set(t.get("pools", {}))
    a = list(dict.fromkeys(x for m in dropped for x in (m["arm"], m["against"]) if x not in arms))
    q = list(dict.fromkeys(m["task"] for m in dropped if m["task"] not in ids))
    join = lambda xs: xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
    what = [x for x in (f"the version{'s' * (len(a) > 1)} " + join([f'"{name(orig.get("arms", {}).get(k), k)}"' for k in a]) if a else "",
                        f"the question{'s' * (len(q) > 1)} " + join([f'"{tasks.get(k, k)}"' for k in q]) if q else "") if x]
    return f"This run used only part of the planned versions and questions: it left out {' and '.join(what)}, so the comparisons planned between them are missing."

def clean(x):
    """JSON-able: nan becomes None."""
    return None if isinstance(x, float) and x != x else x

def results(D):
    """The run's computed results as plain data: what the report prints, unrounded. The interpretation is checked against it."""
    t, arms, lab, recs, panels, compare, base = (D[k] for k in ("t", "arms", "lab", "recs", "panels", "compare", "base"))
    out = {"question": t.get("question"), "interval_level": 95, "repeats": D["repeats"], "calls": len(recs), "calls_failed": D["failed"],
           "replies_without_a_number": D["nonum"], "rule_answer": D["word"], "compared_with": lab(base), "questions": [], "main": [], "labels": []}
    for p in panels:
        row = {"id": p["id"], "label": p["label"], "truth": p["truth"], "lowest_answer": p["lo"], "highest_answer": p["hi"], "versions": []}
        for a in arms:
            v = {"label": lab(a), "mean": clean(p["mean"][a]), "interval_low": clean(p["ci"][a][0]), "interval_high": clean(p["ci"][a][1]),
                 "answers": len(p["vals"][a]), "no_number": p["missing"][a]}
            if p["id"] != "right-answers":
                v["answer_counts"] = {str(x): p["vals"][a].count(x) for x in sorted(set(p["vals"][a]))}
            if a != base:
                d, lo, hi, clear, _ = compare(p, a, base)
                v["against_baseline"] = {"difference": clean(d), "low": clean(lo), "high": clean(hi), "clear": clear}
            row["versions"].append(v)
        out["questions"].append(row)
    out["main"] = [{k: clean(v) for k, v in m.items()} for m in D["mainrows"]]
    out["labels"] = [lab(a) for a in arms] + [p["label"] for p in panels]
    return out

def rule_effect(res):
    """What the rule-based numbers say: "clear" when a comparison named before the run is clear, or, when none was made, when any version
    differs clearly from the baseline; else "none". The interpretation's `effect` must agree."""
    if res["main"]:
        return "clear" if any(m["verdict"] != "none" for m in res["main"]) else "none"
    return "clear" if any(v.get("against_baseline", {}).get("clear") for q in res["questions"] for v in q["versions"]) else "none"

def check_interpretation(i, where):
    """Raise, naming the file and the field, when the interpretation lacks what the renderer reads. It was checked against the schema on the way in,
    so this catches a hand-edited or outdated file."""
    def need_(cond, field):
        if not cond:
            raise ValueError(f"{where}: field `{field}` is missing or has the wrong form")
    text = lambda x: isinstance(x, str) and x.strip()
    need_(isinstance(i, dict), "(the whole file)")
    for f in ("headline", "answer"):
        need_(text(i.get(f)), f)
    need_(isinstance(i.get("means"), list) and i["means"], "means")
    for k, x in enumerate(i["means"]):
        need_(isinstance(x, dict) and text(x.get("text")), f"means[{k}].text")
    need_(isinstance(i.get("predictions"), list), "predictions")
    for k, x in enumerate(i["predictions"]):
        for f in ("predicted", "measured", "verdict"):
            need_(isinstance(x, dict) and text(x.get(f)), f"predictions[{k}].{f}")
        need_(type(x.get("n")) is int, f"predictions[{k}].n")
    need_(isinstance(i.get("doubts"), list) and all(text(x) for x in i["doubts"]), "doubts")

def main():
    run = pathlib.Path(sys.argv[1])
    D = compute(run)
    f = run / "interpretation.json"
    interp = json.loads(f.read_text()) if f.exists() else None
    if interp is not None:
        check_interpretation(interp, f)
    write(D, interp)

def write(D, interpretation=None):
    t, trial_dir, cfg, run, recs, arms, lab, solver, models, repeats, panels, P, rw, compare, lines, mains, mainrows, word, best, failed, nonum, base, mlines, part = (D[k] for k in KEYS)
    for p in panels:
        chart(run / f"{p['id']}.svg", [(lab(a), p["mean"][a], *p["ci"][a]) for a in arms], p["lo"], p["hi"], p["truth"], p["unit"],
              *(["Mean answer, with the range it likely falls in"] if interpretation else []))
    best_line = ["", f"Closest to the truth on every question: **{lab(best)}**."] if best else []
    sub = f"<sub>Trial `{trial_dir.name}`, run {run.name} ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>"
    if interpretation:
        main_id = mainrows[0]["panel"] if mainrows else panels[0]["id"]
        L = [f"# {interpretation['headline']}", "",
             f"<sub>Trial `{trial_dir.name}`, run {run.name} ET. A model wrote the text and a script checked its figures; the tables come from the records.</sub>", "",
             f"**The question.** {t.get('question', trial_dir.name)}", "", f"**Answer:** {interpretation['answer']}", "", f"![{P[main_id]['label']}]({main_id}.svg)", "",
             "## What was done", ""]
    else:
        L = [f"# {t.get('question', trial_dir.name)}", "", f"**Answer: {word}**", "", *lines, *best_line, "", sub, "", "## What was done", ""]
    L += [
          f"{repeats} fresh {'copy' if repeats == 1 else 'copies'} of {solver.get('model', 'the model')}{' (' + ', '.join(models) + ')' if models else ''} per version answered "
          f"each question once: {len(recs)} calls, {failed} failed. Each copy started with nothing in its context"
          f"{' and had these tools: ' + ', '.join(solver['tools']) if solver.get('tools') else ' and had no tools'}. "
          "The versions differ only in the text placed before the question.", ""]
    for p in panels:
        if p.get("pooled"):
            ex = p["pooled"][0]
            L += [f"**{p['label']}** {len(p['pooled'])} questions, each scored as the answer minus the observed value. One of them, as asked:", "",
                  *["> " + x for x in ex["prompt"].splitlines()], ""]
        if p["prompt"]:
            L += [f"**{p['label']}** The question as asked:", "", *["> " + x for x in p["prompt"].splitlines()], ""]
    if rw:
        L += [f"**The {len(rw)} tasks** are listed in `trial.yaml`; each has one checkable answer.", ""]
    L += ["| Version | Text placed before the question |", "|---|---|"]
    L += [f"| {lab(a)} | {arms[a].get('text') or '(nothing)'} |" for a in arms]
    L += ["", "## Results", ""]
    if interpretation:
        L += ([f"The rule named before the run says: **{word}**", "", *mlines] if mlines else
              [f"The rule named before the run had no comparison to judge here; each version is set against {lab(base)} below."])
        L += ["", "Likely range: where the average would probably fall with other copies of the same model.", ""]
    for p in panels:
        truth = f" Truth: about {p['truth']:g}." if p["truth"] is not None else ""
        if p.get("pooled"):
            truth = " 0 is a perfect forecast; above 0 the forecast is too high."
        L += [f"### {p['label']}", "", *([] if interpretation and p["id"] == main_id else [f"![{p['label']}]({p['id']}.svg)", ""]),
              f"| Version | Mean | {'Likely range' if interpretation else '95% interval'} | Against {lab(base)} |", "|---|---|---|---|"]
        for a in arms:
            lo, hi = p["ci"][a]
            if a == base:
                vs = "–"
            else:
                d, dlo, dhi, clear, _ = compare(p, a, base)
                vs = f"{d:+.1f} ({dlo:+.1f} to {dhi:+.1f})" + ("" if clear else ", no clear difference")
            L.append(f"| {lab(a)} | {p['mean'][a]:.1f} | {lo:.1f} to {hi:.1f} | {vs} |")
        L += ["", f"{'Each mean is over' if interpretation else 'Each dot is the mean of'} {repeats} copies{' per task' if p['id'] == 'right-answers' else ' per question' if p.get('pooled') else ''}.{truth}", ""]
    if interpretation:
        L += ["## What it means", ""] + [f"- {x['text']}" for x in interpretation["means"]] + [""]
        if interpretation["predictions"]:
            esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
            L += ["## Predictions", "", "Written before the run, in [PREDICTIONS.md](../../PREDICTIONS.md).", "", "| # | Predicted | Measured | Verdict |", "|---|---|---|---|"]
            # PLANTED DEFECT, only to test that a failed step triggers the change operation: the verdict word is looked up in a table that lacks `not tested`.
            words = {"held": "held", "missed": "missed", "partly": "partly"}
            L += [f"| {x['n']} | {esc(x['predicted'])} | {esc(x['measured'])} | {words[x['verdict']]} |" for x in sorted(interpretation["predictions"], key=lambda x: x["n"])] + [""]
    if interpretation:
        left = [f"{failed} calls failed and {nonum} replies gave no number in range; they are left out of the means."] if failed + nonum else []
        if (run / "interpretation-failed.txt").exists():
            left += [f"A model was asked to interpret this run and the step failed ({(run / 'interpretation-failed.txt').read_text().strip()}); this report has no interpretation."]
        items, seen = [], set()
        for x in [*left, *([part] if part else []), *interpretation["doubts"], *t.get("limits", []),
                  "The likely ranges cover other copies of this one model only; other models and other questions may differ."]:
            if re.sub(r"\W+", " ", x).strip().lower() not in seen:
                seen.add(re.sub(r"\W+", " ", x).strip().lower())
                items.append(x)
        L += ["## Limits", ""] + [f"- {x}" for x in items] + [""]
    else:
        L += ["## Limits", ""] + [f"- {x}" for x in t.get("limits", [])]
        if (run / "interpretation-failed.txt").exists():
            L += [f"- A model was asked to interpret this run and the step failed ({(run / 'interpretation-failed.txt').read_text().strip()}); this report has no interpretation."]
        L += [f"- {failed} calls failed and {nonum} replies gave no number in range; " + ("these are left out of the means." if failed + nonum else "nothing was left out.")]
        L += ["- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.", ""]

    L += ["## Details", ""]
    for p in [x for x in panels if x.get("pooled")]:
        L += [f"**{p['label']}** Mean answer per question:", "", "| Question | Observed | " + " | ".join(lab(a) for a in arms) + " |", "|---|---|" + "---|" * len(arms)]
        for x in p["pooled"]:
            cells = [mean([r["value"] for r in recs if r["task"] == x["id"] and r["arm"] == a and r.get("value") is not None]) for a in arms]
            L.append(f"| {x.get('label', x['id'])} | {x['number']['truth']:g} | " + " | ".join(f"{c:.0f}" for c in cells) + " |")
        L.append("")
    for p in [x for x in panels if x["id"] != "right-answers" and not x.get("pooled")]:
        L += [f"**{p['label']}** Answers given (value x copies):", "", "| Version | Answers | No number |", "|---|---|---|"]
        for a in arms:
            v = p["vals"][a]
            L.append(f"| {lab(a)} | {', '.join(f'{x} x{v.count(x)}' for x in sorted(set(v)))} | {p['missing'][a]} |")
        L.append("")
    grouped = [x for x in rw if "integer" in x]
    if grouped:
        kinds = ["correct", "unknown", "wrong", "no-answer", "error"]
        for a in arms:
            L += [f"**Outcomes by task group, {lab(a)}** (only `wrong` is a failure; `unknown` is the solver declining to answer):", "",
                  "| Group | Runs | Correct | Unknown | Wrong | No answer | Call failed | Wrong rate |", "|---|---|---|---|---|---|---|---|"]
            groups = list(dict.fromkeys(x.get("group", x["id"]) for x in grouped))
            for g in groups:
                ids = {x["id"] for x in grouped if x.get("group", x["id"]) == g}
                o = [r.get("outcome") for r in recs if r["task"] in ids and r["arm"] == a]
                c = [o.count(k) for k in kinds]
                L.append(f"| {g} | {len(o)} | " + " | ".join(map(str, c)) + f" | {100 * c[2] / len(o):.0f}% |")
            L.append("")
    if rw and not grouped:
        L += ["**Right answers per task:**", "", "| Task | " + " | ".join(lab(a) for a in arms) + " |", "|---|" + "---|" * len(arms)]
        for task in rw:
            cell = lambda a: "{}/{}".format(*[f(bool(r.get("right")) for r in recs if r["task"] == task["id"] and r["arm"] == a) for f in (sum, lambda g: len(list(g)))])
            L.append(f"| {task['id']} | " + " | ".join(cell(a) for a in arms) + " |")
        L.append("")
    cost = sum((r.get("cost_usd") or 0) + ((r.get("judge") or {}).get("cost_usd") or 0) for r in recs)
    links = [f"[{n}](../../{n})" for n in ("PLAN.md", "PREDICTIONS.md", "REPORT.md") if (trial_dir / n).exists()]
    L += [f"- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml]({'trial.yaml' if cfg.exists() else '../../trial.yaml'}).",
          f"- Written by hand for this trial: {', '.join(links) or 'nothing'}.",
          *([f"- What the model returned, as checked: [interpretation.json](interpretation.json)."] if interpretation else []),
          f"- Cost as the CLI reports it (the API price; a subscription token is not billed this): ${cost:.2f}."]
    (run / "RESULTS.md").write_text("\n".join(L) + "\n")
    print(f"Wrote {run}/RESULTS.md")

if __name__ == "__main__":
    main()
