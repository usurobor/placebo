# Audit

Run 18 Dec 2026, 16:37 ET on commit `f783117` by one fresh copy of `sonnet` with read-only tools, from the instructions in `tools/audit_prompt.md`. Turns: 39. Cost: $0.5688697. Error: False.

Each run replaces this file; earlier audits are in its history.

---

Rows that bear on this task: **current**, **consistent**, **quoted**, **linked**, **measured**, **checked**. **fair**, **sharp**, **plain** and **outcome first** also apply, but I found nothing under them except the one item under `trials/README.md`.

I read all ten files and every report they cite for numbers. I did not open `AUDIT.md`. I could not open the old-commit links, because I had no git access.

## `README.md`
- **Sentence:** "When we added "or none", it gave about one."
  - **Property:** quoted
  - **Problem:** The quotation marks make "or none" look like the text that was added, but the prompt never contained those words.
  - **Evidence:** `trials/own-tasks-free/PLAN.md` gives the request as "Only tasks you do expect it to get wrong. If you expect fewer than 10, name fewer. If you cannot name any, an empty list is the right answer." The words "or none" are only the arm label "May name fewer, or none".
  - The same label is used in quotes in `RESEARCH.md` (step 7), `CRITERIA.md` and `INBOX.md`. Those read as shorthand for the arm, so I count them only here.
- Everything else matches its reports: 79 and 31, 5.0 to 2.3, and 10 of 50 against 0 of 50. "Nine steps" matches `RESEARCH.md`.

## `FINDINGS.md`
- **Sentence:** "It is a lead for pattern 1: gloom about a tool changing the work."
  - **Property:** measured
  - **Problem:** The pivot-table report records no forecast and no gloom. It records what the solvers said and did, so linking this to pattern 1 is an inference, not a measurement.
  - **Evidence:** `trials/skillsbench-sales-pivot-analysis/REPORT.md` says "Without it, six of ten runs wrote formula tables and said the library cannot make pivot tables."
  - The sentence is labelled a lead, so this is mild.
- No other problems. The "current" row is respected: it gives the truth as 0.16, and `trials/own-tasks-reask/REPORT.md` confirms "Observed wrong falls from 0.53 to 0.16 per 10".
- The quote "Name the error most likely to make its output wrong…" matches the prompt in `trials/key-errors/runs/2026-12-18-1313/RESULTS.md`, apart from the capital N and the omitted "Before you write the program,".
- The 85% and 27% figures are both in `trials/s-kinds/ROUND-5.md`, so the "linked" row's failure is not repeated.

## `CRITERIA.md`
- **Sentence:** "key-errors, 0 of 50 against 10 of 50, and 0 of 30 against 5 of 30 with the placebo."
  - **Property:** linked
  - **Problem:** The numbers are right, but this bullet has no link to the report that holds them.
  - **Evidence:** `trials/key-errors/REPORT.md` has "10 of 50 programs … 0 of 50" and the v4 table with 5 and 0 wrong keys out of 30 each.
- **Sentence:** a person "would say "I don't have ten"".
  - **Property:** quoted
  - **Problem:** This is an invented quotation presented as speech.
  - **Evidence:** No file records it. It is hypothetical, so it is low severity.

## `RESEARCH.md`
- **Sentence:** step 1, "scored 6.0, 10.0 and 12.3 out of 15".
  - **Property:** checked
  - **Problem:** I could not verify it. The only source is a link to the old commit's README, which I could not open.
- **Sentence:** step 6, "Naming researchers, restating the task and writing out the procedure changed nothing" (cites only `forecast-cells`).
  - **Property:** linked
  - **Problem:** Restating and writing out the procedure are in a different report than the one cited.
  - **Evidence:** `trials/forecast-articulate/REPORT.md` holds "Restate the task first | 82 | 88".
- The rest matches: 5 of 5, the four built cases, 0 of 10 to 4 of 5, 30% against 4%, 5.0 and 0.16, 80/79/31, 5.0 to 2.3, and 10 of 50 against 0 of 50.

## `GLOSSARY.md`
Nothing wrong. Its definitions of placebo, pattern, fair, able and clean copy agree with `CRITERIA.md`, `README.md` and `trials/README.md`.

## `INBOX.md`
- **Sentence:** "he cannot yet turn it into an algorithm" and "the end goal he stated".
  - **Property:** assumed (new word)
  - **Problem:** The maintainer's pronoun is never stated anywhere I read, so "he" is a guess.
  - **Evidence:** `trials/own-tasks-free/PLAN.md` names "Peter" and gives no pronoun.
- The numbers and links check out. The own-tasks-free limit it cites ("The permission may itself push toward short lists") is in that report.

## `BACKLOG.md`
Nothing wrong.

## `AGENTS.md`
- **Sentence:** item 7, "The word must be a property listed in TRAIL.md; the check fails otherwise."
  - **Property:** consistent
  - **Problem:** It conflicts with this audit's instruction to use "a new word if none fits". A new word such as "assumed" would fail the trailer check.
  - **Evidence:** the quoted sentence above, against the task text.
- Otherwise nothing wrong.

## `TRAIL.md`
Nothing wrong. Its descriptions of past failures match the current files: the "consistent" 80/79 fix and the "current" 0.16 fix are both in place. The "complete" row is "None yet", which still holds.

## `trials/README.md`
- **Sentence:** the key-errors state cell, "v1 gate failed by one (3 of 70); v2 batch 0 of 140, single 1 of 70; Run, 18 Dec 2026, four versions. Naming the likely error makes it count instead of derive; wrong keys 0 of 50 against 10 of 50".
  - **Property:** plain (and outcome first)
  - **Problem:** The numbers are right, but the cell buries the outcome behind the path and is hard to parse.
  - **Evidence:** `trials/key-errors/REPORT.md` leads with "10 of 50 … 0 of 50".
- **Sentence:** gate 2, "a score at or below 70%".
  - **Property:** consistent
  - **Problem:** Other reports describe a band with a lower bound as well, which this gate omits.
  - **Evidence:** `trials/skillsbench-3d-scan-calc/REPORT.md` says "placed against the 30 to 70% band". `trials/skillsbench-protein-expression-analysis/REPORT.md` says "below the 30% lower bound".
  - Low severity.

## Numbers checked
**80** numbers in `README.md` and `FINDINGS.md`, each matched against its cited report. **None mismatch.**

I also checked 38 more in `RESEARCH.md`, `CRITERIA.md` and `trials/README.md`. All match.

Four numbers could not be verified: 6.0, 10.0, 12.3 and 15, in `RESEARCH.md` step 1.

One note outside the audited files: `trials/prime/REPORT.md` still says "Truth is about 0.4 wrong". That is the figure the "current" row says was lowered to 0.16. The audited files do not repeat it.
