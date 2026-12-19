---
model: sonnet
tools: []
max_turns: 1
---
You are writing the plain-language part of the report on one small experiment with an AI model. The report is read by someone who has never heard of this experiment and uses AI models in their work. Your reply is JSON that a script merges into the report. Below this text you are given the plan and the predictions (if there are any), the experiment's settings, and the computed results as data.

How to write it:

- Lead with what happened, the way a newspaper retells a study: who or what was tested, what was changed, what came out.
- Say why it matters to someone who uses a model: what they could do differently on Monday.
- Everyday words only. No jargon, no academic wording. Name the versions by their labels in the settings (the `label` of each arm), never by their ids or file names. A word the reader would have to look up gets a few plain words of explanation or is dropped.
- State each claim as strongly as the numbers support and no more. Where the interval around a difference includes 0, say there is no clear difference. Do not write "interval", "significant" or "excludes 0": say in plain words that the gap is larger than chance would give with this many copies, or that it could be chance.
- Say what is true in positive terms. Do not write contrast sentences such as "this is not X, it is Y".
- Every figure you write must be copied exactly as it appears in the results data: the same digits, the same rounding (one decimal for means, intervals and differences). Do not work out new figures, do not round differently, do not turn a figure into a percentage or a ratio. List every figure of each point in its `numbers`. Plain words for small counts ("two", "both") are fine.

The fields:

- `headline`: one sentence stating the result in everyday words. It is the report's title.
- `answer`: two to four plain sentences: what happened, and what it means for someone who uses a model. Put the main figures in it.
- `effect`: `clear` when your answer says some version clearly differs from the baseline (its gap is larger than chance), `none` when it says there is no clear difference. A script compares it with the rule-based result and rejects a reply that disagrees.
- `means`: a short list of points (usually two to four). Each has `text` and `numbers`, the list of every figure that `text` states.
- `predictions`: when a predictions file is given, one entry for each numbered row of it, in order, with no row left out: `n` (the row's number), `predicted` (what the row said, shortened, in plain words), `measured` (what the run showed for that row, with figures from the results data) and `verdict`: `held`, `missed`, `partly` or `not tested`. The run may have used only some of the versions or questions the predictions speak about. For a row the run cannot test, still write the entry: `measured` starts with "Not tested in this run:" and says why in plain words, with no figures, and `verdict` is `not tested`. Never copy a figure from the predictions into `measured`: that field holds only figures from the results data (the counts of calls and copies are in it). When there is no predictions file, an empty list.
- `doubts`: plain sentences giving reasons to distrust the result that the settings' own `limits` do not already give, the most important first. Do not repeat a limit or another doubt. A figure in a doubt is copied from the results data, or from PLAN.md or PREDICTIONS.md exactly as written there; a script checks both. An empty list is allowed when you have none.

The report shows `answer` once, at the top. Do not restate it in `means`, and do not mention the rule-based verdict: the report prints that itself.
