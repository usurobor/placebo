# Runnable material

Which studies release material this project can run its own trial on. One row per study marked `take` in [CANDIDATES.md](CANDIDATES.md).

A row is **opened** when the release was cloned and counted by command on the date given; the commit is the receipt. A row is **read** when the facts come from a summary of the paper's PDF and still need checking against the file (rule 2). Nothing here was executed.

Audit of 16 December 2026.

| Study | Release | State | What is there | Blocks a run here |
|---|---|---|---|---|
| [2610.30571](https://arxiv.org/abs/2610.30571) Stale instruction files | [WenJing95/stale-docs-data](https://github.com/WenJing95/stale-docs-data) | opened at `fa3c8b8` | 40 projects under `tasks/`, each with code, instruction file, `task.json` (feature request and the choices to judge) and a held-out test. Two conditions: empty, and one 34-word sentence. `scripts/judge.py` classifies each choice from a diff and imports the standard library only. `runs.jsonl` holds 320 runs with diff and verdicts. 585 files, 8.7 MB | No licence file, so reference only. Baseline is at the floor: the paper reports 4.2% of choices following the code without the sentence (read) |
| [2602.12670](https://arxiv.org/abs/2602.12670) SkillsBench (not yet in CANDIDATES.md) | [benchflow-ai/skillsbench](https://github.com/benchflow-ai/skillsbench) | opened at `c4fd665` | 87 task directories under `tasks/`, each with `task.md`, a Dockerfile, an oracle solution and a pytest verifier; 234 skill directories under the tasks' `environment/skills/`. Apache-2.0. 1.1 GB | Every task builds a Docker image, so runs belong in the repository's workflow. Not yet judged against `trial.sensitive` |
| [2603.15401](https://arxiv.org/abs/2603.15401) SWE-Skills-Bench (not yet in CANDIDATES.md) | `github.com/GeniusHTX/SWE-Skills-Bench`, from a search result | not opened | Said to pair 49 public skills with repositories at fixed commits | |
| [2606.06454](https://arxiv.org/abs/2606.06454) Popperian skill | [PhiniteLab/popperian-coding-skill](https://github.com/PhiniteLab/popperian-coding-skill) | opened at `ae53135` | The skill: `SKILL.md` (1,515 words) and four mode files. MIT. One branch, 14 commits | The placebo text, the labels-only text and the per-problem pass tables are not in the repository. Tasks are HumanEval+; the paper reports 95.1% with no skill on Sonnet 4.6 (read), which leaves no room |
| [2607.27250](https://arxiv.org/abs/2607.27250) Two-agent ablation (R003) | `github.com/codeprakhar25/context_files-coding-agents`, named in Appendix C (read) | not reachable | `git ls-remote` asks for credentials, so the address is private, renamed or gone | No material |
| [2610.41433](https://arxiv.org/abs/2610.41433) Failure memory | [Weypher/agent-failure-memory](https://github.com/Weypher/agent-failure-memory) (read) | not opened | Said to hold harness, environment builders, frozen inputs, prompts and raw logs. Plain retry resolves 29.8% and 43.5% (read) | 75 BugsInPy bugs need a built environment per project |
| [2611.29727](https://arxiv.org/abs/2611.29727) Notary-gated loop | Zenodo 10.5281/zenodo.24338056 (read) | not opened | Code and data, said | Tasks run hidden tests in containers on sqlglot and dvc; no arm without rules |
| [2610.00084](https://arxiv.org/abs/2610.00084) Scientific agents | [K-Dense-AI/scientific-agents](https://github.com/K-Dense-AI/scientific-agents) at `48dedd2` (read) | not opened | The profile texts only | The paper says evaluation code and logs are not public (read) |
| [2612.12725](https://arxiv.org/abs/2612.12725) Skill sections | none given (read) | no release found | | 12 small repositories, scored in Docker; 90.3% with no skill on Haiku 4.5 (read) |
| [2610.12601](https://arxiv.org/abs/2610.12601) Deep-research prompt (R004) | none given | no release found | | Scorer is a model judge behind a paid API |
| [2611.40028](https://arxiv.org/abs/2611.40028) Skill certification | none in the first half of the paper (read) | second half unread | Task generators from a seed, described | |
| [2607.07676](https://arxiv.org/abs/2607.07676) SkillCenter (R001) | | not audited | | |
| [2602.11988](https://arxiv.org/abs/2602.11988) AGENTS.md (R002) | | not audited | | |

## Reading

One study of eleven releases tasks, both conditions, a script scorer and its own scored runs: 2610.30571. It can carry a first trial with three arms (the sentence, nothing, a placebo sentence of equal length), and the 320 published runs give the scorer a proof: a judge written here must reproduce the published verdicts from the published diffs.

The outcome it measures is which convention the agent follows. It measures one instruction, and says nothing about skills in general.
