"""Effects: the eng operation's check on its own unfinished work. List the remote's `failed/` and `request/` branches and delete the resolved ones: a failed branch whose failing test is now a test on main
(the hook guarantees every test on main passes), a request branch whose tip is in main."""
import pathlib

from ops.core.edits import test_defs
from ops.eng.code.step import Branch, failing_test, resolved
from ops.eng.git import git, run


def listed(root: pathlib.Path) -> tuple[Branch, ...]:
    git(root, "fetch", "--prune", "-q", "origin", "+refs/heads/failed/*:refs/remotes/origin/failed/*", "+refs/heads/request/*:refs/remotes/origin/request/*", "+refs/heads/main:refs/remotes/origin/main")
    names = git(root, "for-each-ref", "--format=%(refname:strip=3)", "refs/remotes/origin/failed", "refs/remotes/origin/request").split()
    return tuple(Branch(name=n, test=failing_test(git(root, "log", "-1", "--format=%B", f"origin/{n}")),
                        merged=run(root, "merge-base", "--is-ancestor", f"origin/{n}", "origin/main").returncode == 0) for n in names)


def tidy(root: pathlib.Path) -> int:
    main_tests = frozenset(d.name for d in test_defs(git(root, "show", "origin/main:tools/test_tools.py")))
    for b in resolved(listed(root), main_tests):
        git(root, "push", "-q", "origin", "--delete", b.name)
        print(f"deleted {b.name}: " + (f"{b.test} is a test on main" if b.test in main_tests else "its tip is in main"))
    return 0
