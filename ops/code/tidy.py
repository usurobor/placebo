"""Effects: the code operation's check on its own unfinished work. List the remote's `failed/` branches and delete those whose failing test is now a test on main (the hook guarantees every test on main passes)."""
import pathlib
import subprocess

from ops.code.branches import Branch, failing_test, resolved
from ops.core.edits import test_defs


def git(root: pathlib.Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def listed(root: pathlib.Path) -> tuple[Branch, ...]:
    git(root, "fetch", "--prune", "-q", "origin", "+refs/heads/failed/*:refs/remotes/origin/failed/*", "+refs/heads/main:refs/remotes/origin/main")
    names = git(root, "for-each-ref", "--format=%(refname:strip=3)", "refs/remotes/origin/failed").split()
    return tuple(Branch(name=n, test=failing_test(git(root, "log", "-1", "--format=%B", f"origin/{n}"))) for n in names)


def tidy(root: pathlib.Path) -> int:
    main_tests = frozenset(d.name for d in test_defs(git(root, "show", "origin/main:tools/test_tools.py")))
    for b in resolved(listed(root), main_tests):
        git(root, "push", "-q", "origin", "--delete", b.name)
        print(f"deleted {b.name}: {b.test} is a test on main")
    return 0
