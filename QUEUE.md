# Queue

Items that need the maintainer. Each takes under two minutes. Each has a default that the jobs follow until answered.

| # | Added | Item | Default |
|---|---|---|---|
| 1 | 14 Dec 2026 | Accept or reject the source ledger format in `sources/SOURCES.md` | Keep it |
| 2 | 14 Dec 2026 | Accept or reject the case format as the three cases show it | Keep it |
| 3 | 14 Dec 2026 | Accept or reject BeautifulSoup as a dependency of the pilot script `trials/property-framework/runs/tools/extract_source.py` (rule 9) | Reject; rewrite the script on the standard library before the next trial |
| 4 | 14 Dec 2026 | Accept or reject `pdftotext` (poppler-utils) as a second accepted dependency, used by `properties/verify.py` and the harvest (rule 9) | Accept; name it in rule 9 |
| 5 | 14 Dec 2026 | Accept or reject restarting the pilot session to run its review (step 8 of `trials/property-framework/RUN.md`); the session stopped after the report | Reject; the pilot report stays unreviewed |
| 6 | 15 Dec 2026 | Accept or reject Promptfoo, run with `npx promptfoo@latest` in `.github/workflows/loops.yml`, as a dependency (rule 9; `ops/log/build-or-borrow.md` calls it provisional) | Keep it for the echo run only; pin the version before any model run |
| 7 | 16 Dec 2026 | Accept or reject `openpyxl` as a dependency of the spreadsheet checkers in `trials/self-prediction/diagonal/candidates/c2/check/` (rule 9) | Reject; rewrite the checkers on the standard library (`zipfile` and `xml`) before the next trial |
