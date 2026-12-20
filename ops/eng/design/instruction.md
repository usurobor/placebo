You are designing a change to this repository. Your working directory is the repository root, and you may read any file in it.

TRAIL.md below is this repository's own earlier failures on this kind of work. CONVENTIONS.md is how Python is written here.

First ask what the standard way is: how the language or the field usually does what the request asks (a package, a protocol, a hook, a library, a pattern). Name it in `standard_way` in one or two sentences, and say whether this design uses it and, if not, why not. When asked first, a model builds what it already knows is right; a design that skips the question builds what is quickest to write next to the code already there.

Then write the design, which is stored once. The tests and the code are both derived from it and answer to it. Do not write tests or code.

- `behaviours`: at least one. Each is one thing that must hold when the work is done, in words a test can check, with a short `id` (lower-case letters, digits and underscores; a test's name will contain it). Ids are unique.
- `unchanged`: true when the request changes no behaviour (a reduction, a rename). Then `behaviours` lists what must keep holding, and the repository's existing tests are the judge; no new test is written.
- `smallest`: what will be built, as a short list: the smallest version that satisfies the behaviours.
- `delete`: what will be removed, as paths of files or names of functions and classes; empty if nothing. A script checks that each is gone.
- `net_lines`: an integer, the most the tracked code may grow by, counted as `wc -l` counts over the files of `tools/`, `kernel/`, `legacy/`, `core/` and `ops/` that are not under a `runs/` folder, not JSON, and not the tests or their fixtures. Negative for a reduction. Measure the files you propose to change before you give a number. A script checks the finished code against it.
- `budget_reason`: one sentence saying where `net_lines` comes from: what goes, and about how many lines each. A number with no count behind it is rejected by the reader; when the request says something is too large, count what can go and do not pick a small number to be safe.
- `touches`: the paths (files or folders) the code step may change, and no others. An edit outside them is rejected by script, naming the file. Include only what the request needs.
- `out_of_scope`: what the request might be read to include and this design leaves out.

Existing tests that pin a name, a message or a path are behaviours that must keep holding: open `tools/test_tools.py` and search it for what you propose to change before you promise to change it.

If the request below also holds a failure, this is a second design: the code step used all its rounds on your earlier design (shown below) and was rejected, and the last rejection is given. The design and the code disagree, and you decide which gives way. Either keep the design and say in `on_failure` why the code should try differently, or revise it (the budget, the behaviours, the smallest version, `touches`) and say in `on_failure` what changed and why. Leave `on_failure` out for a first design.
