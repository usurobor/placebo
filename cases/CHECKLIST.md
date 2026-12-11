# Checklist

Every case is read against these items. They adapt the [CONSORT 2025 statement](https://pmc.ncbi.nlm.nih.gov/articles/PMC11996237/), the 30-item guideline for reporting randomised trials, to trials of added context for agents. The last column gives the CONSORT 2025 item each one comes from.

| # | Item | What to look for | CONSORT 2025 |
|---|---|---|---|
| C1 | Registration | Predictions or an analysis plan fixed before the run | 2, 3 |
| C2 | Materials | Tasks, prompts, skills, code and logs available to others | 4 |
| C3 | Objective | The question, including possible harms | 7 |
| C4 | Design | How tasks meet arms: every task in every arm, or separate groups | 9 |
| C5 | Tasks | Where tasks come from and how they were selected | 12a |
| C6 | Arms | Each arm described well enough to rebuild, including how a placebo is made and matched | 13, 20b |
| C7 | Outcome | The measure and the scorer, fixed in advance | 14 |
| C8 | Harms | What counts as harm (cost, latency, wrong answers) and whether it is reported per arm | 15, 27 |
| C9 | Sample size | Why this many tasks | 16a |
| C10 | Repeats | Runs per task per arm, and seeds | none |
| C11 | Blinding | Whether the scorer knows the arm | 20a |
| C12 | Statistics | The test, the unit of analysis, and correction for multiple comparisons | 21a, 30 |
| C13 | Analysis population | Which tasks and runs are analysed, and exclusions with reasons | 21b, 22b |
| C14 | Missing data | How failed, crashed or unparseable runs are handled | 21c |
| C15 | Fidelity | Evidence the added context was delivered and used | 24a |
| C16 | Results | Per-arm numbers and effect sizes with their precision | 26 |
| C17 | Post hoc | Planned analyses kept apart from ones added later, and changes made after the trial began | 10, 21d, 28 |
| C18 | Limitations | Stated limits, including bias and generalisability | 30 |

## Notes

- **C10 has no CONSORT item.** A patient is treated once. A model can be run many times on the same task, and its runs vary, so repeats need their own item.
- **CONSORT items 17 to 19 cover random allocation.** They apply when tasks are split between arms. When every task meets every arm, C4 records that and allocation does not arise.
- **These CONSORT items are left out:** 1 (title and abstract), 5 (funding and conflicts), 6 (background), 8 (patient involvement), 11 (settings), 12b (site eligibility), 16b (interim analyses), 22a (participant flow), 23 (recruitment dates), 24b (concomitant care), 25 (baseline table) and 29 (interpretation). Two of them may earn an item here later: 5, as who wrote the skill under test, and 11, as the harness and model versions.
