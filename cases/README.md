# Casebook

The casebook holds published trials of added context for agents, each read against one checklist. The protocol is derived from it: every rule points to the cases that support it.

## What enters

A study enters when it compares agent performance with and without some added context (a skill, a context file, an instruction) on tasks that have a scorer.

## How a case is written

Each case is a folder with a `CASE.md` that holds, in this order:

1. **Source.** The paper, the version read, and how it was read.
2. **Question.** What the study asked.
3. **Result.** The numbers, first.
4. **Design.** Tasks, arms, solvers, scorer, statistics.
5. **Checklist.** The study against every item in [CHECKLIST.md](CHECKLIST.md): reported, partly, or not stated, with the section or table where the answer sits.
6. **What this project takes, and what it leaves open.** Our reading, kept apart from the facts above.
7. **Verification.** Who checked the case against the source, and what they found.

## Rules

- **Facts come from the source.** Every factual line carries a section or table number from the paper. A fact the paper does not give is recorded as "not stated".
- **The source can be validated later.** Each case names a row in [sources/SOURCES.md](../sources/SOURCES.md): reference, version, URL, date obtained and the SHA-256 of the file read. A case from this project's own trial names the commit that holds its receipts.
- **A second reader checks each case.** An agent that did not write the case reads the source itself and confirms or corrects each line. Its findings are recorded in the case.
- **Reading and judgment stay apart.** Sections 1 to 5 report the study. Section 6 is ours.
- **A case is corrected only for errors of fact.** A newer version of a paper is a new reading, recorded in the same case with its date.

## Cases

| Case | Study | What it contributes |
|---|---|---|
| [R001](R001-skillcenter/CASE.md) | SkillCenter, downstream evaluation (2026) | A placebo arm, a paired test, and a positive control |
| [R002](R002-agents-md/CASE.md) | Evaluating AGENTS.md, ETH Zurich (2026) | Harms as results, a fidelity check from traces, and dismantling |
| [R003](R003-two-agent-ablation/CASE.md) | Two-agent ablation of context delivery, Khatri (2026) | The task as unit of analysis, a power statement, and an equivalence bound for a null |
| [R004](R004-deep-research-prompt/CASE.md) | Reflective prompt optimization of a deep-research agent, Lumer et al. (2026) | A judge as scorer with an audit of it, the gain on the selection set beside the gain on unseen topics, and a deletion arm |
| [R005](R005-popperian-skill/CASE.md) | Scaffold, Not Vocabulary? A Popperian coding skill, İşcan (2026) | A preregistered labels-only scaffold and a length-matched placebo, a probe that shows a judge rewarding labels, and an equivalence margin set before the run |
| [R006](R006-profession-prompts/CASE.md) | Scientific Agents: profession-specific system prompts, Kassis (2026) | Three long controls beside the profile, one of them a real profile from another field matched on length; tokens, cost and failed calls reported per arm; agent runs read with and without the resource limits |
