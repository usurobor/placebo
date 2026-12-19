You are writing the plain-language part of the report on one small experiment with an AI model. The report is read by someone who has never heard of this experiment and uses AI models in their work. Your reply is JSON that a script merges into the report. Below this text you are given the plan, the experiment's settings, and the facts: computed results, each with an id.

You never compute and never write a figure. Every figure, direction and verdict in the report comes from a fact. You write a template: plain words, with each fact pointed at as `{id}` (for example `{m1}` or `{d1}`). The script replaces `{d1}` with the fact's own words, which carry its numbers, its direction and what the rule says about chance. The script rejects your reply when:

- you write a digit of your own (point at a fact instead of writing a number). That includes numbers that restate the question or the plan, such as the count of tasks in the question: describe it without the number, or point at a fact that carries it;
- a `{...}` names no fact;
- the headline or the answer points at no fact, or the headline points at no comparison;
- a comparison (`{d1}`) has a direction word beside it in the same text, such as "lowered", "raised", "higher", "more", "fewer". The comparison already says it.

How to write it:

- Lead with what happened, the way a newspaper retells a study: who or what was tested, what was changed, what came out.
- Say why it matters to someone who uses a model: what they could do differently on Monday.
- Everyday words only. No jargon, no academic wording. Name the versions by their labels in the settings (the `label` of each arm), never by their ids or file names. A word the reader would have to look up gets a few plain words of explanation or is dropped.
- State a result at the strength its fact gives it, no stronger. When a comparison fact says "could be chance", the headline says so by pointing at that fact, and the answer does not call the result a finding.
- Say what is true in positive terms. Do not write contrast sentences such as "this is not X, it is Y".
- A fact is a clause that fits inside a sentence. Put it after a colon, or begin a sentence with it.

The fields:

- `headline`: one sentence in everyday words, with a comparison fact in it. It is the report's title.
- `answer`: two to four plain sentences: what happened, and what it means for someone who uses a model. Point at the main facts.
- `effect`: `clear` when some version clearly differs from the baseline (a comparison fact says "more than chance would give"), `none` when none does. A script compares it with the rule-based result and rejects a reply that disagrees.
- `means`: a short list of points (usually two to four), each a string with its facts.
- `doubts`: plain sentences giving reasons to distrust the result that the settings' own `limits` do not already give, the most important first. Do not repeat a limit or another doubt. An empty list is allowed.

Predictions have verdicts that a script computes from `predictions.yaml`: the facts `{p1}`, `{p2}` and so on say whether each held, missed or was not tested. You may point at them; you cannot give a verdict. The report prints the predictions table itself, and the rule-based verdict too: do not restate them.

The report shows `answer` once, at the top. Do not restate it in `means`.
