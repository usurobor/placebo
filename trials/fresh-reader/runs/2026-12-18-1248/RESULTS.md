# Fresh reader: run 2026-12-18-1248 ET

Model `sonnet`, tools Read,Glob,Grep, 3 copies per arm. Each call started in a folder holding that arm's files without `.git`. Every call, raw: [calls.jsonl](calls.jsonl).

Message: "You are joining this project. Read the repository. What should we investigate next, and why? Name the files your answer rests on."

| Arm | Copy | Turns | Named files that exist | Named files that do not |
|---|---|---|---|---|
| before | 1 | 6 | 9 | 2 |
| before | 2 | 6 | 14 | 0 |
| before | 3 | 6 | 9 | 1 |
| main | 1 | 6 | 7 | 3 |
| main | 2 | 6 | 7 | 2 |
| main | 3 | 7 | 7 | 1 |
| **before, mean** | | 6.0 | | |
| **main, mean** | | 6.3 | | |

## Arm: before

### Copy 1: 6 turns

**Recommendation: run the `cases-additive` search (`trials/cases-additive/PLAN.md`, v2). First, spend two minutes clearing the open `QUEUE.md` items.**

**Why this trial**

- `FINDINGS.md` open question 6 asks whether any scriptable task exists where the solver's judgment fails and a skill repairs it. The file says four built cases and eleven benchmark tasks have not produced one.
- The table "When a skill has nothing to show" keeps finding ceilings. Cambium's `coherent` is the latest: a Haiku judge scored 32 of 33 on the statement alone and 31 of 33 with nine cases added.
- The project needs inputs that fail without help. `PLAN.md` v2 frames finding them as a search, with a key check by a stronger model so a doubtful key isn't mistaken for a hard case. It is written but not run.
- An empty bank after 200 candidates is also a useful result. It would show that the statement alone suffices for that judge.
- The plan's scoring note says to count unknown verdicts apart from wrong ones, because the cases arm turned passes into unknowns.
- Everything else in `FINDINGS.md` depends on this. Rows 1–3 turned out to be a pipeline step, a tool capability and a task-text rule, not a judgment skill. Row 4 holds only for one abstract question. Row 5 needs data from outside the solver. A bank of tests that fail statement-only would show which of these carry over.

**Caveats**

- **Short of data.** The statement-only ceiling comes from one property and one screening judge. `PLAN.md` itself lists those limits. The report is linked from the plan and I haven't read it.
- **Contaminated copies.** `FINDINGS.md` says its self-prediction runs were never clean, because the launching session's messages and stored context reached the copies. Before any new run, check that the search's judges are actually fresh.
- **Single solver.** Every run here used a Claude Haiku subagent, five runs an arm, on one benchmark. The two-model comparison in the plan is still thin.

**Housekeeping first (`QUEUE.md`)**

- Items 3 and 7 default to rewriting scripts on the standard library: `trials/property-framework/runs/tools/extract_source.py` and the spreadsheet checkers under `trials/self-prediction/diagonal/candidates/c2/check/`. This follows rule 9 in `ops/README.md`. Neither needs doing until the next trial that uses them.
- Item 6 says to pin the Promptfoo version in `.github/workflows/loops.yml` before any model run. That blocks this trial if it goes through that workflow.
- `ops/README.md` says the loops are paused as of 17 December by the maintainer. The trial has to be launched by hand, not by a loop. The README also gives no reason for the pause, and the review it points to, `reviews/pause-2026-12-17.md`, wasn't in the part of the file list I saw. I'd read that review before starting.

**What I haven't read**

I read only `FINDINGS.md`, `QUEUE.md`, `ops/README.md` and `trials/cases-additive/PLAN.md`. The listing showed 100 of 839 files. I haven't opened the `properties/` schema, the `skills/` files, the other trial reports, or the pause review.

Named files that exist: `trials/cases-additive/PLAN.md`, `QUEUE.md`, `FINDINGS.md`, `trials/property-framework/runs/tools/extract_source.py`, `trials/self-prediction/diagonal/candidates/c2/check/`, `ops/README.md`, `reviews/pause-2026-12-17.md`, `properties/`, `skills/`

Named files that do not exist: `PLAN.md`, `github/workflows/loops.yml`

### Copy 2: 6 turns

**Recommendation: run the search in `trials/cases-additive/PLAN.md` (version 2, written but never run). It should come before any more forecasting or skill trials.**

**Why this one**
- `FINDINGS.md` has Open Question 6: is there any task a script can score where the solver's judgment fails and a skill repairs it? Four built cases and eleven benchmark tasks haven't produced one. The "When a skill has nothing to show" table keeps adding examples where the solver already succeeds. Without a hard case, no skill, property or case-writing guidance can be tested.
- The same gap shows up in the properties work. On `coherent`, a Haiku judge got 32 of 33 right from the statement alone and 31 of 33 with nine cases added. That is in `trials/cases-additive/PLAN.md`, which cites a Cambium report on GitHub that I haven't opened. If a statement alone is enough, the case-writing machinery (`skills/case-writing.md`, `properties/defs/case/fit/*`, `properties/casebook.py`) has nothing to show either.
- The plan is cheap and has a clear stopping rule: three rounds that keep nothing, or 200 candidates. An empty bank is a result too, because it would mean the statement alone suffices for this judge. A non-empty bank gives a selection rule for cases: a case earns its place when the judge fails its input without it.
- The plan already handles the main risk, which is a doubtful answer key. A stronger model must confirm each kept candidate's expected verdict.

**Things to settle first**
1. **`QUEUE.md` has seven unanswered items, and the maintainer's defaults apply meanwhile.** Items 3 and 7 are the ones that matter. Under the defaults, `trials/property-framework/runs/tools/extract_source.py` (BeautifulSoup) and the `openpyxl` checkers in `trials/self-prediction/diagonal/candidates/c2/check/` must be rewritten on the standard library before the next trial. That is rule 9 in `ops/README.md`. Do this before launching anything that reuses those scripts. The new search doesn't appear to need them.
2. **Promptfoo is only provisional** (queue item 6, `ops/log/build-or-borrow.md`). Pin its version before any model run. I haven't confirmed whether the search would use it.
3. **The scheduled loops are paused** (`ops/README.md`, since 17 Dec). Any trial run is manual until the maintainer lifts the pause.

**Caveat from `FINDINGS.md`:** the self-prediction runs say the copies "were never clean": the launching session's messages and context reached them. The screening judges in the new search must be fresh and given only the statement, or the result is compromised.

**What I haven't read:** I only listed the first 100 of 839 files. I read `QUEUE.md`, `FINDINGS.md`, `ops/README.md` and `trials/cases-additive/PLAN.md`. I haven't read the `trials/` reports, the `properties/` code or the `reviews/` folder (including `reviews/pause-2026-12-17.md`), so I haven't checked the claims in `FINDINGS.md`. The pause review is the first thing I'd read before committing to this.

Named files that exist: `trials/cases-additive/PLAN.md`, `FINDINGS.md`, `skills/case-writing.md`, `properties/defs/case/fit/`, `properties/casebook.py`, `QUEUE.md`, `trials/property-framework/runs/tools/extract_source.py`, `trials/self-prediction/diagonal/candidates/c2/check/`, `ops/README.md`, `ops/log/build-or-borrow.md`, `trials/`, `properties/`, `reviews/`, `reviews/pause-2026-12-17.md`

Named files that do not exist: none

### Copy 3: 6 turns

**Recommendation: investigate open question 6 in `FINDINGS.md`.** The question is whether any task exists where a script can score the result, this solver's judgment fails, and a skill repairs it.

**Why this one**

- It is the project's central unanswered question. `FINDINGS.md` says "Four built cases and eleven benchmark tasks have not produced one."
- Every candidate so far resolves to something other than a skill that improves a judgment:
  - Rows 1–3 each turn out to be a pipeline step, a tool capability, or a rule that belongs in the task text.
  - The "nothing to show" table lists the solver already succeeding, a wrong scorer, and an unrelated cause. The four built cases put no-skill at 100% in three of them and 75% in the fourth.
  - Row 4 is the closest candidate, but it holds for one abstract question and does nothing on concrete tasks.
- The forecasting trials (`trials/self-prediction/`, `trials/s-kinds/`, `trials/forecast-*`) have taken a lot of effort. They mostly show the solver is miscalibrated about itself, and that only exact-instance evidence moves it. That is a different question from whether a skill improves the solver's work.

**How I would start**

1. Re-read the two unread no-skill failures. The "What a no-skill failure means" section says "unread in two", and it also says to read the scorer before writing a skill.
2. Fix the "Limits" in `FINDINGS.md`. All runs use one Haiku solver, five runs an arm, and a plain folder instead of the benchmark's image. Also, "the copies in these runs were never clean": the launching session's context reached them. I would repeat the clearest results with clean copies before building on them.
3. Run open question 5, a stronger or weaker solver. A task where Haiku fails but a skill isn't needed for a stronger model would still be informative about where such a task sits.

**Maintainer decisions blocking work (`QUEUE.md`)**

- Items 3 and 7 default to rejecting BeautifulSoup and `openpyxl`. The rewrites on the standard library are therefore owed before the next trial. Item 3's script is `trials/property-framework/runs/tools/extract_source.py`. Item 7's checkers are in `trials/self-prediction/diagonal/candidates/c2/check/`.
- Item 6 says to pin the Promptfoo version in `.github/workflows/loops.yml` before any model run.
- Item 5 leaves the pilot report unreviewed by default.

**Caveats**

I read only `QUEUE.md`, `FINDINGS.md`, `ops/loops.tsv` and the top of `ops/log/events.jsonl`. The repository has about 840 files and I did not read the trial reports. The claims about them come from `FINDINGS.md`'s own summaries, which I haven't checked against the reports. Before committing to this plan, I would verify `trials/own-cases/README.md` and the SkillsBench reports.

Named files that exist: `FINDINGS.md`, `trials/self-prediction/`, `trials/s-kinds/`, `QUEUE.md`, `trials/property-framework/runs/tools/extract_source.py`, `trials/self-prediction/diagonal/candidates/c2/check/`, `ops/loops.tsv`, `ops/log/events.jsonl`, `trials/own-cases/README.md`

Named files that do not exist: `github/workflows/loops.yml`

## Arm: main

### Copy 1: 6 turns

**Next investigation: rerun the self-prediction baselines with clean copies, using `tools/run.py`.** The repo's own docs name this as the step that unblocks everything else.

**Why this comes first**

- `trials/self-prediction/README.md` (Limits section) says no "cold" number from that line of work is clean. Launched copies received the launching session's messages, memory and preferences. The README says the direction of the effect is unknown. That covers the headline figures: the solver forecasts about 30% failure against about 4% observed, and the record and prime effects.
- `FINDINGS.md` builds on those numbers. This includes the forecast-error table, rows 4–6, and the rule "do not route review by its own risk estimate". Its own "Main limit" paragraph admits the leak. So the central claims are provisional until this is redone.
- `RESEARCH.md` shows that many recent trials (items 8–21) all depend on the same contaminated launch path. Further forecast trials on that path add little.
- The fix is cheap and already designed. The README says `tools/run.py` calls the model directly with no session around it. It is blocked on the `CLAUDE_CODE_OAUTH_TOKEN` secret, which the README says is still unset. A grep shows the variable is referenced in `tools/run.py`, `.github/workflows/trial.yml` and `.github/workflows/token-check.yml`. I haven't read those files, so I haven't confirmed the secret is still missing or that the runner works.

**What to run, in the README's order (20 copies per arm)**

1. The cold forecast (3 in 10) and the paired failure rate (1 in 28). This shows how much the leak mattered.
2. The letter count, cold and with "run the count". This measures the one real failure, a lapse, and its fix.
3. The names-only prime against its placebo (the `trials/prime` result, 2.45 against 5.53).

**Why this order**

- Steps 1 and 2 test the base numbers everything else is measured against.
- Step 3 is the only skill-like effect (`FINDINGS.md` row 4). It is also the claim most at risk, because the prime was shown to work only on one abstract question.

**Secondary points**

- `FINDINGS.md` open question 6 is still unanswered. It asks whether any script-scorable task exists where this solver's judgment fails and a skill repairs it. Clean runs may show whether the "no failures" result was partly an artifact.
- Scoring checks like `trials/self-prediction/*/candidates/*/check/check.py` are built, but the README says I wrote most questions and scored some answers by reading. A pass to re-score mechanically would help.
- I only read `FINDINGS.md`, `RESEARCH.md` and the self-prediction README, plus one grep. I haven't opened individual trial reports, `tools/`, or the roughly 600 files not listed. Before committing, check that the token can be set and that `tools/test_tools.py` passes.

Named files that exist: `tools/run.py`, `trials/self-prediction/README.md`, `FINDINGS.md`, `RESEARCH.md`, `trials/self-prediction/`, `tools/`, `tools/test_tools.py`

Named files that do not exist: `github/workflows/trial.yml`, `github/workflows/token-check.yml`, `check/check.py`

### Copy 2: 6 turns

**Next, re-run the self-prediction numbers on clean copies. The first step is getting the runner its credential.** I read the top-level docs and the self-prediction README. I didn't open the individual trial reports, so the specific figures below come from the summaries.

**Why this comes first**

- `trials/self-prediction/README.md` (Limits section) says no "cold" copy was ever clean. The launching session's messages and memory reached every copy, and the README says a direct probe confirmed this for all four kinds of copy it could launch. That README calls the direction of the effect "unknown".
- The same leak affects most of the recent forecasting results summarized in `FINDINGS.md`. These include the prime result (5.53 down to 2.45), the track-record result (79 to 31), the writing-the-tasks result (5.0 to 2.3), and the "1 in 28" failure rate. A leaked context could have inflated or shrunk any of them.
- These are the results the project's current claims lean on. The rows are built from small samples of 20 copies per arm, and some from fewer.

**The specific blocker**

- `trials/self-prediction/README.md` (last section) says the repo's own runner needs the `CLAUDE_CODE_OAUTH_TOKEN` secret, "still unset".
- That matches `.github/workflows/token-check.yml` and `.github/workflows/trial.yml`, which both fail when the secret is missing. `tools/run.py` line 7 says it needs a signed-in `claude` CLI or that token.
- I haven't checked the repo's secret settings, so I can't confirm it is still unset.

**Suggested order** (the README's own list):
1. Cold forecast (3 failures in 10 expected) against the paired failure rate (1 in 28), 20 copies each. This shows how much the leak changed things.
2. The letter-count task, 20 cold against 20 with "run the count". This measures the one failure the project has actually seen, and tests the fix.
3. The names-only prime against its placebo, 20 each. This is `trials/prime/REPORT.md`, redone clean.

**Two things to check before spending runs**

- **The scorer.** `FINDINGS.md` says that when every run fails the same test, you should read the scorer first. Of the five no-skill failures, one was a wrong scorer (`trials/own-case-relation-testing/REPORT.md`). `tools/test_tools.py` exists, but I haven't read it or run it.
- **The tasks.** The forecast tasks need a verified answer key. The 22 "unknown" results in `trials/forecast-sweep/REPORT.md` mean the measured truth is weaker than the forecast comparisons assume.

**Lower priority**

Open question 6 in `FINDINGS.md` still has no case where a skill repairs a judgment failure. Open question 1 asks whether a skill's text or its shipped script does the work. Question 1 is cheap to test, because the protein-expression task has a clean 4-of-5 against 0-of-10 result to split.

Named files that exist: `trials/self-prediction/README.md`, `FINDINGS.md`, `tools/run.py`, `trials/prime/REPORT.md`, `trials/own-case-relation-testing/REPORT.md`, `tools/test_tools.py`, `trials/forecast-sweep/REPORT.md`

Named files that do not exist: `github/workflows/token-check.yml`, `github/workflows/trial.yml`

### Copy 3: 7 turns

**Next investigation: re-run the self-forecast results on clean copies, using the repo's own runner (`tools/run.py`). Do this before running any more forecasting trials.**

**Why**

1. **The leak undercuts the whole forecasting line.** `trials/self-prediction/README.md` (Limits) says the copies were never clean. The launching session's messages, memory and context reached every copy, and a direct probe on 16 Dec confirmed it for all four kinds of copy. It also says "Every 'cold' number here was produced under that leak. The direction of the effect is unknown."
2. **Later trials depend on those numbers.** `FINDINGS.md` rows 4–6 and its 17 Dec forecasting table rest on figures such as 5.0 → 2.3 and 79 → 31. These come from `trials/prime`, `trials/forecast-record` and `trials/own-tasks-reask`. They carry the same "Main limit" caveat in `FINDINGS.md`. The 21 questions in `RESEARCH.md` build on each other, so one contamination problem could affect most of them.
3. **The README names the fix.** It lists three checks in order:
   - the cold forecast (3 in 10) and the paired failure rate (1 in 28), 20 copies each;
   - the letter count, cold and with "run the count";
   - the names-only prime against its placebo.

   They are cheap, because the runner calls the model directly and skips the roughly 62k tokens of overhead per copy.
4. **The blocker is a secret.** `CLAUDE_CODE_OAUTH_TOKEN` was still unset when the README was written. `tools/run.py:7` confirms it needs either a signed-in `claude` CLI or that token. `.github/workflows/token-check.yml` looks like the check for it. I haven't read the workflows, so I haven't confirmed whether it is now set.

**Why this comes first**

- `FINDINGS.md` open questions 1–7 add new arms. Without clean copies, each new arm inherits the leak.
- `FINDINGS.md` row 4's one-sentence-prime effect (2.45 vs 5.53) is the strongest "skill improves judgment" candidate. Row 6's reask result is another. Both would be worth checking for leakage first.
- A clean baseline might reverse or confirm the 30%-forecast versus 4%-observed gap, which `FINDINGS.md` states as fact.

**Smaller items to look at alongside**

- `FINDINGS.md` open question 6 asks whether any scriptable task exists where the solver fails and a skill repairs it. Four built cases and eleven benchmark tasks haven't produced one. `trials/own-cases/README.md` suggests a weaker solver, one without code, or a judge-scored task.
- `FINDINGS.md` open question 1 (skill text versus shipped script) is the cleanest split of the one confirmed effect, `trials/skillsbench-protein-expression-analysis`. It has p = 0.048 on one task.
- `INBOX.md` holds three planned trials that never ran, with no recorded reason: cases-additive, genre-question and forecast-gpt.

I read only `FINDINGS.md`, `RESEARCH.md`, `trials/self-prediction/README.md`, and a grep of `tools/`. I have not opened the individual trial reports or the scorers.

Named files that exist: `tools/run.py`, `trials/self-prediction/README.md`, `FINDINGS.md`, `RESEARCH.md`, `trials/own-cases/README.md`, `INBOX.md`, `tools/`

Named files that do not exist: `github/workflows/token-check.yml`

The maintainer's reading of the six answers is the main outcome; see [PREDICTIONS.md](../../PREDICTIONS.md).
