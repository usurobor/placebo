# Trail of failures

Each row is one failure of a model working on this repository or on work like it: the property it broke, in one word, and what happened, in one sentence. A model reading this file needs no definition of the word; the sentence shows where to apply it.

Each row stands alone, because a model often does not open a link it is given. The links are receipts: they let anyone check later why a row was added.

A row is added when a failure happens. It stays while it still catches something, and goes when it no longer does.

| Property | How it failed | Failed here | Got right here |
|---|---|---|---|
| fair | Listed a spreadsheet result as a model failure when the formulas were right and the test had read stored values. | [README, pattern 4](https://github.com/usurobor/placebo/blob/322723b/README.md) | [removed](https://github.com/usurobor/placebo/blob/daaa288/README.md), [criteria](https://github.com/usurobor/placebo/blob/27f2250/CRITERIA.md) |
| checked | Confirmed "exactly these four" to Peter without rereading the report behind the fourth; the report's own limits said the scorer decided the result. | [README, pattern 4](https://github.com/usurobor/placebo/blob/322723b/README.md) | [after rereading](https://github.com/usurobor/placebo/blob/daaa288/README.md) |
| complete | Said git has no link, citing that forks only inherit; remotes, URLs in files and `uses:` in a workflow are links, and two of them had been read in the same session. | [inbox, first item](https://github.com/usurobor/placebo/blob/27f2250/INBOX.md) | None yet |
| sharp | Wrote a purpose, "how the context given to a model changes its results", that covered everything in the repository and ruled nothing out. | [README](https://github.com/usurobor/placebo/blob/327d119/README.md) | [README](https://github.com/usurobor/placebo/blob/207b307/README.md) |
| plain | Wrote a purpose with two stacked "what" clauses, "when does what a language model is given change what it produces", that a reader could not parse. | [README](https://github.com/usurobor/placebo/blob/f4ca28c/README.md) | [README](https://github.com/usurobor/placebo/blob/207b307/README.md) |
| outcome first | Showed the worked case as a table of study arms, then as a sentence with three competing numbers; a new reader could follow neither. | [README](https://github.com/usurobor/placebo/blob/322723b/README.md), [second try](https://github.com/usurobor/placebo/blob/d17d301/README.md) | [README](https://github.com/usurobor/placebo/blob/c330d79/README.md) |
| measured | Stated the reader's problem as "so often needs many rounds" and "easier to do the work themselves", beyond anything the repository shows. | [README](https://github.com/usurobor/placebo/blob/aa99209/README.md) | [README](https://github.com/usurobor/placebo/blob/ada2f14/README.md) |
