# Build or borrow

Before anything is built here, existing projects are searched. One that is simple to adopt is used as it is. This file defines "simple to adopt", records each decision with evidence, and records what we learned from each project we looked at, adopted or not.

## The adoption test

Write the component's requirements first, one line each, before looking at any project. Then open the candidate's repository (a search summary is not evidence) and answer six gates. Each answer carries a link, a file name or a command that a reader can check.

| Gate | Passes when | Evidence |
|---|---|---|
| G1 Fit | It meets every requirement on our list | The file or README section for each requirement |
| G2 No new secret | It needs no key, account or service the maintainer must set up | Its setup section |
| G3 Glue is smaller | The lines we would write to configure and wrap it are fewer than the lines of our own version | A count of both |
| G4 Nothing to switch off | It does nothing by default that we must disable or remove | Its outputs and default config |
| G5 Alive and licensed | A commit in the last 12 months, and a licence that allows our use | The commit list and the licence file |
| G6 Runs here | One command on a GitHub runner produces the output we need from our own input | The command and its output |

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

**Candidate: [tatsu-lab/gpt_paper_assistant](https://github.com/tatsu-lab/gpt_paper_assistant)**, read from its repository page on 14 Dec 2026 (a stored copy dated 20 Sep 2026).

| Gate | Result | Evidence |
|---|---|---|
| G1 Fit | fail | R1: fetches arXiv RSS feeds by category, set in `config.ini`; no keyword search described. R2: Semantic Scholar is used for author matching only. R3: no mode that writes fetched papers without calling the model is described. R4: partly; each run reads the last day's feed and drops updated papers |
| G2 No new secret | fail | `OAI_KEY` is a required setup step; `S2_KEY` is recommended |
| G3 Glue is smaller | unknown | Not measured; G1 and G2 already fail |
| G4 Nothing to switch off | fail | Publishes a static site and filters by author h-index before the model; whether the cutoff can be disabled is not stated |
| G5 Alive and licensed | unknown | Apache-2.0. The page shows 20 commits and no date for the latest |
| G6 Runs here | not run | |

Verdict: `build`. Three gates fail.

Lessons:

| What it does | Where | For us |
|---|---|---|
| The filter runs standalone on a saved batch of papers, so a prompt change can be tested against known cases | `filter_papers.py`, `in/debug_papers.json` | queued. Our `sources/triage.jsonl` already holds judged items; a command that re-runs triage on them after the triage text changes gives the agreement rate. This is "retest on change" for the triage step |
| Reads only the last day's feed, so a missed day loses papers | README, crontab section | adopted in this commit: `pull.py` reports a feed as saturated when every returned item is new, which is the sign that older new items were cut off |
| Drops updated versions of papers | README, filtering section | queued, in the opposite direction. A new version of a paper that has a case is a new reading by our rules, and `pull.py` ignores versions today |
| Follows a list of authors | `authors.txt` | queued as a feed kind: authors of studies that became cases |
| A cheap title filter runs before any model call | README, cost section | declined. Our feeds are keyword queries already and a normal day brings a handful of items. Reopen when a pull leaves more than 50 pending |
| The model scores relevance and novelty from 1 to 10 in batches of five | prompt template | declined. A verdict with a reason is what our log needs; a score adds a threshold to tune |

**Candidate: [Research Intelligence System](https://mahdims.github.io/blog/research-intelligence-system.html)**: not opened. From its author's description it uses the same two search strategies as `pull.py` (keyword search and citation crawling from seed papers) inside a larger pipeline for trends and briefings. All six gates are `unknown` until the repository is read. This is the first candidate for the next weekly simplifier.

### Borrowed

| Component | Uses | Since |
|---|---|---|
| Skill schema | the `cue` binary | 14 Dec 2026 |
| Model loops in Actions | the Claude Code GitHub Action | 14 Dec 2026 |
| Trial runner (planned) | Inspect | 11 Dec 2026 |

### Unchecked

Built before this rule. Requirements and a search are owed for each, in this order:

1. `ops/state.py`: event log, resume, retry, stuck (100 lines)
2. `fetch-sources` workflow: download a listed PDF and hash it (40 lines)
3. `ops/check.py`: format checks on cases, runbooks and skills (110 lines)
4. `ops/report.py`: the daily mechanical report (50 lines)
5. Feed triage by a model: read the paper scouts' filter prompts before ours is revised
6. The project itself: "Certifying That an Agent Skill Helps" (29 Nov 2026) is in the inbox, unread
