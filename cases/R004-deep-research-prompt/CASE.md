# R004: Rewritten prompts for a research agent, scored by a judge

## 1. Source

Lumer, Sen, Subbiah and Paul, "Reflective Prompt Optimization of a Deep-Research Agent: A Topic-Disjoint, Multi-Seed Protocol for Measuring Transferable Gains and Prompt-Level Overfitting", [arXiv:2610.12601v1](https://arxiv.org/abs/2610.12601v1), 8 October 2026. 27 pages. The paper states no affiliations.

Read on 14 December 2026 from the PDF, fetched by this repository's `fetch-sources` workflow, with its text extracted by `pdftotext`. Tables 1 to 12 were confirmed against rendered pages, Tables 3 to 11 by the writer and all twelve by the checker. Section, table and figure numbers below are the paper's.

Source record: [sources/SOURCES.md](../../sources/SOURCES.md), SHA-256 `6071ac07…`.

## 2. Question

Does an automatic rewrite of a research agent's two system prompts improve the quality of its citations on topics the rewrite never saw, and how much of the gain measured during the rewrite survives there (§1, §3.4).

## 3. Result

Every number is the paper's reward: a score from 0 to 1 per task, built from a correctness check and four citation checks (see Design). The paper's names are kept: the **seed** prompts are the two prompts before the rewrite, and the **best** prompts are the pair the rewrite selected.

**Held-out test: 500 tasks on 254 topics, none seen by the rewrite (Table 4).**

| | Seed prompts | Best prompts |
|---|---|---|
| Mean reward ± sd | 0.702 ± 0.292 | 0.781 ± 0.282 |

- The mean paired difference is +0.079, with a bootstrap 95% interval of +0.051 to +0.107. Wilcoxon signed-rank p = 6.3 × 10⁻¹¹; paired t p = 5.1 × 10⁻⁸; Cohen's dz = 0.247 (Table 4).
- 287 tasks improved, 66 stayed equal and 147 regressed. 166 topics improved and 80 regressed (Table 4).
- Tasks scoring 0.8 or more rose from 275 to 357 of 500, and tasks scoring below 0.2 fell from 55 to 43 (Figure 3, counts printed on the bars).
- On the 24 validation tasks used to select the best prompts, the same change measured +0.202, from 0.672 to 0.874 (Table 3). The paper puts the overstatement at about 2.6 times (§5.1).

**The rewrite repeated three times (Table 6).** The paper calls the three repeats seeds 0, 1 and 2. Row 0 repeats the figures of Table 4.

| Repeat | Gain on validation | Gain on held-out test | 95% interval | Win / tie / loss |
|---|---|---|---|---|
| 0 | +0.202 | +0.079 | +0.051 to +0.107 | 287 / 66 / 147 |
| 1 | +0.290 | +0.130 | +0.104 to +0.156 | 348 / 39 / 113 |
| 2 | +0.147 | +0.112 | +0.086 to +0.140 | 309 / 46 / 145 |

- The mean held-out gain is +0.107 (Table 6).
- The gap between validation gain and held-out gain runs from 0.034 to 0.160 (Table 6).

**The reward by part, on 200 held-out tasks (Table 5).**

| Part | Seed | Best | Change |
|---|---|---|---|
| Answer is correct ("answer gate") | 0.895 | 0.925 | +0.030 |
| Cited URL is in the corpus ("link works") | 0.827 | 0.913 | +0.086 |
| Cited page is about the claim ("relevant content") | 0.804 | 0.898 | +0.094 |
| Cited page supports the claim ("fact check") | 0.527 | 0.622 | +0.095 |
| Citations are numbered ("citation numbering") | 1.000 | 0.998 | −0.002 |

- On the 24 validation tasks the answer gate rose from 0.875 to 1.000 (Table 5).
- After the rewrite, 59 of 200 tasks still score below 0.5 on fact check (§5.2).
- On these 200 tasks the answer gate turned from fail to pass on 12 tasks and from pass to fail on 6. The paper says most regressions are such flips, and that one can take a task from near 0.9 to 0 (§5.2).

**Memorized answers in the best prompts (§4.4, §5, Tables 7 and 11).**

- The rewrite added blocks that pair training questions with their answers and source URLs. They take 52% of the best orchestrator prompt and 39% of the best researcher prompt by word count (§5, Table 11).
- Answers appear verbatim in the best prompts for 6 of the 12 training topics (§3.5). The paper says several memorized entries do not match the gold answers (§4.4).
- Seed and best were scored on the training questions and on new questions about the training topics (Table 7):

| Questions | n | Seed | Best | Change | Win / tie / loss |
|---|---|---|---|---|---|
| The 24 training questions | 24 | 0.695 | 0.784 | +0.090 | 12 / 6 / 6 |
| – topics with answers in the prompt | 12 | 0.606 | 0.695 | +0.089 | 6 / 2 / 4 |
| – other training topics | 12 | 0.783 | 0.874 | +0.090 | 6 / 4 / 2 |
| 96 new questions on the training topics | 96 | 0.593 | 0.705 | +0.112 | 53 / 15 / 28 |
| – topics with answers in the prompt | 48 | 0.559 | 0.630 | +0.071 | 25 / 10 / 13 |
| – other training topics | 48 | 0.627 | 0.781 | +0.154 | 28 / 5 / 15 |

- On the 24 training questions the answer gate is 0.92 under both prompts (§4.4).
- Table 7 compares seed with best. Each task was run once, and the table prints no intervals (Table 7).
- Across the 7 candidates, the memorized share and the validation reward correlate at r = 0.83. The paper says both rose along one line of accepted edits and reads no cause into it (§5.1).

**The best prompts with the memorized content deleted, on 100 held-out tasks (§4.6, Table 9).** The paper calls this prompt the "recipe". Mean reward is 0.684 for seed, 0.731 for the recipe and 0.767 for best.

| Contrast | Change | 95% interval | Win / tie / loss |
|---|---|---|---|
| Recipe − seed | +0.047 | −0.011 to +0.106 | 51 / 14 / 35 |
| Best − recipe | +0.036 | −0.021 to +0.096 | 43 / 18 / 39 |
| Best − seed | +0.083 | +0.019 to +0.148 | 56 / 12 / 32 |

- The paper says the recipe recovers about 57% of the gain and that the remaining +0.036 is not individually significant at 100 tasks (§4.6).

**What the rewrite was scored against (§4.5, Table 8).** Four versions of the scorer guided the rewrite, 2 repeats each. Every resulting prompt was then scored by one fixed scorer on 120 held-out tasks, where the paper gives a baseline of 0.682. The validation gain in each row is measured by that row's own scorer (§3.5).

| Scorer used during the rewrite | Gain on validation, own scorer | Gain on held-out, fixed scorer | Spread between the 2 repeats |
|---|---|---|---|
| Fine score, scored once, feedback per part (the reference) | +0.118 | +0.075 | 0.037 |
| Coarse 3-level score | +0.150 | +0.079 | 0.079 |
| Scored 3 times and averaged | +0.109 | +0.059 | 0.018 |
| Feedback collapsed to one number | +0.040 | −0.021 | 0.030 |

- With feedback collapsed to one number, a repeat either found no accepted improvement or raised validation and regressed on held-out (§4.5).
- The paper reads these cell means as directional, because each rests on 2 repeats, and does not lean on the order of the first three rows (§4.5, §6).

**A check on the judges (§4.8, Table 10).** One author labelled held-out citation pairs without seeing the judge's decision.

| Judge | Part | n | Agreement with the human | Cohen's κ |
|---|---|---|---|---|
| Same provider as the agent | relevant content | 45 | 77.8% | 0.23 |
| Same provider as the agent | fact check | 45 | 80.0% | 0.60 |
| Another provider (Claude Opus 4.8) | relevant content | 45 | 91.1% | 0.46 |
| Another provider (Claude Opus 4.8) | fact check | 45 | 80.0% | 0.61 |

- All 10 disagreements of the same-provider relevance judge withhold credit the human gave. Of the 9 disagreements of the same-provider fact-check judge, 7 accept a source that is only close in topic (§4.8).
- With the other provider's judge on 12 held-out tasks, the gain from seed to best is +0.129, against +0.069 from the usual judges on the same tasks (§4.8).

**Cost (§4.7).** On 6 held-out queries per prompt, the best prompts averaged 138.8 seconds per query against 159.9 for seed. Total tokens per query rose from 146.0k to 193.1k, about 32%, almost all of it input. Output stayed at about 3,200 tokens. The rewrite itself took 240 agent runs, on the order of 40 million tokens. The paper calls these point estimates for scale.

**The paper's conclusion (§7).** The rewrite gave a significant gain that holds on unseen topics. The memorized answers earn no reward, so the gap between validation and held-out comes from selecting on a small set under a noisy judge. Feedback per part is what makes the gain transfer.

## 4. Design

- **Agent.** An orchestrator plans and delegates to a research sub-agent, which searches a frozen corpus with a search tool, consolidates citations and writes a cited report (§3.1). The agent model is GPT-5.4 (Table 2).
- **What was added.** New text in the two system prompts. The seed prompts have 679 and 390 words (orchestrator, researcher); the best prompts have 2,536 and 1,075 (Table 3). The paper describes the added rules as answer first, one claim per citation, check that the cited page supports the claim, and cite corpus URLs only (§5). The prompt texts are not printed; the paper says they are released (Appendix B).
- **How the text was produced.** By GEPA, an open-source prompt optimizer: a second model, the "reflector", reads the agent's traces and the scorer's written feedback and proposes a rewrite (§1, §3.3). Each candidate changes one of the two prompts (Table 3). The reflector is GPT-5.5 at high reasoning effort (Table 2). The budget was 240 metric calls, with 24 training tasks and 24 validation tasks (§3.3, §3.4). Table 3 lists 7 candidates, numbered 0 to 6 with the seed as candidate 0. The run kept candidate 4, the highest on validation (Table 3, §4.2).
- **Tasks.** Questions with a gold answer, from a single news corpus (§6, Appendix C). Each task identifier encodes its source article; the paper groups tasks by article and assigns whole groups to one split, test first (§3.4). Test has 500 tasks on 254 topics; validation and train have 24 tasks on 12 topics each; no topic is shared (Table 1). Who wrote the questions and gold answers is not stated.
- **Arms.** Seed prompts and best prompts on the same 500 test tasks (§4.1). The recipe prompt joins them on 100 held-out tasks (§4.6). For the memorization test, seed and best are scored on the 24 training questions and on 96 new questions about the 12 training topics, 8 per topic (§3.5).
- **Scorer.** Reward = answer gate × (0.25 × link works + 0.30 × relevant content + 0.30 × fact check + 0.15 × citation numbering) (Equation 1, Appendix C). Link works, relevant content and fact check are means over every citation in the report (Appendix C).
  - The answer gate is 0 or 1. It tries an exact substring match with the gold answer, then token coverage, and calls a GPT-5-mini judge only for near misses. That judge reads the first 6,000 characters of the report (Appendix C).
  - Link works and citation numbering are computed without a model (Appendix C).
  - Relevant content is a yes-or-no judgment by GPT-5-mini; fact check is a yes-or-no judgment by GPT-5.4-mini. Each sees the cited claim, the URL and the first 5,000 characters of the page. The judge prompts are printed (Appendix C). The choice of judge models follows a benchmark by Leung et al. (§3.6).
  - The same scorer guided the rewrite and scored the test (§4.1).
- **Runs.** Three rewrites in Table 6, the first of them the main result, and 8 for the scorer comparison (§3.5, §4.3). Table 7 states one agent run per task. For the other tables the number of runs per task is not stated.
- **Statistics.** Paired by task: mean difference with a bootstrap 95% interval over tasks, Wilcoxon signed-rank test, paired t-test, dz, and counts of wins, ties and losses (§4.1).

The case has no `rows.csv`: the outcome is a score from 0 to 1, and the paper prints no pass counts per arm. Figure 3 prints counts of tasks per score band; Result quotes them.

## 5. Checklist

| # | Item | Verdict | What the paper gives | Where |
|---|---|---|---|---|
| C1 | Registration | Not stated | No registration or analysis plan fixed in advance is mentioned | |
| C2 | Materials | Partly | The paper says it releases the seed and candidate prompts, their diffs, per-part analysis data, figures and tables, and prints the weights and judge prompts. It gives no URL for the release. Whether the questions, the corpus, the code and the per-task outputs are released is not stated | Abstract, Appendices A to C |
| C3 | Objective | Reported | Whether the gain holds on unseen topics, and whether the gap to validation is memorization. Memorized answers and prompt growth are named as risks | §1 |
| C4 | Design | Reported | Every test task is scored under both prompts and compared as a pair | §4.1, Table 4 |
| C5 | Tasks | Partly | The split rule and the counts per split. Who wrote the questions and gold answers, the size of the pool, and how the subsets of 200, 120, 100 and 12 tasks and the 6 cost queries were drawn are not stated | §3.4, Table 1 |
| C6 | Arms | Partly | Seed and best by word count and by a summary of the added rules; the recipe by what was deleted. The texts are outside the paper. The study has no arm that matches the length of the best prompts with neutral text | Table 3, §4.6, §5 |
| C7 | Outcome | Reported | The reward formula, weights, gate tiers, judge models and judge prompts. The paper says the reward was not changed by the study | §3.2, Appendix C |
| C8 | Harms | Partly | Regressed tasks are counted, and answer-gate flips are counted on 200 tasks (12 gained, 6 lost). Time and tokens per prompt come from 6 queries each. Cost in money is not stated | Table 4, §4.7, §5.2 |
| C9 | Sample size | Partly | The test set is called large enough for tight intervals, and the 24 training and 24 validation tasks sit in a range of 20 to 100 that others reported for the optimizer. No calculation of detectable effect | §1, §3.4 |
| C10 | Repeats | Partly | 3 repeats of the rewrite, 2 per scorer version, and one agent run per task in Table 7. Runs per task on the 500-task test and sampling settings are not stated | §3.5, §4.3, Table 7 |
| C11 | Blinding | Partly | The human labeller did not see the judge's decision. Whether the labeller knew which prompt produced a pair is not stated. The citation judges receive the claim, URL and page; the gate judge receives the report | §4.8, Appendix C |
| C12 | Statistics | Partly | Named paired tests with the task as unit. The 500 tasks share 254 topics and the interval is taken over tasks. No correction for multiple comparisons is stated | §4.1, Table 4 |
| C13 | Analysis population | Partly | All 500 test tasks enter the main comparison. Later analyses use subsets with no stated selection rule. The judge check labels 48 pairs and reports 45 | §4.1, §4.8, Table 10 |
| C14 | Missing data | Partly | A report with no parseable citation scores 0 on three parts. The runner is checkpointed and resumable. How failed or timed-out runs are handled is not stated | §4.1, Appendix C |
| C15 | Fidelity | Partly | The best prompts were read and their content measured. Behaviour changed with them: three of the four citation checks rose, and input tokens rose by 47k per query on 6 queries. The paper measures no adherence to single rules | Tables 5, 11, §4.7 |
| C16 | Results | Reported | Means and sd per arm, the paired difference with an interval, an effect size, and win, tie and loss counts. Tables 5, 7 and 8 print no intervals | Tables 4 to 9 |
| C17 | Post hoc | Partly | One re-evaluation is labelled post hoc, in a caption. No other analysis is labelled planned or added later | Figure 2 |
| C18 | Limitations | Reported | Ten headed paragraphs of limits and future work, among them: judges validated at small scale, one provider family, selection on 24 tasks, three repeats, one agent and one corpus | §6 |

Fourteen details in the paper that a reader should know. Where a line rests on our arithmetic, it says so.

- **The "hand-written" prompt was made by deletion.** The abstract and the heading of §4.6 call the recipe hand-written. §4.6 and Table 9 define it as the best prompts with the memorized blocks and two answer-bearing examples removed.
- **The recipe's own gain has an interval that includes zero.** Recipe − seed is +0.047, with an interval of −0.011 to +0.106 (Table 9). §4.6 notes the lack of significance for best − recipe, and says a practitioner who writes down the rules "captures most of the improvement".
- **No prompt without the memorized blocks is scored on the questions they cover.** Table 7 compares seed with best. The recipe, which lacks the blocks, is scored on held-out topics only (§4.6, Table 9). The abstract calls the Table 7 test a controlled ablation.
- **Where the validation gain was measured.** The memorized blocks hold training questions (Table 11). The +0.202 was measured on the validation tasks, which share no topic with training (Table 1).
- **"Statistically indistinguishable" comes without a test.** §4.4 says the +0.090 on 24 training questions is statistically indistinguishable from the +0.079 held-out gain. No interval or test is printed for the +0.090, and each of those tasks ran once (Table 7).
- **48 labelled pairs, 45 reported.** §4.8 says one author labelled 48 pairs; every row of Table 10 has n = 45. The printed percentages fit 45: 35, 36 and 41 of 45 give 77.8%, 80.0% and 91.1%. The paper does not account for the other 3. The arithmetic is ours.
- **κ = 0.23 for the relevance judge.** κ is 0.23 for the judge that scores relevant content, a part with weight 0.30 (Table 10, Appendix C). The paper says all 10 of its disagreements withhold credit (§4.8). §6 and the caption of Table 10 summarise that the judges agree with a human.
- **Table 8's reference runs and the main runs.** The three main runs gained +0.202, +0.290 and +0.147 on validation (Table 6). The reference row of Table 8, which §3.5 calls the canonical scorer, gained +0.118 as a mean of 2 repeats. Any two of the three main runs average at least +0.174, so the two reference repeats cannot both be main runs. The paper does not say how the two sets of runs relate. The arithmetic is ours.
- **"Causal ingredient" rests on 2 repeats.** The abstract and §7 call feedback per part the causal ingredient of transfer. §6 calls the same comparison directional. §4.5 says that with collapsed feedback a repeat either found no accepted improvement or regressed on held-out.
- **"Nearly gone" next to link works at 0.913.** §5.2 says URLs outside the corpus are nearly gone. Its source is Table 12, where 4 of 384 weak fact-check citations carry the reason "URL inaccessible or not in corpus"; 384 is our sum of the table. Table 5 gives link works under the best prompts as 0.913. The count under seed is not printed.
- **A thin margin at selection.** Candidate 4 was kept at 0.874 on the 24 validation tasks; candidate 3 scored 0.867 (Table 3).
- **The judge benchmark shares authors with the paper.** Three of this paper's four authors are among the authors of Leung et al., the benchmark behind the choice of judges (§3.6, reference list).
- **A limitation the paper has already met.** §6 says the reward weights, gate definition and judge prompts "should also be stated in the paper". Appendix C states them, and §3.2 points to it.
- **The spread of the three gains.** Table 6 gives sd 0.021 for +0.079, +0.130 and +0.112. That is the population formula; the sample formula gives 0.026. The arithmetic is ours.

## 6. What this project takes, and what it leaves open

This section is our reading. For this casebook the seed prompts are the arm without the added text and the best prompts are the arm with it.

**Takes**

1. **Whole sources held out.** Tasks are grouped by source article and a whole group goes to one split (§3.4). This is our rule "hold whole sources out", applied to 254 topics.
2. **The gain on the selection set, printed next to the held-out gain.** +0.202 where the text was chosen, +0.079 where it was not (Tables 3 and 4). A report that prints both shows the reader the size of the selection effect.
3. **The whole procedure repeated.** Three repeats of the rewrite give held-out gains from +0.079 to +0.130 (Table 6). One run would have hidden that range.
4. **A deletion arm.** Removing the suspect content and scoring again (Table 9) is the dismantling step our placebo arm performs. Here it puts +0.036 of the +0.083 on the deleted content, about half the words by Table 11, with an interval that includes zero.
5. **An audit of the judge.** A human labels a sample without seeing the judge's decision, and a judge from another provider re-scores it (§4.8). This is the first case in the casebook with a judge, and the audit is the part to copy.
6. **A score reported by part.** The reward splits into five checks, each reported per arm (Table 5). The reader sees that the gain sits in the citation checks and that correctness moved by 0.030.
7. **Reading the text under test.** Counting what the best prompts contain (Table 11) found the memorized blocks. A score alone would not have.

**Leaves open**

1. **No placebo.** The best prompts are 3.4 times as long as the seed prompts (3,611 words against 1,069, our arithmetic from Table 3). No arm adds that length without the rules. The recipe argues against length alone, since it drops about half the words (our estimate from the shares in Table 11) and keeps +0.047 of +0.083, but its interval includes zero.
2. **One scorer for the rewrite and for the test.** The rewrite was guided by the same judges that score the test (§4.1). The gain is a gain in what those judges reward. The check with another provider's judge covers 12 tasks.
3. **Tasks as the unit when topics are the source.** 500 tasks come from 254 topics and the interval treats tasks as independent (§4.1). Our rule compares arms across sources. The paper prints per-topic counts (166 improved, 80 regressed) and no per-topic interval.
4. **The memorization claim has no direct test.** No prompt without the memorized blocks is scored on the questions the blocks cover. Table 7 shows the whole gain on those questions: +0.089 on the 12 whose topics have answers in the prompt and +0.090 on the other 12, each run once. Best − recipe is measured on held-out topics, where a lookup cannot help, so its +0.036 speaks to length and leftover content and says nothing about lookup. Scoring the recipe on the 24 training questions would be the direct test.
5. **Rules that came from the search are called writable by hand.** Nobody wrote the rules without the search. The recipe is the search's output with one kind of content deleted.
6. **One run per task.** Where the paper states it, each task ran once (Table 7). The paper calls the judge stochastic (§6) and prints no measure of how much one task's score moves between runs.
7. **Answer first, and a judge that reads the start.** The added rules move the answer to the front of the report (§5). The gate's judge reads the first 6,000 characters of a report (Appendix C), and output runs to about 3,200 tokens per query (§4.7). That judge fires only for near misses, and the gate moved by a net 0.030 with 18 of 200 tasks flipping (§5.2). The paper does not examine whether placement alone moves the gate.
8. **One agent, one corpus, one provider.** The paper says so (§6).

## 7. Verification

An independent agent that did not write this case checked it on 14 December 2026 against the PDF. It made its own text extraction, read all 27 pages and confirmed Tables 1 to 12 on rendered page images.

- **Result:** of about 290 factual statements, counting table cells singly, it confirmed about 280. Every number in the Result tables matches the page. It found two errors of substance, both in one checklist row, and about ten of wording or reference. All are applied, each after a recheck against the PDF.
- **The errors of substance.** The draft's C15 said each citation check rose; citation numbering fell from 1.000 to 0.998 (Table 5). It also read the 4 in Table 12 as the number of citations outside the corpus; the 4 counts weak fact-check citations with that reason. The row is corrected and the Table 12 figure moved to the details with its sum.
- **Verdict changed:** C15 from "reported" to "partly". The checker kept the verdict and noted that the evidence of use is at the level of outcomes; the writer lowered it to match the same call in R003.
- **Reworded:** the one-prompt-per-candidate reference (Table 3), the 0.682 baseline, the validation column of Table 8 (each row under its own scorer), the count of candidates, the quoted sentence from §4.6, the κ heading, C5, C8, C16, C17, and the logic of the Table 8 detail.
- **Added on the checker's finding:** that no prompt without the memorized blocks is scored on the questions they cover; the split of the 24 training questions; the wrong entries in the memorized blocks; the lenient direction of the fact-check judge; the per-repeat account of the collapsed-feedback result and the spread column; the gate flips; the score-band counts of Figure 3; the selection margin; the r = 0.83; the shared authors. Point 4 under "Leaves open" was rewritten: the draft called best − recipe the cleaner test of memorization, and that contrast cannot show a lookup benefit.
- **Arithmetic:** the checker redid every line marked as ours (45 pairs, the pair averages, the two sd formulas, the word counts) and all hold.
- **Limits.** Version 1 only. The per-repeat values in Figure 6 and the error bars in Figures 2, 4 and 5 are not printed and were read by eye or left unused. The released prompts and data were not inspected, since the paper gives no URL. The paper does not say that seed 0 in Table 6 is the main run; the case infers it from identical figures.
