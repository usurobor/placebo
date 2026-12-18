# placebo

placebo studies why a language model that can do a task well so often needs many rounds of correction to get there. The cost falls on the person directing it, who often finds it easier to do the work themselves. placebo collects specific failures of this kind, looks for the patterns in them, and tests what prevents them. Every claim rests on a trial that anyone can rerun.

## What we hold

- A skill can fix a step the solver knows and skips: 4 of 5 runs passed with the xlsx skill, 0 of 10 without ([FINDINGS](FINDINGS.md), row 1).
- Naming overconfidence researchers cut the forecast of own failures from 5.53 to 2.45 of 10; it does nothing on concrete tasks ([FINDINGS](FINDINGS.md), row 4).
- The solver's own track record cut a 79-point forecast to 31 and could not tell which task is hard ([FINDINGS](FINDINGS.md), row 5).
- Writing its own tasks first cut the forecast from 5.0 to 2.3, with no new information ([FINDINGS](FINDINGS.md), row 6).

## Where we are

The open question is the first item in [INBOX.md](INBOX.md): tasks the model fails although a direct question shows it holds the knowledge, because the claim is only a step toward something else. [RESEARCH.md](RESEARCH.md) tells how we got here, question by question.

## How a trial runs

1. Predictions are committed before the run, and never edited.
2. Every call starts fresh: an empty folder, no project files, no memory.
3. Every run counts, failed ones included.
4. The run records are committed with the report.
5. The report is generated from the records by `tools/report.py`; no model is involved.

Start one from a console with `python3 tools/run.py trials/<name>` (needs the `claude` CLI signed in), or add a last line to [trials/RUN](trials/RUN) and push. The workflow in [trial.yml](.github/workflows/trial.yml) runs it and commits the records. [trials/README.md](trials/README.md) has the full rules.

## The placebo arm

When a trial tests a text, it also runs a placebo: the same text with named parts removed, so the effect of the content can be told from the effect of adding text. A skill that says "recompute the denominator" has a cue (look at denominators) and a procedure (how to recompute). A placebo that keeps the heading tests the procedure beyond the cue. One that drops the heading tests both.

Every trial publishes both texts and names what was removed. The four-arm design (none, placebo, self-written, skill) is available. A trial uses the arms its question needs.

## Layout

```
README.md      the purpose, what we hold, where we are, how a trial runs
RESEARCH.md    the path: each question, what answered it, the question it raised
FINDINGS.md    current claims, each with its evidence and strength
INBOX.md       open things to explore
BACKLOG.md     work on the system itself
GLOSSARY.md    the terms in use
trials/        one folder per trial: PLAN.md, PREDICTIONS.md, trial.yaml or run.py, runs/, REPORT.md
trials/RUN     each new last line starts a trial
tools/         run.py, report.py, score.py, test_tools.py
.github/workflows/
```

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
