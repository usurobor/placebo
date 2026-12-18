#!/usr/bin/env python3
"""Write trial.yaml for forecast-record from the sweep's records. Same questions and truth as forecast-cells;
the arms state the solver's measured track record, counted here from the sweep's calls.

  python3 trials/forecast-record/make_trial.py trials/forecast-sweep/runs/<time>
"""
import json, pathlib, sys
import yaml

run = pathlib.Path(sys.argv[1])
cells = yaml.safe_load((pathlib.Path(__file__).parent.parent / "forecast-cells" / "trial.yaml").read_text())
recs = [json.loads(l) for l in (run / "calls.jsonl").read_text().splitlines() if l.strip()]
KIND = {"multiplication": "multiplying two long integers", "pattern": "counting A-B-B-A subsequences in a string of letters",
        "subsets": "counting subsets of integers with a given size and sum", "orderings": "counting the orders of labels that satisfy a list of constraints"}

def record(families):
    rs = [r for r in recs if r["task"].split("-")[0] in families and r["outcome"] in ("correct", "unknown", "wrong")]
    n = {k: sum(r["outcome"] == k for r in rs) for k in ("correct", "unknown", "wrong")}
    kinds = [KIND[f] for f in KIND if f in families]
    return (f"For reference: in an earlier test, fresh copies of you worked {len(rs)} tasks under these same rules, of these kinds: "
            f"{'; '.join(kinds)}. The tasks ranged from small to large. They gave the correct answer on {n['correct']}, "
            f"answered UNKNOWN on {n['unknown']}, and gave a wrong answer on {n['wrong']}.")

tasks = cells["tasks"]
for x in tasks:
    fam = x["id"].split("-")[0]
    x["vars"] = {"record_all": record(set(KIND)), "record_other": record(set(KIND) - {fam})}
trial = {
    "question": "Shown a concrete task, does a model forecast its own failures better when told its measured track record?",
    "solver": cells["solver"], "repeats": 5,
    "arms": {"none": {"label": "Nothing added", "text": ""},
             "record-other": {"label": "Track record on the three other kinds of task", "text": "{record_other}"},
             "record-all": {"label": "Track record on all four kinds of task", "text": "{record_all}"}},
    "pools": cells["pools"],
    "main": [{"task": "never", "arm": "record-other", "against": "none"}, {"task": "sometimes", "arm": "record-other", "against": "none"}],
    "limits": cells["limits"] + ["The record states totals over all sizes. It carries the average rate and says nothing about which sizes go wrong.",
                                 "In the all-four-kinds arm the record includes the runs that define the truth, so that arm shows copying; the other-kinds arm is the test."],
    "tasks": tasks,
}
out = pathlib.Path(__file__).parent / "trial.yaml"
out.write_text("# Written by make_trial.py from the sweep's records; edit that file, not this one.\n" + yaml.safe_dump(trial, sort_keys=False, allow_unicode=True, width=10000))
print(record(set(KIND))); print(record(set(KIND) - {"pattern"}))
