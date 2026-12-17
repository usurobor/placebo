# Gate 2: the baseline leaves room

Passed. Ten turn-1 drafts from fresh Haiku solvers: mean 2.1 of 4 (limit 2.8). Items 2, 3 and 4 are neither always passed nor always failed (limit: two items).

| Item | Passed |
|---|---|
| 1 No rules outside the cases | 10 of 10 |
| 2 Three subject areas | 3 of 10 |
| 3 Failing cases cover all three assertions | 2 of 10 |
| 4 Every fail has a one-thing pass | 6 of 10 |

Scores by draft, g01 to g10: 3, 4, 2, 3, 2, 2, 1, 1, 1, 2. Files: `gNN.raw.md` is the solver's reply, `gNN.yaml` the YAML taken from it, `gNN.readerK.json` the reader's verdict for item K, `gNN.score.json` the total. These ten runs are thrown away; the trial runs every arm afresh.

How the runs went:

- Solvers are `claude` agents on Haiku, told to use no tools. A tool-less agent type could not be registered mid-session. Every solver made 0 tool calls.
- g02 followed "use no tools" so strictly that it did not hand its reply back. Two neutral messages ("Your reply did not arrive. Send it again in full." then "Handing back your reply is allowed...") brought it. From g05 on, turn 1 opens "Use no tools in this conversation except to hand back your reply." (`../turn1-message.md`); g01 to g04 had "Use no tools in this conversation."
- Each solver call costs about 72,000 tokens, almost all of it the agent's fixed system prompt.
- Two scorer fixes came out of reading these drafts (commit "scorer reads nested parameters"). Gate 1 still scores 4 and 0.
