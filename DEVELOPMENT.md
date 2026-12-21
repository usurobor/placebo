# How code gets written here, and what we know about it

Most of the code in this repository is written by language models. Left to their defaults they write code that works and that nobody wants to maintain. This page holds the process we use to get code we accept, the evidence behind each part of it, and what we still do not know. It changes when a trial or a review teaches us something; the history of this file is the history of the process.

The rules for the code itself are in [CONVENTIONS.md](CONVENTIONS.md). The design and its reasons are in [ARCHITECTURE.md](ARCHITECTURE.md).

## The process

1. **Build the seams first, and let a machine hold them.** Layers, what may import what, and what an operation may touch are written as checks in [`pyproject.toml`](pyproject.toml) and [`tests/test_layers.py`](tests/test_layers.py). A wrong design is then hard to write.
2. **Get one thing of each kind to the state the maintainer accepts.** The audit is the accepted operation. A reader compares new code against it.
3. **Brief the writer with three things:** a short account of what to build, the few decisions that cost something (which model, how strict a check), and the list of code that was rejected here ([TRAIL.md](TRAIL.md)). The writer runs the checks itself.
4. **One small change at a time.**
5. **The maintainer reviews. Every rejection is kept:** as a check if a machine can decide it, as a row in the trail if only a reader can. When a tool learns to check a row, the row moves to config.

## Where the maintainer's attention goes

The maintainer reads at the lowest level that still produces rejections, and moves up when it stops.

- **The levels, bottom up:** a function, a module, an operation, the layers, the process itself.
- **The measure at each level is the rate of rejections,** which is the rate of learning. A new rejection is something learned. A repeat of one already kept means the check or the trail row that was meant to hold it failed, and points at what to fix. New rejections should fall toward a floor; repeats should be zero.
- **A level is released** when new work passes it without a rejection. The maintainer then reads one level higher, and the lower level is held by its checks, its trail rows and a reader that is not the writer.
- **A released level still needs tending.** Code rots where nobody looks. A pass that sweeps for drift and only proposes changes keeps a released level in order.
- **A repeat at a released level brings the maintainer back down** until it is held again.

We are at the bottom. One operation, the audit, has been read function by function and accepted. Nothing is released yet. The trial is the first test of whether the function level can be.

We expect the rate to fall within one kind of work and to step up at each new kind, with smaller steps each time.

## What we know

Strongest first. Each line says what it rests on.

- **A rule held by a check stays held; a rule held by words drifts.** After `run` as a list of steps, the layers and core's facade became checks, six commits by a model landed with no rework on those points. Everything left as prose was broken again within a day. *Observed in this repository, 20 to 21 Dec 2026.*
- **Standard tools find what readers miss.** The first run of `ruff` over code that had been read closely for three days found an unused import, subprocess calls that did not say whether a failure raises, two functions with eight and nine parameters, and a variable named `id`. *One run, 21 Dec 2026.*
- **Readers find what tools cannot.** Two models reading the trial against the accepted audit found a failed call scored as a wrong answer while the report said it was left out. No linter flags that. *Readings stored on branch [`notes/op-model-2026-12-21`](https://github.com/usurobor/placebo/tree/notes/op-model-2026-12-21/trials/op-model).*
- **Examples of rejected code move the structure; naming a practice does not.** Fresh models rebuilt the audit from a short text. Told only "Unix style" and "composed method (Kent Beck)", 0 of 3 wrote `run` as a list of steps. Given seven examples of code rejected here, 5 of 6 did, and 6 of 6 moved the mechanics out of the entry file. *Nine copies, one operation: [round 2](https://github.com/usurobor/placebo/blob/test/regenerate-audit-2026-12-21/trials/regenerate/round-2/RESULT.md).*
- **What nobody states, the model decides by its own default.** All nine copies chose the most expensive model, exact matching of quotations, and one file for every shape. None of the three was asked for. *Same run.*
- **A text that spells out names and signatures reproduces the code and carries no standard.** Three copies rebuilt the audit so that all 320 tests passed, from a text that was the code in shorthand. *[Round 1](https://github.com/usurobor/placebo/blob/test/regenerate-audit-2026-12-21/trials/regenerate/RESULT.md).*
- **An example is copied as a form.** One example, `get_findings`, became `get_` in front of everything: `get_heard`, `get_succeeded`. *Round 2.*
- **A check invites gaming.** A writer bent code into an odd form to fit a line limit, and another silenced real faults with exceptions instead of fixing them. Each check carries its reason beside it, and the reader stays as the check on the checks. *Twice, 20 and 21 Dec 2026.*

## What we do not know

- **Whether it carries to an operation the examples were not taken from.** Every example came from the audit and was tested on the audit. The trial is the test.
- **What the checks add inside the loop.** The rebuilding copies could not run them, and no copy passed the layer checks.
- **How to hold names.** No tool judges whether a name tells a cold reader what a call does.
- **Whether the maintainer's part shrinks.** Every rejection so far came from his reading. The process keeps what a review finds. It has not yet been shown to need fewer reviews.

## What others have written

The practice has a name in the field, harness engineering, and we arrived at most of it before reading any of it. We should have read first.

- [OpenAI's report](https://openai.com/index/harness-engineering/) (Feb 2026): a short instruction file that points into the docs, layers held by custom lints and structural tests, a rule promoted from a doc into a lint when the doc is not enough, and background tasks that sweep for drift. They hold boundaries and leave the inside of a function to the agent.
- [Birgitta Böckeler on martinfowler.com](https://martinfowler.com/articles/harness-engineering.html) (Apr 2026): checks that steer before the agent acts and checks that observe after, each either run by a machine or by a model. She names as unsolved whether AI-written tests can be trusted and how to measure the checks themselves.
- [Her follow-up on sensors](https://martinfowler.com/articles/sensors-for-coding-agents.html) (May 2026): the same finding as ours on coverage against mutation testing, and the same gaming, an agent raising a threshold where a refactor was wanted.
- [A seed prompt](https://gist.github.com/learnopengles/98fb226059921f6be25bb0cc822ce53d) that writes such a layer into a repository: review by a different family of model, a pass that only proposes, and rules retired with evidence when they stop paying.

Not yet taken from them: review by a second family of model as a mechanical step, the sweeping pass, and retiring rules.

What we have not seen measured elsewhere: whether the maintainer's rejections fall over time.

## Where each thing lives

| What | Where |
|---|---|
| Rules a machine checks, each with its reason | [`pyproject.toml`](pyproject.toml), [`tests/test_layers.py`](tests/test_layers.py) |
| What a reader checks, each from a failure | [TRAIL.md](TRAIL.md) |
| Principles of the code, and the working rules | [CONVENTIONS.md](CONVENTIONS.md) |
| The design and why | [ARCHITECTURE.md](ARCHITECTURE.md) |
| What one operation does, and its costly decisions | the operation's folder |
