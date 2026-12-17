# Writing a case

<!-- Generated from case-writing.json by ops/render_skills.py. Edit the JSON. -->

A case reports what a published study did and found, so that a reader can check each line against the source in under a minute.

### 1. Every claim about something outside this text carries a locator a reader can follow in under a minute

Shared property: [located-claim](properties/located-claim.json).

**Why.** A claim with a locator costs a minute to check. A claim without one costs a search, so nobody checks it, and an unchecked claim is an opinion.

**Verify.**

- By script: Each claim is an instance of an evidence type in properties/library.cue, and properties/verify.py resolves it: code by repository, commit, file and lines; a PDF by file hash, page and quote; our own run by commit and path.
- By reader: For each resolved instance, read the text the script printed and judge whether it supports the claim.

- ❌ Each task ran 3 repeats per strategy.
- ✅ Each task ran 3 repeats per strategy (§3.1).

### 2. What the paper leaves out is recorded as "not stated"

**Why.** An absent seed, exclusion rule or sample-size reason is a finding about the study. A case that stays silent reads as if the item were covered.

**Verify.**

- By script: All 18 checklist rows are present with a verdict.
- By reader: For each "not stated", search the source text for the item's usual words and find nothing.

- ❌ C10 Repeats: 3 repeats per cell.
- ✅ C10 Repeats: 3 repeats per cell. Seeds and sampling settings are not stated.

### 3. Every number we derive is recomputed before it is written

**Why.** A wrong derived number damages every line near it. The first draft of the two-agent ablation case said the run counts did not reconcile. They did.

**Verify.**

- By script: Where counts exist, rates in rows.csv recompute to the printed percentages.
- By reader: Redo each line marked "our arithmetic".

- ❌ The run counts do not reconcile.
- ✅ 291 − 3 = 288 = 15 × 9 + 17 × 9, so three runs were replaced.

### 4. A number the paper does not print is labelled as ours

**Why.** A reader who checks against the paper looks for the number there. Unlabelled, a derived number reads as a quotation.

**Verify.**

- By reader: Every figure in sections 1 to 5 that the paper does not print carries the words "our arithmetic".

- ❌ Three excluded runs would leave 132 for Claude.
- ✅ 291 − 3 = 288 = 15 × 9 + 17 × 9, so three runs were replaced. The arithmetic is ours.

### 5. A claim is reported at the strength its evidence has

**Why.** Summaries drift stronger than their tables. A reader who trusts the summary inherits the drift.

**Verify.**

- By reader: Each sentence in section 3 maps to a number in a named table, and words such as "never", "all" and "significant" match that table.

- ❌ Keyword injection did not beat baseline for any solver.
- ✅ Keyword injection produced no significant gain over baseline for any solver; one row shows +1 with p = 1.0 (Table 16).

### 6. Reading and judgment sit in different sections

**Why.** Sections 1 to 5 are checked against the paper. Section 6 is our opinion and is checked against nothing. Mixing them lets an opinion pass as a finding.

**Verify.**

- By script: Sections 1 to 5 contain none of: should have, ought to, biases the, biased the, would have been better, we recommend, we suggest, we take (ops/check.py).
- By reader: Read sections 1 to 5 for the judgment the phrases miss: no sentence says what the study should have done or what a result means for this project.

- ❌ Design: tasks were screened on Codex, which biases the comparison.
- ✅ Design: tasks were screened on Codex (§3.2). Section 6: choosing tasks on outcomes that include the treatment can bias the comparison.
