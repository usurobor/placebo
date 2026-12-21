# The pre-commit guard

A third guard of the kernel, beside the one for commit messages and the one for pushes: git's `pre-commit` hook, in `kernel/staged/`, with the hook file `kernel/hooks/pre-commit`, switched on in the same way as the other two.

It looks at what is about to be committed: each staged file, with git's status letter (A, M, D) and the number of lines added to it, nothing for a binary file. It refuses the commit, with each reason printed to standard error and exit code 1, when a staged change modifies or deletes a file that already exists under a `runs/` folder. Adding a file there is allowed. One exception: a `RESULTS.md` and a chart ending in `.svg` there may be modified, though not deleted. Otherwise it lets the commit through with exit code 0.

The reasons name each staged path with its status letter. The guard reads git itself, once, in the repository the hook runs in.
