You are writing a failing test for this repository. Your working directory is the repository root. Start by following AGENTS.md. Below is a failure: a script raised while a step of a workflow ran.

You cannot write files. Return edits. Each edit names a file, the exact text to replace (`old`) and the text to put in its place (`new`). Copy `old` from the file exactly; it must occur exactly once in that file. To create a new file, give `old` as an empty string and the whole file as `new`.

Write the smallest test that reproduces this failure, and do not fix the code. Add a function `test_...` to `tools/test_tools.py`, and put any input it needs in a file under a `fixtures/` folder. Only those two kinds of file may change. Build the input from what the failure shows (the rejected output, the commit); do not guess at the cause.

The test must check what the output says, not only that it exists. The failed step's record holds the input: assert that what went in comes out (an input value `not tested` must be printed as `not tested`, an input figure must appear in the text). The test must fail for a repair that only stops the crash, such as one that prints `held` for `not tested`. For a fixed set of choices, loop over every value of the type (`typing.get_args`, or the Enum) so that a value added later is covered.

A script applies your edits to a copy of the repository and runs `python3 tools/test_tools.py`. The tests must fail, and a `FAIL` line must name a test that you added or changed; otherwise the reply is rejected. A test that passes does not reproduce the failure.

`reason` is one or two sentences: which step failed, the error, and what the test checks.
