# R003: A two-agent ablation of context files

## 1. Source

Khatri (independent researcher), "Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories", [arXiv:2607.27250v1](https://arxiv.org/abs/2607.27250v1), 28 July 2026. 11 pages.

Read on 14 December 2026 from the PDF, fetched by this repository's `fetch-sources` workflow, with its text extracted by `pdftotext`. Section, table and figure numbers below are the paper's.

Source record: [sources/SOURCES.md](../../sources/SOURCES.md), SHA-256 `fcf153db…`.

## 2. Question

Does the way repository context is delivered to a coding agent (none, always in the prompt, or retrieved on demand) change task correctness or efficiency, on two agents from different providers (§1, §3.1).

## 3. Result

**Pass rate by strategy (Table 1).** Counts are passed runs over evaluated runs.

| Strategy | Claude Code, 15 tasks | Codex, 17 tasks |
|---|---|---|
| NONE | 53.3% (24/45) | 58.8% (30/51) |
| ALWAYS ON | 55.6% (25/45) | 56.9% (29/51) |
| SELECTIVE | 55.6% (25/45) | 52.9% (27/51) |
| Omnibus permutation p | 1.000 | 0.66 |

- The paper calls the omnibus test low-powered here, because most tasks sit at a pass rate of 0 or 1 under every strategy (§4.1, Figure 2).
- On 4 tasks that were borderline for Codex, NONE scored 58% against 42% for each context strategy (§4.1). The paper does not name the four.
- A task-clustered bootstrap bounds every pairwise difference below 10 points for Claude and below 15 for Codex. The paper calls this descriptive and says it is not a powered equivalence claim (§4.1).

**Efficiency (§4.2).**

- Claude: SELECTIVE used fewer cache-creation tokens than NONE on 11 of 11 tasks (p = 0.001, Holm-corrected 0.012). No significant effect on turns or tool calls after correction.
- Codex: flat. Tool calls 32/32/32; output tokens and duration within ±3.8%.
- Claude on opshin, the one repository whose file warns that the full test suite is slow: full-suite test runs per cell fell from 3.67 (NONE) to 2.44 (ALWAYS ON) to 1.67 (SELECTIVE), and duration from 2689 s to 2066 s to 2032 s (Table 2). The paper labels this exploratory and post hoc; the paired tests give p = 0.25 on runs (n = 4) and p = 0.125 on duration (n = 5).

**Difficulty is agent-specific (§4.3).** Per-task pass rates correlate across the 15 shared tasks (Spearman 0.75, p = 0.001). Six tasks are borderline for exactly one agent.

**Power (§4.5).** With 17 tasks and 3 repeats a true 30-point effect is detected 57% of the time. Detecting 10 points at 80% power needs about 120 to 200 tasks.

**Probe (§5.2, Table 4).** Two near-miss tasks were re-run under all three strategies on both agents (36 runs). Codex failed 18 of 18. Claude failed task 554 nine times of nine and passed task 907 in 2, 1 and 0 of 3 runs under NONE, ALWAYS ON and SELECTIVE.

**The paper's conclusion (§6).** Delivery strategy does not measurably move correctness. Tasks fail on implementation skill, which a context file does not supply.

## 4. Design

- **Repositories.** Three Python repositories chosen from about 40 surveyed: pdm, firebase-admin-python and opshin. Each has one root AGENTS.md rated Good or Excellent on the paper's own rubric (§3.2, §5.2).
- **Tasks.** Merged pull requests that change tests, are non-trivial and need no external services. The PR description is the prompt and the PR's tests are the scorer (§3.2).
- **Screening.** A sweep of 84 candidate tasks on Codex, one repeat per strategy, located borderline tasks; 4 were added. The final set is 17 tasks for Codex and 15 for Claude; two high-effort tasks were dropped from Claude under a budget cap (§3.2).
- **Arms.** NONE: no context. ALWAYS ON: the full AGENTS.md in the system prompt every turn, after a framing sentence; for Codex it is prepended to the user prompt (§3.4). SELECTIVE: wiki files in the workspace and a prompt hint to read them. The workspace AGENTS.md is removed in every arm (§3.3).
- **A stated confound.** The SELECTIVE wiki matches the AGENTS.md for opshin only. For pdm and firebase it is an auto-generated wiki about 10 and 18 times longer (§3.3).
- **Agents.** Claude Code with claude-sonnet-4-6, context appended to the system prompt, capped at $6 per run. Codex CLI with gpt-5.5, context prepended to the user prompt, capped at 120 turns (§3.4).
- **Runs.** Each task under each strategy, 3 repeats, on each agent (§3.1).
- **Scorer.** A run passes when every gold test passes. The agent never sees the tests (§3.2, Appendix A).
- **Environment.** A pod with GitHub DNS blackholed, git remotes and credentials removed, and later commit history pruned (§3.2, Appendix A). §3.2 says all runs execute on the pod; Limitations 8 says Claude's first repeat ran on a local machine. Dropping that repeat leaves Claude's pass rates at 53% to 55% (Limitations 8).
- **Statistics.** The task is the unit of analysis; repeats are averaged per task and strategy. Omnibus permutation test within task; paired Wilcoxon tests with Holm correction over 12 efficiency tests; bootstrap equivalence bounds; Monte Carlo power (§3.6).

## 5. Checklist

| # | Item | Verdict | What the paper gives | Where |
|---|---|---|---|---|
| C1 | Registration | Partly | The probe, the efficiency-metric family and the portable metric are called pre-registered. Where the registration can be read is not stated | §4.2, §4.4, §5.2 |
| C2 | Materials | Reported | A public repository with the harness, task specifications, analysis code, three SQLite databases and a results table. Raw transcripts on request | Appendix C |
| C3 | Objective | Reported | Effect of injection strategy on correctness and efficiency | §3.1 |
| C4 | Design | Reported | Every task meets every strategy, on each agent | §3.1 |
| C5 | Tasks | Partly | Repository and task filters, and the screening sweep. The stated batches (12, then 4 added) do not sum to the final 17 | §3.2 |
| C6 | Arms | Partly | The three strategies and the injection channel per agent. How the wiki was generated is not stated. The study has no placebo arm | §3.3, §3.4 |
| C7 | Outcome | Partly | Binary correctness on gold tests, and efficiency metrics. The metric list differs by section: four in §3.1, five in §3.5, a family of four in §3.6 that is never named, and a test on turns in §4.2 after §3.5 excludes turns | §3.1, §3.5, §3.6 |
| C8 | Harms | Partly | Per-strategy values for Codex tool calls and for Claude's duration on one repository. Other metrics appear as percentages or p-values. Cost in money per strategy is not stated | §4.2, Table 2 |
| C9 | Sample size | Reported | Three repositories for budget; a power analysis gives the detectable effect at this size | §3.2, §4.5 |
| C10 | Repeats | Partly | 3 repeats per cell. Seeds and sampling settings are not stated | §3.1 |
| C11 | Blinding | Not stated | The scorer is a test suite; whether it receives the strategy is not stated | §3.2 |
| C12 | Statistics | Reported | Unit of analysis, four named methods, Holm correction over a stated family of 12 | §3.6 |
| C13 | Analysis population | Partly | 3 Claude runs are excluded from correctness. The Claude efficiency tests report 11 tasks of 15, and the opshin tests 5 and 4 tasks, without a reason | §3.1, §4.2 |
| C14 | Missing data | Partly | Crashed and timed-out runs are excluded from correctness and their count is given. Every cell still has 3 evaluated runs, so the 3 were replaced; the paper does not say so, or in which cells | §3.1, Table 1 |
| C15 | Fidelity | Partly | The cache-creation difference shows the strategies changed what Claude processed. The paper asserts that SELECTIVE reads a few files on demand and gives no read counts | §4.2 |
| C16 | Results | Partly | Pass counts per agent and strategy, p-values and equivalence bounds. The intervals behind the bounds and the equivalence margin are not printed | Table 1, §4.1 |
| C17 | Post hoc | Partly | The opshin analysis is labelled exploratory and kept out of the corrected family. The borderline subset, the pod-only re-analysis and the tasks added after screening carry no label | §4.1, §4.2 |
| C18 | Limitations | Reported | Eight, including sample size, channel asymmetry, the SELECTIVE corpus and mixed provenance | Limitations |

Eight details in the paper that a reader should know. Where a line rests on our arithmetic, it says so.

- **Three runs were replaced without a note.** §3.1 gives 291 completed runs, 3 Claude runs excluded, 288 evaluated. The design is 15 × 9 + 17 × 9 = 288, and Table 1 shows 45 evaluated runs per Claude strategy. So 3 extra runs filled the gaps. The paper does not say which cells, or that it happened. The arithmetic is ours.
- **Task counts.** §3.2 describes 12 initial tasks at 4 per repository, then 4 borderline tasks added, and a final 17. Figure 2 lists 4 pdm, 6 firebase and 7 opshin tasks for Codex.
- **The borderline subset is chosen on the outcome.** The 4 tasks are defined by a baseline pass rate of 17% to 67%, and the arms are then compared on them (§4.1). 17% cannot come from 3 runs, and the paper does not define that baseline. The arithmetic is ours.
- **The triage tasks are outside the main set.** The four near-miss tasks in §5.1 (510, 907, 554, 593) do not appear among the tasks of Figure 2.
- **How the paper describes the ETH study.** It calls Gloaguen et al. a Claude-family study (§1, §2, §4.3). That study ran Claude Code, Codex with two models, and Qwen Code (see the Design section of [R002](../R002-agents-md/CASE.md)). The paper's explanation of the earlier contradiction rests on the two studies using different agent families.
- **Exploratory results stated more firmly later.** §5.4 says SELECTIVE measurably reduces full-suite test runs; the test behind it gives p = 0.25 on 4 tasks (§4.2). §6 says the agent-specific finding explains prior contradictions; §4.3 calls it a hypothesis the paper cannot test.
- **Repeats.** §4.5 says adding repeats barely helps, and gives power rising from 13% to 58% when repeats go from 3 to 10 at a 15-point effect.
- **Small inconsistencies.** The opshin AGENTS.md is 248 words in §3.2 and 256 in §3.3. Appendix B cites §4.1 for the full-suite counts, which are in §4.2. §5.1 cites itself for the triage. The per-task means in Appendix B (2.50, 1.20, 0.75) do not fit 3 runs per cell, by our arithmetic.

## 6. What this project takes, and what it leaves open

This section is our reading.

**Takes**

1. **The task as the unit of analysis.** Repeats are averaged within a task and arms are compared across tasks (§3.6). This is the rule our README states as "hold whole sources out".
2. **A power statement before the conclusion.** The paper says what effect it could have detected (§4.5). Every placebo report should carry the same line.
3. **An equivalence bound for a null.** "No difference found" becomes "any difference is below X" (§4.1).
4. **Per-agent screening for borderline tasks.** Tasks at 0 or 1 under every arm carry no information, and which tasks are borderline depends on the agent (§4.3). The paper recommends this and screened on Codex only.
5. **A manipulation probe.** A separate small run asks whether the intervention can change anything at all (§5.2).
6. **Released data.** The paper says the run-level database is public (Appendix C). We have not yet opened it.

**Leaves open**

1. **No placebo.** No arm adds text of the same length without the content.
2. **Screening on one agent, with the strategies in the screen.** Borderline tasks were chosen from a Codex sweep that ran all three strategies (§3.2). Choosing tasks on outcomes that include the treatment can bias the comparison on those tasks.
3. **Replaced runs.** Three failed runs leave the correctness analysis and three others take their place, unreported (C13, C14). Our rule counts every run.
4. **Unblinded judgment.** The quality rating of the context files and the failure triage are the paper's own assessment (§5.1, §5.2).
6. **No natural arm.** AGENTS.md is removed from the workspace in every arm, so the ordinary case of a file sitting in the repository is untested (Limitations 4).
5. **Small n.** 15 and 17 tasks from three repositories; the paper says a 10-point effect is undetectable (Limitations 1).

## 7. Verification

An independent agent that did not write this case checked it and `rows.csv` on 14 December 2026 against the PDF. It read the whole paper and read Figure 2 from a rendered page.

- **Result:** of about 170 factual statements it confirmed about 160. All 18 rows of `rows.csv` match Tables 1 and 4. It found one error of substance and ten of wording or verdict. All are applied.
- **The error of substance.** The draft said the run counts do not reconcile. They do: 291 − 3 = 288. The checker summed the Figure 2 markers to confirm that every cell has 3 evaluated runs. The real gap is that the replacement of 3 runs is unreported. C14 and section 6 were corrected with it.
- **Verdicts lowered to "partly":** C7 (the metric list differs by section) and C17 (several analyses carry no planned or post hoc label).
- **Reworded:** C8, C15 and C16 to what the paper prints; the environment line (GitHub DNS blackholed; a contradiction on where runs executed); the ALWAYS ON channel for Codex; the rubric's authorship.
- **Added on the checker's finding:** the outcome-selected borderline subset, the firmer restatement of exploratory results, the Appendix B means, the pod-only re-analysis and the missing natural arm.
- **Limits.** Version 1 only. Figure 2 was read by eye. The paper's code repository and its pre-registration were not inspected. Reconstructions marked "our arithmetic" come from rounded figures.
