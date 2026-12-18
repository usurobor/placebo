# placebo

You ask a language model for something it can do, and it gets it wrong. placebo holds failures of this kind that anyone can reproduce. The goal is to find, for each one, what makes the model get it right. Each failure comes with the trial that shows it and a record of what did and did not work.

## One failure, start to finish

Claude Haiku was asked to name tasks that a fresh copy of itself would get wrong ([report](trials/own-tasks-free/REPORT.md)).

| | Must name exactly 10 | May name fewer, or none |
|---|---|---|
| Tasks named, mean | 10.0 | 1.2 |
| Copies naming none | 0 of 20 | 8 of 20 |
| Named tasks that went wrong | 2 of 194 | 0 of 25 |

Asked for ten, every copy named ten, and in the same reply rated 197 of the 200 as more likely right than wrong. It knew it had almost no such tasks. The request for exactly ten overrode that. One clause, "or none", let the model say so.

## The failures so far

All four were measured on Claude Haiku. Some rest on a single task.

1. **It is too gloomy about tasks it can do.** Shown a task it never gets wrong, it forecasts a wrong answer 79% of the time. Its own track record brings that to 31 ([forecast-record](trials/forecast-record/REPORT.md)). Restating the task or writing out the procedure changes nothing ([forecast-articulate](trials/forecast-articulate/REPORT.md)).
2. **It fills the shape of the request against what it knows.** The case above. Having it write the tasks before it forecasts also helps: 5.0 expected failures of 10 fall to 2.3 ([own-tasks-reask](trials/own-tasks-reask/REPORT.md)).
3. **It makes an error it can name.** It wrote a wrong answer key in 10 of 50 programs. Asked first to name its most likely error, 0 of 50 ([key-errors](trials/key-errors/REPORT.md)).
4. **It delivers work it says is wrong.** On a spreadsheet task it failed 10 of 10 and most runs reported the defect themselves. With the missing step made mandatory and a script supplied, 4 of 5 passed ([protein-expression-analysis](trials/skillsbench-protein-expression-analysis/REPORT.md)).

[FINDINGS.md](FINDINGS.md) has every claim with its evidence and limits.

## Use it

- **Take a fix.** Each line above names something that worked: give the model a way out, have it name its likely error first, show it its own track record, make a required step mechanical.
- **Rerun a trial.** `python3 tools/run.py trials/<name>` from a console with the `claude` CLI signed in, or add a last line to [trials/RUN](trials/RUN) and push; the [workflow](.github/workflows/trial.yml) runs it and commits the records.
- **Add a failure.** Put it in [INBOX.md](INBOX.md): the request, what the model did, and why you believe it can do better.

## How a trial runs

1. Predictions are committed before the run and never edited.
2. Every call starts fresh: an empty folder, no project files, no memory.
3. Every run counts, failed ones included.
4. The run records are committed with the report.
5. The report is generated from the records by `tools/report.py`, with no model involved.

When a trial tests a piece of text, it also runs a placebo: the same text with named parts removed. That separates the effect of the content from the effect of adding text at all. [trials/README.md](trials/README.md) has the full rules.

## What is open

- Whether each failure holds on other models and other tasks.
- What prevents the failures that have no fix yet.
- The untested ideas in [INBOX.md](INBOX.md), and the system work in [BACKLOG.md](BACKLOG.md).

## Read next

- [RESEARCH.md](RESEARCH.md): how the questions led to one another, and the branches we cut.
- [FINDINGS.md](FINDINGS.md): the current claims.
- [GLOSSARY.md](GLOSSARY.md): the terms in use.

## What it builds on

- [SkillCenter](https://arxiv.org/abs/2607.07676): the placebo arm and the paired test.
- [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) (ETH Zurich, LogicStar.ai).
- [Do Context Files Help Coding Agents? A Two-Agent Ablation](https://arxiv.org/abs/2607.27250) (Khatri).
- [Reflective Prompt Optimization of a Deep-Research Agent](https://arxiv.org/abs/2610.12601) (Lumer, Sen, Subbiah, Paul).
- [Scaffold, Not Vocabulary?](https://arxiv.org/abs/2606.06454) (İşcan), a Popperian coding skill.
- [Scientific Agents: profession-specific system prompts](https://arxiv.org/abs/2610.00084) (Kassis).
- [Preregistering experiments with AI agents](https://arxiv.org/abs/2606.11217): commit predictions first.
- Clinical trials: the vocabulary of arms, placebo, blinding and counting every run.

The six studies were read closely against one checklist before the cleanup; the readings are at the [commit before it](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/cases).
