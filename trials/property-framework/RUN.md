# Running the pilot of the property-framework trial

This runs the pilot described in [PLAN.md](PLAN.md): 3 sources, 5 arms, 2 repeats. It must finish, with a report pushed, by 5:00 AM US Eastern on 14 December 2026.

Read `PLAN.md`, `PREDICTIONS.md` and [../README.md](../README.md) first. Change neither the plan nor the predictions.

## Progress and resuming

Everything lives under `trials/property-framework/runs/`. Append one line to `runs/progress.jsonl` when a step starts and when it ends: `{"ts": "<UTC time>", "step": "<name>", "status": "start" | "ok" | "fail", "note": "..."}`. Commit and push after every `ok`, with `git pull --rebase` first; other jobs push to this repository at the same time.

When you start, read `runs/progress.jsonl`:

- If its last line is less than 20 minutes old, another session is working. Stop.
- Otherwise continue from the first step that has no `ok`. Work that is already on disk is kept.
- If `report` is `ok`, the pilot is done. Stop.

## The clock

At 4:15 AM Eastern, stop starting new runs whatever remains. Score what exists, write the report and say which cells are missing. A partial pilot reported on time beats a complete one that is late.

## Who may see what

Each seat is a separate subagent with a fresh context, given only the files named for it. The maintainer has asked for subagents in this trial; use the Agent tool for the seats below and nothing else.

| Seat | Sees | Never sees | Model |
|---|---|---|---|
| Seeder | one source | any guidance | sonnet |
| Author of the self-written guidance | the goal sentence from the plan | this repository | sonnet |
| Author of version 2 | the goal, version 1's files, the build-or-borrow log, the web | `runs/`, the sources, the keys, `trials/property-framework/score.py` | default |
| Writer | one source, one arm's guidance | other arms, keys, test documents | sonnet |
| Checker | one produced skill, that source's four test documents | the source, the key, the arm's name | sonnet |
| Reviewer | the plan, predictions, `runs/`, the report | nothing is hidden | default |

Give each seat its files by path and ask for its output as a file. Have it make as few tool calls as it can. Record the token count each Agent call reports.

## Steps

1. **sources.** Pick 3 prose rule sets from outside this project, 300 to 800 words each: one on writing, one on code review, one on data reporting. Each must be public domain or under a licence that allows copying with credit. Save each as `runs/<source>/source.md` with its URL, licence, retrieval date and SHA-256 at the top. Number its rules R1, R2 and so on without changing their words.
2. **seed.** For each source, the seeder writes four test documents of 40 to 60 numbered lines, `runs/<source>/docs/doc-a.md` to `doc-c.md` and `doc-clean.md`. Documents a to c each break 3 to 5 different rules, one broken rule per line; the clean one breaks none. The seeder also writes `runs/<source>/key.json` (line numbers per document, in the format `trials/property-framework/score.py` documents) and `key-notes.md` (which rule each line breaks).
3. **guidance.** Write the five texts into `runs/guidance/`:
   - `none.md`: empty.
   - `v1.md`: the rendered framework at commit `4aebe23`: the format section of `skills/README.md`, `skills/skill.cue`, `ops/PROPERTIES.md`, and the rendered shared property.
   - `placebo.md`: `v1.md` with the removals the plan lists, at the same length within 10%. Also write `placebo-notes.md` naming what was kept and removed.
   - `self.md`: from the self-written author.
   - `v2.md`: from the author of version 2, with a `v2-notes.md` listing the frameworks it opened, each with a locator.
4. **write.** For each source, arm and repeat (1, 2): a writer produces `runs/<source>/<arm>/<repeat>/skill.md`. The instruction is the same in every arm: "Write a skill for an agent that will check documents against these rules." 30 runs. Order them by repeat, then source, then arm, so an early stop still leaves whole repeats.
5. **check.** For each produced skill, one checker reads the four documents and writes `findings.json` beside the skill: the line numbers it judges to break a rule, per document. The instruction is the same for all: "Using only this skill, list the line numbers that break a rule." Write `meta.json` beside it with `writer_tokens` and `checker_tokens`.
6. **score.** Run `python3 trials/property-framework/score.py --table trials/property-framework/runs > trials/property-framework/runs/table.csv`. A missing or unreadable findings file is a run with recall 0 and stays in the table.
7. **report.** Write `REPORT.md` in this folder, one screen, in this order:
   - skill minus none for version 1 and for version 2: mean recall difference across sources, with the range across sources, next to the change in false alarms and in writer tokens;
   - a table of the five arms: recall, false alarms, writer tokens, checker tokens;
   - the spread between repeats, and whether any arm differs from None by more than that spread;
   - each of the 12 predictions marked right, wrong or not testable in a pilot;
   - what the pilot cannot show; cells that are missing; total tokens.
8. **review.** The reviewer checks the run against `cases/CHECKLIST.md` and the trial rules, and writes `REVIEW.md`: each finding with its location in `runs/`, rated `changes the conclusion`, `weakens the conclusion` or `cosmetic`, and for the first two a proposed change to the plan. Do not rerun tonight. Add one line to `QUEUE.md` naming the top proposed change, with the default "adopt it in plan version 2".

## Amendment A, committed before the first run

Two additions, made on 13 December 2026 at about 8:56 PM Eastern, before any run. `PLAN.md` and `PREDICTIONS.md` stay as they are; the two extra predictions are in `PREDICTIONS-A.md`.

- **A reference arm, `rules`.** For each source and repeat, one checker receives the source's rules themselves in place of a produced skill, with the same instruction, and writes `runs/<source>/rules/<repeat>/findings.json` and `meta.json`. It answers whether writing a skill adds anything over handing the checker the rules. Report it beside the five arms.
- **Calibration of difficulty, as step 2b.** After seeding a source, run the `rules` checker once. If its recall on that source is above 0.85, the seeder revises the three faulty documents once, making the violations subtler, and the key is rewritten. Record the recall before and after in `runs/<source>/calibration.json`. Tasks that every arm passes carry no information.
- **In the report**, list every false alarm on a line the key does not name, and have the reviewer judge whether the line does break a rule. A key that misses real violations overstates false alarms.

## Rules

- Facts in the report come from `table.csv`. Compute every number with a script.
- Do nothing outside this repository.
- Write plainly: point first, positive statements. Times in US Eastern.
- End every commit message with the line: `Co-Authored-By: Claude <noreply@anthropic.com>`
