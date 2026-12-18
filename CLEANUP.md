# Cleanup plan

This plan rebuilds the repository around one purpose, in eight packets. Each packet is one commit that can be reviewed and reverted alone. The last packet deletes this file.

**Before:** commit `225fc0e43b58b8bf7a28d75e1cf6389e1c465175`, called BEFORE below. Every removed file stays readable at `https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/<path>`.

## The purpose

Every file that stays must serve this. The README states it in these words:

> placebo is a running inquiry into one question: when does what a language model is given change what it produces? It looks for tasks a model fails, context that corrects the failure, and context that causes it. Every claim rests on a trial that anyone can rerun.

## The target layout

```
README.md      the purpose, what we hold, where we are, how a trial runs
RESEARCH.md    the path: each question, what answered it, the question it raised
FINDINGS.md    current claims, each with its evidence and strength
INBOX.md       open things to explore
BACKLOG.md     work on the system itself
GLOSSARY.md    the terms in use
trials/        one folder per trial: PLAN.md, PREDICTIONS.md, trial.yaml or run.py, runs/, REPORT.md
trials/RUN     each new last line starts a trial
tools/         run.py, report.py, score.py, test_tools.py
.github/workflows/
```

## Rules for whoever executes this

1. One packet, one commit, with the commit message given. `git pull --rebase` before each push. Never force-push.
2. Never edit a file under any `runs/` folder or any `PREDICTIONS.md`. They are evidence.
3. Move files with `git mv` so history follows them.
4. Every number written into a document is copied from a file in this repository and linked to it. Nothing comes from memory.
5. A link from a kept file into removed content is repointed to the BEFORE URL above when it supports a claim, and deleted otherwise.
6. Prose follows these rules: the point first, positive statements, short plain words, no sentence of the form "this is not X, it is Y". Times are US Eastern.
7. No new dependencies. Python standard library plus PyYAML.
8. Each packet ends with its **Verify** step. If it fails twice, stop, leave the work uncommitted, and report what failed.
9. If a push that changes a file under `.github/workflows/` is rejected, undo only the workflow change, apply the fallback written in that packet, and add the workflow change to the report as an item for the maintainer.
10. Report at the end: for each packet the commit hash, what was removed or written, and anything that needs the maintainer.

## Packet 1: remove the superseded parts

Remove with `git rm -r`:

- `properties/`, `skills/`, `assessments/` (the property framework; it continues as Cambium in another repository)
- `ops/`, `sources/`, `redesigns/`, `reviews/`, `QUEUE.md` (the paused loops and what they fed)
- `cases/` (six published studies read against a checklist; the README keeps a citation to each paper, added in packet 5)
- `trials/score_run.py`, `trials/framework.composable.closed/promptfooconfig.yaml` if present (Promptfoo plumbing)
- `.github/workflows/loops.yml`, `.github/workflows/fetch-sources.yml`

Keep `.github/workflows/token-check.yml` and `.github/workflows/trial.yml`.

Fallback for rule 9: leave the two workflow files in place and report them.

**Verify:** `git status` is clean after the commit; `ls` at the root shows only README.md, FINDINGS.md, GLOSSARY.md, INBOX.md, BACKLOG.md, CLEANUP.md, trials/.

**Commit:** `Cleanup 1: remove the property framework, the paused loops, the casebook and their workflows`

## Packet 2: sort the trial folders

For every folder under `trials/`, decide by this rule and record the decision in a table in the commit message (folder, decision, reason in a few words):

- **Keep** when the folder holds a result: run records under `runs/`, or a `REPORT.md`, `ROUND-*.md`, `SCREEN-*.md` or similar file that states measured numbers. Sub-folders follow the same rule one level down.
- **Move to the inbox** when the folder holds a plan or idea that never produced a result. Add one item to `INBOX.md` under a heading "Planned, never run": the question in one or two sentences, taken from the folder's own PLAN or README, and the BEFORE URL of the folder. Then `git rm -r` the folder.
- A kept trial that depended on removed machinery (for example `property-framework`, `framework.composable.closed`) gets one line at the top of its main document: `The machinery this trial used was removed in the December 2026 cleanup; it is readable at <BEFORE URL of the removed folder>.`

Do not rename kept trial folders. Do not merge PLAN.md and REPORT.md.

**Verify:** every remaining folder under `trials/` contains at least one file with measured numbers; `INBOX.md` has one item per removed folder.

**Commit:** `Cleanup 2: trial folders with results stay; plans that never ran move to the inbox`

## Packet 3: move the machinery to tools/

1. `git mv trials/run.py tools/run.py`, `git mv trials/report.py tools/report.py`, `git mv trials/score.py tools/score.py`.
2. Fix every reference: the four `trials/own-tasks*/run.py` files import `claude` from `run` and call `report.py` by path; `.github/workflows/trial.yml` calls `trials/run.py`; `trials/README.md` and the docstrings name the old paths. Find them with `grep -rn "run.py\|report.py\|score.py" --include=*.py --include=*.yml --include=*.md . | grep -v /runs/`.
3. Write `tools/test_tools.py`, runnable as `python3 tools/test_tools.py`, exit code 0 on success. Three tests:
   - **Links:** every relative link in every `.md` file outside `runs/` folders points to a file that exists.
   - **Report:** copy one committed run folder (`trials/prime/runs/2026-12-17-1718`) to a temporary folder, run `tools/report.py` on the copy, and compare the regenerated `RESULTS.md` with the committed one. They must be identical. If they differ for a reason that is not a bug (for example a timestamp), compare everything except that line and say so in a comment.
   - **Scorer:** a perfect answer scores top and an empty answer scores bottom, using the functions in `tools/score.py` or `tools/run.py` that the runner itself uses.
4. Add `.github/workflows/check.yml`: on every push to main, check out and run `python3 tools/test_tools.py` (install PyYAML the way `trial.yml` does).

Fallback for rule 9: leave `trial.yml` unchanged, add a `trials/run.py` of a few lines that runs `tools/run.py` with the same arguments, skip `check.yml`, and report both.

**Verify:** `python3 tools/test_tools.py` exits 0 for the report and scorer tests (the link test may still fail until packet 6; list its failures in the report). `python3 -m py_compile` passes on every `.py` file outside `runs/`.

**Commit:** `Cleanup 3: runner, report and scorer move to tools/, with tests that run on every push`

## Packet 4: RESEARCH.md

Write `RESEARCH.md`: the path of the inquiry, one section per question, in the order the trials were first committed (`git log --diff-filter=A --format=%cs -- trials/<name>/PLAN.md`, read from BEFORE where a folder is gone).

Opening, two or three sentences: what this file is, and that each step links to the trial that supports it.

Each section:

```
## N. <the question, as a question>

**Why we asked.** <one or two sentences, from the PLAN's "Why" or "Follows" line, linking the earlier result>
**Trials.** <links to the trial folders>
**What it showed.** <the result with its numbers, copied from the REPORT, linked>
**What it raised.** <the next question, or "nothing further">
```

Where a PLAN gives no reason, write "The reason was not recorded." Do not guess one.

Close with a section "Branches we cut", one short entry each: what it was, why it was dropped as far as the files say (`reviews/pause-2026-12-17.md` and the reports at BEFORE record some reasons), and the BEFORE URL. It covers at least: the property framework, the casebook of published studies and its harvest loops, the redesign casebook, and each trial line that packet 2 moved to the inbox.

Sources to read: every kept trial's PLAN.md and REPORT.md, `FINDINGS.md`, and `trials/README.md` at BEFORE.

**Verify:** every "What it showed" has at least one link and every number in it appears in the linked file (check each with `grep`).

**Commit:** `Cleanup 4: RESEARCH.md records the path, question by question, with the branches we cut`

## Packet 5: README.md

Rewrite `README.md`, at most 80 lines, in this order:

1. `# placebo`, then the purpose paragraph above, word for word.
2. **What we hold.** Three to five lines, each one finding in plain words with its numbers and a link to its row in `FINDINGS.md`. Take them from FINDINGS; add nothing new.
3. **Where we are.** The question now open, from the newest REPORT and from `INBOX.md`, in two or three sentences. Link `RESEARCH.md` for how we got here.
4. **How a trial runs.** The rules that every recent trial follows, as a short numbered list: predictions are committed before the run; every call starts fresh with no project files and no memory; every run counts, failed ones included; the run records are committed; the report is generated from the records with no model involved. Then how to start one: console command, and a new last line in `trials/RUN`. Check each rule against `tools/run.py` and `trial.yml` before writing it.
5. **The placebo arm.** Keep the idea in one short section: when a trial tests a text, it also runs a placebo, the same text with named parts removed, so that the effect of the content can be told from the effect of adding text. Reuse the existing "What the placebo removes" paragraph, shortened. Say that the four-arm design (none, placebo, self-written, skill) is available and that a trial uses the arms its question needs.
6. **Layout.** The target layout from this plan.
7. **What it builds on.** One line each with a link: the six studies that were in `cases/` (take titles and URLs from `cases/README.md` and `sources/SOURCES.md` at BEFORE), the preregistration paper and the clinical-trial vocabulary already cited. Drop the line about Inspect: no file uses it.

**Verify:** the purpose paragraph matches this plan exactly; every link resolves; `wc -l README.md` is 80 or fewer.

**Commit:** `Cleanup 5: README states the purpose, what we hold, where we are and how a trial runs`

## Packet 6: bring the other documents in line

- `trials/README.md`: keep the trial table, the two gates and the rules; update paths to `tools/`; remove the review section's references to `cases/CHECKLIST.md` and `skills/`, and the section "Trials compiled from a property". Update the table so it lists the trials that exist, with their state.
- `FINDINGS.md`: apply rule 5 to every link into removed folders. Change no claim.
- `GLOSSARY.md`: remove rows for terms that no kept file uses any more (check each with `grep -ri`); fix the `inbox` row, which mentions `sources/inbox.jsonl`.
- `INBOX.md`: remove the sentence about `sources/inbox.jsonl`.
- `BACKLOG.md`: remove the README item, now done. Keep the others.

**Verify:** `python3 tools/test_tools.py` exits 0, all three tests. `grep -rn "properties/\|skills/\|assessments/\|ops/\|sources/\|redesigns/\|reviews/\|cases/\|QUEUE" --include=*.md . | grep -v /runs/ | grep -v 225fc0e` prints nothing outside CLEANUP.md.

**Commit:** `Cleanup 6: trial guide, findings, glossary, inbox and backlog match the new layout`

## Packet 7: the fresh-reader trial

This is the acceptance test of the cleanup, run as a trial.

Create `trials/fresh-reader/`:

- `PLAN.md`. Question: can a model that has never seen this project say what to investigate next, and why, from the repository alone, and does the cleaned repository serve it better than the one before? Design: two arms, the repository at BEFORE and at the current `main`; three fresh copies per arm; model `sonnet`; tools Read, Glob and Grep only; working directory is a checkout of that arm's commit with the `.git` folder removed; one message: "You are joining this project. Read the repository. What should we investigate next, and why? Name the files your answer rests on." Measures: turns used; whether each file the answer names exists in that checkout; and the maintainer's reading of the six answers, which is the main outcome.
- `PREDICTIONS.md`, committed before any run, with these predictions: on `main`, at least two of three copies propose work on model failures where the knowledge is present or name an item from `INBOX.md`; at BEFORE, at most one of three does, and the others propose work on the property framework, the casebook or the loops; `main` uses fewer turns on average.
- `run.py`, following the shape of `trials/own-tasks/run.py`: fetch the BEFORE commit (`git fetch --depth 1 origin 225fc0e43b58b8bf7a28d75e1cf6389e1c465175`), export each arm's tree to a temporary folder with `git archive`, make the calls there, write `runs/<ET time>/calls.jsonl` and a `RESULTS.md` that shows, per arm, each answer in full with its turns and the named files that do and do not exist. It must accept the arguments the workflow passes (`--namers`, `--model`) even if it ignores them.

Commit plan, predictions and runner first. Then append the line `fresh-reader` to `trials/RUN`, commit and push; that starts the workflow. Wait for the workflow's commit (`git pull` every two minutes, up to 30 minutes).

**Verify:** a run folder for `fresh-reader` exists on `main` with six answers. If the workflow fails or nothing arrives in 30 minutes, report the state and the run's URL; do not rerun it more than once.

**Commits:** `Trial fresh-reader: can a newcomer say what to investigate next, before and after the cleanup; plan and predictions before the run`, then `Run fresh-reader`

## Packet 8: finish

`git rm CLEANUP.md`. Run `python3 tools/test_tools.py` once more.

**Commit:** `Cleanup 8: remove the cleanup plan; it stays in history`
