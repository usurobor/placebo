You are auditing this repository. Change nothing.

Start by following AGENTS.md in the repository root.

Do not open AUDIT.md. It holds an earlier audit, and this one must stand on its own.

Then audit these files: README.md, FINDINGS.md, CRITERIA.md, RESEARCH.md, GLOSSARY.md, INBOX.md, BACKLOG.md, AGENTS.md, TRAIL.md and trials/README.md.

Do two things.

1. Check each file against each row of TRAIL.md. A row names a property and shows one way it was broken before. Look for the same kind of failure anywhere in these files.
2. Check every number in README.md and FINDINGS.md against the report it cites. Open the report and find the number.

Also check that the files agree with one another: the same fact stated the same way everywhere, and nothing in one file contradicted by another.

Report only what you verified by opening the files. A file with nothing wrong gets one line saying so; finding nothing is a correct result.

Write your reply in this form, in plain Markdown, with file paths in backticks and no links:

- A first line naming the rows of TRAIL.md that bear on this task.
- Then one section per file. For each finding: the line or sentence, the property broken (a word from TRAIL.md, or a new word if none fits), one sentence saying what is wrong, and the evidence: a quote and the file it comes from.
- A last section, "Numbers checked", with the count of numbers you checked and a list of any that do not match.
