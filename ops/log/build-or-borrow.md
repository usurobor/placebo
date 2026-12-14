# Build or borrow

Before anything is built here, existing projects are searched. One that is simple to adopt is used as it is. This file defines "simple to adopt", records each decision with evidence, and records what we learned from each project we looked at, adopted or not.

## The adoption test

Write the component's requirements first, one line each, before looking at any project. Then open the candidate's repository (a search summary is not evidence) and answer six gates. Each answer carries a locator a reader can follow: for code, the repository, commit, file and line range.

| Gate | Passes when | Evidence |
|---|---|---|
| G1 Fit | It meets every requirement on our list | The file or README section for each requirement |
| G2 No new secret | It needs no key, account or service the maintainer must set up | Its setup section |
| G3 Glue is smaller | The lines we would write to configure and wrap it are fewer than the lines of our own version | A count of both |
| G4 Nothing to switch off | It does nothing by default that we must disable or remove | Its outputs and default config |
| G5 Alive and licensed | A commit in the last 12 months, and a licence that allows our use | The commit list and the licence file |
| G6 Runs here | One command on a GitHub runner produces the output we need from our own input | The command and its output |

A component under 50 lines with no dependency needs no search; it is recorded as `small`.

**Adopt as is** when all six pass. Otherwise the verdict is `build`, and the row names each gate that failed with its evidence. A gate that could not be checked is recorded as `unknown`, never as a pass.

## Lessons

Every project examined yields lessons whether or not it is adopted. Each lesson names what the project does, where (file or README section), and what we do about it: `adopted` with the commit, `queued`, or `declined` with a reason and the condition that would reopen it.

## Decisions

### `ops/pull.py`: pull new items from feeds (110 lines, no dependencies)

Requirements, written 14 Dec 2026 (after the code, which this rule now forbids):

- R1 keyword queries against arXiv, several per run
- R2 papers that cite a given paper
- R3 output is a file of items, with no model call
- R4 an item is never delivered twice

**Candidate: [tatsu-lab/gpt_paper_assistant](https://github.com/tatsu-lab/gpt_paper_assistant)**, read from a clone at commit `5fbf245` (26 Mar 2024) on 14 Dec 2026.

| Gate | Result | Evidence |
|---|---|---|
| G1 Fit | fail | R1: papers come from one RSS feed per arXiv category ([arxiv_scraper.py, lines 73-79](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/arxiv_scraper.py#L73-L79)); the category is a config value ([configs/config.ini, line 14](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/configs/config.ini#L14)). No keyword query exists. R2: Semantic Scholar is called for author data only ([filter_papers.py, lines 39-49](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/filter_papers.py#L39-L49)). R3: the run stops without a model key ([main.py, lines 190-193](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/main.py#L190-L193)). R4: partly; it reads the newest feed and avoids re-announcing ([README.md, line 86](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/README.md#L86)) |
| G2 No new secret | fail | `OAI_KEY` is mandatory ([main.py, lines 190-193](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/main.py#L190-L193)) |
| G3 Glue is smaller | not measured | G1 and G2 already fail |
| G4 Nothing to switch off | fail | Drops papers with no author at h-index 15 or above ([filter_papers.py, lines 39-49](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/filter_papers.py#L39-L49), [configs/config.ini, line 19](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/configs/config.ini#L19)); Slack posting is on by default ([configs/config.ini, line 32](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/configs/config.ini#L32)); a workflow publishes to GitHub Pages ([.github/workflows/publish_md_test.yml, line 1](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/.github/workflows/publish_md_test.yml#L1)) |
| G5 Alive and licensed | fail | Apache-2.0 ([LICENSE](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/LICENSE)). The latest commit is dated 26 Mar 2024, more than 12 months ago |
| G6 Runs here | not run | |

Verdict: `build`. Four gates fail.

Lessons:

| What it does | Where | For us |
|---|---|---|
| The filter runs standalone on a saved batch of papers, so a prompt change can be tested against known cases | [filter_papers.py, lines 252-253](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/filter_papers.py#L252-L253); [README.md, lines 123-124](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/README.md#L123-L124) | queued. Our `sources/triage.jsonl` already holds judged items; a command that re-runs triage on them after the triage text changes gives the agreement rate. This is "retest on change" for the triage step |
| Reads only the last day's feed, so a missed day loses papers | [README.md, line 86](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/README.md#L86) | adopted in this commit: `pull.py` reports a feed as saturated when every returned item is new, which is the sign that older new items were cut off |
| Drops updated versions of papers | [README.md, line 86](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/README.md#L86) | queued, in the opposite direction. A new version of a paper that has a case is a new reading by our rules, and `pull.py` ignores versions today |
| Follows a list of authors | [filter_papers.py, line 15](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/filter_papers.py#L15) | queued as a feed kind: authors of studies that became cases |
| A cheap title filter runs before any model call | [filter_papers.py, line 121](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/filter_papers.py#L121); [README.md, line 12](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/README.md#L12) | declined. Our feeds are keyword queries already and a normal day brings a handful of items. Reopen when a pull leaves more than 50 pending |
| The model scores relevance and novelty from 1 to 10 in batches of five | [filter_papers.py, line 156](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/filter_papers.py#L156), [filter_papers.py, line 172](https://github.com/tatsu-lab/gpt_paper_assistant/blob/5fbf2459ef6b95ea0da0baf5ec6a4083f15bcc5d/filter_papers.py#L172) | declined. A verdict with a reason is what our log needs; a score adds a threshold to tune |

**Candidate: [Research Intelligence System](https://mahdims.github.io/blog/research-intelligence-system.html)**: not opened. From its author's description it uses the same two search strategies as `pull.py` (keyword search and citation crawling from seed papers) inside a larger pipeline for trends and briefings. All six gates are `unknown` until the repository is read. This is the first candidate for the next weekly simplifier.

### Skill schema and shared properties (`skills/skill.cue`, 40 lines)

Written on 14 Dec 2026 without first reading the maintainer's own earlier work. That broke this file's rule. Read afterwards, from a clone of `usurobor/tsc` at commit `5a946a3` (12 Nov 2026):

| What exists there | Where | For us |
|---|---|---|
| A CUE schema for a skill's header: name, description, governing question, triggers, scope, class, inputs, outputs | [schemas/skill.cue, lines 18-43](https://github.com/usurobor/tsc/blob/5a946a3/schemas/skill.cue#L18-L43) | queued. Ours describes a skill's body as properties; this describes its header. They fit together. Take its header fields when a skill first moves between repositories |
| Steps typed as mechanical or as a model judgment, each naming its inputs, output and evidence | [research/cm-language/LANGUAGE.md, lines 127-137](https://github.com/usurobor/tsc/blob/5a946a3/research/cm-language/LANGUAGE.md#L127-L137) | adopted already, arrived at separately: each check here is `by: script` or `by: reader` |
| A compiler from a small language to JSON, with CUE validating the JSON | [research/cm-language/LANGUAGE.md, lines 3-6](https://github.com/usurobor/tsc/blob/5a946a3/research/cm-language/LANGUAGE.md#L3-L6) | declined for now. Our properties are written as JSON directly, so there is nothing to compile. Reopen when plain data cannot express something three real skills need |
| The property library is listed as a later stage, after the language and toolchain | [docs/product/ADOPTION.md, line 196](https://github.com/usurobor/tsc/blob/5a946a3/docs/product/ADOPTION.md#L196) | adopted as its opposite: properties first, taken from real work; a language only if the properties demand one |

### Redesign casebook: a collection of design pairs with the authors' verdict (`redesigns/`)

Requirements, written 14 Dec 2026 before the search:

- R1 each item is one design and the same project's later replacement, both readable
- R2 each item carries the authors' own reasons, located
- R3 the items are specifications, schemas, validators or small API surfaces

Searched 14 Dec 2026: "dataset of API design flaws with before and after redesign pairs" and "refactoring catalogue before and after examples design smells collection". Two results opened, and neither is a collection of pairs:

| Candidate | Opened | G1 Fit | Evidence |
|---|---|---|---|
| [Why and How Java Developers Break APIs](https://arxiv.org/pdf/1801.05198) (study of 282 breaking changes, 56 developer replies) | the paper | fails R1 | The paper quotes developers' reasons in its text and releases no pairs: no dataset URL or licence is stated |
| [Luzkan/smells](https://github.com/Luzkan/smells) (code smell catalogue) | the repository page | unknown | It describes smells, refactoring methods and examples; the page does not say whether an example is a before-and-after pair, nor give a licence or a last commit. Gates G2 to G6 not checked |

Other results (Landfill, DACOS, a composite refactoring catalogue) are code-smell datasets, which label smells and do not pair a project's own design with its replacement; they were not opened. **Verdict: `build`.** The casebook is built from the listed sources in `redesigns/sources.tsv`, where the authors' reasons sit in a fixed section. The refactoring catalogue stays on that list as a source of `catalogue` cases. Reopen when a collection of replaced designs with the authors' reasons turns up.

### Borrowed

| Component | Uses | Since |
|---|---|---|
| Skill schema | the `cue` binary | 14 Dec 2026 |
| Model loops in Actions | the Claude Code GitHub Action | 14 Dec 2026 |
| Trial runner (planned) | Inspect | 11 Dec 2026 |

### `properties/verify.py`: resolve evidence and repository checks (120 lines)

Written 13 Dec 2026 without the search this file requires. Owed, in this order: the W3C Web Annotation selectors (quote, position and fragment selectors) as the format for `Evidence.pdf` and `Evidence.web`; OpenSSF Scorecard for the `GitRepo` checks; GitHub permalinks, whose four parts `Evidence.code` already mirrors. All three are named from the writer's general knowledge and none has been opened.

### Small

| Component | What it does | Size |
|---|---|---|
| `trials/score.py` | Scores reported line numbers against a seeding key | 45 lines |
| `properties/casebook.py` | Lists each leaf's pass and fail cases from the assessments | 25 lines |
| `ops/metrics.py` | Appends one row of process measures per day | 45 lines |
| `ops/properties_report.py` | Counts skills, properties, shared uses, near-duplicate statements and reader-only checks | 45 lines |

### Unchecked

Built before this rule. Requirements and a search are owed for each, in this order:

1. `ops/state.py`: event log, resume, retry, stuck (100 lines)
2. `fetch-sources` workflow: download a listed PDF and hash it (40 lines)
3. `ops/check.py`: format checks on cases, runbooks and skills (110 lines)
4. `ops/report.py`: the daily mechanical report (50 lines)
5. Feed triage by a model: read the paper scouts' filter prompts before ours is revised
6. The project itself: "Certifying That an Agent Skill Helps" (29 Nov 2026) is in the inbox, unread

## Runner for compiled properties: Promptfoo, adopted (14 December 2026)

Need: ask every arm about every test, several times, and save the answers.

| Gate | Result | Evidence |
|---|---|---|
| Fit | pass | Its config is prompts x tests x providers; run 49364657850 of the `loops` workflow produced 8 answers from our 4 arms and 2 tests |
| No new secret | unknown | Its Claude Agent SDK provider can skip the API-key check (`apiKeyRequired: false`, promptfoo.dev/docs/providers/claude-agent-sdk); untested with our token, which is not set |
| Glue is smaller | pass | `properties/compile.py` writes the config; `trials/score_run.py` reads the output; no runner code of ours |
| Nothing to switch off | pass | Update check and telemetry are off by environment variable in the workflow; no assertions or grading of its own are used |
| Alive and licensed | unknown | Not checked against the repository yet |
| Runs here | pass on echo | Same run; the model call is untested |

Adopted for the echo run. Two gates are unknown, so the adoption is provisional until the token is set and the repository is checked. Version is unpinned (`promptfoo@latest`); pin it at the first model run.

Lesson: the runner was searched for before one was written, and the search took two queries.
