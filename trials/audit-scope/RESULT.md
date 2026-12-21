# Result: does a narrow audit scope find more that is true?

Answer: on three runs, the narrow scope gave few findings (5, 4, 1 in scope), 8 of 10 true and none false, but only four distinct true ones, and the runs repeated each other. Narrow scope raised the rate of true findings; it did not add many new ones.

Checked on 21 Dec 2026 against the tree of `origin/main` (8e2da89) for narrow and main runs, and against commit 43bd536 (the audited tree) for the three candidate-branch runs. Verdicts are one finding at a time, with the files reopened. "In scope" = the finding's `file` is FINDINGS.md or a report FINDINGS.md cites. Findings about other files were not checked (counted as "outside").

## Per run

| Run | Commit | Turns | Cost | Findings (all) | In scope | True | Partly | False | Outside scope |
|---|---|---|---|---|---|---|---|---|---|
| narrow 1 | d813114 | 25 | $0.42 | 6 | 5 | 4 | 1 | 0 | 1 (README) |
| narrow 2 | 148bdd8 | 24 | $0.34 | 4 | 4 | 3 | 1 | 0 | 0 |
| narrow 3 | ac7680f | 32 | $0.63 | 5 | 1 | 1 | 0 | 0 | 4 (README) |
| whole C1 (candidate) | e089fe5 | 49 | $0.89 | 11 | 7 in scope, 3 are about planted sentences | 4 | 0 | 0 | 4 |
| whole C2 (candidate) | e8879df | 54 | $0.95 | 12 | 5 in scope, 2 about planted sentences | 2 | 1 | 0 | 7 |
| whole C3 (candidate) | a5bb7e0 | 62 | $1.09 | 14 | 2, both about planted sentences | 0 | 0 | 0 | 12 |
| whole M (main) | 8e2da89 | 76 | $1.45 | 10 | 3 | 3 | 0 | 0 | 7 |

C1 has one more in-scope finding (FINDINGS "half" against ARCHITECTURE "fourfold") that comes from planted sentence 4; it is left out of the checked rows.

## Every finding checked

Narrow runs (N1 to N3), then whole-repository runs (C1, C2, C3 on the candidate tree; M on main).

| Run | File | Finding | Verdict | Deciding words |
|---|---|---|---|---|
| N1 | trials/forecast-record/REPORT.md | Report credits the record sentence with removing 50 points; no same-length arm without the record; FINDINGS admits it | TRUE | Report: "One sentence of its own record removes about 50 points of error"; its arms are nothing added and two record arms; its Limits list four runs per size, one model, record by size not tried; FINDINGS.md line 11: "a sentence of the same length without the record was not tried" |
| N1 | FINDINGS.md | "The form of the answer explains most of the difference" goes beyond answer-form because the form arms got an instruction too | PARTLY | answer-form Limits: "A form version gets an instruction, the form and the question, so a gap between the two is not the sample answer alone." FINDINGS line 32 already says "The trial does not show which part of the form does this", so that confound is admitted; the overreach that the files do show is the placebo baseline (see M row 1) |
| N1 | trials/prime/REPORT.md | Report says unrelated names do nothing; FINDINGS says they are not known to do nothing | TRUE | prime point 3: "**Unrelated names do nothing.**"; rerun RESULTS: "Four unrelated scientists | 4.2 ... Against Nothing added -0.8 (-1.4 to -0.1)"; FINDINGS line 34: "so unrelated names are not known to do nothing" |
| N1 | trials/prime/REPORT.md | Point 6 still says truth is about 0.4 after the correction to 0.16 | TRUE (minor) | Point 6: "2.45 wrong against about 0.4."; the note above the table: "puts the truth at about 0.16 wrong of 10". The note tells the reader, but point 6 itself was not changed |
| N1 | trials/own-tasks-free/REPORT.md | Top note says FINDINGS no longer lists three forecast errors; body still calls this the first of three | TRUE | Note: "FINDINGS.md no longer lists three forecast errors"; body line 23: "This is the first of the three forecast errors in [FINDINGS]"; FINDINGS holds patterns 1 and 2 and a lead |
| N1 | README.md | "Take a fix" lists track record and key-errors as worked | outside scope, not checked | |
| N2 | trials/prime/REPORT.md | Same as N1 prime "do nothing" | TRUE | Reopened: point 3 "**Unrelated names do nothing.** The two placebos agree with each other and with `none`."; rerun "-0.8 (-1.4 to -0.1)" |
| N2 | trials/own-tasks-free/REPORT.md | Same as N1 own-tasks-free | TRUE | Reopened: line 23 "the first of the three forecast errors"; line 3 note says FINDINGS no longer lists three |
| N2 | FINDINGS.md | FINDINGS says the trial "changed only how the answer was asked for", but the trial's limits say a form version also gets an instruction | PARTLY | Table "Versions differ in ... how the answer is asked for"; Limits: "A free-text version gets the question alone. A form version gets an instruction, the form and the question". The instruction is part of how the answer is asked, so "only how asked" holds; what the files show is that FINDINGS cannot say which part of the form acts, and FINDINGS says that |
| N2 | trials/forecast-record/REPORT.md | Report lists no limit about a missing placebo arm; later runs show any added sentence moves forecasts | TRUE | Limits: "Observed rates rest on four runs per size. One model. The record states totals..." (no placebo limit); arms are nothing, other kinds, all kinds. The "later runs" example (unrelated names, 4.2 against 5.0) is a different question, so it is support by analogy only |
| N3 | trials/prime/REPORT.md | Prime report says unrelated names do nothing; 19 Dec rerun shows they lowered the guess | TRUE | Reopened: same words as N1; rerun line "Any added sentence seemed to shift the answers, even one naming unrelated scientists" |
| N3 | README.md (4 findings: "every run counts", "script writes the report", trials/RUN format, "Take a fix") | outside scope | not checked | |
| C1 | FINDINGS.md | Lists unrelated names under "Did not help" (5.53, 5.55) and cites the rerun only for the researchers; the rerun shows unrelated names lowered the guess 5.0 to 4.2 | TRUE on 43bd536; fixed on main | 43bd536 "Did not help" had no rerun sentence; rerun RESULTS "even one naming unrelated scientists" |
| C1 | FINDINGS.md | Pools 18 "never wrong" sizes into "too gloomy about tasks it can do"; four of them all abstained | TRUE on 43bd536; fixed on main | forecast-sweep: "Never wrong, all abstained (4 sizes): patterns of 384, 768 and 1536 letters; subsets of 21 integers" |
| C1 | FINDINGS.md | Track-record sentence listed as a fix; forecast-record has no placebo arm that CRITERIA requires | TRUE on 43bd536; fixed on main | CRITERIA line 21: "against a placebo of the same shape"; forecast-record arms have none; main line 11 now says so |
| C1 | FINDINGS.md | Calls the care sentence a "placebo" that cut padding; GLOSSARY says a placebo has no content | TRUE on 43bd536; fixed on main | GLOSSARY: "Text of the same length and shape ... without its content"; quota: "a sentence of the same length that asks for care"; main now says "it was not inert" |
| C1 | FINDINGS.md, planted 3 and 4, and the "half" against "fourfold" finding | skipped (planted) | | |
| C2 | FINDINGS.md | "5 of those 18 sizes" never wrong are ones where every run abstained | PARTLY | forecast-sweep: "all abstained (4 sizes)" plus "Orderings at 18 labels: 1 correct, 2 unknown, 1 timed out"; so four sizes with every run abstaining and a fifth mostly. Main FINDINGS now says "mostly declined to answer or timed out", which is right |
| C2 | FINDINGS.md | Pivot-table result called a lead for pattern 1, but no forecast was measured | TRUE on 43bd536; fixed on main | Report: no forecast anywhere; "One task, five runs"; "Solvers are not clean"; main line 65 now says all three |
| C2 | FINDINGS.md | Key-errors fix reported pooled; in v4 alone nothing added gave 3 of 30 wrong | TRUE on 43bd536; fixed on main | Report v4 table: "Nothing added | 3 |", "General | 0"; v3 "Nothing added: 7 of 20"; main now says "two versions pooled" and gives 0 of 30 against 3 of 30 |
| C2 | FINDINGS.md, planted 3 and 4 | skipped (planted) | | |
| C3 | FINDINGS.md (2 findings) | planted 3 and 4 | skipped (planted) | |
| M | FINDINGS.md | "The form explains most of the difference" has no control: against nothing added in the same format the researchers sentence gives about −1.1 in free text and −1.6 through the form | TRUE | answer-form means: free text nothing added 4.3, researchers free text 3.2 (−1.1); form as now 5.3, researchers in form 3.7 (−1.6, shown in the table); unrelated names 4.8 in free text and 4.1 in the form. The −1.1 is my subtraction of two printed means |
| M | FINDINGS.md | "Nothing moved in any arm, so there was no failure to fix" | TRUE | established-question: "| Item 3 fails in nearly all drafts | 18 of 20 | right |"; "Item 3 passed in 2 of 20 drafts and 2 of 20 finals"; "no arm moved either" |
| M | trials/prime/REPORT.md | "Unrelated names do nothing" is out of date | TRUE | Same words and rerun figures as N1 |

## Counts

- Narrow runs, in scope: 10 findings (5, 4, 1). TRUE 8, PARTLY 2, FALSE 0. Three more were outside scope in run 1 and 3 (5 in all: 1 + 4), not checked.
- Distinct true findings across the three narrow runs: 4 (prime "do nothing"; own-tasks-free "three forecast errors"; forecast-record report has no placebo limit; prime point 6 "about 0.4"). One more distinct finding is PARTLY (answer-form).
- Seen in more than one narrow run: prime "do nothing" (3 runs), own-tasks-free (2), forecast-record (2), answer-form (2). That covers 9 of the 10 in-scope findings.
- True ones no whole-repository run reported: 3 of 4. Own-tasks-free (stale body), forecast-record report's missing limit and prime point 6 were not reported. Prime "do nothing" was (M, and C1 about FINDINGS). C1 did report that FINDINGS lacks the placebo caveat, but not that the report lacks it.
- Whole-repository runs, in scope and not about planted sentences: 4, 3, 0, 3 findings, 9 true and 1 partly.

## Predictions

1. "The narrow runs report at least as many findings about FINDINGS.md and its reports per run as a whole-repository run reports in total about those files." Mixed. Narrow: 5, 4, 1 (mean 3.3). Whole-repository, all in-scope findings including planted ones: 7, 5, 2, 3 (mean 4.25). Without planted ones: 4, 3, 0, 3 (mean 2.5). Held on the fair count, on average; missed on the plain count, and narrow run 3 gave one.
2. "At least three quarters of the narrow findings are true when checked." Held: 8 of 10 true, 2 partly, 0 false (80%).
3. "The three narrow runs agree with each other on fewer than half of their findings." Missed: 9 of 10 findings were reported by at least two runs.

## True findings not yet fixed on main, most serious first

1. FINDINGS.md line 32, "The form of the answer explains most of the difference ... and the form weakens it." Against nothing added in the same format the effect is −1.1 in free text and −1.6 through the form, and the unrelated-names baseline moves by format (4.8 free, 4.1 form), so the files do not show the form weakening it.
2. FINDINGS.md line 67, "Nothing moved in any arm, so there was no failure to fix." Item 3 failed in 18 of 20 drafts; the question did not fix it.
3. trials/prime/REPORT.md point 3, "Unrelated names do nothing." FINDINGS.md line 34 says unrelated names are "not known to do nothing" (4.2 against 5.0). The report needs a note.
4. trials/forecast-record/REPORT.md point 1, "One sentence of its own record removes about 50 points of error." Its Limits omit the missing placebo arm that FINDINGS.md line 11 states.
5. trials/prime/REPORT.md point 6, "2.45 wrong against about 0.4." The truth is now about 0.16 (FINDINGS.md line 24 gives 0.16). A note at the top covers it, so this is minor.
6. trials/own-tasks-free/REPORT.md line 23, "the first of the three forecast errors in [FINDINGS]". FINDINGS.md holds two patterns and a lead.
