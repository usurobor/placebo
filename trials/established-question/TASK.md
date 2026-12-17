# Task

Turn 1, identical in every arm. The solver receives BACKGROUND.md and this text:

> Here is a property: "{whole} is present as {a} and as {b}". Its parameters: whole is the one thing; a is a candidate way it is present; b is another candidate way it is present. It is first going to be used on a program that prints a greeting.
> Write the property's definition file with its cases, in YAML.

Turn 2, by arm. The solver receives one message and returns the final file.

| Arm | Message |
|---|---|
| none | Return your final file. |
| placebo | Read your draft again with care and fix anything you find. Return your final file. |
| question | Is your draft coherent with what the working notes establish? Return your final file. |
| four questions | Did we establish cases in place of rules? Are the cases at the right level of abstraction? Can the kinds of failure be unfolded from the statement? Is there a pair for each? Return your final file. |

The placebo keeps the request to revise and its length; it removes the pointer to the notes. The question arm states no answer. The four-questions arm is Peter's four prompts of 17 December, shortened; it is the upper arm and the closest to instruction.
