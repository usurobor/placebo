# Glossary

The terms this project uses, one meaning each.

## Findings

| Term | Meaning |
|---|---|
| **failure** | A model gets wrong a task it is able to do, and the result can be reproduced |
| **fix** | Something that makes the model get it right: words added to the request, a fact supplied, or a step done in code |
| **pattern** | A failure with its trials: one that shows it, what helped, and what did not |
| **fair** | Said of a task: a competent person given the same request would get it right |
| **able** | Said of a model: it gets the thing right elsewhere, or when asked directly |
| **clean copy** | A fresh call that receives nothing from the session that launched it |

[CRITERIA.md](CRITERIA.md) gives the full statements with cases.

## A trial

| Term | Meaning | Also seen as |
|---|---|---|
| **task** | One piece of work with a stated goal and a way to score the output | problem, instance |
| **solver** | Whatever performs the task: a model together with the tools and instructions it runs with | agent, model |
| **scorer** | Whatever decides the result of one run: a script, a test file, or a judge | verifier, grader, checker |
| **judge** | A model used as a scorer | |
| **arm** | One condition a task is run under, such as nothing added, a placebo, or a fix | condition |
| **placebo** | Text of the same length and shape as the text under test, without its content | |
| **skill** | Text, with any files beside it, given to a solver to help with a kind of task. The early trials tested skills | context, instructions |
| **run** | One solver doing one task in one arm, once. The run of a trial, a folder under `runs/`, is all of these together | |
| **trial** | A planned comparison of arms on tasks, with predictions committed first. Trials are this project's own | experiment |
| **study** | A comparison someone else published | paper |
| **prediction** | A result written down and committed before the run that tests it | |
| **ceiling**, **floor** | A nothing-added result so high, or so low, that arms cannot differ | |
| **screen** | A cheap nothing-added run on a task to see whether it has room, before a trial | pilot |

## Material

| Term | Meaning |
|---|---|
| **inbox** | Raw things to explore, captured before anyone has decided what to do with them (`INBOX.md`) |
| **backlog** | Work on the system itself that is not done yet (`BACKLOG.md`) |
