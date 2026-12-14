# Notes on version 2

Written 14 Dec 2026. All web pages were retrieved on 14 Dec 2026 unless a row says otherwise.

## How the pages were read

Every web page was read through a fetch tool that converts the page to Markdown and passes it through a small model. The three Agent Skills pages came back as full text. The promptfoo, Reqnroll and Eiffel pages came back as summaries with short quotes, so the quotes below from those three are second-hand: the tool's, not copied by me from the page.

## Requirements

The build-or-borrow log says to write requirements before looking at any project. I derived these from the goal sentence, but wrote them down after the reads. That breaks the rule's order.

- R1 A writer holding only the guidance can produce a skill: no tool, schema file or repository.
- R2 Every part of a skill serves the agent that follows it: whether the skill applies, what finished work is like, how to check it.
- R3 Each property is checkable, by a script or by a reader's yes-or-no question.
- R4 A property that already exists with a check can be taken by name.
- R5 The guidance fits in about 1,000 words.

## Not opened

| What | Locator tried | What happened |
|---|---|---|
| The maintainer's skill schema and methodology language, `usurobor/tsc` at commit `5a946a3` | `schemas/skill.cue`, lines 18-43; `research/cm-language/LANGUAGE.md`, lines 3-6 and 127-137 (links in build-or-borrow-log.md, lines 69-72) | Not opened. The raw file host was refused by the session's network settings (HTTP 403), the GitHub CLI answered that access to this repository is not enabled for this session, and the fetch tool's permission request went unanswered. I did not route around this through a mirror |
| Gherkin reference at cucumber.io | https://cucumber.io/docs/gherkin/reference/ and https://cucumber.io/docs/gherkin/ | Not opened: permission request unanswered. Read instead through Reqnroll's copy of the reference, below |
| Design by contract at eiffel.org | https://www.eiffel.org/doc/eiffel/ET-_Design_by_Contract_%28tm%29%2C_Assertions_and_Exceptions | Not opened: permission request unanswered. Read instead at archive.eiffel.com, below |
| Inspect (the planned trial runner in the log's Borrowed table) | none | Not opened, not attempted |
| promptfoo's setup, licence and commit list; the Agent Skills repository and its `skills-ref` validator | none | Not opened |

For `usurobor/tsc`, everything I used is second-hand, from the four rows the log records (build-or-borrow-log.md, lines 67-72). All six gates are `unknown`.

| What the log says exists there | What version 2 does |
|---|---|
| A header schema: name, description, governing question, triggers, scope, class, inputs, outputs | Borrowed in part, unverified: `name`, `description` (which carries the triggers), `Needs` (inputs and scope) and `Delivers` (outputs). Governing question and class declined: I could not read what they mean |
| Steps typed as mechanical or as a model judgment, each naming inputs, output and evidence | Kept from version 1 as "by script" or "by reader". Added: a reader check names what to quote as evidence |
| A compiler from a small language to JSON, validated by CUE | Declined, and version 2 goes further than the log: it drops version 1's CUE schema and JSON too. A writer holding only the text cannot run `cue vet` (R1). Reopen when skills are validated in a repository again; the schema can then be regenerated from section 5 of v2.md |
| The property library comes after the language and toolchain | Declined, as in the log: the library is in the text from the start |

## Opened

Four frameworks, seven pages.

### 1. Agent Skills format

- https://agentskills.io/specification.md, sections "Frontmatter", "Body content", "Progressive disclosure"
- https://agentskills.io/skill-creation/best-practices.md, sections "Spending context wisely", "Calibrating control", "Patterns for effective instructions"
- https://agentskills.io/skill-creation/evaluating-skills.md, sections "Running evals", "Writing assertions", "Grading outputs", "Analyzing patterns"
- https://agentskills.io/llms.txt, the page index. The tool marked this one as a stored copy retrieved 13 Dec 2026, 09:28 UTC

| Borrowed | From | Where in v2.md |
|---|---|---|
| `name` (at most 64 characters, lowercase letters, numbers, hyphens) and `description` (at most 1,024 characters, "what the skill does and when to use it"), with the good and poor description examples, shortened | specification, "Frontmatter" and "`description` field" | Sections 1 and 5 |
| Name and description are all the agent sees before it chooses a skill | specification, "Progressive disclosure", item 1 | Section 1 |
| "Keep your main SKILL.md under 500 lines" | specification, "Progressive disclosure" | Section 5 |
| "Would the agent get this wrong without this instruction?" | best-practices, "Add what the agent lacks, omit what it knows" | Sections 4 and 5 |
| "Provide defaults, not menus"; "Match specificity to fragility"; gotchas fed from corrections, with the `/health` example | best-practices, sections of those names | Section 4 |
| A template is more reliable than a prose description of a format | best-practices, "Templates for output format" | Section 3, `has-parts` |
| Do the work, run a validator, fix, repeat | best-practices, "Validation loops" | "Before handing over" |
| Plan, validate against a source of truth, then execute | best-practices, "Plan-validate-execute" | Library, `plan-checked-first` |
| Run each test case with the skill and without it, from a clean context; two or three cases to start, one at a boundary | evaluating-skills, "Designing test cases", "Running evals" | Section 6 |
| Remove assertions that pass in both configurations; investigate those that fail in both; read transcripts | evaluating-skills, "Analyzing patterns", "Iterating on the skill" | Section 6 |
| "Require concrete evidence for a PASS" | evaluating-skills, "Grading principles" | Library, `verdict-with-evidence` |
| Scripts for mechanical checks, a model for the rest | evaluating-skills, "Grading outputs" | Section 2, Check |

Declined:

- "There are no format restrictions" on the body (specification, "Body content"). The goal asks for checkable properties, so the body gets a form.
- Assertions kept outside the skill in `evals/evals.json`, added after the first run. Version 2 puts the checks in the skill so the agent runs them on its own work. This is the main departure from the format, and it is untested.
- "Favor procedures over declarations" (best-practices). Its contrast is a one-off answer against a reusable method. Properties are reusable too, so version 2 leads with Delivers and keeps Steps for order and fragile operations.
- The directory layout, `license`, `compatibility`, `metadata`, `allowed-tools`, timing data, `benchmark.json`, blind comparison: no room in 1,000 words, and a writer without tools cannot use most of them. Reopen when skills ship as directories.

Gates: G1 partial (meets R1, R2, R5; not R3 or R4). G2 pass: plain files, no key (specification, "Directory structure"). G3 not measured. G4 pass on the pages read: nothing runs by default. G5 unknown: repository, licence and commit list not opened. G6 not run. Verdict: not adopted as is; parts borrowed.

### 2. promptfoo, assertions and metrics

- https://promptfoo.dev/docs/configuration/expected-outputs/, sections "Assertion properties", "Grouping assertions via Assertion Sets", "Assertion types" ("Deterministic eval metrics", "Model-assisted eval metrics"), "Weighted assertions"

| Borrowed | Where in v2.md |
|---|---|
| Two families of check, deterministic and model-assisted. This matches version 1's script and reader | Section 2, Check |
| "Every test type can be negated by prepending `not-`": absence is checkable as readily as presence | Library, `free-of` |
| The deterministic types `is-json` (and `is-xml`, `is-sql`), `contains-all`, `word-count` as ready properties | Library, `parses-as`, `has-parts`, `within` |
| An assertion set passes by default only when every child passes | A skill's properties all hold; no thresholds |

Declined: weights, thresholds, named and derived metrics. A weighted score needs tuning and hides which property failed. The log declined a 1-to-10 score for the same reason (build-or-borrow-log.md, line 59). Similarity metrics (`rouge`, `bleu`, `similar`) declined: they need a reference output, which a skill does not have.

Gates: G1 fail (R1: it is a runner that needs a config file and a command). G2 unknown: the page lists a `provider` field for model-assisted types, and the setup section was not opened. G3 not measured. G4 unknown. G5 unknown. G6 not run. Verdict: build; ideas borrowed.

### 3. Gherkin, for behaviour-driven specifications

- https://docs.reqnroll.net/latest/gherkin/gherkin-reference.html, keywords Rule, Scenario/Example, Given, When, Then. Reqnroll is a separate project that documents the same language; the cucumber.io original was not opened

| Borrowed | Where in v2.md |
|---|---|
| A Rule states one rule and carries concrete examples that illustrate it. This is the established form of version 1's statement with miss and fix | Section 2 |
| A Then step describes an observable outcome, not hidden internal state | Section 2, Statement: "a reader can see to be true or false in the work itself" |
| One When per example | Section 2: one statement, one claim |

Declined: the Given/When/Then keywords, Background and Scenario Outline tables. A miss and its fix is a shorter example for a property of a text, and step keywords need step-definition code behind them. Reopen if properties come to depend on context that a single line cannot show.

Gates: G1 fail (R1, R5: a language with a runner behind it). G2 to G6 unknown: no setup, licence or repository was opened.

### 4. Design by contract

- https://archive.eiffel.com/doc/manuals/technology/contract/, section 3 "The notion of contract" and section 5 "Invariants"

| Borrowed | Where in v2.md |
|---|---|
| `require` and `ensure`: an input condition and an output condition | Section 1, Needs and Delivers |
| The obligations table: the client "must ensure precondition", the supplier "may assume precondition" and "must ensure postcondition" | Section 1: the task-giver owns Needs, the agent owns Delivers |
| The supplier has "no need to do anything" outside the precondition | Section 1: write nothing for cases outside Needs |

Declined: class invariants. A skill has no state that persists between runs. Reopen when skills share state. The rule that the agent stops and reports an unmet need is mine; the page as summarised does not say what the supplier does on a violation.

Gates: this is an idea in a language manual, not a component. G1 fail as a component; G2 to G6 do not apply.

## The library in v2.md

Eight entries, where version 1 had one. `located-claim` is version 1's, shortened (the file-hash clause and "our own run" are dropped as local to that repository). `unknown-not-pass` comes from this project's own log: "A gate that could not be checked is recorded as `unknown`, never as a pass" (build-or-borrow-log.md, line 20). The other six come from the rows above.

This breaks version 1's rule that a property is shared only when a second skill needs it. I broke it on purpose: the goal asks for composing existing properties, and a library of one gives nothing to compose. The cost is that no entry except `located-claim` has been used in a skill here, and none has been trialled. Section 6 of v2.md is the remedy the guidance itself prescribes: a property that passes with and without the skill is removed.

## Dropped from version 1

- The CUE schema and the JSON source format: the writer cannot run them (R1).
- The properties runbook: it instructs the library's maintainer, not a skill writer.
- "A runbook is a different thing". Version 2 lets a skill hold Steps where order matters, so the agent has one text to follow.
- The `claim`, `scorer` and `tested` fields. Section 6 replaces them with the with-and-without trial. A place to record that a skill is tested is not in version 2; it belongs wherever skills are listed.

## Word count

`wc -w v2.md` gives 1,197. That count includes the table pipes and Markdown markers.
