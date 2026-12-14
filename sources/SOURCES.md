# Sources

Every case names one source here. The first table says what each source is and what it gives. The second lets a later reader fetch the same file and confirm it is the one that was read: `sha256sum` of the fetched file must equal the hash.

## What each source provides

| Case | Study | Kind of case | Data it provides |
|---|---|---|---|
| R001 | SkillCenter, Section 4: downstream evaluation | Trial of retrieved skills with a placebo arm and a positive control | Pass rates and paired net changes per solver and arm (Tables 16, 17). Two analysis scripts named as released; task pool and run logs not stated |
| R002 | Evaluating AGENTS.md (ETH Zurich, LogicStar.ai) | Trial of repository context files: none, model-generated, developer-written | Success rates with standard errors per model and setting, steps and cost (Tables 2, 5). No location for data or logs stated |
| R003 | Do Context Files Help Coding Agents? A Two-Agent Ablation (Khatri) | Ablation of how a context file is delivered: none, always in prompt, on demand | Pass counts per agent and strategy (Tables 1, 4). Run-level SQLite databases and code in a public repository |

## How to validate each source

| Case | Reference | Version | URL | Obtained | How | Pages | SHA-256 of the file read |
|---|---|---|---|---|---|---|---|
| R001 | arXiv:2607.07676 | v1, 8 Jul 2026 | https://arxiv.org/pdf/2607.07676v1 | 11 Dec 2026 | attached by the maintainer | 47 | `aae691d02aaba7ff180fc5c1bfe9cbb735e230c93a24825ee92095e8880b4e51` |
| R002 | arXiv:2602.11988 | v3, 29 Sep 2026 | https://arxiv.org/pdf/2602.11988v3 | 11 Dec 2026 | attached by the maintainer | 24 | `e945b406632dcd8246563e5a3fca907534551732a6e49cad165c7690cde3f4ae` |
| R003 | arXiv:2607.27250 | v1, 28 Jul 2026 | https://arxiv.org/pdf/2607.27250v1 | 14 Dec 2026 | `fetch-sources` workflow | 11 | `fcf153dbd49b7faea48e9c0a83697942b1e5ecde89524421cf3b7a963fa57967` |

A case built from this project's own trial names the commit that holds its predictions, inputs and outputs.

The files themselves stay out of the repository. To fetch one, add its URL to [urls.txt](urls.txt); the workflow delivers it on a temporary branch and removes the branch when the list is emptied.
