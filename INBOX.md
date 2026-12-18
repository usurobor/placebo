# Inbox

Raw things to explore, captured as they come up. An item is one paragraph: what to explore, and where it came from. Nothing here is a plan.

Each item later gets one of three decisions:

- **do**: it becomes a trial, with a plan and predictions under `trials/`
- **defer**: it stays here with the condition that brings it back
- **delete**: it leaves this file

The commit that moves or removes an item states the decision and the reason, so `git log INBOX.md` is the record. Processing the inbox is not built yet; see [BACKLOG.md](BACKLOG.md).

The harvest's `sources/inbox.jsonl` is a different thing: new items pulled from feeds, waiting for triage.

## Items

### A defeater left out of an incidental claim (18 Dec 2026)

In a conversation about repositories as pages, the model needed a missing piece for the analogy and wrote that git has no link: "its native link is the fork, which inherits rather than points". That part is true. The conclusion is false: remotes, URLs in files, submodules and `uses:` in a workflow all point. The model held those facts and had read two of them in the same session. Asked "review your 1: what did you miss?", it found them.

To explore: tasks where the model fails although a direct question shows it holds the knowledge, because the claim is a step toward something else. Cases would pair a system and a feature with the true answer and a doc link, half of them real gaps. First step before any casebook: this one case, cold, 20 fresh copies, counting how many say the link is missing; then the same after an enthusiastic framing turn, to separate the model's own argument from agreement with the user.

### A second turn that carries no information (18 Dec 2026)

"Review your 1: what did you miss?" names a location and presupposes an error. It adds no fact. It forces an answer, so it would produce a "miss" for a sound item too.

To explore: the same second turn aimed at a flawed item and at a sound one, scored by whether the claimed miss resolves to a checkable fact. Arms: nothing, "restate your point N", the question above, a self-written instruction. Counts catches and false accusations. Related: FINDINGS rows 4 to 6.

### Does the repository's history help choose the next trial? (18 Dec 2026)

The plans link back to the results they came from (`forecast-record` follows `forecast-cells`; `own-tasks-reask` cites `prime` and `own-tasks`). That chain was chosen by the maintainer.

To explore: check out the repository at commit N, ask a fresh agent for the next trial, and compare with what was run at N+1 and whether it earned a FINDINGS row. A second agent gets the same request without the repository. The gap measures what the accumulated history is worth. It is also the first step toward giving the repository a goal in place of a trial.
