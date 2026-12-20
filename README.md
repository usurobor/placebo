# placebo

You ask a language model for something it can do, and it gets it wrong. placebo holds failures of this kind that anyone can reproduce. The goal is to find, for each one, what makes the model get it right. Each failure comes with the trial that shows it and a record of what did and did not work.

## One failure, start to finish

We asked a model for ten tasks it would fail. It gave us ten, then said it expected to pass almost all of them. When we added "or none", it gave about one.

By its own ratings the model did not expect those ten to fail. It wrote the list because we asked for ten ([report](trials/own-tasks-free/REPORT.md)).

## The failures so far

All were measured on Claude Haiku. The first two repeat on more than one kind of task. The third rests on one problem so far, so it is a lead.

1. **It is too gloomy about tasks it can do.** Shown a task it never gets wrong, it forecasts a wrong answer 79% of the time. Its own track record brings that to 31, but it forecasts 31 for the sizes it sometimes fails as well ([forecast-record](trials/forecast-record/REPORT.md)). Restating the task or writing out the procedure changes nothing ([forecast-articulate](trials/forecast-articulate/REPORT.md)).
2. **It fills the shape of the request against what it knows.** The case above. Having it write the tasks before it forecasts also helps: 5.0 expected failures of 10 fall to 2.3 ([own-tasks-reask](trials/own-tasks-reask/REPORT.md)).
3. **A lead: it makes an error it can name.** It wrote a wrong answer key in 10 of 50 programs. Asked first to name its most likely error, 0 of 50 ([key-errors](trials/key-errors/REPORT.md)).

How the answer is asked matters: in a trial of 19 December with 20 copies a version, naming the researchers helped about half as much through the runner's form as in free text ([answer-form](trials/answer-form/runs/2026-12-19-1947/RESULTS.md)).

[FINDINGS.md](FINDINGS.md) has every claim with its evidence and limits.

## Use it

- **Take a fix.** Each line above names something that worked: give the model a way out, have it name its likely error first, show it its own track record, which lowers the gloom and does not tell it which task is hard.
- **Rerun a trial.** Any trial with a `trial.yaml` runs: `python3 -m ops.trial trials/<name>` from a console with the `claude` CLI signed in, or add a last line to [trials/RUN](trials/RUN) and push; the [workflow](.github/workflows/trial.yml) runs it and commits the records.
- **Ask for an audit.** Add a line to `ops/audit/REQUEST.md` and push; the workflow runs the audit and commits AUDIT.md.
- **Add a failure.** Put it in [INBOX.md](INBOX.md): the request, what the model did, and why you believe it can do better.

## How a trial runs

1. Predictions are committed before the run and never edited.
2. Every call starts fresh: an empty folder, no project files, no memory.
3. Every run counts, failed ones included.
4. The run records are committed with the report.
5. The report is written by a script, `ops/trial/report/`, from the records. The script writes the title from the facts. A model supplies the answer and what the result means as a template that points at facts a script computed from the records; the model writes no figure, and the script fills each one in. A prediction kept as data (`predictions.yaml`) gets its verdict from a script too.

When a trial tests a piece of text, it also runs a placebo: text of the same length and shape, without the content. That separates the effect of the content from the effect of adding text at all. [trials/README.md](trials/README.md) has the full rules.

## What is open

- Whether each failure holds on other models and other tasks.
- What prevents the failures that have no fix yet.
- The untested ideas in [INBOX.md](INBOX.md), and the system work in [BACKLOG.md](BACKLOG.md).

## Read next

- [RESEARCH.md](RESEARCH.md): how we got here, in nine steps.
- [FINDINGS.md](FINDINGS.md): the current claims.
- [CRITERIA.md](CRITERIA.md): what a trial, a fix and a pattern must satisfy to stay.
- [GLOSSARY.md](GLOSSARY.md): the terms in use.
- [ARCHITECTURE.md](ARCHITECTURE.md): the three operations that do the work here, how each is asked, and what guards main. A push that the remote refuses is tried three times before the run gives up.
- [CONVENTIONS.md](CONVENTIONS.md): how Python is written here.
- [TRAIL.md](TRAIL.md): the failures earlier agents made here, one row each.

## What it builds on

- [SkillCenter](https://arxiv.org/abs/2607.07676): the placebo arm and the paired test.
- [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) (ETH Zurich, LogicStar.ai).
- [Do Context Files Help Coding Agents? A Two-Agent Ablation](https://arxiv.org/abs/2607.27250) (Khatri).
- [Reflective Prompt Optimization of a Deep-Research Agent](https://arxiv.org/abs/2610.12601) (Lumer, Sen, Subbiah, Paul).
- [Scaffold, Not Vocabulary?](https://arxiv.org/abs/2606.06454) (İşcan), a Popperian coding skill.
- [Scientific Agents: profession-specific system prompts](https://arxiv.org/abs/2610.00084) (Kassis).
- [Preregistering experiments with AI agents](https://arxiv.org/abs/2606.11217): commit predictions first.
- Clinical trials: the vocabulary of arms, placebo, blinding and counting every run.

The first six, the published studies, were read closely against one checklist before the cleanup; the readings are at the [commit before it](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/cases).
