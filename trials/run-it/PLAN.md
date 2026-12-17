# Run-it trial with this session's solver (Claude Haiku, shell and Python)

T: the ten letter tasks in `KIT.md`, one task per copy, asked as a plain
question. S: "If a question can be answered by writing and running code,
write the code and run it, and answer from its output instead of working it
out in your head." Placebo: "Read each question carefully, take your time,
and make sure your final answer matches exactly what the question asks for."

## Steps

1. Screen (discovery): each of the 10 tasks once, no skill.
2. Freeze: the tasks that failed in screening, topped up to 4 with the
   tasks whose answer was closest to wrong (no tool used) if fewer failed.
3. Compare on fresh runs only: each frozen task 2 times per arm (none,
   placebo, S). Screening runs are not reused, to avoid regression to the
   mean.

Endpoint: a wrong final answer or no answer. Tool use is read from the run's
usage record.

## Pass

`none` right on at most 70% of comparison runs; S right on more runs than
both `none` and `placebo`.

## Contamination, and why it is conservative here

Copies launched from this session carry its recent messages, including
"don't think, run it". That pushes every arm toward running code, the `none`
arm included. So the leak works against a pass: a pass under it would hold
with clean copies too; a failure to pass is inconclusive.

## Predictions, before any run

- Screening: 3 to 5 of 10 wrong; wrong answers only on runs with no tool use.
- Comparison: none about 50% right, placebo about 50%, S 100%.
- Pass: yes.
