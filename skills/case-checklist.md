# Reading a study against the checklist

<!-- Generated from case-checklist.json by ops/render_skills.py. Edit the JSON. -->

The checklist section of a case records, for each of the 18 items in cases/CHECKLIST.md, how much of the item the paper meets, so a reader sees at once what the study leaves unreported.

### 1. Each item's verdict matches how much of the item the paper meets

**Why.** A verdict one step too high hides a gap. A verdict one step too low sends the reader to look for something the paper prints. In four of the six cases (R002 to R005) the independent check lowered a verdict.

**Verify.**

- By script: Each of the 18 rows of every case carries one of Reported, Partly or Not stated (ops/check.py).
- By reader: For each Reported, find every part of the item's "What to look for" in the row. For each Not stated, search the paper for the item's usual words and find none.

- ❌ C8 Harms: Not stated. No cost is reported.
- ✅ C8 Harms: Partly. Total compute is given (Table 2); cost, latency and tokens per arm are not reported (§3, Table 2).

### 2. A Partly verdict names the part that is missing

**Why.** A Partly with no named gap cannot be checked, and the next reader cannot tell what was looked for and not found.

**Verify.**

- By reader: For each Partly, name the part of the item's "What to look for" that the row says is absent.

- ❌ C2 Materials: All prompts are printed.
- ✅ C2 Materials: Partly. The prompts used to build CtxBench and to label traces are printed. The prompts that generate the context files, the task prompt given to agents, and the judge prompts are not printed.

### 3. Every claim about something outside this text carries a locator a reader can follow in under a minute

Shared property: [located-claim](properties/located-claim.json).

**Why.** A claim with a locator costs a minute to check. A claim without one costs a search, so nobody checks it, and an unchecked claim is an opinion.

**Verify.**

- By script: Each claim is an instance of an evidence type in properties/library.cue, and properties/verify.py resolves it: code by repository, commit, file and lines; a PDF by file hash, page and quote; our own run by commit and path.
- By reader: For each resolved instance, read the text the script printed and judge whether it supports the claim.

- ❌ C6 Arms: P is called length-matched, with "comparable length" in Appendix A (locators: §2.1, §3, Table 1, Supplementary Materials).
- ✅ The same row with the locators §2.1, §3, Table 1, Supplementary Materials, Appendix A.
