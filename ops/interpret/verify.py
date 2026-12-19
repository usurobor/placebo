import re
import report

FIGURE = re.compile(r"(?<![\w.])[-\u2212+]?\d+(?:,\d{3})*(?:\.\d+)?")

def figures(text, hide=()):
    """The figures a text states, as numbers. Arm and question labels are taken out first: they name things and may hold digits."""
    for h in sorted(hide, key=len, reverse=True):
        text = text.replace(h, " ")
    return [(m.group(0), abs(float(re.sub(r"[,+\u2212-]", "", m.group(0))))) for m in FIGURE.finditer(text)]

def known(x, out):
    """Every number in the results data, as report.py prints it: one decimal for a float, %g for the truth, whole numbers as they are."""
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in ("labels", "question", "rule_answer"):
                known(v, out)
                known(k, out)
    elif isinstance(x, list):
        for v in x:
            known(v, out)
    elif isinstance(x, str) and re.fullmatch(r"-?\d+(\.\d+)?", x):
        out.add(abs(float(x)))
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        out |= {abs(float(f"{x:.1f}")), abs(float(f"{x:g}"))}
    return out

def verify(out, ctx):
    """Reject the reply when a figure is not in the computed results, or the predictions do not match the rows of PREDICTIONS.md."""
    res = ctx["results"]
    ok = known(res, {95.0})
    hide = res.get("labels", [])
    def check(where, text):
        for shown, v in figures(str(text), hide):
            if v not in ok:
                raise ValueError(f"the figure {shown} in {where} is not in the computed results")
    rule = report.rule_effect(res)
    if out["effect"] != rule:
        raise ValueError(f"`effect` is `{out['effect']}`, but the rule-based result is `{rule}`: the answer and the rule-based verdict must agree on whether any version clearly differs from the baseline")
    check("the headline", out["headline"])
    check("the answer", out["answer"])
    for i, p in enumerate(out["means"], 1):
        check(f"point {i} of `means`", p["text"])
        for n in p["numbers"]:
            check(f"`numbers` of point {i}", n)
    rows = report.prediction_rows(ctx.get("predictions", ""))
    got = sorted(p["n"] for p in out["predictions"])
    if got != sorted(rows):
        raise ValueError(f"`predictions` must have one entry for each numbered row of PREDICTIONS.md, rows {rows}, got {got}")
    for p in out["predictions"]:
        check(f"`measured` of prediction {p['n']}", p["measured"])
    quoted = {v for t in (ctx.get("plan", ""), ctx.get("predictions", "")) for _, v in figures(t)}     # a doubt may quote a figure that is in these files
    for i, d in enumerate(out["doubts"], 1):
        for shown, v in figures(d, hide):
            if v not in ok and v not in quoted:
                raise ValueError(f"the figure {shown} in doubt {i} is in neither the computed results nor PLAN.md or PREDICTIONS.md")
    return {"figures_checked": True, "prediction_rows": rows}
