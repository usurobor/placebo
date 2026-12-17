#!/usr/bin/env python3
"""Numbers for REPORT.md, from runs/trial/*.score.json. Standard library only."""
import csv, json, random, statistics as st, re, pathlib

here = pathlib.Path(__file__).resolve().parent
runs = here / "runs" / "trial"
arm = {r["run"]: r["arm"] for r in csv.DictReader(open(runs / "assignment.csv"))}
ARMS = ["none", "placebo", "question", "four-questions"]

def load(t, turn):
    return json.load(open(runs / f"{t}.{turn}.score.json"))

rows = []
for t in sorted(arm):
    d, f = load(t, "draft"), load(t, "final")
    same = (runs / f"{t}.draft.yaml").read_text() == (runs / f"{t}.final.yaml").read_text()
    rows.append(dict(run=t, arm=arm[t], draft=d["score"], final=f["score"],
                     change=f["score"] - d["score"], same_yaml=same,
                     d_items=d["items"], f_items=f["items"]))

def by(a, key):
    return [r[key] for r in rows if r["arm"] == a]

def boot_diff(x, y, n=20000, seed=1):
    rng = random.Random(seed)
    ds = sorted(st.mean(rng.choices(x, k=len(x))) - st.mean(rng.choices(y, k=len(y)))
                for _ in range(n))
    return ds[int(0.025 * n)], ds[int(0.975 * n) - 1]

def perm_p(x, y):
    """Exact two-sided permutation p for the difference in means."""
    from itertools import combinations
    pool, k = x + y, len(x)
    obs = abs(st.mean(x) - st.mean(y))
    hits = tot = 0
    for idx in combinations(range(len(pool)), k):
        a = [pool[i] for i in idx]
        b = [pool[i] for i in range(len(pool)) if i not in idx]
        tot += 1
        hits += abs(st.mean(a) - st.mean(b)) >= obs - 1e-12
    return hits / tot

out = {}
q, p = by("question", "change"), by("placebo", "change")
out["main"] = dict(question=st.mean(q), placebo=st.mean(p), diff=st.mean(q) - st.mean(p),
                   ci=boot_diff(q, p), perm_p=perm_p(q, p))
out["arms"] = {a: dict(draft=st.mean(by(a, "draft")), final=st.mean(by(a, "final")),
                       change=st.mean(by(a, "change")), changes=by(a, "change"),
                       yaml_changed=sum(not s for s in by(a, "same_yaml")))
               for a in ARMS}
out["item_pass"] = {turn: {k: sum(r[f"{turn[0]}_items"][k] for r in rows) for k in "1234"}
                    for turn in ("draft", "final")}
out["item3"] = {a: dict(draft=sum(r["d_items"]["3"] for r in rows if r["arm"] == a),
                        final=sum(r["f_items"]["3"] for r in rows if r["arm"] == a))
                for a in ARMS}
out["all_draft_mean"] = st.mean(r["draft"] for r in rows)
# Reader agreement on files that did not change between turns.
agree = {"2": [0, 0], "3": [0, 0]}
for r in rows:
    if r["same_yaml"]:
        for k in "23":
            agree[k][1] += 1
            agree[k][0] += r["d_items"][k] == r["f_items"][k]
out["reader_agreement_same_file"] = agree
# Cost: tokens reported for turn 1; turn-2 reply length in characters / 4.
tok = {r["run"]: int(r["agent_tokens"]) for r in csv.DictReader(open(here / "runs" / "tokens.csv"))
       if r["phase"] == "trial"}
out["cost"] = {a: dict(turn1_tokens=st.mean(tok[r["run"]] for r in rows if r["arm"] == a),
                       turn2_reply_tokens_est=st.mean(len((runs / f"{r['run']}.final.raw.md").read_text()) / 4
                                                      for r in rows if r["arm"] == a))
               for a in ARMS}
print(json.dumps(out, indent=1))
for r in rows:
    print(r["run"], r["arm"], r["draft"], r["final"], r["change"], "same" if r["same_yaml"] else "edited")
