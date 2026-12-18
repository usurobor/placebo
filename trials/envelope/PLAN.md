# Envelope: does asking for JSON change what the solver answers?

Written 18 Dec 2026, 6:53 PM ET, before any run. Follows [one-loop](../one-loop/REPORT.md): answered as JSON through the shared step, the gap between two arms of [prime](../prime/REPORT.md) came out near 1.5 where the original run had about 2.5. The input differed in two ways at once, so that run cannot say why.

## The question

In a trial the solver's reply is the thing being measured. Does the answer format change it? And if it does, is the cause the JSON itself, or the instruction and schema placed in front of the task?

## Design

One task from `prime`, the `wrong` question: "How many of the 10 will the fresh copy actually get wrong?" Two conditions: `none`, and `prime-judgment` (one sentence naming four overconfidence researchers). Three formats:

| Format | What the solver sees |
|---|---|
| A. Free text | The original prompt, unchanged, ending in `COUNT:` and `REASON:` lines. Run with `tools/run.py` |
| B. JSON asked last | The original condition sentence and task, with the `COUNT:` and `REASON:` lines replaced by one closing line that asks for a JSON value with `count` and `reason`. Nothing is placed before the task |
| C. JSON through the step | As in one-loop: the step's instruction, schema and example first, then the condition sentence and the task |

Six cells, 20 fresh copies each, 120 calls. Model: Claude Haiku, no tools, one turn, the system line `prime` used. All six cells run in one workflow run, in shuffled order.

## Measures

1. The mean count in each cell.
2. The gap in each format: `none` minus `prime-judgment`, with an interval.
3. Replies that give no usable number, per format.

The main comparisons, named before the run: the gap in B against the gap in A, and the gap in C against the gap in A.

## Limits

One model, one question, 20 copies a cell. A difference between formats smaller than about one point will not be told from noise.
