# Build or borrow

One row per component this repository implements itself. Before anything is built, existing projects are searched; if using one is simpler than building, it is used. The weekly review repeats the search for every row, oldest check first, so a component can be replaced when something simpler appears.

Verdicts: `build` (looked, nothing simpler), `borrow` (uses an existing project), `unchecked` (built before this rule; search still owed).

| Component | What it does | Size | Existing projects looked at | Verdict | Reason | Checked |
|---|---|---|---|---|---|---|
| `ops/pull.py` | Pulls new arXiv items from keyword feeds and from papers citing our cases | 110 lines, no dependencies | [gpt_paper_assistant](https://github.com/tatsu-lab/gpt_paper_assistant); [Research Intelligence System](https://mahdims.github.io/blog/research-intelligence-system.html); several arXiv digest forks | build | Both bundle their own model filter, keys and a publishing step. The first drops authors below an h-index cutoff, which would have dropped our third case, by an independent researcher. Adapting either is more work than 110 lines. Read from search summaries and README excerpts only; the repositories were not opened | 14 Dec 2026, after it was built |
| Skill schema | Validates skills | 28 lines of CUE | CUE itself | borrow | Uses the `cue` binary | 14 Dec 2026 |
| Model loops in Actions | Runs a model on a schedule in the repository | workflow step | [Claude Code GitHub Action](https://code.claude.com/docs/en/github-actions) | borrow | Used as is | 14 Dec 2026 |
| Trial runner | Runs the four arms | not built | Inspect | borrow | Planned on Inspect | 11 Dec 2026 |
| `ops/state.py` | Event log, resume, retry, stuck | 100 lines | none yet | unchecked | | |
| `ops/check.py` | Format checks on cases, runbooks and skills | 110 lines | none yet | unchecked | | |
| `ops/report.py` | Daily mechanical report | 50 lines | none yet | unchecked | | |
| `fetch-sources` workflow | Downloads a listed PDF and hashes it | 40 lines | none yet | unchecked | | |
| Feed triage by a model | Judges abstracts against "what enters" | runbook step | the paper scouts above | unchecked | Their filter prompts, with relevant and not-relevant examples per topic, are worth reading before ours is revised | |
| The project itself | A controlled trial for agent skills | | SkillCenter, the preregistration paper, Inspect (see README) | build | Open again: the inbox holds "Certifying That an Agent Skill Helps" (29 Nov 2026), not yet read | 11 Dec 2026 |
