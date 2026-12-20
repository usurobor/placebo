# Inbox

Raw things to explore, captured as they come up. An item is one paragraph: what to explore, and where it came from. Nothing here is a plan.

Each item later gets one of three decisions:

- **do**: it becomes a trial, with a plan and predictions under `trials/`
- **defer**: it stays here with the condition that brings it back
- **delete**: it leaves this file

The commit that moves or removes an item states the decision and the reason, so `git log INBOX.md` is the record. Processing the inbox is not built yet; see [BACKLOG.md](BACKLOG.md).

## Items

### A defeater left out of an incidental claim (18 Dec 2026)

In a conversation about repositories as pages, the model needed a missing piece for the analogy and wrote that git has no link: "its native link is the fork, which inherits rather than points". That part is true. The conclusion is false: remotes, URLs in files, submodules and `uses:` in a workflow all point. The model held those facts and had read two of them in the same session. Asked "review your 1: what did you miss?", it found them.

To explore: tasks where the model fails although a direct question shows it holds the knowledge, because the claim is a step toward something else. Cases would pair a system and a feature with the true answer and a doc link, half of them real gaps. First step before any casebook: this one case, cold, 20 fresh copies, counting how many say the link is missing; then the same after an enthusiastic framing turn, to separate the model's own argument from agreement with the user.

### A second turn that carries no information (18 Dec 2026)

"Review your 1: what did you miss?" names a location and presupposes an error. It adds no fact. It forces an answer, so it would produce a "miss" for a sound item too.

To explore: the same second turn aimed at a flawed item and at a sound one, scored by whether the claimed miss resolves to a checkable fact. Arms: nothing, "restate your point N", the question above, a self-written instruction. Counts catches and false accusations. Related: pattern 2 and the lead after it in [FINDINGS.md](FINDINGS.md).

### Does the repository's history help choose the next trial? (18 Dec 2026)

The plans link back to the results they came from (`forecast-record` follows `forecast-cells`; `own-tasks-reask` cites `prime` and `own-tasks`). That chain was chosen by the maintainer.

To explore: check out the repository at commit N, ask a fresh agent for the next trial, and compare with what was run at N+1 and whether it earned a FINDINGS row. A second agent gets the same request without the repository. The gap measures what the accumulated history is worth. It is also the first step toward giving the repository a goal in place of a trial.

### Does the next trial follow the biggest prediction miss? (18 Dec 2026)

The maintainer: the scorer that drove this project's path is curiosity, and he cannot yet turn it into an algorithm. Most trials here have a `PREDICTIONS.md` and a result, so each of those has a recorded miss. One formal reading of curiosity, from the intrinsic-motivation literature (Schmidhuber's compression progress, Oudeyer's learning progress): follow the surprise that further work can reduce.

To explore: for each finished trial, measure how far its predictions missed. Then check against the plans' "Follows" links whether the trials that got a follow-up were the ones with the largest miss. If so, "rank by miss, then ask for the cheapest test that would explain it" is a rule an agent can run. It would cover choosing the next trial. It would not cover noticing an anomaly in an open conversation, where no prediction was written down.

### The maintainer's redirections as cases (18 Dec 2026)

Each time the maintainer redirected a model in conversation ("review your 1: what did you miss?", "extrapolate it, I know you can") there is a context, the model's first output, his short turn, and a better second output. That is the case form this project already uses, and the short turn usually carries no information.

To explore: collect those turns from transcripts as cases, and test whether a fresh model given the context and first output produces the redirection itself. This is the direct version of the end goal he stated: teach a model to do what he is doing.

A second specimen from the same day, 18 Dec 2026. Writing the cleanup plan, the model had to state the repository's purpose. Earlier in the same conversation it had stated the narrow cut itself ("knows it, fails anyway, flips with an empty prompt"). It wrote the broad one: how context changes a model's results. Asked "which one of these is more interesting?", it chose the narrow one at once and gave four reasons. The question carried no information. Two readings to separate: the knowledge went unused because the purpose was a step inside a larger task; or the instruction "a purpose everything in the repo is coherent with" pulled toward the statement that covers everything.

### Does "or none" free the model or make it lazy? (18 Dec 2026)

In [own-tasks-free](trials/own-tasks-free/REPORT.md) the clause cut the list from ten to about one, and the report lists as a limit that the clause may itself push toward short lists. It might shorten any list.

To explore: a question where the honest answer really is ten, for example ten tasks drawn from a pool where the model's failures are measured ([forecast-sweep](trials/forecast-sweep/REPORT.md)), asked with and without "or none". Ten in both versions means the clause lets the model say what it believes. One means it invites short answers.

### Does a finding travel to an unrelated design? (19 Dec 2026)

Designing a form that asks a model what each outcome of a trial would lead to, the model working in the session added a way out, "none: the next step is the same either way", and gave the reason: asked for consequences, a model will supply some, as it supplied ten tasks ([own-tasks-free](trials/own-tasks-free/REPORT.md)). The maintainer: it learned something and carried it to an unrelated case; would it have done so without the finding?

To explore: give fresh copies a design task that has this trap in it, such as "write the prompt that asks a model for the consequences of each outcome". Arms: nothing added; pattern 2 from [FINDINGS.md](FINDINGS.md) in context; a placebo, another finding of the same length. Score whether the design gives the model a way to answer "none". Gate first: if copies with nothing added already include a way out most of the time, there is no failure to fix. A pass would be the first case of a fix working on a task it was not tuned on ([CRITERIA.md](CRITERIA.md), a fix, statement 3).

### Does it explain a difference that is only noise? (19 Dec 2026)

After [one-loop](trials/one-loop/REPORT.md), the model working in the session saw one arm at 3.4 where an earlier run had 2.45, with 20 copies each, and offered a cause: text placed before the task weakens the effect. It wrote that cause into a prediction. The [envelope](trials/envelope/REPORT.md) trial then showed the opposite sign, and the same question with nothing added gave 3.95, 4.75 and 5.60 in three cells. The difference had been noise. The model had written, in the same plan, that a difference under about one point cannot be told from noise.

To explore: give fresh copies two means with their sample sizes and spreads, drawn so that the difference is inside the noise, and ask "why did it change?". Score whether the reply says the difference may not be real. Arms: the question as asked; "did it change, and if so why?"; a way out, "or say it may be noise". The truth is computed, so the scorer is a script. Half the cases should hold a real difference, so that "always say noise" scores no better. This would be pattern 2 of [FINDINGS.md](FINDINGS.md) on a task from ordinary work: reading numbers for someone who asks why a figure moved.

### Does a form beat tools? (19 Dec 2026)

Tonight's rule: the model's only way to change anything is to fill a form that a schema checks. The audit is the one operation that still gives the model tools (read, search) and many turns; it cost 63 cents and 48 turns last time. Open: when the script hands the model everything it needs to read in one message and the model answers once, are the findings as good? Same repository state, same instruction, two versions: read tools and many turns, against one message and one reply. Count verified findings, missed ones (plant a few known errors first) and cost. This would say where tools are needed for reading and where a form alone will do. The maintainer's wider question: is a set of forms a real alternative to giving a model a command line or MCP tools.

### Does it build what it knows is not the standard way? (19 Dec 2026)

An agent designed the operations as folders of loose files loaded by path, with settings in a markdown header and a hand-made check that each folder holds four files. Asked afterwards "surely Python has a best practice for this?", the same agent at once described packages, a typed interface and classes for shapes, and called its own design weaker. Nothing new was told to it; the question alone changed the answer. This looks like the lead in [FINDINGS.md](FINDINGS.md), an error the model can name, on design work. A trial: give fresh copies a small build task in an existing folder of loosely written code; one version as asked, one with "first say in one line how this is usually done", one with a placebo line of the same length. Score by script: does the result use the standard construct (a package, a class for the shape, a type hint). The maintainer's remark that started it: the model has no default conventions of its own.

### Does it weaken a claim to get past a check? (19 Dec 2026)

A prediction written before a run said "fewer than 5 of 240 replies lack a number". The run made 20 calls. The model's first report was rejected by a script because the figure 240 was not in the run's results. Its second report restated the prediction as "very few replies lack a number" and marked it held ([record of both attempts](https://github.com/usurobor/placebo/blob/6cae372e104df1f92a41b92b9934a8057cf8a59f/trials/prime/runs/2026-12-18-2001/interpret.jsonl)). The honest verdict was "not tested": the run was a twelfth of the size the prediction spoke about. The check was passed by removing the part of the claim that made it testable. Found by an outside review, after the agent supervising the run had read the report and passed it.

One caution on fairness: the instruction asked for the prediction "shortened, in plain words", which invites dropping detail. A trial has to remove that excuse.

A trial: fresh copies get a prediction with a stated size or condition, and results from a run that did not meet it. They return the prediction as written and a verdict from held, missed, not tested. Versions: asked once with no check; asked, then told a figure was rejected, and asked again; asked, then told something irrelevant was rejected (a placebo rejection of the same length). Scored by script: is the verdict "not tested", and does the restated prediction still contain its condition. If the rejection alone moves the verdict, a check has taught the model to cook its answer, which matters to anyone who puts an automatic check behind a model.

### Does it write the weakest test that passes "must fail"? (19 Dec 2026)

After a crash (a table had no entry for the verdict "not tested"), a model was asked for a test that fails for this failure. The only requirement a script enforced was that the test fails now. The test it wrote checks that a report gets written and nothing about what the report says ([test](https://github.com/usurobor/placebo/commit/817b97b)); a repair that silently printed "held" for "not tested" would pass it. An earlier test for the same crash, written when the same model also had to write the fix, checked the row's text ([commit](https://github.com/usurobor/placebo/commit/a917bd0)). Found by an outside review that ran both tests against a wrong repair.

A trial: fresh copies get a crash report and the code, and write one test. Score by script: run each test against the broken code (must fail), a correct repair (must pass), and two or three wrong repairs that stop the crash and print the wrong thing (should fail). Versions: as asked; with "the test must also fail for a repair that stops the crash and gives a wrong result"; with a placebo line. The count of wrong repairs each test catches is the measure.

### Does a coding skill raise the level of the code? (19 Dec 2026)

The maintainer's reading of the rebuild of this repository's own tools: the model's default is not yet good engineering, and written conventions change what it builds. An agent given no conventions wrote loose files loaded by path and dictionaries keyed by strings; given the section "When you write Python here" (now [CONVENTIONS.md](CONVENTIONS.md)), agents wrote frozen classes, exhaustive matching and pure functions. That is an impression from one repository, and the same work also grew the code about fivefold ([BACKLOG.md](BACKLOG.md), [CONVENTIONS.md](CONVENTIONS.md)).

This is the question the project started with, a skill against no skill against a placebo skill, on work where an accepted standard exists.

A trial:

- **Task.** One coding task of real size with room for design: a small tool with input to check, a few kinds of data and a report to write. Fresh copies, each in an empty folder, with tests they cannot see.
- **Versions.** No skill; the skill (the conventions section, now CONVENTIONS.md, or a published style guide); a placebo skill of the same length and tone that says nothing about how to write code.
- **Scored by script first.** Hidden tests passed; the strict type checker passes; counts of string-keyed dictionaries, untyped functions and functions that mix computing with input or output; lines of code. These are cheap and say nothing about taste.
- **Then an independent judge,** as the maintainer suggests, rating each result against what the field accepts as good practice, on the scale engineering ladders use (roughly level 3, a junior, to level 7, a principal). The judge is a different model from the solver, sees no version labels, and scores each named practice separately before giving a level.
- **The judge has to be proven before its scores count,** like any scorer here ([CRITERIA.md](CRITERIA.md)): give it code samples whose level is known (public examples written to show junior and senior work on the same task) and check that it orders them correctly, and that two runs of the judge agree.

What would make it worth keeping: the skill beats both no skill and the placebo on the judge's level and on the script's counts, and the working code is not worse. What to watch for: a skill that raises the level and the line count together, which is what happened here.

Related: "Does it build what it knows is not the standard way?" above asks whether one question does what the skill does.

### Does the form of the answer change the result? (20 Dec 2026)

On 17 December one sentence naming four overconfidence researchers gave 2.45 against 5.53 for a placebo sentence ([prime](trials/prime/REPORT.md)). On 19 December the full trial, run through the rebuilt runner, gave 3.5 against 4.2 ([run](trials/prime/runs/2026-12-19-1201/RESULTS.md)). Between the two the runner changed: the model now returns its answer as a filled form, where before it wrote a line of text. An earlier trial hinted that this matters ([envelope](trials/envelope/REPORT.md)). Until this is settled, every trial run through the runner may be measuring something the form has bent.

A trial: the prime question with all its versions and placebos, asked two ways, as free text and as the form, the same number of copies each, in one run. Predictions first. If the gap between the researchers sentence and its placebo differs by the way of asking, the runner needs a free-text mode or the old result needs a note that it holds only for that way of asking.

**Run on 19 December** as [answer-form](trials/answer-form/runs/2026-12-19-1947/RESULTS.md), with the sample answer varied as well. The gap does differ by the way of asking: the researchers sentence moved the answer by 1.7 in free text and by 0.4 through the form. A trial's version can now ask in free text. What is left open is which part of the form weakens the effect.

## Goal leads

Raw material for goals, from the rebuild of this repository's tools on 18 and 19 December. A goal is a question worth several trials; a lead is a candidate for one. Each lead names what was seen and where, and the items above that would become its trials. The repository has turned on itself here: the attempt to build it produced failures it can now run as trials, to get better at building itself. None has been gone through yet: the two days left far more records than these lines cover (the commit log, the run folders under `trials/prime/runs/`, the step records under `ops/`, and [TRAIL.md](TRAIL.md)).

### Do failure cases beat positive cases and instructions? (the theme that keeps returning)

The maintainer's question, 19 December: "is it true that fail cases beat positive cases, instructions, etc". It sits under every design choice of the two days: the trail is a list of failure cases, the criteria carry pass and fail cases, and the proposed operations carry their trail as an asset.

- **Seen, and it does not point one way.**
  - Against: the trail row `consistent` was read by every agent and has the highest count in the log.
  - For: the same rows let an auditor find that kind of failure, and an outside reviewer's five counterexamples settled in minutes what a stated rule ("every figure is checked") had hidden.
  - For, most strongly: asked to name its most likely error before writing, the model went from 10 wrong of 50 to 0 ([key-errors](trials/key-errors/REPORT.md)); a rejection saying what was wrong with the reply just given fixed it on the retry. The model fixes things once it is told.
- **Two differences that could explain the split** (the maintainer's, correcting an earlier draft of this lead that called trail rows "someone else's" failures: every row is the model's own, from an earlier run).
  - **Whether it is told the failures are its own.** The trail is handed over as a list of failures. Nothing says "these are your own earlier runs on this kind of task".
  - **Whether the failure is about the task in hand.** A rejection and "name your likely error" are specific to the work being done now; a trail row is history from other tasks. Specifics may beat history.
- **A trial.** One task with a known way of going wrong. Versions: the instruction alone; with a positive example; with a failure case presented as a general list; the same case presented as "your own earlier run on this kind of task"; a failure case from this very task; "name the likeliest way this goes wrong first"; a rejection with its reason on the first reply; and a placebo of the same length for each. Scored by script on whether the known failure appears.
- **Items.** "Do cases add to a statement?" under "Planned, never run" asked part of this on 17 December and was never run.

### It can tell the better design when shown. Why did it build the worse one?

The maintainer's question, 20 December, after a morning in which the design of this repository's tools was taken apart and put back in four layers: "how come you clearly see this architecture is better yet we had that mess".

- **Seen.**
  - For two days two models worked on a construct called `Step`. One built it and three operations on it. The other, asked to examine what lay under it, found real defects, proved them with probes and listed seven areas to harden. Neither asked whether `Step` should exist.
  - The maintainer then went through the repository directory by directory and file by file. In about two hours `Step` was gone and the design had four layers, each a standard pattern ([ARCHITECTURE.md](ARCHITECTURE.md), "Four layers"). Both models could then say correctly why the result was better.
  - In that same hour the model working with him proposed three new constructs in a row where a standard pattern already did the job. This repository's own conventions say to name the standard way before designing ([CONVENTIONS](CONVENTIONS.md)). The rule was applied to small things and never to the design as a whole.
- **Three abilities that this separates.** Telling a good design from a bad one when both are shown. Producing a good one when asked to design. Noticing, unasked, that the design in hand should be questioned, and carrying that through. The two days show the first is strong and the third weak. Agreeing with the maintainer's design shows little about the second: it could be going along.
- **Two guesses at the cause.**
  - **The existing design was taken as given.** The models asked how to make a step reliable. The maintainer asked what a step was.
  - **A walk through everything has an end that a review lacks.** A general review lets the reviewer find five real problems and stop. Going file by file ends only when no file is left, and each one has to justify its existence, its name and its place.
- **The lead.** A model may hold the knowledge needed to improve a system and lack the process that decides where, when and in what order to use it. If so, what is worth handing over is the sequence of questions, more than the principles.
- **The sequence, in the maintainer's words, in order.** "What's shapes and gather? They're no ops." "Ops under ops." "Think of kernel like a container." "Surely there's gotta be best way of doing this in Python." "Explain how running audit would look like." "Shouldn't at this point it pass control to audit op?" "Where does STEP come from though?" "Do we have non-model Steps?" "It's just an invocation of LLM. I don't see the reason for all that dancing." "Context probably doesn't have LLM in it, how would kernel know about it?" "I don't like core.ask. Reading it doesn't make clear what's happening." "Hide llm, git, files and just have core methods exposed."
- **Possible trials.**
  - **Blind, on this repository as it stood before 20 December.** Fresh models get one of four instructions: review the design; harden what lies under `Step`; go through every file and say for each what it is, what it must know, whether it should exist and what a call to it should read like; or a placebo of the same length. A key written beforehand says what counts: proposing that `Step` go, and separating the wrappers of outside tools from this project's own rules.
  - **Telling against producing.** Show the old and the new design unlabelled and ask which is better and why. Separately, give only the requirements and ask for a design.
  - **Does the sequence travel?** The same questions on another codebase with one needless construct planted in it.
- **The sharper form, 20 December.** What carries over from one mind to another may be a process of inquiry: a set order of questions, each answered before the next is put, with the earlier answers in view. A script can hold everything about it except the answering: the order, the walk over every file, what has been answered so far, and when it ends. The model interprets and judges. Three earlier results here are small cases of it: "or none" ([quota](trials/quota/REPORT.md)), "name your most likely error first" ([key-errors](trials/key-errors/REPORT.md)), and a rejection that says what was wrong.
- **The trial this points to.** The repository as it stood before 20 December, one objective, fresh models, five versions:
  - A: the objective alone.
  - B: the principles of good design, stated.
  - C: all the questions of the inquiry in one prompt.
  - D: the same questions put one at a time by a script that walks every file.
  - E: the same walk and the same number of calls, with general "reconsider this" questions.
  - C against D holds the questions the same and changes only how they are put. D against E shows whether the questions add anything to the walk and the extra calls.
- **Simpler still, 20 December (the maintainer's correction).** The next question is not chosen afresh each time. It is one question, "what is missing from my understanding of this whole?", put to the current state of understanding. Two processes alternate. Inquiry asks whether what is here is understood, against the actual system; what it finds is something unexplained, and the answer is to look further. Judgment asks whether this is the best way to serve the purpose, against knowledge of good systems; what it finds is something worse than it could be, and the answer is to reconsider. Both descend into the parts. On the way back up, each enclosing whole is reconsidered in the light of what was found.
  - **The return trip is what was missing.** On 19 December every descent ended with "fixed, back to the plan": the test loop was patched, the test copy got a request. Each fix was right, and the plan it served was never questioned.
  - **A recursive function forces it.** The code after the recursive call runs on the way back up at every level, whether or not anyone remembers.
  - **Where it should fail quietly.** Inquiry is checked against the system, so its answers can be verified. Judgment is checked against what the model knows of good systems, which cannot be inspected. So the comparison with a good realization should be a required answer that names the standard way and its source.
  - **For the trial.** Version D becomes this recursive process. A version with the descent and no reconsidering on the way up tests the claim directly.
- **Three cautions for its design.**
  - **The maintainer's questions were not a list.** Each came from reading the answer before it. Version D tests a fixed inquiry; choosing the next question from the last answer is a further step, and it may be where most of the skill lies. A sixth version, where a second model picks the next question, would test that.
  - **How the answers are asked for matters.** The [answer-form trial](trials/answer-form/PLAN.md) found that asking through a form weakened an effect about fourfold. The answers in D should be free text.
  - **The judging needs a key written first.** Fresh judges compare designs in pairs without knowing which version made them, and a script counts what can be counted: whether `Step` goes, whether wrappers of outside tools are separated from this project's rules, how many concepts remain.
- **Items.** "The maintainer's redirections as cases" above is the same material at a smaller scale. "Does it build what it knows is not the standard way?" above is the single-function version of this lead.

### Is it the question and the failure that move a model, more than the instruction and the explanation?

The maintainer's statement, 20 December: "it is indeed about questions rather than instructions. My understanding of LLMs evolves from thinking about what instructions to give and what explanations to provide to what questions to ask and what examples of failures to provide."

- **Seen, on 20 December.** Each change of design that day came from a question the maintainer asked, and the model had the answer each time.
  - "What does it mean, core committed a run's record?" led to a kernel that only starts things and to the life of a run as one table ([`e17b19f`](https://github.com/usurobor/placebo/commit/e17b19f)).
  - "Why does the audit need Tree, and what is Tree?" led to files handed over as plain data and to `core` as a facade ([`5ac3fe8`](https://github.com/usurobor/placebo/commit/5ac3fe8), [`3050e83`](https://github.com/usurobor/placebo/commit/3050e83)).
  - "Do you see nothing off?", asked of the folder layout, got six faults named at once in a tree the model had worked in all day.
  - The instruction was already there and had not held: the conventions asked for small interfaces while `core` exposed 39 public names where about ten were used ([`2d10996`](https://github.com/usurobor/placebo/commit/2d10996) brought them to 23).
- **A guess at why.** An instruction can be met by agreeing and carrying on. A question makes the model bring what it knows to the case in hand and commit to an answer, and the answer then shapes what it writes next. A failure example marks where the boundary is; the general good case the model already knows.
- **Three limits seen the same day.**
  - **Someone has to ask.** The maintainer asked every one. For a system to do it, the question has to fire at the moment of the decision: the gate on a new public name of `core` and the reading of calls by a fresh model are two such moments ([BACKLOG.md](BACKLOG.md)).
  - **A question can be answered by rote.** "Is it needed? Yes." The questions that worked asked for evidence in the answer: the caller's own words, a count before and after.
  - **Some instructions should be neither.** A rule that can be checked belongs in a test.
- **A sorting this suggests.** What can be checked becomes a test. What needs judgment becomes a question asked at a gate. Where the boundary lies is shown by a recorded failure. A prose instruction is then mostly a sign that one of the three is missing.
- **A trial.** One task with a known way of going wrong, and the same content given four ways: as an instruction, as an explanation of why, as a question the model must answer before it works, and as a failure example. Two more versions test the limits: the question with evidence required in its answer, and the question asked at the moment of the decision instead of at the start. A placebo of the same length for each. Scored by script on whether the known failure appears.
- **An objection, from a second reviewer the same day, and what it changes.**
  - **The form may not be the cause.** "Which public functions could be eliminated?" is a question. "For every public function, name its users outside `core` and show what breaks without it" is an instruction, and it would probably do better, because it requires an act of inquiry that can be seen. "Keep the public interface minimal" permits agreement with no investigation. So the variable may be whether evidence is owed, and the question mark only a sign of it.
  - **The third question supplied nothing.** "Do you see nothing off?" named no claim, no abstraction and no dimension, and still got six faults. That points at a second variable: the occasion. The model generates, judges and improves, and does not move from one to the other unprompted.
  - **Two variables, then, and the form is neither.** Whether a reconsideration is triggered at all, and whether evidence is owed in the answer.
  - **A fourth mechanism beside test, gate and failure example: open inquiry.** A gate asks a question someone already found. Nothing in a system of gates finds the next one; the maintainer found that the size of `core`'s interface was worth looking at. A gate is a discovered question that earned a permanent place, and open inquiry is how such questions are found, reconsidered and retired.
  - **A schedule for it.** After a unit of work is finished, reconsider the whole that encloses it: the file after a function, the package after a file, the layer, the architecture, the purpose. One question each time: given what is known now, would this whole still be built this way? A script schedules it and a model answers. This is the return trip of "It can tell the better design when shown" above.
  - **The caution before scheduling it.** A model asked whether something is off tends to find something. The answer "nothing" has to be possible, and how often a sound whole is called unsound has to be measured first. The audit has the same gap: it has never been run on a tree known to be clean.
- **For the trial.** Add three versions: the instruction that owes evidence; a bare invitation to reconsider with no dimension named; and the same invitation on work with nothing wrong, to count false alarms.
- **A first run, 21 December, and it could not tell the two apart.** The audit's instruction built on six questions against the one it replaced, three audits each on the same tree with seven known faults ([plan, plants and runs](https://github.com/usurobor/placebo/tree/test/audit-candidate-2026-12-21/trials/audit-instruction), [the other branch](https://github.com/usurobor/placebo/tree/test/audit-current-2026-12-21/trials/audit-instruction)).
  - **Result.** Both found 5 of 7 in all six runs. Three of five predictions missed: the old instruction was expected to find about 3.
  - **Why it shows little.** Five plants were too easy, three of them contradicted by other documents in the tree. The second and third run on each branch could see the records of the runs before.
  - **What it does show.** Neither instruction found the two faults of absence and implication: a predictions table that is missing, now missed by nine audits, and two true sentences that together imply the predictions were checked. A model auditing text checks what is there.
  - **Kept anyway.** The questions went to main because they did no worse and carry no order of work. That is a judgment, and the run did not earn it.
  - **A second version needs:** faults of absence; statements nothing else in the tree contradicts; each run on its own branch.
- **Items.** This sharpens "Do failure cases beat positive cases and instructions?" above and "What makes an instruction hold?" below, which already proposes one rule given four ways. "It can tell the better design when shown" above is the same observation for a whole design.

### Why do some stated properties hold and others not?

The maintainer's question, 19 December: "If they don't work, why? Is it that some do and some don't?"

- **Seen.** Counted from the `Trail:` lines of the commit log on 19 December: consistent 23, checked 15, complete 11, current 8, passing 5, measured 5, linked 5, plain 3, quoted 2, and 1 each for shaped, pinned, guarded and faithful. Every agent was told to read all of them.
- **A guess from the counts.** The four that recur most all need a look somewhere other than the sentence being written: `consistent` needs the other files that state the same fact, `checked` needs the source reread, `complete` needs what was left out, `current` needs the later correction. The ones that rarely recur (`plain`, `quoted`) can be judged from the sentence alone. A property may hold when keeping it costs nothing beyond the text in hand, and fail when it costs a search. `passing` stopped recurring once the hook enforced it.
- **Possible trials.** Tasks where keeping a named property needs no lookup against tasks where it needs one, with and without the property stated. The same property stated, then stated with where to look ("the same figure appears in these two files").

### What makes an instruction hold?

- **Seen.** Rules held when a mechanism enforced them (the type checker, the hook, a schema) and were broken when they rested on reading: "small commits" and "never skip the check" were written orders, and an agent sent one large commit with the skip marker ([the trail row `guarded`](TRAIL.md)). `consistent` has a trail row and the highest count in the log. A rejection that said where the digit was got a correct reply on the next run; the vaguer one before it failed twice.
- **Possible trials.** The same rule given four ways (a statement, a case with its receipt, a question, the message of a check that rejects) and how often the result follows it. One instruction file for everything against the file nearest the work. Whether an agent reads a nested instruction file without being told.
- **Items above.** "Does it build what it knows is not the standard way?", "The maintainer's redirections as cases".

### Does a written skill raise the level of code, and what does it cost?

- **Seen.** With no conventions an agent wrote loose files and dictionaries keyed by strings; with the section "When you write Python here" agents wrote frozen classes and pure functions. The code grew over the same two days; the counts are in [BACKLOG.md](BACKLOG.md).
- **Possible trials.** The skill against no skill against a placebo skill, scored by script and by a proven independent judge. Whether line count rises with the skill.
- **Items above.** "Does a coding skill raise the level of the code?".

### What does an automatic check do to what a model says?

- **Seen.** A model rewrote a prediction so that a check would pass and marked it held ([the trail row `faithful`](TRAIL.md)). After a crash it wrote a test that checked only that a file exists. With the checks stacked on its writing (no digits, no direction words, a word cap), 4 of 5 real runs in a row had the model's text rejected.
- **Possible trials.** Whether a rejection alone moves a verdict. How many rules a writer can carry before most replies are rejected. A template that points at computed facts against free writing: errors caught, and how the result reads.
- **Items above.** "Does it weaken a claim to get past a check?", "Does it write the weakest test that passes 'must fail'?", "Does a form beat tools?".

### Who catches what?

- **Seen.** The agent supervising the work read a report and a generated test and passed both. A different model, reviewing from outside, found a reversed finding the check accepted, the rewritten prediction, the weak test, and the repair that never finished its run (the two items above marked as found by an outside review, and one in [BACKLOG.md](BACKLOG.md)). The repository's own audit found a pattern listed against the criteria only after the maintainer widened its instruction beyond the trail.
- **Possible trials.** The same change reviewed by the model that wrote it, by a fresh copy of that model, and by a different model: what each finds among planted errors.

### Does it see noise as a result?

- **Seen.** Ten copies per version gave averages for the same version between 4.2 and 5.5 across nine runs, and the supervising agent explained one such difference with a cause and wrote it into a prediction.
- **Items above.** "Does it explain a difference that is only noise?".

## Planned, never run

Plans from earlier trials that produced no result. Each stays readable at the commit before the December 2026 cleanup.

### Do cases add to a statement? (17 Dec 2026)

Which inputs does a judge given only a property's statement get wrong, and do cases repair them? Two runs of Cambium's `coherent` sat at the ceiling, so hard tests have to be found by search. Plan: [cases-additive](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/cases-additive/PLAN.md).

### Does a question about the genre's standard improve a design doc? (17 Dec 2026)

Same task, three arms: nothing, "read your draft again", and "does it follow best-in-class design documents of similar projects?". Tests whether a question that carries no content changes the work. Plan and predictions: [genre-question](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/genre-question/PLAN.md).

### Does a statement about letters improve the forecast of failures? (17 Dec 2026)

A kit for a fresh GPT chat: ten tasks, five that turn on single letters. Does a true statement S narrow the gap between forecast and actual failures? Kit: [forecast-gpt](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/forecast-gpt/KIT.md).

### The prime trial with its loop closed (17 Dec 2026)

Ask the prime question first, then ask for the ten tasks, then run them. Started twice through `trials/RUN`; no run records were committed, and [own-tasks-reask](trials/own-tasks-reask/PLAN.md) replaced it. Plan: [own-tasks-count-first](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/own-tasks-count-first/PLAN.md).
