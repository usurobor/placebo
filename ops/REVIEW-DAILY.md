# Daily review

Tell the maintainer in under a minute of reading what changed in the last day and what, if anything, needs him.

## Steps

1. `git log --since="26 hours ago" --stat` and read each changed file.
2. Run `python3 ops/check.py` and read the last run of each GitHub workflow.
3. For each new or changed case, pick three factual lines at random and confirm them against the source file, fetching it through `sources/urls.txt` if needed. Report any miss.
4. Check each commit against the rules in `ops/README.md`.
5. Update `QUEUE.md`: add new items, remove items answered in the repository or made moot. Every item is one line, answerable with accept or reject or one short fact, with its default.
6. Write `reviews/YYYY-MM-DD.md` with these parts and nothing else:
   - **Changed:** up to five lines, each naming the study or file in plain words.
   - **Problems:** what failed or looks wrong, with the commit. "None" if none.
   - **For you:** the open items from `QUEUE.md`, or "nothing".
7. Commit and push. End the session with the same three parts as the final message.

A day with no commits gets a one-line review: "No changes."
