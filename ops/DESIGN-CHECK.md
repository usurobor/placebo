# Design check

Answer these before writing or changing a loop. Put the step table in the runbook itself.

0. **Borrow first.** Write the requirements, one line each. Search for existing projects and open the closest one or two. Apply the six-gate adoption test in [log/build-or-borrow.md](log/build-or-borrow.md): adopt as is when all gates pass; otherwise record each failed gate with its evidence. Record the lessons from every project opened, adopted or not, before writing any code.
1. **Steps.** List them. For each: its input, its output, and whether it needs a model.
2. **Why a model.** For each model step, one line on why a script cannot do it. "It lists, fetches, counts, compares or formats" is a script.
3. **Split.** Can a model step be cut into a script part that gathers and a smaller model part that judges?
4. **Smallest input.** What is the least the model must read to judge: a title, an abstract, a diff, the whole file?
5. **State.** Where is progress recorded, and what does the next run do after a crash at each step?
6. **Cost.** Roughly how many tokens per run, and per useful result?
7. **Proof.** What observable output shows the loop worked?
