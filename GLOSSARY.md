# Glossary

The terms this project uses, one meaning each. Where the repository has used a second word for the same thing, the second column names it so it can be retired.

## A trial

| Term | Meaning | Also seen as |
|---|---|---|
| **task** | One piece of work with a stated goal and a way to score the output | problem, instance |
| **skill** | Text, with any files beside it, given to a solver to help with a kind of task | context, instructions, guidance |
| **solver** | Whatever performs the task: a model together with the tools and instructions it runs with | agent, model |
| **scorer** | Whatever decides the result of one run: a script, a test file, or a judge | verifier, grader, checker, test |
| **judge** | A model used as a scorer | |
| **arm** | One condition a task is run under. The four arms are `none`, `placebo`, `self-written` and `skill` | condition |
| **placebo** | Text of the skill's length and shape without its content | |
| **run** | One solver doing one task in one arm, once | trajectory |
| **trial** | A planned comparison of arms on tasks, with predictions committed first. Trials are this project's own | experiment |
| **study** | A comparison someone else published | paper |
| **ceiling**, **floor** | A no-skill result so high, or so low, that arms cannot differ | |
| **screen** | A cheap no-skill run on a task to see whether it has room, before a trial | pilot |

## A property

| Term | Meaning | Also seen as |
|---|---|---|
| **property** | A named claim that a subject either satisfies or does not | check, rule |
| **statement** | The property's one sentence. It is the whole question put to whoever settles it | |
| **atom** | A property settled directly, by a script or a reader | leaf |
| **compound** | A property settled by its parts: it holds when every part holds | composite |
| **part** | A property directly beneath a compound | sub-property |
| **subject** | The thing a property is asked about | |
| **reader** | A model or a person who settles an atom by reading | |
| **verifier** | Whatever settles a property for a subject: a script or a reader | checker |
| **finding** | One property's result for one subject: a verdict with its evidence | |
| **verdict** | `pass`, `fail` or `unknown` | |
| **mechanism** | A few words on how the subject passes or fails | |
| **evidence** | A claim in our words plus a locator that lets anyone check it | receipt |
| **receipt** | The quote and attribution kept inside a case, readable after its source is gone | |
| **assessment** | Every finding about one subject, in one file | |
| **case** | A subject with a settled verdict under one property, shown to teach that property | example |
| **test** | A case kept hidden and used to score a verifier | held-out case |
| **casebook** | The cases and tests of one property | |

A scorer is a verifier whose property is "this output does the task". The two words stay separate because they sit in different places: a scorer inside a trial, a verifier inside the property library.

## Material

| Term | Meaning | Also seen as |
|---|---|---|
| **source** | A file a fact was read from or a task was built from, pinned by hash or commit | |
| **candidate** | A study the harvest has looked at, with a decision to take, watch or skip | |
| **harvest** | The loop that finds new studies | |
| **queue** | The list of small decisions waiting for the maintainer | |
| **inbox** | Raw things to explore, captured before anyone has decided what to do with them (`INBOX.md`). The harvest's `sources/inbox.jsonl` holds untriaged feed items | |
| **backlog** | Work on the system itself that is not done yet (`BACKLOG.md`) | |
| **prediction** | A result written down and committed before the run that tests it | |

## Words with two meanings today

The maintainer accepted the choices below on 16 December 2026. Folders and older files still use the earlier words; they are renamed when next touched.

| Word | The two uses | Which this glossary keeps |
|---|---|---|
| **case** | A study read against the checklist, in `cases/`. A subject with a verdict under a property, in `properties/defs/` | The second. The first is a **study record** |
| **test** | A hidden case of a property. A task's own test file | The first. The second is a **scorer** |
| **source** | A document that tasks are built from and held out whole. A study's PDF in the ledger | Both, under the one meaning above |
| **verifier** and **scorer** | Used for each other in conversation | As defined above |
