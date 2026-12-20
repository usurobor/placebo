"""Effects: the facts of a push, read from git and the environment, and the test run."""
import os
import pathlib
import subprocess
import sys
import tempfile

from kernel.commit.read import LOG, known, since
from kernel.push.pure import pushed_commits
from kernel.push.shapes import Green, Push, Red, Tests

ROOT = pathlib.Path(__file__).resolve().parents[2]


def git(*a: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *a], capture_output=True, text=True)


def clean_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}      # the environment, a dictionary by nature


def push_facts(sha: str, old: str) -> Push:
    rev = f"{old}..{sha}" if old.strip("0") else since(ROOT) + sha      # a new main: only the commits the schema covers
    log = git("log", LOG, rev).stdout
    return Push(sha=sha, log=log, known=known(ROOT), commits=pushed_commits(log, "".join(git("log", "--no-renames", f, "--format=%x01%h", rev).stdout for f in ("--name-status", "--numstat"))))


def tests_of(sha: str) -> Tests:
    """Run the tests on the pushed commit in a copy: tools/test_tools.py, and pytest when the tree has a tests/ folder."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = pathlib.Path(tmp) / "tree"
        git("worktree", "add", "--detach", str(tree), sha)
        r = subprocess.run([sys.executable, "tools/test_tools.py"], cwd=tree, env=clean_env(), capture_output=True, text=True)
        p = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=tree, env=clean_env(), capture_output=True, text=True) if (tree / "tests").is_dir() else None
        git("worktree", "remove", "--force", str(tree))
    out = r.stdout + r.stderr
    fails = (tuple(l for l in out.splitlines() if l.startswith("FAIL")) or ("FAIL (the test run crashed)\n" + out[-500:],)) if r.returncode else ()
    if p is not None and p.returncode:
        text = p.stdout + p.stderr
        fails += tuple(l for l in text.splitlines() if l.startswith("FAILED") or l.startswith("ERROR")) or ("FAIL (pytest crashed)\n" + text[-500:],)
    return Red(fails=fails) if fails else Green()
