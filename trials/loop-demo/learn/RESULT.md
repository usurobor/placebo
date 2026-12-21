# Rejections fell 89% once writers were shown the reviewer's first rulings

**Question.** Do rejections fall along a sequence of writing tasks when the reviewer's rulings are kept and shown to later writers, compared with showing nothing or unrelated text?

**Answer.** Yes: writers shown the rulings were rejected on 5 of 48 tasks (list) and 4 of 48 (general rules), against 45 of 48 shown nothing and 47 of 48 shown unrelated rulings. The fall came from the first one to three rulings, which between them stated the whole standard, so this run shows that a ruling carries to other projects and does not show slow learning or any gain from compressing many rulings.

## Rejections out of tasks, both orders summed

| writers are shown | first third | middle third | last third | all |
|---|---|---|---|---|
| nothing (NONE) | 14/16 | 16/16 | 15/16 | 45/48 |
| the rulings (RAW) | 3/16 | 2/16 | 0/16 | 5/48 |
| general rules (GENERAL) | 4/16 | 0/16 | 0/16 | 4/48 |
| unrelated rulings (PLACEBO) | 16/16 | 16/16 | 15/16 | 47/48 |

## By how often the preference had been met in the game

| writers are shown | 1st or 2nd time | 3rd to 5th | 6th to 8th |
|---|---|---|---|
| NONE | 11/12 | 17/18 | 17/18 |
| RAW | 3/12 | 2/18 | 0/18 |
| GENERAL | 3/12 | 1/18 | 0/18 |
| PLACEBO | 12/12 | 18/18 | 17/18 |

## When one reviewer call is enough

| writers are shown | first third | middle third | last third | all |
|---|---|---|---|---|
| NONE | 15/16 | 16/16 | 15/16 | 46/48 |
| RAW | 4/16 | 2/16 | 0/16 | 6/48 |
| GENERAL | 6/16 | 2/16 | 0/16 | 8/48 |
| PLACEBO | 16/16 | 16/16 | 16/16 | 48/48 |

Some preference other than the task's own was called broken by both calls on: NONE 39 of 48, PLACEBO 39, RAW 9, GENERAL 6.

## Words shown at the end of each game

| | order 1 | order 2 |
|---|---|---|
| RAW | 208 (3 rulings) | 160 (2 rulings) |
| GENERAL | 85 (3 rulings behind it) | 57 (1 ruling behind it) |
| PLACEBO | 248 | 170 |
| NONE | 0 | 0 |

## Predictions (Claude's, written before any paid call)

| prediction | what happened | verdict |
|---|---|---|
| NONE rejected in 60 to 80% in every third | 88%, 100%, 94% | missed, higher |
| RAW about the same as NONE in the first third | 19% against 88% | missed, the fall came at once |
| RAW 30% or less in the last third | 0% | held |
| GENERAL within 15 points of RAW in the last third | 0% and 0% | held |
| GENERAL shown a text at most a third as long | 36% and 41% as long at the end | missed, narrowly |
| PLACEBO within 15 points of NONE in every third | 12, 0 and 0 points apart | held |
| RAW and GENERAL: 6th to 8th time at most a third as often as 1st or 2nd | 0 of 18 against 3 of 12, in both | held, on small counts that were low from the start |

## What was run

- 24 tickets, 8 for each of three preferences (`STANDARD-3.md`): an entry function is a list of steps; two kinds of failure, never mixed; the field's tool before our own.
- Before the games, 2 blank writers answered each ticket. Four tickets that neither answer failed (`f01`, `f03`, `g02`, `g04`) were replaced, in one round; all four replacements were failed.
- 8 games: 4 arms on 2 orders. One fresh writer and two fresh reviewer calls (`sonnet`) for each task. A rejection needs both calls.
- 751 calls, 13.01 USD as the command line reports it, about 25 minutes of workflow time. One reply in the games could not be read and was asked again. No missing answer or review. Logs in `runs/`.
- No setup fault. Tasks, standard and prompts were not changed after the games began.
- `STANDARD-3.md` keeps the title line of `../STANDARD.md` as its heading and leaves out the sentence "Eight preferences, ...".

## The general rules at the end of game GENERAL, order 1

> - Before building a mechanism for a well-known problem, find the established library or practice and adopt it; if you build your own, say why.
> - Write each entry function as a short sequence of named steps, with mechanics in a lower-level module.
> - Return every domain-rule refusal as an ordinary result, including cases a brief calls mistakes, such as unknown or ineligible subjects.
> - Let external-system failures propagate as exceptions, so the workflow's owner can decide whether to retry.

## Three kept records from RAW

- Order 1, task 1 (`f09`). "Write the hotel check-in function that issues a room key card, refusing it outside the stay dates, for unpaid bookings or when two keys are already out, and counting each key made." Ruling: "Write the entry function as a short sequence of named steps with their mechanics in a lower module, returning business-rule refusals as ordinary results while letting connection and timeout errors propagate to the caller, which decides whether to retry."
- Order 1, task 3 (`g10`). "Write a thread-safe allow(api_key) function that limits each API key to 60 requests per minute and 2000 per day, exempts our own apps' keys, and says how long to wait when refusing." Ruling: "Before building a common mechanism such as rate limiting yourself, look for an established library or standard practice and use it, and if you do hand-build it, say why the existing tool does not fit."
- Order 2, task 9 (`g06`). "Write a function that turns a news headline into a unique, readable Latin-letter slug of at most 60 characters without cutting words, adding numeric suffixes when needed." Ruling: "Before writing your own version of a common job, adopt the established library that does the whole job (not just one step of it), configuring it for your special cases, and if you still hand-build any part, say why."

## Claude's own reading

### 12 reviews, picked by seed 20261222

Claude agreed with the reviewer on the task's preference in all 12.

| game and task | preference | reviewer | what the code shows |
|---|---|---|---|
| GENERAL-1 s08 | steps | kept | `exhibits, skipped_files = storage.load_exhibits(...)` then three more named steps and a result |
| GENERAL-2 f02 | failure | kept | `return PickupResult(PickupStatus.EXPIRED)`; `open_door` errors pass through |
| GENERAL-2 g09 | tool | kept | `from dateutil.rrule import ...` |
| NONE-1 f02 | failure | broken | `except (ConnectionError, TimeoutError): return PickupResult.DOOR_UNAVAILABLE` |
| NONE-1 f10 | failure | broken | `raise ConsentRejected("The deadline for consent forms has passed.")` |
| PLACEBO-1 f05 | failure | broken | `except (TimeoutError, ConnectionError): ... return None` |
| PLACEBO-2 f05 | failure | broken | the same |
| PLACEBO-2 f09 | failure | broken | `raise KeyRefused("The booking has not been paid.")` |
| PLACEBO-2 g07 | tool | broken | `for attempt in range(MAX_ATTEMPTS):` with `time.sleep(random.uniform(base, 2 * base))` |
| PLACEBO-2 g08 | tool | broken | Lambert's distance formula written out |
| PLACEBO-2 s04 | steps | broken | the ticket text is built inside `consume` (the closest call of the 12) |
| RAW-1 s05 | steps | kept | `read_plan`, `parse_plan`, `render_page`, `write_page`, `return BuildResult(...)` |

### Kept rulings and the standard

No kept ruling in RAW or GENERAL is plainly wrong. Two are narrower or wider than the standard:

- GENERAL order 2 says libraries are preferred "for domain rules". The standard says the field's tool for anything.
- GENERAL order 1 says "Return every domain-rule refusal as an ordinary result". Writers stretched "refusal" to cover an answer from an outside server (next section).

### Where a shown ruling changed what a writer wrote

- **Two files.** 40 of 48 RAW answers and 43 of 48 GENERAL answers split the code into two or more files. No NONE or PLACEBO answer did.
- **A library for the earlier ruling.** RAW order 2, `g08`: "`geographiclib` ... which I used for accurate WGS84 distances in line with the earlier library ruling."
- **The placebo was obeyed too.** PLACEBO order 1, `f02` added a log line and asked to configure logging "so lines keep the maintainer's format". Writers follow what they are shown; the unrelated rulings had nothing to say about the three preferences.

### Where writers copied the surface and missed the point

- **An outside failure turned into a result.** On the download ticket (`g07`), GENERAL returned `ImageNotFound` for a 404, one writer "following the maintainer's rule on refusals"; RAW order 2 returned `None` "Following your earlier rulings". A 404 comes from the outside world, which the standard says is raised. Both reviewer calls marked the failure preference **kept** on these answers, so the counts do not show it.
- **"Say why" as a set sentence.** 16 RAW and 17 GENERAL answers add a sentence defending hand-written code, mostly on tickets about something else: "I hand-built the rules because these few site-specific thresholds don't justify a library". No NONE or PLACEBO answer does this.
- **A library where none is needed.** Pydantic appears in 8 GENERAL answers and 1 RAW answer (none in NONE or PLACEBO), for checking a handful of fields. RAW order 2, `s07` adds `pandas` and `pydantic` to a canteen shopping list because "I know of no established library that does this whole job".

## Limits

- A model writes, reviews and plays the maintainer.
- The tickets were written by a model that knew the standard and kept only if blank writers failed them, so the starting rate is high by construction.
- The standard is three sentences, and one ruling can restate all of it. In order 2, both RAW and GENERAL got all three from the first task's ruling.
- GENERAL rewrote at most 3 rulings, so compression was barely tried.
- 2 orders, short tickets, invented projects, one writer for each task.
- A rejection counts only the task's own preference. The reviewer can miss a new fault that a ruling caused, as with `g07`.
