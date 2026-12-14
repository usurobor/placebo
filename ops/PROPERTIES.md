# Properties

Keep the skills expressed as clean, shared, checkable properties, and keep the schema as small as the skills in use allow.

This loop changes things only when something in use calls for it. A run that finds nothing to change says so and stops.

## Steps by kind

| Step | Kind | Why a model |
|---|---|---|
| Count skills, properties, shared uses, near-duplicates, reader-only checks, texts not yet converted | script | |
| Convert one instruction text into properties | model | Restating prose rules as single checkable statements |
| Judge whether two flagged statements are one property | model | Same meaning in different words |
| Turn a reader check into a script check | model | Writing the script; the check then runs without a model |
| Propose a schema change | model | Deciding what a real skill could not express |

## 1. Read the facts

Run `python3 ops/properties_report.py` and `python3 ops/check.py`. Read `skills/README.md`, `skills/skill.cue` and the build-or-borrow lessons on the maintainer's earlier schema and language.

## 2. Refactor one text to properties

If the report lists a text as "not yet properties", convert one. Take properties from the text and from real errors recorded in the cases' verification sections; use a real miss and its fix for each. Runbooks stay as ordered steps and point to skills. Follow `skills/case-writing.json` as the example. One text per run.

## 3. Keep the decomposition clean

Act on the report, at most one change of each kind per run:

- **Candidate to share.** If two statements are one property, move it to `skills/properties/` and have both skills use it.
- **Shared too early.** A shared property with one user goes back into that skill.
- **Reader only.** Pick the property that runs most often and write its script check, in `ops/check.py` or a small script. Record the model step it removes.
- **Long.** A skill with more than seven properties is split by the work product each part describes.
- **One statement, one check.** A property whose statement holds two claims joined by "and" is split.

## 4. Propose schema changes; never make them

A schema changes only with the maintainer's explicit agreement ([rule 13](README.md)). When a skill in use could not be expressed, or a field is unused, write one item in `QUEUE.md`: which skill, what it needed, why existing fields could not carry it, and the smallest change that covers it. Leave every `.cue` file as it is. The schema's line count goes in the report.

## 5. Report

Append to `reviews/properties-YYYY-MM-DD.md`: the report's numbers before and after, each change with its commit, and the next candidate. If two runs in a row change nothing that a running loop uses, add one line to `QUEUE.md` proposing to pause this loop.

## Limits

- One change of each kind per run, each in its own commit.
- No new language, compiler or tool. Properties are JSON, checks are scripts or reader questions.
- The first trial of a skill outranks this loop: do nothing here that delays it.
