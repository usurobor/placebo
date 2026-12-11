# R001: SkillCenter, downstream evaluation

## 1. Source

Sha, Zhao, Sun and Dong, "SkillCenter: A Large-Scale Source-Grounded Skill Library for Autonomous AI Agents", [arXiv:2607.07676v1](https://arxiv.org/abs/2607.07676), 8 July 2026. This case covers Section 4, "When Do Skills Help?", with the limits stated in §7 and the appendices.

Read on 11 December 2026 through a web fetch tool that returns extracted answers from a stored copy of the PDF (retrieved 16 October 2026). Section and table numbers below are the paper's.

## 2. Question

When do skills help, as distinct from whether they help. The study separates the value of a skill's content from the effect of adding context, and asks whether retrieval covers what a task needs (§4 opening).

## 3. Result

**General task pool (Table 16).** Injecting the top three retrieved skills did not beat baseline for any solver, and the placebo moved with it.

| Solver (the paper's tier) | Baseline | +Keyword (net Δ, p) | +Placebo (net Δ) | n |
|---|---|---|---|---|
| gemini-3.5-flash (weak) | 96% | 96% (+1, p = 1.0) | 96% (+1) | 454 |
| claude-haiku-4.5 (mid) | 87% | 83% (−77, p < .001) | 84% (−57) | 1,979 |
| gpt-5-mini (mid) | 93% | 91% (−9, p = .08) | 91% (−7) | 499 |
| claude-sonnet-4.6 (strong) | 93% | 92% (−4, p = .39) | 93% (+0) | 500 |

Net Δ is arm wins minus baseline wins among tasks where the two disagree (§4.1).

**Agent-gap probe (§4.3, Table 16).** On tasks governed by a convention stated only in a skill, the baseline, placebo and keyword arms all scored 0% (§4.3). The oracle skill scored 98%, 72%, 100% and 99% in the solver order above, with p of 5×10⁻¹³, 4×10⁻³¹, 1×10⁻⁶³ and 1×10⁻⁶² (Table 16). The keyword arm scores 0% here because the synthetic conventions are absent from the library (§4.3), so this probe tests content and cannot test retrieval.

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
- **Analysis population.** For each solver the general analysis keeps the domains that solver can attempt, meaning a nonzero baseline pass rate, so that the comparison has headroom (§4.1). That leaves 454, 499 and 500 of 503 tasks, and 1,979 of 2,028.
- **Probes.** 260 small deterministic tasks whose governing convention appears only in an accompanying skill (§4.3). 18 tasks built from 18 research skills chosen because they document specific, study-particular parameters (§4.4).
- **Solvers.** gemini-3.5-flash, claude-haiku-4.5, gpt-5-mini and claude-sonnet-4.6 (§4.1), run single-shot without a tool-using harness (§4.5, §7).
- **Arms on the general pool.** Baseline with no skills. +Keyword: the top three skills by keyword search over skill titles. +Placebo: three fixed, deliberately irrelevant skills, length-matched to hold token count constant (§4.1, §4.4).
- **Arms on the probes.** The same three, plus +Oracle: the single skill the task needs, which the paper evaluates on the probes only (§4.1, §4.3, §4.4). On the real-corpus probe the keyword arm searches all installed bundles (§4.4).
- **Scorer.** An offline verify script returns exact pass or fail against the hidden reference (§4.1). The real-corpus probe scores exact value recall with numeric formatting normalised (§4.4). Reference and grader files are withheld from the solver during solving (§4.1).
- **Statistics.** The exact paired McNemar test on discordant outcomes, with the task instance as the unit, paired within each solver. Pass rates are not compared across solvers (§4.1).

## 5. Checklist

| # | Item | Verdict | What the paper gives | Where |
|---|---|---|---|---|
| C1 | Registration | Not stated | | |
| C2 | Materials | Partly | Probe generator and McNemar script released with the framework. Release of the general task pool, evaluation prompts and run logs is not stated. Appendix B covers the corpus pipeline | §4.4 |
| C3 | Objective | Partly | The question and the content-against-context separation. Harms are not named as an objective | §4 opening |
| C4 | Design | Reported | Paired arms on the same task instance | §4.1 |
| C5 | Tasks | Partly | Pool size and domains; the criterion for the 18 skills. How the 503-task subsample was drawn and how the 18 were picked from candidates are not stated | §4.1, §4.4 |
| C6 | Arms | Partly | The four arms; the placebo is matched on token count. Which three placebo skills, how they were chosen, the matching tolerance, and where injected skills sit in the prompt are not stated | §4.1, §4.4 |
| C7 | Outcome | Partly | Pass or fail by script; exact value recall. Fixing in advance is not stated | §4.1, §4.4 |
| C8 | Harms | Partly | Net-negative results are reported. Cost, tokens and latency per arm are not stated | Table 16, §4.2 |
| C9 | Sample size | Not stated | | |
| C10 | Repeats | Not stated | | |
| C11 | Blinding | Not stated | The scorer is a script; whether it receives the arm is not stated | §4.1 |
| C12 | Statistics | Partly | Test and unit of analysis. Correction for multiple comparisons is not stated. The pooled test spans four solvers on the same 18 tasks and their dependence is not addressed | §4.1, Table 17 |
| C13 | Analysis population | Partly | The restriction to domains with a nonzero baseline pass rate, per solver, with its reason (headroom) and the resulting n. The number of domains excluded is not stated | §4.1, Table 16 |
| C14 | Missing data | Not stated | | |
| C15 | Fidelity | Partly | The oracle skill is injected as it ships, and the paper reports what keyword retrieval returned. A check that solvers used an injected skill is not stated | §4.4 |
| C16 | Results | Partly | Pass rates, net Δ and p for keyword against baseline and, on the real-corpus probe, oracle against baseline. The agent-gap probe gives oracle pass rate and p without net Δ. Placebo against baseline has net Δ only. Keyword against placebo has no test. Confidence intervals are not reported | Tables 16, 17, §4.2 |
| C17 | Post hoc | Not stated | | |
| C18 | Limitations | Reported | Single-shot solvers; behaviour in a multi-turn setting not yet measured; synthetic conventions; narrow recall tasks; a pool where strong models are near ceiling | §4.5, §7 |

Three details in the paper that a reader should know:

- **A claim without its test.** §4.2 says the keyword arm cannot be told apart statistically from the placebo and attributes the small effect to the extra context tokens. No test of keyword against placebo is reported (C16).
- **Probe sizes.** The caption of Table 16 gives probe sizes of 43, 142, 210 and 210 for the four solvers, against 260 probe tasks in §4.3. The paper does not reconcile the two.
- **"Never."** §4.2 says keyword retrieval "never produces a real gain over baseline". The Gemini row shows +1 with p = 1.0.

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
6. **Unequal sample sizes.** The one significant harm appears for the one solver run on about 2,000 tasks; the other three ran about 500. The paper does not say why. Sample size may explain where significance appears as much as model tier does (C9).
7. **Agents.** The solvers are single-shot, so the result may differ for an agent that chooses when to read a skill (C18).

## 7. Verification

**Checked on 11 December 2026 by an independent agent** that did not write this case. It read the paper itself through the same fetch tool, with its own questions, and compared every factual line.

- **Result:** of about 66 factual statements in the first draft of this case, every number in the result tables and text matched the paper. It found 9 discrepancies: one substantive, one wrong reference, one misplaced reference, and six statements that were incomplete or overstated.
- **Corrections applied in this version:**
  1. C13 said the reason for the analysis restriction was not stated. The paper gives it (§4.1). Corrected, and the restriction moved into Design.
  2. C2 cited Appendix B, which covers the corpus pipeline. The release statement is in §4.4 only.
  3. The single-shot statement cited §4.1. It is in §4.5 and §7.
  4. The agent-gap probe result omitted that placebo and keyword also scored 0%, and the oracle p-values. Added.
  5. C6 said length matching was not described. The paper matches on token count (§4.4).
  6. C5 said the selection of the 18 skills was not stated. The criterion is given; the procedure is not.
  7. C16 overstated what the agent-gap probe reports for the oracle arm.
  8. Section 6 said every task meets every arm. The oracle arm runs on the probes only.
  9. Probe sizes are in the caption of Table 16.
- **Added on the checker's advice:** the per-solver real-corpus table, the difference in keyword retrieval between the pool and the probe, the paper's tier labels, the claim in §4.2 that lacks a test, C15 raised from "not stated" to "partly", and the multi-turn limit.
- **Limits of both readings.** The writer and the checker each read the paper through a tool that returns extracted answers from a stored copy. Neither saw the PDF itself. Table cells were transcribed by that tool, and every "not stated" is an absence the tool reported. A reading from the PDF would upgrade this case.
