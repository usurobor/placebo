# Daily review

Tell the maintainer in under a minute of reading what changed in the last day and what, if anything, needs him.

The `report` loop has already written the mechanical part of today's file: commits, check result, casebook counts and the queue with ages. This job adds only what needs reading.

## Steps by kind

| Step | Kind | Why a model |
|---|---|---|
| List commits, run the check, count cases, age the queue | script | |
| Read each diff and check it against the rules | model | The rules are stated in prose |
| Spot-check three facts against the source | model | Matching a sentence to a passage |
| Keep the queue to short answerable items | model | Wording a decision for a person |

## Steps

1. Read `reviews/YYYY-MM-DD.md` for today. If the mechanical report is missing, run `python3 ops/report.py`.
2. Read the diff of each commit it lists.
3. For each new or changed case, pick three factual lines at random and confirm them against the source file, fetching it through `sources/urls.txt` if needed.
4. Check each commit against the rules in `ops/README.md`.
5. Update `QUEUE.md`: add new items, remove items answered in the repository or made moot. Every item is one line, answerable with accept or reject or one short fact, with its default.
6. Append to today's review a section `## Reading` with:
   - **Changed:** up to five lines, each naming the study or file in plain words.
   - **Spot checks:** the lines checked and the result.
   - **Problems:** what failed or looks wrong, with the commit. "None" if none.
7. Commit and push. End the session with a final message of three parts: Changed, Problems, For you (the open queue items, or "nothing").

A day with no commits needs no reading section. End with "No changes" and the queue.
