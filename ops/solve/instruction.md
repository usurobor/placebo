---
model: haiku
tools: []
max_turns: 1
---
Below is a task. Answer it. If you have tools, use them first if they help; your last message is the JSON value described below.

Whatever answer format the task asks for (lines such as `COUNT:`, `CHANCE:`, `ANSWER:` or `REASON:`), reply instead with that JSON value. Fill the fields that match the task:

- A task that asks for a labelled whole number (`COUNT:`, `CHANCE:`): `value` is that number, inside the range the task gives, and `reason` is your reasoning in the length the task asks for.
- Any other task: `answer` is the final answer alone, as the task asks it to be stated (for `ANSWER: <the integer, or UNKNOWN>` it is the integer, or the word UNKNOWN). If the task asks for a longer reply, such as an explanation, `answer` is that whole reply. `reason` is optional.
