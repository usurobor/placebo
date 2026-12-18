# Audit

Run 18 Dec 2026, 15:05 ET on commit `8804af4` by one fresh copy of `sonnet` with read-only tools, from the instructions in `tools/audit_prompt.md`. Turns: 44. Cost: $0.647139. Error: False.

Each run replaces this file; earlier audits are in its history.

---

Rows that bear on this task: **checked** (claims resting on a report not reread), **complete** (a claim that leaves out a fact held elsewhere in the repository), and **measured** (claims that go beyond what a report shows). The files' own claims about numbers also fall under AGENTS.md rule 3, "copied from a file here and linked to it". I opened all ten files and the cited reports. I changed nothing and did not run `tools/test_tools.py`.

## `README.md`

- **Line 9, "The model knew it had no such list."** Property: **checked**. `FINDINGS.md` and the report both list this as an open question, so the README states it as fact. 
  - `FINDINGS.md`: "Open. Whether 'or none' lets the model say what it believes or invites short answers."
  - `trials/own-tasks-free/REPORT.md`: "The permission may itself push toward short lists; a version that permits more than 10 as well as fewer was not run."
- **Line 35, "the same text with named parts removed."** Property: **inconsistent**. Other files define the placebo differently, and the key-errors placebo is a different sentence about something else.
  - `GLOSSARY.md`: "Text of the same length and shape as the text under test, without its content".
  - `RESEARCH.md`: "the same text with its content removed".
  - `FINDINGS.md`: "A sentence of the same form about something else".
- **Line 62, "The six studies".** Property: **measured**. The list above it names seven papers (SkillCenter, Evaluating AGENTS.md, Khatri, Lumer, İşcan, Kassis, Preregistering), plus clinical trials. The cases folder it points to is not in the current tree, so I could not check which six were read.
- **Line 15, "79% … 31".** Property: **inconsistent**. `forecast-record` reports a baseline of 79, but `forecast-cells` reports 80 for the same condition, and `FINDINGS.md` uses both without saying why. Quote: `forecast-cells/REPORT.md` "Nothing added | 80"; `forecast-record/REPORT.md` "Nothing added | 79".
- All other README numbers match their reports. These include 5.0 to 2.3, 10 of 50 to 0 of 50, and "about one" (1.2).

## `FINDINGS.md`

- **Line 5, "Every result below is on Claude Haiku."** Property: **checked**. The property-framework result under "Where not to dig" (92.3%) did not run on Haiku. Quote: `trials/property-framework/REPORT.md`, "Seeders, the self-written author, writers and checkers ran as `sonnet`".
- **Line 51, "24 of 32 … with no help", listed under "Results where the model already succeeded".** Property: **complete**. Round 3 is a real failure, and the section leaves it out.
  - `trials/own-cases/README.md`: "Its one kind of failure was a wrong belief about when to stop. In round 3, two runs of eight stopped at 13 bins."
  - `trials/own-cases/README.md`: "Told '13 bins, and the minimum is 12', the failed run found 12 on every instance."
  - The same line appears in `RESEARCH.md` step 2.
- **Line 24, "the truth is about 0.4".** Property: **stale**. The prime report infers it from 1 failure in 28. A later correction in `trials/own-tasks-reask/REPORT.md` puts observed failures lower: "Observed wrong falls from 0.53 to 0.16 per 10." `FINDINGS.md` does not mention the correction. Its 5.0 to 2.3 claim cites the same reask report. `RESEARCH.md` step 5 repeats the 0.4.
- **Lines 40–42 (pattern 3 "Helped" and "Did not help"), and line 18 ("Left over").** Property: **unlinked numbers**. They carry numbers with no link beside them, against AGENTS.md rule 3. The numbers are 0 of 50, −0.20 with its interval, 5 of 30 against 0 of 30, and 31 and 31. All of them match `key-errors/REPORT.md` and `forecast-record/REPORT.md`.
- **Line 11 against line 62, "One sentence stating its own measured track record" against "as one sentence … 85% … as a list … 27%".** Property: **possible tension**. Elsewhere in the repository a sentence of results is "read as a claim and mostly discounted", while here a sentence of the track record "helped" by 48 points. The two differ in task and content, and the file does not say why they differ. Quote: `trials/s-kinds/ROUND-5.md`, "A sentence saying the same thing is read as a claim and mostly discounted."
- **Missing trials.** Property: **complete**. Rule 6 in `trials/README.md` says a finished trial updates `FINDINGS.md`. No line covers `own-tasks`, `framework.composable.closed`, `gpt-bank` or `fresh-reader`. I searched the file text and found none of the four.
- The other numbers I checked match their reports. They include the 79, 31, −48, 197 of 200, 194 and 2, 1.2, 8 of 20, 2.45, 5.53, −3.08, 28 of 28, 7 of 96, 0 of 10, 4 of 5, 6 of 10, 14 of 15, 85 and 27.

## `CRITERIA.md`

- **Trial item 3, "Pass: own-tasks-free, where the 'or none' version shows it knew".** Property: **checked**. This is the same overreach as in the README, and it sits next to Fix item 4: "Open for 'or none': it may invite short answers where a long one is right."
- **Fix item 3, "It works on tasks it was not tuned on. No case yet."** Property: **inconsistent**. `forecast-record/REPORT.md` says "The record came from other kinds of task, so the solver carried it over". That is arguably such a case, so one file should change.

## `RESEARCH.md`

- **Step 1, "scored 6.0, 10.0 and 12.3 out of 15, and the most detailed one came second".** Property: **unlinked, unfound**. I searched the Markdown files for "12.3" and found no source. The claim has no link either, against AGENTS.md rule 3.
- **Step 2, "A skill has nothing to add where nothing fails".** Property: **complete**. This is the same 24 of 32 issue as in `FINDINGS.md`.
- **Step 6, "80% … 79 down to 31".** Property: **inconsistent**. Two baselines for one condition sit in consecutive sentences.
- **Step 5, "the truth is about 0.4".** Property: **stale**, as described under `FINDINGS.md`.

## `INBOX.md`

- **"Every trial here has a `PREDICTIONS.md` and a result".** Property: **checked**. The file list shows no `PREDICTIONS.md` in `trials/forecast-retest`, `trials/s-kinds`, `trials/run-it`, `trials/gpt-bank` or `trials/own-cases`. Some of them hold predictions inside a PLAN or report instead.
- **"Peter:" and "the maintainer" in the same item.** Property: **plain**. The person is named once and called "the maintainer" elsewhere, and the file never links the two. `TRAIL.md` (row "checked") and `trials/self-prediction/README.md` also use "Peter" with no introduction.
- **"Planned, never run" → "Does 'or none' free the model…"**. Property: **inconsistent**. The section is defined as "Plans from earlier trials that produced no result … readable at the commit before the December 2026 cleanup", but this item is new and links to current reports.
- **"own-tasks-count-first … Replaced by own-tasks-reask before any run."** Property: **unresolved**. `trials/RUN` has two lines reading `own-tasks-count-first 20`, and no `trials/own-tasks-count-first` folder exists. I could not tell from the files whether it ran.

## `TRAIL.md`

- **Row "checked", "to Peter".** Property: **plain**. The name is never defined in this file. Nothing else in `TRAIL.md` is wrong. The rows are consistent with the failures I found, and rows 1–7 each name one property and one sentence.

## `trials/README.md`

- **"A trial has a plan and predictions committed before any run."** Property: **checked**. This is the same missing-file problem as in `INBOX.md`.
- **Line 3, "[FINDINGS.md] says which of these carry a finding and which were set aside."** Property: **complete**. It does not do this for `own-tasks`, `framework.composable.closed`, `gpt-bank` or `fresh-reader`.
- The `key-errors` numbers (3 of 70, 0 of 140, 1 of 70, 0 of 50 and 10 of 50), 92.3% and 30 of 41, and the 28 of 28 and 5 of 5 rows all match their reports.

## `GLOSSARY.md`

Nothing wrong found. Its "failure", "fair", "able", "clean copy" and "pattern" match `CRITERIA.md` and the README. Its "study" definition does not settle the README's count of six.

## `BACKLOG.md`

Nothing wrong found.

## `AGENTS.md`

Nothing wrong found. The files and tools it names exist, and it agrees with `CRITERIA.md` and `TRAIL.md`.

## Numbers checked

I checked about 70 numbers: roughly 12 in `README.md` and 58 in `FINDINGS.md`, counting each interval bound separately. They were checked against the reports they cite: `own-tasks-free`, `forecast-cells`, `forecast-record`, `forecast-articulate`, `forecast-sweep`, `prime`, `own-tasks-reask`, `key-errors`, `run-it`, `property-framework`, the three skillsbench reports, `own-case-relation-testing`, `own-cases`, `established-question`, `s-kinds` and `self-prediction`.

Numbers that do not match, or whose source I could not find:

- `README.md` "The six studies": the list above it names seven.
- `RESEARCH.md` "6.0, 10.0 and 12.3 out of 15": I found no source.
- `FINDINGS.md` and `RESEARCH.md` "about 0.4": it matches the prime report, but a later correction in `own-tasks-reask` puts observed failures lower (0.16 per 10).
- `FINDINGS.md` "Every result … Claude Haiku": the property-framework result was on `sonnet`.

Everything else I checked matched its source.

I did not open the subfolders under `trials/self-prediction/` beyond its README, `trials/gpt-bank`, or the individual run `RESULTS.md` files. Nothing in this reply depends on them, apart from the 85% figure, which I checked in `s-kinds/ROUND-5.md`.
