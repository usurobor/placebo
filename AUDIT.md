# Audit

Run 18 Dec 2026, 15:22 ET on commit `5feb4b1` by one fresh copy of `sonnet` with read-only tools, from the instructions in `tools/audit_prompt.md`. Turns: 52. Cost: $0.7482676. Error: False.

Each run replaces this file; earlier audits are in its history.

---

Rows of `TRAIL.md` that bear on this task: **consistent** (placebo defined differently across files), **current** (the 0.4 and 0.16 figures), **checked** (quotes and numbers against the cited report), **complete** (a limit left out of a summary), and **measured** (a claim the cited report doesn't support).

I changed nothing. While searching for the `RESEARCH.md` figures, a repo-wide grep also returned two lines of `AUDIT.md`. I did not open the file and did not use those lines. The finding on those figures rests on my own reading of the property-framework report.

## `README.md`

- **"Its own track record brings that to 31"** and the "Take a fix" bullet, "show it its own track record". Property: **complete**. The summary drops the limit that `FINDINGS.md` records, so a reader would take it as a fix that works across tasks. This is minor.
  - Evidence: `FINDINGS.md` says "With the record in hand it forecasts 31 for the sizes it never fails and 31 for the sizes it sometimes fails… It cannot tell which task is hard."
- **"text of the same length and shape, without the content"**. Property: **consistent**. This is the definition `GLOSSARY.md` uses, but `RESEARCH.md` and `trials/README.md` word it differently (see those sections).
- Every other number in the file matches its report: 79, 31, 5.0, 2.3, 10 of 50 and 0 of 50. So do "about one" (1.2) and "nine steps", and "the first six" of the eight listed sources.

## `FINDINGS.md`

- **"The truth was first put at about 0.4 and fell to 0.16 once the answer keys were audited ([own-tasks-reask])."** Property: **current** / **checked**. The cited report's correction says the figure fell "from 0.53 to 0.16 per 10". The 0.4 is the nothing-added row of its table, and it is also the figure in `trials/prime/REPORT.md` ("Truth is about 0.4 wrong"). The 0.16 matches.
- **"5.0 falls to 2.3 in the same conversation, in every arm"**. Property: **checked**. Only the nothing-added arm goes 5.0 to 2.3. The other arms start at 2.9 to 4.9 and end at 2.0 to 2.7.
  - Evidence: `trials/own-tasks-reask/REPORT.md` table, "Four unrelated scientists | 4.6 | 2.2", "Four overconfidence researchers | 2.9 | 2.0".
- **"'Name up to 10, or none' gives 1.2 tasks"**. Property: **checked**. The quoted words are not the prompt.
  - Evidence: `trials/own-tasks-free/PLAN.md` gives the way-out arm as "If you expect fewer than 10, name fewer. If you cannot name any, an empty list is the right answer."
- **"moved a forecast to 85% as one sentence and to 27% as a list of attempts"** (Set aside, in-session runs). Property: **linked**. The numbers are true, but the three reports linked there don't hold them.
  - Evidence: `trials/s-kinds/ROUND-5.md` has "one sentence | 85%" and "a list, one line per attempt (F4) | 27%". `trials/s-kinds/REPORT.md` has only "Every arm forecast between 85% and 99%". `AGENTS.md` rule 3 says numbers are "linked to it".
- The "did not carry over to similar tasks" claim is supported by `trials/s-kinds/similar/PLAN.md` ("left the forecast at 83 to 93%"). That file is not linked either.
- The "Where not to dig" claims about working-session copies and Sonnet are right. `trials/property-framework/REPORT.md` says the roles "ran as `sonnet`".
- `trials/key-errors/REPORT.md` says its result is "the shape of FINDINGS row 1 (a step the solver knows and skips)". That does not match pattern 1 here, "too gloomy". The error is in the report, but it contradicts this file.

## `CRITERIA.md`

- **Pattern 1: "No pattern passes yet; all three rest on Claude Haiku."** Property: **consistent**. The criterion reads "more than one task or more than one model". `FINDINGS.md` pattern 1 rests on 24 sizes of four kinds of task.
  - Evidence: `trials/forecast-record/REPORT.md`, "Track record on the three other kinds of task", and "18 sizes never wrong". Under the "or" reading, pattern 1 passes.
- **"Each statement has cases from our own work."** Property: **complete**. Trial 5 ("Predictions are committed before the run") and fix 2 have no case, and fix 4 says "No case yet." This is minor.

## `RESEARCH.md`

- **"a placebo arm: the same text with its content removed."** Property: **consistent**. This is the `TRAIL.md` "consistent" failure again. The wording differs from `GLOSSARY.md` and `README.md` ("same length and shape, without its content"). Content removed from the same text is a different thing from new text of the same shape.
- **"three instructions for the same task scored 6.0, 10.0 and 12.3 out of 15, and the most detailed one came second"**. Property: **checked**. I found no source. `trials/property-framework/REPORT.md` is the pilot (13 Dec) and reports recall percentages over 5 arms and 3 sources. It has no "out of 15" scores. I could not open the linked commit, since my tools cannot read git history.
- **"a pilot"**. Property: **consistent**. `GLOSSARY.md` defines "pilot" as another word for a screen, a cheap nothing-added run. Here it names a full five-arm trial.
- The numbers in steps 2 to 8 match their reports: 5 of 5, 36 of 36, 24 of 32, 0 of 10 to 4 of 5, about 30% against about 4%, 80, 79, 31, 5.0, 2.3, 0.16, 10 of 50 and 0 of 50.

## `GLOSSARY.md`

- **failure: "A model gets wrong a task it is able to do"**. Property: **consistent**. `RESEARCH.md` says patterns 1 and 2 are failures in what the model says about itself, not in the work.
  - Evidence: `RESEARCH.md` step 4, "The first failure we could reproduce was in what the model says about itself, while its work was sound", and step 8, "This is the first failure found in the work itself."
- **screen … "pilot"**. See `RESEARCH.md` and `trials/README.md`: the repository uses "pilot" for a full trial.

## `INBOX.md`

- **"the clause cut the list from ten to about one, and the short list was the true one."** Property: **measured**. The report doesn't establish this, and it lists the opposite as a limit. `FINDINGS.md` also lists it as "Open". The 0 of 25 and 2 of 194 counts make it likely, but that is not established.
  - Evidence: `trials/own-tasks-free/REPORT.md`, "The permission may itself push toward short lists".
- The rest agrees with the other files. The git-link item matches the `TRAIL.md` "complete" row, and `RUN` shows two `own-tasks-count-first` lines, as "Started twice" says. The "Follows" links for `forecast-record` and `own-tasks-reask` check out.

## `BACKLOG.md`

Nothing wrong. It agrees with `INBOX.md` ("Processing the inbox is not built yet") and with `trials/RUN`.

## `AGENTS.md`

Nothing wrong. Every file and tool it names exists.

## `TRAIL.md`

- **Intro: "the property it broke, in one word"**. Property: **consistent**. The row "outcome first" is two words.
- The links in the "Got right here" column agree with the current files, except that the "complete" row says "None yet" and the `INBOX.md` item has not been fixed either.

## `trials/README.md`

- **"text of the same shape without the content"** (rule 3). Property: **consistent**. This drops "length", which `README.md` and `GLOSSARY.md` include.
- **"The first pilot skipped both [gates]"**. Property: **consistent**. See the `GLOSSARY.md` finding on "pilot".
- **"30 of the 41 lines were found by every run"**. Property: **checked**. The report says "30 were found by all 12 runs of their source". That is every run of that source, not every run overall. This is minor.
- The table rows match their reports: 5 of 5, 28 of 28, 2 of 6 and 3 of 6, 0 of 140, 1 of 70, 0 of 50 against 10 of 50. Every trial folder with a plan or report has a row.

## Numbers checked

- **Count:** 78 numbers in `README.md` and `FINDINGS.md`, counted from their text. I compared each with its cited report, and I did not count the "nine steps" or "first six" statements.
- **Match:** 76.
- **Do not match, or the cited report doesn't contain them:**
  1. `FINDINGS.md`, "first put at about 0.4". The cited report says 0.53 for the correction, and its 0.4 is the nothing-added row.
  2. `FINDINGS.md`, "5.0 falls to 2.3… in every arm". Only the nothing-added arm goes 5.0 to 2.3.
- **Match, but not findable in the linked reports:** the 85% and 27% in `FINDINGS.md` are in `trials/s-kinds/ROUND-5.md`, which is not linked.
- **Outside the two files:** the 6.0, 10.0 and 12.3 in `RESEARCH.md` have no source in the repository files I read.
