# Writing a case

A case reports what a published study did and found, so that a reader can check each line against the source in under a minute.

Each property below states what a finished case has, why, how to verify it, and one real miss with its fix. The examples come from this casebook's own drafts.

### 1. Every fact carries its location

**Why.** A fact with a section or table number costs a minute to check. A fact without one costs a search of the whole paper, so nobody checks it.

**Verify.** Script: every bullet and table row in sections 3 and 4 contains a reference such as `(§4.1)`, `(Table 5)` or `(Appendix A)`.

- ❌ Each task ran 3 repeats per strategy.
- ✅ Each task ran 3 repeats per strategy (§3.1).

### 2. What the paper leaves out is recorded as "not stated"

**Why.** An absent seed, exclusion rule or sample-size reason is a finding about the study. A case that stays silent reads as if the item were covered.

**Verify.** Script: all 18 checklist rows are present with a verdict. Reader: for each "not stated", search the source text for the item's usual words and find nothing.

- ❌ C10 Repeats: 3 repeats per cell.
- ✅ C10 Repeats: 3 repeats per cell. Seeds and sampling settings are not stated.

### 3. Our arithmetic is recomputed and labelled as ours

**Why.** A number the paper does not print is our claim, and a wrong one damages every line near it. The first draft of the two-agent ablation case said the run counts did not reconcile. They did.

**Verify.** Script where counts exist: rates in `rows.csv` recompute to the printed percentages. Reader: redo each line marked "our arithmetic".

- ❌ Three excluded runs would leave 132 for Claude.
- ✅ 291 − 3 = 288 = 15 × 9 + 17 × 9, so three runs were replaced. The arithmetic is ours.

### 4. A claim is reported at the strength its evidence has

**Why.** Summaries drift stronger than their tables. A reader who trusts the summary inherits the drift.

**Verify.** Reader: each sentence in section 3 maps to a number in a named table, and words such as "never", "all" and "significant" match that table.

- ❌ Keyword injection did not beat baseline for any solver.
- ✅ Keyword injection produced no significant gain over baseline for any solver; one row shows +1 with p = 1.0 (Table 16).

### 5. Reading and judgment sit in different sections

**Why.** Sections 1 to 5 are checked against the paper. Section 6 is our opinion and is checked against nothing. Mixing them lets an opinion pass as a finding.

**Verify.** Reader: no sentence in sections 1 to 5 says what the study should have done or what a result means for this project.

- ❌ Design: tasks were screened on Codex, which biases the comparison.
- ✅ Design: tasks were screened on Codex (§3.2). Section 6: choosing tasks on outcomes that include the treatment can bias the comparison.
