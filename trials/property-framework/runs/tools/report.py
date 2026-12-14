#!/usr/bin/env python3
"""Write trials/property-framework/REPORT.md from the run records. Every number in the report is computed here.

Reads: runs/table.csv (from trials/score.py), each key.json and findings.json, calibration.json,
tokens.jsonl, tokens-other.json, the guidance texts (word counts), and REVIEW.md if it exists (prediction 11).

How the numbers are made:
- A run's recall is found / seeded from table.csv. A cell (source, arm) is the mean of its two repeats.
  An arm's recall is the mean of its three source cells. The unit of analysis is the source.
- "Points" are hundredths of recall. A difference from None is taken per source, then averaged;
  its range is the smallest and largest of the three per-source differences.
- False alarms are counted per run and summed over an arm's six runs.
- Tokens are the totals the Agent tool reported for each call.
- The spread between repeats is the absolute gap in recall between repeat 1 and repeat 2 of the same cell.
"""
import collections, csv, json, pathlib, re, statistics as st

T = pathlib.Path(__file__).resolve().parents[2]
R = T / "runs"
ARMS = ["none", "placebo", "self", "v1", "v2"]
NAME = {"none": "None", "placebo": "Placebo", "self": "Self-written", "v1": "Version 1", "v2": "Version 2", "rules": "Rules (reference)"}
SOURCES = ["writing", "code-review", "data-reporting"]
rows = list(csv.DictReader(open(R / "table.csv")))
for r in rows:
    r["rec"] = int(r["found"]) / int(r["seeded"])
    r["fa"] = int(r["false_alarms"])
run = {(r["source"], r["arm"], r["repeat"]): r for r in rows}
pts = lambda x: "0.0" if abs(x) < 5e-4 else f"{100 * x:+.1f}"
pts2 = lambda x: f"{100 * x:+.2f}"
def found(a): return sum(int(run[(s, a, k)]["found"]) for s in SOURCES for k in "12")
def seeded(a): return sum(int(run[(s, a, k)]["seeded"]) for s in SOURCES for k in "12")
pct = lambda x: f"{100 * x:.1f}"
num = lambda x: f"{x:,.0f}"

def cell(s, a): return st.mean(run[(s, a, k)]["rec"] for k in "12" if (s, a, k) in run)
def arm(a): return st.mean(cell(s, a) for s in SOURCES)
def diff(a, b="none"): return [cell(s, a) - cell(s, b) for s in SOURCES]
def fa(a): return sum(run[(s, a, k)]["fa"] for s in SOURCES for k in "12")
def tok(a, col): return st.mean(int(run[(s, a, k)][col]) for s in SOURCES for k in "12")
def gap(s, a): return abs(run[(s, a, "1")]["rec"] - run[(s, a, "2")]["rec"])

expected = [(s, a, k) for s in SOURCES for a in ARMS + ["rules"] for k in "12"]
missing = [c for c in expected if c not in run or run[c]["status"] != "ok"]
gaps = {(s, a): gap(s, a) for s in SOURCES for a in ARMS}
mean_gap, max_gap = st.mean(gaps.values()), max(gaps.values())
d = {a: st.mean(diff(a)) for a in ARMS[1:]}
beyond_mean = [a for a in ARMS[1:] if abs(d[a]) > mean_gap]
beyond_max = [a for a in ARMS[1:] if abs(d[a]) > max_gap]

# seeded lines: how many are found by every run, by no run, and by some
hits, falses = collections.Counter(), []
keys = {s: json.loads((R / s / "key.json").read_text()) for s in SOURCES}
for (s, a, k), r in run.items():
    f = json.loads((R / s / a / k / "findings.json").read_text())
    for doc, lines in keys[s].items():
        for l in lines: hits[(s, doc, l)] += l in f.get(doc, [])
        for l in sorted(set(f.get(doc, [])) - set(lines)): falses.append((s, a, k, doc, l))
runs_per_line = len(ARMS + ["rules"]) * 2
always = sum(v == runs_per_line for v in hits.values()); never = sum(v == 0 for v in hits.values())
never_lines = [f"{s} {doc} line {l}" for (s, doc, l), v in sorted(hits.items()) if v == 0]

cal = {s: json.loads((R / s / "calibration.json").read_text()) for s in SOURCES}
seat_tok = sum(json.loads(l)["tokens"] for l in (R / "tokens.jsonl").read_text().splitlines())
other = {k: v for k, v in json.loads((R / "tokens-other.json").read_text()).items() if k != "note"}
all_counts = [json.loads(l)["tokens"] for l in (R / "tokens.jsonl").read_text().splitlines()] + list(other.values())
total = seat_tok + sum(other.values())
words = {a: len((R / "guidance" / f"{a}.md").read_text().split()) for a in ARMS}
skill_words = {a: st.mean(len((R / s / a / k / "skill.md").read_text().split()) for s in SOURCES for k in "12") for a in ARMS}

# prediction 11 needs the review; the reviewer writes a line "Ratings: changes the conclusion N; weakens the conclusion N; cosmetic N"
review = T / "REVIEW.md"
m = re.search(r"Ratings: changes the conclusion (\d+); weakens the conclusion (\d+); cosmetic (\d+)", review.read_text()) if review.exists() else None
if m:
    p11 = ("right" if int(m[1]) + int(m[2]) > 0 else "wrong", f"the review rates {m[1]} `changes the conclusion` and {m[2]} `weakens the conclusion`")
else:
    p11 = ("open", "decided by the review, step 8; this line is filled in by rerunning the script after it")

wt = {a: tok(a, "writer_tokens") for a in ARMS}
v1n, v2n, v2v1 = d["v1"], d["v2"], arm("v2") - arm("v1")
yes = lambda b: "right" if b else "wrong"
P = [
 (1, "Version 1 beats None on recall by at least 5 points", yes(v1n >= 0.05), f"{pts2(v1n)} points"),
 (2, "Version 1 beats None on recall by at least 15 points", yes(v1n >= 0.15), f"{pts(v1n)} points"),
 (3, "Self-written within 5 points of Version 1", yes(abs(arm('self') - arm('v1')) <= 0.05), f"{pts(arm('self') - arm('v1'))} points"),
 (4, "Version 2 within 5 points of Version 1", yes(abs(v2v1) <= 0.05), f"{pts2(v2v1)} points"),
 (5, "Version 2 costs the writer at least 20% more tokens than Version 1", yes(wt['v2'] / wt['v1'] >= 1.2), f"{100 * (wt['v2'] / wt['v1'] - 1):+.1f}%"),
 (6, "Placebo at or above None on recall", yes(arm('placebo') >= arm('none')), f"{pts(d['placebo'])} points"),
 (7, "Every guided arm costs the writer more tokens than None", yes(all(wt[a] > wt['none'] for a in ARMS[1:])), "smallest increase " + num(min(wt[a] - wt['none'] for a in ARMS[1:]))),
 (8, "Version 1 and Version 2 both raise false alarms over None", yes(fa('v1') > fa('none') and fa('v2') > fa('none')), f"None {fa('none')}, Version 1 {fa('v1')}, Version 2 {fa('v2')}"),
 (9, "Framework arms reuse the library property in at least 60% of runs on the two reuse sources", "not testable", "no pilot source has a reuse opportunity"),
 (10, "No arm differs from None by more than the spread between repeats", yes(not beyond_mean), f"mean gap {pct(mean_gap)} points; beyond it: {', '.join(NAME[a] for a in beyond_mean) or 'no arm'}"),
 (11, "The reviewer rates at least one finding `changes` or `weakens the conclusion`", *p11),
 (12, "The trial stops because the reviewer is satisfied, before three versions", "not testable", "a pilot has one round"),
]
PA = [
 (13, "The `rules` reference scores at or above every skill arm", yes(all(arm('rules') >= arm(a) for a in ARMS)), f"rules {pct(arm('rules'))}, best skill arm {pct(max(arm(a) for a in ARMS))}"),
 (14, "At least one source needs the seeder's revision", yes(any(c['revised'] for c in cal.values())), f"{sum(c['revised'] for c in cal.values())} of 3 revised"),
]
count = collections.Counter(p[2] for p in P)

def line_text(s, doc, l):
    return (R / s / "docs" / f"{doc}.md").read_text().split("\n")[l - 1]

o = []
w = o.append
w("# Pilot report: the property framework trial")
w("")
w("Pilot of [PLAN.md](PLAN.md) version 1, run on the night of 13 December 2026 (US Eastern) as [RUN.md](RUN.md) says: 3 sources, 5 arms, 2 repeats, plus the `rules` reference of Amendment A. "
  "Generated by `runs/tools/report.py` from `runs/table.csv` and the run records; every number below is computed there.")
w("")
w(f"**The result.** Version 1 scored {pts(v1n)} points against None on recall, and Version 2 {pts(v2n)}. No guided arm beat None. "
  f"None already found {pct(arm('none'))}% of the seeded lines, so the test had little room above it. Version 1's deficit is {found('none') - found('v1')} seeded lines out of {seeded('v1')}, and Version 2's is {found('none') - found('v2')}.")
w("")
w("## Skill minus none")
w("")
w("| | Recall, mean over sources | Range over sources | False alarms, 6 runs | Writer tokens per run |")
w("|---|---|---|---|---|")
for a in ["v1", "v2"]:
    ds = diff(a)
    w(f"| {NAME[a]} minus None | {pts(st.mean(ds))} points | {pts(min(ds))} to {pts(max(ds))} | {fa(a) - fa('none'):d} ({fa('none')} to {fa(a)}) | {wt[a] - wt['none']:+,.0f} ({100 * (wt[a] / wt['none'] - 1):+.1f}%) |")
w("")
w("## The arms")
w("")
w("| Arm | Recall | Lines found | writing / code-review / data-reporting | False alarms, 6 runs | Writer tokens per run | Checker tokens per run |")
w("|---|---|---|---|---|---|---|")
for a in ARMS + ["rules"]:
    per = " / ".join(pct(cell(s, a)) for s in SOURCES)
    wtok = num(wt[a]) if a != "rules" else "no writer"
    w(f"| {NAME[a]} | {pct(arm(a))}% | {found(a)} of {seeded(a)} | {per} | {fa(a)} | {wtok} | {num(tok(a, 'checker_tokens'))} |")
w("")
w(f"Every Agent call reported at least {num(min(all_counts))} tokens, so most of each count is the harness's fixed context. "
  f"Guidance length in words: " + ", ".join(f"{NAME[a]} {words[a]:,}" for a in ARMS) + ". Mean skill length in words: " + ", ".join(f"{NAME[a]} {skill_words[a]:,.0f}" for a in ARMS) + ".")
w("")
w("## Spread between repeats")
w("")
w(f"The two repeats of the same cell differ by {pct(mean_gap)} points of recall on average over the 15 skill cells, and by {pct(max_gap)} at most; {sum(g == 0 for g in gaps.values())} of the 15 cells gave the same recall twice. "
  f"Differences from None: " + ", ".join(f"{NAME[a]} {pts(d[a])}" for a in ARMS[1:]) + ". "
  f"Beyond the mean gap: {', '.join(NAME[a] for a in beyond_mean) or 'no arm'}, each below None. Beyond the largest gap: {', '.join(NAME[a] for a in beyond_max) or 'no arm'}. "
  "The mean gap is the yardstick used for prediction 10; it was chosen after the table existed, and by the largest gap the verdict reverses.")
w("")
w("## Predictions")
w("")
w("| # | Prediction | Result | Measured |")
w("|---|---|---|---|")
for p in P + PA:
    w(f"| {p[0]} | {p[1]} | {p[2]} | {p[3]} |")
w("")
w(f"Of the 12 original predictions: {count['right']} right, {count['wrong']} wrong, {count['not testable']} not testable in a pilot" + (f", {count['open']} open" if count['open'] else "") + ". Predictions 13 and 14 are Amendment A's.")
w("")
w("## False alarms on lines the key does not name")
w("")
if falses:
    for s, a, k, doc, l in falses:
        w(f"- {s}, {NAME[a]}, repeat {k}: {doc} line {l}: `{line_text(s, doc, l).strip()}`")
    w("")
    w("The reviewer judges whether each of these lines does break a rule.")
else:
    w("None.")
w("")
w("## What the pilot cannot show")
w("")
w(f"- **The test is near its ceiling.** After the one revision Amendment A allows, the rules checker scored " + ", ".join(f"{s} {cal[s]['before']['recall']} to {cal[s]['after']['recall']}" for s in SOURCES) + f" (before to after). Of {len(hits)} seeded lines, {always} were found by all {runs_per_line} runs of their source and {never} by none ({'; '.join(never_lines)}). The other {len(hits) - always - never} lines carry every difference between arms.")
w(f"- **Small numbers.** Three sources, two repeats. One seeded line in one run moves an arm's recall by about {100 / (seeded('none') / 6 * 6):.1f} points.")
w(f"- **The keys are unchecked.** All three seeders reported skipping the final reread they were asked for (`runs/seat-reports.md`). The {never} lines no run found may be faults of the key.")
w("- **Secondary outcomes were not measured**: schema validity, reuse, and script checks that run. No pilot source holds a rule the library property covers.")
w("- **Isolation was by instruction.** Each seat worked in its own folder outside the repository and was told to open nothing else. Checker documents were renamed `doc-1` to `doc-4` per seat, because the name `doc-clean` shows which one is clean.")
w("- **Models.** Seeders, the self-written author, writers and checkers ran as `sonnet`; the Version 2 author and the reviewer ran on the session's default model, as RUN.md's seat table sets. The Agent tool reports no exact version.")
w("- **Authors.** Version 2's author could not open `usurobor/tsc` (`runs/guidance/v2-notes.md`). The session that ran the pilot wrote the placebo (`runs/guidance/placebo-notes.md`).")
w("")
w("## Missing cells and tokens")
w("")
w(("No cell is missing: " if not missing else f"{len(missing)} cells missing or unreadable: " + ", ".join("/".join(c) for c in missing) + ". ") +
  f"{len(rows)} runs are in `runs/table.csv` ({len([r for r in rows if r['arm'] != 'rules'])} skill runs and {len([r for r in rows if r['arm'] == 'rules'])} rules runs). "
  f"Tokens reported by the {len(all_counts)} Agent calls up to this report: {num(total)}. The plan estimated about 2.5M for the pilot. The count leaves out the session that ran the pilot and the reviewer of step 8.")
w("")
(T / "REPORT.md").write_text("\n".join(o))
print("\n".join(o))
