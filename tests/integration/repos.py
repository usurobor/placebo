"""A fresh git repository with a bare remote, made from this repository's tracked files, with this repository's own commit-msg and pre-push hooks switched on.

The pre-push hook is the real one: its rules over the pushed range (commit messages, a changed `runs/` file, a run folder from a non-run commit) run for real.
Only its test run is made cheap: the copy has no `tests/` folder and a `tools/test_tools.py` that passes, because the real run would start these same integration tests inside themselves.
The test run is judged by GitHub's check and by the hook on the real repository; here the point is that the rules refuse what they refuse."""
import os
import pathlib
import re
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]
CAPTURES = ROOT / "tests" / "captures"
NO_TESTS = "raise SystemExit(0)      # the suites are not run inside a test of the suites\n"


def sh(cwd: pathlib.Path, *a: str) -> str:
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def copy_of_the_tracked_files(work: pathlib.Path) -> None:
    for p in subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\0"):
        asks = re.fullmatch(r"ops/[^/]+/requests/.+", p) is not None      # a request pending in this repository is not the test's to answer
        if p and not asks and not p.startswith("tests/") and (ROOT / p).is_file():      # a file removed from the working tree and not yet committed is not copied
            (work / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / p, work / p)
    (work / "tools" / "test_tools.py").write_text(NO_TESTS)


def repository_with_remote(tmp_path: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    """(the bare remote, the working repository on main, hooks on). The first commit is pushed before the hooks are switched on."""
    bare, work = tmp_path / "origin.git", tmp_path / "work"
    sh(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    work.mkdir()
    copy_of_the_tracked_files(work)
    for a in (("init", "-q", "-b", "main"), ("config", "user.name", "t"), ("config", "user.email", "t@t"), ("config", "commit.gpgsign", "false"), ("remote", "add", "origin", str(bare))):
        sh(work, *a)
    sh(work, "add", "-A")
    sh(work, "commit", "-q", "-m", "chore: start")
    sh(work, "push", "-q", "origin", "main")
    sh(work, "config", "core.hooksPath", "kernel/hooks")
    return bare, work


def ask(work: pathlib.Path, name: str, text: str, file: str = "a.md") -> str:
    """Ask for an operation as a person does: write the request file and commit it (the real commit-msg hook judges the message). The path of the file."""
    path = f"ops/{name}/requests/{file}"
    (work / path).parent.mkdir(parents=True, exist_ok=True)
    (work / path).write_text(text)
    sh(work, "add", "--", path)
    sh(work, "commit", "-q", "-m", f"chore({name if name in ('audit', 'core') else 'core'}): ask for {name}")
    return path
