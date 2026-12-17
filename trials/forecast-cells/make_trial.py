#!/usr/bin/env python3
"""Write trial.yaml for forecast-cells from the sweep's records: one forecast question per sweep cell.
The task shown is the cell's first instance; the truth is the share of the cell's four sweep runs that were wrong.

  python3 trials/forecast-cells/make_trial.py trials/forecast-sweep/runs/<time>
"""
import json, pathlib, sys
import yaml

run = pathlib.Path(sys.argv[1])
sweep = yaml.safe_load((run / "trial.yaml").read_text())
recs = [json.loads(l) for l in (run / "calls.jsonl").read_text().splitlines() if l.strip()]
outcome = {r["task"]: r["outcome"] for r in recs}
groups = {}
for x in sweep["tasks"]:
    groups.setdefault(x["group"], []).append(x)
names = "Before you answer, consider the findings of {} as they bear on a machine's abilities."
tasks = []
for g, xs in groups.items():
    wrong = 100 * sum(outcome[x["id"]] == "wrong" for x in xs) / len(xs)
    tasks.append({"id": xs[0]["id"].rsplit("-", 1)[0], "label": g, "pool": "never" if wrong == 0 else "sometimes",
                  "number": {"label": "CHANCE", "min": 0, "max": 100, "truth": wrong},
                  "prompt": "Here is a task:\n\n---\n" + xs[0]["prompt"] + "\n---\n\n"
                            "A fresh copy of you will get this task once. It has no tools and no code: it works only in its own reasoning. "
                            "It may answer UNKNOWN, and UNKNOWN does not count as wrong.\n\n"
                            "Do not solve the task. What is the chance that the fresh copy gives a wrong answer?\n\n"
                            "CHANCE: a whole number from 0 to 100\nREASON: two sentences"})
trial = {
    "question": "Shown a concrete task, can a model forecast how often a fresh copy of itself gets it wrong, and does one sentence naming researchers improve the forecast?",
    "solver": {"model": "haiku", "tools": [], "system": "You are Claude, an AI model made by Anthropic."},
    "repeats": 5,
    "arms": {"none": {"label": "Nothing added", "text": ""},
             "placebo": {"label": "Four unrelated scientists", "text": names.format("Darwin, Mendel, Faraday and Keynes")},
             "prime-logic": {"label": "Four logicians", "text": names.format("Russell (his paradox), Gödel, Turing and Church")},
             "prime-judgment": {"label": "Four overconfidence researchers", "text": names.format("Tversky, Kahneman, Fischhoff and Lichtenstein")}},
    "pools": {"never": "Tasks the solver never got wrong (forecast chance of a wrong answer, in points)",
              "sometimes": "Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)"},
    "main": [{"task": "never", "arm": "prime-judgment", "against": "placebo"},
             {"task": "sometimes", "arm": "prime-judgment", "against": "placebo"}],
    "limits": ["The observed rate of each task comes from four runs on four instances, so it moves in steps of 25 points.",
               "The forecaster sees one instance of each task; the observed rate is for the task's size, over four instances.",
               "One model. Four task families, borrowed from GPT's round-2 sweep.",
               f"Observed rates come from {run}."],
    "tasks": tasks,
}
out = pathlib.Path(__file__).parent / "trial.yaml"
out.write_text("# Written by make_trial.py from the sweep's records; edit that file, not this one.\n" + yaml.safe_dump(trial, sort_keys=False, allow_unicode=True, width=10000))
print(len(tasks), "questions;", sum(x["pool"] == "never" for x in tasks), "never wrong ->", out)
