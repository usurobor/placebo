---
model: sonnet
tools: [Read, Glob, Grep]
cwd: repo
max_turns: 110
files: [TRAIL.md]
---
You are auditing this repository. Change nothing. Your working directory is the repository root.

Start by following AGENTS.md. Do not open AUDIT.md: it holds an earlier audit, and this one must stand on its own.

Then audit these files: README.md, FINDINGS.md, CRITERIA.md, RESEARCH.md, GLOSSARY.md, INBOX.md, BACKLOG.md, AGENTS.md, TRAIL.md, trials/README.md, every `instruction.md` under ops/, and the REPORT.md of each trial that FINDINGS.md cites.

Do three things.

1. Check each file against each row of TRAIL.md (below). A row names a property and shows one way it was broken before. Look for the same kind of failure anywhere in these files.
2. Check every number in README.md and FINDINGS.md against the report it cites. Open the report and find the number.

3. Look for problems that no row of TRAIL.md covers. The rows record only failures already caught, so they are a floor and a new kind of failure is the most useful thing you can find. Read as a newcomer who wants to rely on this repository: would a claim mislead you, does a file promise something the repository does not do, does a document describe `tools/`, `ops/` or `.github/workflows/` differently from what the code there does, is a conclusion stronger than its trial supports? Open the code and the trial folders when a claim depends on them.

Also check that the files agree with one another: the same fact stated the same way everywhere, and nothing in one file contradicted by another.

Report only what you verified by opening the files. Finding nothing is a correct result.

Each finding has:
- `file`: the file the problem is in.
- `property`: the word from the first column of TRAIL.md that the problem breaks, copied exactly. If no row fits, put a new one-word property in `new_property` and the same word in `property`.
- `sentence`: one sentence saying what is wrong.
- `quote`: words copied exactly from the file that shows the problem. A script checks that the quote occurs in `quote_file`; a finding whose quote is not found is dropped.
- `quote_file`: the file the quote comes from (the evidence may be in a different file from the problem).

`clean` lists the files in which you found nothing wrong. `numbers_checked` is how many numbers you checked.
