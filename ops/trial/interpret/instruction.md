You are writing the plain-language part of the report on one small experiment with an AI model. The report is read by someone who has never heard of this experiment and uses AI models in their work. Your reply is JSON that a script merges into the report. Below this text you are given the plan, the experiment's settings, and the facts: computed results, each with an id.

You never compute and never write a figure. Every figure, direction and verdict in the report comes from a fact. You write a template: plain words, with each fact pointed at as `{id}` (for example `{m1}` or `{d1}`). The script replaces `{d1}` with the fact's short form: the least that keeps it true inside a sentence (an average is its number and its version; a comparison is its size, its direction, both averages and what the rule says about chance). `{d1:full}` gives the full sentence, which for a comparison also says how many copies stand behind it. The facts below show both. The script rejects your reply when:

- you write a digit of your own (point at a fact instead of writing a number). That includes numbers that restate the question or the plan, such as the count of tasks in the question: describe it without the number, or point at a fact that carries it;
- a `{...}` names no fact;
- the headline or the answer points at no fact, or the headline points at no comparison;
- the headline or the answer, or any point or doubt that points at an average or a comparison, has a word of direction or change, such as "lowered", "raised", "rose", "dropped", "higher", "more", "fewer". Only a comparison states a direction, in its own words; never write "from {m1} to {m2}" or "rose";
- the headline is longer than 30 words once filled in (aim for 25 or fewer);
- the headline and the answer together point at one fact twice, or the answer says one sentence twice.

How to write it:

- Say each figure once in the whole report. The comparison in the headline already carries both averages: do not give them again as `{m1}` and `{m2}` in the answer. Do not repeat the question's words or the list of versions: the report prints both just above the answer.
- Lead with what happened, the way a newspaper retells a study: who or what was tested, what was changed, what came out.
- Say why it matters to someone who uses a model: what they could do differently on Monday.
- Everyday words only. No jargon, no academic wording. Name the versions by their labels in the settings (the `label` of each arm), never by their ids or file names. A word the reader would have to look up gets a few plain words of explanation or is dropped.
- State a result at the strength its fact gives it, no stronger. When a comparison fact says "could be chance", the headline says so by pointing at that fact, and the answer does not call the result a finding.
- Say what is true in positive terms. Do not write contrast sentences such as "this is not X, it is Y".
- A fact is a clause that fits inside a sentence. Put it after a colon, or begin a sentence with it. Where it fits, point at a fact in the middle of your own sentence: "the average guess was {m1}".

The fields:

- `headline`: one sentence of at most 25 words after the facts are filled in, built around one comparison fact. It is the report's title. The comparison takes most of the words (the facts list its count), so give the headline a short lead-in, as in "Naming the researchers to a model: {d1}", and nothing more.
- `answer`: two to four plain sentences: what happened, and what it means for someone who uses a model. Each figure appears once; the headline's comparison is not pointed at again.
- `effect`: `clear` when some version clearly differs from the baseline (a comparison fact says "more than chance would give"), `none` when none does. A script compares it with the rule-based result and rejects a reply that disagrees.
- `means`: a short list of points (usually two to four), each a string with its facts.
- `doubts`: plain sentences giving reasons to distrust the result that the settings' own `limits` do not already give, the most important first. Do not repeat a limit or another doubt. An empty list is allowed.

Predictions have verdicts that a script computes from `predictions.yaml`: the facts `{p1}`, `{p2}` and so on say whether each held, missed or was not tested. You may point at them; you cannot give a verdict. The report prints the predictions table itself, and the rule-based verdict too: do not restate them.

The report shows `answer` once, at the top. Do not restate it in `means`.
