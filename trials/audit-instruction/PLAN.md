# Does an audit instruction built on questions find more known faults?

**The question.** On the same tree, does the candidate audit instruction, written as six questions, find more of seven known faults than the current instruction?

**What is run.** The audit operation (`ops/audit/`) is asked three times on a branch with the current instruction and three times on a branch with the candidate. Nothing else differs between the two branches: the same documents, the same code, the same model and settings as the audit uses. The tree holds seven faults, planted or found beforehand. They are listed outside the tree until the runs are done.

**What is counted.** Per run: which of the seven faults has a finding that names the faulty text's file and quotes or clearly describes it; the number of findings kept; the number left out.

**Limits.**
- Three runs per side show only a large difference.
- No clean tree exists, so false alarms are judged by hand afterwards.
- A fault caught once may be caught by luck; a fault missed once may be missed by luck.

**Predictions, recorded as given.**
- Current instruction: about 3 of 7 faults per run. Candidate: about 4 or 5 of 7.
- Fault 3 (right number, wrong group): candidate in 2 of 3 runs, current in at most 1 of 3.
- Fault 6 (two true sentences): at most 1 of 3 runs on either side.
- The candidate reports more findings in total.
