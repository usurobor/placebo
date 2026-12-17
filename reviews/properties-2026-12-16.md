# Properties run, 16 December 2026

Run started 10:17 PM Eastern. Three changes, three commits. The schema is untouched.

## Numbers

| | Before | After |
|---|---|---|
| Skills | 2 | 3 |
| Own properties | 7 | 10 |
| Shared properties | 1 | 1 |
| Schema lines | 42 | 42 |
| Reader-only properties | 3 | 4 |
| Texts not yet properties | 2 | 1 |
| Near-duplicates, shared too early, long | 0 | 0 |
| `ops/check.py` failures | 0 | 0 |

## Changes

1. **Text converted: case checklist** ([4d5cf9e](https://github.com/usurobor/placebo/commit/4d5cf9e)). `skills/case-checklist.json` has three properties: the verdict matches how much of the item the paper meets; a Partly names the missing part; every claim carries a locator (shared `located-claim`, now used by three skills). The misses come from the verification sections of R002, R005 and the checker's note on R005's C6. `check.py` now fails a verdict outside Reported, Partly and Not stated; all 108 rows pass. The 18 items stay in `cases/CHECKLIST.md`, so the planned first trial reads the same instrument.
2. **Reader only to script: "Reading and judgment sit in different sections"** ([281bc67](https://github.com/usurobor/placebo/commit/281bc67)). `check.py` fails a case whose sections 1 to 5 contain one of eight judgment phrases. It fails on the property's own miss and passes all six cases. Model step removed: the reader's first scan for explicit judgment phrases. The reader still reads for the judgment the phrases miss. A first try, a locator on every sentence with a strength word in section 3, flagged 10 lines across four cases and was dropped.
3. **One statement, one check: "recomputed and labelled as ours"** ([6121e1f](https://github.com/usurobor/placebo/commit/6121e1f)). Split in two. The second half had no check of its own; it is now a reader-only property, so the reader-only count rises by one.

## Next candidate

- **R005 C5** says Partly and names nothing missing. A script check for "A Partly names the missing part" fails on that one of 54 Partly rows. Once the row is corrected from the paper, the check can go in.
- **Trial reviewer** ([trials/README.md](../trials/README.md)) stays unconverted: no reviewer findings are recorded yet, so no property has a real miss and fix. Convert it after the first reviewed trial.

## Schema

No skill in use needed a field the schema lacks. No queue item.
