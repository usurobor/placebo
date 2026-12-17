# R006: Profession-specific system prompts for scientific questions, against a bare prompt and three controls

## 1. Source

Kassis (K-Dense), "Scientific Agents: Evaluating Profession-Specific System Prompts on Scientific Tasks", [arXiv:2610.00084v1](https://arxiv.org/abs/2610.00084v1), dated 7 September 2026 on its first page. 46 pages: the study runs to page 11, the references to page 13, and Appendices A to H fill pages 14 to 46. One author, who is affiliated with K-Dense, the organization that wrote the profiles under test (§5).

Read on 16 December 2026 from the PDF, fetched by this repository's `fetch-sources` workflow, with its text extracted by `pdftotext`. Section, table and figure numbers below are the paper's; "App." means appendix.

Source record: [sources/SOURCES.md](../../sources/SOURCES.md), SHA-256 `e48e7fba…`.

## 2. Question

Scientific Agents is a public corpus of 503 AGENTS.md profiles, one per scientific or engineering profession, median length 2,549 words (§2). The paper asks whether loading the profile that matches a question's field into the system prompt adds anything beyond a one-sentence role, a generic scientific-rigor guide, or a profile from an unrelated field (§1). It also reports tokens, cost and delivery reliability beside accuracy (§1.1).

## 3. Result

The paper's names are kept. **Baseline** is the system prompt "You are a helpful assistant." **Persona** is the first sentence of the matched profile. **Generic** is a 17,968-byte scientific-rigor guide with no field named. **Mismatch** is a full profile from another domain, chosen for its length. **Profile** is the verbatim matched profile (§3, Table 4).

**Nine text benchmarks, 4,488 complete items, one response per item and arm (Table 19).** Accuracy in percent; the last column is profile minus baseline in points with an unadjusted 95% bootstrap interval.

| Task | n | Baseline | Persona | Generic | Mismatch | Profile | Profile − baseline |
|---|---|---|---|---|---|---|---|
| SuperGPQA | 1,193 | 71.4 | 71.7 | 72.7 | 72.2 | 72.2 | +0.8 [−0.6, +2.1] |
| HLE-MC | 385 | 42.1 | 43.9 | 44.2 | 42.9 | 41.3 | −0.8 [−3.1, +1.7] |
| MedXpertQA | 400 | 66.8 | 65.2 | 67.5 | 65.8 | 64.5 | −2.2 [−4.5, −0.3] |
| ChemBench | 485 | 93.0 | 92.8 | 92.0 | 93.6 | 92.2 | −0.8 [−2.2, +0.5] |
| SciKnowEval | 588 | 86.1 | 85.0 | 84.7 | 85.0 | 85.4 | −0.7 [−2.1, +1.0] |
| ClimaQA | 448 | 82.4 | 81.2 | 81.2 | 82.6 | 83.3 | +0.9 [−0.9, +2.7] |
| BioProBench PQA | 296 | 76.0 | 74.0 | 75.7 | 74.0 | 74.7 | −1.4 [−3.7, +1.0] |
| BioProBench ERR | 399 | 70.2 | 72.4 | 70.9 | 69.7 | 68.9 | −1.3 [−4.8, +2.3] |
| BioProBench ORD | 294 | 66.3 | 66.7 | 67.7 | 65.6 | 66.0 | −0.3 [−4.1, +3.4] |

- The unweighted mean of the nine differences is −0.6 points, interval −1.5 to +0.2, resampling items within each fixed task (§4.1, Table 27). The point estimate favors the profile on 2 of 9 tasks (SuperGPQA, ClimaQA), and no positive interval excludes zero (§4.1).
- Against the other controls the mean differences are −0.5 (persona), −0.9 (generic) and −0.3 (mismatch) (§4.1, Figure 10).
- MedXpertQA's interval excludes zero only when whole body systems are resampled; resampling items within fixed groups gives −5.0 to +0.5, and resampling items across the benchmark gives −5.2 to +0.8 (§4.1, Table 26).
- Of 36 contrasts (profile against each other arm, on nine tasks), 4 unadjusted intervals exclude zero. After Holm correction of the McNemar tests within each benchmark none is significant, and the smallest adjusted p is 0.090 (App. F).
- Intervals in the first five rows resample clusters and those in the last four resample items (Figure 1 caption, Table 26).
- Two sensitivity rows sit at the edge of zero. Resampling the nine task-level estimates (nine units) gives −0.6 [−1.2, −0.0] (Table 27). Bounds for the residual missing scores on the macro-average are −0.6 [−1.1, −0.1]; these are deterministic bounds, not an interval (Table 28).
- The paper makes no claim of statistical equivalence (§3, App. G item 5).

**Cost and tokens (§4.4, Figure 3, App. E).** Against baseline, the profile added 4,281 to 5,573 input tokens per call, produced 1.5 to 2.3 times the output tokens including reasoning, and raised list-price cost per successful query 2.2 to 4.5 times. Generic and mismatch raised cost by similar amounts; persona stayed near baseline. Example: on ClimaQA the mean cost per item was 0.13 cents at baseline and 0.60 with the profile (App. E). Cost covers successful calls only. Retries, latency and container time are excluded, and spot checks on nine calls found the provider charging roughly twice list price (§4.4).

**Tool-using bioinformatics: BioMysteryBench, 60 problems (§4.2, Tables 15, 19, 21, 22).** Baseline and profile ran three times each; generic ran once.

| Arm | Solved, run 1 | Run 2 | Run 3 | Three-run mean |
|---|---|---|---|---|
| Baseline | 36 of 60 (60.0%) | 36 (60.0%) | 30 (50.0%) | 56.7% |
| Generic | 33 (55.0%) | not run | not run | not given |
| Profile | 29 (48.3%) | 25 (41.7%) | 30 (50.0%) | 46.7% |

- The paired three-run difference is −10.0 points, interval −16.7 to −3.3. The three runs differ by −11.7, −18.3 and 0.0 (§4.2). Run 1 alone is −11.7 [−23.3, 0.0], Holm p = 0.277 (Table 14, App. E). Runs 2 and 3 only give −9.2 [−16.7, −2.5], and scoring all 19 relaunched jobs as zero gives −10.0 [−16.7, −3.9] (Table 16). The paper says these solve rates are not comparable to published benchmark scores (§3).
- A sign-flip test across problems favors the baseline on 16 problems and the profile on 5, p = 0.007 (App. F).
- A run that reached a limit, 600,000 cumulative tokens or 35 minutes, was stopped and scored zero (§3). Baseline stopped in 61 of 180 runs (44 token, 17 time); the profile in 88 of 180 (63 token, 25 time) (Table 21). In run 1, among runs that finished inside the limits, 36 of 41 baseline, 33 of 38 generic and 29 of 33 profile runs were solved: 87.8%, 86.8%, 87.9% (§4.2, Table 20). The paper says this filtered comparison does not show the reasoning quality was equal.

**Delivery on SuperGPQA, first pass without retries (§4.4, Table 23).** The scheduled set is 1,200 items.

| Arm | Calls that failed | Correct answers delivered | Delivered success |
|---|---|---|---|
| Baseline | 335 | 648 | 54.0% |
| Persona | 172 | 764 | 63.7% |
| Generic | 14 | 866 | 72.2% |
| Mismatch | 8 | 863 | 71.9% |
| Profile | 14 | 859 | 71.6% |

- The failures are provider API errors (§4.4). The paper says the mechanism is unclear and that generic and mismatch matching the profile rules out expertise as the cause (§4.4).
- Three measures are kept apart: first-pass delivery, accuracy on completed items, and end-to-end success with failures scored wrong. The last gives a mean profile − baseline difference of −0.1 (§4.4, Table 28).

**Repeats (§4.3, App. F, Table 22).** On a 300-item SuperGPQA subset (280 complete in all cells), the profile − baseline difference over three runs was +1.8, 0.0 and +0.4 points, standard deviation 0.94. An item's verdict flipped at least once for 11.1% of baseline items and 10.7% of profile items (App. F).

## 4. Design

- **Task source.** Text: 4,531 questions sampled with seed 20260904 from seven benchmark families in nine tasks, each with a rule-checkable answer (§3, Table 1). The sampling rules are in App. C, for example 30 hard items in each of 40 SuperGPQA subfields and 150 SciKnowEval items per domain. Tools: 60 BioMysteryBench problems chosen for archives under 500 MiB and rule-gradeable answers, preferring the 49 marked human-solvable. Three further problems were excluded because their answers are large tables (§3, App. D). Table 13 gives an inventory of 87 problems.
- **What was added.** A system prompt. The user message is identical across arms and carries the answer-format instruction (§1, App. B). The profile is injected as text; the repository's plugin packaging and tool discovery are not used (§2).
- **Matching.** Each benchmark's topic metadata was mapped to a profession and the mapping was fixed before the runs. A match is "specialist" when an exact profile exists and "general" when a broader one was used. BioProBench uses keyword rules on the protocol text, and 242 of 296, 260 of 399 and 137 of 294 of its items in the three subtasks go to a fallback profile (§3, App. C, Table 5). The analysis uses 100 distinct profiles, and BioMysteryBench uses the bioinformatician profile (§3).
- **Mismatch rule.** The profile from another domain whose byte length is closest to the matched one; the median length difference is 0.05% and the maximum 10.2% (§3). The paper notes that an unrelated field can share concepts with the task; hematology was paired with a regenerative-medicine profile (App. C).
- **Generic arm.** Written by the author with Claude assistance before the main runs. It uses the profile template's ten section headings and names no field, tool, database or standard (§3, App. B).
- **Model and harness.** google/gemini-3.8-flash through OpenRouter at the harness's low thinking level, in the Pi agent harness 0.85.0, one fresh process per query in a Modal container. Text runs disable tools, file access, memory and skills (§3). Temperature, top-p and seed were left at provider defaults and not retained (§3, App. H).
- **Scorer.** Rules: letter match, true or false, normalized string, step order, or a number within 1% (§3). Unparsable answers count as wrong. For BioMysteryBench, author-written rules from each problem's reference rubric; no model judge (App. D). A run flagged for looking up the original dataset scores zero (§3).
- **Corrections after the plan.** A ClimaQA trailing-comma rule added credit to 32 responses across 7 items (App. E, Table 17), and two BioMysteryBench key and parser fixes moved the three-run difference from −9.4 to −10.0 (App. D, Table 14). The corrected versions are primary and the frozen scores are printed (§3).
- **Statistics.** The difference is paired by item. Intervals are 10,000-resample percentile bootstraps. Where a benchmark has eight or more subcategories the resampling unit is the subcategory; otherwise it is the item (§3, Table 26). McNemar tests with Holm correction within each benchmark; a sign-flip test on BioMysteryBench (§3). The summary is the unweighted mean over nine tasks (§3).
- **Exclusions.** An item is dropped from every arm if any arm lacks a valid response after retries: 43 of 4,531 (Table 18). Format failures stay in and score zero. A wrong answer was never rerun (§3).
- **Registration.** A local analysis plan froze the samples, mappings and planned comparisons. Its file timestamp is 4 September 2026, 14:20 PDT, about 35 minutes before the first main run. It was first committed to version control the next morning. The paper calls it "a prospective analysis plan, not an external registration" (§3, App. G).
- **Data.** The profile corpus is public (commit 48dedd2). The evaluation harness, grading and analysis scripts, item samples, raw outputs and transcripts are not released (App. H).

## 5. Checklist

| # | Item | Verdict | What the paper gives | Where |
|---|---|---|---|---|
| C1 | Registration | Partly | A local plan fixed samples, mappings and comparisons about 35 minutes before the first main run; the timing rests on a file timestamp and a run log, and the first commit came the next morning. Seven principal deviations are listed. The paper does not say the plan is public | §3, App. G |
| C2 | Materials | Partly | The profiles, the user templates and the generic control's text are public or printed. The harness, scoring and analysis code, item samples, raw outputs and transcripts are not released. Dataset revisions were not pinned | App. B, App. H |
| C3 | Objective | Reported | Whether a matched profile adds anything beyond a role sentence, a generic guide or an unrelated profile, with token use, cost and delivery named as outcomes beside accuracy | §1, §1.1 |
| C4 | Design | Reported | Every text question runs under all five prompts. BioMysteryBench runs baseline and profile three times and generic once | §3 |
| C5 | Tasks | Reported | Seven benchmark families, the sampling rules, the seed, and the selection of 60 problems with the reasons for the three excluded. An exact-duplicate audit of rendered prompts was run after the plan; it is not a check of shared sources | §3, App. C, Table 6, App. D |
| C6 | Arms | Reported | The baseline sentence, the persona rule, the full generic text, the mismatch rule with its length match, and the profile's source commit. No arm is called a placebo; mismatch and generic serve that purpose | §3, App. B, Table 4 |
| C7 | Outcome | Reported | Rule-based scoring with no judge. Two rules were corrected after the plan and both versions are printed | §3, App. D, App. E |
| C8 | Harms | Reported | Output tokens and list-price cost per arm and task, stop reasons, first-pass failures and format failures. Cost excludes retries, latency and container time | §4.4, §4.2, App. E |
| C9 | Sample size | Partly | The rules that set each count are given; no reason for the totals and no power calculation | App. C |
| C10 | Repeats | Partly | One response per item and arm for text. Three runs on a 300-item SuperGPQA subset and three on BioMysteryBench for baseline and profile. Temperature, top-p and seed were not set or retained | §3, §4.3, App. H |
| C11 | Blinding | Reported | All scoring is by rules written in advance; no human or model judged outputs | §3, App. D |
| C12 | Statistics | Reported | Paired item bootstrap and cluster bootstrap, McNemar with Holm within each benchmark, a sign-flip test, an unweighted mean over nine tasks. The paper states it makes no equivalence claim | §3, App. F |
| C13 | Analysis population | Reported | 4,488 of 4,531 text items; 60 problems; the per-benchmark flow is tabulated | Table 18 |
| C14 | Missing data | Reported | Retries for provider errors, complete-case exclusion, residual-missingness bounds and failures-as-zero. Agent runs that hit a limit score zero. Raw results of the interrupted attempts of 19 relaunched agent jobs were not kept | §3, App. D, Table 28 |
| C15 | Fidelity | Partly | The prompt is injected as text and the token counts show it arrived. Whether the model applied the advice is not measured | §2, §4.4, §5 |
| C16 | Results | Reported | Per-arm scores, differences with intervals, win and loss counts for every contrast, and stop and failure counts | App. E, Tables 19 to 24 |
| C17 | Post hoc | Reported | Seven principal deviations are listed (§3 says App. G lists every deviation; App. G calls the seven "the principal deviations"); post-plan analyses are labelled as such in tables and text | App. G |
| C18 | Limitations | Reported | One model, one harness, one response per item, no open-ended tasks, container reuse, the author's tie to the corpus, no released logs | §5 |

Details a reader should know. Where a line rests on our arithmetic, it says so.

- **Match quality differs by task.** SuperGPQA and ClimaQA items all have specialist profiles. The three BioProBench tasks use keyword rules, and 242 of 296, 260 of 399 and 137 of 294 of their items fall to a fallback profile (Table 5). The specialist and general strata of Figure 9 are confounded with topic, and the paper says so.
- **Three tasks have a cluster interval that excludes zero and an item interval that does not.** MedXpertQA (12 groups) is −4.5 to −0.3 by cluster and −5.0 to +0.5 by item. ClimaQA (2 groups) is +0.3 to +1.9 by cluster; BioProBench PQA (3 groups) is −2.0 to −1.0. The paper uses the item interval for tasks with fewer than eight groups, so MedXpertQA's is the only primary interval of the three that excludes zero (§3, Table 26).
- **Table 18 counts 43 excluded items, Table 28 counts 42 missing.** Table 28's column is baseline and profile. HLE-MC is 5 in Table 18 and 4 in Table 28. The paper does not explain the one-item difference (our arithmetic).
- **The arm means.** From Table 19's rounded cells, the unweighted nine-task mean is 72.7% for baseline, 72.5 persona, 73.0 generic, 72.4 mismatch and 72.1 profile; the differences from baseline are −0.2, +0.3, −0.3 and −0.6 (our arithmetic).
- **The counts reconcile.** The nine analyzed counts sum to 4,488 and the exclusions to 43 (Table 18). BioMysteryBench's three baseline runs solve 36 + 36 + 30 = 102 of 180 and the profile 29 + 25 + 30 = 84 of 180, matching Table 21 (our arithmetic).
- **A check that retries did not produce the null.** On the 820 items that succeeded in all five arms on the first pass, baseline answered 621 correctly and the profile 623, a difference of +0.24 points (App. E).
- **The no-lookup rule is a heuristic.** It scans the first 4,000 characters of each tool call's arguments for accession numbers and search sites; outbound internet access was not restricted (App. D).
- **The reasoning-setting comparison is not a no-reasoning arm.** The provider rejected a high setting, and under the requested minimal setting it still returned reasoning tokens in 536 of 586 SuperGPQA queries (App. F text). Table 29 gives n = 286 per arm and 86.7% and 96.2% of calls with reasoning tokens under minimal, which does not reproduce the 536 of 586; the paper does not reconcile the two.
- **The per-benchmark tables carry no heading.** Scores, tokens, cost, wins and losses and Holm p for each task sit on pages 41 to 44, after Appendix F, under one introductory sentence. §4.1 calls them Appendix E, and this case does too.
- **The text and Table 22 differ by 0.1 on one repeat.** §4.3 gives +1.8 for run 1; Table 22's scores, 72.1 and 70.4, give +1.7 (our arithmetic). The case follows the text.
- **One duplicate prompt.** The rendered-prompt audit finds 399 distinct prompts among 400 BioProBench ERR rows and none elsewhere (Table 6).
- **The generic control was written with a model's help.** The paper says no model judges outputs (App. B).

## 6. What this project takes, and what it leaves open

This section is our reading. For this casebook the arm without added text is the baseline and the arm with it is the profile.

**Takes**

1. **A control that matches length and drops meaning.** The mismatch arm is a real profile from another field, chosen to match the matched one in byte length, median difference 0.05% (§3). The generic guide is a second long control with no field in it. R005's placebo is generic best-practice text matched in length. Here the long controls differ from the profile in content, and the three long arms land within 1 point of each other on the nine-task mean (our arithmetic from Table 19: 73.0, 72.4 and 72.1).
2. **Cost, tokens and failures reported for every arm.** The paper prints output tokens and cost per task and arm, and the stop reasons for agent runs (App. E, Tables 20, 21). A harm to the added text can be read from the tables without asking the author.
3. **A finding that the arm without text can be the one that fails.** First-pass delivery was 54.0% for baseline and 71.6% for the profile (Table 23). The paper reports it as a separate measure and keeps accuracy on completed items apart (§4.4). Our reading: an arm comparison should say which of these is being compared.
4. **A rule for missing results with bounds.** The analysis keeps only items valid in every arm, then prints the worst and best cases for the missing ones (Table 28).
5. **A cap that charges added text on every turn.** In agent runs the profile is resent each turn, so it reached the token limit sooner (§4.2). Reading the solve rate of finished runs beside the raw rate shows how much of the gap is the cap (Table 20).
6. **Work outside code and exact-answer tasks, still with a mechanical scorer.** Science questions in chemistry, medicine, climate and biology, scored by rules (Table 1).

**Leaves open**

1. **Nothing can be recomputed.** Per-item results, code and transcripts are not released (App. H). The per-arm numbers above are the paper's, and only the counts in `rows.csv` are printed as counts.
2. **The registration is a local file.** Its timing rests on a file timestamp and the author's run log (§3, App. G).
3. **The author is tied to the corpus** and says independent replication is needed (§5).
4. **One model, one harness, one response per item.** Sampling settings were not retained, and the repeats cover a 300-item subset (§5, App. H).
5. **The agent result cannot be read as a statement about content.** Caps, container reuse with no container IDs, and 19 relaunched jobs with lost attempts all bear on it, and the paper says the lower solve rate cannot be attributed to prompt content alone (§5, App. D). The mismatch and persona arms were not run in the agent task.
6. **Accuracy is near a ceiling on some tasks.** ChemBench scores above 90% in every arm (§4.1).
7. **No claim of no difference.** The paper makes none (App. G). The interval for the mean, −1.5 to +0.2, bounds the unweighted nine-task mean with tasks fixed; it is not a bound on any one task: the nine text tasks have intervals up to about 7.5 points wide, and BioMysteryBench's run 1 is 23.3 points wide (Table 19).
8. **Tasks with one checkable answer.** The paper says its scores say nothing about study design, a methods review or the clarity of an explanation, and says it does not measure open-ended scientific work such as study design or literature synthesis (§1, §5). The casebook still has no case of a judge scoring review or analysis with a placebo arm that has this kind of text.
9. **The profiles are 2,500-word manuals; the paper says a focused skill is a different object** (§1). What a retrieved section would do is untested (§5, §6).

## 7. Verification

An independent agent that did not write this case checked it on 16 December 2026 against the PDF. It made its own text extraction, read the whole paper including the appendices, and rendered page 36 to confirm Tables 26 and 27. It was given only the case file, rows.csv, the checklist and the PDF.

- **Result:** every cell of the section 3 tables matches the paper, and so do all ten rows of rows.csv and every line marked as our arithmetic. No checklist verdict was wrong; the checker found each "not stated" and "not released" survives a search of the paper. It reported seven discrepancies and several omissions. Each was rechecked against the PDF before it was applied.
- **Corrected:**
  - The 536 of 586 SuperGPQA reasoning-token count is in the text of Appendix F and is not reproduced by Table 29, whose rows give 286 items per arm. The case now cites the text and says the two disagree.
  - MedXpertQA's "−5.0 to +0.5" is the stratified item bootstrap; the plain item bootstrap is −5.2 to +0.8. Both are given.
  - "Up to about 7.5 points wide" held for the nine text tasks only; BioMysteryBench's run 1 interval is 23.3 wide. The line now says so.
  - A sentence in section 6 said the profiles are written for open-ended work and cited §5. §5 does not say that, and the claim is removed.
  - "Seven deviations" is now "seven principal deviations", since Appendix G uses that word and §3 says it lists every one.
  - Added a locator note for the per-benchmark tables, which sit after Appendix F without a heading, and the 0.1 gap between §4.3 and Table 22 on one repeat.
- **Added from omissions:** the two sensitivity rows at the edge of zero (Table 27 and Table 28), the unit of resampling for each row, the BioMysteryBench run 1 interval and Holm p, the runs 2 and 3 and relaunched-job checks, the paper's remark that its solve rates are not comparable to published scores, and the one duplicate prompt in Table 6.
- **Limits.** Version 1 only. The checker read the text extraction and rendered one page. It could not check the SHA-256 in section 1 or the cross-references to R005 in section 6, and did not check that the profile corpus exists online. The claims about R005 in section 6 are our reading and were not part of the check. The paper's arXiv number suggests October 2026 and its first page says 7 September 2026; both are as printed.
