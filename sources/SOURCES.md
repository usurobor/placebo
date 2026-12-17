# Sources

Every case names one source here. The first table says what work the agent did in each study, what was added, and how the result was scored. The second lets a later reader fetch the same file and confirm it is the one that was read: `sha256sum` of the fetched file must equal the hash.

## What the agent did in each study

| Case | Study | Work the agent did | What was added | How it was scored |
|---|---|---|---|---|
| R001 | SkillCenter, Section 4: downstream evaluation | Solve short algorithmic and data-processing tasks in one shot: SQL, parsing, encoding, graphs, file transforms (about 2,000 tasks, 51 domains) | Skills retrieved from a library, a placebo, or one hand-picked skill | A verify script checks a hidden reference: exact pass or fail |
| R002 | Evaluating AGENTS.md (ETH Zurich, LogicStar.ai) | Write a code patch in a real Python repository to resolve an issue or implement a merged pull request (300 + 138 tasks) | A repository context file, model-generated or developer-written | The task's test suite: every test passes or the run fails |
| R003 | Do Context Files Help Coding Agents? A Two-Agent Ablation (Khatri) | Write a code patch in a real Python repository to implement a merged pull request (17 tasks, 3 repositories) | The repository's AGENTS.md, always in the prompt or as wiki files read on demand | The pull request's own tests, hidden from the agent: all pass or the run fails |
| R004 | Reflective Prompt Optimization of a Deep-Research Agent (Lumer, Sen, Subbiah, Paul) | Answer a question from a frozen news corpus with a cited report, using a search tool (500 held-out tasks on 254 topics) | Two system prompts rewritten by an optimizer, from 679 and 390 words to 2,536 and 1,075 | A reward from 0 to 1: an answer check times four citation checks; two citation checks are judged by a model, and the answer check calls a judge for near misses |
| R005 | Scaffold, Not Vocabulary? A Popperian code-generation skill (İşcan) | Write a Python function from a signature and docstring (164 HumanEval+ problems, 163 for the strong model) | One Popperian skill as the system prompt, against the skill's headers alone, a length-matched placebo, and no skill | HumanEval+ unit tests, about 764 per problem: every test passes or the sample fails; a model-scored rubric stage is exploratory |
| R006 | Scientific Agents: profession-specific system prompts (Kassis) | Answer science questions with one checkable answer (4,488 items from nine tasks in chemistry, medicine, climate, biology and more) and solve 60 tool-using bioinformatics problems | The matched profession profile of about 2,500 words as the system prompt, against a one-line baseline, the profile's first sentence, a generic rigor guide, and an unrelated profile of similar length | Rules: letter, true or false, string, order or number match; no model judge. Output tokens, cost and failed calls are reported per arm |

R001 to R003 and R005 measure code or exact-answer work with a mechanical scorer, and R006 measures science questions with one checkable answer. R004 is the first case whose scorer includes a model as judge; it measures cited research reports. R005 adds a model-judged rubric stage that it marks exploratory. None measures summarising, reviewing or analysis from a brief.

## How to validate each source

| Case | Reference | Version | URL | Obtained | How | Pages | SHA-256 of the file read |
|---|---|---|---|---|---|---|---|
| R001 | arXiv:2607.07676 | v1, 8 Jul 2026 | https://arxiv.org/pdf/2607.07676v1 | 11 Dec 2026 | attached by the maintainer | 47 | `aae691d02aaba7ff180fc5c1bfe9cbb735e230c93a24825ee92095e8880b4e51` |
| R002 | arXiv:2602.11988 | v3, 29 Sep 2026 | https://arxiv.org/pdf/2602.11988v3 | 11 Dec 2026 | attached by the maintainer | 24 | `e945b406632dcd8246563e5a3fca907534551732a6e49cad165c7690cde3f4ae` |
| R003 | arXiv:2607.27250 | v1, 28 Jul 2026 | https://arxiv.org/pdf/2607.27250v1 | 14 Dec 2026 | `fetch-sources` workflow | 11 | `fcf153dbd49b7faea48e9c0a83697942b1e5ecde89524421cf3b7a963fa57967` |
| R004 | arXiv:2610.12601 | v1, 8 Oct 2026 | https://arxiv.org/pdf/2610.12601v1 | 14 Dec 2026 | `fetch-sources` workflow | 27 | `6071ac074f40f3d87e6d6ac36250ac9eb0697d715d01492068d01c8bae962ad6` |
| R005 | arXiv:2606.06454 | v1, 4 Jun 2026 | https://arxiv.org/pdf/2606.06454v1 | 15 Dec 2026 | `fetch-sources` workflow | 34 | `c41707f61fceae1bc2d36a7563557a2e163f9437a65efed3e130dfd5969972e3` |
| R006 | arXiv:2610.00084 | v1, 7 Sep 2026 | https://arxiv.org/pdf/2610.00084v1 | 16 Dec 2026 | `fetch-sources` workflow | 46 | `e48e7fba5be1bc9c74f0eb88c897bc0256dd6f76762bd5899f1de273eab868a5` |

A case built from this project's own trial names the commit that holds its predictions, inputs and outputs.

The files themselves stay out of the repository. To fetch one, add its URL to [urls.txt](urls.txt); the workflow delivers it on a temporary branch and removes the branch when the list is emptied.
