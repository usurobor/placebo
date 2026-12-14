# Harvest

Find studies worth a case, record every decision, and write at most one new case per run.

## Steps by kind

| Step | Kind | Why a model |
|---|---|---|
| Pull new items from the feeds | script | |
| Triage each new item from its abstract | model | Relevance to "what enters" is a judgment on meaning |
| Fetch the chosen file and hash it | script | |
| Read the paper and write the case | model | Reading comprehension and summary |
| Independent check against the file | model | Reading comprehension, by a second reader |
| Format check and recomputed rates | script | |
| Log each step | script | |

## 1. Read the state

Read `cases/README.md`, `cases/CHECKLIST.md`, `sources/SOURCES.md`, `cases/CANDIDATES.md` and the newest case as the format example. Run `python3 ops/check.py`; on failure, fix that first and stop.

Then run `python3 ops/state.py next`. It answers one of three things:

- `resume ITEM at STEP`: an earlier run stopped partway. Skip the search and continue that item at that step. A draft from the earlier run is in `cases/_drafts/ITEM/`.
- `wait`: another run is working. Stop.
- `new`: go on to the search. Items it lists as stuck already sit in `QUEUE.md`; leave them.

## Logging

The item name is the case folder name, such as `R004-short-name`. Around each of the four steps of section 4 (`fetch`, `draft`, `check`, `publish`) write two events and commit and push after each `ok`:

    python3 ops/state.py event ITEM STEP start
    python3 ops/state.py event ITEM STEP ok "one line: the hash, the count of findings, the commit"
    python3 ops/state.py event ITEM STEP fail "one line: what went wrong"

The log in `ops/log/events.jsonl` is the only record of progress. A step counts as done only when its `ok` event is pushed. After three failed attempts at one step the item is stuck: add one line to `QUEUE.md` and stop.

## 2. Triage the inbox

The `pull` loop has already fetched new items from the feeds in `sources/feeds.tsv` into `sources/inbox.jsonl`. No searching is needed.

Run `python3 ops/pull.py pending`. It prints each untriaged item with its title and abstract. Judge each from the title and abstract alone, against "What enters" in `cases/README.md`: a study that compares agent or model performance with and without added context (a skill, an instruction file, a prompt, a checklist) on tasks with a scorer.

Prefer, in this order:

1. Work that needs a judge: writing, summarising, reviewing, analysis, decks. The casebook has none yet.
2. Studies that release run-level data.
3. Studies with a placebo arm, repeats, or a preregistration.

## 3. Record every verdict

- Append one line per item to `sources/triage.jsonl`: `{"id": "arXiv:...", "verdict": "take" | "watch" | "skip", "reason": "one short line"}`. Every pending item gets a line, so it is never judged twice.
- For each `take` and `watch`, also add a row to `cases/CANDIDATES.md`: date, study with its URL, the work the agent did, how it was scored, verdict and reason.
- Commit and push.

If the inbox is empty and the last pull is more than two days old, note it in `QUEUE.md` and stop: the pull loop is broken.

## 4. Take one

Pick the best `take` that has no case yet. If none, stop here.

1. Get the PDF. If the shell can reach the URL, download it with `curl -fsSL` into a folder outside the repository and compute its SHA-256. If the host is blocked, add the URL to `sources/urls.txt`, commit and push; the `fetch-sources` workflow delivers the file on branch `sources-tmp` within a minute or two, and `git fetch origin sources-tmp` brings it in. Check it against `SHA256SUMS`.
2. Read the whole file. Extract text with `pdftotext -layout`; confirm tables against the pages. The PDF never enters a commit.
3. Read [skills/case-writing.md](../skills/case-writing.md); the case must have each property it lists. Write the draft as `cases/_drafts/RNNN-short-name/CASE.md` and commit it, so a crash keeps it. Use the format of the newest case, with every fact carrying a section or table number. Record what the paper does not state as "not stated". Mark lines that rest on your own arithmetic.
4. Where the paper prints counts per arm, add `rows.csv`.
5. Add the case's row to both tables of `sources/SOURCES.md` and to `cases/README.md`.
6. Have an independent subagent, given only the case file, the checklist and the PDF, check every factual line and report discrepancies without editing. The maintainer requires this check for every case. Recompute anything it reports before adding it.
7. Apply the findings and write section 7. Move the folder from `cases/_drafts/` to `cases/`.
8. If you used `sources/urls.txt`, empty it (keep the comment lines) so the workflow deletes the temporary branch.
9. Run `python3 ops/check.py`. Commit and push.

## 5. Limits

- One case per run.
- If the file cannot be fetched or read, set the candidate to `watch` with the reason and stop.
- If the checker finds an error of substance that you cannot resolve from the file, leave the case uncommitted and add one line to `QUEUE.md`.
