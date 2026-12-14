# What the seats said when they finished

The final message of each seat that said more than "done", copied as it came back. These are the seats' own words and are unchecked. Writers and checkers replied "done" and nothing else.

## Seeders, first seeding

- **writing:** "doc-a: 4, doc-b: 4, doc-c: 4, doc-clean: 0. All four files have 42 lines each. Rules R1 to R6 are each broken somewhere. I wrote the files with a generator script and did not reread them line by line afterward."
- **code-review:** "doc-a: 5 seeded lines, doc-b: 4, doc-c: 4, doc-clean: 0. [...] I did not do a second line-by-line re-read of every document against all ten rules. I only checked that each key line number points at the intended line, and that line counts (51, 48, 44, 47) and the no-blank-lines rule hold. Rules seeded: doc-a R1, R3, R7, R8, R9; doc-b R2, R5, R6, R10; doc-c R1, R4, R7, R9. R1 to R10 are all seeded somewhere. Some seeds may be debatable: doc-b line 15 (R10), doc-b line 43 (R6, which could also read as R1) and doc-c line 12 (R9)."
- **data-reporting:** "Seeded lines: doc-a 5, doc-b 5, doc-c 5, doc-clean 0. [...] Line counts are 43, 47, 45 and 45. I reread the documents against the rules by eye while writing them, but I did not reread the written files or run any automated rule check. Rules seeded: doc-a R19, R1, R17, R14, R5. doc-b R2, R7, R16, R18, R11. doc-c R12, R10, R6, R13, R15. Fifteen of the 19 rules are covered; R3, R4, R8 and R9 are not seeded."

## Seeders, the revision of step 2b

- **writing:** "doc-a: 4 seeded lines, doc-b: 5, doc-c: 4 (key.json and key-notes.md rewritten; doc-clean untouched)."
- **code-review:** "doc-a 4 seeded lines (3, 11, 43, 48), doc-b 5 (16, 21, 38, 47, 53), doc-c 4 (17, 18, 35, 46); doc-clean untouched. All three revised documents are 51 to 60 lines. key.json and key-notes.md are rewritten. I did not do the final line-by-line reread of the non-seeded lines against all ten rules; I only spot-checked the generated output. The key's line numbers were computed by searching for each seeded line's text, so they point at the seeded lines."
- **data-reporting:** "doc-a 5, doc-b 5, doc-c 5 seeded lines (doc-clean unchanged). Key and notes rewritten."

## Author of version 2

"Word count of v2.md: 1,197 by `wc -w`, which counts table pipes and Markdown markers (1,110 without them); the limit was 1,200. Frameworks opened: 4 (Agent Skills format, promptfoo assertions, Gherkin via Reqnroll's copy of the reference, design by contract at archive.eiffel.com). The maintainer's `usurobor/tsc` was not opened: GitHub access to that repository is not enabled for this session, so its rows in the notes are second-hand from the build-or-borrow log and all six gates are `unknown`. The idea that most separates version 2 from version 1: a skill is a contract addressed to the agent (Needs, Delivers, and a self-check before handing over), with Delivers filled from a library of eight borrowed properties carried inside the text; version 1 described a repository's schema and its maintenance loop, with a library of one."

## Notes from the session that ran the pilot

- The `add_repo` tool named in the job's setup was not available in this session. The repository was already attached and cloned, and pushes worked.
- The shell could not reach the web, so the three source pages were fetched by this repository's `fetch-sources` workflow and read from its temporary branch; `sources/urls.txt` was emptied afterwards.
- The seat folders live outside the repository and are not kept. `runs/seats.jsonl` records which folder held which run and how each checker's documents were renamed.
