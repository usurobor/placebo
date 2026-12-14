# R001: SkillCenter, downstream evaluation

## 1. Source

Sha, Zhao, Sun and Dong, "SkillCenter: A Large-Scale Source-Grounded Skill Library for Autonomous AI Agents", [arXiv:2607.07676v1](https://arxiv.org/abs/2607.07676), 8 July 2026. This case covers Section 4, "Downstream Evaluation: When Do Skills Help?", with the limits stated in §4.5 and §7.

First read on 11 December 2026 through a web fetch tool that returns extracted answers. Re-read the same day from the PDF (47 pages), with its text extracted by `pdftotext`. Section and table numbers below are the paper's.

Source record: [sources/SOURCES.md](../../sources/SOURCES.md), SHA-256 `aae691d0…`.

## 2. Question

When do skills help, as distinct from whether they help. The study separates the value of a skill's content from the effect of adding context, and the value of the retrieval mechanism from whether the library covers what a task needs (§4 opening).

## 3. Result

**General task pool (Table 16).** Injecting the top three retrieved skills produced no significant gain over baseline for any solver, and the placebo moved with it.

| Solver (the paper's tier) | Baseline | +Keyword (net Δ, p) | +Placebo (net Δ) | n |
|---|---|---|---|---|
| gemini-3.5-flash (weak) | 96% | 96% (+1, p = 1.0) | 96% (+1) | 454 |
| claude-haiku-4.5 (mid) | 87% | 83% (−77, p < .001) | 84% (−57) | 1,979 |
| gpt-5-mini (mid) | 93% | 91% (−9, p = .08) | 91% (−7) | 499 |
| claude-sonnet-4.6 (strong) | 93% | 92% (−4, p = .39) | 93% (+0) | 500 |

Net Δ is arm wins minus baseline wins among tasks where the two disagree (§4.1).

**Agent-gap probe (§4.3, Table 16).** On tasks governed by a convention stated only in a skill, the baseline, placebo and keyword arms all scored 0% (§4.3 text; Table 16 prints baseline and oracle only). The oracle skill scored 98%, 72%, 100% and 99% in the solver order above, with p of 5×10⁻¹³, 4×10⁻³¹, 1×10⁻⁶³ and 1×10⁻⁶² (Table 16). The keyword arm scores 0% here because the synthetic conventions are absent from the library (§4.3), so this probe tests content and cannot test retrieval.

**Real-corpus probe (Table 17).** 18 parameter-recall tasks per solver.

| Solver | Baseline | Placebo | +Keyword | +Oracle | Net Δ, oracle against baseline | p |
|---|---|---|---|---|---|---|
| gemini-3.5-flash | 0% | 0% | 0% | 67% | +12 | 5×10⁻⁴ |
| claude-haiku-4.5 | 0% | 0% | 0% | 72% | +13 | 2×10⁻⁴ |
| gpt-5-mini | 0% | 0% | 0% | 78% | +14 | 1×10⁻⁴ |
| claude-sonnet-4.6 | 0% | 0% | 0% | 61% | +11 | 1×10⁻³ |

Pooled over the four solvers: 69% against 0%, net Δ +50, p ≈ 2×10⁻¹⁵, n = 72 (§4.4). Keyword retrieval returned off-topic skills on this probe although the needed skill was installed (§4.4).

**The paper's conclusion (§4.5).** A skill helps only when the task needs knowledge the solver lacks, the library holds that knowledge, and retrieval surfaces it.

## 4. Design

- **Tasks.** About 2,000 offline, objectively graded tasks across 51 algorithmic and data-processing domains, each with a prompt, a workspace and a hidden reference (§4.1). Three solvers ran a shared 503-task subsample and claude-haiku-4.5 ran the full 2,028-task pool (§4.1).
- **Analysis population.** For each solver the general analysis keeps the domains that solver can attempt, meaning a nonzero baseline pass rate, so that the comparison has headroom (§4.1). That leaves 454, 499 and 500 of 503 tasks, and 1,979 of 2,028, so the rule drops 49, 4, 3 and 49 tasks.
- **Probes.** 260 small deterministic tasks whose governing convention appears only in an accompanying skill (§4.3). 18 tasks built from 18 research skills chosen because they document specific, study-particular parameters (§4.4).
- **Solvers.** gemini-3.5-flash, claude-haiku-4.5, gpt-5-mini and claude-sonnet-4.6 (§4.1), run single-shot without a tool-using harness (§4.5, §7).
- **Arms on the general pool.** Baseline with no skills. +Keyword: the top three skills by keyword search over skill titles. +Placebo: three fixed, length-matched, deliberately irrelevant skills (§4.1). On the real-corpus probe the paper says the match holds token count constant (§4.4).
- **Arms on the probes.** The same three, plus +Oracle: the single skill the task needs, which the paper evaluates on the probes only (§4.1, §4.3, §4.4). On the real-corpus probe the keyword arm searches all installed bundles (§4.4).
- **Retrieval index.** The search index covers each skill's title and domain, and leaves out its body (§2.7).
- **Scorer.** An offline verify script returns exact pass or fail against the hidden reference (§4.1). The real-corpus probe scores exact value recall with numeric formatting normalised (§4.4). Reference and grader files are withheld from the solver during solving (§4.1).
- **Statistics.** The exact paired McNemar test on discordant outcomes, with the task instance as the unit, paired within each solver. Pass rates are not compared across solvers (§4.1).

## 5. Checklist

| # | Item | Verdict | What the paper gives | Where |
|---|---|---|---|---|
| C1 | Registration | Not stated | | |
| C2 | Materials | Partly | Two scripts are named as released: the real-corpus probe generator and the McNemar analysis. Release of the general task pool, the agent-gap probe, evaluation prompts and run logs is not stated. Appendix B covers the corpus pipeline | §4.4 |
| C3 | Objective | Partly | The question and the content-against-context separation. Harms are not named as an objective | §4 opening |
| C4 | Design | Reported | Paired arms on the same task instance | §4.1 |
| C5 | Tasks | Partly | Pool size and domains; the criterion for the 18 skills. Who wrote the pool's tasks and where they come from, how the 503-task subsample was drawn, and how the 18 were picked from candidates are not stated | §4.1, §4.4 |
| C6 | Arms | Partly | The four arms; the placebo is length-matched. Which three placebo skills, how they were chosen, what they are matched to, how the search query is formed from a task, and where injected skills sit in the prompt are not stated | §4.1, §4.4 |
| C7 | Outcome | Partly | Pass or fail by script; exact value recall. Fixing in advance is not stated | §4.1, §4.4 |
| C8 | Harms | Partly | Net-negative results are reported. Cost, tokens and latency per arm are not stated | Table 16, §4.2 |
| C9 | Sample size | Not stated | | |
| C10 | Repeats | Not stated | | |
| C11 | Blinding | Not stated | The scorer is a script; whether it receives the arm is not stated | §4.1 |
| C12 | Statistics | Partly | Test and unit of analysis. Correction for multiple comparisons is not stated. §4.1 says all tests are paired within a solver, yet the pooled test spans four solvers on the same 18 tasks, and their dependence is not addressed | §4.1, Table 17 |
| C13 | Analysis population | Partly | The restriction to domains with a nonzero baseline pass rate, per solver, with its reason (headroom) and the resulting n. The number of domains excluded is not stated. The agent-gap probe has 260 tasks, and the caption gives 43, 142, 210 and 210 analysed, with no reason | §4.1, §4.3, Table 16 |
| C14 | Missing data | Not stated | | |
| C15 | Fidelity | Partly | The oracle skill is injected as it ships, and the paper reports what keyword retrieval returned. The paper infers from the oracle result that the solver reads and applies a skill. A separate check of use is not stated | §4.3, §4.4 |
| C16 | Results | Partly | Pass rates, net Δ and p for keyword against baseline and, on the real-corpus probe, oracle against baseline. The agent-gap probe gives oracle pass rate and p without net Δ. Placebo against baseline has net Δ only. Keyword against placebo has no test. Confidence intervals are not reported | Tables 16, 17, §4.2 |
| C17 | Post hoc | Not stated | | |
| C18 | Limitations | Reported | Single-shot solvers; behaviour in a multi-turn setting not yet measured; synthetic conventions; narrow recall tasks; a pool where strong models are near ceiling | §4.5, §7 |

Five details in the paper that a reader should know:

- **The evaluation is also listed as future work.** §6.5 lists a controlled downstream study among items planned for the next release. The abstract does not mention Section 4, and §4.5 calls it an internal study.
- **A claim without its test.** §4.2 says the keyword arm cannot be told apart statistically from the placebo and attributes the small effect to the extra context tokens. No test of keyword against placebo is reported (C16).
- **Probe sizes.** §4.3 describes 260 probe tasks. The caption of Table 16 gives sizes of 43, 142, 210 and 210. The printed p-values match the caption sizes: with a 0% baseline the exact two-sided test gives p = 2 × 0.5^k for k oracle passes, and 42 of 43, 102 of 142, 210 of 210 and 207 of 210 reproduce the four values. That arithmetic is ours.
- **"Never."** The caption of Table 16 says keyword retrieval never gains over baseline. The Gemini row shows +1 with p = 1.0.
- **An untested cell.** The oracle skill ran on the probes only. No arm gives a relevant, correct skill to tasks the solver can already do.

## 6. What this project takes, and what it leaves open

This section is our reading.

**Takes**

1. **The paired design and test.** Within each pool, arms are compared on the same task instances with an exact McNemar test on the tasks where they disagree (§4.1).
2. **The placebo arm, and evidence that it matters.** For claude-haiku-4.5 the placebo cost 57 net tasks and the retrieved skills cost 77 (Table 16). Most of the damage came with any added text.
3. **A positive control.** The probes are built so that baseline scores 0% and the right skill scores high (§4.3, §4.4). A trial that includes such tasks shows it can detect a skill effect when one exists.
4. **Withholding the reference.** The solver never sees grader files (§4.1).

**Leaves open**

1. **How to build a placebo.** The paper matches on token count and uses irrelevant skills, without saying which or how they were picked (C6).
2. **Repeats.** No runs per task are given, so run-to-run spread is unknown (C10).
3. **The placebo comparison itself.** Placebo against baseline and skill against placebo carry no test and no interval (C16).
4. **Cost.** No arm reports tokens, cost or latency (C8).
5. **Failed runs.** Their handling is not stated (C14).
6. **Unequal sample sizes.** The one significant harm appears for the one solver run on about 2,000 tasks; the other three ran about 500. Its effect is also larger as a rate: −77 of 1,979 is −3.9 points, against −1.8 points for gpt-5-mini (our arithmetic). The paper says the counts differ by design and that this affects power (§4.1), without saying why one solver got the full pool. Sample size may explain where significance appears as much as model tier does (C9).
7. **Selection on the baseline.** The analysis keeps, per solver, the domains where baseline is above 0% (C13). With baselines of 87% to 96% the general pool can mostly show harm.
8. **Agents.** The solvers are single-shot, so the result may differ for an agent that chooses when to read a skill (C18).

## 7. Verification

Two independent agents checked this case on 11 December 2026. Neither wrote it.

**First check, through a web fetch tool.** The checker and the writer both read extracted answers from a stored copy. Every number in the result tables matched. It found 9 discrepancies in the first draft: one substantive (C13 said the reason for the analysis restriction was not stated; §4.1 gives it), two wrong references, and six incomplete or overstated lines. All were corrected.

**Second check, from the PDF.** The checker read Sections 2.7, 4, 6.5, 7 and 8 in full and compared Tables 16 and 17 cell by cell on the page. Of about 118 factual statements it confirmed 108 and found no wrong number and no wrong verdict. Its 10 findings were wording and precision, all applied:

1. The section title and the location of the limits (§4.5, §7) in Source.
2. The Question merged two things the paper separates.
3. "Did not beat baseline" became "no significant gain", since one row shows +1.
4. The "never" detail now cites the caption of Table 16.
5. The 0% for placebo and keyword on the agent-gap probe is in §4.3 text only.
6. C2 names which generator is released.
7. C5 adds that the origin of the pool's tasks is not stated.
8. C13 adds the unexplained drop from 260 probe tasks to the caption sizes.
9. C6 says the placebo's matching target is not stated.
10. An earlier note here said keyword retrieval differed between pool and probe. The paper states no difference.

It also supplied the detail that §6.5 lists this evaluation as future work, the p-value arithmetic that settles the probe sizes, the counts dropped by the analysis rule, the untested cell, and the index coverage from §2.7.

**Limits.** The appendices were searched by keyword and skimmed. The paper's code repository was not inspected. A "not stated" could miss something phrased unusually or shown only in a figure.
