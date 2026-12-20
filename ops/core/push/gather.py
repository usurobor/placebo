"""Effects: the facts of a push, read from git and the environment, and the test run."""
import os
import pathlib
import subprocess
import sys
import tempfile

from ops.core import attempts
from ops.core.model import available
from ops.core.commit.read import LOG, known, since
from ops.core.push.pure import pushed_commits
from ops.core.push.shapes import Green, Push, Red, Tests

ROOT = pathlib.Path(__file__).resolve().parents[3]


def git(*a: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *a], capture_output=True, text=True)


def clean_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "PLACEBO_FIXES"}      # the environment, a dictionary by nature


def push_facts(sha: str, old: str) -> Push:
    rev = f"{old}..{sha}" if old.strip("0") else since(ROOT) + sha      # a new main: only the commits the schema covers
    log = git("log", LOG, rev).stdout
    return Push(sha=sha, log=log, known=known(ROOT), commits=pushed_commits(log, "".join(git("log", "--no-renames", f, "--format=%x01%h", rev).stdout for f in ("--name-status", "--numstat"))))


def tests_of(sha: str) -> Tests:
    """Run the tests on the pushed commit in a copy; red leaves the output in git's own folder for tools/push.py."""
    with tempfile.TemporaryDirectory() as tmp:
        git("worktree", "add", "--detach", tmp + "/tree", sha)
        r = subprocess.run([sys.executable, "tools/test_tools.py"], cwd=tmp + "/tree", env=clean_env(), capture_output=True, text=True)
        git("worktree", "remove", "--force", tmp + "/tree")
    if r.returncode == 0:
        return Green()
    out = r.stdout + r.stderr
    pathlib.Path(git("rev-parse", "--git-path", "placebo-red").stdout.strip()).write_text(out)
    return Red(output=out, fails=tuple(l for l in out.splitlines() if l.startswith("FAIL")) or ("FAIL (the test run crashed)\n" + out[-500:],),
               fixes_left=int(os.environ.get("PLACEBO_FIXES", str(attempts.ATTEMPTS))),
               failed_branches=tuple(l.split("refs/heads/")[1] for l in git("ls-remote", "--heads", "origin", "refs/heads/failed/*").stdout.splitlines()), has_model=available(),
               head_is_pushed=git("rev-parse", "HEAD").stdout.strip() == sha, tree_is_clean=git("diff", "--quiet", "HEAD").returncode == 0)
