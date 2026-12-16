# R005: A Popperian coding skill against a labels-only scaffold and a length-matched placebo

## 1. Source

İşcan (PythaLab, Yıldız Technical University, Istanbul), "Scaffold, Not Vocabulary? A Controlled, Two-Tier, Pre-Registered Study of a Popperian Code-Generation Skill", [arXiv:2606.06454v1](https://arxiv.org/abs/2606.06454v1), 4 June 2026. 34 pages: the study runs to page 24, the references to page 29, and Appendix A prints the skill's entry file. One author.

Read on 15 December 2026 from the PDF, fetched by this repository's `fetch-sources` workflow, with its text extracted by `pdftotext`. The writer confirmed Tables 5 and 6 against rendered pages, and the checker confirmed Tables 1 to 7 and Figure 5. Section, table and figure numbers below are the paper's.

Source record: [sources/SOURCES.md](../../sources/SOURCES.md), SHA-256 `c41707f6…`.

## 2. Question

The skill tells a model to act as a Popperian falsificationist and attack its own code with severe tests. The paper asks whether any gain from it comes from that procedural content or from the structure any scaffold adds (Abstract, §1).

## 3. Result

The paper's names are kept. V is the bare task with no skill. F is the full skill. L is the labels-only control: the skill's section headers with no procedure beneath them. P is the placebo: generic best-practice text, matched to the skill in length (§2.1, Table 1). The score is the share of HumanEval+ problems whose generated function passes the unit tests (§3).

**Strong model: Claude Sonnet 4.6, 163 problems, one greedy sample each (Table 4).**

| | V | F | L | P |
|---|---|---|---|---|
| Problems passed of 163 | 155 | 156 | 156 | 158 |
| Pass rate | 95.1% | 95.7% | 95.7% | 96.9% |

- The four rates sit within 2 points. The preregistered hypothesis that F beats V by 5 points or more is not supported: the paired difference is +0.6, with discordant problems 3 against 2, McNemar p = 1.00, and a paired 95% interval of −1.8 to +3.1 (Table 6, Table 7).
- All six pairwise intervals lie inside ±5 points (§3, Table 6). F − L is 0.0 [−2.5, +2.5]; F − P is −1.2 [−3.7, +1.2] (Table 6).
- The paper calls this a ceiling-limited non-detection: with V at 95.1%, a 5-point gain needs near-perfect output (§3, Table 4 caption).
- An earlier pilot read F above V by 14 points on 7 problems; the paper calls it a small-sample artifact (§3).

**Small model: Qwen2.5-Coder-0.5B, 164 problems, best of 8 samples (Table 5, Table 6).** Eight samples per problem: one greedy and seven at temperature 0.8 (Table 2).

| Arm | Pass rate | 95% interval | Change vs V@8 |
|---|---|---|---|
| V@8, no skill | 0.348 | 0.274 to 0.421 | baseline |
| F@8, full skill | 0.567 | 0.488 to 0.640 | +22.0 |
| L@8, labels only | 0.567 | 0.488 to 0.640 | +22.0 |
| P@8, placebo | 0.543 | 0.463 to 0.622 | +19.5 |

- F@8 and L@8 each pass 93 of 164 problems and disagree on 24 of them (12 each way). F@8 − L@8 is 0.0 with p = 1.00 and an interval of −6.1 to +6.1 (§3, Table 6).
- F@8 − P@8 is +2.4, discordant 18 against 14, p = 0.60, interval −4.3 to +9.2. The interval does not exclude +5 (§3, Table 6).
- F@8 − V@8 is +22.0, discordant 43 against 7, p ≈ 2 × 10⁻⁷, interval +14.0 to +29.9 (§3, Table 6).
- One greedy sample: V@1 is 0.055 and F@1 is 0.372 (Table 5). F@8 − F@1 is +19.5, discordant 32 against 0, interval +13.4 to +26.2 (Table 6).
- The paper reads the gain as carried by scaffold structure, not by Popperian content, "in this setting" (§1, Contribution 4).

**The model judging its own samples (Algorithm 2, §3, Table 5, Figure 5).** The same 0.5B model rated the eight F samples with the Popperian rubric, and its top pick was scored by the tests.

- The pick passes 25.6%. A seeded random draw from the same eight passes 26.8%; the expected rate of a uniform draw is 24.9% (§3).
- The gap to the seeded draw is −1.2 points, discordant 9 against 11, p ≈ 0.82, interval −6.7 to +4.3 (Table 6).
- The judge picked sample index 1 on 99 of 164 problems (60%), index 0 (the greedy sample) on 44 (27%), index 2 on 17 (10%) and indexes 3 to 7 on 4 (Figure 5). Three rating patterns cover 119 of 164 calls (73%) (§3). The eight samples were shown in a fixed order, so the paper calls the 60% "consistent with position bias" and does not claim it identified (§3).

**The rubric stage, judged by a model (Table 3, §3).** A Claude Sonnet 4.6 subagent, blind to the condition (§2.1), scored outputs on a ten-dimension rubric (0 to 20). The paper calls this stage exploratory and builds no correctness claim on it (§3).

| Step on the ladder | Mean score | Change |
|---|---|---|
| V, no skill (n = 18) | 4.62 | |
| L, labels only (n = 28) | 9.11 | +4.49 over V |
| LD, labels plus a numbered procedure (n = 28) | 13.22 | +4.11 over L, p = 0.004 |
| LDS, plus a severity formula (n = 28) | 14.00 | +0.78 over LD, p = 0.137 |
| F, full skill (n = 18) | 14.38 | +0.38 over LDS, descriptive |

- The judge repeats itself: intra-rater ICC = 0.959, interval 0.904 to 0.987 (§3). Agreement across Sonnet, Opus and Haiku judges is Krippendorff α = 0.544, which the paper calls an N = 25 estimate, below the 0.667 the paper cites as a floor for tentative use (§3).
- A sentinel, a synthetic output holding the severity labels and no code or procedure, scored 10 of 20 on the substance dimensions. Against the LDS mean of 14.0 that is a halo ratio of 0.714, above the preregistered threshold of 0.70 (Definition 2, §3).
- Re-judging five cells in isolation gave r = 0.998; an Opus judge on six cells gave r = 0.935 (§3).

**The eight preregistered hypotheses (Table 7).** HA2, HA3, HA4 and HB1 are confirmed. HA1 and HB3 are "not supported", meaning the margin is also excluded by the interval. HB2 and HB4 are "not met", meaning the criterion was missed but the margin is not excluded. HB4 (F@8 − F@1 at least +20) read +19.51, interval including 20.

**Cost.** Total compute is given: the strong model ran through the Claude Code CLI on a subscription, and the small model took about 3.7 hours with a peak of about 1.4 GB of video memory on a 6 GB laptop GPU (Table 2, §3). Cost, time and tokens per arm are not reported. The full skill's prompt is about 4,874 tokens (§3).

## 4. Design

- **Task source.** HumanEval, 164 hand-written Python problems, each with a signature and a docstring, scored with HumanEval+ from EvalPlus, which adds about 764 tests per problem, 80 times the original (§3). The strong-model run uses 163 problems; HumanEval/32 is excluded because its augmented test has an unpacking bug (§3).
- **What was added.** One Markdown skill loaded as the system prompt. Condition F routes to a generation-mode file; the skill's text is in the paper's repository and Appendix A prints its entry file (§3, Appendix A).
- **Arms.** Seven conditions are registered: V, L, LD, LDS, F, P, and ANTI, a verificationist skill that tells the model to seek confirmations (Table 1). Only V, L, F and P went through the test oracle at scale. LD, LDS and ANTI were scored at the rubric stage only (§2.1). The ladder adds one component per rung: labels, then a numbered procedure, then a severity formula, then the full skill (Table 1).
- **Models and harness.** Strong model: Claude Sonnet 4.6, with Haiku 4.5 and Opus 4.7 as auxiliary generators and judges, all through the Claude Code CLI, so V means a bare prompt inside that harness (§3, Table 2). Small model: Qwen2.5-Coder-0.5B-Instruct in fp16 through the Ollama HTTP API with `num_ctx` 8192; the CLI path truncates at 2,048 tokens, which would turn F into V (§3, Table 2).
- **Samples.** Strong model: 1 greedy sample per problem, 652 generations (Table 2). Small model: 8 per problem, 5,248 generations, plus 164 self-judge calls (Table 2).
- **Scorer.** A pytest oracle runs the extracted entry function against the augmented tests under a process timeout. No model judges correctness (§2.2, §3). A preflight step aborts the run unless every canonical solution passes (Algorithm 1).
- **Statistics.** Paired by problem: McNemar's exact test and a paired bootstrap with 10,000 resamples, seed 20260601. No correction for multiple comparisons; the paper says each p-value is per contrast (§3, Table 6). The equivalence margin is δ = 5 points, fixed in advance. The word "equivalent" is used only when a paired interval lies inside ±5 (§2.1, §3).
- **Registration.** The paper says every hypothesis and threshold was committed to the project's git history before the data. Table 2 names commit `cb7bca0` for the strong model and `e013d5b` for the small model, "before any Qwen inference" (§2.1, Table 2).
- **Data.** The repository holds the per-problem pass matrices for both tiers, the prompts for V, L, LD, LDS, F, P and ANTI, the 164 self-judge rating arrays, the oracle and the analysis scripts (Supplementary Materials; repository named under Reproducibility).

## 5. Checklist

| # | Item | Verdict | What the paper gives | Where |
|---|---|---|---|---|
| C1 | Registration | Reported | Hypotheses HA1 to HB4, thresholds and the decision rules were committed before data; commits `cb7bca0` and `e013d5b` are named. The record is the project's own git commit chain, and the paper gives no dates; it recommends an external timestamp for replication | §2.1, §4, Table 2, Table 7 |
| C2 | Materials | Reported | Pass matrices, prompts for all seven conditions, self-judge arrays, oracle and scripts are in a public repository. Whether the inspected release matches the paper was not checked here | Reproducibility, Supplementary Materials |
| C3 | Objective | Partly | Content against structure, with the judge's bias named as a rival explanation and the 5-point gain stated as the hypothesis. The objective names no harm to look for | §1, §2.1 |
| C4 | Design | Reported | Every problem is run under every reported condition, and contrasts are paired. LD, LDS and ANTI were run at the rubric stage only | §2.1, §3, Table 6 |
| C5 | Tasks | Partly | HumanEval and HumanEval+ are named with the source and the number of tests. One problem is excluded from the strong-model set. | §3 |
| C6 | Arms | Partly | L, LD, LDS and F are defined by what they add. P is called length-matched and best-practice in tone, with "comparable length" in Appendix A. The length of P is not printed: a prompt-token table for all conditions is listed as a planned appendix, and only F's size (about 4,874 tokens) is given. The texts are in the repository | §2.1, §3, Table 1, Supplementary Materials, Appendix A |
| C7 | Outcome | Reported | Passing the augmented tests, by a deterministic oracle fixed before the run. The oracle is checked on the canonical solutions | §2.2, Algorithm 1 |
| C8 | Harms | Partly | No harm is defined. Total compute is given (Table 2); cost, latency and tokens per arm are not reported, apart from F's prompt size. A taxonomy of failures is a planned appendix | §3, Table 2, Supplementary Materials |
| C9 | Sample size | Partly | 164 problems is the whole benchmark; 163 is that set less one excluded problem. No power calculation. The paper states that a baseline of 95.1% leaves no room for a 5-point gain | §3 |
| C10 | Repeats | Partly | Strong model: 1 greedy sample per problem. Small model: 8 samples, one greedy and seven at 0.8; Algorithm 1 gives temperature 0 for the first sample and 0.8 for the rest. Seeds for generation are not stated; the only seed given is the bootstrap's. How greedy decoding was set through the CLI is not stated. The pass@1 rates for L and P on the small model were not collected | §3, Table 2, Algorithm 1 |
| C11 | Blinding | Partly | The rubric judge was blind to the condition. The oracle has no judge. The self-judge sees the eight samples in a fixed order | §2.1, §3 |
| C12 | Statistics | Reported | Paired McNemar and paired bootstrap with the problem as the unit; an equivalence margin of 5 points; no multiplicity correction, stated | §2.1, §3, Table 6 |
| C13 | Analysis population | Reported | 163 and 164 problems, one exclusion with its reason. LD, LDS and ANTI are outside the oracle analysis, stated. The rubric stage reuses cells from an earlier tier with aggregate means | §2.1, §3, Table 3 |
| C14 | Missing data | Partly | Algorithm 1 marks a sample whose function cannot be extracted as "non-extract". How such samples enter the pass counts is not stated. Some early per-cell rubric scores were lost; aggregates survive | Algorithm 1, §4 |
| C15 | Fidelity | Partly | Truncation of the long prompt was found and avoided by changing the serving path. Whether the model followed the skill's steps is not measured on the oracle tiers. The skill's reporting tool is not invoked in the oracle harness | §3, Appendix A |
| C16 | Results | Reported | Counts or rates, paired differences, intervals, discordant counts and p-values for every contrast | Tables 4 to 7 |
| C17 | Post hoc | Reported | Eight hypotheses are tabulated with verdicts, including those that failed. The N = 7 pilot is named as an artifact. Two kinds of non-confirmation are defined. The F against L reading is labelled a content-beyond-labels contrast, not a vocabulary one | §3, Table 7, Proposition 1 |
| C18 | Limitations | Reported | A ceiling, one benchmark family, a single 0.5B substrate, a rubric stage of small samples, the harness's hidden scaffolding, the lack of an order-randomised self-judge run, and the missing pass@1 for L and P | §4 |

Details a reader should know. Where a line rests on our arithmetic, it says so.

- **The text calls L = F "HA4", and Table 7 defines HA4 as L − V.** §3 says "labels-only does not separate from the full skill (L = F = 95.7%, HA4)". Table 7 lists HA4 as "L − V ≤ +5 pt (labels ≈ vanilla)", observed +0.6.
- **Three confirmed, or four.** §3 says three hypotheses were confirmed and HA2 confirmed with the sign reversed. Table 7 marks four as confirmed (HA2, HA3, HA4, HB1). The counts agree if HA2 is the fourth.
- **The placebo's length is a claim without a number.** The abstract and Table 1 call P length-matched. The table that would give its length is listed as not yet compiled (Supplementary Materials).
- **The counts reconcile.** F@8 is 93 of 164 and the discordant counts against V@8 are 43 and 7, so V@8 passes 93 − 43 + 7 = 57 problems, 34.8% (our arithmetic). F@8 against P@8 is 18 against 14, which puts P@8 at 89, 54.3% (our arithmetic). Neither count is printed.
- **The overlap of F and L.** With 93 passed each and 12 problems passed by one only, the sets share 81 and their union is 105, Jaccard 0.77, as the paper states (our arithmetic).
- **Table 6 holds 11 contrasts without a correction.** The paper says so and asks that each p be read per contrast (§3).
- **The random baseline is one seeded draw.** Table 5's F_rand is a single seeded draw, 26.8%; §3 also gives the expected rate of a uniform draw, 24.9%, and the Abstract states the baseline as that range.
- **The skill tells the model to call a reporting tool, and the oracle harness does not use it.** The entry file says a text-only response is a parse failure; Appendix A says the tool is not invoked in the HumanEval+ harness, where the tests decide correctness (Appendix A, Listing 1).
- **The skill under test was written by a language model.** The ethics statement says so, and says the design, preregistration and analysis are the author's (Ethics and Generative-AI Use Disclosure).

## 6. What this project takes, and what it leaves open

This section is our reading. For this casebook the arm without added text is V and the arm with it is F.

**Takes**

1. **Two controls that say what the added text is made of.** L keeps the skill's headers and removes the procedure; P matches its length and tone and removes the topic (Table 1). Together they split "any scaffold" from "this content". R001's placebo handles length alone; L handles structure.
2. **A probe for a judge that rewards labels.** The sentinel holds the labels and no work, and the judge gave it 10 of 20 while its repeat reliability was 0.959 (Definition 2, §3). A judge can be consistent and still wrong. This is the second judge audit in the casebook, after the human-labelled sample in R004, and the first that needs no human labels.
3. **Registration with commit names, and a table that shows the misses.** Table 7 lists four confirmed hypotheses and four that were not, each with its verdict; the intervals are in Table 6. R003 says its registration exists without saying where to read it; this paper names the commits (Table 2).
4. **A bound for a null at the ceiling.** The paper does not read "no difference" from a p-value. It states a 5-point margin before the run, reports which intervals fall inside it, and calls the pairs that do not "non-separating" (§2.1, §3).
5. **A sensitivity check for the testbed.** The small model is chosen because it has room: structure lifts it 20 to 22 points, so a null for content there is informative (§1, §4). The strong model is called a ceiling case.
6. **Pass matrices released per problem**, so that Table 6 can be recomputed (§3).

**Leaves open**

1. **The placebo's length is unmeasured in the paper.** The case cannot say how close P is to F. The tokens of F are about 4,874 (§3); P and L are not given.
2. **The key arms are measured in different places.** L and P exist at pass@1 on the strong model and at best-of-8 on the small model only. L@1 and P@1 on the small model were not collected, so the single-sample question a user faces is answered for V and F alone (§3, §4).
3. **At the ceiling nothing can separate.** The strong-model interval for F − V, −1.8 to +3.1, excludes +5, and 95.1% leaves no headroom. A harder benchmark could give a different answer (§3).
4. **F − L is not a vocabulary contrast.** The paper says F differs from L in procedure, length and instruction density as well as wording (Proposition 1). What the case supports is that adding the whole body of procedure to the labels changed nothing measurable here. It does not show that the words are inert.
5. **The small model's F@8 − P@8 interval reaches +9.2.** A benefit of 5 points over the placebo is not ruled out (Table 6).
6. **Code with unit tests only.** The casebook still has no case of judge-scored writing, review or analysis with a placebo. The one judge-scored stage here is exploratory and rests on three hand-written cases (Table 3).
7. **One author, one run of everything.** The preregistration, the skill's execution and the analysis are by one person; the record is the author's own git history, and the paper recommends an outside timestamp (§4).
8. **The strong model ran inside an agent harness whose own scaffolding the author could not see** (§3). The paper argues this would shrink an added skill's benefit (§4).
9. **The tiers differ in many ways.** The paper says not to compare them as a scaling curve (§3).

## 7. Verification

An independent agent that did not write this case checked it on 15 December 2026 against the PDF. It made its own text extraction, read the whole paper including Appendix A, and confirmed the quoted cells of Tables 1 to 7 and the bars of Figure 5 on rendered page images.

- **Result:** every number in the Result tables matches the page. It found 13 discrepancies and no wrong number in sections 3 and 4. Two were of substance, both applied after a recheck against the PDF.
- **The errors of substance.** The draft said no cost is reported. Table 2 gives total compute (a subscription for the strong model, about 3.7 hours and a 1.4 GB peak for the small one); only cost per arm is absent. C8 moves from "not stated" to "partly". The draft also said Table 7 gives an interval for each hypothesis; it prints verdicts and point values, and the intervals are in Table 6.
- **Reworded:** the paper gives commit hashes and no dates (C1, Leaves open 7); the quoted phrase "in this setting" sits in §1; the blinding is stated in §2.1; the α of 0.544 is called an N = 25 estimate, not 25 items; 163 problems is the 164-problem set less one; the seeds for generation are not stated (C10); the scaffolding point is also in §4; C6 gains Appendix A as a locator. Two lines were removed from section 5 because they were judgment: why a coding benchmark was chosen, and the placebo's rank listed as a harm.
- **Verdict changed:** C3 from "reported" to "partly", because the objective names no harm to look for (the checker called the old verdict a little high); C8 as above, on the checker's finding. The checker found the other sixteen verdicts to match the paper and the checklist.
- **rows.csv:** the checker noted that the small-model rows count problems with a pass among 8 samples, not generations. The source column now says so. The counts 155, 156, 156, 158 and 93, 93 match the paper.
- **Arithmetic:** the checker redid every line marked as ours (57 and 89 passes, Jaccard 0.771, the pass counts for F@1 and the self-judge, 652 and 5,248 generations) and all hold.
- **Limits.** Version 1 only. Figures 2 to 4 were not checked on images, Appendix A was read as text, and the repository was not opened, so what it holds rests on the paper's statements. The claims about R001 and R004 in section 6 are our reading and were not part of the check.
