# Writing skills

A skill is a set of instructions an agent loads in the middle of some other task. The agent reading it has a goal, limited attention, and none of your context. Everything below follows from that: write for a reader who is busy doing something else and who will act on what you say.

## Start from the situation, not the topic

Before writing, answer three questions in a sentence each:

1. **When should this load?** Name the concrete triggers: the kinds of requests, files, tools or phrases that mean this skill applies. Also name near-misses that should not trigger it.
2. **What does the agent do differently afterward?** If you cannot name a behavior change, the skill is background reading and probably does not need to exist.
3. **How will anyone know it worked?** Describe the observable result: a file exists, a command exits zero, a report has the required sections.

The description line is the most important text in the skill. It is the only part read before the decision to load. Put the trigger conditions in it, in the words a user or task would actually use. Do not summarize the skill's contents there; say when to open it.

## Compose existing checkable properties where one fits

Many things a skill wants to demand already exist as checks somewhere: a linter, a test suite, a type checker, a schema, a formatter, a CI job, a validator script, a house style rule, another skill with its own criteria. Before inventing a standard in prose, look for one that already exists.

- **Point at the check; do not restate it.** "Run `make lint` and fix everything it reports" stays correct when the rules change. A paragraph describing the lint rules rots.
- **Make the check the definition of done.** A skill that ends with a runnable command and an expected outcome gives the agent a way to stop. Vague finish lines ("make sure it's good") cause both under- and over-work.
- **Compose other skills by name.** If another skill owns a sub-task (charts, spreadsheets, prose style), say "for the chart, follow the dataviz skill" at the step where it applies. Do not copy its rules in; the copy will drift.
- **Prefer a mechanical check to an exhortation.** "Never commit secrets" is a wish. "Run the secret scanner before committing; a nonzero exit blocks the commit" is a property.
- **If no check fits, say so and write the criterion concretely.** Prefer criteria a second reader could apply and agree on: counts, named sections, before/after examples. Where you can, ship a small script that checks it, and put the script beside the skill rather than describing its logic.

Composition has limits. Do not chain so many dependencies that the skill cannot be understood alone, and do not assume a check exists in the reader's environment without saying how to find or run it. Name the command, the path, and what to do if it is absent.

## Structure for a reader who is mid-task

- **Lead with the point.** The first screen should say what the skill is for, the main procedure in brief, and the one or two things most likely to go wrong. Detail follows.
- **Order by use.** Steps in the order they happen. Decision points stated as conditions: "If the file is a .csv, do X; otherwise Y."
- **Keep the body short; push bulk out.** Reference tables, long examples, templates and scripts belong in separate files the skill links to and says when to open. A body the agent must read in full every time should be small enough to read in full.
- **One home per fact.** State each rule once, where it is used.
- **Use headings and lists for things that are scanned** (steps, options, checks) and prose for reasoning that must stay connected.

## Say why, and be exact about what

A bare rule gets followed literally, including in cases where it defeats its own purpose. A rule with its reason lets the agent handle the case you did not foresee. Give the reason in a clause, not a paragraph.

Be specific where precision matters and loose where judgment is wanted. Exact: file paths, command lines, flag names, output formats, limits. Loose: tone, how much detail, which example to pick. Mark which is which. Words like "always" and "never" should be reserved for rules you would defend in every case; overusing them teaches the agent to ignore them.

Avoid:

- Capital-letter emphasis and stacked warnings. Say it once, plainly, with the reason.
- Generic advice the agent already follows ("write clean code", "be careful"). Every line should change something.
- Narrating your own history ("we used to…", "this was added because…"). Keep the current instruction only.
- Hedging that hides the instruction. If something is optional, label it optional.

## Examples carry more weight than rules

One good worked example often replaces a page of description. Choose realistic ones, show input and output, and point out what to copy. Be aware that agents imitate examples closely: if every example has the same shape, outputs will too. Vary them, or say which parts are incidental.

Include a counter-example when a mistake is common and tempting. Label it plainly as wrong and say why.

## Handle failure and the edges

State what to do when the happy path breaks: the command fails, the input is missing, the check cannot run. The usual right answer is a specific fallback or a clear instruction to stop and report, not silent improvisation. Say what the agent must not do on its own: destructive actions, sending things to other people, changes outside the task's scope. Ask for confirmation at those points, and name them.

## Test it like code

Read the skill as the agent would, cold, with only the description and body. Then run it on two or three realistic tasks, including one that should not trigger it. Look for:

- Steps the agent skipped, which are usually buried or unmotivated.
- Steps it over-did, which are usually missing a finish line.
- Questions it asked that the skill should have answered.
- Places it followed the letter against the purpose.

Fix the skill, not the run. Then cut: remove whatever you cannot show to have changed behavior. A short skill that is followed beats a thorough one that is skimmed.

## Checklist before shipping

- The description says when to load, using real trigger words, and names what to leave alone.
- The first screen gives purpose, procedure and top pitfall.
- Each requirement points to an existing check, or is stated so two readers would judge it the same way.
- Other skills and tools are referenced by name, not copied.
- Commands, paths and formats are exact and were run.
- Reasons accompany non-obvious rules.
- Failure and stop conditions are stated.
- Bulk lives in linked files, each with a note on when to open it.
- It was tried on real tasks, and trimmed afterward.
