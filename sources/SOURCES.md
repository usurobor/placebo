# Sources

Every case names one source here. The first table says what work the agent did in each study, what was added, and how the result was scored. The second lets a later reader fetch the same file and confirm it is the one that was read: `sha256sum` of the fetched file must equal the hash.

## What the agent did in each study

| Case | Study | Work the agent did | What was added | How it was scored |
|---|---|---|---|---|
| R001 | SkillCenter, Section 4: downstream evaluation | Solve short algorithmic and data-processing tasks in one shot: SQL, parsing, encoding, graphs, file transforms (about 2,000 tasks, 51 domains) | Skills retrieved from a library, a placebo, or one hand-picked skill | A verify script checks a hidden reference: exact pass or fail |
| R002 | Evaluating AGENTS.md (ETH Zurich, LogicStar.ai) | Write a code patch in a real Python repository to resolve an issue or implement a merged pull request (300 + 138 tasks) | A repository context file, model-generated or developer-written | The task's test suite: every test passes or the run fails |
| R003 | Do Context Files Help Coding Agents? A Two-Agent Ablation (Khatri) | Write a code patch in a real Python repository to implement a merged pull request (17 tasks, 3 repositories) | The repository's AGENTS.md, always in the prompt or as wiki files read on demand | The pull request's own tests, hidden from the agent: all pass or the run fails |

All three measure code or exact-answer work with a mechanical scorer. None measures writing, summarising, reviewing or any work that needs a judge.

## How to validate each source

| Case | Reference | Version | URL | Obtained | How | Pages | SHA-256 of the file read |
|---|---|---|---|---|---|---|---|
| R001 | arXiv:2607.07676 | v1, 8 Jul 2026 | https://arxiv.org/pdf/2607.07676v1 | 11 Dec 2026 | attached by the maintainer | 47 | `aae691d02aaba7ff180fc5c1bfe9cbb735e230c93a24825ee92095e8880b4e51` |
| R002 | arXiv:2602.11988 | v3, 29 Sep 2026 | https://arxiv.org/pdf/2602.11988v3 | 11 Dec 2026 | attached by the maintainer | 24 | `e945b406632dcd8246563e5a3fca907534551732a6e49cad165c7690cde3f4ae` |
| R003 | arXiv:2607.27250 | v1, 28 Jul 2026 | https://arxiv.org/pdf/2607.27250v1 | 14 Dec 2026 | `fetch-sources` workflow | 11 | `fcf153dbd49b7faea48e9c0a83697942b1e5ecde89524421cf3b7a963fa57967` |

A case built from this project's own trial names the commit that holds its predictions, inputs and outputs.

The files themselves stay out of the repository. To fetch one, add its URL to [urls.txt](urls.txt); the workflow delivers it on a temporary branch and removes the branch when the list is emptied.
